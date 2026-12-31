"""Question 106. python3 -I test.py <data folder> check | design | final"""
import datetime as D, glob, json, os, re, sys
import numpy as np
W, MODE = sys.argv[1].rstrip('/') + '/', sys.argv[2]; E0 = D.date(2020, 9, 1).toordinal() - D.date(1970, 1, 1).toordinal(); ND = D.date(2026, 12, 1).toordinal() - D.date(2020, 9, 1).toordinal(); dn = lambda y, m, d=1: D.date(y, m, d).toordinal() - D.date(2020, 9, 1).toordinal()
OUT = set('BTCDOM DEFI ALL BLUEBIRD FOOTBALL USDC BUSD TUSD FDUSD USDE USD1 EUR XAU XAG XPT XPD PAXG XAUT COPPER CL BZ NATGAS TSLA MSTR COIN HOOD CRCL AMZN INTC PLTR NVDA GOOGL GOOG META AAPL MSFT NFLX AMD MU SNDK QQQ SPY EWY EWJ TSM ORCL BABA PAYP SOXL TQQQ BMNR BNC BRKB STRC XLE ANTHROPIC OPENAI MOONSHOT'.split())
core = lambda s: re.sub(r'^(1000000|10000|1000|1M)', '', s[:-4]); N, P, V, F, B, NEW, DROP = [], [], [], [], [], [], []; REUSED = {'LIT', 'ANT', 'NU', 'MDT'}
def quiet(k, w):
    "how much it moves at weekends against the week: stocks and metals hardly move"
    m = [(d, abs(w[i] / w[i - 1] - 1)) for i, d in enumerate(k) if i and d - k[i - 1] == 1]; a = [x for d, x in m if (d + 3) % 7 in (5, 6)]; b = [x for d, x in m if (d + 3) % 7 not in (5, 6)]
    return np.mean(a) / max(np.mean(b), 1e-9) if len(a) > 8 and b else 1.
for x in sorted(glob.glob(W + 'c/*.json')):
    s = os.path.basename(x)[:-5]
    if core(s) in OUT: continue
    q = json.load(open(x)); k = sorted(int(d) for d, y in q['c'].items() if y[1] > 0); cut = [0] + [i for i in range(1, len(k)) if k[i] - k[i - 1] >= 10] + [len(k)]
    for part, (i0, i1) in enumerate(zip(cut, cut[1:])):
        kk = k[i0:i1]
        if len(kk) < 60: continue
        w = [q['c'][str(d)][0] for d in kk]; z = quiet(kk, w)
        if kk[0] > 20392 and z < .4: DROP.append((core(s), round(z, 2))); continue              # 20392 = 2025-10-31
        p, v, f = np.full(ND, np.nan), np.zeros(ND), np.zeros(ND)
        for d in kk:
            if 0 <= d - E0 < ND: p[d - E0], v[d - E0] = q['c'][str(d)]
            elif d < E0: pass
        for d, y in q['f'].items():
            if 0 <= int(d) - E0 < ND and kk[0] <= int(d) <= kk[-1]: f[int(d) - E0] = y
        if np.isfinite(p).any(): N.append(s if part == 0 else s + '#%d' % part); P.append(p); V.append(v); F.append(f); B.append(kk[0] - E0); NEW.append(part > 0 and core(s) in REUSED)
for p in P:                                                                                   # short breaks: price stands still, the change falls on the first day after
    g = np.where(np.isfinite(p))[0]
    for a_, b_ in zip(g, g[1:]):
        if 1 < b_ - a_ < 10: p[a_ + 1:b_] = p[a_]
P, V, F, B = map(np.array, (P, V, F, B)); n = len(N); FS = json.load(open(W + 'first.json')) if os.path.exists(W + 'first.json') else {}
G = np.array([min(b0, dn(*map(int, FS[core(s.split('#')[0])].split('-')))) if FS.get(core(s.split('#')[0])) and not nw else b0 for s, b0, nw in zip(N, B, NEW)])                 # first month on Binance at all (spot or perp)
r = np.full((n, ND), np.nan); r[:, 1:] = P[:, 1:] / P[:, :-1] - 1; b, e = N.index('BTCUSDT'), N.index('ETHUSDT'); cv = np.concatenate([np.zeros((n, 1)), np.cumsum(V, 1)], 1)
wk = [d for d in range(120, ND - 2) if (D.date(2020, 9, 1) + D.timedelta(d)).weekday() == 6]  # Sundays: decide on the close of day d
def stat(d):
    x = r[:, d - 59:d + 1]; g = np.isfinite(x); sw = np.nanstd(np.where(g, x, np.nan)[:, -30:], 1); m = x[b]; X = np.where(g, x, 0); bt = (X * m).sum(1) / np.maximum((g * m ** 2).sum(1), 1e-9); return sw, bt
import warnings; warnings.filterwarnings('ignore'); ST = {d: stat(d) for d in wk}
def side(i, sw):
    w = 1 / np.maximum(sw[i], .01); w /= w.sum()
    for _ in range(20): w = np.minimum(w, max(.1, 1 / len(i))); w /= w.sum()
    return w
def weights(lo, hi, other):
    T = np.full((n, ND), np.nan); cnt = []
    for d in wk:
        sw, bt = ST[d]; age = d - G; ok = np.isfinite(P[:, d]) & np.isfinite(sw) & (sw > 0) & (d - B >= 45); vol = np.where(ok, cv[:, d + 1] - cv[:, d - 29], 0); top = np.argsort(-vol, kind='stable')[:100]; top = top[vol[top] > 0]; y = top[(age[top] >= lo) & (age[top] <= hi)]; w = np.zeros(n)
        o = top[age[top] > 1095] if other == 'old' else np.array([b, e])
        if len(y) >= 8 and (other != 'old' or len(o) >= 8):
            wy = side(y, sw); wo = side(o, sw) if other == 'old' else np.array([.5, .5]); by, bo = (wy * bt[y]).sum(), (wo * bt[o]).sum()
            if by > .2 and bo > .2: w[y] -= wy; w[o] += wo * min(3, by / bo); cnt.append((d, len(y), len(o)))
        T[:, d] = w
    return T, cnt
