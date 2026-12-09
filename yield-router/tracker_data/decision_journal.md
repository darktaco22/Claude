# Decision journal (updated 12-09 10:35 UTC)

What made and lost money, so we keep doing what pays consistently (owner 12-02). Paper books; $ net of costs.

## Today (2026-12-09): $ per book

| Book | $ today |
|---|---|
| experiment fast_switch | +1.62 |
| carry book | +1.61 |
| experiment spread3 | +1.09 |
| experiment unhedged_park | +0.13 |
| experiment unhedged | -0.04 |
| experiment unhedged_multi | -0.15 |
| operator (all) | -2.38 |
| experiment trend_lp | -8.53 |
| operator attention (5 min) | -13.08 |
| fast farm (5 min) | -19.53 |

## Today's closed decisions, best first

- +2.73  experiment unhedged_multi: ZEC-USDC LP (unhedged) held 11.0h, fees +0.34 (exit: day profit lock (day +$3.12 vs best +$8.05))
- -0.10  experiment unhedged_multi: ANT-USDC LP (unhedged) held 11.0h, fees +4.55 (exit: day profit lock (day +$3.12 vs best +$8.05))
- -0.48  experiment unhedged_multi: SOL-USDC LP (unhedged) held 11.0h, fees +0.38 (exit: day profit lock (day +$3.12 vs best +$8.05))
- -0.55  experiment unhedged_multi: SOL-HYPE LP (unhedged) held 11.0h, fees +0.25 (exit: day profit lock (day +$3.12 vs best +$8.05))
- -1.56  operator attention (5 min): ANT-USDC LP (unhedged) held 0.7h, fees +0.07 (exit: trading fading (last hour 28% of the 24h pace))
- -1.88  operator attention (5 min): ANT-USDC LP (unhedged) held 0.5h, fees +0.03 (exit: trading fading (last hour 26% of the 24h pace))
- -1.96  operator attention (5 min): ANT-USDC LP (unhedged) held 0.1h, fees +0.02 (exit: trading fading (last hour 33% of the 24h pace))
- -2.68  fast farm (5 min): ANT-USDC LP (unhedged) held 0.5h, fees +0.04 (exit: trading fading (last hour 26% of the 24h pace))
- -2.69  fast farm (5 min): ANT-USDC LP (unhedged) held 0.6h, fees +0.09 (exit: trading fading (last hour 27% of the 24h pace))
- -2.80  fast farm (5 min): ANT-USDC LP (unhedged) held 0.1h, fees +0.03 (exit: trading fading (last hour 33% of the 24h pace))
- -6.04  operator attention (5 min): ZEC-USDC LP (unhedged) held 3.6h, fees +0.28 (exit: trading fading (last hour 33% of the 24h pace))
- -7.04  experiment trend_lp: SPCX-SOL LP (unhedged) held 1.0h, fees +0.07 (exit: fees fading (4h rate under half the 24h rate))
- -8.63  fast farm (5 min): ZEC-USDC LP (unhedged) held 3.6h, fees +0.40 (exit: trading fading (last hour 33% of the 24h pace))

## Open now (unrealized, best first)

- +13.98  operator trades: zone short SOL
- +10.88  experiment fast_switch: ANT-USDC for 32.6h, fees so far +13.02
- +7.00  experiment spread3: ANT-USDC for 44.6h, fees so far +7.88
- +0.89  operator hedged: ANT-USDC for 44.6h, fees so far +1.00
- +0.68  experiment unhedged_multi: SOL-HYPE for 2.6h, fees so far +0.04
- +0.23  experiment unhedged_multi: SPCX-SOL for 8.6h, fees so far +0.28
- -0.04  operator hedged: SOL-HYPE for 12.6h, fees so far +0.04
- -0.04  experiment unhedged_park: ANT-USDC for 9.6h, fees so far +1.71
- -0.04  experiment unhedged: ANT-USDC for 9.6h, fees so far +1.76
- -0.29  experiment spread3: SOL-USDC for 12.6h, fees so far +0.38
- -0.30  experiment spread3: SOL-HYPE for 13.6h, fees so far +0.35
- -1.08  experiment unhedged_multi: ZEC-USDC for 2.6h, fees so far +0.09
- -1.52  experiment trend_lp: HYPE-USDC for 0.6h
- -1.65  operator attention (5 min): SPCX-SOL for 1.2h, fees so far +0.04
- -2.75  fast farm (5 min): SPCX-SOL for 1.2h, fees so far +0.06

