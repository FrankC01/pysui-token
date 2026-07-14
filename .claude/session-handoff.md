# Session Handoff — pysui-token

## Project starting state (2026-07-06)

Repo created via seed brief carried over from the parent pysui session. See `.claude/CLAUDE.md` for
the full why-this-exists / three-tier chain / boundary description. This file tracks
in-progress state only; durable architecture facts live in `.claude/CLAUDE.md`.

### Why this exists (summary)
Unblocks pysui Plan #79 (PrivateFunds / ConfidentialTransfer client work), paused because
Mysten won't deploy CT to any network until ~Aug/Sept 2026. This repo self-provisions a
devnet custom coin so CT work can proceed independently.

### Decisions locked at kickoff
- Distribution model: admin-held `TreasuryCap` + `mint_and_transfer` to devnet addresses.
  No shared/on-chain faucet object.
- Network: devnet only.
- Coin shape: one-time-witness pattern -> `Coin<T>`, with `TreasuryCap` + coin metadata.
- Boundary: this repo's only public output is the published package ID + coin type `T`.
  Nothing flows back in from CT project or pysui #79.
- Repo layout already exists: `pysui_token/` Move package scaffolded via
  `sui move new pysui_token` (Move.toml, sources/, tests/ — all still boilerplate,
  nothing implemented).
- Backlog is per-project (does not bleed across projects unless a note explicitly
  cross-references), lives at
  `~/.claude/projects/-Users-fastfrank-frankc01-pysui-token/memory/project_change_opportunities.md`,
  mirroring pysui's own backlog pattern. Seeded with item #1 (the coin + management-layer work).

### Housekeeping completed (2026-07-06)
- `CLAUDE.md` convention fixed: full content moved to `.claude/CLAUDE.md`; root `CLAUDE.md` is now
  a one-line stub pointing to it.
- Backlog file created (see above); `MEMORY.md`/`user_role.md` seeded in this project's own
  auto-memory directory.
- `.claude/settings.json` and `.claude/settings.local.json` retrofitted from
  `~/frankc01/pysui/.claude/`: broad `Bash`/`Read`/`Write`/`Edit` allow in `settings.json`;
  `defaultMode: bypassPermissions` added to `settings.local.json` (plus pysui's two allow
  entries, merged with this project's pre-existing local allows). Requires a Claude Code
  restart to take effect.
- Two general workflow corrections logged to global memory this session: always pass
  `model: "haiku"` explicitly when delegating (subagent_type alone doesn't set it), and check
  already-read context before spawning a new tool call to re-derive an answer.

### Open — must resolve
~~Backlog item #1 (coin decimals value)~~ — resolved 2026-07-06: 9, matching SUI's native
decimals. See "Task #1 — Closed" below.

~~Backlog item #2 (pysui-driven management layer)~~ — fully completed 2026-07-07. See "Plan
— FULLY COMPLETE" above.

~~Process choice (Plan vs. Task vs. light Plan)~~ — resolved 2026-07-06: Task, per Frank
(Move coin shape is well-defined by Sui docs/conventions; see "Task #1 — Closed" below).

### Status
Backlog item #1 split into two items in an earlier session: #1 (coin, priority 1, Release
Target 0.1.0) and #2 (pysui-driven management layer, priority 2, depends on #1, Release
Target 0.1.0). Backlog file sentinel now at #3. Item #1 is complete and archived (see
`project_change_opportunities_archive.md`); item #2 remains active on the backlog.

**Task #1 is Closed** — see "Task #1 — Closed" below.

**Plan — FULLY COMPLETE** (2026-07-07): Backlog item #2 (pysui-driven management console).

#### Phase status (per iteration — Frank iterated phases by explicit command)

**Iteration 1 (publish command):** Phases 1–5 Complete, Phase 6 skipped by Frank's choice
**Iteration 2 (mint command):** Phases 1–5 Complete, Phase 6 (post-mortem) Complete
**distribute command:** explicitly descoped by Frank, never implemented

#### Deliverables

`console/` Python package (pysui-driven, not Sui CLI) with:
- `__init__.py` — package marker, copyright header
- `cmd_args.py` — argparse subparsers for `publish` and `mint`; `_parse_amount()` helper (accepts raw PYST int or PYT shorthand like "1P" = 1,000,000,000 PYST via Decimal scaling)
- `cmds.py` — `publish()` and `mint()` async handlers; `CONSOLE_CMD_DISPATCH` dict; module-level constants (PACKAGE, UPGRADE_CAP, TREASURY_CAP, DENY_CAP, METADATA_CAP); object-type matching helpers (`_object_id_by_type_fragment`, `_object_id_by_exact_type`)
- `__main__.py` — entry point enabling `python -m console <subcommand>`

Two working subcommands:
- **publish:** publishes pysui_token Move package to devnet, auto-detects resulting PACKAGE/UPGRADE_CAP/TREASURY_CAP/DENY_CAP/METADATA_CAP object IDs from transaction result
- **mint:** mints PYSUI_TOKEN coins via `sui::coin::mint_and_transfer`, accepts amounts as raw PYST or PYT-shorthand like "1P" = 1,000,000,000 PYST

