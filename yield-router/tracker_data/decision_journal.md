# Decision journal (updated 12-18 22:47 UTC)

What made and lost money, so we keep doing what pays consistently (owner 12-02). Paper books; $ net of costs.

## Today (2026-12-18): $ per book

| Book | $ today |
|---|---|
| experiment trend_lp | +84.57 |
| experiment unhedged_multi | +24.28 |
| fast farm (5 min) | +12.89 |
| experiment fast_switch | +12.49 |
| experiment unhedged | +10.76 |
| operator attention (5 min) | +7.85 |
| experiment spread3 | +1.78 |
| carry book | -2.47 |
| experiment unhedged_park | -2.61 |
| operator (all) | -3.91 |

## Today's closed decisions, best first

- +41.48  experiment unhedged: ANT-USDC LP (unhedged) held 48.0h, fees +18.53 (exit: took profit +3.7%: attention gone (story score 0 vs peak 18, trading fading))
- +36.99  experiment unhedged_park: ANT-USDC LP (unhedged) held 48.0h, fees +16.53 (exit: took profit +3.7%: attention gone (story score 0 vs peak 18, trading fading))
- +18.02  experiment trend_lp: ANT-USDC LP (unhedged) held 14.0h, fees +6.45 (exit: fees fading (4h rate under half the 24h rate))
- +15.16  fast farm (5 min): JUP-SOL LP + SOL short held 82.1h, fees +0.29 (exit: trading fading (last hour 0% of the 24h pace))
- +13.03  operator attention (5 min): SOL-HYPE LP (unhedged) held 82.9h, fees +0.76 (exit: trading fading (last hour 32% of the 24h pace))
- +9.34  experiment trend_lp: ANT-USDC LP (unhedged) held 2.0h, fees +1.22 (exit: switched to ANT-SOL)
- +7.42  experiment unhedged_multi: ANT-SOL LP (unhedged) held 34.0h, fees +1.56 (exit: took profit +3.1%: attention gone (story score 0 vs peak 18, trading fading))
- +1.10  experiment spread3: MU-USDC LP + hedge held 21.0h, fees +2.83 (exit: pays under 3x lending)
- -0.11  operator hedged: MU-USDC LP + hedge held 6.0h, fees +0.07 (exit: pays under 3x lending)
- -0.12  operator hedged: SOL-HYPE LP + hedge held 15.0h, fees +0.06 (exit: switched to MU-USDC)
- -2.46  fast farm (5 min): SPCX-USDC LP (unhedged) held 2.6h, fees +0.06 (exit: pays under 3x lending)
- -2.53  fast farm (5 min): ANT-USDC LP (unhedged) held 0.5h (exit: trading fading (last hour 0% of the 24h pace))
- -3.49  experiment trend_lp: SPCX-USDC LP (unhedged) held 1.0h (exit: switched to ANT-USDC)
- -4.67  experiment trend_lp: MET-SOL LP (unhedged) held 5.0h, fees +0.24 (exit: fees fading (4h rate under half the 24h rate))
- -8.69  operator attention (5 min): MU-USDC LP (unhedged) held 1.4h, fees +0.12 (exit: day profit lock (day +$8.70 vs best +$18.74))

## Open now (unrealized, best first)

- +82.99  experiment trend_lp: ANT-SOL for 7.8h, fees so far +3.66
- +22.03  operator trades: zone short SOL
- +14.14  experiment fast_switch: ANT-USDC for 30.8h, fees so far +17.87
- +13.67  experiment unhedged_multi: NVDA-USDC for 37.8h, fees so far +0.72
- +11.02  experiment unhedged_multi: SOL-HYPE for 10.8h, fees so far +0.46
- +6.57  experiment spread3: ANT-SOL for 167.8h, fees so far +7.94
- +5.91  experiment unhedged_multi: SOL-USDC for 93.8h, fees so far +1.28
- +3.40  experiment spread3: SOL-HYPE for 165.8h, fees so far +4.11
- +1.72  experiment unhedged_multi: MU-USDC for 44.8h, fees so far +3.68
- +0.80  operator hedged: ANT-SOL for 166.8h, fees so far +0.96
- -0.01  operator hedged: MET-SOL for 16.8h, fees so far +0.06
- -0.12  experiment spread3: MET-SOL for 16.8h, fees so far +0.55

## Consistency by book (all days so far)

