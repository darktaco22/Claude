# Paper plan tracker (no real money)

Updated 2026-12-09 17:00 UTC. Settings: plan.json.

## LONG-TERM: coin books

**Total $1,992.38** from $1,970 (7 coin books by weight, incl. $750 weekly deposits), avg **$+2.84/day** over 7.8 days. Lending rate 3.48%. Reversal stages fired: 1/3 (cap 2026-12-04).

| Coin | Value | vs bought at start | Price (start) | Holdings | Reserve | Ladder levels (filled ✓) |
|---|---|---|---|---|---|---|
| SOL | $721.08 | $605.82 | $61.92 ($73.30) | 2.844 hedged 67%; 1.016 unhedged (cost $61) | $422.36 | ✓67.66, 50.00 (-19%), 40.00 (-35%), 25.85 (-58%) |
| NEET | $289.12 | $257.77 | $0.02119 ($0.02299) | 2729 unhedged (cost $53) | $231.28 | ✓0.0217, 0.01756 (-17%), 0.01092* (-48%) |
| ZEC | $271.12 | $249.32 | $757.90 ($850.15) | 0.07551 hedged 67%; 0.02806 unhedged (cost $23) | $169.45 | ✓773.10, 536.88 (-29%), 480.51 (-37%) |
| USELESS | $198.24 | $163.57 | $0.08043 ($0.09449) | 474.7 unhedged (cost $35) | $160.06 | ✓0.08348, 0.06273 (-22%), 0.04488* (-44%) |
| PUMP | $192.02 | $160.59 | $0.002457 ($0.00294) | 1.808e+04 hedged 67%; 6540 unhedged (cost $15) | $118.81 | ✓0.002613, 0.001883 (-23%), 0.001671 (-32%) |
| JUP | $189.31 | $156.76 | $0.1988 ($0.2437) | 209.7 hedged 67%; 77.53 unhedged (cost $15) | $118.81 | ✓0.2048, 0.1662 (-16%), 0.1371 (-31%) |
| STONK | $131.50 | $116.74 | $0.06081 ($0.06103) | 772.2 unhedged (cost $35) | $84.55 | ✓0.0534*, 0.04272* (-30%), 0.02899* (-52%) |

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

**$1,029.78** from $1,000 (paper, started 2026-12-01); the live SOL book is $721.08. Now: spot 35%, hedge 39%, lend 26%.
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

Coins like NEET: 9+ months old, 2+ comebacks of +100% off a 30-day low, real volume on 80%+ of days, holding up vs SOL (180 days no worse than -25%). Bought only when SOL/BTC or the coin reaches a support level AND attention returns. Checked 0 candidates on 2026-12-09.

| Coin | Age | Market cap | Holders (30d) | Comebacks | vs SOL 90d / 180d / since launch | Worst drop vs SOL's (180d) | Attention now |
|---|---|---|---|---|---|---|---|

## LONG-TERM: operator (farms fees where the attention is, trades support/resistance zones, lends only parked profit; paper)

**$869.48** from $1,000 (-130.52, -17.02/day; target +$1/day, stretch +$50/day). Parked profit $16.39; idle cash $0.00.

- Attention farm (every 5 min in the live trader): $660.44 from $694.19 (-33.75) in SPCX-SOL + SOL short (+1.4%)
- Fee farm (hedged): $85.30 in ANT-USDC (+2.8%), ANT-SOL (+0.2%)
- Zone trades: short SOL 65.208 -> 61.823 (stop 69.4465, target 49.854): broke support 69.088 (held a day ago)
- Lead story: 'hyperliquid' (score 16) -> pool SOL-HYPE
- Trend longs and rotation shorts PAUSED (owner 12-08); open ones run to their stop/target
- Trend / rotation positions: none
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
| 2026-12-09 | $-6.05 | no |

## LONG-TERM: carry book ($1/day target without price risk: best hedged pool or lending, paper)

**$1,039.64** from $1,000 (+39.64 over 7.7 days, +5.17/day; target +$1.00/day, never down). Now: ANT-USDC LP + hedge (fees $29.84, funding $-0.13, expected 429% APR).
Rule: hold the market-neutral pool (fees + funding - hedging loss) that pays most among legitimate-business pools with a perp hedge, else USDC lending; switch at +30 points APR (out of a held pool: repaid within 2 days and the same leader 2 hours running); safety exit at -0.5%.

| Day | P&L | Target met |
|---|---|---|
| 2026-12-03 | $-1.43 | no |
| 2026-12-04 | $+17.53 | yes |
| 2026-12-05 | $-11.16 | no |
| 2026-12-06 | $+1.35 | yes |
| 2026-12-07 | $+6.23 | yes |
| 2026-12-08 | $+13.08 | yes |
| 2026-12-09 | $+8.06 | yes |

