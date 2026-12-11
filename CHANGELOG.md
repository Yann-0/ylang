# Changelog

All notable changes to this project are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added

- **Console sidebar** — left-grouped nav (Today, Library, Work, System), `docs/addons.md` for Cursor/Claude/Codex/Grok client packages; portal docs updated for the new IA (regenerate console screenshots after `systemctl restart ylang`).
- **Bulk-public retrieval gate** — unused `prompts-chat` / `fabric-patterns` / `github-awesome-copilot` templates stay out of default improver injection until they have usage; linked skills and search are unchanged; qualification is documented as on-prem (`scripts/onprem_ci.py`) rather than GitHub Actions.
- **Public catalog bulk promote** — `ylang prompts candidates promote-bulk` is an explicit low-risk command for Tier A sources; high-risk stays quarantined; refresh still does not auto-promote.
- **Claude Code plugin** — `deploy/claude-plugin/` bundles HTTP MCP (`ylang` at `/mcp`) and `skills/ylang/SKILL.md`; document `claude plugin install` and `YLANG_AUTH_TOKEN` in `docs/external-clients.md`.
- **Codex and Grok plugins** — `deploy/codex-plugin/` (portable `plugin.json` + `mcp.json` + skill, repo marketplace `.agents/plugins/marketplace.json`) and `deploy/grok-plugin/` (Claude-compatible layout Grok installs). Tokens stay in the environment.
- **Host client install** — `deploy/install-local-clients.sh` symlinks the three plugins into the user home and writes MCP config without printing the token.
- **Feature catalog** — `docs/features.md`, `ylang help`, and the console page `/console/help` list every face, tool, catalog, client plugin, and operator command.
- **Review retrieval** — the first content word that matches a template name outranks a later word such as "tests", so a review request selects `copilot-review` ahead of `copilot-test`.
- **Agent review fixes** — login `next` stays on this host; `OPENAI_API_KEY` is an HTTP bearer only when `YLANG_TRUST_OPENAI_KEY_AS_BEARER` is set; operator-local skills are marked eligible after a successful refresh; Help lists the console pages; gated empty states say Parameters.
- **Review leftovers** — client install no longer writes the bearer into `~/.claude.json`; large libraries score an FTS shortlist plus linked skills; console labels match the nav.

## [0.8.0] - 2026-12-03

### Added

- **Operator local skills** — `operator-local-skills` source (`local-skills` adapter) reads on-disk `SKILL.md` / `*.prompt.md`; `auto_apply_updates` writes new immutable versions only for already-linked operator-owned items (public sources cannot enable auto-apply)
- **awesome-copilot skills** — ingest `skills/**/SKILL.md` as quarantined skill candidates (no auto-promote, no tool grants) without requiring legacy `*.prompt.md`
- **Skill-aware retrieval** — improver reference selection uses `templates_fts` plus accept-rate, boosts provenance-linked skills, caps linked-skill injection at two, excludes archived templates
- **Prompt drift CLI** — `ylang prompts drift` and `ylang prompts sources configure` for local path and auto-apply policy
- **prompts.chat CSV cap** — scheduled refresh allows 16 MiB for allowlisted `prompts-chat` CSV (~11 MiB live); generic manual URL fetch remains 8 MiB
- **Skill file cap** — allowlisted GitHub skill/prompt files may be up to 1 MiB (awesome-copilot playbooks exceed 256 KiB)
- **External client docs** — Claude Code, Codex CLI, and Grok CLI/bot MCP HTTP wiring (`docs/external-clients.md`); LAN-first guidance and gateway caveats.

### Fixed

