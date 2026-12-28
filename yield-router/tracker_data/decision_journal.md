# Decision journal (updated 12-28 20:31 UTC)

What made and lost money, so we keep doing what pays consistently (owner 12-02). Paper books; $ net of costs.

## Today (2026-12-28): $ per book

| Book | $ today |
|---|---|
| short-term (closed trades) | +6.85 |
| operator (all) | +0.59 |
| experiment fast_switch | +0.12 |
| carry book | +0.11 |
| experiment spread3 | +0.11 |
| fast farm (5 min) | -3.53 |
| operator attention (5 min) | -4.76 |
| experiment unhedged_multi | -8.37 |
| experiment unhedged_park | -14.53 |
| experiment trend_lp | -17.64 |
| experiment unhedged | -18.17 |

## Today's closed decisions, best first

- +6.29  short-term: NIO (nio) (exit: SOL back at its 4h high ($59.26))
- +2.23  operator attention (5 min): MU-USDC LP (unhedged) held 6.3h, fees +0.48 (exit: trading fading (last hour 31% of the 24h pace))
- +0.56  short-term: NIO (nio) (exit: time limit 12h)
- -3.53  fast farm (5 min): HYPE-USDC LP (unhedged) held 1.0h, fees +0.08 (exit: book retired (owner 12-28))
- -6.83  operator attention (5 min): ZEC-USDC LP (unhedged) held 11.3h, fees +0.36 (exit: trading fading (last hour 30% of the 24h pace))
- -16.15  experiment unhedged_park: cbBTC-SOL LP (unhedged) held 17.0h, fees +1.92 (exit: switched to ANT-SOL)
- -19.60  experiment trend_lp: cbBTC-SOL LP (unhedged) held 17.0h, fees +2.33 (exit: switched to ANT-SOL)
- -20.18  experiment unhedged: cbBTC-SOL LP (unhedged) held 17.0h, fees +2.40 (exit: switched to ANT-SOL)

## Open now (unrealized, best first)

- +17.83  operator trades: zone short SOL
- +2.96  experiment unhedged_multi: ZEC-USDC for 19.5h, fees so far +0.46
- +2.00  experiment unhedged: ANT-SOL for 2.5h, fees so far +0.36
- +1.94  experiment trend_lp: ANT-SOL for 2.5h, fees so far +0.35
- +1.60  experiment unhedged_park: ANT-SOL for 2.5h, fees so far +0.28
- -0.17  operator attention (5 min): ANT-SOL for 1.1h, fees so far +0.06
- -3.13  experiment unhedged_multi: cbBTC-SOL for 19.5h, fees so far +0.66
- -3.67  experiment unhedged_multi: ANT-SOL for 19.5h, fees so far +0.86
- -4.54  experiment unhedged_multi: PUMP-SOL for 19.5h, fees so far +0.46

## Consistency by book (all days so far)

| Book | days | total $ | avg $/day | days up | worst day |
|---|---|---|---|---|---|
| experiment unhedged_multi | 21 | +177.36 | +8.45 | 14/21 | -22.69 |
| experiment unhedged | 27 | +207.75 | +7.69 | 16/27 | -53.91 |
| experiment trend_lp | 27 | +172.63 | +6.39 | 16/27 | -36.37 |
| experiment fast_switch | 27 | +121.11 | +4.49 | 18/27 | -12.92 |
| carry book | 27 | +79.99 | +2.96 | 19/27 | -11.16 |
| experiment spread3 | 27 | +56.75 | +2.10 | 21/27 | -7.89 |
| experiment unhedged_park | 27 | -20.30 | -0.75 | 12/27 | -49.29 |
| operator (all) | 27 | -83.09 | -3.08 | 15/27 | -39.27 |
| operator attention (5 min) | 25 | -108.59 | -4.34 | 12/25 | -45.03 |
| fast farm (5 min) | 25 | -195.46 | -7.82 | 8/25 | -72.90 |
| short-term (closed trades) | 22 | -241.86 | -10.99 | 10/22 | -136.29 |

