# Decision journal (updated 12-04 12:16 UTC)

What made and lost money, so we keep doing what pays consistently (owner 12-02). Paper books; $ net of costs.

## Today (2026-12-04): $ per book

| Book | $ today |
|---|---|
| operator (all) | +9.51 |
| experiment fast_switch | +7.60 |
| experiment spread3 | +3.91 |
| carry book | -1.95 |
| experiment unhedged | -12.22 |
| experiment trend_lp | -24.09 |

## Today's closed decisions, best first

- +45.55  experiment unhedged: ANT-USDC LP (unhedged) held 22.0h, fees +30.68 (exit: day profit lock (day +$-10.62 vs best +$14.98))
- -0.19  experiment spread3: ZEC-USDC LP + hedge held 13.0h, fees +1.28 (exit: switched to cbBTC-USDC)
- -7.79  experiment trend_lp: MU-USDC LP (unhedged) held 8.0h, fees +0.94 (exit: fees fading (4h rate under half the 24h rate))
- -19.06  experiment trend_lp: SPCX-SOL LP (unhedged) held 2.0h, fees +0.15 (exit: switched to MU-USDC)

## Open now (unrealized, best first)

- +25.73  experiment fast_switch: ANT-USDC for 31.3h, fees so far +28.21
- +11.57  experiment spread3: ANT-USDC for 45.3h, fees so far +12.50
- +5.59  experiment spread3: SOL-HYPE for 59.3h, fees so far +5.39
- +3.03  operator trades: zone short BTC
- +2.74  experiment trend_lp: SOL-HYPE for 1.3h, fees so far +0.32
- +0.74  operator trades: zone long ETH
- +0.06  experiment spread3: cbBTC-USDC for 7.3h, fees so far +0.71
- -3.85  operator trades: zone short SOL

## Consistency by book (all days so far)

| Book | days | total $ | avg $/day | days up | worst day |
|---|---|---|---|---|---|
| experiment unhedged | 3 | +93.88 | +31.29 | 2/3 | -12.22 |
| experiment fast_switch | 3 | +16.94 | +5.65 | 2/3 | -3.12 |
| experiment spread3 | 3 | +16.47 | +5.49 | 3/3 | +1.69 |
| operator attention (5 min) | 2 | +7.58 | +3.79 | 2/2 | +1.93 |
| carry book | 3 | +2.60 | +0.87 | 1/3 | -1.95 |
| fast farm (5 min) | 2 | -0.67 | -0.33 | 1/2 | -1.68 |
| short-term (closed trades) | 3 | -26.67 | -8.89 | 2/3 | -136.29 |
| experiment trend_lp | 3 | -29.43 | -9.81 | 1/3 | -24.09 |
| operator (all) | 3 | -50.65 | -16.88 | 1/3 | -34.25 |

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
| operator attention: LP (unhedged), exit 'switched' | 3 | 1/3 | +13.08 | +4.36 |
| short-term: (nio), exit 'trailing stop +23%' | 1 | 1/1 | +12.54 | +12.54 |
| short-term: (trend watch), exit 'trailing stop +32%' | 1 | 1/1 | +10.93 | +10.93 |
| experiment trend_lp: LP (unhedged), exit 'closed' | 2 | 1/2 | +10.91 | +5.46 |
| short-term: (trend watch), exit 'trailing stop +28%' | 1 | 1/1 | +10.48 | +10.48 |
| short-term: (trend watch), exit 'trailing stop +39%' | 1 | 1/1 | +10.40 | +10.40 |
| short-term: (trend watch), exit 'trailing stop +15%' | 1 | 1/1 | +9.52 | +9.52 |
| fast farm: LP (unhedged), exit 'day profit lock' | 1 | 1/1 | +9.47 | +9.47 |
| fast farm: LP (unhedged), exit 'switched' | 3 | 1/3 | +9.26 | +3.09 |
| short-term: (narrative), exit 'trailing stop +29%' | 1 | 1/1 | +9.04 | +9.04 |
| short-term: (narrative), exit 'trailing stop +25%' | 1 | 1/1 | +8.36 | +8.36 |
| short-term: (trend watch), exit 'trailing stop +26%' | 1 | 1/1 | +7.54 | +7.54 |
| short-term: (trend watch), exit 'trailing stop +20%' | 1 | 1/1 | +7.30 | +7.30 |
| short-term: (trend watch), exit 'trailing stop +16%' | 1 | 1/1 | +6.26 | +6.26 |
| short-term: (second wave), exit 'trailing stop +18%' | 1 | 1/1 | +5.78 | +5.78 |

## Lessons the long-term books act on (tracker_data/lessons.json)

43 LP decisions so far. Entry conditions = the pool's trading pace when we entered (spike >= 1.5x its 24h pace,
fading < 0.67x) and whether its story was in today's topics. 'avoid' blocks those entries; it needs >= 6 decisions, 2 pools, 2 days.