- **Linked skills in fast-path context** — provenance-linked skills are assembled before learned templates, and a single oversized template no longer consumes the whole reference budget.
- **systemd temp under ProtectSystem=strict** — unit enables `PrivateTmp=true`; `setup-data-dir.sh` creates `data/tmp` (`2770`) for optional `TMPDIR` when LiteLLM needs a writable temp dir.
- **Evaluation execution safety** — refuse paid evaluation before dispatch until enforceable cost bounds and shared reservations exist; reject nonfinite budgets and prevent a simulated flag from dispatching another completer.
- **Evaluation evidence** — retain per-arm actual model/trace identities and explicit success, preserve partial aborted runs and zero metrics, and mark simulated/model-mismatched comparisons as unqualified.
- **Fallback terminal status** — successful completion clears a prior attempt error while retaining fallback diagnostics.
- **Offline dependency inventory** — reject unmanifested source archives and directories as well as unexpected wheels before pip receives the wheelhouse.
- **Cross-owner CI mirrors** — scope the exact mirror trust exception to upload-pack as well as the clone, so the dedicated account can read the root-owned mirror without global Git configuration changes.
- **Wheel build** — remove redundant forced inclusion of console assets; Hatchling packages them with the source package without duplicate archive entries.
- **Gateway load probe isolation** — mocked probes use a per-run temporary SQLite database and close it on failure; concurrent runs no longer share or delete a global file.

### Added

- **Bounded native provider support** — closed, disabled-by-default Anthropic/OpenAI/Mistral adapters with pinned models, expiring conservative tariffs, exact native wire binding, one HTTPS attempt, strict usage evidence, JSON prompt improvement and buffered SSE. Five configured activity chains have offline qualification; no paid canary or deployment is implied.

- **Durable offline budget controls** — canonical SQLite integer-money reservations, fenced attempt accounting, conservative unknown-billing holds, atomic usage linking and paired synthetic evaluation reservations. Real provider adapters remain disabled.

- **On-prem CI preparation** — approved-SHA offline controller, serialized private jobs, failure/timeout evidence, clean installed-wheel smoke, and hardened systemd service/timer templates. Activation and cloud workflow disablement require separate approval.
- **Versioned improver injections** — new improve events store `id@version` in `improver_context_templates` (MCP and Portal); measure_template attributes per-id versions; legacy bare ids stay unknown
- **Large-catalog refresh warning** — stderr note when a refresh touches ≥500 items (prompts-chat ~2169); no silent truncation

### Changed

- **Bounded Engine dispatch** — paid calls require verified adapter bounds and a shared policy; unsupported paid tools and richer schemas refuse before transport; reviewed native providers support JSON objects and bounded buffered SSE. Local Ollama is pinned to loopback and cloud variants are refused.
- **Exact evaluation caps** — preserve decimal CLI budgets, expose a validated output-token ceiling, and retain partial paired-run financial evidence without quality claims.

- **CI controller migration candidate** — remove GitHub-hosted workflow definitions, correct clone-root setup examples, and supersede automatic cloud documentation publishing instructions. No live service or GitHub settings changed.
- **Prompt intelligence fail-closed** — unknown/missing license policy blocks scheduled ingest; truncated trees and partial downloads preserve last-known-good; refreshes are serialized and honor per-source intervals
- **Live source honesty** — `github-awesome-copilot` is incompatible as of 2026-09-13 (no `*.prompt.md`); agents/skills are not converted into ordinary prompts and the source cannot be enabled
- **Evaluate default stays inspect** — zero paid calls by default; built-in simulation and explicitly funded bounded execution remain distinct. Native transport is disabled pending separate activation/conformance decisions; Portal is inspect-only
- **Outcome attribution** — post-promotion metrics use exact template version and observation window; unversioned events stay unknown; observational trends are labeled separately from controlled execute evidence

## [0.7.0] - 2026-09-12

### Added

- **Prompt intelligence** — allowlisted sources (`prompts-chat`, `github-awesome-copilot`, `fabric-patterns`) refresh into candidate quarantine with provenance, license policy, static risk/quality triage, and staged dedup
- **CLI** — `ylang prompts sources|refresh|candidates|metrics` (usable without the Portal)
- **Portal** — Sources and Candidates pages; template provenance panel
- **Prompt intelligence evaluation** — candidate-vs-current reports persist accept/cost/latency plus a body diff; promote captures a baseline; metrics report improved/regressed/pending. Untrusted candidates stay off the live retrieval path
- **Adapter layout contract** — a GitHub tree that matches zero prompt files is a refresh error, not an empty success

### Changed

- **CI pyright** is blocking (full-repo typecheck is green)
- **`import_public_prompts`** writes candidates instead of auto-inserting `seed` templates; an arbitrary URL is never registered as a scheduled source
- Default catalog URL is the prompts.chat lineage (`f/prompts.chat`) rather than a naked CSV import into the active library

