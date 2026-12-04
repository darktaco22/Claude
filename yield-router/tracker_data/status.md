# Paper plan tracker (no real money)

Updated 2026-12-04 12:00 UTC. Settings: plan.json.

## LONG-TERM: coin books

**Total $1,094.29** from $1,100 (7 coin books by weight), avg **$-2.17/day** over 2.6 days. Lending rate 3.80%. Reversal stages fired: 0/3.

| Coin | Value | vs bought at start | Price (start) | Holdings | Reserve | Ladder levels (filled ✓) |
|---|---|---|---|---|---|---|
| SOL | $399.20 | $362.89 | $66.50 ($73.30) | 2.455 hedged 100%; 0.2989 unhedged (cost $20) | $139.64 | ✓67.66, 50.00 (-25%), 40.00 (-40%), 25.85 (-61%) |
| NEET | $149.40 | $129.45 | $0.01984 ($0.02299) | 361.8 unhedged (cost $8) | $142.22 | ✓0.0217, 0.01756 (-11%), 0.01092* (-45%) |
| ZEC | $149.15 | $162.45 | $920.69 ($850.15) | 0.06738 hedged 100%; 0.009697 unhedged (cost $8) | $52.43 | ✓773.10, 536.88 (-42%), 480.51 (-48%) |
| USELESS | $99.33 | $84.86 | $0.08018 ($0.09449) | 56.44 unhedged (cost $5) | $94.81 | ✓0.08348, 0.06273 (-22%), 0.04488* (-44%) |
| PUMP | $98.78 | $87.55 | $0.002574 ($0.00294) | 1.507e+04 hedged 100%; 1886 unhedged (cost $5) | $34.91 | ✓0.002613, 0.001883 (-27%), 0.001671 (-35%) |
| JUP | $98.96 | $93.27 | $0.2273 ($0.2437) | 182.2 hedged 100%; 22.84 unhedged (cost $5) | $34.91 | ✓0.2048, 0.1662 (-27%), 0.1371 (-40%) |
| STONK | $99.47 | $88.24 | $0.05385 ($0.06103) | 88.52 unhedged (cost $5) | $94.70 | ✓0.0534*, 0.04272* (-21%), 0.02899* (-46%) |

'vs bought at start' = value if the whole $1,000 had bought the coin on day 1. * = no trading history at that level. Alts' level i also fires when SOL touches SOL's level i.

**Recent events:**

- 12-02 23:00 [plan] ZEC: ladder buy $8 at $772.67 (its level $773.10).
- 12-03 00:00 [plan] NEET: level 1 armed at $0.02161 (its level); buys when attention returns (volume >= 1.5x its 30-day median, price above its 7-day average, holders growing).
- 12-03 08:00 [plan] SOL: ladder buy $20 at $66.84 (its level $67.66).
- 12-03 08:00 [plan] USELESS: level 1 armed at $0.09731 (SOL at its level); buys when attention returns (volume >= 1.5x its 30-day median, price above its 7-day average, holders growing).
- 12-03 08:00 [plan] PUMP: ladder buy $5 at $0.002648 (SOL hit $67.66).
- 12-03 08:00 [plan] JUP: ladder buy $5 at $0.2187 (SOL hit $67.66).
- 12-03 08:00 [plan] STONK: level 1 armed at $0.05643 (SOL at its level); buys when attention returns (volume >= 1.5x its 30-day median, price above its 7-day average, holders growing).
- 12-03 08:00 [plan] STONK: ladder buy $5 at $0.05643 (SOL hit $67.66; attention back: volume 2.9x, holders +4.4% 24h).
- 12-03 13:00 [plan] USELESS: ladder buy $5 at $0.0885 (SOL hit $67.66; attention back: volume 1.7x, holders +0.2% 24h).
- 12-03 15:00 [plan] NEET: ladder buy $8 at $0.02071 (its level $0.0217; attention back: volume 1.6x, holders +0.1% 24h).

## LONG-TERM: SOL daily allocator (paper, next to the live SOL book)

**$1,000.44** from $1,000 (paper, started 2026-12-01); the live SOL book is $399.20. Now: hedge 60%, lend 40%.
Rule: 100% staked SOL while SOL is above both its 50-day and 200-day averages; otherwise the live plan mix (longterm_allocator.py: beat the live rule in 32/54 start dates since 2018, median +4.6%).

