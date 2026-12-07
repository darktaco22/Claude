# Paper plan tracker (no real money)

Updated 2026-12-07 02:00 UTC. Settings: plan.json.

## LONG-TERM: coin books

**Total $1,097.39** from $1,100 (7 coin books by weight), avg **$-0.50/day** over 5.2 days. Lending rate 3.41%. Reversal stages fired: 1/3 (cap 2026-12-04).

| Coin | Value | vs bought at start | Price (start) | Holdings | Reserve | Ladder levels (filled ✓) |
|---|---|---|---|---|---|---|
| SOL | $399.89 | $334.68 | $61.33 ($73.30) | 3.105 hedged 67%; 1.016 unhedged (cost $61) | $100.51 | ✓67.66, 50.00 (-18%), 40.00 (-35%), 25.85 (-58%) |
| NEET | $153.30 | $131.99 | $0.02023 ($0.02299) | 2729 unhedged (cost $53) | $98.09 | ✓0.0217, 0.01756 (-13%), 0.01092* (-46%) |
| ZEC | $141.98 | $142.82 | $809.48 ($850.15) | 0.07551 hedged 67%; 0.02806 unhedged (cost $23) | $37.73 | ✓773.10, 536.88 (-34%), 480.51 (-41%) |
| USELESS | $103.70 | $85.42 | $0.08071 ($0.09449) | 474.7 unhedged (cost $35) | $65.39 | ✓0.08348, 0.06273 (-22%), 0.04488* (-44%) |
| PUMP | $97.33 | $81.16 | $0.002386 ($0.00294) | 1.808e+04 hedged 67%; 6540 unhedged (cost $15) | $25.13 | ✓0.002613, 0.001883 (-21%), 0.001671 (-30%) |
| JUP | $97.73 | $87.16 | $0.2124 ($0.2437) | 209.7 hedged 67%; 77.53 unhedged (cost $15) | $25.13 | ✓0.2048, 0.1662 (-22%), 0.1371 (-35%) |
| STONK | $103.46 | $80.94 | $0.0494 ($0.06103) | 772.2 unhedged (cost $35) | $65.32 | ✓0.0534*, 0.04272* (-14%), 0.02899* (-41%) |

'vs bought at start' = value if the whole $1,000 had bought the coin on day 1. * = no trading history at that level. Alts' level i also fires when SOL touches SOL's level i.

**Recent events:**

- 12-04 21:00 [plan] STONK: level 2 armed at $0.04099 (its level); buys when attention returns (volume >= 1.5x its 30-day median, price above its 7-day average, holders growing).
- 12-04 23:00 [plan] NEET: level 2 armed at $0.01665 (its level); buys when attention returns (volume >= 1.5x its 30-day median, price above its 7-day average, holders growing).
- 12-05 20:00 [plan] Reversal stage fired: capitulation (1/3). Hedges drop to 67%; reserves buy 1/3.
- 12-05 20:00 [plan] SOL: stage buy $41 at $56.46 (unhedged).
- 12-05 20:00 [plan] NEET: stage buy $46 at $0.01923 (unhedged).
- 12-05 20:00 [plan] ZEC: stage buy $15 at $828.13 (unhedged).
- 12-05 20:00 [plan] USELESS: stage buy $30 at $0.07255 (unhedged).
- 12-05 20:00 [plan] PUMP: stage buy $10 at $0.002175 (unhedged).
- 12-05 20:00 [plan] JUP: stage buy $10 at $0.1851 (unhedged).
- 12-05 20:00 [plan] STONK: stage buy $30 at $0.04434 (unhedged).

## LONG-TERM: SOL daily allocator (paper, next to the live SOL book)

**$1,025.88** from $1,000 (paper, started 2026-12-01); the live SOL book is $399.89. Now: spot 35%, hedge 39%, lend 26%.
Rule: 100% staked SOL while SOL is above both its 50-day and 200-day averages; otherwise the live plan mix (longterm_allocator.py: beat the live rule in 32/54 start dates since 2018, median +4.6%).

