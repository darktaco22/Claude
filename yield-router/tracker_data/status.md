# Paper plan tracker (no real money)

Updated 2026-12-09 11:00 UTC. Settings: plan.json.

## LONG-TERM: coin books

**Total $1,983.05** from $1,970 (7 coin books by weight, incl. $750 weekly deposits), avg **$+1.70/day** over 7.6 days. Lending rate 3.48%. Reversal stages fired: 1/3 (cap 2026-12-04).

| Coin | Value | vs bought at start | Price (start) | Holdings | Reserve | Ladder levels (filled ✓) |
|---|---|---|---|---|---|---|
| SOL | $717.12 | $594.47 | $60.76 ($73.30) | 2.844 hedged 67%; 1.016 unhedged (cost $61) | $420.71 | ✓67.66, 50.00 (-18%), 40.00 (-34%), 25.85 (-57%) |
| NEET | $285.56 | $245.97 | $0.02022 ($0.02299) | 2729 unhedged (cost $53) | $230.38 | ✓0.0217, 0.01756 (-13%), 0.01092* (-46%) |
| ZEC | $271.02 | $253.39 | $770.27 ($850.15) | 0.07551 hedged 67%; 0.02806 unhedged (cost $23) | $168.78 | ✓773.10, 536.88 (-30%), 480.51 (-38%) |
| USELESS | $199.77 | $172.82 | $0.08498 ($0.09449) | 474.7 unhedged (cost $35) | $159.43 | ✓0.08348, 0.06273 (-26%), 0.04488* (-47%) |
| PUMP | $190.60 | $156.41 | $0.002393 ($0.00294) | 1.808e+04 hedged 67%; 6540 unhedged (cost $15) | $118.34 | ✓0.002613, 0.001883 (-21%), 0.001671 (-30%) |
| JUP | $188.70 | $156.13 | $0.198 ($0.2437) | 209.7 hedged 67%; 77.53 unhedged (cost $15) | $118.34 | ✓0.2048, 0.1662 (-16%), 0.1371 (-31%) |
| STONK | $130.27 | $114.49 | $0.05964 ($0.06103) | 772.2 unhedged (cost $35) | $84.21 | ✓0.0534*, 0.04272* (-28%), 0.02899* (-51%) |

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

**$1,022.84** from $1,000 (paper, started 2026-12-01); the live SOL book is $717.12. Now: spot 35%, hedge 39%, lend 26%.
Rule: 100% staked SOL while SOL is above both its 50-day and 200-day averages; otherwise the live plan mix (longterm_allocator.py: beat the live rule in 32/54 start dates since 2018, median +4.6%).

| Day | Decision | Why | Fear/greed | Attention | News volume | News tone |
|---|---|---|---|---|---|---|
| 2026-12-09 | no change | SOL $59.69 below its 50-day ($81.61), below its 200-day ($86.57): live plan mix (1/3 stages) | 5 | 0.94x | -x | - |
| 2026-12-08 | no change | SOL $59.11 below its 50-day ($82.51), below its 200-day ($86.70): live plan mix (1/3 stages) | 7 | 0.91x | -x | +0.31 |
| 2026-12-07 | no change | SOL $61.18 below its 50-day ($83.41), below its 200-day ($86.84): live plan mix (1/3 stages) | 6 | 0.87x | 0.49x | - |
| 2026-12-06 | moved $334 | SOL $56.61 below its 50-day ($84.26), below its 200-day ($86.96): live plan mix (1/3 stages) | 8 | 0.82x | -x | - |
| 2026-12-05 | no change | SOL $57.58 below its 50-day ($85.21), below its 200-day ($87.10): live plan mix (0/3 stages) | 9 | 0.8x | -x | - |
| 2026-12-04 | no change | SOL $68.77 below its 50-day ($86.17), below its 200-day ($87.24): live plan mix (0/3 stages) | 6 | 0.8x | 0.59x | - |
| 2026-12-03 | no change | SOL $70.50 below its 50-day ($86.88), below its 200-day ($87.32): live plan mix (0/3 stages) | 13 | 0.82x | -x | - |

Attention and news volume are vs their past-year median (1.0x = normal). Tone: last 7 days minus the 90-day norm.

## LONG-TERM: narrative coins to watch (like NEET)

