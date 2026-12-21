# Decision journal (updated 12-21 19:18 UTC)

What made and lost money, so we keep doing what pays consistently (owner 12-02). Paper books; $ net of costs.

## Today (2026-12-21): $ per book

| Book | $ today |
|---|---|
| experiment fast_switch | +10.50 |
| operator (all) | +6.81 |
| experiment spread3 | +2.90 |
| carry book | +1.68 |
| experiment unhedged | +1.32 |
| short-term (closed trades) | -2.20 |
| operator attention (5 min) | -2.90 |
| experiment trend_lp | -12.61 |
| fast farm (5 min) | -20.43 |
| experiment unhedged_park | -23.56 |
| experiment unhedged_multi | -24.64 |

## Today's closed decisions, best first

- +2.89  operator attention (5 min): MU-USDC LP (unhedged) held 5.6h, fees +0.08 (exit: pays under 3x lending)
- +2.54  experiment trend_lp: WBTC-SOL LP (unhedged) held 6.0h, fees +0.35 (exit: fees fading (4h rate under half the 24h rate))
- +1.51  experiment unhedged: SOL-USDC LP (unhedged) held 6.0h, fees +0.26 (exit: switched to HYPE-USDC)
- -1.62  operator attention (5 min): SKHY-USDC LP (unhedged) held 3.3h, fees +0.06 (exit: trading fading (last hour 8% of the 24h pace))
- -2.20  short-term: NIO (nio) (exit: time limit 12h)
- -3.94  experiment unhedged_multi: SKHY-USDC LP (unhedged) held 5.0h, fees +0.02 (exit: pays under 3x lending)
- -5.12  experiment unhedged_multi: SOL-USDC LP (unhedged) held 12.0h, fees +0.20 (exit: SOL -5.9% in 24h: unhedged SOL pools paused)
- -5.37  fast farm (5 min): SKHY-USDC LP (unhedged) held 5.8h, fees +0.28 (exit: trading fading (last hour 8% of the 24h pace))
- -7.57  experiment unhedged: HYPE-USDC LP (unhedged) held 9.0h, fees +1.13 (exit: switched to ANT-SOL)
- -7.62  experiment unhedged_park: SKHY-USDC LP (unhedged) held 5.0h, fees +0.03 (exit: pays under 3x lending)
- -9.29  experiment unhedged_multi: WBTC-SOL LP (unhedged) held 12.0h, fees +0.35 (exit: SOL -5.9% in 24h: unhedged SOL pools paused)
- -12.29  experiment unhedged_park: ANT-SOL LP (unhedged) held 60.0h, fees +7.94 (exit: SOL -5.9% in 24h: unhedged SOL pools paused)
- -13.04  fast farm (5 min): WBTC-SOL LP + SOL short held 10.5h, fees +0.70 (exit: trading fading (last hour 33% of the 24h pace))
- -13.92  operator attention (5 min): SOL-HYPE LP (unhedged) held 12.2h, fees +1.23 (exit: trading fading (last hour 28% of the 24h pace))

## Open now (unrealized, best first)

- +35.09  experiment fast_switch: ANT-USDC for 99.3h, fees so far +40.56
- +24.07  operator trades: zone short SOL
- +10.20  experiment spread3: ANT-SOL for 236.3h, fees so far +11.69
- +7.38  experiment unhedged: ANT-SOL for 3.3h, fees so far +1.67
- +5.82  experiment spread3: SOL-HYPE for 234.3h, fees so far +6.40
- +1.24  operator hedged: ANT-SOL for 235.3h, fees so far +1.42
- +0.33  experiment spread3: WBTC-SOL for 35.3h, fees so far +1.01
- +0.04  operator hedged: WBTC-SOL for 35.3h, fees so far +0.11
- -0.33  experiment unhedged_multi: MU-USDC for 0.3h
- -0.51  experiment unhedged_multi: ANT-USDC for 0.3h
- -1.64  experiment unhedged_park: HYPE-USDC for 0.3h
- -4.71  operator attention (5 min): NVDA-USDC for 7.2h, fees so far +0.28
- -5.45  experiment unhedged_multi: HYPE-USDC for 18.3h, fees so far +0.77
- -10.39  fast farm (5 min): MU-USDC for 8.0h, fees so far +0.81
- -15.16  experiment trend_lp: HYPE-USDC for 12.3h, fees so far +1.67

## Consistency by book (all days so far)

| Book | days | total $ | avg $/day | days up | worst day |
|---|---|---|---|---|---|
| experiment unhedged | 20 | +246.56 | +12.33 | 13/20 | -53.91 |
| experiment trend_lp | 20 | +240.05 | +12.00 | 14/20 | -14.50 |
| experiment unhedged_multi | 14 | +125.99 | +9.00 | 11/14 | -24.64 |
| experiment fast_switch | 20 | +126.49 | +6.32 | 14/20 | -12.92 |
| experiment unhedged_park | 20 | +98.45 | +4.92 | 11/20 | -49.29 |
| carry book | 20 | +80.77 | +4.04 | 15/20 | -11.16 |
| experiment spread3 | 20 | +63.44 | +3.17 | 17/20 | -6.64 |
| operator (all) | 20 | -76.58 | -3.83 | 11/20 | -39.27 |
| operator attention (5 min) | 18 | -75.54 | -4.20 | 9/18 | -45.03 |
| fast farm (5 min) | 18 | -145.81 | -8.10 | 6/18 | -72.90 |
| short-term (closed trades) | 17 | -247.73 | -14.57 | 7/17 | -136.29 |