| Day | Decision | Why | Fear/greed | Attention | News volume | News tone |
|---|---|---|---|---|---|---|
| 2026-12-07 | no change | SOL $61.18 below its 50-day ($83.41), below its 200-day ($86.84): live plan mix (1/3 stages) | 6 | 0.87x | 0.49x | - |
| 2026-12-06 | moved $334 | SOL $56.61 below its 50-day ($84.26), below its 200-day ($86.96): live plan mix (1/3 stages) | 8 | 0.82x | -x | - |
| 2026-12-05 | no change | SOL $57.58 below its 50-day ($85.21), below its 200-day ($87.10): live plan mix (0/3 stages) | 9 | 0.8x | -x | - |
| 2026-12-04 | no change | SOL $68.77 below its 50-day ($86.17), below its 200-day ($87.24): live plan mix (0/3 stages) | 6 | 0.8x | 0.59x | - |
| 2026-12-03 | no change | SOL $70.50 below its 50-day ($86.88), below its 200-day ($87.32): live plan mix (0/3 stages) | 13 | 0.82x | -x | - |
| 2026-12-02 | no change | SOL $72.45 below its 50-day ($87.60), below its 200-day ($87.40): live plan mix (0/3 stages) | 12 | 0.88x | -x | - |
| 2026-12-01 | opened | SOL $72.54 below its 50-day ($88.27), below its 200-day ($87.48): live plan mix (0/3 stages) | 12 | 0.9x | 0.18x | -0.19 |

Attention and news volume are vs their past-year median (1.0x = normal). Tone: last 7 days minus the 90-day norm.

## LONG-TERM: narrative coins to watch (like NEET)

Coins like NEET: 9+ months old, 2+ comebacks of +100% off a 30-day low, real volume on 80%+ of days, holding up vs SOL (180 days no worse than -25%). Bought only when SOL/BTC or the coin reaches a support level AND attention returns. Checked 0 candidates on 2026-12-06.

| Coin | Age | Market cap | Holders (30d) | Comebacks | vs SOL 90d / 180d / since launch | Worst drop vs SOL's (180d) | Attention now |
|---|---|---|---|---|---|---|---|

## LONG-TERM: operator (farms fees where the attention is, trades support/resistance zones, lends only parked profit; paper)

**$922.34** from $1,000 (-77.66, -15.40/day; target +$1/day, stretch +$50/day). Parked profit $16.38; idle cash $-0.00.

- Attention farm (every 5 min in the live trader): $704.41 from $694.19 (+10.22) in ANT-USDC (+0.0%)
- Fee farm (hedged): $0.00 in nothing
- Zone trades: short SOL 65.208 -> 61.38 (stop 69.4465, target 49.854): broke support 69.088 (held a day ago)
- Lead story: 'nvidia' (score 16) -> pool NVDA-USDC
- Trend / rotation positions: trend long xyz:NVDA 139.64 -> 136.83 (stop 132.658, target 156.397); watching for rotation shorts: xyz:NVDA
- Closed zone trades: 14, won 3, total $-81.97
- Zone trades PAUSED (owner 12-06); shadow: 3 open, 0 closed, won 0, avg +0.0% of margin

| Day | P&L | $1 met |
|---|---|---|
| 2026-12-02 | $-25.91 | no |
| 2026-12-03 | $-34.25 | no |
| 2026-12-04 | $+18.18 | yes |
| 2026-12-05 | $+0.27 | no |
| 2026-12-06 | $-39.27 | no |
| 2026-12-07 | $-4.35 | no |

## LONG-TERM: carry book ($1/day target without price risk: best hedged pool or lending, paper)

**$1,012.66** from $1,000 (+12.66 over 5.0 days, +2.51/day; target +$1.00/day, never down). Now: ZEC-USDC LP + hedge (fees $4.96, funding $+0.10, expected 322% APR).
Rule: hold the market-neutral pool (fees + funding - hedging loss) that pays most among legitimate-business pools with a perp hedge, else USDC lending; switch at +30 points APR (out of a held pool: repaid within 2 days and the same leader 2 hours running); safety exit at -0.5%.

