# Paper plan tracker (no real money)

Updated 2026-12-02 04:00 UTC. Settings: plan.json.

## LONG-TERM: coin books

**Total $998.59** from $1,000 (6 coin books by weight). 7 hours in. Lending rate 6.76%. Reversal stages fired: 0/3.

| Coin | Value | vs bought at start | Price (start) | Holdings | Reserve | Ladder levels (filled ✓) |
|---|---|---|---|---|---|---|
| SOL | $399.44 | $396.45 | $72.65 ($73.30) | 2.18 hedged 100% | $159.74 | 67.66 (-7%), 50.00 (-31%), 40.00 (-45%), 25.85 (-64%) |
| NEET | $149.76 | $146.02 | $0.02238 ($0.02299) | none yet | $149.76 | 0.0217 (-3%), 0.01756 (-22%), 0.01092* (-51%) |
| ZEC | $149.81 | $141.24 | $800.52 ($850.15) | 0.0706 hedged 100% | $59.90 | 773.10 (-3%), 536.88 (-33%), 480.51 (-40%) |
| USELESS | $99.84 | $96.54 | $0.09122 ($0.09449) | none yet | $99.84 | 0.08348 (-8%), 0.06273 (-31%), 0.04488* (-51%) |
| PUMP | $99.87 | $98.64 | $0.0029 ($0.00294) | 1.353e+04 hedged 100% | $39.94 | 0.002613 (-10%), 0.001883 (-35%), 0.001671 (-42%) |
| JUP | $99.88 | $98.65 | $0.2404 ($0.2437) | 163.9 hedged 100% | $39.94 | 0.2048 (-15%), 0.1662 (-31%), 0.1371 (-43%) |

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

**$1,000.06** from $1,000 (paper, started 2026-12-01); the live SOL book is $399.44. Now: hedge 60%, lend 40%.
Rule: 100% staked SOL while SOL is above both its 50-day and 200-day averages; otherwise the live plan mix (longterm_allocator.py: beat the live rule in 32/54 start dates since 2018, median +4.6%).

| Day | Decision | Why | Fear/greed | Attention | News volume | News tone |
|---|---|---|---|---|---|---|
| 2026-12-02 | no change | SOL $72.45 below its 50-day ($87.60), below its 200-day ($87.40): live plan mix (0/3 stages) | 12 | 0.88x | -x | - |
| 2026-12-01 | opened | SOL $72.54 below its 50-day ($88.27), below its 200-day ($87.48): live plan mix (0/3 stages) | 12 | 0.9x | 0.18x | -0.19 |

Attention and news volume are vs their past-year median (1.0x = normal). Tone: last 7 days minus the 90-day norm.

## LONG-TERM: narrative coins to watch (like NEET)

Coins like NEET: 9+ months old, 2+ comebacks of +100% off a 30-day low, real volume on 80%+ of days, holding up vs SOL (180 days no worse than -25%). Bought only when SOL/BTC or the coin reaches a support level AND attention returns. Checked 10 candidates on 2026-12-01.

| Coin | Age | Market cap | Holders (30d) | Comebacks | vs SOL 90d / 180d / since launch | Worst drop vs SOL's (180d) | Attention now |
|---|---|---|---|---|---|---|---|
| USELESS | 570d | $95,149,607 | 70,983 (-) | 3 | +6% / +16% / +179% | 1.83x | 0.3x volume, above 7d avg, holders +1.4% |
| neet | 584d | $23,001,970 | 35,756 (-) | 2 | +12% / -13% / +0% | 1.45x | 0.1x volume, above 7d avg, holders +0.3% |

## LONG-TERM: operator (farms fees where the attention is, trades support/resistance zones, lends only parked profit; paper)

**$1,005.86** from $1,000 (+5.86; target +$1/day, stretch +$50/day). Parked profit $0.00; idle cash $0.00.

- Fee farm (attention, unhedged): $701.98 in BRK.Bx-SOL + SOL short (+0.7%, story score 20)
- Fee farm (hedged): $202.99 in ANT-USDC (+0.0%)
- Zone trades: long JUP 0.23948 -> 0.24056 (stop 0.2286, target 0.253849): 1.6% above support 0.23567, last hour green; target 0.253849
- Lead story: 'warren buffett' (score 20) -> pool BRK.Bx-SOL
- Trend / rotation positions: none

| Day | P&L | $1 met |
|---|---|---|
| 2026-12-02 | $+5.86 | yes |

## LONG-TERM: carry book ($1/day target without price risk: best hedged pool or lending, paper)