Best candidates now:

| Pool | Expected net APR | Fees | Funding | Hedging loss | TVL |
|---|---|---|---|---|---|
| ANT-SOL | 140% | 181% | -22% | -18% | $303,642 |
| ANT-USDC | 126% | 153% | -14% | -12% | $430,292 |
| SOL-USDC | 124% | 144% | -8% | -10% | $2,556,349 |
| SOL-HYPE | 113% | 134% | -14% | -5% | $474,133 |
| ZEC-USDC | 101% | 134% | -5% | -26% | $382,274 |

## LONG-TERM: wallet ($1,000 spread daily across the avenues that are working; paper)

**wallet: $1,009.09** from $1,000 (+9.09, +6.15/day over 1.5 days); banked $0.00; moving fees so far $0.53. Split = 7-day record only (control).

| Avenue | Share | $ in it | Avg day (last 7) | Trend signal |
|---|---|---|---|---|
| unhedged | 35% | $349.82 | +7.34 per $1,000 |  |
| fast_switch | 24% | $239.25 | +5.11 per $1,000 |  |
| carry book | 15% | $152.06 | +4.18 per $1,000 |  |
| spread3 | 14% | $137.69 | +2.77 per $1,000 |  |
| trend_lp | 9% | $95.11 | +2.01 per $1,000 |  |
| lending | 3% | $35.16 | | |
Days: 12-08 -3.13
- 2026-12-08 wallet re-split: unhedged 40%, trend_lp 17%, carry book 15%, fast_switch 14%, spread3 14%; moved $0 (fees $0.00); banked $0.00
- 2026-12-09 wallet re-split: unhedged 34%, fast_switch 24%, carry book 15%, spread3 14%, trend_lp 9%, lending 4%; moved $133 (fees $0.53); banked $0.00

