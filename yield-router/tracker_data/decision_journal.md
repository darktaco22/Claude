# Decision journal (updated 12-11 03:27 UTC)

What made and lost money, so we keep doing what pays consistently (owner 12-02). Paper books; $ net of costs.

## Today (2026-12-11): $ per book

| Book | $ today |
|---|---|
| short-term (closed trades) | +25.86 |
| experiment unhedged | +4.22 |
| carry book | +0.76 |
| experiment fast_switch | +0.71 |
| experiment spread3 | +0.39 |
| operator (all) | -0.52 |
| experiment unhedged_park | -0.78 |
| operator attention (5 min) | -4.21 |
| experiment unhedged_multi | -4.62 |
| fast farm (5 min) | -5.99 |
| experiment trend_lp | -11.27 |

## Today's closed decisions, best first

- +31.47  short-term: OREY (narrative) (exit: +50% second target)
- -2.40  experiment unhedged_multi: SOL-HYPE LP (unhedged) held 1.0h, fees +0.02 (exit: SOL -5.1% in 24h: unhedged SOL pools paused)
- -5.61  short-term: NIO (nio) (exit: time limit 12h)
- -11.28  experiment trend_lp: SOL-HYPE LP (unhedged) held 1.0h, fees +0.07 (exit: SOL -5.1% in 24h: unhedged SOL pools paused)
- -29.79  experiment unhedged_park: MU-USDC LP (unhedged) held 11.0h, fees +4.99 (exit: switched to ANT-USDC)
- -31.83  experiment unhedged: MU-USDC LP (unhedged) held 10.0h, fees +5.05 (exit: switched to ANT-USDC)

## Open now (unrealized, best first)

- +21.55  operator trades: zone short SOL
- +13.50  experiment spread3: ANT-USDC for 85.5h, fees so far +14.70
- +2.66  experiment unhedged: ANT-USDC for 3.5h, fees so far +0.90
- +1.00  experiment spread3: MU-USDC for 15.5h, fees so far +1.72
- +0.12  operator hedged: MU-USDC for 15.5h, fees so far +0.21
- +0.01  operator hedged: ANT-USDC for 10.5h, fees so far +0.11
- -0.18  experiment unhedged_multi: ANT-USDC for 2.5h, fees so far +0.27
- -0.26  experiment unhedged_multi: HYPE-SOL for 0.5h
- -0.36  experiment unhedged_park: ANT-USDC for 2.5h, fees so far +0.54
- -0.54  experiment spread3: ANT-USDC for 8.5h, fees so far +0.15
- -0.77  experiment fast_switch: ANT-USDC for 6.5h, fees so far +1.30
- -0.77  experiment unhedged_multi: SPCX-USDC for 2.5h, fees so far +0.00
- -1.01  experiment unhedged_multi: cbBTC-USDC for 2.5h, fees so far +0.02
- -18.52  operator attention (5 min): ANT-SOL for 14.2h, fees so far +1.82
- -27.91  fast farm (5 min): ANT-SOL for 14.4h, fees so far +2.64

## Consistency by book (all days so far)

| Book | days | total $ | avg $/day | days up | worst day |
|---|---|---|---|---|---|
| experiment unhedged | 10 | +40.39 | +4.04 | 4/10 | -53.91 |
| carry book | 10 | +33.06 | +3.31 | 7/10 | -11.16 |
| experiment fast_switch | 10 | +26.42 | +2.64 | 6/10 | -12.92 |
| experiment trend_lp | 10 | +25.96 | +2.60 | 6/10 | -14.50 |
| experiment unhedged_multi | 4 | +8.16 | +2.04 | 2/4 | -4.62 |
| experiment spread3 | 10 | +18.47 | +1.85 | 7/10 | -6.64 |
| experiment unhedged_park | 10 | +10.74 | +1.07 | 4/10 | -49.29 |
| operator attention (5 min) | 10 | -64.81 | -6.48 | 5/10 | -45.03 |
| operator (all) | 10 | -83.41 | -8.34 | 3/10 | -39.27 |
| fast farm (5 min) | 10 | -128.88 | -12.89 | 2/10 | -72.90 |
| short-term (closed trades) | 11 | -184.55 | -16.78 | 5/11 | -136.29 |

## Which kinds of decision pay (all closed decisions)