## Which kinds of decision pay (all closed decisions)

| Decision | n | won | total $ | avg $ |
|---|---|---|---|---|
| experiment trend_lp: LP (unhedged), exit 'fees fading' | 20 | 11/20 | +191.74 | +9.59 |
| experiment fast_switch: LP + hedge, exit 'switched' | 22 | 7/22 | +96.59 | +4.39 |
| experiment unhedged: LP (unhedged), exit 'took profit +8.8%' | 1 | 1/1 | +88.33 | +88.33 |
| short-term: (trend watch), exit 'trailing stop +135%' | 1 | 1/1 | +88.15 | +88.15 |
| experiment unhedged: LP (unhedged), exit 'switched' | 13 | 9/13 | +61.76 | +4.75 |
| experiment trend_lp: LP (unhedged), exit 'took profit +5.4%' | 1 | 1/1 | +52.25 | +52.25 |
| short-term: (narrative), exit '+50% second target' | 2 | 2/2 | +47.73 | +23.87 |
| short-term: (trend watch), exit 'stop at entry' | 7 | 7/7 | +47.09 | +6.73 |
| experiment spread3: LP + hedge, exit 'pays under 3x lending' | 5 | 2/5 | +42.70 | +8.54 |
| experiment unhedged_multi: LP (unhedged), exit 'took profit +8.6%' | 1 | 1/1 | +41.76 | +41.76 |
| experiment unhedged: LP (unhedged), exit 'took profit +3.7%' | 1 | 1/1 | +41.48 | +41.48 |
| experiment trend_lp: LP (unhedged), exit 'switched' | 14 | 7/14 | +40.47 | +2.89 |
| experiment unhedged_park: LP (unhedged), exit 'took profit +3.7%' | 1 | 1/1 | +36.99 | +36.99 |
| short-term: (trend watch), exit 'trailing stop +41%' | 1 | 1/1 | +34.55 | +34.55 |
| experiment unhedged: LP (unhedged), exit 'took profit +3.1%' | 1 | 1/1 | +29.58 | +29.58 |
| experiment unhedged_park: LP (unhedged), exit 'took profit +3.1%' | 1 | 1/1 | +28.70 | +28.70 |
| experiment unhedged_park: LP (unhedged), exit 'switched' | 13 | 8/13 | +28.06 | +2.16 |
| experiment unhedged_multi: LP (unhedged), exit 'took profit +5.3%' | 1 | 1/1 | +26.53 | +26.53 |
| short-term: (trend watch), exit '+56% second target' | 1 | 1/1 | +26.35 | +26.35 |
| short-term: (trend watch), exit 'trailing stop +15%' | 3 | 3/3 | +21.78 | +7.26 |
| short-term: (trend watch), exit '+58% second target' | 1 | 1/1 | +21.49 | +21.49 |
| short-term: (trend watch), exit '+53% second target' | 1 | 1/1 | +21.46 | +21.46 |
| short-term: (lowcap), exit 'trailing stop +47%' | 1 | 1/1 | +21.14 | +21.14 |
| short-term: (nio), exit 'trailing stop +19%' | 1 | 1/1 | +19.95 | +19.95 |
| short-term: (narrative), exit 'trailing stop +102%' | 1 | 1/1 | +19.53 | +19.53 |

## Lessons the long-term books act on (tracker_data/lessons.json)

317 LP decisions so far. Entry conditions = the pool's trading pace when we entered (spike >= 1.5x its 24h pace,
fading < 0.67x) and whether its story was in today's topics. 'avoid' blocks those entries; it needs >= 6 decisions, 2 pools, 2 days.

| Entry conditions | n | avg return | won | pools | days | $ | verdict |
|---|---|---|---|---|---|---|---|
| fading|story | 66 | +0.86% | 38% | 10 | 16 | +404.08 | learning |
| spike|no story | 47 | +0.18% | 36% | 16 | 15 | +119.57 | learning |
| spike|story | 34 | +0.22% | 32% | 8 | 12 | +64.71 | learning |
| steady|story | 47 | +0.17% | 51% | 11 | 16 | +52.37 | learning |
| fading|no story | 67 | +0.09% | 30% | 16 | 16 | +18.78 | learning |
| steady|no story | 40 | -0.15% | 33% | 13 | 12 | -85.54 | avoid |

Vehicle per token (unhedged LP vs LP + SOL short; switches once each has >= 3 decisions):

