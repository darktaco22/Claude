# Paper plan tracker (no real money)

Updated 2026-12-04 21:00 UTC. Settings: plan.json.

## LONG-TERM: coin books

**Total $1,099.26** from $1,100 (7 coin books by weight), avg **$-0.25/day** over 3.0 days. Lending rate 3.76%. Reversal stages fired: 0/3.

| Coin | Value | vs bought at start | Price (start) | Holdings | Reserve | Ladder levels (filled ✓) |
|---|---|---|---|---|---|---|
| SOL | $399.61 | $334.57 | $61.31 ($73.30) | 2.455 hedged 100%; 0.2989 unhedged (cost $20) | $141.58 | ✓67.66, 50.00 (-18%), 40.00 (-35%), 25.85 (-58%) |
| NEET | $151.05 | $123.58 | $0.01894 ($0.02299) | 361.8 unhedged (cost $8) | $144.20 | ✓0.0217, 0.01756 (-7%), 0.01092* (-42%) |
| ZEC | $150.35 | $170.90 | $968.60 ($850.15) | 0.06738 hedged 100%; 0.009697 unhedged (cost $8) | $53.16 | ✓773.10, 536.88 (-45%), 480.51 (-50%) |
| USELESS | $100.40 | $80.20 | $0.07578 ($0.09449) | 56.44 unhedged (cost $5) | $96.12 | ✓0.08348, 0.06273 (-17%), 0.04488* (-41%) |
| PUMP | $99.00 | $82.65 | $0.00243 ($0.00294) | 1.507e+04 hedged 100%; 1886 unhedged (cost $5) | $35.39 | ✓0.002613, 0.001883 (-23%), 0.001671 (-31%) |
| JUP | $99.19 | $88.76 | $0.2163 ($0.2437) | 182.2 hedged 100%; 22.84 unhedged (cost $5) | $35.39 | ✓0.2048, 0.1662 (-23%), 0.1371 (-37%) |
| STONK | $99.65 | $67.16 | $0.04099 ($0.06103) | 88.52 unhedged (cost $5) | $96.02 | ✓0.0534*, 0.04272* (+4%), 0.02899* (-29%) |

'vs bought at start' = value if the whole $1,000 had bought the coin on day 1. * = no trading history at that level. Alts' level i also fires when SOL touches SOL's level i.

**Recent events:**

- 12-03 00:00 [plan] NEET: level 1 armed at $0.02161 (its level); buys when attention returns (volume >= 1.5x its 30-day median, price above its 7-day average, holders growing).
- 12-03 08:00 [plan] SOL: ladder buy $20 at $66.84 (its level $67.66).
- 12-03 08:00 [plan] USELESS: level 1 armed at $0.09731 (SOL at its level); buys when attention returns (volume >= 1.5x its 30-day median, price above its 7-day average, holders growing).
- 12-03 08:00 [plan] PUMP: ladder buy $5 at $0.002648 (SOL hit $67.66).
- 12-03 08:00 [plan] JUP: ladder buy $5 at $0.2187 (SOL hit $67.66).
- 12-03 08:00 [plan] STONK: level 1 armed at $0.05643 (SOL at its level); buys when attention returns (volume >= 1.5x its 30-day median, price above its 7-day average, holders growing).
- 12-03 08:00 [plan] STONK: ladder buy $5 at $0.05643 (SOL hit $67.66; attention back: volume 2.9x, holders +4.4% 24h).
- 12-03 13:00 [plan] USELESS: ladder buy $5 at $0.0885 (SOL hit $67.66; attention back: volume 1.7x, holders +0.2% 24h).
- 12-03 15:00 [plan] NEET: ladder buy $8 at $0.02071 (its level $0.0217; attention back: volume 1.6x, holders +0.1% 24h).
- 12-04 21:00 [plan] STONK: level 2 armed at $0.04099 (its level); buys when attention returns (volume >= 1.5x its 30-day median, price above its 7-day average, holders growing).

## LONG-TERM: SOL daily allocator (paper, next to the live SOL book)

**$1,000.53** from $1,000 (paper, started 2026-12-01); the live SOL book is $399.61. Now: hedge 60%, lend 40%.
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

