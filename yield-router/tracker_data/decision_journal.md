# Decision journal (updated 12-29 23:57 UTC)

What made and lost money, so we keep doing what pays consistently (owner 12-02). Paper books; $ net of costs.

## Today (2026-12-29): $ per book

| Book | $ today |
|---|---|
| experiment trend_lp | +4.17 |
| short-term (closed trades) | +3.84 |
| operator (all) | +2.04 |
| experiment fast_switch | +0.13 |
| carry book | +0.12 |
| experiment spread3 | +0.12 |
| experiment unhedged_multi | -0.95 |
| experiment unhedged | -1.53 |
| experiment unhedged_park | -2.35 |
| operator attention (5 min) | -14.36 |

## Today's closed decisions, best first

- +14.19  experiment trend_lp: ANT-SOL LP (unhedged) held 13.0h, fees +1.62 (exit: fees fading (4h rate under half the 24h rate))
- +8.80  experiment unhedged: ANT-SOL LP (unhedged) held 14.0h, fees +1.76 (exit: day profit lock (day +$0.20 vs best +$6.03))
- +5.96  experiment unhedged_park: ANT-SOL LP (unhedged) held 22.0h, fees +3.25 (exit: day profit lock (day +$-0.92 vs best +$8.97))
- +4.86  experiment unhedged_multi: PUMP-SOL LP (unhedged) held 30.0h, fees +0.92 (exit: day profit lock (day +$0.75 vs best +$7.17))
- +3.84  short-term: TripleT (fast) (exit: time limit 24h)
- +2.90  experiment unhedged_multi: ZEC-USDC LP (unhedged) held 30.0h, fees +0.69 (exit: day profit lock (day +$0.75 vs best +$7.17))
- +2.26  operator attention (5 min): ANT-SOL LP (unhedged) held 12.7h, fees +0.70 (exit: trading fading (last hour 33% of the 24h pace))
- -0.56  experiment unhedged_multi: ANT-SOL LP (unhedged) held 30.0h, fees +1.18 (exit: day profit lock (day +$0.75 vs best +$7.17))
- -1.67  experiment unhedged_multi: cbBTC-SOL LP (unhedged) held 30.0h, fees +0.89 (exit: day profit lock (day +$0.75 vs best +$7.17))

## Open now (unrealized, best first)

- +18.17  operator trades: zone short SOL
- -14.12  operator attention (5 min): SOL-HYPE for 15.8h, fees so far +1.29

## Consistency by book (all days so far)

| Book | days | total $ | avg $/day | days up | worst day |
|---|---|---|---|---|---|
| experiment unhedged_multi | 22 | +191.37 | +8.70 | 15/22 | -22.69 |
| experiment unhedged | 28 | +214.64 | +7.67 | 16/28 | -53.91 |
| experiment trend_lp | 28 | +184.97 | +6.61 | 17/28 | -36.37 |
| experiment fast_switch | 28 | +121.26 | +4.33 | 19/28 | -12.92 |
| carry book | 28 | +80.14 | +2.86 | 20/28 | -11.16 |
| experiment spread3 | 28 | +56.89 | +2.03 | 22/28 | -7.89 |
| experiment unhedged_park | 28 | -15.92 | -0.57 | 12/28 | -49.29 |
| operator (all) | 28 | -82.73 | -2.95 | 15/28 | -39.27 |
| operator attention (5 min) | 26 | -120.26 | -4.63 | 12/26 | -45.03 |
| fast farm (5 min) | 25 | -195.46 | -7.82 | 8/25 | -72.90 |
| short-term (closed trades) | 23 | -238.02 | -10.35 | 11/23 | -136.29 |

## Which kinds of decision pay (all closed decisions)

| Decision | n | won | total $ | avg $ |
|---|---|---|---|---|
| experiment fast_switch: LP + hedge, exit 'switched' | 24 | 8/24 | +130.51 | +5.44 |
| experiment trend_lp: LP (unhedged), exit 'fees fading' | 28 | 13/28 | +120.90 | +4.32 |
| experiment unhedged: LP (unhedged), exit 'took profit +8.8%' | 1 | 1/1 | +88.33 | +88.33 |
| short-term: (trend watch), exit 'trailing stop +135%' | 1 | 1/1 | +88.15 | +88.15 |
| experiment trend_lp: LP (unhedged), exit 'switched' | 17 | 9/17 | +81.04 | +4.77 |
| experiment unhedged_multi: LP (unhedged), exit 'day profit lock' | 29 | 12/29 | +69.04 | +2.38 |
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
| experiment unhedged_park: LP (unhedged), exit 'day profit lock' | 10 | 5/10 | +20.65 | +2.06 |

