"""Question 148: design result against kept result of our own tests, copied by hand from RESEARCH.md (heading time in the name). python3 -I old.py"""
import random, statistics as st
A = [('12-28 02:27 trend near a 20-day high or low', 1.51, -.29), ('12-28 02:27 buy alts after BTC -2%', 1.24, .05), ('coin trend rule, 30 coins (126)', .77, .74), ('12-28 02:40 funding income', 1.78, .47), ('12-28 02:46 short young coins', 33, .6), ('12-28 04:52 buy SOL after -4%', 3.6, -.14),
     ('12-28 04:58 attention', 24, -11), ('12-28 05:01 against the crowd, own version', 24, 2.7), ('12-28 20:48 24-hour pair rule, 2026 -> 2016-25, after 8 bp', 37, 6.6), ('12-29 01:21 stock momentum, 2016-26 -> 1996-2015', .57, .70), ('12-29 02:12 crash brake, gain', .11, .03), ('12-29 02:17 three other stock rules, mean', .65, .35),
     ('12-29 07:05 slow market trend', .64, .29), ('12-29 19:01 Kalshi waiting bids, mean of three', 4.93, 1.36), ('81 dollar -> Bitcoin', .73, .37), ('82 credit -> Bitcoin, gain', .24, 0), ('84 coins without a jump', .74, -.31), ('85 month end', .13, .198), ('86 selling options', 2.34, .33), ('96 January losers', 3.22, 1.87), ('100 Upbit listings', 5.4, 1.9),
     ('75 good accounts', 10.4, 2.2), ('106 young against old coins', .86, -.30), ('108 pump shorts', 5.3, -5.46), ('120 calm stocks', .45, .31), ('126 funding filter, gain', .10, -.03), ('131 orders far under the market', 2.29, 1.09), ('145 NIO looser trigger, gain', 218, -120)]
B = [('80 option prices as a switch, gain', .05, .17), ('81 dollar -> Nasdaq', .32, .70), ('109 buying spikes', 3.62, -.94), ('128 No before deadlines', 5.3, 2.0)]
C = [('12-28 05:54 before holidays', .06, .05), ('12-28 06:37 Korean funds', 2.28, .25), ('12-29 04:04 stablecoins, gain', .67, -.16), ('12-29 04:37 share issuance', .20, -.01), ('12-29 05:51 insiders', .39, .03), ("12-29 06:05 each stock's own trend", .61, .42), ('12-29 07:13 leveraged funds snap back', 3.1, -1.2), ('12-29 07:14 flows into leveraged funds', .62, -.09), ('12-29 08:47 carry on whole markets', .71, .78), ('12-29 11:21 smaller when coins agree, gain', .27, -.11)]
random.seed(148)
def show(lab, X):
    r = sorted(k / d for _, d, k in X); q = st.quantiles(r, n=4); m = sorted(st.median(random.choices(r, k=len(r))) for _ in range(20000))
    print(f'{lab:34} {len(r):2} cases: median {st.median(r):+.2f} (range {m[1000]:+.2f} to {m[19000]:+.2f}), middle half {q[0]:+.2f} to {q[2]:+.2f}, above zero {sum(x > 0 for x in r)}, at least half left {sum(x >= .5 for x in r)}, mean cut to -1..1 {st.mean(max(-1, min(1, x)) for x in r):+.2f}')
for n, d, k in sorted(A, key=lambda x: -x[2] / x[1]): print(f'  {n:56} {d:7} -> {k:7}  {k / d:+.2f}')
show('(a) picked and read by plan', A); show('(b) read although mark missed', B); show('(c) best of the design half', C); show('all', A + B + C)
def has(w): return any(x in w for x in ('stock', 'Stock', 'January', 'month end', 'market trend', 'Kalshi', 'pair rule', 'crash brake'))
show('(a) coins', [x for x in A if not has(x[0])]); show('(a) stocks, markets, Kalshi', [x for x in A if has(x[0])]); show('(a) without changes to a rule', [x for x in A if 'gain' not in x[0]])
