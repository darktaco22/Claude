# Decision journal (updated 12-10 01:24 UTC)

What made and lost money, so we keep doing what pays consistently (owner 12-02). Paper books; $ net of costs.

## Today (2026-12-10): $ per book

| Book | $ today |
|---|---|
| operator attention (5 min) | -2.17 |
| fast farm (5 min) | -3.09 |

## Today's closed decisions, best first

- none closed yet today

## Open now (unrealized, best first)

- +17.18  experiment fast_switch: ANT-USDC for 47.4h, fees so far +19.60
- +13.37  fast farm (5 min): SPCX-SOL for 16.1h, fees so far +1.81
- +10.49  operator trades: zone short SOL
- +9.89  operator attention (5 min): SPCX-SOL for 16.0h, fees so far +1.27
- +9.07  experiment spread3: ANT-USDC for 59.4h, fees so far +10.05
- +1.15  operator hedged: ANT-USDC for 59.4h, fees so far +1.27
- +0.26  experiment spread3: ANT-SOL for 14.4h, fees so far +0.98
- -0.07  operator hedged: MU-USDC for 3.4h, fees so far +0.01
- -0.56  experiment spread3: MU-USDC for 3.4h, fees so far +0.11
- -1.47  experiment unhedged_park: MU-USDC for 2.4h, fees so far +0.11
- -1.52  experiment unhedged: MU-USDC for 2.4h, fees so far +0.12

## Consistency by book (all days so far)

| Book | days | total $ | avg $/day | days up | worst day |
|---|---|---|---|---|---|
| experiment unhedged | 8 | +90.08 | +11.26 | 3/8 | -12.94 |
| experiment unhedged_park | 8 | +60.81 | +7.60 | 4/8 | -40.43 |
| experiment unhedged_multi | 2 | +13.75 | +6.88 | 2/2 | +1.61 |
| carry book | 8 | +37.53 | +4.69 | 6/8 | -11.16 |
| experiment fast_switch | 8 | +36.68 | +4.58 | 5/8 | -12.92 |
| experiment trend_lp | 8 | +34.75 | +4.34 | 5/8 | -14.50 |
| experiment spread3 | 8 | +19.70 | +2.46 | 6/8 | -6.64 |
| operator attention (5 min) | 9 | -26.96 | -3.00 | 5/9 | -45.03 |
| fast farm (5 min) | 9 | -73.20 | -8.13 | 2/9 | -72.90 |
| operator (all) | 8 | -94.02 | -11.75 | 2/8 | -39.27 |
| short-term (closed trades) | 9 | -212.78 | -23.64 | 3/9 | -136.29 |

## Which kinds of decision pay (all closed decisions)

| Decision | n | won | total $ | avg $ |
|---|---|---|---|---|
| short-term: (trend watch), exit 'trailing stop +135%' | 1 | 1/1 | +88.15 | +88.15 |
| experiment trend_lp: LP (unhedged), exit 'fees fading' | 9 | 4/9 | +59.99 | +6.67 |
| experiment unhedged: LP (unhedged), exit 'switched' | 4 | 4/4 | +41.59 | +10.40 |
| short-term: (trend watch), exit 'trailing stop +41%' | 1 | 1/1 | +34.55 | +34.55 |
| experiment unhedged: LP (unhedged), exit 'took profit +3.1%' | 1 | 1/1 | +29.58 | +29.58 |
| experiment unhedged_park: LP (unhedged), exit 'took profit +3.1%' | 1 | 1/1 | +28.70 | +28.70 |
| short-term: (trend watch), exit 'trailing stop +15%' | 3 | 3/3 | +21.78 | +7.26 |
| experiment fast_switch: LP + hedge, exit 'switched' | 14 | 4/14 | +21.45 | +1.53 |
| short-term: (lowcap), exit 'trailing stop +47%' | 1 | 1/1 | +21.14 | +21.14 |
| short-term: (narrative), exit 'trailing stop +102%' | 1 | 1/1 | +19.53 | +19.53 |
| short-term: (trend watch), exit 'trailing stop +58%' | 1 | 1/1 | +19.09 | +19.09 |
| short-term: (trend watch), exit 'trailing stop +57%' | 1 | 1/1 | +17.47 | +17.47 |
| experiment unhedged: LP (unhedged), exit 'closed' | 1 | 1/1 | +17.32 | +17.32 |
| short-term: (trend watch), exit 'trailing stop +17%' | 1 | 1/1 | +16.90 | +16.90 |
| operator attention: LP + SOL short, exit 'day profit lock' | 1 | 1/1 | +16.43 | +16.43 |
| operator trades: zone short, exit 'target' | 2 | 2/2 | +16.38 | +8.19 |
| short-term: (narrative), exit '+50% second target' | 1 | 1/1 | +16.26 | +16.26 |
| short-term: (nio), exit 'trailing stop +24%' | 1 | 1/1 | +14.97 | +14.97 |
| short-term: (trend watch), exit 'trailing stop +24%' | 1 | 1/1 | +13.52 | +13.52 |
| short-term: (nio), exit 'trailing stop +35%' | 1 | 1/1 | +13.50 | +13.50 |
| short-term: (nio), exit 'trailing stop +20%' | 1 | 1/1 | +12.92 | +12.92 |
| experiment spread3: LP + hedge, exit 'switched' | 29 | 7/29 | +12.87 | +0.44 |
| short-term: (nio), exit 'trailing stop +23%' | 1 | 1/1 | +12.54 | +12.54 |
| short-term: (trend watch), exit 'trailing stop +35%' | 1 | 1/1 | +11.99 | +11.99 |
| short-term: (trend watch), exit 'trailing stop +13%' | 2 | 2/2 | +11.44 | +5.72 |

