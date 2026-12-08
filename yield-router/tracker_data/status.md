# Paper plan tracker (no real money)

Updated 2026-12-08 07:00 UTC. Settings: plan.json.

## LONG-TERM: coin books

**Total $1,210.45** from $1,220 (7 coin books by weight), avg **$-1.51/day** over 6.4 days. Lending rate 3.51%. Reversal stages fired: 1/3 (cap 2026-12-04).

| Coin | Value | vs bought at start | Price (start) | Holdings | Reserve | Ladder levels (filled ✓) |
|---|---|---|---|---|---|---|
| SOL | $412.00 | $337.54 | $59.31 ($73.30) | 2.843 hedged 67%; 1.016 unhedged (cost $61) | $118.62 | ✓67.66, 50.00 (-16%), 40.00 (-33%), 25.85 (-56%) |
| NEET | $168.97 | $140.62 | $0.01934 ($0.02299) | 2729 unhedged (cost $53) | $116.19 | ✓0.0217, 0.01756 (-9%), 0.01092* (-44%) |
| ZEC | $157.01 | $149.34 | $759.51 ($850.15) | 0.07551 hedged 67%; 0.02806 unhedged (cost $23) | $55.36 | ✓773.10, 536.88 (-29%), 480.51 (-37%) |
| USELESS | $121.79 | $100.72 | $0.08123 ($0.09449) | 474.7 unhedged (cost $35) | $83.23 | ✓0.08348, 0.06273 (-23%), 0.04488* (-45%) |
| PUMP | $114.13 | $92.77 | $0.002328 ($0.00294) | 1.808e+04 hedged 67%; 6540 unhedged (cost $15) | $42.66 | ✓0.002613, 0.001883 (-19%), 0.001671 (-28%) |
| JUP | $113.26 | $96.06 | $0.1998 ($0.2437) | 209.7 hedged 67%; 77.53 unhedged (cost $15) | $42.66 | ✓0.2048, 0.1662 (-17%), 0.1371 (-31%) |
| STONK | $123.28 | $99.75 | $0.05196 ($0.06103) | 772.2 unhedged (cost $35) | $83.16 | ✓0.0534*, 0.04272* (-18%), 0.02899* (-44%) |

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

**$1,015.15** from $1,000 (paper, started 2026-12-01); the live SOL book is $412.00. Now: spot 34%, hedge 39%, lend 26%.
Rule: 100% staked SOL while SOL is above both its 50-day and 200-day averages; otherwise the live plan mix (longterm_allocator.py: beat the live rule in 32/54 start dates since 2018, median +4.6%).

| Day | Decision | Why | Fear/greed | Attention | News volume | News tone |
|---|---|---|---|---|---|---|
| 2026-12-08 | no change | SOL $59.11 below its 50-day ($82.51), below its 200-day ($86.70): live plan mix (1/3 stages) | 7 | 0.91x | -x | +0.31 |
| 2026-12-07 | no change | SOL $61.18 below its 50-day ($83.41), below its 200-day ($86.84): live plan mix (1/3 stages) | 6 | 0.87x | 0.49x | - |
| 2026-12-06 | moved $334 | SOL $56.61 below its 50-day ($84.26), below its 200-day ($86.96): live plan mix (1/3 stages) | 8 | 0.82x | -x | - |
| 2026-12-05 | no change | SOL $57.58 below its 50-day ($85.21), below its 200-day ($87.10): live plan mix (0/3 stages) | 9 | 0.8x | -x | - |
| 2026-12-04 | no change | SOL $68.77 below its 50-day ($86.17), below its 200-day ($87.24): live plan mix (0/3 stages) | 6 | 0.8x | 0.59x | - |
| 2026-12-03 | no change | SOL $70.50 below its 50-day ($86.88), below its 200-day ($87.32): live plan mix (0/3 stages) | 13 | 0.82x | -x | - |
| 2026-12-02 | no change | SOL $72.45 below its 50-day ($87.60), below its 200-day ($87.40): live plan mix (0/3 stages) | 12 | 0.88x | -x | - |

