# Decision journal (updated 12-03 01:28 UTC)

What made and lost money, so we keep doing what pays consistently (owner 12-02). Paper books; $ net of costs.

## Today (2026-12-03): $ per book

| Book | $ today |
|---|---|
| experiment unhedged | +7.72 |
| experiment trend_lp | +7.54 |
| operator (all) | +1.38 |
| experiment spread3 | +0.29 |
| operator attention (5 min) | -1.05 |
| experiment fast_switch | -3.95 |
| carry book | -3.98 |
| fast farm (5 min) | -4.67 |

## Today's closed decisions, best first

- +17.63  experiment unhedged: ANT-USDC LP (unhedged) held 10.0h, fees +9.40 (exit: switched to ANT-USDC)
- +17.22  experiment trend_lp: ANT-USDC LP (unhedged) held 10.0h, fees +9.18 (exit: fees fading (4h rate under half the 24h rate))
- +2.77  experiment fast_switch: ANT-USDC LP + hedge held 10.0h, fees +7.27 (exit: switched to ANT-USDC)
- -7.72  operator attention (5 min): ANT-USDC LP (unhedged) held 1.6h, fees +1.41 (exit: day profit lock (day +$6.70 vs best +$16.61))

## Open now (unrealized, best first)

- +4.42  experiment spread3: ANT-USDC for 24.5h, fees so far +4.52
- +1.72  experiment spread3: ANT-USDC for 10.5h, fees so far +2.42
- +0.92  experiment spread3: SOL-HYPE for 24.5h, fees so far +0.93
- -0.96  operator trades: zone short ZEC
- -1.05  operator attention (5 min): ANT-USDC for 0.2h
- -1.53  experiment trend_lp: ANT-USDC for 0.5h
- -1.56  experiment unhedged: ANT-USDC for 0.5h
- -1.94  experiment fast_switch: ANT-USDC for 0.5h
- -4.67  fast farm (5 min): SOL-HYPE for 0.5h, fees so far +0.02
- -4.77  operator trades: trend long xyz:NVDA

## Consistency by book (all days so far)

| Book | days | total $ | avg $/day | days up | worst day |
|---|---|---|---|---|---|
| experiment unhedged | 2 | +41.05 | +20.52 | 2/2 | +7.72 |
| experiment trend_lp | 2 | +16.70 | +8.35 | 2/2 | +7.54 |
| operator attention (5 min) | 2 | +4.60 | +2.30 | 1/2 | -1.05 |
| carry book | 2 | +2.00 | +1.00 | 1/2 | -3.98 |
| experiment spread3 | 2 | +1.98 | +0.99 | 2/2 | +0.29 |
| fast farm (5 min) | 2 | -6.35 | -3.17 | 0/2 | -4.67 |
| experiment fast_switch | 2 | -7.07 | -3.54 | 0/2 | -3.95 |
| short-term (closed trades) | 2 | -12.27 | -6.13 | 1/2 | -13.40 |
| operator (all) | 2 | -24.53 | -12.27 | 1/2 | -25.91 |

## Which kinds of decision pay (all closed decisions)

