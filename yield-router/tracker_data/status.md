# Paper plan tracker (no real money)

Updated 2026-12-09 04:00 UTC. Settings: plan.json.

## LONG-TERM: coin books

**Total $1,969.26** from $1,970 (7 coin books by weight, incl. $750 weekly deposits), avg **$-0.12/day** over 7.3 days. Lending rate 3.47%. Reversal stages fired: 1/3 (cap 2026-12-04).

| Coin | Value | vs bought at start | Price (start) | Holdings | Reserve | Ladder levels (filled ✓) |
|---|---|---|---|---|---|---|
| SOL | $714.18 | $582.24 | $59.51 ($73.30) | 2.844 hedged 67%; 1.016 unhedged (cost $61) | $420.15 | ✓67.66, 50.00 (-16%), 40.00 (-33%), 25.85 (-57%) |
| NEET | $284.03 | $240.49 | $0.01977 ($0.02299) | 2729 unhedged (cost $53) | $230.07 | ✓0.0217, 0.01756 (-11%), 0.01092* (-45%) |
| ZEC | $269.77 | $246.86 | $750.42 ($850.15) | 0.07551 hedged 67%; 0.02806 unhedged (cost $23) | $168.56 | ✓773.10, 536.88 (-28%), 480.51 (-36%) |
| USELESS | $196.92 | $161.52 | $0.07942 ($0.09449) | 474.7 unhedged (cost $35) | $159.22 | ✓0.08348, 0.06273 (-21%), 0.04488* (-43%) |
| PUMP | $189.98 | $153.40 | $0.002347 ($0.00294) | 1.808e+04 hedged 67%; 6540 unhedged (cost $15) | $118.19 | ✓0.002613, 0.001883 (-20%), 0.001671 (-29%) |
| JUP | $188.35 | $155.02 | $0.1966 ($0.2437) | 209.7 hedged 67%; 77.53 unhedged (cost $15) | $118.19 | ✓0.2048, 0.1662 (-15%), 0.1371 (-30%) |
| STONK | $126.03 | $104.24 | $0.0543 ($0.06103) | 772.2 unhedged (cost $35) | $84.10 | ✓0.0534*, 0.04272* (-21%), 0.02899* (-47%) |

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

**$1,015.85** from $1,000 (paper, started 2026-12-01); the live SOL book is $714.18. Now: spot 34%, hedge 39%, lend 26%.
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

**$870.81** from $1,000 (-129.19, -18.03/day; target +$1/day, stretch +$50/day). Parked profit $16.39; idle cash $0.00.

- Attention farm (every 5 min in the live trader): $655.18 from $694.19 (-39.01) in ZEC-USDC (-0.7%)
- Fee farm (hedged): $85.16 in ANT-USDC (+2.2%), SOL-HYPE (+0.1%)
- Zone trades: short SOL 65.208 -> 59.565 (stop 69.4465, target 49.854): broke support 69.088 (held a day ago)
- Lead story: 'gamestop' (score 18) -> perp xyz:GME
- Trend longs and rotation shorts PAUSED (owner 12-08); open ones run to their stop/target
- Trend / rotation positions: none; watching for rotation shorts: xyz:NVDA
- Closed zone trades: 15, won 3, total $-93.48
- Zone trades PAUSED (owner 12-06); shadow: 4 open, 2 closed, won 0, avg -9.0% of margin

| Day | P&L | $1 met |
|---|---|---|
| 2026-12-03 | $-34.25 | no |
| 2026-12-04 | $+18.18 | yes |
| 2026-12-05 | $+0.27 | no |
| 2026-12-06 | $-39.27 | no |
| 2026-12-07 | $-5.29 | no |
| 2026-12-08 | $-1.91 | no |
| 2026-12-09 | $+0.54 | no |

## LONG-TERM: carry book ($1/day target without price risk: best hedged pool or lending, paper)

**$1,032.52** from $1,000 (+32.52 over 7.2 days, +4.54/day; target +$1.00/day, never down). Now: ANT-USDC LP + hedge (fees $22.51, funding $-0.07, expected 429% APR).
Rule: hold the market-neutral pool (fees + funding - hedging loss) that pays most among legitimate-business pools with a perp hedge, else USDC lending; switch at +30 points APR (out of a held pool: repaid within 2 days and the same leader 2 hours running); safety exit at -0.5%.

