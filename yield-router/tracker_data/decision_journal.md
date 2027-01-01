# Decision journal (updated 01-01 23:23 UTC)

What made and lost money, so we keep doing what pays consistently (owner 12-02). Paper books; $ net of costs.

## Today (2027-01-01): $ per book

| Book | $ today |
|---|---|
| short-term (closed trades) | +24.61 |
| operator (all) | +4.15 |
| experiment fast_switch | +0.12 |
| carry book | +0.11 |
| experiment spread3 | +0.11 |
| operator attention (5 min) | -12.82 |
| experiment trend_lp | -13.61 |
| experiment unhedged_multi | -17.56 |
| experiment unhedged_park | -20.07 |
| experiment unhedged | -25.92 |

## Today's closed decisions, best first

- +22.45  short-term: NIO (nio) (exit: trailing stop +19%)
- +2.16  short-term: NIO (nio) (exit: SOL back at its 4h high ($61.10))
- -2.68  experiment unhedged_multi: ZEC-USDC LP (unhedged) held 19.0h, fees +0.85 (exit: day profit lock (day +$-15.82 vs best +$10.85))
- -4.48  experiment unhedged_multi: ANT-SOL LP (unhedged) held 4.0h, fees +0.11 (exit: day profit lock (day +$-15.82 vs best +$10.85))
- -10.47  experiment unhedged_multi: PUMP-SOL LP (unhedged) held 4.0h, fees +0.11 (exit: day profit lock (day +$-15.82 vs best +$10.85))
- -13.71  experiment trend_lp: PUMP-SOL LP (unhedged) held 4.0h, fees +0.63 (exit: day profit lock (day +$-11.90 vs best +$9.57))

## Open now (unrealized, best first)

- +19.85  operator trades: zone short SOL
- -12.85  operator attention (5 min): JUP-SOL for 12.0h, fees so far +0.27
- -30.50  experiment unhedged_park: ANT-SOL for 32.4h, fees so far +3.25
- -39.41  experiment unhedged: ANT-SOL for 32.4h, fees so far +4.20

## Consistency by book (all days so far)

| Book | days | total $ | avg $/day | days up | worst day |
|---|---|---|---|---|---|
| experiment unhedged_multi | 25 | +168.53 | +6.74 | 16/25 | -22.69 |
| experiment unhedged | 31 | +164.03 | +5.29 | 17/31 | -53.91 |
| experiment trend_lp | 31 | +155.28 | +5.01 | 18/31 | -36.37 |
| experiment fast_switch | 31 | +116.96 | +3.77 | 21/31 | -12.92 |
| carry book | 31 | +76.08 | +2.45 | 22/31 | -11.16 |
| experiment spread3 | 31 | +54.29 | +1.75 | 24/31 | -7.89 |
| operator (all) | 31 | -81.33 | -2.62 | 17/31 | -39.27 |
| experiment unhedged_park | 31 | -81.65 | -2.63 | 12/31 | -49.29 |
| operator attention (5 min) | 29 | -100.67 | -3.47 | 14/29 | -45.03 |
| fast farm (5 min) | 25 | -195.46 | -7.82 | 8/25 | -72.90 |
| short-term (closed trades) | 25 | -212.52 | -8.50 | 13/25 | -136.29 |

## Which kinds of decision pay (all closed decisions)

| Decision | n | won | total $ | avg $ |
|---|---|---|---|---|
| experiment fast_switch: LP + hedge, exit 'switched' | 24 | 8/24 | +130.51 | +5.44 |
| experiment trend_lp: LP (unhedged), exit 'fees fading' | 31 | 14/31 | +112.21 | +3.62 |
| experiment unhedged: LP (unhedged), exit 'took profit +8.8%' | 1 | 1/1 | +88.33 | +88.33 |
| short-term: (trend watch), exit 'trailing stop +135%' | 1 | 1/1 | +88.15 | +88.15 |
| experiment trend_lp: LP (unhedged), exit 'switched' | 20 | 10/20 | +66.72 | +3.34 |
| experiment trend_lp: LP (unhedged), exit 'took profit +5.4%' | 1 | 1/1 | +52.25 | +52.25 |
| short-term: (narrative), exit '+50% second target' | 2 | 2/2 | +47.73 | +23.87 |
| short-term: (trend watch), exit 'stop at entry' | 7 | 7/7 | +47.09 | +6.73 |
| experiment unhedged_multi: LP (unhedged), exit 'day profit lock' | 39 | 16/39 | +45.08 | +1.16 |
| experiment spread3: LP + hedge, exit 'pays under 3x lending' | 17 | 4/17 | +44.98 | +2.65 |
| short-term: (nio), exit 'trailing stop +19%' | 2 | 2/2 | +42.40 | +21.20 |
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

