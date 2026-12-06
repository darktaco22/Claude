# Paper plan tracker (no real money)

Updated 2026-12-06 06:00 UTC. Settings: plan.json.

## LONG-TERM: coin books

**Total $1,083.37** from $1,100 (7 coin books by weight), avg **$-3.80/day** over 4.4 days. Lending rate 3.31%. Reversal stages fired: 1/3 (cap 2026-12-04).

| Coin | Value | vs bought at start | Price (start) | Holdings | Reserve | Ladder levels (filled ✓) |
|---|---|---|---|---|---|---|
| SOL | $394.62 | $320.55 | $58.74 ($73.30) | 3.105 hedged 67%; 1.016 unhedged (cost $61) | $100.03 | ✓67.66, 50.00 (-15%), 40.00 (-32%), 25.85 (-56%) |
| NEET | $151.06 | $127.75 | $0.01958 ($0.02299) | 2729 unhedged (cost $53) | $97.62 | ✓0.0217, 0.01756 (-10%), 0.01092* (-44%) |
| ZEC | $142.29 | $142.67 | $808.63 ($850.15) | 0.07551 hedged 67%; 0.02806 unhedged (cost $23) | $37.56 | ✓773.10, 536.88 (-34%), 480.51 (-41%) |
| USELESS | $99.80 | $77.39 | $0.07313 ($0.09449) | 474.7 unhedged (cost $35) | $65.08 | ✓0.08348, 0.06273 (-14%), 0.04488* (-39%) |
| PUMP | $95.47 | $74.08 | $0.002178 ($0.00294) | 1.975e+04 hedged 67%; 6540 unhedged (cost $15) | $25.01 | ✓0.002613, 0.001883 (-14%), 0.001671 (-23%) |
| JUP | $96.12 | $79.11 | $0.1928 ($0.2437) | 229.3 hedged 67%; 77.53 unhedged (cost $15) | $25.01 | ✓0.2048, 0.1662 (-14%), 0.1371 (-29%) |
| STONK | $104.01 | $82.76 | $0.05051 ($0.06103) | 772.2 unhedged (cost $35) | $65.01 | ✓0.0534*, 0.04272* (-15%), 0.02899* (-43%) |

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

**$1,008.81** from $1,000 (paper, started 2026-12-01); the live SOL book is $394.62. Now: spot 34%, hedge 40%, lend 26%.
Rule: 100% staked SOL while SOL is above both its 50-day and 200-day averages; otherwise the live plan mix (longterm_allocator.py: beat the live rule in 32/54 start dates since 2018, median +4.6%).

| Day | Decision | Why | Fear/greed | Attention | News volume | News tone |
|---|---|---|---|---|---|---|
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

**$944.71** from $1,000 (-55.29, -13.14/day; target +$1/day, stretch +$50/day). Parked profit $16.38; idle cash $-0.00.

- Attention farm (every 5 min in the live trader): $698.74 from $694.19 (+4.55) in ZEC-USDC (-0.4%)
- Fee farm (hedged): $0.00 in nothing
- Zone trades: short SOL 65.208 -> 58.947 (stop 71.1606, target 49.854): broke support 69.088 (held a day ago); short JUP 0.18558 -> 0.19354 (stop 0.232152, target 0.16616): broke support 0.22539 (held a day ago); short ETH 1294.2 -> 1393.3 (stop 1582.8, target 1216.55): broke support 1536.7 (held a day ago)
- Lead story: 'jensen huang' (score 16) -> pool NVDA-USDC
- Trend / rotation positions: none; watching for rotation shorts: xyz:NVDA
- Closed zone trades: 11, won 3, total $-50.45

| Day | P&L | $1 met |
|---|---|---|
| 2026-12-02 | $-25.91 | no |
| 2026-12-03 | $-34.25 | no |
| 2026-12-04 | $+18.18 | yes |
| 2026-12-05 | $+0.27 | no |
| 2026-12-06 | $-15.59 | no |

## LONG-TERM: carry book ($1/day target without price risk: best hedged pool or lending, paper)

