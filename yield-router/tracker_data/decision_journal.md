# Decision journal (updated 12-22 23:32 UTC)

What made and lost money, so we keep doing what pays consistently (owner 12-02). Paper books; $ net of costs.

## Today (2026-12-22): $ per book

| Book | $ today |
|---|---|
| experiment unhedged_multi | +28.81 |
| experiment spread3 | +4.38 |
| carry book | +3.67 |
| fast farm (5 min) | +1.94 |
| operator attention (5 min) | +1.72 |
| experiment fast_switch | +0.12 |
| experiment unhedged | +0.12 |
| operator (all) | -7.97 |
| experiment trend_lp | -16.41 |
| experiment unhedged_park | -32.26 |

## Today's closed decisions, best first

- +38.27  experiment fast_switch: ANT-USDC LP + hedge held 127.0h, fees +46.90 (exit: switched to ZEC-USDC)
- +21.71  experiment unhedged: ANT-SOL LP (unhedged) held 12.0h, fees +3.85 (exit: day profit lock (day +$1.92 vs best +$5.05))
- +2.43  experiment unhedged_multi: ANT-USDC LP (unhedged) held 5.0h, fees +0.03 (exit: pays under 3x lending)
- -5.12  experiment unhedged_multi: SKHY-USDC LP (unhedged) held 4.0h, fees +0.01 (exit: pays under 3x lending)
- -5.14  experiment unhedged_park: HYPE-USDC LP (unhedged) held 5.0h, fees +0.30 (exit: switched to SKHY-USDC)
- -7.97  experiment unhedged_park: WBTC-SOL LP (unhedged) held 11.0h, fees +0.82 (exit: switched to ANT-USDC)
- -8.26  experiment unhedged_park: ANT-USDC LP (unhedged) held 8.0h, fees +2.30 (exit: switched to ZEC-USDC)
- -16.08  experiment unhedged_park: SKHY-USDC LP (unhedged) held 4.0h, fees +0.03 (exit: pays under 3x lending)
- -18.35  experiment trend_lp: PUMP-SOL LP (unhedged) held 6.0h, fees +0.92 (exit: day profit lock (day +$-14.66 vs best +$10.80))
- -19.15  experiment trend_lp: HYPE-USDC LP (unhedged) held 17.0h, fees +2.01 (exit: fees fading (4h rate under half the 24h rate))

## Open now (unrealized, best first)

- +17.15  experiment unhedged_multi: WBTC-SOL for 19.5h, fees so far +0.75
- +13.93  operator trades: zone short SOL
- +12.88  experiment spread3: ANT-SOL for 264.5h, fees so far +14.60
- +12.03  experiment unhedged_multi: HYPE-USDC for 46.5h, fees so far +2.27
- +7.18  experiment spread3: SOL-HYPE for 262.5h, fees so far +7.68
- +1.81  operator attention (5 min): PUMP-SOL for 23.4h, fees so far +0.30
- +1.57  operator hedged: ANT-SOL for 263.5h, fees so far +1.78
- +1.30  experiment spread3: WBTC-SOL for 63.5h, fees so far +1.91
- +0.14  operator hedged: WBTC-SOL for 63.5h, fees so far +0.21
- -0.05  fast farm (5 min): MET-SOL for 26.0h, fees so far +0.13
- -1.58  experiment unhedged_park: ZEC-USDC for 0.5h
- -2.04  experiment unhedged_multi: MU-USDC for 28.5h, fees so far +0.27
- -2.20  experiment fast_switch: ZEC-USDC for 0.5h

## Consistency by book (all days so far)

| Book | days | total $ | avg $/day | days up | worst day |
|---|---|---|---|---|---|
| experiment unhedged | 21 | +260.98 | +12.43 | 14/21 | -53.91 |
| experiment unhedged_multi | 15 | +156.75 | +10.45 | 12/15 | -22.69 |
| experiment trend_lp | 21 | +217.80 | +10.37 | 14/21 | -18.45 |
| experiment fast_switch | 21 | +127.48 | +6.07 | 15/21 | -12.92 |
| carry book | 21 | +85.00 | +4.05 | 16/21 | -11.16 |
| experiment spread3 | 21 | +68.44 | +3.26 | 18/21 | -6.64 |
| experiment unhedged_park | 21 | +61.06 | +2.91 | 11/21 | -49.29 |
| operator attention (5 min) | 19 | -76.57 | -4.03 | 10/19 | -45.03 |
| operator (all) | 21 | -86.28 | -4.11 | 11/21 | -39.27 |
| fast farm (5 min) | 19 | -149.40 | -7.86 | 7/19 | -72.90 |
| short-term (closed trades) | 17 | -247.73 | -14.57 | 7/17 | -136.29 |

