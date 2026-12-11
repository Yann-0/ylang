# Ylang documentation

Ylang is a **local-first personal AI efficiency layer**: an [MCP](https://modelcontextprotocol.io) server plus an OpenAI-compatible HTTP gateway that improves prompts, manages a template library, tracks LLM usage, and remembers user facts — all backed by a single SQLite database.

## Quick links

| Document | Description |
|----------|-------------|
| [Installation](installation.md) | Virtualenv, editable install, first run |
| [Features](features.md) | Every face, tool, catalog, client plugin, and operator command |
| [Branch ledger](branches.md) | Every GitHub and local branch, and where its feature lives on `main` |
| [Agent review 2026-12-05](reviews/2026-12-05-agent-review.md) | Specialist findings and the do-now fixes |
| [Configuration](configuration.md) | Complete env/runtime catalog, authority order, privacy, OTLP |
| [Portal](portal.md) | Admin UI — every `/console` page with screenshots |
| [Models](models.md) | Activity buckets, tested defaults, Cursor aliases, `resolution_reason` / `alias_source` |
| [Architecture](architecture.md) | Module layout, data flow, `ModelResolution`, telemetry |
| [MCP tools reference](mcp-tools.md) | Every tool: parameters, responses, examples |
| [CLI](cli.md) | `ylang` subcommands: usage, patterns, prompts, backup, export, import, doctor, purge-traces, init |
| [Prompt intelligence](prompt-intelligence.md) | Allowlisted sources, candidates, promotion, trust boundary |
| [Evaluation methodology](evaluation-methodology.md) | Inspect vs execute; versioned attribution |
| [Client add-ons](addons.md) | Cursor, Claude Code, Codex, Grok — packages and `install-local-clients.sh` |
| [Cursor integration](cursor-integration.md) | Hooks, rules, auto prompt improvement, per-message `ylang-off` bypass |
| [External clients](external-clients.md) | Claude Code, Codex CLI, Grok CLI/bot — MCP HTTP wiring |
| [Console](console.md) | Short alias → [Portal](portal.md) |
| [Publishing](publishing.md) | GitHub Pages (https://yann-0.github.io/ylang/) |
| [Gateway](gateway.md) | OpenAI-compatible HTTP face: `/v1/chat/completions`, `/v1/models`, `/console`, `/health`; virtual `route-*` models; bearer auth; Cursor custom-endpoint setup |
| [Deployment](deployment.md) | HTTP transport, systemd, production setup |
| [Development](development.md) | Tests, linting, scripts, project layout |
| [Database schema](database-schema.md) | SQLite tables and relationships |
| [Quality charter](quality-charter.md) | Soft limits, principles, config authority |
| [Quality loop](quality-loop.md) | Before/after metrics per improvement wave |
| [Prompt intelligence closure 2026-09-13](finalization/2026-09-13/README.md) | Live sources, fail-closed ingest, inspect vs execute |

## Internal / historical

| Document | Description |
|----------|-------------|
| [CHANGELOG](https://github.com/Yann-0/ylang/blob/main/CHANGELOG.md) | Version history |
| [Dead code audit](dead-code.md) | Unused exports and stub seams (**historical** audit; see architecture for current) |
| [Audit and roadmap](audit-and-roadmap.md) | **Historical** snapshot (2026-06-30) — superseded by current code |
| [Open backlog](backlog.md) | Active backlog items (not yet shipped) |
| [Backlog shipped](backlog-shipped.md) | Completed backlog items |

## Status

### Shipped

- MCP server (stdio and HTTP `/mcp`)
- OpenAI-compatible gateway on HTTP transport — `POST /v1/chat/completions`, `GET /v1/models`, `GET /console`, `GET /health`
- **Full admin portal** at `/console/login` — Today / Quality / Routing / Control hubs, template studio, Parameters, data browser, AI advisor, import/export/restore
- Virtual route models: `route-code`, `route-search`, `route-reason`, `route-other`
- Bearer auth on `/mcp`, `/v1/*`, and `/usage`; session cookie for console; `GET /health` unauthenticated
- Activity-based routing, fallback chain, provider cooldown, usage-based preference boost
- Explainable `ModelResolution` on every completion (`resolution_reason`, requested alias, semantic route)
- Optional OTLP metadata export (`YLANG_OTEL_*`, disabled by default; `pip install 'ylang[otel]'`)
- **Daily budget cap enforced at runtime** when `YLANG_DAILY_BUDGET_USD` is set
- Propose-only improver, template library, usage logging, facts, pattern detect/suggest/apply
- Prompt intelligence (allowlisted sources → candidate quarantine → explicit promote)
- Experiment framework with console outcomes view

### Planned

- Governed auto-apply from experiment/analytics winners (still propose-only today)
- Email (remote) digest delivery — local CLI/cron + `notify-send` shipped

Not in scope: hosted team features, prompt marketplace, auto-promotion of internet prompts.
