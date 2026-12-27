# Decision journal (updated 12-27 23:24 UTC)

What made and lost money, so we keep doing what pays consistently (owner 12-02). Paper books; $ net of costs.

## Today (2026-12-27): $ per book

| Book | $ today |
|---|---|
| experiment trend_lp | +7.23 |
| experiment unhedged_multi | +3.05 |
| experiment unhedged | +1.32 |
| operator (all) | +1.22 |
| operator attention (5 min) | +1.05 |
| experiment fast_switch | +0.13 |
| carry book | +0.12 |
| experiment spread3 | +0.12 |
| experiment unhedged_park | -0.08 |
| fast farm (5 min) | -0.34 |

## Today's closed decisions, best first

- +8.19  experiment trend_lp: cbBTC-SOL LP (unhedged) held 21.0h, fees +1.55 (exit: day profit lock (day +$9.00 vs best +$22.72))
- +1.44  operator attention (5 min): cbBTC-SOL LP + SOL short held 22.6h, fees +0.65 (exit: day profit lock (day +$2.29 vs best +$5.01))
- +0.17  fast farm (5 min): cbBTC-SOL LP + SOL short held 15.2h, fees +0.48 (exit: day profit lock (day +$1.36 vs best +$5.18))
- -1.65  experiment unhedged_multi: SOL-HYPE LP (unhedged) held 43.0h, fees +0.76 (exit: day profit lock (day +$4.81 vs best +$21.91))
- -3.09  experiment unhedged_multi: ANT-SOL LP (unhedged) held 43.0h, fees +0.39 (exit: day profit lock (day +$4.81 vs best +$21.91))
- -5.96  experiment unhedged_multi: ZEC-SOL LP (unhedged) held 43.0h, fees +1.33 (exit: day profit lock (day +$4.81 vs best +$21.91))
- -14.70  experiment unhedged_park: ZEC-SOL LP (unhedged) held 33.0h, fees +1.83 (exit: day profit lock (day +$2.47 vs best +$6.11))
- -18.33  experiment unhedged: ZEC-SOL LP (unhedged) held 33.0h, fees +2.28 (exit: day profit lock (day +$3.08 vs best +$7.62))

## Open now (unrealized, best first)

- +17.26  operator trades: zone short SOL

## Consistency by book (all days so far)

| Book | days | total $ | avg $/day | days up | worst day |
|---|---|---|---|---|---|
| experiment unhedged_multi | 20 | +185.73 | +9.29 | 14/20 | -22.69 |
| experiment unhedged | 26 | +225.92 | +8.69 | 16/26 | -53.91 |
| experiment trend_lp | 26 | +190.27 | +7.32 | 16/26 | -36.37 |
| experiment fast_switch | 26 | +120.99 | +4.65 | 17/26 | -12.92 |
| carry book | 26 | +79.88 | +3.07 | 18/26 | -11.16 |
| experiment spread3 | 26 | +56.64 | +2.18 | 20/26 | -7.89 |
| experiment unhedged_park | 26 | -5.77 | -0.22 | 12/26 | -49.29 |
| operator (all) | 26 | -83.68 | -3.22 | 14/26 | -39.27 |
| operator attention (5 min) | 24 | -103.84 | -4.33 | 12/24 | -45.03 |
| fast farm (5 min) | 24 | -191.95 | -8.00 | 8/24 | -72.90 |
| short-term (closed trades) | 21 | -248.71 | -11.84 | 9/21 | -136.29 |

## Which kinds of decision pay (all closed decisions)

