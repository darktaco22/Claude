# Paper plan tracker (no real money)

Updated 2026-12-05 00:00 UTC. Settings: plan.json.

## LONG-TERM: coin books

**Total $1,091.40** from $1,100 (7 coin books by weight), avg **$-2.75/day** over 3.1 days. Lending rate 3.76%. Reversal stages fired: 0/3.

| Coin | Value | vs bought at start | Price (start) | Holdings | Reserve | Ladder levels (filled ✓) |
|---|---|---|---|---|---|---|
| SOL | $395.44 | $311.09 | $57.01 ($73.30) | 2.798 hedged 100%; 0.2989 unhedged (cost $20) | $142.03 | ✓67.66, 50.00 (-12%), 40.00 (-30%), 25.85 (-55%) |
| NEET | $151.36 | $120.70 | $0.0185 ($0.02299) | 361.8 unhedged (cost $8) | $144.66 | ✓0.0217, 0.01756 (-5%), 0.01092* (-41%) |
| ZEC | $148.71 | $159.96 | $906.59 ($850.15) | 0.06738 hedged 100%; 0.009697 unhedged (cost $8) | $53.33 | ✓773.10, 536.88 (-41%), 480.51 (-47%) |
| USELESS | $100.28 | $72.09 | $0.06812 ($0.09449) | 56.44 unhedged (cost $5) | $96.43 | ✓0.08348, 0.06273 (-8%), 0.04488* (-34%) |
| PUMP | $97.17 | $74.08 | $0.002178 ($0.00294) | 1.773e+04 hedged 100%; 1886 unhedged (cost $5) | $35.51 | ✓0.002613, 0.001883 (-14%), 0.001671 (-23%) |
| JUP | $98.39 | $78.87 | $0.1922 ($0.2437) | 182.2 hedged 100%; 22.84 unhedged (cost $5) | $35.51 | ✓0.2048, 0.1662 (-14%), 0.1371 (-29%) |
| STONK | $100.06 | $69.03 | $0.04213 ($0.06103) | 88.52 unhedged (cost $5) | $96.33 | ✓0.0534*, 0.04272* (+1%), 0.02899* (-31%) |

'vs bought at start' = value if the whole $1,000 had bought the coin on day 1. * = no trading history at that level. Alts' level i also fires when SOL touches SOL's level i.

**Recent events:**

- 12-03 08:00 [plan] SOL: ladder buy $20 at $66.84 (its level $67.66).
- 12-03 08:00 [plan] USELESS: level 1 armed at $0.09731 (SOL at its level); buys when attention returns (volume >= 1.5x its 30-day median, price above its 7-day average, holders growing).
- 12-03 08:00 [plan] PUMP: ladder buy $5 at $0.002648 (SOL hit $67.66).
- 12-03 08:00 [plan] JUP: ladder buy $5 at $0.2187 (SOL hit $67.66).
- 12-03 08:00 [plan] STONK: level 1 armed at $0.05643 (SOL at its level); buys when attention returns (volume >= 1.5x its 30-day median, price above its 7-day average, holders growing).
- 12-03 08:00 [plan] STONK: ladder buy $5 at $0.05643 (SOL hit $67.66; attention back: volume 2.9x, holders +4.4% 24h).
- 12-03 13:00 [plan] USELESS: ladder buy $5 at $0.0885 (SOL hit $67.66; attention back: volume 1.7x, holders +0.2% 24h).
- 12-03 15:00 [plan] NEET: ladder buy $8 at $0.02071 (its level $0.0217; attention back: volume 1.6x, holders +0.1% 24h).
- 12-04 21:00 [plan] STONK: level 2 armed at $0.04099 (its level); buys when attention returns (volume >= 1.5x its 30-day median, price above its 7-day average, holders growing).
- 12-04 23:00 [plan] NEET: level 2 armed at $0.01665 (its level); buys when attention returns (volume >= 1.5x its 30-day median, price above its 7-day average, holders growing).