## Consistency by book (all days so far)

| Book | days | total $ | avg $/day | days up | worst day |
|---|---|---|---|---|---|
| experiment unhedged | 8 | +61.98 | +7.75 | 2/8 | -12.94 |
| experiment unhedged_park | 8 | +33.54 | +4.19 | 4/8 | -40.43 |
| carry book | 8 | +33.19 | +4.15 | 6/8 | -11.16 |
| experiment fast_switch | 8 | +30.38 | +3.80 | 5/8 | -12.92 |
| experiment spread3 | 8 | +18.80 | +2.35 | 6/8 | -6.64 |
| experiment trend_lp | 8 | +11.29 | +1.41 | 4/8 | -14.50 |
| experiment unhedged_multi | 2 | +1.46 | +0.73 | 1/2 | -0.15 |
| operator attention (5 min) | 8 | -38.50 | -4.81 | 4/8 | -45.03 |
| fast farm (5 min) | 8 | -89.32 | -11.17 | 2/8 | -72.90 |
| operator (all) | 8 | -90.56 | -11.32 | 2/8 | -39.27 |
| short-term (closed trades) | 8 | -200.01 | -25.00 | 3/8 | -136.29 |

## Which kinds of decision pay (all closed decisions)

| Decision | n | won | total $ | avg $ |
|---|---|---|---|---|
| short-term: (trend watch), exit 'trailing stop +135%' | 1 | 1/1 | +88.15 | +88.15 |
| experiment trend_lp: LP (unhedged), exit 'fees fading' | 8 | 4/8 | +61.49 | +7.69 |
| experiment unhedged: LP (unhedged), exit 'switched' | 4 | 4/4 | +41.59 | +10.40 |
| short-term: (trend watch), exit 'trailing stop +41%' | 1 | 1/1 | +34.55 | +34.55 |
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
| experiment spread3: LP + hedge, exit 'switched' | 27 | 7/27 | +14.34 | +0.53 |
| short-term: (trend watch), exit 'trailing stop +24%' | 1 | 1/1 | +13.52 | +13.52 |
| short-term: (nio), exit 'trailing stop +35%' | 1 | 1/1 | +13.50 | +13.50 |
| short-term: (nio), exit 'trailing stop +20%' | 1 | 1/1 | +12.92 | +12.92 |
| short-term: (nio), exit 'trailing stop +23%' | 1 | 1/1 | +12.54 | +12.54 |
| short-term: (trend watch), exit 'trailing stop +35%' | 1 | 1/1 | +11.99 | +11.99 |
| short-term: (trend watch), exit 'trailing stop +13%' | 2 | 2/2 | +11.44 | +5.72 |
| short-term: (trend watch), exit 'trailing stop +32%' | 1 | 1/1 | +10.93 | +10.93 |
| experiment trend_lp: LP (unhedged), exit 'closed' | 2 | 1/2 | +10.91 | +5.46 |

## Lessons the long-term books act on (tracker_data/lessons.json)

155 LP decisions so far. Entry conditions = the pool's trading pace when we entered (spike >= 1.5x its 24h pace,
fading < 0.67x) and whether its story was in today's topics. 'avoid' blocks those entries; it needs >= 6 decisions, 2 pools, 2 days.