### Fixed

- **CI ruff** — pin lint selection to the pre-0.16 default set so GitHub Actions stays green on Ruff 0.16’s expanded defaults
- **CI Node 20 deprecation** — bump `actions/checkout` to v7 and `actions/setup-python` to v7 (Node 24 runtime)

## [0.6.0] - 2026-09-06

### Added

- **Explainable model resolution** — `ModelResolution` records requested alias, `alias_source` (`builtin`/`overlay`/`prefix`), semantic route, resolved provider/model, and a machine-readable `resolution_reason` on `routing_reason_json`
- **Optional OTLP export** — `YLANG_OTEL_ENABLED` / `YLANG_OTEL_ENDPOINT` (disabled by default; `pip install 'ylang[otel]'`); batched async `BatchSpanProcessor`; prompt/completion content off unless `YLANG_OTEL_EXPORT_CONTENT=true`

### Changed

- **Semantic routing vs concrete models** — activity buckets stay `code`/`search`/`reason`/`improve`/`other`; vendor ids are tested policy defaults, not a permanently-latest frontier
- **Aliases are compatibility mappings** — traces distinguish `compatibility_alias` from identity (`gemini-3.1-pro` → `gemini/gemini-3.7-flash` is a mapping, not equivalence); overlay remaps are logged and tagged `alias_source=overlay`
- **Cost tie-break** — LiteLLM `0.0` is unknown, not free; `cost_tiebreak` only when a known positive unit cost wins
- **Operator override** — runtime/console `models_*` list edits vs process baseline record `resolution_reason=operator_override`
- **Default activity models** — current tested candidate order: `claude-opus-5` / `claude-sonnet-5` / `claude-fable-5`, `openai/gpt-5.5`, `gemini/gemini-3.7-flash`, `mistral-medium-latest` / Small 4; search leads with `perplexity/sonar-pro`
- **Cursor aliases** — compatibility mappings from GPT-5.5 / Codex / Gemini / Claude 4.x slugs onto current policy routes (not identity)
- **Gemini provider** — `GEMINI_API_KEY` / `GOOGLE_API_KEY` gate `gemini/` models
- **Console presets** — quality uses Sonnet 5 + GPT-5.5; fast uses Mistral Small + Haiku 4.5
- **Docs** — configuration reference, Portal screenshots, GitHub Pages (`docs/publishing.md`)

### Added

- **Optimize Ylang wizard** on Operator Hub (`#optimize-wizard`) — diagnose → propose → apply → measure
- **Parameters** — pending runtime proposals embed (Apply with `return_to=/console/settings`), `pattern_detector` select, preferred-template checkbox chips, Impact estimate subtitle
- **Templates** — `toxic=1` filter and **Quarantine toxic** via `POST /console/templates/archive-toxic`
- **Edit feedback dual gate** — hook `_should_capture_edit_feedback` (`YLANG_CAPTURE_EDIT_FEEDBACK` / alias `YLANG_EDIT_FEEDBACK`); `sessionStart` defaults capture to `1`
- **Operator Hub** (`/console/control`) — KPI cards (accept, latency, budget, cost), zero-accept template alert, top applyable proposals, quick links to Parameters / Data / Improver sandbox
- **Facts onboarding CTA** on Hub when total or per-workspace facts are sparse (&lt;3), with links to Facts / suggest
- **Applyable-first proposals** — non-applyable optimizer items demoted (`validation`/`template_revision` → low); Hub sorts applyable high-priority first
- **Polish & performance ratios** — Hub / Overview / Improver KPIs + MCP `improver_analytics` (`polish_ratio` from edit feedback; `performance_ratio` = accept × latency vs 8s target)
- **`ylang-off` improver bypass** — put `ylang-off` or `/ylang-off` anywhere in a Cursor chat message to skip `beforeSubmitPrompt` improvement; marker is stripped from the submitted prompt
- **Parameters studio** (`/console/settings`) — sectioned Routing / Improver / Limits / Flags with env-default vs runtime override badges; nav label **Parameters**
- **Data domain views** — Usage / Templates / Facts / Feedback / Cache / Audit shortcuts above raw table browse
- **Retrieval hard-block** — templates with 0% accept and ≥3 injections excluded from improver context (store-backed), even if not yet archived
- **Learned-template quality gate** — reject trivial prompts (`yes`/`what next`/`commit and push`), short bodies, and passthrough copies; console/MCP surface `skip_reason`
- **Improver fast path** — tighter context caps when `improver_timeout_sec ≤ 18`; omit empty context sections; timeout salvage for vague short prompts
- **Local digest desktop notify (BL-009)** — `ylang usage digest --notify` / `--no-notify`; when `usage_digest_enabled` is on, best-effort `notify-send` if `DISPLAY`/`WAYLAND_DISPLAY` is set
- Honest Settings/Ops digest copy (CLI/cron only; no fake in-console push)

