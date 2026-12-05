"""Single typed settings object for ylang.

Loads environment variables and legacy aliases into a ``Settings`` instance.
Default activity model lists, fallback model, HTTP transport, and budget caps
are defined here; see ``docs/configuration.md`` for the full env-var reference.
"""

from __future__ import annotations

import logging
import os
import sys
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, Field

from ylang.core.env_file import load_discovered_env_file
from ylang.core.types import Activity
from ylang.usage.capture import (
    DEFAULT_CAPTURE_LEVEL,
    CaptureLevel,
    parse_capture_level,
)

logger = logging.getLogger(__name__)

McpTransport = Literal["stdio", "http"]
ProviderName = Literal["openai", "anthropic", "mistral", "perplexity", "gemini"]

_PROVIDER_ENV_VARS: dict[ProviderName, str] = {
    "openai": "OPENAI_API_KEY",
    "anthropic": "ANTHROPIC_API_KEY",
    "mistral": "MISTRAL_API_KEY",
    "perplexity": "PERPLEXITY_API_KEY",
    "gemini": "GEMINI_API_KEY",
}

_LITELLM_PREFIX_ALIASES: dict[str, ProviderName] = {
    "mistralai": "mistral",
    "google": "gemini",
}

DEFAULT_ACTIVITY_MODEL_LISTS: dict[Activity, list[str]] = {
    "code": [
        "anthropic/claude-opus-5",
        "openai/gpt-5.5",
        "anthropic/claude-sonnet-5",
        "mistral/mistral-medium-latest",
    ],
    "search": [
        "perplexity/sonar-pro",
        "perplexity/sonar-reasoning-pro",
        "anthropic/claude-sonnet-5",
        "gemini/gemini-3.7-flash",
    ],
    "reason": [
        "anthropic/claude-fable-5",
        "anthropic/claude-opus-5",
        "openai/gpt-5.5",
        "anthropic/claude-sonnet-5",
    ],
    "improve": [
        "anthropic/claude-sonnet-5",
        "openai/gpt-5.5",
        "mistral/mistral-medium-latest",
        "mistral/mistral-small-latest",
    ],
    "other": [
        "anthropic/claude-sonnet-5",
        "openai/gpt-5.5",
        "gemini/gemini-3.7-flash",
        "mistral/mistral-small-latest",
    ],
}

DEFAULT_ACTIVITY_MODELS: dict[Activity, str] = {
    activity: models[0] for activity, models in DEFAULT_ACTIVITY_MODEL_LISTS.items()
}

DEFAULT_QUALITY_BAND: int = 0
DEFAULT_FALLBACK_MODEL: str = "ollama/qwen2.5"
DEFAULT_PROVIDER_COOLDOWN_SECONDS: int = 60

_ACTIVITY_MODEL_LIST_ENV_VARS: dict[Activity, str] = {
    "code": "YLANG_MODELS_CODE",
    "search": "YLANG_MODELS_SEARCH",
    "reason": "YLANG_MODELS_REASON",
    "improve": "YLANG_MODELS_IMPROVE",
    "other": "YLANG_MODELS_OTHER",
}

_LEGACY_ACTIVITY_MODEL_ENV_VARS: dict[Activity, str] = {
    "code": "YLANG_MODEL_CODE",
    "search": "YLANG_MODEL_SEARCH",
    "reason": "YLANG_MODEL_REASON",
    "other": "YLANG_MODEL_OTHER",
}


