# Decision journal (updated 12-20 13:35 UTC)

What made and lost money, so we keep doing what pays consistently (owner 12-02). Paper books; $ net of costs.

## Today (2026-12-20): $ per book

| Book | $ today |
|---|---|
| experiment trend_lp | +20.95 |
| experiment unhedged | +20.83 |
| experiment unhedged_multi | +19.09 |
| experiment unhedged_park | +4.48 |
| short-term (closed trades) | +3.02 |
| carry book | +1.06 |
| experiment fast_switch | +0.71 |
| experiment spread3 | -0.74 |
| operator attention (5 min) | -2.56 |
| operator (all) | -3.81 |
| fast farm (5 min) | -3.84 |

## Today's closed decisions, best first

- +3.02  short-term: NIO (nio) (exit: time limit 12h)
- -0.03  operator hedged: MET-SOL LP + hedge held 50.0h, fees +0.13 (exit: pays under 3x lending)
- -0.31  experiment spread3: MET-SOL LP + hedge held 50.0h, fees +1.13 (exit: pays under 3x lending)
- -3.24  fast farm (5 min): JUP-SOL LP + SOL short held 0.1h (exit: pays under 3x lending)
- -5.10  operator attention (5 min): SOL-USDC LP (unhedged) held 19.4h, fees +0.79 (exit: trading fading (last hour 31% of the 24h pace))
- -7.33  fast farm (5 min): SOL-USDC LP (unhedged) held 19.4h, fees +1.14 (exit: trading fading (last hour 31% of the 24h pace))

## Open now (unrealized, best first)

- +22.57  experiment fast_switch: ANT-USDC for 69.6h, fees so far +26.89
- +20.94  experiment trend_lp: WBTC-SOL for 11.6h, fees so far +0.98
- +20.82  experiment unhedged: WBTC-SOL for 11.6h, fees so far +0.97
- +20.18  experiment unhedged_park: ANT-SOL for 36.6h, fees so far +3.48
- +11.71  operator trades: zone short SOL
- +9.61  experiment unhedged_multi: WBTC-SOL for 11.6h, fees so far +0.45
- +9.47  experiment unhedged_multi: HYPE-SOL for 11.6h, fees so far +0.31
- +7.70  experiment spread3: ANT-SOL for 206.6h, fees so far +9.07
- +5.38  fast farm (5 min): cbBTC-USDC for 3.2h, fees so far +0.18
- +4.65  experiment spread3: SOL-HYPE for 204.6h, fees so far +5.28
- +1.60  operator attention (5 min): JUP-SOL for 4.0h, fees so far +0.07
- +0.93  operator hedged: ANT-SOL for 205.6h, fees so far +1.10
- -0.07  operator hedged: WBTC-SOL for 5.6h, fees so far +0.01
- -0.62  experiment spread3: WBTC-SOL for 5.6h, fees so far +0.11

## Consistency by book (all days so far)

| Book | days | total $ | avg $/day | days up | worst day |
|---|---|---|---|---|---|
| experiment trend_lp | 19 | +281.67 | +14.82 | 15/19 | -14.50 |
| experiment unhedged | 19 | +274.09 | +14.43 | 13/19 | -53.91 |
| experiment unhedged_multi | 13 | +176.13 | +13.55 | 12/13 | -0.97 |
| experiment unhedged_park | 19 | +138.90 | +7.31 | 12/19 | -49.29 |
| experiment fast_switch | 19 | +113.97 | +6.00 | 13/19 | -12.92 |
| carry book | 19 | +76.85 | +4.04 | 14/19 | -11.16 |
| experiment spread3 | 19 | +58.82 | +3.10 | 15/19 | -6.64 |
| operator attention (5 min) | 17 | -57.95 | -3.41 | 9/17 | -45.03 |
| operator (all) | 19 | -89.36 | -4.70 | 9/19 | -39.27 |
| fast farm (5 min) | 17 | -114.44 | -6.73 | 6/17 | -72.90 |
| short-term (closed trades) | 16 | -255.99 | -16.00 | 7/16 | -136.29 |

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

298 LP decisions so far. Entry conditions = the pool's trading pace when we entered (spike >= 1.5x its 24h pace,
fading < 0.67x) and whether its story was in today's topics. 'avoid' blocks those entries; it needs >= 6 decisions, 2 pools, 2 days.

| Entry conditions | n | avg return | won | pools | days | $ | verdict |
|---|---|---|---|---|---|---|---|
| fading|story | 65 | +0.89% | 38% | 10 | 15 | +416.37 | learning |
| spike|no story | 35 | +0.45% | 40% | 15 | 14 | +177.96 | learning |
| spike|story | 34 | +0.22% | 32% | 8 | 12 | +64.71 | learning |
| steady|story | 46 | +0.18% | 52% | 10 | 15 | +55.11 | learning |
| fading|no story | 67 | +0.09% | 30% | 16 | 16 | +18.78 | learning |
| steady|no story | 35 | -0.07% | 31% | 13 | 11 | -67.61 | avoid |

Vehicle per token (unhedged LP vs LP + SOL short; switches once each has >= 3 decisions):