| Day | Decision | Why | Fear/greed | Attention | News volume | News tone |
|---|---|---|---|---|---|---|
| 2026-12-04 | no change | SOL $68.77 below its 50-day ($86.17), below its 200-day ($87.24): live plan mix (0/3 stages) | 6 | 0.8x | 0.59x | - |
| 2026-12-03 | no change | SOL $70.50 below its 50-day ($86.88), below its 200-day ($87.32): live plan mix (0/3 stages) | 13 | 0.82x | -x | - |
| 2026-12-02 | no change | SOL $72.45 below its 50-day ($87.60), below its 200-day ($87.40): live plan mix (0/3 stages) | 12 | 0.88x | -x | - |
| 2026-12-01 | opened | SOL $72.54 below its 50-day ($88.27), below its 200-day ($87.48): live plan mix (0/3 stages) | 12 | 0.9x | 0.18x | -0.19 |

Attention and news volume are vs their past-year median (1.0x = normal). Tone: last 7 days minus the 90-day norm.

## LONG-TERM: narrative coins to watch (like NEET)

Coins like NEET: 9+ months old, 2+ comebacks of +100% off a 30-day low, real volume on 80%+ of days, holding up vs SOL (180 days no worse than -25%). Bought only when SOL/BTC or the coin reaches a support level AND attention returns. Checked 0 candidates on 2026-12-04.

| Coin | Age | Market cap | Holders (30d) | Comebacks | vs SOL 90d / 180d / since launch | Worst drop vs SOL's (180d) | Attention now |
|---|---|---|---|---|---|---|---|

## LONG-TERM: operator (farms fees where the attention is, trades support/resistance zones, lends only parked profit; paper)

**$954.38** from $1,000 (-45.62, -18.56/day; target +$1/day, stretch +$50/day). Parked profit $0.00; idle cash $-0.00.

- Attention farm (every 5 min in the live trader): $701.77 from $694.19 (+7.58) in lending
- Fee farm (hedged): $0.00 in nothing
- Zone trades: short SOL 65.208 -> 66.519 (stop 71.1606, target 49.854): broke support 69.088 (held a day ago); short BTC 52423 -> 51330 (stop 58974.7, target 49277.6): broke support 57257 (held a day ago); long ETH 1565.1 -> 1572.4 (stop 1490.6, target 1762.4): 1.8% above support 1536.7, last hour green; target 1762.4
- Lead story: 'jensen huang' (score 18) -> pool NVDA-USDC
- Trend / rotation positions: none; watching for rotation shorts: xyz:NVDA
- Closed zone trades: 7, won 1, total $-41.01

| Day | P&L | $1 met |
|---|---|---|
| 2026-12-02 | $-25.91 | no |
| 2026-12-03 | $-34.25 | no |
| 2026-12-04 | $+9.51 | yes |

## LONG-TERM: carry book ($1/day target without price risk: best hedged pool or lending, paper)

**$1,002.60** from $1,000 (+2.60 over 2.5 days, +1.06/day; target +$1.00/day, never down). Now: ANT-USDC LP + hedge (fees $4.86, funding $-0.03, expected 494% APR).
Rule: hold the market-neutral pool (fees + funding - hedging loss) that pays most among legitimate-business pools with a perp hedge, else USDC lending; switch at +30 points APR; safety exit at -0.5%.

| Day | P&L | Target met |
|---|---|---|
| 2026-12-02 | $+5.98 | yes |
| 2026-12-03 | $-1.43 | no |
| 2026-12-04 | $-1.95 | no |

Best candidates now:

| Pool | Expected net APR | Fees | Funding | Hedging loss | TVL |
|---|---|---|---|---|---|
| ANT-USDC | 575% | 588% | +3% | -13% | $578,548 |
| SOL-HYPE | 489% | 482% | +11% | -3% | $610,768 |
| cbBTC-USDC | 315% | 320% | +1% | -4% | $1,071,780 |
| ZEC-USDC | 310% | 331% | +5% | -25% | $393,067 |
| HYPE-SOL | 227% | 220% | +11% | -3% | $1,672,890 |

## LONG-TERM: carry experiments ($1,000 paper each: riskier ways to earn pool fees)

| Variant | Value | Per day | Days at +$1 | Holding |
|---|---|---|---|---|
| spread3 | $1,016.46 | +6.70 | 3/3 | SOL-HYPE, ANT-USDC, cbBTC-USDC |
| fast_switch | $1,016.94 | +6.89 | 2/3 | ANT-USDC |
| unhedged | $1,093.88 | +38.19 | 2/3 | lending |
| trend_lp | $970.57 | -11.97 | 1/3 | SOL-HYPE (+0.4%, story 0/0, pool 4h/24h 0.99, SOL 4h/24h 0.69) |