| Book | days | total $ | avg $/day | days up | worst day |
|---|---|---|---|---|---|
| experiment trend_lp | 17 | +253.03 | +14.88 | 13/17 | -14.50 |
| experiment unhedged | 17 | +248.86 | +14.64 | 11/17 | -53.91 |
| experiment unhedged_multi | 11 | +152.07 | +13.82 | 10/11 | -0.97 |
| experiment unhedged_park | 17 | +107.44 | +6.32 | 10/17 | -49.29 |
| experiment fast_switch | 17 | +105.54 | +6.21 | 11/17 | -12.92 |
| carry book | 17 | +82.95 | +4.88 | 13/17 | -11.16 |
| experiment spread3 | 17 | +57.25 | +3.37 | 14/17 | -6.64 |
| operator attention (5 min) | 15 | -50.56 | -3.37 | 9/15 | -45.03 |
| operator (all) | 17 | -79.09 | -4.65 | 9/17 | -39.27 |
| fast farm (5 min) | 15 | -104.60 | -6.97 | 6/15 | -72.90 |
| short-term (closed trades) | 14 | -254.43 | -18.17 | 6/14 | -136.29 |

## Which kinds of decision pay (all closed decisions)

| Decision | n | won | total $ | avg $ |
|---|---|---|---|---|
| experiment trend_lp: LP (unhedged), exit 'fees fading' | 17 | 9/17 | +98.62 | +5.80 |
| experiment fast_switch: LP + hedge, exit 'switched' | 22 | 7/22 | +96.59 | +4.39 |
| experiment unhedged: LP (unhedged), exit 'took profit +8.8%' | 1 | 1/1 | +88.33 | +88.33 |
| short-term: (trend watch), exit 'trailing stop +135%' | 1 | 1/1 | +88.15 | +88.15 |
| experiment unhedged: LP (unhedged), exit 'switched' | 11 | 8/11 | +67.82 | +6.17 |
| experiment trend_lp: LP (unhedged), exit 'took profit +5.4%' | 1 | 1/1 | +52.25 | +52.25 |
| short-term: (narrative), exit '+50% second target' | 2 | 2/2 | +47.73 | +23.87 |
| short-term: (trend watch), exit 'stop at entry' | 7 | 7/7 | +47.09 | +6.73 |
| experiment spread3: LP + hedge, exit 'pays under 3x lending' | 4 | 2/4 | +43.01 | +10.75 |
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
| experiment unhedged_multi: LP (unhedged), exit 'day profit lock' | 16 | 8/16 | +24.08 | +1.51 |
| short-term: (trend watch), exit 'trailing stop +15%' | 3 | 3/3 | +21.78 | +7.26 |
| short-term: (trend watch), exit '+58% second target' | 1 | 1/1 | +21.49 | +21.49 |
| short-term: (trend watch), exit '+53% second target' | 1 | 1/1 | +21.46 | +21.46 |
| short-term: (lowcap), exit 'trailing stop +47%' | 1 | 1/1 | +21.14 | +21.14 |
| short-term: (nio), exit 'trailing stop +19%' | 1 | 1/1 | +19.95 | +19.95 |

## Lessons the long-term books act on (tracker_data/lessons.json)

279 LP decisions so far. Entry conditions = the pool's trading pace when we entered (spike >= 1.5x its 24h pace,
fading < 0.67x) and whether its story was in today's topics. 'avoid' blocks those entries; it needs >= 6 decisions, 2 pools, 2 days.

| Entry conditions | n | avg return | won | pools | days | $ | verdict |
|---|---|---|---|---|---|---|---|
| fading|story | 64 | +0.89% | 38% | 10 | 14 | +412.02 | learning |
| spike|no story | 28 | +0.39% | 46% | 14 | 12 | +106.86 | learning |
| steady|story | 45 | +0.19% | 53% | 10 | 14 | +56.87 | learning |
| spike|story | 33 | +0.09% | 30% | 8 | 11 | +51.50 | learning |
| fading|no story | 62 | -0.00% | 27% | 16 | 14 | -7.55 | avoid |
| steady|no story | 31 | -0.09% | 32% | 11 | 10 | -61.92 | avoid |

Vehicle per token (unhedged LP vs LP + SOL short; switches once each has >= 3 decisions):

- SOL: LP + SOL short 4x avg +0.09%, LP (unhedged) 19x avg +0.38% -> use LP (unhedged)
- ANT: LP (unhedged) 78x avg +1.07%, LP + SOL short 2x avg -2.76% (learning)
- ZEC: LP (unhedged) 23x avg -0.76% (learning)
- MU: LP (unhedged) 9x avg -1.14% (learning)
- SKHY: LP (unhedged) 6x avg -0.69% (learning)
- MET: LP (unhedged) 3x avg -0.52%, LP + SOL short 1x avg +2.40% (learning)
- HYPE: LP (unhedged) 11x avg +0.02% (learning)
- SPCX: LP (unhedged) 7x avg -0.36%, LP + SOL short 7x avg +0.07% -> use LP + SOL short
- NVDA: LP (unhedged) 9x avg +0.10% (learning)
- cbBTC: LP (unhedged) 4x avg +0.12% (learning)
- JUP: LP + SOL short 4x avg +0.37% (learning)
- PUMP: LP + SOL short 1x avg -0.41% (learning)
- BRK.Bx: LP (unhedged) 3x avg +1.11%, LP + SOL short 1x avg +0.57% (learning)

