# Decision journal (updated 12-10 06:51 UTC)

What made and lost money, so we keep doing what pays consistently (owner 12-02). Paper books; $ net of costs.

## Today (2026-12-10): $ per book

| Book | $ today |
|---|---|
| experiment trend_lp | +8.10 |
| short-term (closed trades) | +8.07 |
| experiment unhedged_multi | +5.00 |
| operator (all) | +2.67 |
| experiment spread3 | -0.31 |
| carry book | -3.18 |
| experiment fast_switch | -3.20 |
| operator attention (5 min) | -7.24 |
| fast farm (5 min) | -10.50 |
| experiment unhedged_park | -14.03 |
| experiment unhedged | -14.46 |

## Today's closed decisions, best first

- +14.91  experiment fast_switch: ANT-USDC LP + hedge held 47.0h, fees +19.74 (exit: switched to SKHY-USDC)
- +10.46  fast farm (5 min): SPCX-SOL LP + SOL short held 18.4h, fees +1.91 (exit: trading fading (last hour 32% of the 24h pace))
- +10.30  short-term: NIO (nio) (exit: time limit 12h)
- +7.97  operator attention (5 min): SPCX-SOL LP + SOL short held 18.4h, fees +1.34 (exit: trading fading (last hour 32% of the 24h pace))
- +1.05  operator hedged: ANT-USDC LP + hedge held 59.0h, fees +1.28 (exit: switched to SKHY-USDC)
- -0.52  experiment spread3: ANT-SOL LP + hedge held 14.0h, fees +1.02 (exit: switched to SKHY-USDC)
- -2.23  short-term: FOLD (narrative) (exit: viral-only link: bought through the narrative scan on a 10-day-old viral X post while the viral watch is in shadow mode (bug, audit 12-10 01:38))
- -13.97  experiment unhedged_park: MU-USDC LP (unhedged) held 6.0h, fees +1.79 (exit: switched to SKHY-USDC)
- -14.39  experiment unhedged: MU-USDC LP (unhedged) held 6.0h, fees +1.85 (exit: switched to SKHY-USDC)

## Open now (unrealized, best first)

- +13.24  operator trades: zone short SOL
- +9.39  experiment spread3: ANT-USDC for 64.9h, fees so far +10.38
- +8.10  experiment trend_lp: SKHY-USDC for 5.9h, fees so far +1.38
- +2.35  experiment unhedged_multi: SKHY-USDC for 5.9h, fees so far +0.40
- +2.13  experiment unhedged_multi: ZEC-USDC for 5.9h, fees so far +0.22
- +0.78  experiment unhedged_multi: MU-USDC for 5.9h, fees so far +0.33
- -0.01  operator hedged: MU-USDC for 8.9h, fees so far +0.07
- -0.04  operator hedged: SKHY-USDC for 5.9h, fees so far +0.05
- -0.10  experiment spread3: MU-USDC for 8.9h, fees so far +0.57
- -0.26  experiment unhedged_multi: NVDA-USDC for 5.9h, fees so far +0.07
- -0.30  experiment spread3: SKHY-USDC for 5.9h, fees so far +0.36
- -0.92  experiment fast_switch: SKHY-USDC for 5.9h, fees so far +1.10
- -1.54  experiment unhedged_park: SKHY-USDC for 1.9h, fees so far +0.03
- -1.58  experiment unhedged: SKHY-USDC for 1.9h, fees so far +0.03
- -3.16  operator attention (5 min): SKHY-USDC for 3.1h, fees so far +0.28
- -4.51  fast farm (5 min): SKHY-USDC for 3.1h, fees so far +0.40

## Consistency by book (all days so far)

| Book | days | total $ | avg $/day | days up | worst day |
|---|---|---|---|---|---|
| experiment unhedged | 9 | +75.62 | +8.40 | 3/9 | -14.46 |
| experiment unhedged_multi | 3 | +18.75 | +6.25 | 3/3 | +1.61 |
| experiment unhedged_park | 9 | +46.78 | +5.20 | 4/9 | -40.43 |
| experiment trend_lp | 9 | +42.85 | +4.76 | 6/9 | -14.50 |
| carry book | 9 | +34.35 | +3.82 | 6/9 | -11.16 |
| experiment fast_switch | 9 | +33.48 | +3.72 | 5/9 | -12.92 |
| experiment spread3 | 9 | +19.39 | +2.15 | 6/9 | -6.64 |
| operator attention (5 min) | 9 | -32.03 | -3.56 | 5/9 | -45.03 |
| fast farm (5 min) | 9 | -80.61 | -8.96 | 2/9 | -72.90 |
| operator (all) | 9 | -91.35 | -10.15 | 3/9 | -39.27 |
| short-term (closed trades) | 10 | -204.71 | -20.47 | 4/10 | -136.29 |

