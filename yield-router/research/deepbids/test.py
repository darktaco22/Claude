"""Question 130. python3 -I test.py <hourly folder> design | kept <k> <hold> | made-up"""
import datetime as D, glob, os, sys, warnings
import numpy as np
warnings.filterwarnings('ignore'); SKIP = {'USDC', 'TUSD', 'PAX', 'BUSD', 'USDS', 'USDP', 'FDUSD', 'EUR', 'GBP', 'AUD', 'DAI', 'SUSD', 'UST', 'USDE', 'USD1', 'BTCDOM', 'DEFI', 'XAU', 'XAG', 'PAXG', 'XAUT'}; D0 = D.date(2020, 9, 1); dn = lambda *a: (D.date(*a) - D0).days
def sigma(c):                                                                     # usual hourly swing of the 168 hours before each hour
    r = np.zeros(len(c)); r[1:] = np.nan_to_num(c[1:] / c[:-1] - 1); a = np.concatenate([[0], np.cumsum(r)]); b = np.concatenate([[0], np.cumsum(r ** 2)]); s = np.full(len(c), np.nan); i = np.arange(168, len(c)); s[168:] = np.sqrt(np.maximum((b[i] - b[i - 168]) / 168 - ((a[i] - a[i - 168]) / 168) ** 2, 0)); return s
def trades(lo, c, ok, k, hold, through=.002):                                      # list of (hour filled, return after costs, return if bought at that hour's close instead)
    n = len(c); pc = np.full(n, np.nan); pc[1:] = c[:-1]; bid = pc * (1 - np.maximum(k * sigma(c), .03)); hit = np.flatnonzero(ok & (lo <= bid * (1 - through)) & np.isfinite(bid)); out, free = [], 0
    for t in hit:
        if t < free: continue
        e = min(t + hold, n - 1)
        while e > t and not np.isfinite(c[e]): e -= 1
        if not np.isfinite(c[e]): continue
        out.append((t, c[e] / bid[t] * (1 - .0025) / (1 + .00015) - 1, c[e] / c[t] - 1, e)); free = e + 1
    return out
if sys.argv[1] == 'made-up':
    R = np.random.default_rng(1); n = 40000
    for lab, back in (('walk', 0.), ('crashes half undone', .5)):
        r = R.normal(0, .005, n); cr = R.random(n) < .003; d = np.where(cr, -R.uniform(.05, .15, n), 0); c = 100 * np.exp(np.cumsum(r + d * (1 - back))); lo = np.minimum(np.roll(c, 1), c) * (1 - abs(R.normal(0, .002, n))); lo = np.where(cr, np.roll(c, 1) * np.exp(r + d), lo); lo[0] = c[0]; T = trades(lo, c, np.ones(n, bool), 6, 0); print(lab, len(T), 'trades', f'{np.mean([x[1] for x in T]):+.2%}')
    sys.exit()
W, MODE = sys.argv[1], sys.argv[2]; DROP = set(open(os.path.join(W.rstrip('/'), '../young/drop.txt')).read().split()); F = [f for f in sorted(glob.glob(W.rstrip('/') + '/*USDT.npz')) if os.path.basename(f)[:-8] not in SKIP and os.path.basename(f)[:-4] not in DROP]; nd = 0; X = []
for f in F: z = np.load(f); X.append((int(z['a']), z['z'])); nd = max(nd, (int(z['a']) + z['z'].shape[1]) // 24)
V = np.zeros((len(F), nd + 1))
for i, (a, z) in enumerate(X):
    v = np.zeros(nd * 24); m = min(len(v) - a, z.shape[1]); v[a:a + m] = np.nan_to_num(z[4][:m]); V[i, 1:] = np.cumsum(v.reshape(nd, 24).sum(1))
top = np.zeros((len(F), nd), bool)
for d in range(30, nd): q = np.where([a // 24 + 30 <= d for a, _ in X], V[:, d] - V[:, d - 30], 0); j = np.argsort(-q, kind='stable')[:30]; top[j[q[j] > 0], d] = True
print('most often among the 30:', [os.path.basename(F[i])[:-8] for i in np.argsort(-top.sum(1))[:14]])
def book(k, hold, through=.002):
    T = []
    for i, (a, z) in enumerate(X):
        if not top[i].any(): continue
        m = min(nd * 24 - a, z.shape[1]); c = np.where(np.nan_to_num(z[4][:m]) > 0, z[3][:m], np.nan).astype(float); lo = z[2][:m].astype(float); ok = np.repeat(top[i], 24)[a:a + m] & np.isfinite(c); T += [(a + t, r, b, i, a + e) for t, r, b, e in trades(lo, c, ok, k, hold, through)]
    T.sort(); op, out = [], []
    for x in T:                                                                     # at most 30 open at once (150%)
        op = [e for e in op if e >= x[0]]
        if len(op) < 30: op.append(x[4]); out.append(x)
    return out
def show(lab, T, a, b):
    T = [x for x in T if a * 24 <= x[0] < b * 24]; y = np.zeros(nd + 3)
    for x in T: y[x[4] // 24] += .05 * x[1]
    y = y[a:b]; ev = {}
    for x in T: ev.setdefault(x[0] // 24, []).append(x[1])
    e = np.array([np.mean(v) for v in ev.values()]); t = e.mean() / e.std(ddof=1) * len(e) ** .5; v = np.cumprod(1 + y); mo = {}
    for i, q in enumerate(y): g = (D0 + D.timedelta(a + i)).strftime('%Y-%m'); mo[g] = mo.get(g, 0) + q
    yr = {}
    for g, q in mo.items(): yr[g[:4]] = yr.get(g[:4], 0) + 1000 * q
    print(f"{lab:26} {len(T):5} trades on {len(e):4} days, {np.mean([x[1] for x in T]):+.2%} a trade (by day {e.mean():+.2%}, t {t:.1f}; bought at the close instead {np.nanmean([x[2] for x in T]):+.2%}), per risk {y.mean() / y.std() * 365 ** .5:+.2f}, $ a day {1000 * y.mean():+.2f}, worst drop {(1 - v / np.maximum.accumulate(v)).max():.0%}, $ a year", {g: round(q) for g, q in yr.items()}); return y, mo
if MODE == 'design':
    for k in (6, 10):
        for h in (0, 3, 24): show(f'bid {k} swings under, {h} h', book(k, h), dn(2020, 10, 1), dn(2024, 1, 1))
else:
    k, h = int(sys.argv[3]), int(sys.argv[4]); a, b = dn(2024, 1, 1), min(nd, dn(2026, 12, 1)); y, mo = show('kept', book(k, h), a, b); print(f'without the best day {1000 * (y.sum() - y.max()) / len(y):+.2f}, without the best month {1000 * (y.sum() - max(mo.values())) / len(y):+.2f} $ a day'); show('kept, 1% through', book(k, h, .01), a, b)