**wallet_signals: $1,007.28** from $1,000 (+7.28, +4.93/day over 1.5 days); banked $0.00; moving fees so far $2.42. Split = 7-day record x trend signals (pool trading vs 24h pace, story in today's topics).

| Avenue | Share | $ in it | Avg day (last 7) | Trend signal |
|---|---|---|---|---|
| unhedged | 32% | $320.47 | +7.34 per $1,000 | 2.50x: ANT-USDC trading 2.7x its 24h pace, story score 16 |
| carry book | 20% | $198.45 | +4.18 per $1,000 | 2.50x: ANT-USDC trading 2.7x its 24h pace, story score 16 |
| fast_switch | 18% | $183.60 | +5.11 per $1,000 | 2.50x: ANT-USDC trading 2.7x its 24h pace, story score 16 |
| spread3 | 11% | $110.57 | +2.77 per $1,000 | 2.32x: ANT-USDC trading 2.7x its 24h pace, story score 16; SOL-HYPE trading 1.6x its 24h pace, story score 16; ANT-SOL trading 2.4x its 24h pace, story score 16 |
| trend_lp | 8% | $79.30 | +2.01 per $1,000 | 2.50x: ANT-USDC trading 2.7x its 24h pace, story score 16 |
| lending | 11% | $114.91 | | |
Days: 12-08 -4.17
- 2026-12-09 wallet_signals re-split: unhedged 35%, carry book 22%, fast_switch 20%, spread3 12%, trend_lp 10%; moved $0 (fees $0.00); banked $0.00
- 2026-12-09 14:15 wallet_signals intraday re-split (trend signals): unhedged 31%, carry book 20%, trend_lp 19%, fast_switch 18%, spread3 11%; moved $95 (fees $0.38)
- 2026-12-09 15:29 wallet_signals intraday re-split (trend signals): unhedged 32%, carry book 20%, fast_switch 18%, lending 11%, spread3 11%, trend_lp 8%; moved $115 (fees $0.46)

One wallet spread across the avenues that are working (owner 12-08): daily re-split, max 40% each, losers 0, rest lending, slices of 5+ points only (0.4% fee per $ moved), half of each day's gain banked.

## LONG-TERM: carry experiments ($1,000 paper each: riskier ways to earn pool fees)

| Variant | Value | Per day | Days at +$1 | Holding |
|---|---|---|---|---|
| spread3 | $1,019.92 | +2.60 | 5/8 | ANT-USDC, SOL-HYPE, ANT-SOL |
| fast_switch | $1,035.15 | +4.59 | 5/8 | ANT-USDC |
| unhedged | $1,087.47 | +11.41 | 3/8 | ANT-USDC (+2.5%, story 16.5/16.5, pool 4h/24h 2.67, SOL 4h/24h 1.08) |
| trend_lp | $1,037.31 | +4.87 | 4/8 | ANT-USDC (+0.3%, story 16.5/16.5, pool 4h/24h 2.67, SOL 4h/24h 1.08) |
| unhedged_park | $1,055.11 | +7.19 | 4/8 | ANT-USDC (+2.5%, story 16.5/16.5, pool 4h/24h 2.67, SOL 4h/24h 1.08) |
| unhedged_multi | $1,023.88 | +20.47 | 2/2 | SPCX-SOL (+3.5%, story 11.0/16.5, pool 4h/24h 2.2, SOL 4h/24h 1.08), ZEC-USDC (-0.6%, story 0/16.0, pool 4h/24h 1.18, SOL 4h/24h 1.08), ANT-SOL (+2.0%, story 16.5/16.5, pool 4h/24h 2.42, SOL 4h/24h 1.08) |

spread3: hedged, best 3 pools. fast_switch: hedged, switches at +15 pts, no safety exit. unhedged: top-fee business pool, price risk kept, -10% exit, takes profit at +3% once the story and trading fade (or locks it if half the gain is given back). trend_lp: unhedged, only pools whose fees are still rising. unhedged_multi (owner 12-08): up to 4 attention pools at once (one per token, >= 50% APR, trading not fading), shares by fee pace (max 50% each); a pool leaves only as a loser (unhedged exits), its cash goes to a new trending pool or the held ones. unhedged_park (owner 12-05): copy of unhedged from 12-05; when it is all cash, the cash follows the paper book with the most gain over 24h (one book a day), out to lending as soon as it gives back any gain (profit lock) or is down 1%.

## LONG-TERM: attention LP (pool fees on trending assets, paper)

Earn pool fees on an asset while attention and volume are high (paper, $1,000 per book). LP value = sqrt(price move) + real pool fees x our share; hedged = LP + short of the asset half on Hyperliquid (real funding). LP books exit to lending when pool fees fall below 3x the lending rate (back in above 5x); BRK.Bx is paired with SOL and has no perp to hedge with.

| Asset | Since | Price | LP | LP + hedge | Spot | Fees earned | Volume/TVL 24h |
|---|---|---|---|---|---|---|---|
| ANT | 12-01 20:00 | $111.97 -> $119.47 | $1,095.22 | $1,053.69 | $1,066.99 | $56.08 / $54.99 (funding $-0.73) | 2.2x |
| BRK.Bx | 12-02 01:00 | $570.37 -> $533.94 | $1,028.94 (out) | no perp | $936.12 | $80.26 / $0.00 (funding $+0.00) | 0.0x |
| ZEC | 12-02 01:00 | $810.04 -> $756.84 | $1,033.30 | $1,061.90 | $934.32 | $69.82 / $68.49 (funding $+0.91) | 2.0x |

## SHORT-TERM: runner book (paper): trending legit coins with organic buying; profits banked and fed to the long-term books

**$890.30** from $1,000: working $843.40, in positions $26.76, **banked in USDC $20.14**, fed into the long-term books so far $120.14, avg $+1.16/day.
Closed trades 24, won 10 (42%), total P&L $+2.24.
Rules: legit coins with organic buy/sell >= 1.15 in 1h and 6h (>= 1 in 24h), price rising this hour, not up >50% in 24h, on >= 2 trending/social/news sources. Exit: -20% stop; half at +25% (stop -> entry), rest at +50%; 72h max. Banked profit feeds the long-term books every 7 days. New buys only in a hot market: SOL $62.00 vs 20-day avg $67.94 (DOWN); memecoins trending in 48h: 0 (none). Now: 21 coins pass the legitimacy checks, 5 with consistent buy pressure.

| Holding | Type | Bought | $ | Why |
|---|---|---|---|---|
| Huss | narrative | 12-09 00:00 | $25 | topic 'huss' |

**Today's topics** (news, Telegram, Google Trends, CoinGecko, X via J7): cloudflare (4chan /biz/, apewisdom, hacker news); hyperliquid (coingecko, coinmarketcap search, news); anthropic (4chan /biz/, gaming news, hacker news); claude (4chan /biz/, gaming news, hacker news); gamestop (4chan /biz/, apewisdom, gaming news); frank miller (bluesky, gaming news, wikipedia); google (4chan /biz/, gaming news, news); nvidia (apewisdom, gaming news, google news); quantum (4chan /biz/, hacker news, news); starknet (coingecko, news, telegram)

Coins themed on those topics: 181 found, 1 pass the organic / safety checks for new coins: QI ('quantum', 1478h old, 9775 holders, buy/sell 1.14) Narrative sleeve: up to 5 x $50, -25% stop, half at +25%, rest at +50%, 24h max.

| Top organic flow now | buy/sell 1h | 6h | 24h | attention |
|---|---|---|---|---|
| neet | 2.05 | 12.75 | 3.33 | 0 |
| arc | 3.40 | 2.10 | 2.04 | 1 |
| ANSEM | 1.80 | 3.77 | 1.49 | 3 |
| KMNO | 2.16 | 1.41 | 1.36 | 1 |
| MET | 1.73 | 1.74 | 1.64 | 0 |
| CLAUDIA | 1.80 | 1.05 | 1.46 | 2 |
| STONK | 1.13 | 2.01 | 1.58 | 2 |
| ZCAT | 1.16 | 0.99 | 1.94 | 0 |

| Most attention now (any token) | score | news | Telegram | trending lists |
|---|---|---|---|---|
| ANSEM | 3 | 0 | 2 | geckoterminal 1h |
| STONK | 2 | 0 | 0 | geckoterminal 1h, geckoterminal 6h |
| None | 2 | 0 | 0 | geckoterminal 1h, geckoterminal 6h |
| None | 2 | 0 | 0 | geckoterminal 1h, geckoterminal 6h |
| None | 2 | 0 | 0 | geckoterminal 1h, geckoterminal 6h |
| CLAUDIA | 2 | 0 | 0 | geckoterminal 1h, geckoterminal 6h |
| None | 2 | 0 | 0 | geckoterminal 1h, geckoterminal 6h |
| KMNO | 1 | 0 | 0 | geckoterminal 1h |

Backtest (runner_portfolio.py / runner_regime.py, 16 memecoins, 208 days, $1,000): 10 slots with the hot-market filter +$225 (+$1.08/day, 50 trades); without the filter -$3. Losing stretches happen (May-Aug 2026 lost money with every exit rule).

Last trades: paws second target $+19.78; BNB time limit $+3.99; INFINITE stop-loss $-15.80; Huss time limit $+13.72; JUP time limit $-0.62; QI stop-loss $-12.89

## SHORT-TERM: bad-news shorts (paper, measuring)

**$497.43** from $500 (paper, measuring). Rule: short $100 at 1x when a corroborated trend-finder topic turns negative and names an asset with a perp (crypto or tokenized stock); stop +8% stocks / +12% crypto, target -10%, 72h.
Closed 6, won 3, P&L $+1.42.

- open: xyz:TSLA short since 12-07 12:00 on 'tesla': +4.6%
- open: xyz:SPCX short since 12-07 17:00 on 'spacex': -6.7%
- open: xyz:NVDA short since 12-07 20:00 on 'nvidia': -1.8%
- open: xyz:ANT short since 12-08 05:00 on 'anthropic': -2.5%
- open: xyz:GME short since 12-09 15:00 on 'gamestop': +2.3%
- BNB on 'binance': target -10%, $+11.27
- BNB on 'binance': target -10%, $+10.35
- xyz:ANT on 'anthropic': 72h limit, $+4.81
- xyz:COIN on 'coinbase': stop +8%, $-8.67
- BTC on 'bitcoin': 72h limit, $-4.74
- xyz:COIN on 'coinbase': stop +8%, $-11.60

## SHORT-TERM: pump-short sleeve (paper): short meme perps after a pump starts to fade

**$457.63** from $500 (paper). Rule: after a +50% pump in 72h, short at 1x once it closes 15% below its top; stop +25%, target -50%, 7 days max (short_pumps.py: 99 trades, 68% won, +5.3%/trade, worst -29%).
Closed 2, won 0, P&L $-50.54; banked $0.00.

| Short | Since | Entry | Now | P&L | Funding |
|---|---|---|---|---|---|
| AZTEC | 12-07 12:00 | 0.009812 | 0.008543 | +12.9% | $-4.76 |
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
| PONS | +101% | +11% | +11% | +11% | $7M | +17.5% | 15 | - |
| ALGO | +82% | -49% | -53% | -24% | $4M | -8.6% | - | - |
| USELESS | +67% | +11% | +11% | +11% | $3M | -1.6% | - | - |
| WLD | +47% | -118% | -46% | -51% | $21M | +1.1% | - | - |
| WLFI | +47% | +11% | -113% | -45% | $6M | +6.9% | - | - |
| CRV | +42% | +11% | -6% | -27% | $3M | +1.4% | - | - |
| TAO | +38% | +11% | -15% | -20% | $12M | -1.2% | 9 | - |
| CC | +36% | +11% | -6% | -28% | $3M | +6.4% | - | - |
