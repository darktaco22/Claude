"""Question 114. python3 -I test.py <old spot folder> <young folder>"""
import contextlib, datetime as D, io, os, sys
import numpy as np
H_ = os.path.dirname(os.path.abspath(__file__)); A, Y_ = sys.argv[1:3]
def part(path, argv, end, name):
    g = {'__file__': path, '__name__': 'x'}; sys.argv = argv
    with contextlib.redirect_stdout(io.StringIO()): exec(open(path).read().split(end)[0], g)
    return g
g = part(H_ + '/../trendold/test.py', ['x', A], "a, z = dn(2018, 1)", 'old'); y1 = g['y'] if 'y' in g else g['run'](g['H']); a1 = [D.date(2017, 8, 1) + D.timedelta(k) for k in range(len(y1))]
g = part(H_ + '/../trendwide/test.py', ['x', Y_, 'design'], "a, c, z = dn(2021, 1)", 'new'); T, big = g['answers'](30); y2, _, _ = g['run'](T, big); d0 = next(D.date(2019, 1, 1) + D.timedelta(k) for k in range(1500) if g['dn'](*(lambda q: (q.year, q.month))(D.date(2019, 1, 1) + D.timedelta(k))) == 0) if False else None
base = g['dn'](2021, 1); a2 = [D.date(2021, 1, 1) + D.timedelta(k - base) for k in range(len(y2))]
S = [(d, x) for d, x in zip(a1, y1) if D.date(2018, 1, 1) <= d < D.date(2020, 9, 1)] + [(d, x) for d, x in zip(a2, y2) if D.date(2020, 9, 1) <= d < D.date(2026, 12, 1)]; day = np.array([s[0] for s in S]); y = np.nan_to_num(np.array([s[1] for s in S])); n = len(y); cut = int(np.argmax(day >= D.date(2023, 1, 1)))
def show(x): v = np.cumprod(1 + x); return f'per risk {x.mean() / x.std(ddof=1) * 365 ** .5:+.2f}  $ a day {1000 * x.mean():+.2f}  worst drop {(1 - v / np.maximum.accumulate(v)).max():.0%}'
P = {'2018-22': slice(0, cut), '2023-26': slice(cut, n), 'all': slice(0, n)}; print('days', n, day[0], day[-1])
for k, s in P.items(): print(f'steady 1x {k:8s}', show(y[s]))
v = np.cumprod(1 + y); under = 1 - v / np.maximum.accumulate(v); print('share of days by distance under the high:', {f'{a}-{b}%': f'{np.mean((under >= a / 100) & (under < b / 100)):.0%}' for a, b in ((0, 5), (5, 10), (10, 15), (15, 100))})
print('\na) next days after the close, in $ a day per $1,000')
for hz in (30, 90):
    f = np.array([y[i + 1:i + 1 + hz].mean() * 1000 if i + hz < n else np.nan for i in range(n)])
    for lo, hi in ((0, 5), (5, 10), (10, 15), (15, 100)):
        r = []
        for k, s in P.items():
            m = np.zeros(n, bool); m[s] = True; m &= (under >= lo / 100) & (under < hi / 100) & np.isfinite(f)
            if not m.any(): r.append(f'{k}: -'); continue
            bl = np.array([f[m & (np.arange(n) // 90 == b)].mean() for b in np.unique(np.arange(n)[m] // 90)]); r.append(f'{k}: {f[m].mean():+.2f} ({m.sum()} days, {len(bl)} blocks, spread {bl.std(ddof=1) / len(bl) ** .5 if len(bl) > 1 else 0:.2f})')
        print(f'  {hz} days, {lo}-{hi}% under:', ' | '.join(r))
def brake(y, lim, out=90):
    w = np.ones(len(y)); peak = val = 1.; off = -1; c = 0
    for i in range(len(y)):
        if i < off: w[i] = 0; continue
        if i == off: peak = val = 1.
        val *= 1 + y[i]; peak = max(peak, val)
        if val < peak * (1 - lim): off = i + 1 + out; c += 1
    return w, c
print('\nb) brakes')
for lim in (.10, .15, .20, .25):
    for k, s in P.items(): w, c = brake(y[s], lim); print(f'  {lim:.0%} {k:8s} acted {c}x, out {np.mean(w == 0):.0%} of days:', show(y[s] * w - .0004 * np.abs(np.diff(np.concatenate([[1], w])))))
print('\nc) bigger after a fall')
for k, s in P.items():
    x = y[s]; vv = np.cumprod(1 + x); u = 1 - vv / np.maximum.accumulate(vv); w = np.ones(len(x)); w[1:] = np.where(u[:-1] >= .10, 1.5, 1); z = x * w - .0006 * np.abs(np.diff(np.concatenate([[1], w]))); print(f'  {k:8s} average size {w.mean():.2f}:', show(z), '| steady', show(x * w.mean()))