## Lessons the long-term books act on (tracker_data/lessons.json)

420 LP decisions so far. Entry conditions = the pool's trading pace when we entered (spike >= 1.5x its 24h pace,
fading < 0.67x) and whether its story was in today's topics. 'avoid' blocks those entries; it needs >= 6 decisions, 2 pools, 2 days.

| Entry conditions | n | avg return | won | pools | days | $ | verdict |
|---|---|---|---|---|---|---|---|
| fading|story | 86 | +0.73% | 38% | 11 | 22 | +421.67 | learning |
| spike|no story | 63 | +0.10% | 38% | 18 | 23 | +118.39 | learning |
| steady|story | 71 | +0.18% | 54% | 14 | 24 | +102.39 | learning |
| fading|no story | 87 | +0.05% | 28% | 20 | 19 | +15.63 | learning |
| spike|story | 43 | -0.23% | 28% | 12 | 16 | -116.74 | avoid |
| steady|no story | 54 | -0.18% | 31% | 15 | 19 | -157.21 | avoid |

Vehicle per token (unhedged LP vs LP + SOL short; switches once each has >= 3 decisions):

- SOL: LP + SOL short 4x avg +0.09%, LP (unhedged) 30x avg +0.05% -> use LP + SOL short
- ANT: LP (unhedged) 99x avg +0.94%, LP + SOL short 3x avg -1.94% -> use LP (unhedged)
- ZEC: LP (unhedged) 42x avg -0.63%, LP + SOL short 1x avg -2.86% (learning)
- MU: LP (unhedged) 14x avg -0.88% (learning)
- SKHY: LP (unhedged) 14x avg -0.72% (learning)
- WBTC: LP (unhedged) 8x avg -0.50%, LP + SOL short 1x avg -1.58% (learning)
- HYPE: LP (unhedged) 20x avg +0.01%, LP + SOL short 1x avg -0.56% (learning)
- cbBTC: LP (unhedged) 10x avg -0.40%, LP + SOL short 2x avg +0.15% (learning)
- MET: LP (unhedged) 6x avg +0.28%, LP + SOL short 5x avg +0.49% -> use LP + SOL short
- SPCX: LP (unhedged) 7x avg -0.36%, LP + SOL short 7x avg +0.07% -> use LP + SOL short
- NVDA: LP (unhedged) 12x avg +0.31% (learning)
- PUMP: LP (unhedged) 3x avg +1.15%, LP + SOL short 4x avg -0.53% -> use LP (unhedged)
- JUP: LP + SOL short 6x avg +0.22% (learning)
- BRK.Bx: LP (unhedged) 3x avg +1.11%, LP + SOL short 1x avg +0.57% (learning)

Return by time held: 2-8h 131x avg -0.24%, <2h 77x avg -0.29%, >8h 212x avg +0.62%

## Short-term lessons (kind x market cap x news freshness; the live trader acts on these)

| Bucket | n | avg $ | won | coins | days | $ | verdict |
|---|---|---|---|---|---|---|---|
| nio|None|older | 33 | +2.18 | 58% | 1 | 19 | +71.82 | learning |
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
| fast|mid ($1-10M)|fresh | 8 | -3.30 | 38% | 5 | 6 | -26.37 | learning |
| viral|micro (<$100k)|fresh | 3 | -8.95 | 0% | 3 | 2 | -26.85 | learning |
| top story|mid ($1-10M)|older | 2 | -13.72 | 0% | 2 | 1 | -27.45 | learning |
| trend watch|small ($100k-1M)|older | 19 | -3.19 | 37% | 18 | 6 | -60.62 | learning |
| trend watch|micro (<$100k)|older | 65 | -1.41 | 37% | 55 | 11 | -91.63 | learning |

## Short-term lessons by coin age at the buy