| Decision | n | won | total $ | avg $ |
|---|---|---|---|---|
| experiment unhedged: LP (unhedged), exit 'switched' | 2 | 2/2 | +28.32 | +14.16 |
| experiment unhedged: LP (unhedged), exit 'closed' | 1 | 1/1 | +17.32 | +17.32 |
| experiment trend_lp: LP (unhedged), exit 'fees fading' | 1 | 1/1 | +17.22 | +17.22 |
| operator attention: LP (unhedged), exit 'switched' | 2 | 1/2 | +13.37 | +6.69 |
| experiment trend_lp: LP (unhedged), exit 'closed' | 2 | 1/2 | +10.91 | +5.46 |
| fast farm: LP (unhedged), exit 'day profit lock' | 1 | 1/1 | +9.47 | +9.47 |
| fast farm: LP (unhedged), exit 'switched' | 3 | 1/3 | +9.26 | +3.09 |
| operator attention: LP + SOL short, exit 'closed' | 1 | 1/1 | +3.96 | +3.96 |
| short-term: (fast), exit 'wrong theme match' | 1 | 1/1 | +1.13 | +1.13 |
| operator trades: zone long, exit 'profit lock' | 3 | 1/3 | +0.31 | +0.10 |
| operator trades: zone short, exit 'profit lock' | 1 | 0/1 | -0.09 | -0.09 |
| operator hedged: LP + hedge, exit 'closed' | 2 | 0/2 | -1.26 | -0.63 |
| operator attention: LP (unhedged), exit 'closed' | 2 | 0/2 | -1.35 | -0.68 |
| operator attention: LP + SOL short, exit 'handed to the 5-minute farm' | 1 | 0/1 | -2.04 | -2.04 |
| experiment spread3: LP + hedge, exit 'switched' | 3 | 0/3 | -3.13 | -1.04 |
| experiment fast_switch: LP + hedge, exit 'switched' | 4 | 1/4 | -3.18 | -0.80 |
| fast farm: LP + SOL short, exit 'day profit lock' | 1 | 0/1 | -4.07 | -4.07 |
| experiment trend_lp: LP (unhedged), exit 'switched' | 3 | 1/3 | -5.36 | -1.79 |
| operator attention: LP (unhedged), exit 'day profit lock' | 1 | 0/1 | -7.72 | -7.72 |
| operator trades: zone long, exit 'stop' | 1 | 0/1 | -10.44 | -10.44 |
| short-term: (narrative), exit 'stop-loss -27%' | 1 | 0/1 | -13.40 | -13.40 |

## Lessons the long-term books act on (tracker_data/lessons.json)

30 LP decisions so far. Entry conditions = the pool's trading pace when we entered (spike >= 1.5x its 24h pace,
fading < 0.67x) and whether its story was in today's topics. 'avoid' blocks those entries; it needs >= 6 decisions, 2 pools, 2 days.

| Entry conditions | n | avg return | won | pools | days | $ | verdict |
|---|---|---|---|---|---|---|---|
| fading|story | 5 | +0.31% | 40% | 4 | 2 | +11.57 | learning |
| spike|story | 10 | -0.01% | 40% | 3 | 2 | +4.97 | learning |
| fading|no story | 1 | -0.41% | 0% | 1 | 1 | -1.37 | learning |
| spike|no story | 1 | -0.41% | 0% | 1 | 1 | -4.07 | learning |

Vehicle per token (unhedged LP vs LP + SOL short; switches once each has >= 3 decisions):

- SOL: LP + SOL short 1x avg -0.41%, LP (unhedged) 1x avg -0.64% (learning)
- ANT: LP (unhedged) 12x avg +0.61% (learning)
- MET: LP (unhedged) 1x avg -0.04% (learning)
- PUMP: LP + SOL short 1x avg -0.41% (learning)
- BRK.Bx: LP (unhedged) 3x avg +1.11%, LP + SOL short 1x avg +0.57% (learning)
- ZEC: LP (unhedged) 1x avg -0.63% (learning)

Return by time held: 2-8h 7x avg +0.60%, <2h 16x avg -0.04%, >8h 7x avg +0.56%

## Short-term lessons (kind x market cap x news freshness; the live trader acts on these)

| Bucket | n | avg $ | won | coins | days | $ | verdict |
|---|---|---|---|---|---|---|---|
| fast|None|older | 1 | +1.13 | 100% | 1 | 1 | +1.13 | learning |
| narrative|None|older | 1 | -13.40 | 0% | 1 | 1 | -13.40 | learning |

## Short-term lessons by coin age at the buy

| Coin age | n | avg $ | won | $ | verdict |
|---|---|---|---|---|---|
| none yet | | | | | |

## Viral watch lessons (0 outcomes: real viral buys + every viral find shadow-traded under the viral rule)

| Condition | Value | n | avg return | won | verdict |
|---|---|---|---|---|---|
| none yet | | | | | |

A decision kind needs several winning days across different stories before it gets more money (evidence first).
