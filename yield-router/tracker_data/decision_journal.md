# Decision journal (updated 12-03 05:22 UTC)

What made and lost money, so we keep doing what pays consistently (owner 12-02). Paper books; $ net of costs.

## Today (2026-12-03): $ per book

| Book | $ today |
|---|---|
| experiment unhedged | +13.38 |
| experiment trend_lp | +13.07 |
| operator (all) | +8.33 |
| operator attention (5 min) | +4.49 |
| experiment spread3 | +1.03 |
| fast farm (5 min) | +0.92 |
| carry book | -7.03 |
| experiment fast_switch | -7.60 |
| short-term (closed trades) | -22.20 |

## Today's closed decisions, best first

- +17.63  experiment unhedged: ANT-USDC LP (unhedged) held 10.0h, fees +9.40 (exit: switched to ANT-USDC)
- +17.47  short-term: TWIN (trend watch) (exit: trailing stop +57%)
- +17.22  experiment trend_lp: ANT-USDC LP (unhedged) held 10.0h, fees +9.18 (exit: fees fading (4h rate under half the 24h rate))
- +10.93  short-term: SM (trend watch) (exit: trailing stop +32%)
- +8.65  short-term: SIB (narrative) (exit: time limit 24h)
- +5.78  short-term: Jellykit (second wave) (exit: trailing stop +18%)
- +5.67  experiment unhedged: ANT-USDC LP (unhedged) held 4.0h, fees +0.99 (exit: switched to ANT-USDC)
- +5.54  experiment trend_lp: ANT-USDC LP (unhedged) held 4.0h, fees +0.97 (exit: fees fading (4h rate under half the 24h rate))
- +4.99  short-term: UNCRUSTABLES (second wave) (exit: trailing stop +15%)
- +2.77  experiment fast_switch: ANT-USDC LP + hedge held 10.0h, fees +7.27 (exit: switched to ANT-USDC)
- +0.91  fast farm (5 min): SOL-HYPE LP + SOL short held 3.4h, fees +0.37 (exit: day profit lock (day +$3.30 vs best +$7.23))
- -0.29  operator attention (5 min): ANT-USDC LP (unhedged) held 0.4h, fees +0.07 (exit: switched to ANT-USDC)
- -0.49  short-term: LINK (narrative) (exit: time limit 24h)
- -1.72  short-term: ZEC (narrative) (exit: time limit 24h)
- -3.66  experiment fast_switch: ANT-USDC LP + hedge held 4.0h, fees +0.75 (exit: switched to ANT-USDC)
- -7.72  operator attention (5 min): ANT-USDC LP (unhedged) held 1.6h, fees +1.41 (exit: day profit lock (day +$6.70 vs best +$16.61))
- -9.02  short-term: PUMP (trend watch) (exit: stop-loss -31%)
- -9.42  short-term: Omni (trend watch) (exit: stop-loss -33%)
- -9.61  short-term: VAULT (trend watch) (exit: stop-loss -33%)
- -9.64  short-term: Huss (narrative) (exit: stop-loss -20%)
- -12.31  short-term: Omni (trend watch) (exit: stop-loss -43%)
- -17.81  short-term: BUFFETT (trend watch) (exit: stop-loss -49%)

## Open now (unrealized, best first)

- +4.78  operator attention (5 min): ANT-USDC for 3.7h, fees so far +0.99
- +4.65  experiment spread3: ANT-USDC for 28.4h, fees so far +4.78
- +2.92  operator trades: zone short ZEC
- +2.11  experiment spread3: ANT-USDC for 14.4h, fees so far +2.84
- +1.04  experiment spread3: SOL-HYPE for 28.4h, fees so far +1.08
- -1.54  experiment trend_lp: HYPE-SOL for 0.4h
- -1.57  experiment unhedged: ANT-USDC for 0.4h
- -1.70  operator trades: trend long xyz:NVDA
- -1.93  experiment fast_switch: ANT-USDC for 0.4h

## Consistency by book (all days so far)

| Book | days | total $ | avg $/day | days up | worst day |
|---|---|---|---|---|---|
| experiment unhedged | 2 | +46.71 | +23.36 | 2/2 | +13.38 |
| experiment trend_lp | 2 | +22.23 | +11.12 | 2/2 | +9.16 |
| operator attention (5 min) | 2 | +10.14 | +5.07 | 2/2 | +4.49 |
| experiment spread3 | 2 | +2.72 | +1.36 | 2/2 | +1.03 |
| fast farm (5 min) | 2 | -0.76 | -0.38 | 1/2 | -1.68 |
| carry book | 2 | -1.05 | -0.52 | 1/2 | -7.03 |
| experiment fast_switch | 2 | -10.72 | -5.36 | 0/2 | -7.60 |
| operator (all) | 2 | -17.58 | -8.79 | 1/2 | -25.91 |
| short-term (closed trades) | 3 | -157.36 | -52.45 | 1/3 | -136.29 |

