# Decision journal (updated 12-11 23:23 UTC)

What made and lost money, so we keep doing what pays consistently (owner 12-02). Paper books; $ net of costs.

## Today (2026-12-11): $ per book

| Book | $ today |
|---|---|
| experiment unhedged | +89.56 |
| experiment fast_switch | +40.63 |
| experiment unhedged_multi | +37.86 |
| experiment trend_lp | +37.71 |
| carry book | +34.02 |
| experiment spread3 | +11.98 |
| short-term (closed trades) | +9.17 |
| fast farm (5 min) | +5.62 |
| operator attention (5 min) | +3.93 |
| operator (all) | +3.34 |
| experiment unhedged_park | -2.29 |

## Today's closed decisions, best first

- +31.47  short-term: OREY (narrative) (exit: +50% second target)
- +19.95  short-term: NIO (nio) (exit: trailing stop +19%)
- +11.40  short-term: パンチ (trend watch) (exit: stop at entry)
- +8.40  fast farm (5 min): ANT-USDC LP (unhedged) held 4.2h, fees +0.35 (exit: trading fading (last hour 0% of the 24h pace))
- +5.90  operator attention (5 min): ANT-USDC LP (unhedged) held 4.2h, fees +0.25 (exit: trading fading (last hour 0% of the 24h pace))
- +5.75  short-term: ASI (trend watch) (exit: stop at entry)
- +0.23  experiment spread3: MU-USDC LP + hedge held 19.0h, fees +1.75 (exit: switched to ANT-SOL)
- +0.03  operator hedged: MU-USDC LP + hedge held 19.0h, fees +0.21 (exit: switched to ANT-SOL)
- -0.17  operator hedged: ANT-SOL LP + hedge held 6.0h, fees +0.02 (exit: switched to MU-USDC)
- -0.43  experiment spread3: MU-USDC LP + hedge held 10.0h, fees +1.09 (exit: switched to ANT-SOL)
- -0.80  experiment unhedged_park: ANT-USDC LP (unhedged) held 7.0h, fees +1.52 (exit: day profit lock (day +$0.29 vs best +$5.27))
- -0.99  experiment unhedged_multi: SPCX-USDC LP (unhedged) held 4.0h (exit: pays under 3x lending)
- -1.35  experiment spread3: ANT-SOL LP + hedge held 6.0h, fees +0.15 (exit: switched to MU-USDC)
- -1.46  experiment unhedged_multi: HYPE-SOL LP (unhedged) held 2.0h, fees +0.02 (exit: SOL -5.3% in 24h: unhedged SOL pools paused)
- -2.40  experiment unhedged_multi: SOL-HYPE LP (unhedged) held 1.0h, fees +0.02 (exit: SOL -5.1% in 24h: unhedged SOL pools paused)
- -2.98  experiment trend_lp: NVDA-USDC LP (unhedged) held 4.0h, fees +0.10 (exit: fees fading (4h rate under half the 24h rate))
- -5.61  short-term: NIO (nio) (exit: time limit 12h)
- -11.28  experiment trend_lp: SOL-HYPE LP (unhedged) held 1.0h, fees +0.07 (exit: SOL -5.1% in 24h: unhedged SOL pools paused)
- -11.57  short-term: Washington (trend watch) (exit: flat after 2h (-15%, best +0%))
- -12.29  short-term: NIO (nio) (exit: stop-loss -16%)
- -13.96  short-term: PENGUIN (narrative) (exit: flat after 1h (-18%, best +0%))
- -15.97  short-term: BCAT (trend watch) (exit: stop-loss -32%)
- -16.31  operator attention (5 min): ANT-SOL LP + SOL short held 20.4h, fees +2.32 (exit: trading fading (last hour 25% of the 24h pace))
- -24.76  fast farm (5 min): ANT-SOL LP + SOL short held 20.6h, fees +3.35 (exit: trading fading (last hour 25% of the 24h pace))
- -29.79  experiment unhedged_park: MU-USDC LP (unhedged) held 11.0h, fees +4.99 (exit: switched to ANT-USDC)
- -31.83  experiment unhedged: MU-USDC LP (unhedged) held 10.0h, fees +5.05 (exit: switched to ANT-USDC)

## Open now (unrealized, best first)