### Changed

- **Proposals skip already-applied settings** — `filter_already_applied` drops pending items whose runtime value already matches (or whose proposal id is in `apply_audit_log`); Optimizer / Control / Parameters embeds share this filter
- **Optimizer skips already-applied runtime suggestions** — `generate_optimization_suggestions` omits `runtime_setting` items whose key/value already match SQLite overrides (stops nagging Fast path)
- **Polish kept-as-is capture** — Cursor improve hook records `prompt_edit` when capture is on and the prompt changed: `auto_apply` → distance 0 (kept); otherwise submitted stays original. Hub/Improver expose `polish_kept_as_is_rate`
- **Improver ultra-fast path** — when `improver_timeout_sec ≤ 12`, tighter context caps and `learned_template_limit=0`
- **Anchoring salvage** — casefold + lower fuzzy threshold + medium paraphrase intent check for `change.before`

### Fixed

- **Cursor `gpt-4o-mini` → local Ollama** — alias bare/`ollama/gpt-4o-mini` to `ollama/qwen-coder-14b` (LiteLLM misroutes the OpenAI-colliding Ollama tag through the OpenAI client, which surfaced as Cursor *User Provided API Key Rate Limit Exceeded*); aliases now win over LiteLLM-routable checks
- **Gateway Cursor BYOK** — accept `OPENAI_API_KEY` as an alternate Bearer alongside `YLANG_AUTH_TOKEN`; advertise local Ollama aliases (including `gpt-4o-mini`) on `GET /v1/models`
- **Custom model id `ylang-mini`** — maps to local Ollama (avoids Cursor intercepting built-in `gpt-4o-mini` → api.openai.com)
- **Cursor gateway limits documented** — Ylang stays LAN-only; Cursor Agent chat routes through Cursor's cloud, which rejects private addresses (`Access to private networks is forbidden`), so gateway routing for Agent chat is not possible without a public origin. A malformed `Override OpenAI Base URL` (Ollama's `:11434`, missing `/v1`, trailing comma) produces the misleading *User Provided API Key Rate Limit Exceeded* instead. Use MCP/hooks for Cursor and `/v1/*` for LAN-local clients.
- **Improver rejection salvage** — timeout grace + short/medium prompt skeleton fallback; fuzzy `change.before` anchoring; empty-`changes[]` / bad-anchor salvage; Hub no longer nags handled validation reasons
- **Applyable template boost** — `retrieval_preferred_template_ids` runtime setting (+ Parameters UI); optimizer boost suggestions for high-accept library templates are applyable
- **`models_improve` honored for improver** — Cursor slugs (`claude-sonnet-4-*`, `composer`, `auto`) defer to activity routing; runtime overrides hot-reload on each completion; preference reorder skipped for the `improve` bucket
- Engine routing refresh no longer overwrites ad-hoc/test routers when `base_settings` is unset
- Version alignment to **0.5.2** (`pyproject.toml`, package docstring, READMEs)
- `docs/mcp-tools.md` lists **17** tools including `search_templates`
- `docs/database-schema.md` migration paragraph matches `core/migrations.py`

## [0.5.2] - 2026-07-12

### Added

