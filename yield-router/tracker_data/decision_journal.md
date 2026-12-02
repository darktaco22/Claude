# Decision journal (updated 12-02 13:20 UTC)

What made and lost money, so we keep doing what pays consistently (owner 12-02). Paper books; $ net of costs.

## Today (2026-12-02): $ per book

| Book | $ today |
|---|---|
| experiment unhedged | +8.52 |
| experiment trend_lp | +4.50 |
| carry book | -0.49 |
| experiment spread3 | -2.09 |
| experiment fast_switch | -4.86 |
| operator (all) | -7.67 |
| fast farm (5 min) | -10.95 |
| short-term (closed trades) | -13.40 |

## Today's closed decisions, best first

- +17.32  experiment unhedged: BRK.Bx-SOL LP (unhedged) held 1.3h (exit: closed (rebuilt from hourly state))
- +17.32  experiment trend_lp: BRK.Bx-SOL LP (unhedged) held 1.3h (exit: closed (rebuilt from hourly state))
- +3.96  operator attention: BRK.Bx-SOL LP + SOL short held 3.8h, fees +1.75 (exit: closed (rebuilt from hourly state, approx: last hourly mark))
- +0.49  operator trades: zone long JUP (exit: profit lock)
- -0.09  operator trades: zone short ETH (exit: profit lock)
- -0.09  operator trades: zone long ZEC (exit: profit lock)
- -0.09  operator trades: zone long JUP (exit: profit lock)
- -0.31  operator hedged: SOL-HYPE LP + hedge held 2.6h, fees +0.02 (exit: closed (rebuilt from hourly state, approx: last hourly mark))
- -0.37  experiment trend_lp: MET-SOL LP (unhedged) held 3.0h, fees +0.14 (exit: switched to SOL-HYPE)
- -0.39  experiment spread3: ZEC-USDC LP + hedge held 12.0h, fees +0.39 (exit: switched to ANT-SOL)
- -0.67  operator attention: BRK.Bx-SOL LP (unhedged) held 1.3h (exit: closed (rebuilt from hourly state, approx: last hourly mark))
- -0.68  operator attention: ANT-USDC LP (unhedged) held 1.6h (exit: closed (rebuilt from hourly state, approx: last hourly mark))
- -0.95  operator hedged: ZEC-USDC LP + hedge held 5.1h, fees +0.18 (exit: closed (rebuilt from hourly state, approx: last hourly mark))
- -0.97  experiment fast_switch: ANT-USDC LP + hedge held 12.0h, fees +1.59 (exit: switched to SOL-HYPE)
- -6.41  experiment trend_lp: ZEC-USDC LP (unhedged) held 8.7h, fees +1.13 (exit: closed (rebuilt from hourly state))
- -13.40  short-term: Huss (narrative) (exit: stop-loss -27%)

## Open now (unrealized, best first)

- +5.42  fast farm (5 min): ANT-USDC for 2.3h, fees so far +0.50
- +1.58  operator trades: trend long xyz:NVDA
- +0.48  experiment spread3: ANT-USDC for 12.3h, fees so far +0.53
- +0.43  experiment spread3: SOL-HYPE for 12.3h, fees so far +0.40
- +0.05  operator hedged: ANT-USDC for 12.3h, fees so far +0.15
- +0.00  operator trades: zone long JUP
- -0.39  operator hedged: SOL-HYPE for 0.3h
- -0.65  experiment spread3: ANT-SOL for 0.3h
- -0.85  operator attention: SOL-HYPE for 0.3h
- -1.51  experiment trend_lp: SOL-HYPE for 0.3h
- -1.94  experiment fast_switch: SOL-HYPE for 0.3h
- -5.78  experiment unhedged: ANT-USDC for 11.3h, fees so far +1.79

## Consistency by book (all days so far)

| Book | days | total $ | avg $/day | days up | worst day |
|---|---|---|---|---|---|
| experiment unhedged | 1 | +8.52 | +8.52 | 1/1 | +8.52 |
| experiment trend_lp | 1 | +4.50 | +4.50 | 1/1 | +4.50 |
| carry book | 1 | -0.49 | -0.49 | 0/1 | -0.49 |
| experiment spread3 | 1 | -2.09 | -2.09 | 0/1 | -2.09 |
| experiment fast_switch | 1 | -4.86 | -4.86 | 0/1 | -4.86 |
| short-term (closed trades) | 2 | -12.27 | -6.13 | 1/2 | -13.40 |
| operator (all) | 1 | -7.67 | -7.67 | 0/1 | -7.67 |
| fast farm (5 min) | 1 | -10.95 | -10.95 | 0/1 | -10.95 |

## Which kinds of decision pay (all closed decisions)

| Decision | n | won | total $ | avg $ |
|---|---|---|---|---|
| experiment unhedged: LP (unhedged), exit 'closed' | 1 | 1/1 | +17.32 | +17.32 |
| experiment trend_lp: LP (unhedged), exit 'closed' | 2 | 1/2 | +10.91 | +5.46 |
| operator attention: LP + SOL short, exit 'closed' | 1 | 1/1 | +3.96 | +3.96 |
| short-term: (fast), exit 'wrong theme match' | 1 | 1/1 | +1.13 | +1.13 |
| operator trades: zone long, exit 'profit lock' | 3 | 1/3 | +0.31 | +0.10 |
| operator trades: zone short, exit 'profit lock' | 1 | 0/1 | -0.09 | -0.09 |
| experiment trend_lp: LP (unhedged), exit 'switched' | 1 | 0/1 | -0.37 | -0.37 |
| experiment spread3: LP + hedge, exit 'switched' | 1 | 0/1 | -0.39 | -0.39 |
| experiment fast_switch: LP + hedge, exit 'switched' | 1 | 0/1 | -0.97 | -0.97 |
| operator hedged: LP + hedge, exit 'closed' | 2 | 0/2 | -1.26 | -0.63 |
| operator attention: LP (unhedged), exit 'closed' | 2 | 0/2 | -1.35 | -0.68 |
| short-term: (narrative), exit 'stop-loss -27%' | 1 | 0/1 | -13.40 | -13.40 |

## Lessons the long-term books act on (tracker_data/lessons.json)

11 LP decisions so far. Entry conditions = the pool's trading pace when we entered (spike >= 1.5x its 24h pace,
fading < 0.67x) and whether its story was in today's topics. 'avoid' blocks those entries; it needs >= 6 decisions, 2 pools, 2 days.

| Entry conditions | n | avg return | won | pools | days | $ | verdict |
|---|---|---|---|---|---|---|---|
| (conditions are recorded from 12-02 13:00 on) | | | | | | | |

Vehicle per token (unhedged LP vs LP + SOL short; switches once each has >= 3 decisions):

- MET: LP (unhedged) 1x avg -0.04% (learning)
- BRK.Bx: LP (unhedged) 3x avg +1.11%, LP + SOL short 1x avg +0.57% (learning)
- ANT: LP (unhedged) 1x avg -0.15% (learning)
- ZEC: LP (unhedged) 1x avg -0.63% (learning)

Return by time held: 2-8h 4x avg +0.07%, <2h 4x avg +0.79%, >8h 3x avg -0.28%

## Short-term lessons (kind x market cap x news freshness; the live trader acts on these)

| Bucket | n | avg $ | won | coins | days | $ | verdict |
|---|---|---|---|---|---|---|---|
| fast|None|older | 1 | +1.13 | 100% | 1 | 1 | +1.13 | learning |
| narrative|None|older | 1 | -13.40 | 0% | 1 | 1 | -13.40 | learning |

A decision kind needs several winning days across different stories before it gets more money (evidence first).