- +88.00  experiment unhedged: ANT-USDC for 23.4h, fees so far +52.03
- +51.94  experiment trend_lp: ANT-USDC for 8.4h, fees so far +44.05
- +41.58  experiment unhedged_multi: ANT-USDC for 22.4h, fees so far +25.39
- +39.15  experiment fast_switch: ANT-USDC for 26.4h, fees so far +41.58
- +27.37  experiment spread3: ANT-USDC for 105.4h, fees so far +28.46
- +23.98  operator trades: zone short SOL
- +1.66  operator hedged: ANT-USDC for 30.4h, fees so far +1.76
- +1.12  experiment unhedged_multi: cbBTC-USDC for 22.4h, fees so far +0.41
- +0.39  experiment spread3: ANT-USDC for 28.4h, fees so far +1.15
- +0.05  operator hedged: MU-USDC for 10.4h, fees so far +0.13
- -0.65  experiment spread3: ANT-SOL for 0.4h

## Consistency by book (all days so far)

| Book | days | total $ | avg $/day | days up | worst day |
|---|---|---|---|---|---|
| experiment unhedged_multi | 4 | +50.64 | +12.66 | 3/4 | -0.97 |
| experiment unhedged | 10 | +125.73 | +12.57 | 4/10 | -53.91 |
| experiment trend_lp | 10 | +74.94 | +7.49 | 7/10 | -14.50 |
| experiment fast_switch | 10 | +66.34 | +6.63 | 6/10 | -12.92 |
| carry book | 10 | +66.32 | +6.63 | 7/10 | -11.16 |
| experiment spread3 | 10 | +30.06 | +3.01 | 7/10 | -6.64 |
| experiment unhedged_park | 10 | +9.23 | +0.92 | 4/10 | -49.29 |
| operator attention (5 min) | 10 | -56.67 | -5.67 | 6/10 | -45.03 |
| operator (all) | 10 | -79.55 | -7.96 | 4/10 | -39.27 |
| fast farm (5 min) | 10 | -117.27 | -11.73 | 3/10 | -72.90 |
| short-term (closed trades) | 11 | -201.24 | -18.29 | 5/11 | -136.29 |

## Which kinds of decision pay (all closed decisions)

| Decision | n | won | total $ | avg $ |
|---|---|---|---|---|
| short-term: (trend watch), exit 'trailing stop +135%' | 1 | 1/1 | +88.15 | +88.15 |
| experiment trend_lp: LP (unhedged), exit 'fees fading' | 10 | 4/10 | +57.01 | +5.70 |
| short-term: (narrative), exit '+50% second target' | 2 | 2/2 | +47.73 | +23.87 |
| short-term: (trend watch), exit 'trailing stop +41%' | 1 | 1/1 | +34.55 | +34.55 |
| experiment unhedged: LP (unhedged), exit 'took profit +3.1%' | 1 | 1/1 | +29.58 | +29.58 |
| experiment fast_switch: LP + hedge, exit 'switched' | 18 | 6/18 | +29.13 | +1.62 |
| experiment unhedged_park: LP (unhedged), exit 'took profit +3.1%' | 1 | 1/1 | +28.70 | +28.70 |
| short-term: (trend watch), exit 'trailing stop +15%' | 3 | 3/3 | +21.78 | +7.26 |
| short-term: (lowcap), exit 'trailing stop +47%' | 1 | 1/1 | +21.14 | +21.14 |
| short-term: (nio), exit 'trailing stop +19%' | 1 | 1/1 | +19.95 | +19.95 |
| short-term: (narrative), exit 'trailing stop +102%' | 1 | 1/1 | +19.53 | +19.53 |
| short-term: (trend watch), exit 'trailing stop +58%' | 1 | 1/1 | +19.09 | +19.09 |
| short-term: (trend watch), exit 'trailing stop +57%' | 1 | 1/1 | +17.47 | +17.47 |
| experiment unhedged: LP (unhedged), exit 'closed' | 1 | 1/1 | +17.32 | +17.32 |
| short-term: (trend watch), exit 'stop at entry' | 2 | 2/2 | +17.15 | +8.57 |
| short-term: (trend watch), exit 'trailing stop +17%' | 1 | 1/1 | +16.90 | +16.90 |
| operator attention: LP + SOL short, exit 'day profit lock' | 1 | 1/1 | +16.43 | +16.43 |
| operator trades: zone short, exit 'target' | 2 | 2/2 | +16.38 | +8.19 |
| short-term: (nio), exit 'trailing stop +24%' | 1 | 1/1 | +14.97 | +14.97 |
| short-term: (trend watch), exit 'trailing stop +24%' | 1 | 1/1 | +13.52 | +13.52 |
| short-term: (nio), exit 'trailing stop +35%' | 1 | 1/1 | +13.50 | +13.50 |
| short-term: (nio), exit 'trailing stop +20%' | 1 | 1/1 | +12.92 | +12.92 |
| short-term: (nio), exit 'trailing stop +23%' | 1 | 1/1 | +12.54 | +12.54 |
| short-term: (trend watch), exit 'trailing stop +35%' | 1 | 1/1 | +11.99 | +11.99 |
| short-term: (trend watch), exit 'trailing stop +13%' | 2 | 2/2 | +11.44 | +5.72 |