**$998.55** from $1,000 (-1.45 over 0.1 days; target +$1.00/day, never down). Now: ANT-USDC LP + hedge (fees $0.54, funding $-0.04, expected 170% APR).
Rule: hold the market-neutral pool (fees + funding - hedging loss) that pays most among legitimate-business pools with a perp hedge, else USDC lending; switch at +30 points APR; safety exit at -0.5%.

| Day | P&L | Target met |
|---|---|---|
| 2026-12-02 | $-1.46 | no |

Best candidates now:

| Pool | Expected net APR | Fees | Funding | Hedging loss | TVL |
|---|---|---|---|---|---|
| ANT-USDC | 159% | 184% | -10% | -12% | $533,555 |
| ZEC-USDC | 112% | 127% | +5% | -19% | $438,480 |
| SOL-HYPE | 100% | 100% | +4% | -2% | $736,639 |
| MU-USDC | 71% | 88% | +4% | -20% | $2,749,544 |
| SPCX-SOL | 69% | 76% | +1% | -6% | $471,182 |

## LONG-TERM: carry experiments ($1,000 paper each: riskier ways to earn pool fees)

| Variant | Value | Per day | Days at +$1 | Holding |
|---|---|---|---|---|
| spread3 | $998.47 | n/a (<1 day) | 0/1 | ANT-USDC, SOL-HYPE, ZEC-USDC |
| fast_switch | $998.43 | n/a (<1 day) | 0/1 | ANT-USDC |
| unhedged | $1,012.06 | n/a (<1 day) | 1/1 | ANT-USDC (-0.2%, story 16.0/16.0, pool 4h/24h 0.58, SOL 4h/24h 0.69) |
| trend_lp | $1,013.82 | n/a (<1 day) | 1/1 | ZEC-USDC (-0.0%, story 12.0/12.0, pool 4h/24h 1.21, SOL 4h/24h 0.69) |

spread3: hedged, best 3 pools. fast_switch: hedged, switches at +15 pts, no safety exit. unhedged: top-fee business pool, price risk kept, -10% exit, takes profit at +3% once the story and trading fade (or locks it if half the gain is given back). trend_lp: unhedged, only pools whose fees are still rising.

## LONG-TERM: attention LP (pool fees on trending assets, paper)

Earn pool fees on an asset while attention and volume are high (paper, $1,000 per book). LP value = sqrt(price move) + real pool fees x our share; hedged = LP + short of the asset half on Hyperliquid (real funding). LP books exit to lending when pool fees fall below 3x the lending rate (back in above 5x); BRK.Bx is paired with SOL and has no perp to hedge with.

| Asset | Since | Price | LP | LP + hedge | Spot | Fees earned | Volume/TVL 24h |
|---|---|---|---|---|---|---|---|
| ANT | 12-01 20:00 | $111.97 -> $108.13 | $984.95 | $1,001.92 | $965.69 | $2.27 / $2.29 (funding $-0.14) | 3.7x |
| BRK.Bx | 12-02 01:00 | $570.37 -> $574.26 | $1,036.55 | no perp | $1,006.82 | $29.40 / $0.00 (funding $+0.00) | 19.3x |
| ZEC | 12-02 01:00 | $810.04 -> $805.20 | $997.50 | $1,000.57 | $994.02 | $0.49 / $0.49 (funding $+0.02) | 1.9x |

## SHORT-TERM: runner book (paper): trending legit coins with organic buying; profits banked and fed to the long-term books

**$1,019.53** from $1,000: working $759.88, in positions $227.13, **banked in USDC $32.52**, fed into the long-term books so far $0.00, avg $+13.02/day.
Closed trades 4, won 2 (50%), total P&L $+10.95.
Rules: legit coins with organic buy/sell >= 1.15 in 1h and 6h (>= 1 in 24h), price rising this hour, not up >50% in 24h, on >= 2 trending/social/news sources. Exit: -20% stop; half at +25% (stop -> entry), rest at +50%; 72h max. Banked profit feeds the long-term books every 7 days. New buys only in a hot market: SOL $72.44 vs 20-day avg $72.52 (DOWN); memecoins trending in 48h: 3 (BOME, TRUMP, kBONK). Now: 16 coins pass the legitimacy checks, 2 with consistent buy pressure.

| Holding | Type | Bought | $ | Why |
|---|---|---|---|---|
| ZEC | narrative | 12-01 17:00 | $50 | topic 'zcash' |
| paws | narrative | 12-01 17:00 | $25 | topic 'snow leopard paws at you' |
| Huss | narrative | 12-01 20:00 | $50 | topic 'huss' |
| WLFI | narrative | 12-01 20:00 | $50 | topic 'wlfi' |
| LINK | narrative | 12-02 01:00 | $50 | topic 'chainlink' |

