# Paper plan tracker (no real money)

Updated 2026-12-01 18:00 UTC. Settings: plan.json.

## LONG-TERM: coin books

**Total $11,040.61** from $11,000 (10 coin books of $1,000 + $1,000 funding-gap hedge), avg **$+33.61/day** over 1.2 days. Lending rate 5.47%. Reversal stages fired: 0/3.

| Coin | Value | vs bought at start | Price (start) | Holdings | Reserve | Ladder levels (filled ✓) |
|---|---|---|---|---|---|---|
| SOL | $1,003.01 | $1,024.51 | $73.03 ($71.28) | 5.604 hedged 100% | $400.08 | 67.66 (-7%), 50.00 (-32%), 40.00 (-45%), 25.85 (-65%) |
| PUMP | $1,016.04 | $1,109.69 | $0.002944 ($0.002653) | 1.501e+05 hedged 100% | $400.08 | 0.002407 (-18%), 0.001671 (-43%), 0.00136 (-54%) |
| ZEC | $1,010.71 | $1,109.74 | $855.32 ($770.74) | 0.5185 hedged 100% | $400.08 | 658.71 (-23%), 480.50 (-44%), 392.55 (-54%) |
| JUP | $1,004.97 | $1,031.76 | $0.2469 ($0.2393) | 1669 hedged 100% | $400.08 | 0.2048 (-17%), 0.1662 (-33%), 0.1371 (-44%) |
| NEET | $1,000.19 | $1,172.54 | $0.02229 ($0.01901) | none yet | $1,000.19 | 0.01756 (-21%), 0.01331* (-40%), 0.00903* (-59%) |
| KMNO | $1,000.19 | $1,030.78 | $0.02344 ($0.02274) | none yet | $1,000.19 | 0.02138 (-9%), 0.01798 (-23%), 0.0108* (-54%) |
| MPLX | $1,000.19 | $1,008.84 | $0.05251 ($0.05205) | none yet | $1,000.19 | 0.04906 (-7%), 0.03196 (-39%), 0.02763 (-47%) |
| MET | $1,002.14 | $1,101.25 | $0.1762 ($0.16) | 2487 hedged 100% | $400.08 | 0.1502 (-15%), 0.1245 (-29%), 0.09429 (-46%) |
| WIF | $1,002.33 | $1,009.46 | $0.1387 ($0.1374) | 2902 hedged 100% | $400.08 | 0.1113 (-20%), 0.09618* (-31%), 0.066 (-52%) |
| BONK | $1,002.80 | $1,051.52 | $2.184e-06 ($2.077e-06) | 1.922e+05 hedged 100% | $400.08 | 1.95e-06 (-11%), 1.454e-06* (-33%), 9.866e-07* (-55%) |

'vs bought at start' = value if the whole $1,000 had bought the coin on day 1. * = no trading history at that level. Alts' level i also fires when SOL touches SOL's level i.

**Recent events:**

- 11-30 13:00 opened PUMP book: $1,000, levels 0.002407, 0.001671, 0.00136
- 11-30 13:00 opened ZEC book: $1,000, levels 658.71, 480.50, 392.55
- 11-30 13:00 opened JUP book: $1,000, levels 0.2048, 0.1662, 0.1371
- 11-30 13:00 opened NEET book: $1,000, levels 0.01756, 0.01331, 0.00903
- 11-30 13:00 opened KMNO book: $1,000, levels 0.02138, 0.01798, 0.0108
- 11-30 13:00 opened MPLX book: $1,000, levels 0.04906, 0.03196, 0.02763
- 11-30 13:00 opened MET book: $1,000, levels 0.1502, 0.1245, 0.09429
- 11-30 13:00 opened WIF book: $1,000, levels 0.1113, 0.09618, 0.066
- 11-30 13:00 opened BONK book: $1,000, levels 1.95e-06, 1.455e-06, 9.87e-07
- 11-30 13:00 opened BONK book: $1,000, levels 1.95e-06, 1.454e-06, 9.866e-07

## LONG-TERM: SOL daily allocator (paper, next to the live SOL book)