## Lessons the long-term books act on (tracker_data/lessons.json)

218 LP decisions so far. Entry conditions = the pool's trading pace when we entered (spike >= 1.5x its 24h pace,
fading < 0.67x) and whether its story was in today's topics. 'avoid' blocks those entries; it needs >= 6 decisions, 2 pools, 2 days.

| Entry conditions | n | avg return | won | pools | days | $ | verdict |
|---|---|---|---|---|---|---|---|
| fading|story | 49 | +0.36% | 31% | 8 | 10 | +167.90 | learning |
| fading|no story | 52 | -0.19% | 21% | 15 | 9 | -46.11 | avoid |
| spike|story | 29 | -0.23% | 21% | 8 | 7 | -47.03 | avoid |
| steady|no story | 22 | -0.27% | 23% | 8 | 7 | -69.79 | avoid |
| spike|no story | 15 | -0.44% | 27% | 8 | 8 | -73.49 | avoid |
| steady|story | 35 | -0.28% | 46% | 10 | 9 | -83.02 | learning |

Vehicle per token (unhedged LP vs LP + SOL short; switches once each has >= 3 decisions):

- SOL: LP + SOL short 2x avg -0.16%, LP (unhedged) 13x avg +0.20% (learning)
- ANT: LP (unhedged) 50x avg +0.48%, LP + SOL short 2x avg -2.76% (learning)
- ZEC: LP (unhedged) 21x avg -0.80% (learning)
- MU: LP (unhedged) 8x avg -1.10% (learning)
- SKHY: LP (unhedged) 6x avg -0.69% (learning)
- MET: LP (unhedged) 2x avg -0.58%, LP + SOL short 1x avg +2.40% (learning)
- HYPE: LP (unhedged) 9x avg -0.38% (learning)
- SPCX: LP (unhedged) 5x avg -0.39%, LP + SOL short 7x avg +0.07% -> use LP + SOL short
- NVDA: LP (unhedged) 7x avg -0.28% (learning)
- cbBTC: LP (unhedged) 2x avg -0.11% (learning)
- JUP: LP + SOL short 3x avg -0.11% (learning)
- PUMP: LP + SOL short 1x avg -0.41% (learning)
- BRK.Bx: LP (unhedged) 3x avg +1.11%, LP + SOL short 1x avg +0.57% (learning)

Return by time held: 2-8h 73x avg -0.15%, <2h 64x avg -0.24%, >8h 81x avg +0.20%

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
| narrative|large (>$10M)|older | 1 | -2.71 | 0% | 1 | 1 | -2.71 | learning |
| second wave|micro (<$100k)|fresh | 2 | -1.44 | 50% | 1 | 2 | -2.89 | learning |
| lowcap|small ($100k-1M)|fresh | 11 | -0.29 | 45% | 7 | 7 | -3.15 | learning |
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
| trend watch|micro (<$100k)|older | 52 | -1.59 | 35% | 43 | 8 | -82.82 | avoid |

## Short-term lessons by coin age at the buy

