# Decision journal (updated 12-31 14:07 UTC)

What made and lost money, so we keep doing what pays consistently (owner 12-02). Paper books; $ net of costs.

## Today (2026-12-31): $ per book

| Book | $ today |
|---|---|
| experiment trend_lp | +11.59 |
| experiment unhedged_multi | +10.69 |
| operator attention (5 min) | +9.55 |
| experiment unhedged | +0.18 |
| experiment spread3 | -2.87 |
| short-term (closed trades) | -3.44 |
| carry book | -4.33 |
| experiment fast_switch | -4.59 |
| experiment unhedged_park | -4.81 |
| operator (all) | -6.53 |

## Today's closed decisions, best first

- +10.97  operator attention (5 min): cbBTC-USDC LP (unhedged) held 17.9h, fees +0.37 (exit: trading fading (last hour 33% of the 24h pace))
- -0.17  operator hedged: ANT-SOL LP + hedge held 1.0h, fees +0.01 (exit: pays under lending on its 24h pace)
- -0.18  operator hedged: ANT-USDC LP + hedge held 1.0h (exit: pays under lending on its 24h pace)
- -1.49  experiment spread3: ANT-SOL LP + hedge held 1.0h, fees +0.05 (exit: pays under lending on its 24h pace)
- -1.51  experiment spread3: ANT-USDC LP + hedge held 1.0h, fees +0.02 (exit: pays under lending on its 24h pace)
- -1.61  short-term: three (fast) (exit: flat after 2h (-3%, best +3%))
- -1.83  short-term: NIO (nio) (exit: SOL back at its 4h high ($61.24))
- -1.93  operator attention (5 min): ZEC-USDC LP (unhedged) held 3.2h, fees +0.12 (exit: trading fading (last hour 33% of the 24h pace))
- -4.73  experiment fast_switch: ANT-SOL LP + hedge held 1.0h, fees +0.14 (exit: pays under lending on its 24h pace)
- -11.29  experiment unhedged_park: ANT-SOL LP (unhedged) held 4.0h, fees +0.36 (exit: switched to ZEC-USDC)
- -12.68  experiment trend_lp: PUMP-SOL LP (unhedged) held 4.0h, fees +0.29 (exit: switched to MET-SOL)
- -14.14  experiment trend_lp: ANT-SOL LP (unhedged) held 4.0h, fees +0.46 (exit: fees fading (4h rate under half the 24h rate))
- -14.59  experiment unhedged: ANT-SOL LP (unhedged) held 4.0h, fees +0.47 (exit: switched to ZEC-USDC)

## Open now (unrealized, best first)

- +38.40  experiment trend_lp: MET-SOL for 5.1h, fees so far +0.60
- +14.76  experiment unhedged: ZEC-USDC for 9.1h, fees so far +1.08
- +11.42  experiment unhedged_park: ZEC-USDC for 9.1h, fees so far +0.84
- +11.24  experiment unhedged_multi: ZEC-USDC for 13.1h, fees so far +0.58
- +10.25  operator attention (5 min): SOL-HYPE for 4.9h, fees so far +0.54
- +8.06  operator trades: zone short SOL
- +3.22  experiment unhedged_multi: HYPE-USDC for 13.1h, fees so far +0.12
- -0.73  experiment unhedged_multi: cbBTC-SOL for 13.1h, fees so far +0.33
- -3.05  experiment unhedged_multi: ANT-SOL for 13.1h, fees so far +0.79

## Consistency by book (all days so far)

| Book | days | total $ | avg $/day | days up | worst day |
|---|---|---|---|---|---|
| experiment unhedged_multi | 24 | +216.70 | +9.03 | 17/24 | -22.69 |
| experiment unhedged | 30 | +226.41 | +7.55 | 18/30 | -53.91 |
| experiment trend_lp | 30 | +200.43 | +6.68 | 19/30 | -36.37 |
| experiment fast_switch | 30 | +116.80 | +3.89 | 20/30 | -12.92 |
| carry book | 30 | +75.93 | +2.53 | 21/30 | -11.16 |
| experiment spread3 | 30 | +54.14 | +1.80 | 23/30 | -7.89 |
| experiment unhedged_park | 30 | -33.36 | -1.11 | 12/30 | -49.29 |
| operator attention (5 min) | 28 | -83.67 | -2.99 | 14/28 | -45.03 |
| operator (all) | 30 | -93.15 | -3.10 | 15/30 | -39.27 |
| fast farm (5 min) | 25 | -195.46 | -7.82 | 8/25 | -72.90 |
| short-term (closed trades) | 24 | -242.44 | -10.10 | 11/24 | -136.29 |