## Lessons the long-term books act on (tracker_data/lessons.json)

167 LP decisions so far. Entry conditions = the pool's trading pace when we entered (spike >= 1.5x its 24h pace,
fading < 0.67x) and whether its story was in today's topics. 'avoid' blocks those entries; it needs >= 6 decisions, 2 pools, 2 days.

| Entry conditions | n | avg return | won | pools | days | $ | verdict |
|---|---|---|---|---|---|---|---|
| fading|story | 34 | +0.62% | 35% | 8 | 8 | +194.45 | learning |
| steady|no story | 16 | +0.06% | 31% | 6 | 5 | -11.82 | learning |
| spike|no story | 10 | -0.06% | 30% | 7 | 6 | -13.36 | avoid |
| fading|no story | 37 | -0.15% | 19% | 10 | 7 | -28.84 | avoid |
| spike|story | 29 | -0.23% | 21% | 8 | 7 | -47.03 | avoid |
| steady|story | 25 | -0.33% | 44% | 9 | 7 | -70.82 | learning |

Vehicle per token (unhedged LP vs LP + SOL short; switches once each has >= 3 decisions):

- SOL: LP + SOL short 2x avg -0.16%, LP (unhedged) 11x avg +0.44% (learning)
- ANT: LP (unhedged) 47x avg +0.47% (learning)
- ZEC: LP (unhedged) 16x avg -0.93% (learning)
- MET: LP (unhedged) 2x avg -0.58%, LP + SOL short 1x avg +2.40% (learning)
- HYPE: LP (unhedged) 6x avg -0.34% (learning)
- SPCX: LP (unhedged) 4x avg -0.32%, LP + SOL short 5x avg -0.38% -> use LP (unhedged)
- MU: LP (unhedged) 3x avg -0.06% (learning)
- cbBTC: LP (unhedged) 2x avg -0.11% (learning)
- JUP: LP + SOL short 3x avg -0.11% (learning)
- NVDA: LP (unhedged) 5x avg -0.28% (learning)
- PUMP: LP + SOL short 1x avg -0.41% (learning)
- BRK.Bx: LP (unhedged) 3x avg +1.11%, LP + SOL short 1x avg +0.57% (learning)

Return by time held: 2-8h 50x avg +0.00%, <2h 60x avg -0.21%, >8h 57x avg +0.42%

## Short-term lessons (kind x market cap x news freshness; the live trader acts on these)

| Bucket | n | avg $ | won | coins | days | $ | verdict |
|---|---|---|---|---|---|---|---|
| nio|None|older | 15 | +2.45 | 53% | 1 | 7 | +36.68 | learning |
| narrative|small ($100k-1M)|older | 8 | +2.10 | 62% | 6 | 4 | +16.81 | favour |
| narrative|small ($100k-1M)|fresh | 2 | +8.12 | 50% | 2 | 2 | +16.25 | learning |
| narrative|micro (<$100k)|older | 3 | +0.92 | 67% | 3 | 3 | +2.76 | learning |
| lowcap|small ($100k-1M)|fresh | 10 | +0.26 | 50% | 7 | 6 | +2.55 | learning |
| fast|None|older | 3 | +0.32 | 67% | 3 | 2 | +0.97 | learning |
| second wave|small ($100k-1M)|fresh | 2 | -1.08 | 50% | 1 | 2 | -2.17 | learning |
| narrative|large (>$10M)|older | 1 | -2.71 | 0% | 1 | 1 | -2.71 | learning |
| second wave|micro (<$100k)|fresh | 2 | -1.44 | 50% | 1 | 2 | -2.89 | learning |
| narrative|mid ($1-10M)|fresh | 4 | -1.54 | 50% | 2 | 4 | -6.15 | learning |
| narrative|micro (<$100k)|fresh | 1 | -7.39 | 0% | 1 | 1 | -7.39 | learning |
| second wave|mid ($1-10M)|older | 1 | -8.12 | 0% | 1 | 1 | -8.12 | learning |
| viral|small ($100k-1M)|fresh | 1 | -10.14 | 0% | 1 | 1 | -10.14 | learning |
| second wave|micro (<$100k)|older | 1 | -10.99 | 0% | 1 | 1 | -10.99 | learning |
| narrative|None|older | 5 | -2.66 | 20% | 5 | 2 | -13.31 | learning |
| top story|small ($100k-1M)|older | 1 | -17.42 | 0% | 1 | 1 | -17.42 | learning |
| top story|micro (<$100k)|older | 2 | -9.09 | 0% | 1 | 2 | -18.18 | learning |
| viral|micro (<$100k)|fresh | 3 | -8.95 | 0% | 3 | 2 | -26.85 | learning |
| top story|mid ($1-10M)|older | 2 | -13.72 | 0% | 2 | 1 | -27.45 | learning |
| fast|mid ($1-10M)|fresh | 7 | -4.32 | 29% | 4 | 5 | -30.21 | learning |
| trend watch|small ($100k-1M)|older | 10 | -4.38 | 30% | 9 | 3 | -43.79 | avoid |
| trend watch|micro (<$100k)|older | 49 | -1.25 | 35% | 40 | 7 | -61.03 | avoid |