- **Governed proposals page** (`/console/proposals`) — explicit Apply for optimization suggestions and experiment winners; SQLite `apply_audit_log`
- **LAN console access docs** — `YLANG_HOST=0.0.0.0`, firewall port 8787, hostname URLs, cookie `path=/`
- **Post-restore reconnect** — console restore attempts SQLite handle refresh; `ylang doctor` warns on version mismatch and login 401
- **Usage data drill-down** — activity links in data browser filter `usage` rows
- **Scheduled digest settings** — `usage_digest_enabled` toggle and `usage_digest_last_at` timestamp in Settings

### Fixed

- Session cookie uses `path=/` and no `Secure` flag on HTTP LAN deployments
- `ylang doctor` reports HTTP bind address, running service version, and console login reachability

## [0.5.1] - 2026-07-12

### Added

- **Template studio** — param editor (name/description/default), version history
- **Improve with AI** on create/edit forms (`POST /console/api/improve-template`)
- **Preview render** with param defaults (`POST /console/api/render-template`)
- **Database restore** from uploaded backup on Ops page

## [0.5.0] - 2026-07-12

### Added

- **Full admin console** with browser login (`/console/login`), session cookie, and logout
- **Template CRUD** — create, edit (new version), delete (non-seed)
- **Facts CRUD** — add, update, delete with correct `private`/`shareable` scopes
- **Data browser** — paginated preview of all SQLite tables
- **Improver analytics page** — funnel by mode + template effectiveness
- **Feedback viewer** — recent `feedback_events`
- **AI config advisor** — `/console/advisor` grounded in live analytics
- **On-demand optimization narrative** — overview no longer calls LLM on every load
- **Pattern detection on POST** — cached results + nav alert badge via `pattern_alert_threshold`
- **Experiment outcomes** — 7-day accept rates, activate/deactivate variants
- **JSON import** in console Ops (shared helper with CLI)
- **Database restore** from uploaded `.db` backup (typed RESTORE confirmation)
- **Settings per-key reset** and inline documentation for hot-reload keys
- **Provider health + hook log** at `/console/health`
- **Setup checklist** at `/console/setup`
- **Local Chart.js** bundle at `/console/static/chart.umd.min.js`
- **`YLANG_AUTH_TOKEN_PREVIOUS`** for token rotation grace period

### Changed

- Unauthenticated `/console/*` requests redirect to login instead of raw 401
- Documentation, backlog, and package version aligned to v0.5.0

## [0.1.0] - 2026-07-11

### Added

- **MCP server** (stdio and HTTP transports) with **11 tools**:
  `improve_prompt`, `save_template`, `recall_template`, `list_templates`,
  `import_public_prompts`, `remember`, `recall_facts`, `recall_usage`,
  `usage_summary`, `detect_patterns`, and `save_learned_template`
- **Quality-first model routing** across four cloud providers (OpenAI, Anthropic,
  Mistral, Perplexity) with activity-based selection, provider cooldown, usage-based
  preference boost, optional daily budget cap, and an **Ollama floor**
  (`ollama/qwen2.5` fallback)
- **OpenAI-compatible HTTP gateway** on the same process as MCP when
  `YLANG_TRANSPORT=http`: `POST /v1/chat/completions`, `GET /v1/models`,
  `GET /usage`, and `GET /health`; virtual route models (`route-code`,
  `route-search`, `route-reason`, `route-other`) for activity-based chat routing
- **HTTP transport with bearer auth** — `YLANG_AUTH_TOKEN` required on `/mcp`,
  `/v1/*`, and `/usage`; `GET /health` is unauthenticated
- **Local template library** — versioned prompts with public CSV import
  (`import_public_prompts`) and learned-template proposals from usage patterns
- **Scoped memory** — user facts via `remember` / `recall_facts`, injected into
  improver context
- **Usage tracking** — every LLM call logged to SQLite with cost, latency, and
  activity; aggregates via `recall_usage` / `usage_summary` and the `GET /usage`
  Chart.js dashboard

[Unreleased]: https://github.com/Yann-0/ylang/compare/v0.8.0...HEAD
[0.8.0]: https://github.com/Yann-0/ylang/releases/tag/v0.8.0
[0.7.0]: https://github.com/Yann-0/ylang/releases/tag/v0.7.0
[0.6.0]: https://github.com/Yann-0/ylang/releases/tag/v0.6.0
[0.1.0]: https://github.com/Yann-0/ylang/releases/tag/v0.1.0