| Decision | n | won | total $ | avg $ |
|---|---|---|---|---|
| short-term: (trend watch), exit 'trailing stop +135%' | 1 | 1/1 | +88.15 | +88.15 |
| experiment trend_lp: LP (unhedged), exit 'fees fading' | 9 | 4/9 | +59.99 | +6.67 |
| short-term: (narrative), exit '+50% second target' | 2 | 2/2 | +47.73 | +23.87 |
| short-term: (trend watch), exit 'trailing stop +41%' | 1 | 1/1 | +34.55 | +34.55 |
| experiment unhedged: LP (unhedged), exit 'took profit +3.1%' | 1 | 1/1 | +29.58 | +29.58 |
| experiment fast_switch: LP + hedge, exit 'switched' | 18 | 6/18 | +29.13 | +1.62 |
| experiment unhedged_park: LP (unhedged), exit 'took profit +3.1%' | 1 | 1/1 | +28.70 | +28.70 |
| short-term: (trend watch), exit 'trailing stop +15%' | 3 | 3/3 | +21.78 | +7.26 |
| short-term: (lowcap), exit 'trailing stop +47%' | 1 | 1/1 | +21.14 | +21.14 |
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
| short-term: (nio), exit 'trailing stop +20%' | 1 | 1/1 | +12.92 | +12.92 |
| short-term: (nio), exit 'trailing stop +23%' | 1 | 1/1 | +12.54 | +12.54 |
| short-term: (trend watch), exit 'trailing stop +35%' | 1 | 1/1 | +11.99 | +11.99 |
| short-term: (trend watch), exit 'trailing stop +13%' | 2 | 2/2 | +11.44 | +5.72 |
| short-term: (trend watch), exit 'trailing stop +32%' | 1 | 1/1 | +10.93 | +10.93 |
| experiment trend_lp: LP (unhedged), exit 'closed' | 2 | 1/2 | +10.91 | +5.46 |

## Lessons the long-term books act on (tracker_data/lessons.json)

205 LP decisions so far. Entry conditions = the pool's trading pace when we entered (spike >= 1.5x its 24h pace,
fading < 0.67x) and whether its story was in today's topics. 'avoid' blocks those entries; it needs >= 6 decisions, 2 pools, 2 days.

| Entry conditions | n | avg return | won | pools | days | $ | verdict |
|---|---|---|---|---|---|---|---|
| fading|story | 47 | +0.40% | 32% | 8 | 9 | +169.42 | learning |
| fading|no story | 47 | -0.17% | 19% | 13 | 8 | -43.49 | avoid |
| spike|story | 29 | -0.23% | 21% | 8 | 7 | -47.03 | avoid |
| steady|story | 29 | -0.20% | 48% | 10 | 8 | -52.47 | learning |
| steady|no story | 22 | -0.27% | 23% | 8 | 7 | -69.79 | avoid |
| spike|no story | 15 | -0.44% | 27% | 8 | 8 | -73.49 | avoid |

Vehicle per token (unhedged LP vs LP + SOL short; switches once each has >= 3 decisions):

- SOL: LP + SOL short 2x avg -0.16%, LP (unhedged) 13x avg +0.20% (learning)
- ANT: LP (unhedged) 47x avg +0.47% (learning)
- ZEC: LP (unhedged) 21x avg -0.80% (learning)
- MU: LP (unhedged) 8x avg -1.10% (learning)
- SKHY: LP (unhedged) 6x avg -0.69% (learning)
- MET: LP (unhedged) 2x avg -0.58%, LP + SOL short 1x avg +2.40% (learning)
- HYPE: LP (unhedged) 8x avg -0.33% (learning)
- SPCX: LP (unhedged) 4x avg -0.32%, LP + SOL short 7x avg +0.07% -> use LP + SOL short
- NVDA: LP (unhedged) 6x avg -0.28% (learning)
- cbBTC: LP (unhedged) 2x avg -0.11% (learning)
- JUP: LP + SOL short 3x avg -0.11% (learning)
- PUMP: LP + SOL short 1x avg -0.41% (learning)
- BRK.Bx: LP (unhedged) 3x avg +1.11%, LP + SOL short 1x avg +0.57% (learning)

Return by time held: 2-8h 65x avg -0.16%, <2h 64x avg -0.24%, >8h 76x avg +0.29%

## Short-term lessons (kind x market cap x news freshness; the live trader acts on these)

| Bucket | n | avg $ | won | coins | days | $ | verdict |
|---|---|---|---|---|---|---|---|
| nio|None|older | 17 | +2.43 | 53% | 1 | 9 | +41.37 | learning |
| narrative|micro (<$100k)|fresh | 2 | +12.04 | 50% | 2 | 2 | +24.08 | learning |
| narrative|small ($100k-1M)|older | 8 | +2.10 | 62% | 6 | 4 | +16.81 | favour |
| narrative|small ($100k-1M)|fresh | 3 | +4.67 | 33% | 3 | 3 | +14.02 | learning |
| narrative|micro (<$100k)|older | 3 | +0.92 | 67% | 3 | 3 | +2.76 | learning |
| fast|None|older | 3 | +0.32 | 67% | 3 | 2 | +0.97 | learning |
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
| trend watch|small ($100k-1M)|older | 10 | -4.38 | 30% | 9 | 3 | -43.79 | avoid |
| trend watch|micro (<$100k)|older | 49 | -1.25 | 35% | 40 | 7 | -61.03 | avoid |

