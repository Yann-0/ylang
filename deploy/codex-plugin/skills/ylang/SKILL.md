---
name: ylang
description: Use the local Ylang MCP server to improve prompts, search templates, recall facts, and summarize usage. Do not route Codex completions through Ylang.
---

# Ylang (local MCP)

Use Ylang when the user wants stronger prompts, reusable templates, remembered project facts, or spend/usage visibility. Ylang runs as a LAN-first HTTP MCP server. Codex keeps its own model; Ylang adds tools only.

## When to call which tool

| Tool | Use when |
|------|----------|
| `improve_prompt` | Before non-trivial coding, review, debug, or planning work — turn a rough user message into a clear spec (goal, deliverables, constraints, test plan). |
| `search_templates` | The task resembles a known pattern (review, tests, refactors, docs) and a stored template might help shape the answer. |
| `recall_facts` | You need durable project context (stack, conventions, paths) the user or operator stored in Ylang memory. |
| `usage_summary` | The user asks about cost, model routing, or recent Ylang activity. |

Do not call Ylang tools on every trivial one-liner.

## Catalog and safety

- Public catalog text stays quarantined until an operator runs `ylang prompts candidates promote`. Quarantined content may appear as reference hints inside `improve_prompt`. It does not auto-enable tools or change Codex permissions.
- Imported prompts never grant tools. Only this plugin's MCP server (`ylang` at `http://127.0.0.1:8787/mcp`) exposes Ylang tools.
- Do not set `openai_base_url` to Ylang unless the user explicitly wants Codex completions routed through the local gateway.

## Prerequisites

- Ylang HTTP service reachable at `http://127.0.0.1:8787`.
- When Codex asks for the plugin API key, supply `YLANG_AUTH_TOKEN` (the same value as the Ylang service). The token is not stored in this plugin.
