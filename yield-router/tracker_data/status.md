# Paper plan tracker (no real money)

Updated 2026-12-07 21:00 UTC. Settings: plan.json.

## LONG-TERM: coin books

**Total $1,206.04** from $1,220 (7 coin books by weight), avg **$-2.35/day** over 6.0 days. Lending rate 3.51%. Reversal stages fired: 1/3 (cap 2026-12-04).

| Coin | Value | vs bought at start | Price (start) | Holdings | Reserve | Ladder levels (filled ✓) |
|---|---|---|---|---|---|---|
| SOL | $412.27 | $338.11 | $59.41 ($73.30) | 2.843 hedged 67%; 1.016 unhedged (cost $61) | $118.23 | ✓67.66, 50.00 (-16%), 40.00 (-33%), 25.85 (-56%) |
| NEET | $169.76 | $143.75 | $0.01977 ($0.02299) | 2729 unhedged (cost $53) | $115.80 | ✓0.0217, 0.01756 (-11%), 0.01092* (-45%) |
| ZEC | $155.66 | $145.73 | $741.17 ($850.15) | 0.07551 hedged 67%; 0.02806 unhedged (cost $23) | $55.18 | ✓773.10, 536.88 (-28%), 480.51 (-35%) |
| USELESS | $121.23 | $99.98 | $0.08063 ($0.09449) | 474.7 unhedged (cost $35) | $82.95 | ✓0.08348, 0.06273 (-22%), 0.04488* (-44%) |
| PUMP | $114.01 | $93.05 | $0.002335 ($0.00294) | 1.808e+04 hedged 67%; 6540 unhedged (cost $15) | $42.52 | ✓0.002613, 0.001883 (-19%), 0.001671 (-28%) |
| JUP | $113.49 | $97.36 | $0.2025 ($0.2437) | 209.7 hedged 67%; 77.53 unhedged (cost $15) | $42.52 | ✓0.2048, 0.1662 (-18%), 0.1371 (-32%) |
| STONK | $119.62 | $91.32 | $0.04757 ($0.06103) | 772.2 unhedged (cost $35) | $82.88 | ✓0.0534*, 0.04272* (-10%), 0.02899* (-39%) |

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

**$1,014.61** from $1,000 (paper, started 2026-12-01); the live SOL book is $412.27. Now: spot 34%, hedge 39%, lend 26%.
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

Coins like NEET: 9+ months old, 2+ comebacks of +100% off a 30-day low, real volume on 80%+ of days, holding up vs SOL (180 days no worse than -25%). Bought only when SOL/BTC or the coin reaches a support level AND attention returns. Checked 0 candidates on 2026-12-07.

| Coin | Age | Market cap | Holders (30d) | Comebacks | vs SOL 90d / 180d / since launch | Worst drop vs SOL's (180d) | Attention now |
|---|---|---|---|---|---|---|---|

## LONG-TERM: operator (farms fees where the attention is, trades support/resistance zones, lends only parked profit; paper)

**$888.05** from $1,000 (-111.95, -19.19/day; target +$1/day, stretch +$50/day). Parked profit $16.38; idle cash $0.00.

- Attention farm (every 5 min in the live trader): $672.02 from $694.19 (-22.17) in ANT-USDC (-0.2%)
- Fee farm (hedged): $85.36 in ZEC-USDC (+0.1%), ANT-USDC (+0.9%)
- Zone trades: short SOL 65.208 -> 59.495 (stop 69.4465, target 49.854): broke support 69.088 (held a day ago)
- Lead story: 'tesla' (score 23) -> perp xyz:TSLA
- Trend / rotation positions: none; watching for rotation shorts: xyz:NVDA
- Closed zone trades: 15, won 3, total $-93.48
- Zone trades PAUSED (owner 12-06); shadow: 4 open, 2 closed, won 0, avg -9.0% of margin

| Day | P&L | $1 met |
|---|---|---|
| 2026-12-02 | $-25.91 | no |
| 2026-12-03 | $-34.25 | no |
| 2026-12-04 | $+18.18 | yes |
| 2026-12-05 | $+0.27 | no |
| 2026-12-06 | $-39.27 | no |
| 2026-12-07 | $-6.26 | no |

## LONG-TERM: carry book ($1/day target without price risk: best hedged pool or lending, paper)

**$1,017.62** from $1,000 (+17.62 over 5.8 days, +3.02/day; target +$1.00/day, never down). Now: ANT-USDC LP + hedge (fees $7.25, funding $+0.01, expected 429% APR).
Rule: hold the market-neutral pool (fees + funding - hedging loss) that pays most among legitimate-business pools with a perp hedge, else USDC lending; switch at +30 points APR (out of a held pool: repaid within 2 days and the same leader 2 hours running); safety exit at -0.5%.

