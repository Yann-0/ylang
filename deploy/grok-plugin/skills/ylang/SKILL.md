---
name: ylang
description: Use the local Ylang MCP server to improve prompts, search templates, recall facts, and summarize usage. Keep Grok's model API on xAI.
when-to-use: improve a prompt, search Ylang templates, recall project facts, check Ylang usage
---

# Ylang (local MCP)

Use Ylang when the user wants stronger prompts, reusable templates, remembered project facts, or spend/usage visibility. Ylang runs as a LAN-first HTTP MCP server. Grok keeps its own model; Ylang adds tools only.

## When to call which tool

| Tool | Use when |
|------|----------|
| `improve_prompt` | Before non-trivial coding, review, debug, or planning work — turn a rough user message into a clear spec (goal, deliverables, constraints, test plan). |
| `search_templates` | The task resembles a known pattern (review, tests, refactors, docs) and a stored template might help shape the answer. |
| `recall_facts` | You need durable project context (stack, conventions, paths) the user or operator stored in Ylang memory. |
| `usage_summary` | The user asks about cost, model routing, or recent Ylang activity. |

Do not call Ylang tools on every trivial one-liner. This skill is also available as `/ylang`.

## Catalog and safety

- Public catalog text stays quarantined until an operator runs `ylang prompts candidates promote`. Quarantined content may appear as reference hints inside `improve_prompt`. It does not auto-enable tools or change Grok permissions.
- Imported prompts never grant tools. Only this plugin's MCP server (`ylang` at `http://127.0.0.1:8787/mcp`) exposes Ylang tools.
- Do not set `GROK_BASE_URL` or the xAI base URL to Ylang. That replaces the Grok model API. Keep completions on `https://api.x.ai/v1`.

## Prerequisites

- Ylang HTTP service reachable at `http://127.0.0.1:8787`.
- `YLANG_AUTH_TOKEN` set in the environment Grok inherits. The plugin `.mcp.json` references `Bearer ${YLANG_AUTH_TOKEN}`. No token is stored in the plugin.
