# Decision journal (updated 12-21 23:00 UTC)

What made and lost money, so we keep doing what pays consistently (owner 12-02). Paper books; $ net of costs.

## Today (2026-12-21): $ per book

| Book | $ today |
|---|---|
| experiment unhedged | +21.17 |
| experiment fast_switch | +11.19 |
| operator (all) | +4.84 |
| experiment spread3 | +3.45 |
| carry book | +2.20 |
| short-term (closed trades) | -2.20 |
| operator attention (5 min) | -5.74 |
| experiment trend_lp | -8.60 |
| experiment unhedged_multi | -18.65 |
| experiment unhedged_park | -20.04 |
| fast farm (5 min) | -22.43 |

## Today's closed decisions, best first

- +2.89  operator attention (5 min): MU-USDC LP (unhedged) held 5.6h, fees +0.08 (exit: pays under 3x lending)
- +2.54  experiment trend_lp: WBTC-SOL LP (unhedged) held 6.0h, fees +0.35 (exit: fees fading (4h rate under half the 24h rate))
- +1.51  experiment unhedged: SOL-USDC LP (unhedged) held 6.0h, fees +0.26 (exit: switched to HYPE-USDC)
- -1.62  operator attention (5 min): SKHY-USDC LP (unhedged) held 3.3h, fees +0.06 (exit: trading fading (last hour 8% of the 24h pace))
- -2.20  short-term: NIO (nio) (exit: time limit 12h)
- -2.38  fast farm (5 min): NVDA-USDC LP (unhedged) held 0.6h (exit: trading fading (last hour 0% of the 24h pace))
- -3.94  experiment unhedged_multi: SKHY-USDC LP (unhedged) held 5.0h, fees +0.02 (exit: pays under 3x lending)
- -5.12  experiment unhedged_multi: SOL-USDC LP (unhedged) held 12.0h, fees +0.20 (exit: SOL -5.9% in 24h: unhedged SOL pools paused)
- -5.37  fast farm (5 min): SKHY-USDC LP (unhedged) held 5.8h, fees +0.28 (exit: trading fading (last hour 8% of the 24h pace))
- -7.57  experiment unhedged: HYPE-USDC LP (unhedged) held 9.0h, fees +1.13 (exit: switched to ANT-SOL)
- -7.57  operator attention (5 min): NVDA-USDC LP (unhedged) held 8.6h, fees +0.33 (exit: trading fading (last hour 0% of the 24h pace))
- -7.62  experiment unhedged_park: SKHY-USDC LP (unhedged) held 5.0h, fees +0.03 (exit: pays under 3x lending)
- -9.29  experiment unhedged_multi: WBTC-SOL LP (unhedged) held 12.0h, fees +0.35 (exit: SOL -5.9% in 24h: unhedged SOL pools paused)
- -11.56  fast farm (5 min): MU-USDC LP (unhedged) held 8.7h, fees +0.83 (exit: trading fading (last hour 9% of the 24h pace))
- -12.29  experiment unhedged_park: ANT-SOL LP (unhedged) held 60.0h, fees +7.94 (exit: SOL -5.9% in 24h: unhedged SOL pools paused)
- -13.04  fast farm (5 min): WBTC-SOL LP + SOL short held 10.5h, fees +0.70 (exit: trading fading (last hour 33% of the 24h pace))
- -13.92  operator attention (5 min): SOL-HYPE LP (unhedged) held 12.2h, fees +1.23 (exit: trading fading (last hour 28% of the 24h pace))

## Open now (unrealized, best first)

