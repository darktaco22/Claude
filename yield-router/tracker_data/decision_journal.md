# Decision journal (updated 12-04 14:46 UTC)

What made and lost money, so we keep doing what pays consistently (owner 12-02). Paper books; $ net of costs.

## Today (2026-12-04): $ per book

| Book | $ today |
|---|---|
| operator (all) | +13.67 |
| experiment fast_switch | +12.02 |
| experiment spread3 | +5.67 |
| carry book | -0.13 |
| operator attention (5 min) | -1.07 |
| fast farm (5 min) | -1.51 |
| experiment unhedged | -12.21 |
| short-term (closed trades) | -28.21 |
| experiment trend_lp | -46.36 |

## Today's closed decisions, best first

- +45.55  experiment unhedged: ANT-USDC LP (unhedged) held 22.0h, fees +30.68 (exit: day profit lock (day +$-10.62 vs best +$14.98))
- +1.40  fast farm (5 min): ANT-USDC LP (unhedged) held 2.8h, fees +1.89 (exit: day profit lock (day +$-0.03 vs best +$8.27))
- +0.98  operator attention (5 min): ANT-USDC LP (unhedged) held 2.8h, fees +1.33 (exit: day profit lock (day +$-0.02 vs best +$5.85))
- +0.67  short-term: INFINITE (narrative) (exit: time limit 25h)
- -0.19  experiment spread3: ZEC-USDC LP + hedge held 13.0h, fees +1.28 (exit: switched to cbBTC-USDC)
- -2.08  operator attention (5 min): ZEC-USDC LP (unhedged) held 0.1h, fees +0.02 (exit: switched to ANT-USDC)
- -2.67  short-term: paws (narrative) (exit: time limit 29h)
- -2.94  fast farm (5 min): ZEC-USDC LP (unhedged) held 0.1h, fees +0.02 (exit: switched to ANT-USDC)
- -3.48  short-term: MUTTS (trend watch) (exit: time limit 27h)
- -7.79  experiment trend_lp: MU-USDC LP (unhedged) held 8.0h, fees +0.94 (exit: fees fading (4h rate under half the 24h rate))
- -18.10  experiment trend_lp: SOL-HYPE LP (unhedged) held 3.0h, fees +0.70 (exit: switched to ANT-USDC)
- -19.06  experiment trend_lp: SPCX-SOL LP (unhedged) held 2.0h, fees +0.15 (exit: switched to MU-USDC)
- -22.73  short-term: TOYS (trend watch) (exit: stop-loss -48%)

## Open now (unrealized, best first)

- +30.15  experiment fast_switch: ANT-USDC for 33.8h, fees so far +32.65
- +13.00  experiment spread3: ANT-USDC for 47.8h, fees so far +14.02
- +5.66  experiment spread3: SOL-HYPE for 61.8h, fees so far +5.49
- +3.62  operator trades: zone short BTC
- +1.22  operator trades: zone short SOL
- +0.31  experiment spread3: cbBTC-USDC for 9.8h, fees so far +0.96
- -0.77  operator trades: zone long ETH
- -1.42  experiment trend_lp: ANT-USDC for 0.8h

## Consistency by book (all days so far)

| Book | days | total $ | avg $/day | days up | worst day |
|---|---|---|---|---|---|
| experiment unhedged | 3 | +93.89 | +31.30 | 2/3 | -12.21 |
| experiment fast_switch | 3 | +21.36 | +7.12 | 2/3 | -3.12 |
| experiment spread3 | 3 | +18.23 | +6.08 | 3/3 | +1.69 |
| operator attention (5 min) | 3 | +6.51 | +2.17 | 2/3 | -1.07 |
| carry book | 3 | +4.42 | +1.47 | 1/3 | -1.43 |
| fast farm (5 min) | 3 | -2.18 | -0.73 | 1/3 | -1.68 |
| short-term (closed trades) | 4 | -54.88 | -13.72 | 2/4 | -136.29 |
| operator (all) | 3 | -46.49 | -15.50 | 1/3 | -34.25 |
| experiment trend_lp | 3 | -51.70 | -17.23 | 1/3 | -46.36 |

## Which kinds of decision pay (all closed decisions)

