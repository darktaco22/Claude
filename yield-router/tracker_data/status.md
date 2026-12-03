# Paper plan tracker (no real money)

Updated 2026-12-03 08:00 UTC. Settings: plan.json.

## LONG-TERM: coin books

**Total $1,090.19** from $1,100 (7 coin books by weight), avg **$-6.73/day** over 1.5 days. Lending rate 3.90%. Reversal stages fired: 0/3.

| Coin | Value | vs bought at start | Price (start) | Holdings | Reserve | Ladder levels (filled ✓) |
|---|---|---|---|---|---|---|
| SOL | $398.27 | $364.75 | $66.84 ($73.30) | 2.18 hedged 100%; 0.2989 unhedged (cost $20) | $138.72 | ✓67.66, 50.00 (-25%), 40.00 (-40%), 25.85 (-61%) |
| NEET | $148.83 | $118.23 | $0.01812 ($0.02299) | none yet | $148.83 | 0.0217 (+20%), 0.01756 (-3%), 0.01092* (-40%) |
| ZEC | $147.88 | $127.19 | $720.85 ($850.15) | 0.07877 hedged 100%; 0.009697 unhedged (cost $8) | $52.09 | ✓773.10, 536.88 (-26%), 480.51 (-33%) |
| USELESS | $99.22 | $102.98 | $0.09731 ($0.09449) | none yet | $99.22 | 0.08348 (-14%), 0.06273 (-36%), 0.04488* (-54%) |
| PUMP | $98.52 | $90.07 | $0.002648 ($0.00294) | 1.507e+04 hedged 100%; 1886 unhedged (cost $5) | $34.68 | ✓0.002613, 0.001883 (-29%), 0.001671 (-37%) |
| JUP | $98.39 | $89.74 | $0.2187 ($0.2437) | 182.2 hedged 100%; 22.84 unhedged (cost $5) | $34.68 | ✓0.2048, 0.1662 (-24%), 0.1371 (-37%) |
| STONK | $99.07 | $92.46 | $0.05643 ($0.06103) | 88.52 unhedged (cost $5) | $94.08 | ✓0.0534*, 0.04272* (-24%), 0.02899* (-49%) |

'vs bought at start' = value if the whole $1,000 had bought the coin on day 1. * = no trading history at that level. Alts' level i also fires when SOL touches SOL's level i.

**Recent events:**

- 12-01 21:00 opened JUP book: $100, levels 0.2048, 0.1662, 0.1371
- 12-02 21:00 opened STONK book: $100, levels 0.0534, 0.04272, 0.02899
- 12-02 23:00 [plan] ZEC: ladder buy $8 at $772.67 (its level $773.10).
- 12-03 00:00 [plan] NEET: level 1 armed at $0.02161 (its level); buys when attention returns (volume >= 1.5x its 30-day median, price above its 7-day average, holders growing).
- 12-03 08:00 [plan] SOL: ladder buy $20 at $66.84 (its level $67.66).
- 12-03 08:00 [plan] USELESS: level 1 armed at $0.09731 (SOL at its level); buys when attention returns (volume >= 1.5x its 30-day median, price above its 7-day average, holders growing).
- 12-03 08:00 [plan] PUMP: ladder buy $5 at $0.002648 (SOL hit $67.66).
- 12-03 08:00 [plan] JUP: ladder buy $5 at $0.2187 (SOL hit $67.66).
- 12-03 08:00 [plan] STONK: level 1 armed at $0.05643 (SOL at its level); buys when attention returns (volume >= 1.5x its 30-day median, price above its 7-day average, holders growing).
- 12-03 08:00 [plan] STONK: ladder buy $5 at $0.05643 (SOL hit $67.66; attention back: volume 2.9x, holders +4.4% 24h).

## LONG-TERM: SOL daily allocator (paper, next to the live SOL book)

**$1,000.21** from $1,000 (paper, started 2026-12-01); the live SOL book is $398.27. Now: hedge 60%, lend 40%.
Rule: 100% staked SOL while SOL is above both its 50-day and 200-day averages; otherwise the live plan mix (longterm_allocator.py: beat the live rule in 32/54 start dates since 2018, median +4.6%).