## Which kinds of decision pay (all closed decisions)

| Decision | n | won | total $ | avg $ |
|---|---|---|---|---|
| short-term: (trend watch), exit 'trailing stop +135%' | 1 | 1/1 | +88.15 | +88.15 |
| experiment trend_lp: LP (unhedged), exit 'fees fading' | 9 | 4/9 | +59.99 | +6.67 |
| experiment fast_switch: LP + hedge, exit 'switched' | 15 | 5/15 | +36.36 | +2.42 |
| short-term: (trend watch), exit 'trailing stop +41%' | 1 | 1/1 | +34.55 | +34.55 |
| experiment unhedged: LP (unhedged), exit 'took profit +3.1%' | 1 | 1/1 | +29.58 | +29.58 |
| experiment unhedged_park: LP (unhedged), exit 'took profit +3.1%' | 1 | 1/1 | +28.70 | +28.70 |
| experiment unhedged: LP (unhedged), exit 'switched' | 5 | 4/5 | +27.20 | +5.44 |
| short-term: (trend watch), exit 'trailing stop +15%' | 3 | 3/3 | +21.78 | +7.26 |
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
| short-term: (nio), exit 'trailing stop +23%' | 1 | 1/1 | +12.54 | +12.54 |
| experiment spread3: LP + hedge, exit 'switched' | 30 | 7/30 | +12.35 | +0.41 |
| short-term: (trend watch), exit 'trailing stop +35%' | 1 | 1/1 | +11.99 | +11.99 |
| short-term: (trend watch), exit 'trailing stop +13%' | 2 | 2/2 | +11.44 | +5.72 |

## Lessons the long-term books act on (tracker_data/lessons.json)

174 LP decisions so far. Entry conditions = the pool's trading pace when we entered (spike >= 1.5x its 24h pace,
fading < 0.67x) and whether its story was in today's topics. 'avoid' blocks those entries; it needs >= 6 decisions, 2 pools, 2 days.

| Entry conditions | n | avg return | won | pools | days | $ | verdict |
|---|---|---|---|---|---|---|---|
| fading|story | 36 | +0.65% | 36% | 8 | 9 | +194.98 | learning |
| spike|no story | 10 | -0.06% | 30% | 7 | 6 | -13.36 | avoid |
| fading|no story | 38 | -0.11% | 21% | 11 | 8 | -13.93 | avoid |
| steady|no story | 18 | -0.09% | 28% | 7 | 6 | -40.18 | avoid |
| spike|story | 29 | -0.23% | 21% | 8 | 7 | -47.03 | avoid |
| steady|story | 27 | -0.21% | 48% | 10 | 8 | -52.39 | learning |

Vehicle per token (unhedged LP vs LP + SOL short; switches once each has >= 3 decisions):

- SOL: LP + SOL short 2x avg -0.16%, LP (unhedged) 11x avg +0.44% (learning)
- ANT: LP (unhedged) 47x avg +0.47% (learning)
- ZEC: LP (unhedged) 16x avg -0.93% (learning)
- MU: LP (unhedged) 5x avg -0.56% (learning)
- MET: LP (unhedged) 2x avg -0.58%, LP + SOL short 1x avg +2.40% (learning)
- HYPE: LP (unhedged) 6x avg -0.34% (learning)
- SPCX: LP (unhedged) 4x avg -0.32%, LP + SOL short 7x avg +0.07% -> use LP + SOL short
- cbBTC: LP (unhedged) 2x avg -0.11% (learning)
- JUP: LP + SOL short 3x avg -0.11% (learning)
- NVDA: LP (unhedged) 5x avg -0.28% (learning)
- PUMP: LP + SOL short 1x avg -0.41% (learning)
- BRK.Bx: LP (unhedged) 3x avg +1.11%, LP + SOL short 1x avg +0.57% (learning)

Return by time held: 2-8h 52x avg -0.05%, <2h 60x avg -0.21%, >8h 62x avg +0.49%

## Short-term lessons (kind x market cap x news freshness; the live trader acts on these)

