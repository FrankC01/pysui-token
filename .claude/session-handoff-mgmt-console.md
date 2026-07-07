# Plan Handoff — pysui-driven Management Console (Backlog #2)

**Status:** Active — Iteration 1 COMPLETE (all phases 1–5 done); Iteration 2 pending Frank's scope direction
**Process:** Plan (six-phase policy) — Frank iterates Phases 1–5 multiple times (once per major command/module area) rather than a single linear pass.
**GitHub issue:** None — Frank declined when asked at Phase 1 start.

## Iteration 1 — Console Skeleton + `publish` Command — COMPLETE

**Scope:** Overall framework/CLI skeleton + the `publish` command only. Mint/distribute deferred to later iterations.

### Phase Completion Status

| Phase | Status | Summary |
|---|---|---|
| 1 — Elaboration & Background | Complete | Researched pysui's publish API via pysui-mcp; confirmed `client.transaction()` → `txn.publish()` → `txn.transfer_objects()` → `txn.build_and_sign()` → `client.execute()` pattern. Validated CLI skeleton pattern from pysui's `walletg.py`/`cmd_argsg.py`/`cmdsg.py` samples. |
| 2 — Use Case Development | Complete | Actor: single admin operator (devnet-only). Scenarios: happy-path publish, wrong network, insufficient gas, re-publish, missing capability objects, recording IDs for downstream consumers. |
| 3 — Analysis & Impact Identification | Complete | Console package did not exist (greenfield); env/ venv pre-configured with pysui; PysuiConfiguration defaults to devnet; pysui_token/Move.toml already pinned to devnet chain ID. Risk flagged: devnet chain-id pin can drift if Mysten resets public devnet. |
| 4 — Implementation Design | Complete | Four files designed: `console/__init__.py`, `console/cmd_args.py`, `console/cmds.py`, `console/__main__.py`. Kwargs-only handlers, public module-level constants (`PACKAGE`, `UPGRADE_CAP`, `TREASURY_CAP`, `DENY_CAP`, `METADATA_CAP`) populated after publish. |
| 5 — Implementation & Testing | Complete | All 4 files implemented. Fixed Pylance/Pylint issues (pyrightconfig.json, `# pylint: disable=global-statement`). Corrected transaction-result parsing: objects from `result.result_data.effects.changed_objects`. IMPORTANT: Auto-detection logic for UpgradeCap/MetadataCap/PACKAGE fixed (type-fragment parsing + new `_type_param_by_type_fragment()` helper) but NOT YET validated by a live publish run — Frank hand-verified fixes against known type strings but intentionally has not re-run publish to avoid multiple packages on devnet. Validation blocked until the next devnet wipe (~week of 2026-07-14). Fixed .vscode/settings.json (moved `black-formatter.args` from language-block to top level so Black Formatter receives `--line-length 120` correctly). |
| 6 — Post Mortem | Skipped | Frank declared iteration 1 done and moved directly to scoping iteration 2 (no formal post-mortem ceremony). No issues to promote to global CLAUDE.md rules. |

## Iteration 2 — NOT STARTED

**Scope:** Pending Frank's direction. Likely mint/distribute commands per earlier plan notes, but awaiting explicit go-ahead.

## Open Items

- **Live validation of iteration 1's object-detection fix** — blocked until next devnet wipe (~2026-07-14). Frank hardcoded the five module-level constants in `console/cmds.py` with actual object IDs from the one successful publish, so the `publish` command is currently functional but the auto-detection logic (UpgradeCap fragment fixes, MetadataCap module location fix, PACKAGE type-param parsing) has not been exercised on-chain since the fixes were applied. Do not gate iteration 2 on this — it will be validated organically when the devnet resets.

## Files Modified This Session

