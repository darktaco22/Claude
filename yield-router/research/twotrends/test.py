"""Question 125. python3 -I test.py <old spot folder> <young folder> <fund file>"""
import csv, datetime as D, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); FUND = sys.argv[3]; sys.argv = sys.argv[:3]; __file__ = HERE + '/../brake/test.py'; exec(open(__file__).read().split("def show(x)")[0])      # day, y = coin trend, calendar days
TK = 'SSO QLD EZJ UGL AGQ UCO ULE YCL UBT'.split(); N_ = {t: {} for t in TK}
for r in csv.reader(open(FUND)):
    if r[2] in N_ and r[5]: m_, d_, y_ = r[0].split('/'); N_[r[2]][D.date(int(y_), int(m_), int(d_))] = float(r[5]) / 200                    # half the daily change of a 2x fund
wd = sorted(d for d in N_['SSO'] if d >= D.date(2015, 1, 1)); R = np.array([[N_[t].get(d, 0.) for d in wd] for t in TK]); C = np.cumprod(1 + R, 1); nt, nd = R.shape; A = np.zeros((nt, nd))
for i in range(261, nd):
    r = R[:, i - 59:i + 1]; v = r.std(1, ddof=1) * 261 ** .5; g = sum(np.sign(C[:, i] - C[:, i - k]) for k in (65, 130, 261)) / 3; raw = np.where(v > 1e-4, g / np.maximum(v, 1e-4), 0)
    if not raw.any(): continue
    sw = (raw[:, None] * r).sum(0).std() * 261 ** .5; A[:, i] = raw * min(.20 / sw, 4 / np.abs(raw).sum())
c = np.cumsum(A, 1); c[:, 20:] = c[:, 20:] - c[:, :-20]; W = c / 20; H = np.zeros_like(W); H[:, 1:] = W[:, :-1]                                # decided at close i, held from close i+1
def market(lag=0, cost=.0003, fund=.04):
    h = H.copy()
    if lag: h[:, lag:] = H[:, :-lag]
    m = np.zeros(nd); m[1:] = (h[:, :-1] * R[:, 1:]).sum(0) - fund / 261 * np.maximum(h[:, :-1], 0).sum(0); return m - cost * np.abs(np.diff(np.concatenate([np.zeros((nt, 1)), h], 1), axis=1)).sum(0), np.abs(h).sum(0)
m, gross = market(); by = dict(zip(wd, m)); M = np.array([by.get(d, 0.) for d in day])
def show(x): v = np.cumprod(1 + x); return f'per risk {x.mean() / x.std(ddof=1) * 365 ** .5:+.2f}  $ a day {1000 * x.mean():+.2f}  swing {x.std() * 365 ** .5:.0%}  worst drop {(1 - v / np.maximum.accumulate(v)).max():.0%}  months up {np.mean([x[i:i + 30].sum() > 0 for i in range(0, len(x) - 29, 30)]):.0%}'
yr = np.array([d.year for d in day]); P = {'2018-21': yr <= 2021, '2022-26': yr >= 2022, 'all': yr > 0}; print('days', len(day), day[0], day[-1], '| market book, dollars of positions per dollar', round(float(gross[wd.index(next(d for d in wd if d.year == 2018)):].mean()), 1))
B = {'coin trend 1.0': y, 'market trend 1.0': M, 'mix 0.7 + 0.7': .7 * y + .7 * M}
for p, k in P.items():
    print(p, f'link {np.corrcoef(y[k], M[k])[0, 1]:+.2f}')
    for n_, x in B.items(): print(f'   {n_:18}', show(x[k]))
print('by year $ a day: coin', [round(1000 * float(y[yr == q].mean()), 2) for q in range(2018, 2027)], 'market', [round(1000 * float(M[yr == q].mean()), 2) for q in range(2018, 2027)], 'mix', [round(1000 * float(B['mix 0.7 + 0.7'][yr == q].mean()), 2) for q in range(2018, 2027)])
m2 = dict(zip(wd, market(1)[0])); m3 = dict(zip(wd, market(0, .0006, .08)[0])); k = P['2022-26']
for lab, q in (('market part one more day late', m2), ('market part at double costs and funding', m3)): x = .7 * y + .7 * np.array([q.get(d, 0.) for d in day]); print(lab, '| 2018-21', show(x[~k]), '| 2022-26', show(x[k]))
d = B['mix 0.7 + 0.7'] - y; print('mix less coin trend, 2022-26: $ a day %+.2f, t %.1f' % (1000 * d[k].mean(), d[k].mean() / d[k].std(ddof=1) * k.sum() ** .5)); mo = {(q.year, q.month): 0. for q in day}