**$1,008.15** from $1,000 (+8.15 over 4.2 days, +1.94/day; target +$1.00/day, never down). Now: ZEC-USDC LP + hedge (fees $0.45, funding $+0.01, expected 322% APR).
Rule: hold the market-neutral pool (fees + funding - hedging loss) that pays most among legitimate-business pools with a perp hedge, else USDC lending; switch at +30 points APR (out of a held pool: repaid within 2 days and the same leader 2 hours running); safety exit at -0.5%.

| Day | P&L | Target met |
|---|---|---|
| 2026-12-02 | $+5.98 | yes |
| 2026-12-03 | $-1.43 | no |
| 2026-12-04 | $+17.53 | yes |
| 2026-12-05 | $-11.16 | no |
| 2026-12-06 | $-2.78 | no |

Best candidates now:

| Pool | Expected net APR | Fees | Funding | Hedging loss | TVL |
|---|---|---|---|---|---|
| ZEC-USDC | 227% | 249% | +5% | -25% | $336,776 |
| SOL-HYPE | 209% | 189% | +26% | -4% | $636,213 |
| HYPE-SOL | 202% | 183% | +26% | -4% | $1,548,743 |
| HYPE-USDC | 180% | 167% | +22% | -7% | $1,149,940 |
| SOL-USDC | 111% | 118% | +4% | -9% | $2,383,303 |

## LONG-TERM: carry experiments ($1,000 paper each: riskier ways to earn pool fees)

| Variant | Value | Per day | Days at +$1 | Holding |
|---|---|---|---|---|
| spread3 | $1,023.58 | +5.60 | 4/5 | ZEC-USDC, SOL-USDC, SOL-HYPE |
| fast_switch | $1,033.03 | +7.85 | 3/5 | ZEC-USDC |
| unhedged | $1,072.79 | +17.30 | 2/5 | ZEC-USDC (-1.8%, story 11.5/16.0, pool 4h/24h 0.54, SOL 4h/24h 0.35) |
| trend_lp | $1,013.15 | +3.12 | 3/5 | SOL-HYPE |
| unhedged_park | $1,072.79 | +17.30 | 2/5 | ZEC-USDC (-1.8%, story 11.5/16.0, pool 4h/24h 0.54, SOL 4h/24h 0.35) |

spread3: hedged, best 3 pools. fast_switch: hedged, switches at +15 pts, no safety exit. unhedged: top-fee business pool, price risk kept, -10% exit, takes profit at +3% once the story and trading fade (or locks it if half the gain is given back). trend_lp: unhedged, only pools whose fees are still rising. unhedged_park (owner 12-05): copy of unhedged from 12-05; when it is all cash, the cash follows the paper book with the most gain over 24h (one book a day), out to lending as soon as it gives back any gain (profit lock) or is down 1%.

## LONG-TERM: attention LP (pool fees on trending assets, paper)

Earn pool fees on an asset while attention and volume are high (paper, $1,000 per book). LP value = sqrt(price move) + real pool fees x our share; hedged = LP + short of the asset half on Hyperliquid (real funding). LP books exit to lending when pool fees fall below 3x the lending rate (back in above 5x); BRK.Bx is paired with SOL and has no perp to hedge with.

| Asset | Since | Price | LP | LP + hedge | Spot | Fees earned | Volume/TVL 24h |
|---|---|---|---|---|---|---|---|
| ANT | 12-01 20:00 | $111.97 -> $126.84 | $1,108.73 | $1,036.71 | $1,132.80 | $37.05 / $36.53 (funding $-0.32) | 0.6x |
| BRK.Bx | 12-02 01:00 | $570.37 -> $507.90 | $1,028.61 (out) | no perp | $890.47 | $80.26 / $0.00 (funding $+0.00) | 0.0x |
| ZEC | 12-02 01:00 | $810.04 -> $810.04 | $1,050.30 | $1,042.70 | $1,000.00 | $51.43 / $49.92 (funding $+0.58) | 6.7x |

## SHORT-TERM: runner book (paper): trending legit coins with organic buying; profits banked and fed to the long-term books

