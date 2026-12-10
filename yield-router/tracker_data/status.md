# Paper plan tracker (no real money)

Updated 2026-12-10 01:00 UTC. Settings: plan.json.

## LONG-TERM: coin books

**Total $1,992.08** from $1,970 (7 coin books by weight, incl. $750 weekly deposits), avg **$+2.69/day** over 8.2 days. Lending rate 2.52%. Reversal stages fired: 1/3 (cap 2026-12-04).

| Coin | Value | vs bought at start | Price (start) | Holdings | Reserve | Ladder levels (filled ✓) |
|---|---|---|---|---|---|---|
| SOL | $718.23 | $589.68 | $60.27 ($73.30) | 2.844 hedged 67%; 1.016 unhedged (cost $61) | $422.63 | ✓67.66, 50.00 (-17%), 40.00 (-34%), 25.85 (-57%) |
| NEET | $288.36 | $253.75 | $0.02086 ($0.02299) | 2729 unhedged (cost $53) | $231.43 | ✓0.0217, 0.01756 (-16%), 0.01092* (-48%) |
| ZEC | $272.27 | $256.75 | $780.50 ($850.15) | 0.07551 hedged 67%; 0.02806 unhedged (cost $23) | $169.55 | ✓773.10, 536.88 (-31%), 480.51 (-38%) |
| USELESS | $198.58 | $164.59 | $0.08093 ($0.09449) | 474.7 unhedged (cost $35) | $160.16 | ✓0.08348, 0.06273 (-22%), 0.04488* (-45%) |
| PUMP | $191.67 | $158.50 | $0.002425 ($0.00294) | 1.808e+04 hedged 67%; 6540 unhedged (cost $15) | $118.88 | ✓0.002613, 0.001883 (-22%), 0.001671 (-31%) |
| JUP | $189.73 | $158.65 | $0.2012 ($0.2437) | 209.7 hedged 67%; 77.53 unhedged (cost $15) | $118.88 | ✓0.2048, 0.1662 (-17%), 0.1371 (-32%) |
| STONK | $133.24 | $120.94 | $0.063 ($0.06103) | 772.2 unhedged (cost $35) | $84.60 | ✓0.0534*, 0.04272* (-32%), 0.02899* (-54%) |

'vs bought at start' = value if the whole $1,000 had bought the coin on day 1. * = no trading history at that level. Alts' level i also fires when SOL touches SOL's level i.

**Recent events:**

- 12-04 23:00 [plan] NEET: level 2 armed at $0.01665 (its level); buys when attention returns (volume >= 1.5x its 30-day median, price above its 7-day average, holders growing).
- 12-05 20:00 [plan] Reversal stage fired: capitulation (1/3). Hedges drop to 67%; reserves buy 1/3.
- 12-05 20:00 [plan] SOL: stage buy $41 at $56.46 (unhedged).
- 12-05 20:00 [plan] NEET: stage buy $46 at $0.01923 (unhedged).
- 12-05 20:00 [plan] ZEC: stage buy $15 at $828.13 (unhedged).
- 12-05 20:00 [plan] USELESS: stage buy $30 at $0.07255 (unhedged).
- 12-05 20:00 [plan] PUMP: stage buy $10 at $0.002175 (unhedged).
- 12-05 20:00 [plan] JUP: stage buy $10 at $0.1851 (unhedged).
- 12-05 20:00 [plan] STONK: stage buy $30 at $0.04434 (unhedged).
- 12-08 21:00 weekly deposit $750 added to the books' USDC reserves (total deposited $750)

## LONG-TERM: SOL daily allocator (paper, next to the live SOL book)

**$1,014.05** from $1,000 (paper, started 2026-12-01); the live SOL book is $718.23. Now: spot 34%, hedge 39%, lend 26%.
Rule: 100% staked SOL while SOL is above both its 50-day and 200-day averages; otherwise the live plan mix (longterm_allocator.py: beat the live rule in 32/54 start dates since 2018, median +4.6%).

