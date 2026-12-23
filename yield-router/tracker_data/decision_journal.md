# Decision journal (updated 12-23 02:43 UTC)

What made and lost money, so we keep doing what pays consistently (owner 12-02). Paper books; $ net of costs.

## Today (2026-12-23): $ per book

| Book | $ today |
|---|---|
| operator (all) | +3.26 |
| experiment fast_switch | +1.74 |
| fast farm (5 min) | +0.00 |
| experiment spread3 | -1.09 |
| carry book | -3.22 |
| operator attention (5 min) | -4.37 |
| experiment unhedged_multi | -14.84 |
| experiment unhedged_park | -37.13 |
| experiment trend_lp | -37.99 |
| experiment unhedged | -39.34 |

## Today's closed decisions, best first

- +5.81  experiment unhedged_multi: WBTC-SOL LP (unhedged) held 22.0h, fees +0.85 (exit: locked profit +2.0% after a best of +5.2%)
- +3.91  fast farm (5 min): MET-SOL LP + SOL short held 27.0h, fees +0.32 (exit: day profit lock (day +$7.81 vs best +$15.63))
- +0.44  experiment spread3: WBTC-SOL LP + hedge held 65.0h, fees +1.97 (exit: switched to ZEC-SOL)
- +0.05  operator hedged: WBTC-SOL LP + hedge held 65.0h, fees +0.22 (exit: switched to ZEC-SOL)
- -4.35  experiment fast_switch: ZEC-USDC LP + hedge held 1.0h, fees +0.61 (exit: switched to ZEC-SOL)
- -13.92  experiment unhedged_park: ZEC-USDC LP (unhedged) held 1.0h, fees +0.71 (exit: switched to ZEC-SOL)

## Open now (unrealized, best first)

- +20.60  operator trades: zone short SOL
- +13.35  experiment spread3: ANT-SOL for 267.7h, fees so far +15.03
- +7.33  experiment spread3: SOL-HYPE for 265.7h, fees so far +7.85
- +1.63  operator hedged: ANT-SOL for 266.7h, fees so far +1.83
- +0.77  experiment unhedged_multi: HYPE-USDC for 49.7h, fees so far +2.49
- -0.06  operator hedged: ZEC-SOL for 1.7h, fees so far +0.03
- -0.45  experiment fast_switch: ZEC-SOL for 2.7h, fees so far +1.90
- -0.50  experiment spread3: ZEC-SOL for 1.7h, fees so far +0.26
- -0.52  experiment unhedged_multi: ZEC-SOL for 0.7h
- -3.75  experiment unhedged_multi: MU-USDC for 31.7h, fees so far +0.30
- -4.37  operator attention (5 min): ANT-SOL for 1.6h, fees so far +0.08
- -38.00  experiment trend_lp: ZEC-SOL for 1.7h, fees so far +1.05
- -38.69  experiment unhedged_park: ZEC-SOL for 2.7h, fees so far +2.19
- -39.34  experiment unhedged: ZEC-SOL for 1.7h, fees so far +1.09

## Consistency by book (all days so far)

| Book | days | total $ | avg $/day | days up | worst day |
|---|---|---|---|---|---|
| experiment unhedged | 22 | +221.65 | +10.08 | 14/22 | -53.91 |
| experiment unhedged_multi | 16 | +131.92 | +8.24 | 12/16 | -22.69 |
| experiment trend_lp | 22 | +179.82 | +8.17 | 14/22 | -37.99 |
| experiment fast_switch | 22 | +124.88 | +5.68 | 15/22 | -12.92 |
| carry book | 22 | +82.16 | +3.73 | 16/22 | -11.16 |
| experiment spread3 | 22 | +67.70 | +3.08 | 18/22 | -6.64 |
| experiment unhedged_park | 22 | +10.03 | +0.46 | 11/22 | -49.29 |
| operator (all) | 22 | -79.71 | -3.62 | 12/22 | -39.27 |
| operator attention (5 min) | 20 | -80.17 | -4.01 | 10/20 | -45.03 |
| fast farm (5 min) | 20 | -145.44 | -7.27 | 7/20 | -72.90 |
| short-term (closed trades) | 18 | -255.74 | -14.21 | 7/18 | -136.29 |