| Day | P&L | Target met |
|---|---|---|
| 2026-12-02 | $+5.98 | yes |
| 2026-12-03 | $-1.43 | no |
| 2026-12-04 | $+17.53 | yes |
| 2026-12-05 | $-11.16 | no |
| 2026-12-06 | $+1.35 | yes |
| 2026-12-07 | $+5.34 | yes |

Best candidates now:

| Pool | Expected net APR | Fees | Funding | Hedging loss | TVL |
|---|---|---|---|---|---|
| ANT-USDC | 648% | 658% | +3% | -11% | $487,801 |
| SOL-HYPE | 183% | 178% | +11% | -5% | $411,421 |
| SPCX-SOL | 164% | 164% | +8% | -6% | $501,661 |
| ANT-USDC | 158% | 168% | +3% | -11% | $473,860 |
| ZEC-USDC | 153% | 175% | +5% | -26% | $367,711 |

## LONG-TERM: carry experiments ($1,000 paper each: riskier ways to earn pool fees)

| Variant | Value | Per day | Days at +$1 | Holding |
|---|---|---|---|---|
| spread3 | $1,020.07 | +3.44 | 5/6 | ZEC-USDC, ANT-USDC, SOL-HYPE |
| fast_switch | $1,025.98 | +4.45 | 3/6 | ANT-USDC |
| unhedged | $1,064.39 | +11.04 | 2/6 | lending |
| trend_lp | $1,019.29 | +3.31 | 3/6 | lending |
| unhedged_park | $1,028.40 | +4.87 | 2/6 | ANT-USDC (-1.1%, story 11.0/11.0, pool 4h/24h 1.0, SOL 4h/24h 1.62) |

spread3: hedged, best 3 pools. fast_switch: hedged, switches at +15 pts, no safety exit. unhedged: top-fee business pool, price risk kept, -10% exit, takes profit at +3% once the story and trading fade (or locks it if half the gain is given back). trend_lp: unhedged, only pools whose fees are still rising. unhedged_park (owner 12-05): copy of unhedged from 12-05; when it is all cash, the cash follows the paper book with the most gain over 24h (one book a day), out to lending as soon as it gives back any gain (profit lock) or is down 1%.

## LONG-TERM: attention LP (pool fees on trending assets, paper)

Earn pool fees on an asset while attention and volume are high (paper, $1,000 per book). LP value = sqrt(price move) + real pool fees x our share; hedged = LP + short of the asset half on Hyperliquid (real funding). LP books exit to lending when pool fees fall below 3x the lending rate (back in above 5x); BRK.Bx is paired with SOL and has no perp to hedge with.

| Asset | Since | Price | LP | LP + hedge | Spot | Fees earned | Volume/TVL 24h |
|---|---|---|---|---|---|---|---|
| ANT | 12-01 20:00 | $111.97 -> $114.22 | $1,060.33 | $1,042.47 | $1,020.15 | $45.42 / $44.57 (funding $-0.56) | 3.5x |
| BRK.Bx | 12-02 01:00 | $570.37 -> $513.00 | $1,028.76 (out) | no perp | $899.42 | $80.26 / $0.00 (funding $+0.00) | 0.0x |
| ZEC | 12-02 01:00 | $810.04 -> $738.91 | $1,013.16 | $1,052.58 | $912.19 | $61.88 / $60.34 (funding $+0.82) | 4.0x |

## SHORT-TERM: runner book (paper): trending legit coins with organic buying; profits banked and fed to the long-term books

**$895.63** from $1,000: working $831.91, in positions $50.00, **banked in USDC $13.72**, fed into the long-term books so far $120.14, avg $+2.19/day.
Closed trades 22, won 10 (45%), total P&L $+15.75.
Rules: legit coins with organic buy/sell >= 1.15 in 1h and 6h (>= 1 in 24h), price rising this hour, not up >50% in 24h, on >= 2 trending/social/news sources. Exit: -20% stop; half at +25% (stop -> entry), rest at +50%; 72h max. Banked profit feeds the long-term books every 7 days. New buys only in a hot market: SOL $59.52 vs 20-day avg $69.25 (DOWN); memecoins trending in 48h: 1 (BOME). Now: 10 coins pass the legitimacy checks, 2 with consistent buy pressure.

| Holding | Type | Bought | $ | Why |
|---|---|---|---|---|
| JUP | narrative | 12-07 21:00 | $50 | topic 'jupiter incident 2011' |

**Today's topics** (news, Telegram, Google Trends, CoinGecko, X via J7): tesla (4chan /biz/, apewisdom, google news); spacex (4chan /biz/, apewisdom, google news); nvidia (apewisdom, gaming news, google news); jensen huang (4chan /biz/, entertainment news, gaming news); trump (4chan /biz/, google news, google trends); harry potter (bluesky, entertainment news, gaming news); michael (4chan /biz/, news, telegram); golden globes (entertainment news, gaming news, x trends); quantum (4chan /biz/, news, telegram); coinbase (4chan /biz/, news, telegram)

