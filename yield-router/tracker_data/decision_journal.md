# Decision journal (updated 12-08 12:39 UTC)

What made and lost money, so we keep doing what pays consistently (owner 12-02). Paper books; $ net of costs.

## Today (2026-12-08): $ per book

| Book | $ today |
|---|---|
| experiment unhedged_park | +12.57 |
| experiment unhedged | +11.03 |
| fast farm (5 min) | +6.93 |
| operator attention (5 min) | +4.86 |
| carry book | +4.48 |
| short-term (closed trades) | +2.92 |
| experiment trend_lp | +0.48 |
| experiment spread3 | -0.33 |
| operator (all) | -3.29 |
| experiment fast_switch | -4.87 |

## Today's closed decisions, best first

- +11.99  short-term: VAULT (trend watch) (exit: trailing stop +35%)
- +7.60  experiment unhedged: ANT-USDC LP (unhedged) held 1.0h, fees +0.15 (exit: switched to ANT-USDC)
- +7.33  experiment unhedged_park: ANT-USDC LP (unhedged) held 1.0h, fees +0.15 (exit: switched to ANT-USDC)
- +2.79  fast farm (5 min): MU-USDC LP (unhedged) held 2.1h, fees +0.06 (exit: pays under 3x lending)
- +1.96  operator attention (5 min): MU-USDC LP (unhedged) held 2.1h, fees +0.04 (exit: pays under 3x lending)
- +0.46  experiment trend_lp: SOL-USDC LP (unhedged) held 6.0h, fees +1.07 (exit: day profit lock (day +$1.99 vs best +$5.89))
- +0.09  experiment fast_switch: ANT-USDC LP + hedge held 10.0h, fees +4.69 (exit: switched to ANT-USDC)
- -0.16  operator hedged: ANT-USDC LP + hedge held 5.0h, fees +0.02 (exit: switched to ZEC-USDC)
- -0.17  operator hedged: ZEC-USDC LP + hedge held 3.0h, fees +0.01 (exit: switched to SOL-USDC)
- -1.27  experiment spread3: SOL-HYPE LP + hedge held 6.0h, fees +0.20 (exit: switched to ZEC-USDC)
- -1.29  experiment spread3: ANT-USDC LP + hedge held 7.0h, fees +0.21 (exit: switched to SOL-USDC)
- -1.80  operator attention (5 min): SPCX-SOL LP + SOL short held 1.7h, fees +0.08 (exit: trading fading (last hour 27% of the 24h pace))
- -2.91  fast farm (5 min): SPCX-SOL LP + SOL short held 1.7h, fees +0.11 (exit: trading fading (last hour 27% of the 24h pace))
- -4.37  experiment fast_switch: ANT-USDC LP + hedge held 1.0h, fees +0.12 (exit: switched to ANT-USDC)
- -9.07  short-term: UEI (trend watch) (exit: stop-loss -20%)
- -13.80  experiment unhedged_park: ANT-USDC LP (unhedged) held 10.0h, fees +5.96 (exit: switched to ANT-USDC)

## Open now (unrealized, best first)

- +15.09  operator trades: zone short SOL
- +4.15  experiment spread3: ANT-USDC for 22.7h, fees so far +4.83
- +3.43  experiment unhedged: ANT-USDC for 10.7h, fees so far +4.93
- +3.31  experiment unhedged_park: ANT-USDC for 10.7h, fees so far +4.76
- +1.76  experiment fast_switch: ANT-USDC for 10.7h, fees so far +3.75
- +0.53  operator hedged: ANT-USDC for 22.7h, fees so far +0.61
- -0.05  operator hedged: SOL-USDC for 5.7h, fees so far +0.03
- -0.14  experiment spread3: ZEC-USDC for 10.7h, fees so far +0.53
- -0.38  experiment spread3: SOL-USDC for 6.7h, fees so far +0.28

## Consistency by book (all days so far)