| Decision | n | won | total $ | avg $ |
|---|---|---|---|---|
| experiment fast_switch: LP + hedge, exit 'switched' | 24 | 8/24 | +130.51 | +5.44 |
| experiment trend_lp: LP (unhedged), exit 'fees fading' | 27 | 12/27 | +106.71 | +3.95 |
| experiment trend_lp: LP (unhedged), exit 'switched' | 16 | 9/16 | +100.64 | +6.29 |
| experiment unhedged: LP (unhedged), exit 'took profit +8.8%' | 1 | 1/1 | +88.33 | +88.33 |
| short-term: (trend watch), exit 'trailing stop +135%' | 1 | 1/1 | +88.15 | +88.15 |
| experiment unhedged_multi: LP (unhedged), exit 'day profit lock' | 25 | 10/25 | +63.51 | +2.54 |
| experiment trend_lp: LP (unhedged), exit 'took profit +5.4%' | 1 | 1/1 | +52.25 | +52.25 |
| short-term: (narrative), exit '+50% second target' | 2 | 2/2 | +47.73 | +23.87 |
| short-term: (trend watch), exit 'stop at entry' | 7 | 7/7 | +47.09 | +6.73 |
| experiment spread3: LP + hedge, exit 'pays under 3x lending' | 17 | 4/17 | +44.98 | +2.65 |
| experiment unhedged_multi: LP (unhedged), exit 'took profit +8.6%' | 1 | 1/1 | +41.76 | +41.76 |
| experiment unhedged: LP (unhedged), exit 'took profit +3.7%' | 1 | 1/1 | +41.48 | +41.48 |
| experiment unhedged_park: LP (unhedged), exit 'took profit +3.7%' | 1 | 1/1 | +36.99 | +36.99 |
| short-term: (trend watch), exit 'trailing stop +41%' | 1 | 1/1 | +34.55 | +34.55 |
| experiment unhedged: LP (unhedged), exit 'day profit lock' | 12 | 6/12 | +29.60 | +2.47 |
| experiment unhedged: LP (unhedged), exit 'took profit +3.1%' | 1 | 1/1 | +29.58 | +29.58 |
| experiment unhedged_park: LP (unhedged), exit 'took profit +3.1%' | 1 | 1/1 | +28.70 | +28.70 |
| experiment unhedged_multi: LP (unhedged), exit 'took profit +5.3%' | 1 | 1/1 | +26.53 | +26.53 |
| short-term: (trend watch), exit '+56% second target' | 1 | 1/1 | +26.35 | +26.35 |
| operator attention: LP + SOL short, exit 'day profit lock' | 4 | 4/4 | +22.46 | +5.62 |
| short-term: (trend watch), exit 'trailing stop +15%' | 3 | 3/3 | +21.78 | +7.26 |
| experiment unhedged: LP (unhedged), exit 'switched' | 14 | 9/14 | +21.75 | +1.55 |
| short-term: (trend watch), exit '+58% second target' | 1 | 1/1 | +21.49 | +21.49 |
| short-term: (trend watch), exit '+53% second target' | 1 | 1/1 | +21.46 | +21.46 |
| short-term: (lowcap), exit 'trailing stop +47%' | 1 | 1/1 | +21.14 | +21.14 |

## Lessons the long-term books act on (tracker_data/lessons.json)

406 LP decisions so far. Entry conditions = the pool's trading pace when we entered (spike >= 1.5x its 24h pace,
fading < 0.67x) and whether its story was in today's topics. 'avoid' blocks those entries; it needs >= 6 decisions, 2 pools, 2 days.

| Entry conditions | n | avg return | won | pools | days | $ | verdict |
|---|---|---|---|---|---|---|---|
| fading|story | 86 | +0.73% | 38% | 11 | 22 | +421.67 | learning |
| spike|no story | 61 | +0.11% | 39% | 18 | 21 | +122.48 | learning |
| steady|story | 64 | +0.16% | 50% | 14 | 22 | +72.88 | learning |
| fading|no story | 87 | +0.05% | 28% | 20 | 19 | +15.63 | learning |
| steady|no story | 49 | -0.12% | 33% | 14 | 17 | -104.47 | avoid |
| spike|story | 43 | -0.23% | 28% | 12 | 16 | -116.74 | avoid |

Vehicle per token (unhedged LP vs LP + SOL short; switches once each has >= 3 decisions):

- SOL: LP + SOL short 4x avg +0.09%, LP (unhedged) 30x avg +0.05% -> use LP + SOL short
- ANT: LP (unhedged) 94x avg +0.96%, LP + SOL short 3x avg -1.94% -> use LP (unhedged)
- ZEC: LP (unhedged) 40x avg -0.66%, LP + SOL short 1x avg -2.86% (learning)
- MU: LP (unhedged) 13x avg -0.98% (learning)
- SKHY: LP (unhedged) 14x avg -0.72% (learning)
- WBTC: LP (unhedged) 8x avg -0.50%, LP + SOL short 1x avg -1.58% (learning)
- HYPE: LP (unhedged) 19x avg +0.04%, LP + SOL short 1x avg -0.56% (learning)
- MET: LP (unhedged) 6x avg +0.28%, LP + SOL short 5x avg +0.49% -> use LP + SOL short
- SPCX: LP (unhedged) 7x avg -0.36%, LP + SOL short 7x avg +0.07% -> use LP + SOL short
- NVDA: LP (unhedged) 12x avg +0.31% (learning)
- cbBTC: LP (unhedged) 6x avg +0.25%, LP + SOL short 2x avg +0.15% (learning)
- PUMP: LP (unhedged) 2x avg +0.88%, LP + SOL short 4x avg -0.53% (learning)
- JUP: LP + SOL short 6x avg +0.22% (learning)
- BRK.Bx: LP (unhedged) 3x avg +1.11%, LP + SOL short 1x avg +0.57% (learning)

