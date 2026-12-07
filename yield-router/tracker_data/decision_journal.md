# Decision journal (updated 12-07 12:59 UTC)

What made and lost money, so we keep doing what pays consistently (owner 12-02). Paper books; $ net of costs.

## Today (2026-12-07): $ per book

| Book | $ today |
|---|---|
| carry book | +2.16 |
| experiment spread3 | +1.65 |
| experiment fast_switch | -2.45 |
| experiment unhedged | -4.13 |
| experiment trend_lp | -7.26 |
| experiment unhedged_park | -11.53 |
| short-term (closed trades) | -12.15 |
| operator (all) | -12.18 |
| operator attention (5 min) | -24.78 |
| fast farm (5 min) | -46.27 |

## Today's closed decisions, best first

- +6.37  short-term: LIANG (trend watch) (exit: trailing stop +15%)
- +0.66  short-term: NIO (nio) (exit: time limit 12h)
- -1.80  operator attention (5 min): NVDA-USDC LP (unhedged) held 1.2h, fees +0.26 (exit: switched to ANT-USDC)
- -1.97  operator attention (5 min): NVDA-USDC LP (unhedged) held 0.4h, fees +0.04 (exit: switched to HYPE-USDC)
- -2.01  operator attention (5 min): ANT-USDC LP (unhedged) held 0.2h, fees +0.01 (exit: rotated to 'nvidia')
- -2.58  fast farm (5 min): NVDA-USDC LP (unhedged) held 1.0h, fees +0.37 (exit: switched to ANT-USDC)
- -2.68  operator attention (5 min): HYPE-USDC LP (unhedged) held 0.4h, fees +0.02 (exit: switched to ANT-USDC)
- -3.01  operator attention (5 min): SPCX-SOL LP + SOL short held 0.4h, fees +0.01 (exit: switched to HYPE-USDC)
- -3.18  experiment fast_switch: SOL-HYPE LP + hedge held 8.0h, fees +1.25 (exit: switched to ZEC-USDC)
- -3.56  operator attention (5 min): HYPE-USDC LP (unhedged) held 3.5h, fees +0.44 (exit: switched to ZEC-USDC)
- -3.84  fast farm (5 min): HYPE-USDC LP (unhedged) held 0.4h, fees +0.02 (exit: switched to ANT-USDC)
- -4.14  experiment unhedged: ZEC-USDC LP (unhedged) held 10.0h, fees +2.25 (exit: day profit lock (day +$-2.54 vs best +$9.09))
- -4.26  fast farm (5 min): HYPE-USDC LP (unhedged) held 3.1h, fees +0.51 (exit: switched to ZEC-USDC)
- -4.31  fast farm (5 min): SPCX-SOL LP + SOL short held 0.4h, fees +0.02 (exit: switched to HYPE-USDC)
- -5.38  operator attention (5 min): ANT-USDC LP (unhedged) held 1.2h, fees +0.05 (exit: switched to SPCX-SOL)
- -5.41  operator attention (5 min): ZEC-USDC LP (unhedged) held 4.1h, fees +0.54 (exit: rotated to 'anthropic')
- -7.48  fast farm (5 min): ANT-USDC LP (unhedged) held 1.0h, fees +0.18 (exit: switched to HYPE-USDC)
- -7.71  fast farm (5 min): ANT-USDC LP (unhedged) held 1.5h, fees +0.08 (exit: switched to SPCX-SOL)
- -9.54  short-term: BRO (trend watch) (exit: stop-loss -21%)
- -9.64  short-term: Lucy (trend watch) (exit: stop-loss -32%)
- -11.51  operator trades: trend long xyz:NVDA (exit: stop)
- -11.54  fast farm (5 min): ZEC-USDC LP (unhedged) held 3.9h, fees +0.75 (exit: switched to SPCX-USDC)
- -13.56  experiment trend_lp: ZEC-USDC LP (unhedged) held 18.0h, fees +3.86 (exit: day profit lock (day +$-5.74 vs best +$5.40))

## Open now (unrealized, best first)

- +11.50  operator trades: zone short SOL
- +5.25  experiment spread3: ZEC-USDC for 61.0h, fees so far +6.14
- +0.62  experiment spread3: SOL-HYPE for 31.0h, fees so far +1.32
- -0.05  experiment spread3: HYPE-USDC for 16.0h, fees so far +0.74
- -0.08  operator hedged: ZEC-USDC for 1.0h
- -0.08  operator hedged: SOL-HYPE for 1.0h
- -0.90  experiment fast_switch: ZEC-USDC for 8.0h, fees so far +1.09
- -0.98  operator attention (5 min): ANT-USDC for 0.5h, fees so far +0.01
- -4.56  fast farm (5 min): SPCX-USDC for 0.8h, fees so far +0.35
- -6.50  experiment unhedged_park: ZEC-USDC for 12.0h, fees so far +2.47

