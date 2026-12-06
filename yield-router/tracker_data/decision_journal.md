# Decision journal (updated 12-06 11:25 UTC)

What made and lost money, so we keep doing what pays consistently (owner 12-02). Paper books; $ net of costs.

## Today (2026-12-06): $ per book

| Book | $ today |
|---|---|
| experiment trend_lp | +39.58 |
| short-term (closed trades) | +0.39 |
| fast farm (5 min) | -0.15 |
| carry book | -1.74 |
| experiment spread3 | -2.75 |
| experiment unhedged | -4.99 |
| experiment unhedged_park | -4.99 |
| experiment fast_switch | -6.76 |
| operator attention (5 min) | -7.49 |
| operator (all) | -28.56 |

## Today's closed decisions, best first

- +19.99  experiment trend_lp: SOL-HYPE LP (unhedged) held 4.0h, fees +0.33 (exit: fees fading (4h rate under half the 24h rate))
- +19.64  experiment trend_lp: SOL-USDC LP (unhedged) held 7.0h, fees +1.07 (exit: switched to SOL-HYPE)
- +10.82  short-term: CLAUDIA (fast) (exit: trailing stop +26%)
- +10.09  short-term: QST (narrative) (exit: trailing stop +18%)
- +6.30  experiment fast_switch: ZEC-USDC LP + hedge held 24.0h, fees +10.85 (exit: switched to cbBTC-USDC)
- +5.16  experiment spread3: cbBTC-USDC LP + hedge held 49.0h, fees +7.33 (exit: switched to SOL-HYPE)
- +2.74  fast farm (5 min): JUP-SOL LP + SOL short held 0.5h, fees +0.02 (exit: switched to NVDA-USDC)
- +1.94  operator attention (5 min): JUP-SOL LP + SOL short held 0.7h, fees +0.01 (exit: switched to ZEC-USDC)
- +0.02  experiment spread3: cbBTC-SOL LP + hedge held 13.0h, fees +1.49 (exit: switched to SOL-USDC)
- -1.25  experiment spread3: SOL-USDC LP + hedge held 8.0h, fees +0.23 (exit: switched to SOL-USDC)
- -1.40  short-term: NIO (nio) (exit: time limit 12h)
- -2.95  fast farm (5 min): NVDA-USDC LP (unhedged) held 0.0h (exit: day profit lock (day +$1.26 vs best +$5.11))
- -2.98  operator attention (5 min): SPCX-SOL LP + SOL short held 1.8h, fees +0.08 (exit: switched to SOL-USDC)
- -4.09  operator attention (5 min): ZEC-USDC LP (unhedged) held 4.0h, fees +0.77 (exit: trading fading (last hour 23% of the 24h pace))
- -4.26  experiment fast_switch: cbBTC-USDC LP + hedge held 2.0h, fees +0.33 (exit: switched to ZEC-USDC)
- -6.17  operator attention (5 min): JUP-SOL LP + SOL short held 0.6h (exit: rotated to 'zcash')
- -8.94  short-term: BRO (trend watch) (exit: stop-loss -20%)
- -10.18  short-term: BITCOPE (trend watch) (exit: stop-loss -28%)

## Open now (unrealized, best first)

- +15.63  operator trades: zone short SOL
- +3.57  experiment spread3: ZEC-USDC for 35.4h, fees so far +4.46
- +2.16  operator attention (5 min): SOL-USDC for 1.5h, fees so far +0.31
- -0.42  experiment fast_switch: ZEC-USDC for 8.4h, fees so far +1.56
- -0.55  experiment spread3: SOL-HYPE for 5.4h, fees so far +0.13
- -0.64  experiment spread3: SOL-USDC for 1.4h, fees so far +0.03
- -1.55  experiment trend_lp: SOL-USDC for 0.4h
- -11.49  operator trades: zone short ETH
- -13.89  operator trades: zone short JUP
- -17.51  experiment unhedged: ZEC-USDC for 34.4h, fees so far +17.44
- -17.51  experiment unhedged_park: ZEC-USDC for 34.4h, fees so far +17.44

## Consistency by book (all days so far)

| Book | days | total $ | avg $/day | days up | worst day |
|---|---|---|---|---|---|
| experiment unhedged | 5 | +76.44 | +15.29 | 2/5 | -12.51 |
| experiment unhedged_park | 5 | +76.44 | +15.29 | 2/5 | -12.51 |
| experiment fast_switch | 5 | +34.21 | +6.84 | 3/5 | -6.76 |
| experiment trend_lp | 5 | +33.11 | +6.62 | 3/5 | -14.50 |
| experiment spread3 | 5 | +22.73 | +4.55 | 4/5 | -2.75 |
| carry book | 5 | +9.18 | +1.84 | 2/5 | -11.16 |
| operator attention (5 min) | 5 | -1.06 | -0.21 | 2/5 | -7.49 |
| fast farm (5 min) | 5 | -3.99 | -0.80 | 1/5 | -1.73 |
| operator (all) | 5 | -70.27 | -14.05 | 2/5 | -34.25 |
| short-term (closed trades) | 6 | -127.40 | -21.23 | 3/6 | -136.29 |

