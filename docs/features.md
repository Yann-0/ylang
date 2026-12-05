# Ylang features

Ylang is a local-first control plane for prompt improvement, a template and skill library, usage, and scoped facts. One SQLite database backs four faces: MCP, an OpenAI-compatible gateway, the browser console, and the CLI.

Claude, Codex, Grok, and Cursor keep their own models. Ylang adds tools and a knowledge base. It does not host a team workspace or a public prompt marketplace.

The same catalog is available as `ylang help` and at `http://127.0.0.1:8787/console/help`.

## Faces

| Face | Entry | Role |
|------|--------|------|
| MCP | `python -m ylang` or `POST /mcp` | 17 tools for improve, templates, facts, usage, patterns |
| Gateway | `POST /v1/chat/completions`, `GET /v1/models` | Activity routes `route-code`, `route-search`, `route-reason`, `route-other` |
| Console | `http://127.0.0.1:8787/console` | Operator UI: hubs, templates, candidates, parameters, ops |
| CLI | `ylang <command>` | usage, patterns, prompts, backup, export, import, doctor, purge-traces, init |

`GET /health` needs no token and returns the package version. Every other HTTP face uses `Authorization: Bearer <YLANG_AUTH_TOKEN>`.

Details: [MCP tools](mcp-tools.md), [gateway](gateway.md), [portal](portal.md), [CLI](cli.md).

## MCP tools

| Tool | What it does |
|------|----------------|
| `improve_prompt` | Expand a rough request into a spec. Propose-only; it does not edit files. |
| `save_template`, `recall_template`, `list_templates` | Versioned local templates. |
| `search_templates` | Text search. Linked skills rank above archived templates. |
| `import_public_prompts` | Refresh an allowlisted catalog into quarantine. |
| `remember`, `recall_facts` | Scoped facts used as improver context. |
| `recall_usage`, `usage_summary` | Cost, latency, and activity. |
| `detect_patterns`, `save_learned_template` | Learn from repeated use. Saving is explicit. |
| `improver_analytics`, `template_effectiveness_report` | Funnel, polish ratio, accept-rate. |
| `optimization_suggestions` | Propose-only settings and template changes. |
| `record_prompt_edit` | Edit-distance after the user keeps or changes a prompt. |
| `create_experiment_variant` | Improver A/B variant. Does not auto-apply a winner. |

## Prompt knowledge base

Refresh automatically. Trust manually.

| Source | What lands | Promotion |
|--------|------------|-----------|
| `prompts-chat` | CC0 prompt CSV | Quarantine until `ylang prompts candidates promote` or explicit `promote-bulk` (low risk) |
| `fabric-patterns` | Fabric `system.md` patterns | Quarantine; bulk promote is low-risk only |
| `github-awesome-copilot` | `skills/**/SKILL.md` | Quarantine. No tool grants. High-risk stays quarantined. |
| `operator-local-skills` | Your `SKILL.md` / `*.prompt.md` directory | First file needs a promote. Later edits can auto-apply. |

Related commands: `ylang prompts sources`, `refresh`, `candidates`, `candidates promote-bulk`, `drift`, `metrics`. Refresh never auto-promotes.

The improver injects at most two linked skills. A fast-path timeout still prefers those skills over one oversized learned template.

Guide: [prompt intelligence](prompt-intelligence.md).

## Models and money

Activity buckets are `code`, `search`, `reason`, `improve`, and `other`. Aliases map old slugs onto the current policy. They are not claims that two model names are the same model.

Local Ollama models (`ollama/…`, not a cloud tag) skip the paid-adapter gate. Put `ollama/qwen-coder-14b` first in `YLANG_MODELS_IMPROVE` when bounded providers are off.

`YLANG_BOUNDED_PROVIDERS_ENABLED` defaults to false. Anthropic, OpenAI, and Mistral adapters exist and refuse traffic until that flag and a current tariff are set. `YLANG_DAILY_BUDGET_USD` only filters routing candidates.

Guides: [models](models.md), [bounded providers](bounded-providers.md), [configuration](configuration.md).

## Clients

| Client | Package | Install |
|--------|---------|---------|
| Cursor | `~/.cursor/mcp.json` and hooks | [Cursor integration](cursor-integration.md). `ylang-off` skips one prompt. |
| Claude Code | [`deploy/claude-plugin`](../deploy/claude-plugin/) | `claude plugin install` |
| Codex / ChatGPT | [`deploy/codex-plugin`](../deploy/codex-plugin/) | `codex plugin marketplace add` |
| Grok | [`deploy/grok-plugin`](../deploy/grok-plugin/) | `grok plugin install` |

Each package is an MCP connection plus a `skills/ylang/SKILL.md`. Tokens stay in `YLANG_AUTH_TOKEN`. Do not point Grok or Cursor first-party models at the private `/v1` gateway.

On the Ylang host, `deploy/install-local-clients.sh` symlinks those plugins into the user home. It does not install the vendor CLIs.

Guide: [external clients](external-clients.md).

## Console map

| Page | Path |
|------|------|
| Today, Quality, Routing, Control | `/console/today`, `/console/quality`, `/console/routing`, `/console/control` |
| Overview, Usage, Improver | `/console`, `/console/usage`, `/console/improver` |
| Templates, Candidates, Sources | `/console/templates`, `/console/candidates`, `/console/sources` |
| Facts, Patterns, Proposals | `/console/facts`, `/console/patterns`, `/console/proposals` |
| Privacy, Parameters, Data, Advisor, Ops | `/console/privacy`, `/console/settings`, `/console/data`, `/console/advisor`, `/console/ops` |
| Help | `/console/help` |

Experiments and Feedback appear in the nav only when their flags are on. Setup stays in the primary nav until the first-run checklist is complete.

Guide: [portal](portal.md).

## Operations

| Task | Command or unit |
|------|-----------------|
| Health | `curl -sS http://127.0.0.1:8787/health` |
| Environment check | `ylang doctor` |
| Backup | `ylang backup --output FILE` |
| Export / import templates and facts | `ylang export`, `ylang import` |
| Drop old prompt bodies | `ylang purge-traces --older-than-days 30` |
| Usage digest | `ylang usage digest --last-days 7` |
| Weekly catalog refresh | `ylang-prompts-refresh.timer` |
| Apply code or env changes | `sudo systemctl restart ylang` |

Guide: [deployment](deployment.md).

Branch history and the superseded Codex drafts are listed in [branches.md](branches.md).