- +35.78  experiment fast_switch: ANT-USDC for 103.0h, fees so far +41.39
- +27.23  experiment unhedged: ANT-SOL for 7.0h, fees so far +2.74
- +22.05  operator trades: zone short SOL
- +10.48  experiment spread3: ANT-SOL for 240.0h, fees so far +11.95
- +5.95  experiment spread3: SOL-HYPE for 238.0h, fees so far +6.52
- +2.95  experiment unhedged_multi: ANT-USDC for 4.0h, fees so far +0.03
- +1.89  experiment unhedged_park: HYPE-USDC for 4.0h, fees so far +0.26
- +1.54  fast farm (5 min): MET-SOL for 1.4h, fees so far +0.02
- +1.27  operator hedged: ANT-SOL for 239.0h, fees so far +1.46
- +0.47  experiment spread3: WBTC-SOL for 39.0h, fees so far +1.14
- +0.37  experiment unhedged_multi: MU-USDC for 4.0h, fees so far +0.04
- +0.05  operator hedged: WBTC-SOL for 39.0h, fees so far +0.13
- -3.63  experiment unhedged_multi: HYPE-USDC for 22.0h, fees so far +0.90
- -11.15  experiment trend_lp: HYPE-USDC for 16.0h, fees so far +1.96

## Consistency by book (all days so far)

| Book | days | total $ | avg $/day | days up | worst day |
|---|---|---|---|---|---|
| experiment unhedged | 20 | +266.41 | +13.32 | 13/20 | -53.91 |
| experiment trend_lp | 20 | +244.06 | +12.20 | 14/20 | -14.50 |
| experiment unhedged_multi | 14 | +131.98 | +9.43 | 11/14 | -18.65 |
| experiment fast_switch | 20 | +127.18 | +6.36 | 14/20 | -12.92 |
| experiment unhedged_park | 20 | +101.97 | +5.10 | 11/20 | -49.29 |
| carry book | 20 | +81.29 | +4.06 | 15/20 | -11.16 |
| experiment spread3 | 20 | +63.99 | +3.20 | 17/20 | -6.64 |
| operator (all) | 20 | -78.55 | -3.93 | 11/20 | -39.27 |
| operator attention (5 min) | 18 | -78.38 | -4.35 | 9/18 | -45.03 |
| fast farm (5 min) | 18 | -147.81 | -8.21 | 6/18 | -72.90 |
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

320 LP decisions so far. Entry conditions = the pool's trading pace when we entered (spike >= 1.5x its 24h pace,
fading < 0.67x) and whether its story was in today's topics. 'avoid' blocks those entries; it needs >= 6 decisions, 2 pools, 2 days.

| Entry conditions | n | avg return | won | pools | days | $ | verdict |
|---|---|---|---|---|---|---|---|
| fading|story | 66 | +0.86% | 38% | 10 | 16 | +404.08 | learning |
| spike|no story | 48 | +0.15% | 35% | 16 | 15 | +108.01 | learning |
| spike|story | 35 | +0.18% | 31% | 8 | 13 | +57.14 | learning |
| steady|story | 48 | +0.16% | 50% | 11 | 17 | +49.99 | learning |
| fading|no story | 67 | +0.09% | 30% | 16 | 16 | +18.78 | learning |
| steady|no story | 40 | -0.15% | 33% | 13 | 12 | -85.54 | avoid |

Vehicle per token (unhedged LP vs LP + SOL short; switches once each has >= 3 decisions):

- SOL: LP + SOL short 4x avg +0.09%, LP (unhedged) 26x avg +0.31% -> use LP (unhedged)
- ANT: LP (unhedged) 81x avg +1.12%, LP + SOL short 3x avg -1.94% -> use LP (unhedged)
- ZEC: LP (unhedged) 23x avg -0.76% (learning)
- MU: LP (unhedged) 12x avg -0.90% (learning)
- SKHY: LP (unhedged) 12x avg -0.59% (learning)
- WBTC: LP (unhedged) 6x avg -0.83%, LP + SOL short 1x avg -1.58% (learning)
- HYPE: LP (unhedged) 14x avg -0.12%, LP + SOL short 1x avg -0.56% (learning)
- MET: LP (unhedged) 4x avg +0.29%, LP + SOL short 1x avg +2.40% (learning)
- SPCX: LP (unhedged) 7x avg -0.36%, LP + SOL short 7x avg +0.07% -> use LP + SOL short
- NVDA: LP (unhedged) 12x avg +0.31% (learning)
- cbBTC: LP (unhedged) 5x avg +0.17% (learning)
- JUP: LP + SOL short 6x avg +0.22% (learning)
- PUMP: LP + SOL short 2x avg -0.39% (learning)
- BRK.Bx: LP (unhedged) 3x avg +1.11%, LP + SOL short 1x avg +0.57% (learning)

