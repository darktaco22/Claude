# Decision journal (updated 12-24 23:16 UTC)

What made and lost money, so we keep doing what pays consistently (owner 12-02). Paper books; $ net of costs.

## Today (2026-12-24): $ per book

| Book | $ today |
|---|---|
| experiment unhedged_multi | +55.42 |
| experiment trend_lp | +26.14 |
| experiment unhedged | +20.59 |
| fast farm (5 min) | +15.17 |
| operator attention (5 min) | +3.41 |
| experiment unhedged_park | +2.51 |
| carry book | -3.43 |
| experiment fast_switch | -3.59 |
| experiment spread3 | -3.95 |
| operator (all) | -6.17 |

## Today's closed decisions, best first

- +39.27  experiment trend_lp: PUMP-SOL LP (unhedged) held 7.0h, fees +1.24 (exit: switched to ANT-SOL)
- +25.28  experiment unhedged: ANT-SOL LP (unhedged) held 17.0h, fees +6.53 (exit: day profit lock (day +$22.43 vs best +$51.02))
- +20.90  experiment trend_lp: MET-SOL LP (unhedged) held 2.0h, fees +0.28 (exit: switched to PUMP-SOL)
- +20.71  experiment unhedged_park: ANT-SOL LP (unhedged) held 17.0h, fees +5.35 (exit: day profit lock (day +$18.37 vs best +$41.79))
- +8.61  fast farm (5 min): HYPE-USDC LP (unhedged) held 12.7h, fees +0.74 (exit: trading fading (last hour 24% of the 24h pace))
- +4.66  experiment fast_switch: ZEC-SOL LP + hedge held 40.0h, fees +13.36 (exit: pays under 3x lending)
- +3.60  operator attention (5 min): ZEC-USDC LP (unhedged) held 4.7h, fees +0.36 (exit: day profit lock (day +$4.18 vs best +$8.52))
- +1.25  experiment spread3: ZEC-SOL LP + hedge held 39.0h, fees +4.17 (exit: pays under 3x lending)
- +0.14  operator hedged: ZEC-SOL LP + hedge held 39.0h, fees +0.46 (exit: pays under 3x lending)
- +0.03  operator attention (5 min): HYPE-USDC LP (unhedged) held 3.2h, fees +0.04 (exit: trading fading (last hour 24% of the 24h pace))
- -0.16  operator hedged: SOL-HYPE LP + hedge held 9.0h, fees +0.02 (exit: pays under 3x lending)
- -1.30  experiment spread3: SOL-HYPE LP + hedge held 10.0h, fees +0.14 (exit: pays under 3x lending)
- -1.41  experiment trend_lp: ANT-SOL LP (unhedged) held 7.0h, fees +1.86 (exit: fees fading (4h rate under half the 24h rate))
- -1.54  experiment spread3: WBTC-SOL LP + hedge held 6.0h, fees +0.15 (exit: pays under 3x lending)
- -4.20  experiment unhedged_multi: MU-USDC LP (unhedged) held 58.0h, fees +0.65 (exit: pays under 3x lending)
- -28.01  experiment trend_lp: ANT-SOL LP (unhedged) held 3.0h, fees +2.00 (exit: day profit lock (day +$27.94 vs best +$55.97))
- -39.22  experiment unhedged_park: ZEC-SOL LP (unhedged) held 25.0h, fees +11.27 (exit: switched to ANT-SOL)
- -40.01  experiment unhedged: ZEC-SOL LP (unhedged) held 24.0h, fees +12.17 (exit: switched to ANT-SOL)

## Open now (unrealized, best first)

