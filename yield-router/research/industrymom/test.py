"""Question 150. python3 -I test.py <folder> fake|design|kept [variant]; loader and averages from question 149"""
import sys, pathlib
import numpy as np
src = pathlib.Path(__file__).parent.parent.joinpath('industry', 'test.py').read_text().split('def signals')[0]; exec(src)
def mom(R, RF, v):
    L = np.log1p(np.nan_to_num(R)); C = np.cumsum(L, 0); ok = np.cumsum(~np.isnan(R), 0) >= 300; T, N = R.shape; a, b = {'L12': (252, 21), 'L6': (126, 0), 'L1': (21, 0)}[v]
    Z = np.full((T, N), np.nan); Z[a:] = (C[a - b:T - b] if b else C[a:]) - C[:-a]; Z = np.where(ok, Z, np.nan)
    vol = np.maximum(np.sqrt(roll(R ** 2, 60)) * 252 ** .5, .03); W = np.zeros((T, N)); n = (~np.isnan(Z)).sum(1); o = np.argsort(np.where(np.isnan(Z), np.inf, Z), 1)
    for t in range(300, T):
        q = n[t] // 5
        if q < 3: continue
        lo, hi = o[t, :q], o[t, n[t] - q:n[t]]
        for s, j in ((1, hi), (-1, lo)): w = 1 / np.nan_to_num(vol[t, j], nan=9.); W[t, j] = s * w / w.sum()
    W = np.nan_to_num(roll(W, 20)); r = np.nan_to_num(R); u = np.zeros(T); u[1:] = (W[:-1] * r[1:]).sum(1); hv = np.sqrt(roll(u[:, None] ** 2, 60))[:, 0] * 252 ** .5
    k = np.where(hv > 0, .20 / np.maximum(hv, 1e-9), 0); k = np.nan_to_num(np.minimum(k, 3 / np.maximum(np.abs(W).sum(1), 1e-9))); X = np.zeros((T, N)); X[2:] = (W * k[:, None])[:-2]
    f = np.where(X > 0, RF[:, None] + .03 / 252, RF[:, None] + .01 / 252); return (X * (r - f)).sum(1) - np.abs(np.diff(X, axis=0, prepend=X[:1])).sum(1) * .0003, np.abs(X).sum(1), np.abs(np.diff(X, axis=0, prepend=X[:1])).sum(1)
def stat(x, g, c, a, b, lab):
    i = (D >= a) & (D <= b); r = x[i]; s = r.mean() / r.std() * 252 ** .5; y = r * .2 / (r.std() * 252 ** .5); e = np.cumsum(y); dd = (e - np.maximum.accumulate(np.maximum(e, 0))).min()
    print(f'  {a // 10000}-{b // 10000} {lab:4} per risk {s:+.2f} (t {s * (i.sum() / 252) ** .5:+.1f}); ${y.mean() * 252 * 1000 / 365:+.2f} a day per $1,000 at a 20% swing, worst drop {dd * 100:.0f}% of the start money; size {g[i].mean():.1f}x, trading costs {c[i].mean() * 252 * .0003 * 100:.1f}% a year')
if mode == 'fake':
    g = np.random.default_rng(150); i = D >= 19630101; Q, rf_ = R[i], RF[i]; D = D[i]; full = ~np.isnan(Q).any(1); D, rf_ = D[full], rf_[full]; Q = Q[full][g.permutation(full.sum())]
    for lab, m in (('shuffled days', 0), ('planted', np.repeat(g.normal(0, .0004, (len(Q) // 400 + 1, Q.shape[1])), 400, 0)[:len(Q)])):
        print(lab)
        for v in ('L12', 'L6', 'L1'): stat(*mom(Q + m, rf_, v), 19710101, 20041231, v)
if mode == 'design':
    for v in ('L12', 'L6', 'L1'):
        z = mom(R, RF, v); stat(*z, 19280101, 19621231, v); stat(*z, 19630101, 20041231, v)
if mode == 'kept':
    z = mom(R, RF, pick)
    for a, b in ((2005, 2026), (2005, 2015), (2016, 2026), (2005, 2009), (2010, 2014), (2015, 2019), (2020, 2026)): stat(*z, a * 10000 + 101, b * 10000 + 1231, pick)