spread3: hedged, best 3 pools. fast_switch: hedged, switches at +15 pts, no safety exit. unhedged: top-fee business pool, price risk kept, -10% exit, takes profit at +3% once the story and trading fade (or locks it if half the gain is given back). trend_lp: unhedged, only pools whose fees are still rising.

## LONG-TERM: attention LP (pool fees on trending assets, paper)

Earn pool fees on an asset while attention and volume are high (paper, $1,000 per book). LP value = sqrt(price move) + real pool fees x our share; hedged = LP + short of the asset half on Hyperliquid (real funding). LP books exit to lending when pool fees fall below 3x the lending rate (back in above 5x); BRK.Bx is paired with SOL and has no perp to hedge with.

| Asset | Since | Price | LP | LP + hedge | Spot | Fees earned | Volume/TVL 24h |
|---|---|---|---|---|---|---|---|
| ANT | 12-01 20:00 | $111.97 -> $117.69 | $1,051.31 | $1,024.61 | $1,051.14 | $25.45 / $25.40 (funding $-0.87) | 7.9x |
| BRK.Bx | 12-02 01:00 | $570.37 -> $579.29 | $1,028.43 (out) | no perp | $1,015.64 | $80.26 / $0.00 (funding $+0.00) | 5.5x |
| ZEC | 12-02 01:00 | $810.04 -> $926.07 | $1,090.73 | $1,011.87 | $1,143.24 | $20.61 / $20.17 (funding $+0.34) | 6.8x |

## SHORT-TERM: runner book (paper): trending legit coins with organic buying; profits banked and fed to the long-term books

**$1,008.27** from $1,000: working $818.12, in positions $127.26, **banked in USDC $62.89**, fed into the long-term books so far $0.00, avg $+2.16/day.
Closed trades 12, won 5 (42%), total P&L $-1.97.
Rules: legit coins with organic buy/sell >= 1.15 in 1h and 6h (>= 1 in 24h), price rising this hour, not up >50% in 24h, on >= 2 trending/social/news sources. Exit: -20% stop; half at +25% (stop -> entry), rest at +50%; 72h max. Banked profit feeds the long-term books every 7 days. New buys only in a hot market: SOL $66.63 vs 20-day avg $71.30 (DOWN); memecoins trending in 48h: 1 (ZEC). Now: 12 coins pass the legitimacy checks, 2 with consistent buy pressure.

| Holding | Type | Bought | $ | Why |
|---|---|---|---|---|
| MUTTS | narrative | 12-03 13:00 | $25 | topic 'o algo keys' |
| ZEC | narrative | 12-04 07:00 | $50 | topic 'zcash' |
| Warren | narrative | 12-04 11:00 | $50 | topic 'warren buffett' |

**Today's topics** (news, Telegram, Google Trends, CoinGecko, X via J7): jensen huang (gaming news, hacker news, news); quantum (4chan /biz/, google news, hacker news); openai (gaming news, google news, google trends); satoshi (4chan /biz/, news, polymarket); anthropic (4chan /biz/, gaming news, news); trump (4chan /biz/, google news, news); resistant (4chan /biz/, news, telegram); zcash (coingecko, news, telegram); elon (google trends, news, telegram); musk (google trends, news, telegram)

Coins themed on those topics: 276 found, 2 pass the organic / safety checks for new coins: ZEC ('zcash', 9955h old, 150682 holders, buy/sell 4.79); Warren ('warren buffett', 61h old, 6271 holders, buy/sell 0.79) Narrative sleeve: up to 5 x $50, -25% stop, half at +25%, rest at +50%, 24h max.

| Top organic flow now | buy/sell 1h | 6h | 24h | attention |
|---|---|---|---|---|
| KLED | 6.30 | 8.34 | 7.46 | 0 |
| PUMP | 10.74 | 2.78 | 1.45 | 1 |
| MET | 2.55 | 0.12 | 0.85 | 0 |
| CLAUDIA | 1.08 | 0.75 | 0.92 | 1 |
| STONK | 1.13 | 0.33 | 1.05 | 1 |
| CATE | 0.50 | 1.33 | 0.70 | 1 |
| PENGU | 0.48 | 0.69 | 1.09 | 1 |
| KMNO | 0.62 | 0.64 | 0.54 | 1 |

