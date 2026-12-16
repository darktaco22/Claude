# Decision journal (updated 12-16 21:49 UTC)

What made and lost money, so we keep doing what pays consistently (owner 12-02). Paper books; $ net of costs.

## Today (2026-12-16): $ per book

| Book | $ today |
|---|---|
| experiment unhedged | +44.45 |
| experiment unhedged_park | +39.63 |
| experiment trend_lp | +31.86 |
| experiment unhedged_multi | +24.18 |
| experiment spread3 | +5.87 |
| operator (all) | +5.02 |
| carry book | +3.78 |
| experiment fast_switch | -7.31 |

## Today's closed decisions, best first

- +79.99  experiment fast_switch: ANT-USDC LP + hedge held 124.0h, fees +85.67 (exit: switched to ANT-SOL)
- +25.58  experiment unhedged: ANT-USDC LP (unhedged) held 34.0h, fees +15.69 (exit: switched to ANT-SOL)
- +24.33  experiment trend_lp: ANT-USDC LP (unhedged) held 34.0h, fees +14.92 (exit: fees fading (4h rate under half the 24h rate))
- +22.81  experiment unhedged_park: ANT-USDC LP (unhedged) held 34.0h, fees +13.99 (exit: switched to ANT-SOL)
- +21.28  experiment unhedged: ANT-SOL LP (unhedged) held 11.0h, fees +0.60 (exit: switched to ANT-USDC)
- +18.97  experiment unhedged_park: ANT-SOL LP (unhedged) held 11.0h, fees +0.53 (exit: switched to ANT-USDC)
- +9.46  experiment trend_lp: NVDA-USDC LP (unhedged) held 11.0h, fees +0.17 (exit: fees fading (4h rate under half the 24h rate))
- -4.08  experiment fast_switch: HYPE-USDC LP + hedge held 9.0h, fees +0.76 (exit: switched to ANT-USDC)
- -4.48  experiment fast_switch: ANT-SOL LP + hedge held 11.0h, fees +0.45 (exit: switched to HYPE-USDC)

## Open now (unrealized, best first)

- +44.11  experiment spread3: ANT-USDC for 223.8h, fees so far +45.37
- +33.46  operator trades: zone short SOL
- +25.43  experiment unhedged_multi: ANT-USDC for 44.8h, fees so far +7.60
- +5.74  experiment unhedged_multi: HYPE-USDC for 44.8h, fees so far +0.93
- +3.81  experiment spread3: ANT-SOL for 118.8h, fees so far +4.85
- +3.65  operator hedged: ANT-USDC for 148.8h, fees so far +3.77
- +1.71  experiment spread3: SOL-HYPE for 116.8h, fees so far +2.31
- +0.46  operator hedged: ANT-SOL for 117.8h, fees so far +0.58
- -1.71  experiment trend_lp: ANT-USDC for 0.8h
- -1.93  experiment unhedged_park: ANT-USDC for 9.8h, fees so far +5.26
- -2.14  experiment fast_switch: ANT-USDC for 0.8h
- -2.16  experiment unhedged: ANT-USDC for 9.8h, fees so far +5.90
- -2.71  fast farm (5 min): JUP-SOL for 44.8h, fees so far +0.13
- -3.43  experiment unhedged_multi: SOL-USDC for 44.8h, fees so far +0.47
- -3.70  operator attention (5 min): SOL-HYPE for 44.8h, fees so far +0.26

## Consistency by book (all days so far)

| Book | days | total $ | avg $/day | days up | worst day |
|---|---|---|---|---|---|
| experiment unhedged | 15 | +205.17 | +13.68 | 9/15 | -53.91 |
| experiment unhedged_multi | 9 | +100.35 | +11.15 | 8/9 | -0.97 |
| experiment trend_lp | 15 | +135.42 | +9.03 | 11/15 | -14.50 |
| experiment fast_switch | 15 | +96.49 | +6.43 | 10/15 | -12.92 |
| carry book | 15 | +80.91 | +5.39 | 12/15 | -11.16 |
| experiment unhedged_park | 15 | +80.68 | +5.38 | 9/15 | -49.29 |
| experiment spread3 | 15 | +52.16 | +3.48 | 12/15 | -6.64 |
| operator attention (5 min) | 14 | -58.63 | -4.19 | 8/14 | -45.03 |
| operator (all) | 15 | -67.71 | -4.51 | 9/15 | -39.27 |
| fast farm (5 min) | 14 | -117.53 | -8.39 | 5/14 | -72.90 |
| short-term (closed trades) | 14 | -254.43 | -18.17 | 6/14 | -136.29 |

