"""Question 99. python3 test.py <regions data folder> (run from yield-router; needs trend_book.py)"""
import datetime as D, os, sys
import numpy as np
sys.path.insert(0, os.getcwd()); import trend_book as TB
W = sys.argv[1].rstrip('/') + '/'; A = D.date(2021, 1, 1).toordinal(); names = {}
for c in TB.coins():
    for p in ('', '1000', 'k'):
        f = W + 'perp/' + p + c + 'USDT.npz'
        if os.path.exists(f): names[c] = p + c + 'USDT'; break
H, PX, FU = {}, {}, {}
for c, s in names.items():
    z = np.load(W + 'perp/' + s + '.npz'); p, v = z['p'], np.nan_to_num(z['v']); f = np.nan_to_num(np.load(W + 'fund/' + s + '.npz')['p']); n = len(p) // 24
    H[c] = {d: (float(p[24 * d + 23]), float(v[24 * d:24 * d + 24].sum())) for d in range(n) if np.isfinite(p[24 * d + 23])}          # day d = 00:00 to 24:00, known at d+1 00:00
    PX[c] = [float(p[24 * d]) for d in range(n)]; FU[c] = [float(f[24 * d + 2:24 * d + 26].sum()) for d in range(n)]                  # price at 01:00; funding from 01:00 to 01:00 the next day
print(len(TB.coins()), 'coins on the list,', len(names), 'in the data; missing', [c for c in TB.coins() if c not in names])
ANS = {}
for d in range(45, n): ANS[d] = TB.decide({c: h for c, h in H.items() if d - 1 in h}, d - 1)
def run(band, edge=False, cost=.00095):
    val, pos, out, turn, paid = 1000., {}, [], 0., 0.
    for d in range(52, n - 1):
        w = {}
        for u in range(d - 6, d + 1):
            for c, x in ANS[u].items(): w[c] = w.get(c, 0) + x / 7
        ok = {c for c in names if PX[c][d] == PX[c][d]}; v0 = val
        for c in set(pos) | set(w):
            if c not in ok: continue
            old = pos.get(c, 0); t = v0 * w.get(c, 0); g = t - old; b = band * v0 / 1000
            if abs(g) < b and not (old and not t): continue
            if edge and t: g -= np.sign(g) * b
            turn += abs(g) / v0; val -= abs(g) * cost; paid += abs(g) * cost / v0; pos[c] = old + g
            if not pos[c]: pos.pop(c)
        for c in list(pos):
            if c in ok and PX[c][d + 1] == PX[c][d + 1]: r = PX[c][d + 1] / PX[c][d] - 1; val += pos[c] * r - pos[c] * FU[c][d]; pos[c] *= 1 + r
        out.append((d, val / v0 - 1, turn, paid)); 
    return out
cut = D.date(2025, 1, 1).toordinal() - A
def show(o, a, b):
    k = [x for x in o if a <= x[0] < b]; x = np.array([y[1] for y in k]); c = np.cumprod(1 + x); return f'${x.mean() * 1000:+.3f} a day, per risk {x.mean() / x.std() * 365 ** .5:.2f}, drop {(1 - c / np.maximum.accumulate(c)).max():.1%}, traded a day ${(k[-1][2] - k[0][2]) / len(k) * 1000:.0f}, fees ${(k[-1][3] - k[0][3]) / len(k) * 1000:.3f}'
for band, edge in ((0, 0), (10, 0), (20, 0), (30, 0), (50, 0), (80, 0), (30, 1), (50, 1)):
    o = run(band, edge); print(f'under ${band:2d} waits{" (to the edge)" if edge else "":14s} | 2021-24 {show(o, 0, cut)} | 2025-26 {show(o, cut, 10 ** 6)}')
