# solana-split-buy

Buys a Solana token as several smaller swaps spaced out over time, routed through Jupiter. It only buys, from one wallet.

## What splitting does and doesn't save

- **Saves:** price impact and slippage. A large buy into a thin pool moves the price against you. Several smaller buys
  give the pool time to rebalance between them.
- **Doesn't save:** network fees. Each buy is its own transaction, so 5 buys cost about 5x the base fee plus priority
  fee. That's usually tiny (a fraction of a cent each). Splitting pays off only when price impact is the bigger cost.
  Run the dry run first: if a single buy already quotes under ~0.5% impact, splitting gains little.

## Setup

```bash
npm install
cp .env.example .env   # fill in OUTPUT_MINT, TOTAL_SOL, KEYPAIR_PATH
npm run buy            # dry run: real quotes, no trades
```

Set `DRY_RUN=false` in `.env` to trade for real. Press Ctrl+C once to stop after the current buy.

## Safety checks

- Skips any buy whose quoted price impact is above `MAX_PRICE_IMPACT_PCT`.
- Caps the priority fee per transaction (`MAX_PRIORITY_LAMPORTS`).
- Checks your balance up front and keeps `MIN_SOL_RESERVE` for fees.
- Stops after 3 failed buys in a row.

Keep `.env` and your keypair out of git (`.gitignore` covers `.env`). Use a dedicated wallet holding only what you plan
to spend.

## No-code alternative

Jupiter's own Recurring (DCA) feature in jup.ag does the same thing on-chain without running a script.