def run(T, lag=1, cost=.00095, detail=False):
    """target of Sunday d is traded at the close of day d+lag and held over the days after it"""
    h, sc, Y, C = np.zeros(n), 0., np.zeros(ND), np.zeros((n, ND)); raw = np.zeros(ND); hr = np.zeros(n); turn = 0
    for d in range(1, ND):
        x = np.nan_to_num(r[:, d]); c = h * x - h * F[:, d]; Y[d] += c.sum(); C[:, d] = c; raw[d] = (hr * x).sum(); h = h * (1 + x)
        dead = (h != 0) & ~np.isfinite(P[:, d]); Y[d] -= cost * np.abs(h[dead]).sum(); h[dead] = 0; hr = np.where(np.isfinite(P[:, d]), hr, 0)
        if d - lag >= 0 and np.isfinite(T[0, d - lag]):
            t = np.where(np.isfinite(P[:, d]), T[:, d - lag], 0); hr = t; s = raw[max(0, d - 59):d + 1]; s = s[s != 0]; s = s.std(ddof=1) * 365 ** .5 if len(s) >= 20 else .6; g = np.abs(t).sum(); k = min(.2 / s, 1.5 / g) if g > 0 and s > 0 else 0
            t = t * k; u = np.abs(t - h).sum(); Y[d] -= cost * u; turn += u; h = t
    return (Y, C) if detail else Y
def show(x):
    v = np.cumprod(1 + x); m = [x[i:i + 30].sum() > 0 for i in range(0, len(x) - 29, 30)]; s = x.mean() / x.std(ddof=1) * 365 ** .5 if x.std() > 0 else 0
    return f'per risk {s:+.2f}  t {s * (len(x) / 365) ** .5:+.1f}  $ a day {x.mean() * 1000:+.2f}  worst drop {(1 - v / np.maximum.accumulate(v)).max():.0%}  months up {np.mean(m):.0%}'
a, c, z = dn(2021, 7), dn(2025, 1), ND - 1; VAR = [(lo, hi, o) for o in ('old', 'BTC+ETH') for lo, hi in ((45, 180), (45, 365), (180, 540))]
if MODE == 'check':
    print('left out as stocks etc:', len(DROP), 'the least clear', sorted(DROP, key=lambda x: -x[1])[:14]); zz = sorted((round(float(quiet(list(np.where(np.isfinite(p))[0] + E0), p[np.isfinite(p)])), 2), m) for m, p, b0 in zip(N, P, B) if b0 + E0 > 20392); print('kept, started after 2025-10:', len(zz), 'the quietest at weekends', zz[:16])
    last = np.array([np.where(np.isfinite(p))[0].max() if np.isfinite(p).any() else 0 for p in P]); print('coins', n, 'ended before 2026-11', int((last < ND - 31).sum()), 'days with a price but no funding %.1f%%' % (100 * ((F == 0) & np.isfinite(P)).sum() / np.isfinite(P).sum()))
    for v in VAR[:3]: T, k = weights(*v); print(v, 'weeks with a position', len(k), 'first', D.date(2020, 9, 1) + D.timedelta(k[0][0]) if k else None, 'young a week by year', {y: round(float(np.mean([q[1] for q in k if dn(y, 1) <= q[0] < dn(y + 1, 1)] or [0]))) for y in range(2021, 2027)}, 'old', {y: round(float(np.mean([q[2] for q in k if dn(y, 1) <= q[0] < dn(y + 1, 1)] or [0]))) for y in range(2021, 2027)})
    x = np.abs(r); i = np.argwhere(x > 3); print('daily moves over 300%:', [(N[j], str(D.date(2020, 9, 1) + D.timedelta(int(d))), round(float(r[j, d]), 1)) for j, d in i][:20]); sys.exit()
best = None
for v in VAR:
    T, k = weights(*v); y = run(T); s = y[a:c].mean() / max(y[a:c].std(), 1e-9) * 365 ** .5; print(f'{v[0]:3d}-{v[1]:3d} days against {v[2]:8s} weeks {len(k):3d}  {show(y[a:c])}')
    if best is None or s > best[0]: best = (s, v)
s, v = best; t = s * ((c - a) / 365) ** .5; go = s > .8 and t > 1.5; print('picked', v, 'per risk %.2f t %.1f' % (s, t), 'GATE', 'passed' if go else 'NOT passed: stop')
if MODE == 'final' and go:
    T, _ = weights(*v); y, C = run(T, detail=True); print('kept          ', show(y[c:z])); print('a day later   ', show(run(T, 2)[c:z])); g = C[:, c:z].sum(1); o = np.argsort(-g); print('best coins', [(N[i], round(float(g[i]) * 1000)) for i in o[:4]], 'worst', [(N[i], round(float(g[i]) * 1000)) for i in o[-4:]], 'sum $', round(float(g.sum()) * 1000)); print('without the best three $ a day %+.2f' % ((y[c:z].sum() - g[o[:3]].sum()) / (z - c) * 1000))
    yo = np.where(T < 0, T, 0); print('young side alone $ a day %+.2f, old side alone %+.2f' % tuple(1000 * C[:, c:z][s_].sum() / (z - c) for s_ in ((T[:, wk].min(1) < 0), (T[:, wk].min(1) >= 0)))); np.save(W + 'young.npy', y)