Both commands validated against live devnet transactions (traced actual transaction JSON/effects against code's matching logic).

#### Files modified/created this session

- `console/__init__.py` — new, package marker, copyright header
- `console/cmd_args.py` — new; argparse subparsers for `publish` and `mint`, plus `_parse_amount()` helper
- `console/cmds.py` — new; `publish()` and `mint()` async handlers, CONSOLE_CMD_DISPATCH dict, module-level constants, object-type matching helpers
- `console/__main__.py` — new; entry point enabling `python -m console <subcommand>`
- `pyrightconfig.json` — new (repo root); typeCheckingMode "basic", reportConstantRedefinition "none" — needed because pysui ships no type stubs and the module-level constants are intentionally mutable ALL_CAPS globals
- `.vscode/settings.json` — new; based on pysui's own .vscode/settings.json template; fixed a real bug where black-formatter.args was nested inside the [python] block (VS Code silently ignores extension settings there — they must be top-level)
- `.claude/session-handoff.md` — updated to reflect plan completion
- `.claude/session-handoff-mgmt-console.md` — deleted (plan closed, per housekeeping policy)
- `~/.claude/projects/-Users-fastfrank-frankc01-pysui-token/memory/project_change_opportunities.md` — backlog item #2 removed (now empty for 0.1.0)
- `~/.claude/projects/-Users-fastfrank-frankc01-pysui-token/memory/project_change_opportunities_archive.md` — backlog item #2 archived with completion note
- `~/.claude/projects/-Users-fastfrank-frankc01-pysui-token/memory/feedback_scope_research_to_task.md` — new feedback memory (don't fan out multiple research agents for narrow questions; don't re-verify facts already in context)
- `~/.claude/projects/-Users-fastfrank-frankc01-pysui-token/memory/feedback_explore_agent_specificity.md` — new feedback memory (garbled Explore summaries are usually a prompt-specificity problem, not a reason for blanket re-verification)
- `~/.claude/projects/-Users-fastfrank-frankc01-pysui-token/memory/MEMORY.md` — index updated with both new feedback entries

#### Key design decisions

- **CLI entry:** `python -m console` (__main__.py); no pyproject.toml (intentional, pysui already installed directly into env/ venv)
- **Handler signatures:** Kwargs-only (`publish(*, client, args)`, `mint(*, client, args)`) per global code-gen convention — deliberately diverges from pysui's own sample which uses positional args
- **Module-level constants:** ALL_CAPS constants (PACKAGE, UPGRADE_CAP, TREASURY_CAP, DENY_CAP, METADATA_CAP) mutated via `global` inside publish(); Pylance's reportConstantRedefinition suppressed via pyrightconfig.json rather than restructuring into an object/dataclass
- **Object detection** (from `result.result_data.effects.changed_objects`):
  - Package: exact match `object_type == "package"` (NOT derivable from raw JSON; computed/exposed by pysui's Python SDK layer)
  - UpgradeCap: substring match on `"::package::UpgradeCap"` — must NOT hardcode short-form `0x2::` prefix; real on-chain type uses full 64-char zero-padded address
  - TreasuryCap/DenyCapV2: substring match on `"::coin::TreasuryCap<"` / `"::coin::DenyCapV2<"`
  - MetadataCap: substring match on `"::coin_registry::MetadataCap<"` — lives under `coin_registry` module, NOT `coin`
- **mint command:** single (amount, recipient) pair per invocation (batching considered, explicitly rejected by Frank in favor of simpler 1:1 shape); calls `0x2::coin::mint_and_transfer` via `move_call`
- **devnet guard:** no devnet-active-profile guard added to publish (default PysuiConfiguration profile already devnet, confirmed by Frank)
- **distribute command:** explicitly descoped by Frank — not implemented, not planned for now

#### Current state

Plan is fully complete. Both `publish` and `mint` are implemented and validated against live devnet transactions. All five object-id constants correctly auto-detected. Frank has hand-seeded these five constants in console/cmds.py with real values from the one live publish transaction (digest 4CJ5vubbA9AReugHSXdZTU9BmoDxkEAKK8LbexvRniRF) for local dev convenience across process restarts — these will be overwritten by the next real `publish` run.

#### Gotchas and constraints discovered

- `effects.changed_objects` entries carry `object_type`/`object_id` but not full `.json` content (e.g. no `package` field on the UpgradeCap entry there) — the fuller `.json` field only lives in the separate `objects.objects` collection of the same ExecutedTransaction result, or via a follow-up GetObject/GetTransaction call
- Object type strings on-chain use the FULL zero-padded 64-char address form (`0x0000...0002::...`), never the short form (`0x2::...`) — any fragment/prefix matching must account for this
- `coin_registry::new_currency_with_otw` creates an extra shared `Currency<T>` object at publish time beyond the three transferred caps + UpgradeCap — this must be excluded (harmlessly) by the object-matching fragments, not mistaken for one of the four target objects
- VS Code: `black-formatter.args` must sit at the TOP LEVEL of settings.json, never nested inside a `[python]` language-specific block — nesting silently drops the setting (confirmed by inspecting the Black Formatter extension's own output log)
- pysui ships no type stubs / no `py.typed` marker — Pylance strict-mode `reportUnknown*` cascade must be handled via `pyrightconfig.json` (`typeCheckingMode: basic`), not fixable from within our own code
- Devnet chain-id pin in `pysui_token/Move.toml` will go stale on the next devnet wipe (expected roughly the week of 2026-07-14) — republishing after that will produce new object ids, and existing hand-seeded constants in cmds.py will need updating

#### Exact next step

No plan is currently active. When the next piece of work begins (e.g., writing Move unit tests for pysui_token.move — still an open item — or anything else), create a new plan/task and a fresh plan-specific handoff file at that time. Do not reuse the deleted session-handoff-mgmt-console.md filename for unrelated future work.

**Note:** distribute command explicitly descoped, not delivered. No GitHub issue opened; no feature branch created; no CHANGELOG.md entries made (project has no CHANGELOG.md). Frank committed this work.

### Housekeeping completed (2026-07-06, continued)
- Global memory hygiene: a new feedback memory (fact-vs-assumption discipline — never guess/
  fabricate, flag assumptions and let Frank confirm) was initially written to project-local
  memory in error, then relocated to `~/.claude/memory/` (global) since it's a cross-project
  behavioral rule. Both `MEMORY.md` indices updated to match.
- Fixed a stale `[[feedback_ask_before_scanning]]` link in global `user_role.md` — no such
  file existed; repointed to the actual matching memory, `feedback_load_facts_at_session_start`.
- Caught (again) delegating file reads/writes directly instead of to Haiku agents per the
  Haiku Agent Delegation policy — corrected mid-session. See `feedback_haiku_model_explicit.md`
  (global memory) for the standing rule this reinforces.

## Task #1 — Closed (2026-07-06)

**Backlog item:** #1 — "Custom devnet coin (`pysui_token`) — one-time-witness Move coin", Release Target 0.1.0
**Process:** Task (per Task Policy — Move coin shape well-defined by Sui docs/conventions)
**Goal:** Create a unique fungible token type for use as a crypto currency type

### Result
- `pysui_token/sources/pysui_token.move` implements a regulated `PYT` coin (9 decimals) via
  `coin_registry::new_currency_with_otw` + `make_regulated(true, ctx)`. `TreasuryCap`,
  `DenyCapV2`, and `MetadataCap` all transfer to the publisher on init — none shared/frozen.
- Reference sources: local Sui repo docs at
  `~/mysten_repos/sui/docs/content/onchain-finance/fungible-tokens/` (coin.mdx,
  create-a-fungible-token-coin.mdx, regulated-tokens.mdx) plus the framework example sources
  (`examples/move/coin/sources/my_coin_new.move`, `examples/regulated-coin/move/sources/regulated_coin.move`).
- Fixed `Move.toml` with an `[environment]` entry pinning the devnet chain ID — required for
  `sui move build`/`test` to resolve dependencies; the correct invocation is
  `sui move build -p pysui_token` from the repo root, not `cd`-ing into the package dir.
- Confirmed: minting/transfer needs no custom Move wrapper —
  `sui::coin::mint_and_transfer<T>` (public entry fun on the system package) works directly
  against `TreasuryCap<PYSUI_TOKEN>` once published. `DenyCapV2` gates usage (spend/receive),
  not minting or transferring.
- `sui move build -p pysui_token` succeeds (INCLUDING DEPENDENCY MoveStdlib, Sui; BUILDING
  pysui_token).
- No branch was created (Task Rules don't require one at goal stage; none needed for this
  Task's scope).
- Not done: Move unit tests for `pysui_token.move` (still boilerplate) — open item, see
  "Open — must resolve" above. Backlog item #2 (Python management layer) is next, still
  blocked on management-layer path/tooling decisions.

## Task — console publish self-persist + export-ids command (2026-07-14)

**Status:** Complete

### Work Completed

- Frank manually re-published the `pysui_token` Move package to devnet today and hand-updated the 5 object id placeholders (PACKAGE, UPGRADE_CAP, TREASURY_CAP, DENY_CAP, METADATA_CAP) in console/cmds.py. Verified all 5 against live devnet via `sui client object` — correct types, correct owner, correct generic type args.
- Replicated a pattern from the sibling project ../pysui-ct/console/cmds.py into pysui-token/console/cmds.py:
  1. Added `_persist_defaults()` helper — after a successful `publish`, rewrites this module's own source file in place via regex (`re.sub` on `^{NAME}: str \| None = .*$`, MULTILINE) so the 5 id constants stay in sync automatically instead of requiring hand-editing.
  2. Added a new `export-ids` console subcommand (wired in console/cmd_args.py and console/cmds.py's CONSOLE_CMD_DISPATCH) that writes the 5 current id constants to `~/.pysui/pysui_token_<YYYY-MM-DD>.json` (flat JSON: package_id, upgrade_cap, treasury_cap, deny_cap, metadata_cap).
- Verified: `python -m py_compile` clean on both edited files; live run of `env/bin/python -m console export-ids` succeeded, wrote `~/.pysui/pysui_token_2026-07-14.json` with correct values.
