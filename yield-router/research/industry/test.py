"""Question 149. python3 -I test.py <folder> fake|design|kept [variant]"""
import sys, time
import numpy as np
F, mode = sys.argv[1], sys.argv[2]; pick = sys.argv[3] if len(sys.argv) > 3 else None
def table(f, head):
    L = open(f).read().split('\n'); i = next(k for k, l in enumerate(L) if head in l) + (1 if 'Value' in head else 0); D, R = [], []
    for l in L[i + 1:]:
        c = l.split(',')
        if len(c) < 3 or not c[0].strip().isdigit(): break
        D.append(int(c[0])); R.append([float(x) for x in c[1:]])
    return np.array(D), np.array(R)
D, R = table(F + '/49_Industry_Portfolios_daily_CSV.txt', 'Average Value Weighted'); R = np.where(R < -99, np.nan, R) / 100
d2, f = table(F + '/F-F_Research_Data_Factors_daily_CSV.txt', ',Mkt-RF'); rf = dict(zip(d2, f[:, 3] / 100)); RF = np.array([rf.get(d, 0) for d in D])
def roll(x, n):                                                    # mean of the last n rows, nan-safe enough: nan before n full rows
    c = np.cumsum(np.nan_to_num(x), 0); k = np.cumsum(~np.isnan(x), 0); a = c.copy(); a[n:] -= c[:-n]; b = k.copy(); b[n:] -= k[:-n]; return np.where(b >= n, a / n, np.nan)
def signals(R, v):
    P = np.cumprod(1 + np.nan_to_num(R), 0); ok = np.cumsum(~np.isnan(R), 0) >= 300; S = np.zeros_like(P)
    if v == 'V':
        for n in (21, 63, 126, 252): S[n:] += (P[n:] > P[:-n]) / 4
    elif v == 'A': S = (P > roll(P, 200)).astype(float)
    elif v == 'B':
        on = np.zeros(P.shape[1], bool)
        for t in range(40, len(P)): on = np.where(P[t] >= P[t - 20:t].max(0), True, np.where(P[t] <= P[t - 40:t].min(0), False, on)); S[t] = on
    else: S[:] = 1.0
    return np.where(ok, S, 0), ok
def book(R, RF, v):
    S, ok = signals(R, v); vol = np.sqrt(roll(R ** 2, 60)) * 252 ** .5; n = np.maximum(ok.sum(1, keepdims=True), 1); base = np.where(ok & (vol > 0), 1 / np.maximum(vol, .03), 0) / n
    h = np.zeros(len(R)); h[1:] = (base[:-1] * np.nan_to_num(R[1:])).sum(1); hv = np.sqrt(roll(h[:, None] ** 2, 60))[:, 0] * 252 ** .5; k = np.where(hv > 0, .20 / np.maximum(hv, 1e-9), 0); W = np.nan_to_num(base * k[:, None]); g = W.sum(1, keepdims=True); W = W * np.minimum(1, 3 / np.maximum(g, 1e-9)) * S
    W = np.nan_to_num(roll(W, 5)); X = np.zeros_like(W); X[2:] = W[:-2]                        # answer of close t, traded at close t+1, earns from t+2
    return (X * (np.nan_to_num(R) - RF[:, None] - .03 / 252)).sum(1) - np.abs(np.diff(X, axis=0, prepend=X[:1])).sum(1) * .0003, X.sum(1)
def stat(r, g, a, b, lab):
    i = (D >= a) & (D <= b); x = r[i]; s = x.mean() / x.std() * 252 ** .5; y = x * (.20 / (x.std() * 252 ** .5)); e = np.cumsum(y); dd = (e - np.maximum.accumulate(np.maximum(e, 0))).min()
    print(f'  {lab:10} per risk {s:+.2f} (t {s * (i.sum() / 252) ** .5:+.1f}); at a 20% swing ${y.mean() * 252 * 1000 / 365:+.2f} a day per $1,000, worst drop {dd * 100:.0f}% of the start money; held {g[i].mean():.2f}x'); return s, x
def both(R, RF, vs, parts):
    for a, b in parts:
        print(a, b); h = stat(*book(R, RF, 'H'), a, b, 'H all held')[1]
        for v in vs:
            s, x = stat(*book(R, RF, v), a, b, v); z = x / x.std() - h / h.std(); print(f'             ahead of H: t {z.mean() / z.std() * len(z) ** .5:+.1f}')
if mode == 'fake':
    g = np.random.default_rng(149); i = D >= 19630101; Q = R[i]; D = D[i]; full = ~np.isnan(Q).any(1); D = D[full]; Q = Q[full][g.permutation(full.sum())]; print('shuffled days'); both(Q, RF[i][full], 'VAB', [(19640701, 20041231)])
    m = np.repeat(g.choice([-1, 1], (len(Q) // 250 + 1, Q.shape[1])), 250, 0)[:len(Q)] * .0006; print('planted trend'); both(Q + m, RF[i][full], 'VAB', [(19640701, 20041231)])
if mode == 'design': both(R, RF, 'VAB', [(19270701, 19621231), (19630101, 20041231)])
if mode == 'kept':
    both(R, RF, pick, [(20050101, 20261031)]); M = np.nanmean(R, 1, keepdims=True); print('M one market'); both(M, RF, pick, [(20050101, 20261031)])
    for a, b in ((2005, 2009), (2010, 2014), (2015, 2019), (2020, 2026)): both(R, RF, pick, [(a * 10000 + 101, b * 10000 + 1231)])