## Consistency by book (all days so far)

| Book | days | total $ | avg $/day | days up | worst day |
|---|---|---|---|---|---|
| experiment unhedged | 6 | +64.36 | +10.73 | 2/6 | -12.94 |
| experiment unhedged_park | 6 | +56.42 | +9.40 | 2/6 | -13.48 |
| experiment fast_switch | 6 | +25.60 | +4.27 | 3/6 | -12.92 |
| experiment spread3 | 6 | +20.49 | +3.41 | 5/6 | -6.64 |
| experiment trend_lp | 6 | +19.25 | +3.21 | 3/6 | -14.50 |
| carry book | 6 | +14.43 | +2.41 | 4/6 | -11.16 |
| operator attention (5 min) | 6 | -10.09 | -1.68 | 3/6 | -24.78 |
| fast farm (5 min) | 6 | -50.17 | -8.36 | 1/6 | -46.27 |
| short-term (closed trades) | 7 | -100.68 | -14.38 | 3/7 | -136.29 |
| operator (all) | 6 | -93.16 | -15.53 | 2/6 | -39.27 |

## Which kinds of decision pay (all closed decisions)

| Decision | n | won | total $ | avg $ |
|---|---|---|---|---|
| short-term: (trend watch), exit 'trailing stop +135%' | 1 | 1/1 | +88.15 | +88.15 |
| experiment trend_lp: LP (unhedged), exit 'fees fading' | 7 | 4/7 | +68.53 | +9.79 |
| short-term: (trend watch), exit 'trailing stop +41%' | 1 | 1/1 | +34.55 | +34.55 |
| experiment unhedged: LP (unhedged), exit 'switched' | 3 | 3/3 | +33.99 | +11.33 |
| experiment unhedged_park: LP (unhedged), exit 'switched' | 3 | 3/3 | +33.99 | +11.33 |
| experiment fast_switch: LP + hedge, exit 'switched' | 11 | 3/11 | +28.44 | +2.59 |
| short-term: (trend watch), exit 'trailing stop +15%' | 3 | 3/3 | +21.78 | +7.26 |
| short-term: (lowcap), exit 'trailing stop +47%' | 1 | 1/1 | +21.14 | +21.14 |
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
| experiment unhedged: LP (unhedged), exit 'day profit lock' | 3 | 1/3 | +15.91 | +5.30 |
| short-term: (nio), exit 'trailing stop +24%' | 1 | 1/1 | +14.97 | +14.97 |
| short-term: (trend watch), exit 'trailing stop +24%' | 1 | 1/1 | +13.52 | +13.52 |
| short-term: (nio), exit 'trailing stop +35%' | 1 | 1/1 | +13.50 | +13.50 |
| short-term: (nio), exit 'trailing stop +20%' | 1 | 1/1 | +12.92 | +12.92 |
| short-term: (nio), exit 'trailing stop +23%' | 1 | 1/1 | +12.54 | +12.54 |
| short-term: (trend watch), exit 'trailing stop +13%' | 2 | 2/2 | +11.44 | +5.72 |

## Lessons the long-term books act on (tracker_data/lessons.json)

108 LP decisions so far. Entry conditions = the pool's trading pace when we entered (spike >= 1.5x its 24h pace,
fading < 0.67x) and whether its story was in today's topics. 'avoid' blocks those entries; it needs >= 6 decisions, 2 pools, 2 days.

| Entry conditions | n | avg return | won | pools | days | $ | verdict |
|---|---|---|---|---|---|---|---|
| fading|story | 17 | +1.11% | 47% | 7 | 5 | +161.24 | learning |
| spike|story | 22 | +0.00% | 27% | 7 | 5 | +10.00 | learning |
| steady|no story | 10 | -0.04% | 30% | 5 | 3 | -0.63 | avoid |
| spike|no story | 9 | -0.08% | 22% | 7 | 5 | -13.82 | avoid |
| fading|no story | 15 | -0.34% | 13% | 7 | 5 | -35.36 | avoid |
| steady|story | 19 | -0.37% | 42% | 6 | 5 | -66.16 | learning |

Vehicle per token (unhedged LP vs LP + SOL short; switches once each has >= 3 decisions):