**$1,000.01** from $1,000 (paper, started 2026-12-01); the live SOL book is $1,003.01. Now: hedge 60%, lend 40%.
Rule: 100% staked SOL while SOL is above both its 50-day and 200-day averages; otherwise the live plan mix (longterm_allocator.py: beat the live rule in 32/54 start dates since 2018, median +4.6%).

| Day | Decision | Why | Fear/greed | Attention | News volume | News tone |
|---|---|---|---|---|---|---|
| 2026-12-01 | opened | SOL $72.54 below its 50-day ($88.27), below its 200-day ($87.48): live plan mix (0/3 stages) | 12 | 0.9x | 0.18x | -0.19 |

Attention and news volume are vs their past-year median (1.0x = normal). Tone: last 7 days minus the 90-day norm.

## SHORT-TERM: runner book (paper): trending legit coins with organic buying; profits banked and fed to the long-term books

**$1,011.27** from $1,000: working $884.88, in positions $100.32, **banked in USDC $26.07**, fed into the long-term books so far $0.00, avg $+10.41/day.
Closed trades 4, won 2 (50%), total P&L $+10.95.
Rules: legit coins with organic buy/sell >= 1.15 in 1h and 6h (>= 1 in 24h), price rising this hour, not up >50% in 24h, on >= 2 trending/social/news sources. Exit: -20% stop; half at +25% (stop -> entry), rest at +50%; 72h max. Banked profit feeds the long-term books every 7 days. New buys only in a hot market: SOL $73.07 vs 20-day avg $72.75 (up); memecoins trending in 48h: 1 (TRUMP). Now: 20 coins pass the legitimacy checks, 4 with consistent buy pressure.

| Holding | Type | Bought | $ | Why |
|---|---|---|---|---|
| ZEC | narrative | 12-01 17:00 | $50 | topic 'zcash' |
| paws | narrative | 12-01 17:00 | $50 | topic 'snow leopard paws at you' |

**Today's topics** (news, Telegram, Google Trends, CoinGecko, X via J7): huang (4chan /biz/, google news, news); anthropic (4chan /biz/, hacker news, news); zcash (coingecko, coinmarketcap search, news); trump (4chan /biz/, google news, news); hyperliquid (coingecko, coinmarketcap search, news); jensen (4chan /biz/, google news, news); schumer (google news, polymarket, x trends); michael caine (google news, mastodon, x trends); binance (4chan /biz/, news, telegram); senate (google news, news, polymarket)

Coins themed on those topics: 225 found, 0 pass the organic / safety checks for new coins. Narrative sleeve: up to 5 x $50, -25% stop, half at +25%, rest at +50%, 24h max.

| Top organic flow now | buy/sell 1h | 6h | 24h | attention |
|---|---|---|---|---|
| MASK | 6.92 | 5.66 | 1.10 | 0 |
| TROLL | 2.93 | 1.15 | 2.51 | 2 |
| USELESS | 3.67 | 1.22 | 1.25 | 3 |
| JUP | 2.26 | 0.98 | 1.35 | 0 |
| CATE | 1.58 | 1.21 | 1.74 | 2 |
| SI | 1.55 | 1.42 | 1.38 | 3 |
| PUMP | 1.33 | 1.44 | 1.25 | 3 |
| VINE | 2.04 | 0.86 | 0.79 | 0 |

| Most attention now (any token) | score | news | Telegram | trending lists |
|---|---|---|---|---|
| None | 3 | 0 | 0 | geckoterminal 1h, geckoterminal 24h, geckoterminal 6h |
| SI | 3 | 0 | 0 | geckoterminal 1h, geckoterminal 24h, geckoterminal 6h |
| STONK | 3 | 0 | 0 | geckoterminal 1h, geckoterminal 24h, geckoterminal 6h |
| None | 3 | 0 | 0 | geckoterminal 1h, geckoterminal 24h, geckoterminal 6h |
| USELESS | 3 | 0 | 0 | geckoterminal 1h, geckoterminal 24h, geckoterminal 6h |
| None | 3 | 0 | 0 | geckoterminal 1h, geckoterminal 24h, geckoterminal 6h |
| None | 3 | 0 | 0 | geckoterminal 1h, geckoterminal 24h, geckoterminal 6h |
| mihao | 3 | 0 | 0 | geckoterminal 1h, geckoterminal 24h, geckoterminal 6h |