## Which kinds of decision pay (all closed decisions)

| Decision | n | won | total $ | avg $ |
|---|---|---|---|---|
| experiment unhedged: LP (unhedged), exit 'switched' | 3 | 3/3 | +33.99 | +11.33 |
| experiment trend_lp: LP (unhedged), exit 'fees fading' | 2 | 2/2 | +22.76 | +11.38 |
| short-term: (trend watch), exit 'trailing stop +57%' | 1 | 1/1 | +17.47 | +17.47 |
| experiment unhedged: LP (unhedged), exit 'closed' | 1 | 1/1 | +17.32 | +17.32 |
| operator attention: LP (unhedged), exit 'switched' | 3 | 1/3 | +13.08 | +4.36 |
| short-term: (trend watch), exit 'trailing stop +32%' | 1 | 1/1 | +10.93 | +10.93 |
| experiment trend_lp: LP (unhedged), exit 'closed' | 2 | 1/2 | +10.91 | +5.46 |
| short-term: (trend watch), exit 'trailing stop +15%' | 1 | 1/1 | +9.52 | +9.52 |
| fast farm: LP (unhedged), exit 'day profit lock' | 1 | 1/1 | +9.47 | +9.47 |
| fast farm: LP (unhedged), exit 'switched' | 3 | 1/3 | +9.26 | +3.09 |
| short-term: (second wave), exit 'trailing stop +18%' | 1 | 1/1 | +5.78 | +5.78 |
| short-term: (second wave), exit 'trailing stop +15%' | 1 | 1/1 | +4.99 | +4.99 |
| operator attention: LP + SOL short, exit 'closed' | 1 | 1/1 | +3.96 | +3.96 |
| short-term: (fast), exit 'wrong theme match' | 1 | 1/1 | +1.13 | +1.13 |
| operator trades: zone long, exit 'profit lock' | 3 | 1/3 | +0.31 | +0.10 |
| short-term: (narrative), exit 'time limit 24h' | 4 | 1/4 | +0.09 | +0.02 |
| operator trades: zone short, exit 'profit lock' | 1 | 0/1 | -0.09 | -0.09 |
| short-term: (fast), exit 'time limit 24h' | 2 | 1/2 | -0.16 | -0.08 |
| short-term: (lowcap), exit 'wrong news match' | 2 | 1/2 | -0.66 | -0.33 |
| operator hedged: LP + hedge, exit 'closed' | 2 | 0/2 | -1.26 | -0.63 |
| operator attention: LP (unhedged), exit 'closed' | 2 | 0/2 | -1.35 | -0.68 |
| short-term: (trend watch), exit 'wrong buy' | 1 | 0/1 | -1.42 | -1.42 |
| operator attention: LP + SOL short, exit 'handed to the 5-minute farm' | 1 | 0/1 | -2.04 | -2.04 |
| experiment spread3: LP + hedge, exit 'switched' | 3 | 0/3 | -3.13 | -1.04 |
| fast farm: LP + SOL short, exit 'day profit lock' | 2 | 1/2 | -3.16 | -1.58 |

## Lessons the long-term books act on (tracker_data/lessons.json)

35 LP decisions so far. Entry conditions = the pool's trading pace when we entered (spike >= 1.5x its 24h pace,
fading < 0.67x) and whether its story was in today's topics. 'avoid' blocks those entries; it needs >= 6 decisions, 2 pools, 2 days.

| Entry conditions | n | avg return | won | pools | days | $ | verdict |
|---|---|---|---|---|---|---|---|
| steady|story | 4 | +0.28% | 75% | 2 | 1 | +11.83 | learning |
| fading|story | 6 | +0.20% | 33% | 4 | 2 | +7.91 | learning |
| spike|story | 10 | -0.01% | 40% | 3 | 2 | +4.97 | learning |
| fading|no story | 1 | -0.41% | 0% | 1 | 1 | -1.37 | learning |
| spike|no story | 1 | -0.41% | 0% | 1 | 1 | -4.07 | learning |

Vehicle per token (unhedged LP vs LP + SOL short; switches once each has >= 3 decisions):

- SOL: LP + SOL short 2x avg -0.16%, LP (unhedged) 1x avg -0.64% (learning)
- ANT: LP (unhedged) 15x avg +0.56% (learning)
- MET: LP (unhedged) 1x avg -0.04% (learning)
- PUMP: LP + SOL short 1x avg -0.41% (learning)
- BRK.Bx: LP (unhedged) 3x avg +1.11%, LP + SOL short 1x avg +0.57% (learning)
- ZEC: LP (unhedged) 1x avg -0.63% (learning)

