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

**Backlog item #2 (pysui-driven management layer, depends on #1, not started):**
1. **Management-layer path** within this repo — undecided (Python, pysui-driven).
2. **Management tooling**: confirm pysui (dogfooded) vs. Sui CLI for publish/mint/distribute
   flows.

~~Process choice (Plan vs. Task vs. light Plan)~~ — resolved 2026-07-06: Task, per Frank
(Move coin shape is well-defined by Sui docs/conventions; see "Task #1 — Closed" below).

### Status
Backlog item #1 split into two items in an earlier session: #1 (coin, priority 1, Release
Target 0.1.0) and #2 (pysui-driven management layer, priority 2, depends on #1, Release
Target 0.1.0). Backlog file sentinel now at #3. Item #1 is complete and archived (see
`project_change_opportunities_archive.md`); item #2 remains active on the backlog.

**Task #1 is Closed** — see "Task #1 — Closed" below.

**Plan — Active:** Backlog item #2 (pysui-driven management console) is a multi-iteration Plan.
Full plan state (phase status, decisions, next steps) lives in `.claude/session-handoff-mgmt-console.md`.
**Iteration 1 (framework skeleton + `publish` command) is COMPLETE** — all phases 1–5 done;
phase 6 (post mortem) skipped per Frank's choice.
**Iteration 2** — scope pending Frank's direction (expected: mint/distribute, but awaiting explicit go-ahead).
Open item: live validation of iteration 1's object-detection fixes blocked until next devnet wipe (~2026-07-14).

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
