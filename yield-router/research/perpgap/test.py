"""Question 133. python3 -I test.py made-up | <hourly folder> <data folder> design | <hourly folder> <data folder> kept <side> <T> <hold>"""
import collections, datetime as D, glob, os, sys, warnings
import numpy as np
warnings.filterwarnings('ignore'); D0 = D.date(2020, 9, 1); dn = lambda *a: (D.date(*a) - D0).days; COST = .00095
def med30(x):                                                                     # own median of the 30 days before each day, one value a day
    n = len(x) // 24; m = np.full(len(x), np.nan)
    for d in range(1, n + 1):
        q = x[max(0, d - 30) * 24:d * 24]; q = q[np.isfinite(q)]
        if len(q) >= 240: m[d * 24:(d + 1) * 24] = np.median(q)
    return m
def trades(gap, avg, close, ok, side, T, hold, late=0, real=None):
    """gap: perp against spot by the hour; avg: average price of the hour. Entry at avg of hour t+1+late. -> (entry hour, exit hour, return after costs and funding, funding)"""
    g = gap - med30(gap); n = len(g); out, free = [], 0; fund = np.zeros(n); G = np.nan_to_num(gap)
    for h in range(8, n, 8): p = G[h - 8:h].mean(); fund[h] = p + min(max(.0001 - p, -.0005), .0005)      # paid by longs at the full hour h, the start of bar h
    if real is not None: fund = np.where(np.isfinite(real), real, 0.)                # the real payments, where the archive has the month; 0 between payments
    for t in np.flatnonzero(ok & (g * side <= -T)):
        e = t + 1 + late
        if e < free or e + 1 >= n or not np.isfinite(avg[e]): continue
        x = e + 1
        while x < min(e + hold, n - 1) and not (np.isfinite(g[x - 1]) and g[x - 1] * side >= -T / 4): x += 1       # seen at the close of hour x-1, out during hour x
        while x < n - 1 and not np.isfinite(avg[x]) and np.isfinite(close[x:x + 48]).any(): x += 1
        p = avg[x] if np.isfinite(avg[x]) else close[:x][np.isfinite(close[:x])][-1]
        f = -side * fund[e + 1:x + 1].sum(); out.append((e, x, side * (p / avg[e] - 1) + f - 2 * COST, f)); free = x + 1
    return out
if sys.argv[1] == 'made-up':
    R = np.random.default_rng(3); n = 24 * 1500
    for lab, k in (('gap tells nothing (spot follows the perp)', 0.), ('gap closes by the perp', 1.)):
        spot = np.cumsum(R.normal(0, .005, n)); g = np.zeros(n); j = R.random(n) < .004
        for t in range(1, n): g[t] = .7 * g[t - 1] - (j[t] * R.uniform(.004, .02))
        c = 100 * np.exp(spot + (g if k else np.cumsum(np.where(j, g, 0) * .0))); a = np.concatenate([[c[0]], (c[1:] + c[:-1]) / 2]); T = trades(g, a, c, np.ones(n, bool), 1, .003, 8); print(f'{lab}: {len(T)} trades, {np.mean([x[2] for x in T]):+.2%} a trade, of it funding {np.mean([x[3] for x in T]):+.2%}, hours held {np.mean([x[1] - x[0] for x in T]):.1f}')
    sys.exit()
