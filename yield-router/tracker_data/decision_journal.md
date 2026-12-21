# Decision journal (updated 12-21 14:36 UTC)

What made and lost money, so we keep doing what pays consistently (owner 12-02). Paper books; $ net of costs.

## Today (2026-12-21): $ per book

| Book | $ today |
|---|---|
| experiment fast_switch | +5.99 |
| operator (all) | +5.80 |
| experiment spread3 | +1.37 |
| carry book | +1.15 |
| operator attention (5 min) | -1.03 |
| short-term (closed trades) | -2.20 |
| experiment trend_lp | -3.61 |
| experiment unhedged | -4.60 |
| fast farm (5 min) | -13.54 |
| experiment unhedged_park | -15.96 |
| experiment unhedged_multi | -16.62 |

## Today's closed decisions, best first

- +2.89  operator attention (5 min): MU-USDC LP (unhedged) held 5.6h, fees +0.08 (exit: pays under 3x lending)
- +2.54  experiment trend_lp: WBTC-SOL LP (unhedged) held 6.0h, fees +0.35 (exit: fees fading (4h rate under half the 24h rate))
- +1.51  experiment unhedged: SOL-USDC LP (unhedged) held 6.0h, fees +0.26 (exit: switched to HYPE-USDC)
- -1.62  operator attention (5 min): SKHY-USDC LP (unhedged) held 3.3h, fees +0.06 (exit: trading fading (last hour 8% of the 24h pace))
- -2.20  short-term: NIO (nio) (exit: time limit 12h)
- -5.12  experiment unhedged_multi: SOL-USDC LP (unhedged) held 12.0h, fees +0.20 (exit: SOL -5.9% in 24h: unhedged SOL pools paused)
- -5.37  fast farm (5 min): SKHY-USDC LP (unhedged) held 5.8h, fees +0.28 (exit: trading fading (last hour 8% of the 24h pace))
- -9.29  experiment unhedged_multi: WBTC-SOL LP (unhedged) held 12.0h, fees +0.35 (exit: SOL -5.9% in 24h: unhedged SOL pools paused)
- -12.29  experiment unhedged_park: ANT-SOL LP (unhedged) held 60.0h, fees +7.94 (exit: SOL -5.9% in 24h: unhedged SOL pools paused)
- -13.04  fast farm (5 min): WBTC-SOL LP + SOL short held 10.5h, fees +0.70 (exit: trading fading (last hour 33% of the 24h pace))
- -13.92  operator attention (5 min): SOL-HYPE LP (unhedged) held 12.2h, fees +1.23 (exit: trading fading (last hour 28% of the 24h pace))

## Open now (unrealized, best first)

- +30.58  experiment fast_switch: ANT-USDC for 94.6h, fees so far +35.83
- +23.22  operator trades: zone short SOL
- +9.04  experiment spread3: ANT-SOL for 231.6h, fees so far +10.54
- +5.65  experiment spread3: SOL-HYPE for 229.6h, fees so far +6.25
- +1.10  operator hedged: ANT-SOL for 230.6h, fees so far +1.28
- +0.13  experiment spread3: WBTC-SOL for 30.6h, fees so far +0.82
- +0.01  operator hedged: WBTC-SOL for 30.6h, fees so far +0.09
- -0.85  experiment unhedged_multi: SKHY-USDC for 0.6h
- -1.37  experiment unhedged_multi: HYPE-USDC for 13.6h, fees so far +0.34
- -1.65  experiment unhedged_park: SKHY-USDC for 0.6h
- -2.85  operator attention (5 min): NVDA-USDC for 2.5h, fees so far +0.07
- -3.51  fast farm (5 min): MU-USDC for 3.3h, fees so far +0.11
- -6.11  experiment unhedged: HYPE-USDC for 7.6h, fees so far +0.72
- -6.15  experiment trend_lp: HYPE-USDC for 7.6h, fees so far +0.73

## Consistency by book (all days so far)