Coins themed on those topics: 191 found, 1 pass the organic / safety checks for new coins: JUP ('jupiter incident 2011', 25036h old, 835233 holders, buy/sell 1.53) Narrative sleeve: up to 5 x $50, -25% stop, half at +25%, rest at +50%, 24h max.

| Top organic flow now | buy/sell 1h | 6h | 24h | attention |
|---|---|---|---|---|
| ANSEM | 5.27 | 2.93 | 1.92 | 3 |
| MOODENG | 2.42 | 5.12 | 11.13 | 0 |
| VINE | 1.30 | 1.22 | 1.05 | 0 |
| JUP | 1.35 | 1.31 | 0.80 | 0 |
| KMNO | 0.92 | 0.94 | 1.02 | 0 |
| STONK | 0.66 | 0.62 | 0.97 | 0 |
| CLAUDIA | 0.35 | 1.09 | 1.17 | 2 |
| SI | 0.23 | 0.96 | 1.61 | 0 |

| Most attention now (any token) | score | news | Telegram | trending lists |
|---|---|---|---|---|
| ANSEM | 3 | 0 | 2 | geckoterminal 1h |
| None | 2 | 0 | 0 | geckoterminal 1h, geckoterminal 6h |
| None | 2 | 0 | 0 | geckoterminal 1h, geckoterminal 6h |
| CLAUDIA | 2 | 0 | 0 | geckoterminal 1h, geckoterminal 6h |
| None | 2 | 0 | 0 | geckoterminal 1h, geckoterminal 6h |
| None | 2 | 0 | 0 | geckoterminal 1h, geckoterminal 6h |
| None | 2 | 0 | 0 | geckoterminal 1h, geckoterminal 6h |
| None | 2 | 0 | 0 | geckoterminal 1h, geckoterminal 6h |

Backtest (runner_portfolio.py / runner_regime.py, 16 memecoins, 208 days, $1,000): 10 slots with the hot-market filter +$225 (+$1.08/day, 50 trades); without the filter -$3. Losing stretches happen (May-Aug 2026 lost money with every exit rule).

Last trades: SWOLF second target $+32.29; SMOOVE stop-loss $-13.84; paws second target $+19.78; BNB time limit $+3.99; INFINITE stop-loss $-15.80; Huss time limit $+13.72

## SHORT-TERM: bad-news shorts (paper, measuring)

**$516.71** from $500 (paper, measuring). Rule: short $100 at 1x when a corroborated trend-finder topic turns negative and names an asset with a perp (crypto or tokenized stock); stop +8% stocks / +12% crypto, target -10%, 72h.
Closed 3, won 3, P&L $+26.43.

- open: xyz:COIN short since 12-04 22:00 on 'coinbase': -7.8%
- open: BTC short since 12-04 23:00 on 'bitcoin': -4.0%
- open: xyz:TSLA short since 12-07 12:00 on 'tesla': +1.7%
- open: xyz:SPCX short since 12-07 17:00 on 'spacex': +0.2%
- open: xyz:NVDA short since 12-07 20:00 on 'nvidia': +0.1%
- BNB on 'binance': target -10%, $+11.27
- BNB on 'binance': target -10%, $+10.35
- xyz:ANT on 'anthropic': 72h limit, $+4.81

## SHORT-TERM: pump-short sleeve (paper): short meme perps after a pump starts to fade

**$456.01** from $500 (paper). Rule: after a +50% pump in 72h, short at 1x once it closes 15% below its top; stop +25%, target -50%, 7 days max (short_pumps.py: 99 trades, 68% won, +5.3%/trade, worst -29%).
Closed 2, won 0, P&L $-50.54; banked $0.00.

| Short | Since | Entry | Now | P&L | Funding |
|---|---|---|---|---|---|
| AZTEC | 12-07 12:00 | 0.009812 | 0.009116 | +7.1% | $-0.54 |
- STRK: squeeze stop +25%, $-25.29
- ZETA: squeeze stop +25%, $-25.25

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

Data as of 2026-12-06. BTC $46,335, -63% from its all-time high. Backtest (2018, 2020, 2022): this plan paid 22-73% above the exact bottom and turned $1k into $4.5-4.9k two years after it.

| Stage (1/3 each) | Trigger | Now |
|---|---|---|
| 1 Capitulation | MVRV < 1 or funding < -5%/yr (funding fired 10 days before the 2022 bottom; MVRV 5 months early) | MVRV 0.90, funding -4.2%/yr ✅ |
| 2 Inflation clearly falling | CPI down >1 pt over 6 months (fired 1-65 days after each bottom) | CPI 3.7% ❌ |
| 3 Trend turns | BTC back above its 200-day average after 30+ days below | $46,335 vs $70,690 ❌ |