A, W, MODE = sys.argv[1].rstrip('/'), sys.argv[2].rstrip('/') + '/', sys.argv[3]; top = np.load(W + 'top.npy'); N = open(W + 'names.txt').read().split(); nd = top.shape[1]; S = {}; P = collections.defaultdict(list)
for f in glob.glob(W + 'g/*.npy'): P[os.path.basename(f).rsplit('_', 1)[0]].append(f)
for i, s in enumerate(N):
    if not top[i].any(): continue
    z = np.load(f'{A}/{s}.npz'); a = int(z['a']); z = z['z'].astype(float); m = min(nd * 24 - a, z.shape[1]); live = np.nan_to_num(z[4][:m]) > 0; avg, close, gap = (np.full(nd * 24, np.nan) for _ in range(3)); avg[a:a + m] = np.where(live, z[:4, :m].mean(0), np.nan); close[a:a + m] = np.where(live, z[3][:m], np.nan)
    for f in P[s]:
        r = np.load(f)
        if len(r): h = r[:, 0].astype(int); k = (h >= 0) & (h < nd * 24); gap[h[k]] = (r[k, 1] + r[k, 2]) / 2
    real = np.zeros(nd * 24)
    for f in P[s]:
        f = f.replace('/g/', '/f/'); r = np.load(f) if os.path.exists(f) else np.zeros((0, 2))
        if len(r): h = r[:, 0].astype(int); k = (h >= 0) & (h < nd * 24); real[h[k]] = r[k, 1]
    S[s] = (gap, avg, close, np.repeat(top[i], 24) & np.isfinite(close) & np.isfinite(gap), real)
BT = S['BTCUSDT'][1]
def book(side, T, hold, late=0):
    R = sorted((*x, s) for s, v in S.items() for x in trades(*v[:4], side, T, hold, late, v[4])); op, out = [], []
    for x in R:
        op = [e for e in op if e > x[0]]
        if len(op) < 30: op.append(x[1]); out.append(x)
    return out
def show(lab, R, a, b):
    R = [x for x in R if a * 24 <= x[0] < b * 24]
    if len(R) < 20: print(lab, len(R), 'trades only'); return None
    y = np.zeros(nd + 3); ev = collections.defaultdict(list); who = collections.defaultdict(float)
    for e, x, r, f, s in R: y[x // 24] += .05 * r; ev[e // 24].append(r); who[s] += 50 * r
    y = y[a:b]; v = np.cumprod(1 + y); e = np.array([np.mean(q) for q in ev.values()]); mo = collections.defaultdict(float)
    for i, q in enumerate(y): mo[(D0 + D.timedelta(a + i)).strftime('%Y-%m')] += q
    yr = collections.defaultdict(float)
    for g, q in mo.items(): yr[g[:4]] += 1000 * q
    w = sorted(who.items(), key=lambda q: -q[1]); print(f"{lab:28} {len(R):5} trades on {len(e):4} days, {np.mean([x[2] for x in R]):+.2%} a trade (funding {np.mean([x[3] for x in R]):+.2%}, Bitcoin meanwhile {np.nanmean([BT[x[1]] / BT[x[0]] - 1 for x in R]):+.2%}), by day {e.mean():+.2%} t {e.mean() / e.std(ddof=1) * len(e) ** .5:.1f}, per risk {y.mean() / y.std() * 365 ** .5:+.2f}, $ a day {1000 * y.mean():+.2f}, worst drop {(1 - v / np.maximum.accumulate(v)).max():.0%}, by year", {g: round(q) for g, q in yr.items()}, 'best', [(s[:-4], round(q)) for s, q in w[:3]], 'worst', [(s[:-4], round(q)) for s, q in w[-2:]]); return y, mo
if MODE == 'design':
    for side in (1, -1):
        for T in (.003, .006):
            for h in (8, 24): show(f"{'buy discount' if side > 0 else 'sell premium'} {T:.1%} {h}h", book(side, T, h), dn(2020, 10, 1), dn(2024, 1, 1))
else:
    side, T, h = int(sys.argv[4]), float(sys.argv[5]), int(sys.argv[6]); a, b = dn(2024, 1, 1), min(nd, dn(2026, 12, 1)); y, mo = show('kept', book(side, T, h), a, b); print(f'without the best day {1000 * (y.sum() - y.max()) / len(y):+.2f}, without the best month {1000 * (y.sum() - max(mo.values())) / len(y):+.2f} $ a day'); show('kept, one hour later', book(side, T, h, 1), a, b)