| Most attention now (any token) | score | news | Telegram | trending lists |
|---|---|---|---|---|
| None | 2 | 0 | 0 | geckoterminal 1h, geckoterminal 6h |
| None | 2 | 0 | 0 | geckoterminal 1h, geckoterminal 6h |
| None | 2 | 0 | 0 | geckoterminal 1h, geckoterminal 6h |
| None | 2 | 0 | 0 | geckoterminal 1h, geckoterminal 6h |
| None | 2 | 0 | 0 | geckoterminal 1h, geckoterminal 6h |
| None | 2 | 0 | 0 | geckoterminal 1h, geckoterminal 6h |
| None | 1 | 0 | 0 | geckoterminal 1h |
| None | 1 | 0 | 0 | geckoterminal 1h |

Backtest (runner_portfolio.py / runner_regime.py, 16 memecoins, 208 days, $1,000): 10 slots with the hot-market filter +$225 (+$1.08/day, 50 trades); without the filter -$3. Losing stretches happen (May-Aug 2026 lost money with every exit rule).

Last trades: paws time limit $+9.89; WLFI time limit $-4.99; LINK time limit $-0.44; Warren stop-loss $-13.07; Huss stop at entry $+7.43; INFINITE stop at entry $+8.52

## SHORT-TERM: bad-news shorts (paper, measuring)

**$511.27** from $500 (paper, measuring). Rule: short $100 at 1x when a corroborated trend-finder topic turns negative and names an asset with a perp (crypto or tokenized stock); stop +8% stocks / +12% crypto, target -10%, 72h.
Closed 1, won 1, P&L $+11.27.

- BNB on 'binance': target -10%, $+11.27

## SHORT-TERM: pump-short sleeve (paper): short meme perps after a pump starts to fade

**$500.00** from $500 (paper). Rule: after a +50% pump in 72h, short at 1x once it closes 15% below its top; stop +25%, target -50%, 7 days max (short_pumps.py: 99 trades, 68% won, +5.3%/trade, worst -29%).
Closed 0; banked $0.00.


## Trend finder: runner post-mortem (daily self-check of the sources)

    13 runners logged; matched a tracked topic: 1; picked by the scanner: 1; passed checks: 1
    sources that carried runner themes: 4chan /biz/ 1, telegram 1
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

Fear & Greed **6** (Extreme Fear). BTC $52,850 vs 50-day avg $71,405 (below: downtrend). In extreme fear the hedge still worked historically (gap +8.8%/yr), but more coins had negative funding.

**Phase: 1 Bear + Fed hiking.** Long BTC -13%/yr, short BTC -14%/yr (violent rallies hurt both), single-venue hedge -2%, lending +4%. Use: stablecoin lending as the core, plus the cross-exchange gap hedge on 1 token at 3x or less. No directional bets.

2022 turning-point checklist (in 2022-23 these came in roughly this order before the recovery):

| Signal | 2022-23 | Now |
|---|---|---|
| Inflation peaks and starts falling | CPI peaked Jun 2022 (9.0%) | CPI 4.1%, +0.1 pts vs 6 months ago ❌ |
| Capitulation: extreme fear | F&G hit 6 (Jun 2022) | F&G 30-day avg 17 ❌ |
| Deep drawdown | BTC -73% from high at the Nov 2022 bottom | BTC -46% from 12-month high ❌ |
| BTC back above its 200-day average | Jan 13 2023 | $52,850 vs $71,223 ❌ |
| Fed stops hiking | Last hike Jul 2023 (6 months after the turn) | Fed 4.00%, +0.25 in 6 months ❌ |

One past cycle is a guide, not a forecast. The 2026 hikes are far smaller than 2022 (+0.25 vs +4.25 points).

## Bottom watch: 3-stage long-term buying plan

Data as of 2026-12-03. BTC $52,985, -58% from its all-time high. Backtest (2018, 2020, 2022): this plan paid 22-73% above the exact bottom and turned $1k into $4.5-4.9k two years after it.

| Stage (1/3 each) | Trigger | Now |
|---|---|---|
| 1 Capitulation | MVRV < 1 or funding < -5%/yr (funding fired 10 days before the 2022 bottom; MVRV 5 months early) | MVRV 1.01, funding +1.3%/yr ❌ |
| 2 Inflation clearly falling | CPI down >1 pt over 6 months (fired 1-65 days after each bottom) | CPI 3.7% ❌ |
| 3 Trend turns | BTC back above its 200-day average after 30+ days below | $52,985 vs $71,175 ❌ |

Other context: below the 200-week average ($68,426) ✅ - rare, but in 2022 it fired 5 months early.
Long-term buys only; this is a plan to test on paper, not a prediction.

## Support map

Recomputed daily (support_levels.py). Since 2023 support held clearly better than random levels for BTC and ZEC, a little for PYTH, and not for SOL, JUP or PUMP: treat these as buy zones, not floors.