Backtest (runner_portfolio.py / runner_regime.py, 16 memecoins, 208 days, $1,000): 10 slots with the hot-market filter +$225 (+$1.08/day, 50 trades); without the filter -$3. Losing stretches happen (May-Aug 2026 lost money with every exit rule).

Last trades: Squishy second target $+22.45; MYRO stop-loss $-15.01; ANTHROPIC time limit $+3.62; SPCX time limit $-0.11

## SHORT-TERM: pump-short sleeve (paper): short meme perps after a pump starts to fade

**$500.00** from $500 (paper). Rule: after a +50% pump in 72h, short at 1x once it closes 15% below its top; stop +25%, target -50%, 7 days max (short_pumps.py: 99 trades, 68% won, +5.3%/trade, worst -29%).
Closed 0; banked $0.00.


## Trend finder: runner post-mortem (daily self-check of the sources)

    2 runners logged; matched a tracked topic: 0; picked by the scanner: 0; passed checks: 0
    sources that carried runner themes: 
    source weights: 
    runner words: 
      SLOP       +3492%  mcap $188,556  NO TOPIC (blind spot)
      geeg       +275%  mcap $115,312  NO TOPIC (blind spot)

## Market mood

Fear & Greed **12** (Extreme Fear). BTC $59,587 vs 50-day avg $72,909 (below: downtrend). In extreme fear the hedge still worked historically (gap +8.8%/yr), but more coins had negative funding.

**Phase: 1 Bear + Fed hiking.** Long BTC -13%/yr, short BTC -14%/yr (violent rallies hurt both), single-venue hedge -2%, lending +4%. Use: stablecoin lending as the core, plus the cross-exchange gap hedge on 1 token at 3x or less. No directional bets.

2022 turning-point checklist (in 2022-23 these came in roughly this order before the recovery):

| Signal | 2022-23 | Now |
|---|---|---|
| Inflation peaks and starts falling | CPI peaked Jun 2022 (9.0%) | CPI 4.1%, +0.1 pts vs 6 months ago ❌ |
| Capitulation: extreme fear | F&G hit 6 (Jun 2022) | F&G 30-day avg 19 ❌ |
| Deep drawdown | BTC -73% from high at the Nov 2022 bottom | BTC -39% from 12-month high ❌ |
| BTC back above its 200-day average | Jan 13 2023 | $59,587 vs $71,538 ❌ |
| Fed stops hiking | Last hike Jul 2023 (6 months after the turn) | Fed 4.00%, +0.25 in 6 months ❌ |

One past cycle is a guide, not a forecast. The 2026 hikes are far smaller than 2022 (+0.25 vs +4.25 points).

## Bottom watch: 3-stage long-term buying plan

Data as of 2026-11-30. BTC $59,584, -52% from its all-time high. Backtest (2018, 2020, 2022): this plan paid 22-73% above the exact bottom and turned $1k into $4.5-4.9k two years after it.

| Stage (1/3 each) | Trigger | Now |
|---|---|---|
| 1 Capitulation | MVRV < 1 or funding < -5%/yr (funding fired 10 days before the 2022 bottom; MVRV 5 months early) | MVRV 1.13, funding +1.8%/yr ❌ |
| 2 Inflation clearly falling | CPI down >1 pt over 6 months (fired 1-65 days after each bottom) | CPI 3.7% ❌ |
| 3 Trend turns | BTC back above its 200-day average after 30+ days below | $59,584 vs $71,491 ❌ |

Other context: below the 200-week average ($68,353) ✅ - rare, but in 2022 it fired 5 months early.
Long-term buys only; this is a plan to test on paper, not a prediction.

## Support map

Recomputed daily (support_levels.py). Since 2023 support held clearly better than random levels for BTC and ZEC, a little for PYTH, and not for SOL, JUP or PUMP: treat these as buy zones, not floors.