## Which kinds of decision pay (all closed decisions)

| Decision | n | won | total $ | avg $ |
|---|---|---|---|---|
| experiment fast_switch: LP + hedge, exit 'switched' | 24 | 8/24 | +130.51 | +5.44 |
| experiment trend_lp: LP (unhedged), exit 'fees fading' | 31 | 14/31 | +112.21 | +3.62 |
| experiment unhedged: LP (unhedged), exit 'took profit +8.8%' | 1 | 1/1 | +88.33 | +88.33 |
| short-term: (trend watch), exit 'trailing stop +135%' | 1 | 1/1 | +88.15 | +88.15 |
| experiment unhedged_multi: LP (unhedged), exit 'day profit lock' | 32 | 14/32 | +82.68 | +2.58 |
| experiment trend_lp: LP (unhedged), exit 'switched' | 20 | 10/20 | +66.72 | +3.34 |
| experiment trend_lp: LP (unhedged), exit 'took profit +5.4%' | 1 | 1/1 | +52.25 | +52.25 |
| short-term: (narrative), exit '+50% second target' | 2 | 2/2 | +47.73 | +23.87 |
| short-term: (trend watch), exit 'stop at entry' | 7 | 7/7 | +47.09 | +6.73 |
| experiment spread3: LP + hedge, exit 'pays under 3x lending' | 17 | 4/17 | +44.98 | +2.65 |
| experiment unhedged_multi: LP (unhedged), exit 'took profit +8.6%' | 1 | 1/1 | +41.76 | +41.76 |
| experiment unhedged: LP (unhedged), exit 'took profit +3.7%' | 1 | 1/1 | +41.48 | +41.48 |
| experiment unhedged: LP (unhedged), exit 'day profit lock' | 13 | 7/13 | +38.40 | +2.95 |
| experiment unhedged_park: LP (unhedged), exit 'took profit +3.7%' | 1 | 1/1 | +36.99 | +36.99 |
| short-term: (trend watch), exit 'trailing stop +41%' | 1 | 1/1 | +34.55 | +34.55 |
| experiment unhedged: LP (unhedged), exit 'took profit +3.1%' | 1 | 1/1 | +29.58 | +29.58 |
| experiment unhedged_park: LP (unhedged), exit 'took profit +3.1%' | 1 | 1/1 | +28.70 | +28.70 |
| experiment unhedged_multi: LP (unhedged), exit 'took profit +5.3%' | 1 | 1/1 | +26.53 | +26.53 |
| short-term: (trend watch), exit '+56% second target' | 1 | 1/1 | +26.35 | +26.35 |
| operator attention: LP + SOL short, exit 'day profit lock' | 4 | 4/4 | +22.46 | +5.62 |
| short-term: (trend watch), exit 'trailing stop +15%' | 3 | 3/3 | +21.78 | +7.26 |
| short-term: (trend watch), exit '+58% second target' | 1 | 1/1 | +21.49 | +21.49 |
| short-term: (trend watch), exit '+53% second target' | 1 | 1/1 | +21.46 | +21.46 |
| short-term: (lowcap), exit 'trailing stop +47%' | 1 | 1/1 | +21.14 | +21.14 |
| short-term: (nio), exit 'trailing stop +19%' | 1 | 1/1 | +19.95 | +19.95 |

## Lessons the long-term books act on (tracker_data/lessons.json)

444 LP decisions so far. Entry conditions = the pool's trading pace when we entered (spike >= 1.5x its 24h pace,
fading < 0.67x) and whether its story was in today's topics. 'avoid' blocks those entries; it needs >= 6 decisions, 2 pools, 2 days.