Coins like NEET: 9+ months old, 2+ comebacks of +100% off a 30-day low, real volume on 80%+ of days, holding up vs SOL (180 days no worse than -25%). Bought only when SOL/BTC or the coin reaches a support level AND attention returns. Checked 0 candidates on 2026-12-08.

| Coin | Age | Market cap | Holders (30d) | Comebacks | vs SOL 90d / 180d / since launch | Worst drop vs SOL's (180d) | Attention now |
|---|---|---|---|---|---|---|---|

## LONG-TERM: operator (farms fees where the attention is, trades support/resistance zones, lends only parked profit; paper)

**$864.61** from $1,000 (-135.39, -18.25/day; target +$1/day, stretch +$50/day). Parked profit $16.39; idle cash $0.00.

- Attention farm (every 5 min in the live trader): $652.64 from $694.19 (-41.55) in SPCX-SOL + SOL short (+0.1%)
- Fee farm (hedged): $85.04 in ANT-USDC (+2.3%), ANT-SOL (+0.0%)
- Zone trades: short SOL 65.208 -> 60.751 (stop 69.4465, target 49.854): broke support 69.088 (held a day ago)
- Lead story: 'gamestop' (score 17) -> perp xyz:GME
- Trend longs and rotation shorts PAUSED (owner 12-08); open ones run to their stop/target
- Trend / rotation positions: none; watching for rotation shorts: xyz:NVDA
- Closed zone trades: 15, won 3, total $-93.48
- Zone trades PAUSED (owner 12-06); shadow: 3 open, 3 closed, won 0, avg -9.5% of margin

| Day | P&L | $1 met |
|---|---|---|
| 2026-12-03 | $-34.25 | no |
| 2026-12-04 | $+18.18 | yes |
| 2026-12-05 | $+0.27 | no |
| 2026-12-06 | $-39.27 | no |
| 2026-12-07 | $-5.29 | no |
| 2026-12-08 | $-1.91 | no |
| 2026-12-09 | $-3.11 | no |

## LONG-TERM: carry book ($1/day target without price risk: best hedged pool or lending, paper)

**$1,033.35** from $1,000 (+33.35 over 7.4 days, +4.50/day; target +$1.00/day, never down). Now: ANT-USDC LP + hedge (fees $23.36, funding $-0.08, expected 429% APR).
Rule: hold the market-neutral pool (fees + funding - hedging loss) that pays most among legitimate-business pools with a perp hedge, else USDC lending; switch at +30 points APR (out of a held pool: repaid within 2 days and the same leader 2 hours running); safety exit at -0.5%.

| Day | P&L | Target met |
|---|---|---|
| 2026-12-03 | $-1.43 | no |
| 2026-12-04 | $+17.53 | yes |
| 2026-12-05 | $-11.16 | no |
| 2026-12-06 | $+1.35 | yes |
| 2026-12-07 | $+6.23 | yes |
| 2026-12-08 | $+13.08 | yes |
| 2026-12-09 | $+1.77 | yes |

Best candidates now:

| Pool | Expected net APR | Fees | Funding | Hedging loss | TVL |
|---|---|---|---|---|---|
| ANT-USDC | 159% | 173% | -1% | -11% | $694,238 |
| ANT-SOL | 141% | 158% | +2% | -18% | $303,008 |
| SOL-HYPE | 98% | 98% | +6% | -5% | $451,375 |
| ZEC-USDC | 92% | 115% | +5% | -26% | $388,081 |
| SOL-USDC | 85% | 94% | +3% | -10% | $2,633,714 |

## LONG-TERM: wallet ($1,000 spread daily across the avenues that are working; paper)

**wallet: $996.53** from $1,000 (-3.47, -2.83/day over 1.2 days); banked $0.00; moving fees so far $0.53. Split = 7-day record only (control).

| Avenue | Share | $ in it | Avg day (last 7) | Trend signal |
|---|---|---|---|---|
| unhedged | 34% | $341.60 | +7.34 per $1,000 |  |
| fast_switch | 24% | $238.17 | +5.11 per $1,000 |  |
| carry book | 15% | $151.14 | +4.18 per $1,000 |  |
| spread3 | 14% | $137.35 | +2.77 per $1,000 |  |
| trend_lp | 9% | $93.10 | +2.01 per $1,000 |  |
| lending | 4% | $35.16 | | |
Days: 12-08 -3.13
- 2026-12-08 wallet re-split: unhedged 40%, trend_lp 17%, carry book 15%, fast_switch 14%, spread3 14%; moved $0 (fees $0.00); banked $0.00
- 2026-12-09 wallet re-split: unhedged 34%, fast_switch 24%, carry book 15%, spread3 14%, trend_lp 9%, lending 4%; moved $133 (fees $0.53); banked $0.00