## LONG-TERM: SOL daily allocator (paper, next to the live SOL book)

**$1,000.49** from $1,000 (paper, started 2026-12-01); the live SOL book is $395.44. Now: hedge 60%, lend 40%.
Rule: 100% staked SOL while SOL is above both its 50-day and 200-day averages; otherwise the live plan mix (longterm_allocator.py: beat the live rule in 32/54 start dates since 2018, median +4.6%).

| Day | Decision | Why | Fear/greed | Attention | News volume | News tone |
|---|---|---|---|---|---|---|
| 2026-12-05 | no change | SOL $57.58 below its 50-day ($85.21), below its 200-day ($87.10): live plan mix (0/3 stages) | 9 | 0.8x | -x | - |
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

**$962.02** from $1,000 (-37.98, -12.84/day; target +$1/day, stretch +$50/day). Parked profit $8.59; idle cash $-0.00.

- Attention farm (every 5 min in the live trader): $700.73 from $694.19 (+6.54) in lending
- Fee farm (hedged): $0.00 in nothing
- Zone trades: short SOL 65.208 -> 56.585 (stop 71.1606, target 49.854): broke support 69.088 (held a day ago); short ETH 1390 -> 1407.9 (stop 1655.62, target 1306.6): broke support 1607.4 (held a day ago)
- Lead story: 'bitcoin' (score 17) -> perp BTC
- Trend / rotation positions: trend long xyz:NVDA 139.22 -> 134.03 (stop 132.259, target 155.926); watching for rotation shorts: xyz:NVDA
- Closed zone trades: 9, won 2, total $-51.05

| Day | P&L | $1 met |
|---|---|---|
| 2026-12-02 | $-25.91 | no |
| 2026-12-03 | $-34.25 | no |
| 2026-12-04 | $+18.18 | yes |

## LONG-TERM: carry book ($1/day target without price risk: best hedged pool or lending, paper)

**$1,022.08** from $1,000 (+22.08 over 3.0 days, +7.46/day; target +$1.00/day, never down). Now: ANT-USDC LP + hedge (fees $24.33, funding $-0.12, expected 494% APR).
Rule: hold the market-neutral pool (fees + funding - hedging loss) that pays most among legitimate-business pools with a perp hedge, else USDC lending; switch at +30 points APR; safety exit at -0.5%.

| Day | P&L | Target met |
|---|---|---|
| 2026-12-02 | $+5.98 | yes |
| 2026-12-03 | $-1.43 | no |
| 2026-12-04 | $+17.53 | yes |

Best candidates now:

| Pool | Expected net APR | Fees | Funding | Hedging loss | TVL |
|---|---|---|---|---|---|
| ANT-USDC | 1092% | 1104% | +3% | -13% | $310,882 |
| ZEC-USDC | 576% | 589% | +13% | -24% | $420,956 |
| cbBTC-USDC | 517% | 520% | +5% | -6% | $1,488,696 |
| SOL-HYPE | 375% | 372% | +8% | -4% | $529,993 |
| HYPE-USDC | 292% | 289% | +12% | -8% | $1,113,031 |

## LONG-TERM: carry experiments ($1,000 paper each: riskier ways to earn pool fees)

| Variant | Value | Per day | Days at +$1 | Holding |
|---|---|---|---|---|
| spread3 | $1,021.97 | +7.43 | 3/3 | ANT-USDC, cbBTC-USDC, ZEC-USDC |
| fast_switch | $1,034.62 | +11.70 | 2/3 | ANT-USDC |
| unhedged | $1,093.94 | +31.75 | 2/3 | lending |
| trend_lp | $996.34 | -1.24 | 2/3 | ANT-USDC (+5.1%, story 14.5/16.0, pool 4h/24h 0.57, SOL 4h/24h 1.56) |

