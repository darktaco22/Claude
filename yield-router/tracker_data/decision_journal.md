# Decision journal (updated 12-20 22:47 UTC)

What made and lost money, so we keep doing what pays consistently (owner 12-02). Paper books; $ net of costs.

## Today (2026-12-20): $ per book

| Book | $ today |
|---|---|
| short-term (closed trades) | +13.48 |
| operator (all) | +4.27 |
| carry book | +3.15 |
| experiment fast_switch | +2.03 |
| experiment spread3 | +0.70 |
| experiment unhedged_multi | -6.42 |
| experiment unhedged | -8.03 |
| experiment trend_lp | -8.08 |
| fast farm (5 min) | -14.53 |
| operator attention (5 min) | -16.55 |
| experiment unhedged_park | -24.36 |

## Today's closed decisions, best first

- +10.46  short-term: NIO (nio) (exit: trailing stop +16%)
- +3.02  short-term: NIO (nio) (exit: time limit 12h)
- +2.80  fast farm (5 min): cbBTC-USDC LP (unhedged) held 8.6h, fees +0.65 (exit: trading fading (last hour 30% of the 24h pace))
- +1.37  operator attention (5 min): JUP-SOL LP + SOL short held 4.1h, fees +0.08 (exit: pays under 3x lending)
- -0.03  operator hedged: MET-SOL LP + hedge held 50.0h, fees +0.13 (exit: pays under 3x lending)
- -0.31  experiment spread3: MET-SOL LP + hedge held 50.0h, fees +1.13 (exit: pays under 3x lending)
- -2.74  experiment unhedged_multi: HYPE-SOL LP (unhedged) held 12.0h, fees +0.38 (exit: day profit lock (day +$-4.73 vs best +$19.09))
- -3.24  fast farm (5 min): JUP-SOL LP + SOL short held 0.1h (exit: pays under 3x lending)
- -3.73  experiment unhedged_multi: WBTC-SOL LP (unhedged) held 12.0h, fees +0.54 (exit: day profit lock (day +$-4.73 vs best +$19.09))
- -5.10  operator attention (5 min): SOL-USDC LP (unhedged) held 19.4h, fees +0.79 (exit: trading fading (last hour 31% of the 24h pace))
- -7.33  fast farm (5 min): SOL-USDC LP (unhedged) held 19.4h, fees +1.14 (exit: trading fading (last hour 31% of the 24h pace))
- -8.08  experiment unhedged: WBTC-SOL LP (unhedged) held 12.0h, fees +1.16 (exit: day profit lock (day +$-6.20 vs best +$20.83))
- -8.13  experiment trend_lp: WBTC-SOL LP (unhedged) held 12.0h, fees +1.17 (exit: day profit lock (day +$-6.24 vs best +$20.95))

## Open now (unrealized, best first)

- +23.89  experiment fast_switch: ANT-USDC for 78.8h, fees so far +28.55
- +19.68  operator trades: zone short SOL
- +8.27  experiment spread3: ANT-SOL for 215.8h, fees so far +9.69
- +5.19  experiment spread3: SOL-HYPE for 213.8h, fees so far +5.83
- +1.00  operator hedged: ANT-SOL for 214.8h, fees so far +1.18
- -0.03  operator hedged: WBTC-SOL for 14.8h, fees so far +0.05
- -0.29  experiment spread3: WBTC-SOL for 14.8h, fees so far +0.42
- -8.11  fast farm (5 min): WBTC-SOL for 3.8h, fees so far +0.31
- -8.65  experiment unhedged_park: ANT-SOL for 45.8h, fees so far +5.67
- -13.76  operator attention (5 min): SOL-HYPE for 9.1h, fees so far +1.06

## Consistency by book (all days so far)

| Book | days | total $ | avg $/day | days up | worst day |
|---|---|---|---|---|---|
| experiment trend_lp | 19 | +252.64 | +13.30 | 14/19 | -14.50 |
| experiment unhedged | 19 | +245.23 | +12.91 | 12/19 | -53.91 |
| experiment unhedged_multi | 13 | +150.62 | +11.59 | 11/13 | -6.42 |
| experiment fast_switch | 19 | +115.29 | +6.07 | 13/19 | -12.92 |
| experiment unhedged_park | 19 | +110.06 | +5.79 | 11/19 | -49.29 |
| carry book | 19 | +78.94 | +4.15 | 14/19 | -11.16 |
| experiment spread3 | 19 | +60.26 | +3.17 | 16/19 | -6.64 |
| operator attention (5 min) | 17 | -71.94 | -4.23 | 9/17 | -45.03 |
| operator (all) | 19 | -81.28 | -4.28 | 10/19 | -39.27 |
| fast farm (5 min) | 17 | -125.13 | -7.36 | 6/17 | -72.90 |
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