| Day | Decision | Why | Fear/greed | Attention | News volume | News tone |
|---|---|---|---|---|---|---|
| 2026-12-03 | no change | SOL $70.50 below its 50-day ($86.88), below its 200-day ($87.32): live plan mix (0/3 stages) | 13 | 0.82x | -x | - |
| 2026-12-02 | no change | SOL $72.45 below its 50-day ($87.60), below its 200-day ($87.40): live plan mix (0/3 stages) | 12 | 0.88x | -x | - |
| 2026-12-01 | opened | SOL $72.54 below its 50-day ($88.27), below its 200-day ($87.48): live plan mix (0/3 stages) | 12 | 0.9x | 0.18x | -0.19 |

Attention and news volume are vs their past-year median (1.0x = normal). Tone: last 7 days minus the 90-day norm.

## LONG-TERM: narrative coins to watch (like NEET)

Coins like NEET: 9+ months old, 2+ comebacks of +100% off a 30-day low, real volume on 80%+ of days, holding up vs SOL (180 days no worse than -25%). Bought only when SOL/BTC or the coin reaches a support level AND attention returns. Checked 1 candidates on 2026-12-02.

| Coin | Age | Market cap | Holders (30d) | Comebacks | vs SOL 90d / 180d / since launch | Worst drop vs SOL's (180d) | Attention now |
|---|---|---|---|---|---|---|---|
| neet | 585d | $22,532,540 | 35,774 (-) | 2 | +3% / -12% / -1% | 1.45x | 0.8x volume, below 7d avg, holders +0.3% |

## LONG-TERM: operator (farms fees where the attention is, trades support/resistance zones, lends only parked profit; paper)

**$992.95** from $1,000 (-7.05, -5.46/day; target +$1/day, stretch +$50/day). Parked profit $0.00; idle cash $35.44.

- Attention farm (every 5 min in the live trader): $701.72 from $694.19 (+7.53) in lending
- Fee farm (hedged): $0.00 in nothing
- Zone trades: short ZEC 769.53 -> 725.92 (stop 825.679, target 680): broke support 801.63 (held a day ago)
- Lead story: 'jensen' (score 20) -> pool NVDA-USDC
- Trend / rotation positions: trend long xyz:NVDA 153.57 -> 151.36 (stop 145.891, target 171.998)
- Closed zone trades: 5, won 1, total $-10.22

| Day | P&L | $1 met |
|---|---|---|
| 2026-12-02 | $-25.91 | no |
| 2026-12-03 | $+13.88 | yes |

## LONG-TERM: carry book ($1/day target without price risk: best hedged pool or lending, paper)

**$995.96** from $1,000 (-4.04 over 1.3 days, -3.13/day; target +$1.00/day, never down). Now: ANT-USDC LP + hedge (fees $0.50, funding $+0.00, expected 236% APR).
Rule: hold the market-neutral pool (fees + funding - hedging loss) that pays most among legitimate-business pools with a perp hedge, else USDC lending; switch at +30 points APR; safety exit at -0.5%.

| Day | P&L | Target met |
|---|---|---|
| 2026-12-02 | $+5.98 | yes |
| 2026-12-03 | $-10.02 | no |

Best candidates now:

| Pool | Expected net APR | Fees | Funding | Hedging loss | TVL |
|---|---|---|---|---|---|
| ANT-USDC | 266% | 277% | +3% | -12% | $557,134 |
| SOL-HYPE | 207% | 210% | +1% | -2% | $652,133 |
| ZEC-USDC | 116% | 131% | +5% | -19% | $316,614 |
| HYPE-SOL | 94% | 96% | +1% | -2% | $1,802,676 |
| HYPE-USDC | 89% | 92% | +5% | -8% | $1,111,986 |

## LONG-TERM: carry experiments ($1,000 paper each: riskier ways to earn pool fees)

| Variant | Value | Per day | Days at +$1 | Holding |
|---|---|---|---|---|
| spread3 | $1,004.21 | +3.26 | 2/2 | ANT-USDC, SOL-HYPE, ANT-USDC |
| fast_switch | $992.32 | -5.94 | 0/2 | ANT-USDC |
| unhedged | $1,064.09 | +49.62 | 2/2 | ANT-USDC (+1.7%, story 17.0/17.0, pool 4h/24h 0.76, SOL 4h/24h 2.18) |
| trend_lp | $994.60 | -4.18 | 1/2 | lending |