| Entry conditions | n | avg return | won | pools | days | $ | verdict |
|---|---|---|---|---|---|---|---|
| fading|story | 9 | +0.64% | 44% | 5 | 3 | +55.42 | learning |
| steady|story | 4 | +0.28% | 75% | 2 | 1 | +11.83 | learning |
| spike|no story | 3 | -0.50% | 0% | 3 | 3 | -14.85 | learning |
| fading|no story | 2 | -1.17% | 0% | 1 | 2 | -20.43 | learning |
| spike|story | 11 | -0.24% | 36% | 4 | 2 | -21.22 | avoid |

Vehicle per token (unhedged LP vs LP + SOL short; switches once each has >= 3 decisions):

- SOL: LP + SOL short 2x avg -0.16%, LP (unhedged) 2x avg -0.47% (learning)
- ANT: LP (unhedged) 17x avg +0.76% (learning)
- MET: LP (unhedged) 1x avg -0.04% (learning)
- HYPE: LP (unhedged) 1x avg -2.56% (learning)
- SPCX: LP (unhedged) 1x avg -1.92% (learning)
- MU: LP (unhedged) 1x avg -0.80% (learning)
- PUMP: LP + SOL short 1x avg -0.41% (learning)
- BRK.Bx: LP (unhedged) 3x avg +1.11%, LP + SOL short 1x avg +0.57% (learning)
- ZEC: LP (unhedged) 1x avg -0.63% (learning)

Return by time held: 2-8h 13x avg +0.26%, <2h 19x avg -0.19%, >8h 11x avg +0.80%

## Short-term lessons (kind x market cap x news freshness; the live trader acts on these)

| Bucket | n | avg $ | won | coins | days | $ | verdict |
|---|---|---|---|---|---|---|---|
| trend watch|micro (<$100k)|older | 14 | +8.31 | 57% | 14 | 2 | +116.32 | favour |
| nio|None|older | 5 | +5.44 | 60% | 1 | 2 | +27.19 | learning |
| narrative|small ($100k-1M)|fresh | 1 | +19.53 | 100% | 1 | 1 | +19.53 | learning |
| fast|None|older | 3 | +0.32 | 67% | 3 | 2 | +0.97 | learning |
| narrative|small ($100k-1M)|older | 2 | -0.30 | 50% | 2 | 1 | -0.60 | learning |
| lowcap|small ($100k-1M)|fresh | 2 | -0.33 | 50% | 2 | 1 | -0.66 | learning |
| second wave|small ($100k-1M)|fresh | 2 | -1.08 | 50% | 1 | 2 | -2.17 | learning |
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
| trend watch|small ($100k-1M)|older | 9 | -4.48 | 33% | 8 | 2 | -40.31 | avoid |

## Short-term lessons by coin age at the buy

| Coin age | n | avg $ | won | $ | verdict |
|---|---|---|---|---|---|
| 6-24h | 9 | -8.28 | 11% | -74.48 | avoid |
| 1-7 days | 9 | +10.40 | 56% | +93.57 | favour |
| over 30 days (old coin) | 9 | +4.92 | 78% | +44.31 | favour |
| 1-6h | 9 | -4.94 | 22% | -44.45 | avoid |
| 7-30 days | 7 | -4.35 | 29% | -30.48 | learning |

## Viral watch lessons (64 outcomes: real viral buys + every viral find shadow-traded under the viral rule)

| Condition | Value | n | avg return | won | verdict |
|---|---|---|---|---|---|
| views | 1-5M | 31 | -14.1% | 19% | avoid |
| views | 5M+ | 12 | -8.2% | 25% | avoid |
| views | under 1M (likes only) | 21 | -23.5% | 33% | avoid |
| post age | 6-24h | 17 | -28.7% | 29% | avoid |
| post age | over 24h | 45 | -12.9% | 22% | avoid |
| post age | under 6h | 2 | +18.8% | 50% | learning |
| coin 1h move | +30-100% | 7 | -2.6% | 29% | learning |
| coin 1h move | over +100% | 22 | -17.7% | 36% | learning |
| coin 1h move | under +30% | 35 | -17.7% | 17% | avoid |
| market cap | micro (<$100k) | 55 | -16.8% | 24% | avoid |
| market cap | mid ($1-10M) | 1 | +25.1% | 100% | learning |
| market cap | small ($100k-1M) | 8 | -16.3% | 25% | learning |
| creator wallet | mass launcher (> 50 launches) | 33 | -8.5% | 27% | avoid |
| creator wallet | normal | 31 | -24.2% | 23% | avoid |
| momentum at signal | dipping | 11 | -10.3% | 18% | avoid |
| momentum at signal | rising | 53 | -17.3% | 26% | avoid |
| coin age | 1-6h | 7 | -48.7% | 0% | learning |
| coin age | 1-7 days | 7 | +5.3% | 43% | learning |
| coin age | 6-24h | 8 | +25.8% | 50% | learning |
| coin age | 7-30 days | 7 | -0.0% | 43% | learning |
| coin age | over 30 days (old coin) | 11 | -24.9% | 0% | avoid |
| coin age | under 1h | 14 | -39.1% | 29% | avoid |
| coin age | unknown | 10 | -10.9% | 20% | avoid |

A decision kind needs several winning days across different stories before it gets more money (evidence first).