**$966.08** from $1,000 (-33.92, -11.97/day; target +$1/day, stretch +$50/day). Parked profit $8.59; idle cash $0.00.

- Attention farm (every 5 min in the live trader): $700.73 from $694.19 (+6.54) in lending
- Fee farm (hedged): $0.00 in nothing
- Zone trades: short SOL 65.208 -> 61.4698 (stop 71.1606, target 49.854): broke support 69.088 (held a day ago); long ETH 1565.1 -> 1509.7 (stop 1490.6, target 1762.4): 1.8% above support 1536.7, last hour green; target 1762.4
- Lead story: 'nvidia' (score 16) -> pool NVDA-USDC
- Trend / rotation positions: trend long xyz:NVDA 139.22 -> 138.16 (stop 132.259, target 155.926); watching for rotation shorts: xyz:NVDA
- Closed zone trades: 8, won 2, total $-32.42

| Day | P&L | $1 met |
|---|---|---|
| 2026-12-02 | $-25.91 | no |
| 2026-12-03 | $-34.25 | no |
| 2026-12-04 | $+22.25 | yes |

## LONG-TERM: carry book ($1/day target without price risk: best hedged pool or lending, paper)

**$1,017.74** from $1,000 (+17.74 over 2.8 days, +6.26/day; target +$1.00/day, never down). Now: ANT-USDC LP + hedge (fees $19.98, funding $-0.11, expected 494% APR).
Rule: hold the market-neutral pool (fees + funding - hedging loss) that pays most among legitimate-business pools with a perp hedge, else USDC lending; switch at +30 points APR; safety exit at -0.5%.

| Day | P&L | Target met |
|---|---|---|
| 2026-12-02 | $+5.98 | yes |
| 2026-12-03 | $-1.43 | no |
| 2026-12-04 | $+13.19 | yes |

Best candidates now:

| Pool | Expected net APR | Fees | Funding | Hedging loss | TVL |
|---|---|---|---|---|---|
| ANT-USDC | 1474% | 1506% | -17% | -13% | $400,942 |
| ANT-USDC | 376% | 408% | -17% | -13% | $457,191 |
| cbBTC-USDC | 295% | 296% | +5% | -5% | $1,262,070 |
| ZEC-USDC | 286% | 307% | +5% | -25% | $387,567 |
| SOL-HYPE | 215% | 209% | +11% | -3% | $643,649 |

## LONG-TERM: carry experiments ($1,000 paper each: riskier ways to earn pool fees)

| Variant | Value | Per day | Days at +$1 | Holding |
|---|---|---|---|---|
| spread3 | $1,022.25 | +7.85 | 3/3 | ANT-USDC, cbBTC-USDC, ANT-USDC |
| fast_switch | $1,033.75 | +11.91 | 2/3 | ANT-USDC |
| unhedged | $1,093.92 | +33.15 | 2/3 | lending |
| trend_lp | $994.94 | -1.79 | 1/3 | ANT-USDC (+4.9%, story 15.0/16.0, pool 4h/24h 1.23, SOL 4h/24h 0.91) |

spread3: hedged, best 3 pools. fast_switch: hedged, switches at +15 pts, no safety exit. unhedged: top-fee business pool, price risk kept, -10% exit, takes profit at +3% once the story and trading fade (or locks it if half the gain is given back). trend_lp: unhedged, only pools whose fees are still rising.

## LONG-TERM: attention LP (pool fees on trending assets, paper)

Earn pool fees on an asset while attention and volume are high (paper, $1,000 per book). LP value = sqrt(price move) + real pool fees x our share; hedged = LP + short of the asset half on Hyperliquid (real funding). LP books exit to lending when pool fees fall below 3x the lending rate (back in above 5x); BRK.Bx is paired with SOL and has no perp to hedge with.

| Asset | Since | Price | LP | LP + hedge | Spot | Fees earned | Volume/TVL 24h |
|---|---|---|---|---|---|---|---|
| ANT | 12-01 20:00 | $111.97 -> $124.95 | $1,090.98 | $1,032.33 | $1,115.97 | $33.04 / $32.75 (funding $-0.97) | 6.4x |
| BRK.Bx | 12-02 01:00 | $570.37 -> $556.70 | $1,028.47 (out) | no perp | $976.03 | $80.26 / $0.00 (funding $+0.00) | 0.8x |
| ZEC | 12-02 01:00 | $810.04 -> $963.82 | $1,116.29 | $1,016.09 | $1,189.85 | $24.09 / $23.41 (funding $+0.39) | 4.5x |

