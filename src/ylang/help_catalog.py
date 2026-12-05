"""Single feature catalog for CLI help and the console Help page."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class HelpItem:
    """One documented capability."""

    name: str
    summary: str


@dataclass(frozen=True, slots=True)
class HelpSection:
    """A group of related capabilities."""

    title: str
    items: tuple[HelpItem, ...]


FEATURE_CATALOG: tuple[HelpSection, ...] = (
    HelpSection(
        "What Ylang is",
        (
            HelpItem(
                "Local control plane",
                "MCP server, OpenAI-compatible gateway, browser console, and CLI share one SQLite database. Ylang does not replace Claude, Codex, Grok, or Cursor models.",
            ),
            HelpItem(
                "Trust rule",
                "Public prompt catalogs refresh into quarantine. A human promotes them. Operator-owned skills can auto-apply only after the first promote.",
            ),
        ),
    ),
    HelpSection(
        "MCP tools",
        (
            HelpItem("improve_prompt", "Turn a rough request into a structured spec. Propose-only; it does not edit files."),
            HelpItem("save_template / recall_template / list_templates", "Versioned local template library."),
            HelpItem("search_templates", "Find templates by text. Retrieval prefers linked skills, then accept-rate."),
            HelpItem("import_public_prompts", "Refresh an allowlisted catalog into candidate quarantine. Does not auto-promote."),
            HelpItem("remember / recall_facts", "Scoped facts injected into improvement context."),
            HelpItem("recall_usage / usage_summary", "History and aggregates for cost, latency, and activity."),
            HelpItem("detect_patterns / save_learned_template", "Suggest templates from repeated usage. Apply is explicit."),
            HelpItem("improver_analytics / template_effectiveness_report", "Funnel, polish ratio, and accept-rate by template."),
            HelpItem("optimization_suggestions", "Propose-only settings and template suggestions."),
            HelpItem("record_prompt_edit", "Edit-distance feedback after a user keeps or changes a prompt."),
            HelpItem("create_experiment_variant", "Create an improver A/B variant. Outcomes stay observational until you run a bounded evaluation."),
        ),
    ),
    HelpSection(
        "Faces",
        (
            HelpItem("MCP", "stdio, or HTTP POST /mcp with bearer auth."),
            HelpItem("Gateway", "POST /v1/chat/completions, GET /v1/models, GET /health. Virtual models: route-code, route-search, route-reason, route-other."),
            HelpItem(
                "Console",
                "http://127.0.0.1:8787/console — Today, Quality, Routing, Control (Operator Hub), Overview, Usage, Improver, Templates, Candidates, Sources, Facts, Patterns, Proposals, Privacy, Parameters, Data, Advisor, Ops, Help. Experiments and Feedback appear when their flags are on.",
            ),
            HelpItem("CLI", "ylang help, usage, patterns, prompts, backup, export, import, doctor, purge-traces, init."),
        ),
    ),
    HelpSection(
        "Prompt knowledge base",
        (
            HelpItem("prompts-chat / fabric-patterns", "Allowlisted public sources. Scheduled refresh stays in quarantine."),
            HelpItem("github-awesome-copilot", "Imports skills/**/SKILL.md into quarantine. Does not grant tools."),
            HelpItem("operator-local-skills", "Your SKILL.md directory. New files wait for one promote; later edits can auto-apply."),
            HelpItem("ylang prompts drift", "Shows promoted items whose upstream copy changed, and new operator files not yet linked."),
            HelpItem("Retrieval", "Improver context injects at most two linked skills. Archived templates stay out."),
        ),
    ),
    HelpSection(
        "Models and money",
        (
            HelpItem("Activity routes", "code, search, reason, improve, other. Aliases are compatibility mappings, not identity."),
            HelpItem("Local improve", "Put ollama/… first in YLANG_MODELS_IMPROVE. Local Ollama skips the paid-adapter gate."),
            HelpItem("Bounded providers", "Anthropic, OpenAI, and Mistral adapters exist and stay off until YLANG_BOUNDED_PROVIDERS_ENABLED and a current tariff."),
            HelpItem("Budget", "YLANG_DAILY_BUDGET_USD filters routing. Hard reservations are a separate ledger and do not turn providers on."),
        ),
    ),
    HelpSection(
        "Clients",
        (
            HelpItem("Cursor", "~/.cursor/mcp.json plus hooks. ylang-off skips one improvement. Do not point first-party Grok at the private gateway."),
            HelpItem("Claude Code", "deploy/claude-plugin — MCP plus skills/ylang/SKILL.md. Install with claude plugin install."),
            HelpItem("Codex", "deploy/codex-plugin and .agents/plugins/marketplace.json. Paste YLANG_AUTH_TOKEN when asked for the API key."),
            HelpItem("Grok", "deploy/grok-plugin. Keep the model API on https://api.x.ai/v1. The skill is also /ylang."),
            HelpItem("This host", "deploy/install-local-clients.sh symlinks those plugins into the user home. It does not install the vendor CLIs."),
        ),
    ),
    HelpSection(
        "Operate",
        (
            HelpItem("Health", "GET /health is unauthenticated and returns version."),
            HelpItem("Auth", "Bearer YLANG_AUTH_TOKEN on /mcp, /v1/*, /usage, and the console. /health is open."),
            HelpItem("Service", "systemd ylang.service. Code and ylang.env changes need sudo systemctl restart ylang."),
            HelpItem("Prompt refresh", "ylang-prompts-refresh.timer runs ylang prompts refresh --all for enabled sources."),
            HelpItem("Doctor", "ylang doctor checks storage, keys, Ollama, and whether the running version matches the package."),
            HelpItem("Branches", "Every feature branch is finalized on main. See docs/branches.md. Do not merge the old Codex tips with a normal merge."),
        ),
    ),
)


def render_cli_help() -> str:
    """Plain-text help for ``ylang help`` and ``ylang --help``."""
    lines = [
        "Ylang — local AI efficiency layer",
        "",
        "Usage:",
        "  ylang                  Start the MCP server (stdio or HTTP)",
        "  ylang help             Show this catalog",
        "  ylang <command> -h     Help for one command",
        "",
        "Commands: usage, patterns, prompts, backup, export, import,",
        "          doctor, purge-traces, init",
        "",
    ]
    for section in FEATURE_CATALOG:
        lines.append(section.title)
        lines.append("-" * len(section.title))
        for item in section.items:
            lines.append(f"  {item.name}")
            lines.append(f"    {item.summary}")
        lines.append("")
    lines.append("Docs: docs/features.md and https://github.com/Yann-0/ylang")
    lines.append("Console: http://127.0.0.1:8787/console/help")
    return "\n".join(lines)