| Entry conditions | n | avg return | won | pools | days | $ | verdict |
|---|---|---|---|---|---|---|---|
| fading|story | 93 | +0.67% | 37% | 11 | 24 | +412.26 | learning |
| steady|story | 79 | +0.20% | 53% | 14 | 26 | +124.72 | learning |
| spike|no story | 65 | +0.10% | 38% | 18 | 25 | +110.28 | learning |
| fading|no story | 88 | +0.06% | 28% | 20 | 20 | +16.56 | learning |
| spike|story | 47 | -0.27% | 28% | 12 | 18 | -150.81 | avoid |
| steady|no story | 56 | -0.17% | 32% | 15 | 21 | -152.45 | avoid |

Vehicle per token (unhedged LP vs LP + SOL short; switches once each has >= 3 decisions):

- SOL: LP + SOL short 5x avg -0.52%, LP (unhedged) 30x avg +0.05% -> use LP (unhedged)
- ANT: LP (unhedged) 107x avg +0.84%, LP + SOL short 3x avg -1.94% -> use LP (unhedged)
- ZEC: LP (unhedged) 46x avg -0.42%, LP + SOL short 1x avg -2.86% (learning)
- MU: LP (unhedged) 14x avg -0.88% (learning)
- SKHY: LP (unhedged) 14x avg -0.72% (learning)
- WBTC: LP (unhedged) 9x avg -0.28%, LP + SOL short 1x avg -1.58% (learning)
- HYPE: LP (unhedged) 21x avg +0.01%, LP + SOL short 1x avg -0.56% (learning)
- cbBTC: LP (unhedged) 11x avg -0.16%, LP + SOL short 2x avg +0.15% (learning)
- MET: LP (unhedged) 7x avg +0.01%, LP + SOL short 5x avg +0.49% -> use LP + SOL short
- SPCX: LP (unhedged) 7x avg -0.36%, LP + SOL short 7x avg +0.07% -> use LP + SOL short
- NVDA: LP (unhedged) 12x avg +0.31% (learning)
- PUMP: LP (unhedged) 5x avg +0.58%, LP + SOL short 4x avg -0.53% -> use LP (unhedged)
- JUP: LP + SOL short 6x avg +0.22% (learning)
- BRK.Bx: LP (unhedged) 3x avg +1.11%, LP + SOL short 1x avg +0.57% (learning)

Return by time held: 2-8h 143x avg -0.25%, <2h 82x avg -0.30%, >8h 219x avg +0.63%

## Short-term lessons (kind x market cap x news freshness; the live trader acts on these)

| Bucket | n | avg $ | won | coins | days | $ | verdict |
|---|---|---|---|---|---|---|---|
| nio|None|older | 34 | +2.06 | 56% | 1 | 20 | +69.99 | learning |
| narrative|micro (<$100k)|fresh | 2 | +12.04 | 50% | 2 | 2 | +24.08 | learning |
| narrative|small ($100k-1M)|older | 8 | +2.10 | 62% | 6 | 4 | +16.81 | favour |
| narrative|micro (<$100k)|older | 3 | +0.92 | 67% | 3 | 3 | +2.76 | learning |
| fast|None|older | 3 | +0.32 | 67% | 3 | 2 | +0.97 | learning |
| fast|mid ($1-10M)|older | 1 | -1.61 | 0% | 1 | 1 | -1.61 | learning |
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
| fast|mid ($1-10M)|fresh | 9 | -3.04 | 33% | 6 | 6 | -27.35 | avoid |
| top story|mid ($1-10M)|older | 2 | -13.72 | 0% | 2 | 1 | -27.45 | learning |
| trend watch|small ($100k-1M)|older | 19 | -3.19 | 37% | 18 | 6 | -60.62 | learning |
| trend watch|micro (<$100k)|older | 65 | -1.41 | 37% | 55 | 11 | -91.63 | learning |

## Short-term lessons by coin age at the buy

| Coin age | n | avg $ | won | $ | verdict |
|---|---|---|---|---|---|
| 6-24h | 14 | -9.91 | 7% | -138.75 | avoid |
| 1-7 days | 44 | -0.05 | 39% | -2.32 | learning |
| over 30 days (old coin) | 50 | +0.39 | 46% | +19.46 | learning |
| 1-6h | 20 | -2.52 | 40% | -50.36 | learning |
| 7-30 days | 13 | -5.75 | 23% | -74.69 | avoid |
| under 1h | 2 | -11.72 | 0% | -23.44 | learning |

