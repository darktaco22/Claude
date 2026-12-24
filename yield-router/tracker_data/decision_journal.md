# Decision journal (updated 12-24 02:37 UTC)

What made and lost money, so we keep doing what pays consistently (owner 12-02). Paper books; $ net of costs.

## Today (2026-12-24): $ per book

| Book | $ today |
|---|---|
| fast farm (5 min) | +0.77 |
| operator attention (5 min) | +0.54 |
| experiment fast_switch | +0.35 |
| experiment spread3 | +0.17 |
| carry book | +0.11 |
| operator (all) | +0.02 |
| experiment unhedged_multi | -0.45 |
| experiment unhedged_park | -5.92 |
| experiment trend_lp | -6.07 |
| experiment unhedged | -7.23 |

## Today's closed decisions, best first

- -1.41  experiment trend_lp: ANT-SOL LP (unhedged) held 7.0h, fees +1.86 (exit: fees fading (4h rate under half the 24h rate))
- -39.22  experiment unhedged_park: ZEC-SOL LP (unhedged) held 25.0h, fees +11.27 (exit: switched to ANT-SOL)
- -40.01  experiment unhedged: ZEC-SOL LP (unhedged) held 24.0h, fees +12.17 (exit: switched to ANT-SOL)

## Open now (unrealized, best first)

- +18.50  operator trades: zone short SOL
- +10.82  experiment unhedged_multi: HYPE-USDC for 73.6h, fees so far +3.50
- +9.76  fast farm (5 min): HYPE-USDC for 13.1h, fees so far +0.73
- +6.53  experiment fast_switch: ZEC-SOL for 26.6h, fees so far +9.89
- +1.88  experiment spread3: ZEC-SOL for 25.6h, fees so far +2.99
- +0.82  operator attention (5 min): HYPE-USDC for 3.6h, fees so far +0.03
- +0.43  experiment unhedged_multi: ZEC-SOL for 24.6h, fees so far +3.20
- +0.21  operator hedged: ZEC-SOL for 25.6h, fees so far +0.33
- -0.07  operator hedged: SOL-HYPE for 6.6h, fees so far +0.01
- -0.51  experiment spread3: SOL-HYPE for 7.6h, fees so far +0.12
- -0.62  experiment spread3: PUMP-SOL for 6.6h, fees so far +0.15
- -2.05  experiment unhedged_park: ANT-SOL for 1.6h, fees so far +0.10
- -2.50  experiment unhedged: ANT-SOL for 1.6h, fees so far +0.12
- -3.88  experiment unhedged_multi: MU-USDC for 55.6h, fees so far +0.64

## Consistency by book (all days so far)

| Book | days | total $ | avg $/day | days up | worst day |
|---|---|---|---|---|---|
| experiment unhedged | 23 | +218.49 | +9.50 | 14/23 | -53.91 |
| experiment unhedged_multi | 17 | +142.79 | +8.40 | 12/17 | -22.69 |
| experiment trend_lp | 23 | +189.31 | +8.23 | 14/23 | -22.43 |
| experiment fast_switch | 23 | +131.87 | +5.73 | 16/23 | -12.92 |
| carry book | 23 | +85.35 | +3.71 | 17/23 | -11.16 |
| experiment spread3 | 23 | +68.87 | +2.99 | 19/23 | -6.64 |
| experiment unhedged_park | 23 | +7.45 | +0.32 | 11/23 | -49.29 |
| operator (all) | 23 | -81.43 | -3.54 | 13/23 | -39.27 |
| operator attention (5 min) | 21 | -92.72 | -4.42 | 11/21 | -45.03 |
| fast farm (5 min) | 21 | -162.33 | -7.73 | 8/21 | -72.90 |
| short-term (closed trades) | 19 | -263.12 | -13.85 | 7/19 | -136.29 |

## Which kinds of decision pay (all closed decisions)

| Decision | n | won | total $ | avg $ |
|---|---|---|---|---|
| experiment trend_lp: LP (unhedged), exit 'fees fading' | 25 | 12/25 | +144.07 | +5.76 |
| experiment fast_switch: LP + hedge, exit 'switched' | 24 | 8/24 | +130.51 | +5.44 |
| experiment unhedged: LP (unhedged), exit 'took profit +8.8%' | 1 | 1/1 | +88.33 | +88.33 |
| short-term: (trend watch), exit 'trailing stop +135%' | 1 | 1/1 | +88.15 | +88.15 |
| experiment spread3: LP + hedge, exit 'pays under 3x lending' | 7 | 3/7 | +56.75 | +8.11 |
| experiment trend_lp: LP (unhedged), exit 'took profit +5.4%' | 1 | 1/1 | +52.25 | +52.25 |
| short-term: (narrative), exit '+50% second target' | 2 | 2/2 | +47.73 | +23.87 |
| short-term: (trend watch), exit 'stop at entry' | 7 | 7/7 | +47.09 | +6.73 |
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
| experiment unhedged: LP (unhedged), exit 'switched' | 14 | 9/14 | +21.75 | +1.55 |
| short-term: (trend watch), exit '+58% second target' | 1 | 1/1 | +21.49 | +21.49 |
| short-term: (trend watch), exit '+53% second target' | 1 | 1/1 | +21.46 | +21.46 |
| short-term: (lowcap), exit 'trailing stop +47%' | 1 | 1/1 | +21.14 | +21.14 |
| operator attention: LP + SOL short, exit 'day profit lock' | 3 | 3/3 | +21.02 | +7.01 |
| short-term: (nio), exit 'trailing stop +19%' | 1 | 1/1 | +19.95 | +19.95 |