## Which kinds of decision pay (all closed decisions)

| Decision | n | won | total $ | avg $ |
|---|---|---|---|---|
| experiment fast_switch: LP + hedge, exit 'switched' | 21 | 7/21 | +100.56 | +4.79 |
| experiment trend_lp: LP (unhedged), exit 'fees fading' | 13 | 7/13 | +94.33 | +7.26 |
| experiment unhedged: LP (unhedged), exit 'took profit +8.8%' | 1 | 1/1 | +88.33 | +88.33 |
| short-term: (trend watch), exit 'trailing stop +135%' | 1 | 1/1 | +88.15 | +88.15 |
| experiment unhedged: LP (unhedged), exit 'switched' | 11 | 8/11 | +67.82 | +6.17 |
| experiment trend_lp: LP (unhedged), exit 'took profit +5.4%' | 1 | 1/1 | +52.25 | +52.25 |
| short-term: (narrative), exit '+50% second target' | 2 | 2/2 | +47.73 | +23.87 |
| short-term: (trend watch), exit 'stop at entry' | 7 | 7/7 | +47.09 | +6.73 |
| experiment unhedged_multi: LP (unhedged), exit 'took profit +8.6%' | 1 | 1/1 | +41.76 | +41.76 |
| short-term: (trend watch), exit 'trailing stop +41%' | 1 | 1/1 | +34.55 | +34.55 |
| experiment unhedged: LP (unhedged), exit 'took profit +3.1%' | 1 | 1/1 | +29.58 | +29.58 |
| experiment unhedged_park: LP (unhedged), exit 'took profit +3.1%' | 1 | 1/1 | +28.70 | +28.70 |
| experiment unhedged_park: LP (unhedged), exit 'switched' | 13 | 8/13 | +28.06 | +2.16 |
| short-term: (trend watch), exit '+56% second target' | 1 | 1/1 | +26.35 | +26.35 |
| experiment unhedged_multi: LP (unhedged), exit 'day profit lock' | 16 | 8/16 | +24.08 | +1.51 |
| short-term: (trend watch), exit 'trailing stop +15%' | 3 | 3/3 | +21.78 | +7.26 |
| short-term: (trend watch), exit '+58% second target' | 1 | 1/1 | +21.49 | +21.49 |
| short-term: (trend watch), exit '+53% second target' | 1 | 1/1 | +21.46 | +21.46 |
| short-term: (lowcap), exit 'trailing stop +47%' | 1 | 1/1 | +21.14 | +21.14 |
| short-term: (nio), exit 'trailing stop +19%' | 1 | 1/1 | +19.95 | +19.95 |
| short-term: (narrative), exit 'trailing stop +102%' | 1 | 1/1 | +19.53 | +19.53 |
| short-term: (trend watch), exit 'trailing stop +58%' | 1 | 1/1 | +19.09 | +19.09 |
| short-term: (trend watch), exit '+52% second target' | 1 | 1/1 | +18.49 | +18.49 |
| operator attention: LP + SOL short, exit 'day profit lock' | 2 | 2/2 | +18.45 | +9.22 |
| short-term: (trend watch), exit 'trailing stop +57%' | 1 | 1/1 | +17.47 | +17.47 |

## Lessons the long-term books act on (tracker_data/lessons.json)

255 LP decisions so far. Entry conditions = the pool's trading pace when we entered (spike >= 1.5x its 24h pace,
fading < 0.67x) and whether its story was in today's topics. 'avoid' blocks those entries; it needs >= 6 decisions, 2 pools, 2 days.

| Entry conditions | n | avg return | won | pools | days | $ | verdict |
|---|---|---|---|---|---|---|---|
| fading|story | 57 | +0.51% | 33% | 9 | 12 | +288.43 | learning |
| spike|no story | 22 | +0.46% | 50% | 10 | 10 | +100.42 | learning |
| steady|story | 42 | +0.19% | 52% | 10 | 12 | +52.01 | learning |
| spike|story | 31 | -0.02% | 26% | 8 | 9 | +10.72 | avoid |
| fading|no story | 58 | -0.15% | 26% | 16 | 12 | -43.17 | avoid |
| steady|no story | 29 | -0.18% | 31% | 10 | 9 | -64.67 | avoid |

Vehicle per token (unhedged LP vs LP + SOL short; switches once each has >= 3 decisions):

