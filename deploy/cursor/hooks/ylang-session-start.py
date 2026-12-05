#!/srv/ylang/.venv/bin/python3
"""Cursor ``sessionStart`` hook: export Ylang MCP URL and auth for other hooks.

Prints JSON with ``env.YLANG_MCP_URL``, ``YLANG_AUTH_TOKEN``, a default
``YLANG_HOOK_MODEL`` of ``auto`` (activity routing via ``YLANG_MODELS_IMPROVE``),
and ``YLANG_CAPTURE_EDIT_FEEDBACK=1`` so the improve hook can record polish
feedback (console ``edit_feedback`` alone does not reach Cursor hooks).

When stdin carries Cursor session payload fields, also exports
``YLANG_SESSION_ID`` (``session_id`` / ``conversation_id``) and
``YLANG_WORKSPACE`` (basename of first ``workspace_roots`` entry) for
control-plane correlation on later ``improve_prompt`` calls.

On failure, emits ``YLANG_HOOK_ERROR`` so the session still starts.
MCP config loading mirrors ``ylang-improve-prompt.py``.
"""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path
from typing import Any

_MIN_HOOK_TIMEOUT_SEC = 45.0
_DEPLOY_ENV_PATH = Path("/srv/ylang/ylang.env")


def _read_deploy_env_var(key: str) -> str:
    """Read one deploy key from ``/srv/ylang/ylang.env`` when the file exists."""
    try:
        if not _DEPLOY_ENV_PATH.is_file():
            return ""
        for line in _DEPLOY_ENV_PATH.read_text(encoding="utf-8").splitlines():
            stripped = line.strip()
            if not stripped or stripped.startswith("#") or "=" not in stripped:
                continue
            name, _, value = stripped.partition("=")
            if name.strip() == key:
                return value.strip()
    except OSError:
        return ""
    return ""


def _export_hook_timeout_sec() -> str:
    """Resolve hook MCP timeout (never below 45 seconds)."""
    raw = (
        os.environ.get("YLANG_HOOK_TIMEOUT_SEC", "").strip()
        or _read_deploy_env_var("YLANG_HOOK_TIMEOUT_SEC")
        or "45"
    )
    try:
        value = float(raw)
    except ValueError:
        value = _MIN_HOOK_TIMEOUT_SEC
    value = max(_MIN_HOOK_TIMEOUT_SEC, value)
    return str(int(value) if value.is_integer() else value)


def _load_ylang_mcp() -> tuple[str, str]:
    """Read ylang URL and bearer token from ``~/.cursor/mcp.json``."""
    config_path = Path.home() / ".cursor" / "mcp.json"
    payload = json.loads(config_path.read_text(encoding="utf-8"))
    ylang = (payload.get("mcpServers") or {}).get("ylang") or {}
    url = str(ylang.get("url") or "").strip()
    headers = ylang.get("headers") or {}
    auth = str(headers.get("Authorization") or "")
    token = auth[7:].strip() if auth.lower().startswith("bearer ") else ""
    if not url or not token:
        raise RuntimeError("ylang MCP url/token missing in ~/.cursor/mcp.json")
    return url, token


def _capture_edit_feedback_env() -> str:
    """Prefer an existing capture/edit-feedback env; default to ``1``."""
    for key in ("YLANG_CAPTURE_EDIT_FEEDBACK", "YLANG_EDIT_FEEDBACK"):
        raw = os.environ.get(key, "").strip()
        if raw:
            return raw
    return "1"


def _read_session_payload() -> dict[str, Any]:
    """Parse optional Cursor ``sessionStart`` stdin JSON (fail soft)."""
    try:
        raw = sys.stdin.read()
    except OSError:
        return {}
    if not raw.strip():
        return {}
    try:
        data = json.loads(raw)
    except json.JSONDecodeError:
        return {}
    return data if isinstance(data, dict) else {}


def _correlation_env(payload: dict[str, Any]) -> dict[str, str]:
    """Build optional session/workspace env exports from the Cursor payload."""
    env: dict[str, str] = {}
    session_id = str(
        payload.get("session_id") or payload.get("conversation_id") or ""
    ).strip()
    if session_id:
        env["YLANG_SESSION_ID"] = session_id
    roots = payload.get("workspace_roots")
    workspace = ""
    if isinstance(roots, list) and roots:
        root = str(roots[0] or "").strip()
        if root:
            workspace = Path(root).name or root
    if not workspace:
        workspace = str(payload.get("workspace") or "").strip()
    if workspace:
        env["YLANG_WORKSPACE"] = workspace
    return env


def main() -> None:
    """Load MCP settings from ``~/.cursor/mcp.json`` and print hook env JSON."""
    payload = _read_session_payload()
    try:
        mcp_url, auth_token = _load_ylang_mcp()
        env = {
            "YLANG_MCP_URL": mcp_url,
            "YLANG_AUTH_TOKEN": auth_token,
            "YLANG_HOOK_MODEL": "auto",
            "YLANG_HOOK_TIMEOUT_SEC": _export_hook_timeout_sec(),
            "YLANG_CAPTURE_EDIT_FEEDBACK": _capture_edit_feedback_env(),
        }
        env.update(_correlation_env(payload))
        output = {"env": env}
    except Exception as exc:  # noqa: BLE001 - session should still start
        print(json.dumps({"env": {"YLANG_HOOK_ERROR": str(exc)}}), flush=True)
        return

    print(json.dumps(output), flush=True)


if __name__ == "__main__":
    main()