- +49.29  experiment unhedged_multi: ZEC-SOL for 45.3h, fees so far +7.33
- +18.16  experiment unhedged_multi: HYPE-USDC for 94.3h, fees so far +4.33
- +15.52  fast farm (5 min): MET-SOL for 17.3h, fees so far +1.26
- +12.64  operator trades: zone short SOL
- -0.08  operator hedged: PUMP-SOL for 7.3h, fees so far +0.01
- -0.09  operator hedged: PUMP-SOL for 18.3h, fees so far +0.07
- -0.48  experiment spread3: PUMP-SOL for 27.3h, fees so far +0.81
- -0.64  experiment spread3: SOL-HYPE for 1.3h, fees so far +0.10
- -0.66  experiment spread3: PUMP-SOL for 18.3h, fees so far +0.48
- -2.07  experiment fast_switch: PUMP-SOL for 7.3h, fees so far +0.48

## Consistency by book (all days so far)

| Book | days | total $ | avg $/day | days up | worst day |
|---|---|---|---|---|---|
| experiment unhedged_multi | 17 | +198.66 | +11.69 | 13/17 | -22.69 |
| experiment unhedged | 23 | +246.31 | +10.71 | 15/23 | -53.91 |
| experiment trend_lp | 23 | +221.52 | +9.63 | 15/23 | -22.43 |
| experiment fast_switch | 23 | +127.93 | +5.56 | 15/23 | -12.92 |
| carry book | 23 | +81.81 | +3.56 | 16/23 | -11.16 |
| experiment spread3 | 23 | +64.75 | +2.82 | 18/23 | -6.64 |
| experiment unhedged_park | 23 | +15.88 | +0.69 | 12/23 | -49.29 |
| operator (all) | 23 | -87.62 | -3.81 | 12/23 | -39.27 |
| operator attention (5 min) | 21 | -89.85 | -4.28 | 11/21 | -45.03 |
| fast farm (5 min) | 21 | -147.93 | -7.04 | 8/21 | -72.90 |
| short-term (closed trades) | 19 | -263.12 | -13.85 | 7/19 | -136.29 |

## Which kinds of decision pay (all closed decisions)

| Decision | n | won | total $ | avg $ |
|---|---|---|---|---|
| experiment trend_lp: LP (unhedged), exit 'fees fading' | 25 | 12/25 | +144.07 | +5.76 |
| experiment fast_switch: LP + hedge, exit 'switched' | 24 | 8/24 | +130.51 | +5.44 |
| experiment trend_lp: LP (unhedged), exit 'switched' | 16 | 9/16 | +100.64 | +6.29 |
| experiment unhedged: LP (unhedged), exit 'took profit +8.8%' | 1 | 1/1 | +88.33 | +88.33 |
| short-term: (trend watch), exit 'trailing stop +135%' | 1 | 1/1 | +88.15 | +88.15 |
| experiment spread3: LP + hedge, exit 'pays under 3x lending' | 10 | 4/10 | +55.16 | +5.52 |
| experiment trend_lp: LP (unhedged), exit 'took profit +5.4%' | 1 | 1/1 | +52.25 | +52.25 |
| experiment unhedged: LP (unhedged), exit 'day profit lock' | 10 | 6/10 | +50.23 | +5.02 |
| short-term: (narrative), exit '+50% second target' | 2 | 2/2 | +47.73 | +23.87 |
| short-term: (trend watch), exit 'stop at entry' | 7 | 7/7 | +47.09 | +6.73 |
| experiment unhedged_multi: LP (unhedged), exit 'took profit +8.6%' | 1 | 1/1 | +41.76 | +41.76 |
| experiment unhedged: LP (unhedged), exit 'took profit +3.7%' | 1 | 1/1 | +41.48 | +41.48 |
| experiment unhedged_park: LP (unhedged), exit 'took profit +3.7%' | 1 | 1/1 | +36.99 | +36.99 |
| short-term: (trend watch), exit 'trailing stop +41%' | 1 | 1/1 | +34.55 | +34.55 |
| experiment unhedged_park: LP (unhedged), exit 'day profit lock' | 7 | 4/7 | +31.25 | +4.46 |
| experiment unhedged: LP (unhedged), exit 'took profit +3.1%' | 1 | 1/1 | +29.58 | +29.58 |
| experiment unhedged_park: LP (unhedged), exit 'took profit +3.1%' | 1 | 1/1 | +28.70 | +28.70 |
| experiment unhedged_multi: LP (unhedged), exit 'took profit +5.3%' | 1 | 1/1 | +26.53 | +26.53 |
| short-term: (trend watch), exit '+56% second target' | 1 | 1/1 | +26.35 | +26.35 |
| short-term: (trend watch), exit 'trailing stop +15%' | 3 | 3/3 | +21.78 | +7.26 |
| experiment unhedged: LP (unhedged), exit 'switched' | 14 | 9/14 | +21.75 | +1.55 |
| short-term: (trend watch), exit '+58% second target' | 1 | 1/1 | +21.49 | +21.49 |
| short-term: (trend watch), exit '+53% second target' | 1 | 1/1 | +21.46 | +21.46 |
| short-term: (lowcap), exit 'trailing stop +47%' | 1 | 1/1 | +21.14 | +21.14 |
| operator attention: LP + SOL short, exit 'day profit lock' | 3 | 3/3 | +21.02 | +7.01 |

