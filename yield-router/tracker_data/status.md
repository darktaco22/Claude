# Paper plan tracker (no real money)

Updated 2026-12-02 23:00 UTC. Settings: plan.json.

## LONG-TERM: coin books

**Total $1,099.55** from $1,100 (7 coin books by weight), avg **$-0.41/day** over 1.1 days. Lending rate 7.51%. Reversal stages fired: 0/3.

| Coin | Value | vs bought at start | Price (start) | Holdings | Reserve | Ladder levels (filled ✓) |
|---|---|---|---|---|---|---|
| SOL | $399.77 | $387.23 | $70.96 ($73.30) | 2.18 hedged 100% | $160.18 | 67.66 (-5%), 50.00 (-30%), 40.00 (-44%), 25.85 (-64%) |
| NEET | $150.17 | $146.22 | $0.02241 ($0.02299) | none yet | $150.17 | 0.0217 (-3%), 0.01756 (-22%), 0.01092* (-51%) |
| ZEC | $149.85 | $136.33 | $772.67 ($850.15) | 0.0706 hedged 100%; 0.009697 unhedged (cost $8) | $52.55 | ✓773.10, 536.88 (-31%), 480.51 (-38%) |
| USELESS | $100.11 | $101.57 | $0.09597 ($0.09449) | none yet | $100.11 | 0.08348 (-13%), 0.06273 (-35%), 0.04488* (-53%) |
| PUMP | $99.89 | $96.19 | $0.002828 ($0.00294) | 1.353e+04 hedged 100% | $40.05 | 0.002613 (-8%), 0.001883 (-33%), 0.001671 (-41%) |
| JUP | $99.78 | $94.75 | $0.2309 ($0.2437) | 163.9 hedged 100% | $40.05 | 0.2048 (-11%), 0.1662 (-28%), 0.1371 (-41%) |
| STONK | $99.98 | $99.52 | $0.06074 ($0.06103) | none yet | $99.98 | 0.0534* (-12%), 0.04272* (-30%), 0.02899* (-52%) |

'vs bought at start' = value if the whole $1,000 had bought the coin on day 1. * = no trading history at that level. Alts' level i also fires when SOL touches SOL's level i.

**Recent events:**

- 12-01 21:00 plan restarted: 2026-12-01 real size: $1,000 + weekly deposits
- 12-01 21:00 opened SOL book: $400, levels 67.66, 50.00, 40.00, 25.85
- 12-01 21:00 opened NEET book: $150, levels 0.0217, 0.01756, 0.01092
- 12-01 21:00 opened ZEC book: $150, levels 773.10, 536.88, 480.51
- 12-01 21:00 opened USELESS book: $100, levels 0.08348, 0.06273, 0.04488
- 12-01 21:00 opened PUMP book: $100, levels 0.002613, 0.001883, 0.001671
- 12-01 21:00 opened JUP book: $100, levels 0.2048, 0.1662, 0.1371
- 12-02 21:00 opened STONK book: $100, levels 0.0534, 0.04272, 0.02899
- 12-02 23:00 [plan] ZEC: ladder buy $8 at $772.67 (its level $773.10).

## LONG-TERM: SOL daily allocator (paper, next to the live SOL book)

**$1,000.23** from $1,000 (paper, started 2026-12-01); the live SOL book is $399.77. Now: hedge 60%, lend 40%.
Rule: 100% staked SOL while SOL is above both its 50-day and 200-day averages; otherwise the live plan mix (longterm_allocator.py: beat the live rule in 32/54 start dates since 2018, median +4.6%).

| Day | Decision | Why | Fear/greed | Attention | News volume | News tone |
|---|---|---|---|---|---|---|
| 2026-12-02 | no change | SOL $72.45 below its 50-day ($87.60), below its 200-day ($87.40): live plan mix (0/3 stages) | 12 | 0.88x | -x | - |
| 2026-12-01 | opened | SOL $72.54 below its 50-day ($88.27), below its 200-day ($87.48): live plan mix (0/3 stages) | 12 | 0.9x | 0.18x | -0.19 |

Attention and news volume are vs their past-year median (1.0x = normal). Tone: last 7 days minus the 90-day norm.

## LONG-TERM: narrative coins to watch (like NEET)

Coins like NEET: 9+ months old, 2+ comebacks of +100% off a 30-day low, real volume on 80%+ of days, holding up vs SOL (180 days no worse than -25%). Bought only when SOL/BTC or the coin reaches a support level AND attention returns. Checked 1 candidates on 2026-12-02.

