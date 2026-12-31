"""Question 116. python3 -I test.py <young folder>"""
import contextlib, datetime as D, io, os, sys
import numpy as np
H_ = os.path.dirname(os.path.abspath(__file__)); Y_ = sys.argv[1]; path = H_ + '/../trendwide/test.py'; g = {'__file__': path, '__name__': 'x'}; sys.argv = ['x', Y_, 'design']
with contextlib.redirect_stdout(io.StringIO()): exec(open(path).read().split("a, c, z = dn(2021, 1)")[0], g)
P, F, r, cv, B, n, ND, have, dn = (g[k] for k in ('P', 'F', 'r', 'cv', 'B', 'n', 'ND', 'have', 'dn')); T, big = g['answers'](30); y, turn, H = g['run'](T, big); R = np.nan_to_num(r); F = np.nan_to_num(F); y = np.nan_to_num(y)
prev = np.zeros((n, ND)); prev[:, 1:] = H[:, :-1]; pr = prev * R; fu = -prev * F; u = np.abs(np.diff(np.concatenate([np.zeros((n, 1)), H], 1), axis=1)); co = -u * np.where(big, .00095, .00145); al = pr + fu + co
rank = np.full((n, ND), 99)
for d in range(60, ND): v = np.where(have[:, d] & (d - B >= 60), cv[:, d + 1] - cv[:, d - 29], 0); o = np.argsort(-v, kind='stable'); rank[o, d] = np.arange(n)
rk = np.full((n, ND), 99); rk[:, 2:] = rank[:, :-2]; PER = (('2020-09 to 2021', dn(2020, 9), dn(2022, 1)), ('2022 to 2024', dn(2022, 1), dn(2025, 1)), ('2025 to 2026-11', dn(2025, 1), ND - 1)); f = lambda x: f'{1000 * x:+.2f}'
def st(x): return f'{1000 * x.mean():+.2f} (t {x.mean() / x.std(ddof=1) * len(x) ** .5:+.1f})'
print('$ a day per $1,000')
for lab, a, b in PER:
    s = slice(a, b); L = np.where(prev > 0, al, 0).sum(0)[s]; Sh = np.where(prev < 0, al, 0).sum(0)[s]; lg = np.maximum(prev, 0).sum(0)[s].mean(); sg = np.maximum(-prev, 0).sum(0)[s].mean()
    print(f'\n{lab}: all {st(y[s])} | price {f(pr.sum(0)[s].mean())} funding {f(fu.sum(0)[s].mean())} costs {f(co.sum(0)[s].mean())}\n   long side {st(L)}, on average {lg:.2f} of the account | short side {st(Sh)}, on average {sg:.2f}')
    for nm, lo, hi in (('10 biggest', 0, 10), ('next 10', 10, 20), ('last 10', 20, 30), ('fallen out', 30, 999)):
        m = (rk >= lo) & (rk < hi); print(f'   {nm:10s}: long {f(np.where(m & (prev > 0), al, 0).sum(0)[s].mean())} short {f(np.where(m & (prev < 0), al, 0).sum(0)[s].mean())}', end=';')
    tr, cr = [], []
    for d in range(max(a, 90), b, 7):
        t = np.where((rank[:, d] < 30) & have[:, d] & have[:, d - 42])[0]; x = R[t, d - 41:d + 1]; sd = x.std(1); q = np.mean([np.abs(x[:, -k:].sum(1)) / np.maximum(sd, 1e-4) / k ** .5 for k in (21, 28, 35, 42)]); tr.append(q); c = np.corrcoef(x[sd > 0]); cr.append(np.nanmean(c[np.triu_indices(len(c), 1)]))
    print(f'\n   move of 21 to 42 days against its swing {np.mean(tr):.2f} (pure chance 0.80) | how alike the coins move {np.mean(cr):.2f} | typical daily swing of a coin {np.mean([np.nanstd(R[np.where(rank[:, d] < 30)[0], d - 29:d + 1], 1).mean() for d in range(max(a, 60), b, 7)]):.1%} | book size {np.abs(prev).sum(0)[s].mean():.2f}x')
bt = R[g['N'].index('BTCUSDT')]
print('\nBitcoin itself, $ a day at a 20% swing:', {lab: f((bt[a:b] * np.minimum(1.5, .2 / 365 ** .5 / np.array([bt[max(0, i - 30):i].std() for i in range(a, b)]))).mean()) for lab, a, b in PER})
