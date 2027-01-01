# Brief for research bots (rebuilt 2026-12-31 04:29 UTC from this session's record and RESEARCH.md; the original was lost with the old machine on 12-29)

Lives in the repo so that a new machine cannot wipe it. Scripts and plans belong in research/<question>/; downloaded data stays in the session's scratchpad (never in the repo).

## Goal
The most profit from one $1,000 paper account: no deposits, no more, no less. At least $1 a day per $1,000. An INDEPENDENT new source of profit (link under 0.3 with the trend rule and the five-part mix) is worth more than any re-weighting.

## Hard rules
- Paper research only: no orders, wallets, keys, sign-ups or captchas. The repo is public: no secrets, no wallet lists, no personal details; none of them in a request either (client name: research-client/1.0).
- Never detach a process. Long jobs: run_in_background, timeout 7200000; on exit 3 run the same command again. At most 1-2 cores and 3 GB of disk per question. Never touch live_paper.py, tracker.py or a process you did not start. Bots make no git writes.
- A site that refuses, limits or asks for contact details: wait or stop using it, never work around it.
- Sources that work: data.binance.vision (list: s3-ap-northeast-1.amazonaws.com/data.binance.vision?delimiter=/&prefix=..), Coinbase Exchange candles (3 calls a second), Upbit candles (5 a second), OKX, Deribit, Lighter, Hyperliquid info
  (1,200 weight a minute SHARED with the live trader: stay under 300, wait 65 s after a 429), Polymarket gamma / clob / data-api v2 (2.5 s apart), Kalshi public, Hugging Face public sets, yields / coins / stablecoins.llama.fi, Cboe futures files, FRED csv (HTTP/1.1),
  ProShares' public NAV file, Ken French's data library, Iowa State METAR, aviationweather.gov, hn.algolia, YouTube oEmbed, Google News RSS.
- Not used: DexScreener, Reddit, 9GAG, GMGN, Twitch, Kick, TikTok, Instagram, pump.fun's site, fapi.binance.com, Bybit, Yahoo, sec.gov, NOAA MADIS, DefiLlama token unlocks (paid).

## How an edge is proven here
1. PLAN.txt before any return is seen: data, sample, signals, holding times, number of variants (10 at most), pass mark.
2. Design years fix the sign and pick ONE variant. The kept years are read once, for that variant only. Say how many variants were tried.
3. Costs 0.045% fee + 0.05% slippage a side, real funding, trade one hour after the signal. Errors by day (all coins on one day are one observation).
4. Pass: kept years above 1.0 return per risk after costs, more than half of the months up, still above 0.7 with one more hour of delay, not carried by three names or two months, link under 0.3 with the trend rule and the mix.
5. Lists of today know the future: choose names only by what was known on the date; include delisted ones; count what is missing.
6. Results that assume first place in a queue, or a fill nobody proved, are worthless. Winners of a pair rule close first: judge books by value, not by closed trades.
7. If it passes: a lab module in the shape of labs/ (NAME, EVERY, TEXT, decide(B, M, now); standard library only), tested on a throwaway state, then live as a $1,000 paper book. Report results only, in plain words.

## Known results: read before starting (RESEARCH.md, headings from 12-28 on; search the topic there first)
- Works in tests and runs on paper: coin trend rule (24 coins, 21/28/35/42 days; confirmed 12-31 on 2018 to mid 2020, years it never saw: 1.26 per risk; but only +$0.25 a day per $1,000 since 2022), chip and cloud pairs, pairs that pick themselves, strong against weak stocks (pauses over New Year), slow trend on whole markets, against the crowd (weak), HLP vault (small).
- Size: about 25% total yearly swing is the most for an all in one account; trend at 1.5x is the most to run.
- No: low volatility, biggest up day, skew, size, close pairs, volume shocks, open interest, group trend, near the 365-day high, alts against BTC, growing fees; buying runners after launch; attention and Wikipedia views on liquid coins; public vaults;
  funding gaps between exchanges; selling options (hedged or not); option prices as a size switch; stock-index calendar effects; month-end rebalancing (near miss); weekend moves; insiders, short interest, issuance, quarterly reports; nights against days; leveraged-fund flows;
  stablecoin supply; the dollar or interest rates as a switch; crypto stocks trailing Bitcoin; ranking coins by recent character; pair rule on whole markets; price gaps and volume shares between Coinbase, Upbit and Binance (a rule with 1.46 to 2024 made -2.08 since: always keep years back); shorting coins after a new Upbit / Coinbase / Binance market (68% won, but t 0.8 on kept listings, funding and one -136%); breadth or fast turns as a size switch for the trend book; daily flows of the US Bitcoin funds (they follow the price); shorting young coins against old ones (0.86 to 2024, -0.30 since: squeezes); the trend rule on 60 or 100 coins instead of 30; shorting OR buying coins after a +50% or +100% spike; betting against the worst Hyperliquid accounts (they lose to fees, not to bad picks); copying slow, good Hyperliquid accounts (their record was a rising market); buying dollar coins under a dollar (wins, but about $5 a year); fixed hours of the day (costs eat it, and the pattern changed after 2022); an earlier brake on the trend rule (sells the low), more size after its falls (near miss); calm against wild US stocks (0.31 on kept years, 0.07 since 2016); stock tokens on Solana against their perps (gaps of 0.2%, costs of 0.9%); the same stock on two Hyperliquid markets, xyz and io (funding gaps last hours); ranking coins by a learned mix of 19 price and volume signals (nothing even before costs); shorting names with bad headlines (the fall comes before the headline); adding the slow market trend to the coin trend cash (0.2 per risk since 2018, deeper drops); leaving out the side that pays high funding in the trend rule (gone in the kept years).
- Prediction markets: whole sets under their payout (0 of 949), favourites, forecasts, live station readings, waiting bids on Kalshi, following skilled Polymarket wallets: all no (whoever waits gets the worse half; skill is gone after one second). Only 'all prices' runs on, judged 02-27.