spread3: hedged, best 3 pools. fast_switch: hedged, switches at +15 pts, no safety exit. unhedged: top-fee business pool, price risk kept, -10% exit, takes profit at +3% once the story and trading fade (or locks it if half the gain is given back). trend_lp: unhedged, only pools whose fees are still rising.

## LONG-TERM: attention LP (pool fees on trending assets, paper)

Earn pool fees on an asset while attention and volume are high (paper, $1,000 per book). LP value = sqrt(price move) + real pool fees x our share; hedged = LP + short of the asset half on Hyperliquid (real funding). LP books exit to lending when pool fees fall below 3x the lending rate (back in above 5x); BRK.Bx is paired with SOL and has no perp to hedge with.

| Asset | Since | Price | LP | LP + hedge | Spot | Fees earned | Volume/TVL 24h |
|---|---|---|---|---|---|---|---|
| ANT | 12-01 20:00 | $111.97 -> $124.95 | $1,092.55 | $1,033.80 | $1,115.97 | $34.60 / $34.23 (funding $-0.98) | 6.5x |
| BRK.Bx | 12-02 01:00 | $570.37 -> $503.18 | $1,028.49 (out) | no perp | $882.19 | $80.26 / $0.00 (funding $+0.00) | 0.6x |
| ZEC | 12-02 01:00 | $810.04 -> $904.13 | $1,085.54 | $1,019.38 | $1,116.16 | $28.48 / $27.48 (funding $+0.42) | 7.7x |

## SHORT-TERM: runner book (paper): trending legit coins with organic buying; profits banked and fed to the long-term books

**$994.42** from $1,000: working $880.15, in positions $50.21, **banked in USDC $64.07**, fed into the long-term books so far $0.00, avg $-1.29/day.
Closed trades 14, won 6 (43%), total P&L $-5.79.
Rules: legit coins with organic buy/sell >= 1.15 in 1h and 6h (>= 1 in 24h), price rising this hour, not up >50% in 24h, on >= 2 trending/social/news sources. Exit: -20% stop; half at +25% (stop -> entry), rest at +50%; 72h max. Banked profit feeds the long-term books every 7 days. New buys only in a hot market: SOL $57.58 vs 20-day avg $71.06 (DOWN); memecoins trending in 48h: 1 (ZEC). Now: 23 coins pass the legitimacy checks, 5 with consistent buy pressure.

| Holding | Type | Bought | $ | Why |
|---|---|---|---|---|
| ZEC | narrative | 12-04 07:00 | $50 | topic 'zcash' |

**Today's topics** (news, Telegram, Google Trends, CoinGecko, X via J7): satoshi (4chan /biz/, news, polymarket); bitcoin (apewisdom, coingecko, hacker news); nvidia (apewisdom, gaming news, google news); quantum (4chan /biz/, google trends, hacker news); coinbase (4chan /biz/, google trends, news); ripple (google trends, news, stocktwits); anthropic (4chan /biz/, gaming news, google trends); circle (news, polymarket, stocktwits); trump (4chan /biz/, google news, news); hyperliquid (coingecko, news, telegram)

Coins themed on those topics: 174 found, 1 pass the organic / safety checks for new coins: QI ('quantum', 22h old, 8748 holders, buy/sell 2.87) Narrative sleeve: up to 5 x $50, -25% stop, half at +25%, rest at +50%, 24h max.

| Top organic flow now | buy/sell 1h | 6h | 24h | attention |
|---|---|---|---|---|
| LST | 8.11 | 14.54 | 5.50 | 0 |
| POPCAT | 11.60 | 6.31 | 3.46 | 1 |
| MPLX | 3.21 | 3.09 | 1.89 | 0 |
| ANSEM | 3.36 | 2.40 | 1.29 | 3 |
| Bert | 3.67 | 1.37 | 1.04 | 0 |
| Fartcoin | 6.48 | 0.69 | 0.67 | 2 |
| neet | 3.36 | 0.94 | 1.03 | 1 |
| TROLL | 1.48 | 1.90 | 1.17 | 0 |