- SOL: LP + SOL short 4x avg +0.09%, LP (unhedged) 26x avg +0.31% -> use LP (unhedged)
- ANT: LP (unhedged) 81x avg +1.12%, LP + SOL short 3x avg -1.94% -> use LP (unhedged)
- ZEC: LP (unhedged) 23x avg -0.76% (learning)
- MU: LP (unhedged) 11x avg -0.85% (learning)
- SKHY: LP (unhedged) 12x avg -0.59% (learning)
- WBTC: LP (unhedged) 6x avg -0.83%, LP + SOL short 1x avg -1.58% (learning)
- HYPE: LP (unhedged) 14x avg -0.12%, LP + SOL short 1x avg -0.56% (learning)
- MET: LP (unhedged) 4x avg +0.29%, LP + SOL short 1x avg +2.40% (learning)
- SPCX: LP (unhedged) 7x avg -0.36%, LP + SOL short 7x avg +0.07% -> use LP + SOL short
- NVDA: LP (unhedged) 10x avg +0.54% (learning)
- cbBTC: LP (unhedged) 5x avg +0.17% (learning)
- JUP: LP + SOL short 6x avg +0.22% (learning)
- PUMP: LP + SOL short 2x avg -0.39% (learning)
- BRK.Bx: LP (unhedged) 3x avg +1.11%, LP + SOL short 1x avg +0.57% (learning)

Return by time held: 2-8h 94x avg -0.15%, <2h 71x avg -0.26%, >8h 152x avg +0.82%

## Short-term lessons (kind x market cap x news freshness; the live trader acts on these)

| Bucket | n | avg $ | won | coins | days | $ | verdict |
|---|---|---|---|---|---|---|---|
| nio|None|older | 25 | +2.64 | 56% | 1 | 14 | +65.95 | learning |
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
| NIO (SOL falling) | 25 | 56% | +65.95 | learning | 2 | +32.9% | 100% |
| AI / tech | 48 | 42% | +45.60 | learning | 290 | -5.9% | 37% |
| games / film / music | 3 | 67% | +1.85 | learning | 23 | -13.0% | 22% |
| animals | 1 | 0% | -2.67 | learning | 5 | +8.3% | 60% |
| no topic | 9 | 33% | -25.50 | avoid | 379 | -5.8% | 33% |
| viral X post | 13 | 38% | -31.26 | learning | 892 | -9.7% | 34% |
| news about the coin | 13 | 31% | -53.96 | avoid | 74 | -14.7% | 24% |
| calendar / holiday | 4 | 0% | -54.93 | learning | 57 | -6.6% | 35% |
| other | 46 | 37% | -94.37 | learning | 319 | -7.1% | 31% |
| crypto / finance | 14 | 21% | -98.44 | learning | 98 | +2.0% | 35% |

| Story size at the buy | real trades | won | real $ | verdict | practice trades | practice avg |
|---|---|---|---|---|---|---|
| top 3 story | 6 | 0% | -80.86 | learning | 40 | -9.6% |
| story #4-10 | 65 | 40% | -40.82 | learning | 176 | -12.3% |
| story #11+ | 8 | 38% | -19.93 | learning | 26 | -18.2% |

## Viral watch lessons (903 outcomes: real viral buys + every viral find shadow-traded under the viral rule)

| Condition | Value | n | avg return | won | verdict |
|---|---|---|---|---|---|
| views | 1-5M | 324 | -17.7% | 21% | avoid |
| views | 5M+ | 166 | -15.3% | 28% | avoid |
| views | under 1M (likes only) | 413 | -11.9% | 32% | avoid |
| post age | 6-24h | 145 | -20.0% | 29% | avoid |
| post age | over 24h | 511 | -14.1% | 27% | avoid |
| post age | under 6h | 44 | -25.6% | 16% | avoid |
| post age | unknown | 203 | -9.8% | 31% | avoid |
| coin 1h move | +30-100% | 135 | -19.6% | 25% | avoid |
| coin 1h move | over +100% | 286 | -22.4% | 27% | avoid |
| coin 1h move | under +30% | 482 | -8.6% | 29% | avoid |
| market cap | large (>$10M) | 14 | -17.0% | 29% | avoid |
| market cap | micro (<$100k) | 605 | -16.4% | 26% | avoid |
| market cap | mid ($1-10M) | 12 | -7.1% | 33% | avoid |
| market cap | small ($100k-1M) | 69 | -14.1% | 29% | avoid |
| market cap | unknown | 203 | -9.8% | 31% | avoid |
| creator wallet | mass launcher (> 50 launches) | 312 | -11.3% | 29% | avoid |
| creator wallet | normal | 591 | -16.4% | 27% | avoid |
| momentum at signal | dipping | 177 | -15.3% | 23% | avoid |
| momentum at signal | rising | 726 | -14.4% | 29% | avoid |
| coin age | 1-6h | 54 | -28.7% | 19% | avoid |
| coin age | 1-7 days | 79 | -9.0% | 33% | avoid |
| coin age | 6-24h | 50 | -14.3% | 28% | avoid |
| coin age | 7-30 days | 83 | -8.9% | 27% | avoid |
| coin age | over 30 days (old coin) | 187 | -12.1% | 26% | avoid |
| coin age | under 1h | 234 | -21.6% | 27% | avoid |
| coin age | unknown | 216 | -10.1% | 30% | avoid |

A decision kind needs several winning days across different stories before it gets more money (evidence first).
