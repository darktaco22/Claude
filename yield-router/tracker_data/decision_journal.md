# Decision journal (updated 12-07 04:00 UTC)

What made and lost money, so we keep doing what pays consistently (owner 12-02). Paper books; $ net of costs.

## Today (2026-12-07): $ per book

| Book | $ today |
|---|---|
| experiment spread3 | +0.86 |
| experiment fast_switch | +0.73 |
| carry book | +0.58 |
| operator (all) | -4.18 |
| experiment unhedged | -6.00 |
| operator attention (5 min) | -8.33 |
| short-term (closed trades) | -8.88 |
| experiment trend_lp | -9.05 |
| experiment unhedged_park | -10.98 |
| fast farm (5 min) | -11.94 |

## Today's closed decisions, best first

- +0.66  short-term: NIO (nio) (exit: time limit 12h)
- -1.80  operator attention (5 min): NVDA-USDC LP (unhedged) held 1.2h, fees +0.26 (exit: switched to ANT-USDC)
- -2.58  fast farm (5 min): NVDA-USDC LP (unhedged) held 1.0h, fees +0.37 (exit: switched to ANT-USDC)
- -5.38  operator attention (5 min): ANT-USDC LP (unhedged) held 1.2h, fees +0.05 (exit: switched to SPCX-SOL)
- -7.71  fast farm (5 min): ANT-USDC LP (unhedged) held 1.5h, fees +0.08 (exit: switched to SPCX-SOL)
- -9.54  short-term: BRO (trend watch) (exit: stop-loss -21%)

## Open now (unrealized, best first)

- +11.43  operator trades: zone short SOL
- +4.86  experiment spread3: ZEC-USDC for 52.0h, fees so far +5.76
- +0.36  experiment spread3: SOL-HYPE for 22.0h, fees so far +0.97
- -0.20  experiment spread3: HYPE-USDC for 7.0h, fees so far +0.46
- -0.89  experiment fast_switch: SOL-HYPE for 7.0h, fees so far +1.08
- -1.15  operator attention (5 min): SPCX-SOL for 0.5h
- -1.65  fast farm (5 min): SPCX-SOL for 0.5h
- -3.60  operator trades: trend long xyz:NVDA
- -5.96  experiment unhedged_park: ZEC-USDC for 3.0h, fees so far +0.91
- -6.00  experiment unhedged: ZEC-USDC for 3.0h, fees so far +0.92
- -15.34  experiment trend_lp: ZEC-USDC for 11.0h, fees so far +2.58

## Consistency by book (all days so far)

| Book | days | total $ | avg $/day | days up | worst day |
|---|---|---|---|---|---|
| experiment unhedged | 6 | +62.49 | +10.41 | 2/6 | -12.94 |
| experiment unhedged_park | 6 | +56.97 | +9.49 | 2/6 | -13.48 |
| experiment fast_switch | 6 | +28.78 | +4.80 | 4/6 | -12.92 |
| experiment spread3 | 6 | +19.70 | +3.28 | 5/6 | -6.64 |
| experiment trend_lp | 6 | +17.46 | +2.91 | 3/6 | -14.50 |
| carry book | 6 | +12.85 | +2.14 | 4/6 | -11.16 |
| operator attention (5 min) | 6 | +6.36 | +1.06 | 3/6 | -8.33 |
| fast farm (5 min) | 6 | -15.84 | -2.64 | 1/6 | -11.94 |
| short-term (closed trades) | 7 | -97.41 | -13.92 | 3/7 | -136.29 |
| operator (all) | 6 | -85.16 | -14.19 | 2/6 | -39.27 |

## Which kinds of decision pay (all closed decisions)