**Today's topics** (news, Telegram, Google Trends, CoinGecko, X via J7): warren buffett (4chan /biz/, google news, hacker news); michael caine (4chan /biz/, google news, lemmy); schumer (google news, polymarket, wikipedia); huang (4chan /biz/, google news, news); anthropic (4chan /biz/, google trends, news); jensen (4chan /biz/, google news, telegram); trump (4chan /biz/, google news, news); john wayne (google news, wikipedia, x trends); binance (4chan /biz/, news, telegram); zcash (coingecko, news, telegram)

Coins themed on those topics: 218 found, 2 pass the organic / safety checks for new coins: CLAUDIA ('revival', 1347h old, 18611 holders, buy/sell 0.21); Huss ('huss', 371h old, 3761 holders, buy/sell 1.70) Narrative sleeve: up to 5 x $50, -25% stop, half at +25%, rest at +50%, 24h max.

| Top organic flow now | buy/sell 1h | 6h | 24h | attention |
|---|---|---|---|---|
| MASK | 1.94 | 7.03 | 3.41 | 0 |
| ORCA | 2.75 | 2.70 | 0.27 | 0 |
| STONK | 1.59 | 1.25 | 1.32 | 3 |
| JUP | 1.91 | 0.88 | 0.92 | 0 |
| Bonk | 1.30 | 1.18 | 1.14 | 3 |
| ANTFUN | 1.06 | 1.56 | 1.14 | 0 |
| TROLL | 0.97 | 1.25 | 1.46 | 1 |
| CATE | 1.16 | 1.05 | 0.87 | 3 |

| Most attention now (any token) | score | news | Telegram | trending lists |
|---|---|---|---|---|
| ORACLE | 7 | 1 | 5 | pump.fun live |
| USELESS | 3 | 0 | 0 | geckoterminal 1h, geckoterminal 24h, geckoterminal 6h |
| CATE | 3 | 0 | 1 | geckoterminal 24h, geckoterminal 6h |
| ANSEM | 3 | 0 | 2 | geckoterminal 6h |
| None | 3 | 0 | 0 | geckoterminal 1h, geckoterminal 24h, geckoterminal 6h |
| CLAUDIA | 3 | 0 | 0 | geckoterminal 1h, geckoterminal 24h, geckoterminal 6h |
| STONK | 3 | 0 | 0 | geckoterminal 1h, geckoterminal 24h, geckoterminal 6h |
| None | 3 | 0 | 0 | geckoterminal 1h, geckoterminal 24h, geckoterminal 6h |

Backtest (runner_portfolio.py / runner_regime.py, 16 memecoins, 208 days, $1,000): 10 slots with the hot-market filter +$225 (+$1.08/day, 50 trades); without the filter -$3. Losing stretches happen (May-Aug 2026 lost money with every exit rule).

Last trades: Squishy second target $+22.45; MYRO stop-loss $-15.01; ANTHROPIC time limit $+3.62; SPCX time limit $-0.11

## SHORT-TERM: bad-news shorts (paper, measuring)

**$500.26** from $500 (paper, measuring). Rule: short $100 at 1x when a corroborated trend-finder topic turns negative and names an asset with a perp (crypto or tokenized stock); stop +8% stocks / +12% crypto, target -10%, 72h.
Closed 0.

- open: BNB short since 12-01 21:00 on 'binance': +0.3%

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

**Equity $998.05** (start $0), avg **$+614.19/day**. Liquidations 0, margin moves 0, switches 0.

### Positions

| Token | Short on | Notional/leg | Opened |
|---|---|---|---|

### Right now: biggest Hyperliquid-vs-Gate gaps (annualized)

| Token | Gap | Lighter | Binance | Bybit | OI | 24h chg | CoinGecko trending | DexScreener boost |
|---|---|---|---|---|---|---|---|---|
| BERA | +308% | -1412% | -1233% | -1485% | $2M | +5.7% | - | - |
| WLFI | +89% | -152% | -167% | -94% | $8M | +2.9% | 1 | - |
| USELESS | +80% | +11% | +11% | +11% | $4M | -1.5% | - | - |
| CRV | +36% | +11% | -4% | +11% | $5M | -2.2% | - | - |
| JUP | +33% | -12% | -12% | +11% | $7M | -2.9% | - | - |
| TAO | +31% | -24% | -29% | -55% | $18M | -1.9% | - | - |
| ZRO | +28% | +40% | +9% | -15% | $39M | -4.8% | - | - |
| APT | +21% | +11% | -5% | -14% | $2M | -1.6% | - | - |