class ProviderKeys(BaseModel):
    """Optional API keys for cloud LLM providers."""

    openai: str | None = Field(default=None, description="OpenAI API key.")
    anthropic: str | None = Field(default=None, description="Anthropic API key.")
    mistral: str | None = Field(default=None, description="Mistral API key.")
    perplexity: str | None = Field(default=None, description="Perplexity API key.")
    gemini: str | None = Field(default=None, description="Google Gemini API key.")

    def configured_names(self) -> list[ProviderName]:
        """Return provider names that have a non-empty API key."""
        names: list[ProviderName] = []
        if self.openai:
            names.append("openai")
        if self.anthropic:
            names.append("anthropic")
        if self.mistral:
            names.append("mistral")
        if self.perplexity:
            names.append("perplexity")
        if self.gemini:
            names.append("gemini")
        return names

    def missing_names(self) -> list[ProviderName]:
        """Return provider names with no API key configured."""
        configured = set(self.configured_names())
        return [name for name in _PROVIDER_ENV_VARS if name not in configured]

    def key_for_provider(self, provider: ProviderName) -> str | None:
        """Return the API key for a provider, or None if not configured."""
        return getattr(self, provider) or None


def provider_from_litellm_model(model: str) -> ProviderName | None:
    """Map a LiteLLM provider-prefixed model string to a known provider name."""
    if "/" not in model:
        return None
    prefix = model.split("/", 1)[0].lower()
    if prefix in _PROVIDER_ENV_VARS:
        return prefix  # type: ignore[return-value]
    return _LITELLM_PREFIX_ALIASES.get(prefix)


def requires_provider_key(model: str) -> bool:
    """Return True when the model routes through a cloud provider that needs a key."""
    provider = provider_from_litellm_model(model)
    return provider is not None


def provider_has_key(model: str, provider_keys: ProviderKeys) -> bool:
    """Return True when the model's provider is configured or does not need a key."""
    provider = provider_from_litellm_model(model)
    if provider is None:
        return True
    return provider_keys.key_for_provider(provider) is not None


def api_key_for_model(model: str, provider_keys: ProviderKeys) -> str | None:
    """Return the API key to pass to LiteLLM for a model, if one is required."""
    provider = provider_from_litellm_model(model)
    if provider is None:
        return None
    return provider_keys.key_for_provider(provider)