## Which kinds of decision pay (all closed decisions)

| Decision | n | won | total $ | avg $ |
|---|---|---|---|---|
| experiment trend_lp: LP (unhedged), exit 'fees fading' | 21 | 11/21 | +172.59 | +8.22 |
| experiment fast_switch: LP + hedge, exit 'switched' | 23 | 8/23 | +134.86 | +5.86 |
| experiment unhedged: LP (unhedged), exit 'took profit +8.8%' | 1 | 1/1 | +88.33 | +88.33 |
| short-term: (trend watch), exit 'trailing stop +135%' | 1 | 1/1 | +88.15 | +88.15 |
| experiment unhedged: LP (unhedged), exit 'switched' | 13 | 9/13 | +61.76 | +4.75 |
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
| experiment unhedged_multi: LP (unhedged), exit 'took profit +5.3%' | 1 | 1/1 | +26.53 | +26.53 |
| short-term: (trend watch), exit '+56% second target' | 1 | 1/1 | +26.35 | +26.35 |
| experiment unhedged: LP (unhedged), exit 'day profit lock' | 9 | 5/9 | +24.95 | +2.77 |
| short-term: (trend watch), exit 'trailing stop +15%' | 3 | 3/3 | +21.78 | +7.26 |
| short-term: (trend watch), exit '+58% second target' | 1 | 1/1 | +21.49 | +21.49 |
| short-term: (trend watch), exit '+53% second target' | 1 | 1/1 | +21.46 | +21.46 |
| short-term: (lowcap), exit 'trailing stop +47%' | 1 | 1/1 | +21.14 | +21.14 |
| short-term: (nio), exit 'trailing stop +19%' | 1 | 1/1 | +19.95 | +19.95 |
| short-term: (narrative), exit 'trailing stop +102%' | 1 | 1/1 | +19.53 | +19.53 |

## Lessons the long-term books act on (tracker_data/lessons.json)

330 LP decisions so far. Entry conditions = the pool's trading pace when we entered (spike >= 1.5x its 24h pace,
fading < 0.67x) and whether its story was in today's topics. 'avoid' blocks those entries; it needs >= 6 decisions, 2 pools, 2 days.

| Entry conditions | n | avg return | won | pools | days | $ | verdict |
|---|---|---|---|---|---|---|---|
| fading|story | 68 | +0.89% | 40% | 10 | 17 | +444.78 | learning |
| spike|story | 37 | +0.19% | 32% | 10 | 14 | +70.59 | learning |
| spike|no story | 51 | +0.05% | 33% | 17 | 16 | +68.46 | learning |
| steady|story | 48 | +0.16% | 50% | 11 | 17 | +49.99 | learning |
| fading|no story | 67 | +0.09% | 30% | 16 | 16 | +18.78 | learning |
| steady|no story | 43 | -0.20% | 30% | 13 | 13 | -117.80 | avoid |

Vehicle per token (unhedged LP vs LP + SOL short; switches once each has >= 3 decisions):

- SOL: LP + SOL short 4x avg +0.09%, LP (unhedged) 26x avg +0.31% -> use LP (unhedged)
- ANT: LP (unhedged) 84x avg +1.10%, LP + SOL short 3x avg -1.94% -> use LP (unhedged)
- ZEC: LP (unhedged) 23x avg -0.76% (learning)
- MU: LP (unhedged) 12x avg -0.90% (learning)
- SKHY: LP (unhedged) 14x avg -0.72% (learning)
- WBTC: LP (unhedged) 7x avg -0.82%, LP + SOL short 1x avg -1.58% (learning)
- HYPE: LP (unhedged) 16x avg -0.23%, LP + SOL short 1x avg -0.56% (learning)
- MET: LP (unhedged) 4x avg +0.29%, LP + SOL short 1x avg +2.40% (learning)
- SPCX: LP (unhedged) 7x avg -0.36%, LP + SOL short 7x avg +0.07% -> use LP + SOL short
- NVDA: LP (unhedged) 12x avg +0.31% (learning)
- cbBTC: LP (unhedged) 5x avg +0.17% (learning)
- PUMP: LP (unhedged) 1x avg -1.48%, LP + SOL short 2x avg -0.39% (learning)
- JUP: LP + SOL short 6x avg +0.22% (learning)
- BRK.Bx: LP (unhedged) 3x avg +1.11%, LP + SOL short 1x avg +0.57% (learning)