| Coin age | n | avg $ | won | $ | verdict |
|---|---|---|---|---|---|
| 6-24h | 14 | -9.91 | 7% | -138.75 | avoid |
| 1-7 days | 44 | -0.05 | 39% | -2.32 | learning |
| over 30 days (old coin) | 48 | +0.46 | 48% | +22.05 | learning |
| 1-6h | 20 | -2.52 | 40% | -50.36 | learning |
| 7-30 days | 13 | -5.75 | 23% | -74.69 | avoid |
| under 1h | 2 | -11.72 | 0% | -23.44 | learning |

## Short-term lessons by narrative (owner 12-08: which stories bring the most profit)

| Narrative | real trades | won | real $ | verdict | practice trades | practice avg | practice won |
|---|---|---|---|---|---|---|---|
| NIO (SOL falling) | 33 | 58% | +71.82 | learning | 5 | +22.4% | 100% |
| AI / tech | 48 | 42% | +45.60 | learning | 484 | -5.9% | 37% |
| games / film / music | 3 | 67% | +1.85 | learning | 33 | -11.5% | 24% |
| animals | 1 | 0% | -2.67 | learning | 5 | +8.3% | 60% |
| no topic | 9 | 33% | -25.50 | avoid | 543 | -4.7% | 34% |
| viral X post | 13 | 38% | -31.26 | learning | 1358 | -9.7% | 33% |
| news about the coin | 13 | 31% | -53.96 | avoid | 113 | -9.9% | 30% |
| calendar / holiday | 4 | 0% | -54.93 | learning | 115 | -9.1% | 31% |
| other | 47 | 38% | -90.53 | learning | 654 | -7.9% | 32% |
| crypto / finance | 14 | 21% | -98.44 | learning | 191 | -3.2% | 35% |

| Story size at the buy | real trades | won | real $ | verdict | practice trades | practice avg |
|---|---|---|---|---|---|---|
| top 3 story | 6 | 0% | -80.86 | learning | 52 | -7.2% |
| story #4-10 | 65 | 40% | -40.82 | learning | 355 | -13.0% |
| story #11+ | 8 | 38% | -19.93 | learning | 36 | -15.3% |

## Viral watch lessons (1331 outcomes: real viral buys + every viral find shadow-traded under the viral rule)

| Condition | Value | n | avg return | won | verdict |
|---|---|---|---|---|---|
| views | 1-5M | 463 | -19.1% | 21% | avoid |
| views | 5M+ | 251 | -12.7% | 28% | avoid |
| views | under 1M (likes only) | 617 | -13.2% | 30% | avoid |
| post age | 6-24h | 202 | -19.8% | 28% | avoid |
| post age | over 24h | 754 | -15.3% | 25% | avoid |
| post age | under 6h | 61 | -21.2% | 25% | avoid |
| post age | unknown | 314 | -10.5% | 30% | avoid |
| coin 1h move | +30-100% | 200 | -20.1% | 26% | avoid |
| coin 1h move | over +100% | 410 | -23.6% | 26% | avoid |
| coin 1h move | under +30% | 721 | -8.9% | 27% | avoid |
| market cap | large (>$10M) | 21 | -13.6% | 19% | avoid |
| market cap | micro (<$100k) | 883 | -17.2% | 25% | avoid |
| market cap | mid ($1-10M) | 15 | -8.5% | 33% | avoid |
| market cap | small ($100k-1M) | 98 | -13.0% | 31% | avoid |
| market cap | unknown | 314 | -10.5% | 30% | avoid |
| creator wallet | mass launcher (> 50 launches) | 445 | -9.6% | 28% | avoid |
| creator wallet | normal | 886 | -17.9% | 26% | avoid |
| momentum at signal | dipping | 259 | -13.8% | 22% | avoid |
| momentum at signal | rising | 1072 | -15.5% | 28% | avoid |
| coin age | 1-6h | 102 | -32.4% | 21% | avoid |
| coin age | 1-7 days | 111 | -13.3% | 29% | avoid |
| coin age | 6-24h | 69 | -15.0% | 29% | avoid |
| coin age | 7-30 days | 124 | -9.3% | 25% | avoid |
| coin age | over 30 days (old coin) | 284 | -9.4% | 26% | avoid |
| coin age | under 1h | 314 | -22.4% | 26% | avoid |
| coin age | unknown | 327 | -10.7% | 29% | avoid |

A decision kind needs several winning days across different stories before it gets more money (evidence first).