class Settings(BaseModel):
    """Application configuration loaded from environment variables."""

    storage_path: Path = Field(
        default=Path("~/.ylang/ylang.db"),
        description="Local SQLite database path.",
    )
    transport: McpTransport = Field(
        default="stdio",
        description="MCP transport: stdio (local subprocess) or http (streamable HTTP).",
    )
    host: str = Field(
        default="0.0.0.0",
        description="Bind host when transport is http.",
    )
    port: int = Field(
        default=8787,
        ge=1,
        le=65535,
        description="Bind port when transport is http.",
    )
    auth_token: str | None = Field(
        default=None,
        description="Bearer token required for http transport.",
    )
    auth_token_previous: str | None = Field(
        default=None,
        description="Previous bearer token accepted during rotation grace period.",
    )
    provider_keys: ProviderKeys = Field(
        default_factory=ProviderKeys,
        description="Optional LLM provider API keys.",
    )
    activity_model_lists: dict[Activity, list[str]] = Field(
        default_factory=lambda: {
            activity: list(models)
            for activity, models in DEFAULT_ACTIVITY_MODEL_LISTS.items()
        },
        description="Activity to quality-ordered LiteLLM model candidate lists.",
    )
    quality_band: int = Field(
        default=DEFAULT_QUALITY_BAND,
        ge=0,
        description="Rank offset within which cost tie-break may prefer a cheaper model.",
    )
    fallback_model: str = Field(
        default=DEFAULT_FALLBACK_MODEL,
        description="Local LiteLLM floor model when cloud routes fail or are unavailable.",
    )
    provider_cooldown_seconds: int = Field(
        default=DEFAULT_PROVIDER_COOLDOWN_SECONDS,
        ge=0,
        description="Seconds to skip a provider after a retryable LLM failure.",
    )
    daily_budget_usd: float | None = Field(
        default=None,
        ge=0,
        description="Optional rolling 24h spend cap; models skipped when budget exceeded.",
    )
    hard_budget_policy_id: Literal["default"] = "default"
    bounded_providers_enabled: bool = Field(default=False, strict=True)
    trust_openai_key_as_bearer: bool = Field(
        default=False,
        strict=True,
        description="When true, OPENAI_API_KEY is also accepted as the Ylang HTTP bearer.",
    )
    hard_budget_max_output_tokens: int = Field(default=512, strict=True, ge=1)
    capture_level: CaptureLevel = Field(
        default=DEFAULT_CAPTURE_LEVEL,
        description=(
            "Trace privacy capture tier: off | minimal | redacted | full_local. "
            "Default minimal stores hashes and reason codes, not raw prompt bodies."
        ),
    )
    otel_enabled: bool = Field(
        default=False,
        description="When true, export completion metadata to an optional OTLP collector.",
    )
    otel_endpoint: str | None = Field(
        default=None,
        description="OTLP HTTP traces endpoint (e.g. http://localhost:4318/v1/traces).",
    )
    otel_export_content: bool = Field(
        default=False,
        description=(
            "When true AND capture_level is redacted/full_local, include redacted "
            "prompt bodies in OTLP. Completions and tool payloads stay omitted. "
            "Potentially sensitive; off by default."
        ),
    )

    @classmethod
    def load(cls) -> Settings:
        """Build settings from environment variables and defaults."""
        load_discovered_env_file()
        kwargs: dict[str, object] = {}

        raw_path = os.environ.get("YLANG_STORAGE_PATH")
        if raw_path is not None:
            kwargs["storage_path"] = Path(raw_path)

        if raw_transport := os.environ.get("YLANG_TRANSPORT"):
            kwargs["transport"] = raw_transport

        if raw_host := os.environ.get("YLANG_HOST"):
            kwargs["host"] = raw_host

        if raw_port := os.environ.get("YLANG_PORT"):
            kwargs["port"] = int(raw_port)

        if raw_token := os.environ.get("YLANG_AUTH_TOKEN"):
            kwargs["auth_token"] = raw_token

        if raw_previous := os.environ.get("YLANG_AUTH_TOKEN_PREVIOUS"):
            kwargs["auth_token_previous"] = raw_previous

        provider_keys = _load_provider_keys()
        kwargs["provider_keys"] = provider_keys
        kwargs["activity_model_lists"] = _load_activity_model_lists()
        if raw_band := os.environ.get("YLANG_QUALITY_BAND"):
            kwargs["quality_band"] = int(raw_band)
        if raw_fallback := os.environ.get("YLANG_FALLBACK_MODEL"):
            kwargs["fallback_model"] = raw_fallback
        if raw_cooldown := os.environ.get("YLANG_PROVIDER_COOLDOWN_SECONDS"):
            kwargs["provider_cooldown_seconds"] = int(raw_cooldown)
        if raw_budget := os.environ.get("YLANG_DAILY_BUDGET_USD"):
            kwargs["daily_budget_usd"] = float(raw_budget)
        if raw_enabled := os.environ.get("YLANG_BOUNDED_PROVIDERS_ENABLED"):
            normalized = raw_enabled.strip().lower()
            if normalized not in {"1", "0", "true", "false", "yes", "no", "on", "off"}:
                raise ValueError("YLANG_BOUNDED_PROVIDERS_ENABLED must be an explicit boolean")
            kwargs["bounded_providers_enabled"] = normalized in {"1", "true", "yes", "on"}
        if raw_openai_bearer := os.environ.get("YLANG_TRUST_OPENAI_KEY_AS_BEARER"):
            normalized = raw_openai_bearer.strip().lower()
            if normalized not in {"1", "0", "true", "false", "yes", "no", "on", "off"}:
                raise ValueError("YLANG_TRUST_OPENAI_KEY_AS_BEARER must be an explicit boolean")
            kwargs["trust_openai_key_as_bearer"] = normalized in {"1", "true", "yes", "on"}
        if raw_policy := os.environ.get("YLANG_HARD_BUDGET_POLICY_ID"):
            kwargs["hard_budget_policy_id"] = raw_policy
        if raw_output_limit := os.environ.get("YLANG_HARD_BUDGET_MAX_OUTPUT_TOKENS"):
            kwargs["hard_budget_max_output_tokens"] = int(raw_output_limit)
        if raw_capture := os.environ.get("YLANG_CAPTURE_LEVEL"):
            kwargs["capture_level"] = parse_capture_level(raw_capture)
        from ylang.core.config_parsers import parse_bool_flag

        if (flag := parse_bool_flag(os.environ.get("YLANG_OTEL_ENABLED"))) is not None:
            kwargs["otel_enabled"] = flag
        if raw_otel_endpoint := os.environ.get("YLANG_OTEL_ENDPOINT"):
            stripped_endpoint = raw_otel_endpoint.strip()
            kwargs["otel_endpoint"] = stripped_endpoint or None
        if (flag := parse_bool_flag(os.environ.get("YLANG_OTEL_EXPORT_CONTENT"))) is not None:
            kwargs["otel_export_content"] = flag

        settings = cls.model_validate(kwargs)
        _warn_missing_provider_keys(provider_keys)
        return settings

    def resolved_storage_path(self) -> Path:
        """Return the expanded, absolute storage path."""
        return self.storage_path.expanduser().resolve()

    def log_llm_config(self, router: object | None = None) -> None:
        """Log configured LLM providers and active per-activity routing to stderr."""
        from ylang.core.model_router import ModelRouter

        if router is None:
            router = ModelRouter.from_settings(self)
        configured = self.provider_keys.configured_names()
        missing = self.provider_keys.missing_names()

        print("  llm providers configured:", file=sys.stderr)
        if configured:
            print(f"    {', '.join(configured)}", file=sys.stderr)
        else:
            print("    (none)", file=sys.stderr)

        if missing:
            print("  llm providers not configured:", file=sys.stderr)
            print(f"    {', '.join(missing)}", file=sys.stderr)

        print(getattr(router, "format_routing_report")(), file=sys.stderr)


