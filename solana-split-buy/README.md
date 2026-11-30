# solana-split-buy

Two small scripts for buying a Solana token through Jupiter from one wallet. Both only buy, and both are dry runs
(real quotes, no trades) until you set `DRY_RUN=false`.

| Script | Command | What it does |
|---|---|---|
| `split-buy.mjs` | `npm run buy` | Spends `TOTAL_SOL` as `NUM_BUYS` smaller buys, `INTERVAL_SEC` apart |
| `backtest.mjs` | `npm run backtest -- <mint>` | Tests trading strategies on the token's real price history (no wallet needed) |
| `floor-buy.mjs` | `npm run floor` | Waits and buys `BUY_SOL` whenever the token is at or below `FLOOR_PRICE`, until `BUDGET_SOL` is spent |

## Setup

```bash
npm install
cp .env.example .env   # fill in OUTPUT_MINT, KEYPAIR_PATH and the settings for the script you use
npm run buy            # or: npm run floor
```

Press Ctrl+C once to stop after the current step.

## split-buy: what splitting does and doesn't save

- **Saves:** price impact. A large buy into a thin pool moves the price against you. Spacing smaller buys out gives
  the pool time to rebalance between them.
- **Doesn't save:** network fees. Each buy is its own transaction, so 5 buys cost about 5x the (tiny) fee.

## floor-buy: holding a floor

The bot checks the price you would actually pay for one `BUY_SOL` chunk, including that chunk's own price impact,
and buys only if it is at or below `FLOOR_PRICE`. So no buy ever fills above the floor; it behaves like a standing
limit order. It stops for good once `BUDGET_SOL` is spent.

Things to know before running it:

- **A floor holds only as long as the budget lasts.** If holders want out below your floor, they will sell into it
  until the budget is gone, and then the price falls anyway. Size `BUDGET_SOL` as money you are fine owning the token
  with.
- **Price** is in SOL per whole token. To find a sensible value, run a dry run with a very high `FLOOR_PRICE`: the log
  prints the current price.
- **If you are buying for a project**, from its treasury or on its behalf, say so publicly (wallet address, budget,
  rules). Undisclosed project buybacks mislead other buyers and can be illegal in some places. Disclosed ones are
  normal and tend to build more trust.
- Keep `MAX_PRICE_IMPACT_PCT` low and `BUY_SOL` small compared with the pool, so each buy doesn't overshoot.

## backtest: does a strategy actually make money?

```bash
npm run backtest -- <token mint>                       # 1h candles, ~4 months
npm run backtest -- <mint> --timeframe hour --aggregate 4 --pages 3
npm run backtest -- <mint> --timeframe minute --aggregate 15 --fee 1
```

It pulls free candle data from GeckoTerminal (the token's most liquid pool) and tests three long-only strategies:
SMA crossover, RSI dip-buy and breakout. For each strategy it picks the best settings on the first 70% of the history,
then runs those settings on the last 30%, which they never saw. That **TEST** column is the honest number; compare it
with buy & hold.

The simulation fills trades at the next candle's open (no peeking ahead) and charges `--fee` percent per side (default
0.5%, covering swap fee and slippage; use 1-2% for small, thin tokens).

Expect most results to be "don't trade this". That's the point: it costs nothing to find out.

## Safety checks (split-buy and floor-buy)

- Skip any buy whose quoted price impact is above `MAX_PRICE_IMPACT_PCT`.
- Cap the priority fee per transaction (`MAX_PRIORITY_LAMPORTS`).
- Check the balance up front and keep `MIN_SOL_RESERVE` for fees.
- Stop after repeated errors.

Keep `.env` and your keypair out of git (`.gitignore` covers `.env`). Use a dedicated wallet holding only what you plan
to spend.

## No-code alternatives

On jup.ag: Recurring (DCA) does what split-buy does, and Limit Orders at your floor price do what floor-buy does,
on-chain without running anything.