spread3: hedged, best 3 pools. fast_switch: hedged, switches at +15 pts, no safety exit. unhedged: top-fee business pool, price risk kept, -10% exit, takes profit at +3% once the story and trading fade (or locks it if half the gain is given back). trend_lp: unhedged, only pools whose fees are still rising.

## LONG-TERM: attention LP (pool fees on trending assets, paper)

Earn pool fees on an asset while attention and volume are high (paper, $1,000 per book). LP value = sqrt(price move) + real pool fees x our share; hedged = LP + short of the asset half on Hyperliquid (real funding). LP books exit to lending when pool fees fall below 3x the lending rate (back in above 5x); BRK.Bx is paired with SOL and has no perp to hedge with.

| Asset | Since | Price | LP | LP + hedge | Spot | Fees earned | Volume/TVL 24h |
|---|---|---|---|---|---|---|---|
| ANT | 12-01 20:00 | $111.97 -> $117.11 | $1,041.59 | $1,018.14 | $1,045.91 | $18.33 / $18.47 (funding $-0.65) | 6.2x |
| BRK.Bx | 12-02 01:00 | $570.37 -> $576.09 | $1,042.99 | no perp | $1,010.02 | $79.67 / $0.00 (funding $+0.00) | 36.9x |
| ZEC | 12-02 01:00 | $810.04 -> $721.40 | $947.88 | $1,003.34 | $890.58 | $4.33 / $4.41 (funding $+0.18) | 2.0x |

## SHORT-TERM: runner book (paper): trending legit coins with organic buying; profits banked and fed to the long-term books

**$982.08** from $1,000: working $946.11, in positions $0.00, **banked in USDC $35.96**, fed into the long-term books so far $0.00, avg $-6.72/day.
Closed trades 10, won 3 (30%), total P&L $-17.92.
Rules: legit coins with organic buy/sell >= 1.15 in 1h and 6h (>= 1 in 24h), price rising this hour, not up >50% in 24h, on >= 2 trending/social/news sources. Exit: -20% stop; half at +25% (stop -> entry), rest at +50%; 72h max. Banked profit feeds the long-term books every 7 days. New buys only in a hot market: SOL $67.04 vs 20-day avg $71.95 (DOWN); memecoins trending in 48h: 2 (BOME, kBONK). Now: 16 coins pass the legitimacy checks, 1 with consistent buy pressure.

**Today's topics** (news, Telegram, Google Trends, CoinGecko, X via J7): warren buffett (4chan /biz/, entertainment news, google news); michael caine (entertainment news, google news, mastodon); jensen (gaming news, google trends, news); jensen huang (bluesky, entertainment news, gaming news); anthropic (4chan /biz/, hacker news, news); quantum (4chan /biz/, gaming news, google news); nvidia (apewisdom, gaming news, google news); nasdaq (4chan /biz/, google trends, news); apple (apewisdom, gaming news, google news); chi mcbride (entertainment news, google news, wikipedia)

Coins themed on those topics: 239 found, 2 pass the organic / safety checks for new coins: QI ('quantum', 1324h old, 7970 holders, buy/sell 1.06); Huss ('huss', 400h old, 3685 holders, buy/sell 0.93) Narrative sleeve: up to 5 x $50, -25% stop, half at +25%, rest at +50%, 24h max.

| Top organic flow now | buy/sell 1h | 6h | 24h | attention |
|---|---|---|---|---|
| neet | 3.60 | 2.80 | 1.70 | 0 |
| SI | 2.40 | 1.07 | 1.27 | 3 |
| MET | 2.20 | 0.72 | 1.09 | 0 |
| ANSEM | 1.40 | 1.26 | 1.07 | 2 |
| JUP | 2.39 | 0.60 | 0.79 | 0 |
| TROLL | 0.96 | 1.43 | 1.30 | 0 |
| STONK | 1.49 | 0.71 | 0.96 | 2 |
| ANTFUN | 1.02 | 0.63 | 1.04 | 0 |