304 LP decisions so far. Entry conditions = the pool's trading pace when we entered (spike >= 1.5x its 24h pace,
fading < 0.67x) and whether its story was in today's topics. 'avoid' blocks those entries; it needs >= 6 decisions, 2 pools, 2 days.

| Entry conditions | n | avg return | won | pools | days | $ | verdict |
|---|---|---|---|---|---|---|---|
| fading|story | 65 | +0.89% | 38% | 10 | 15 | +416.37 | learning |
| spike|no story | 40 | +0.36% | 40% | 16 | 14 | +162.19 | learning |
| spike|story | 34 | +0.22% | 32% | 8 | 12 | +64.71 | learning |
| steady|story | 47 | +0.17% | 51% | 11 | 16 | +52.37 | learning |
| fading|no story | 67 | +0.09% | 30% | 16 | 16 | +18.78 | learning |
| steady|no story | 35 | -0.07% | 31% | 13 | 11 | -67.61 | avoid |

Vehicle per token (unhedged LP vs LP + SOL short; switches once each has >= 3 decisions):

- SOL: LP + SOL short 4x avg +0.09%, LP (unhedged) 23x avg +0.50% -> use LP (unhedged)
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

Return by time held: 2-8h 87x avg -0.15%, <2h 71x avg -0.26%, >8h 146x avg +0.91%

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
| AI / tech | 48 | 42% | +45.60 | learning | 276 | -5.7% | 38% |
| games / film / music | 3 | 67% | +1.85 | learning | 20 | -11.6% | 25% |
| animals | 1 | 0% | -2.67 | learning | 5 | +8.3% | 60% |
| no topic | 9 | 33% | -25.50 | avoid | 361 | -5.4% | 34% |
| viral X post | 13 | 38% | -31.26 | learning | 840 | -10.6% | 33% |
| news about the coin | 13 | 31% | -53.96 | avoid | 71 | -14.2% | 25% |
| calendar / holiday | 4 | 0% | -54.93 | learning | 51 | -6.5% | 35% |
| other | 46 | 37% | -94.37 | learning | 287 | -6.4% | 33% |
| crypto / finance | 14 | 21% | -98.44 | learning | 86 | +3.2% | 35% |

| Story size at the buy | real trades | won | real $ | verdict | practice trades | practice avg |
|---|---|---|---|---|---|---|
| top 3 story | 6 | 0% | -80.86 | learning | 39 | -9.0% |
| story #4-10 | 65 | 40% | -40.82 | learning | 158 | -11.2% |
| story #11+ | 8 | 38% | -19.93 | learning | 24 | -17.5% |

## Viral watch lessons (863 outcomes: real viral buys + every viral find shadow-traded under the viral rule)

| Condition | Value | n | avg return | won | verdict |
|---|---|---|---|---|---|
| views | 1-5M | 310 | -17.6% | 22% | avoid |
| views | 5M+ | 161 | -15.8% | 28% | avoid |
| views | under 1M (likes only) | 392 | -11.6% | 33% | avoid |
| post age | 6-24h | 136 | -19.8% | 29% | avoid |
| post age | over 24h | 490 | -14.1% | 27% | avoid |
| post age | under 6h | 44 | -25.6% | 16% | avoid |
| post age | unknown | 193 | -9.4% | 32% | avoid |
| coin 1h move | +30-100% | 122 | -18.5% | 26% | avoid |
| coin 1h move | over +100% | 278 | -23.1% | 26% | avoid |
| coin 1h move | under +30% | 463 | -8.4% | 29% | avoid |
| market cap | large (>$10M) | 13 | -11.1% | 31% | avoid |
| market cap | micro (<$100k) | 579 | -16.5% | 26% | avoid |
| market cap | mid ($1-10M) | 12 | -7.1% | 33% | avoid |
| market cap | small ($100k-1M) | 66 | -14.8% | 29% | avoid |
| market cap | unknown | 193 | -9.4% | 32% | avoid |
| creator wallet | mass launcher (> 50 launches) | 300 | -11.9% | 28% | avoid |
| creator wallet | normal | 563 | -15.9% | 28% | avoid |
| momentum at signal | dipping | 172 | -15.6% | 23% | avoid |
| momentum at signal | rising | 691 | -14.3% | 29% | avoid |
| coin age | 1-6h | 51 | -28.8% | 20% | avoid |
| coin age | 1-7 days | 74 | -7.5% | 34% | avoid |
| coin age | 6-24h | 44 | -10.4% | 30% | avoid |
| coin age | 7-30 days | 81 | -9.2% | 26% | avoid |
| coin age | over 30 days (old coin) | 180 | -12.2% | 27% | avoid |
| coin age | under 1h | 227 | -22.6% | 26% | avoid |
| coin age | unknown | 206 | -9.7% | 31% | avoid |

A decision kind needs several winning days across different stories before it gets more money (evidence first).