| Coin age | n | avg $ | won | $ | verdict |
|---|---|---|---|---|---|
| 6-24h | 9 | -8.28 | 11% | -74.48 | avoid |
| 1-7 days | 38 | -1.14 | 34% | -43.26 | avoid |
| over 30 days (old coin) | 43 | +0.60 | 49% | +25.95 | learning |
| 1-6h | 12 | -3.61 | 33% | -43.27 | avoid |
| 7-30 days | 11 | -4.49 | 27% | -49.44 | avoid |
| under 1h | 2 | -11.72 | 0% | -23.44 | learning |

## Short-term lessons by narrative (owner 12-08: which stories bring the most profit)

| Narrative | real trades | won | real $ | verdict | practice trades | practice avg | practice won |
|---|---|---|---|---|---|---|---|
| AI / tech | 37 | 46% | +77.51 | learning | 124 | -7.1% | 34% |
| NIO (SOL falling) | 19 | 53% | +49.03 | learning | 2 | +32.9% | 100% |
| games / film / music | 3 | 67% | +1.85 | learning | 8 | -7.7% | 38% |
| animals | 1 | 0% | -2.67 | learning | 2 | +30.9% | 100% |
| no topic | 9 | 33% | -25.50 | avoid | 205 | -5.7% | 33% |
| viral X post | 13 | 38% | -31.26 | learning | 464 | -8.3% | 36% |
| news about the coin | 12 | 33% | -41.09 | avoid | 20 | -9.8% | 30% |
| calendar / holiday | 4 | 0% | -54.93 | learning | 16 | -14.4% | 31% |
| crypto / finance | 11 | 18% | -81.70 | learning | 33 | +15.2% | 36% |
| other | 36 | 33% | -92.48 | avoid | 85 | -2.0% | 34% |

| Story size at the buy | real trades | won | real $ | verdict | practice trades | practice avg |
|---|---|---|---|---|---|---|
| top 3 story | 6 | 0% | -80.86 | learning | 35 | -12.7% |
| story #4-10 | 44 | 39% | -14.48 | learning | 64 | -5.3% |
| story #11+ | 8 | 38% | -19.93 | learning | 19 | -17.0% |

## Viral watch lessons (501 outcomes: real viral buys + every viral find shadow-traded under the viral rule)

| Condition | Value | n | avg return | won | verdict |
|---|---|---|---|---|---|
| views | 1-5M | 187 | -15.6% | 23% | avoid |
| views | 5M+ | 87 | -12.2% | 29% | avoid |
| views | under 1M (likes only) | 227 | -11.3% | 35% | avoid |
| post age | 6-24h | 75 | -20.1% | 29% | avoid |
| post age | over 24h | 297 | -12.0% | 28% | avoid |
| post age | under 6h | 27 | -31.5% | 15% | avoid |
| post age | unknown | 102 | -6.2% | 36% | learning |
| coin 1h move | +30-100% | 67 | -13.6% | 28% | avoid |
| coin 1h move | over +100% | 161 | -22.1% | 29% | avoid |
| coin 1h move | under +30% | 273 | -7.6% | 30% | avoid |
| market cap | large (>$10M) | 10 | -13.6% | 30% | avoid |
| market cap | micro (<$100k) | 336 | -15.9% | 27% | avoid |
| market cap | mid ($1-10M) | 12 | -7.1% | 33% | avoid |
| market cap | small ($100k-1M) | 41 | -8.7% | 32% | avoid |
| market cap | unknown | 102 | -6.2% | 36% | learning |
| creator wallet | mass launcher (> 50 launches) | 188 | -10.7% | 28% | avoid |
| creator wallet | normal | 313 | -14.5% | 30% | avoid |
| momentum at signal | dipping | 109 | -14.0% | 21% | avoid |
| momentum at signal | rising | 392 | -12.8% | 32% | avoid |
| coin age | 1-6h | 26 | -20.9% | 27% | avoid |
| coin age | 1-7 days | 45 | -5.4% | 36% | learning |
| coin age | 6-24h | 23 | +0.0% | 35% | learning |
| coin age | 7-30 days | 52 | -9.3% | 29% | avoid |
| coin age | over 30 days (old coin) | 115 | -8.5% | 29% | avoid |
| coin age | under 1h | 125 | -27.8% | 23% | avoid |
| coin age | unknown | 115 | -7.2% | 34% | avoid |

A decision kind needs several winning days across different stories before it gets more money (evidence first).