## Lessons the long-term books act on (tracker_data/lessons.json)

368 LP decisions so far. Entry conditions = the pool's trading pace when we entered (spike >= 1.5x its 24h pace,
fading < 0.67x) and whether its story was in today's topics. 'avoid' blocks those entries; it needs >= 6 decisions, 2 pools, 2 days.

| Entry conditions | n | avg return | won | pools | days | $ | verdict |
|---|---|---|---|---|---|---|---|
| fading|story | 78 | +0.89% | 42% | 11 | 19 | +490.86 | learning |
| spike|no story | 55 | +0.16% | 38% | 17 | 18 | +135.11 | learning |
| steady|story | 58 | +0.12% | 50% | 13 | 19 | +56.82 | learning |
| fading|no story | 74 | +0.14% | 32% | 17 | 18 | +34.68 | learning |
| steady|no story | 44 | -0.16% | 32% | 13 | 14 | -111.99 | avoid |
| spike|story | 43 | -0.23% | 28% | 12 | 16 | -116.74 | avoid |

Vehicle per token (unhedged LP vs LP + SOL short; switches once each has >= 3 decisions):

- SOL: LP + SOL short 4x avg +0.09%, LP (unhedged) 26x avg +0.31% -> use LP (unhedged)
- ANT: LP (unhedged) 93x avg +0.98%, LP + SOL short 3x avg -1.94% -> use LP (unhedged)
- ZEC: LP (unhedged) 30x avg -0.96%, LP + SOL short 1x avg -2.86% (learning)
- MU: LP (unhedged) 13x avg -0.98% (learning)
- SKHY: LP (unhedged) 14x avg -0.72% (learning)
- WBTC: LP (unhedged) 8x avg -0.50%, LP + SOL short 1x avg -1.58% (learning)
- HYPE: LP (unhedged) 18x avg -0.14%, LP + SOL short 1x avg -0.56% (learning)
- MET: LP (unhedged) 5x avg +0.58%, LP + SOL short 2x avg +1.45% (learning)
- SPCX: LP (unhedged) 7x avg -0.36%, LP + SOL short 7x avg +0.07% -> use LP + SOL short
- NVDA: LP (unhedged) 12x avg +0.31% (learning)
- cbBTC: LP (unhedged) 5x avg +0.17% (learning)
- PUMP: LP (unhedged) 2x avg +0.88%, LP + SOL short 3x avg -0.11% (learning)
- JUP: LP + SOL short 6x avg +0.22% (learning)
- BRK.Bx: LP (unhedged) 3x avg +1.11%, LP + SOL short 1x avg +0.57% (learning)

Return by time held: 2-8h 113x avg -0.21%, <2h 76x avg -0.28%, >8h 179x avg +0.75%

## Short-term lessons (kind x market cap x news freshness; the live trader acts on these)