| Coin | Price | Near (5-20%) | Mid (20-40%) | Deep (40-65%) |
|---|---|---|---|---|
| SOL | 69.16 | 64.42 (-7%) | 48.41 (-30%)* | 25.84 (-63%) |
| NEET | 0.02045 | 0.01875 (-8%) | 0.01549 (-24%) | 0.009714 (-52%)* |
| ZEC | 953.69 | 772.40 (-19%) | 589.78 (-38%) | 480.56 (-50%) |
| USELESS | 0.08313 | 0.07274 (-12%)* | 0.06273 (-25%) | 0.03307 (-60%) |
| PUMP | 0.002627 | 0.002407 (-8%) | 0.001671 (-36%) | 0.00136 (-48%) |
| JUP | 0.2384 | 0.2048 (-14%) | 0.1662 (-30%) | 0.1371 (-43%) |
| STONK | 0.05566 | 0.0487 (-12%)* | 0.03896 (-30%)* | 0.02644 (-52%)* |

## Watchlist

Bear-market resilience (resilience_screen.py, daily): performance vs SOL, drop from the 12-month high, volatility, revenue.

| Token | Price | 180d vs SOL | 90d vs SOL | From 12m high | Revenue 30d | Perp | Score |
|---|---|---|---|---|---|---|---|
| RAY | 1.307 | +112% | +136% | -47% | $1.7M | yes | +6.3 |
| JUP | 0.2372 | +41% | +62% | -37% | $6.9M | yes | +4.3 |
| ZEC | 944.1 | +136% | +37% | -43% | - | yes | +4.0 |
| JitoSOL | 90.37 | +3% | +1% | -43% | $0.3M | no | +2.1 |
| PYTH | 0.04627 | +34% | +26% | -50% | - | yes | +1.8 |
| KMNO | 0.02191 | +37% | +30% | -56% | $0.5M | no | +1.5 |
| cbBTC | 5.285e+04 | -22% | -2% | -45% | - | yes | +1.4 |
| MET | 0.1613 | +49% | +29% | -64% | $1.9M | yes | +1.3 |
| PUMP | 0.002597 | +65% | -9% | -60% | $27.1M | yes | +1.2 |
| SOL | 68.77 | +0% | +0% | -53% | - | yes | +1.1 |
| RENDER | 1.236 | -30% | +28% | -52% | - | yes | +0.9 |
| ORCA | 1.215 | +8% | +43% | -62% | $0.7M | no | +0.9 |
| WIF | 0.1351 | -20% | -2% | -69% | - | yes | -1.0 |
| NEET | 0.02047 | -27% | +9% | -59% | - | no | -1.5 |
| POPCAT | 0.02797 | -35% | -20% | -75% | - | yes | -2.1 |
| PENGU | 0.004073 | -41% | -27% | -69% | - | yes | -2.1 |
| JTO | 0.2116 | -62% | -22% | -74% | $0.3M | yes | -2.6 |
| BONK | 0.002054 | -56% | -5% | -83% | - | yes | -2.7 |
| FARTCOIN | 0.08117 | -31% | -27% | -83% | - | yes | -3.0 |
| HNT | 0.1933 | -64% | -50% | -75% | - | yes | -3.5 |
| TRUMP | 0.8175 | -53% | -47% | -86% | - | yes | -4.0 |

## Funding-gap hedge

Off (plan.json gap_hedge_capital = 0); the equity below is left over from before the 12-01 restart. Liquidations 0, margin moves 0, switches 0.

### Positions

| Token | Short on | Notional/leg | Opened |
|---|---|---|---|

### Right now: biggest Hyperliquid-vs-Gate gaps (annualized)

| Token | Gap | Lighter | Binance | Bybit | OI | 24h chg | CoinGecko trending | DexScreener boost |
|---|---|---|---|---|---|---|---|---|
| STABLE | +60% | -484% | -456% | -896% | $1M | +12.7% | - | - |
| GRAM | +46% | -11% | -29% | -66% | $8M | -1.6% | - | - |
| WIF | +40% | +11% | +11% | +11% | $2M | +8.1% | - | - |
| TRX | +25% | +1% | -12% | -4% | $10M | -0.3% | - | - |
| TRUMP | +23% | -9% | -12% | +11% | $11M | +8.5% | - | - |
| FARTCOIN | +22% | +11% | +11% | +11% | $10M | +1.7% | - | - |
| ENA | +21% | +11% | +6% | -14% | $23M | +3.9% | - | - |
| ONDO | +20% | +5% | -0% | -24% | $8M | +2.3% | - | - |