Return by time held: 2-8h 99x avg -0.19%, <2h 72x avg -0.26%, >8h 159x avg +0.78%

## Short-term lessons (kind x market cap x news freshness; the live trader acts on these)

| Bucket | n | avg $ | won | coins | days | $ | verdict |
|---|---|---|---|---|---|---|---|
| nio|None|older | 25 | +2.64 | 56% | 1 | 14 | +65.95 | learning |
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
| NIO (SOL falling) | 25 | 56% | +65.95 | learning | 2 | +32.9% | 100% |
| AI / tech | 48 | 42% | +45.60 | learning | 300 | -6.5% | 36% |
| games / film / music | 3 | 67% | +1.85 | learning | 23 | -13.0% | 22% |
| animals | 1 | 0% | -2.67 | learning | 5 | +8.3% | 60% |
| no topic | 9 | 33% | -25.50 | avoid | 386 | -6.0% | 33% |
| viral X post | 13 | 38% | -31.26 | learning | 916 | -9.4% | 34% |
| news about the coin | 13 | 31% | -53.96 | avoid | 76 | -14.5% | 25% |
| calendar / holiday | 4 | 0% | -54.93 | learning | 60 | -6.2% | 37% |
| other | 46 | 37% | -94.37 | learning | 330 | -7.2% | 32% |
| crypto / finance | 14 | 21% | -98.44 | learning | 107 | +1.9% | 36% |

| Story size at the buy | real trades | won | real $ | verdict | practice trades | practice avg |
|---|---|---|---|---|---|---|
| top 3 story | 6 | 0% | -80.86 | learning | 40 | -9.6% |
| story #4-10 | 65 | 40% | -40.82 | learning | 195 | -12.8% |
| story #11+ | 8 | 38% | -19.93 | learning | 28 | -15.8% |

## Viral watch lessons (929 outcomes: real viral buys + every viral find shadow-traded under the viral rule)

| Condition | Value | n | avg return | won | verdict |
|---|---|---|---|---|---|
| views | 1-5M | 332 | -18.1% | 21% | avoid |
| views | 5M+ | 170 | -15.2% | 28% | avoid |
| views | under 1M (likes only) | 427 | -12.1% | 32% | avoid |
| post age | 6-24h | 148 | -19.8% | 29% | avoid |
| post age | over 24h | 527 | -14.3% | 26% | avoid |
| post age | under 6h | 45 | -25.6% | 16% | avoid |
| post age | unknown | 209 | -10.3% | 31% | avoid |
| coin 1h move | +30-100% | 138 | -20.5% | 25% | avoid |
| coin 1h move | over +100% | 294 | -22.7% | 27% | avoid |
| coin 1h move | under +30% | 497 | -8.6% | 28% | avoid |
| market cap | large (>$10M) | 15 | -16.4% | 27% | avoid |
| market cap | micro (<$100k) | 624 | -16.5% | 26% | avoid |
| market cap | mid ($1-10M) | 12 | -7.1% | 33% | avoid |
| market cap | small ($100k-1M) | 69 | -14.1% | 29% | avoid |
| market cap | unknown | 209 | -10.3% | 31% | avoid |
| creator wallet | mass launcher (> 50 launches) | 321 | -11.4% | 28% | avoid |
| creator wallet | normal | 608 | -16.6% | 27% | avoid |
| momentum at signal | dipping | 185 | -15.3% | 22% | avoid |
| momentum at signal | rising | 744 | -14.7% | 28% | avoid |
| coin age | 1-6h | 56 | -28.6% | 18% | avoid |
| coin age | 1-7 days | 82 | -10.3% | 32% | avoid |
| coin age | 6-24h | 53 | -13.2% | 30% | avoid |
| coin age | 7-30 days | 84 | -8.9% | 26% | avoid |
| coin age | over 30 days (old coin) | 193 | -12.2% | 25% | avoid |
| coin age | under 1h | 239 | -21.6% | 26% | avoid |
| coin age | unknown | 222 | -10.5% | 30% | avoid |

A decision kind needs several winning days across different stories before it gets more money (evidence first).