## Which kinds of decision pay (all closed decisions)

| Decision | n | won | total $ | avg $ |
|---|---|---|---|---|
| short-term: (trend watch), exit 'trailing stop +135%' | 1 | 1/1 | +88.15 | +88.15 |
| experiment trend_lp: LP (unhedged), exit 'fees fading' | 6 | 4/6 | +80.26 | +13.38 |
| experiment unhedged: LP (unhedged), exit 'day profit lock' | 1 | 1/1 | +45.55 | +45.55 |
| experiment unhedged_park: LP (unhedged), exit 'day profit lock' | 1 | 1/1 | +45.55 | +45.55 |
| experiment fast_switch: LP + hedge, exit 'switched' | 8 | 3/8 | +36.58 | +4.57 |
| experiment unhedged: LP (unhedged), exit 'switched' | 3 | 3/3 | +33.99 | +11.33 |
| experiment unhedged_park: LP (unhedged), exit 'switched' | 3 | 3/3 | +33.99 | +11.33 |
| experiment spread3: LP + hedge, exit 'switched' | 14 | 5/14 | +22.29 | +1.59 |
| short-term: (lowcap), exit 'trailing stop +47%' | 1 | 1/1 | +21.14 | +21.14 |
| short-term: (narrative), exit 'trailing stop +102%' | 1 | 1/1 | +19.53 | +19.53 |
| short-term: (trend watch), exit 'trailing stop +58%' | 1 | 1/1 | +19.09 | +19.09 |
| short-term: (trend watch), exit 'trailing stop +57%' | 1 | 1/1 | +17.47 | +17.47 |
| experiment unhedged: LP (unhedged), exit 'closed' | 1 | 1/1 | +17.32 | +17.32 |
| operator trades: zone short, exit 'target' | 2 | 2/2 | +16.38 | +8.19 |
| short-term: (trend watch), exit 'trailing stop +15%' | 2 | 2/2 | +15.41 | +7.71 |
| short-term: (nio), exit 'trailing stop +24%' | 1 | 1/1 | +14.97 | +14.97 |
| short-term: (nio), exit 'trailing stop +35%' | 1 | 1/1 | +13.50 | +13.50 |
| short-term: (nio), exit 'trailing stop +20%' | 1 | 1/1 | +12.92 | +12.92 |
| short-term: (nio), exit 'trailing stop +23%' | 1 | 1/1 | +12.54 | +12.54 |
| short-term: (trend watch), exit 'trailing stop +13%' | 2 | 2/2 | +11.44 | +5.72 |
| operator attention: LP (unhedged), exit 'switched' | 4 | 1/4 | +11.00 | +2.75 |
| short-term: (trend watch), exit 'trailing stop +32%' | 1 | 1/1 | +10.93 | +10.93 |
| experiment trend_lp: LP (unhedged), exit 'closed' | 2 | 1/2 | +10.91 | +5.46 |
| short-term: (fast), exit 'trailing stop +26%' | 1 | 1/1 | +10.82 | +10.82 |
| short-term: (trend watch), exit 'trailing stop +28%' | 1 | 1/1 | +10.48 | +10.48 |

## Lessons the long-term books act on (tracker_data/lessons.json)

76 LP decisions so far. Entry conditions = the pool's trading pace when we entered (spike >= 1.5x its 24h pace,
fading < 0.67x) and whether its story was in today's topics. 'avoid' blocks those entries; it needs >= 6 decisions, 2 pools, 2 days.

| Entry conditions | n | avg return | won | pools | days | $ | verdict |
|---|---|---|---|---|---|---|---|
| fading|story | 16 | +1.18% | 50% | 7 | 5 | +161.72 | learning |
| spike|story | 14 | +0.29% | 43% | 5 | 4 | +44.28 | learning |
| steady|no story | 3 | +0.69% | 67% | 2 | 2 | +21.53 | learning |
| steady|story | 14 | -0.01% | 57% | 5 | 4 | +3.76 | learning |
| spike|no story | 6 | -0.36% | 0% | 5 | 5 | -19.94 | avoid |
| fading|no story | 7 | -0.26% | 29% | 5 | 4 | -21.62 | avoid |

Vehicle per token (unhedged LP vs LP + SOL short; switches once each has >= 3 decisions):