| Day | P&L | Target met |
|---|---|---|
| 2026-12-02 | $+5.98 | yes |
| 2026-12-03 | $-1.43 | no |
| 2026-12-04 | $+17.53 | yes |
| 2026-12-05 | $-11.16 | no |
| 2026-12-06 | $+1.35 | yes |
| 2026-12-07 | $+0.39 | no |

Best candidates now:

| Pool | Expected net APR | Fees | Funding | Hedging loss | TVL |
|---|---|---|---|---|---|
| ZEC-USDC | 183% | 204% | +5% | -25% | $486,008 |
| SOL-HYPE | 145% | 140% | +11% | -4% | $420,305 |
| HYPE-USDC | 120% | 124% | +5% | -8% | $1,219,366 |
| HYPE-SOL | 117% | 112% | +11% | -4% | $1,615,653 |
| cbBTC-USDC | 108% | 112% | +5% | -8% | $1,469,888 |

## LONG-TERM: carry experiments ($1,000 paper each: riskier ways to earn pool fees)

| Variant | Value | Per day | Days at +$1 | Holding |
|---|---|---|---|---|
| spread3 | $1,019.25 | +3.82 | 4/6 | ZEC-USDC, SOL-HYPE, HYPE-USDC |
| fast_switch | $1,028.42 | +5.64 | 3/6 | SOL-HYPE |
| unhedged | $1,064.04 | +12.70 | 2/6 | ZEC-USDC (-0.3%, story 0/0, pool 4h/24h 1.18, SOL 4h/24h 0.77) |
| trend_lp | $1,018.95 | +3.76 | 3/6 | ZEC-USDC (-1.2%, story 0/0, pool 4h/24h 1.18, SOL 4h/24h 0.77) |
| unhedged_park | $1,056.36 | +11.18 | 2/6 | ZEC-USDC (-0.3%, story 0/0, pool 4h/24h 1.18, SOL 4h/24h 0.77) |

spread3: hedged, best 3 pools. fast_switch: hedged, switches at +15 pts, no safety exit. unhedged: top-fee business pool, price risk kept, -10% exit, takes profit at +3% once the story and trading fade (or locks it if half the gain is given back). trend_lp: unhedged, only pools whose fees are still rising. unhedged_park (owner 12-05): copy of unhedged from 12-05; when it is all cash, the cash follows the paper book with the most gain over 24h (one book a day), out to lending as soon as it gives back any gain (profit lock) or is down 1%.

## LONG-TERM: attention LP (pool fees on trending assets, paper)

Earn pool fees on an asset while attention and volume are high (paper, $1,000 per book). LP value = sqrt(price move) + real pool fees x our share; hedged = LP + short of the asset half on Hyperliquid (real funding). LP books exit to lending when pool fees fall below 3x the lending rate (back in above 5x); BRK.Bx is paired with SOL and has no perp to hedge with.

| Asset | Since | Price | LP | LP + hedge | Spot | Fees earned | Volume/TVL 24h |
|---|---|---|---|---|---|---|---|
| ANT | 12-01 20:00 | $111.97 -> $125.58 | $1,104.52 | $1,037.74 | $1,121.55 | $38.36 / $37.76 (funding $-0.56) | 0.8x |
| BRK.Bx | 12-02 01:00 | $570.37 -> $529.05 | $1,028.69 (out) | no perp | $927.54 | $80.26 / $0.00 (funding $+0.00) | 0.0x |
| ZEC | 12-02 01:00 | $810.04 -> $805.20 | $1,053.02 | $1,049.51 | $994.02 | $57.35 / $55.77 (funding $+0.70) | 3.1x |

## SHORT-TERM: runner book (paper): trending legit coins with organic buying; profits banked and fed to the long-term books

