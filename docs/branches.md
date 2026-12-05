# Branch ledger

Reviewed **2026-12-05** against `main`. Every feature branch is finalized there. No branch contains behavior that `main` lacks.

GitHub branches are strict ancestors of `main` (`git rev-list main..<branch>` is empty). Four local Codex worktrees still have different commit hashes. `git cherry` shows those patches are either already on `main` or an earlier draft of code that landed later in `src/ylang/core/engine.py`. Merging their trees would replay October files over the current engine, so they are recorded with `git merge -s ours`: `main`'s files stay, and the branches count as merged.

## Already contained in `main`

| Branch | Feature now on `main` |
|--------|------------------------|
| `origin/chatgpt-pro/ylang-prompt-intelligence-20260912` | Prompt-intelligence strategy and source policy |
| `origin/fix/prompt-intelligence-closure-20260913` | Fail-closed ingest, inspect-vs-execute, versioned attribution |
| `origin/codex/onprem-ci-20261026t140058z` | Offline on-prem CI controller and wheel packaging fixes |
| `origin/codex/evaluation-integrity-20261026t214216z` | Refuse unbounded paid evaluation; keep terminal evidence |
| `origin/codex/hard-budget-20261027t011711z` | Durable per-attempt reservations and settlement |
| `origin/codex/bounded-providers-20261027t153522z` | Disabled-by-default native adapters, SSE evidence, activity-route fixtures |
| `origin/codex/maintenance-approval-20261031` | Maintenance approval boundaries. No live activation |

Local checkouts with the same history and nothing left to merge:

- `codex/bounded-providers-20261027t153522z`
- `codex/evaluation-hardening-review-20261026t214216z`
- `codex/evaluation-integrity-20261026t214216z`
- `codex/evaluation-integrity-review-20261026t214216z`
- `codex/hard-budget-20261027t011711z`
- `codex/independent-ci-review-20261026t163623z`
- `codex/onprem-ci-20261026t140058z`
- `codex/qualification-20261026t125909z`
- `fix/prompt-intelligence-closure-20260913`

## Superseded drafts recorded onto `main`

| Branch | What the extra commits were | Where it lives now |
|--------|------------------------------|--------------------|
| `codex/hard-budget-engine-20261027t011711z` | Unwrap provider errors through budget wrappers. Record a reported charge breach before other response checks. | `Engine._dispatch_bounded` raises `BoundedFailure` when `charge_nanos` exceeds the quote, then `response.validate`. `_provider_error` unwraps `_BudgetAttemptError`. Test: `test_reported_breach_takes_precedence_over_other_invalid_response_fields`. |
| `codex/hard-budget-test-compat-20261027t011711z` | Same provider-error unwrap (identical patch id to the engine branch). | Same `_provider_error` helper. |
| `codex/provider-route-qa-20261027t153522z` | Pinned native requests, truncation uncertainty, liability above a breached reservation, fixture HTTP for activity routes. | `provider_adapters.py`, `provider_transport.py`, `tests/test_native_provider_routes.py`. Adapters stay off. |
| `codex/provider-transports-20261027t153522z` | Subset of the provider-route work: request identity, pinned liability, truncated HTTP bodies. | `provider_transport.py` and `tests/test_provider_adapters.py`. |

Bounded providers are still **not activated**. These merges do not set `YLANG_BOUNDED_PROVIDERS_ENABLED`.

## What not to do

Do not reset `main` onto one of these branches. Do not merge them with the default recursive strategy. Their tips predate operator skills, the 0.8.0 release, and the console help catalog.
