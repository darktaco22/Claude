"""Question 110. python3 -I test.py <folder with hourly spot 2017-08 to 2020-08> check | read"""
import datetime as D, glob, os, sys
import numpy as np
W, MODE = sys.argv[1].rstrip('/') + '/', sys.argv[2]; F = sorted(glob.glob(W + '*USDT.npz')); N = [os.path.basename(f)[:-8] for f in F]; Z = np.array([np.load(f)['z'] for f in F]).astype(float); O, C, V = Z[:, 0], Z[:, 3], np.nan_to_num(Z[:, 4]); n, NH = C.shape; D0 = D.date(2017, 8, 1); hh = lambda y, m, d=1: (D.date(y, m, d) - D0).days * 24
b, e = N.index('BTC'), N.index('ETH'); cv = np.concatenate([np.zeros((n, 1)), np.cumsum(V, 1)], 1); have = np.isfinite(C); first = np.array([np.argmax(h) if h.any() else NH for h in have]); M = C.copy()
for i in range(n):                                                                            # last known price; a market that ended keeps it
    ix = np.maximum.accumulate(np.where(have[i], np.arange(NH), -1)); M[i] = np.where(ix >= 0, C[i][np.maximum(ix, 0)], np.nan)
crash = np.where(have[b] & (C[b] / O[b] - 1 <= -.03))[0]                                      # index of the hour that fell; known at its end
def top(h): v = np.where((first <= h - 720) & have[:, h], cv[:, h + 1] - cv[:, h - 719], 0) if h >= 720 else np.zeros(n); o = np.argsort(-v)[:20]; return o[v[o] > 0]
def episodes():
    out, k = [], 0
    while k < len(crash):
        c0 = crash[k]; a = c0 + 2; z = a + 72; k += 1                                          # bought at the open of hour c0 + 2 (one full hour later)
        while k < len(crash) and crash[k] + 1 <= z: z = crash[k] + 2 + 72; k += 1               # a new crash before the end starts the 72 hours again
        if z < NH: out.append((c0, a, z))
    return out
def ret(ix, a, z, cost): p0, p1 = M[ix, a - 1], M[ix, z - 1]; g = np.isfinite(p0) & np.isfinite(p1); return float(np.mean(p1[g] / p0[g] - 1)) - 2 * cost if g.any() else np.nan
E = episodes(); y = lambda h: (D0 + D.timedelta(int(h) // 24)).isoformat()
if MODE == 'check': print('coins', n, 'crash hours', len(crash), 'episodes', len(E), {q: sum(hh(q, 1) <= t[1] < hh(q + 1, 1) for t in E) for q in range(2017, 2021)}, 'hours held, median', np.median([t[2] - t[1] for t in E]), 'coins at the first crashes', [len(top(t[0])) for t in E[:40:8]], 'hours missing for Bitcoin', int((~have[b][first[b]:]).sum())); sys.exit()
def line(name, R, B):
    R = np.array(R); g = np.isfinite(R); R = R[g]; m = R.mean(); s = np.sort(R); print(f'{name}: {len(R)} episodes, {m:+.2%} each, t {m / R.std(ddof=1) * len(R) ** .5:+.1f}, won {np.mean(R > 0):.0%}, typical {np.median(R):+.1%}, worst {s[0]:+.0%}, best {s[-1]:+.0%}, without the best three {s[:-3].mean():+.2%} | average stretch {np.nanmean(B):+.2%}')
for t0, t1, lab in ((0, hh(2020, 1), '2017-08 to 2019-12 (VERDICT)'), (hh(2020, 1), hh(2020, 7), '2020-01 to 06')):
    print(lab); X = [t for t in E if t0 <= t[1] < t1]; H = range(max(t0, 1000), t1 - 80, 24)
    line('  20 most traded', [ret(top(c), a, z, .00145) if len(top(c)) else np.nan for c, a, z in X], [ret(top(h), h + 2, h + 74, .00145) for h in H if len(top(h))]); two = np.array([b, e]); line('  Bitcoin and Ether', [ret(two, a, z, .00095) for c, a, z in X], [ret(two, h + 2, h + 74, .00095) for h in H])
    for q in range(2017, 2021):
        w = [ret(top(c), a, z, .00145) for c, a, z in X if hh(q, 1) <= a < hh(q + 1, 1) and len(top(c))]
        if w: print('     ', q, len(w), f'{np.nanmean(w):+.1%}')
