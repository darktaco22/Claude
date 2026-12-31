# yield-router: paper crypto trading system (owner's rules and current state)

Read this first; details and evidence for every decision are in RESEARCH.md (dated entries). Everything is PAPER:
no real orders, no wallets, no secrets in commits (the repo is public; ALERT_WEBHOOK_URL and J7 tokens are secrets).
Work on branch claude/exciting-ramanujan-n6kenn; push there only; merge FETCH_HEAD if a push is rejected; never force.

## Owner's rules (from the owner, 12-01)
- The TREND FINDER is the core: it finds what has attention (news, viral memes, social trends, trending waves like AI
  or Trump, calendar themes like Christmas, "coins of the day") and BOTH traders only buy assets tied to it. Never buy
  a coin without a trending-topic link (name stem, acronym, or meaning via theme_linker.py). Perfecting the trend and
  news finder and the coin-to-theme matching is the top priority, every day.
- Coins rarely use exact names: match by meaning (Claudia -> Claude, GTA -> Grand Theft Auto, ALFRED -> Michael Caine),
  spin-offs of the coin of the day (SI Claudia), abbreviations. Generic words (memes, coin, official) never match alone.
- Keep the safety checks (owner likes them): mint/freeze off, creator holds <= 10% of supply (owner 12-02: judge creators
  by supply held, not launch count; launchpad bot wallets show thousands of launches), organic buyers,
  holders, liquidity floors, top-holder caps. Never loosen them to get trades; measure blocked coins in shadows only.
- Speed matters: theme coins move in minutes (CLAUDIA +118% in 15 min). Fast watch every 30 s.
- Real size: long-term $1,000 by weight (weekly $750 deposits until 12-08; owner 12-14: stopped; owner 12-22: "shouldn't have 2000 in its account. Only 1,000": plan.json resize scaled every coin book back to $1,000 by a recorded withdrawal, P['withdrawn'], and the runner book no longer feeds it); short-term $1,000 (owner 12-11: no deposits, reset to $1,000), sizes as % of the
  account. Report P&L net of deposits. Research books ($1,000 paper each) are measurements, not the budget.
- Long-term: only legitimate businesses rotate (tokenized stocks, revenue protocols, major chains:
  rotation_universe.json); memes stay with the short-term trader EXCEPT strong-community coins (NEET, USELESS) that
  hold up vs SOL and keep coming back: accumulate like SOL at support levels once attention returns, hold for the bull.
  Owner 12-02: "add to long-term alongside NEET": STONK (6GmAFSYs..., StonkFun launchpad token, since 08-12) has its
  own $100 book (plan.json, capital_total 1000 -> 1100), same rules as NEET, levels from support_levels. ISHOESPEED is
  short-term only (owner: "only short term for that one"). Coins under 8 days old judge attention on hourly bars.
- Every vehicle is a daily choice (spot, LP, LP+hedge, hedge, USDC lending), like everything else.
- Owner 12-23: "make the most profit possible, have something that takes profit off that everyday, and then saves that profit for the
  support zones to buy." The coin books' reserves (SOL and ZEC included, owner's request) earn the unhedged farm (plan.json
  reserve_vehicle 'unhedged' = carry_variants 'unhedged' hourly return); each UTC day the day's farm gain moves to the book's 'saved'
  pot (USDC lending, never back in the farm); each support-level buy adds saved / levels still open to the normal ladder amount.
  This is the one use of saved profit (the 'banked profit is never re-risked' rule still holds everywhere else). Review 12-30.
- Owner 12-28 (standing order): "I don't want you asking me anymore for should we try test 1, 2, or 3 ... As soon as you come up with something new that we should
  try, I want you to try it ... if it works, it works. Bring that to me." So: test every idea at once, put in what passes, undo what fails, report results,
  NEVER ask whether to try something. Always have research running in the background with several bots (max usage until January 3; after that the light schedule).
  "The most important part of this is becoming profitable and making the most that we can out of $1,000 ... No more, no less": every test is a $1,000 paper book.
  Same day, "All of the 1, 2, 3s that you had earlier, go ahead": (1) test account at most 25% per trade; (2) fast farm research book retired; (3) the coin
  books' reserves: half follow trend_book.py, half USDC lending (plan.json reserve_vehicle 'split', plan_engine.split_return); this replaces the unhedged
  farm of 12-23, the daily sweep into 'saved' for the support levels stays. Bots' brief and queue: research/BRIEF.md and research/QUEUE.md (in the repo since 12-31). Later on 12-28: "We must reach higher profitability. Even if it means taking calculated risk" = the reserves carry 1.5x the trend book (plan.json
  reserve_trend / reserve_lend; back to 0.5x at -30%), and the daily sweep takes only profit above earlier losses. Never more than 3 research bots at once: 8 used up the
  5-hour limit on 12-28 and the trader could not be restarted for 50 minutes. Lab books: one module per strategy in labs/ (see labs/__init__.py), run hourly by tracker.py; scoreboard: `python3 lab_scoreboard.py`.
- Ideas the owner raised to keep testing: buy the dip under the real peak (shadow variants), attention LP (ANT),
  bad-news perp shorts (paper), pump shorts, rotation into trending businesses with safety nets.
- Owner 12-02: "This is paper money. We can take risk to find what works until we find it." Run bold ideas NOW as
  parallel paper books (carry_variants.py, shadows, research books) instead of waiting; the owner can also move the
  main books on request (reserves -> carry book, 12-02). Long-term goal: at least $1/day without losing.
- Owner 12-02, how the long-term trader operates DAILY: flexible and highly complex, constantly watching and analysing,
  deciding from what it finds: farm fees where the attention is (hedged or not), set up longs at support zones and
  sells/shorts at resistance or breakdowns, take profit when attention fades. USDC lending is only for PARKING profits
  until redeploying them compounds best (or when nothing pays). longterm_operator.py is this book; keep extending it.
- Owner 12-02, bearish news: NIO (7SL2VnfYsChvog5oQY9Nmtqu1wceaMiQzWoqoLQpump, "It's over" doom meme) pumps when SOL
  falls (daily corr -0.50, confirmed). Its topic is "SOL falling". live_paper.nio_watch buys it within 30 s of SOL -1% in
  15 min or a new bearish crypto/market topic. Stick to NIO as the SOL-down coin; other coins only when the bearish
  news itself produces a trend-linked coin (normal theme path), no generic "inverse SOL" basket.