**wallet_signals: $996.06** from $1,000 (-3.94, -3.21/day over 1.2 days); banked $0.00; moving fees so far $1.58. Split = 7-day record x trend signals (pool trading vs 24h pace, story in today's topics).

| Avenue | Share | $ in it | Avg day (last 7) | Trend signal |
|---|---|---|---|---|
| unhedged | 35% | $350.03 | +7.34 per $1,000 | 0.62x: ANT-USDC trading 0.4x its 24h pace, story score 12 |
| carry book | 22% | $220.62 | +4.18 per $1,000 | 0.62x: ANT-USDC trading 0.4x its 24h pace, story score 12 |
| fast_switch | 21% | $204.44 | +5.11 per $1,000 | 0.62x: ANT-USDC trading 0.4x its 24h pace, story score 12 |
| spread3 | 12% | $123.37 | +2.77 per $1,000 | 0.89x: ANT-USDC trading 0.4x its 24h pace, story score 12; SOL-HYPE trading 0.8x its 24h pace, story score 12; ANT-SOL trading 0.8x its 24h pace, story score 12 |
| trend_lp | 10% | $97.60 | +2.01 per $1,000 | 1.02x: HYPE-USDC trading 0.8x its 24h pace, story score 12 |
| lending | 0% | $0.00 | | |
Days: 12-08 -4.17
- 2026-12-08 15:06 wallet_signals intraday re-split (trend signals): unhedged 28%, carry book 25%, fast_switch 23%, spread3 14%, trend_lp 11%; moved $222 (fees $0.89)
- 2026-12-08 21:42 wallet_signals intraday re-split (trend signals): unhedged 35%, carry book 22%, fast_switch 20%, spread3 12%, trend_lp 10%; moved $73 (fees $0.29)
- 2026-12-09 wallet_signals re-split: unhedged 35%, carry book 22%, fast_switch 20%, spread3 12%, trend_lp 10%; moved $0 (fees $0.00); banked $0.00

One wallet spread across the avenues that are working (owner 12-08): daily re-split, max 40% each, losers 0, rest lending, slices of 5+ points only (0.4% fee per $ moved), half of each day's gain banked.

## LONG-TERM: carry experiments ($1,000 paper each: riskier ways to earn pool fees)

| Variant | Value | Per day | Days at +$1 | Holding |
|---|---|---|---|---|
| spread3 | $1,017.41 | +2.35 | 4/8 | ANT-USDC, SOL-HYPE, ANT-SOL |
| fast_switch | $1,030.50 | +4.11 | 5/8 | ANT-USDC |
| unhedged | $1,061.92 | +8.35 | 2/8 | ANT-USDC (+0.1%, story 12.0/16.5, pool 4h/24h 0.36, SOL 4h/24h 0.46) |
| trend_lp | $1,015.42 | +2.08 | 3/8 | HYPE-USDC (+0.4%, story 12.0/12.0, pool 4h/24h 0.85, SOL 4h/24h 0.46) |
| unhedged_park | $1,030.32 | +4.09 | 3/8 | ANT-USDC (+0.1%, story 12.0/16.5, pool 4h/24h 0.36, SOL 4h/24h 0.46) |
| unhedged_multi | $1,005.17 | n/a (<1 day) | 2/2 | SPCX-SOL (+0.6%, story 11.0/11.0, pool 4h/24h 0.94, SOL 4h/24h 0.46), ZEC-USDC (+0.0%, story 12.0/12.0, pool 4h/24h 0.9, SOL 4h/24h 0.46), SOL-HYPE (+1.2%, story 12.0/12.0, pool 4h/24h 0.81, SOL 4h/24h 0.46) |

spread3: hedged, best 3 pools. fast_switch: hedged, switches at +15 pts, no safety exit. unhedged: top-fee business pool, price risk kept, -10% exit, takes profit at +3% once the story and trading fade (or locks it if half the gain is given back). trend_lp: unhedged, only pools whose fees are still rising. unhedged_multi (owner 12-08): up to 4 attention pools at once (one per token, >= 50% APR, trading not fading), shares by fee pace (max 50% each); a pool leaves only as a loser (unhedged exits), its cash goes to a new trending pool or the held ones. unhedged_park (owner 12-05): copy of unhedged from 12-05; when it is all cash, the cash follows the paper book with the most gain over 24h (one book a day), out to lending as soon as it gives back any gain (profit lock) or is down 1%.

## LONG-TERM: attention LP (pool fees on trending assets, paper)

Earn pool fees on an asset while attention and volume are high (paper, $1,000 per book). LP value = sqrt(price move) + real pool fees x our share; hedged = LP + short of the asset half on Hyperliquid (real funding). LP books exit to lending when pool fees fall below 3x the lending rate (back in above 5x); BRK.Bx is paired with SOL and has no perp to hedge with.

| Asset | Since | Price | LP | LP + hedge | Spot | Fees earned | Volume/TVL 24h |
|---|---|---|---|---|---|---|---|
| ANT | 12-01 20:00 | $111.97 -> $115.37 | $1,074.14 | $1,051.96 | $1,030.38 | $53.91 / $52.90 (funding $-0.67) | 2.4x |
| BRK.Bx | 12-02 01:00 | $570.37 -> $523.99 | $1,028.92 (out) | no perp | $918.68 | $80.26 / $0.00 (funding $+0.00) | 0.0x |
| ZEC | 12-02 01:00 | $810.04 -> $769.03 | $1,040.46 | $1,060.64 | $949.38 | $68.68 / $67.33 (funding $+0.93) | 1.9x |

## SHORT-TERM: runner book (paper): trending legit coins with organic buying; profits banked and fed to the long-term books

**$881.13** from $1,000: working $818.40, in positions $49.01, **banked in USDC $13.72**, fed into the long-term books so far $120.14, avg $+0.15/day.
Closed trades 24, won 10 (42%), total P&L $+2.24.
Rules: legit coins with organic buy/sell >= 1.15 in 1h and 6h (>= 1 in 24h), price rising this hour, not up >50% in 24h, on >= 2 trending/social/news sources. Exit: -20% stop; half at +25% (stop -> entry), rest at +50%; 72h max. Banked profit feeds the long-term books every 7 days. New buys only in a hot market: SOL $60.54 vs 20-day avg $68.10 (DOWN); memecoins trending in 48h: 0 (none). Now: 13 coins pass the legitimacy checks, 0 with consistent buy pressure.

| Holding | Type | Bought | $ | Why |
|---|---|---|---|---|
| Huss | narrative | 12-09 00:00 | $50 | topic 'huss' |

**Today's topics** (news, Telegram, Google Trends, CoinGecko, X via J7): frank miller (bluesky, gaming news, google news); cloudflare (4chan /biz/, apewisdom, hacker news); gamestop (4chan /biz/, apewisdom, gaming news); quantum (4chan /biz/, google trends, hacker news); trump (google news, google trends, news); microsoft (apewisdom, gaming news, google trends); christmas (gaming news, google news, spotify); nvidia (apewisdom, gaming news, google news); nano banana (google news, hacker news, news); hyperliquid (coingecko, news, telegram)

Coins themed on those topics: 139 found, 0 pass the organic / safety checks for new coins. Narrative sleeve: up to 5 x $50, -25% stop, half at +25%, rest at +50%, 24h max.

| Top organic flow now | buy/sell 1h | 6h | 24h | attention |
|---|---|---|---|---|
| CATE | 2.13 | 1.58 | 0.99 | 1 |
| MET | 1.04 | 2.41 | 1.19 | 0 |
| NOS | 1.80 | 1.28 | 0.74 | 0 |
| SI | 0.80 | 0.90 | 1.02 | 0 |
| VINE | 0.75 | 0.93 | 0.88 | 2 |
| JUP | 0.33 | 2.84 | 0.87 | 0 |
| CLAUDIA | 0.37 | 1.34 | 1.39 | 2 |
| MPLX | 0.63 | 0.60 | 0.69 | 0 |

| Most attention now (any token) | score | news | Telegram | trending lists |
|---|---|---|---|---|
| None | 2 | 0 | 0 | geckoterminal 1h, geckoterminal 6h |
| None | 2 | 0 | 0 | geckoterminal 1h, geckoterminal 6h |
| CLAUDIA | 2 | 0 | 0 | geckoterminal 1h, geckoterminal 6h |
| None | 2 | 0 | 0 | geckoterminal 1h, geckoterminal 6h |
| None | 2 | 0 | 0 | geckoterminal 1h, geckoterminal 6h |
| ANSEM | 2 | 0 | 2 |  |
| None | 2 | 0 | 0 | geckoterminal 1h, geckoterminal 6h |
| VINE | 2 | 0 | 0 | geckoterminal 1h, geckoterminal 6h |

Backtest (runner_portfolio.py / runner_regime.py, 16 memecoins, 208 days, $1,000): 10 slots with the hot-market filter +$225 (+$1.08/day, 50 trades); without the filter -$3. Losing stretches happen (May-Aug 2026 lost money with every exit rule).

Last trades: paws second target $+19.78; BNB time limit $+3.99; INFINITE stop-loss $-15.80; Huss time limit $+13.72; JUP time limit $-0.62; QI stop-loss $-12.89

## SHORT-TERM: bad-news shorts (paper, measuring)

**$515.43** from $500 (paper, measuring). Rule: short $100 at 1x when a corroborated trend-finder topic turns negative and names an asset with a perp (crypto or tokenized stock); stop +8% stocks / +12% crypto, target -10%, 72h.
Closed 5, won 3, P&L $+13.02.

- open: xyz:TSLA short since 12-07 12:00 on 'tesla': +4.4%
- open: xyz:SPCX short since 12-07 17:00 on 'spacex': -3.2%
- open: xyz:NVDA short since 12-07 20:00 on 'nvidia': +1.1%
- open: xyz:COIN short since 12-07 23:00 on 'coinbase': -1.1%
- open: xyz:ANT short since 12-08 05:00 on 'anthropic': +1.1%
- BNB on 'binance': target -10%, $+11.27
- BNB on 'binance': target -10%, $+10.35
- xyz:ANT on 'anthropic': 72h limit, $+4.81
- xyz:COIN on 'coinbase': stop +8%, $-8.67
- BTC on 'bitcoin': 72h limit, $-4.74

## SHORT-TERM: pump-short sleeve (paper): short meme perps after a pump starts to fade

**$458.95** from $500 (paper). Rule: after a +50% pump in 72h, short at 1x once it closes 15% below its top; stop +25%, target -50%, 7 days max (short_pumps.py: 99 trades, 68% won, +5.3%/trade, worst -29%).
Closed 2, won 0, P&L $-50.54; banked $0.00.

| Short | Since | Entry | Now | P&L | Funding |
|---|---|---|---|---|---|
| AZTEC | 12-07 12:00 | 0.009812 | 0.008417 | +14.2% | $-4.73 |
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

Fear & Greed **5** (Extreme Fear). BTC $47,304 vs 50-day avg $67,815 (below: downtrend). In extreme fear the hedge still worked historically (gap +8.8%/yr), but more coins had negative funding.

**Phase: 1 Bear + Fed hiking.** Long BTC -13%/yr, short BTC -14%/yr (violent rallies hurt both), single-venue hedge -2%, lending +4%. Use: stablecoin lending as the core, plus the cross-exchange gap hedge on 1 token at 3x or less. No directional bets.

2022 turning-point checklist (in 2022-23 these came in roughly this order before the recovery):

| Signal | 2022-23 | Now |
|---|---|---|
| Inflation peaks and starts falling | CPI peaked Jun 2022 (9.0%) | CPI 4.1%, +0.1 pts vs 6 months ago ❌ |
| Capitulation: extreme fear | F&G hit 6 (Jun 2022) | F&G 30-day avg 13 ✅ |
| Deep drawdown | BTC -73% from high at the Nov 2022 bottom | BTC -52% from 12-month high ❌ |
| BTC back above its 200-day average | Jan 13 2023 | $47,304 vs $70,449 ❌ |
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
| SOL | 59.26 | 51.97 (-12%) | 41.48 (-30%)* | 22.28 (-62%) |
| NEET | 0.01974 | 0.01727 (-12%)* | 0.01572 (-20%) | 0.009376 (-52%)* |
| ZEC | 743.17 | 658.79 (-11%) | 480.63 (-35%) | 392.55 (-47%) |
| USELESS | 0.07804 | 0.06273 (-20%) | 0.05463 (-30%)* | 0.03307 (-58%) |
| PUMP | 0.002355 | 0.001974 (-16%) | 0.001671 (-29%) | 0.00136 (-42%) |
| JUP | 0.1944 | 0.1667 (-14%) | 0.1371 (-30%) | 0.1089 (-44%) |
| STONK | 0.05444 | 0.04763 (-13%)* | 0.03811 (-30%)* | 0.02703 (-50%) |

## Watchlist

Bear-market resilience (resilience_screen.py, daily): performance vs SOL, drop from the 12-month high, volatility, revenue.

| Token | Price | 180d vs SOL | 90d vs SOL | From 12m high | Revenue 30d | Perp | Score |
|---|---|---|---|---|---|---|---|
| RAY | 1.195 | +128% | +63% | -52% | $1.4M | yes | +6.0 |
| JUP | 0.1981 | +37% | +45% | -47% | $7.2M | yes | +4.2 |
| ZEC | 769.6 | +102% | +5% | -53% | - | yes | +2.4 |
| MET | 0.1615 | +74% | +30% | -64% | $1.7M | yes | +2.4 |
| PYTH | 0.04081 | +20% | +33% | -56% | - | yes | +2.1 |
| JitoSOL | 78.51 | +2% | +1% | -51% | $0.3M | no | +2.0 |
| KMNO | 0.01904 | +37% | +24% | -62% | $0.6M | no | +1.9 |
| PUMP | 0.002373 | +83% | -1% | -64% | $25.8M | yes | +1.8 |
| cbBTC | 4.73e+04 | -17% | +3% | -51% | - | yes | +1.7 |
| RENDER | 1.074 | -26% | +24% | -58% | - | yes | +1.1 |
| SOL | 59.69 | +0% | +0% | -59% | - | yes | +1.0 |
| ORCA | 1.058 | +15% | +24% | -67% | $0.7M | no | +0.8 |
| NEET | 0.02001 | -8% | +32% | -60% | - | no | -0.1 |
| WIF | 0.1195 | -15% | -1% | -73% | - | yes | -1.0 |
| POPCAT | 0.02554 | -31% | -13% | -77% | - | yes | -2.1 |
| BONK | 0.001887 | -52% | +12% | -84% | - | yes | -2.1 |
| PENGU | 0.003375 | -44% | -25% | -75% | - | yes | -2.5 |
| HNT | 0.1857 | -34% | -40% | -76% | - | yes | -2.9 |
| JTO | 0.1549 | -67% | -38% | -81% | $0.3M | yes | -4.0 |
| FARTCOIN | 0.05875 | -43% | -31% | -87% | - | yes | -4.1 |
| TRUMP | 0.7401 | -52% | -38% | -88% | - | yes | -4.2 |

## Funding-gap hedge

Off (plan.json gap_hedge_capital = 0); the equity below is left over from before the 12-01 restart. Liquidations 0, margin moves 0, switches 0.

### Positions

| Token | Short on | Notional/leg | Opened |
|---|---|---|---|

### Right now: biggest Hyperliquid-vs-Gate gaps (annualized)

| Token | Gap | Lighter | Binance | Bybit | OI | 24h chg | CoinGecko trending | DexScreener boost |
|---|---|---|---|---|---|---|---|---|
| AZTEC | +132% | -63% | -179% | -151% | $1M | -5.1% | - | - |
| WLFI | +79% | +11% | -195% | -101% | $6M | +2.8% | - | - |
| XPL | +65% | -77% | -15% | -48% | $9M | -6.8% | - | - |
| WLD | +48% | -102% | -81% | -95% | $21M | -1.3% | - | - |
| TAO | +36% | +11% | -17% | +11% | $12M | -4.2% | 14 | - |
| ONDO | +27% | +11% | -33% | -23% | $9M | +1.0% | - | - |
| FARTCOIN | +20% | +11% | +5% | +5% | $7M | -5.3% | - | - |
| NEAR | +16% | +11% | -1% | +3% | $85M | -6.5% | - | - |
