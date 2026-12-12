# Decision journal (updated 12-12 23:19 UTC)

What made and lost money, so we keep doing what pays consistently (owner 12-02). Paper books; $ net of costs.

## Today (2026-12-12): $ per book

| Book | $ today |
|---|---|
| short-term (closed trades) | +11.12 |
| experiment fast_switch | +8.85 |
| carry book | +3.31 |
| experiment spread3 | +2.85 |
| operator (all) | +1.83 |
| experiment unhedged_park | +1.16 |
| experiment unhedged_multi | +0.45 |
| experiment unhedged | +0.01 |
| operator attention (5 min) | -3.35 |
| fast farm (5 min) | -5.98 |
| experiment trend_lp | -11.32 |

## Today's closed decisions, best first

- +88.33  experiment unhedged: ANT-USDC LP (unhedged) held 25.0h, fees +55.17 (exit: took profit +8.8%: attention gone (story score 0 vs peak 15, trading fading))
- +52.25  experiment trend_lp: ANT-USDC LP (unhedged) held 10.0h, fees +47.06 (exit: took profit +5.4%: attention gone (story score 0 vs peak 10, trading fading))
- +41.76  experiment unhedged_multi: ANT-USDC LP (unhedged) held 24.0h, fees +26.94 (exit: took profit +8.6%: attention gone (story score 0 vs peak 15, trading fading))
- +21.46  short-term: COT (trend watch) (exit: +53% second target)
- +5.97  short-term: Pablo (trend watch) (exit: stop at entry)
- +5.41  experiment unhedged_multi: cbBTC-USDC LP (unhedged) held 41.0h, fees +0.71 (exit: day profit lock (day +$2.01 vs best +$8.37))
- +3.53  experiment trend_lp: ANT-SOL LP (unhedged) held 9.0h, fees +1.38 (exit: fees fading (4h rate under half the 24h rate))
- +0.39  experiment unhedged: ANT-SOL LP (unhedged) held 16.0h, fees +2.08 (exit: day profit lock (day +$1.68 vs best +$7.25))
- +0.34  experiment unhedged_park: ANT-SOL LP (unhedged) held 16.0h, fees +1.86 (exit: day profit lock (day +$2.65 vs best +$7.62))
- -0.05  operator hedged: MU-USDC LP + hedge held 11.0h, fees +0.13 (exit: switched to ANT-SOL)
- -0.07  experiment unhedged_multi: SOL-USDC LP (unhedged) held 17.0h, fees +0.01 (exit: day profit lock (day +$2.01 vs best +$8.37))
- -0.42  experiment spread3: ANT-USDC LP + hedge held 30.0h, fees +1.15 (exit: pays under 3x lending)
- -1.28  short-term: BURNIE (lowcap) (exit: time limit 24h)
- -1.57  experiment unhedged_multi: ANT-SOL LP (unhedged) held 17.0h, fees +1.04 (exit: day profit lock (day +$2.01 vs best +$8.37))
- -1.76  operator attention (5 min): ZEC-USDC LP (unhedged) held 0.9h, fees +0.02 (exit: trading fading (last hour 32% of the 24h pace))
- -2.17  short-term: CALYPSO (trend watch) (exit: flat after 1h (-4%, best +2%))
- -2.51  fast farm (5 min): ZEC-USDC LP (unhedged) held 0.9h, fees +0.03 (exit: trading fading (last hour 32% of the 24h pace))
- -3.98  experiment trend_lp: cbBTC-USDC LP (unhedged) held 7.0h, fees +0.33 (exit: switched to ANT-SOL)
- -12.86  short-term: SWARM (trend watch) (exit: stop-loss -25%)

## Open now (unrealized, best first)

- +49.60  experiment fast_switch: ANT-USDC for 50.3h, fees so far +52.28
- +30.92  experiment spread3: ANT-USDC for 129.3h, fees so far +32.10
- +24.63  operator trades: zone short SOL
- +2.08  operator hedged: ANT-USDC for 54.3h, fees so far +2.19
- +0.31  experiment spread3: ANT-SOL for 24.3h, fees so far +1.01
- +0.03  operator hedged: ANT-SOL for 23.3h, fees so far +0.11
- -0.25  experiment spread3: SOL-HYPE for 22.3h, fees so far +0.38
- -1.62  operator attention (5 min): SOL-HYPE for 14.4h, fees so far +0.43
- -3.52  fast farm (5 min): SOL-HYPE for 14.4h, fees so far +0.62
- -10.51  experiment trend_lp: ANT-SOL for 3.3h, fees so far +0.56

## Consistency by book (all days so far)

