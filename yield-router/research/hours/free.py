"""Question 113, step 2. python3 -I free.py <spot folder> <perp folder>"""
import os, sys
import numpy as np
A, Bf = sys.argv[1:3]; H_ = os.path.dirname(os.path.abspath(__file__)); sys.argv = ['x', A, Bf, 'design']; import io, contextlib
with contextlib.redirect_stdout(io.StringIO()): exec(open(H_ + '/test.py').read())
for n, X in S.items():
    a, b = np.nanmean(X[de], 0), np.nanmean(X[ke], 0); L = W(X, 19, 4); Sh = W(X, 1, 4); print(n, 'kept years by hour in 0.01%:', ' '.join(f'{h}:{1e4 * b[h]:+.1f}' for h in range(24)), '| link of the two patterns %.2f' % np.corrcoef(a, b)[0, 1], '| 1:00 to 5:00 $ a day design %+.2f kept %+.2f (t %.1f), 19:00 to 23:00 %+.2f / %+.2f (t %.1f)' % (1e3 * Sh[de].mean(), 1e3 * Sh[ke].mean(), t_(Sh[ke]), 1e3 * L[de].mean(), 1e3 * L[ke].mean(), t_(L[ke])))
# the trend rule on perps; trades due after the close of day d happen at 0:00-1:00 of day d+1, the buys at 5:00
F = [f for f in sorted(glob.glob(Bf.rstrip('/') + '/*USDT.npz')) if os.path.basename(f)[:-8] not in SKIP]; Z = [np.load(f) for f in F]; nd = max(int(z['a']) + z['z'].shape[1] for z in Z) // 24; n = len(F); P = np.full((n, nd), np.nan); V = np.zeros((n, nd)); Q = np.zeros((n, nd))
for i, z in enumerate(Z):
    a = int(z['a']); x = z['z']; c = np.full(nd * 24 + 48, np.nan); v = np.zeros(nd * 24 + 48); c[a:a + x.shape[1]] = np.where(np.nan_to_num(x[4]) > 0, x[3], np.nan); v[a:a + x.shape[1]] = np.nan_to_num(x[4]); c = c[:nd * 24].reshape(nd, 24); P[i] = c[:, 23]; V[i] = v[:nd * 24].reshape(nd, 24).sum(1); Q[i] = np.nan_to_num(c[:, 4] / c[:, 0] - 1)      # close of hour 0 (1:00) to close of hour 4 (5:00)
Q = np.clip(Q, -.6, .6); have = np.isfinite(P); B = np.array([np.argmax(x) if x.any() else nd for x in have]); r = np.full((n, nd), np.nan); r[:, 1:] = np.clip(P[:, 1:] / P[:, :-1] - 1, -.95, 3); cv = np.concatenate([np.zeros((n, 1)), np.cumsum(V, 1)], 1); LOOK = (21, 28, 35, 42); dd = np.array([D.date(2020, 9, 1) + D.timedelta(k) for k in range(nd)])
for M in (10, 30):
    T = np.zeros((n, nd))
    for d in range(60, nd):
        ok = have[:, d] & (d - B >= 60) & np.all([have[:, d - k] for k in LOOK], 0); vol = np.where(ok, cv[:, d + 1] - cv[:, d - 29], 0); top = np.argsort(-vol, kind='stable')[:M]; top = top[vol[top] > 0]
        if len(top) < 5: continue
        x = np.nan_to_num(r[top, d - 29:d + 1]); s = sum(np.sign(P[top, d] - P[top, d - k]) for k in LOOK); v = x.std(1); w = np.where(v > 0, np.sign(s) / np.maximum(v, 1e-4), 0); g = np.abs(w).sum()
        if g > 0: w /= g; sw = (w[:, None] * x).sum(0).std() * 365 ** .5; T[top, d] = w * (min(1.5, .2 / sw) if sw > 0 else 0)
    q = np.cumsum(T, 1); q[:, 7:] = q[:, 7:] - q[:, :-7]; T = q / 7; u = np.zeros((n, nd)); u[:, 2:] = np.where(have[:, 1:-1], T[:, 1:-1] - T[:, :-2], 0)              # change traded at the start of day d
    g = -(np.maximum(u, 0) * Q).sum(0); sell = (np.minimum(u, 0) * Q).sum(0)      # gain of buying at 5:00 instead of 1:00; the same wait for the sales, for comparison
    for lab, a, b in (('2020-11 to 2022', D.date(2020, 11, 1), D.date(2023, 1, 1)), ('2023 to 2026-11 (kept)', D.date(2023, 1, 1), D.date(2026, 12, 1))):
        k = (dd >= a) & (dd < b); print(f'trend rule, {M} coins, {lab}: buys {np.maximum(u, 0)[:, k].sum(0).mean():.3f} of the account a day; waiting with buys earns {1000 * g[k].mean():+.3f} $ a day (t {t_(g[k]):+.1f}); waiting with sales too would add {-1000 * -sell[k].mean():+.3f}')