## Short-term lessons by coin age at the buy

| Coin age | n | avg $ | won | $ | verdict |
|---|---|---|---|---|---|
| 6-24h | 9 | -8.28 | 11% | -74.48 | avoid |
| 1-7 days | 37 | -0.86 | 35% | -31.69 | learning |
| over 30 days (old coin) | 42 | +0.95 | 50% | +39.91 | learning |
| 1-6h | 9 | -4.94 | 22% | -44.45 | avoid |
| 7-30 days | 11 | -4.49 | 27% | -49.44 | avoid |
| under 1h | 2 | -11.72 | 0% | -23.44 | learning |

## Short-term lessons by narrative (owner 12-08: which stories bring the most profit)

| Narrative | real trades | won | real $ | verdict | practice trades | practice avg | practice won |
|---|---|---|---|---|---|---|---|
| AI / tech | 36 | 44% | +71.76 | learning | 98 | -5.7% | 37% |
| NIO (SOL falling) | 17 | 53% | +41.37 | learning | 1 | +44.0% | 100% |
| games / film / music | 3 | 67% | +1.85 | learning | 5 | -18.9% | 40% |
| animals | 1 | 0% | -2.67 | learning | 2 | +30.9% | 100% |
| no topic | 9 | 33% | -25.50 | avoid | 171 | -6.1% | 32% |
| viral X post | 13 | 38% | -31.26 | learning | 412 | -8.3% | 36% |
| news about the coin | 12 | 33% | -41.09 | avoid | 13 | -10.9% | 23% |
| calendar / holiday | 4 | 0% | -54.93 | learning | 11 | -13.9% | 27% |
| other | 32 | 34% | -62.38 | avoid | 65 | -2.6% | 32% |
| crypto / finance | 11 | 18% | -81.70 | learning | 28 | +18.3% | 36% |

| Story size at the buy | real trades | won | real $ | verdict | practice trades | practice avg |
|---|---|---|---|---|---|---|
| top 3 story | 6 | 0% | -80.86 | learning | 35 | -12.7% |
| story #4-10 | 41 | 39% | +7.31 | learning | 58 | -7.1% |
| story #11+ | 7 | 29% | -31.33 | learning | 19 | -17.0% |

## Viral watch lessons (456 outcomes: real viral buys + every viral find shadow-traded under the viral rule)

| Condition | Value | n | avg return | won | verdict |
|---|---|---|---|---|---|
| views | 1-5M | 173 | -15.8% | 22% | avoid |
| views | 5M+ | 77 | -9.4% | 32% | avoid |
| views | under 1M (likes only) | 206 | -9.2% | 37% | learning |
| post age | 6-24h | 69 | -18.2% | 32% | avoid |
| post age | over 24h | 273 | -10.9% | 29% | avoid |
| post age | under 6h | 23 | -27.8% | 17% | avoid |
| post age | unknown | 91 | -5.2% | 38% | learning |
| coin 1h move | +30-100% | 61 | -12.2% | 30% | avoid |
| coin 1h move | over +100% | 147 | -20.1% | 31% | avoid |
| coin 1h move | under +30% | 248 | -6.7% | 31% | avoid |
| market cap | large (>$10M) | 10 | -13.6% | 30% | avoid |
| market cap | micro (<$100k) | 307 | -14.5% | 28% | avoid |
| market cap | mid ($1-10M) | 12 | -7.1% | 33% | avoid |
| market cap | small ($100k-1M) | 36 | -5.8% | 36% | learning |
| market cap | unknown | 91 | -5.2% | 38% | learning |
| creator wallet | mass launcher (> 50 launches) | 176 | -11.3% | 27% | avoid |
| creator wallet | normal | 280 | -12.0% | 33% | avoid |
| momentum at signal | dipping | 99 | -11.4% | 23% | avoid |
| momentum at signal | rising | 357 | -11.8% | 33% | avoid |
| coin age | 1-6h | 26 | -20.9% | 27% | avoid |
| coin age | 1-7 days | 42 | -4.2% | 38% | learning |
| coin age | 6-24h | 21 | +3.2% | 33% | learning |
| coin age | 7-30 days | 48 | -9.1% | 29% | avoid |
| coin age | over 30 days (old coin) | 107 | -8.8% | 29% | avoid |
| coin age | under 1h | 108 | -24.5% | 26% | avoid |
| coin age | unknown | 104 | -6.4% | 36% | learning |

A decision kind needs several winning days across different stories before it gets more money (evidence first).