## Lessons the long-term books act on (tracker_data/lessons.json)

353 LP decisions so far. Entry conditions = the pool's trading pace when we entered (spike >= 1.5x its 24h pace,
fading < 0.67x) and whether its story was in today's topics. 'avoid' blocks those entries; it needs >= 6 decisions, 2 pools, 2 days.

| Entry conditions | n | avg return | won | pools | days | $ | verdict |
|---|---|---|---|---|---|---|---|
| fading|story | 72 | +0.89% | 39% | 10 | 19 | +440.12 | learning |
| spike|no story | 53 | +0.07% | 36% | 17 | 17 | +74.94 | learning |
| steady|story | 55 | +0.10% | 47% | 12 | 18 | +44.58 | learning |
| fading|no story | 71 | +0.18% | 34% | 17 | 17 | +40.58 | learning |
| spike|story | 42 | -0.18% | 29% | 12 | 16 | -88.73 | avoid |
| steady|no story | 44 | -0.16% | 32% | 13 | 14 | -111.99 | avoid |

Vehicle per token (unhedged LP vs LP + SOL short; switches once each has >= 3 decisions):

- SOL: LP + SOL short 4x avg +0.09%, LP (unhedged) 26x avg +0.31% -> use LP (unhedged)
- ANT: LP (unhedged) 90x avg +1.00%, LP + SOL short 3x avg -1.94% -> use LP (unhedged)
- ZEC: LP (unhedged) 29x avg -1.01%, LP + SOL short 1x avg -2.86% (learning)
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

Return by time held: 2-8h 107x avg -0.25%, <2h 76x avg -0.28%, >8h 170x avg +0.77%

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
| AI / tech | 48 | 42% | +45.60 | learning | 349 | -6.4% | 36% |
| games / film / music | 3 | 67% | +1.85 | learning | 24 | -12.7% | 21% |
| animals | 1 | 0% | -2.67 | learning | 5 | +8.3% | 60% |
| no topic | 9 | 33% | -25.50 | avoid | 425 | -5.2% | 34% |
| viral X post | 13 | 38% | -31.26 | learning | 1004 | -9.6% | 34% |
| news about the coin | 13 | 31% | -53.96 | avoid | 85 | -14.3% | 26% |
| calendar / holiday | 4 | 0% | -54.93 | learning | 70 | -7.4% | 36% |
| other | 46 | 37% | -94.37 | learning | 396 | -7.8% | 31% |
| crypto / finance | 14 | 21% | -98.44 | learning | 134 | -0.6% | 34% |

| Story size at the buy | real trades | won | real $ | verdict | practice trades | practice avg |
|---|---|---|---|---|---|---|
| top 3 story | 6 | 0% | -80.86 | learning | 45 | -7.3% |
| story #4-10 | 65 | 40% | -40.82 | learning | 224 | -12.1% |
| story #11+ | 8 | 38% | -19.93 | learning | 31 | -15.5% |

## Viral watch lessons (1009 outcomes: real viral buys + every viral find shadow-traded under the viral rule)

| Condition | Value | n | avg return | won | verdict |
|---|---|---|---|---|---|
| views | 1-5M | 345 | -17.8% | 21% | avoid |
| views | 5M+ | 188 | -14.4% | 28% | avoid |
| views | under 1M (likes only) | 476 | -12.8% | 32% | avoid |
| post age | 6-24h | 156 | -20.1% | 29% | avoid |
| post age | over 24h | 571 | -14.6% | 26% | avoid |
| post age | under 6h | 50 | -24.4% | 20% | avoid |
| post age | unknown | 232 | -9.7% | 32% | avoid |
| coin 1h move | +30-100% | 146 | -20.1% | 25% | avoid |
| coin 1h move | over +100% | 324 | -23.3% | 27% | avoid |
| coin 1h move | under +30% | 539 | -8.3% | 29% | avoid |
| market cap | large (>$10M) | 15 | -16.4% | 27% | avoid |
| market cap | micro (<$100k) | 673 | -16.9% | 26% | avoid |
| market cap | mid ($1-10M) | 13 | -5.1% | 38% | learning |
| market cap | small ($100k-1M) | 76 | -13.7% | 30% | avoid |
| market cap | unknown | 232 | -9.7% | 32% | avoid |
| creator wallet | mass launcher (> 50 launches) | 347 | -11.1% | 29% | avoid |
| creator wallet | normal | 662 | -16.7% | 27% | avoid |
| momentum at signal | dipping | 198 | -16.2% | 22% | avoid |
| momentum at signal | rising | 811 | -14.5% | 29% | avoid |
| coin age | 1-6h | 64 | -29.9% | 17% | avoid |
| coin age | 1-7 days | 89 | -12.0% | 30% | avoid |
| coin age | 6-24h | 54 | -13.6% | 30% | avoid |
| coin age | 7-30 days | 94 | -7.6% | 28% | avoid |
| coin age | over 30 days (old coin) | 205 | -11.8% | 26% | avoid |
| coin age | under 1h | 258 | -21.9% | 27% | avoid |
| coin age | unknown | 245 | -10.0% | 31% | avoid |

A decision kind needs several winning days across different stories before it gets more money (evidence first).
