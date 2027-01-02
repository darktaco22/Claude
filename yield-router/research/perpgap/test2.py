"""Question 134: question 133's pick without coins in free fall. python3 -I test2.py <hourly folder> <data folder> design | kept <fall>"""
import os, sys
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'test.py')).read(); i = src.index("if MODE == 'design':"); exec(src[:i])
ALL = S; top7 = {}
for s, v in ALL.items():                                                            # highest close of the last 168 hours, this hour included
    c = np.nan_to_num(v[2]); top7[s] = np.lib.stride_tricks.sliding_window_view(np.concatenate([np.zeros(167), c]), 168).max(1)
def only(fall):
    global S; S = {s: (v[0], v[1], v[2], v[3] & (np.nan_to_num(v[2]) > (1 - fall) * top7[s]), v[4]) for s, v in ALL.items()}
def less_btc(R, a, b):
    ev = collections.defaultdict(list)
    for x in R:
        if a * 24 <= x[0] < b * 24 and np.isfinite(BT[x[1]] / BT[x[0]]): ev[x[0] // 24].append(x[2] - BT[x[1]] / BT[x[0]] + 1)
    e = np.array([np.mean(q) for q in ev.values()]); print(f'  after Bitcoin\'s move: by day {e.mean():+.2%}, t {e.mean() / e.std(ddof=1) * len(e) ** .5:.1f}; by trade {np.mean([x for q in ev.values() for x in q]):+.2%}')
if MODE == 'design':
    for fall in (1., .5, .3): only(fall); R = book(1, .003, 24); show('as before' if fall == 1 else f'not {fall:.0%} under the high', R, dn(2020, 10, 1), dn(2024, 1, 1)); less_btc(R, dn(2020, 10, 1), dn(2024, 1, 1))
else:
    only(float(sys.argv[4])); a, b = dn(2024, 1, 1), min(nd, dn(2026, 12, 1)); R = book(1, .003, 24); y, mo = show('kept', R, a, b); less_btc(R, a, b); print(f'  without the best day {1000 * (y.sum() - y.max()) / len(y):+.2f}, without the best month {1000 * (y.sum() - max(mo.values())) / len(y):+.2f} $ a day'); show('kept, one hour later', book(1, .003, 24, 1), a, b)
