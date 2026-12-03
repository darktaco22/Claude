# Decision journal (updated 12-03 00:08 UTC)

What made and lost money, so we keep doing what pays consistently (owner 12-02). Paper books; $ net of costs.

## Today (2026-12-03): $ per book

| Book | $ today |
|---|---|
| (none yet) | |

## Today's closed decisions, best first

- none closed yet today

## Open now (unrealized, best first)

- +8.34  experiment unhedged: ANT-USDC for 9.1h, fees so far +8.93
- +8.15  experiment trend_lp: ANT-USDC for 9.1h, fees so far +8.72
- +4.78  experiment fast_switch: ANT-USDC for 9.1h, fees so far +6.91
- +4.28  experiment spread3: ANT-USDC for 23.1h, fees so far +4.40
- +1.59  experiment spread3: ANT-USDC for 9.1h, fees so far +2.30
- +0.90  experiment spread3: SOL-HYPE for 23.1h, fees so far +0.89
- -0.06  operator trades: zone short ZEC
- -5.02  operator attention (5 min): ANT-USDC for 1.6h, fees so far +1.31
- -7.04  operator trades: trend long xyz:NVDA

## Consistency by book (all days so far)

| Book | days | total $ | avg $/day | days up | worst day |
|---|---|---|---|---|---|
| experiment unhedged | 1 | +33.33 | +33.33 | 1/1 | +33.33 |
| experiment trend_lp | 1 | +9.16 | +9.16 | 1/1 | +9.16 |
| operator attention (5 min) | 1 | +8.35 | +8.35 | 1/1 | +8.35 |
| carry book | 1 | +5.98 | +5.98 | 1/1 | +5.98 |
| experiment spread3 | 1 | +1.69 | +1.69 | 1/1 | +1.69 |
| fast farm (5 min) | 1 | -1.69 | -1.69 | 0/1 | -1.69 |
| experiment fast_switch | 1 | -3.12 | -3.12 | 0/1 | -3.12 |
| short-term (closed trades) | 2 | -12.27 | -6.13 | 1/2 | -13.40 |
| operator (all) | 1 | -25.91 | -25.91 | 0/1 | -25.91 |

## Which kinds of decision pay (all closed decisions)

| Decision | n | won | total $ | avg $ |
|---|---|---|---|---|
| experiment unhedged: LP (unhedged), exit 'closed' | 1 | 1/1 | +17.32 | +17.32 |
| operator attention: LP (unhedged), exit 'switched' | 2 | 1/2 | +13.37 | +6.69 |
| experiment trend_lp: LP (unhedged), exit 'closed' | 2 | 1/2 | +10.91 | +5.46 |
| experiment unhedged: LP (unhedged), exit 'switched' | 1 | 1/1 | +10.69 | +10.69 |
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
| fast farm: LP + SOL short, exit 'day profit lock' | 1 | 0/1 | -4.07 | -4.07 |
| experiment trend_lp: LP (unhedged), exit 'switched' | 3 | 1/3 | -5.36 | -1.79 |
| experiment fast_switch: LP + hedge, exit 'switched' | 3 | 0/3 | -5.95 | -1.98 |
| operator trades: zone long, exit 'stop' | 1 | 0/1 | -10.44 | -10.44 |
| short-term: (narrative), exit 'stop-loss -27%' | 1 | 0/1 | -13.40 | -13.40 |

## Lessons the long-term books act on (tracker_data/lessons.json)

26 LP decisions so far. Entry conditions = the pool's trading pace when we entered (spike >= 1.5x its 24h pace,
fading < 0.67x) and whether its story was in today's topics. 'avoid' blocks those entries; it needs >= 6 decisions, 2 pools, 2 days.

| Entry conditions | n | avg return | won | pools | days | $ | verdict |
|---|---|---|---|---|---|---|---|
| fading|story | 4 | +0.32% | 25% | 3 | 1 | +8.80 | learning |
| fading|no story | 1 | -0.41% | 0% | 1 | 1 | -1.37 | learning |
| spike|no story | 1 | -0.41% | 0% | 1 | 1 | -4.07 | learning |
| spike|story | 7 | -0.35% | 29% | 3 | 1 | -22.16 | learning |

Vehicle per token (unhedged LP vs LP + SOL short; switches once each has >= 3 decisions):

- SOL: LP + SOL short 1x avg -0.41%, LP (unhedged) 1x avg -0.64% (learning)
- ANT: LP (unhedged) 9x avg +0.55% (learning)
- MET: LP (unhedged) 1x avg -0.04% (learning)
- PUMP: LP + SOL short 1x avg -0.41% (learning)
- BRK.Bx: LP (unhedged) 3x avg +1.11%, LP + SOL short 1x avg +0.57% (learning)
- ZEC: LP (unhedged) 1x avg -0.63% (learning)

Return by time held: 2-8h 7x avg +0.60%, <2h 15x avg +0.03%, >8h 4x avg +0.05%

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