Return by time held: 2-8h 82x avg -0.13%, <2h 69x avg -0.26%, >8h 128x avg +0.91%

## Short-term lessons (kind x market cap x news freshness; the live trader acts on these)

| Bucket | n | avg $ | won | coins | days | $ | verdict |
|---|---|---|---|---|---|---|---|
| nio|None|older | 21 | +2.82 | 57% | 1 | 11 | +59.25 | learning |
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
| NIO (SOL falling) | 21 | 57% | +59.25 | learning | 2 | +32.9% | 100% |
| AI / tech | 48 | 42% | +45.60 | learning | 227 | -7.7% | 35% |
| games / film / music | 3 | 67% | +1.85 | learning | 17 | -12.8% | 24% |
| animals | 1 | 0% | -2.67 | learning | 5 | +8.3% | 60% |
| no topic | 9 | 33% | -25.50 | avoid | 320 | -6.7% | 32% |
| viral X post | 13 | 38% | -31.26 | learning | 746 | -11.3% | 32% |
| news about the coin | 13 | 31% | -53.96 | avoid | 51 | -15.4% | 25% |
| calendar / holiday | 4 | 0% | -54.93 | learning | 39 | -10.7% | 28% |
| other | 46 | 37% | -94.37 | learning | 247 | -5.6% | 33% |
| crypto / finance | 14 | 21% | -98.44 | learning | 70 | +4.6% | 33% |

| Story size at the buy | real trades | won | real $ | verdict | practice trades | practice avg |
|---|---|---|---|---|---|---|
| top 3 story | 6 | 0% | -80.86 | learning | 37 | -10.2% |
| story #4-10 | 65 | 40% | -40.82 | learning | 131 | -10.8% |
| story #11+ | 8 | 38% | -19.93 | learning | 22 | -16.6% |

## Viral watch lessons (748 outcomes: real viral buys + every viral find shadow-traded under the viral rule)

| Condition | Value | n | avg return | won | verdict |
|---|---|---|---|---|---|
| views | 1-5M | 261 | -17.1% | 22% | avoid |
| views | 5M+ | 141 | -17.6% | 26% | avoid |
| views | under 1M (likes only) | 346 | -12.4% | 32% | avoid |
| post age | 6-24h | 115 | -21.6% | 30% | avoid |
| post age | over 24h | 418 | -14.0% | 26% | avoid |
| post age | under 6h | 44 | -25.6% | 16% | avoid |
| post age | unknown | 171 | -10.4% | 31% | avoid |
| coin 1h move | +30-100% | 99 | -16.8% | 26% | avoid |
| coin 1h move | over +100% | 242 | -23.9% | 26% | avoid |
| coin 1h move | under +30% | 407 | -9.3% | 28% | avoid |
| market cap | large (>$10M) | 12 | -11.6% | 33% | avoid |
| market cap | micro (<$100k) | 497 | -16.9% | 26% | avoid |
| market cap | mid ($1-10M) | 12 | -7.1% | 33% | avoid |
| market cap | small ($100k-1M) | 56 | -14.8% | 27% | avoid |
| market cap | unknown | 171 | -10.4% | 31% | avoid |
| creator wallet | mass launcher (> 50 launches) | 260 | -12.8% | 26% | avoid |
| creator wallet | normal | 488 | -16.2% | 28% | avoid |
| momentum at signal | dipping | 157 | -17.0% | 21% | avoid |
| momentum at signal | rising | 591 | -14.5% | 29% | avoid |
| coin age | 1-6h | 40 | -21.2% | 25% | avoid |
| coin age | 1-7 days | 62 | -7.1% | 34% | avoid |
| coin age | 6-24h | 38 | -7.7% | 32% | avoid |
| coin age | 7-30 days | 71 | -12.0% | 21% | avoid |
| coin age | over 30 days (old coin) | 164 | -13.2% | 26% | avoid |
| coin age | under 1h | 189 | -24.6% | 25% | avoid |
| coin age | unknown | 184 | -10.8% | 30% | avoid |

A decision kind needs several winning days across different stories before it gets more money (evidence first).
