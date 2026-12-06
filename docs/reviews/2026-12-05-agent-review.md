# Agent review — 2026-12-05

Six specialists reviewed Ylang read-only. The coordinator applied only do-now fixes. Innovation items stay later. Bounded providers stay off.

## Status

`main` already contained every feature branch. The service reported `0.8.0` and `/health` ok. Schema migrations 1–18 are applied. Integrity check is ok. Four promoted skills have matching provenance.

## Do-now, now fixed

| Source | Finding | Change |
|--------|---------|--------|
| Security | Login `next` could redirect off-site | `safe_console_next` allows only a same-origin path |
| Security | `OPENAI_API_KEY` was a full Ylang bearer | Accepted only when `YLANG_TRUST_OPENAI_KEY_AS_BEARER` is true |
| UI | `docs/features.md` console paths omitted `/console` | Paths corrected |
| UI | Help catalog omitted most console pages | Catalog lists the nav pages, including Operator Hub as Control |
| UI | Empty states said Settings | Labels say Parameters |
| Data | Operator-local success left the source `unverified` | Successful local refresh sets `eligible` |
| Data | Portal still said awesome-copilot cannot be enabled | Portal text matches skill ingest |
| Performance | Hook log timed out at 15s while improver budget is 18s | Hook default is 45s; this host's `YLANG_HOOK_TIMEOUT_SEC` is 45 |

## Later

- Security: rate-limit default, console CSRF, systemd sandbox on the main unit and the refresh timer, manual CSV URL allowlist, stop writing the bearer into `~/.claude.json`.
- Performance: cap reference retrieval before scoring the full template list; reuse effectiveness for the blocklist.
- UI: Control vs Operator Hub subtitle, Sources/Candidates titles, Patterns and Proposals empty states, architecture nav docs.
- Data: both the operator review skill and `copilot-review` can match a review prompt. That is ranking, not a bad row.
- Innovation: BL-010 evidence, remote digest, drift-first console flow, backlog date refresh, doctor hints for plugins and old branches. No bounded-provider activation and no bulk promote.
- Change management: after this deploy, restart the service, sync `~/.cursor/hooks/` if the copy is older than the repo, and start a new Cursor chat. External CLI install stays optional.

## Acceptance

- `tests/test_safe_console_next.py`
- `tests/test_prompt_kb_gaps.py::test_operator_new_file_stays_candidate_until_promote`
- `tests/test_help_catalog.py`
- `tests/test_library_retrieval.py::test_lead_word_outranks_a_later_test_mention`

`sudo systemctl restart ylang` is required before `/console/help` and login behavior match this commit.

## Second pass

Closed after the restart:

- `deploy/install-local-clients.sh` writes `Bearer ${YLANG_AUTH_TOKEN}` into `~/.claude.json`. This host's file was rewritten and no longer contains the token.
- Libraries larger than 25 templates are scored from an FTS shortlist of 20 plus provenance-linked skills. A linked skill still ranks when it is outside the FTS hits.
- Control's subtitle says Operator Hub. Sources and Candidates use those nav words. Empty Patterns and Proposals use the shared empty state.
- `docs/backlog.md` is dated 2026-12-05 / v0.8.0. `docs/architecture.md` lists the current console nav. The installed hook default is already 45s.

## Third pass (2026-12-06)

After low-risk bulk promote, unused Tier A catalog templates (`prompts-chat`,
`fabric-patterns`, `github-awesome-copilot`) no longer enter default improver
injection until they have lifetime usage or accept-rate samples; linked skills
and `search_templates` are unchanged. Build/qualify/deploy wording in
`docs/ci.md` and `docs/deployment.md` states that GitHub stores source only and
on-prem `scripts/onprem_ci.py` runs ruff, pyright, pytest, and mkdocs.

## Still open

- Console CSRF and `SameSite`.
- A non-zero default rate limit, and tighter systemd sandbox flags on `ylang.service` and the refresh timer.
- A host allowlist for manual CSV import.
- Remote email digest, full aiosqlite, and improver SLO evidence (BL-010).
- When both the operator review skill and `copilot-review` match, the operator skill can rank first. That is intended overlap, not a bad row.

Restart again after this pass so the console label changes load. Retrieval and the install script do not need a restart to be used by the next CLI or hook process, because they are read from the checkout.