Attention and news volume are vs their past-year median (1.0x = normal). Tone: last 7 days minus the 90-day norm.

## LONG-TERM: narrative coins to watch (like NEET)

Coins like NEET: 9+ months old, 2+ comebacks of +100% off a 30-day low, real volume on 80%+ of days, holding up vs SOL (180 days no worse than -25%). Bought only when SOL/BTC or the coin reaches a support level AND attention returns. Checked 0 candidates on 2026-12-07.

| Coin | Age | Market cap | Holders (30d) | Comebacks | vs SOL 90d / 180d / since launch | Worst drop vs SOL's (180d) | Attention now |
|---|---|---|---|---|---|---|---|

## LONG-TERM: operator (farms fees where the attention is, trades support/resistance zones, lends only parked profit; paper)

**$880.00** from $1,000 (-120.00, -19.20/day; target +$1/day, stretch +$50/day). Parked profit $16.38; idle cash $0.00.

- Attention farm (every 5 min in the live trader): $664.05 from $694.19 (-30.14) in lending
- Fee farm (hedged): $84.98 in ANT-USDC (+1.2%), SOL-USDC (+0.0%)
- Zone trades: short SOL 65.208 -> 59.396 (stop 69.4465, target 49.854): broke support 69.088 (held a day ago)
- Lead story: 'tesla' (score 21) -> perp xyz:TSLA
- Trend longs and rotation shorts PAUSED (owner 12-08); open ones run to their stop/target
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
| 2026-12-07 | $-5.29 | no |
| 2026-12-08 | $-1.05 | no |

## LONG-TERM: carry book ($1/day target without price risk: best hedged pool or lending, paper)

**$1,020.81** from $1,000 (+20.81 over 6.2 days, +3.33/day; target +$1.00/day, never down). Now: ANT-USDC LP + hedge (fees $10.20, funding $+0.02, expected 429% APR).
Rule: hold the market-neutral pool (fees + funding - hedging loss) that pays most among legitimate-business pools with a perp hedge, else USDC lending; switch at +30 points APR (out of a held pool: repaid within 2 days and the same leader 2 hours running); safety exit at -0.5%.

| Day | P&L | Target met |
|---|---|---|
| 2026-12-02 | $+5.98 | yes |
| 2026-12-03 | $-1.43 | no |
| 2026-12-04 | $+17.53 | yes |
| 2026-12-05 | $-11.16 | no |
| 2026-12-06 | $+1.35 | yes |
| 2026-12-07 | $+6.23 | yes |
| 2026-12-08 | $+2.31 | yes |

Best candidates now:

| Pool | Expected net APR | Fees | Funding | Hedging loss | TVL |
|---|---|---|---|---|---|
| ANT-USDC | 217% | 237% | -7% | -11% | $572,245 |
| SOL-USDC | 101% | 110% | +1% | -10% | $3,603,103 |
| SOL-HYPE | 80% | 82% | +4% | -5% | $414,831 |
| HYPE-SOL | 74% | 76% | +4% | -5% | $1,485,937 |
| ZEC-USDC | 64% | 93% | -1% | -26% | $380,254 |

## LONG-TERM: wallet ($1,000 spread daily across the avenues that are working; paper)

**wallet: $999.44** from $1,000 (-0.56, -10.97/day over 0.1 days); banked $0.00; moving fees so far $0.00. Split = 7-day record only (control).

| Avenue | Share | $ in it | Avg day (last 7) | Trend signal |
|---|---|---|---|---|
| unhedged | 40% | $400.29 | +10.39 per $1,000 |  |
| trend_lp | 17% | $173.67 | +3.38 per $1,000 |  |
| carry book | 15% | $149.39 | +2.89 per $1,000 |  |
| fast_switch | 14% | $138.68 | +2.68 per $1,000 |  |
| spread3 | 14% | $137.42 | +2.66 per $1,000 |  |
| lending | 0% | $0.00 | | |
- 2026-12-08 wallet re-split: unhedged 40%, trend_lp 17%, carry book 15%, fast_switch 14%, spread3 14%; moved $0 (fees $0.00); banked $0.00