**$1,013.67** from $1,000: working $822.71, in positions $87.51, **banked in USDC $103.45**, fed into the long-term books so far $0.00, avg $+2.45/day.
Closed trades 18, won 7 (39%), total P&L $-5.94.
Rules: legit coins with organic buy/sell >= 1.15 in 1h and 6h (>= 1 in 24h), price rising this hour, not up >50% in 24h, on >= 2 trending/social/news sources. Exit: -20% stop; half at +25% (stop -> entry), rest at +50%; 72h max. Banked profit feeds the long-term books every 7 days. New buys only in a hot market: SOL $58.73 vs 20-day avg $70.15 (DOWN); memecoins trending in 48h: 1 (BOME). Now: 9 coins pass the legitimacy checks, 1 with consistent buy pressure.

| Holding | Type | Bought | $ | Why |
|---|---|---|---|---|
| paws | narrative | 12-05 18:00 | $25 | topic 'snow leopard paws at you' |
| BNB | narrative | 12-05 20:00 | $50 | topic 'binance' |

**Today's topics** (news, Telegram, Google Trends, CoinGecko, X via J7): mike waltz (entertainment news, google news, mastodon); openai (4chan /biz/, google news, google trends); jensen huang (entertainment news, gaming news, mastodon); nvidia (apewisdom, gaming news, google trends); marlyne barrett (entertainment news, google news, wikipedia); quantum (4chan /biz/, google news, hacker news); ucla (google news, google trends, x trends); nidal hasan (entertainment news, wikipedia, wikipedia spike); satoshi (4chan /biz/, polymarket, telegram); zcash (coingecko, news, telegram)

Coins themed on those topics: 317 found, 2 pass the organic / safety checks for new coins: ZEC ('zcash', 9997h old, 152789 holders, buy/sell 0.24); JUP ('jupiter incident 2011', 24996h old, 835524 holders, buy/sell 1.27) Narrative sleeve: up to 5 x $50, -25% stop, half at +25%, rest at +50%, 24h max.

| Top organic flow now | buy/sell 1h | 6h | 24h | attention |
|---|---|---|---|---|
| swarms | 2.55 | 2.32 | 10.54 | 0 |
| Fartcoin | 3.43 | 3.01 | 0.71 | 1 |
| SI | 0.62 | 5.05 | 2.00 | 0 |
| CLAUDIA | 1.03 | 1.17 | 0.96 | 2 |
| STONK | 1.02 | 1.08 | 0.96 | 0 |
| JUP | 1.26 | 0.77 | 0.68 | 0 |
| USELESS | 0.65 | 0.99 | 1.63 | 0 |
| ANSEM | 0.25 | 0.47 | 1.02 | 2 |

| Most attention now (any token) | score | news | Telegram | trending lists |
|---|---|---|---|---|
| None | 2 | 0 | 0 | geckoterminal 1h, geckoterminal 6h |
| CLAUDIA | 2 | 0 | 0 | geckoterminal 1h, geckoterminal 6h |
| ANSEM | 2 | 0 | 2 |  |
| None | 2 | 0 | 0 | geckoterminal 1h, geckoterminal 6h |
| None | 2 | 0 | 0 | geckoterminal 1h, geckoterminal 6h |
| None | 2 | 0 | 0 | geckoterminal 1h, geckoterminal 6h |
| None | 2 | 0 | 0 | geckoterminal 1h, geckoterminal 6h |
| None | 2 | 0 | 0 | geckoterminal 1h, geckoterminal 6h |

Backtest (runner_portfolio.py / runner_regime.py, 16 memecoins, 208 days, $1,000): 10 slots with the hot-market filter +$225 (+$1.08/day, 50 trades); without the filter -$3. Losing stretches happen (May-Aug 2026 lost money with every exit rule).

Last trades: MUTTS time limit $+9.15; Warren stop-loss $-12.97; ZEC time limit $-3.76; Huss stop-loss $-14.84; SWOLF second target $+32.29; SMOOVE stop-loss $-13.84

## SHORT-TERM: bad-news shorts (paper, measuring)

**$526.34** from $500 (paper, measuring). Rule: short $100 at 1x when a corroborated trend-finder topic turns negative and names an asset with a perp (crypto or tokenized stock); stop +8% stocks / +12% crypto, target -10%, 72h.
Closed 2, won 2, P&L $+21.62.