## Which kinds of decision pay (all closed decisions)

| Decision | n | won | total $ | avg $ |
|---|---|---|---|---|
| experiment fast_switch: LP + hedge, exit 'switched' | 24 | 8/24 | +130.51 | +5.44 |
| experiment trend_lp: LP (unhedged), exit 'fees fading' | 27 | 12/27 | +106.71 | +3.95 |
| experiment unhedged: LP (unhedged), exit 'took profit +8.8%' | 1 | 1/1 | +88.33 | +88.33 |
| short-term: (trend watch), exit 'trailing stop +135%' | 1 | 1/1 | +88.15 | +88.15 |
| experiment trend_lp: LP (unhedged), exit 'switched' | 17 | 9/17 | +81.04 | +4.77 |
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
| short-term: (trend watch), exit '+58% second target' | 1 | 1/1 | +21.49 | +21.49 |
| short-term: (trend watch), exit '+53% second target' | 1 | 1/1 | +21.46 | +21.46 |
| short-term: (lowcap), exit 'trailing stop +47%' | 1 | 1/1 | +21.14 | +21.14 |
| short-term: (nio), exit 'trailing stop +19%' | 1 | 1/1 | +19.95 | +19.95 |

## Lessons the long-term books act on (tracker_data/lessons.json)

412 LP decisions so far. Entry conditions = the pool's trading pace when we entered (spike >= 1.5x its 24h pace,
fading < 0.67x) and whether its story was in today's topics. 'avoid' blocks those entries; it needs >= 6 decisions, 2 pools, 2 days.

| Entry conditions | n | avg return | won | pools | days | $ | verdict |
|---|---|---|---|---|---|---|---|
| fading|story | 86 | +0.73% | 38% | 11 | 22 | +421.67 | learning |
| spike|no story | 62 | +0.10% | 39% | 18 | 22 | +118.95 | learning |
| steady|story | 66 | +0.14% | 50% | 14 | 23 | +68.28 | learning |
| fading|no story | 87 | +0.05% | 28% | 20 | 19 | +15.63 | learning |
| spike|story | 43 | -0.23% | 28% | 12 | 16 | -116.74 | avoid |
| steady|no story | 52 | -0.21% | 31% | 14 | 18 | -160.40 | avoid |

Vehicle per token (unhedged LP vs LP + SOL short; switches once each has >= 3 decisions):

- SOL: LP + SOL short 4x avg +0.09%, LP (unhedged) 30x avg +0.05% -> use LP + SOL short
- ANT: LP (unhedged) 94x avg +0.96%, LP + SOL short 3x avg -1.94% -> use LP (unhedged)
- ZEC: LP (unhedged) 41x avg -0.67%, LP + SOL short 1x avg -2.86% (learning)
- MU: LP (unhedged) 14x avg -0.88% (learning)
- SKHY: LP (unhedged) 14x avg -0.72% (learning)
- WBTC: LP (unhedged) 8x avg -0.50%, LP + SOL short 1x avg -1.58% (learning)
- HYPE: LP (unhedged) 20x avg +0.01%, LP + SOL short 1x avg -0.56% (learning)
- cbBTC: LP (unhedged) 9x avg -0.38%, LP + SOL short 2x avg +0.15% (learning)
- MET: LP (unhedged) 6x avg +0.28%, LP + SOL short 5x avg +0.49% -> use LP + SOL short
- SPCX: LP (unhedged) 7x avg -0.36%, LP + SOL short 7x avg +0.07% -> use LP + SOL short
- NVDA: LP (unhedged) 12x avg +0.31% (learning)
- PUMP: LP (unhedged) 2x avg +0.88%, LP + SOL short 4x avg -0.53% (learning)
- JUP: LP + SOL short 6x avg +0.22% (learning)
- BRK.Bx: LP (unhedged) 3x avg +1.11%, LP + SOL short 1x avg +0.57% (learning)

