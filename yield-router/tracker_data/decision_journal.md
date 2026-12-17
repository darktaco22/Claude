# Decision journal (updated 12-17 16:33 UTC)

What made and lost money, so we keep doing what pays consistently (owner 12-02). Paper books; $ net of costs.

## Today (2026-12-17): $ per book

| Book | $ today |
|---|---|
| experiment unhedged_multi | +32.35 |
| experiment trend_lp | +13.68 |
| experiment unhedged | +12.43 |
| experiment unhedged_park | +11.08 |
| carry book | +5.35 |
| experiment spread3 | +0.67 |
| experiment fast_switch | -7.22 |
| operator (all) | -9.67 |

## Today's closed decisions, best first

- +43.78  experiment spread3: ANT-USDC LP + hedge held 235.0h, fees +46.01 (exit: pays under 3x lending)
- +26.53  experiment unhedged_multi: ANT-USDC LP (unhedged) held 49.0h, fees +8.26 (exit: took profit +5.3%: attention gone (story score 0 vs peak 30, trading fading))
- +22.76  experiment trend_lp: NVDA-USDC LP (unhedged) held 7.0h, fees +0.65 (exit: switched to ANT-USDC)
- +13.18  experiment unhedged_multi: HYPE-USDC LP (unhedged) held 56.0h, fees +1.37 (exit: took profit +4.9%: attention gone (story score 0 vs peak 0, trading fading))
- +3.61  operator hedged: ANT-USDC LP + hedge held 160.0h, fees +3.85 (exit: pays under 3x lending)
- +0.52  experiment trend_lp: ANT-USDC LP (unhedged) held 5.0h, fees +1.32 (exit: fees fading (4h rate under half the 24h rate))
- -3.26  experiment fast_switch: ANT-USDC LP + hedge held 12.0h, fees +1.69 (exit: pays under 3x lending)
- -3.97  experiment fast_switch: SOL-HYPE LP + hedge held 7.0h, fees +0.74 (exit: switched to ANT-USDC)
- -9.58  experiment trend_lp: HYPE-USDC LP (unhedged) held 7.0h, fees +0.61 (exit: fees fading (4h rate under half the 24h rate))

## Open now (unrealized, best first)

- +23.80  operator trades: zone short SOL
- +10.26  experiment unhedged: ANT-USDC for 28.6h, fees so far +10.35
- +9.15  experiment unhedged_park: ANT-USDC for 28.6h, fees so far +9.23
- +6.34  experiment unhedged_multi: NVDA-USDC for 7.6h, fees so far +0.17
- +5.81  experiment unhedged_multi: ANT-SOL for 14.6h, fees so far +0.43
- +4.46  experiment spread3: ANT-SOL for 137.6h, fees so far +5.50
- +4.12  experiment unhedged_multi: SOL-USDC for 63.6h, fees so far +0.80
- +4.11  experiment unhedged_multi: MU-USDC for 14.6h, fees so far +0.62
- +2.33  experiment spread3: SOL-HYPE for 135.6h, fees so far +3.09
- +0.54  operator hedged: ANT-SOL for 136.6h, fees so far +0.66
- -0.05  operator hedged: SOL-HYPE for 7.6h, fees so far +0.03
- -0.26  experiment spread3: MU-USDC for 7.6h, fees so far +0.47
- -1.73  experiment trend_lp: ANT-USDC for 0.6h
- -2.13  experiment fast_switch: ANT-USDC for 0.6h
- -2.71  fast farm (5 min): JUP-SOL for 63.5h, fees so far +0.13
- -3.70  operator attention (5 min): SOL-HYPE for 63.5h, fees so far +0.26

## Consistency by book (all days so far)

| Book | days | total $ | avg $/day | days up | worst day |
|---|---|---|---|---|---|
| experiment unhedged | 16 | +217.60 | +13.60 | 10/16 | -53.91 |
| experiment unhedged_multi | 10 | +132.70 | +13.27 | 9/10 | -0.97 |
| experiment trend_lp | 16 | +149.10 | +9.32 | 12/16 | -14.50 |
| experiment unhedged_park | 16 | +91.76 | +5.73 | 10/16 | -49.29 |
| experiment fast_switch | 16 | +89.27 | +5.58 | 10/16 | -12.92 |
| carry book | 16 | +86.26 | +5.39 | 13/16 | -11.16 |
| experiment spread3 | 16 | +52.83 | +3.30 | 13/16 | -6.64 |
| operator attention (5 min) | 14 | -58.63 | -4.19 | 8/14 | -45.03 |
| operator (all) | 16 | -77.38 | -4.84 | 9/16 | -39.27 |
| fast farm (5 min) | 14 | -117.53 | -8.39 | 5/14 | -72.90 |
| short-term (closed trades) | 14 | -254.43 | -18.17 | 6/14 | -136.29 |