Return by time held: 2-8h 130x avg -0.24%, <2h 76x avg -0.28%, >8h 200x avg +0.66%

## Short-term lessons (kind x market cap x news freshness; the live trader acts on these)

| Bucket | n | avg $ | won | coins | days | $ | verdict |
|---|---|---|---|---|---|---|---|
| nio|None|older | 31 | +2.10 | 55% | 1 | 18 | +64.97 | learning |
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
| NIO (SOL falling) | 31 | 55% | +64.97 | learning | 4 | +23.7% | 100% |
| AI / tech | 48 | 42% | +45.60 | learning | 445 | -6.1% | 37% |
| games / film / music | 3 | 67% | +1.85 | learning | 30 | -10.1% | 27% |
| animals | 1 | 0% | -2.67 | learning | 5 | +8.3% | 60% |
| no topic | 9 | 33% | -25.50 | avoid | 501 | -5.1% | 35% |
| viral X post | 13 | 38% | -31.26 | learning | 1228 | -9.3% | 34% |
| news about the coin | 13 | 31% | -53.96 | avoid | 102 | -11.5% | 28% |
| calendar / holiday | 4 | 0% | -54.93 | learning | 107 | -9.1% | 32% |
| other | 46 | 37% | -94.37 | learning | 558 | -8.5% | 31% |
| crypto / finance | 14 | 21% | -98.44 | learning | 176 | -3.0% | 35% |

| Story size at the buy | real trades | won | real $ | verdict | practice trades | practice avg |
|---|---|---|---|---|---|---|
| top 3 story | 6 | 0% | -80.86 | learning | 52 | -7.2% |
| story #4-10 | 65 | 40% | -40.82 | learning | 308 | -13.3% |
| story #11+ | 8 | 38% | -19.93 | learning | 34 | -14.5% |

## Viral watch lessons (1217 outcomes: real viral buys + every viral find shadow-traded under the viral rule)

| Condition | Value | n | avg return | won | verdict |
|---|---|---|---|---|---|
| views | 1-5M | 424 | -19.0% | 21% | avoid |
| views | 5M+ | 225 | -13.5% | 28% | avoid |
| views | under 1M (likes only) | 568 | -13.6% | 30% | avoid |
| post age | 6-24h | 187 | -20.0% | 29% | avoid |
| post age | over 24h | 693 | -15.4% | 25% | avoid |
| post age | under 6h | 53 | -24.0% | 21% | avoid |
| post age | unknown | 284 | -10.8% | 29% | avoid |
| coin 1h move | +30-100% | 179 | -23.3% | 23% | avoid |
| coin 1h move | over +100% | 380 | -22.5% | 27% | avoid |
| coin 1h move | under +30% | 658 | -9.2% | 27% | avoid |
| market cap | large (>$10M) | 17 | -14.7% | 24% | avoid |
| market cap | micro (<$100k) | 811 | -17.4% | 25% | avoid |
| market cap | mid ($1-10M) | 14 | -6.7% | 36% | learning |
| market cap | small ($100k-1M) | 91 | -13.6% | 30% | avoid |
| market cap | unknown | 284 | -10.8% | 29% | avoid |
| creator wallet | mass launcher (> 50 launches) | 408 | -10.3% | 28% | avoid |
| creator wallet | normal | 809 | -18.0% | 26% | avoid |
| momentum at signal | dipping | 237 | -14.9% | 22% | avoid |
| momentum at signal | rising | 980 | -15.6% | 28% | avoid |
| coin age | 1-6h | 93 | -33.0% | 19% | avoid |
| coin age | 1-7 days | 103 | -11.9% | 30% | avoid |
| coin age | 6-24h | 62 | -12.6% | 29% | avoid |
| coin age | 7-30 days | 114 | -9.1% | 26% | avoid |
| coin age | over 30 days (old coin) | 254 | -10.5% | 25% | avoid |
| coin age | under 1h | 294 | -22.9% | 26% | avoid |
| coin age | unknown | 297 | -11.0% | 28% | avoid |

A decision kind needs several winning days across different stories before it gets more money (evidence first).
