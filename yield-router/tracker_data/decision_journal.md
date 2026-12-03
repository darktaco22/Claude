# Decision journal (updated 12-03 02:34 UTC)

What made and lost money, so we keep doing what pays consistently (owner 12-02). Paper books; $ net of costs.

## Today (2026-12-03): $ per book

| Book | $ today |
|---|---|
| short-term (closed trades) | +11.43 |
| experiment unhedged | +5.36 |
| experiment trend_lp | +5.24 |
| operator (all) | +0.66 |
| experiment spread3 | +0.47 |
| operator attention (5 min) | -1.21 |
| fast farm (5 min) | -3.31 |
| carry book | -3.46 |
| experiment fast_switch | -3.79 |

## Today's closed decisions, best first

- +17.63  experiment unhedged: ANT-USDC LP (unhedged) held 10.0h, fees +9.40 (exit: switched to ANT-USDC)
- +17.47  short-term: TWIN (trend watch) (exit: trailing stop +57%)
- +17.22  experiment trend_lp: ANT-USDC LP (unhedged) held 10.0h, fees +9.18 (exit: fees fading (4h rate under half the 24h rate))
- +10.93  short-term: SM (trend watch) (exit: trailing stop +32%)
- +8.65  short-term: SIB (narrative) (exit: time limit 24h)
- +4.99  short-term: UNCRUSTABLES (second wave) (exit: trailing stop +15%)
- +2.77  experiment fast_switch: ANT-USDC LP + hedge held 10.0h, fees +7.27 (exit: switched to ANT-USDC)
- -0.29  operator attention (5 min): ANT-USDC LP (unhedged) held 0.4h, fees +0.07 (exit: switched to ANT-USDC)
- -0.49  short-term: LINK (narrative) (exit: time limit 24h)
- -7.72  operator attention (5 min): ANT-USDC LP (unhedged) held 1.6h, fees +1.41 (exit: day profit lock (day +$6.70 vs best +$16.61))
- -12.31  short-term: Omni (trend watch) (exit: stop-loss -43%)
- -17.81  short-term: BUFFETT (trend watch) (exit: stop-loss -49%)

## Open now (unrealized, best first)

- +4.48  experiment spread3: ANT-USDC for 25.6h, fees so far +4.59
- +1.81  experiment spread3: ANT-USDC for 11.6h, fees so far +2.51
- +0.96  experiment spread3: SOL-HYPE for 25.6h, fees so far +0.97
- -0.92  operator attention (5 min): ANT-USDC for 0.9h, fees so far +0.20
- -1.78  experiment fast_switch: ANT-USDC for 1.6h, fees so far +0.18
- -2.11  operator trades: zone short ZEC
- -3.31  fast farm (5 min): SOL-HYPE for 1.6h, fees so far +0.16
- -3.83  experiment trend_lp: ANT-USDC for 1.6h, fees so far +0.23
- -3.92  experiment unhedged: ANT-USDC for 1.6h, fees so far +0.23
- -4.34  operator trades: trend long xyz:NVDA

## Consistency by book (all days so far)

| Book | days | total $ | avg $/day | days up | worst day |
|---|---|---|---|---|---|
| experiment unhedged | 2 | +38.69 | +19.34 | 2/2 | +5.36 |
| experiment trend_lp | 2 | +14.40 | +7.20 | 2/2 | +5.24 |
| operator attention (5 min) | 2 | +4.44 | +2.22 | 1/2 | -1.21 |
| carry book | 2 | +2.52 | +1.26 | 1/2 | -3.46 |
| experiment spread3 | 2 | +2.16 | +1.08 | 2/2 | +0.47 |
| fast farm (5 min) | 2 | -4.99 | -2.50 | 0/2 | -3.31 |
| experiment fast_switch | 2 | -6.91 | -3.46 | 0/2 | -3.79 |
| operator (all) | 2 | -25.25 | -12.62 | 1/2 | -25.91 |
| short-term (closed trades) | 3 | -123.73 | -41.24 | 2/3 | -136.29 |

## Which kinds of decision pay (all closed decisions)

