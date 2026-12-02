# Decision journal (updated 12-02 12:48 UTC)

What made and lost money, so we keep doing what pays consistently (owner 12-02). Paper books; $ net of costs.

## Today (2026-12-02): $ per book

| Book | $ today |
|---|---|
| experiment trend_lp | +11.73 |
| experiment unhedged | +10.84 |
| carry book | -0.62 |
| experiment fast_switch | -0.66 |
| experiment spread3 | -0.83 |
| operator (all) | -8.30 |
| fast farm (5 min) | -8.57 |
| short-term (closed trades) | -13.40 |

## Today's closed decisions, best first

- +17.32  experiment unhedged: BRK.Bx-SOL LP (unhedged) held 1.3h (exit: closed (rebuilt from hourly state))
- +17.32  experiment trend_lp: BRK.Bx-SOL LP (unhedged) held 1.3h (exit: closed (rebuilt from hourly state))
- +3.96  operator attention: BRK.Bx-SOL LP + SOL short held 3.8h, fees +1.75 (exit: closed (rebuilt from hourly state, approx: last hourly mark))
- +0.49  operator trades: zone long JUP (exit: profit lock)
- -0.09  operator trades: zone short ETH (exit: profit lock)
- -0.09  operator trades: zone long ZEC (exit: profit lock)
- -0.09  operator trades: zone long JUP (exit: profit lock)
- -0.31  operator hedged: SOL-HYPE LP + hedge held 2.6h, fees +0.02 (exit: closed (rebuilt from hourly state, approx: last hourly mark))
- -0.67  operator attention: BRK.Bx-SOL LP (unhedged) held 1.3h (exit: closed (rebuilt from hourly state, approx: last hourly mark))
- -0.68  operator attention: ANT-USDC LP (unhedged) held 1.6h (exit: closed (rebuilt from hourly state, approx: last hourly mark))
- -0.95  operator hedged: ZEC-USDC LP + hedge held 5.1h, fees +0.18 (exit: closed (rebuilt from hourly state, approx: last hourly mark))
- -6.41  experiment trend_lp: ZEC-USDC LP (unhedged) held 8.7h, fees +1.13 (exit: closed (rebuilt from hourly state))
- -13.40  short-term: Huss (narrative) (exit: stop-loss -27%)

## Open now (unrealized, best first)

- +7.79  fast farm (5 min): ANT-USDC for 1.8h, fees so far +0.40
- +5.35  experiment trend_lp: MET-SOL for 2.8h, fees so far +0.11
- +1.29  experiment fast_switch: ANT-USDC for 11.8h, fees so far +1.44
- +0.43  experiment spread3: ANT-USDC for 11.8h, fees so far +0.48
- +0.39  experiment spread3: ZEC-USDC for 11.8h, fees so far +0.37
- +0.30  experiment spread3: SOL-HYPE for 11.8h, fees so far +0.29
- +0.04  operator hedged: ANT-USDC for 11.8h, fees so far +0.14
- -0.36  operator trades: trend long xyz:NVDA
- -3.45  experiment unhedged: ANT-USDC for 10.8h, fees so far +1.59

## Consistency by book (all days so far)

| Book | days | total $ | avg $/day | days up | worst day |
|---|---|---|---|---|---|
| experiment trend_lp | 1 | +11.73 | +11.73 | 1/1 | +11.73 |
| experiment unhedged | 1 | +10.84 | +10.84 | 1/1 | +10.84 |
| carry book | 1 | -0.62 | -0.62 | 0/1 | -0.62 |
| experiment fast_switch | 1 | -0.66 | -0.66 | 0/1 | -0.66 |
| experiment spread3 | 1 | -0.83 | -0.83 | 0/1 | -0.83 |
| short-term (closed trades) | 2 | -12.27 | -6.13 | 1/2 | -13.40 |
| operator (all) | 1 | -8.30 | -8.30 | 0/1 | -8.30 |
| fast farm (5 min) | 1 | -8.57 | -8.57 | 0/1 | -8.57 |

## Which kinds of decision pay (all closed decisions)

| Decision | n | won | total $ | avg $ |
|---|---|---|---|---|
| experiment unhedged: LP (unhedged), exit 'closed' | 1 | 1/1 | +17.32 | +17.32 |
| experiment trend_lp: LP (unhedged), exit 'closed' | 2 | 1/2 | +10.91 | +5.46 |
| operator attention: LP + SOL short, exit 'closed' | 1 | 1/1 | +3.96 | +3.96 |
| short-term: (fast), exit 'wrong theme match' | 1 | 1/1 | +1.13 | +1.13 |
| operator trades: zone long, exit 'profit lock' | 3 | 1/3 | +0.31 | +0.10 |
| operator trades: zone short, exit 'profit lock' | 1 | 0/1 | -0.09 | -0.09 |
| operator hedged: LP + hedge, exit 'closed' | 2 | 0/2 | -1.26 | -0.63 |
| operator attention: LP (unhedged), exit 'closed' | 2 | 0/2 | -1.35 | -0.68 |
| short-term: (narrative), exit 'stop-loss -27%' | 1 | 0/1 | -13.40 | -13.40 |

A decision kind needs several winning days across different stories before it gets more money (evidence first).