| Decision | n | won | total $ | avg $ |
|---|---|---|---|---|
| short-term: (trend watch), exit 'trailing stop +135%' | 1 | 1/1 | +88.15 | +88.15 |
| experiment unhedged: LP (unhedged), exit 'day profit lock' | 1 | 1/1 | +45.55 | +45.55 |
| experiment unhedged: LP (unhedged), exit 'switched' | 3 | 3/3 | +33.99 | +11.33 |
| short-term: (narrative), exit 'trailing stop +102%' | 1 | 1/1 | +19.53 | +19.53 |
| short-term: (trend watch), exit 'trailing stop +58%' | 1 | 1/1 | +19.09 | +19.09 |
| short-term: (trend watch), exit 'trailing stop +57%' | 1 | 1/1 | +17.47 | +17.47 |
| experiment unhedged: LP (unhedged), exit 'closed' | 1 | 1/1 | +17.32 | +17.32 |
| short-term: (nio), exit 'trailing stop +24%' | 1 | 1/1 | +14.97 | +14.97 |
| experiment trend_lp: LP (unhedged), exit 'fees fading' | 3 | 2/3 | +14.97 | +4.99 |
| short-term: (nio), exit 'trailing stop +35%' | 1 | 1/1 | +13.50 | +13.50 |
| short-term: (nio), exit 'trailing stop +23%' | 1 | 1/1 | +12.54 | +12.54 |
| operator attention: LP (unhedged), exit 'switched' | 4 | 1/4 | +11.00 | +2.75 |
| short-term: (trend watch), exit 'trailing stop +32%' | 1 | 1/1 | +10.93 | +10.93 |
| experiment trend_lp: LP (unhedged), exit 'closed' | 2 | 1/2 | +10.91 | +5.46 |
| fast farm: LP (unhedged), exit 'day profit lock' | 2 | 2/2 | +10.87 | +5.44 |
| short-term: (trend watch), exit 'trailing stop +28%' | 1 | 1/1 | +10.48 | +10.48 |
| short-term: (trend watch), exit 'trailing stop +39%' | 1 | 1/1 | +10.40 | +10.40 |
| short-term: (trend watch), exit 'trailing stop +15%' | 1 | 1/1 | +9.52 | +9.52 |
| short-term: (narrative), exit 'trailing stop +29%' | 1 | 1/1 | +9.04 | +9.04 |
| short-term: (narrative), exit 'trailing stop +25%' | 1 | 1/1 | +8.36 | +8.36 |
| short-term: (trend watch), exit 'trailing stop +26%' | 1 | 1/1 | +7.54 | +7.54 |
| short-term: (trend watch), exit 'trailing stop +20%' | 1 | 1/1 | +7.30 | +7.30 |
| fast farm: LP (unhedged), exit 'switched' | 4 | 1/4 | +6.32 | +1.58 |
| short-term: (trend watch), exit 'trailing stop +16%' | 1 | 1/1 | +6.26 | +6.26 |
| short-term: (second wave), exit 'trailing stop +18%' | 1 | 1/1 | +5.78 | +5.78 |

## Lessons the long-term books act on (tracker_data/lessons.json)

48 LP decisions so far. Entry conditions = the pool's trading pace when we entered (spike >= 1.5x its 24h pace,
fading < 0.67x) and whether its story was in today's topics. 'avoid' blocks those entries; it needs >= 6 decisions, 2 pools, 2 days.

| Entry conditions | n | avg return | won | pools | days | $ | verdict |
|---|---|---|---|---|---|---|---|
| fading|story | 9 | +0.64% | 44% | 5 | 3 | +55.42 | learning |
| steady|story | 8 | +0.10% | 62% | 4 | 2 | +9.19 | favour |
| spike|no story | 3 | -0.50% | 0% | 3 | 3 | -14.85 | learning |
| steady|no story | 1 | -1.87% | 0% | 1 | 1 | -18.10 | learning |
| fading|no story | 2 | -1.17% | 0% | 1 | 2 | -20.43 | learning |
| spike|story | 11 | -0.24% | 36% | 4 | 2 | -21.22 | avoid |

Vehicle per token (unhedged LP vs LP + SOL short; switches once each has >= 3 decisions):

- SOL: LP + SOL short 2x avg -0.16%, LP (unhedged) 3x avg -0.94% (learning)
- ANT: LP (unhedged) 19x avg +0.70% (learning)
- MET: LP (unhedged) 1x avg -0.04% (learning)
- HYPE: LP (unhedged) 1x avg -2.56% (learning)
- SPCX: LP (unhedged) 1x avg -1.92% (learning)
- MU: LP (unhedged) 1x avg -0.80% (learning)
- ZEC: LP (unhedged) 3x avg -0.41% (learning)
- PUMP: LP + SOL short 1x avg -0.41% (learning)
- BRK.Bx: LP (unhedged) 3x avg +1.11%, LP + SOL short 1x avg +0.57% (learning)

Return by time held: 2-8h 16x avg +0.12%, <2h 21x avg -0.20%, >8h 11x avg +0.80%

## Short-term lessons (kind x market cap x news freshness; the live trader acts on these)