| Coin | Price | Near (5-20%) | Mid (20-40%) | Deep (40-65%) |
|---|---|---|---|---|
| SOL | 73.48 | 67.66 (-8%) | 51.44 (-30%)* | 25.84 (-65%) |
| PUMP | 0.002961 | 0.002613 (-12%) | 0.001883 (-36%) | 0.001671 (-44%) |
| ZEC | 839.72 | 773.10 (-8%) | 536.88 (-36%) | 480.51 (-43%) |
| JUP | 0.2475 | 0.2048 (-17%) | 0.1662 (-33%) | 0.1371 (-45%) |
| NEET | 0.02082 | 0.01875 (-10%) | 0.01549 (-26%) | 0.00989 (-52%)* |
| KMNO | 0.02401 | 0.02204 (-8%) | 0.01798 (-25%) | 0.0114 (-52%)* |
| MET | 0.177 | 0.1649 (-7%) | 0.1245 (-30%) | 0.09429 (-47%) |
| WIF | 0.1394 | 0.122 (-12%)* | 0.1113 (-20%) | 0.066 (-53%) |
| BONK | 2.187e-06 | 1.95e-06 (-11%) | 1.531e-06 (-30%)* | 1.039e-06 (-53%)* |

## Watchlist

Bear-market resilience (resilience_screen.py, daily): performance vs SOL, drop from the 12-month high, volatility, revenue.

| Token | Price | 180d vs SOL | 90d vs SOL | From 12m high | Revenue 30d | Perp | Score |
|---|---|---|---|---|---|---|---|
| JUP | 0.2477 | +22% | +60% | -34% | $6.5M | yes | +5.2 |
| cbBTC | 5.959e+04 | -8% | +6% | -39% | - | yes | +2.9 |
| ZEC | 845.1 | +34% | +40% | -49% | - | yes | +2.8 |
| PYTH | 0.04657 | +24% | +23% | -50% | - | yes | +2.4 |
| PUMP | 0.002808 | +57% | -12% | -57% | $27.5M | yes | +2.0 |
| MET | 0.1749 | +30% | +26% | -61% | $2.1M | yes | +1.9 |
| SOL | 72.54 | +0% | +0% | -51% | - | yes | +1.8 |
| RENDER | 1.306 | -40% | +26% | -49% | - | yes | +1.3 |
| WIF | 0.1403 | -27% | -0% | -68% | - | yes | -0.7 |
| PENGU | 0.004479 | -38% | -27% | -66% | - | yes | -1.7 |
| POPCAT | 0.02765 | -46% | -26% | -75% | - | yes | -2.3 |
| BONK | 0.002156 | -58% | +0% | -82% | - | yes | -2.3 |
| JTO | 0.2374 | -63% | -22% | -71% | $0.4M | yes | -2.6 |
| FARTCOIN | 0.08355 | -43% | -31% | -82% | - | yes | -3.2 |
| TRUMP | 0.7462 | -63% | -55% | -88% | - | yes | -4.7 |

## Funding-gap hedge

**Equity $998.04** (start $1000), avg **$-1.62/day**. Liquidations 0, margin moves 0, switches 0.

### Positions

| Token | Short on | Notional/leg | Opened |
|---|---|---|---|
| XMR | Lighter | $1500 | 11-30 13:00 |

### Right now: biggest Hyperliquid-vs-Gate gaps (annualized)

| Token | Gap | Lighter | Binance | Bybit | OI | 24h chg | CoinGecko trending | DexScreener boost |
|---|---|---|---|---|---|---|---|---|
| PONS | +118% | +11% | +11% | +6% | $7M | +0.7% | - | - |
| BERA | +62% | -272% | -273% | -225% | $2M | +10.0% | - | - |
| WLFI | +43% | +11% | -44% | +4% | $9M | +13.5% | 3 | - |
| TRUMP | +38% | -145% | -82% | -66% | $16M | +22.9% | 2 | - |
| USELESS | +29% | +3% | +11% | +11% | $4M | +22.7% | - | - |
| ETHFI | +28% | +11% | +11% | +2% | $10M | +10.1% | - | - |
| CASHCAT | +24% | +11% | - | +5% | $10M | +0.5% | - | - |
| UNI | +23% | +11% | +4% | +0% | $23M | +5.9% | - | - |
