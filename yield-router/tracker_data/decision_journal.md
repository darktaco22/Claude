# Decision journal (updated 12-25 21:24 UTC)

What made and lost money, so we keep doing what pays consistently (owner 12-02). Paper books; $ net of costs.

## Today (2026-12-25): $ per book

| Book | $ today |
|---|---|
| short-term (closed trades) | +9.89 |
| operator (all) | -0.10 |
| experiment unhedged_multi | -0.14 |
| carry book | -1.27 |
| experiment trend_lp | -2.14 |
| experiment unhedged | -2.18 |
| operator attention (5 min) | -5.17 |
| experiment unhedged_park | -5.90 |
| experiment fast_switch | -6.55 |
| experiment spread3 | -7.91 |
| fast farm (5 min) | -27.06 |

## Today's closed decisions, best first

- +49.14  experiment unhedged_multi: ZEC-SOL LP (unhedged) held 51.0h, fees +7.93 (exit: day profit lock (day +$1.55 vs best +$5.77))
- +19.10  experiment unhedged_multi: HYPE-USDC LP (unhedged) held 100.0h, fees +4.42 (exit: day profit lock (day +$1.55 vs best +$5.77))
- +12.77  fast farm (5 min): MET-SOL LP + SOL short held 18.3h, fees +1.38 (exit: day profit lock (day +$14.29 vs best +$29.11))
- +9.11  short-term: NIO (nio) (exit: trailing stop +14%)
- +0.78  short-term: NIO (nio) (exit: time limit 12h)
- -0.17  operator hedged: cbBTC-SOL LP + hedge held 5.0h, fees +0.02 (exit: pays under 3x lending)
- -0.17  operator hedged: WBTC-SOL LP + hedge held 3.0h, fees +0.01 (exit: pays under 3x lending)
- -0.18  operator hedged: PUMP-SOL LP + hedge held 15.0h, fees +0.03 (exit: pays under 3x lending)
- -0.18  operator hedged: PUMP-SOL LP + hedge held 2.0h (exit: pays under 3x lending)
- -0.19  operator hedged: PUMP-SOL LP + hedge held 32.0h, fees +0.11 (exit: pays under 3x lending)
- -1.28  experiment spread3: PUMP-SOL LP + hedge held 41.0h, fees +1.15 (exit: pays under 3x lending)
- -1.35  experiment spread3: SOL-HYPE LP + hedge held 7.0h, fees +0.29 (exit: pays under 3x lending)
- -1.42  experiment spread3: cbBTC-SOL LP + hedge held 5.0h, fees +0.16 (exit: pays under 3x lending)
- -1.46  experiment spread3: WBTC-SOL LP + hedge held 5.0h, fees +0.10 (exit: pays under 3x lending)
- -1.52  experiment spread3: PUMP-SOL LP + hedge held 26.0h, fees +0.62 (exit: pays under 3x lending)
- -1.53  experiment spread3: PUMP-SOL LP + hedge held 2.0h, fees +0.01 (exit: pays under 3x lending)
- -1.62  experiment spread3: PUMP-USDC LP + hedge held 2.0h, fees +0.02 (exit: pays under 3x lending)
- -1.86  experiment unhedged_park: ZEC-SOL LP (unhedged) held 4.0h, fees +0.63 (exit: day profit lock (day +$0.52 vs best +$7.48))
- -2.26  experiment trend_lp: ZEC-SOL LP (unhedged) held 4.0h, fees +0.77 (exit: day profit lock (day +$-0.42 vs best +$8.03))
- -2.30  experiment unhedged: ZEC-SOL LP (unhedged) held 4.0h, fees +0.79 (exit: day profit lock (day +$-0.43 vs best +$8.19))
- -4.59  experiment fast_switch: PUMP-SOL LP + hedge held 21.0h, fees +1.50 (exit: pays under 3x lending)
- -4.74  experiment fast_switch: WBTC-SOL LP + hedge held 3.0h, fees +0.15 (exit: pays under 3x lending)
- -13.78  fast farm (5 min): PUMP-SOL LP + SOL short held 5.2h, fees +0.33 (exit: trading fading (last hour 33% of the 24h pace))

## Open now (unrealized, best first)

- +13.25  operator trades: zone short SOL
- -5.18  operator attention (5 min): SOL-HYPE for 19.8h, fees so far +0.91
- -13.29  fast farm (5 min): SOL-HYPE for 15.0h, fees so far +0.94

## Consistency by book (all days so far)