| Day | P&L | Target met |
|---|---|---|
| 2026-12-03 | $-1.43 | no |
| 2026-12-04 | $+17.53 | yes |
| 2026-12-05 | $-11.16 | no |
| 2026-12-06 | $+1.35 | yes |
| 2026-12-07 | $+6.23 | yes |
| 2026-12-08 | $+13.08 | yes |
| 2026-12-09 | $+0.93 | no |

Best candidates now:

| Pool | Expected net APR | Fees | Funding | Hedging loss | TVL |
|---|---|---|---|---|---|
| ANT-USDC | 172% | 188% | -3% | -11% | $678,835 |
| SOL-USDC | 97% | 115% | -6% | -9% | $3,767,468 |
| ZEC-USDC | 86% | 111% | +2% | -26% | $382,494 |
| SOL-HYPE | 72% | 79% | -1% | -5% | $437,068 |
| HYPE-USDC | 56% | 60% | +5% | -8% | $1,133,180 |

## LONG-TERM: wallet ($1,000 spread daily across the avenues that are working; paper)

**wallet: $994.98** from $1,000 (-5.02, -5.33/day over 0.9 days); banked $0.00; moving fees so far $0.53. Split = 7-day record only (control).

| Avenue | Share | $ in it | Avg day (last 7) | Trend signal |
|---|---|---|---|---|
| unhedged | 34% | $340.50 | +7.34 per $1,000 |  |
| fast_switch | 24% | $237.98 | +5.11 per $1,000 |  |
| carry book | 15% | $151.02 | +4.18 per $1,000 |  |
| spread3 | 14% | $137.46 | +2.77 per $1,000 |  |
| trend_lp | 9% | $92.86 | +2.01 per $1,000 |  |
| lending | 4% | $35.16 | | |
Days: 12-08 -3.13
- 2026-12-08 wallet re-split: unhedged 40%, trend_lp 17%, carry book 15%, fast_switch 14%, spread3 14%; moved $0 (fees $0.00); banked $0.00
- 2026-12-09 wallet re-split: unhedged 34%, fast_switch 24%, carry book 15%, spread3 14%, trend_lp 9%, lending 4%; moved $133 (fees $0.53); banked $0.00