## Short-term lessons by narrative (owner 12-08: which stories bring the most profit)

| Narrative | real trades | won | real $ | verdict | practice trades | practice avg | practice won |
|---|---|---|---|---|---|---|---|
| NIO (SOL falling) | 34 | 56% | +69.99 | learning | 5 | +22.4% | 100% |
| AI / tech | 49 | 41% | +44.62 | learning | 519 | -5.6% | 37% |
| games / film / music | 3 | 67% | +1.85 | learning | 35 | -11.1% | 23% |
| animals | 1 | 0% | -2.67 | learning | 5 | +8.3% | 60% |
| no topic | 9 | 33% | -25.50 | avoid | 574 | -4.5% | 34% |
| viral X post | 13 | 38% | -31.26 | learning | 1434 | -9.4% | 33% |
| news about the coin | 13 | 31% | -53.96 | avoid | 120 | -11.3% | 29% |
| calendar / holiday | 4 | 0% | -54.93 | learning | 124 | -10.2% | 30% |
| other | 48 | 38% | -92.14 | learning | 716 | -7.4% | 33% |
| crypto / finance | 14 | 21% | -98.44 | learning | 200 | -3.7% | 35% |

| Story size at the buy | real trades | won | real $ | verdict | practice trades | practice avg |
|---|---|---|---|---|---|---|
| top 3 story | 6 | 0% | -80.86 | learning | 53 | -7.6% |
| story #4-10 | 65 | 40% | -40.82 | learning | 378 | -12.7% |
| story #11+ | 8 | 38% | -19.93 | learning | 39 | -13.0% |

## Viral watch lessons (1401 outcomes: real viral buys + every viral find shadow-traded under the viral rule)

| Condition | Value | n | avg return | won | verdict |
|---|---|---|---|---|---|
| views | 1-5M | 486 | -18.8% | 21% | avoid |
| views | 5M+ | 270 | -12.6% | 28% | avoid |
| views | under 1M (likes only) | 645 | -13.5% | 30% | avoid |
| post age | 6-24h | 206 | -19.7% | 28% | avoid |
| post age | over 24h | 809 | -15.2% | 25% | avoid |
| post age | under 6h | 62 | -21.4% | 24% | avoid |
| post age | unknown | 324 | -11.0% | 29% | avoid |
| coin 1h move | +30-100% | 214 | -19.9% | 26% | avoid |
| coin 1h move | over +100% | 423 | -23.8% | 26% | avoid |
| coin 1h move | under +30% | 764 | -9.0% | 26% | avoid |
| market cap | large (>$10M) | 25 | -10.8% | 20% | avoid |
| market cap | micro (<$100k) | 935 | -17.2% | 25% | avoid |
| market cap | mid ($1-10M) | 17 | -5.8% | 35% | learning |
| market cap | small ($100k-1M) | 100 | -12.5% | 31% | avoid |
| market cap | unknown | 324 | -11.0% | 29% | avoid |
| creator wallet | mass launcher (> 50 launches) | 484 | -9.9% | 27% | avoid |
| creator wallet | normal | 917 | -17.9% | 26% | avoid |
| momentum at signal | dipping | 281 | -13.4% | 22% | avoid |
| momentum at signal | rising | 1120 | -15.6% | 28% | avoid |
| coin age | 1-6h | 103 | -32.4% | 20% | avoid |
| coin age | 1-7 days | 116 | -12.5% | 30% | avoid |
| coin age | 6-24h | 70 | -15.2% | 29% | avoid |
| coin age | 7-30 days | 134 | -9.0% | 25% | avoid |
| coin age | over 30 days (old coin) | 317 | -9.4% | 25% | avoid |
| coin age | under 1h | 324 | -23.0% | 26% | avoid |
| coin age | unknown | 337 | -11.1% | 28% | avoid |

A decision kind needs several winning days across different stories before it gets more money (evidence first).
