# Paper plan tracker (no real money)

Updated 2026-12-01 21:00 UTC. Settings: plan.json.

## LONG-TERM: coin books

**Total $999.46** from $1,000 (6 coin books by weight). 0 hours in. Lending rate 5.47%. Reversal stages fired: 0/3.

| Coin | Value | vs bought at start | Price (start) | Holdings | Reserve | Ladder levels (filled ✓) |
|---|---|---|---|---|---|---|
| SOL | $399.69 | $399.35 | $73.18 ($73.30) | 2.18 hedged 100% | $160.00 | 67.66 (-8%), 50.00 (-32%), 40.00 (-45%), 25.85 (-65%) |
| NEET | $150.00 | $149.93 | $0.02298 ($0.02299) | none yet | $150.00 | 0.0217 (-6%), 0.01756 (-24%), 0.01092* (-52%) |
| ZEC | $149.90 | $149.47 | $847.13 ($850.15) | 0.0706 hedged 100% | $60.00 | 773.10 (-9%), 536.88 (-37%), 480.51 (-43%) |
| USELESS | $100.00 | $100.42 | $0.09489 ($0.09449) | none yet | $100.00 | 0.08348 (-12%), 0.06273 (-34%), 0.04488* (-53%) |
| PUMP | $99.93 | $100.00 | $0.00294 ($0.00294) | 1.353e+04 hedged 100% | $40.00 | 0.002613 (-11%), 0.001883 (-36%), 0.001671 (-43%) |
| JUP | $99.94 | $99.88 | $0.2434 ($0.2437) | 163.9 hedged 100% | $40.00 | 0.2048 (-16%), 0.1662 (-32%), 0.1371 (-44%) |

'vs bought at start' = value if the whole $1,000 had bought the coin on day 1. * = no trading history at that level. Alts' level i also fires when SOL touches SOL's level i.

**Recent events:**

- 12-01 21:00 plan restarted: 2026-12-01 real size: $1,000 + weekly deposits
- 12-01 21:00 opened SOL book: $400, levels 67.66, 50.00, 40.00, 25.85
- 12-01 21:00 opened NEET book: $150, levels 0.0217, 0.01756, 0.01092
- 12-01 21:00 opened ZEC book: $150, levels 773.10, 536.88, 480.51
- 12-01 21:00 opened USELESS book: $100, levels 0.08348, 0.06273, 0.04488
- 12-01 21:00 opened PUMP book: $100, levels 0.002613, 0.001883, 0.001671
- 12-01 21:00 opened JUP book: $100, levels 0.2048, 0.1662, 0.1371

## LONG-TERM: SOL daily allocator (paper, next to the live SOL book)

**$1,000.04** from $1,000 (paper, started 2026-12-01); the live SOL book is $399.69. Now: hedge 60%, lend 40%.
Rule: 100% staked SOL while SOL is above both its 50-day and 200-day averages; otherwise the live plan mix (longterm_allocator.py: beat the live rule in 32/54 start dates since 2018, median +4.6%).

| Day | Decision | Why | Fear/greed | Attention | News volume | News tone |
|---|---|---|---|---|---|---|
| 2026-12-01 | opened | SOL $72.54 below its 50-day ($88.27), below its 200-day ($87.48): live plan mix (0/3 stages) | 12 | 0.9x | 0.18x | -0.19 |

Attention and news volume are vs their past-year median (1.0x = normal). Tone: last 7 days minus the 90-day norm.

## LONG-TERM: narrative coins to watch (like NEET)

Coins like NEET: 9+ months old, 2+ comebacks of +100% off a 30-day low, real volume on 80%+ of days, holding up vs SOL (180 days no worse than -25%). Bought only when SOL/BTC or the coin reaches a support level AND attention returns. Checked 10 candidates on 2026-12-01.

| Coin | Age | Market cap | Holders (30d) | Comebacks | vs SOL 90d / 180d / since launch | Worst drop vs SOL's (180d) | Attention now |
|---|---|---|---|---|---|---|---|
| USELESS | 570d | $95,149,607 | 70,983 (-) | 3 | +6% / +16% / +179% | 1.83x | 2.4x volume, above 7d avg, holders +1.5% **ATTENTION BACK** |
| neet | 584d | $23,001,970 | 35,756 (-) | 2 | +12% / -13% / +0% | 1.45x | 0.7x volume, above 7d avg, holders +0.3% |

## LONG-TERM: attention LP (pool fees on trending assets, paper)

Earn pool fees on an asset while attention and volume are high (paper, $1,000 per book). LP value = sqrt(price move) + real pool fees x our share; hedged = LP + short of its ANT half on Hyperliquid (real funding). LP books exit to lending when 24h volume < 2x pool TVL.

| Asset | Since | Price | LP | LP + hedge | Spot | Fees earned | Volume/TVL 24h |
|---|---|---|---|---|---|---|---|
| ANT | 12-01 20:00 | $111.97 -> $110.31 | $992.99 | $1,000.40 | $985.15 | $0.44 / $0.44 (funding $-0.01) | 3.9x |

## SHORT-TERM: runner book (paper): trending legit coins with organic buying; profits banked and fed to the long-term books