| Book | days | total $ | avg $/day | days up | worst day |
|---|---|---|---|---|---|
| experiment unhedged | 7 | +75.44 | +10.78 | 3/7 | -12.94 |
| experiment unhedged_park | 7 | +40.09 | +5.73 | 3/7 | -40.43 |
| carry book | 7 | +22.98 | +3.28 | 5/7 | -11.16 |
| experiment fast_switch | 7 | +21.27 | +3.04 | 3/7 | -12.92 |
| experiment trend_lp | 7 | +19.77 | +2.82 | 4/7 | -14.50 |
| experiment spread3 | 7 | +18.57 | +2.65 | 5/7 | -6.64 |
| operator attention (5 min) | 7 | -25.48 | -3.64 | 4/7 | -45.03 |
| fast farm (5 min) | 7 | -69.87 | -9.98 | 2/7 | -72.90 |
| short-term (closed trades) | 8 | -101.57 | -12.70 | 4/8 | -136.29 |
| operator (all) | 7 | -89.56 | -12.79 | 2/7 | -39.27 |

## Which kinds of decision pay (all closed decisions)

| Decision | n | won | total $ | avg $ |
|---|---|---|---|---|
| short-term: (trend watch), exit 'trailing stop +135%' | 1 | 1/1 | +88.15 | +88.15 |
| experiment trend_lp: LP (unhedged), exit 'fees fading' | 7 | 4/7 | +68.53 | +9.79 |
| experiment unhedged: LP (unhedged), exit 'switched' | 4 | 4/4 | +41.59 | +10.40 |
| short-term: (trend watch), exit 'trailing stop +41%' | 1 | 1/1 | +34.55 | +34.55 |
| short-term: (trend watch), exit 'trailing stop +15%' | 3 | 3/3 | +21.78 | +7.26 |
| experiment fast_switch: LP + hedge, exit 'switched' | 14 | 4/14 | +21.45 | +1.53 |
| short-term: (lowcap), exit 'trailing stop +47%' | 1 | 1/1 | +21.14 | +21.14 |
| experiment unhedged_park: LP (unhedged), exit 'day profit lock' | 2 | 1/2 | +20.05 | +10.02 |
| short-term: (narrative), exit 'trailing stop +102%' | 1 | 1/1 | +19.53 | +19.53 |
| short-term: (trend watch), exit 'trailing stop +58%' | 1 | 1/1 | +19.09 | +19.09 |
| short-term: (trend watch), exit 'trailing stop +57%' | 1 | 1/1 | +17.47 | +17.47 |
| experiment unhedged: LP (unhedged), exit 'closed' | 1 | 1/1 | +17.32 | +17.32 |
| short-term: (trend watch), exit 'trailing stop +17%' | 1 | 1/1 | +16.90 | +16.90 |
| experiment spread3: LP + hedge, exit 'switched' | 24 | 7/24 | +16.88 | +0.70 |
| operator attention: LP + SOL short, exit 'day profit lock' | 1 | 1/1 | +16.43 | +16.43 |
| operator trades: zone short, exit 'target' | 2 | 2/2 | +16.38 | +8.19 |
| short-term: (narrative), exit '+50% second target' | 1 | 1/1 | +16.26 | +16.26 |
| experiment unhedged: LP (unhedged), exit 'day profit lock' | 3 | 1/3 | +15.91 | +5.30 |
| short-term: (nio), exit 'trailing stop +24%' | 1 | 1/1 | +14.97 | +14.97 |
| short-term: (trend watch), exit 'trailing stop +24%' | 1 | 1/1 | +13.52 | +13.52 |
| short-term: (nio), exit 'trailing stop +35%' | 1 | 1/1 | +13.50 | +13.50 |
| short-term: (nio), exit 'trailing stop +20%' | 1 | 1/1 | +12.92 | +12.92 |
| short-term: (nio), exit 'trailing stop +23%' | 1 | 1/1 | +12.54 | +12.54 |
| short-term: (trend watch), exit 'trailing stop +35%' | 1 | 1/1 | +11.99 | +11.99 |
| short-term: (trend watch), exit 'trailing stop +13%' | 2 | 2/2 | +11.44 | +5.72 |

## Lessons the long-term books act on (tracker_data/lessons.json)

135 LP decisions so far. Entry conditions = the pool's trading pace when we entered (spike >= 1.5x its 24h pace,
fading < 0.67x) and whether its story was in today's topics. 'avoid' blocks those entries; it needs >= 6 decisions, 2 pools, 2 days.

