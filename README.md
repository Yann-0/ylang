# Ylang

**Personal AI efficiency layer** — local-first prompt improvement, template library, usage tracking, and scoped memory, exposed as an [MCP](https://modelcontextprotocol.io) server.

[![Python 3.12+](https://img.shields.io/badge/python-3.12+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

## What it does

- **Improves prompts** — Expands rough requests into structured specs; aware of Cursor modes (`agent`, `plan`, `debug`, `ask`, `multitask`)
- **OpenAI-compatible gateway** — Routes real chat traffic through Ylang's **semantic activity routing** (`route-code`, `route-search`, etc.) then a concrete LiteLLM model from the current tested policy
- **Template library** — Versioned local prompts; public catalogs refresh into candidate quarantine (promote explicitly). Live source compatibility is recorded; incompatible catalogs cannot be enabled.
- **Remembers facts** — Scoped user facts injected into improvement context
- **Tracks usage** — Every LLM call logged to SQLite with cost, latency, and explainable `routing_reason_json` (`resolution_reason`, requested alias, semantic route)
- **Optional OTLP** — Metadata-only export (`pip install 'ylang[otel]'`); off by default; prompt bodies stay local unless you opt in
- **Detects patterns** — Suggests learned templates from repeated improver usage

All data stays on your machine unless you send it to an LLM provider you configure.

## Quick start

```bash
git clone https://github.com/Yann-0/ylang.git
cd ylang              # repository root contains pyproject.toml
python3 -m venv .venv && source .venv/bin/activate
pip install -e .

export ANTHROPIC_API_KEY=sk-ant-...   # or OPENAI_API_KEY, etc.
python -m ylang
```

Add to `.cursor/mcp.json`:

```json
{
  "mcpServers": {
    "ylang": {
      "command": "python",
      "args": ["-m", "ylang"]
    }
  }
}
```

Full instructions: **[docs/installation.md](docs/installation.md)**

Published docs (GitHub Pages): **https://yann-0.github.io/ylang/**

- Configuration: https://yann-0.github.io/ylang/configuration/
- Portal: https://yann-0.github.io/ylang/portal/

Documentation builds and qualification run on stelsrv-d001. Cloud workflow
retirement and local scheduler activation require separate approval. See
[on-prem CI](docs/ci.md) and [publishing](docs/publishing.md).

## Documentation

| Guide | Description |
|-------|-------------|
| [docs/README.md](docs/README.md) | Documentation index |
| [Features](docs/features.md) | Every face, tool, catalog, client plugin, and operator command |
| [Installation](docs/installation.md) | Setup on Linux, macOS, Windows |
| [Configuration](docs/configuration.md) | Environment variables, env-file discovery, runtime vs restart, OTLP |
| [Models](docs/models.md) | Semantic routes, tested defaults, Cursor aliases, `resolution_reason` |
| [Portal](docs/portal.md) | Admin UI (`/console/*`) with screenshots of every page |
| [Architecture](docs/architecture.md) | Design, modules, data flow |
| [MCP tools](docs/mcp-tools.md) | Full API reference (17 tools) |
| [CLI](docs/cli.md) | `ylang` subcommands: usage, patterns, prompts, backup, doctor, … |
| [Prompt intelligence](docs/prompt-intelligence.md) | Discover → candidate → promote → measure |
| [Evaluation methodology](docs/evaluation-methodology.md) | Inspect vs execute; versioned attribution |
| [Client add-ons](docs/addons.md) | Cursor, Claude Code, Codex, Grok — one-page index |
| [Cursor integration](docs/cursor-integration.md) | Hooks, auto prompt improvement |
| [External clients](docs/external-clients.md) | Claude Code, Codex CLI, Grok — MCP outside Cursor |
| [Gateway](docs/gateway.md) | OpenAI HTTP face: `/v1/chat/completions`, `/v1/models`, `/usage`, `/health`; virtual `route-*` models |
| [Deployment](docs/deployment.md) | HTTP transport, systemd |
| [Development](docs/development.md) | Tests, linting, contributing |

## MCP tools (summary)

| Tool | Description |
|------|-------------|
| `improve_prompt` | Expand prompts into full specs; Cursor mode-aware |
| `save_template` / `recall_template` / `list_templates` | Local versioned template library |
| `import_public_prompts` | Refresh public catalogs into **candidate quarantine** (not auto-promoted) |
| `remember` / `recall_facts` | Scoped user facts |
| `recall_usage` / `usage_summary` | Usage history and aggregates |
| `detect_patterns` / `save_learned_template` | Learn from repeated usage |
| `search_templates` | Hybrid / semantic template search |
| `improver_analytics` | Improver funnel and polish/performance ratios |
| `template_effectiveness_report` | Accept-rate effectiveness by template |
| `optimization_suggestions` | Propose-only optimizer suggestions |
| `record_prompt_edit` | Edit-distance / polish feedback |
| `create_experiment_variant` | Create improver A/B experiment variants |

Details: [docs/mcp-tools.md](docs/mcp-tools.md)

## Architecture (one paragraph)

One shared **core engine** (`Engine` + `ModelRouter` + LiteLLM) backs two live **faces** on HTTP transport: the **MCP server** (`/mcp` or stdio) and an **OpenAI-compatible gateway** (`POST /v1/chat/completions`, `GET /v1/models`, `GET /console`, `GET /health`) on the same HTTP server when `YLANG_TRANSPORT=http`. Virtual models `route-code`, `route-search`, `route-reason`, and `route-other` trigger activity routing; any other model string passthroughs to a named provider. Business logic never lives in face handlers — they only parse, map, and serialize.

```
src/ylang/
├── core/       # Engine, routing, SQLite, memory
├── improver/   # Propose-only prompt improvement
├── library/    # Versioned templates + pattern detection
├── usage/      # Usage store and aggregates
├── gateway/    # OpenAI-compatible HTTP face
├── mcp/        # MCP server (stdio / HTTP)
└── settings.py # Typed configuration
```

## Privacy

- **Storage:** SQLite at `~/.ylang/ylang.db` (override with `YLANG_STORAGE_PATH`)
- **No Ylang cloud:** Templates, facts, and usage are never uploaded to a Ylang-operated service
- **LLM providers:** Traffic goes only to providers you configure (OpenAI, Anthropic, Ollama, etc.)

## Requirements

- Python 3.12+
- At least one LLM provider API key, or a local Ollama instance for fallback

Copy [.env.example](.env.example) for all configuration options. See **[docs/configuration.md](docs/configuration.md)** for model prioritization, routing, budget caps, and recipes.

## Development

```bash
pip install -e ".[dev]"
pytest
ruff check .
```

Build the docs site locally:

```bash
pip install -e ".[docs]"
mkdocs build --strict
mkdocs serve
```

See [CONTRIBUTING.md](CONTRIBUTING.md) and [docs/development.md](docs/development.md).

## License

[MIT](LICENSE) — Copyright (c) 2026 Yann

## Status

**v0.8.0** — operator skills and awesome-copilot skill ingest, with
quarantine-only public catalogs and skill-aware retrieval. Includes the
v0.7 prompt-intelligence pipeline and the unreleased budget, evaluation,
and on-prem CI work since v0.6.

### Shipped

- MCP server (stdio and HTTP) and OpenAI-compatible gateway (`/v1/chat/completions`, `/v1/models`, `/usage`, `/health`)
- Virtual route models (`route-code`, `route-search`, `route-reason`, `route-other`); streaming tool-call passthrough
- HTTP transport + bearer auth on `/mcp`, `/v1/*`, and `/usage` (`YLANG_AUTH_TOKEN`); `/health` unauthenticated
- Activity-based routing, fallback chain, cooldown, preference boost; **daily budget cap enforced** when `YLANG_DAILY_BUDGET_USD` is set
- CLI learning loop (`ylang patterns suggest` / `apply`, `ylang prompts`, `ylang usage digest` / `dashboard`)
- Local digest via CLI/cron; optional `notify-send` when `usage_digest_enabled` and a display are available

### Planned

- Auto-evaluation loop — propose-only optimization/experiment surfaces; no automatic outcome-driven apply
- Pattern-learning maturity — manual suggest/apply today; fuller automation pending
- Email digest delivery (desktop notify is local-only)