| Book | days | total $ | avg $/day | days up | worst day |
|---|---|---|---|---|---|
| experiment unhedged_multi | 18 | +199.57 | +11.09 | 13/18 | -22.69 |
| experiment unhedged | 24 | +244.14 | +10.17 | 15/24 | -53.91 |
| experiment trend_lp | 24 | +219.39 | +9.14 | 15/24 | -22.43 |
| experiment fast_switch | 24 | +120.70 | +5.03 | 15/24 | -12.92 |
| carry book | 24 | +79.60 | +3.32 | 16/24 | -11.16 |
| experiment spread3 | 24 | +56.37 | +2.35 | 18/24 | -7.91 |
| experiment unhedged_park | 24 | +9.98 | +0.42 | 12/24 | -49.29 |
| operator (all) | 24 | -87.72 | -3.65 | 12/24 | -39.27 |
| operator attention (5 min) | 22 | -95.01 | -4.32 | 11/22 | -45.03 |
| fast farm (5 min) | 22 | -177.74 | -8.08 | 8/22 | -72.90 |
| short-term (closed trades) | 20 | -253.23 | -12.66 | 8/20 | -136.29 |

## Which kinds of decision pay (all closed decisions)

| Decision | n | won | total $ | avg $ |
|---|---|---|---|---|
| experiment trend_lp: LP (unhedged), exit 'fees fading' | 25 | 12/25 | +144.07 | +5.76 |
| experiment fast_switch: LP + hedge, exit 'switched' | 24 | 8/24 | +130.51 | +5.44 |
| experiment trend_lp: LP (unhedged), exit 'switched' | 16 | 9/16 | +100.64 | +6.29 |
| experiment unhedged: LP (unhedged), exit 'took profit +8.8%' | 1 | 1/1 | +88.33 | +88.33 |
| short-term: (trend watch), exit 'trailing stop +135%' | 1 | 1/1 | +88.15 | +88.15 |
| experiment unhedged_multi: LP (unhedged), exit 'day profit lock' | 22 | 10/22 | +74.21 | +3.37 |
| experiment trend_lp: LP (unhedged), exit 'took profit +5.4%' | 1 | 1/1 | +52.25 | +52.25 |
| experiment unhedged: LP (unhedged), exit 'day profit lock' | 11 | 6/11 | +47.93 | +4.36 |
| short-term: (narrative), exit '+50% second target' | 2 | 2/2 | +47.73 | +23.87 |
| short-term: (trend watch), exit 'stop at entry' | 7 | 7/7 | +47.09 | +6.73 |
| experiment spread3: LP + hedge, exit 'pays under 3x lending' | 17 | 4/17 | +44.98 | +2.65 |
| experiment unhedged_multi: LP (unhedged), exit 'took profit +8.6%' | 1 | 1/1 | +41.76 | +41.76 |
| experiment unhedged: LP (unhedged), exit 'took profit +3.7%' | 1 | 1/1 | +41.48 | +41.48 |
| experiment unhedged_park: LP (unhedged), exit 'took profit +3.7%' | 1 | 1/1 | +36.99 | +36.99 |
| short-term: (trend watch), exit 'trailing stop +41%' | 1 | 1/1 | +34.55 | +34.55 |
| experiment unhedged: LP (unhedged), exit 'took profit +3.1%' | 1 | 1/1 | +29.58 | +29.58 |
| experiment unhedged_park: LP (unhedged), exit 'day profit lock' | 8 | 4/8 | +29.39 | +3.67 |
| experiment unhedged_park: LP (unhedged), exit 'took profit +3.1%' | 1 | 1/1 | +28.70 | +28.70 |
| experiment unhedged_multi: LP (unhedged), exit 'took profit +5.3%' | 1 | 1/1 | +26.53 | +26.53 |
| short-term: (trend watch), exit '+56% second target' | 1 | 1/1 | +26.35 | +26.35 |
| short-term: (trend watch), exit 'trailing stop +15%' | 3 | 3/3 | +21.78 | +7.26 |
| experiment unhedged: LP (unhedged), exit 'switched' | 14 | 9/14 | +21.75 | +1.55 |
| short-term: (trend watch), exit '+58% second target' | 1 | 1/1 | +21.49 | +21.49 |
| short-term: (trend watch), exit '+53% second target' | 1 | 1/1 | +21.46 | +21.46 |
| short-term: (lowcap), exit 'trailing stop +47%' | 1 | 1/1 | +21.14 | +21.14 |

## Lessons the long-term books act on (tracker_data/lessons.json)

389 LP decisions so far. Entry conditions = the pool's trading pace when we entered (spike >= 1.5x its 24h pace,
fading < 0.67x) and whether its story was in today's topics. 'avoid' blocks those entries; it needs >= 6 decisions, 2 pools, 2 days.