| Entry conditions | n | avg return | won | pools | days | $ | verdict |
|---|---|---|---|---|---|---|---|
| fading|story | 22 | +0.89% | 45% | 8 | 7 | +161.40 | learning |
| spike|no story | 10 | -0.06% | 30% | 7 | 6 | -13.36 | avoid |
| steady|no story | 11 | -0.21% | 27% | 5 | 3 | -20.32 | avoid |
| fading|no story | 27 | -0.25% | 19% | 10 | 6 | -32.64 | avoid |
| spike|story | 28 | -0.23% | 21% | 8 | 6 | -45.53 | avoid |
| steady|story | 21 | -0.31% | 48% | 7 | 6 | -61.41 | learning |

Vehicle per token (unhedged LP vs LP + SOL short; switches once each has >= 3 decisions):

- SOL: LP + SOL short 2x avg -0.16%, LP (unhedged) 8x avg +0.29% (learning)
- ANT: LP (unhedged) 34x avg +0.58% (learning)
- ZEC: LP (unhedged) 12x avg -1.05% (learning)
- MET: LP (unhedged) 2x avg -0.58%, LP + SOL short 1x avg +2.40% (learning)
- HYPE: LP (unhedged) 5x avg -0.87% (learning)
- SPCX: LP (unhedged) 2x avg -1.45%, LP + SOL short 5x avg -0.38% (learning)
- MU: LP (unhedged) 3x avg -0.06% (learning)
- cbBTC: LP (unhedged) 2x avg -0.11% (learning)
- JUP: LP + SOL short 3x avg -0.11% (learning)
- NVDA: LP (unhedged) 5x avg -0.28% (learning)
- PUMP: LP + SOL short 1x avg -0.41% (learning)
- BRK.Bx: LP (unhedged) 3x avg +1.11%, LP + SOL short 1x avg +0.57% (learning)

Return by time held: 2-8h 42x avg -0.07%, <2h 53x avg -0.19%, >8h 40x avg +0.51%

## Short-term lessons (kind x market cap x news freshness; the live trader acts on these)

| Bucket | n | avg $ | won | coins | days | $ | verdict |
|---|---|---|---|---|---|---|---|
| nio|None|older | 14 | +3.09 | 57% | 1 | 6 | +43.32 | learning |
| lowcap|small ($100k-1M)|fresh | 8 | +2.61 | 62% | 6 | 4 | +20.87 | favour |
| narrative|small ($100k-1M)|fresh | 1 | +19.53 | 100% | 1 | 1 | +19.53 | learning |
| narrative|small ($100k-1M)|older | 8 | +2.10 | 62% | 6 | 4 | +16.81 | favour |
| trend watch|micro (<$100k)|older | 44 | +0.08 | 39% | 36 | 7 | +3.56 | learning |
| narrative|micro (<$100k)|older | 3 | +0.92 | 67% | 3 | 3 | +2.76 | learning |
| fast|None|older | 3 | +0.32 | 67% | 3 | 2 | +0.97 | learning |
| second wave|small ($100k-1M)|fresh | 2 | -1.08 | 50% | 1 | 2 | -2.17 | learning |
| narrative|large (>$10M)|older | 1 | -2.71 | 0% | 1 | 1 | -2.71 | learning |
| second wave|micro (<$100k)|fresh | 2 | -1.44 | 50% | 1 | 2 | -2.89 | learning |
| narrative|mid ($1-10M)|fresh | 4 | -1.54 | 50% | 2 | 4 | -6.15 | learning |
| second wave|mid ($1-10M)|older | 1 | -8.12 | 0% | 1 | 1 | -8.12 | learning |
| viral|small ($100k-1M)|fresh | 1 | -10.14 | 0% | 1 | 1 | -10.14 | learning |
| narrative|None|older | 5 | -2.66 | 20% | 5 | 2 | -13.31 | learning |
| top story|small ($100k-1M)|older | 1 | -17.42 | 0% | 1 | 1 | -17.42 | learning |
| top story|micro (<$100k)|older | 2 | -9.09 | 0% | 1 | 2 | -18.18 | learning |
| viral|micro (<$100k)|fresh | 3 | -8.95 | 0% | 3 | 2 | -26.85 | learning |
| top story|mid ($1-10M)|older | 2 | -13.72 | 0% | 2 | 1 | -27.45 | learning |
| fast|mid ($1-10M)|fresh | 7 | -4.32 | 29% | 4 | 5 | -30.21 | learning |
| trend watch|small ($100k-1M)|older | 10 | -4.38 | 30% | 9 | 3 | -43.79 | avoid |

## Short-term lessons by coin age at the buy

