"""Question 107. python3 -I test.py <young data folder> design | final"""
import os, sys
import numpy as np
MODE = sys.argv[2]; src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../young/test.py')).read(); sys.argv = ['x', sys.argv[1], 'load']; exec(src.split('wk = [d for d')[0])       # P, V, F, B, r, cv, N, dn, ND as cleaned there
import warnings; warnings.filterwarnings('ignore'); LOOK = (21, 28, 35, 42); have = np.isfinite(P)
def answers(M, cap=None):
    T = np.zeros((n, ND)); big = np.zeros((n, ND), bool)
    for d in range(60, ND):
        ok = have[:, d] & (d - B >= 60) & np.all([have[:, d - k] for k in LOOK], 0); vol = np.where(ok, cv[:, d + 1] - cv[:, d - 29], 0); top = np.argsort(-vol, kind='stable')[:M]; top = top[vol[top] > 0]; big[np.argsort(-vol, kind='stable')[:30], d] = True
        if len(top) < 5: continue
        x = np.nan_to_num(r[top, d - 29:d + 1]); s = sum(np.sign(P[top, d] - P[top, d - k]) for k in LOOK); v = x.std(1); w = np.where(v > 0, np.sign(s) / np.maximum(v, 1e-4), 0); g = np.abs(w).sum()
        if g == 0: continue
        w /= g
        if cap:
            for _ in range(20): w = np.clip(w, -cap, cap); w /= max(np.abs(w).sum(), 1e-9)
        sw = (w[:, None] * x).sum(0).std() * 365 ** .5; T[top, d] = w * (min(1.5, .2 / sw) if sw > 0 else 0)
    c = np.cumsum(T, 1); c[:, 7:] = c[:, 7:] - c[:, :-7]; return c / 7, big
def run(T, big, lag=1):
    H = np.zeros((n, ND)); H[:, lag:] = np.where(have[:, lag:], T[:, :-lag], 0); y = np.zeros(ND); R = np.nan_to_num(r)      # H[:, d] is held from the close of day d
    y[1:] = (H[:, :-1] * (R[:, 1:] - F[:, 1:])).sum(0); u = np.abs(np.diff(np.concatenate([np.zeros((n, 1)), H], 1), axis=1)); return y - (u * np.where(big, .00095, .00145)).sum(0), u.sum(0), H
def show(x):
    v = np.cumprod(1 + x); m = [x[i:i + 30].sum() > 0 for i in range(0, len(x) - 29, 30)]; s = x.mean() / x.std(ddof=1) * 365 ** .5; return f'per risk {s:+.2f}  $ a day {x.mean() * 1000:+.2f}  worst drop {(1 - v / np.maximum.accumulate(v)).max():.0%}  months up {np.mean(m):.0%}'
a, c, z = dn(2021, 1), dn(2025, 1), ND - 1; VAR = [(30, None), (60, None), (100, None), (60, .03), (100, .03)]; Y = {}; sh = lambda x: x.mean() / x.std(ddof=1) * 365 ** .5
for v in VAR: T, big = answers(*v); Y[v], t, H = run(T, big); print(v, show(Y[v][a:c]), f'traded a day {t[a:c].mean():.2f}, largest coin {np.abs(H[:, a:c]).max(0).mean():.1%}', f'by year', [round(1000 * float(Y[v][dn(q, 1):dn(q + 1, 1)].mean()), 2) for q in range(2021, 2025)])
b0 = sh(Y[VAR[0]][a:c]); best = max(VAR[1:], key=lambda v: sh(Y[v][a:c])); go = sh(Y[best][a:c]) >= b0 + .15; print('best wider list', best, 'ahead by %.2f' % (sh(Y[best][a:c]) - b0), 'GATE', 'passed' if go else 'NOT passed: stop')
if MODE == 'final' and go:
    for v in (VAR[0], best): print('kept', v, show(Y[v][c:z]), 'by year', [round(1000 * float(Y[v][dn(q, 1):min(z, dn(q + 1, 1))].mean()), 2) for q in (2025, 2026)])
    e = Y[best][c:z] - Y[VAR[0]][c:z]; print('difference $ a day %+.2f t %.1f' % (1000 * e.mean(), e.mean() / e.std(ddof=1) * len(e) ** .5), 'link of the two %.2f' % np.corrcoef(Y[best][c:z], Y[VAR[0]][c:z])[0, 1])
