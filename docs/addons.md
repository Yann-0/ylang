# Client add-ons (Cursor, Claude, Codex, Grok)

Ylang ships **four optional client packages** plus one host installer. Each client keeps its **own model backend** (Cursor, Anthropic, OpenAI/xAI, and so on). Ylang adds MCP tools (`improve_prompt`, templates, facts, usage, …) over HTTP or stdio — it does not replace the host model.

## Quick install (this machine)

From the repository root, on the same host as the HTTP service:

```bash
chmod +x deploy/install-local-clients.sh
deploy/install-local-clients.sh
```

The script symlinks plugins, writes MCP config, and sources `YLANG_AUTH_TOKEN` into shell rc files via `~/.config/ylang/client-env.sh`. It does **not** install vendor CLIs or print your token.

Requirements:

```bash
curl -sS http://127.0.0.1:8787/health
```

| Item | Value |
|------|-------|
| MCP URL (localhost) | `http://127.0.0.1:8787/mcp` |
| Auth | `Authorization: Bearer <YLANG_AUTH_TOKEN>` |
| Optional gateway | `http://127.0.0.1:8787/v1` — usually **not** the default for Grok or first-party cloud agents |

---

## Cursor

| Piece | Location |
|-------|----------|
| Guide | [cursor-integration.md](cursor-integration.md) |
| MCP config | Project `.cursor/mcp.json` or `~/.cursor/mcp.json` |
| Auto-improve hooks | [`deploy/cursor/hooks/`](../deploy/cursor/hooks/) and [`hooks.json`](../deploy/cursor/hooks.json) |
| Rules template | [`deploy/cursor/ylang-auto-improve.mdc`](../deploy/cursor/ylang-auto-improve.mdc) |

Cursor is the only client with **global hooks** that can rewrite prompts before the agent runs. MCP can be stdio (dev) or HTTP (shared service).

---

## Claude Code

| Piece | Location |
|-------|----------|
| Plugin bundle | [`deploy/claude-plugin/`](../deploy/claude-plugin/) |
| MCP manifest | `deploy/claude-plugin/.mcp.json` |
| Skill | `deploy/claude-plugin/skills/ylang/SKILL.md` |

```bash
export YLANG_AUTH_TOKEN='…'   # same as ylang.env
claude plugin install deploy/claude-plugin
```

`install-local-clients.sh` symlinks the plugin into `~/.claude/plugins/ylang` and merges MCP into `~/.claude.json`.

---

## Codex (OpenAI Codex CLI / ChatGPT agents)

| Piece | Location |
|-------|----------|
| Plugin | [`deploy/codex-plugin/`](../deploy/codex-plugin/) |
| User marketplace | [`../.agents/plugins/marketplace.json`](../.agents/plugins/marketplace.json) |
| Skill | `deploy/codex-plugin/skills/ylang/SKILL.md` |

```bash
codex plugin marketplace add .agents/plugins
codex plugin install ylang
```

`install-local-clients.sh` writes `~/.codex/config.toml` (bearer via env var) and symlinks `~/.codex/plugins/ylang`.

---

## Grok (xAI CLI / bot)

| Piece | Location |
|-------|----------|
| Plugin | [`deploy/grok-plugin/`](../deploy/grok-plugin/) |
| Skill | `deploy/grok-plugin/skills/ylang/SKILL.md` |

```bash
grok plugin install deploy/grok-plugin
grok plugin enable ylang
```

`install-local-clients.sh` configures `~/.grok/config.toml` and symlinks `~/.grok/plugins/ylang`.

---

## What each layer does

| Layer | Cursor | Claude Code | Codex | Grok |
|-------|--------|-------------|-------|------|
| Model | Cursor-hosted / your endpoint | Anthropic | OpenAI / Codex | xAI Grok |
| Ylang MCP tools | Yes | Yes | Yes | Yes |
| Auto-improve hooks | Optional (`deploy/cursor/hooks`) | No | No | No |
| Route all chat via Ylang `/v1` | Optional custom endpoint | Unusual | Optional | Usually wrong |

**Default for all four:** connect MCP only; call `improve_prompt` and related tools when you want Ylang in the loop.

More detail per vendor: [external-clients.md](external-clients.md). Tool reference: [mcp-tools.md](mcp-tools.md).