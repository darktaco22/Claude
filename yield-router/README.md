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

Two systems:
- **Long-term** (the coin books above): accumulate through the bear market, hold into the bull run.
- **Short-term runner book** (`flow_scanner.py`, `social_scan.py`, `flow_book.py`, `plan.json` -> `flow_chaser`), hourly:
  legitimate coins (verified, mint/freeze off, liquidity, age, organic score, holder concentration) with organic buy
  volume above sell volume in the last 1h and 6h (not net selling over 24h), price rising this hour (not already up
  >50% in a day), and on at least 2 attention sources: Jupiter / GeckoTerminal trending, CoinGecko trending, pump.fun
  live, DexScreener community takeovers, news RSS (CoinDesk, Cointelegraph, Decrypt, The Block), public Telegram channels.
  Buys up to 5 at $200. Exits: −15% stop; half sold at +25% (stop moves to entry), rest at +50%; 72h max.
  Profits are banked in USDC and fed into the long-term books every 7 days.
  Narrative sleeve (`narrative_scan.py`): today's topics from news, Telegram, Google Trends, CoinGecko (and X via J7)
  -> Solana coins themed on them, new launches included -> strict new-coin checks (mint/freeze off, liquidity, holders,
  top holders, creator holdings and past launches, organic buyers) -> up to 5 x $50, -25% stop, half at +25%, rest at
  +50%, 24h max. It also starts from coins that are moving now (pump.fun, Jupiter, GeckoTerminal, DexScreener) and reads
  each coin's story (description, the X post it links to via fxtwitter, website) to link it to today's topics, learning
  related words (anthropic -> quantum, cryptography), and flags viral linked posts (5,000+ likes) and revivals.
  `python3 narrative_scan.py` prints today's topics, linked movers and themed coins.
  `python3 social_scan.py` / `python3 flow_scanner.py` print the current scans.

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

## Optional: X / social attention via J7Tracker

`j7_feed.py` listens to J7Tracker's documented Feed API with your own account (its docs allow server-side use of
your own account). J7 matches contract addresses in posts from tracked X / social accounts and sends the token
(mint, symbol, market cap). Mentions go to `tracker_data/j7_mentions.jsonl`, and `social_scan.py` adds up to 3
attention points for the number of distinct accounts posting about a token in the last 24 hours.

1. Create a J7Tracker account and log in at https://j7tracker.io (use a separate login for the script).
2. Copy the `__Host-j7_rt` cookie for core.j7tracker.io into `~/.j7_refresh_token` (`chmod 600`). It works like a
   password: never commit it or paste it into chat. It rotates on every refresh; the script saves the newest one.
3. `pip install "python-socketio[client]"`, then run `python3 yield-router/j7_feed.py` next to the tracker.

The rotating token is why this runs on your own machine rather than in GitHub Actions.

## Change the plan

Edit `plan.json` (shares must add to 1.0). To restart from scratch after big changes, delete `tracker_data/`.
