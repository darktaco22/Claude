# Decision journal (updated 12-21 05:06 UTC)

What made and lost money, so we keep doing what pays consistently (owner 12-02). Paper books; $ net of costs.

## Today (2026-12-21): $ per book

| Book | $ today |
|---|---|
| operator attention (5 min) | +3.13 |
| experiment unhedged | +2.82 |
| experiment unhedged_multi | +2.71 |
| experiment fast_switch | +2.42 |
| operator (all) | +0.89 |
| carry book | +0.56 |
| experiment spread3 | +0.52 |
| experiment trend_lp | -0.77 |
| fast farm (5 min) | -2.52 |
| experiment unhedged_park | -5.88 |

## Today's closed decisions, best first

- -13.92  operator attention (5 min): SOL-HYPE LP (unhedged) held 12.2h, fees +1.23 (exit: trading fading (last hour 28% of the 24h pace))

## Open now (unrealized, best first)

- +27.01  experiment fast_switch: ANT-USDC for 85.1h, fees so far +31.74
- +18.38  operator trades: zone short SOL
- +8.67  experiment spread3: ANT-SOL for 222.1h, fees so far +10.11
- +5.40  experiment spread3: SOL-HYPE for 220.1h, fees so far +6.03
- +2.81  experiment unhedged: SOL-USDC for 4.1h, fees so far +0.20
- +2.59  operator attention (5 min): MU-USDC for 3.3h, fees so far +0.07
- +2.00  experiment unhedged_multi: HYPE-USDC for 4.1h, fees so far +0.13
- +1.05  operator hedged: ANT-SOL for 221.1h, fees so far +1.23
- +0.98  experiment unhedged_multi: SOL-USDC for 4.1h, fees so far +0.07
- -0.01  operator hedged: WBTC-SOL for 21.1h, fees so far +0.07
- -0.11  experiment spread3: WBTC-SOL for 21.1h, fees so far +0.60
- -0.27  experiment unhedged_multi: WBTC-SOL for 4.1h, fees so far +0.08
- -0.77  experiment trend_lp: WBTC-SOL for 4.1h, fees so far +0.23
- -2.59  experiment unhedged_park: ANT-SOL for 52.1h, fees so far +7.15
- -10.89  fast farm (5 min): WBTC-SOL for 10.1h, fees so far +0.69

## Consistency by book (all days so far)

| Book | days | total $ | avg $/day | days up | worst day |
|---|---|---|---|---|---|
| experiment trend_lp | 20 | +251.89 | +12.59 | 14/20 | -14.50 |
| experiment unhedged | 20 | +248.06 | +12.40 | 13/20 | -53.91 |
| experiment unhedged_multi | 14 | +153.34 | +10.95 | 12/14 | -6.41 |
| experiment fast_switch | 20 | +118.41 | +5.92 | 14/20 | -12.92 |
| experiment unhedged_park | 20 | +116.13 | +5.81 | 11/20 | -49.29 |
| carry book | 20 | +79.65 | +3.98 | 15/20 | -11.16 |
| experiment spread3 | 20 | +61.06 | +3.05 | 17/20 | -6.64 |
| operator attention (5 min) | 18 | -69.51 | -3.86 | 10/18 | -45.03 |
| operator (all) | 20 | -82.50 | -4.12 | 11/20 | -39.27 |
| fast farm (5 min) | 18 | -127.90 | -7.11 | 6/18 | -72.90 |
| short-term (closed trades) | 16 | -245.53 | -15.35 | 7/16 | -136.29 |

## Which kinds of decision pay (all closed decisions)

| Decision | n | won | total $ | avg $ |
|---|---|---|---|---|
| experiment trend_lp: LP (unhedged), exit 'fees fading' | 19 | 10/19 | +189.20 | +9.96 |
| experiment fast_switch: LP + hedge, exit 'switched' | 22 | 7/22 | +96.59 | +4.39 |
| experiment unhedged: LP (unhedged), exit 'took profit +8.8%' | 1 | 1/1 | +88.33 | +88.33 |
| short-term: (trend watch), exit 'trailing stop +135%' | 1 | 1/1 | +88.15 | +88.15 |
| experiment unhedged: LP (unhedged), exit 'switched' | 11 | 8/11 | +67.82 | +6.17 |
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

305 LP decisions so far. Entry conditions = the pool's trading pace when we entered (spike >= 1.5x its 24h pace,
fading < 0.67x) and whether its story was in today's topics. 'avoid' blocks those entries; it needs >= 6 decisions, 2 pools, 2 days.

| Entry conditions | n | avg return | won | pools | days | $ | verdict |
|---|---|---|---|---|---|---|---|
| fading|story | 65 | +0.89% | 38% | 10 | 15 | +416.37 | learning |
| spike|no story | 41 | +0.29% | 39% | 16 | 15 | +148.27 | learning |
| spike|story | 34 | +0.22% | 32% | 8 | 12 | +64.71 | learning |
| steady|story | 47 | +0.17% | 51% | 11 | 16 | +52.37 | learning |
| fading|no story | 67 | +0.09% | 30% | 16 | 16 | +18.78 | learning |
| steady|no story | 35 | -0.07% | 31% | 13 | 11 | -67.61 | avoid |

Vehicle per token (unhedged LP vs LP + SOL short; switches once each has >= 3 decisions):

