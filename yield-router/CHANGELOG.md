# Change log (owner 12-08: "keep a log book of what is changed and I can ask for updates")

Each change: what, why (evidence), how it is measured, review date, outcome. Newest first. Paper only.

| Date (UTC) | Change | Why (evidence) | Measured by | Review | Outcome |
|---|---|---|---|---|---|
| 12-08 05:40 | 5-min farms (fast farm, operator attention 5m): no voluntary switch or rotation before 4h in a pool; payback judged on the new pool's 24h fee pace too (carry_variants.step, fast_farm.run_operator, LO.ATT_V min_hold_h=4) | 12-07 fast farm: 7 switches in 11h, held 20 min-3h, -$48.81 on $2.35 fees; op 5m similar (-$39.48 day). Spike-hour fee paces never lasted. Stops / fades / profit locks unchanged | daily $ of both farms (decision_days.jsonl), number of switches/day, fees per hold | 12-11 | pending |
| 12-08 05:40 | Operator trend longs and rotation shorts paused (LO.TREND paused=True; open ones run to stop/target) | operator -$119 since 12-01 (-$19/day); zones already paused 12-06 | operator $/day vs before | 12-12 | pending |
| 12-08 05:40 | Short-term: two stop-losses on one coin within 24h block it for 24h (live_paper.blocked_rebuy) | BRO bought 3 times 12-06/07, stopped each time: -$30.55 | re-buys after 2 stops (none expected); missed second runs on blocked coins (shadow log) | 12-15 | pending |
| 12-08 05:10 | Everyday single-word topics (common_words.txt) without a coin source or scheduled event need one shared story (narrative_scan.topics) | 'everything' ranked #5 from 4 unrelated items and put PINO on the trend watch; test dropped only 'everything' from the top 60 | trend scoreboard false links; no lost runners | 12-10 | kept (lab) |
| 12-08 04:50 | Stop checks inside slow steps every 12s (was 25s) | audit: 66s gaps vs 30s target | audit.py 'stop check gap' | next audits | pending |
| 12-08 00:40 | Saved sweep news links from older news rules are dropped (NEWS_V) | CA bought 23:06 on a stale 'cyber attack' link | no stale news links in sweep_matches | done | kept |
| 12-06 to 12-03 | Owner-approved rules (fresh-story 6h gate, segment entries, SOL-crash pauses, zone pause, ...) | see CLAUDE.md / RESEARCH.md | | | in force |