| Decision | n | won | total $ | avg $ |
|---|---|---|---|---|
| experiment unhedged: LP (unhedged), exit 'switched' | 2 | 2/2 | +28.32 | +14.16 |
| short-term: (trend watch), exit 'trailing stop +57%' | 1 | 1/1 | +17.47 | +17.47 |
| experiment unhedged: LP (unhedged), exit 'closed' | 1 | 1/1 | +17.32 | +17.32 |
| experiment trend_lp: LP (unhedged), exit 'fees fading' | 1 | 1/1 | +17.22 | +17.22 |
| operator attention: LP (unhedged), exit 'switched' | 3 | 1/3 | +13.08 | +4.36 |
| short-term: (trend watch), exit 'trailing stop +32%' | 1 | 1/1 | +10.93 | +10.93 |
| experiment trend_lp: LP (unhedged), exit 'closed' | 2 | 1/2 | +10.91 | +5.46 |
| short-term: (trend watch), exit 'trailing stop +15%' | 1 | 1/1 | +9.52 | +9.52 |
| fast farm: LP (unhedged), exit 'day profit lock' | 1 | 1/1 | +9.47 | +9.47 |
| fast farm: LP (unhedged), exit 'switched' | 3 | 1/3 | +9.26 | +3.09 |
| short-term: (second wave), exit 'trailing stop +15%' | 1 | 1/1 | +4.99 | +4.99 |
| operator attention: LP + SOL short, exit 'closed' | 1 | 1/1 | +3.96 | +3.96 |
| short-term: (narrative), exit 'time limit 24h' | 3 | 1/3 | +1.81 | +0.60 |
| short-term: (fast), exit 'wrong theme match' | 1 | 1/1 | +1.13 | +1.13 |
| operator trades: zone long, exit 'profit lock' | 3 | 1/3 | +0.31 | +0.10 |
| operator trades: zone short, exit 'profit lock' | 1 | 0/1 | -0.09 | -0.09 |
| short-term: (fast), exit 'time limit 24h' | 2 | 1/2 | -0.16 | -0.08 |
| short-term: (lowcap), exit 'wrong news match' | 2 | 1/2 | -0.66 | -0.33 |
| operator hedged: LP + hedge, exit 'closed' | 2 | 0/2 | -1.26 | -0.63 |
| operator attention: LP (unhedged), exit 'closed' | 2 | 0/2 | -1.35 | -0.68 |
| short-term: (trend watch), exit 'wrong buy' | 1 | 0/1 | -1.42 | -1.42 |
| operator attention: LP + SOL short, exit 'handed to the 5-minute farm' | 1 | 0/1 | -2.04 | -2.04 |
| experiment spread3: LP + hedge, exit 'switched' | 3 | 0/3 | -3.13 | -1.04 |
| experiment fast_switch: LP + hedge, exit 'switched' | 4 | 1/4 | -3.18 | -0.80 |
| fast farm: LP + SOL short, exit 'day profit lock' | 1 | 0/1 | -4.07 | -4.07 |

## Lessons the long-term books act on (tracker_data/lessons.json)

31 LP decisions so far. Entry conditions = the pool's trading pace when we entered (spike >= 1.5x its 24h pace,
fading < 0.67x) and whether its story was in today's topics. 'avoid' blocks those entries; it needs >= 6 decisions, 2 pools, 2 days.

| Entry conditions | n | avg return | won | pools | days | $ | verdict |
|---|---|---|---|---|---|---|---|
| fading|story | 5 | +0.31% | 40% | 4 | 2 | +11.57 | learning |
| spike|story | 10 | -0.01% | 40% | 3 | 2 | +4.97 | learning |
| steady|story | 1 | -0.04% | 0% | 1 | 1 | -0.29 | learning |
| fading|no story | 1 | -0.41% | 0% | 1 | 1 | -1.37 | learning |
| spike|no story | 1 | -0.41% | 0% | 1 | 1 | -4.07 | learning |

Vehicle per token (unhedged LP vs LP + SOL short; switches once each has >= 3 decisions):