- open: xyz:ANT short since 12-04 20:00 on 'anthropic': -3.3%
- open: xyz:COIN short since 12-04 22:00 on 'coinbase': +4.7%
- open: BTC short since 12-04 23:00 on 'bitcoin': +3.2%
- BNB on 'binance': target -10%, $+11.27
- BNB on 'binance': target -10%, $+10.35

## SHORT-TERM: pump-short sleeve (paper): short meme perps after a pump starts to fade

**$493.08** from $500 (paper). Rule: after a +50% pump in 72h, short at 1x once it closes 15% below its top; stop +25%, target -50%, 7 days max (short_pumps.py: 99 trades, 68% won, +5.3%/trade, worst -29%).
Closed 0; banked $0.00.

| Short | Since | Entry | Now | P&L | Funding |
|---|---|---|---|---|---|
| STRK | 12-06 04:00 | 0.05579 | 0.05964 | -6.9% | $-0.02 |

## Trend finder: runner post-mortem (daily self-check of the sources)

    14 runners logged; matched a tracked topic: 2; picked by the scanner: 1; passed checks: 1
    sources that carried runner themes: telegram 2, 4chan /biz/ 1, polymarket 1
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

Fear & Greed **8** (Extreme Fear). BTC $43,095 vs 50-day avg $69,901 (below: downtrend). In extreme fear the hedge still worked historically (gap +8.8%/yr), but more coins had negative funding.

**Phase: 1 Bear + Fed hiking.** Long BTC -13%/yr, short BTC -14%/yr (violent rallies hurt both), single-venue hedge -2%, lending +4%. Use: stablecoin lending as the core, plus the cross-exchange gap hedge on 1 token at 3x or less. No directional bets.

2022 turning-point checklist (in 2022-23 these came in roughly this order before the recovery):

| Signal | 2022-23 | Now |
|---|---|---|
| Inflation peaks and starts falling | CPI peaked Jun 2022 (9.0%) | CPI 4.1%, +0.1 pts vs 6 months ago ❌ |
| Capitulation: extreme fear | F&G hit 6 (Jun 2022) | F&G 30-day avg 15 ❌ |
| Deep drawdown | BTC -73% from high at the Nov 2022 bottom | BTC -56% from 12-month high ❌ |
| BTC back above its 200-day average | Jan 13 2023 | $43,095 vs $70,897 ❌ |
| Fed stops hiking | Last hike Jul 2023 (6 months after the turn) | Fed 4.00%, +0.25 in 6 months ❌ |

One past cycle is a guide, not a forecast. The 2026 hikes are far smaller than 2022 (+0.25 vs +4.25 points).

## Bottom watch: 3-stage long-term buying plan

Data as of 2026-12-04. BTC $45,168, -64% from its all-time high. Backtest (2018, 2020, 2022): this plan paid 22-73% above the exact bottom and turned $1k into $4.5-4.9k two years after it.

| Stage (1/3 each) | Trigger | Now |
|---|---|---|
| 1 Capitulation | MVRV < 1 or funding < -5%/yr (funding fired 10 days before the 2022 bottom; MVRV 5 months early) | MVRV 0.87, funding +0.2%/yr ✅ |
| 2 Inflation clearly falling | CPI down >1 pt over 6 months (fired 1-65 days after each bottom) | CPI 3.7% ❌ |
| 3 Trend turns | BTC back above its 200-day average after 30+ days below | $45,168 vs $71,016 ❌ |

Other context: below the 200-week average ($68,441) ✅ - rare, but in 2022 it fired 5 months early.
Long-term buys only; this is a plan to test on paper, not a prediction.

## Support map

Recomputed daily (support_levels.py). Since 2023 support held clearly better than random levels for BTC and ZEC, a little for PYTH, and not for SOL, JUP or PUMP: treat these as buy zones, not floors.