| Entry conditions | n | avg return | won | pools | days | $ | verdict |
|---|---|---|---|---|---|---|---|
| fading|story | 31 | +0.50% | 32% | 8 | 8 | +136.24 | learning |
| spike|no story | 10 | -0.06% | 30% | 7 | 6 | -13.36 | avoid |
| fading|no story | 33 | -0.22% | 18% | 10 | 7 | -38.92 | avoid |
| steady|no story | 14 | -0.32% | 21% | 6 | 5 | -40.51 | avoid |
| spike|story | 28 | -0.23% | 21% | 8 | 6 | -45.53 | avoid |
| steady|story | 23 | -0.31% | 43% | 8 | 7 | -65.97 | learning |

Vehicle per token (unhedged LP vs LP + SOL short; switches once each has >= 3 decisions):

- SOL: LP + SOL short 2x avg -0.16%, LP (unhedged) 10x avg +0.17% (learning)
- ANT: LP (unhedged) 43x avg +0.37% (learning)
- ZEC: LP (unhedged) 15x avg -0.88% (learning)
- MET: LP (unhedged) 2x avg -0.58%, LP + SOL short 1x avg +2.40% (learning)
- HYPE: LP (unhedged) 5x avg -0.87% (learning)
- SPCX: LP (unhedged) 3x avg -1.20%, LP + SOL short 5x avg -0.38% -> use LP + SOL short
- MU: LP (unhedged) 3x avg -0.06% (learning)
- cbBTC: LP (unhedged) 2x avg -0.11% (learning)
- JUP: LP + SOL short 3x avg -0.11% (learning)
- NVDA: LP (unhedged) 5x avg -0.28% (learning)
- PUMP: LP + SOL short 1x avg -0.41% (learning)
- BRK.Bx: LP (unhedged) 3x avg +1.11%, LP + SOL short 1x avg +0.57% (learning)

Return by time held: 2-8h 46x avg -0.13%, <2h 60x avg -0.21%, >8h 49x avg +0.38%

## Short-term lessons (kind x market cap x news freshness; the live trader acts on these)

| Bucket | n | avg $ | won | coins | days | $ | verdict |
|---|---|---|---|---|---|---|---|
| nio|None|older | 15 | +2.45 | 53% | 1 | 7 | +36.68 | learning |
| narrative|small ($100k-1M)|fresh | 1 | +19.53 | 100% | 1 | 1 | +19.53 | learning |
| narrative|small ($100k-1M)|older | 8 | +2.10 | 62% | 6 | 4 | +16.81 | favour |
| lowcap|small ($100k-1M)|fresh | 9 | +0.52 | 56% | 6 | 5 | +4.65 | favour |
| narrative|micro (<$100k)|older | 3 | +0.92 | 67% | 3 | 3 | +2.76 | learning |
| fast|None|older | 3 | +0.32 | 67% | 3 | 2 | +0.97 | learning |
| second wave|small ($100k-1M)|fresh | 2 | -1.08 | 50% | 1 | 2 | -2.17 | learning |
| narrative|large (>$10M)|older | 1 | -2.71 | 0% | 1 | 1 | -2.71 | learning |
| second wave|micro (<$100k)|fresh | 2 | -1.44 | 50% | 1 | 2 | -2.89 | learning |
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
| trend watch|small ($100k-1M)|older | 10 | -4.38 | 30% | 9 | 3 | -43.79 | avoid |
| trend watch|micro (<$100k)|older | 49 | -1.25 | 35% | 40 | 7 | -61.03 | avoid |

## Short-term lessons by coin age at the buy

| Coin age | n | avg $ | won | $ | verdict |
|---|---|---|---|---|---|
| 6-24h | 9 | -8.28 | 11% | -74.48 | avoid |
| 1-7 days | 36 | -0.79 | 36% | -28.41 | learning |
| over 30 days (old coin) | 38 | +0.62 | 53% | +23.63 | learning |
| 1-6h | 9 | -4.94 | 22% | -44.45 | avoid |
| 7-30 days | 10 | -4.72 | 30% | -47.21 | avoid |
| under 1h | 2 | -11.72 | 0% | -23.44 | learning |

