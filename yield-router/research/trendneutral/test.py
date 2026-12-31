"""Question 103. python3 test.py <regions data folder> (run from yield-router)"""
import datetime as D, os, sys
import numpy as np
sys.path.insert(0, os.getcwd()); import trend_book as TB
W = sys.argv[1].rstrip('/') + '/'; A = D.date(2021, 1, 1).toordinal(); names = [c for c in TB.coins() if os.path.exists(W + 'perp/' + c + 'USDT.npz')]
if 'BTC' not in names: names.append('BTC')
n = len(names); p, v, f = (np.array([np.load(W + d + '/' + c + 'USDT.npz')[k] for c in names]) for d, k in (('perp', 'p'), ('perp', 'v'), ('fund', 'p'))); f = np.nan_to_num(f); v = np.nan_to_num(v); ND = p.shape[1] // 24
cl = p[:, 23::24]; vol = v.reshape(n, ND, 24).sum(2); ent = p[:, 0::24]; R = np.full((n, ND), np.nan); R[:, :-1] = ent[:, 1:] / ent[:, :-1] - 1; F = np.zeros((n, ND)); cs = np.concatenate([np.zeros((n, 1)), np.cumsum(f, 1)], 1)
for d in range(ND - 1): F[:, d] = cs[:, 24 * d + 26] - cs[:, 24 * d + 2]
b = names.index('BTC'); dr = np.full((n, ND), np.nan); dr[:, 1:] = cl[:, 1:] / cl[:, :-1] - 1; live = [i for i, c in enumerate(names) if c in TB.coins()]; ix = {c: i for i, c in enumerate(names)}
def answers(P):
    H = {names[i]: {d: (float(P[i, d]), float(vol[i, d])) for d in range(ND) if np.isfinite(P[i, d])} for i in live}; w = np.zeros((n, ND))
    for d in range(45, ND):
        for c, x in TB.decide({c: h for c, h in H.items() if d - 1 in h}, d - 1).items(): w[ix[c], d] = x
    return np.array([np.convolve(y, np.ones(7) / 7)[:ND] for y in w])                         # the average of the last seven answers
def beta(d):
    x = dr[:, d - 60:d]; m = x[b]; ok = np.isfinite(x).sum(1) >= 40; B = np.zeros(n)
    for i in np.where(ok)[0]: g = np.isfinite(x[i]); B[i] = np.cov(x[i, g], m[g])[0, 1] / m[g].var(ddof=1)
    return B
def hedged(w, one=False):
    o = np.zeros_like(w)
    for d in range(62, ND):
        h = w[:, d].copy(); h[b] -= h.sum() if one else (h * beta(d)).sum(); s = np.nansum(h[:, None] * np.nan_to_num(dr[:, d - 30:d]), 0).std() * 365 ** .5; g = np.abs(w[:, d]).sum()
        if s > 0 and g > 0: o[:, d] = h * min(.2 / s, 1.5 / g)
    return o
def run(w): w = np.where(np.isfinite(R), w, 0); t = np.abs(np.diff(np.concatenate([np.zeros((n, 1)), w], 1), axis=1)).sum(0); return (w * np.nan_to_num(R) - w * F).sum(0) - .00095 * t
cut = D.date(2025, 1, 1).toordinal() - A; w = answers(cl); hb = hedged(w); wc = answers(cl / cl[b]); wc[b] = 0; hc = hedged(wc, True); X = {'A as it is': run(w), 'B market hedged out': run(hb), 'C measured in Bitcoin': run(hc)}
def s(x): c = np.cumprod(1 + x); return f'${x.mean() * 1000:+.2f} a day, per risk {x.mean() / x.std() * 365 ** .5:+.2f}, drop {(1 - c / np.maximum.accumulate(c)).max():.0%}'
for k, x in X.items(): print(f'{k:24s} 2021-24 {s(x[70:cut])} | 2025-26 {s(x[cut:ND - 1])} | link with A {np.corrcoef(x[70:cut], X["A as it is"][70:cut])[0, 1]:+.2f} / {np.corrcoef(x[cut:ND - 1], X["A as it is"][cut:ND - 1])[0, 1]:+.2f}')
nt = w.sum(0); up = nt > 0; a = X['A as it is']
for nme, q in (('net long days', up), ('net short days', ~up)): print(nme, *(f'{lab}: {q[lo:hi].mean():.0%} of days, ${a[lo:hi][q[lo:hi]].mean() * 1000:+.2f} a day' for lab, lo, hi in (('2021-24', 70, cut), ('2025-26', cut, ND - 1))))
print('by year A', {y: round(float(a[max(70, D.date(y, 1, 1).toordinal() - A):min(ND - 1, D.date(y + 1, 1, 1).toordinal() - A)].mean() * 1000), 2) for y in range(2021, 2027)}, 'B', {y: round(float(X['B market hedged out'][max(70, D.date(y, 1, 1).toordinal() - A):min(ND - 1, D.date(y + 1, 1, 1).toordinal() - A)].mean() * 1000), 2) for y in range(2021, 2027)})