| Coin | Price | Near (5-20%) | Mid (20-40%) | Deep (40-65%) |
|---|---|---|---|---|
| NEET | 0.01866 | 0.01549 (-17%) | 0.01306 (-30%)* | 0.008863 (-52%)* |
| ZEC | 820.55 | 658.77 (-20%) | 537.04 (-35%) | 480.59 (-41%) |
| USELESS | 0.07243 | 0.06273 (-13%) | 0.0507 (-30%)* | 0.03307 (-54%) |
| PUMP | 0.002133 | 0.001883 (-12%) | 0.001671 (-22%) | 0.001151 (-46%) |
| JUP | 0.1844 | 0.1662 (-10%) | 0.1371 (-26%) | 0.1089 (-41%) |
| STONK | 0.04558 | 0.03988 (-12%)* | 0.03191 (-30%)* | 0.02165 (-52%)* |

## Watchlist

Bear-market resilience (resilience_screen.py, daily): performance vs SOL, drop from the 12-month high, volatility, revenue.

| Token | Price | 180d vs SOL | 90d vs SOL | From 12m high | Revenue 30d | Perp | Score |
|---|---|---|---|---|---|---|---|
| RAY | 1.071 | +111% | +112% | -57% | $1.7M | yes | +5.5 |
| ZEC | 915.2 | +140% | +60% | -45% | - | yes | +5.1 |
| JUP | 0.1944 | +43% | +58% | -48% | $7.2M | yes | +4.1 |
| KMNO | 0.01911 | +45% | +37% | -62% | $0.6M | no | +2.2 |
| JitoSOL | 75.48 | +2% | +1% | -53% | $0.3M | no | +2.0 |
| PYTH | 0.03765 | +37% | +22% | -60% | - | yes | +1.6 |
| cbBTC | 4.55e+04 | -17% | +2% | -53% | - | yes | +1.6 |
| PUMP | 0.002207 | +67% | +3% | -66% | $26.3M | yes | +1.6 |
| MET | 0.1324 | +54% | +24% | -70% | $1.9M | yes | +1.2 |
| ORCA | 1.03 | +14% | +44% | -68% | $0.7M | no | +1.0 |
| SOL | 57.58 | +0% | +0% | -61% | - | yes | +1.0 |
| RENDER | 1.032 | -29% | +26% | -60% | - | yes | +0.8 |
| WIF | 0.1152 | -16% | -3% | -74% | - | yes | -0.9 |
| NEET | 0.01861 | -14% | +11% | -63% | - | no | -1.0 |
| PENGU | 0.003392 | -44% | -29% | -75% | - | yes | -2.2 |
| POPCAT | 0.02185 | -39% | -26% | -80% | - | yes | -2.4 |
| BONK | 0.001695 | -56% | -6% | -86% | - | yes | -2.7 |
| HNT | 0.1728 | -57% | -48% | -77% | - | yes | -3.1 |
| JTO | 0.1563 | -71% | -33% | -81% | $0.3M | yes | -3.3 |
| FARTCOIN | 0.05738 | -43% | -40% | -88% | - | yes | -3.8 |
| TRUMP | 0.69 | -52% | -48% | -88% | - | yes | -3.9 |

## Funding-gap hedge

Off (plan.json gap_hedge_capital = 0); the equity below is left over from before the 12-01 restart. Liquidations 0, margin moves 0, switches 0.

### Positions

| Token | Short on | Notional/leg | Opened |
|---|---|---|---|

### Right now: biggest Hyperliquid-vs-Gate gaps (annualized)

| Token | Gap | Lighter | Binance | Bybit | OI | 24h chg | CoinGecko trending | DexScreener boost |
|---|---|---|---|---|---|---|---|---|
| PONS | +97% | +11% | +11% | +11% | $3M | +6.4% | 12 | - |
| HYPE | +51% | +11% | +11% | -11% | $1117M | +0.5% | 6 | - |
| MNT | +49% | +11% | - | -78% | $1M | -7.1% | - | - |
| CC | +33% | -89% | +0% | -89% | $4M | +3.0% | - | - |
| OP | +28% | +11% | -7% | +5% | $1M | -4.0% | - | - |
| MEGA | +27% | +11% | +11% | +11% | $8M | +11.2% | - | - |
| GRAM | +26% | +11% | +7% | -29% | $7M | +5.8% | - | - |
| XPL | +25% | +11% | -9% | -113% | $10M | -16.6% | - | - |
