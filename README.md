# Tavern Tab

**Split a shared bill on-chain, in the open.**

Built for the Gnome Tavern Hackathon by Gno.land (DoraHacks, submissions
close 2026-12-18 01:00 UTC).

## The problem

Groups split bills constantly — dinners, trips, shared houses — and
the record usually lives in one person's notes app or a chat thread
nobody can audit. Disagreements are not about money, they are about
whose memory wins.

## What Tavern Tab does

Tavern Tab is a Gno.land realm that keeps the shared ledger on-chain:

1. **Open a tab** — `CreateTab(title, yourName)`. The creator is the
   owner and first member.
2. **Members join** — `JoinTab(tabID, name)`, each from their own
   address. Identity is the address; the name is just a label.
3. **Record expenses** — `AddExpense(tabID, amount, note)`. Whoever
   paid for the group logs it. The realm splits the amount equally
   among the members present *at that moment* and freezes the shares,
   so late joiners never owe for earlier expenses.
4. **Read balances** — every member's net position (paid − owed) is
   rendered on the realm page and queryable via `BalanceOf`.
5. **Settle with the fewest payments** — the realm greedily matches
   debtors to creditors and prints a settlement plan with at most
   `members − 1` transfers.
6. **Close the tab** — the owner freezes it; balances and the plan
   stay readable forever.

Amounts are integer minor units (ugnot or cents). No floats anywhere:
a 100-unit expense split three ways is 34/33/33, deterministically,
and shares always sum exactly to the amount.

**No coins move through this realm.** It is a transparent ledger, not
a custodian — members settle between themselves, and the realm makes
the numbers impossible to argue with.

## Design choices

- **Validate before mutating.** In Gno, returning an error does not
  revert state, so every function checks all preconditions first.
- **Frozen shares.** Each expense stores its split at creation time,
  which makes balances a pure fold over history and late joins fair.
- **Deterministic everything.** Remainder units go to the earliest
  members; settlement matching follows join order. Same history, same
  plan, on every node and in every demo.
- **Guard rails.** Title/name/note length caps, 50 members and 500
  expenses per tab, amount bounds — a public realm should be boring
  to abuse.
- **Sanitized rendering.** User text goes through
  `p/nt/markdown/sanitize` before it reaches the page.

## Run it locally

Install the Gno toolchain (https://docs.gno.land/builders/getting-started/),
then from `taverntab/`:

```sh
gno fmt ./...
gno lint ./...
gno test ./... -v
gnodev .          # local chain + gnoweb at http://localhost:8888
```

No Gno toolchain handy? `python3 sim.py` in this directory mirrors the
exact split/balance/settlement rules and runs the same scenarios as
the `.gno` tests, printing the rendered tab. (It validates the
arithmetic, not the Gno compilation.)

## Deploy to testnet (Onyx)

1. Create a key: `gnokey add <name>` — keep the mnemonic safe.
2. Get test ugnot from https://faucet.gno.land (pick the Onyx testnet).
3. Set the module path in `taverntab/gnomod.toml` to your address
   namespace: `gno.land/r/<your-g1-addr>/taverntab`.
4. Deploy:

```sh
gnokey maketx addpkg \
  -pkgpath "gno.land/r/<your-g1-addr>/taverntab" \
  -pkgdir ./taverntab \
  -gas-fee 5000ugnot -gas-wanted 5000000 \
  -chainid onyx-1 -remote https://rpc.onyx.testnets.gno.land:443 \
  <name>
```

5. The realm page appears at
   `https://onyx.testnets.gno.land/r/<your-g1-addr>/taverntab`
   (verify the current testnet host/chain-id in the docs before
   submitting — testnets upgrade in place).

Then call `CreateTab`, `JoinTab` and `AddExpense` from the realm's
Actions tab in gnoweb or with `gnokey maketx call`.

## Status

- Realm code, tests and this README: done.
- `gno fmt` / `gno lint` / `gno test` (official v1.8.0 toolchain):
  all passing, 3/3 tests.
- Local arithmetic simulation (`sim.py`): passing.
- Testnet deployment: pending faucet funding for the deployer address
  `g1rwmhfptqjjk9lsv2atgdjwyhwv4fykr5xr9c78` (planned realm path
  `gno.land/r/g1rwmhfptqjjk9lsv2atgdjwyhwv4fykr5xr9c78/taverntab`).
  **Not yet deployed** — this README will be updated with the live
  link once it is.
- Mainnet deployment: pending organizer-provided GNOT under the
  hackathon's mainnet deployment program.

## Layout

```
taverntab/
  gnomod.toml        module path + language version
  types.gno          Member / Share / Expense / Tab
  taverntab.gno      CreateTab / JoinTab / AddExpense / CloseTab,
                     balances and settlement matching
  render.gno         gnoweb Markdown page
  taverntab_test.gno split, remainder and guard tests
sim.py               Python mirror of the rules (no toolchain needed)
SUBMISSION.md        DoraHacks submission draft + checklist
RULES.md             hackathon rules as verified, with sources
```
