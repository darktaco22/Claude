# yield-router: paper plan tracker

Watches the market every hour and runs a pretend $1,000 plan built from the research in `RESEARCH.md`.
No keys, no wallets, no real orders.

## What the plan does (`plan.json`)

One $1,000 book per coin (SOL, PUMP, ZEC, JUP, NEET, KMNO, MPLX, MET, WIF, BONK) plus $1,000 in the funding-gap hedge.

| Part of each book | Coins with a perp | Coins without |
|---|---|---|
| Hedged stack (coin + equal Hyperliquid short; falling prices turn short profits into more coins; the hedge comes off in thirds as the reversal stages fire) | 60% | - |
| Lending reserve (live USDC rate) | 40% | 100% |
| Ladder: each support level (near / mid / deep, computed when the book opens) buys 10% of the book, also when SOL touches SOL's matching level | from the reserve | from the reserve |
| Stage buys: each reversal stage buys 1/3 of the reserve above a 5% floor | from the reserve | from the reserve |

Add a coin: put its verified mint (and Hyperliquid perp name, if any) under `coins` in `plan.json`. It opens a
$1,000 book on the next run.

Flow chaser (`flow_scanner.py`, `flow_book.py`, `plan.json` -> `flow_chaser`): every hour, scan legitimate coins
(verified, mint/freeze off, liquidity, age, organic score, holder concentration) for organic buy volume above sell
volume in the last 1h, 6h and 24h; buy up to 5 at $200, exit on -8% / +15% / 24h / buying fading. Profits are banked
in USDC lending; only the original stake minus losses is re-used. `python3 flow_scanner.py` prints the current scan;
`--eval` checks whether buy pressure came before price gains.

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
