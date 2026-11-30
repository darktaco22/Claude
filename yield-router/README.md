# yield-router: paper plan tracker

Watches the market every hour and runs a pretend $1,000 plan built from the research in `RESEARCH.md`.
No keys, no wallets, no real orders.

## What the plan does (`plan.json`)

| Part | Default | Rule |
|---|---|---|
| Lending reserve | 30% | USDC at the live median rate of large Kamino / Jupiter Lend pools. Pays for ladder buys. When a reversal stage fires, 1/3 of what's left above a 10% floor buys the stack coins. |
| Hedged stacks | SOL 40%, PUMP 10%, ZEC 10% | 2/3 in the coin + 1/3 as margin for an equal Hyperliquid short. Falling prices turn short profits into more coins. The hedge comes off in thirds as the reversal stages fire. |
| Buy ladders | SOL $60/50/40, PUMP, ZEC, NEET | Unhedged buys from the reserve when the spot price touches a level. Each level fires once. |
| Funding-gap hedge | 10% | Short the best funding venue (Hyperliquid or Lighter), long Gate, top token by trailing 7-day gap, re-picked weekly. |

Reversal stages (BTC-based, `bottom_signals.py`), in the order they must happen:
1. Capitulation: BTC MVRV < 1 or BTC funding < −5%/yr.
2. Inflation clearly falling: CPI down more than 1 point over 6 months.
3. BTC back above its 200-day average after 30+ days below (only counts after stage 1).

Also shown hourly: market mood and phase (`analog_2022.py`), the bottom-watch checklist, and a daily watchlist of
how Solana tokens held up in the bear market (`resilience_screen.py`).

## Run it

```bash
python3 yield-router/tracker.py           # one update
python3 yield-router/tracker.py --loop    # every hour until stopped
```

Output: `tracker_data/status.md` (read this), `daily.csv`, `state.json`, `snapshots.jsonl`.
Needs Python 3.10+ and `curl`. Nothing to install.

Alerts: set `ALERT_WEBHOOK_URL` to a Discord or Slack incoming-webhook URL to get a message on stage fires, ladder
buys, reserve deployments, liquidations and hedge switches.

GitHub Actions: `.github/workflows/paper-tracker.yml` runs it hourly and commits the data. GitHub only runs scheduled
workflows from the default branch. Add a repository secret `ALERT_WEBHOOK_URL` for alerts.

## Change the plan

Edit `plan.json` (shares must add to 1.0). To restart from scratch after big changes, delete `tracker_data/`.