| Bucket | n | avg $ | won | coins | days | $ | verdict |
|---|---|---|---|---|---|---|---|
| nio|None|older | 28 | +1.81 | 50% | 1 | 16 | +50.56 | learning |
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
| NIO (SOL falling) | 28 | 50% | +50.56 | learning | 3 | +29.0% | 100% |
| AI / tech | 48 | 42% | +45.60 | learning | 367 | -6.5% | 36% |
| games / film / music | 3 | 67% | +1.85 | learning | 24 | -12.7% | 21% |
| animals | 1 | 0% | -2.67 | learning | 5 | +8.3% | 60% |
| no topic | 9 | 33% | -25.50 | avoid | 430 | -5.2% | 34% |
| viral X post | 13 | 38% | -31.26 | learning | 1049 | -9.2% | 34% |
| news about the coin | 13 | 31% | -53.96 | avoid | 91 | -12.8% | 27% |
| calendar / holiday | 4 | 0% | -54.93 | learning | 75 | -8.4% | 35% |
| other | 46 | 37% | -94.37 | learning | 417 | -8.1% | 31% |
| crypto / finance | 14 | 21% | -98.44 | learning | 147 | -2.3% | 33% |

| Story size at the buy | real trades | won | real $ | verdict | practice trades | practice avg |
|---|---|---|---|---|---|---|
| top 3 story | 6 | 0% | -80.86 | learning | 49 | -6.8% |
| story #4-10 | 65 | 40% | -40.82 | learning | 238 | -12.2% |
| story #11+ | 8 | 38% | -19.93 | learning | 31 | -15.5% |

## Viral watch lessons (1055 outcomes: real viral buys + every viral find shadow-traded under the viral rule)

| Condition | Value | n | avg return | won | verdict |
|---|---|---|---|---|---|
| views | 1-5M | 368 | -18.7% | 21% | avoid |
| views | 5M+ | 194 | -14.2% | 28% | avoid |
| views | under 1M (likes only) | 493 | -13.1% | 32% | avoid |
| post age | 6-24h | 159 | -19.8% | 29% | avoid |
| post age | over 24h | 605 | -15.5% | 26% | avoid |
| post age | under 6h | 50 | -24.4% | 20% | avoid |
| post age | unknown | 241 | -9.9% | 31% | avoid |
| coin 1h move | +30-100% | 151 | -21.5% | 25% | avoid |
| coin 1h move | over +100% | 333 | -23.6% | 26% | avoid |
| coin 1h move | under +30% | 571 | -8.8% | 29% | avoid |
| market cap | large (>$10M) | 17 | -14.7% | 24% | avoid |
| market cap | micro (<$100k) | 703 | -17.5% | 25% | avoid |
| market cap | mid ($1-10M) | 13 | -5.1% | 38% | learning |
| market cap | small ($100k-1M) | 81 | -14.0% | 32% | avoid |
| market cap | unknown | 241 | -9.9% | 31% | avoid |
| creator wallet | mass launcher (> 50 launches) | 361 | -10.9% | 29% | avoid |
| creator wallet | normal | 694 | -17.6% | 27% | avoid |
| momentum at signal | dipping | 201 | -16.2% | 22% | avoid |
| momentum at signal | rising | 854 | -15.1% | 29% | avoid |
| coin age | 1-6h | 70 | -33.5% | 17% | avoid |
| coin age | 1-7 days | 93 | -11.7% | 31% | avoid |
| coin age | 6-24h | 54 | -13.6% | 30% | avoid |
| coin age | 7-30 days | 97 | -7.8% | 28% | avoid |
| coin age | over 30 days (old coin) | 218 | -11.4% | 26% | avoid |
| coin age | under 1h | 269 | -22.8% | 26% | avoid |
| coin age | unknown | 254 | -10.2% | 30% | avoid |

A decision kind needs several winning days across different stories before it gets more money (evidence first).
