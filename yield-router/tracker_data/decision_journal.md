# Decision journal (updated 12-30 20:46 UTC)

What made and lost money, so we keep doing what pays consistently (owner 12-02). Paper books; $ net of costs.

## Today (2026-12-30): $ per book

| Book | $ today |
|---|---|
| operator attention (5 min) | +15.80 |
| experiment unhedged_multi | +14.61 |
| experiment unhedged | +11.57 |
| experiment trend_lp | +3.85 |
| operator (all) | +1.51 |
| carry book | +0.10 |
| experiment fast_switch | +0.10 |
| experiment spread3 | +0.10 |
| experiment unhedged_park | -12.65 |

## Today's closed decisions, best first

- +18.26  operator attention (5 min): ZEC-USDC LP (unhedged) held 10.9h, fees +0.63 (exit: trading fading (last hour 27% of the 24h pace))
- +17.44  experiment trend_lp: WBTC-SOL LP (unhedged) held 2.0h, fees +0.20 (exit: switched to ZEC-USDC)
- +12.71  experiment unhedged_multi: ZEC-USDC LP (unhedged) held 15.0h, fees +0.77 (exit: day profit lock (day +$16.12 vs best +$36.03))
- +11.49  experiment unhedged: ANT-SOL LP (unhedged) held 6.0h, fees +0.72 (exit: switched to ZEC-USDC)
- +9.17  experiment unhedged_park: ANT-SOL LP (unhedged) held 6.0h, fees +0.58 (exit: switched to ZEC-USDC)
- +5.95  experiment trend_lp: ZEC-USDC LP (unhedged) held 7.0h, fees +0.60 (exit: fees fading (4h rate under half the 24h rate))
- +1.33  experiment unhedged_multi: ANT-SOL LP (unhedged) held 15.0h, fees +1.01 (exit: day profit lock (day +$16.12 vs best +$36.03))
- +0.93  experiment unhedged_multi: PUMP-SOL LP (unhedged) held 15.0h, fees +0.23 (exit: locked profit +0.8% after a best of +3.5%)
- -0.40  experiment unhedged_multi: HYPE-USDC LP (unhedged) held 15.0h, fees +0.26 (exit: day profit lock (day +$16.12 vs best +$36.03))
- -0.50  experiment trend_lp: ANT-USDC LP (unhedged) held 3.0h, fees +0.10 (exit: fees fading (4h rate under half the 24h rate))
- -14.04  experiment unhedged_park: ANT-SOL LP (unhedged) held 2.0h, fees +1.01 (exit: day profit lock (day +$-0.22 vs best +$17.07))
- -15.09  operator attention (5 min): SOL-HYPE LP + SOL short held 16.4h, fees +1.32 (exit: trading fading (last hour 33% of the 24h pace))
- -19.08  experiment trend_lp: MET-SOL LP (unhedged) held 2.0h, fees +0.34 (exit: switched to ANT-SOL)

## Open now (unrealized, best first)

- +19.67  operator trades: zone short SOL
- -2.71  operator attention (5 min): cbBTC-USDC for 8.6h, fees so far +0.13

## Consistency by book (all days so far)

| Book | days | total $ | avg $/day | days up | worst day |
|---|---|---|---|---|---|
| experiment unhedged_multi | 23 | +205.98 | +8.96 | 16/23 | -22.69 |
| experiment unhedged | 29 | +226.21 | +7.80 | 17/29 | -53.91 |
| experiment trend_lp | 29 | +188.82 | +6.51 | 18/29 | -36.37 |
| experiment fast_switch | 29 | +121.36 | +4.18 | 20/29 | -12.92 |
| carry book | 29 | +80.24 | +2.77 | 21/29 | -11.16 |
| experiment spread3 | 29 | +56.99 | +1.97 | 23/29 | -7.89 |
| experiment unhedged_park | 29 | -28.57 | -0.99 | 12/29 | -49.29 |
| operator (all) | 29 | -81.22 | -2.80 | 16/29 | -39.27 |
| operator attention (5 min) | 27 | -105.68 | -3.91 | 13/27 | -45.03 |
| fast farm (5 min) | 25 | -195.46 | -7.82 | 8/25 | -72.90 |
| short-term (closed trades) | 23 | -239.00 | -10.39 | 11/23 | -136.29 |