| Coin | Age | Market cap | Holders (30d) | Comebacks | vs SOL 90d / 180d / since launch | Worst drop vs SOL's (180d) | Attention now |
|---|---|---|---|---|---|---|---|
| neet | 585d | $22,532,540 | 35,774 (-) | 2 | +3% / -12% / -1% | 1.45x | 0.6x volume, above 7d avg, holders +0.0% |

## LONG-TERM: operator (farms fees where the attention is, trades support/resistance zones, lends only parked profit; paper)

**$981.65** from $1,000 (-18.35; target +$1/day, stretch +$50/day). Parked profit $0.00; idle cash $35.43.

- Attention farm (every 5 min in the live trader): $703.72 from $694.19 (+9.53) in ANT-USDC (-0.4%)
- Fee farm (hedged): $0.00 in nothing
- Zone trades: short ZEC 769.53 -> 769.53 (stop 825.679, target 680): broke support 801.63 (held a day ago)
- Lead story: 'nvidia' (score 16) -> pool NVDA-USDC
- Trend / rotation positions: trend long xyz:NVDA 153.57 -> 150.26 (stop 145.891, target 171.998)
- Closed zone trades: 5, won 1, total $-10.22

| Day | P&L | $1 met |
|---|---|---|
| 2026-12-02 | $-25.33 | no |

## LONG-TERM: carry book ($1/day target without price risk: best hedged pool or lending, paper)

**$1,005.48** from $1,000 (+5.48 over 0.9 days; target +$1.00/day, never down). Now: ANT-USDC LP + hedge (fees $8.81, funding $-0.19, expected 548% APR).
Rule: hold the market-neutral pool (fees + funding - hedging loss) that pays most among legitimate-business pools with a perp hedge, else USDC lending; switch at +30 points APR; safety exit at -0.5%.

| Day | P&L | Target met |
|---|---|---|
| 2026-12-02 | $+5.48 | yes |

Best candidates now:

| Pool | Expected net APR | Fees | Funding | Hedging loss | TVL |
|---|---|---|---|---|---|
| ANT-USDC | 621% | 673% | -38% | -12% | $427,422 |
| ANT-USDC | 432% | 484% | -38% | -12% | $567,941 |
| SOL-HYPE | 151% | 153% | +2% | -2% | $701,690 |
| SPCX-SOL | 122% | 133% | -4% | -6% | $459,280 |
| ZEC-USDC | 93% | 109% | +5% | -20% | $328,408 |

## LONG-TERM: carry experiments ($1,000 paper each: riskier ways to earn pool fees)

| Variant | Value | Per day | Days at +$1 | Holding |
|---|---|---|---|---|
| spread3 | $1,001.38 | n/a (<1 day) | 1/1 | ANT-USDC, SOL-HYPE, ANT-USDC |
| fast_switch | $996.58 | n/a (<1 day) | 0/1 | ANT-USDC |
| unhedged | $1,034.34 | n/a (<1 day) | 1/1 | ANT-USDC (+1.1%, story 12.5/12.5, pool 4h/24h 0.89, SOL 4h/24h 1.14) |
| trend_lp | $1,010.16 | n/a (<1 day) | 1/1 | ANT-USDC (+1.1%, story 12.5/12.5, pool 4h/24h 0.89, SOL 4h/24h 1.14) |

spread3: hedged, best 3 pools. fast_switch: hedged, switches at +15 pts, no safety exit. unhedged: top-fee business pool, price risk kept, -10% exit, takes profit at +3% once the story and trading fade (or locks it if half the gain is given back). trend_lp: unhedged, only pools whose fees are still rising.

## LONG-TERM: attention LP (pool fees on trending assets, paper)

Earn pool fees on an asset while attention and volume are high (paper, $1,000 per book). LP value = sqrt(price move) + real pool fees x our share; hedged = LP + short of the asset half on Hyperliquid (real funding). LP books exit to lending when pool fees fall below 3x the lending rate (back in above 5x); BRK.Bx is paired with SOL and has no perp to hedge with.