| Entry conditions | n | avg return | won | pools | days | $ | verdict |
|---|---|---|---|---|---|---|---|
| fading|story | 82 | +0.83% | 40% | 11 | 20 | +483.09 | learning |
| spike|no story | 57 | +0.15% | 39% | 17 | 19 | +134.10 | learning |
| steady|story | 59 | +0.27% | 51% | 14 | 20 | +105.96 | learning |
| fading|no story | 87 | +0.05% | 28% | 20 | 19 | +15.63 | learning |
| steady|no story | 45 | -0.08% | 33% | 13 | 15 | -92.89 | avoid |
| spike|story | 43 | -0.23% | 28% | 12 | 16 | -116.74 | avoid |

Vehicle per token (unhedged LP vs LP + SOL short; switches once each has >= 3 decisions):

- SOL: LP + SOL short 4x avg +0.09%, LP (unhedged) 26x avg +0.31% -> use LP (unhedged)
- ANT: LP (unhedged) 93x avg +0.98%, LP + SOL short 3x avg -1.94% -> use LP (unhedged)
- ZEC: LP (unhedged) 34x avg -0.60%, LP + SOL short 1x avg -2.86% (learning)
- MU: LP (unhedged) 13x avg -0.98% (learning)
- SKHY: LP (unhedged) 14x avg -0.72% (learning)
- WBTC: LP (unhedged) 8x avg -0.50%, LP + SOL short 1x avg -1.58% (learning)
- HYPE: LP (unhedged) 19x avg +0.04%, LP + SOL short 1x avg -0.56% (learning)
- MET: LP (unhedged) 5x avg +0.58%, LP + SOL short 3x avg +1.52% -> use LP + SOL short
- SPCX: LP (unhedged) 7x avg -0.36%, LP + SOL short 7x avg +0.07% -> use LP + SOL short
- NVDA: LP (unhedged) 12x avg +0.31% (learning)
- cbBTC: LP (unhedged) 5x avg +0.17% (learning)
- PUMP: LP (unhedged) 2x avg +0.88%, LP + SOL short 4x avg -0.53% (learning)
- JUP: LP + SOL short 6x avg +0.22% (learning)
- BRK.Bx: LP (unhedged) 3x avg +1.11%, LP + SOL short 1x avg +0.57% (learning)

Return by time held: 2-8h 126x avg -0.23%, <2h 76x avg -0.28%, >8h 187x avg +0.78%

## Short-term lessons (kind x market cap x news freshness; the live trader acts on these)

| Bucket | n | avg $ | won | coins | days | $ | verdict |
|---|---|---|---|---|---|---|---|
| nio|None|older | 30 | +2.02 | 53% | 1 | 17 | +60.45 | learning |
| narrative|micro (<$100k)|fresh | 2 | +12.04 | 50% | 2 | 2 | +24.08 | learning |
| narrative|small ($100k-1M)|older | 8 | +2.10 | 62% | 6 | 4 | +16.81 | favour |
| narrative|micro (<$100k)|older | 3 | +0.92 | 67% | 3 | 3 | +2.76 | learning |
| fast|None|older | 3 | +0.32 | 67% | 3 | 2 | +0.97 | learning |
| second wave|small ($100k-1M)|fresh | 2 | -1.08 | 50% | 1 | 2 | -2.17 | learning |
| trend watch|mid ($1-10M)|older | 1 | -2.17 | 0% | 1 | 1 | -2.17 | learning |
| narrative|large (>$10M)|older | 1 | -2.71 | 0% | 1 | 1 | -2.71 | learning |
| second wave|micro (<$100k)|fresh | 2 | -1.44 | 50% | 1 | 2 | -2.89 | learning |
| lowcap|small ($100k-1M)|fresh | 12 | -0.37 | 42% | 8 | 8 | -4.43 | learning |
| second wave|mid ($1-10M)|older | 1 | -8.12 | 0% | 1 | 1 | -8.12 | learning |
| viral|small ($100k-1M)|fresh | 1 | -10.14 | 0% | 1 | 1 | -10.14 | learning |
| second wave|micro (<$100k)|older | 1 | -10.99 | 0% | 1 | 1 | -10.99 | learning |
| narrative|small ($100k-1M)|fresh | 5 | -2.58 | 20% | 5 | 5 | -12.92 | learning |
| narrative|None|older | 5 | -2.66 | 20% | 5 | 2 | -13.31 | learning |
| narrative|mid ($1-10M)|fresh | 5 | -3.22 | 40% | 3 | 5 | -16.09 | learning |
| top story|small ($100k-1M)|older | 1 | -17.42 | 0% | 1 | 1 | -17.42 | learning |
| top story|micro (<$100k)|older | 2 | -9.09 | 0% | 1 | 2 | -18.18 | learning |
| viral|micro (<$100k)|fresh | 3 | -8.95 | 0% | 3 | 2 | -26.85 | learning |
| top story|mid ($1-10M)|older | 2 | -13.72 | 0% | 2 | 1 | -27.45 | learning |
| fast|mid ($1-10M)|fresh | 7 | -4.32 | 29% | 4 | 5 | -30.21 | learning |
| trend watch|small ($100k-1M)|older | 19 | -3.19 | 37% | 18 | 6 | -60.62 | learning |
| trend watch|micro (<$100k)|older | 65 | -1.41 | 37% | 55 | 11 | -91.63 | learning |