## Lessons the long-term books act on (tracker_data/lessons.json)

456 LP decisions so far. Entry conditions = the pool's trading pace when we entered (spike >= 1.5x its 24h pace,
fading < 0.67x) and whether its story was in today's topics. 'avoid' blocks those entries; it needs >= 6 decisions, 2 pools, 2 days.

| Entry conditions | n | avg return | won | pools | days | $ | verdict |
|---|---|---|---|---|---|---|---|
| fading|story | 94 | +0.66% | 36% | 11 | 25 | +409.58 | learning |
| steady|story | 82 | +0.19% | 52% | 14 | 26 | +116.18 | learning |
| spike|no story | 68 | +0.06% | 38% | 18 | 26 | +93.45 | learning |
| fading|no story | 89 | +0.04% | 28% | 20 | 21 | +12.08 | learning |
| steady|no story | 58 | -0.21% | 33% | 15 | 22 | -156.10 | avoid |
| spike|story | 49 | -0.34% | 29% | 12 | 18 | -167.66 | avoid |

Vehicle per token (unhedged LP vs LP + SOL short; switches once each has >= 3 decisions):

- SOL: LP + SOL short 5x avg -0.52%, LP (unhedged) 31x avg +0.09% -> use LP (unhedged)
- ANT: LP (unhedged) 109x avg +0.77%, LP + SOL short 3x avg -1.94% -> use LP (unhedged)
- ZEC: LP (unhedged) 50x avg -0.41%, LP + SOL short 1x avg -2.86% (learning)
- MU: LP (unhedged) 14x avg -0.88% (learning)
- SKHY: LP (unhedged) 14x avg -0.72% (learning)
- WBTC: LP (unhedged) 9x avg -0.28%, LP + SOL short 1x avg -1.58% (learning)
- HYPE: LP (unhedged) 22x avg +0.07%, LP + SOL short 1x avg -0.56% (learning)
- cbBTC: LP (unhedged) 12x avg -0.39%, LP + SOL short 2x avg +0.15% (learning)
- MET: LP (unhedged) 8x avg +0.09%, LP + SOL short 5x avg +0.49% -> use LP + SOL short
- SPCX: LP (unhedged) 7x avg -0.36%, LP + SOL short 7x avg +0.07% -> use LP + SOL short
- NVDA: LP (unhedged) 12x avg +0.31% (learning)
- PUMP: LP (unhedged) 7x avg -0.27%, LP + SOL short 4x avg -0.53% -> use LP (unhedged)
- JUP: LP + SOL short 6x avg +0.22% (learning)
- BRK.Bx: LP (unhedged) 3x avg +1.11%, LP + SOL short 1x avg +0.57% (learning)

Return by time held: 2-8h 148x avg -0.27%, <2h 82x avg -0.30%, >8h 226x avg +0.58%

## Short-term lessons (kind x market cap x news freshness; the live trader acts on these)

| Bucket | n | avg $ | won | coins | days | $ | verdict |
|---|---|---|---|---|---|---|---|
| nio|None|older | 37 | +2.70 | 59% | 1 | 21 | +99.91 | learning |
| narrative|micro (<$100k)|fresh | 2 | +12.04 | 50% | 2 | 2 | +24.08 | learning |
| narrative|small ($100k-1M)|older | 8 | +2.10 | 62% | 6 | 4 | +16.81 | favour |
| narrative|micro (<$100k)|older | 3 | +0.92 | 67% | 3 | 3 | +2.76 | learning |
| fast|None|older | 3 | +0.32 | 67% | 3 | 2 | +0.97 | learning |
| fast|mid ($1-10M)|older | 1 | -1.61 | 0% | 1 | 1 | -1.61 | learning |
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
| over 30 days (old coin) | 50 | +0.39 | 46% | +19.46 | learning |
| 1-6h | 20 | -2.52 | 40% | -50.36 | learning |
| 7-30 days | 13 | -5.75 | 23% | -74.69 | avoid |
| under 1h | 2 | -11.72 | 0% | -23.44 | learning |

