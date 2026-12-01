# Paper plan tracker (no real money)

Updated 2026-12-01 21:00 UTC. Settings: plan.json.

## LONG-TERM: coin books

**Total $12,039.58** from $12,000 (11 coin books of $1,000 + $1,000 funding-gap hedge), avg **$+29.68/day** over 1.3 days. Lending rate 5.47%. Reversal stages fired: 0/3.

| Coin | Value | vs bought at start | Price (start) | Holdings | Reserve | Ladder levels (filled ✓) |
|---|---|---|---|---|---|---|
| SOL | $1,003.12 | $1,027.36 | $73.23 ($71.28) | 5.604 hedged 100% | $400.08 | 67.66 (-8%), 50.00 (-32%), 40.00 (-45%), 25.85 (-65%) |
| PUMP | $1,016.06 | $1,108.18 | $0.00294 ($0.002653) | 1.501e+05 hedged 100% | $400.08 | 0.002407 (-18%), 0.001671 (-43%), 0.00136 (-54%) |
| ZEC | $1,012.02 | $1,101.67 | $849.10 ($770.74) | 0.5185 hedged 100% | $400.08 | 658.71 (-22%), 480.50 (-43%), 392.55 (-54%) |
| JUP | $1,003.59 | $1,022.15 | $0.2446 ($0.2393) | 1669 hedged 100% | $400.08 | 0.2048 (-16%), 0.1662 (-32%), 0.1371 (-44%) |
| NEET | $1,000.21 | $1,217.25 | $0.02314 ($0.01901) | none yet | $1,000.21 | 0.01756 (-24%), 0.01331* (-42%), 0.00903* (-61%) |
| KMNO | $1,000.21 | $1,028.58 | $0.02339 ($0.02274) | none yet | $1,000.21 | 0.02138 (-9%), 0.01798 (-23%), 0.0108* (-54%) |
| MPLX | $1,000.21 | $1,014.60 | $0.05281 ($0.05205) | none yet | $1,000.21 | 0.04906 (-7%), 0.03196 (-39%), 0.02763 (-48%) |
| MET | $1,000.92 | $1,116.88 | $0.1787 ($0.16) | 2487 hedged 100% | $400.08 | 0.1502 (-16%), 0.1245 (-30%), 0.09429 (-47%) |
| WIF | $1,002.55 | $1,006.55 | $0.1383 ($0.1374) | 2902 hedged 100% | $400.08 | 0.1113 (-20%), 0.09618* (-30%), 0.066 (-52%) |
| BONK | $1,002.63 | $1,041.41 | $2.163e-06 ($2.077e-06) | 1.922e+05 hedged 100% | $400.08 | 1.95e-06 (-10%), 1.454e-06* (-33%), 9.866e-07* (-54%) |
| USELESS | $1,000.01 | $1,000.00 | $0.09486 ($0.09486) | none yet | $1,000.01 | 0.08348 (-12%), 0.06273 (-34%), 0.04506* (-52%) |

'vs bought at start' = value if the whole $1,000 had bought the coin on day 1. * = no trading history at that level. Alts' level i also fires when SOL touches SOL's level i.

**Recent events:**

- 11-30 13:00 opened ZEC book: $1,000, levels 658.71, 480.50, 392.55
- 11-30 13:00 opened JUP book: $1,000, levels 0.2048, 0.1662, 0.1371
- 11-30 13:00 opened NEET book: $1,000, levels 0.01756, 0.01331, 0.00903
- 11-30 13:00 opened KMNO book: $1,000, levels 0.02138, 0.01798, 0.0108
- 11-30 13:00 opened MPLX book: $1,000, levels 0.04906, 0.03196, 0.02763
- 11-30 13:00 opened MET book: $1,000, levels 0.1502, 0.1245, 0.09429
- 11-30 13:00 opened WIF book: $1,000, levels 0.1113, 0.09618, 0.066
- 11-30 13:00 opened BONK book: $1,000, levels 1.95e-06, 1.455e-06, 9.87e-07
- 11-30 13:00 opened BONK book: $1,000, levels 1.95e-06, 1.454e-06, 9.866e-07
- 12-01 21:00 opened USELESS book: $1,000, levels 0.08348, 0.06273, 0.04506

## LONG-TERM: SOL daily allocator (paper, next to the live SOL book)

**$1,000.04** from $1,000 (paper, started 2026-12-01); the live SOL book is $1,003.12. Now: hedge 60%, lend 40%.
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