## Which kinds of decision pay (all closed decisions)

| Decision | n | won | total $ | avg $ |
|---|---|---|---|---|
| experiment trend_lp: LP (unhedged), exit 'fees fading' | 21 | 11/21 | +172.59 | +8.22 |
| experiment fast_switch: LP + hedge, exit 'switched' | 24 | 8/24 | +130.51 | +5.44 |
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
| experiment unhedged_multi: LP (unhedged), exit 'took profit +5.3%' | 1 | 1/1 | +26.53 | +26.53 |
| short-term: (trend watch), exit '+56% second target' | 1 | 1/1 | +26.35 | +26.35 |
| experiment unhedged: LP (unhedged), exit 'day profit lock' | 9 | 5/9 | +24.95 | +2.77 |
| short-term: (trend watch), exit 'trailing stop +15%' | 3 | 3/3 | +21.78 | +7.26 |
| short-term: (trend watch), exit '+58% second target' | 1 | 1/1 | +21.49 | +21.49 |
| short-term: (trend watch), exit '+53% second target' | 1 | 1/1 | +21.46 | +21.46 |
| short-term: (lowcap), exit 'trailing stop +47%' | 1 | 1/1 | +21.14 | +21.14 |
| operator attention: LP + SOL short, exit 'day profit lock' | 3 | 3/3 | +21.02 | +7.01 |
| short-term: (nio), exit 'trailing stop +19%' | 1 | 1/1 | +19.95 | +19.95 |

## Lessons the long-term books act on (tracker_data/lessons.json)

337 LP decisions so far. Entry conditions = the pool's trading pace when we entered (spike >= 1.5x its 24h pace,
fading < 0.67x) and whether its story was in today's topics. 'avoid' blocks those entries; it needs >= 6 decisions, 2 pools, 2 days.

| Entry conditions | n | avg return | won | pools | days | $ | verdict |
|---|---|---|---|---|---|---|---|
| fading|story | 69 | +0.87% | 39% | 10 | 18 | +440.43 | learning |
| spike|no story | 53 | +0.07% | 36% | 17 | 17 | +74.94 | learning |
| spike|story | 38 | +0.15% | 32% | 11 | 15 | +56.67 | learning |
| steady|story | 48 | +0.16% | 50% | 11 | 17 | +49.99 | learning |
| fading|no story | 69 | +0.09% | 32% | 17 | 17 | +19.27 | learning |
| steady|no story | 44 | -0.16% | 32% | 13 | 14 | -111.99 | avoid |

Vehicle per token (unhedged LP vs LP + SOL short; switches once each has >= 3 decisions):

- SOL: LP + SOL short 4x avg +0.09%, LP (unhedged) 26x avg +0.31% -> use LP (unhedged)
- ANT: LP (unhedged) 84x avg +1.10%, LP + SOL short 3x avg -1.94% -> use LP (unhedged)
- ZEC: LP (unhedged) 24x avg -0.78% (learning)
- MU: LP (unhedged) 12x avg -0.90% (learning)
- SKHY: LP (unhedged) 14x avg -0.72% (learning)
- WBTC: LP (unhedged) 8x avg -0.50%, LP + SOL short 1x avg -1.58% (learning)
- HYPE: LP (unhedged) 16x avg -0.23%, LP + SOL short 1x avg -0.56% (learning)
- MET: LP (unhedged) 4x avg +0.29%, LP + SOL short 2x avg +1.45% (learning)
- SPCX: LP (unhedged) 7x avg -0.36%, LP + SOL short 7x avg +0.07% -> use LP + SOL short
- NVDA: LP (unhedged) 12x avg +0.31% (learning)
- cbBTC: LP (unhedged) 5x avg +0.17% (learning)
- PUMP: LP (unhedged) 1x avg -1.48%, LP + SOL short 3x avg -0.11% (learning)
- JUP: LP + SOL short 6x avg +0.22% (learning)
- BRK.Bx: LP (unhedged) 3x avg +1.11%, LP + SOL short 1x avg +0.57% (learning)