**wallet_signals: $994.44** from $1,000 (-5.56, -5.90/day over 0.9 days); banked $0.00; moving fees so far $1.58. Split = 7-day record x trend signals (pool trading vs 24h pace, story in today's topics).

| Avenue | Share | $ in it | Avg day (last 7) | Trend signal |
|---|---|---|---|---|
| unhedged | 35% | $348.90 | +7.34 per $1,000 | 0.62x: ANT-USDC trading 0.3x its 24h pace, story score 12 |
| carry book | 22% | $220.45 | +4.18 per $1,000 | 0.62x: ANT-USDC trading 0.3x its 24h pace, story score 12 |
| fast_switch | 21% | $204.27 | +5.11 per $1,000 | 0.62x: ANT-USDC trading 0.3x its 24h pace, story score 12 |
| spread3 | 12% | $123.47 | +2.77 per $1,000 | 0.55x: ANT-USDC trading 0.3x its 24h pace, story score 12; SOL-HYPE trading 0.5x its 24h pace; SOL-USDC trading 0.5x its 24h pace |
| trend_lp | 10% | $97.35 | +2.01 per $1,000 | 0.75x: in cash |
| lending | 0% | $0.00 | | |
Days: 12-08 -4.17
- 2026-12-08 15:06 wallet_signals intraday re-split (trend signals): unhedged 28%, carry book 25%, fast_switch 23%, spread3 14%, trend_lp 11%; moved $222 (fees $0.89)
- 2026-12-08 21:42 wallet_signals intraday re-split (trend signals): unhedged 35%, carry book 22%, fast_switch 20%, spread3 12%, trend_lp 10%; moved $73 (fees $0.29)
- 2026-12-09 wallet_signals re-split: unhedged 35%, carry book 22%, fast_switch 20%, spread3 12%, trend_lp 10%; moved $0 (fees $0.00); banked $0.00

One wallet spread across the avenues that are working (owner 12-08): daily re-split, max 40% each, losers 0, rest lending, slices of 5+ points only (0.4% fee per $ moved), half of each day's gain banked.

## LONG-TERM: carry experiments ($1,000 paper each: riskier ways to earn pool fees)

| Variant | Value | Per day | Days at +$1 | Holding |
|---|---|---|---|---|
| spread3 | $1,018.23 | +2.54 | 4/8 | ANT-USDC, SOL-HYPE, SOL-USDC |
| fast_switch | $1,029.67 | +4.14 | 4/8 | ANT-USDC |
| unhedged | $1,058.50 | +8.16 | 2/8 | ANT-USDC (-0.2%, story 12.0/12.0, pool 4h/24h 0.31, SOL 4h/24h 0.53) |
| trend_lp | $1,012.81 | +1.79 | 3/8 | lending |
| unhedged_park | $1,027.00 | +3.77 | 3/8 | ANT-USDC (-0.2%, story 12.0/12.0, pool 4h/24h 0.31, SOL 4h/24h 0.53) |
| unhedged_multi | $999.88 | n/a (<1 day) | 1/2 | SPCX-SOL (-0.2%, story 0/10.0, pool 4h/24h 0.51, SOL 4h/24h 0.53) |

spread3: hedged, best 3 pools. fast_switch: hedged, switches at +15 pts, no safety exit. unhedged: top-fee business pool, price risk kept, -10% exit, takes profit at +3% once the story and trading fade (or locks it if half the gain is given back). trend_lp: unhedged, only pools whose fees are still rising. unhedged_multi (owner 12-08): up to 4 attention pools at once (one per token, >= 50% APR, trading not fading), shares by fee pace (max 50% each); a pool leaves only as a loser (unhedged exits), its cash goes to a new trending pool or the held ones. unhedged_park (owner 12-05): copy of unhedged from 12-05; when it is all cash, the cash follows the paper book with the most gain over 24h (one book a day), out to lending as soon as it gives back any gain (profit lock) or is down 1%.

## LONG-TERM: attention LP (pool fees on trending assets, paper)

Earn pool fees on an asset while attention and volume are high (paper, $1,000 per book). LP value = sqrt(price move) + real pool fees x our share; hedged = LP + short of the asset half on Hyperliquid (real funding). LP books exit to lending when pool fees fall below 3x the lending rate (back in above 5x); BRK.Bx is paired with SOL and has no perp to hedge with.

| Asset | Since | Price | LP | LP + hedge | Spot | Fees earned | Volume/TVL 24h |
|---|---|---|---|---|---|---|---|
| ANT | 12-01 20:00 | $111.97 -> $114.22 | $1,068.36 | $1,051.54 | $1,020.15 | $53.48 / $52.47 (funding $-0.65) | 3.0x |
| BRK.Bx | 12-02 01:00 | $570.37 -> $513.62 | $1,028.89 (out) | no perp | $900.50 | $80.26 / $0.00 (funding $+0.00) | 0.0x |
| ZEC | 12-02 01:00 | $810.04 -> $750.81 | $1,027.30 | $1,059.65 | $926.89 | $67.92 / $66.54 (funding $+0.90) | 3.0x |

## SHORT-TERM: runner book (paper): trending legit coins with organic buying; profits banked and fed to the long-term books

**$871.21** from $1,000: working $818.40, in positions $39.09, **banked in USDC $13.72**, fed into the long-term books so far $120.14, avg $-1.02/day.
Closed trades 24, won 10 (42%), total P&L $+2.24.
Rules: legit coins with organic buy/sell >= 1.15 in 1h and 6h (>= 1 in 24h), price rising this hour, not up >50% in 24h, on >= 2 trending/social/news sources. Exit: -20% stop; half at +25% (stop -> entry), rest at +50%; 72h max. Banked profit feeds the long-term books every 7 days. New buys only in a hot market: SOL $59.55 vs 20-day avg $68.32 (DOWN); memecoins trending in 48h: 0 (none). Now: 8 coins pass the legitimacy checks, 1 with consistent buy pressure.

| Holding | Type | Bought | $ | Why |
|---|---|---|---|---|
| Huss | narrative | 12-09 00:00 | $50 | topic 'huss' |

**Today's topics** (news, Telegram, Google Trends, CoinGecko, X via J7): frank miller (bluesky, gaming news, google news); gamestop (4chan /biz/, apewisdom, hacker news); microsoft (apewisdom, hacker news, news); nvidia (4chan /biz/, apewisdom, gaming news); cloudflare (4chan /biz/, hacker news, news); quantum (4chan /biz/, hacker news, news); trump (4chan /biz/, google news, news); anthropic (4chan /biz/, news, telegram); claude (4chan /biz/, google news, hacker news); batman (gaming news, google news, x trends)

Coins themed on those topics: 174 found, 0 pass the organic / safety checks for new coins. Narrative sleeve: up to 5 x $50, -25% stop, half at +25%, rest at +50%, 24h max.

| Top organic flow now | buy/sell 1h | 6h | 24h | attention |
|---|---|---|---|---|
| ZCAT | 12.30 | 2.90 | 2.07 | 0 |
| Fartcoin | 3.24 | 3.37 | 0.72 | 0 |
| STONK | 2.10 | 0.76 | 0.96 | 1 |
| SI | 1.01 | 1.17 | 1.98 | 1 |
| ANSEM | 1.13 | 0.81 | 0.90 | 2 |
| CATE | 0.64 | 1.01 | 0.67 | 2 |
| CLAUDIA | 0.51 | 0.59 | 1.10 | 2 |
| JUP | 0.96 | 0.13 | 0.93 | 0 |

| Most attention now (any token) | score | news | Telegram | trending lists |
|---|---|---|---|---|
| None | 2 | 0 | 0 | geckoterminal 1h, geckoterminal 6h |
| CLAUDIA | 2 | 0 | 0 | geckoterminal 1h, geckoterminal 6h |
| None | 2 | 0 | 0 | geckoterminal 1h, geckoterminal 6h |
| CATE | 2 | 0 | 0 | geckoterminal 1h, geckoterminal 6h |
| None | 2 | 0 | 0 | geckoterminal 1h, geckoterminal 6h |
| None | 2 | 0 | 0 | geckoterminal 1h, geckoterminal 6h |
| None | 2 | 0 | 0 | geckoterminal 1h, geckoterminal 6h |
| None | 2 | 0 | 0 | geckoterminal 1h, geckoterminal 6h |

Backtest (runner_portfolio.py / runner_regime.py, 16 memecoins, 208 days, $1,000): 10 slots with the hot-market filter +$225 (+$1.08/day, 50 trades); without the filter -$3. Losing stretches happen (May-Aug 2026 lost money with every exit rule).

Last trades: paws second target $+19.78; BNB time limit $+3.99; INFINITE stop-loss $-15.80; Huss time limit $+13.72; JUP time limit $-0.62; QI stop-loss $-12.89

## SHORT-TERM: bad-news shorts (paper, measuring)

**$516.55** from $500 (paper, measuring). Rule: short $100 at 1x when a corroborated trend-finder topic turns negative and names an asset with a perp (crypto or tokenized stock); stop +8% stocks / +12% crypto, target -10%, 72h.
Closed 5, won 3, P&L $+13.02.

- open: xyz:TSLA short since 12-07 12:00 on 'tesla': +3.9%
- open: xyz:SPCX short since 12-07 17:00 on 'spacex': -3.8%
- open: xyz:NVDA short since 12-07 20:00 on 'nvidia': +1.0%
- open: xyz:COIN short since 12-07 23:00 on 'coinbase': +0.8%
- open: xyz:ANT short since 12-08 05:00 on 'anthropic': +1.4%
- BNB on 'binance': target -10%, $+11.27
- BNB on 'binance': target -10%, $+10.35
- xyz:ANT on 'anthropic': 72h limit, $+4.81
- xyz:COIN on 'coinbase': stop +8%, $-8.67
- BTC on 'bitcoin': 72h limit, $-4.74

## SHORT-TERM: pump-short sleeve (paper): short meme perps after a pump starts to fade

**$456.40** from $500 (paper). Rule: after a +50% pump in 72h, short at 1x once it closes 15% below its top; stop +25%, target -50%, 7 days max (short_pumps.py: 99 trades, 68% won, +5.3%/trade, worst -29%).
Closed 2, won 0, P&L $-50.54; banked $0.00.

| Short | Since | Entry | Now | P&L | Funding |
|---|---|---|---|---|---|
| AZTEC | 12-07 12:00 | 0.009812 | 0.008685 | +11.5% | $-4.54 |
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

Data as of 2026-12-07. BTC $47,682, -62% from its all-time high. Backtest (2018, 2020, 2022): this plan paid 22-73% above the exact bottom and turned $1k into $4.5-4.9k two years after it.

| Stage (1/3 each) | Trigger | Now |
|---|---|---|
| 1 Capitulation | MVRV < 1 or funding < -5%/yr (funding fired 10 days before the 2022 bottom; MVRV 5 months early) | MVRV 0.92, funding -5.1%/yr ✅ |
| 2 Inflation clearly falling | CPI down >1 pt over 6 months (fired 1-65 days after each bottom) | CPI 3.7% ❌ |
| 3 Trend turns | BTC back above its 200-day average after 30+ days below | $47,682 vs $70,541 ❌ |

Other context: below the 200-week average ($68,490) ✅ - rare, but in 2022 it fired 5 months early.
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
| RAY | 1.191 | +126% | +69% | -52% | $1.5M | yes | +5.8 |
| JUP | 0.2 | +45% | +45% | -47% | $7.4M | yes | +4.3 |
| MET | 0.1636 | +80% | +47% | -63% | $1.7M | yes | +2.9 |
| PYTH | 0.04076 | +40% | +33% | -56% | - | yes | +2.3 |
| ZEC | 740 | +94% | +10% | -55% | - | yes | +2.2 |
| JitoSOL | 78.09 | +3% | +1% | -51% | $0.3M | no | +2.0 |
| KMNO | 0.01895 | +45% | +27% | -62% | $0.6M | no | +2.0 |
| cbBTC | 4.742e+04 | -18% | +6% | -51% | - | yes | +1.7 |
| PUMP | 0.002326 | +81% | -6% | -64% | $25.7M | yes | +1.6 |
| RENDER | 1.076 | -24% | +25% | -58% | - | yes | +1.0 |
| SOL | 59.11 | +0% | +0% | -60% | - | yes | +0.9 |
| ORCA | 1.046 | +16% | +29% | -67% | $0.7M | no | +0.8 |
| NEET | 0.01974 | -4% | +33% | -61% | - | no | -0.2 |
| WIF | 0.124 | -10% | +2% | -72% | - | yes | -0.7 |
| BONK | 0.001926 | -51% | +11% | -84% | - | yes | -2.2 |
| POPCAT | 0.02395 | -35% | -19% | -78% | - | yes | -2.5 |
| PENGU | 0.003403 | -43% | -26% | -74% | - | yes | -2.5 |
| HNT | 0.1887 | -32% | -42% | -75% | - | yes | -2.8 |
| JTO | 0.1597 | -70% | -37% | -81% | $0.3M | yes | -3.9 |
| FARTCOIN | 0.0603 | -41% | -36% | -87% | - | yes | -4.2 |
| TRUMP | 0.7492 | -51% | -41% | -87% | - | yes | -4.2 |

## Funding-gap hedge

Off (plan.json gap_hedge_capital = 0); the equity below is left over from before the 12-01 restart. Liquidations 0, margin moves 0, switches 0.

### Positions

| Token | Short on | Notional/leg | Opened |
|---|---|---|---|

### Right now: biggest Hyperliquid-vs-Gate gaps (annualized)

| Token | Gap | Lighter | Binance | Bybit | OI | 24h chg | CoinGecko trending | DexScreener boost |
|---|---|---|---|---|---|---|---|---|
| WLD | +53% | -69% | -65% | -107% | $19M | -1.7% | - | - |
| STRK | +29% | -8% | -12% | +3% | $13M | -26.3% | - | - |
| PONS | +29% | +17% | +26% | +11% | $5M | -0.7% | - | - |
| ENA | +20% | +11% | +11% | +11% | $39M | +17.7% | 3 | - |
| TAO | +20% | +11% | -11% | -3% | $10M | -3.4% | - | - |
| HYPE | +14% | +11% | +6% | -6% | $1106M | -0.2% | - | - |
| ADA | +14% | -16% | -45% | -36% | $19M | -1.5% | - | - |
| GRAM | +11% | +11% | -10% | +0% | $7M | -5.3% | - | - |