Other context: below the 200-week average ($68,472) ✅ - rare, but in 2022 it fired 5 months early.
Long-term buys only; this is a plan to test on paper, not a prediction.

## Support map

Recomputed daily (support_levels.py). Since 2023 support held clearly better than random levels for BTC and ZEC, a little for PYTH, and not for SOL, JUP or PUMP: treat these as buy zones, not floors.

| Coin | Price | Near (5-20%) | Mid (20-40%) | Deep (40-65%) |
|---|---|---|---|---|
| NEET | 0.02112 | 0.02002 (-5%) | 0.01572 (-26%) | 0.01003 (-52%)* |
| USELESS | 0.07823 | 0.06273 (-20%) | 0.05476 (-30%)* | 0.03307 (-58%) |
| PUMP | 0.002364 | 0.002077 (-12%) | 0.001671 (-29%) | 0.00136 (-42%) |
| JUP | 0.2132 | 0.1774 (-17%) | 0.1662 (-22%) | 0.1089 (-49%) |
| STONK | 0.04781 | 0.04183 (-12%)* | 0.03347 (-30%)* | 0.02703 (-43%) |

## Watchlist

Bear-market resilience (resilience_screen.py, daily): performance vs SOL, drop from the 12-month high, volatility, revenue.

| Token | Price | 180d vs SOL | 90d vs SOL | From 12m high | Revenue 30d | Perp | Score |
|---|---|---|---|---|---|---|---|
| RAY | 1.234 | +127% | +79% | -50% | $1.6M | yes | +6.3 |
| JUP | 0.2113 | +45% | +41% | -44% | $6.9M | yes | +4.4 |
| ZEC | 817.8 | +102% | +22% | -51% | - | yes | +3.2 |
| PYTH | 0.04212 | +41% | +32% | -55% | - | yes | +2.4 |
| JitoSOL | 80.46 | +2% | +1% | -50% | $0.3M | no | +2.1 |
| MET | 0.1558 | +64% | +33% | -65% | $1.8M | yes | +2.1 |
| KMNO | 0.01918 | +37% | +31% | -62% | $0.6M | no | +2.0 |
| cbBTC | 4.64e+04 | -20% | -0% | -52% | - | yes | +1.4 |
| PUMP | 0.002369 | +66% | -8% | -64% | $25.7M | yes | +1.3 |
| SOL | 61.18 | +0% | +0% | -58% | - | yes | +1.1 |
| ORCA | 1.089 | +14% | +20% | -66% | $0.7M | no | +0.6 |
| RENDER | 1.056 | -30% | +16% | -59% | - | yes | +0.6 |
| NEET | 0.02067 | -9% | +28% | -59% | - | no | -0.2 |
| WIF | 0.1274 | -13% | -0% | -71% | - | yes | -0.7 |
| PENGU | 0.003495 | -45% | -30% | -74% | - | yes | -2.4 |
| BONK | 0.00187 | -54% | +1% | -85% | - | yes | -2.4 |
| POPCAT | 0.02402 | -38% | -22% | -78% | - | yes | -2.4 |
| HNT | 0.191 | -45% | -40% | -75% | - | yes | -2.8 |
| JTO | 0.162 | -71% | -38% | -80% | $0.3M | yes | -3.7 |
| FARTCOIN | 0.06035 | -46% | -40% | -87% | - | yes | -4.2 |
| TRUMP | 0.7334 | -53% | -46% | -88% | - | yes | -4.2 |

## Funding-gap hedge

Off (plan.json gap_hedge_capital = 0); the equity below is left over from before the 12-01 restart. Liquidations 0, margin moves 0, switches 0.

### Positions

| Token | Short on | Notional/leg | Opened |
|---|---|---|---|

### Right now: biggest Hyperliquid-vs-Gate gaps (annualized)

| Token | Gap | Lighter | Binance | Bybit | OI | 24h chg | CoinGecko trending | DexScreener boost |
|---|---|---|---|---|---|---|---|---|
| CC | +86% | -104% | -102% | -77% | $3M | -3.9% | - | - |
| XLM | +48% | -25% | -37% | -42% | $4M | +3.2% | - | - |
| ARB | +37% | +11% | -13% | +2% | $6M | -4.5% | - | - |
| WLD | +33% | -25% | -30% | -54% | $19M | -0.4% | - | - |
| GRAM | +31% | -4% | -8% | -44% | $7M | -0.4% | - | - |
| XPL | +22% | +5% | +11% | -46% | $12M | +7.7% | - | - |
| TRUMP | +20% | +11% | -3% | +10% | $8M | +0.6% | 1 | - |
| SUI | +19% | +4% | -18% | -4% | $13M | -0.1% | - | - |