**$1,007.26** from $1,000: working $831.91, in positions $55.21, **banked in USDC $120.13**, fed into the long-term books so far $0.00, avg $+1.13/day.
Closed trades 21, won 9 (43%), total P&L $+2.03.
Rules: legit coins with organic buy/sell >= 1.15 in 1h and 6h (>= 1 in 24h), price rising this hour, not up >50% in 24h, on >= 2 trending/social/news sources. Exit: -20% stop; half at +25% (stop -> entry), rest at +50%; 72h max. Banked profit feeds the long-term books every 7 days. New buys only in a hot market: SOL $61.04 vs 20-day avg $69.70 (DOWN); memecoins trending in 48h: 1 (BOME). Now: 11 coins pass the legitimacy checks, 1 with consistent buy pressure.

| Holding | Type | Bought | $ | Why |
|---|---|---|---|---|
| Huss | narrative | 12-06 21:00 | $50 | topic 'huss' |

**Today's topics** (news, Telegram, Google Trends, CoinGecko, X via J7): nvidia (4chan /biz/, apewisdom, google news); google (google trends, hacker news, news); huang (gaming news, google news, polymarket); chuck schumer (entertainment news, google news, lemmy); jensen huang (gaming news, google news, polymarket); anthropic (4chan /biz/, hacker news, news); tornado (4chan /biz/, google news, news); quantum (4chan /biz/, news, telegram); steam (4chan /biz/, gaming news, google trends); texans (google trends, polymarket, x trends)

Coins themed on those topics: 184 found, 0 pass the organic / safety checks for new coins. Narrative sleeve: up to 5 x $50, -25% stop, half at +25%, rest at +50%, 24h max.

| Top organic flow now | buy/sell 1h | 6h | 24h | attention |
|---|---|---|---|---|
| MASK | 3.61 | 4.05 | 3.58 | 0 |
| USELESS | 3.37 | 0.48 | 0.96 | 0 |
| SI | 1.26 | 2.11 | 1.13 | 0 |
| ANSEM | 1.66 | 0.97 | 1.13 | 2 |
| CLAUDIA | 1.17 | 0.69 | 1.30 | 1 |
| STONK | 0.76 | 1.57 | 0.88 | 2 |
| MET | 0.78 | 0.67 | 2.38 | 0 |
| KMNO | 0.85 | 0.69 | 1.29 | 1 |

| Most attention now (any token) | score | news | Telegram | trending lists |
|---|---|---|---|---|
| None | 2 | 0 | 0 | geckoterminal 1h, geckoterminal 6h |
| None | 2 | 0 | 0 | geckoterminal 1h, geckoterminal 6h |
| None | 2 | 0 | 0 | geckoterminal 1h, geckoterminal 6h |
| None | 2 | 0 | 0 | geckoterminal 1h, geckoterminal 6h |
| None | 2 | 0 | 0 | geckoterminal 1h, geckoterminal 6h |
| ANSEM | 2 | 0 | 2 |  |
| None | 2 | 0 | 0 | geckoterminal 1h, geckoterminal 6h |
| None | 2 | 0 | 0 | geckoterminal 1h, geckoterminal 6h |

Backtest (runner_portfolio.py / runner_regime.py, 16 memecoins, 208 days, $1,000): 10 slots with the hot-market filter +$225 (+$1.08/day, 50 trades); without the filter -$3. Losing stretches happen (May-Aug 2026 lost money with every exit rule).

Last trades: Huss stop-loss $-14.84; SWOLF second target $+32.29; SMOOVE stop-loss $-13.84; paws second target $+19.78; BNB time limit $+3.99; INFINITE stop-loss $-15.80

## SHORT-TERM: bad-news shorts (paper, measuring)

**$517.44** from $500 (paper, measuring). Rule: short $100 at 1x when a corroborated trend-finder topic turns negative and names an asset with a perp (crypto or tokenized stock); stop +8% stocks / +12% crypto, target -10%, 72h.
Closed 2, won 2, P&L $+21.62.