**$1,023.94** from $1,000: working $784.88, in positions $212.99, **banked in USDC $26.07**, fed into the long-term books so far $0.00, avg $+19.81/day.
Closed trades 4, won 2 (50%), total P&L $+10.95.
Rules: legit coins with organic buy/sell >= 1.15 in 1h and 6h (>= 1 in 24h), price rising this hour, not up >50% in 24h, on >= 2 trending/social/news sources. Exit: -20% stop; half at +25% (stop -> entry), rest at +50%; 72h max. Banked profit feeds the long-term books every 7 days. New buys only in a hot market: SOL $73.59 vs 20-day avg $72.68 (up); memecoins trending in 48h: 3 (BOME, TRUMP, kBONK). Now: 13 coins pass the legitimacy checks, 4 with consistent buy pressure.

| Holding | Type | Bought | $ | Why |
|---|---|---|---|---|
| ZEC | narrative | 12-01 17:00 | $50 | topic 'zcash' |
| paws | narrative | 12-01 17:00 | $50 | topic 'snow leopard paws at you' |
| Huss | narrative | 12-01 20:00 | $50 | topic 'huss' |
| WLFI | narrative | 12-01 20:00 | $50 | topic 'wlfi' |

**Today's topics** (news, Telegram, Google Trends, CoinGecko, X via J7): michael caine (bluesky, google news, hacker news); schumer (google news, polymarket, x trends); huang (4chan /biz/, google news, news); anthropic (4chan /biz/, hacker news, news); trump (4chan /biz/, google news, news); jensen (4chan /biz/, google news, news); hyperliquid (coingecko, coinmarketcap search, news); binance (4chan /biz/, news, telegram); zcash (coinmarketcap search, news, telegram); democrats (google trends, news, polymarket)

Coins themed on those topics: 142 found, 1 pass the organic / safety checks for new coins: JOB ('revival', 842h old, 2525 holders, buy/sell 0.57) Narrative sleeve: up to 5 x $50, -25% stop, half at +25%, rest at +50%, 24h max.

| Top organic flow now | buy/sell 1h | 6h | 24h | attention |
|---|---|---|---|---|
| KLED | 10.94 | 11.05 | 4.15 | 0 |
| MET | 6.07 | 5.06 | 0.82 | 0 |
| TROLL | 3.54 | 2.49 | 2.40 | 0 |
| STONK | 2.35 | 1.68 | 1.42 | 1 |
| SI | 1.21 | 1.47 | 1.51 | 0 |
| Bonk | 1.07 | 1.09 | 0.86 | 0 |
| PUMP | 0.97 | 0.85 | 1.27 | 3 |
| CLAUDIA | 1.10 | 0.78 | 0.81 | 1 |

| Most attention now (any token) | score | news | Telegram | trending lists |
|---|---|---|---|---|
| PUMP | 3 | 0 | 3 |  |
| ANSEM | 3 | 0 | 2 | geckoterminal 1h |
| CATE | 2 | 0 | 1 | geckoterminal 1h |
| CIRCLES | 1 | 0 | 0 | pump.fun live |
| None | 1 | 0 | 0 |  |
| BAbyShit | 1 | 0 | 0 | pump.fun live |
| TMETA | 1 | 0 | 0 | pump.fun live |
| None | 1 | 0 | 0 | geckoterminal 1h |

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

**Equity $998.05** (start $1000), avg **$-1.46/day**. Liquidations 0, margin moves 0, switches 0.

### Positions

| Token | Short on | Notional/leg | Opened |
|---|---|---|---|
| XMR | Lighter | $1500 | 11-30 13:00 |

### Right now: biggest Hyperliquid-vs-Gate gaps (annualized)

| Token | Gap | Lighter | Binance | Bybit | OI | 24h chg | CoinGecko trending | DexScreener boost |
|---|---|---|---|---|---|---|---|---|
| PONS | +98% | +11% | +11% | +11% | $7M | +1.6% | - | - |
| WLFI | +83% | +1% | -50% | +6% | $8M | +9.4% | 5 | - |
| ENA | +31% | +11% | +11% | -12% | $34M | +7.6% | - | - |
| CASHCAT | +28% | +11% | - | -23% | $10M | -3.2% | - | - |
| APT | +22% | +11% | -14% | -7% | $2M | +1.8% | - | - |
| TRX | +20% | +1% | -26% | -39% | $10M | -1.6% | - | - |
| XPL | +17% | +11% | +7% | +10% | $23M | +6.0% | - | - |
| JUP | +16% | +10% | +11% | +11% | $7M | +0.2% | - | - |