## Short-term lessons by coin age at the buy

| Coin age | n | avg $ | won | $ | verdict |
|---|---|---|---|---|---|
| 6-24h | 9 | -8.28 | 11% | -74.48 | avoid |
| 1-7 days | 37 | -0.86 | 35% | -31.69 | learning |
| over 30 days (old coin) | 40 | +0.35 | 50% | +14.14 | learning |
| 1-6h | 9 | -4.94 | 22% | -44.45 | avoid |
| 7-30 days | 10 | -4.72 | 30% | -47.21 | avoid |
| under 1h | 2 | -11.72 | 0% | -23.44 | learning |

## Short-term lessons by narrative (owner 12-08: which stories bring the most profit)

| Narrative | real trades | won | real $ | verdict | practice trades | practice avg | practice won |
|---|---|---|---|---|---|---|---|
| AI / tech | 34 | 44% | +45.99 | learning | 70 | -10.6% | 31% |
| NIO (SOL falling) | 15 | 53% | +36.68 | learning | 1 | +44.0% | 100% |
| games / film / music | 3 | 67% | +1.85 | learning | 4 | -26.7% | 25% |
| animals | 1 | 0% | -2.67 | learning | 2 | +30.9% | 100% |
| no topic | 9 | 33% | -25.50 | avoid | 132 | -6.3% | 33% |
| viral X post | 13 | 38% | -31.26 | learning | 352 | -9.7% | 35% |
| news about the coin | 12 | 33% | -41.09 | avoid | 7 | -24.9% | 14% |
| calendar / holiday | 4 | 0% | -54.93 | learning | 8 | -21.7% | 12% |
| other | 31 | 35% | -60.15 | learning | 48 | +0.6% | 33% |
| crypto / finance | 11 | 18% | -81.70 | learning | 24 | +21.5% | 38% |

| Story size at the buy | real trades | won | real $ | verdict | practice trades | practice avg |
|---|---|---|---|---|---|---|
| top 3 story | 6 | 0% | -80.86 | learning | 34 | -10.2% |
| story #4-10 | 41 | 39% | +7.31 | learning | 49 | -8.1% |
| story #11+ | 7 | 29% | -31.33 | learning | 18 | -15.8% |

## Viral watch lessons (386 outcomes: real viral buys + every viral find shadow-traded under the viral rule)

| Condition | Value | n | avg return | won | verdict |
|---|---|---|---|---|---|
| views | 1-5M | 151 | -15.2% | 23% | avoid |
| views | 5M+ | 67 | -11.6% | 31% | avoid |
| views | under 1M (likes only) | 168 | -8.9% | 38% | learning |
| post age | 6-24h | 56 | -18.3% | 32% | avoid |
| post age | over 24h | 236 | -11.2% | 30% | avoid |
| post age | under 6h | 23 | -27.8% | 17% | avoid |
| post age | unknown | 71 | -3.7% | 39% | learning |
| coin 1h move | +30-100% | 52 | -12.8% | 29% | avoid |
| coin 1h move | over +100% | 117 | -21.9% | 28% | avoid |
| coin 1h move | under +30% | 217 | -6.2% | 33% | avoid |
| market cap | large (>$10M) | 8 | -15.4% | 38% | learning |
| market cap | micro (<$100k) | 265 | -14.8% | 28% | avoid |
| market cap | mid ($1-10M) | 12 | -7.1% | 33% | avoid |
| market cap | small ($100k-1M) | 30 | -6.0% | 37% | learning |
| market cap | unknown | 71 | -3.7% | 39% | learning |
| creator wallet | mass launcher (> 50 launches) | 153 | -10.5% | 29% | avoid |
| creator wallet | normal | 233 | -12.7% | 33% | avoid |
| momentum at signal | dipping | 86 | -10.6% | 26% | avoid |
| momentum at signal | rising | 300 | -12.2% | 33% | avoid |
| coin age | 1-6h | 20 | -25.7% | 25% | avoid |
| coin age | 1-7 days | 37 | -2.4% | 41% | learning |
| coin age | 6-24h | 20 | -0.9% | 30% | avoid |
| coin age | 7-30 days | 38 | -8.4% | 32% | avoid |
| coin age | over 30 days (old coin) | 94 | -8.9% | 32% | avoid |
| coin age | under 1h | 93 | -25.1% | 24% | avoid |
| coin age | unknown | 84 | -5.5% | 36% | learning |

A decision kind needs several winning days across different stories before it gets more money (evidence first).
