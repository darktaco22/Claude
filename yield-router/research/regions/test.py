"""Question 78, the test as written in PLAN.txt. python3 -I test.py <data folder> design | final <variant 1-10> <+1|-1> | selfcheck
'design' prints nothing after 2024-12. All arrays: coins x hours from 2021-01-01; candle i starts at hour i and closes at i+1."""
import datetime as D, json, os, re, subprocess, sys, warnings
import numpy as np
warnings.filterwarnings('ignore')
W = sys.argv[1].rstrip('/') + '/'; MODE = sys.argv[2]; P = json.load(open(W + 'pick.json')); a0 = int(D.datetime(2021, 1, 1, tzinfo=D.timezone.utc).timestamp())
coin = lambda s: re.sub(r'^(1000000|10000|1000|1M)', '', s[:-4])
S = sorted({s for x in P['top'].values() for k in ('cb', 'up') for s in x[k]}); n = len(S); H = 51840; ND = H // 24
H = len(np.load(W + 'perp/BTCUSDT.npz')['p']); ND = H // 24; DAY = [D.datetime.fromtimestamp(a0 + 86400 * d, D.timezone.utc) for d in range(ND)]; CUT = next(d for d, x in enumerate(DAY) if x.year == 2025)
def load(k, name, f):
    p = W + k + '/' + name + '.npz'
    return np.load(p)[f] if os.path.exists(p) else np.full(H, np.nan)
def ffill(a):
    i = np.where(np.isfinite(a), np.arange(a.shape[1]), 0); np.maximum.accumulate(i, axis=1, out=i); return np.take_along_axis(a, i, 1)
perp, spot, spv, fund = (np.array([load(k, s, f) for s in S]) for k, f in (('perp', 'p'), ('spot', 'p'), ('spot', 'v'), ('fund', 'p')))
for a in (spot,): a[a <= 0] = np.nan
cb = np.array([load('cb', coin(s), 'p') for s in S]); up = np.array([load('up', coin(s), 'p') for s in S]); upv = np.array([load('up', coin(s), 'v') for s in S]); usdt = ffill(load('cb', 'USDT', 'p')[None])[0]
def daily(x, need=12):                                                                       # mean of the 24 closes known at 00:00 of day d (hours 24(d-1) .. 24d-1)
    y = x.reshape(len(x), ND, 24); m = np.where(np.isfinite(y).sum(2) >= need, np.nanmean(y, 2), np.nan); return np.concatenate([np.full((len(x), 1), np.nan), m[:, :-1]], 1)
def roll(x, k, f, need):                                                                     # over the k days before d, d itself left out
    o = np.full(x.shape, np.nan)
    for d in range(k, x.shape[1]):
        w = x[:, d - k:d]; o[:, d] = np.where(np.isfinite(w).sum(1) >= need, f(w), np.nan)
    return o
nm = lambda w: np.nanmean(w, 1); ns = lambda w: np.nanstd(w, 1, ddof=1)
def book(delay=0):
    px = ffill(perp); e = np.arange(ND) * 24 + delay; r = np.full((n, ND), np.nan); r[:, :-1] = px[:, e[1:]] / px[:, e[:-1]] - 1; r[~np.isfinite(perp[:, e])] = np.nan
    F = np.concatenate([np.zeros((n, 1)), np.cumsum(np.nan_to_num(fund), 1)], 1); f = np.zeros((n, ND)); f[:, :-1] = F[:, np.minimum(e[1:] + 2, H)] - F[:, e[:-1] + 2]; return r, f
def member(side):
    M = np.zeros((n, ND), bool); ix = {s: i for i, s in enumerate(S)}
    for d, x in enumerate(DAY):
        for s in P['top'].get(f'{x.year}-{x.month:02d}', {}).get(side, []): M[ix[s], d] = True
    return M
R0, F0 = book(); past = np.concatenate([np.full((n, 1), np.nan), R0[:, :-1]], 1); past[:, 1:] = np.where(np.isfinite(R0[:, :-1]), R0[:, :-1], np.nan)
px0 = ffill(perp); cl = np.full((n, ND), np.nan); cl[:, 1:] = px0[:, np.arange(1, ND) * 24 - 1]; dr = np.full((n, ND), np.nan); dr[:, 1:] = cl[:, 1:] / cl[:, :-1] - 1   # day returns fully known at 00:00
sd30 = roll(np.concatenate([dr[:, 1:], np.full((n, 1), np.nan)], 1), 30, ns, 20)                # uses dr up to and including day d
def cap99(g):
    o = g.copy(); a = np.abs(g)
    for i in range(len(g)):
        ok = np.where(np.isfinite(a[i]))[0]
        for j, d in enumerate(ok):
            if j >= 30: q = np.quantile(a[i, ok[:j]], .99); o[i, d] = np.clip(g[i, d], -q, q)
    return o