| Day | Decision | Why | Fear/greed | Attention | News volume | News tone |
|---|---|---|---|---|---|---|
| 2026-12-10 | no change | SOL $62.34 below its 50-day ($80.72), below its 200-day ($86.46): live plan mix (1/3 stages) | 5 | 0.97x | -x | +0.15 |
| 2026-12-09 | no change | SOL $59.69 below its 50-day ($81.61), below its 200-day ($86.57): live plan mix (1/3 stages) | 5 | 0.94x | -x | - |
| 2026-12-08 | no change | SOL $59.11 below its 50-day ($82.51), below its 200-day ($86.70): live plan mix (1/3 stages) | 7 | 0.91x | -x | +0.31 |
| 2026-12-07 | no change | SOL $61.18 below its 50-day ($83.41), below its 200-day ($86.84): live plan mix (1/3 stages) | 6 | 0.87x | 0.49x | - |
| 2026-12-06 | moved $334 | SOL $56.61 below its 50-day ($84.26), below its 200-day ($86.96): live plan mix (1/3 stages) | 8 | 0.82x | -x | - |
| 2026-12-05 | no change | SOL $57.58 below its 50-day ($85.21), below its 200-day ($87.10): live plan mix (0/3 stages) | 9 | 0.8x | -x | - |
| 2026-12-04 | no change | SOL $68.77 below its 50-day ($86.17), below its 200-day ($87.24): live plan mix (0/3 stages) | 6 | 0.8x | 0.59x | - |

Attention and news volume are vs their past-year median (1.0x = normal). Tone: last 7 days minus the 90-day norm.

## LONG-TERM: narrative coins to watch (like NEET)

Coins like NEET: 9+ months old, 2+ comebacks of +100% off a 30-day low, real volume on 80%+ of days, holding up vs SOL (180 days no worse than -25%). Bought only when SOL/BTC or the coin reaches a support level AND attention returns. Checked 0 candidates on 2026-12-09.

| Coin | Age | Market cap | Holders (30d) | Comebacks | vs SOL 90d / 180d / since launch | Worst drop vs SOL's (180d) | Attention now |
|---|---|---|---|---|---|---|---|

## LONG-TERM: operator (farms fees where the attention is, trades support/resistance zones, lends only parked profit; paper)

**$874.15** from $1,000 (-125.85, -15.73/day; target +$1/day, stretch +$50/day). Parked profit $17.44; idle cash $0.00.

- Attention farm (every 5 min in the live trader): $661.25 from $694.19 (-32.94) in SPCX-SOL + SOL short (+1.5%)
- Fee farm (hedged): $84.02 in MU-USDC (+0.1%), SKHY-USDC (+0.0%)
- Zone trades: short SOL 65.208 -> 60.4457 (stop 69.4465, target 49.854): broke support 69.088 (held a day ago)
- Lead story: 'nvidia' (score 16) -> pool NVDA-USDC
- Trend longs and rotation shorts PAUSED (owner 12-08); open ones run to their stop/target
- Trend / rotation positions: none
- Closed zone trades: 15, won 3, total $-93.48
- Zone trades PAUSED (owner 12-06); shadow: 3 open, 3 closed, won 0, avg -9.5% of margin

| Day | P&L | $1 met |
|---|---|---|
| 2026-12-04 | $+18.18 | yes |
| 2026-12-05 | $+0.27 | no |
| 2026-12-06 | $-39.27 | no |
| 2026-12-07 | $-5.29 | no |
| 2026-12-08 | $-1.91 | no |
| 2026-12-09 | $-5.84 | no |
| 2026-12-10 | $+3.65 | yes |

## LONG-TERM: carry book ($1/day target without price risk: best hedged pool or lending, paper)

**$1,037.62** from $1,000 (+37.62 over 8.0 days, +4.70/day; target +$1.00/day, never down). Now: ANT-SOL LP + hedge (fees $1.06, funding $-0.04, expected 130% APR).
Rule: hold the market-neutral pool (fees + funding - hedging loss) that pays most among legitimate-business pools with a perp hedge, else USDC lending; switch at +30 points APR (out of a held pool: repaid within 2 days and the same leader 2 hours running); safety exit at -0.5%.

| Day | P&L | Target met |
|---|---|---|
| 2026-12-04 | $+17.53 | yes |
| 2026-12-05 | $-11.16 | no |
| 2026-12-06 | $+1.35 | yes |
| 2026-12-07 | $+6.23 | yes |
| 2026-12-08 | $+13.08 | yes |
| 2026-12-09 | $+5.95 | yes |
| 2026-12-10 | $+0.09 | no |

Best candidates now:

| Pool | Expected net APR | Fees | Funding | Hedging loss | TVL |
|---|---|---|---|---|---|
| SKHY-USDC | 228% | 242% | +3% | -15% | $1,971,649 |
| MU-USDC | 220% | 239% | -0% | -18% | $3,413,438 |
| NVDA-USDC | 160% | 176% | +3% | -16% | $379,225 |
| ZEC-USDC | 139% | 161% | +5% | -26% | $366,679 |
| ANT-USDC | 121% | 140% | -6% | -12% | $313,177 |

## LONG-TERM: wallet ($1,000 spread daily across the avenues that are working; paper)

**wallet: $1,003.33** from $1,000 (+3.33, +1.84/day over 1.8 days); banked $6.69; moving fees so far $0.87. Split = 7-day record only (control).

| Avenue | Share | $ in it | Avg day (last 7) | Trend signal |
|---|---|---|---|---|
| unhedged | 26% | $257.47 | +6.35 per $1,000 |  |
| fast_switch | 24% | $238.53 | +6.65 per $1,000 |  |
| carry book | 15% | $151.71 | +4.15 per $1,000 |  |
| spread3 | 14% | $137.44 | +2.80 per $1,000 |  |
| trend_lp | 10% | $94.70 | +2.79 per $1,000 |  |
| SOL allocator | 6% | $64.69 | +1.58 per $1,000 |  |
| lending | 5% | $52.11 | | |
Days: 12-08 -3.13, 12-09 +13.37
- 2026-12-08 wallet re-split: unhedged 40%, trend_lp 17%, carry book 15%, fast_switch 14%, spread3 14%; moved $0 (fees $0.00); banked $0.00
- 2026-12-09 wallet re-split: unhedged 34%, fast_switch 24%, carry book 15%, spread3 14%, trend_lp 9%, lending 4%; moved $133 (fees $0.53); banked $0.00
- 2026-12-10 wallet re-split: unhedged 26%, fast_switch 24%, carry book 15%, spread3 14%, trend_lp 9%, SOL allocator 7%, lending 5%; moved $86 (fees $0.34); banked $6.69