def _read_optional_env(name: str) -> str | None:
    raw = os.environ.get(name)
    if raw is None or not raw.strip():
        return None
    return raw.strip()


def _parse_model_list(raw: str) -> list[str]:
    from ylang.core.config_parsers import parse_model_list

    return parse_model_list(raw, require_non_empty=True)


def _load_provider_keys() -> ProviderKeys:
    gemini = _read_optional_env("GEMINI_API_KEY") or _read_optional_env(
        "GOOGLE_API_KEY"
    )
    return ProviderKeys(
        openai=_read_optional_env("OPENAI_API_KEY"),
        anthropic=_read_optional_env("ANTHROPIC_API_KEY"),
        mistral=_read_optional_env("MISTRAL_API_KEY"),
        perplexity=_read_optional_env("PERPLEXITY_API_KEY"),
        gemini=gemini,
    )


def _load_activity_model_lists() -> dict[Activity, list[str]]:
    from ylang.core.model_router import normalize_model_list

    lists: dict[Activity, list[str]] = {
        activity: list(models)
        for activity, models in DEFAULT_ACTIVITY_MODEL_LISTS.items()
    }
    for activity, env_var in _ACTIVITY_MODEL_LIST_ENV_VARS.items():
        if override := _read_optional_env(env_var):
            lists[activity] = _parse_model_list(override)
    for activity, env_var in _LEGACY_ACTIVITY_MODEL_ENV_VARS.items():
        if _read_optional_env(_ACTIVITY_MODEL_LIST_ENV_VARS[activity]):
            continue
        if override := _read_optional_env(env_var):
            logger.warning(
                "%s is deprecated; use %s with a comma-separated list",
                env_var,
                _ACTIVITY_MODEL_LIST_ENV_VARS[activity],
            )
            lists[activity] = [override]
    normalized: dict[Activity, list[str]] = {}
    for activity, models in lists.items():
        normalized[activity] = normalize_model_list(models)
    return normalized


def _warn_missing_provider_keys(provider_keys: ProviderKeys) -> None:
    for provider in provider_keys.missing_names():
        logger.warning(
            "%s not set; %s models will not be routed",
            _PROVIDER_ENV_VARS[provider],
            provider,
        )