Return by time held: 2-8h 99x avg -0.19%, <2h 74x avg -0.28%, >8h 164x avg +0.77%

## Short-term lessons (kind x market cap x news freshness; the live trader acts on these)

| Bucket | n | avg $ | won | coins | days | $ | verdict |
|---|---|---|---|---|---|---|---|
| nio|None|older | 26 | +2.23 | 54% | 1 | 15 | +57.94 | learning |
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
| NIO (SOL falling) | 26 | 54% | +57.94 | learning | 3 | +29.0% | 100% |
| AI / tech | 48 | 42% | +45.60 | learning | 325 | -5.7% | 37% |
| games / film / music | 3 | 67% | +1.85 | learning | 24 | -12.7% | 21% |
| animals | 1 | 0% | -2.67 | learning | 5 | +8.3% | 60% |
| no topic | 9 | 33% | -25.50 | avoid | 399 | -6.1% | 33% |
| viral X post | 13 | 38% | -31.26 | learning | 967 | -9.3% | 34% |
| news about the coin | 13 | 31% | -53.96 | avoid | 79 | -14.2% | 25% |
| calendar / holiday | 4 | 0% | -54.93 | learning | 68 | -8.2% | 35% |
| other | 46 | 37% | -94.37 | learning | 359 | -8.1% | 30% |
| crypto / finance | 14 | 21% | -98.44 | learning | 120 | +0.1% | 33% |

| Story size at the buy | real trades | won | real $ | verdict | practice trades | practice avg |
|---|---|---|---|---|---|---|
| top 3 story | 6 | 0% | -80.86 | learning | 41 | -8.9% |
| story #4-10 | 65 | 40% | -40.82 | learning | 211 | -12.3% |
| story #11+ | 8 | 38% | -19.93 | learning | 30 | -15.1% |

## Viral watch lessons (943 outcomes: real viral buys + every viral find shadow-traded under the viral rule)

| Condition | Value | n | avg return | won | verdict |
|---|---|---|---|---|---|
| views | 1-5M | 336 | -18.1% | 21% | avoid |
| views | 5M+ | 175 | -15.2% | 27% | avoid |
| views | under 1M (likes only) | 432 | -11.9% | 32% | avoid |
| post age | 6-24h | 149 | -19.9% | 29% | avoid |
| post age | over 24h | 536 | -14.4% | 26% | avoid |
| post age | under 6h | 45 | -25.6% | 16% | avoid |
| post age | unknown | 213 | -9.5% | 31% | avoid |
| coin 1h move | +30-100% | 139 | -19.9% | 25% | avoid |
| coin 1h move | over +100% | 297 | -22.6% | 27% | avoid |
| coin 1h move | under +30% | 507 | -8.6% | 28% | avoid |
| market cap | large (>$10M) | 15 | -16.4% | 27% | avoid |
| market cap | micro (<$100k) | 634 | -16.6% | 26% | avoid |
| market cap | mid ($1-10M) | 12 | -7.1% | 33% | avoid |
| market cap | small ($100k-1M) | 69 | -14.1% | 29% | avoid |
| market cap | unknown | 213 | -9.5% | 31% | avoid |
| creator wallet | mass launcher (> 50 launches) | 328 | -11.5% | 28% | avoid |
| creator wallet | normal | 615 | -16.4% | 27% | avoid |
| momentum at signal | dipping | 189 | -15.5% | 22% | avoid |
| momentum at signal | rising | 754 | -14.5% | 29% | avoid |
| coin age | 1-6h | 56 | -28.6% | 18% | avoid |
| coin age | 1-7 days | 84 | -11.5% | 31% | avoid |
| coin age | 6-24h | 53 | -13.2% | 30% | avoid |
| coin age | 7-30 days | 86 | -9.0% | 26% | avoid |
| coin age | over 30 days (old coin) | 198 | -12.0% | 26% | avoid |
| coin age | under 1h | 240 | -21.7% | 26% | avoid |
| coin age | unknown | 226 | -9.8% | 31% | avoid |

A decision kind needs several winning days across different stories before it gets more money (evidence first).