Return by time held: 2-8h 94x avg -0.15%, <2h 72x avg -0.26%, >8h 154x avg +0.79%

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
| AI / tech | 48 | 42% | +45.60 | learning | 293 | -6.1% | 37% |
| games / film / music | 3 | 67% | +1.85 | learning | 23 | -13.0% | 22% |
| animals | 1 | 0% | -2.67 | learning | 5 | +8.3% | 60% |
| no topic | 9 | 33% | -25.50 | avoid | 381 | -5.9% | 33% |
| viral X post | 13 | 38% | -31.26 | learning | 905 | -9.4% | 34% |
| news about the coin | 13 | 31% | -53.96 | avoid | 75 | -14.4% | 25% |
| calendar / holiday | 4 | 0% | -54.93 | learning | 58 | -6.1% | 36% |
| other | 46 | 37% | -94.37 | learning | 323 | -7.3% | 31% |
| crypto / finance | 14 | 21% | -98.44 | learning | 104 | +1.8% | 35% |

| Story size at the buy | real trades | won | real $ | verdict | practice trades | practice avg |
|---|---|---|---|---|---|---|
| top 3 story | 6 | 0% | -80.86 | learning | 40 | -9.6% |
| story #4-10 | 65 | 40% | -40.82 | learning | 182 | -12.8% |
| story #11+ | 8 | 38% | -19.93 | learning | 28 | -15.8% |

## Viral watch lessons (917 outcomes: real viral buys + every viral find shadow-traded under the viral rule)

| Condition | Value | n | avg return | won | verdict |
|---|---|---|---|---|---|
| views | 1-5M | 329 | -18.1% | 21% | avoid |
| views | 5M+ | 169 | -15.3% | 28% | avoid |
| views | under 1M (likes only) | 419 | -11.8% | 32% | avoid |
| post age | 6-24h | 147 | -20.1% | 29% | avoid |
| post age | over 24h | 520 | -14.3% | 27% | avoid |
| post age | under 6h | 45 | -25.6% | 16% | avoid |
| post age | unknown | 205 | -9.5% | 31% | avoid |
| coin 1h move | +30-100% | 137 | -20.2% | 25% | avoid |
| coin 1h move | over +100% | 290 | -22.4% | 27% | avoid |
| coin 1h move | under +30% | 490 | -8.6% | 28% | avoid |
| market cap | large (>$10M) | 14 | -17.0% | 29% | avoid |
| market cap | micro (<$100k) | 617 | -16.6% | 26% | avoid |
| market cap | mid ($1-10M) | 12 | -7.1% | 33% | avoid |
| market cap | small ($100k-1M) | 69 | -14.1% | 29% | avoid |
| market cap | unknown | 205 | -9.5% | 31% | avoid |
| creator wallet | mass launcher (> 50 launches) | 317 | -11.5% | 28% | avoid |
| creator wallet | normal | 600 | -16.4% | 27% | avoid |
| momentum at signal | dipping | 183 | -15.5% | 22% | avoid |
| momentum at signal | rising | 734 | -14.5% | 29% | avoid |
| coin age | 1-6h | 55 | -28.6% | 18% | avoid |
| coin age | 1-7 days | 81 | -10.4% | 32% | avoid |
| coin age | 6-24h | 52 | -13.9% | 29% | avoid |
| coin age | 7-30 days | 84 | -8.9% | 26% | avoid |
| coin age | over 30 days (old coin) | 190 | -12.2% | 26% | avoid |
| coin age | under 1h | 237 | -21.6% | 27% | avoid |
| coin age | unknown | 218 | -9.9% | 30% | avoid |

A decision kind needs several winning days across different stories before it gets more money (evidence first).