- Owner 12-02: long-term stretch goal $50/day ("possible if we keep tracking news efficiently"). Route: catch news
  spikes in legitimate-business pools early with most of the book (BRK.Bx-SOL at the Buffett peak paid ~$18/h per
  $1,000). Attention farm exits on fading TRADING (pool volume leads; news ranking lags: BRK.Bx volume fell 18x while
  Buffett stayed #1), SOL-paired pools get a SOL short (tokenized stocks track the real stock; the risk is SOL), bin range
  re-centred not stopped, 8% loss stop, book profit lock. fast_farm.py tests the same rules every 5 min in live_paper.
- Owner 12-02, rotation: when a new story becomes more popular than the one we farm (e.g. bigger than Buffett), give it
  a vehicle (its pool, else a perp long; spot xStock if neither) and rotate; consistency comes from always being in the
  lead story. Short what we rotated out of if its price falls through our stop level as its story fades
  (longterm_operator.trend_step: lead_story, rotation shorts; a weak pool never replaces a paying one).
- Owner 12-02, low caps: "take more risk on low caps as soon as it sees news. Lower caps' organic volume is dramatically
  different than something above $100k-1M, so keep that in account if the safety is flagging." live_paper LOW tier:
  coins under $1M mcap with a trend link buy on +4% in 5 min (vs +8%), liquidity >= 10% of mcap (min $5k), organic
  judged on their own buying (organic buys 1h >= 2% of mcap, min $1.5k, >= sells, net buyers > 0) instead of Jupiter's
  label. Rug checks stay hard (mint/freeze off, top holders <= 35%, creator <= 50 launches, 5% max price impact).
  Own 3 slots, 4% size, -30% stop, 30 s checks. Short-term lessons (decisions.learn_short: kind x cap x news freshness)
  skip buckets proven losing and size proven winners 1.5x (>= 8 trades, 4 coins, 2 days).
- Owner 12-02, core principle: "It's never luck when we are tracking attention, this is how things work. Whatever has
  the attention receives the volume. Especially in a bear market with not much going on." Evidence: BRK.Bx-SOL trading
  rose ~18x on the Buffett story; the books holding it that hour made +$17 each. So the long-term books rank pools by
  the attention behind them first, get into the lead story's pool as fast as possible (minutes, not the next hourly
  run), and leave when the attention (pool trading vs its 24h pace) moves on. Missing a spike is a finder/speed miss
  to fix, not bad luck.
- Owner 12-02 ("Yes"): the operator's attention farm now runs every 5 minutes inside live_paper
  (fast_farm.run_operator, state live/op_attention.json, started with 70% of the operator's value). The hourly operator
  hands that capital over once (lt_operator.fast_att), counts the book's value, and no longer runs its own attention
  farm; it keeps the hedged farm, zones, trend perps and the profit lock (the 5-min book honours its pause). Keep
  live/op_attention.json committed: the GitHub tracker reads it. live/fast_farm.json stays as the $1,000 research twin.
- Owner 12-22 ('Start idea 1'): fast_farm.run_multi, a $1,000 paper copy of the 5-min farm on the hourly unhedged_multi
  rules (up to 4 pools, shares by fee pace, each sold on its own when its trading fades), every 5 min (live/multi_farm.json,
  book ledger 'multi farm 5m'). If it beats the operator's 5-min farm on green days and $/day over two weeks, the farm takes its rules.
- Owner 12-02: "our trending tracker needs to keep improving... getting faster and having more sources to compare what's
  actually trending vs what is only getting slight noise." trend_pulse.py: new free sources (StockTwits trending,
  Yahoo Finance trending, ApeWisdom mention velocity for stocks and crypto, trends24 X trends, Google News business /
  tech) in the full scan (family 'investors', +3 score for mentions >= 3x in 24h) and a 4-minute pulse in live_paper
  that adds new topics between scans (2+ source families or a 3x mention jump). Every topic gets a state from its own
  history: confirmed / rising / fading / noise (live/topic_history.json); buys record it and learn_short learns which
  states pay before any are blocked. The trend lab should score the pulse: minutes it found topics before the scan.
  Owner 12-02: "don't forget memes, pop culture references, and entertainment": trend_pulse.culture_feeds adds YouTube
  trending (kworb), Spotify US daily chart (kworb), entertainment headlines (Google News Entertainment, TMZ, Variety,
  Deadline, Billboard, Rolling Stone, IGN) and Know Your Meme to the pulse and the full scan (family 'entertainment').
- Owner 12-02: "Judge creators by supply held instead of launch count." The launch-count (serial launcher) check is gone
  from every path (narrative_scan.checks, live_paper fast / low-cap / viral): instead the creator must hold <= 10% of
  supply (live_paper.CREATOR_MAX; narrative presets dev_pct 10 loose / 5 strict; Jupiter devBalancePercentage, missing
  = 0%). Today's three biggest runners (Warren 5,301 launches, SLOP 7,794, Jellykit 2,472) all had creators holding 0%.
  The launch count is still recorded (viral learner: 'creator wallet: mass launcher') so the data can show its effect.
  (This replaces the earlier 1M-view override of the serial-launcher rule; 1M+ views still counts as a viral post.)
- Owner 12-02 ("Yes build the viral watch"): live_paper.viral_watch every 60 s reads the X posts linked by coins climbing
  Jupiter's 5m/1h lists, pump.fun live streams and DexScreener boosts (X field, DexScreener socials, pump.fun
  description); a post >= 1M views or >= 5,000 likes = 'viral X post' buy (kind 'viral', 3 slots, 4%, -25% stop, 12%
  trail) through the normal rug checks (1M+ views waives only the serial-launcher check), still-rising momentum, and
  the short-term lessons. Every find is shadow-traded; a dip-only skip is rechecked after 5 min.
  Owner 12-02: the viral watch is for the SHORT-TERM trader only, alongside the trend watch (fast_watch, narrative scan),
  never a replacement; it adds no topics and the long-term books (operator, 5-min attention farm, experiments) never use it.
  Viral learner (owner 12-02): decisions.learn_viral learns from real viral buys AND every viral find shadow-traded
  (bought or skipped) under the viral rule's own shadow variant, by condition: views tier, post age, coin 1h move,
  market cap, serial launcher waived or not, rising vs dipping at the signal. A proven-losing value skips the buy, each
  proven-winning one sizes x1.25 (max 1.5x), and 'dipping' proven to pay lets the watch buy dips. Posts older than 72h
  are not bought (origin story, not news) but are still shadow-traded so the learner can test that cutoff.
- Owner 12-02: "For every future trending topic you will need to widen its search range like you did with Warren coin and
  Claudia." narrative_scan.scan searches each top topic, its distinctive words ('warren', 'buffett') and model-made
  aliases (theme_linker.aliases: nicknames, characters, products, tickers, puns; cached 24h per topic, top 12 topics,
  6 aliases each: 'warren buffett' -> oracle of omaha, berkshire, brk, omaha; 'claude' -> claudia, opus, sonnet).
  A coin found only through an alias (no topic word in its name) must be confirmed by theme_linker.link before it
  counts (link 'alias: ...'), so generic aliases ('batman', 'wrapped') cannot create false links.
- Owner 12-02: viral watch in SHADOW MODE until it learns (VIRAL['live'] = False; 0/4 real buys, -$44, all late
  entries into coins that had already run). Every find is still shadow-traded under the viral rule; a real buy happens
  only when the viral learner has proven at least one of the find's conditions winning ('favour', >= 8 samples over
  4 coins and 2 days) and none losing. Set live=True only with the owner's OK and evidence.