- SOL: LP + SOL short 4x avg +0.09%, LP (unhedged) 23x avg +0.50% -> use LP (unhedged)
- ANT: LP (unhedged) 80x avg +1.14%, LP + SOL short 3x avg -1.94% -> use LP (unhedged)
- ZEC: LP (unhedged) 23x avg -0.76% (learning)
- MU: LP (unhedged) 10x avg -0.99% (learning)
- SKHY: LP (unhedged) 8x avg -0.59% (learning)
- MET: LP (unhedged) 4x avg +0.29%, LP + SOL short 1x avg +2.40% (learning)
- HYPE: LP (unhedged) 12x avg -0.05%, LP + SOL short 1x avg -0.56% (learning)
- SPCX: LP (unhedged) 7x avg -0.36%, LP + SOL short 7x avg +0.07% -> use LP + SOL short
- NVDA: LP (unhedged) 10x avg +0.54% (learning)
- cbBTC: LP (unhedged) 4x avg +0.12% (learning)
- WBTC: LP (unhedged) 1x avg -1.08% (learning)
- JUP: LP + SOL short 5x avg +0.21% (learning)
- PUMP: LP + SOL short 2x avg -0.39% (learning)
- BRK.Bx: LP (unhedged) 3x avg +1.11%, LP + SOL short 1x avg +0.57% (learning)

Return by time held: 2-8h 86x avg -0.15%, <2h 71x avg -0.26%, >8h 141x avg +0.96%

## Short-term lessons (kind x market cap x news freshness; the live trader acts on these)

| Bucket | n | avg $ | won | coins | days | $ | verdict |
|---|---|---|---|---|---|---|---|
| nio|None|older | 23 | +2.51 | 57% | 1 | 13 | +57.69 | learning |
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
| NIO (SOL falling) | 23 | 57% | +57.69 | learning | 2 | +32.9% | 100% |
| AI / tech | 48 | 42% | +45.60 | learning | 259 | -6.6% | 37% |
| games / film / music | 3 | 67% | +1.85 | learning | 19 | -14.5% | 21% |
| animals | 1 | 0% | -2.67 | learning | 5 | +8.3% | 60% |
| no topic | 9 | 33% | -25.50 | avoid | 345 | -5.9% | 33% |
| viral X post | 13 | 38% | -31.26 | learning | 802 | -11.3% | 32% |
| news about the coin | 13 | 31% | -53.96 | avoid | 68 | -13.9% | 26% |
| calendar / holiday | 4 | 0% | -54.93 | learning | 49 | -6.3% | 35% |
| other | 46 | 37% | -94.37 | learning | 275 | -5.8% | 33% |
| crypto / finance | 14 | 21% | -98.44 | learning | 82 | +3.9% | 34% |

| Story size at the buy | real trades | won | real $ | verdict | practice trades | practice avg |
|---|---|---|---|---|---|---|
| top 3 story | 6 | 0% | -80.86 | learning | 38 | -10.9% |
| story #4-10 | 65 | 40% | -40.82 | learning | 148 | -10.9% |
| story #11+ | 8 | 38% | -19.93 | learning | 24 | -17.5% |

## Viral watch lessons (824 outcomes: real viral buys + every viral find shadow-traded under the viral rule)

| Condition | Value | n | avg return | won | verdict |
|---|---|---|---|---|---|
| views | 1-5M | 293 | -18.7% | 21% | avoid |
| views | 5M+ | 155 | -16.9% | 26% | avoid |
| views | under 1M (likes only) | 376 | -11.1% | 33% | avoid |
| post age | 6-24h | 132 | -21.8% | 29% | avoid |
| post age | over 24h | 462 | -14.2% | 27% | avoid |
| post age | under 6h | 44 | -25.6% | 16% | avoid |
| post age | unknown | 186 | -9.2% | 32% | avoid |
| coin 1h move | +30-100% | 110 | -17.5% | 26% | avoid |
| coin 1h move | over +100% | 268 | -23.6% | 26% | avoid |
| coin 1h move | under +30% | 446 | -9.0% | 29% | avoid |
| market cap | large (>$10M) | 13 | -11.1% | 31% | avoid |
| market cap | micro (<$100k) | 550 | -17.1% | 26% | avoid |
| market cap | mid ($1-10M) | 12 | -7.1% | 33% | avoid |
| market cap | small ($100k-1M) | 63 | -14.8% | 29% | avoid |
| market cap | unknown | 186 | -9.2% | 32% | avoid |
| creator wallet | mass launcher (> 50 launches) | 284 | -12.3% | 27% | avoid |
| creator wallet | normal | 540 | -16.2% | 28% | avoid |
| momentum at signal | dipping | 168 | -15.8% | 23% | avoid |
| momentum at signal | rising | 656 | -14.6% | 29% | avoid |
| coin age | 1-6h | 49 | -27.4% | 20% | avoid |
| coin age | 1-7 days | 68 | -8.3% | 32% | avoid |
| coin age | 6-24h | 40 | -6.8% | 33% | avoid |
| coin age | 7-30 days | 78 | -10.4% | 24% | avoid |
| coin age | over 30 days (old coin) | 175 | -12.4% | 27% | avoid |
| coin age | under 1h | 215 | -24.1% | 25% | avoid |
| coin age | unknown | 199 | -9.6% | 31% | avoid |

A decision kind needs several winning days across different stories before it gets more money (evidence first).