## SHORT-TERM: runner book (paper): trending legit coins with organic buying; profits banked and fed to the long-term books

**$997.17** from $1,000: working $880.15, in positions $52.96, **banked in USDC $64.07**, fed into the long-term books so far $0.00, avg $-0.67/day.
Closed trades 14, won 6 (43%), total P&L $-5.79.
Rules: legit coins with organic buy/sell >= 1.15 in 1h and 6h (>= 1 in 24h), price rising this hour, not up >50% in 24h, on >= 2 trending/social/news sources. Exit: -20% stop; half at +25% (stop -> entry), rest at +50%; 72h max. Banked profit feeds the long-term books every 7 days. New buys only in a hot market: SOL $62.29 vs 20-day avg $71.12 (DOWN); memecoins trending in 48h: 1 (ZEC). Now: 19 coins pass the legitimacy checks, 2 with consistent buy pressure.

| Holding | Type | Bought | $ | Why |
|---|---|---|---|---|
| ZEC | narrative | 12-04 07:00 | $50 | topic 'zcash' |

**Today's topics** (news, Telegram, Google Trends, CoinGecko, X via J7): satoshi (4chan /biz/, news, polymarket); nvidia (4chan /biz/, apewisdom, gaming news); jensen huang (bluesky, gaming news, google news); quantum (4chan /biz/, news, telegram); openai (gaming news, google trends, news); elon (4chan /biz/, google trends, news); anthropic (4chan /biz/, gaming news, news); security (gaming news, google trends, hacker news); circle (news, polymarket, stocktwits); trump (4chan /biz/, google news, news)

Coins themed on those topics: 382 found, 2 pass the organic / safety checks for new coins: Poop ('nvidia', 22h old, 424 holders, buy/sell 0.92); QI ('quantum', 19h old, 6869 holders, buy/sell 1.00) Narrative sleeve: up to 5 x $50, -25% stop, half at +25%, rest at +50%, 24h max.

| Top organic flow now | buy/sell 1h | 6h | 24h | attention |
|---|---|---|---|---|
| PUMPCADE | 4.42 | 3.81 | 2.18 | 0 |
| ANSEM | 6.54 | 1.59 | 1.18 | 4 |
| TROLL | 2.58 | 2.04 | 0.82 | 0 |
| neet | 3.44 | 0.64 | 0.64 | 0 |
| MET | 1.52 | 2.70 | 0.52 | 0 |
| USELESS | 2.52 | 0.45 | 1.25 | 0 |
| STONK | 1.51 | 1.17 | 0.90 | 2 |
| SI | 2.04 | 0.49 | 0.83 | 2 |

| Most attention now (any token) | score | news | Telegram | trending lists |
|---|---|---|---|---|
| ANSEM | 4 | 0 | 2 | geckoterminal 1h, geckoterminal 6h |
| None | 2 | 0 | 0 | geckoterminal 1h, geckoterminal 6h |
| None | 2 | 0 | 0 | geckoterminal 1h, geckoterminal 6h |
| None | 2 | 0 | 0 | geckoterminal 1h, geckoterminal 6h |
| None | 2 | 0 | 0 | geckoterminal 1h, geckoterminal 6h |
| None | 2 | 0 | 0 | geckoterminal 1h, geckoterminal 6h |
| STONK | 2 | 0 | 0 | geckoterminal 1h, geckoterminal 6h |
| None | 2 | 0 | 0 | geckoterminal 1h, geckoterminal 6h |

Backtest (runner_portfolio.py / runner_regime.py, 16 memecoins, 208 days, $1,000): 10 slots with the hot-market filter +$225 (+$1.08/day, 50 trades); without the filter -$3. Losing stretches happen (May-Aug 2026 lost money with every exit rule).

Last trades: LINK time limit $-0.44; Warren stop-loss $-13.07; Huss stop at entry $+7.43; INFINITE stop at entry $+8.52; MUTTS time limit $+9.15; Warren stop-loss $-12.97