## Short-term lessons by narrative (owner 12-08: which stories bring the most profit)

| Narrative | real trades | won | real $ | verdict | practice trades | practice avg | practice won |
|---|---|---|---|---|---|---|---|
| AI / tech | 32 | 47% | +55.48 | learning | 67 | -10.8% | 31% |
| NIO (SOL falling) | 15 | 53% | +36.68 | learning | 1 | +44.0% | 100% |
| games / film / music | 3 | 67% | +1.85 | learning | 4 | -26.7% | 25% |
| animals | 1 | 0% | -2.67 | learning | 2 | +30.9% | 100% |
| no topic | 9 | 33% | -25.50 | avoid | 115 | -6.3% | 36% |
| viral X post | 13 | 38% | -31.26 | learning | 290 | -9.4% | 37% |
| news about the coin | 12 | 33% | -41.09 | avoid | 6 | -24.1% | 17% |
| calendar / holiday | 4 | 0% | -54.93 | learning | 7 | -21.0% | 14% |
| other | 30 | 37% | -56.87 | learning | 42 | +1.0% | 33% |
| crypto / finance | 11 | 18% | -81.70 | learning | 23 | +22.4% | 35% |

| Story size at the buy | real trades | won | real $ | verdict | practice trades | practice avg |
|---|---|---|---|---|---|---|
| top 3 story | 6 | 0% | -80.86 | learning | 33 | -9.6% |
| story #4-10 | 41 | 39% | +7.31 | learning | 43 | -10.5% |
| story #11+ | 7 | 29% | -31.33 | learning | 15 | -13.6% |

## Viral watch lessons (343 outcomes: real viral buys + every viral find shadow-traded under the viral rule)

| Condition | Value | n | avg return | won | verdict |
|---|---|---|---|---|---|
| views | 1-5M | 133 | -17.5% | 21% | avoid |
| views | 5M+ | 59 | -12.5% | 29% | avoid |
| views | under 1M (likes only) | 151 | -9.8% | 38% | learning |
| post age | 6-24h | 47 | -20.4% | 32% | avoid |
| post age | over 24h | 212 | -12.6% | 28% | avoid |
| post age | under 6h | 19 | -28.4% | 21% | avoid |
| post age | unknown | 65 | -5.9% | 37% | learning |
| coin 1h move | +30-100% | 48 | -11.3% | 31% | avoid |
| coin 1h move | over +100% | 100 | -25.1% | 26% | avoid |
| coin 1h move | under +30% | 195 | -7.6% | 31% | avoid |
| market cap | large (>$10M) | 7 | -17.8% | 29% | learning |
| market cap | micro (<$100k) | 233 | -16.2% | 27% | avoid |
| market cap | mid ($1-10M) | 10 | -6.5% | 40% | learning |
| market cap | small ($100k-1M) | 28 | -6.8% | 36% | learning |
| market cap | unknown | 65 | -5.9% | 37% | learning |
| creator wallet | mass launcher (> 50 launches) | 137 | -10.6% | 28% | avoid |
| creator wallet | normal | 206 | -15.0% | 31% | avoid |
| momentum at signal | dipping | 72 | -10.6% | 24% | avoid |
| momentum at signal | rising | 271 | -13.9% | 31% | avoid |
| coin age | 1-6h | 17 | -38.6% | 12% | avoid |
| coin age | 1-7 days | 36 | -3.9% | 39% | learning |
| coin age | 6-24h | 19 | -0.1% | 32% | avoid |
| coin age | 7-30 days | 35 | -8.8% | 29% | avoid |
| coin age | over 30 days (old coin) | 81 | -9.6% | 31% | avoid |
| coin age | under 1h | 80 | -27.1% | 24% | avoid |
| coin age | unknown | 75 | -6.6% | 35% | avoid |

A decision kind needs several winning days across different stories before it gets more money (evidence first).