- SOL: LP + SOL short 4x avg +0.09%, LP (unhedged) 18x avg +0.28% -> use LP (unhedged)
- ANT: LP (unhedged) 70x avg +0.95%, LP + SOL short 2x avg -2.76% (learning)
- ZEC: LP (unhedged) 23x avg -0.76% (learning)
- MU: LP (unhedged) 8x avg -1.10% (learning)
- SKHY: LP (unhedged) 6x avg -0.69% (learning)
- MET: LP (unhedged) 2x avg -0.58%, LP + SOL short 1x avg +2.40% (learning)
- HYPE: LP (unhedged) 9x avg -0.38% (learning)
- SPCX: LP (unhedged) 5x avg -0.39%, LP + SOL short 7x avg +0.07% -> use LP + SOL short
- NVDA: LP (unhedged) 8x avg -0.14% (learning)
- cbBTC: LP (unhedged) 4x avg +0.12% (learning)
- JUP: LP + SOL short 3x avg -0.11% (learning)
- PUMP: LP + SOL short 1x avg -0.41% (learning)
- BRK.Bx: LP (unhedged) 3x avg +1.11%, LP + SOL short 1x avg +0.57% (learning)

Return by time held: 2-8h 74x avg -0.15%, <2h 66x avg -0.24%, >8h 115x avg +0.61%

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
| AI / tech | 48 | 42% | +45.60 | learning | 196 | -6.6% | 35% |
| games / film / music | 3 | 67% | +1.85 | learning | 13 | -7.0% | 31% |
| animals | 1 | 0% | -2.67 | learning | 4 | +17.0% | 75% |
| no topic | 9 | 33% | -25.50 | avoid | 277 | -5.8% | 32% |
| viral X post | 13 | 38% | -31.26 | learning | 664 | -9.4% | 33% |
| news about the coin | 13 | 31% | -53.96 | avoid | 40 | -13.0% | 28% |
| calendar / holiday | 4 | 0% | -54.93 | learning | 33 | -12.8% | 27% |
| other | 46 | 37% | -94.37 | learning | 198 | -1.4% | 38% |
| crypto / finance | 14 | 21% | -98.44 | learning | 60 | +8.5% | 35% |

| Story size at the buy | real trades | won | real $ | verdict | practice trades | practice avg |
|---|---|---|---|---|---|---|
| top 3 story | 6 | 0% | -80.86 | learning | 37 | -10.2% |
| story #4-10 | 65 | 40% | -40.82 | learning | 109 | -8.0% |
| story #11+ | 8 | 38% | -19.93 | learning | 22 | -16.6% |

## Viral watch lessons (687 outcomes: real viral buys + every viral find shadow-traded under the viral rule)

| Condition | Value | n | avg return | won | verdict |
|---|---|---|---|---|---|
| views | 1-5M | 241 | -15.8% | 22% | avoid |
| views | 5M+ | 125 | -14.9% | 26% | avoid |
| views | under 1M (likes only) | 321 | -11.5% | 31% | avoid |
| post age | 6-24h | 106 | -20.5% | 31% | avoid |
| post age | over 24h | 381 | -12.4% | 26% | avoid |
| post age | under 6h | 41 | -22.1% | 17% | avoid |
| post age | unknown | 159 | -9.9% | 30% | avoid |
| coin 1h move | +30-100% | 94 | -16.0% | 27% | avoid |
| coin 1h move | over +100% | 225 | -22.4% | 28% | avoid |
| coin 1h move | under +30% | 368 | -7.7% | 27% | avoid |
| market cap | large (>$10M) | 12 | -11.6% | 33% | avoid |
| market cap | micro (<$100k) | 453 | -15.7% | 26% | avoid |
| market cap | mid ($1-10M) | 12 | -7.1% | 33% | avoid |
| market cap | small ($100k-1M) | 51 | -9.7% | 29% | avoid |
| market cap | unknown | 159 | -9.9% | 30% | avoid |
| creator wallet | mass launcher (> 50 launches) | 236 | -11.9% | 25% | avoid |
| creator wallet | normal | 451 | -14.6% | 28% | avoid |
| momentum at signal | dipping | 144 | -14.9% | 21% | avoid |
| momentum at signal | rising | 543 | -13.3% | 29% | avoid |
| coin age | 1-6h | 37 | -20.8% | 24% | avoid |
| coin age | 1-7 days | 54 | -9.3% | 31% | avoid |
| coin age | 6-24h | 33 | -5.2% | 33% | avoid |
| coin age | 7-30 days | 67 | -11.6% | 22% | avoid |
| coin age | over 30 days (old coin) | 148 | -8.1% | 27% | avoid |
| coin age | under 1h | 176 | -23.9% | 26% | avoid |
| coin age | unknown | 172 | -10.3% | 29% | avoid |

A decision kind needs several winning days across different stories before it gets more money (evidence first).