def z30(g): return (g - roll(g, 30, nm, 20)) / np.maximum(roll(g, 30, ns, 20), 1e-5)
def aged(g): f = np.isfinite(g); return np.array([[f[i, max(0, d - 45):max(0, d - 29)].any() for d in range(ND)] for i in range(n)])
def signals():
    out = {}
    for side, reg, v in (('cb', cb, 0), ('up', up, 2)):
        M = member(side); g = daily(np.log(reg) - np.log(spot)); g = g - np.nanmedian(np.where(M, g, np.nan), 0); wrong = roll(np.abs(g), 30, lambda w: np.nanmedian(w, 1), 20) > .10
        ok = M & aged(g) & ~wrong & np.isfinite(sd30) & (sd30 > 0); out[v + 1] = np.where(ok, z30(cap99(g)), np.nan)
        if side == 'up':
            dv = lambda x: np.concatenate([np.full((n, 1), np.nan), np.nansum(x.reshape(n, ND, 24), 2)[:, :-1]], 1); a, b = dv(upv), dv(spv); s = np.log(np.where((a > 0) & (b > 0), a / b, np.nan)); out[5] = np.where(ok, s - roll(s, 30, nm, 20), np.nan)
        print(side, 'coins usable per day, by year:', {y: int(np.mean([np.isfinite(out[v + 1][:, d]).sum() for d in range(ND) if DAY[d].year == y])) for y in range(2021, 2025)}, 'left out as another coin', int((wrong & M).any(1).sum()), flush=True)
    f = W + 'krw.csv'
    if not os.path.exists(f): subprocess.run(['curl', '-s', '--http1.1', '-m', '50', '-o', f, 'https://fred.stlouisfed.org/graph/fredgraph.csv?id=DEXKOUS'], check=True)
    K = {l.split(',')[0]: float(l.split(',')[1]) for l in open(f).read().split('\n')[1:] if ',' in l and l.split(',')[1][:1].isdigit()}; k = np.full(ND, np.nan); last = np.nan
    for d in range(ND):
        last = K.get((DAY[d] - D.timedelta(days=2)).strftime('%Y-%m-%d'), last); k[d] = last
    b = [S.index('BTCUSDT'), S.index('ETHUSDT')]; lu = daily(np.log(usdt)[None])
    for v, g in ((7, daily(np.log(cb[b]) - np.log(spot[b])) - lu), (9, daily(np.log(up[b]) - np.log(spot[b])) - lu - np.log(k))): z = np.full((n, ND), np.nan); z[b] = z30(g); out[v] = z
    return out
def weights(sig, v):
    w = np.zeros((n, ND))
    for d in range(ND):
        x = sig[:, d]; i = np.where(np.isfinite(x))[0]
        if v <= 6:
            if len(i) < 15: continue
            i = i[np.argsort(x[i], kind='stable')]; k = len(i) // 5
            for j, sg in ((i[-k:], .5), (i[:k], -.5)): q = 1 / sd30[j, d]; w[j, d] = sg * q / q.sum()
        elif len(i): q = 1 / sd30[i, d]; w[i, d] = np.nan_to_num(np.clip(x[i], -1, 1) * q / q.sum())
    if v % 2 == 0: w = np.array([np.convolve(y, np.ones(5) / 5)[:ND] for y in w])               # five days: the average of the last five answers
    return w
def run(w, r, f, cost=.00095):
    g = np.nansum(w * np.nan_to_num(r), 0); sc = np.zeros(ND)
    for d in range(61, ND):
        h = g[d - 60:d]                                                                      # the last of these days ends at 01:00 of day d, when we trade
        if (h != 0).sum() >= 30: sc[d] = min(1.5, .2 / (h.std(ddof=1) * 365 ** .5))
    W1 = w * sc; t = np.abs(np.diff(np.concatenate([np.zeros((n, 1)), W1], 1), axis=1)).sum(0); return (W1 * np.nan_to_num(r)).sum(0) - (W1 * f).sum(0) - cost * t, W1, t
def show(x, a, b):
    x = x[a:b]; i = np.where(x != 0)[0]
    if len(i) < 100: return 'too few days'
    x = x[i[0]:]; y = len(x) / 365; s = x.mean() / x.std(ddof=1) * 365 ** .5; c = np.cumprod(1 + x); mo = [x[j:j + 30].sum() > 0 for j in range(0, len(x) - 29, 30)]
    return f'per risk {s:+.2f}  t {s * y ** .5:+.1f}  $ a day {x.mean() * 1000:+.2f}  worst drop {(1 - c / np.maximum.accumulate(c)).max():.0%}  months up {np.mean(mo):.0%}  {y:.1f} years'
