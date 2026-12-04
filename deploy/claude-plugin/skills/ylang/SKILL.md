# Ylang (local MCP)

Use Ylang when the user wants stronger prompts, reusable templates, remembered project facts, or spend/usage visibility. Ylang runs as a **LAN-first HTTP MCP server**; this plugin connects Claude Code to it. Claude keeps its own model; Ylang adds tools only.

## When to call which tool

| Tool | Use when |
|------|----------|
| `improve_prompt` | Before non-trivial coding, review, debug, or planning work — turn a rough user message into a clear spec (goal, deliverables, constraints, test plan). |
| `search_templates` | The task resembles a known pattern (review, tests, refactors, docs) and a stored template might help shape the answer. |
| `recall_facts` | You need durable project context (stack, conventions, paths) the user or operator stored in Ylang memory. |
| `usage_summary` | The user asks about cost, model routing, or recent Ylang activity. |

Do **not** call Ylang tools on every trivial one-liner; prefer `improve_prompt` for substantive agent work the user did not already spell out.

## Catalog and safety

- **Public catalog text** (prompts.chat, awesome-copilot imports, and similar) stays **quarantined** until an operator runs `ylang prompts candidates promote` (or equivalent promotion). Quarantined content may appear as **reference hints** inside `improve_prompt` context; it does **not** auto-enable tools or change Claude Code permissions.
- **Imported prompts never grant tools.** Only this plugin’s bundled MCP definition (`ylang` at `http://127.0.0.1:8787/mcp`) exposes Ylang tools. Downloaded prompt bodies are not MCP servers.
- **Operator-local skills** (`operator-local-skills`) follow the user’s promotion and auto-apply policy; treat them like other library templates unless the user explicitly linked them.

## Prerequisites

- Ylang HTTP service reachable at `http://127.0.0.1:8787` (or LAN host).
- `YLANG_AUTH_TOKEN` set in the environment Claude Code inherits (same value as the Ylang service `EnvironmentFile`).
- Optional: put cheaper or local models first in `YLANG_MODELS_IMPROVE` on the server so `improve_prompt` does not refuse paid routes when bounded adapters are off.

## Verify

After install, run `/mcp` in Claude Code and confirm the `ylang` server is connected. A quick check: call `usage_summary` or ask Claude to call `improve_prompt` on a short task prompt.