## Short-term lessons by coin age at the buy

| Coin age | n | avg $ | won | $ | verdict |
|---|---|---|---|---|---|
| 6-24h | 14 | -9.91 | 7% | -138.75 | avoid |
| 1-7 days | 44 | -0.05 | 39% | -2.32 | learning |
| over 30 days (old coin) | 47 | +0.39 | 47% | +18.21 | learning |
| 1-6h | 20 | -2.52 | 40% | -50.36 | learning |
| 7-30 days | 13 | -5.75 | 23% | -74.69 | avoid |
| under 1h | 2 | -11.72 | 0% | -23.44 | learning |

## Short-term lessons by narrative (owner 12-08: which stories bring the most profit)

| Narrative | real trades | won | real $ | verdict | practice trades | practice avg | practice won |
|---|---|---|---|---|---|---|---|
| NIO (SOL falling) | 30 | 53% | +60.45 | learning | 3 | +29.0% | 100% |
| AI / tech | 48 | 42% | +45.60 | learning | 397 | -6.0% | 37% |
| games / film / music | 3 | 67% | +1.85 | learning | 27 | -10.3% | 26% |
| animals | 1 | 0% | -2.67 | learning | 5 | +8.3% | 60% |
| no topic | 9 | 33% | -25.50 | avoid | 461 | -5.1% | 35% |
| viral X post | 13 | 38% | -31.26 | learning | 1106 | -9.4% | 34% |
| news about the coin | 13 | 31% | -53.96 | avoid | 95 | -13.0% | 27% |
| calendar / holiday | 4 | 0% | -54.93 | learning | 87 | -8.1% | 34% |
| other | 46 | 37% | -94.37 | learning | 461 | -8.0% | 32% |
| crypto / finance | 14 | 21% | -98.44 | learning | 159 | -2.7% | 33% |

| Story size at the buy | real trades | won | real $ | verdict | practice trades | practice avg |
|---|---|---|---|---|---|---|
| top 3 story | 6 | 0% | -80.86 | learning | 52 | -7.2% |
| story #4-10 | 65 | 40% | -40.82 | learning | 256 | -12.9% |
| story #11+ | 8 | 38% | -19.93 | learning | 33 | -14.1% |

## Viral watch lessons (1102 outcomes: real viral buys + every viral find shadow-traded under the viral rule)

| Condition | Value | n | avg return | won | verdict |
|---|---|---|---|---|---|
| views | 1-5M | 382 | -19.3% | 21% | avoid |
| views | 5M+ | 202 | -14.0% | 28% | avoid |
| views | under 1M (likes only) | 518 | -13.5% | 31% | avoid |
| post age | 6-24h | 168 | -20.5% | 29% | avoid |
| post age | over 24h | 628 | -15.7% | 25% | avoid |
| post age | under 6h | 52 | -24.3% | 21% | avoid |
| post age | unknown | 254 | -10.1% | 31% | avoid |
| coin 1h move | +30-100% | 159 | -23.1% | 24% | avoid |
| coin 1h move | over +100% | 345 | -23.8% | 26% | avoid |
| coin 1h move | under +30% | 598 | -8.8% | 28% | avoid |
| market cap | large (>$10M) | 17 | -14.7% | 24% | avoid |
| market cap | micro (<$100k) | 734 | -17.8% | 25% | avoid |
| market cap | mid ($1-10M) | 13 | -5.1% | 38% | learning |
| market cap | small ($100k-1M) | 84 | -14.2% | 31% | avoid |
| market cap | unknown | 254 | -10.1% | 31% | avoid |
| creator wallet | mass launcher (> 50 launches) | 373 | -10.9% | 28% | avoid |
| creator wallet | normal | 729 | -18.0% | 26% | avoid |
| momentum at signal | dipping | 215 | -15.1% | 22% | avoid |
| momentum at signal | rising | 887 | -15.7% | 28% | avoid |
| coin age | 1-6h | 82 | -32.9% | 20% | avoid |
| coin age | 1-7 days | 94 | -11.7% | 31% | avoid |
| coin age | 6-24h | 56 | -15.3% | 29% | avoid |
| coin age | 7-30 days | 101 | -8.0% | 28% | avoid |
| coin age | over 30 days (old coin) | 227 | -11.0% | 26% | avoid |
| coin age | under 1h | 275 | -23.4% | 25% | avoid |
| coin age | unknown | 267 | -10.3% | 30% | avoid |

A decision kind needs several winning days across different stories before it gets more money (evidence first).