| Asset | Since | Price | LP | LP + hedge | Spot | Fees earned | Volume/TVL 24h |
|---|---|---|---|---|---|---|---|
| ANT | 12-01 20:00 | $111.97 -> $110.86 | $1,009.09 | $1,014.03 | $990.07 | $13.97 / $14.12 (funding $-0.52) | 5.5x |
| BRK.Bx | 12-02 01:00 | $570.37 -> $579.23 | $1,072.30 | no perp | $1,015.53 | $76.91 / $0.00 (funding $+0.00) | 195.4x |
| ZEC | 12-02 01:00 | $810.04 -> $772.11 | $979.04 | $1,002.55 | $953.18 | $2.77 / $2.80 (funding $+0.14) | 1.9x |

## SHORT-TERM: runner book (paper): trending legit coins with organic buying; profits banked and fed to the long-term books

**$995.08** from $1,000: working $909.62, in positions $49.49, **banked in USDC $35.96**, fed into the long-term books so far $0.00, avg $-2.15/day.
Closed trades 8, won 3 (38%), total P&L $-4.41.
Rules: legit coins with organic buy/sell >= 1.15 in 1h and 6h (>= 1 in 24h), price rising this hour, not up >50% in 24h, on >= 2 trending/social/news sources. Exit: -20% stop; half at +25% (stop -> entry), rest at +50%; 72h max. Banked profit feeds the long-term books every 7 days. New buys only in a hot market: SOL $71.34 vs 20-day avg $72.13 (DOWN); memecoins trending in 48h: 3 (BOME, TRUMP, kBONK). Now: 13 coins pass the legitimacy checks, 1 with consistent buy pressure.

| Holding | Type | Bought | $ | Why |
|---|---|---|---|---|
| LINK | narrative | 12-02 01:00 | $50 | topic 'chainlink' |

**Today's topics** (news, Telegram, Google Trends, CoinGecko, X via J7): warren buffett (4chan /biz/, entertainment news, google news); michael caine (bluesky, entertainment news, google news); nvidia (apewisdom, google news, hacker news); trump (4chan /biz/, google news, google trends); huang (4chan /biz/, google news, polymarket); anthropic (4chan /biz/, hacker news, news); chi mcbride (bluesky, entertainment news, google news); binance (4chan /biz/, news, telegram); twitch (4chan /biz/, google trends, x trends); berkshire (4chan /biz/, news, telegram)

Coins themed on those topics: 180 found, 1 pass the organic / safety checks for new coins: Huss ('huss', 390h old, 3645 holders, buy/sell 1.21) Narrative sleeve: up to 5 x $50, -25% stop, half at +25%, rest at +50%, 24h max.

| Top organic flow now | buy/sell 1h | 6h | 24h | attention |
|---|---|---|---|---|
| CATE | 3.64 | 3.15 | 1.92 | 4 |
| MET | 1.12 | 1.65 | 1.60 | 0 |
| Fartcoin | 1.64 | 1.33 | 0.41 | 1 |
| ANSEM | 1.82 | 0.59 | 1.00 | 3 |
| JUP | 1.79 | 0.65 | 0.85 | 0 |
| USELESS | 1.80 | 0.72 | 0.59 | 2 |
| TROLL | 0.66 | 0.91 | 1.92 | 1 |
| STONK | 0.79 | 0.84 | 1.13 | 4 |

| Most attention now (any token) | score | news | Telegram | trending lists |
|---|---|---|---|---|
| SPCX | 5 | 0 | 1 | geckoterminal 1h, geckoterminal 6h, jupiter 24h |
| MON | 5 | 0 | 3 | jupiter 6h |
| 2027 | 5 | 2 | 1 | jupiter 24h, jupiter 6h |
| SI | 4 | 0 | 0 | geckoterminal 1h, geckoterminal 6h, jupiter 24h |
| CATE | 4 | 0 | 1 | geckoterminal 1h, geckoterminal 6h, jupiter 6h |
| WOULD | 4 | 3 | 0 | jupiter 24h |
| STONK | 4 | 0 | 0 | geckoterminal 1h, geckoterminal 6h, jupiter 24h |
| SPCXx | 4 | 0 | 0 | geckoterminal 1h, geckoterminal 6h, jupiter 24h |

Backtest (runner_portfolio.py / runner_regime.py, 16 memecoins, 208 days, $1,000): 10 slots with the hot-market filter +$225 (+$1.08/day, 50 trades); without the filter -$3. Losing stretches happen (May-Aug 2026 lost money with every exit rule).

Last trades: ANTHROPIC time limit $+3.62; SPCX time limit $-0.11; Huss stop-loss $-16.21; ZEC time limit $-4.05; paws time limit $+9.89; WLFI time limit $-4.99