- `/Users/fastfrank/frankc01/pysui-token/pysui_token/sources/pysui_token.move` — created (Task #1): full regulated `PYT` coin module (OTW `PYSUI_TOKEN`, `init` via `coin_registry::new_currency_with_otw` + `make_regulated`).
- `/Users/fastfrank/frankc01/pysui-token/pysui_token/Move.toml` — Frank added `[environment]` entry pinning devnet chain ID (fixes `sui move build` dependency resolution).
- `/Users/fastfrank/frankc01/pysui-token/.claude/CLAUDE.md` — multiple edits: "Current state" rewritten for implemented coin; "Commands" fixed to `sui move build -p pysui_token` + environment note; "Design decisions locked so far" grew to include decimals=9, PYST unit name, regulated-coin rationale, pysui tooling choice; "Repository layout" updated with `console/` package; "Open items" trimmed to just Move unit tests.
- `/Users/fastfrank/frankc01/pysui-token/.claude/session-handoff.md` — Task #1 closed out (Open items resolved, "Active Work — Task #1" renamed to "Task #1 — Closed"); Status section fixed in this handoff pass to remove stale "Task #1 is active" reference and point to this plan file.
- `~/.claude/projects/-Users-fastfrank-frankc01-pysui-token/memory/project_change_opportunities.md` — backlog item #1 row deleted (archived).
- `~/.claude/projects/-Users-fastfrank-frankc01-pysui-token/memory/project_change_opportunities_archive.md` — created; item #1 recorded as completed 2026-07-06.
- `~/.claude/projects/-Users-fastfrank-frankc01-pysui-token/memory/MEMORY.md` — index entries added for backlog archive and feedback memories.
- `~/.claude/projects/-Users-fastfrank-frankc01-pysui-token/memory/feedback_no_unsupported_speculation.md` — created: don't attach guessed rationale to presented options.
- `~/.claude/projects/-Users-fastfrank-frankc01-pysui-token/memory/feedback_delegate_mechanical_to_haiku.md` — created: never call Read/Edit/Write/Bash directly for mechanical work, always delegate to Haiku. Frank said no more feedback memories needed after this — the rule already exists globally, just follow it.
- `~/.claude/CLAUDE.md` (global, not project) — Frank personally added a "Code Generation Conventions (All Projects)" section: kwargs-only, no `Any` type hints, docstrings on everything, copyright header format.
- Frank personally created a Python venv (`env/`) in the pysui-token repo root and is installing pysui into it — external environment state, not a file I edited.

## Design/Architectural Decisions This Session

1. **Regulated coin chosen** over legacy `coin::create_currency` — `coin_registry::new_currency_with_otw` + `make_regulated(true, ctx)` — because Frank wants the ability to freeze addresses/assets via deny-list later.
2. **Decimals = 9**, matching SUI's native decimals.
3. **Symbol = "PYT"** (changed from an initial placeholder "PYSUI").
4. **Smallest unit name = "PYST"** — project-defined convention (analogous to MIST), not protocol-enforced.
5. **Management tooling = pysui** (dogfooded), explicitly not the Sui CLI.
6. **Management console package = `console/`** at repo root, sibling to `pysui_token/`.
7. **Console will be pysui UCI-compliant**: build against `PysuiConfiguration` / `client_factory` / `AsyncClientBase`, use `SuiCommand`/`AsyncTransaction` abstractions — never hardcode to a specific GraphQL/gRPC client type.
8. **Purely async app** — pysui has no synchronous client, so there's no sync fallback path to design around.
9. **Multiple modules, not a monolith** — motivates the `console/` package structure (subcommand builder module, dispatch/handlers module, entry point module, mirroring the `walletg.py`/`cmd_argsg.py`/`cmdsg.py` split).
10. **Global code generation conventions** (Frank added to global `~/.claude/CLAUDE.md`, apply everywhere): kwargs-only for new functions/methods; no `Any` type hints (exceptions must be explicitly called out); docstrings on every module/class/method/function; copyright header (Frank's name + Apache-2.0 SPDX + `# -*- coding: utf-8 -*-`) before the module docstring on every new source file.
11. **Module-level placeholder constants** for post-publish object IDs: `PACKAGE`, `UPGRADE_CAP`, `TREASURY_CAP`, `DENY_CAP`, `METADATA_CAP` — public names (Frank corrected: NOT underscore-prefixed), populated after publish, available to later commands (mint/distribute) in the same process.
12. **No custom Move wrapper needed for mint/transfer** — reuse `sui::coin::mint_and_transfer<T>` (framework `public entry fun`) directly via `AsyncTransaction.move_call`, with `type_arguments=["<pkg>::pysui_token::PYSUI_TOKEN"]`.
13. **No GitHub issue** for this Plan (Frank declined at Phase 1 start).

## Reference Samples Studied (Phase 1 research, per Frank's pointers)

- **`~/frankc01/pysui/samples/walletg.py`** (+ `cmd_argsg.py` + `cmdsg.py`) — CLI framing pattern:
  - `pre_config_pull(cli_arg: list) -> tuple[PysuiConfiguration, list]` scans raw `sys.argv` for `--config`/`--group` BEFORE argparse runs, builds the initial `PysuiConfiguration`, strips those tokens.
  - `_run()` async orchestration: `pre_config_pull` → `build_parser` → `cfg.make_active(group_name, profile_name, persist=False)` → `client_factory(cfg)` → look up subcommand in flat `SUI_CMD_DISPATCH` dict → `await cmd_call(client, parsed)` → `client.close()` in `finally`.
  - `main()` is just `asyncio.run(_run())`.
  - Subcommands via nested argparse subparsers, one builder function per command group, each leaf calling `set_defaults(subcommand="key")`.
  - Handler signature: `async def handler(client: PysuiClient, args: argparse.Namespace)`.
- **`~/frankc01/pysui/temp_devnet_grpc_parm.py`** (note: actual filename is singular `_parm.py`, not `_parms.py` as first referenced) — publish + result extraction pattern:
  - Publish flow: `txer = await client.transaction()` → `upg_cap = await txer.publish(project_path=...)` → `txer.transfer_objects(transfers=[upg_cap], recipient=active_address)` → `txer.build_and_sign()` → `client.execute(cmd.ExecuteTransaction(...))`.
  - Extracting created objects: iterate `tx_data.effects.changed_objects`, filter each `obj_change` by `obj_change.object_type.endswith("TypeName")` (or `== "package"`), read `obj_change.object_id`.
  - Sample uses underscore-prefixed module-level constants (`_PACKAGE`, `_UPGRADE`, `_PARMOBJ`) populated right after publish — Frank corrected that OUR constants should NOT be underscore-prefixed.
  - Error handling: check `result.is_ok()` / `tx_data.effects.status.success` before trusting result data.

## Gotchas and Constraints Discovered

- `sui move build` must be invoked as `sui move build -p pysui_token` from the **repo root** (not `cd` into the package dir), AND `Move.toml` needs an `[environment]` entry pinning the devnet chain ID — plain `sui move build` from inside the package dir fails with "Could not determine the correct dependencies to use for `devnet`; pass one of `--build-env testnet` or `--build-env mainnet`."
- The `temp_devnet_grpc_parm.py` sample's `endswith("TypeName")` object-type matching won't work as-is for OUR capability types since they're generic (`TreasuryCap<pkg::pysui_token::PYSUI_TOKEN>`, `DenyCapV2<...>`) — need substring/`in` matching instead of a strict `endswith`.
- `DenyCapV2` (regulated coin) gating only affects *usage* — a denied address is blocked from spending immediately and from receiving after the next epoch — it does **NOT** block minting or transferring TO a denied address.
- No protocol-level total-supply cap beyond u64 overflow: `TreasuryCap<T>` holds `Supply<T> { value: u64 }`; `mint`/`increase_supply` asserts against overflow. Max total PYT supply ≈ 18,446,744,073.709551615 PYT (u64::MAX raw units / 10^9).
- `pysui-mcp` fulltext search needed several query rephrasings to surface the "UCI Three-Tier Architecture" / "Four Pillars" facts (they live in `architecture_facts.md` and `sphinx_facts.md`, tier 3) — a single query didn't find them.
- **Process correction (now a feedback memory):** the main-loop model must NEVER call Read/Edit/Write/Bash directly for mechanical operations (file reads/writes, command execution) — always delegate through a Haiku subagent (Explore for reads, general-purpose for writes/commands), with no size/triviality exception. Violated once this session (direct `Read` on root `CLAUDE.md`); Frank corrected sharply ("STOP DOING MECHANICAL DIRECTLY; FOLLOW THE RULES"). He also said not to keep writing feedback memories about it going forward — the rule already exists, just follow it.
- **Process correction:** don't attach unsupported/guessed rationale when presenting technical options (e.g. "probably what existing fixtures expect" with no evidence) — state only confirmed facts and let Frank supply the deciding factor.
- `~/.claude/memory/MEMORY.md` and `~/.claude/memory/user_role.md` (global, cross-project memory, distinct from the per-project auto-memory) are NOT auto-loaded by the harness and must be explicitly read early in any Sui/pysui session — this was missed at session start and only caught mid-session when Frank flagged "global rules" that hadn't been scanned.

## Current State

- **Task #1 (Move coin module) is CLOSED/complete.** `pysui_token/sources/pysui_token.move` builds cleanly against devnet (`sui move build -p pysui_token`).
- **Backlog item #2 (management console) is now a Plan**, not a Task. Frank explicitly chose to iterate Phases 1–5 multiple times rather than one linear pass.
- Current iteration: **Phase 1, iteration #1**, scoped to the overall framework/CLI skeleton + the `publish` command only.
- No code has been written yet for `console/` — Phase 1 iteration #1 is still pure research/knowledge-gathering. Frank has been sharing domain knowledge and pointing to reference samples; he has **not yet** said this iteration's Phase 1 is done.
- Frank has personally set up a Python venv (`env/` in repo root) and is installing `pysui` into it, in preparation for building the console.

## Exact Next Step (resume cold here)

1. **Iteration 2 is not yet scoped.** Wait for Frank to state what he wants in iteration 2 (expected: mint/distribute commands, but do not assume — ask for explicit direction).
2. When Frank scopes iteration 2, restart the phase cycle: Phase 1 (Elaboration), then gate on his sign-off before Phase 2, etc. Apply the same multi-iteration pattern as iteration 1 — do not collapse all remaining work into one Phase-1-through-5 cycle.
3. **Live validation item:** Iteration 1's publish command auto-detection fixes (UpgradeCap fragment, MetadataCap module-location, PACKAGE type-param parsing) are not validated yet — blocked until devnet wipe (~2026-07-14). When that happens, Frank will test a fresh publish run against the fixed logic. No action needed on this from the assistant until then.