- SOL: LP + SOL short 4x avg +0.09%, LP (unhedged) 24x avg +0.38% -> use LP (unhedged)
- ANT: LP (unhedged) 80x avg +1.14%, LP + SOL short 3x avg -1.94% -> use LP (unhedged)
- ZEC: LP (unhedged) 23x avg -0.76% (learning)
- MU: LP (unhedged) 10x avg -0.99% (learning)
- SKHY: LP (unhedged) 8x avg -0.59% (learning)
- WBTC: LP (unhedged) 4x avg -0.75% (learning)
- MET: LP (unhedged) 4x avg +0.29%, LP + SOL short 1x avg +2.40% (learning)
- HYPE: LP (unhedged) 13x avg -0.09%, LP + SOL short 1x avg -0.56% (learning)
- SPCX: LP (unhedged) 7x avg -0.36%, LP + SOL short 7x avg +0.07% -> use LP + SOL short
- NVDA: LP (unhedged) 10x avg +0.54% (learning)
- cbBTC: LP (unhedged) 5x avg +0.17% (learning)
- JUP: LP + SOL short 6x avg +0.22% (learning)
- PUMP: LP + SOL short 2x avg -0.39% (learning)
- BRK.Bx: LP (unhedged) 3x avg +1.11%, LP + SOL short 1x avg +0.57% (learning)

Return by time held: 2-8h 87x avg -0.15%, <2h 71x avg -0.26%, >8h 147x avg +0.89%

## Short-term lessons (kind x market cap x news freshness; the live trader acts on these)

| Bucket | n | avg $ | won | coins | days | $ | verdict |
|---|---|---|---|---|---|---|---|
| nio|None|older | 24 | +2.84 | 58% | 1 | 13 | +68.15 | learning |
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
| NIO (SOL falling) | 24 | 58% | +68.15 | learning | 2 | +32.9% | 100% |
| AI / tech | 48 | 42% | +45.60 | learning | 277 | -5.8% | 38% |
| games / film / music | 3 | 67% | +1.85 | learning | 21 | -11.5% | 24% |
| animals | 1 | 0% | -2.67 | learning | 5 | +8.3% | 60% |
| no topic | 9 | 33% | -25.50 | avoid | 367 | -5.6% | 34% |
| viral X post | 13 | 38% | -31.26 | learning | 854 | -10.3% | 33% |
| news about the coin | 13 | 31% | -53.96 | avoid | 72 | -14.3% | 25% |
| calendar / holiday | 4 | 0% | -54.93 | learning | 53 | -7.6% | 34% |
| other | 46 | 37% | -94.37 | learning | 298 | -6.6% | 32% |
| crypto / finance | 14 | 21% | -98.44 | learning | 90 | +2.8% | 34% |

| Story size at the buy | real trades | won | real $ | verdict | practice trades | practice avg |
|---|---|---|---|---|---|---|
| top 3 story | 6 | 0% | -80.86 | learning | 40 | -9.6% |
| story #4-10 | 65 | 40% | -40.82 | learning | 160 | -11.5% |
| story #11+ | 8 | 38% | -19.93 | learning | 25 | -17.9% |

## Viral watch lessons (879 outcomes: real viral buys + every viral find shadow-traded under the viral rule)

| Condition | Value | n | avg return | won | verdict |
|---|---|---|---|---|---|
| views | 1-5M | 318 | -17.6% | 21% | avoid |
| views | 5M+ | 164 | -15.5% | 28% | avoid |
| views | under 1M (likes only) | 397 | -11.5% | 33% | avoid |
| post age | 6-24h | 139 | -19.2% | 29% | avoid |
| post age | over 24h | 500 | -14.3% | 27% | avoid |
| post age | under 6h | 44 | -25.6% | 16% | avoid |
| post age | unknown | 196 | -9.1% | 32% | avoid |
| coin 1h move | +30-100% | 128 | -18.6% | 27% | avoid |
| coin 1h move | over +100% | 283 | -22.7% | 27% | avoid |
| coin 1h move | under +30% | 468 | -8.3% | 29% | avoid |
| market cap | large (>$10M) | 13 | -11.1% | 31% | avoid |
| market cap | micro (<$100k) | 590 | -16.5% | 26% | avoid |
| market cap | mid ($1-10M) | 12 | -7.1% | 33% | avoid |
| market cap | small ($100k-1M) | 68 | -14.2% | 29% | avoid |
| market cap | unknown | 196 | -9.1% | 32% | avoid |
| creator wallet | mass launcher (> 50 launches) | 305 | -11.6% | 28% | avoid |
| creator wallet | normal | 574 | -16.0% | 28% | avoid |
| momentum at signal | dipping | 174 | -15.6% | 22% | avoid |
| momentum at signal | rising | 705 | -14.2% | 29% | avoid |
| coin age | 1-6h | 53 | -29.0% | 19% | avoid |
| coin age | 1-7 days | 76 | -8.0% | 33% | avoid |
| coin age | 6-24h | 46 | -11.8% | 30% | avoid |
| coin age | 7-30 days | 81 | -9.2% | 26% | avoid |
| coin age | over 30 days (old coin) | 184 | -12.2% | 27% | avoid |
| coin age | under 1h | 230 | -22.0% | 27% | avoid |
| coin age | unknown | 209 | -9.5% | 31% | avoid |

A decision kind needs several winning days across different stories before it gets more money (evidence first).