| Book | days | total $ | avg $/day | days up | worst day |
|---|---|---|---|---|---|
| experiment trend_lp | 20 | +249.05 | +12.45 | 14/20 | -14.50 |
| experiment unhedged | 20 | +240.64 | +12.03 | 12/20 | -53.91 |
| experiment unhedged_multi | 14 | +134.01 | +9.57 | 11/14 | -16.62 |
| experiment fast_switch | 20 | +121.98 | +6.10 | 14/20 | -12.92 |
| experiment unhedged_park | 20 | +106.05 | +5.30 | 11/20 | -49.29 |
| carry book | 20 | +80.24 | +4.01 | 15/20 | -11.16 |
| experiment spread3 | 20 | +61.91 | +3.10 | 17/20 | -6.64 |
| operator (all) | 20 | -77.59 | -3.88 | 11/20 | -39.27 |
| operator attention (5 min) | 18 | -73.67 | -4.09 | 9/18 | -45.03 |
| fast farm (5 min) | 18 | -138.92 | -7.72 | 6/18 | -72.90 |
| short-term (closed trades) | 17 | -247.73 | -14.57 | 7/17 | -136.29 |

## Which kinds of decision pay (all closed decisions)

| Decision | n | won | total $ | avg $ |
|---|---|---|---|---|
| experiment trend_lp: LP (unhedged), exit 'fees fading' | 20 | 11/20 | +191.74 | +9.59 |
| experiment fast_switch: LP + hedge, exit 'switched' | 22 | 7/22 | +96.59 | +4.39 |
| experiment unhedged: LP (unhedged), exit 'took profit +8.8%' | 1 | 1/1 | +88.33 | +88.33 |
| short-term: (trend watch), exit 'trailing stop +135%' | 1 | 1/1 | +88.15 | +88.15 |
| experiment unhedged: LP (unhedged), exit 'switched' | 12 | 9/12 | +69.33 | +5.78 |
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

314 LP decisions so far. Entry conditions = the pool's trading pace when we entered (spike >= 1.5x its 24h pace,
fading < 0.67x) and whether its story was in today's topics. 'avoid' blocks those entries; it needs >= 6 decisions, 2 pools, 2 days.

| Entry conditions | n | avg return | won | pools | days | $ | verdict |
|---|---|---|---|---|---|---|---|
| fading|story | 66 | +0.86% | 38% | 10 | 16 | +404.08 | learning |
| spike|no story | 45 | +0.22% | 38% | 16 | 15 | +131.13 | learning |
| spike|story | 34 | +0.22% | 32% | 8 | 12 | +64.71 | learning |
| steady|story | 47 | +0.17% | 51% | 11 | 16 | +52.37 | learning |
| fading|no story | 67 | +0.09% | 30% | 16 | 16 | +18.78 | learning |
| steady|no story | 39 | -0.14% | 33% | 13 | 12 | -77.97 | avoid |

Vehicle per token (unhedged LP vs LP + SOL short; switches once each has >= 3 decisions):

- SOL: LP + SOL short 4x avg +0.09%, LP (unhedged) 26x avg +0.31% -> use LP (unhedged)
- ANT: LP (unhedged) 81x avg +1.12%, LP + SOL short 3x avg -1.94% -> use LP (unhedged)
- ZEC: LP (unhedged) 23x avg -0.76% (learning)
- MU: LP (unhedged) 11x avg -0.85% (learning)
- SKHY: LP (unhedged) 10x avg -0.57% (learning)
- WBTC: LP (unhedged) 6x avg -0.83%, LP + SOL short 1x avg -1.58% (learning)
- MET: LP (unhedged) 4x avg +0.29%, LP + SOL short 1x avg +2.40% (learning)
- HYPE: LP (unhedged) 13x avg -0.09%, LP + SOL short 1x avg -0.56% (learning)
- SPCX: LP (unhedged) 7x avg -0.36%, LP + SOL short 7x avg +0.07% -> use LP + SOL short
- NVDA: LP (unhedged) 10x avg +0.54% (learning)
- cbBTC: LP (unhedged) 5x avg +0.17% (learning)
- JUP: LP + SOL short 6x avg +0.22% (learning)
- PUMP: LP + SOL short 2x avg -0.39% (learning)
- BRK.Bx: LP (unhedged) 3x avg +1.11%, LP + SOL short 1x avg +0.57% (learning)