Return by time held: 2-8h 11x avg +0.46%, <2h 17x avg -0.04%, >8h 7x avg +0.56%

## Short-term lessons (kind x market cap x news freshness; the live trader acts on these)

| Bucket | n | avg $ | won | coins | days | $ | verdict |
|---|---|---|---|---|---|---|---|
| fast|None|older | 3 | +0.32 | 67% | 3 | 2 | +0.97 | learning |
| lowcap|small ($100k-1M)|fresh | 2 | -0.33 | 50% | 2 | 1 | -0.66 | learning |
| second wave|small ($100k-1M)|fresh | 2 | -1.08 | 50% | 1 | 2 | -2.17 | learning |
| second wave|micro (<$100k)|fresh | 2 | -1.44 | 50% | 1 | 2 | -2.89 | learning |
| trend watch|micro (<$100k)|older | 6 | -0.56 | 33% | 6 | 2 | -3.38 | learning |
| nio|None|older | 1 | -7.14 | 0% | 1 | 1 | -7.14 | learning |
| second wave|mid ($1-10M)|older | 1 | -8.12 | 0% | 1 | 1 | -8.12 | learning |
| top story|micro (<$100k)|older | 1 | -9.33 | 0% | 1 | 1 | -9.33 | learning |
| narrative|small ($100k-1M)|older | 1 | -9.64 | 0% | 1 | 1 | -9.64 | learning |
| viral|small ($100k-1M)|fresh | 1 | -10.14 | 0% | 1 | 1 | -10.14 | learning |
| narrative|micro (<$100k)|older | 1 | -13.16 | 0% | 1 | 1 | -13.16 | learning |
| narrative|None|older | 5 | -2.66 | 20% | 5 | 2 | -13.31 | learning |
| viral|micro (<$100k)|fresh | 2 | -10.37 | 0% | 2 | 1 | -20.73 | learning |
| top story|mid ($1-10M)|older | 2 | -13.72 | 0% | 2 | 1 | -27.45 | learning |
| trend watch|small ($100k-1M)|older | 4 | -7.55 | 25% | 4 | 2 | -30.21 | learning |

## Short-term lessons by coin age at the buy

| Coin age | n | avg $ | won | $ | verdict |
|---|---|---|---|---|---|
| 6-24h | 9 | -8.28 | 11% | -74.48 | avoid |
| 1-7 days | 3 | -2.22 | 33% | -6.66 | learning |
| over 30 days (old coin) | 2 | +5.95 | 100% | +11.90 | learning |
| 1-6h | 7 | -3.69 | 29% | -25.80 | learning |
| 7-30 days | 2 | -9.48 | 0% | -18.97 | learning |

## Viral watch lessons (27 outcomes: real viral buys + every viral find shadow-traded under the viral rule)

| Condition | Value | n | avg return | won | verdict |
|---|---|---|---|---|---|
| views | 1-5M | 13 | -22.2% | 23% | avoid |
| views | 5M+ | 5 | -23.2% | 20% | learning |
| views | under 1M (likes only) | 9 | -18.0% | 22% | avoid |
| post age | 6-24h | 8 | -13.6% | 25% | avoid |
| post age | over 24h | 18 | -23.4% | 22% | avoid |
| post age | under 6h | 1 | -38.0% | 0% | learning |
| coin 1h move | +30-100% | 3 | +6.6% | 33% | learning |
| coin 1h move | over +100% | 8 | -30.5% | 25% | avoid |
| coin 1h move | under +30% | 16 | -21.4% | 19% | learning |
| market cap | micro (<$100k) | 22 | -21.2% | 18% | avoid |
| market cap | small ($100k-1M) | 5 | -19.9% | 40% | learning |
| creator wallet | mass launcher (> 50 launches) | 16 | -14.9% | 25% | avoid |
| creator wallet | normal | 11 | -29.9% | 18% | avoid |
| momentum at signal | dipping | 4 | -30.1% | 0% | learning |
| momentum at signal | rising | 23 | -19.4% | 26% | avoid |
| coin age | 1-6h | 3 | -53.3% | 0% | learning |
| coin age | 1-7 days | 4 | +13.5% | 50% | learning |
| coin age | 6-24h | 5 | -4.0% | 40% | learning |
| coin age | 7-30 days | 1 | +21.5% | 100% | learning |
| coin age | over 30 days (old coin) | 3 | -25.7% | 0% | learning |
| coin age | under 1h | 5 | -55.7% | 0% | learning |
| coin age | unknown | 6 | -17.8% | 17% | learning |

A decision kind needs several winning days across different stories before it gets more money (evidence first).