| Book | days | total $ | avg $/day | days up | worst day |
|---|---|---|---|---|---|
| experiment unhedged | 11 | +126.46 | +11.50 | 5/11 | -53.91 |
| experiment unhedged_multi | 5 | +53.49 | +10.70 | 4/5 | -0.97 |
| experiment fast_switch | 11 | +76.79 | +6.98 | 7/11 | -12.92 |
| carry book | 11 | +70.32 | +6.39 | 8/11 | -11.16 |
| experiment trend_lp | 11 | +64.31 | +5.85 | 7/11 | -14.50 |
| experiment spread3 | 11 | +33.51 | +3.05 | 8/11 | -6.64 |
| experiment unhedged_park | 11 | +10.39 | +0.94 | 5/11 | -49.29 |
| operator attention (5 min) | 11 | -60.01 | -5.46 | 6/11 | -45.03 |
| operator (all) | 11 | -78.53 | -7.14 | 5/11 | -39.27 |
| fast farm (5 min) | 11 | -123.24 | -11.20 | 3/11 | -72.90 |
| short-term (closed trades) | 12 | -190.12 | -15.84 | 6/12 | -136.29 |

## Which kinds of decision pay (all closed decisions)

| Decision | n | won | total $ | avg $ |
|---|---|---|---|---|
| experiment unhedged: LP (unhedged), exit 'took profit +8.8%' | 1 | 1/1 | +88.33 | +88.33 |
| short-term: (trend watch), exit 'trailing stop +135%' | 1 | 1/1 | +88.15 | +88.15 |
| experiment trend_lp: LP (unhedged), exit 'fees fading' | 11 | 5/11 | +60.54 | +5.50 |
| experiment trend_lp: LP (unhedged), exit 'took profit +5.4%' | 1 | 1/1 | +52.25 | +52.25 |
| short-term: (narrative), exit '+50% second target' | 2 | 2/2 | +47.73 | +23.87 |
| experiment unhedged_multi: LP (unhedged), exit 'took profit +8.6%' | 1 | 1/1 | +41.76 | +41.76 |
| short-term: (trend watch), exit 'trailing stop +41%' | 1 | 1/1 | +34.55 | +34.55 |
| experiment unhedged: LP (unhedged), exit 'took profit +3.1%' | 1 | 1/1 | +29.58 | +29.58 |
| experiment fast_switch: LP + hedge, exit 'switched' | 18 | 6/18 | +29.13 | +1.62 |
| experiment unhedged_park: LP (unhedged), exit 'took profit +3.1%' | 1 | 1/1 | +28.70 | +28.70 |
| short-term: (trend watch), exit 'stop at entry' | 3 | 3/3 | +23.12 | +7.71 |
| short-term: (trend watch), exit 'trailing stop +15%' | 3 | 3/3 | +21.78 | +7.26 |
| short-term: (trend watch), exit '+53% second target' | 1 | 1/1 | +21.46 | +21.46 |
| short-term: (lowcap), exit 'trailing stop +47%' | 1 | 1/1 | +21.14 | +21.14 |
| short-term: (nio), exit 'trailing stop +19%' | 1 | 1/1 | +19.95 | +19.95 |
| short-term: (narrative), exit 'trailing stop +102%' | 1 | 1/1 | +19.53 | +19.53 |
| short-term: (trend watch), exit 'trailing stop +58%' | 1 | 1/1 | +19.09 | +19.09 |
| short-term: (trend watch), exit 'trailing stop +57%' | 1 | 1/1 | +17.47 | +17.47 |
| experiment unhedged: LP (unhedged), exit 'closed' | 1 | 1/1 | +17.32 | +17.32 |
| short-term: (trend watch), exit 'trailing stop +17%' | 1 | 1/1 | +16.90 | +16.90 |
| operator attention: LP + SOL short, exit 'day profit lock' | 1 | 1/1 | +16.43 | +16.43 |
| operator trades: zone short, exit 'target' | 2 | 2/2 | +16.38 | +8.19 |
| short-term: (nio), exit 'trailing stop +24%' | 1 | 1/1 | +14.97 | +14.97 |
| short-term: (trend watch), exit 'trailing stop +24%' | 1 | 1/1 | +13.52 | +13.52 |
| short-term: (nio), exit 'trailing stop +35%' | 1 | 1/1 | +13.50 | +13.50 |

## Lessons the long-term books act on (tracker_data/lessons.json)

232 LP decisions so far. Entry conditions = the pool's trading pace when we entered (spike >= 1.5x its 24h pace,
fading < 0.67x) and whether its story was in today's topics. 'avoid' blocks those entries; it needs >= 6 decisions, 2 pools, 2 days.