Return by time held: 2-8h 131x avg -0.24%, <2h 77x avg -0.29%, >8h 204x avg +0.62%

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
| NIO (SOL falling) | 33 | 58% | +71.82 | learning | 4 | +23.7% | 100% |
| AI / tech | 48 | 42% | +45.60 | learning | 458 | -6.1% | 37% |
| games / film / music | 3 | 67% | +1.85 | learning | 30 | -10.1% | 27% |
| animals | 1 | 0% | -2.67 | learning | 5 | +8.3% | 60% |
| no topic | 9 | 33% | -25.50 | avoid | 518 | -4.7% | 34% |
| viral X post | 13 | 38% | -31.26 | learning | 1279 | -9.5% | 33% |
| news about the coin | 13 | 31% | -53.96 | avoid | 107 | -11.1% | 28% |
| calendar / holiday | 4 | 0% | -54.93 | learning | 113 | -8.8% | 32% |
| other | 46 | 37% | -94.37 | learning | 599 | -8.4% | 31% |
| crypto / finance | 14 | 21% | -98.44 | learning | 180 | -3.2% | 34% |

| Story size at the buy | real trades | won | real $ | verdict | practice trades | practice avg |
|---|---|---|---|---|---|---|
| top 3 story | 6 | 0% | -80.86 | learning | 52 | -7.2% |
| story #4-10 | 65 | 40% | -40.82 | learning | 330 | -13.8% |
| story #11+ | 8 | 38% | -19.93 | learning | 34 | -14.5% |

## Viral watch lessons (1281 outcomes: real viral buys + every viral find shadow-traded under the viral rule)

| Condition | Value | n | avg return | won | verdict |
|---|---|---|---|---|---|
| views | 1-5M | 446 | -18.5% | 21% | avoid |
| views | 5M+ | 242 | -13.3% | 27% | avoid |
| views | under 1M (likes only) | 593 | -13.6% | 30% | avoid |
| post age | 6-24h | 200 | -20.0% | 28% | avoid |
| post age | over 24h | 724 | -15.1% | 25% | avoid |
| post age | under 6h | 59 | -23.0% | 24% | avoid |
| post age | unknown | 298 | -11.0% | 29% | avoid |
| coin 1h move | +30-100% | 186 | -22.5% | 24% | avoid |
| coin 1h move | over +100% | 396 | -23.0% | 26% | avoid |
| coin 1h move | under +30% | 699 | -9.0% | 27% | avoid |
| market cap | large (>$10M) | 21 | -13.6% | 19% | avoid |
| market cap | micro (<$100k) | 851 | -17.2% | 25% | avoid |
| market cap | mid ($1-10M) | 15 | -8.5% | 33% | avoid |
| market cap | small ($100k-1M) | 96 | -13.2% | 30% | avoid |
| market cap | unknown | 298 | -11.0% | 29% | avoid |
| creator wallet | mass launcher (> 50 launches) | 432 | -9.8% | 28% | avoid |
| creator wallet | normal | 849 | -18.1% | 25% | avoid |
| momentum at signal | dipping | 253 | -13.9% | 22% | avoid |
| momentum at signal | rising | 1028 | -15.6% | 27% | avoid |
| coin age | 1-6h | 98 | -33.1% | 19% | avoid |
| coin age | 1-7 days | 105 | -12.2% | 30% | avoid |
| coin age | 6-24h | 64 | -12.3% | 30% | avoid |
| coin age | 7-30 days | 121 | -9.2% | 26% | avoid |
| coin age | over 30 days (old coin) | 274 | -9.7% | 26% | avoid |
| coin age | under 1h | 308 | -22.8% | 26% | avoid |
| coin age | unknown | 311 | -11.2% | 28% | avoid |

A decision kind needs several winning days across different stories before it gets more money (evidence first).