## SHORT-TERM: bad-news shorts (paper, measuring)

**$501.82** from $500 (paper, measuring). Rule: short $100 at 1x when a corroborated trend-finder topic turns negative and names an asset with a perp (crypto or tokenized stock); stop +8% stocks / +12% crypto, target -10%, 72h.
Closed 0.

- open: BNB short since 12-01 21:00 on 'binance': +1.8%

## SHORT-TERM: pump-short sleeve (paper): short meme perps after a pump starts to fade

**$500.00** from $500 (paper). Rule: after a +50% pump in 72h, short at 1x once it closes 15% below its top; stop +25%, target -50%, 7 days max (short_pumps.py: 99 trades, 68% won, +5.3%/trade, worst -29%).
Closed 0; banked $0.00.


## Trend finder: runner post-mortem (daily self-check of the sources)

    9 runners logged; matched a tracked topic: 0; picked by the scanner: 1; passed checks: 1
    sources that carried runner themes: 
    source weights: 
    runner words: 
      SLOP       +3492%  mcap $188,556  NO TOPIC (blind spot)
      geeg       +275%  mcap $115,312  NO TOPIC (blind spot)
      VIDA       +207%  mcap $9,770,982  NO TOPIC (blind spot)
      CLAUDIA    +133%  mcap $15,487,655  NO TOPIC (blind spot) picked & passed
      Jellykit   +38996%  mcap $1,136,176  NO TOPIC (blind spot)
      ALLINU     +138%  mcap $2,254,438  NO TOPIC (blind spot)
      🟢          +202%  mcap $187,452  NO TOPIC (blind spot)
      Warren     +2317%  mcap $614,134  NO TOPIC (blind spot)
      DELIA      +187%  mcap $185,623  NO TOPIC (blind spot)

## Market mood

Fear & Greed **12** (Extreme Fear). BTC $59,670 vs 50-day avg $72,466 (below: downtrend). In extreme fear the hedge still worked historically (gap +8.8%/yr), but more coins had negative funding.

**Phase: 1 Bear + Fed hiking.** Long BTC -13%/yr, short BTC -14%/yr (violent rallies hurt both), single-venue hedge -2%, lending +4%. Use: stablecoin lending as the core, plus the cross-exchange gap hedge on 1 token at 3x or less. No directional bets.

2022 turning-point checklist (in 2022-23 these came in roughly this order before the recovery):

| Signal | 2022-23 | Now |
|---|---|---|
| Inflation peaks and starts falling | CPI peaked Jun 2022 (9.0%) | CPI 4.1%, +0.1 pts vs 6 months ago ❌ |
| Capitulation: extreme fear | F&G hit 6 (Jun 2022) | F&G 30-day avg 18 ❌ |
| Deep drawdown | BTC -73% from high at the Nov 2022 bottom | BTC -39% from 12-month high ❌ |
| BTC back above its 200-day average | Jan 13 2023 | $59,670 vs $71,441 ❌ |
| Fed stops hiking | Last hike Jul 2023 (6 months after the turn) | Fed 4.00%, +0.25 in 6 months ❌ |

One past cycle is a guide, not a forecast. The 2026 hikes are far smaller than 2022 (+0.25 vs +4.25 points).

## Bottom watch: 3-stage long-term buying plan

Data as of 2026-12-01. BTC $59,597, -52% from its all-time high. Backtest (2018, 2020, 2022): this plan paid 22-73% above the exact bottom and turned $1k into $4.5-4.9k two years after it.

| Stage (1/3 each) | Trigger | Now |
|---|---|---|
| 1 Capitulation | MVRV < 1 or funding < -5%/yr (funding fired 10 days before the 2022 bottom; MVRV 5 months early) | MVRV 1.13, funding +1.5%/yr ❌ |
| 2 Inflation clearly falling | CPI down >1 pt over 6 months (fired 1-65 days after each bottom) | CPI 3.7% ❌ |
| 3 Trend turns | BTC back above its 200-day average after 30+ days below | $59,597 vs $71,393 ❌ |

Other context: below the 200-week average ($68,379) ✅ - rare, but in 2022 it fired 5 months early.
Long-term buys only; this is a plan to test on paper, not a prediction.

## Support map

Recomputed daily (support_levels.py). Since 2023 support held clearly better than random levels for BTC and ZEC, a little for PYTH, and not for SOL, JUP or PUMP: treat these as buy zones, not floors.