## Short-term lessons by narrative (owner 12-08: which stories bring the most profit)

| Narrative | real trades | won | real $ | verdict | practice trades | practice avg | practice won |
|---|---|---|---|---|---|---|---|
| NIO (SOL falling) | 37 | 59% | +99.91 | learning | 5 | +22.4% | 100% |
| AI / tech | 49 | 41% | +44.62 | learning | 562 | -5.6% | 37% |
| games / film / music | 3 | 67% | +1.85 | learning | 37 | -10.8% | 24% |
| animals | 1 | 0% | -2.67 | learning | 6 | +2.5% | 50% |
| no topic | 9 | 33% | -25.50 | avoid | 605 | -4.5% | 35% |
| viral X post | 13 | 38% | -31.26 | learning | 1495 | -9.2% | 33% |
| news about the coin | 13 | 31% | -53.96 | avoid | 128 | -9.6% | 31% |
| calendar / holiday | 4 | 0% | -54.93 | learning | 133 | -10.6% | 30% |
| other | 48 | 38% | -92.14 | learning | 766 | -7.7% | 33% |
| crypto / finance | 14 | 21% | -98.44 | learning | 212 | -4.2% | 34% |

| Story size at the buy | real trades | won | real $ | verdict | practice trades | practice avg |
|---|---|---|---|---|---|---|
| top 3 story | 6 | 0% | -80.86 | learning | 59 | -7.6% |
| story #4-10 | 65 | 40% | -40.82 | learning | 409 | -12.4% |
| story #11+ | 8 | 38% | -19.93 | learning | 39 | -13.0% |

## Viral watch lessons (1474 outcomes: real viral buys + every viral find shadow-traded under the viral rule)

| Condition | Value | n | avg return | won | verdict |
|---|---|---|---|---|---|
| views | 1-5M | 503 | -18.2% | 21% | avoid |
| views | 5M+ | 282 | -12.0% | 28% | avoid |
| views | under 1M (likes only) | 689 | -13.4% | 29% | avoid |
| post age | 6-24h | 215 | -19.2% | 28% | avoid |
| post age | over 24h | 841 | -14.9% | 25% | avoid |
| post age | under 6h | 63 | -21.3% | 24% | avoid |
| post age | unknown | 355 | -10.5% | 29% | avoid |
| coin 1h move | +30-100% | 230 | -18.9% | 27% | avoid |
| coin 1h move | over +100% | 436 | -23.0% | 27% | avoid |
| coin 1h move | under +30% | 808 | -9.1% | 26% | avoid |
| market cap | large (>$10M) | 26 | -10.5% | 19% | avoid |
| market cap | micro (<$100k) | 971 | -16.9% | 25% | avoid |
| market cap | mid ($1-10M) | 18 | -6.9% | 33% | avoid |
| market cap | small ($100k-1M) | 104 | -11.3% | 32% | avoid |
| market cap | unknown | 355 | -10.5% | 29% | avoid |
| creator wallet | mass launcher (> 50 launches) | 503 | -10.1% | 27% | avoid |
| creator wallet | normal | 971 | -17.2% | 26% | avoid |
| momentum at signal | dipping | 288 | -13.3% | 22% | avoid |
| momentum at signal | rising | 1186 | -15.1% | 27% | avoid |
| coin age | 1-6h | 105 | -33.0% | 20% | avoid |
| coin age | 1-7 days | 122 | -13.0% | 30% | avoid |
| coin age | 6-24h | 72 | -15.6% | 28% | avoid |
| coin age | 7-30 days | 139 | -8.7% | 26% | avoid |
| coin age | over 30 days (old coin) | 330 | -9.3% | 25% | avoid |
| coin age | under 1h | 338 | -21.9% | 26% | avoid |
| coin age | unknown | 368 | -10.7% | 28% | avoid |

A decision kind needs several winning days across different stories before it gets more money (evidence first).