- SOL: LP + SOL short 1x avg -0.41%, LP (unhedged) 1x avg -0.64% (learning)
- ANT: LP (unhedged) 13x avg +0.56% (learning)
- MET: LP (unhedged) 1x avg -0.04% (learning)
- PUMP: LP + SOL short 1x avg -0.41% (learning)
- BRK.Bx: LP (unhedged) 3x avg +1.11%, LP + SOL short 1x avg +0.57% (learning)
- ZEC: LP (unhedged) 1x avg -0.63% (learning)

Return by time held: 2-8h 7x avg +0.60%, <2h 17x avg -0.04%, >8h 7x avg +0.56%

## Short-term lessons (kind x market cap x news freshness; the live trader acts on these)

| Bucket | n | avg $ | won | coins | days | $ | verdict |
|---|---|---|---|---|---|---|---|
| trend watch|micro (<$100k)|older | 4 | +3.76 | 50% | 4 | 2 | +15.06 | learning |
| fast|None|older | 3 | +0.32 | 67% | 3 | 2 | +0.97 | learning |
| lowcap|small ($100k-1M)|fresh | 2 | -0.33 | 50% | 2 | 1 | -0.66 | learning |
| second wave|micro (<$100k)|fresh | 2 | -1.44 | 50% | 1 | 2 | -2.89 | learning |
| nio|None|older | 1 | -7.14 | 0% | 1 | 1 | -7.14 | learning |
| second wave|small ($100k-1M)|fresh | 1 | -7.95 | 0% | 1 | 1 | -7.95 | learning |
| second wave|mid ($1-10M)|older | 1 | -8.12 | 0% | 1 | 1 | -8.12 | learning |
| top story|micro (<$100k)|older | 1 | -9.33 | 0% | 1 | 1 | -9.33 | learning |
| viral|small ($100k-1M)|fresh | 1 | -10.14 | 0% | 1 | 1 | -10.14 | learning |
| narrative|None|older | 4 | -2.90 | 25% | 4 | 2 | -11.59 | learning |
| narrative|micro (<$100k)|older | 1 | -13.16 | 0% | 1 | 1 | -13.16 | learning |
| trend watch|small ($100k-1M)|older | 3 | -6.87 | 33% | 3 | 2 | -20.60 | learning |
| viral|micro (<$100k)|fresh | 2 | -10.37 | 0% | 2 | 1 | -20.73 | learning |
| top story|mid ($1-10M)|older | 2 | -13.72 | 0% | 2 | 1 | -27.45 | learning |

## Short-term lessons by coin age at the buy

| Coin age | n | avg $ | won | $ | verdict |
|---|---|---|---|---|---|
| 6-24h | 8 | -10.03 | 0% | -80.26 | avoid |
| 1-7 days | 3 | -2.22 | 33% | -6.66 | learning |
| over 30 days (old coin) | 2 | +5.95 | 100% | +11.90 | learning |
| 1-6h | 4 | +0.56 | 50% | +2.25 | learning |
| 7-30 days | 1 | -9.33 | 0% | -9.33 | learning |

## Viral watch lessons (3 outcomes: real viral buys + every viral find shadow-traded under the viral rule)

| Condition | Value | n | avg return | won | verdict |
|---|---|---|---|---|---|
| views | 1-5M | 1 | -21.4% | 0% | learning |
| views | 5M+ | 2 | -20.2% | 0% | learning |
| post age | over 24h | 3 | -20.6% | 0% | learning |
| coin 1h move | under +30% | 3 | -20.6% | 0% | learning |
| market cap | micro (<$100k) | 2 | -20.7% | 0% | learning |
| market cap | small ($100k-1M) | 1 | -20.3% | 0% | learning |
| creator wallet | mass launcher (> 50 launches) | 2 | -20.8% | 0% | learning |
| creator wallet | normal | 1 | -20.0% | 0% | learning |
| momentum at signal | rising | 3 | -20.6% | 0% | learning |
| coin age | 1-7 days | 1 | -20.0% | 0% | learning |
| coin age | 6-24h | 1 | -20.3% | 0% | learning |
| coin age | unknown | 1 | -21.4% | 0% | learning |

A decision kind needs several winning days across different stories before it gets more money (evidence first).