- SOL: LP + SOL short 2x avg -0.16%, LP (unhedged) 5x avg +0.23% (learning)
- ANT: LP (unhedged) 24x avg +1.10% (learning)
- MET: LP (unhedged) 1x avg -0.04% (learning)
- HYPE: LP (unhedged) 1x avg -2.56% (learning)
- SPCX: LP (unhedged) 1x avg -1.92%, LP + SOL short 1x avg -0.43% (learning)
- MU: LP (unhedged) 1x avg -0.80% (learning)
- ZEC: LP (unhedged) 5x avg -0.47% (learning)
- cbBTC: LP (unhedged) 2x avg -0.11% (learning)
- JUP: LP + SOL short 3x avg -0.11% (learning)
- PUMP: LP + SOL short 1x avg -0.41% (learning)
- NVDA: LP (unhedged) 1x avg -0.30% (learning)
- BRK.Bx: LP (unhedged) 3x avg +1.11%, LP + SOL short 1x avg +0.57% (learning)

Return by time held: 2-8h 24x avg +0.18%, <2h 28x avg -0.19%, >8h 24x avg +1.37%

## Short-term lessons (kind x market cap x news freshness; the live trader acts on these)

| Bucket | n | avg $ | won | coins | days | $ | verdict |
|---|---|---|---|---|---|---|---|
| nio|None|older | 11 | +2.49 | 45% | 1 | 5 | +27.43 | learning |
| narrative|small ($100k-1M)|fresh | 1 | +19.53 | 100% | 1 | 1 | +19.53 | learning |
| trend watch|micro (<$100k)|older | 30 | +0.44 | 40% | 26 | 5 | +13.15 | learning |
| lowcap|small ($100k-1M)|fresh | 6 | +1.34 | 50% | 6 | 3 | +8.05 | learning |
| narrative|micro (<$100k)|older | 3 | +0.92 | 67% | 3 | 3 | +2.76 | learning |
| fast|None|older | 3 | +0.32 | 67% | 3 | 2 | +0.97 | learning |
| narrative|small ($100k-1M)|older | 7 | +0.08 | 57% | 5 | 3 | +0.55 | learning |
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
| 1-7 days | 24 | +1.13 | 42% | +27.09 | learning |
| over 30 days (old coin) | 27 | +0.98 | 56% | +26.55 | favour |
| 1-6h | 9 | -4.94 | 22% | -44.45 | avoid |
| 7-30 days | 10 | -4.72 | 30% | -47.21 | avoid |

## Viral watch lessons (169 outcomes: real viral buys + every viral find shadow-traded under the viral rule)

| Condition | Value | n | avg return | won | verdict |
|---|---|---|---|---|---|
| views | 1-5M | 73 | -18.1% | 19% | avoid |
| views | 5M+ | 30 | -9.9% | 33% | avoid |
| views | under 1M (likes only) | 66 | -16.7% | 30% | avoid |
| post age | 6-24h | 29 | -25.2% | 31% | avoid |
| post age | over 24h | 114 | -14.4% | 25% | avoid |
| post age | under 6h | 4 | -1.7% | 25% | learning |
| post age | unknown | 22 | -15.6% | 27% | avoid |
| coin 1h move | +30-100% | 21 | -13.5% | 24% | avoid |
| coin 1h move | over +100% | 44 | -28.4% | 30% | avoid |
| coin 1h move | under +30% | 104 | -11.5% | 25% | avoid |
| market cap | large (>$10M) | 2 | -6.2% | 50% | learning |
| market cap | micro (<$100k) | 124 | -17.4% | 24% | avoid |
| market cap | mid ($1-10M) | 4 | -13.7% | 25% | learning |
| market cap | small ($100k-1M) | 17 | -9.0% | 35% | learning |
| market cap | unknown | 22 | -15.6% | 27% | avoid |
| creator wallet | mass launcher (> 50 launches) | 82 | -10.1% | 26% | avoid |
| creator wallet | normal | 87 | -21.8% | 26% | avoid |
| momentum at signal | dipping | 32 | -12.7% | 16% | avoid |
| momentum at signal | rising | 137 | -16.9% | 28% | avoid |
| coin age | 1-6h | 9 | -51.8% | 0% | avoid |
| coin age | 1-7 days | 25 | -3.2% | 40% | learning |
| coin age | 6-24h | 15 | +8.2% | 40% | learning |
| coin age | 7-30 days | 18 | -8.6% | 28% | avoid |
| coin age | over 30 days (old coin) | 39 | -14.0% | 18% | avoid |
| coin age | under 1h | 31 | -37.0% | 26% | avoid |
| coin age | unknown | 32 | -14.1% | 25% | avoid |

A decision kind needs several winning days across different stories before it gets more money (evidence first).