| Entry conditions | n | avg return | won | pools | days | $ | verdict |
|---|---|---|---|---|---|---|---|
| fading|story | 52 | +0.33% | 29% | 8 | 11 | +163.21 | learning |
| steady|story | 37 | +0.19% | 49% | 10 | 10 | +47.07 | learning |
| spike|story | 30 | -0.05% | 23% | 8 | 8 | +5.22 | avoid |
| fading|no story | 54 | -0.16% | 22% | 15 | 10 | -40.75 | avoid |
| steady|no story | 28 | -0.23% | 29% | 10 | 8 | -71.15 | avoid |
| spike|no story | 15 | -0.44% | 27% | 8 | 8 | -73.49 | avoid |

Vehicle per token (unhedged LP vs LP + SOL short; switches once each has >= 3 decisions):

- SOL: LP + SOL short 2x avg -0.16%, LP (unhedged) 14x avg +0.17% (learning)
- ANT: LP (unhedged) 57x avg +0.81%, LP + SOL short 2x avg -2.76% (learning)
- ZEC: LP (unhedged) 23x avg -0.76% (learning)
- MU: LP (unhedged) 8x avg -1.10% (learning)
- SKHY: LP (unhedged) 6x avg -0.69% (learning)
- MET: LP (unhedged) 2x avg -0.58%, LP + SOL short 1x avg +2.40% (learning)
- HYPE: LP (unhedged) 9x avg -0.38% (learning)
- SPCX: LP (unhedged) 5x avg -0.39%, LP + SOL short 7x avg +0.07% -> use LP + SOL short
- NVDA: LP (unhedged) 7x avg -0.28% (learning)
- cbBTC: LP (unhedged) 4x avg +0.12% (learning)
- JUP: LP + SOL short 3x avg -0.11% (learning)
- PUMP: LP + SOL short 1x avg -0.41% (learning)
- BRK.Bx: LP (unhedged) 3x avg +1.11%, LP + SOL short 1x avg +0.57% (learning)

Return by time held: 2-8h 74x avg -0.15%, <2h 66x avg -0.24%, >8h 92x avg +0.42%

## Short-term lessons (kind x market cap x news freshness; the live trader acts on these)

| Bucket | n | avg $ | won | coins | days | $ | verdict |
|---|---|---|---|---|---|---|---|
| nio|None|older | 19 | +2.58 | 53% | 1 | 9 | +49.03 | learning |
| narrative|micro (<$100k)|fresh | 2 | +12.04 | 50% | 2 | 2 | +24.08 | learning |
| narrative|small ($100k-1M)|older | 8 | +2.10 | 62% | 6 | 4 | +16.81 | favour |
| narrative|micro (<$100k)|older | 3 | +0.92 | 67% | 3 | 3 | +2.76 | learning |
| fast|None|older | 3 | +0.32 | 67% | 3 | 2 | +0.97 | learning |
| narrative|small ($100k-1M)|fresh | 4 | +0.02 | 25% | 4 | 4 | +0.06 | learning |
| second wave|small ($100k-1M)|fresh | 2 | -1.08 | 50% | 1 | 2 | -2.17 | learning |
| trend watch|mid ($1-10M)|older | 1 | -2.17 | 0% | 1 | 1 | -2.17 | learning |
| narrative|large (>$10M)|older | 1 | -2.71 | 0% | 1 | 1 | -2.71 | learning |
| second wave|micro (<$100k)|fresh | 2 | -1.44 | 50% | 1 | 2 | -2.89 | learning |
| lowcap|small ($100k-1M)|fresh | 12 | -0.37 | 42% | 8 | 8 | -4.43 | learning |
| narrative|mid ($1-10M)|fresh | 4 | -1.54 | 50% | 2 | 4 | -6.15 | learning |
| second wave|mid ($1-10M)|older | 1 | -8.12 | 0% | 1 | 1 | -8.12 | learning |
| viral|small ($100k-1M)|fresh | 1 | -10.14 | 0% | 1 | 1 | -10.14 | learning |
| second wave|micro (<$100k)|older | 1 | -10.99 | 0% | 1 | 1 | -10.99 | learning |
| narrative|None|older | 5 | -2.66 | 20% | 5 | 2 | -13.31 | learning |
| top story|small ($100k-1M)|older | 1 | -17.42 | 0% | 1 | 1 | -17.42 | learning |
| top story|micro (<$100k)|older | 2 | -9.09 | 0% | 1 | 2 | -18.18 | learning |
| viral|micro (<$100k)|fresh | 3 | -8.95 | 0% | 3 | 2 | -26.85 | learning |
| top story|mid ($1-10M)|older | 2 | -13.72 | 0% | 2 | 1 | -27.45 | learning |
| fast|mid ($1-10M)|fresh | 7 | -4.32 | 29% | 4 | 5 | -30.21 | learning |
| trend watch|small ($100k-1M)|older | 11 | -2.94 | 36% | 10 | 4 | -32.39 | learning |
| trend watch|micro (<$100k)|older | 55 | -1.24 | 36% | 46 | 9 | -68.25 | learning |

