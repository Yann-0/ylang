#!/usr/bin/env bash
# Install Ylang client plugins and skills for this host.
# Claude Code, Codex, and Grok CLIs are optional; configs are written either way.
# The auth token is read from ylang.env and is never printed.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
ENV_FILE="${YLANG_ENV_FILE:-/srv/ylang/ylang.env}"
HOME_DIR="${HOME:?}"

if [[ ! -r "${ENV_FILE}" ]]; then
  echo "ylang env not readable: ${ENV_FILE}" >&2
  exit 1
fi

token="$(grep -m1 '^YLANG_AUTH_TOKEN=' "${ENV_FILE}" | cut -d= -f2-)"
if [[ -z "${token}" ]]; then
  echo "YLANG_AUTH_TOKEN missing in ${ENV_FILE}" >&2
  exit 1
fi

install -d -m 700 \
  "${HOME_DIR}/.claude/plugins" \
  "${HOME_DIR}/.codex/plugins" \
  "${HOME_DIR}/.grok/plugins" \
  "${HOME_DIR}/.grok/skills" \
  "${HOME_DIR}/.agents/skills" \
  "${HOME_DIR}/.agents/plugins" \
  "${HOME_DIR}/.config/ylang"

ln -sfn "${ROOT}/deploy/claude-plugin" "${HOME_DIR}/.claude/plugins/ylang"
ln -sfn "${ROOT}/deploy/codex-plugin" "${HOME_DIR}/.codex/plugins/ylang"
ln -sfn "${ROOT}/deploy/grok-plugin" "${HOME_DIR}/.grok/plugins/ylang"
ln -sfn "${ROOT}/deploy/codex-plugin/skills/ylang" "${HOME_DIR}/.agents/skills/ylang"
ln -sfn "${ROOT}/deploy/grok-plugin/skills/ylang" "${HOME_DIR}/.grok/skills/ylang"

umask 077
cat > "${HOME_DIR}/.config/ylang/client-env.sh" <<'EOF'
# Export only the Ylang MCP token for Claude Code, Codex, and Grok.
# Installed by deploy/install-local-clients.sh. Do not source the full ylang.env.
if [[ -r /srv/ylang/ylang.env ]]; then
  YLANG_AUTH_TOKEN="$(grep -m1 '^YLANG_AUTH_TOKEN=' /srv/ylang/ylang.env | cut -d= -f2-)"
  export YLANG_AUTH_TOKEN
fi
EOF

python3 - "${HOME_DIR}/.claude.json" "${token}" <<'PY'
import json, sys
from pathlib import Path
path, token = Path(sys.argv[1]), sys.argv[2]
data = {}
if path.is_file():
    data = json.loads(path.read_text(encoding="utf-8"))
servers = data.setdefault("mcpServers", {})
servers["ylang"] = {
    "type": "http",
    "url": "http://127.0.0.1:8787/mcp",
    "headers": {"Authorization": f"Bearer {token}"},
}
path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
path.chmod(0o600)
PY

cat > "${HOME_DIR}/.codex/config.toml" <<'EOF'
# Ylang MCP. Token comes from YLANG_AUTH_TOKEN (see ~/.config/ylang/client-env.sh).
# Do not set openai_base_url here; Codex keeps its own model API.

[mcp_servers.ylang]
url = "http://127.0.0.1:8787/mcp"
bearer_token_env_var = "YLANG_AUTH_TOKEN"
enabled = true
required = true

[plugins."ylang@ylang"]
enabled = true
EOF

cat > "${HOME_DIR}/.agents/plugins/marketplace.json" <<EOF
{
  "name": "ylang",
  "plugins": [
    {
      "name": "ylang",
      "source": {
        "source": "local",
        "path": "${ROOT}/deploy/codex-plugin"
      },
      "policy": {
        "installation": "AVAILABLE",
        "authentication": "ON_INSTALL"
      },
      "category": "Productivity"
    }
  ]
}
EOF

cat > "${HOME_DIR}/.grok/config.toml" <<EOF
# Ylang MCP. \${YLANG_AUTH_TOKEN} expands when Grok loads this file.
# Do not point GROK_BASE_URL at Ylang.

[mcp_servers.ylang]
url = "http://127.0.0.1:8787/mcp"
headers = { Authorization = "Bearer \${YLANG_AUTH_TOKEN}" }
enabled = true

[plugins]
paths = ["${ROOT}/deploy/grok-plugin"]
EOF

snippet='[ -f "$HOME/.config/ylang/client-env.sh" ] && . "$HOME/.config/ylang/client-env.sh"'
for rc in "${HOME_DIR}/.bashrc" "${HOME_DIR}/.profile"; do
  if [[ -f "${rc}" ]] && ! grep -q 'client-env.sh' "${rc}"; then
    printf '\n# Ylang MCP token for local Claude, Codex, and Grok clients\n%s\n' "${snippet}" >> "${rc}"
  fi
done
if [[ ! -f "${HOME_DIR}/.zshrc" ]]; then
  printf '# Ylang MCP token for local Claude, Codex, and Grok clients\n%s\n' "${snippet}" > "${HOME_DIR}/.zshrc"
elif ! grep -q 'client-env.sh' "${HOME_DIR}/.zshrc"; then
  printf '\n# Ylang MCP token for local Claude, Codex, and Grok clients\n%s\n' "${snippet}" >> "${HOME_DIR}/.zshrc"
fi

echo "Installed Ylang client plugins under ${HOME_DIR} (token not printed)."
echo "CLIs: claude=$(command -v claude || echo missing) codex=$(command -v codex || echo missing) grok=$(command -v grok || echo missing)"