NAMES = {1: 'American gap, 1 day', 2: 'American gap, 5 days', 3: 'Korean gap, 1 day', 4: 'Korean gap, 5 days', 5: 'Korean volume share, 1 day', 6: 'Korean volume share, 5 days', 7: 'BTC/ETH American premium, 1 day', 8: 'BTC/ETH American premium, 5 days', 9: 'BTC/ETH Korean premium, 1 day', 10: 'BTC/ETH Korean premium, 5 days'}
if MODE == 'selfcheck':                                                                      # changing everything after day c must not change any weight up to c
    c = 900; A = {v: weights(x, v) for v, x in signals().items()}; rng = np.random.default_rng(1)
    for a in (perp, spot, cb, up, upv, spv, usdt[None]): a[:, 24 * c:] *= np.exp(rng.normal(0, .2, a[:, 24 * c:].shape))
    px0 = ffill(perp); cl[:, 1:] = px0[:, np.arange(1, ND) * 24 - 1]; dr[:, 1:] = cl[:, 1:] / cl[:, :-1] - 1; sd30 = roll(np.concatenate([dr[:, 1:], np.full((n, 1), np.nan)], 1), 30, ns, 20)
    B = {v: weights(x, v) for v, x in signals().items()}; print('largest change up to day c', {v: float(np.abs(A[v][:, :c + 1] - B[v][:, :c + 1]).max()) for v in A}, 'after it', {v: round(float(np.abs(A[v][:, c + 1:] - B[v][:, c + 1:]).max()), 2) for v in A}); sys.exit()
X = signals()
def keep(sig):                                                                               # question 98: in at the outer fifth, out when it crosses the middle
    w = np.zeros((n, ND)); st = np.zeros(n)
    for d in range(ND):
        x = sig[:, d]; i = np.where(np.isfinite(x))[0]; st[~np.isfinite(x)] = 0
        if len(i) < 15: st[:] = 0; continue
        i = i[np.argsort(x[i], kind='stable')]; k = len(i) // 5; rk = np.empty(len(i)); rk[:] = np.arange(len(i)) / (len(i) - 1); s0 = st[i]; s0[(s0 > 0) & (rk < .5)] = 0; s0[(s0 < 0) & (rk > .5)] = 0; s0[-k:] = 1; s0[:k] = -1; st[i] = s0
        for sg in (1, -1): j = i[s0 == sg]; q = 1 / sd30[j, d]; w[j, d] = sg * .5 * q / q.sum()
    return w
def rush():
    dv = lambda x: np.concatenate([np.full((n, 1), np.nan), np.nansum(x.reshape(n, ND, 24), 2)[:, :-1]], 1); a, b = dv(upv), dv(spv); s5 = lambda x: np.array([np.convolve(np.nan_to_num(y), np.ones(5))[:ND] for y in x]); q = np.log(np.where((a > 0) & (b > 0), s5(a) / s5(b), np.nan))
    ten = weights(X[5], 5); ten = np.array([np.convolve(y, np.ones(10) / 10)[:ND] for y in ten]); return {'A': -keep(X[5]), 'B': -ten, 'C': -keep(np.where(np.isfinite(X[5]), q - roll(q, 30, nm, 20), np.nan))}
if MODE == 'rush':
    Q = rush(); o = {}
    for k, w in Q.items(): o[k], W1, t = run(w, R0, F0); print(k, show(o[k], 0, CUT), ' before costs', show(run(w, R0, F0 * 0, 0)[0], 0, CUT)[:15], f' traded a day {t[:CUT][t[:CUT] > 0].mean():.2f}')
    for k, m in (('1-day', 1), ('5-day', 5)):
        g = np.full((n, ND), np.nan); g[:, m:] = cl[:, m:] / cl[:, :-m] - 1; g = np.where(np.isfinite(X[5]), g, np.nan); w = -keep(g); y, W1, t = run(w, R0, F0); print(f'against the {k} move ', show(y, 0, CUT), 'daily link with A, B, C', [round(float(np.corrcoef(y[100:CUT], o[z][100:CUT])[0, 1]), 2) for z in 'ABC'])
elif MODE == 'rushfinal':
    w = rush()[sys.argv[3]]
    for dl in (0, 1, 4): r, f = book(dl); x, W1, t = run(w, r, f); print('delay +%d h' % dl, 'design', show(x, 0, CUT), '| kept years', show(x, CUT, ND)); (dl == 0) and np.savez(W + 'result.npz', x=x, W=W1, r=r, f=f)
elif MODE == 'design':
    for v in range(1, 11):
        w = weights(X[v if v in X else v - 1], v)
        for sg in (1, -1): x, W1, t = run(sg * w, R0, F0); print(f'{v:2d} {NAMES[v]:34s} {"follow" if sg > 0 else "fade  "}', show(x, 0, CUT), ' before costs', show(run(sg * w, R0, F0 * 0, 0)[0], 0, CUT)[:15], f' traded a day {t[:CUT][t[:CUT] > 0].mean():.2f}')
else:
    v, sg = int(sys.argv[3]), int(sys.argv[4]); w = sg * weights(X[v if v in X else v - 1], v)
    for dl in (0, 1, 4): r, f = book(dl); x, W1, t = run(w, r, f); print('delay +%d h' % dl, 'design', show(x, 0, CUT), '| kept years', show(x, CUT, ND)); (dl == 0) and np.savez(W + 'result.npz', x=x, W=W1, r=r)