| Bucket | n | avg $ | won | coins | days | $ | verdict |
|---|---|---|---|---|---|---|---|
| nio|None|older | 16 | +2.94 | 56% | 1 | 8 | +46.98 | learning |
| narrative|small ($100k-1M)|older | 8 | +2.10 | 62% | 6 | 4 | +16.81 | favour |
| narrative|small ($100k-1M)|fresh | 3 | +4.67 | 33% | 3 | 3 | +14.02 | learning |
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
| 7-30 days | 11 | -4.49 | 27% | -49.44 | avoid |
| under 1h | 2 | -11.72 | 0% | -23.44 | learning |

## Short-term lessons by narrative (owner 12-08: which stories bring the most profit)

| Narrative | real trades | won | real $ | verdict | practice trades | practice avg | practice won |
|---|---|---|---|---|---|---|---|
| NIO (SOL falling) | 16 | 56% | +46.98 | learning | 1 | +44.0% | 100% |
| AI / tech | 34 | 44% | +45.99 | learning | 71 | -10.8% | 31% |
| games / film / music | 3 | 67% | +1.85 | learning | 4 | -26.7% | 25% |
| animals | 1 | 0% | -2.67 | learning | 2 | +30.9% | 100% |
| no topic | 9 | 33% | -25.50 | avoid | 137 | -6.2% | 33% |
| viral X post | 13 | 38% | -31.26 | learning | 356 | -9.7% | 35% |
| news about the coin | 12 | 33% | -41.09 | avoid | 8 | -25.0% | 12% |
| calendar / holiday | 4 | 0% | -54.93 | learning | 9 | -22.3% | 11% |
| other | 32 | 34% | -62.38 | avoid | 51 | -2.7% | 31% |
| crypto / finance | 11 | 18% | -81.70 | learning | 24 | +21.5% | 38% |

| Story size at the buy | real trades | won | real $ | verdict | practice trades | practice avg |
|---|---|---|---|---|---|---|
| top 3 story | 6 | 0% | -80.86 | learning | 35 | -12.7% |
| story #4-10 | 41 | 39% | +7.31 | learning | 51 | -9.1% |
| story #11+ | 7 | 29% | -31.33 | learning | 18 | -15.8% |

## Viral watch lessons (394 outcomes: real viral buys + every viral find shadow-traded under the viral rule)

| Condition | Value | n | avg return | won | verdict |
|---|---|---|---|---|---|
| views | 1-5M | 153 | -15.1% | 24% | avoid |
| views | 5M+ | 69 | -11.1% | 32% | avoid |
| views | under 1M (likes only) | 172 | -9.6% | 37% | learning |
| post age | 6-24h | 57 | -18.4% | 32% | avoid |
| post age | over 24h | 240 | -11.0% | 30% | avoid |
| post age | under 6h | 23 | -27.8% | 17% | avoid |
| post age | unknown | 74 | -5.3% | 38% | learning |
| coin 1h move | +30-100% | 52 | -12.8% | 29% | avoid |
| coin 1h move | over +100% | 121 | -22.3% | 28% | avoid |
| coin 1h move | under +30% | 221 | -6.2% | 33% | avoid |
| market cap | large (>$10M) | 8 | -15.4% | 38% | learning |
| market cap | micro (<$100k) | 269 | -14.8% | 28% | avoid |
| market cap | mid ($1-10M) | 12 | -7.1% | 33% | avoid |
| market cap | small ($100k-1M) | 31 | -5.0% | 39% | learning |
| market cap | unknown | 74 | -5.3% | 38% | learning |
| creator wallet | mass launcher (> 50 launches) | 156 | -10.5% | 29% | avoid |
| creator wallet | normal | 238 | -13.0% | 32% | avoid |
| momentum at signal | dipping | 86 | -10.6% | 26% | avoid |
| momentum at signal | rising | 308 | -12.4% | 32% | avoid |
| coin age | 1-6h | 20 | -25.7% | 25% | avoid |
| coin age | 1-7 days | 38 | -3.0% | 39% | learning |
| coin age | 6-24h | 20 | -0.9% | 30% | avoid |
| coin age | 7-30 days | 40 | -7.7% | 33% | avoid |
| coin age | over 30 days (old coin) | 95 | -8.7% | 33% | avoid |
| coin age | under 1h | 94 | -25.1% | 23% | avoid |
| coin age | unknown | 87 | -6.8% | 34% | avoid |

A decision kind needs several winning days across different stories before it gets more money (evidence first).