**wallet_signals: $999.23** from $1,000 (-0.77, -15.11/day over 0.1 days); banked $0.00; moving fees so far $0.00. Split = 7-day record x trend signals (pool trading vs 24h pace, story in today's topics).

| Avenue | Share | $ in it | Avg day (last 7) | Trend signal |
|---|---|---|---|---|
| unhedged | 40% | $400.29 | +10.39 per $1,000 | 0.62x: ANT-USDC trading 0.4x its 24h pace, story score 16 |
| trend_lp | 21% | $211.68 | +3.38 per $1,000 | 0.75x: in cash |
| spread3 | 14% | $140.49 | +2.66 per $1,000 | 0.65x: ANT-USDC trading 0.4x its 24h pace, story score 16; ZEC-USDC trading 0.5x its 24h pace; SOL-USDC trading 0.8x its 24h pace |
| carry book | 13% | $127.98 | +2.89 per $1,000 | 0.62x: ANT-USDC trading 0.4x its 24h pace, story score 16 |
| fast_switch | 12% | $118.80 | +2.68 per $1,000 | 0.62x: ANT-USDC trading 0.4x its 24h pace, story score 16 |
| lending | -0% | $-0.00 | | |
- 2026-12-08 wallet_signals re-split: unhedged 40%, trend_lp 21%, spread3 14%, carry book 13%, fast_switch 12%; moved $0 (fees $0.00); banked $0.00

One wallet spread across the avenues that are working (owner 12-08): daily re-split, max 40% each, losers 0, rest lending, slices of 5+ points only (0.4% fee per $ moved), half of each day's gain banked.

## LONG-TERM: carry experiments ($1,000 paper each: riskier ways to earn pool fees)

| Variant | Value | Per day | Days at +$1 | Holding |
|---|---|---|---|---|
| spread3 | $1,017.40 | +2.78 | 4/7 | ANT-USDC, ZEC-USDC, SOL-USDC |
| fast_switch | $1,019.15 | +3.06 | 3/7 | ANT-USDC |
| unhedged | $1,076.84 | +12.29 | 3/7 | ANT-USDC (+0.6%, story 16.0/16.0, pool 4h/24h 0.37, SOL 4h/24h 0.83) |
| trend_lp | $1,019.77 | +3.16 | 3/7 | lending |
| unhedged_park | $1,039.29 | +6.29 | 3/7 | ANT-USDC (+0.6%, story 16.0/16.0, pool 4h/24h 0.37, SOL 4h/24h 0.83) |

spread3: hedged, best 3 pools. fast_switch: hedged, switches at +15 pts, no safety exit. unhedged: top-fee business pool, price risk kept, -10% exit, takes profit at +3% once the story and trading fade (or locks it if half the gain is given back). trend_lp: unhedged, only pools whose fees are still rising. unhedged_park (owner 12-05): copy of unhedged from 12-05; when it is all cash, the cash follows the paper book with the most gain over 24h (one book a day), out to lending as soon as it gives back any gain (profit lock) or is down 1%.

## LONG-TERM: attention LP (pool fees on trending assets, paper)

Earn pool fees on an asset while attention and volume are high (paper, $1,000 per book). LP value = sqrt(price move) + real pool fees x our share; hedged = LP + short of the asset half on Hyperliquid (real funding). LP books exit to lending when pool fees fall below 3x the lending rate (back in above 5x); BRK.Bx is paired with SOL and has no perp to hedge with.

| Asset | Since | Price | LP | LP + hedge | Spot | Fees earned | Volume/TVL 24h |
|---|---|---|---|---|---|---|---|
| ANT | 12-01 20:00 | $111.97 -> $117.11 | $1,075.52 | $1,045.31 | $1,045.91 | $47.29 / $46.41 (funding $-0.54) | 3.3x |
| BRK.Bx | 12-02 01:00 | $570.37 -> $512.18 | $1,028.80 (out) | no perp | $897.98 | $80.26 / $0.00 (funding $+0.00) | 0.0x |
| ZEC | 12-02 01:00 | $810.04 -> $762.91 | $1,031.28 | $1,055.01 | $941.82 | $63.67 / $62.19 (funding $+0.86) | 2.8x |

## SHORT-TERM: runner book (paper): trending legit coins with organic buying; profits banked and fed to the long-term books

**$895.01** from $1,000: working $831.91, in positions $49.38, **banked in USDC $13.72**, fed into the long-term books so far $120.14, avg $+1.99/day.
Closed trades 22, won 10 (45%), total P&L $+15.75.
Rules: legit coins with organic buy/sell >= 1.15 in 1h and 6h (>= 1 in 24h), price rising this hour, not up >50% in 24h, on >= 2 trending/social/news sources. Exit: -20% stop; half at +25% (stop -> entry), rest at +50%; 72h max. Banked profit feeds the long-term books every 7 days. New buys only in a hot market: SOL $59.86 vs 20-day avg $68.94 (DOWN); memecoins trending in 48h: 0 (none). Now: 11 coins pass the legitimacy checks, 1 with consistent buy pressure.

| Holding | Type | Bought | $ | Why |
|---|---|---|---|---|
| JUP | narrative | 12-07 21:00 | $50 | topic 'jupiter incident 2011' |

**Today's topics** (news, Telegram, Google Trends, CoinGecko, X via J7): tesla (4chan /biz/, apewisdom, google news); spacex (4chan /biz/, apewisdom, google news); jensen huang (4chan /biz/, entertainment news, google news); anthropic (4chan /biz/, news, polymarket); nvidia (apewisdom, google news, news); musk (4chan /biz/, news, polymarket); openai (4chan /biz/, news, stocktwits); elon (4chan /biz/, news, polymarket); elon musk (4chan /biz/, news, polymarket); trump (4chan /biz/, google news, google trends)

Coins themed on those topics: 172 found, 0 pass the organic / safety checks for new coins. Narrative sleeve: up to 5 x $50, -25% stop, half at +25%, rest at +50%, 24h max.

| Top organic flow now | buy/sell 1h | 6h | 24h | attention |
|---|---|---|---|---|
| SI | 2.63 | 2.25 | 1.59 | 0 |
| KMNO | 2.75 | 1.07 | 0.97 | 0 |
| PUMP | 1.34 | 1.08 | 0.96 | 1 |
| JUP | 0.66 | 2.14 | 0.89 | 0 |
| CLAUDIA | 0.49 | 1.07 | 1.19 | 3 |
| ANSEM | 0.37 | 0.86 | 1.78 | 4 |
| STONK | 0.25 | 1.48 | 1.25 | 1 |
| $WIF | 0.57 | 0.90 | 0.20 | 0 |

| Most attention now (any token) | score | news | Telegram | trending lists |
|---|---|---|---|---|
| ANSEM | 4 | 0 | 2 | geckoterminal 1h, geckoterminal 6h |
| None | 3 | 0 | 0 | geckoterminal 1h, geckoterminal 24h, geckoterminal 6h |
| CLAUDIA | 3 | 0 | 0 | geckoterminal 1h, geckoterminal 24h, geckoterminal 6h |
| None | 3 | 0 | 0 | geckoterminal 1h, geckoterminal 24h, geckoterminal 6h |
| None | 3 | 0 | 0 | geckoterminal 1h, geckoterminal 24h, geckoterminal 6h |
| None | 3 | 0 | 0 | geckoterminal 1h, geckoterminal 24h, geckoterminal 6h |
| None | 3 | 0 | 0 | geckoterminal 1h, geckoterminal 24h, geckoterminal 6h |
| None | 3 | 0 | 0 | geckoterminal 1h, geckoterminal 24h, geckoterminal 6h |

Backtest (runner_portfolio.py / runner_regime.py, 16 memecoins, 208 days, $1,000): 10 slots with the hot-market filter +$225 (+$1.08/day, 50 trades); without the filter -$3. Losing stretches happen (May-Aug 2026 lost money with every exit rule).

Last trades: SWOLF second target $+32.29; SMOOVE stop-loss $-13.84; paws second target $+19.78; BNB time limit $+3.99; INFINITE stop-loss $-15.80; Huss time limit $+13.72

## SHORT-TERM: bad-news shorts (paper, measuring)

**$509.21** from $500 (paper, measuring). Rule: short $100 at 1x when a corroborated trend-finder topic turns negative and names an asset with a perp (crypto or tokenized stock); stop +8% stocks / +12% crypto, target -10%, 72h.
Closed 5, won 3, P&L $+13.02.

- open: xyz:TSLA short since 12-07 12:00 on 'tesla': +1.0%
- open: xyz:SPCX short since 12-07 17:00 on 'spacex': -1.7%
- open: xyz:NVDA short since 12-07 20:00 on 'nvidia': -3.0%
- open: xyz:COIN short since 12-07 23:00 on 'coinbase': +0.5%
- open: xyz:ANT short since 12-08 05:00 on 'anthropic': -0.6%
- BNB on 'binance': target -10%, $+11.27
- BNB on 'binance': target -10%, $+10.35
- xyz:ANT on 'anthropic': 72h limit, $+4.81
- xyz:COIN on 'coinbase': stop +8%, $-8.67
- BTC on 'bitcoin': 72h limit, $-4.74

## SHORT-TERM: pump-short sleeve (paper): short meme perps after a pump starts to fade

**$458.92** from $500 (paper). Rule: after a +50% pump in 72h, short at 1x once it closes 15% below its top; stop +25%, target -50%, 7 days max (short_pumps.py: 99 trades, 68% won, +5.3%/trade, worst -29%).
Closed 2, won 0, P&L $-50.54; banked $0.00.

| Short | Since | Entry | Now | P&L | Funding |
|---|---|---|---|---|---|
| AZTEC | 12-07 12:00 | 0.009812 | 0.008654 | +11.8% | $-2.34 |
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

Fear & Greed **7** (Extreme Fear). BTC $47,418 vs 50-day avg $68,507 (below: downtrend). In extreme fear the hedge still worked historically (gap +8.8%/yr), but more coins had negative funding.

**Phase: 1 Bear + Fed hiking.** Long BTC -13%/yr, short BTC -14%/yr (violent rallies hurt both), single-venue hedge -2%, lending +4%. Use: stablecoin lending as the core, plus the cross-exchange gap hedge on 1 token at 3x or less. No directional bets.

2022 turning-point checklist (in 2022-23 these came in roughly this order before the recovery):

| Signal | 2022-23 | Now |
|---|---|---|
| Inflation peaks and starts falling | CPI peaked Jun 2022 (9.0%) | CPI 4.1%, +0.1 pts vs 6 months ago ❌ |
| Capitulation: extreme fear | F&G hit 6 (Jun 2022) | F&G 30-day avg 14 ✅ |
| Deep drawdown | BTC -73% from high at the Nov 2022 bottom | BTC -52% from 12-month high ❌ |
| BTC back above its 200-day average | Jan 13 2023 | $47,418 vs $70,590 ❌ |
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
| ZK | +73% | +11% | -103% | -11% | $1M | +12.4% | - | - |
| WLFI | +68% | +7% | -102% | -55% | $6M | +2.2% | - | - |
| GRAM | +39% | +11% | +2% | -12% | $7M | -1.2% | - | - |
| STRK | +31% | -93% | -1% | +11% | $19M | -12.7% | 2 | - |
| WLD | +30% | -20% | -59% | -66% | $19M | -2.6% | - | - |
| XLM | +28% | +11% | -19% | -27% | $4M | +3.1% | - | - |
| HYPE | +21% | -5% | -7% | -3% | $1114M | -6.0% | 9 | - |
| ARB | +20% | +11% | +2% | +0% | $6M | -2.1% | - | - |