- open: xyz:ANT short since 12-04 20:00 on 'anthropic': -1.8%
- open: xyz:COIN short since 12-04 22:00 on 'coinbase': +0.5%
- open: BTC short since 12-04 23:00 on 'bitcoin': -3.0%
- BNB on 'binance': target -10%, $+11.27
- BNB on 'binance': target -10%, $+10.35

## SHORT-TERM: pump-short sleeve (paper): short meme perps after a pump starts to fade

**$474.71** from $500 (paper). Rule: after a +50% pump in 72h, short at 1x once it closes 15% below its top; stop +25%, target -50%, 7 days max (short_pumps.py: 99 trades, 68% won, +5.3%/trade, worst -29%).
Closed 1, won 0, P&L $-25.29; banked $0.00.

- STRK: squeeze stop +25%, $-25.29

## Trend finder: runner post-mortem (daily self-check of the sources)

    21 runners logged; matched a tracked topic: 3; picked by the scanner: 2; passed checks: 1
    sources that carried runner themes: telegram 3, 4chan /biz/ 2, polymarket 1, news 1, wikipedia 1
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
      Pois       +286%  mcap $1,979,382  NO TOPIC (blind spot)

## Market mood

Fear & Greed **6** (Extreme Fear). BTC $46,405 vs 50-day avg $69,200 (below: downtrend). In extreme fear the hedge still worked historically (gap +8.8%/yr), but more coins had negative funding.

**Phase: 1 Bear + Fed hiking.** Long BTC -13%/yr, short BTC -14%/yr (violent rallies hurt both), single-venue hedge -2%, lending +4%. Use: stablecoin lending as the core, plus the cross-exchange gap hedge on 1 token at 3x or less. No directional bets.

2022 turning-point checklist (in 2022-23 these came in roughly this order before the recovery):

| Signal | 2022-23 | Now |
|---|---|---|
| Inflation peaks and starts falling | CPI peaked Jun 2022 (9.0%) | CPI 4.1%, +0.1 pts vs 6 months ago ❌ |
| Capitulation: extreme fear | F&G hit 6 (Jun 2022) | F&G 30-day avg 14 ✅ |
| Deep drawdown | BTC -73% from high at the Nov 2022 bottom | BTC -53% from 12-month high ❌ |
| BTC back above its 200-day average | Jan 13 2023 | $46,405 vs $70,741 ❌ |
| Fed stops hiking | Last hike Jul 2023 (6 months after the turn) | Fed 4.00%, +0.25 in 6 months ❌ |

One past cycle is a guide, not a forecast. The 2026 hikes are far smaller than 2022 (+0.25 vs +4.25 points).

## Bottom watch: 3-stage long-term buying plan

Data as of 2026-12-05. BTC $42,835, -66% from its all-time high. Backtest (2018, 2020, 2022): this plan paid 22-73% above the exact bottom and turned $1k into $4.5-4.9k two years after it.

| Stage (1/3 each) | Trigger | Now |
|---|---|---|
| 1 Capitulation | MVRV < 1 or funding < -5%/yr (funding fired 10 days before the 2022 bottom; MVRV 5 months early) | MVRV 0.83, funding -0.6%/yr ✅ |
| 2 Inflation clearly falling | CPI down >1 pt over 6 months (fired 1-65 days after each bottom) | CPI 3.7% ❌ |
| 3 Trend turns | BTC back above its 200-day average after 30+ days below | $42,835 vs $70,846 ❌ |

Other context: below the 200-week average ($68,455) ✅ - rare, but in 2022 it fired 5 months early.
Long-term buys only; this is a plan to test on paper, not a prediction.

## Support map

Recomputed daily (support_levels.py). Since 2023 support held clearly better than random levels for BTC and ZEC, a little for PYTH, and not for SOL, JUP or PUMP: treat these as buy zones, not floors.