| Bucket | n | avg $ | won | coins | days | $ | verdict |
|---|---|---|---|---|---|---|---|
| trend watch|micro (<$100k)|older | 15 | +6.24 | 53% | 15 | 3 | +93.59 | learning |
| nio|None|older | 5 | +5.44 | 60% | 1 | 2 | +27.19 | learning |
| narrative|small ($100k-1M)|fresh | 1 | +19.53 | 100% | 1 | 1 | +19.53 | learning |
| fast|None|older | 3 | +0.32 | 67% | 3 | 2 | +0.97 | learning |
| lowcap|small ($100k-1M)|fresh | 2 | -0.33 | 50% | 2 | 1 | -0.66 | learning |
| second wave|small ($100k-1M)|fresh | 2 | -1.08 | 50% | 1 | 2 | -2.17 | learning |
| narrative|small ($100k-1M)|older | 4 | -0.65 | 50% | 4 | 2 | -2.60 | learning |
| second wave|micro (<$100k)|fresh | 2 | -1.44 | 50% | 1 | 2 | -2.89 | learning |
| narrative|micro (<$100k)|older | 2 | -2.40 | 50% | 2 | 2 | -4.80 | learning |
| second wave|mid ($1-10M)|older | 1 | -8.12 | 0% | 1 | 1 | -8.12 | learning |
| fast|mid ($1-10M)|fresh | 1 | -8.78 | 0% | 1 | 1 | -8.78 | learning |
| narrative|mid ($1-10M)|fresh | 1 | -9.00 | 0% | 1 | 1 | -9.00 | learning |
| viral|small ($100k-1M)|fresh | 1 | -10.14 | 0% | 1 | 1 | -10.14 | learning |
| narrative|None|older | 5 | -2.66 | 20% | 5 | 2 | -13.31 | learning |
| top story|small ($100k-1M)|older | 1 | -17.42 | 0% | 1 | 1 | -17.42 | learning |
| top story|micro (<$100k)|older | 2 | -9.09 | 0% | 1 | 2 | -18.18 | learning |
| viral|micro (<$100k)|fresh | 3 | -8.95 | 0% | 3 | 2 | -26.85 | learning |
| top story|mid ($1-10M)|older | 2 | -13.72 | 0% | 2 | 1 | -27.45 | learning |
| trend watch|small ($100k-1M)|older | 10 | -4.38 | 30% | 9 | 3 | -43.79 | avoid |

## Short-term lessons by coin age at the buy

| Coin age | n | avg $ | won | $ | verdict |
|---|---|---|---|---|---|
| 6-24h | 9 | -8.28 | 11% | -74.48 | avoid |
| 1-7 days | 11 | +6.50 | 55% | +71.51 | learning |
| over 30 days (old coin) | 11 | +3.47 | 64% | +38.16 | favour |
| 1-6h | 9 | -4.94 | 22% | -44.45 | avoid |
| 7-30 days | 7 | -4.35 | 29% | -30.48 | learning |

## Viral watch lessons (82 outcomes: real viral buys + every viral find shadow-traded under the viral rule)

| Condition | Value | n | avg return | won | verdict |
|---|---|---|---|---|---|
| views | 1-5M | 42 | -15.0% | 17% | avoid |
| views | 5M+ | 17 | -4.8% | 29% | avoid |
| views | under 1M (likes only) | 23 | -22.2% | 30% | avoid |
| post age | 6-24h | 17 | -28.7% | 29% | avoid |
| post age | over 24h | 62 | -12.2% | 21% | avoid |
| post age | under 6h | 3 | +7.4% | 33% | learning |
| coin 1h move | +30-100% | 7 | -2.6% | 29% | learning |
| coin 1h move | over +100% | 22 | -17.7% | 36% | learning |
| coin 1h move | under +30% | 53 | -15.3% | 17% | avoid |
| market cap | large (>$10M) | 2 | -6.2% | 50% | learning |
| market cap | micro (<$100k) | 68 | -16.5% | 21% | avoid |
| market cap | mid ($1-10M) | 1 | +25.1% | 100% | learning |
| market cap | small ($100k-1M) | 11 | -10.2% | 27% | avoid |
| creator wallet | mass launcher (> 50 launches) | 47 | -9.8% | 23% | avoid |
| creator wallet | normal | 35 | -21.7% | 23% | avoid |
| momentum at signal | dipping | 19 | -6.5% | 16% | avoid |
| momentum at signal | rising | 63 | -17.4% | 25% | avoid |
| coin age | 1-6h | 7 | -48.7% | 0% | learning |
| coin age | 1-7 days | 8 | +9.0% | 50% | learning |
| coin age | 6-24h | 8 | +25.8% | 50% | learning |
| coin age | 7-30 days | 10 | -3.1% | 30% | avoid |
| coin age | over 30 days (old coin) | 23 | -19.2% | 9% | avoid |
| coin age | under 1h | 16 | -36.0% | 25% | avoid |
| coin age | unknown | 10 | -10.9% | 20% | avoid |

A decision kind needs several winning days across different stories before it gets more money (evidence first).