## Which kinds of decision pay (all closed decisions)

| Decision | n | won | total $ | avg $ |
|---|---|---|---|---|
| experiment fast_switch: LP + hedge, exit 'switched' | 22 | 7/22 | +96.59 | +4.39 |
| experiment unhedged: LP (unhedged), exit 'took profit +8.8%' | 1 | 1/1 | +88.33 | +88.33 |
| short-term: (trend watch), exit 'trailing stop +135%' | 1 | 1/1 | +88.15 | +88.15 |
| experiment trend_lp: LP (unhedged), exit 'fees fading' | 15 | 8/15 | +85.27 | +5.68 |
| experiment unhedged: LP (unhedged), exit 'switched' | 11 | 8/11 | +67.82 | +6.17 |
| experiment trend_lp: LP (unhedged), exit 'took profit +5.4%' | 1 | 1/1 | +52.25 | +52.25 |
| short-term: (narrative), exit '+50% second target' | 2 | 2/2 | +47.73 | +23.87 |
| short-term: (trend watch), exit 'stop at entry' | 7 | 7/7 | +47.09 | +6.73 |
| experiment spread3: LP + hedge, exit 'pays under 3x lending' | 3 | 1/3 | +41.91 | +13.97 |
| experiment unhedged_multi: LP (unhedged), exit 'took profit +8.6%' | 1 | 1/1 | +41.76 | +41.76 |
| experiment trend_lp: LP (unhedged), exit 'switched' | 12 | 6/12 | +34.62 | +2.89 |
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
| short-term: (narrative), exit 'trailing stop +102%' | 1 | 1/1 | +19.53 | +19.53 |
| short-term: (trend watch), exit 'trailing stop +58%' | 1 | 1/1 | +19.09 | +19.09 |

## Lessons the long-term books act on (tracker_data/lessons.json)

264 LP decisions so far. Entry conditions = the pool's trading pace when we entered (spike >= 1.5x its 24h pace,
fading < 0.67x) and whether its story was in today's topics. 'avoid' blocks those entries; it needs >= 6 decisions, 2 pools, 2 days.

| Entry conditions | n | avg return | won | pools | days | $ | verdict |
|---|---|---|---|---|---|---|---|
| fading|story | 60 | +0.84% | 35% | 9 | 13 | +332.56 | learning |
| spike|no story | 23 | +0.41% | 48% | 11 | 11 | +90.84 | learning |
| steady|story | 43 | +0.19% | 53% | 10 | 13 | +52.53 | learning |
| spike|story | 32 | +0.05% | 28% | 8 | 10 | +33.48 | learning |
| fading|no story | 61 | +0.00% | 28% | 16 | 13 | -7.43 | learning |
| steady|no story | 29 | -0.18% | 31% | 10 | 9 | -64.67 | avoid |

Vehicle per token (unhedged LP vs LP + SOL short; switches once each has >= 3 decisions):

- SOL: LP + SOL short 4x avg +0.09%, LP (unhedged) 18x avg +0.28% -> use LP (unhedged)
- ANT: LP (unhedged) 72x avg +0.99%, LP + SOL short 2x avg -2.76% (learning)
- ZEC: LP (unhedged) 23x avg -0.76% (learning)
- MU: LP (unhedged) 8x avg -1.10% (learning)
- SKHY: LP (unhedged) 6x avg -0.69% (learning)
- MET: LP (unhedged) 2x avg -0.58%, LP + SOL short 1x avg +2.40% (learning)
- HYPE: LP (unhedged) 11x avg +0.02% (learning)
- SPCX: LP (unhedged) 5x avg -0.39%, LP + SOL short 7x avg +0.07% -> use LP + SOL short
- NVDA: LP (unhedged) 9x avg +0.10% (learning)
- cbBTC: LP (unhedged) 4x avg +0.12% (learning)
- JUP: LP + SOL short 3x avg -0.11% (learning)
- PUMP: LP + SOL short 1x avg -0.41% (learning)
- BRK.Bx: LP (unhedged) 3x avg +1.11%, LP + SOL short 1x avg +0.57% (learning)

Return by time held: 2-8h 78x avg -0.13%, <2h 66x avg -0.24%, >8h 120x avg +0.84%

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