| Most attention now (any token) | score | news | Telegram | trending lists |
|---|---|---|---|---|
| 2026 | 12 | 2 | 9 | pump.fun live |
| 2027 | 6 | 2 | 2 | geckoterminal 1h, jupiter 24h |
| SI | 3 | 0 | 0 | geckoterminal 1h, geckoterminal 6h, jupiter 24h |
| QTC | 3 | 0 | 0 | geckoterminal 1h, jupiter 24h |
| PQB | 3 | 1 | 0 | jupiter 24h |
| USELESS | 3 | 0 | 0 | geckoterminal 1h, geckoterminal 6h, jupiter 24h |
| SPCX | 3 | 0 | 2 | jupiter 24h |
| None | 3 | 0 | 0 | geckoterminal 1h, geckoterminal 6h |

Backtest (runner_portfolio.py / runner_regime.py, 16 memecoins, 208 days, $1,000): 10 slots with the hot-market filter +$225 (+$1.08/day, 50 trades); without the filter -$3. Losing stretches happen (May-Aug 2026 lost money with every exit rule).

Last trades: Huss stop-loss $-16.21; ZEC time limit $-4.05; paws time limit $+9.89; WLFI time limit $-4.99; LINK time limit $-0.44; Warren stop-loss $-13.07

## SHORT-TERM: bad-news shorts (paper, measuring)

**$505.88** from $500 (paper, measuring). Rule: short $100 at 1x when a corroborated trend-finder topic turns negative and names an asset with a perp (crypto or tokenized stock); stop +8% stocks / +12% crypto, target -10%, 72h.
Closed 0.

- open: BNB short since 12-01 21:00 on 'binance': +5.9%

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

Fear & Greed **13** (Extreme Fear). BTC $58,903 vs 50-day avg $71,981 (below: downtrend). In extreme fear the hedge still worked historically (gap +8.8%/yr), but more coins had negative funding.

**Phase: 1 Bear + Fed hiking.** Long BTC -13%/yr, short BTC -14%/yr (violent rallies hurt both), single-venue hedge -2%, lending +4%. Use: stablecoin lending as the core, plus the cross-exchange gap hedge on 1 token at 3x or less. No directional bets.

2022 turning-point checklist (in 2022-23 these came in roughly this order before the recovery):

| Signal | 2022-23 | Now |
|---|---|---|
| Inflation peaks and starts falling | CPI peaked Jun 2022 (9.0%) | CPI 4.1%, +0.1 pts vs 6 months ago ❌ |
| Capitulation: extreme fear | F&G hit 6 (Jun 2022) | F&G 30-day avg 18 ❌ |
| Deep drawdown | BTC -73% from high at the Nov 2022 bottom | BTC -40% from 12-month high ❌ |
| BTC back above its 200-day average | Jan 13 2023 | $58,903 vs $71,345 ❌ |
| Fed stops hiking | Last hike Jul 2023 (6 months after the turn) | Fed 4.00%, +0.25 in 6 months ❌ |

One past cycle is a guide, not a forecast. The 2026 hikes are far smaller than 2022 (+0.25 vs +4.25 points).

## Bottom watch: 3-stage long-term buying plan

Data as of 2026-12-02. BTC $58,913, -53% from its all-time high. Backtest (2018, 2020, 2022): this plan paid 22-73% above the exact bottom and turned $1k into $4.5-4.9k two years after it.

| Stage (1/3 each) | Trigger | Now |
|---|---|---|
| 1 Capitulation | MVRV < 1 or funding < -5%/yr (funding fired 10 days before the 2022 bottom; MVRV 5 months early) | MVRV 1.12, funding +1.4%/yr ❌ |
| 2 Inflation clearly falling | CPI down >1 pt over 6 months (fired 1-65 days after each bottom) | CPI 3.7% ❌ |
| 3 Trend turns | BTC back above its 200-day average after 30+ days below | $58,913 vs $71,297 ❌ |

Other context: below the 200-week average ($68,405) ✅ - rare, but in 2022 it fired 5 months early.
Long-term buys only; this is a plan to test on paper, not a prediction.

## Support map

Recomputed daily (support_levels.py). Since 2023 support held clearly better than random levels for BTC and ZEC, a little for PYTH, and not for SOL, JUP or PUMP: treat these as buy zones, not floors.