| Coin age | n | avg $ | won | $ | verdict |
|---|---|---|---|---|---|
| 6-24h | 9 | -8.28 | 11% | -74.48 | avoid |
| 1-7 days | 34 | -0.31 | 38% | -10.51 | learning |
| over 30 days (old coin) | 33 | +2.96 | 61% | +97.53 | favour |
| 1-6h | 9 | -4.94 | 22% | -44.45 | avoid |
| 7-30 days | 10 | -4.72 | 30% | -47.21 | avoid |
| under 1h | 2 | -11.72 | 0% | -23.44 | learning |

## Short-term lessons by narrative (owner 12-08: which stories bring the most profit)

| Narrative | real trades | won | real $ | verdict | practice trades | practice avg | practice won |
|---|---|---|---|---|---|---|---|
| AI / tech | 30 | 50% | +88.25 | learning | 60 | -11.1% | 32% |
| NIO (SOL falling) | 14 | 57% | +43.32 | learning | 1 | +44.0% | 100% |
| games / film / music | 3 | 67% | +1.85 | learning | 4 | -26.7% | 25% |
| news about the coin | 9 | 44% | -2.07 | learning | 5 | -34.3% | 0% |
| animals | 1 | 0% | -2.67 | learning | 2 | +30.9% | 100% |
| viral X post | 12 | 42% | -20.27 | learning | 231 | -12.3% | 34% |
| no topic | 9 | 33% | -25.50 | avoid | 96 | -5.9% | 39% |
| other | 29 | 38% | -47.85 | learning | 39 | +2.0% | 33% |
| calendar / holiday | 4 | 0% | -54.93 | learning | 5 | -26.4% | 0% |
| crypto / finance | 11 | 18% | -81.70 | learning | 20 | +25.2% | 35% |

| Story size at the buy | real trades | won | real $ | verdict | practice trades | practice avg |
|---|---|---|---|---|---|---|
| top 3 story | 6 | 0% | -80.86 | learning | 33 | -9.6% |
| story #4-10 | 39 | 41% | +32.88 | learning | 33 | -13.8% |
| story #11+ | 7 | 29% | -31.33 | learning | 12 | -11.2% |

## Viral watch lessons (278 outcomes: real viral buys + every viral find shadow-traded under the viral rule)

| Condition | Value | n | avg return | won | verdict |
|---|---|---|---|---|---|
| views | 1-5M | 111 | -18.0% | 22% | avoid |
| views | 5M+ | 46 | -11.3% | 33% | avoid |
| views | under 1M (likes only) | 121 | -11.3% | 36% | learning |
| post age | 6-24h | 37 | -19.0% | 35% | learning |
| post age | over 24h | 180 | -12.8% | 28% | avoid |
| post age | under 6h | 13 | -39.5% | 8% | avoid |
| post age | unknown | 48 | -7.6% | 35% | learning |
| coin 1h move | +30-100% | 40 | -12.8% | 28% | avoid |
| coin 1h move | over +100% | 77 | -26.9% | 25% | avoid |
| coin 1h move | under +30% | 161 | -8.1% | 32% | avoid |
| market cap | large (>$10M) | 4 | -6.1% | 25% | learning |
| market cap | micro (<$100k) | 195 | -16.9% | 27% | avoid |
| market cap | mid ($1-10M) | 8 | -8.3% | 38% | learning |
| market cap | small ($100k-1M) | 23 | -5.8% | 39% | learning |
| market cap | unknown | 48 | -7.6% | 35% | learning |
| creator wallet | mass launcher (> 50 launches) | 119 | -10.8% | 28% | avoid |
| creator wallet | normal | 159 | -16.3% | 31% | avoid |
| momentum at signal | dipping | 56 | -11.7% | 25% | avoid |
| momentum at signal | rising | 222 | -14.5% | 31% | avoid |
| coin age | 1-6h | 12 | -42.2% | 8% | avoid |
| coin age | 1-7 days | 33 | -3.2% | 39% | learning |
| coin age | 6-24h | 19 | -0.1% | 32% | avoid |
| coin age | 7-30 days | 28 | -6.8% | 32% | avoid |
| coin age | over 30 days (old coin) | 67 | -11.6% | 30% | avoid |
| coin age | under 1h | 61 | -30.0% | 23% | avoid |
| coin age | unknown | 58 | -8.2% | 33% | avoid |

A decision kind needs several winning days across different stories before it gets more money (evidence first).