| Decision | n | won | total $ | avg $ |
|---|---|---|---|---|
| short-term: (trend watch), exit 'trailing stop +135%' | 1 | 1/1 | +88.15 | +88.15 |
| experiment trend_lp: LP (unhedged), exit 'fees fading' | 7 | 4/7 | +68.53 | +9.79 |
| short-term: (trend watch), exit 'trailing stop +41%' | 1 | 1/1 | +34.55 | +34.55 |
| experiment unhedged: LP (unhedged), exit 'switched' | 3 | 3/3 | +33.99 | +11.33 |
| experiment unhedged_park: LP (unhedged), exit 'switched' | 3 | 3/3 | +33.99 | +11.33 |
| experiment fast_switch: LP + hedge, exit 'switched' | 10 | 3/10 | +31.62 | +3.16 |
| short-term: (lowcap), exit 'trailing stop +47%' | 1 | 1/1 | +21.14 | +21.14 |
| experiment unhedged: LP (unhedged), exit 'day profit lock' | 2 | 1/2 | +20.05 | +10.02 |
| experiment unhedged_park: LP (unhedged), exit 'day profit lock' | 2 | 1/2 | +20.05 | +10.02 |
| short-term: (narrative), exit 'trailing stop +102%' | 1 | 1/1 | +19.53 | +19.53 |
| short-term: (trend watch), exit 'trailing stop +58%' | 1 | 1/1 | +19.09 | +19.09 |
| short-term: (trend watch), exit 'trailing stop +57%' | 1 | 1/1 | +17.47 | +17.47 |
| experiment unhedged: LP (unhedged), exit 'closed' | 1 | 1/1 | +17.32 | +17.32 |
| short-term: (trend watch), exit 'trailing stop +17%' | 1 | 1/1 | +16.90 | +16.90 |
| experiment spread3: LP + hedge, exit 'switched' | 18 | 5/18 | +16.62 | +0.92 |
| operator attention: LP + SOL short, exit 'day profit lock' | 1 | 1/1 | +16.43 | +16.43 |
| operator trades: zone short, exit 'target' | 2 | 2/2 | +16.38 | +8.19 |
| short-term: (narrative), exit '+50% second target' | 1 | 1/1 | +16.26 | +16.26 |
| short-term: (trend watch), exit 'trailing stop +15%' | 2 | 2/2 | +15.41 | +7.71 |
| short-term: (nio), exit 'trailing stop +24%' | 1 | 1/1 | +14.97 | +14.97 |
| short-term: (trend watch), exit 'trailing stop +24%' | 1 | 1/1 | +13.52 | +13.52 |
| short-term: (nio), exit 'trailing stop +35%' | 1 | 1/1 | +13.50 | +13.50 |
| short-term: (nio), exit 'trailing stop +20%' | 1 | 1/1 | +12.92 | +12.92 |
| short-term: (nio), exit 'trailing stop +23%' | 1 | 1/1 | +12.54 | +12.54 |
| short-term: (trend watch), exit 'trailing stop +13%' | 2 | 2/2 | +11.44 | +5.72 |

## Lessons the long-term books act on (tracker_data/lessons.json)

94 LP decisions so far. Entry conditions = the pool's trading pace when we entered (spike >= 1.5x its 24h pace,
fading < 0.67x) and whether its story was in today's topics. 'avoid' blocks those entries; it needs >= 6 decisions, 2 pools, 2 days.

| Entry conditions | n | avg return | won | pools | days | $ | verdict |
|---|---|---|---|---|---|---|---|
| fading|story | 17 | +1.11% | 47% | 7 | 5 | +161.24 | learning |
| steady|no story | 4 | +0.76% | 75% | 3 | 2 | +31.41 | learning |
| spike|story | 18 | +0.11% | 33% | 6 | 5 | +26.81 | learning |
| spike|no story | 9 | -0.08% | 22% | 7 | 5 | -13.82 | avoid |
| fading|no story | 14 | -0.34% | 14% | 6 | 4 | -32.18 | avoid |
| steady|story | 16 | -0.30% | 50% | 5 | 4 | -47.24 | learning |

Vehicle per token (unhedged LP vs LP + SOL short; switches once each has >= 3 decisions):

- SOL: LP + SOL short 2x avg -0.16%, LP (unhedged) 7x avg +0.33% (learning)
- ANT: LP (unhedged) 26x avg +0.95% (learning)
- ZEC: LP (unhedged) 7x avg -1.00% (learning)
- MET: LP (unhedged) 2x avg -0.58%, LP + SOL short 1x avg +2.40% (learning)
- HYPE: LP (unhedged) 1x avg -2.56% (learning)
- SPCX: LP (unhedged) 1x avg -1.92%, LP + SOL short 1x avg -0.43% (learning)
- MU: LP (unhedged) 1x avg -0.80% (learning)
- cbBTC: LP (unhedged) 2x avg -0.11% (learning)
- JUP: LP + SOL short 3x avg -0.11% (learning)
- NVDA: LP (unhedged) 3x avg -0.28% (learning)
- PUMP: LP + SOL short 1x avg -0.41% (learning)
- BRK.Bx: LP (unhedged) 3x avg +1.11%, LP + SOL short 1x avg +0.57% (learning)