## Which kinds of decision pay (all closed decisions)

| Decision | n | won | total $ | avg $ |
|---|---|---|---|---|
| experiment fast_switch: LP + hedge, exit 'switched' | 24 | 8/24 | +130.51 | +5.44 |
| experiment trend_lp: LP (unhedged), exit 'fees fading' | 30 | 14/30 | +126.35 | +4.21 |
| experiment unhedged: LP (unhedged), exit 'took profit +8.8%' | 1 | 1/1 | +88.33 | +88.33 |
| short-term: (trend watch), exit 'trailing stop +135%' | 1 | 1/1 | +88.15 | +88.15 |
| experiment unhedged_multi: LP (unhedged), exit 'day profit lock' | 32 | 14/32 | +82.68 | +2.58 |
| experiment trend_lp: LP (unhedged), exit 'switched' | 19 | 10/19 | +79.40 | +4.18 |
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

433 LP decisions so far. Entry conditions = the pool's trading pace when we entered (spike >= 1.5x its 24h pace,
fading < 0.67x) and whether its story was in today's topics. 'avoid' blocks those entries; it needs >= 6 decisions, 2 pools, 2 days.

| Entry conditions | n | avg return | won | pools | days | $ | verdict |
|---|---|---|---|---|---|---|---|
| fading|story | 88 | +0.73% | 39% | 11 | 23 | +420.34 | learning |
| steady|story | 78 | +0.20% | 54% | 14 | 25 | +126.65 | learning |
| spike|no story | 64 | +0.07% | 38% | 18 | 24 | +99.31 | learning |
| fading|no story | 88 | +0.06% | 28% | 20 | 20 | +16.56 | learning |
| spike|story | 44 | -0.21% | 30% | 12 | 17 | -110.79 | avoid |
| steady|no story | 55 | -0.15% | 33% | 15 | 20 | -139.77 | avoid |

Vehicle per token (unhedged LP vs LP + SOL short; switches once each has >= 3 decisions):

- SOL: LP + SOL short 5x avg -0.52%, LP (unhedged) 30x avg +0.05% -> use LP (unhedged)
- ANT: LP (unhedged) 104x avg +0.90%, LP + SOL short 3x avg -1.94% -> use LP (unhedged)
- ZEC: LP (unhedged) 45x avg -0.42%, LP + SOL short 1x avg -2.86% (learning)
- MU: LP (unhedged) 14x avg -0.88% (learning)
- SKHY: LP (unhedged) 14x avg -0.72% (learning)
- WBTC: LP (unhedged) 9x avg -0.28%, LP + SOL short 1x avg -1.58% (learning)
- HYPE: LP (unhedged) 21x avg +0.01%, LP + SOL short 1x avg -0.56% (learning)
- cbBTC: LP (unhedged) 10x avg -0.40%, LP + SOL short 2x avg +0.15% (learning)
- MET: LP (unhedged) 7x avg +0.01%, LP + SOL short 5x avg +0.49% -> use LP + SOL short
- SPCX: LP (unhedged) 7x avg -0.36%, LP + SOL short 7x avg +0.07% -> use LP + SOL short
- NVDA: LP (unhedged) 12x avg +0.31% (learning)
- PUMP: LP (unhedged) 4x avg +0.99%, LP + SOL short 4x avg -0.53% -> use LP (unhedged)
- JUP: LP + SOL short 6x avg +0.22% (learning)
- BRK.Bx: LP (unhedged) 3x avg +1.11%, LP + SOL short 1x avg +0.57% (learning)

Return by time held: 2-8h 138x avg -0.22%, <2h 77x avg -0.29%, >8h 218x avg +0.62%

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
| fast|mid ($1-10M)|fresh | 9 | -3.04 | 33% | 6 | 6 | -27.35 | avoid |
| top story|mid ($1-10M)|older | 2 | -13.72 | 0% | 2 | 1 | -27.45 | learning |
| trend watch|small ($100k-1M)|older | 19 | -3.19 | 37% | 18 | 6 | -60.62 | learning |
| trend watch|micro (<$100k)|older | 65 | -1.41 | 37% | 55 | 11 | -91.63 | learning |

## Short-term lessons by coin age at the buy

