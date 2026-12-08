# Decision journal (updated 12-08 01:36 UTC)

What made and lost money, so we keep doing what pays consistently (owner 12-02). Paper books; $ net of costs.

## Today (2026-12-08): $ per book

| Book | $ today |
|---|---|
| experiment unhedged_park | +0.38 |
| experiment spread3 | +0.16 |
| carry book | +0.16 |
| fast farm (5 min) | +0.02 |
| operator attention (5 min) | +0.01 |
| operator (all) | -0.07 |
| experiment trend_lp | -1.52 |
| experiment unhedged | -1.59 |
| experiment fast_switch | -4.26 |

## Today's closed decisions, best first

- +0.09  experiment fast_switch: ANT-USDC LP + hedge held 10.0h, fees +4.69 (exit: switched to ANT-USDC)
- -1.80  operator attention (5 min): SPCX-SOL LP + SOL short held 1.7h, fees +0.08 (exit: trading fading (last hour 27% of the 24h pace))
- -2.91  fast farm (5 min): SPCX-SOL LP + SOL short held 1.7h, fees +0.11 (exit: trading fading (last hour 27% of the 24h pace))
- -13.80  experiment unhedged_park: ANT-USDC LP (unhedged) held 10.0h, fees +5.96 (exit: switched to ANT-USDC)

## Open now (unrealized, best first)

- +18.19  operator trades: zone short SOL
- +2.62  experiment spread3: ANT-USDC for 11.6h, fees so far +3.37
- +0.33  operator hedged: ANT-USDC for 11.6h, fees so far +0.43
- -0.07  operator hedged: ANT-USDC for 2.6h, fees so far +0.01
- -0.48  experiment spread3: SOL-HYPE for 5.6h, fees so far +0.17
- -0.57  experiment spread3: ANT-USDC for 2.6h, fees so far +0.10
- -1.53  experiment trend_lp: SOL-USDC for 0.6h
- -1.54  experiment unhedged_park: ANT-USDC for 0.6h
- -1.60  experiment unhedged: ANT-USDC for 0.6h
- -2.00  experiment fast_switch: ANT-USDC for 0.6h
- -2.85  operator attention (5 min): MU-USDC for 0.8h, fees so far +0.01
- -4.08  fast farm (5 min): MU-USDC for 0.8h, fees so far +0.02

## Consistency by book (all days so far)

| Book | days | total $ | avg $/day | days up | worst day |
|---|---|---|---|---|---|
| experiment unhedged | 7 | +62.82 | +8.97 | 2/7 | -12.94 |
| experiment unhedged_park | 7 | +27.90 | +3.99 | 3/7 | -40.43 |
| experiment fast_switch | 7 | +21.88 | +3.13 | 3/7 | -12.92 |
| experiment spread3 | 7 | +19.06 | +2.72 | 6/7 | -6.64 |
| carry book | 7 | +18.66 | +2.67 | 5/7 | -11.16 |
| experiment trend_lp | 7 | +17.77 | +2.54 | 3/7 | -14.50 |
| operator attention (5 min) | 7 | -30.33 | -4.33 | 4/7 | -45.03 |
| fast farm (5 min) | 7 | -76.78 | -10.97 | 2/7 | -72.90 |
| operator (all) | 7 | -86.34 | -12.33 | 2/7 | -39.27 |
| short-term (closed trades) | 7 | -104.49 | -14.93 | 3/7 | -136.29 |

## Which kinds of decision pay (all closed decisions)

| Decision | n | won | total $ | avg $ |
|---|---|---|---|---|
| short-term: (trend watch), exit 'trailing stop +135%' | 1 | 1/1 | +88.15 | +88.15 |
| experiment trend_lp: LP (unhedged), exit 'fees fading' | 7 | 4/7 | +68.53 | +9.79 |
| short-term: (trend watch), exit 'trailing stop +41%' | 1 | 1/1 | +34.55 | +34.55 |
| experiment unhedged: LP (unhedged), exit 'switched' | 3 | 3/3 | +33.99 | +11.33 |
| experiment fast_switch: LP + hedge, exit 'switched' | 13 | 4/13 | +25.82 | +1.99 |
| short-term: (trend watch), exit 'trailing stop +15%' | 3 | 3/3 | +21.78 | +7.26 |
| short-term: (lowcap), exit 'trailing stop +47%' | 1 | 1/1 | +21.14 | +21.14 |
| experiment unhedged_park: LP (unhedged), exit 'day profit lock' | 2 | 1/2 | +20.05 | +10.02 |
| short-term: (narrative), exit 'trailing stop +102%' | 1 | 1/1 | +19.53 | +19.53 |
| experiment spread3: LP + hedge, exit 'switched' | 22 | 7/22 | +19.44 | +0.88 |
| short-term: (trend watch), exit 'trailing stop +58%' | 1 | 1/1 | +19.09 | +19.09 |
| short-term: (trend watch), exit 'trailing stop +57%' | 1 | 1/1 | +17.47 | +17.47 |
| experiment unhedged: LP (unhedged), exit 'closed' | 1 | 1/1 | +17.32 | +17.32 |
| short-term: (trend watch), exit 'trailing stop +17%' | 1 | 1/1 | +16.90 | +16.90 |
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
| short-term: (trend watch), exit 'trailing stop +32%' | 1 | 1/1 | +10.93 | +10.93 |

## Lessons the long-term books act on (tracker_data/lessons.json)

125 LP decisions so far. Entry conditions = the pool's trading pace when we entered (spike >= 1.5x its 24h pace,
fading < 0.67x) and whether its story was in today's topics. 'avoid' blocks those entries; it needs >= 6 decisions, 2 pools, 2 days.

