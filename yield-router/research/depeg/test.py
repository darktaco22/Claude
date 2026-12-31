"""Question 112. python3 -I test.py <folder>"""
import datetime as D, sys
import numpy as np
W = sys.argv[1].rstrip('/') + '/'; BANK = 'USDC PAX USDP TUSD BUSD FDUSD USD1 RLUSD XUSD USDS USDSB'.split(); REST = 'USDE DAI SUSD UST'.split(); T0, STEP = 1525132800, 300; N = (1796083200 + 86400 - T0) // STEP; day = lambda i: D.datetime.fromtimestamp(T0 + i * STEP, D.timezone.utc).strftime('%Y-%m-%d %H:%M'); C, Q = {}, {}
for n in BANK + REST:
    x = np.load(W + n + '.npy'); i = ((x[:, 0] - T0) // STEP).astype(int); k = (i >= 0) & (i < N) & (x[:, 4] > 0); c = np.full(N, np.nan); q = np.zeros(N); c[i[k]] = x[k, 2]; q[i[k]] = x[k, 3]; C[n], Q[n] = c, q
cut = (int(D.datetime(2024, 1, 1, tzinfo=D.timezone.utc).timestamp()) - T0) // STEP; C['USDS new'] = np.where(np.arange(N) >= cut, C['USDS'], np.nan); Q['USDS new'] = Q['USDS']; C['USDS'] = np.where(np.arange(N) < cut, C['USDS'], np.nan); REST.append('USDS new')
A = np.array([C[n] for n in BANK]); cnt = np.isfinite(A).sum(0); import warnings; warnings.filterwarnings('ignore'); md = np.full(N, np.nan); k = cnt >= 2; md[k] = np.nanmedian(A[:, k], 0); C['USDT'] = 1 / md; Q['USDT'] = np.nansum([Q[n] for n in BANK], 0)
def trades(n, lim, out=.997, delay=1, hold=30 * 288, cost=.001):
    c = C[n]; g = np.where(np.isfinite(c))[0]; o = []; last = -1
    for i in g[c[g] < lim]:
        if i <= last: continue
        j = g[np.searchsorted(g, i + delay)] if i + delay <= g[-1] else None
        if j is None or c[j] >= lim or j - i > 12 + delay: continue
        e = g[(g > j) & (g <= j + hold)]; up = e[c[e] >= out]
        if len(up): s = g[min(np.searchsorted(g, up[0]) + 1, len(g) - 1)]
        elif len(e): s = e[-1]
        else: continue
        o.append(dict(n=n, i=j, buy=c[j], sell=c[s], r=c[s] / c[j] * (1 - cost) ** 2 - 1, h=(s - j) / 12, usd=Q[n][j:j + 12].sum(), low=np.nanmin(c[j:s + 1]))); last = s
    return o
def book(tr, show=False):
    tr = sorted(tr, key=lambda t: t['i']); held = []; v = 1000.; ev = []; pnl = []
    for t in tr:
        held = [h for h in held if h > t['i']]
        if len(held) >= 2: continue
        held.append(t['i'] + t['h'] * 12); g = 500 * t['r']; pnl.append((t['i'], g, t))
        if not ev or t['i'] - ev[-1] > 7 * 288: ev.append(t['i'])
    if not pnl: return 'no trade'
    x = np.array([p[1] for p in pnl]); c23 = (int(D.datetime(2023, 1, 1, tzinfo=D.timezone.utc).timestamp()) - T0) // STEP; old = np.array([p[0] < c23 for p in pnl]); yr = N / 288 / 365
    if show:
        for i, g, t in pnl: print(f"   {day(i)} {t['n']:8s} bought {t['buy']:.4f} sold {t['sell']:.4f} after {t['h']:.1f} h, lowest {t['low']:.4f}, {g:+.2f} $, traded in that hour ${t['usd']:,.0f}")
    return f'trades {len(x)} events {len(ev)} won {np.mean(x > 0):.0%} sum ${x.sum():+.0f} = ${x.sum() / yr:+.1f} a year, before 2023 {x[old].sum():+.0f}, since {x[~old].sum():+.0f}, worst {x.min():+.1f}'
al = lambda names, lim, **k: [t for n in names for t in trades(n, lim, **k)]; B = BANK + ['USDT']
print('coins', {n: (day(np.where(np.isfinite(C[n]))[0][0])[:10], f'{np.nanmin(C[n]):.3f}', f'{np.mean(C[n][np.isfinite(C[n])] < .985):.2%}') for n in B + REST})
print('\nTHE RULE: bank-backed and USDT, under 0.985'); print(book(al(B, .985), True))
for lim in (.99, .975): print('under', lim, book(al(B, lim)))
print('all coins under 0.985', book(al(B + REST, .985), True)); print('an hour later', book(al(B, .985, delay=12)))