Return by time held: 2-8h 29x avg +0.05%, <2h 38x avg -0.14%, >8h 27x avg +1.05%

## Short-term lessons (kind x market cap x news freshness; the live trader acts on these)

| Bucket | n | avg $ | won | coins | days | $ | verdict |
|---|---|---|---|---|---|---|---|
| nio|None|older | 12 | +2.34 | 50% | 1 | 6 | +28.09 | learning |
| lowcap|small ($100k-1M)|fresh | 8 | +2.61 | 62% | 6 | 4 | +20.87 | favour |
| narrative|small ($100k-1M)|fresh | 1 | +19.53 | 100% | 1 | 1 | +19.53 | learning |
| narrative|small ($100k-1M)|older | 8 | +2.10 | 62% | 6 | 4 | +16.81 | favour |
| trend watch|micro (<$100k)|older | 39 | +0.34 | 38% | 33 | 6 | +13.40 | learning |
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
| fast|mid ($1-10M)|fresh | 6 | -3.44 | 33% | 3 | 4 | -20.66 | learning |
| viral|micro (<$100k)|fresh | 3 | -8.95 | 0% | 3 | 2 | -26.85 | learning |
| top story|mid ($1-10M)|older | 2 | -13.72 | 0% | 2 | 1 | -27.45 | learning |
| trend watch|small ($100k-1M)|older | 10 | -4.38 | 30% | 9 | 3 | -43.79 | avoid |

## Short-term lessons by coin age at the buy

| Coin age | n | avg $ | won | $ | verdict |
|---|---|---|---|---|---|
| 6-24h | 9 | -8.28 | 11% | -74.48 | avoid |
| 1-7 days | 29 | -0.02 | 38% | -0.67 | learning |
| over 30 days (old coin) | 32 | +3.35 | 62% | +107.08 | favour |
| 1-6h | 9 | -4.94 | 22% | -44.45 | avoid |
| 7-30 days | 10 | -4.72 | 30% | -47.21 | avoid |
| under 1h | 2 | -11.72 | 0% | -23.44 | learning |

## Viral watch lessons (219 outcomes: real viral buys + every viral find shadow-traded under the viral rule)

| Condition | Value | n | avg return | won | verdict |
|---|---|---|---|---|---|
| views | 1-5M | 91 | -20.1% | 19% | avoid |
| views | 5M+ | 36 | -12.4% | 31% | avoid |
| views | under 1M (likes only) | 92 | -12.4% | 37% | learning |
| post age | 6-24h | 30 | -24.5% | 30% | avoid |
| post age | over 24h | 145 | -15.0% | 26% | avoid |
| post age | under 6h | 8 | -33.3% | 12% | avoid |
| post age | unknown | 36 | -6.5% | 42% | learning |
| coin 1h move | +30-100% | 29 | -15.7% | 28% | avoid |
| coin 1h move | over +100% | 63 | -27.8% | 25% | avoid |
| coin 1h move | under +30% | 127 | -9.5% | 30% | avoid |
| market cap | large (>$10M) | 4 | -6.1% | 25% | learning |
| market cap | micro (<$100k) | 152 | -19.6% | 23% | avoid |
| market cap | mid ($1-10M) | 6 | -14.3% | 33% | learning |
| market cap | small ($100k-1M) | 21 | -4.4% | 43% | learning |
| market cap | unknown | 36 | -6.5% | 42% | learning |
| creator wallet | mass launcher (> 50 launches) | 99 | -10.9% | 25% | avoid |
| creator wallet | normal | 120 | -19.4% | 31% | avoid |
| momentum at signal | dipping | 44 | -10.3% | 23% | avoid |
| momentum at signal | rising | 175 | -16.9% | 30% | avoid |
| coin age | 1-6h | 9 | -51.8% | 0% | avoid |
| coin age | 1-7 days | 28 | -4.1% | 39% | learning |
| coin age | 6-24h | 17 | +3.4% | 35% | learning |
| coin age | 7-30 days | 23 | -7.6% | 30% | avoid |
| coin age | over 30 days (old coin) | 53 | -14.1% | 23% | avoid |
| coin age | under 1h | 43 | -37.7% | 21% | avoid |
| coin age | unknown | 46 | -7.5% | 37% | learning |

A decision kind needs several winning days across different stories before it gets more money (evidence first).
