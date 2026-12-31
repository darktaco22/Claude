"""Question 113. python3 -I test.py <spot folder 2017-20> <perp folder 2020-26> design | final"""
import datetime as D, glob, os, sys, warnings
import numpy as np
warnings.filterwarnings('ignore'); A, Bf, MODE = sys.argv[1:4]; SKIP = {'USDC', 'TUSD', 'PAX', 'BUSD', 'USDS', 'USDP', 'FDUSD', 'EUR', 'GBP', 'AUD', 'DAI', 'SUSD', 'UST', 'USDE', 'USD1', 'BTCDOM', 'DEFI', 'XAU', 'XAG', 'PAXG'}
def load(folder, d0, start):
    F = [f for f in sorted(glob.glob(folder.rstrip('/') + '/*USDT.npz')) if os.path.basename(f)[:-8] not in SKIP]; Z = [np.load(f) for f in F]; nd = max((int(z['a']) if 'a' in z else 0) + z['z'].shape[1] for z in Z) // 24; R = np.full((len(F), nd, 24), np.nan, np.float32); V = np.zeros((len(F), nd), np.float32)
    for i, z in enumerate(Z):
        a = int(z['a']) if 'a' in z else 0; c = np.full(nd * 24 + 48, np.nan); v = np.zeros(nd * 24 + 48); x = z['z']; c[a:a + x.shape[1]] = np.where(np.nan_to_num(x[4]) > 0, x[3], np.nan); v[a:a + x.shape[1]] = np.nan_to_num(x[4]); c, v = c[:nd * 24], v[:nd * 24]; r = np.full(nd * 24, np.nan); r[1:] = c[1:] / c[:-1] - 1; R[i] = np.clip(r, -.6, .6).reshape(nd, 24); V[i] = v.reshape(nd, 24).sum(1)
    n = [os.path.basename(f)[:-8] for f in F]; cv = np.concatenate([np.zeros((len(F), 1)), np.cumsum(V, 1)], 1); bk = np.full((nd, 24), np.nan)
    for d in range(30, nd): q = cv[:, d] - cv[:, d - 30]; t = np.argsort(-q, kind='stable')[:10]; t = t[q[t] > 0]; bk[d] = np.nanmean(R[t, d], 0) if len(t) >= 5 else np.nan
    return [d0 + D.timedelta(k) for k in range(nd)], R[n.index('BTC')], bk
d1, b1, k1 = load(A, D.date(2017, 8, 1), 0); d2, b2, k2 = load(Bf, D.date(2020, 9, 1), 0); m = [d < D.date(2020, 9, 1) for d in d1]; day = np.array([d for d, q in zip(d1, m) if q] + d2); S = {'Bitcoin': np.concatenate([b1[m], b2]), 'ten coins': np.concatenate([k1[m], k2])}
de = np.array([D.date(2017, 9, 1) <= d < D.date(2023, 1, 1) for d in day]); ke = np.array([D.date(2023, 1, 1) <= d < D.date(2026, 12, 1) for d in day]); W = lambda X, h, L: np.nansum(X[:, [(h + k) % 24 for k in range(L)]], 1) if h + L <= 24 else np.nansum(X[:, h:], 1) + np.concatenate([np.nansum(X[1:, :(h + L) % 24], 1), [0]])
t_ = lambda x: x.mean() / x.std(ddof=1) * len(x) ** .5
def show(x):
    s = x.mean() / x.std(ddof=1) * 365 ** .5; mo = [x[i:i + 30].sum() > 0 for i in range(0, len(x) - 29, 30)]; v = np.cumprod(1 + x); return f'per risk {s:+.2f} $ a day {1000 * x.mean():+.2f} worst drop {(1 - v / np.maximum.accumulate(v)).max():.0%} months up {np.mean(mo):.0%}'
print('days design', de.sum(), 'kept', ke.sum())
for n, X in S.items():
    M = np.nanmean(X[de], 0); av = np.nansum(X, 1); w4 = [W(X, h, 4) for h in range(24)]; ex = [t_((w - av * 4 / 24)[de]) for w in w4]; hi, lo = int(np.argmax(ex)), int(np.argmin(ex)); print(f'\n{n}: average day {1000 * av[de].mean():+.2f} $ per $1,000; by hour in 0.01%:', ' '.join(f'{h}:{1e4 * M[h]:+.1f}' for h in range(24)))
    P = {'21 to 23': (W(X, 21, 2), W(X, 21, 2) - av * 2 / 24, .0019), f'best 4 hours from {hi}:00': (w4[hi], w4[hi] - av * 4 / 24, .0019), f'long from {hi}:00, short from {lo}:00': (w4[hi] - w4[lo], w4[hi] - w4[lo], .0038)}
    for k, (g, e, c) in P.items():
        go = t_(e[de]) >= 3 and (g[de] - c).mean() > 0; print(f'  design {k:32s} before costs {1000 * g[de].mean():+.2f} $ a day, above the average hour t {t_(e[de]):+.1f} | after costs {show(g[de] - c)} | {"PASSED" if go else "not passed"}')
        if MODE == 'final' and go: print('     KEPT after costs', show(g[ke] - c), f'before costs {1000 * g[ke].mean():+.2f}')