| Coin | Price | Near (5-20%) | Mid (20-40%) | Deep (40-65%) |
|---|---|---|---|---|
| NEET | 0.02042 | 0.01875 (-8%) | 0.01549 (-24%) | 0.009699 (-52%)* |
| USELESS | 0.08007 | 0.07006 (-12%)* | 0.06273 (-22%) | 0.03307 (-59%) |
| PUMP | 0.00232 | 0.001883 (-19%) | 0.001671 (-28%) | 0.00136 (-41%) |
| JUP | 0.211 | 0.1774 (-16%) | 0.1662 (-21%) | 0.1089 (-48%) |
| STONK | 0.05295 | 0.04633 (-12%)* | 0.03707 (-30%)* | 0.02703 (-49%) |

## Watchlist

Bear-market resilience (resilience_screen.py, daily): performance vs SOL, drop from the 12-month high, volatility, revenue.

| Token | Price | 180d vs SOL | 90d vs SOL | From 12m high | Revenue 30d | Perp | Score |
|---|---|---|---|---|---|---|---|
| RAY | 1.061 | +112% | +56% | -57% | $1.6M | yes | +5.1 |
| JUP | 0.1933 | +43% | +32% | -48% | $7.0M | yes | +4.0 |
| ZEC | 827.3 | +113% | +27% | -50% | - | yes | +3.9 |
| KMNO | 0.01953 | +51% | +46% | -61% | $0.6M | no | +3.1 |
| PYTH | 0.03943 | +48% | +32% | -58% | - | yes | +2.6 |
| JitoSOL | 74.3 | +2% | +1% | -53% | $0.3M | no | +2.0 |
| PUMP | 0.002204 | +60% | +3% | -66% | $25.9M | yes | +1.5 |
| MET | 0.1363 | +58% | +20% | -69% | $1.8M | yes | +1.5 |
| cbBTC | 4.31e+04 | -19% | +1% | -56% | - | yes | +1.4 |
| ORCA | 1.041 | +18% | +39% | -67% | $0.7M | no | +1.4 |
| SOL | 56.61 | +0% | +0% | -61% | - | yes | +1.0 |
| RENDER | 1.014 | -27% | +22% | -61% | - | yes | +0.9 |
| WIF | 0.1216 | -9% | +5% | -72% | - | yes | -0.4 |
| NEET | 0.01846 | -11% | +16% | -63% | - | no | -0.8 |
| PENGU | 0.003405 | -41% | -27% | -74% | - | yes | -2.3 |
| BONK | 0.001752 | -53% | -3% | -86% | - | yes | -2.6 |
| POPCAT | 0.02129 | -40% | -25% | -81% | - | yes | -2.7 |
| HNT | 0.179 | -51% | -41% | -77% | - | yes | -3.2 |
| JTO | 0.1569 | -69% | -37% | -81% | $0.3M | yes | -3.8 |
| TRUMP | 0.7495 | -47% | -40% | -87% | - | yes | -4.0 |
| FARTCOIN | 0.05608 | -44% | -42% | -88% | - | yes | -4.3 |

## Funding-gap hedge

Off (plan.json gap_hedge_capital = 0); the equity below is left over from before the 12-01 restart. Liquidations 0, margin moves 0, switches 0.

### Positions

| Token | Short on | Notional/leg | Opened |
|---|---|---|---|

### Right now: biggest Hyperliquid-vs-Gate gaps (annualized)

| Token | Gap | Lighter | Binance | Bybit | OI | 24h chg | CoinGecko trending | DexScreener boost |
|---|---|---|---|---|---|---|---|---|
| JUP | +51% | +0% | -4% | +11% | $6M | +9.9% | - | - |
| FARTCOIN | +34% | +11% | +11% | +9% | $7M | +7.6% | - | - |
| BCH | +27% | -20% | -5% | +11% | $3M | +13.5% | - | - |
| ARB | +23% | +11% | -8% | +11% | $7M | +9.0% | - | - |
| NEAR | +22% | +11% | -4% | -3% | $81M | +0.7% | 9 | - |
| XPL | +22% | +11% | -12% | -103% | $11M | -0.9% | 10 | - |
| XLM | +20% | -19% | -5% | -27% | $5M | +5.6% | - | - |
| ENA | +16% | +11% | +1% | -16% | $22M | +3.7% | - | - |
