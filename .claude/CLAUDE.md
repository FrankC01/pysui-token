# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this project is

`pysui-token` provisions a self-owned custom fungible coin on Sui **devnet**, so that CT
(Confidential Transfer) client work in pysui can proceed without waiting on Mysten Labs to
deploy CT to a public network (not expected until ~Aug/Sept 2026).

This repo is the **leaf** of a three-tier chain:

```
pysui-token (THIS repo) -> CT project (vendored Mysten CT) -> pysui #79 (id consumer)
```

- **pysui-token** (here): defines and publishes an independent Move coin (`pysui_token`
  module, one-time-witness pattern), mints supply via an admin-held `TreasuryCap`, and
  distributes non-gas spendable balances to devnet addresses.
- **CT project**: a separate, vendored copy of Mysten's Confidential Transfer contracts.
  It will deposit balances of this coin into CT to exercise confidential transfer flows.
- **pysui #79** (`PrivateFunds` / `ConfidentialTransfer` client work, in the pysui repo):
  ultimately consumes the published package ID and coin type as a downstream client.

### Boundary — read before touching anything upstream

This project owns nothing in pysui and nothing in the CT project. Its only public output is:

- the published **package ID**
- the **coin type `T`** (e.g. `<package>::pysui_token::PYSUI_TOKEN`)

Data/IDs flow **one way, out of this repo**. Never pull pysui or CT-project concerns back in
here — this package should stay independently reusable (any pysui test needing a real
non-gas coin can mint/use it) without depending on anything downstream.

## Current state

The `pysui_token` Move module is implemented: a regulated `PYT` coin (9 decimals) using the
`coin_registry::new_currency_with_otw` pattern, with `TreasuryCap`, `DenyCapV2`, and
`MetadataCap` all transferred to the publisher on init. The package builds cleanly against
devnet. `tests/pysui_token_tests.move` is still the commented-out boilerplate Sui CLI
generates — no Move unit tests written yet. A Python management layer (pysui-driven: publish,
mint, distribute) is planned but not yet added — its path within the repo is undecided.

Minting/transfer requires no custom Move wrapper: `sui::coin::mint_and_transfer<T>` is a
`public entry fun` on the system package, callable directly via a PTB against our
`TreasuryCap<PYSUI_TOKEN>` once published.

## Repository layout

```
pysui-token/               # repo root
  pysui_token/              # Sui Move package (`sui move new pysui_token`)
    Move.toml
    sources/pysui_token.move
    tests/pysui_token_tests.move
  console/                  # Python management console (pysui-driven)
```

## Commands

Standard Sui Move CLI commands, run from the **repo root** (`pysui-token/`):

```bash
sui move build -p pysui_token   # compile the package
sui move test -p pysui_token    # run Move unit tests (tests/pysui_token_tests.move)
sui client publish              # publish to the active environment (must be devnet for this project)
```

`Move.toml` has an `[environment]` entry pinning the devnet chain ID — this is required for
`sui move build`/`test` to resolve dependencies correctly; without it the CLI errors with
"Could not determine the correct dependencies to use for `devnet`".

## Design decisions locked so far

- **Distribution model**: admin-held `TreasuryCap` + `mint_and_transfer` to specific devnet
  addresses. No on-chain/shared faucet object.
- **Network**: devnet only.
- **Coin definition**: one-time witness -> `Coin<T>`, built via the `coin_registry`
  regulated-coin pattern (`coin_registry::new_currency_with_otw` + `make_regulated(true, ctx)`),
  producing a `DenyCapV2<T>` alongside the `TreasuryCap`. Regulated was chosen (not the plain
  `coin::create_currency` path) so that addresses/assets can be frozen via the deny-list —
  admin holds both caps, neither is shared/frozen.
- **Decimals**: `9`, matching SUI's native decimals.
- **Smallest unit name**: `PYST` — the project-defined name for one raw unit of `PYT`
  (`10^-9 PYT`), analogous to `MIST` for SUI. This is a documentation convention only; nothing
  in the Move module or `coin_registry` framework encodes or enforces it.
- **Management tooling**: pysui (dogfooded) — not the Sui CLI. A Python venv (`env/` in repo root) is being set up for the management console.

## Backlog

Backlog file: `~/.claude/projects/-Users-fastfrank-frankc01-pysui-token/memory/project_change_opportunities.md`

## Open items (see `.claude/session-handoff.md`)

- Move unit tests not yet written for `pysui_token.move`.