| Coin | Price | Near (5-20%) | Mid (20-40%) | Deep (40-65%) |
|---|---|---|---|---|
| SOL | 72.24 | 67.66 (-6%) | 50.57 (-30%)* | 25.84 (-64%) |
| NEET | 0.02194 | 0.02002 (-9%) | 0.01549 (-29%) | 0.01042 (-52%)* |
| ZEC | 802.42 | 658.72 (-18%) | 536.90 (-33%) | 480.52 (-40%) |
| USELESS | 0.09047 | 0.08348 (-8%) | 0.06273 (-31%) | 0.03307 (-63%) |
| PUMP | 0.002893 | 0.002613 (-10%) | 0.001883 (-35%) | 0.001671 (-42%) |
| JUP | 0.2401 | 0.2048 (-15%) | 0.1662 (-31%) | 0.1371 (-43%) |

## Watchlist

Bear-market resilience (resilience_screen.py, daily): performance vs SOL, drop from the 12-month high, volatility, revenue.

| Token | Price | 180d vs SOL | 90d vs SOL | From 12m high | Revenue 30d | Perp | Score |
|---|---|---|---|---|---|---|---|
| RAY | 1.327 | +104% | +131% | -46% | $1.7M | yes | +6.5 |
| JUP | 0.2388 | +25% | +48% | -36% | $6.4M | yes | +3.8 |
| ZEC | 827.1 | +71% | +40% | -50% | - | yes | +2.7 |
| JitoSOL | 95.36 | +3% | +1% | -40% | $0.4M | no | +2.3 |
| cbBTC | 5.967e+04 | -11% | +7% | -38% | - | yes | +2.2 |
| PYTH | 0.04949 | +36% | +19% | -47% | - | yes | +2.1 |
| KMNO | 0.02321 | +45% | +32% | -53% | $0.5M | no | +2.0 |
| PUMP | 0.002889 | +66% | -2% | -56% | $27.5M | yes | +1.9 |
| MET | 0.176 | +38% | +26% | -60% | $1.9M | yes | +1.4 |
| SOL | 72.45 | +0% | +0% | -51% | - | yes | +1.2 |
| ORCA | 1.229 | +5% | +38% | -62% | $0.6M | no | +0.8 |
| RENDER | 1.282 | -35% | +26% | -50% | - | yes | +0.7 |
| NEET | 0.02222 | -15% | +9% | -56% | - | no | -1.1 |
| WIF | 0.1368 | -22% | -5% | -69% | - | yes | -1.2 |
| PENGU | 0.004426 | -38% | -27% | -67% | - | yes | -2.0 |
| POPCAT | 0.02788 | -42% | -25% | -75% | - | yes | -2.5 |
| JTO | 0.2327 | -60% | -23% | -72% | $0.4M | yes | -2.6 |
| BONK | 0.002124 | -58% | +1% | -82% | - | yes | -2.7 |
| FARTCOIN | 0.08388 | -38% | -27% | -82% | - | yes | -3.2 |
| HNT | 0.2078 | -63% | -42% | -73% | - | yes | -3.9 |
| TRUMP | 0.8216 | -57% | -49% | -86% | - | yes | -4.3 |

## Funding-gap hedge

**Equity $998.05** (start $0), avg **$+412.99/day**. Liquidations 0, margin moves 0, switches 0.

### Positions

| Token | Short on | Notional/leg | Opened |
|---|---|---|---|

### Right now: biggest Hyperliquid-vs-Gate gaps (annualized)

| Token | Gap | Lighter | Binance | Bybit | OI | 24h chg | CoinGecko trending | DexScreener boost |
|---|---|---|---|---|---|---|---|---|
| BERA | +79% | -152% | -115% | -166% | $2M | -6.0% | - | - |
| XMR | +68% | +110% | +35% | +38% | $48M | +0.5% | - | - |
| MON | +35% | -58% | -35% | +11% | $24M | +5.6% | 12 | - |
| GRAM | +20% | +11% | -43% | +11% | $9M | -4.7% | - | - |
| WLD | +12% | -45% | -17% | -21% | $19M | -1.2% | - | - |
| ONDO | +9% | -18% | -5% | +11% | $9M | -1.5% | - | - |
| ETHFI | +7% | -5% | +11% | -1% | $11M | +3.1% | - | - |
| BTC | +7% | +4% | +9% | +4% | $2124M | -1.2% | 9 | - |