**wallet_signals: $998.02** from $1,000 (-1.98, -1.09/day over 1.8 days); banked $5.70; moving fees so far $4.22. Split = 7-day record x trend signals (pool trading vs 24h pace, story in today's topics).

| Avenue | Share | $ in it | Avg day (last 7) | Trend signal |
|---|---|---|---|---|
| fast_switch | 36% | $353.76 | +6.65 per $1,000 | 1.69x: SKHY-USDC trading 1.7x its 24h pace |
| unhedged | 22% | $221.62 | +6.35 per $1,000 | 1.11x: MU-USDC trading 1.1x its 24h pace |
| carry book | 18% | $174.38 | +4.15 per $1,000 | 0.86x: ANT-SOL trading 0.7x its 24h pace, story score 12 |
| spread3 | 11% | $107.33 | +2.80 per $1,000 | 1.14x: ANT-USDC trading 0.2x its 24h pace, story score 12; MU-USDC trading 1.1x its 24h pace; SKHY-USDC trading 1.7x its 24h pace |
| trend_lp | 8% | $76.79 | +2.79 per $1,000 | 1.69x: SKHY-USDC trading 1.7x its 24h pace |
| SOL allocator | 6% | $58.43 | +1.58 per $1,000 | 1.00x:  |
| lending | 0% | $0.00 | | |
Days: 12-08 -4.17, 12-09 +11.41
- 2026-12-09 21:00 wallet_signals intraday re-split (trend signals): carry book 32%, unhedged 31%, fast_switch 18%, spread3 11%, trend_lp 8%; moved $128 (fees $0.51)
- 2026-12-10 wallet_signals re-split: unhedged 40%, fast_switch 18%, carry book 18%, spread3 11%, trend_lp 8%, SOL allocator 6%; moved $148 (fees $0.59); banked $5.70
- 2026-12-10 01:55 wallet_signals intraday re-split (trend signals): fast_switch 36%, unhedged 22%, carry book 18%, spread3 11%, trend_lp 8%, SOL allocator 6%; moved $175 (fees $0.70)

One wallet spread across the avenues that are working (owner 12-08): daily re-split, max 40% each, losers 0, rest lending, slices of 5+ points only (0.4% fee per $ moved), half of each day's gain banked.

## LONG-TERM: carry experiments ($1,000 paper each: riskier ways to earn pool fees)

| Variant | Value | Per day | Days at +$1 | Holding |
|---|---|---|---|---|
| spread3 | $1,018.42 | +2.30 | 5/9 | ANT-USDC, MU-USDC, SKHY-USDC |
| fast_switch | $1,032.40 | +4.05 | 5/9 | SKHY-USDC |
| unhedged | $1,072.38 | +9.05 | 3/9 | MU-USDC (-1.6%, story 0/0, pool 4h/24h 1.11, SOL 4h/24h 0.52) |
| trend_lp | $1,033.22 | +4.15 | 4/9 | SKHY-USDC |
| unhedged_park | $1,040.47 | +5.06 | 4/9 | MU-USDC (-1.6%, story 0/0, pool 4h/24h 1.11, SOL 4h/24h 0.52) |
| unhedged_multi | $1,012.23 | +8.15 | 2/3 | SKHY-USDC, MU-USDC, NVDA-USDC, ZEC-USDC |

spread3: hedged, best 3 pools. fast_switch: hedged, switches at +15 pts, no safety exit. unhedged: top-fee business pool, price risk kept, -10% exit, takes profit at +3% once the story and trading fade (or locks it if half the gain is given back). trend_lp: unhedged, only pools whose fees are still rising. unhedged_multi (owner 12-08): up to 4 attention pools at once (one per token, >= 50% APR, trading not fading), shares by fee pace (max 50% each); a pool leaves only as a loser (unhedged exits), its cash goes to a new trending pool or the held ones. unhedged_park (owner 12-05): copy of unhedged from 12-05; when it is all cash, the cash follows the paper book with the most gain over 24h (one book a day), out to lending as soon as it gives back any gain (profit lock) or is down 1%.

## LONG-TERM: attention LP (pool fees on trending assets, paper)

Earn pool fees on an asset while attention and volume are high (paper, $1,000 per book). LP value = sqrt(price move) + real pool fees x our share; hedged = LP + short of the asset half on Hyperliquid (real funding). LP books exit to lending when pool fees fall below 3x the lending rate (back in above 5x); BRK.Bx is paired with SOL and has no perp to hedge with.

| Asset | Since | Price | LP | LP + hedge | Spot | Fees earned | Volume/TVL 24h |
|---|---|---|---|---|---|---|---|
| ANT | 12-01 20:00 | $111.97 -> $117.11 | $1,086.63 | $1,056.23 | $1,045.91 | $58.37 / $57.20 (funding $-0.81) | 2.6x |
| BRK.Bx | 12-02 01:00 | $570.37 -> $521.90 | $1,028.97 (out) | no perp | $915.02 | $80.26 / $0.00 (funding $+0.00) | 0.0x |
| ZEC | 12-02 01:00 | $810.04 -> $775.20 | $1,047.54 | $1,064.07 | $957.00 | $71.59 / $70.30 (funding $+0.96) | 2.4x |

## SHORT-TERM: runner book (paper): trending legit coins with organic buying; profits banked and fed to the long-term books

**$898.89** from $1,000: working $768.40, in positions $109.49, **banked in USDC $21.00**, fed into the long-term books so far $120.14, avg $+2.03/day.
Closed trades 25, won 11 (44%), total P&L $+9.52.
Rules: legit coins with organic buy/sell >= 1.15 in 1h and 6h (>= 1 in 24h), price rising this hour, not up >50% in 24h, on >= 2 trending/social/news sources. Exit: -20% stop; half at +25% (stop -> entry), rest at +50%; 72h max. Banked profit feeds the long-term books every 7 days. New buys only in a hot market: SOL $61.38 vs 20-day avg $67.76 (DOWN); memecoins trending in 48h: 0 (none). Now: 13 coins pass the legitimacy checks, 1 with consistent buy pressure.

| Holding | Type | Bought | $ | Why |
|---|---|---|---|---|
| ZEC | narrative | 12-09 20:00 | $50 | topic 'zcash' |
| UEI | narrative | 12-09 23:00 | $50 | topic 'viral X post' |

**Today's topics** (news, Telegram, Google Trends, CoinGecko, X via J7): trump (4chan /biz/, google news, news); nvidia (4chan /biz/, apewisdom, gaming news); google (4chan /biz/, gaming news, news); cloudflare (4chan /biz/, apewisdom, news); gamestop (4chan /biz/, apewisdom, gaming news); huang (gaming news, google news, polymarket); jensen (gaming news, google news, polymarket); warsh (4chan /biz/, news, telegram); quantum (4chan /biz/, hacker news, news); anthropic (4chan /biz/, gaming news, hacker news)

Coins themed on those topics: 132 found, 2 pass the organic / safety checks for new coins: QI ('quantum', 1486h old, 9770 holders, buy/sell 0.20); UEI ('viral X post', 28h old, 8790 holders, buy/sell 1.00) Narrative sleeve: up to 5 x $50, -25% stop, half at +25%, rest at +50%, 24h max.

| Top organic flow now | buy/sell 1h | 6h | 24h | attention |
|---|---|---|---|---|
| MPLX | 2.43 | 3.40 | 3.35 | 1 |
| SI | 4.65 | 1.30 | 1.14 | 1 |
| $WIF | 1.50 | 3.20 | 0.91 | 0 |
| ZCAT | 2.31 | 0.85 | 1.49 | 0 |
| JUP | 2.45 | 0.79 | 1.02 | 0 |
| CLAUDIA | 1.64 | 0.46 | 0.76 | 2 |
| Fartcoin | 0.63 | 1.07 | 2.07 | 0 |
| CATE | 0.77 | 1.10 | 1.08 | 1 |

| Most attention now (any token) | score | news | Telegram | trending lists |
|---|---|---|---|---|
| None | 2 | 0 | 0 | geckoterminal 1h, geckoterminal 6h |
| None | 2 | 0 | 0 | geckoterminal 1h, geckoterminal 6h |
| None | 2 | 0 | 0 | geckoterminal 1h, geckoterminal 6h |
| None | 2 | 0 | 0 | geckoterminal 1h, geckoterminal 6h |
| CLAUDIA | 2 | 0 | 0 | geckoterminal 1h, geckoterminal 6h |
| None | 2 | 0 | 0 | geckoterminal 1h, geckoterminal 6h |
| DOG | 2 | 0 | 0 | pump.fun live |
| None | 2 | 0 | 0 | geckoterminal 1h, geckoterminal 6h |

Backtest (runner_portfolio.py / runner_regime.py, 16 memecoins, 208 days, $1,000): 10 slots with the hot-market filter +$225 (+$1.08/day, 50 trades); without the filter -$3. Losing stretches happen (May-Aug 2026 lost money with every exit rule).

Last trades: BNB time limit $+3.99; INFINITE stop-loss $-15.80; Huss time limit $+13.72; JUP time limit $-0.62; QI stop-loss $-12.89; Huss time limit $+7.28

## SHORT-TERM: bad-news shorts (paper, measuring)

**$502.19** from $500 (paper, measuring). Rule: short $100 at 1x when a corroborated trend-finder topic turns negative and names an asset with a perp (crypto or tokenized stock); stop +8% stocks / +12% crypto, target -10%, 72h.
Closed 7, won 3, P&L $-6.75.

- open: xyz:TSLA short since 12-07 12:00 on 'tesla': +6.4%
- open: xyz:NVDA short since 12-07 20:00 on 'nvidia': -1.1%
- open: xyz:ANT short since 12-08 05:00 on 'anthropic': -0.4%
- open: xyz:GME short since 12-09 15:00 on 'gamestop': +4.0%
- BNB on 'binance': target -10%, $+11.27
- BNB on 'binance': target -10%, $+10.35
- xyz:ANT on 'anthropic': 72h limit, $+4.81
- xyz:COIN on 'coinbase': stop +8%, $-8.67
- BTC on 'bitcoin': 72h limit, $-4.74
- xyz:COIN on 'coinbase': stop +8%, $-11.60
- xyz:SPCX on 'spacex': stop +8%, $-8.17

## SHORT-TERM: pump-short sleeve (paper): short meme perps after a pump starts to fade

**$457.50** from $500 (paper). Rule: after a +50% pump in 72h, short at 1x once it closes 15% below its top; stop +25%, target -50%, 7 days max (short_pumps.py: 99 trades, 68% won, +5.3%/trade, worst -29%).
Closed 2, won 0, P&L $-50.54; banked $0.00.

| Short | Since | Entry | Now | P&L | Funding |
|---|---|---|---|---|---|
| AZTEC | 12-07 12:00 | 0.009812 | 0.008556 | +12.8% | $-4.76 |
- STRK: squeeze stop +25%, $-25.29
- ZETA: squeeze stop +25%, $-25.25

## Trend finder: runner post-mortem (daily self-check of the sources)

    27 runners logged; matched a tracked topic: 6; picked by the scanner: 2; passed checks: 1
    sources that carried runner themes: telegram 5, 4chan /biz/ 2, wikipedia 2, google news 2, polymarket 1, news 1, coingecko 1, stocktwits 1
    source weights: 
    runner words: martian, marvin
      VIDA       +207%  mcap $9,770,982  NO TOPIC (blind spot)
      CLAUDIA    +133%  mcap $15,487,655  NO TOPIC (blind spot) picked & passed
      Jellykit   +38996%  mcap $1,136,176  NO TOPIC (blind spot)
      ALLINU     +138%  mcap $2,254,438  NO TOPIC (blind spot)
      🟢          +202%  mcap $187,452  NO TOPIC (blind spot)
      Warren     +2317%  mcap $614,134  NO TOPIC (blind spot)
      DELIA      +187%  mcap $185,623  NO TOPIC (blind spot)
      Pois       +286%  mcap $1,979,382  NO TOPIC (blind spot)
      Jesus      +6085%  mcap $313,750  NO TOPIC (blind spot)
      LEVER      +145%  mcap $304,341  NO TOPIC (blind spot)

## Market mood

Fear & Greed **5** (Extreme Fear). BTC $50,412 vs 50-day avg $67,163 (below: downtrend). In extreme fear the hedge still worked historically (gap +8.8%/yr), but more coins had negative funding.

**Phase: 1 Bear + Fed hiking.** Long BTC -13%/yr, short BTC -14%/yr (violent rallies hurt both), single-venue hedge -2%, lending +4%. Use: stablecoin lending as the core, plus the cross-exchange gap hedge on 1 token at 3x or less. No directional bets.

2022 turning-point checklist (in 2022-23 these came in roughly this order before the recovery):

| Signal | 2022-23 | Now |
|---|---|---|
| Inflation peaks and starts falling | CPI peaked Jun 2022 (9.0%) | CPI 4.1%, +0.1 pts vs 6 months ago ❌ |
| Capitulation: extreme fear | F&G hit 6 (Jun 2022) | F&G 30-day avg 12 ✅ |
| Deep drawdown | BTC -73% from high at the Nov 2022 bottom | BTC -49% from 12-month high ❌ |
| BTC back above its 200-day average | Jan 13 2023 | $50,412 vs $70,318 ❌ |
| Fed stops hiking | Last hike Jul 2023 (6 months after the turn) | Fed 4.00%, +0.25 in 6 months ❌ |

One past cycle is a guide, not a forecast. The 2026 hikes are far smaller than 2022 (+0.25 vs +4.25 points).

## Bottom watch: 3-stage long-term buying plan

Data as of 2026-12-08. BTC $47,362, -62% from its all-time high. Backtest (2018, 2020, 2022): this plan paid 22-73% above the exact bottom and turned $1k into $4.5-4.9k two years after it.

| Stage (1/3 each) | Trigger | Now |
|---|---|---|
| 1 Capitulation | MVRV < 1 or funding < -5%/yr (funding fired 10 days before the 2022 bottom; MVRV 5 months early) | MVRV 0.92, funding -5.5%/yr ✅ |
| 2 Inflation clearly falling | CPI down >1 pt over 6 months (fired 1-65 days after each bottom) | CPI 3.7% ❌ |
| 3 Trend turns | BTC back above its 200-day average after 30+ days below | $47,362 vs $70,400 ❌ |

Other context: below the 200-week average ($68,507) ✅ - rare, but in 2022 it fired 5 months early.
Long-term buys only; this is a plan to test on paper, not a prediction.

## Support map

Recomputed daily (support_levels.py). Since 2023 support held clearly better than random levels for BTC and ZEC, a little for PYTH, and not for SOL, JUP or PUMP: treat these as buy zones, not floors.

| Coin | Price | Near (5-20%) | Mid (20-40%) | Deep (40-65%) |
|---|---|---|---|---|
| SOL | 61.79 | 51.97 (-16%) | 43.25 (-30%)* | 22.28 (-64%) |
| NEET | 0.02128 | 0.02002 (-6%) | 0.01572 (-26%) | 0.01011 (-52%)* |
| ZEC | 794.12 | 658.79 (-17%) | 480.63 (-39%) | 392.55 (-51%) |
| USELESS | 0.08253 | 0.07221 (-13%)* | 0.06273 (-24%) | 0.03307 (-60%) |
| PUMP | 0.002481 | 0.002077 (-16%) | 0.001671 (-33%) | 0.00136 (-45%) |
| JUP | 0.2041 | 0.1667 (-18%) | 0.1371 (-33%) | 0.1089 (-47%) |
| STONK | 0.06544 | 0.05726 (-12%)* | 0.04581 (-30%)* | 0.02715 (-59%) |

## Watchlist

Bear-market resilience (resilience_screen.py, daily): performance vs SOL, drop from the 12-month high, volatility, revenue.

| Token | Price | 180d vs SOL | 90d vs SOL | From 12m high | Revenue 30d | Perp | Score |
|---|---|---|---|---|---|---|---|
| RAY | 1.212 | +119% | +32% | -51% | $1.5M | yes | +4.8 |
| JUP | 0.2043 | +31% | +44% | -45% | $7.3M | yes | +4.2 |
| ZEC | 795.6 | +107% | +17% | -52% | - | yes | +3.0 |
| MET | 0.1729 | +79% | +29% | -61% | $1.7M | yes | +2.6 |
| PUMP | 0.002504 | +78% | +8% | -62% | $25.8M | yes | +2.3 |
| PYTH | 0.04256 | +23% | +32% | -54% | - | yes | +2.2 |
| JitoSOL | 82.14 | +3% | +1% | -48% | $0.3M | no | +2.1 |
| cbBTC | 5.041e+04 | -15% | +4% | -48% | - | yes | +1.9 |
| KMNO | 0.0193 | +18% | +23% | -61% | $0.6M | no | +1.5 |
| RENDER | 1.124 | -27% | +28% | -56% | - | yes | +1.3 |
| SOL | 62.34 | +0% | +0% | -58% | - | yes | +1.1 |
| NEET | 0.02182 | -6% | +41% | -56% | - | no | +0.5 |
| ORCA | 1.039 | -10% | +17% | -67% | $0.7M | no | -0.0 |
| WIF | 0.1157 | -21% | -4% | -72% | - | yes | -1.1 |
| BONK | 0.001904 | -54% | +14% | -84% | - | yes | -1.9 |
| POPCAT | 0.02536 | -33% | -15% | -77% | - | yes | -2.2 |
| PENGU | 0.003349 | -47% | -28% | -75% | - | yes | -2.7 |
| HNT | 0.1866 | -34% | -39% | -76% | - | yes | -2.9 |
| JTO | 0.1542 | -70% | -40% | -81% | $0.3M | yes | -4.1 |
| FARTCOIN | 0.05802 | -47% | -33% | -88% | - | yes | -4.2 |
| TRUMP | 0.7675 | -62% | -37% | -87% | - | yes | -4.3 |

## Funding-gap hedge

Off (plan.json gap_hedge_capital = 0); the equity below is left over from before the 12-01 restart. Liquidations 0, margin moves 0, switches 0.

### Positions

| Token | Short on | Notional/leg | Opened |
|---|---|---|---|

### Right now: biggest Hyperliquid-vs-Gate gaps (annualized)

| Token | Gap | Lighter | Binance | Bybit | OI | 24h chg | CoinGecko trending | DexScreener boost |
|---|---|---|---|---|---|---|---|---|
| USELESS | +223% | +8% | -58% | -9% | $3M | +2.4% | - | - |
| PONS | +121% | +11% | +11% | +11% | $7M | +26.7% | 10 | - |
| FARTCOIN | +70% | -14% | -24% | -34% | $7M | -3.6% | - | - |
| STRK | +65% | -31% | -25% | -30% | $12M | -8.6% | 4 | - |
| CRV | +64% | +11% | +4% | +8% | $3M | +0.6% | - | - |
| ENA | +53% | +11% | -24% | -90% | $38M | -9.6% | 5 | - |
| INJ | +52% | -6% | -18% | -39% | $3M | +2.5% | - | - |
| CC | +40% | -15% | -16% | -69% | $3M | +2.0% | - | - |
