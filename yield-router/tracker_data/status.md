# Paper plan tracker (no real money)

Updated 2026-11-30 11:00 UTC. Settings: plan.json.

## The plan

**Total $999.57** from $1,000 (0 hours in; $/day shown after day 1). Reversal stages fired: 0/3 (none).

| Part | Value | What it holds |
|---|---|---|
| Lending reserve | $300.00 | USDC at 6.33% (median of 3 large Kamino/Jupiter Lend pools); +$0.00 earned |
| Funding-gap hedge | $99.97 | see Positions below |
| SOL hedged stack | $399.73 | **3.732 SOL**, short 3.732, hedge 100%, funding on short -5%/yr; unhedged would be $400.00 |
| PUMP hedged stack | $99.93 | **2.488e+04 PUMP**, short 2.488e+04, hedge 100%, funding on short +11%/yr; unhedged would be $100.00 |
| ZEC hedged stack | $99.93 | **0.08676 ZEC**, short 0.08676, hedge 100%, funding on short +11%/yr; unhedged would be $100.00 |

**Ladder levels** (unhedged buys from the reserve, DexScreener spot price):

- SOL $71.29: 67.66 (-5%), 50 (-30%), 40 (-44%), 25.85 (-64%), $20 each
- JUP $0.2437: 0.2048 (-16%), 0.1662 (-32%), 0.1371 (-44%), $8 each; also fires when SOL hits $67.66, $50, $40
- PUMP $0.002665: 0.002407 (-10%), 0.001671 (-37%), 0.001361 (-49%), $8 each; also fires when SOL hits $67.66, $50, $40
- ZEC $768.5: 658.7 (-14%), 480.5 (-37%), 392.5 (-49%), $8 each; also fires when SOL hits $67.66, $50, $40
- NEET $0.01915: 0.01756 (-8%), 0.01345 (-30%), $4 each; also fires when SOL hits $67.66, $50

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

## Support map

Strongest support in each band below the price, recomputed daily (support_levels.py). Ladder levels in plan.json stay fixed.
Backtest since 2023: support held clearly better than random levels for BTC (98% vs 63%) and ZEC (88% vs 76%), a little for PYTH, and no better than random for SOL, JUP and PUMP. Treat these as buy zones, not floors.

| Token | Price | Near (5-20%) | Mid (20-40%) | Deep (40-65%) | Moves with SOL (beta, corr) |
|---|---|---|---|---|---|
| SOL | 71.35 | 67.66 (-5%) | 49.95 (-30%) * | 25.85 (-64%) | - |
| BTC | 6e+04 | 5.591e+04 (-7%) | 4.063e+04 (-32%) | 2.694e+04 (-55%) | 0.57, 0.85 |
| PUMP | 0.00267 | 0.002407 (-10%) | 0.001671 (-37%) | 0.001361 (-49%) | 1.10, 0.50 |
| ZEC | 751.9 | 658.7 (-12%) | 480.5 (-36%) | 392.5 (-48%) | 1.40, 0.64 |
| JUP | 0.25 | 0.2048 (-18%) | 0.1662 (-34%) | 0.1371 (-45%) | 1.18, 0.68 |
| PYTH | 0.04579 | 0.03767 (-18%) | 0.03627 (-21%) | 0.02175 (-52%) * | 0.82, 0.51 |
| NEET | 0.01921 | 0.01756 (-9%) | 0.01345 (-30%) * | 0.009126 (-52%) * | 1.38, 0.47 |
| KMNO | 0.02279 | 0.02138 (-6%) | 0.01798 (-21%) | 0.01082 (-52%) * | 0.85, 0.49 |

\* no trading history in that band (midpoint shown).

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
| XPL | +34% | +11% | +11% | +11% | $23M | +1.0% | - | - |
| JUP | +22% | -9% | +0% | -2% | $6M | +3.7% | - | - |
| SKY | +20% | +11% | -6% | -15% | $4M | +8.9% | - | - |
| BCH | +14% | +3% | -24% | -19% | $4M | +2.6% | - | - |
| CASHCAT | +14% | +11% | - | -194% | $11M | +44.7% | - | - |
| HYPE | +10% | +10% | +11% | +8% | $1241M | +5.0% | - | - |
| ONDO | +9% | -23% | -5% | +6% | $8M | +1.2% | - | - |
| PUMP | +8% | +11% | +2% | -9% | $46M | +5.9% | - | - |