| Most attention now (any token) | score | news | Telegram | trending lists |
|---|---|---|---|---|
| ANSEM | 3 | 0 | 2 | geckoterminal 6h |
| None | 2 | 0 | 0 | geckoterminal 1h, geckoterminal 6h |
| STONK | 2 | 0 | 0 | geckoterminal 1h, geckoterminal 6h |
| Fartcoin | 2 | 0 | 1 | geckoterminal 1h |
| None | 2 | 0 | 0 | geckoterminal 1h, geckoterminal 6h |
| None | 2 | 0 | 0 | geckoterminal 6h |
| None | 1 | 0 | 0 | geckoterminal 6h |
| None | 1 | 0 | 0 |  |

Backtest (runner_portfolio.py / runner_regime.py, 16 memecoins, 208 days, $1,000): 10 slots with the hot-market filter +$225 (+$1.08/day, 50 trades); without the filter -$3. Losing stretches happen (May-Aug 2026 lost money with every exit rule).

Last trades: LINK time limit $-0.44; Warren stop-loss $-13.07; Huss stop at entry $+7.43; INFINITE stop at entry $+8.52; MUTTS time limit $+9.15; Warren stop-loss $-12.97

## SHORT-TERM: bad-news shorts (paper, measuring)

**$523.85** from $500 (paper, measuring). Rule: short $100 at 1x when a corroborated trend-finder topic turns negative and names an asset with a perp (crypto or tokenized stock); stop +8% stocks / +12% crypto, target -10%, 72h.
Closed 1, won 1, P&L $+11.27.

- open: xyz:ANT short since 12-04 20:00 on 'anthropic': -1.2%
- open: BNB short since 12-04 21:00 on 'binance': +9.8%
- open: xyz:COIN short since 12-04 22:00 on 'coinbase': +2.2%
- open: BTC short since 12-04 23:00 on 'bitcoin': +1.8%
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

Fear & Greed **9** (Extreme Fear). BTC $45,499 vs 50-day avg $70,671 (below: downtrend). In extreme fear the hedge still worked historically (gap +8.8%/yr), but more coins had negative funding.

**Phase: 1 Bear + Fed hiking.** Long BTC -13%/yr, short BTC -14%/yr (violent rallies hurt both), single-venue hedge -2%, lending +4%. Use: stablecoin lending as the core, plus the cross-exchange gap hedge on 1 token at 3x or less. No directional bets.

2022 turning-point checklist (in 2022-23 these came in roughly this order before the recovery):

| Signal | 2022-23 | Now |
|---|---|---|
| Inflation peaks and starts falling | CPI peaked Jun 2022 (9.0%) | CPI 4.1%, +0.1 pts vs 6 months ago ❌ |
| Capitulation: extreme fear | F&G hit 6 (Jun 2022) | F&G 30-day avg 16 ❌ |
| Deep drawdown | BTC -73% from high at the Nov 2022 bottom | BTC -54% from 12-month high ❌ |
| BTC back above its 200-day average | Jan 13 2023 | $45,499 vs $71,065 ❌ |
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
| STABLE | +259% | -387% | -177% | -384% | $1M | -10.4% | - | - |
| XMR | +155% | +58% | +78% | +39% | $33M | -21.3% | - | - |
| WLFI | +105% | +11% | -150% | -92% | $5M | -27.9% | 10 | - |
| ONDO | +91% | -48% | -43% | -40% | $7M | -15.4% | - | - |
| BERA | +58% | -38% | -37% | -12% | $1M | -19.6% | - | - |
| CRV | +45% | +11% | -10% | +7% | $4M | -20.5% | - | - |
| BONK | +42% | +11% | -83% | -33% | $2M | -17.3% | - | - |
| INJ | +38% | -75% | -38% | -20% | $2M | -19.0% | - | - |