## SHORT-TERM: bad-news shorts (paper, measuring)

**$510.22** from $500 (paper, measuring). Rule: short $100 at 1x when a corroborated trend-finder topic turns negative and names an asset with a perp (crypto or tokenized stock); stop +8% stocks / +12% crypto, target -10%, 72h.
Closed 1, won 1, P&L $+11.27.

- open: xyz:ANT short since 12-04 20:00 on 'anthropic': -1.0%
- open: BNB short since 12-04 21:00 on 'binance': +0.0%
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
| SOL | 61.30 | 53.64 (-12%)* | 42.91 (-30%)* | 22.28 (-64%) |
| NEET | 0.019 | 0.01549 (-18%) | 0.0133 (-30%)* | 0.009025 (-52%)* |
| ZEC | 962.51 | 772.40 (-20%) | 589.78 (-39%) | 480.56 (-50%) |
| USELESS | 0.07561 | 0.06273 (-17%) | 0.05293 (-30%)* | 0.03307 (-56%) |
| PUMP | 0.002432 | 0.002216 (-9%) | 0.001671 (-31%) | 0.00136 (-44%) |
| JUP | 0.2161 | 0.2048 (-5%) | 0.1662 (-23%) | 0.1089 (-50%) |
| STONK | 0.04142 | 0.03624 (-12%)* | 0.02899 (-30%)* | 0.01967 (-52%)* |

## Watchlist

Bear-market resilience (resilience_screen.py, daily): performance vs SOL, drop from the 12-month high, volatility, revenue.

| Token | Price | 180d vs SOL | 90d vs SOL | From 12m high | Revenue 30d | Perp | Score |
|---|---|---|---|---|---|---|---|
| RAY | 1.307 | +112% | +136% | -47% | $1.7M | yes | +6.2 |
| JUP | 0.2372 | +41% | +62% | -37% | $6.9M | yes | +4.4 |
| ZEC | 944.1 | +136% | +37% | -43% | - | yes | +4.0 |
| JitoSOL | 90.37 | +3% | +1% | -43% | $0.3M | no | +2.1 |
| PYTH | 0.04627 | +34% | +26% | -50% | - | yes | +1.8 |
| KMNO | 0.02191 | +37% | +30% | -56% | $0.5M | no | +1.5 |
| cbBTC | 5.285e+04 | -22% | -2% | -45% | - | yes | +1.4 |
| MET | 0.1613 | +49% | +29% | -64% | $1.9M | yes | +1.3 |
| PUMP | 0.002597 | +65% | -9% | -60% | $26.8M | yes | +1.2 |
| SOL | 68.77 | +0% | +0% | -53% | - | yes | +1.1 |
| RENDER | 1.236 | -30% | +28% | -52% | - | yes | +0.9 |
| ORCA | 1.215 | +8% | +43% | -62% | $0.7M | no | +0.9 |
| WIF | 0.1351 | -20% | -2% | -69% | - | yes | -1.0 |
| NEET | 0.02047 | -27% | +9% | -59% | - | no | -1.5 |
| POPCAT | 0.02797 | -35% | -20% | -75% | - | yes | -2.0 |
| PENGU | 0.004073 | -41% | -27% | -69% | - | yes | -2.1 |
| JTO | 0.2116 | -62% | -22% | -74% | $0.3M | yes | -2.6 |
| BONK | 0.002054 | -56% | -5% | -83% | - | yes | -2.7 |
| FARTCOIN | 0.08117 | -31% | -27% | -83% | - | yes | -2.9 |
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
| CRV | +64% | +11% | -20% | -7% | $4M | -10.2% | - | - |
| WIF | +32% | +11% | +8% | +11% | $2M | -0.7% | - | - |
| TRX | +32% | -4% | -24% | -34% | $9M | -4.1% | - | - |
| INJ | +27% | +11% | -7% | +8% | $3M | -7.5% | - | - |
| ZEC | +25% | +11% | +1% | +2% | $354M | +3.8% | 5 | - |
| ARB | +25% | +11% | +6% | +11% | $8M | -1.2% | - | - |
| WLFI | +25% | -126% | -156% | -108% | $6M | -19.1% | 6 | - |
| ASTER | +19% | +5% | +10% | +11% | $9M | -2.6% | - | - |