| Coin | Price | Near (5-20%) | Mid (20-40%) | Deep (40-65%) |
|---|---|---|---|---|
| SOL | 71.22 | 64.65 (-9%) | 49.85 (-30%)* | 25.84 (-64%) |
| NEET | 0.0209 | 0.01875 (-10%) | 0.01549 (-26%) | 0.009928 (-52%)* |
| ZEC | 781.45 | 658.72 (-16%) | 480.53 (-39%) | 392.55 (-50%) |
| USELESS | 0.1035 | 0.08348 (-19%) | 0.06273 (-39%) | 0.04916 (-52%)* |
| PUMP | 0.002867 | 0.002613 (-9%) | 0.001883 (-34%) | 0.001671 (-42%) |
| JUP | 0.2318 | 0.2048 (-12%) | 0.1662 (-28%) | 0.1371 (-41%) |
| STONK | 0.07388 | 0.06464 (-13%)* | 0.05172 (-30%)* | 0.03509 (-52%)* |

## Watchlist

Bear-market resilience (resilience_screen.py, daily): performance vs SOL, drop from the 12-month high, volatility, revenue.

| Token | Price | 180d vs SOL | 90d vs SOL | From 12m high | Revenue 30d | Perp | Score |
|---|---|---|---|---|---|---|---|
| RAY | 1.312 | +109% | +132% | -47% | $1.7M | yes | +6.4 |
| JUP | 0.2281 | +31% | +47% | -39% | $6.4M | yes | +3.7 |
| cbBTC | 5.89e+04 | -13% | +7% | -39% | - | yes | +2.3 |
| JitoSOL | 92.58 | +3% | +1% | -42% | $0.3M | no | +2.2 |
| PYTH | 0.04812 | +37% | +27% | -48% | - | yes | +2.2 |
| PUMP | 0.002826 | +80% | -4% | -57% | $27.1M | yes | +2.1 |
| ZEC | 770.3 | +79% | +19% | -53% | - | yes | +2.0 |
| MET | 0.1741 | +51% | +29% | -61% | $1.8M | yes | +1.7 |
| KMNO | 0.02215 | +39% | +31% | -56% | $0.5M | no | +1.7 |
| ORCA | 1.26 | +11% | +47% | -61% | $0.6M | no | +1.2 |
| SOL | 70.5 | +0% | +0% | -52% | - | yes | +1.1 |
| RENDER | 1.264 | -32% | +26% | -51% | - | yes | +0.8 |
| WIF | 0.1369 | -19% | -6% | -69% | - | yes | -1.2 |
| NEET | 0.02164 | -13% | +1% | -57% | - | no | -1.4 |
| PENGU | 0.004389 | -37% | -26% | -67% | - | yes | -1.9 |
| POPCAT | 0.02769 | -41% | -24% | -75% | - | yes | -2.4 |
| JTO | 0.2273 | -60% | -25% | -72% | $0.3M | yes | -2.7 |
| BONK | 0.002092 | -56% | -1% | -83% | - | yes | -2.7 |
| FARTCOIN | 0.08289 | -30% | -28% | -82% | - | yes | -3.0 |
| HNT | 0.2047 | -64% | -56% | -73% | - | yes | -3.8 |
| TRUMP | 0.7749 | -56% | -52% | -87% | - | yes | -4.4 |

## Funding-gap hedge

Off (plan.json gap_hedge_capital = 0); the equity below is left over from before the 12-01 restart. Liquidations 0, margin moves 0, switches 0.

### Positions

| Token | Short on | Notional/leg | Opened |
|---|---|---|---|

### Right now: biggest Hyperliquid-vs-Gate gaps (annualized)

| Token | Gap | Lighter | Binance | Bybit | OI | 24h chg | CoinGecko trending | DexScreener boost |
|---|---|---|---|---|---|---|---|---|
| XMR | +108% | +154% | +75% | +132% | $41M | -7.4% | - | - |
| MON | +42% | +11% | -59% | -31% | $22M | -7.3% | - | - |
| SKY | +29% | +5% | +10% | +1% | $4M | -4.4% | - | - |
| GRAM | +26% | +11% | +4% | -50% | $9M | -6.9% | - | - |
| TRUMP | +25% | -92% | -90% | -63% | $13M | -3.9% | - | - |
| WLD | +23% | -25% | -44% | -27% | $18M | -4.7% | - | - |
| HYPE | +17% | +11% | -1% | +11% | $1154M | -8.2% | 13 | - |
| BERA | +14% | -80% | -93% | -147% | $2M | -6.4% | - | - |