| Coin age | n | avg $ | won | $ | verdict |
|---|---|---|---|---|---|
| 6-24h | 14 | -9.91 | 7% | -138.75 | avoid |
| 1-7 days | 44 | -0.05 | 39% | -2.32 | learning |
| over 30 days (old coin) | 49 | +0.43 | 47% | +21.07 | learning |
| 1-6h | 20 | -2.52 | 40% | -50.36 | learning |
| 7-30 days | 13 | -5.75 | 23% | -74.69 | avoid |
| under 1h | 2 | -11.72 | 0% | -23.44 | learning |

## Short-term lessons by narrative (owner 12-08: which stories bring the most profit)

| Narrative | real trades | won | real $ | verdict | practice trades | practice avg | practice won |
|---|---|---|---|---|---|---|---|
| NIO (SOL falling) | 33 | 58% | +71.82 | learning | 5 | +22.4% | 100% |
| AI / tech | 49 | 41% | +44.62 | learning | 502 | -5.9% | 37% |
| games / film / music | 3 | 67% | +1.85 | learning | 34 | -11.4% | 24% |
| animals | 1 | 0% | -2.67 | learning | 5 | +8.3% | 60% |
| no topic | 9 | 33% | -25.50 | avoid | 557 | -4.6% | 34% |
| viral X post | 13 | 38% | -31.26 | learning | 1396 | -9.3% | 34% |
| news about the coin | 13 | 31% | -53.96 | avoid | 116 | -10.1% | 30% |
| calendar / holiday | 4 | 0% | -54.93 | learning | 119 | -9.4% | 31% |
| other | 47 | 38% | -90.53 | learning | 693 | -7.5% | 32% |
| crypto / finance | 14 | 21% | -98.44 | learning | 195 | -3.5% | 35% |

| Story size at the buy | real trades | won | real $ | verdict | practice trades | practice avg |
|---|---|---|---|---|---|---|
| top 3 story | 6 | 0% | -80.86 | learning | 52 | -7.2% |
| story #4-10 | 65 | 40% | -40.82 | learning | 368 | -12.9% |
| story #11+ | 8 | 38% | -19.93 | learning | 38 | -12.3% |

## Viral watch lessons (1365 outcomes: real viral buys + every viral find shadow-traded under the viral rule)

| Condition | Value | n | avg return | won | verdict |
|---|---|---|---|---|---|
| views | 1-5M | 474 | -19.0% | 21% | avoid |
| views | 5M+ | 261 | -12.1% | 28% | avoid |
| views | under 1M (likes only) | 630 | -13.2% | 30% | avoid |
| post age | 6-24h | 203 | -19.9% | 28% | avoid |
| post age | over 24h | 779 | -14.9% | 25% | avoid |
| post age | under 6h | 62 | -21.4% | 24% | avoid |
| post age | unknown | 321 | -10.7% | 29% | avoid |
| coin 1h move | +30-100% | 208 | -19.3% | 26% | avoid |
| coin 1h move | over +100% | 416 | -23.6% | 26% | avoid |
| coin 1h move | under +30% | 741 | -8.9% | 27% | avoid |
| market cap | large (>$10M) | 22 | -13.1% | 18% | avoid |
| market cap | micro (<$100k) | 906 | -16.9% | 25% | avoid |
| market cap | mid ($1-10M) | 16 | -8.1% | 31% | avoid |
| market cap | small ($100k-1M) | 100 | -12.5% | 31% | avoid |
| market cap | unknown | 321 | -10.7% | 29% | avoid |
| creator wallet | mass launcher (> 50 launches) | 463 | -9.7% | 28% | avoid |
| creator wallet | normal | 902 | -17.7% | 26% | avoid |
| momentum at signal | dipping | 271 | -13.3% | 23% | avoid |
| momentum at signal | rising | 1094 | -15.4% | 28% | avoid |
| coin age | 1-6h | 103 | -32.4% | 20% | avoid |
| coin age | 1-7 days | 114 | -12.8% | 30% | avoid |
| coin age | 6-24h | 70 | -15.2% | 29% | avoid |
| coin age | 7-30 days | 128 | -8.9% | 25% | avoid |
| coin age | over 30 days (old coin) | 299 | -9.0% | 26% | avoid |
| coin age | under 1h | 317 | -22.4% | 26% | avoid |
| coin age | unknown | 334 | -10.8% | 29% | avoid |

A decision kind needs several winning days across different stories before it gets more money (evidence first).
