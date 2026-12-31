"""Question 111. python3 -I test.py <folder with hourly spot 2017-08 to 2020-08>"""
import datetime as D, glob, os, sys, warnings
import numpy as np
warnings.filterwarnings('ignore'); F_ = sorted(glob.glob(sys.argv[1].rstrip('/') + '/*USDT.npz')); N = [os.path.basename(f)[:-8] for f in F_]; Z = np.array([np.load(f)['z'] for f in F_]).astype(float); n, NH = Z.shape[0], Z.shape[2]; ND = NH // 24; D0 = D.date(2017, 8, 1); dn = lambda y, m: (D.date(y, m, 1) - D0).days
P = np.full((n, ND), np.nan); c = Z[:, 3].reshape(n, ND, 24); V = np.nan_to_num(Z[:, 4]).reshape(n, ND, 24).sum(2)
for h in range(24): P = np.where(np.isfinite(c[:, :, h]), c[:, :, h], P)                       # last price of the day
have = np.isfinite(P); B = np.array([np.argmax(x) if x.any() else ND for x in have]); r = np.full((n, ND), np.nan); r[:, 1:] = P[:, 1:] / P[:, :-1] - 1; cv = np.concatenate([np.zeros((n, 1)), np.cumsum(V, 1)], 1); LOOK = (21, 28, 35, 42)
T = np.zeros((n, ND)); cnt = np.zeros(ND)
for d in range(60, ND):
    ok = have[:, d] & (d - B >= 60) & np.all([have[:, d - k] for k in LOOK], 0); vol = np.where(ok, cv[:, d + 1] - cv[:, d - 29], 0); top = np.argsort(-vol, kind='stable')[:30]; top = top[vol[top] > 0]; cnt[d] = len(top)
    if len(top) < 2: continue
    x = np.nan_to_num(r[top, d - 29:d + 1]); s = sum(np.sign(P[top, d] - P[top, d - k]) for k in LOOK); v = x.std(1); w = np.where(v > 0, np.sign(s) / np.maximum(v, 1e-4), 0); g = np.abs(w).sum()
    if g > 0: w /= g; sw = (w[:, None] * x).sum(0).std() * 365 ** .5; T[top, d] = w * (min(1.5, .2 / sw) if sw > 0 else 0)
q = np.cumsum(T, 1); q[:, 7:] = q[:, 7:] - q[:, :-7]; T = q / 7; H = np.zeros((n, ND)); H[:, 1:] = np.where(have[:, 1:], T[:, :-1], 0); R = np.nan_to_num(r)
def run(H, fund=0., cost=.00145): y = np.zeros(ND); y[1:] = (H[:, :-1] * R[:, 1:]).sum(0) - fund / 365 * H[:, :-1].sum(0); return y - cost * np.abs(np.diff(np.concatenate([np.zeros((n, 1)), H], 1), axis=1)).sum(0)
def show(x):
    v = np.cumprod(1 + x); m = [x[i:i + 30].sum() > 0 for i in range(0, len(x) - 29, 30)]; s = x.mean() / x.std(ddof=1) * 365 ** .5; return f'per risk {s:+.2f}  t {s * (len(x) / 365) ** .5:+.1f}  $ a day {x.mean() * 1000:+.2f}  worst drop {(1 - v / np.maximum.accumulate(v)).max():.0%}  months up {np.mean(m):.0%}'
a, z = dn(2018, 1), dn(2020, 7); y = run(H); b = N.index('BTC'); hb = np.zeros((n, ND))
for d in range(40, ND): hb[b, d] = min(1.5, .2 / (R[b, d - 30:d].std() * 365 ** .5))
print('coins', n, 'followed on average by year', {k: round(float(cnt[dn(k, 1):min(ND, dn(k + 1, 1))].mean())) for k in (2018, 2019, 2020)}); print('trend rule 2018-01 to 2020-06      ', show(y[a:z])); print('  longs pay 10% a year             ', show(run(H, .1)[a:z])); print('  long side alone                  ', show(run(np.maximum(H, 0))[a:z])); print('  short side alone                 ', show(run(np.minimum(H, 0))[a:z])); print('Bitcoin held at the same swing     ', show(run(hb, 0, .00095)[a:z]))
print('  by half year, $ a day', {f'{k}-{m:02d}': round(1000 * float(y[dn(k, m):dn(k + (m == 7), 1 if m == 7 else 7)].mean()), 2) for k, m in ((2018, 1), (2018, 7), (2019, 1), (2019, 7), (2020, 1))})