## Short-term lessons by coin age at the buy

| Coin age | n | avg $ | won | $ | verdict |
|---|---|---|---|---|---|
| 6-24h | 9 | -8.28 | 11% | -74.48 | avoid |
| 1-7 days | 38 | -1.14 | 34% | -43.26 | avoid |
| over 30 days (old coin) | 44 | +0.56 | 48% | +24.67 | learning |
| 1-6h | 16 | -1.93 | 38% | -30.87 | learning |
| 7-30 days | 11 | -4.49 | 27% | -49.44 | avoid |
| under 1h | 2 | -11.72 | 0% | -23.44 | learning |

## Short-term lessons by narrative (owner 12-08: which stories bring the most profit)

| Narrative | real trades | won | real $ | verdict | practice trades | practice avg | practice won |
|---|---|---|---|---|---|---|---|
| AI / tech | 41 | 44% | +82.66 | learning | 154 | -7.3% | 33% |
| NIO (SOL falling) | 19 | 53% | +49.03 | learning | 2 | +32.9% | 100% |
| games / film / music | 3 | 67% | +1.85 | learning | 9 | -4.1% | 44% |
| animals | 1 | 0% | -2.67 | learning | 3 | +9.3% | 67% |
| no topic | 9 | 33% | -25.50 | avoid | 226 | -6.2% | 32% |
| viral X post | 13 | 38% | -31.26 | learning | 524 | -9.4% | 34% |
| news about the coin | 12 | 33% | -41.09 | avoid | 25 | -11.0% | 32% |
| calendar / holiday | 4 | 0% | -54.93 | learning | 20 | -11.0% | 35% |
| crypto / finance | 11 | 18% | -81.70 | learning | 36 | +12.0% | 33% |
| other | 37 | 35% | -86.51 | learning | 125 | -1.7% | 34% |

| Story size at the buy | real trades | won | real $ | verdict | practice trades | practice avg |
|---|---|---|---|---|---|---|
| top 3 story | 6 | 0% | -80.86 | learning | 35 | -12.7% |
| story #4-10 | 48 | 40% | -2.08 | learning | 82 | -5.6% |
| story #11+ | 8 | 38% | -19.93 | learning | 20 | -17.6% |

## Viral watch lessons (567 outcomes: real viral buys + every viral find shadow-traded under the viral rule)

| Condition | Value | n | avg return | won | verdict |
|---|---|---|---|---|---|
| views | 1-5M | 205 | -14.2% | 24% | avoid |
| views | 5M+ | 104 | -15.3% | 27% | avoid |
| views | under 1M (likes only) | 258 | -9.7% | 34% | avoid |
| post age | 6-24h | 88 | -19.2% | 32% | avoid |
| post age | over 24h | 325 | -11.3% | 28% | avoid |
| post age | under 6h | 34 | -21.2% | 15% | avoid |
| post age | unknown | 120 | -7.7% | 35% | learning |
| coin 1h move | +30-100% | 81 | -14.0% | 26% | avoid |
| coin 1h move | over +100% | 182 | -20.8% | 29% | avoid |
| coin 1h move | under +30% | 304 | -6.9% | 31% | avoid |
| market cap | large (>$10M) | 10 | -13.6% | 30% | avoid |
| market cap | micro (<$100k) | 381 | -14.4% | 27% | avoid |
| market cap | mid ($1-10M) | 12 | -7.1% | 33% | avoid |
| market cap | small ($100k-1M) | 44 | -9.0% | 30% | avoid |
| market cap | unknown | 120 | -7.7% | 35% | learning |
| creator wallet | mass launcher (> 50 launches) | 205 | -12.3% | 26% | avoid |
| creator wallet | normal | 362 | -12.4% | 31% | avoid |
| momentum at signal | dipping | 118 | -14.0% | 21% | avoid |
| momentum at signal | rising | 449 | -11.9% | 31% | avoid |
| coin age | 1-6h | 31 | -14.3% | 26% | avoid |
| coin age | 1-7 days | 47 | -5.9% | 34% | avoid |
| coin age | 6-24h | 27 | -0.8% | 37% | learning |
| coin age | 7-30 days | 56 | -10.4% | 27% | avoid |
| coin age | over 30 days (old coin) | 127 | -7.2% | 29% | avoid |
| coin age | under 1h | 146 | -25.0% | 25% | avoid |
| coin age | unknown | 133 | -8.4% | 33% | avoid |

A decision kind needs several winning days across different stories before it gets more money (evidence first).