- SOL: LP + SOL short 2x avg -0.16%, LP (unhedged) 7x avg +0.33% (learning)
- ANT: LP (unhedged) 28x avg +0.84% (learning)
- ZEC: LP (unhedged) 11x avg -0.98% (learning)
- MET: LP (unhedged) 2x avg -0.58%, LP + SOL short 1x avg +2.40% (learning)
- HYPE: LP (unhedged) 5x avg -0.87% (learning)
- SPCX: LP (unhedged) 1x avg -1.92%, LP + SOL short 3x avg -0.44% (learning)
- MU: LP (unhedged) 1x avg -0.80% (learning)
- cbBTC: LP (unhedged) 2x avg -0.11% (learning)
- JUP: LP + SOL short 3x avg -0.11% (learning)
- NVDA: LP (unhedged) 4x avg -0.28% (learning)
- PUMP: LP + SOL short 1x avg -0.41% (learning)
- BRK.Bx: LP (unhedged) 3x avg +1.11%, LP + SOL short 1x avg +0.57% (learning)

Return by time held: 2-8h 33x avg -0.04%, <2h 45x avg -0.18%, >8h 30x avg +0.87%

## Short-term lessons (kind x market cap x news freshness; the live trader acts on these)

| Bucket | n | avg $ | won | coins | days | $ | verdict |
|---|---|---|---|---|---|---|---|
| nio|None|older | 12 | +2.34 | 50% | 1 | 6 | +28.09 | learning |
| lowcap|small ($100k-1M)|fresh | 8 | +2.61 | 62% | 6 | 4 | +20.87 | favour |
| narrative|small ($100k-1M)|fresh | 1 | +19.53 | 100% | 1 | 1 | +19.53 | learning |
| narrative|small ($100k-1M)|older | 8 | +2.10 | 62% | 6 | 4 | +16.81 | favour |
| trend watch|micro (<$100k)|older | 41 | +0.25 | 39% | 34 | 6 | +10.13 | learning |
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
| 1-7 days | 31 | -0.13 | 39% | -3.94 | learning |
| over 30 days (old coin) | 32 | +3.35 | 62% | +107.08 | favour |
| 1-6h | 9 | -4.94 | 22% | -44.45 | avoid |
| 7-30 days | 10 | -4.72 | 30% | -47.21 | avoid |
| under 1h | 2 | -11.72 | 0% | -23.44 | learning |

## Viral watch lessons (230 outcomes: real viral buys + every viral find shadow-traded under the viral rule)

| Condition | Value | n | avg return | won | verdict |
|---|---|---|---|---|---|
| views | 1-5M | 95 | -18.4% | 21% | avoid |
| views | 5M+ | 39 | -11.5% | 33% | avoid |
| views | under 1M (likes only) | 96 | -12.2% | 38% | learning |
| post age | 6-24h | 33 | -21.6% | 33% | avoid |
| post age | over 24h | 152 | -14.0% | 28% | avoid |
| post age | under 6h | 9 | -33.2% | 11% | avoid |
| post age | unknown | 36 | -6.5% | 42% | learning |
| coin 1h move | +30-100% | 31 | -16.4% | 26% | avoid |
| coin 1h move | over +100% | 65 | -26.7% | 26% | avoid |
| coin 1h move | under +30% | 134 | -8.4% | 33% | avoid |
| market cap | large (>$10M) | 4 | -6.1% | 25% | learning |
| market cap | micro (<$100k) | 161 | -18.1% | 25% | avoid |
| market cap | mid ($1-10M) | 7 | -9.1% | 43% | learning |
| market cap | small ($100k-1M) | 22 | -5.5% | 41% | learning |
| market cap | unknown | 36 | -6.5% | 42% | learning |
| creator wallet | mass launcher (> 50 launches) | 104 | -10.6% | 27% | avoid |
| creator wallet | normal | 126 | -17.9% | 33% | avoid |
| momentum at signal | dipping | 45 | -9.6% | 24% | avoid |
| momentum at signal | rising | 185 | -15.9% | 31% | avoid |
| coin age | 1-6h | 10 | -49.2% | 0% | avoid |
| coin age | 1-7 days | 30 | -0.9% | 43% | learning |
| coin age | 6-24h | 17 | +3.4% | 35% | learning |
| coin age | 7-30 days | 24 | -8.5% | 29% | avoid |
| coin age | over 30 days (old coin) | 58 | -12.9% | 28% | avoid |
| coin age | under 1h | 45 | -35.8% | 22% | avoid |
| coin age | unknown | 46 | -7.5% | 37% | learning |

A decision kind needs several winning days across different stories before it gets more money (evidence first).