| Entry conditions | n | avg return | won | pools | days | $ | verdict |
|---|---|---|---|---|---|---|---|
| fading|story | 22 | +0.89% | 45% | 8 | 7 | +161.40 | learning |
| spike|no story | 9 | -0.08% | 22% | 7 | 5 | -13.82 | avoid |
| steady|no story | 11 | -0.21% | 27% | 5 | 3 | -20.32 | avoid |
| fading|no story | 20 | -0.32% | 15% | 10 | 5 | -40.31 | avoid |
| spike|story | 28 | -0.23% | 21% | 8 | 6 | -45.53 | avoid |
| steady|story | 19 | -0.37% | 42% | 6 | 5 | -66.16 | learning |

Vehicle per token (unhedged LP vs LP + SOL short; switches once each has >= 3 decisions):

- SOL: LP + SOL short 2x avg -0.16%, LP (unhedged) 7x avg +0.33% (learning)
- ANT: LP (unhedged) 32x avg +0.57% (learning)
- ZEC: LP (unhedged) 12x avg -1.05% (learning)
- MET: LP (unhedged) 2x avg -0.58%, LP + SOL short 1x avg +2.40% (learning)
- HYPE: LP (unhedged) 5x avg -0.87% (learning)
- SPCX: LP (unhedged) 2x avg -1.45%, LP + SOL short 5x avg -0.38% (learning)
- MU: LP (unhedged) 1x avg -0.80% (learning)
- cbBTC: LP (unhedged) 2x avg -0.11% (learning)
- JUP: LP + SOL short 3x avg -0.11% (learning)
- NVDA: LP (unhedged) 5x avg -0.28% (learning)
- PUMP: LP + SOL short 1x avg -0.41% (learning)
- BRK.Bx: LP (unhedged) 3x avg +1.11%, LP + SOL short 1x avg +0.57% (learning)

Return by time held: 2-8h 35x avg -0.07%, <2h 50x avg -0.22%, >8h 40x avg +0.51%

## Short-term lessons (kind x market cap x news freshness; the live trader acts on these)

| Bucket | n | avg $ | won | coins | days | $ | verdict |
|---|---|---|---|---|---|---|---|
| nio|None|older | 14 | +3.09 | 57% | 1 | 6 | +43.32 | learning |
| lowcap|small ($100k-1M)|fresh | 8 | +2.61 | 62% | 6 | 4 | +20.87 | favour |
| narrative|small ($100k-1M)|fresh | 1 | +19.53 | 100% | 1 | 1 | +19.53 | learning |
| narrative|small ($100k-1M)|older | 8 | +2.10 | 62% | 6 | 4 | +16.81 | favour |
| narrative|micro (<$100k)|older | 3 | +0.92 | 67% | 3 | 3 | +2.76 | learning |
| fast|None|older | 3 | +0.32 | 67% | 3 | 2 | +0.97 | learning |
| trend watch|micro (<$100k)|older | 42 | +0.02 | 38% | 35 | 6 | +0.64 | learning |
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
| 1-7 days | 32 | -0.42 | 38% | -13.43 | learning |
| over 30 days (old coin) | 33 | +2.96 | 61% | +97.53 | favour |
| 1-6h | 9 | -4.94 | 22% | -44.45 | avoid |
| 7-30 days | 10 | -4.72 | 30% | -47.21 | avoid |
| under 1h | 2 | -11.72 | 0% | -23.44 | learning |

## Viral watch lessons (268 outcomes: real viral buys + every viral find shadow-traded under the viral rule)

| Condition | Value | n | avg return | won | verdict |
|---|---|---|---|---|---|
| views | 1-5M | 106 | -17.4% | 22% | avoid |
| views | 5M+ | 45 | -11.7% | 31% | avoid |
| views | under 1M (likes only) | 117 | -11.9% | 34% | avoid |
| post age | 6-24h | 36 | -19.8% | 33% | avoid |
| post age | over 24h | 172 | -12.5% | 28% | avoid |
| post age | under 6h | 13 | -39.5% | 8% | avoid |
| post age | unknown | 47 | -8.3% | 34% | avoid |
| coin 1h move | +30-100% | 38 | -13.4% | 26% | avoid |
| coin 1h move | over +100% | 74 | -26.5% | 24% | avoid |
| coin 1h move | under +30% | 156 | -8.3% | 31% | avoid |
| market cap | large (>$10M) | 4 | -6.1% | 25% | learning |
| market cap | micro (<$100k) | 186 | -17.0% | 26% | avoid |
| market cap | mid ($1-10M) | 8 | -8.3% | 38% | learning |
| market cap | small ($100k-1M) | 23 | -5.8% | 39% | learning |
| market cap | unknown | 47 | -8.3% | 34% | avoid |
| creator wallet | mass launcher (> 50 launches) | 113 | -11.4% | 26% | avoid |
| creator wallet | normal | 155 | -16.0% | 31% | avoid |
| momentum at signal | dipping | 52 | -11.8% | 23% | avoid |
| momentum at signal | rising | 216 | -14.6% | 30% | avoid |
| coin age | 1-6h | 12 | -42.2% | 8% | avoid |
| coin age | 1-7 days | 31 | -1.7% | 42% | learning |
| coin age | 6-24h | 19 | -0.1% | 32% | avoid |
| coin age | 7-30 days | 27 | -7.6% | 30% | avoid |
| coin age | over 30 days (old coin) | 64 | -12.1% | 28% | avoid |
| coin age | under 1h | 58 | -29.8% | 22% | avoid |
| coin age | unknown | 57 | -8.8% | 32% | avoid |

A decision kind needs several winning days across different stories before it gets more money (evidence first).