**$1,025.22** from $1,000: working $784.88, in positions $214.28, **banked in USDC $26.07**, fed into the long-term books so far $0.00, avg $+20.88/day.
Closed trades 4, won 2 (50%), total P&L $+10.95.
Rules: legit coins with organic buy/sell >= 1.15 in 1h and 6h (>= 1 in 24h), price rising this hour, not up >50% in 24h, on >= 2 trending/social/news sources. Exit: -20% stop; half at +25% (stop -> entry), rest at +50%; 72h max. Banked profit feeds the long-term books every 7 days. New buys only in a hot market: SOL $73.59 vs 20-day avg $72.68 (up); memecoins trending in 48h: 3 (BOME, TRUMP, kBONK). Now: 17 coins pass the legitimacy checks, 2 with consistent buy pressure.

| Holding | Type | Bought | $ | Why |
|---|---|---|---|---|
| ZEC | narrative | 12-01 17:00 | $50 | topic 'zcash' |
| paws | narrative | 12-01 17:00 | $50 | topic 'snow leopard paws at you' |
| Huss | narrative | 12-01 20:00 | $50 | topic 'huss' |
| WLFI | narrative | 12-01 20:00 | $50 | topic 'wlfi' |

**Today's topics** (news, Telegram, Google Trends, CoinGecko, X via J7): michael caine (bluesky, google news, hacker news); schumer (google news, polymarket, x trends); anthropic (4chan /biz/, google news, hacker news); huang (4chan /biz/, google news, news); trump (4chan /biz/, google news, news); jensen (4chan /biz/, google news, news); hyperliquid (coingecko, coinmarketcap search, news); binance (4chan /biz/, news, telegram); zcash (coinmarketcap search, news, telegram); senate (google news, news, polymarket)

Coins themed on those topics: 172 found, 3 pass the organic / safety checks for new coins: ZEC ('zcash', 9892h old, 148371 holders, buy/sell 0.07); JOB ('revival', 842h old, 2527 holders, buy/sell 0.57); Huss ('huss', 364h old, 3782 holders, buy/sell 1.00) Narrative sleeve: up to 5 x $50, -25% stop, half at +25%, rest at +50%, 24h max.

| Top organic flow now | buy/sell 1h | 6h | 24h | attention |
|---|---|---|---|---|
| KLED | 15.26 | 15.05 | 5.30 | 0 |
| MET | 6.00 | 5.33 | 0.82 | 0 |
| STONK | 1.73 | 1.67 | 1.40 | 4 |
| mihao | 3.05 | 0.57 | 0.80 | 3 |
| PUMP | 1.23 | 0.86 | 1.27 | 3 |
| SI | 0.86 | 1.31 | 1.44 | 2 |
| VINE | 1.53 | 0.74 | 0.80 | 0 |
| CLAUDIA | 1.31 | 0.78 | 0.81 | 3 |

| Most attention now (any token) | score | news | Telegram | trending lists |
|---|---|---|---|---|
| CATE | 4 | 0 | 1 | geckoterminal 1h, geckoterminal 24h, geckoterminal 6h |
| STONK | 4 | 0 | 0 | geckoterminal 1h, geckoterminal 24h, geckoterminal 6h |
| None | 3 | 0 | 0 | geckoterminal 1h, geckoterminal 24h, geckoterminal 6h |
| None | 3 | 0 | 0 | geckoterminal 1h, geckoterminal 24h, geckoterminal 6h |
| CLAUDIA | 3 | 0 | 0 | geckoterminal 1h, geckoterminal 24h, geckoterminal 6h |
| None | 3 | 0 | 0 | geckoterminal 1h, geckoterminal 24h, geckoterminal 6h |
| mihao | 3 | 0 | 0 | geckoterminal 1h, geckoterminal 24h, geckoterminal 6h |
| PUMP | 3 | 0 | 3 |  |

Backtest (runner_portfolio.py / runner_regime.py, 16 memecoins, 208 days, $1,000): 10 slots with the hot-market filter +$225 (+$1.08/day, 50 trades); without the filter -$3. Losing stretches happen (May-Aug 2026 lost money with every exit rule).

Last trades: Squishy second target $+22.45; MYRO stop-loss $-15.01; ANTHROPIC time limit $+3.62; SPCX time limit $-0.11

## SHORT-TERM: bad-news shorts (paper, measuring)

**$500.00** from $500 (paper, measuring). Rule: short $100 at 1x when a corroborated trend-finder topic turns negative and names an asset with a perp (crypto or tokenized stock); stop +8% stocks / +12% crypto, target -10%, 72h.
Closed 0.

- open: BNB short since 12-01 21:00 on 'binance': +0.0%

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

**Equity $998.05** (start $0), avg **$+748.54/day**. Liquidations 0, margin moves 0, switches 0.

### Positions

| Token | Short on | Notional/leg | Opened |
|---|---|---|---|

### Right now: biggest Hyperliquid-vs-Gate gaps (annualized)

| Token | Gap | Lighter | Binance | Bybit | OI | 24h chg | CoinGecko trending | DexScreener boost |
|---|---|---|---|---|---|---|---|---|
| PONS | +146% | +18% | +11% | +11% | $7M | +2.4% | - | - |
| WLFI | +58% | +1% | -54% | -13% | $8M | +12.4% | 6 | - |
| CASHCAT | +33% | +11% | - | -12% | $10M | -1.0% | - | - |
| GRAM | +25% | +11% | +11% | +11% | $11M | +2.6% | - | - |
| APT | +21% | +11% | -13% | -7% | $2M | +2.0% | - | - |
| ENA | +20% | +11% | +11% | +3% | $34M | +7.3% | - | - |
| TRX | +19% | -2% | -23% | -33% | $10M | -1.3% | - | - |
| JUP | +17% | +0% | +11% | +11% | $7M | +0.0% | - | - |