Return by time held: 2-8h 92x avg -0.14%, <2h 71x avg -0.26%, >8h 151x avg +0.83%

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
| AI / tech | 48 | 42% | +45.60 | learning | 285 | -5.8% | 37% |
| games / film / music | 3 | 67% | +1.85 | learning | 23 | -13.0% | 22% |
| animals | 1 | 0% | -2.67 | learning | 5 | +8.3% | 60% |
| no topic | 9 | 33% | -25.50 | avoid | 378 | -5.8% | 33% |
| viral X post | 13 | 38% | -31.26 | learning | 869 | -9.9% | 34% |
| news about the coin | 13 | 31% | -53.96 | avoid | 73 | -14.5% | 25% |
| calendar / holiday | 4 | 0% | -54.93 | learning | 56 | -6.2% | 36% |
| other | 46 | 37% | -94.37 | learning | 309 | -7.1% | 31% |
| crypto / finance | 14 | 21% | -98.44 | learning | 96 | +2.3% | 34% |

| Story size at the buy | real trades | won | real $ | verdict | practice trades | practice avg |
|---|---|---|---|---|---|---|
| top 3 story | 6 | 0% | -80.86 | learning | 40 | -9.6% |
| story #4-10 | 65 | 40% | -40.82 | learning | 172 | -12.2% |
| story #11+ | 8 | 38% | -19.93 | learning | 26 | -18.2% |

## Viral watch lessons (884 outcomes: real viral buys + every viral find shadow-traded under the viral rule)

| Condition | Value | n | avg return | won | verdict |
|---|---|---|---|---|---|
| views | 1-5M | 319 | -17.8% | 21% | avoid |
| views | 5M+ | 164 | -15.5% | 28% | avoid |
| views | under 1M (likes only) | 401 | -11.4% | 33% | avoid |
| post age | 6-24h | 141 | -19.1% | 30% | avoid |
| post age | over 24h | 501 | -14.2% | 27% | avoid |
| post age | under 6h | 44 | -25.6% | 16% | avoid |
| post age | unknown | 198 | -9.3% | 32% | avoid |
| coin 1h move | +30-100% | 129 | -18.7% | 26% | avoid |
| coin 1h move | over +100% | 284 | -22.4% | 27% | avoid |
| coin 1h move | under +30% | 471 | -8.5% | 29% | avoid |
| market cap | large (>$10M) | 14 | -17.0% | 29% | avoid |
| market cap | micro (<$100k) | 592 | -16.3% | 26% | avoid |
| market cap | mid ($1-10M) | 12 | -7.1% | 33% | avoid |
| market cap | small ($100k-1M) | 68 | -14.2% | 29% | avoid |
| market cap | unknown | 198 | -9.3% | 32% | avoid |
| creator wallet | mass launcher (> 50 launches) | 306 | -11.3% | 28% | avoid |
| creator wallet | normal | 578 | -16.2% | 28% | avoid |
| momentum at signal | dipping | 175 | -15.5% | 22% | avoid |
| momentum at signal | rising | 709 | -14.2% | 29% | avoid |
| coin age | 1-6h | 53 | -29.0% | 19% | avoid |
| coin age | 1-7 days | 77 | -9.1% | 32% | avoid |
| coin age | 6-24h | 46 | -11.8% | 30% | avoid |
| coin age | 7-30 days | 81 | -9.2% | 26% | avoid |
| coin age | over 30 days (old coin) | 185 | -12.2% | 26% | avoid |
| coin age | under 1h | 231 | -21.6% | 27% | avoid |
| coin age | unknown | 211 | -9.6% | 31% | avoid |

A decision kind needs several winning days across different stories before it gets more money (evidence first).