- Re-buys (owner 12-02, Jellykit's second run +135% after our 15:30 stop-out): live_paper.blocked_rebuy: after a
  STOP-LOSS a coin may be bought again after 2h (each path's own momentum trigger must fire); after any other exit
  (wrong theme / news match, take-profit, time, rug) it stays blocked for 24h. Used by every buy path.
- Owner 12-02 ("Should have bought", Jellykit's second run): a coin with a >= 5M-view linked post that already ran
  (24h >= +150%) and is on a fresh run (1h >= +30%, organic buys >= sells) is bought by the viral watch as a 'second wave'
  even in shadow mode (4%, -20% stop, 12% trail). Coins on a fresh run are re-checked after 30 min (not 6h) and known viral
  coins go first in the 12-a-minute queue.
- Viral watch buys one coin per viral post / per name (12-02: two GROKTIMUS copies linked the same Elon post).
- Owner 12-02: the learners must account for how new or old a coin is. Every short-term buy records coin_age_h (hours
  since its first pool; scan picks' age_h for narrative buys); decisions.age_bucket: under 1h / 1-6h / 6-24h / 1-7 days /
  7-30 days / over 30 days (old coin). learn_short has an 'ages' table (avoid skips, favour sizes 1.5x; >= 8 trades,
  4 coins, 2 days) checked by live_paper.short_lesson; the viral learner has a 'coin age' condition.
- Coin-first news check (12-02, owner pasted FIONA: Fiona the Hippo memorial coin, a story outside our feeds): in the fast
  watch, a safe moving coin with no topic link searches Google News for its own name; >= 3 articles in 72h with every
  name word in the headline (crypto listing / price pages excluded, short or plain-English single names skipped) makes
  it a 'news: <name>' topic. Test: Fiona the Hippo 10, Groktimus 17 (Tesla/SpaceX robot), Spotify Wrapped 87;
  Jellykit, Warren Currency, Pois, Pepe, Bonk, Useless 0.
- Owner 12-02 ("Add both"): (1) trend_pulse.wiki_spikes: yesterday's Wikipedia top-1,000 vs a week earlier; a page with
  >= 20k views that was absent then (or >= 5x) is a 'wikipedia spike' topic (+2, +4 at >= 30x; 12-02: Michael Caine 299x,
  Warren Buffett 47x; Fiona the hippo would have fired 11-19). (2) trend_pulse.events: every 3h Bing News headlines +
  snippets for the top 15 topics plus generic 'upcoming event' searches (celebration of life, premiere, launch, release,
  keynote, verdict) go to the model, which returns dated events in the next 14 days (live/events.json); an event within
  72h boosts its topic (+3) or adds it (score 8), so its coins are linked before the day. Buys record the event date;
  learn_short has an 'events' table (event within 1 day / 2-3 days / none). First finds: Fiona the hippo celebration of
  life 12-05; Anthropic IPO first lockup expiry 12-15 (ANT pools).
- Owner 12-02 ("we've made good money off it today, I just don't want to lose it"; not a short): every pool book
  (carry_variants.step: 5-min farms, experiments, the operator's hourly books) has a daily profit lock: once up >= $5 on
  the day it keeps at least half of its best gain that day, else it sells to cash (recorded) and pauses entries 1h.
  (12-02: the 5-min farm peaked +$19.67 on the ANT spike ~15:25 and gave it all back as ANT fell $111 -> $107.5.)
- Owner 12-02 ("take the 10 we made earlier and put it away, wait for a drop and re-open the LP"): the attention farms
  (LO.ATT_V: operator's 5-min farm, research twin) bank every realized gain (B['banked']: counts in value, earns lending,
  never redeployed; the principal keeps working) and, after a profitable exit (fade, give-back, profit lock; not a
  switch), every pool of that TOKEN waits until its price is 3% below our exit (within 12h) before the LP re-opens; other
  hot pools stay open meanwhile.
- Owner 12-02 ("would be much better if profit was being taken"): the whole long-term trader banks realized profit.
  Trend / rotation / zone positions that close in profit move the gain to O['parked'] (USDC lending); the hedged farm
  banks too (bank=True, swept into parked); the attention farms bank into their own 'banked' pot. Parked profit is no
  longer redeployed (REDEPLOY_PARKED = False). Together with the daily profit lock (pool books, 5-min) and the book
  lock (hourly), gains are taken off the table instead of re-risked.
- Owner 12-02 ("Should have been bought", Warren Currency second wave +212% on the #1 topic): (1) stock tokens (tags
  stocks / prestocks / rwa, 'xStock' names) never take the meme 'leader' slot on a topic (BRK.Bx had 'led' Buffett, so
  Warren was marked a copy); (2) second-wave REAL buys: the leading coin of a top-5 topic that passes every check, is up
  >= 150% in 24h (blocked by the anti-chase filter) and >= 10% in the last hour: kind 'second wave', 2 slots, 4% size,
  -20% stop, 12% trail, 30 s checks; learn_short tracks the kind.
- Owner 12-02 ("should have caught it earlier, it matches the #1 trend and has ran twice... Warren Buffett and that
  narrative aligns with finance and crypto"): theme_linker.narrative_strength scores each top-story coin's own story 0-3
  (3 = the coin IS the thing in the story, e.g. the 'Warren currency' Buffett promised on video, and a money / crypto
  story; 2 = direct play; 1 = loose; cached 24h). live_paper.lead_watch polls the two strongest-narrative coins (>= 2/3)
  of each top-3 story every 60 s (not only via Jupiter top lists or 20-min scans) and buys fresh momentum, first or
  second run: +3% in 5 min or +5% in 1h with net buyers, normal rug checks; kind 'top story', 3 slots, 5% size (x1.5 at
  3/3), -20% stop, 12% trail, 30 s checks; learners track the kind.
  Every other coin that passes all checks on ANY trending topic (up to 15) is on the same 60 s watch (kind 'trend
  watch', normal narrative size): 12-02 funnel showed 477 trend-linked sightings in 6 scans, 10 passing, 7 of them missed
  only because they were not rising at the scan moment (scans ~20 min apart). The size / holder / liquidity checks
  mostly reject untraded copycats (115 coins chased Buffett) and stay.
- Owner 12-02 ("it wouldn't have hit a stop loss if you bought it at the bottom"): DIP ENTRIES for every meme buy path
  (fast, low-cap, narrative, viral, second wave, top story, trend watch): a signal is registered (live_paper.open_pos ->
  S['pending']) and bought only when the price is 20% under its peak since the signal (within 12h), rug checks re-run at the
  fill; exits half at +25%, rest trails 10%, 24h (DIP). Owner 12-02 23:30 ("that's a horrible pnl": real dip buys 1/5,
  -$37.73): stop -30% at 2/3 size (same $ at risk); replay of the 6 real dip buys: -20% stop -30% total, -30% stop +5%,
  35%-under entry -1%, wait-for-bounce -75%. Re-check on the next 20 real dip buys. Evidence (shadow variants on the same signals): buy at
  the signal median -25.7% (n=59); 20% under the peak +11.1% (n=34), with a 10% trail +17.5% (n=36); 10% pullback +10.3%
  (n=43). NIO and runners still buy at once.
- Owner 12-02 ("watch the trending coins on pump.fun, mostly the hot coins"): pump.fun's list API now 404s, so
  narrative_scan.pump_hot (GeckoTerminal pump.fun bonding-curve pools by 24h volume, PumpSwap by volume and trade count,
  pump.fun live streams; cached 5 min) feeds the scan's movers and the 60 s viral watch (first in its queue).
- Evidence before money: a new rule must beat the current one (shadow segments: >= 20 signals, both halves; long-term:
  54 start dates in longterm_allocator.py) before it trades. Be honest about results, including losses and my mistakes.

## Never lose progress (owner 12-03: "make sure none of it is lost in the future")
- Everything that matters is in git on claude/exciting-ramanujan-n6kenn: code, rules (this file), evidence (RESEARCH.md),
  lessons (live/what_worked.md, tracker_data/lessons.json, decision journal), scoreboards. Commit and push after every change.
- The trader's working state (live/live_paper.json: positions, trades, learner data, viral stories; live/shadow.json;
  live/live_paper_log.md; live/theme_links.json) is not in git (changes every 30 s). backup.py writes it atomically and copies it
  gzip-compressed to live/backup/ every hour (committed with live/). A missing or half-written state file is restored from there
  automatically; the trader refuses to start from $1,000 over an unreadable file. By hand: `python3 backup.py restore`.
- A new session: git fetch + merge, `python3 backup.py restore` if live/live_paper.json is missing, then launch
  `python3 live_paper.py` with run_in_background + timeout 7200000 and a Monitor on its output (BUY|SELL|error|RELAUNCH|Traceback).
  Scheduled tasks (bug audit, trend lab, improvement cycle, daily review) live on the account, not in the container.

## Added 12-02 night / 12-03 (finder speed; details in RESEARCH.md)
- pump_stream.py: PumpPortal websocket (new pump.fun launches + graduations, 6h). launch_watch: launches 10-180 min old named after
  a top-10 topic (alias-only names need theme_linker confirmation). runner_sweep (every 10 min): every coin running on GeckoTerminal
  6h trending / pump.fun hot / Jupiter 1h trending is linked (topic stems, viral story memory, news about its name or its X search
  terms, then theme_linker in the background) or logged to live/missed_runners.jsonl. Found ishoespeed (+$9.52), TWIN (+$17.47).
  Lab 12-19 02:03: a sweep link lasts its 6h (keep_h) even after the 15-slot watch drops it (S['sweep_old']; TRD was linked, cut and missed twice).
- Story memory (viral_stories, 24h) links coins to viral posts we already saw. news_hits: one-word names need one shared story
  (another word in >= 30% of headlines). Death words and 'wrapped' are generic in theme_linker.
- Top-story size needs narrative >= 2/3; one coin per name (normalised symbols). Fast farm: no entry on a day-locked day (churn).
- decisions.short_term() runs each scan so the hourly journal sees current short-term trades (12-03: it was 12h stale).
- Runner waves (lab 12-14 14:03): live_paper.RUNNER_WAVES, metas that start from the coins (first: Bitcoin runes / ordinals on Solana).
  >= 3 matching runners in 12h make the wave a linker topic for the runner sweep; add a wave when the missed runners show a new meta.
  Cycle 12-14 21:33: a runner the linker turns down still links to a wave that is on when its own name / site uses the wave's words (wave_member).
  Lab 12-15 02:03: second wave 'Random stranger chat wave' (TwoStrangers and its copies, DAREKATO, NEXT STRANGER; not 'Stranger Things').
  Cycle 12-20 18:33: third wave 'Robot training data wave' (Kin3tiq, Mimic, Sixth Sense Labs: get paid to film your hands for robot models).
  Cycle 12-20 21:33: fourth wave 'Ethereum-on-Solana launchpad wave' (ETHCH, mETH.markets: Ethereum tokens priced in and paired with ETH on Solana).
  Cycle 12-19 03:33: a wave is on with >= 3 matching runners in 24h (was 12h; TwoStrangers +901% was missed with 3 in 13h).
  Lab 12-19 05:03: the sweep's news check also searches a multi-word symbol that is not the name ($TikTok US: name 2 articles, symbol 6); big Solana tickers (wif, bonk, popcat ...) are never topic acronyms.
  Lab 12-19 08:03: live_paper.repeat_name_watch logs pump.fun launches named like a runner of the last 24h (live/repeat_names.jsonl), measurement only; decide a link rule once the copies' hit rate is known (review 12-22).
  Lab 12-20 11:03: it also logs exact full-name copies (exact=True, word '=name'; Latin, kana or CJK): the repeated missed runners (A Horse Everyday x5, Two Hearts x5) have only common words.
  Cycle 12-19 12:33: an outcry name left with one short word ('Justice for Quinn') links on its own harm-word story (live_paper._outcry_story: >= 8 headlines, 5 outlets, one shared word in 75%).
  Lab 12-19 14:03: company legal names (Corporation, Inc, Ltd, Holdings ...) skip the full-name text path and filing / options-chain pages are spam (STARBUCKS false link); NEWS_V 12.
  Audit 12-20 19:48: legal / news-event words (verdict, conviction, arrested ...; theme_linker.EVENT_WORDS) never match alone in a multi-word topic ('Netanyahu Trial' had linked to 'sarkozy appeal verdict').
  Lab 12-20 20:03: news_hits for names under 10 headlines needs the shared story word from >= 2 outlets (NEWS_OUTLETS; 'Honey Badger' linked on one outlet's repeats); NEWS_V 13.
  Lab 12-20 23:03: a prefix stem never matches a common English word that is not the topic's own word (theme_of: 'justin' took 'Justice for ...', 'proto' took '... Protocol', 'mate' would take 'Material'); 27 past links changed, all false.
  Cycle 12-21 00:33: coin profiles name a launch post's REAL author (fxtwitter), not the handle in the coin's link (ROOTBIT's 'x.com/toly/...' was @0xSrMessi's post).
  Lab 12-21 02:03: the Ethereum-launchpad wave also matches ERC-20 launches on Ink ('Launch on Ink with SOL or ETH'; InkLaunch was missed twice while the wave was on).
  Watch 12-21 02:56: fake RWA-style names (COTD_FAKE) never link to a viral post on two shared words (USPR 'United States Power Reserve' had linked to a FEMEN-march post on 'united' + 'states').
  Cycle 12-21 03:33: a fresh launch post quoting an OLD founder post counts at the launch post's age (SOLC 'Solana Classic' quoted @toly's 2025 'solana-classic' post; the 72h rule had dropped it). Old viral / news quotes keep the 72h rule.
  Watch 12-21 04:00: theme_of's plural cut is a final s or e only ('animal' had matched the coin of the day 'anima', 'super' the topic 'supe struggles'); 13 past links changed, all false.
  Lab 12-21 05:03: live/news_links.jsonl logs each sweep news link with the headlines and the coin's own launch post / site (measurement only; 'The Black Swan' linked on a gold-mine story); decide a 'news must be the coin's story' rule from it (review 12-24).
  Cycle 12-21 06:33: fifth wave 'StonkFun launchpad wave' (ZOGE, Moneycoin, Memestonk: coins launched on StonkFun, the launchpad behind the owner's STONK).
  Watch 12-21 07:00: a prefix stem never takes a word that was a trend topic of its own (coin of the day 'quant' had linked every 'Quantum ...' coin, 'fort' Fortnite); 9 past links changed, all false.
  Lab 12-21 08:03: a coin's own story told in Japanese / Korean / Chinese news links through cjk_news_hits (the model names it in that script; SOU 総 +660%: Soja mayor's rescued-kitten 'secretary', 55 Japanese articles, 0 English).
  Cycle 12-21 09:33: repeat-name review: launches copying a runner's name ran +100% 3 of 1,903 times (0.16%); no link rule, the log stays measurement only.
  Watch 12-21 11:01: big Solana tickers (theme_linker.TICKER_WORDS) never become a coin of the day (an Etchy 'POPCAT' +549% had made 'popcat' a leader for 48h).
  Lab 12-21 11:03: coins NAMED in Japanese / Korean / Chinese get the coin-first news check in that script (cjk_name_hits; Nikumaru にくまる: Higashiyama Zoo's baby hippo, 14 headlines; 50 everyday names 0).
  Cycle 12-21 12:33: the sweep skips broken price data (over +1,000,000% in 6h / 1h or a $100B+ cap: FEELSGOOD +7.7e9%, mcap $46.6T, logged 6 times).
  Lab 12-21 14:03: waves are counted before the linker's answers are applied, so the runner that tips a wave on joins it at once (ROBODATA +473% robot wave 13:16, 2HEARTS +653% stranger wave 12-19 had been logged missed).
  Cycle 12-21 15:33: 40 more news outlets count as news accounts (NEWS_X: axios, Daily Mail US, Pubity, Yahoo News, The Block, NYT, WSJ, Fox ...): CI +1,454% (@axios), Justice for Quinn +978% (@Daily_MailUS), Barreleye Fish +155% (@pubity) had been missed.
  Cycle 12-21 18:33: sixth wave 'Solana Classic wave' (SOLC, Classic Cat, perc 'Perpetuals on Solana Classic', Pump Classic: coins on the independent PoH fork with native SOLC; 3 of the 4 had been missed).
  Lab 12-21 20:03: a wave newly added to RUNNER_WAVES seeds itself once from missed_runners.jsonl (its 24h window), so the runners that made it a wave count (the Solana Classic wave had 0 records and never turned on; no hand backfill needed any more).
  Cycle 12-21 21:33: the Solana Classic wave also takes launch posts by @YokaiCapital, the chain's launch account (Pump Classic +104% missed).
  Lab 12-21 23:03: seventh wave 'Classic relaunch wave' (Pepe Classic, dogwifhat classic, Pump Classic copies: old names relaunched as '<name> Classic'; matched on the coin's name only, Ethereum Classic out).
  Cycle 12-23 09:33: eighth wave 'Solana Genesis wave' (SOLG, Genesis Dog, Genesis Cat: coins of solanagenesis.io, which grew out of Solana Classic; 'genesis' alone counts on the name only).
  Cycle 12-23 21:33: a Yahoo-trending stock up 25%+ today is a topic at once ('stock jump', trend_pulse.py), and its ticker links for 72h (GPRO = GoPro). Yahoo's price call takes at most 20 tickers.
  Cycle 12-24 21:33: ninth wave 'AI game-making wave' (Playmint, Loadout, Imagine Game Studio, OOPS: anyone makes a game with AI and launches its coin; matched on game-MAKING words, a plain game coin is out).
  Review 12-25 01:32: a match word of 4 letters or fewer takes a longer word only as word + meme affix (theme_linker.AFFIX); 'Metaplex' had linked to 'meta', 'Doomscrolling' to 'doom'. Others go to the linker.
  Cycle 12-25 09:33: tenth wave 'JellyJelly / Help Somebody wave' (@iqramband's app and giving campaign: JellyTerminal, wobbles, Racct, HELP; bare 'jelly' is out).
  Cycle 12-25 21:33: eleventh wave 'Snowball coins wave' (neuronball, JellyBall, Pulley, Ladder, lock: a coin's own creator fees buy, burn or lock it; bare 'snowball' is out).
  Review 12-26 01:29: twelfth wave 'Bonkit launchpad wave' (Bonk Bat, Stupid Inu, TONIC; the word 'bonkit'); the Genesis wave also takes launchpads that copy Solana's start ('500M at genesis').
  Cycle 12-26 09:33: 13th and 14th groups 'Cuba takeover story' (Cuba / Cuban; 'Mark Cuban' alone is out) and 'Fruit-fly brain trading wave' (FlyWire bots: FMM, FlyTrader); live/runner_words.jsonl logs
  every runner's plain words so an automatic 'three runners share a rare word' rule can be replayed (review 01-02).
  Push refused for a 'secret': check it; a coin address can look like a key. Drop that row from the unpushed commit, never use GitHub's bypass link.
  Cycle 12-26 21:33: 15th group 'DexScreener boycott wave' (free rival chart sites and parodies: Dexless, DexData, Dexfreener). DexScreener's bare name never counts: many coin sites link to it.
  Review 12-27 01:24: 16th group 'Just buy $1 wave' ($1, 1SOL, Believe In $1, One Dollar Pilly): the phrase, or '$1' in the name only, never site text. The fruit-fly group also takes bee copies.
  Cycle 12-27 09:33: 17th group 'New coin launchers and fee machines wave' (Dough, Ladder, Plug, Whale, Pair): coins that are a launch tool or recycle creator fees. The words count only in the coin's own site, description or bio.
  Cycle 12-27 21:33: 18th group 'SatRush mining wave' (minecat, Satoshiba, The Rush Whale, Catoshi Rush, Rushpad): coins paired with RUSH, the Solana game that mines Bitcoin. 'Rush' alone never counts.
  Review 12-28 01:24: 'Looksmaxing / Clavicular wave' added (Looksmax, Clavicular Coin, Quanticular, The Market Mover, Testicular), 'Snowball coins wave' dropped (its coins fall under the fee-machine group), the name 'minecat' counts as SatRush: still 18 groups.
  Cycle 12-22 00:33: a launch post naming pump.fun's company Baton Corporation counts as a pump.fun post (Pilly x3 +2,022 / +1,793 / +1,295% ran on a 1.5k-view 'Baton Corporation registered a trademark ... called Pilly' post).
  Lab 12-22 02:03: @mert (Helius CEO) is a founder account too (LANA +3,412%: a fresh launch post quoting his March 'block explorers will be dead' post was missed).
  Cycle 12-22 03:33: a runner linked only by its own launch post (+300% 6h, $250k-$5M) becomes a no-story linker topic for 48h like an unlinked one (Pilly +10,788% on its Baton post; a second Pilly and 'fun' were missed after it).
- Founder posts (lab 12-14 20:03): live_paper.FOUNDER_X (@a1lon9, @Pumpfun, @toly ...): a runner's launch post by or quoting one is its story at any
  view count (shadow-only 'links @' like viral own posts). HOLY AURA / Pick Your Lane / start calling ran off @a1lon9 posts of 2-12k views.
  Cycle 12-15 00:33: posts by NEWS_X news accounts (@Polymarket, @Kalshi ...) or 1M+ follower accounts count the same way (HOUSE, soluna).

## Owner 12-03: Homma / crowd attention cycle
- "The more we understand what gains attention, the better we understand the demand. Buy the supply and the demand will be in
  our favour." Study of Munehisa Homma: crowd emotion moves in repeating cycles; act early, be wary when everyone already agrees.
- Every buy records topic_age_h; decisions.learn_short 'phases' (birth < 2h / rising 2-6h / crowd 6-24h / late > 1 day).
  Measured only. When a phase reaches >= 8 trades, 4 coins, 2 days and is clearly losing (or winning), propose a crowd-phase
  gate (skip / size up) to the owner with the numbers.
  OWNER 12-03 ("Skip, only fresh and new stories"): live_paper.FRESH / stale_story: no meme buy once its topic is >= 6h old
  (crowd and late phases), checked at the signal and again at the dip fill. NIO exempt (fresh SOL drop is its trigger);
  viral-post buys keep their own 72h post-age rule; unknown topic age is allowed. Every skipped signal is shadow-traded
  (tag stale_story) so the rule keeps being measured.
  OWNER 12-03 ("At the signal has too few trades to count it out ... give it more chances"): fresh-story meme signals
  alternate entries (S['entry_ab']): one buys at the signal, the next waits for the 20%-under-peak dip; feat['entry'];
  decisions.learn_short 'entries' table (from 12-03 14:30). Report it at each cycle; propose the winner to the owner. Ideas queued for shadow tests: exhaustion after three straight strong
  5-min rises; pump shorts after euphoria (already running).

## Owner 12-04: keep these as they are
- "Ok on 6-24": the 6h fresh-story gate (FRESH) is confirmed. Review it once 20 stale_story shadows have finished.
- SOL long-term trading: "Don't change how your trading sol, I like it." Do NOT change the SOL book (hedge, ladder
  levels 67.66/50/40/25.85, reserve) or the operator's support-break SOL shorts unless the owner asks.
- ZEC: "I like zec ... I also like that system you have in place already." Keep the ZEC book as it is (weight 0.15, ladder,
  hedge, ZEC carry experiment). Do not change its weight without the owner's OK.
- Unhedged parking (owner 12-05): when unhedged cashes out, put the cash in "only the book that looks best for that day.
  Compare all the paper books and see which has the most gains", with a profit lock "so the profit only goes up and we
  never lose it once it's gained". Built as the twin carry_variants 'unhedged_park' (cloned from unhedged on 12-05) so
  the original unhedged keeps clean data. One book per day: the most 24h gain among operator, carry book, allocator,
  spread3, fast_switch, trend_lp. Out to lending for the rest of the day when it ends an hour below its best (profit
  lock) or is −1% from where it parked. Compare it with unhedged before changing unhedged itself.
- Real money: on hold until there is more data (see the 12-04 RESEARCH notes). Don't build an executor unless asked.

## 12-23: pool-book results before 12-23 15:00 are overstated (owner asked "what are we missing?")
- Every pool / farm / carry book paid itself the pool's average fees but only the price-swing loss of money spread over ALL prices. Real Meteora
  pools are bunched near the price (median 9x, read on-chain), so the loss is ~9x bigger. bunch.py charges it from 12-23 on; older ledger values are NOT
  rewritten. Do not quote the old 'hedged books green 17/18 days' or 'unhedged +26%' as evidence. Judge a pool by fees / real swing loss, never fees alone:
  over the last 10 days the typical hedged pool made ~$0 a day per $1,000, the best ~$1.
- 12-25: hedged pool books go in only when the lead over lending repays the way in and out in 2 days (carry_book.entry_bar, ~84% a year net) and leave only when
  the 24h pace pays less than lending. The old single 3x-lending line cost $4-7 a day per $1,000 in moves (replay, RESEARCH 12-25). Review 01-01.
- trend_book.py: $1,000 paper, long / short 3-6 week trend of legitimate coins (no memes, SOL, ZEC). Best-tested edge so far; review 01-20.

## Running pieces
- live_paper.py: short-term live paper trader (this session; run_in_background, timeout 7200000; exit 3 = relaunch). It also runs the
  owner's 12-14 test account (test_account.py, live/test_account.json, shown at the top of live_paper_log.md).
  State live/live_paper.json; log live/live_paper_log.md; shadows live/shadow.json + shadow_results.jsonl.
- tracker.py: hourly GitHub Action (workflow on the default branch) -> long-term books (plan_engine.py, plan.json),
  SOL allocator book, attention LP, narrative watch, bad-news and pump shorts, runner post-mortem -> tracker_data/status.md.
- Scheduled tasks (owner 12-22 credit cut, 'Lean'): trend + improvement run twice a day (09:33 and 21:33 UTC: scoreboard
  live/trend_scoreboard.md, one measured fix, keep only if it catches more runners without more false links), bug audit
  once a day (04:48), daily review 01:24 UTC. The 3-hourly trend lab is disabled. No log Monitors: the trader's task exit
  notification covers RELAUNCH (exit 3: relaunch at once) and crashes. Keep replies and tool calls few. Both cycles re-dispatch the hourly
  tracker when GitHub skips it (> 75 min since the last run).
- Self-audit inside live_paper every 15 min (owner 12-02: "leave an automated bug checker going all day"): audit.py,
  each new HIGH/MED logged as an 'audit ...' event, which wakes the session to fix it.
- Bug audit once a day at 04:48 (owner 12-22 credit cut; was every 3h): `python3 audit.py` (read-only money-leak checks on both traders, exit 1 on
  HIGH) plus a code review of the day's changes; fixes are dry-run on a copy of the saved state before committing.
- Decision journal (owner 12-02: "note our most profitable decisions every day so we can determine what will
  consistently bring in money"): every book records each closed holding (carry_variants.record); decisions.py (run by
  the hourly tracker) writes tracker_data/decision_journal.md (today per book, best/worst decisions, open positions,
  consistency by book and by kind of decision) and decision_days.jsonl; the daily review adds live/what_worked.md.
- Learning (owner 12-02: "learn from the data you are accumulating... rotate properly and switch our decisions
  accordingly in the same token"): each entry records its conditions (carry_variants.features: pool pace spike/steady/
  fading, story score); decisions.learn() writes tracker_data/lessons.json from ALL books' closed decisions. Books with
  learn=True (operator attention farm, fast farm) skip entry conditions proven losing (>= 6 decisions, 2 pools, 2 days,
  avg < 0, < 40% won) and pick per token the vehicle (unhedged LP vs LP + SOL short) that did better once each has
  >= 3 decisions. Thin data never changes a decision.
- Key tools: fast_replay.py (replay the fast watch on runners), theme_linker.py, narrative_scan.py, runner_postmortem.py,
  shadow.py (`segments`, `blocked`), blind_test.py (no-tool decision tests), longterm_allocator.py, rotation_backtest.py.
- Owner 12-03 on evergreen themes (Elon, AI, gaming, memes, animals, Toly, Alon, pump.fun): "can pump randomly. It really
  just depends on the attention associated to it. View count, likes, repost, etc." They have no topic age, so the 6h
  fresh-story rule does not apply. TODO (next cycle): record the trigger's engagement (views, likes, reposts, article
  count, post/article age) on every evergreen buy and shadow; learner scores evergreen buys by attention level.
  Measurement only; propose a threshold to the owner when the data shows one.
- Owner 12-03 (GROKAMI +$88.15): "The mix of Elon and AI evergreen mixed with the quantum news today is a perfect recipe for
  attention." Theme stacking: a coin that rides several attention streams at once (evergreen person/wave + today's fresh
  story) draws more buyers. TODO (next lab): record how many topics a coin links to (evergreen and fresh, e.g. Grok = Elon
  + AI) on every buy and shadow, learner table 'stack' (1 / 2 / 3+ themes, with or without a fresh story); propose sizing
  up stacked coins to the owner once the data shows it.

## Owner 12-05: three SOL-crash-day rules approved ("I like all three ideas")
- Unhedged LP books (trend_lp, fast/spread variants, unhedged_park, operator attention farm) take no new SOL-paired pool when SOL is
  down >5% in 24h (carry_variants.SOL_DROP / sol_24h). The original 'unhedged' is exempt to keep its clean data.
- Operator zone trades: new longs only when SOL's 24h change is positive (owner 12-05: "Only long when sol is positive too").
  SOL's own zone trades are exempt (owner: don't change SOL).
- Stricter trend watch (narrative 2/3+) is shadowed only: decisions.learn_short entries split 'strict keeps' / 'strict skips'.
  Backfilled from 12-04: strict would have skipped all 6 trend-watch buys (-$55.42). Propose enforcing once n >= 8 over 2+ days.

## Owner 12-05: flat exits are a TEST, not a rule ("Don't make the rule permanent. Let's just test all these.")
live_paper.FLAT arms (0=off, 1, 2, 4, 8h) rotate across new positions (NIO exempt); decisions.learn_short entries 'flat exit: ...'
scores them. Propose a winner to the owner only with enough trades per arm; shadow variants keep running too.

## Owner 12-05: keep collecting data; a trader learner comes later
"I want to keep this running and collecting data. After enough has been collected I will add a learner for the traders like we
have for the trend finder." Keep the A/B tests (entry signal/dip, flat exits 0/1/2/4/8h, strict trend watch, FRESH shadows,
SOL-crash rules) running unchanged and logging; don't pick winners without the owner. Every closed trade keeps feat (arm tags,
topic age, hold hours, exit reason) and finished shadows keep a thinned price path, so the future learner has its training data.


## Owner 12-05/12-06: "Most rise in the first 2 hrs or after 24hrs" = COIN age
Owner 12-06: it meant the coin's age, not the story's. The late-story test is off: stories 6h+ are skipped again (FRESH late_h=None).
Coin age: the short-term learner (decision_journal 'coin age') already gates on it and currently avoids coins under 6h old
(under 1h: 30 trades -39%; 1-6h: 9 trades, 0 won) and older than 7 days; 6-24h old is the best bucket (+8%). That contradicts
the owner's view; put to the owner 12-06. Owner 12-06 answer: (a) let the data decide ("We just need to find profit"): no coin-age
override; the learner's coin-age verdicts stay in charge.

## Owner 12-06 approvals
1. Entry rules per segment (plan.json flow_chaser.narrative_rules; live_paper.seg_entry_rule; narrative buys only): micro caps
   wait for a 10% pullback from the signal (6h), mid caps buy 20% under the peak since the signal (12h) then trail 10% (cycle 12-14 06:33: the trail
   stopped qualifying; mid now 'buy 20% under the peak, live rule', +3.6 / +1.2 vs live -10.3 / +0.1). Replaces
   the entry A/B for those segments. Remove a rule if shadow.py segments stops qualifying it, and tell the owner.
2. Operator shorts (zone + rotation) only while SOL's 24h change is negative; SOL's own trades unchanged.
3. spread3 gets a bigger share of the long-term money once it has a full week of up days (check at the 12-08 week review;
   only if it is still never down).
4. Unhedged carry experiments (trend_lp, unhedged_park) pause while SOL is down > 5% in 24h: leave SOL-paired pools without a
   SOL short, no new entries. 'unhedged' stays the untouched control (owner 12-04).
5. Operator zone trades PAUSED (owner 12-06 "Pause the operator zone trades"; 11 closed, 3 won, -$50.45). longterm_operator
   ZONE['paused']=True: new setups go to a shadow record (lt_operator.zone_shadow / zone_shadow_closed, 2x, shown in status.md);
   open trades run to their stop/target. Propose resuming only when the shadow record clearly wins.

## Owner 12-08: standing approval, improve on your own
"Yes to all of them. ... I would say yes to any proposition you have... so if you could just keep trying to improve and make it
more profitable automatically it would save us both time. You can still keep a log book of what is changed and I can ask for
updates. But clearly if a change isn't working, you should be able to tweak it yourself as well."
- Decide and apply improvements yourself. Wherever a scheduled task or an older note says "propose to the owner", "don't enforce
  without the owner's OK" or "owner agrees", this approval replaces it: decide on the evidence, apply, log, review.
- Every change goes in CHANGELOG.md (date, what, why with numbers, how it is measured, review date). At the review: keep it, tweak
  it, or revert it, and log the outcome. A change that is not working gets tweaked or reverted without asking.
- Still evidence first: shadows / replays / dry runs before money, and the A/B tests keep running until they can pick a winner
  (now picked by you, logged, instead of waiting for the owner).
- Still fixed (the owner's hard rules, unchanged by this): paper only, real money on hold, never loosen rug/safety checks, only
  trend-linked meme buys and legitimate businesses long-term. Keep SOL trading and the ZEC book as they are ("I like it");
  changing those two needs the owner.
- 12-08 changes applied under this approval: 5-min farms hold 4h before a voluntary switch/rotation and judge payback on the 24h
  fee pace (12-07: 7 switches, -$48.81 on $2.35 fees); operator trend longs + rotation shorts paused; a coin stopped out twice in
  24h is blocked for 24h; 'everything'-type topics need one shared story. spread3's bigger share is decided at the 12-08 week review.
- 12-09 00:45 (under this approval): trend-watch real buys only when a short-term lesson favours them; the rest are shadow-traded
  (tag tw_paused). It lost every day since 12-04 (36 trades -$181) and every shadow variant loses. Resume when its shadows show a
  variant or subset positive in both halves (>= 20 signals). CHANGELOG 12-09 00:45.
- 12-11 12:37: partly resumed: trend-watch signals with the coin up >= +50% in the hour buy for real on the shadow rule 'buy 20% under the
  peak, live rule' (-25 / half +25 / rest +50 / 24h; LEAD tw_c1, tw_rule), past the lesson; FRESH still applies (fresh/unknown stories: n=24,
  +10.2%, halves +4.7 / +15.7). 12-14 review at 20 real trades: -$12.13, shadows +5.6% (n=94, both halves): kept; revert at -$50 net
  real or if the shadows' newer half turns negative; re-review at 40 real trades or 12-18. CHANGELOG 12-11 12:37.

## Owner 12-11: short-term account reset to $1,000, no more deposits
"Stop the 750 weekly deposit, reset shortterm to 1000 so it's easier for me to track. Don't let it interfere with data collected about
losses or gains though. Keep the account at 1000. Would like us to be able to double that account in the future in about a week if
possible. Turning 1000 into 2000. About 1000 every week in profit."
- live_paper R['weekly_deposit'] = 0. At 12-11 16:15 the account (value $1,550.83: working $812.89, banked $608.04, 2 open) was set to
  $1,000 by a recorded WITHDRAWAL of $550.83 (S['resets'], banked -> 0, working = $1,000 minus open positions). S['deposited'] became the
  net deposit ($199.17), so lifetime P&L net of deposits (-$199.17) and the book ledger's daily P&L are unchanged. Trades, shadows and
  learner data are untouched. The log shows 'since the reset' P&L (S['base_t']) and the lifetime line.
- Goal: $1,000 -> $2,000 in about a week (~$1,000 a week of profit). Report progress against it. Sizes stay evidence-based.
- The long-term books' weekly deposits (plan.json) stopped too (owner 12-14, see below).

## Owner 12-14: "Make all improvements you suggested" (yes to the three open questions)
- Long-term weekly deposits stopped: plan.json deposits.weekly = 0 (the 12-08 $750 stays the only one). No deposits anywhere now.
- Slur names: live_paper.SLUR / slur_name: a coin whose name or symbol has a slur is never bought (open_pos and the dip fill) and never
  becomes a coin of the day or no-story linker topic. NIO is exempt as a buy (the owner's coin), not as a topic.
- Test account: test_account.py, a separate $1,000 PAPER account (live/test_account.json) that copies the main trader's REAL buys whose
  setup is PROVEN (real trades or the rule's shadows on safety-passing fresh signals: >= 20 trades over >= 4 days, positive in total and
  in both halves, without its best coin, green on >= half the days; rechecked hourly), at half-Kelly size (10-50% of its value, max 4
  open), selling the same share at the same moment, each fill quoted at its own size (5% max impact). Stops buying under $500. Goal: see
  whether $1,000 -> $2,000 in about a week is possible. The main account is untouched. 12-14: only NIO qualifies (50% size). Review 12-21.
- Owner 12-14 later: "Shorterm trader is not profitable, we must find a way to make it profitable each day." live_paper.GATE: REAL money
  only on setups that clear the same proven bar (test_account.proven / rule_for); every other signal is shadow-traded (tag 'unproven') so
  the data keeps coming, and a setup returns on its own once its record clears the bar (a shadow-proven one trades under the rule that
  proved it; 10 losing real trades after qualifying end it). NIO always trades. The 12-11 trend-watch +50% rule is stopped by it.
  Vault float 40% -> 15%: idle cash earns the hedged vault (green 3/4 days; its books 12/12 and 13/13). Evidence: 12-01..12-14 real
  trades -$240.94, green 6/13; only NIO + vault on the same days ~ +$94, green 9/13. Measure daily P&L / green days; review 12-17, 12-21.

## Owner 12-10: the strategy is bull-market PREPARATION, not a bear strategy
"The whole reason for watching trends is to compare them to past data and trends of previous bull markets. The strategy I want
to build is not a bear market strategy. It is preparation for the bull market strategy. The reason we need positive trades
everyday and keeping profits safe is so we can accumulate and have more profit to compound for the bull market. The bull market
is where we need to significantly up our daily profit limit. Must be smarter. The trends being watched need to be logged and
remembered, any matches to similar conditions of previous bear markets need to be highlighted and treated accordingly."
- cycle_memory.py (hourly tracker, once a day): fingerprints the market (BTC drawdown, 200-day / 200-week averages, MVRV, 30d
  Fear & Greed, 30/90d returns, stablecoin growth, Wikipedia attention, funding, days since halving), finds the closest days of
  EARLIER cycles (2014-2025) and what BTC/SOL did next, names today's phase (capitulation / bear / correction / recovery / bull /
  euphoria) and its PLAYBOOK, and highlights matches with earlier bear markets. tracker_data/cycle_report.md (top of status.md),
  tracker_data/cycle_days.jsonl (one row a day, never deleted).
- Trend memory: tracker_data/trend_memory.jsonl, the day's 120 strongest topics (rank, hours, sources, linked coins, narrative
  family, market phase that day), from 2026-11-30, never deleted. cycle_memory.trend_recall(topics) finds earlier days a topic ran.
- Playbook (bear -> bull): capitulation = ACCUMULATE + PROTECT (positive every day, bank profit, staged buys at supports, hedges);
  bear = DEFEND; recovery = SCALE IN (release hedges in stages, banked profit into core, up to 1.5x, sizes 1.5x); bull = COMPOUND
  (unhedged core 1x, runners run, 2x meme sizes, carry and fees); euphoria = HARVEST. Targets below (12-10, raised). Phase changes are alerted. SOL / ZEC books
  keep the owner's rules; anything that changes them needs the owner.
- Owner 12-10 "They should be higher": daily targets are a SHARE of the whole real book (cycle_memory.TARGET_PCT: capitulation
  0.10%, bear/correction 0.05%, recovery 0.40%, bull 0.50%, euphoria 1%; $1 floor), shown in the cycle report as $ today / in 3 /
  in 6 months of $1,500 weekly deposits (12-10: recovery $14 / $92 / $170, bull $18 / $115 / $213, euphoria $35 / $230 / $425).
- Evidence (RESEARCH 12-10 03:16, strategy_book.py, narrative_memory.py): core spot only over BOTH the 50- and 200-day averages
  (the owner's SOL rule wins again on SOL); hedge / lend in bears (that is where the whole-history edge comes from); 1.5x only in
  recovery, never in 'bull' (it includes the top); the bull's extra money is funding carry (~16%/yr to shorts, 35-40% in
  euphoria), LP fees on 1.4-2.6x volume and the meme trader's sizes. Narratives: BTC leads after a low, the alt window is the
  second recovery leg (every family up 2023-10..2024-02, mostly in its first 30 days), AI held up in bears, privacy led 2025.
  Bull-start checklist (8 signals; 12-10: 1/8) in the cycle report.
- 12-10 tools: book_ledger.py (every book's value every hour since 11-30, green days, choosing-rule test; tracker hourly,
  top of status.md; `python3 book_ledger.py backfill` rebuilds from git), edge_map.py (short-term setups judged by green days;
  live/edge_map.md; run it in the improvement cycle). Vault: wallet_book 'vault' (2 hedged books with the most green days) holds
  the short-term trader's idle cash above a 40% float (live_paper.VAULT, guard -0.3% day / 1% under peak -> lending 24h); banked
  profit stays in lending. Review 12-13. 12-25: the vault keeps a hedged book while it still qualifies (daily moves had cost $22 on $13 of profit).
- Forward strategy books (12-10, playbook_book.py, hourly tracker): BTC and SOL x 'cycle + trend' / 'trend 1.5x' / 'hold',
  $1,000 paper each, the backtest's own rules and inputs; in the book ledger. Review 12-17.
- Setup miner (RESEARCH 12-10 04:24): no short-term condition holds up out of sample yet (best -$6 vs -$1,107 for every signal);
  re-run at 20+ days of shadows (12-20).
- Next: match today's topics to the families that led past recoveries (narrative_memory.TOPIC_FAMILIES).
