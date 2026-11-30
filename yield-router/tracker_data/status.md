# Paper plan tracker (no real money)

Updated 2026-11-30 11:00 UTC. Settings: plan.json.

## The plan

**Total $999.57** from $1,000 (0 hours in; $/day shown after day 1). Reversal stages fired: 0/3 (none).

| Part | Value | What it holds |
|---|---|---|
| Lending reserve | $300.00 | USDC at 6.33% (median of 3 large Kamino/Jupiter Lend pools); +$0.00 earned |
| Funding-gap hedge | $99.97 | see Positions below |
| SOL hedged stack | $399.73 | **3.727 SOL**, short 3.727, hedge 100%, funding on short -6%/yr; unhedged would be $400.00 |
| PUMP hedged stack | $99.93 | **2.485e+04 PUMP**, short 2.485e+04, hedge 100%, funding on short +11%/yr; unhedged would be $100.00 |
| ZEC hedged stack | $99.93 | **0.08641 ZEC**, short 0.08641, hedge 100%, funding on short +11%/yr; unhedged would be $100.00 |

**Ladder levels** (unhedged buys from the reserve, DexScreener spot price):

- SOL $71.37: 60 (-16%), 50 (-30%), 40 (-44%), $40 each
- PUMP $0.002665: 0.0022 (-17%), 0.0018 (-32%), 0.0014 (-47%), $15 each
- ZEC $765.7: 600 (-22%), 450 (-41%), 300 (-61%), $15 each
- NEET $0.01918: 0.015 (-22%), 0.011 (-43%), $10 each

## Market mood

Fear & Greed **19** (Extreme Fear). BTC $60,001 vs 50-day avg $73,392 (below: downtrend). In extreme fear the hedge still worked historically (gap +8.8%/yr), but more coins had negative funding.

**Phase: 1 Bear + Fed hiking.** Long BTC -13%/yr, short BTC -14%/yr (violent rallies hurt both), single-venue hedge -2%, lending +4%. Use: stablecoin lending as the core, plus the cross-exchange gap hedge on 1 token at 3x or less. No directional bets.

2022 turning-point checklist (in 2022-23 these came in roughly this order before the recovery):

| Signal | 2022-23 | Now |
|---|---|---|
| Inflation peaks and starts falling | CPI peaked Jun 2022 (9.0%) | CPI 4.1%, +0.1 pts vs 6 months ago ❌ |
| Capitulation: extreme fear | F&G hit 6 (Jun 2022) | F&G 30-day avg 20 ❌ |
| Deep drawdown | BTC -73% from high at the Nov 2022 bottom | BTC -39% from 12-month high ❌ |
| BTC back above its 200-day average | Jan 13 2023 | $60,001 vs $71,646 ❌ |
| Fed stops hiking | Last hike Jul 2023 (6 months after the turn) | Fed 4.00%, +0.25 in 6 months ❌ |

One past cycle is a guide, not a forecast. The 2026 hikes are far smaller than 2022 (+0.25 vs +4.25 points).

## Bottom watch: 3-stage long-term buying plan

Data as of 2026-11-29. BTC $59,675, -52% from its all-time high. Backtest (2018, 2020, 2022): this plan paid 22-73% above the exact bottom and turned $1k into $4.5-4.9k two years after it.

| Stage (1/3 each) | Trigger | Now |
|---|---|---|
| 1 Capitulation | MVRV < 1 or funding < -5%/yr (funding fired 10 days before the 2022 bottom; MVRV 5 months early) | MVRV 1.13, funding +2.1%/yr ❌ |
| 2 Inflation clearly falling | CPI down >1 pt over 6 months (fired 1-65 days after each bottom) | CPI 3.7% ❌ |
| 3 Trend turns | BTC back above its 200-day average after 30+ days below | $59,675 vs $71,599 ❌ |

Other context: below the 200-week average ($68,327) ✅ - rare, but in 2022 it fired 5 months early.
Long-term buys only; this is a plan to test on paper, not a prediction.

## Watchlist

Bear-market resilience of Solana tokens (resilience_screen.py, refreshed daily). Higher score = held up better vs SOL, smaller drop from the 12-month high, steadier, real revenue.

| Token | Price | 180d vs SOL | 90d vs SOL | From 12m high | Revenue 30d | Perp | Score |
|---|---|---|---|---|---|---|---|
| JUP | 0.25 | +34% | +61% | -33% | $6.6M | yes | +5.2 |
| cbBTC | 6e+04 | -7% | +10% | -38% | - | yes | +2.8 |
| KMNO | 0.02272 | +46% | +35% | -54% | $0.6M | no | +2.7 |
| JitoSOL | 93.79 | +3% | +1% | -41% | $0.4M | no | +2.5 |
| PYTH | 0.04579 | +24% | +33% | -51% | - | yes | +2.4 |
| PUMP | 0.00267 | +70% | -14% | -59% | $27.5M | yes | +1.8 |
| ZEC | 751.9 | +28% | +28% | -55% | - | yes | +1.6 |
| SOL | 71.35 | +0% | +0% | -51% | - | yes | +1.5 |
| RENDER | 1.306 | -33% | +32% | -49% | - | yes | +1.3 |
| MET | 0.1556 | +24% | +14% | -65% | $2.1M | yes | +0.8 |
| WIF | 0.1368 | -19% | +0% | -69% | - | yes | -0.8 |
| PENGU | 0.004372 | -34% | -28% | -67% | - | yes | -2.0 |
| POPCAT | 0.02723 | -43% | -25% | -76% | - | yes | -2.5 |
| BONK | 0.002063 | -57% | -1% | -83% | - | yes | -2.7 |
| JTO | 0.2239 | -58% | -27% | -73% | $0.4M | yes | -2.9 |
| FARTCOIN | 0.07769 | -40% | -36% | -83% | - | yes | -3.6 |
| TRUMP | 0.7088 | -62% | -58% | -88% | - | yes | -5.1 |

## Funding-gap hedge

**Equity $99.97** (start $100), avg $/day shown after the first full day. Liquidations 0, margin moves 0, switches 0.

### Positions

| Token | Short on | Notional/leg | Opened |
|---|---|---|---|
| XMR | Lighter | $150 | 11-30 11:00 |

### Right now: biggest Hyperliquid-vs-Gate gaps (annualized)

| Token | Gap | Lighter | Binance | Bybit | OI | 24h chg | CoinGecko trending | DexScreener boost |
|---|---|---|---|---|---|---|---|---|
| XPL | +33% | +11% | +11% | +11% | $23M | +1.7% | - | - |
| SKY | +20% | +11% | -4% | -12% | $4M | +10.0% | - | - |
| BCH | +15% | +6% | -24% | -17% | $4M | +3.4% | - | - |
| JUP | +14% | -4% | +1% | +1% | $6M | +4.9% | - | - |
| CASHCAT | +12% | +11% | - | -201% | $11M | +44.8% | - | - |
| HYPE | +11% | +7% | +11% | +8% | $1246M | +6.3% | - | - |
| ONDO | +8% | -23% | -4% | +8% | $8M | +1.8% | - | - |
| NEAR | +8% | +11% | +11% | -1% | $105M | +3.9% | - | - |
