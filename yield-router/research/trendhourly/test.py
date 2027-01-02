"""Question 135. python3 -I test.py <young data folder> <hourly folder> design | kept <H30|H10|B10>"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ARG = sys.argv[:]; HF = ARG[2].rstrip('/'); MODE = ARG[3]; sys.argv = [ARG[0], ARG[1], MODE]; __file__ = HERE + '/../trendwide/test.py'; exec(open(__file__).read().split("a, c, z = dn(2021, 1)")[0])      # P V F B r cv have run show
MODE = ARG[3]; OFF = 18506 - E0                                                                    # the hourly files start on 2020-09-01 = day 18506
HR = np.full((n, ND, 24), np.nan, np.float32); miss = []
for i, s in enumerate(N):
    f = f'{HF}/{s if s.endswith("USDT") else s + "USDT"}.npz'
    if not os.path.exists(f): miss.append(s); continue
    z = np.load(f); a = int(z['a']); c = np.where(np.nan_to_num(z['z'][4]) > 0, z['z'][3], np.nan).astype(float); q = np.full(a + len(c) + 48, np.nan); q[a:a + len(c)] = c; m = len(q) // 24; q = q[:m * 24]; x = np.full(len(q), np.nan); x[1:] = q[1:] / q[:-1] - 1; x = x.reshape(m, 24)
    lo, hi = max(0, OFF), min(ND, OFF + m); HR[i, lo:hi] = x[lo - OFF:hi - OFF]
HR = np.clip(HR, -.6, .6); full = np.isfinite(HR).mean(2); H0 = np.nan_to_num(HR)
def book(kind):
    T = np.zeros((n, ND)); big = np.zeros((n, ND), bool); L = int(kind[1:]) if kind != 'base' else 0
    for d in range(60, ND):
        ok = have[:, d] & (d - B >= 60) & np.all([have[:, d - k] for k in LOOK], 0); vol = np.where(ok, cv[:, d + 1] - cv[:, d - 29], 0); top = np.argsort(-vol, kind='stable')[:30]; top = top[vol[top] > 0]; big[top, d] = True
        if len(top) < 5: continue
        x = np.nan_to_num(r[top, d - 29:d + 1]); s = sum(np.sign(P[top, d] - P[top, d - k]) for k in LOOK); v = x.std(1)
        if kind[0] == 'H': h = H0[top, d - L + 1:d + 1]; hv = np.sqrt((h ** 2).sum((1, 2)) / L); v = np.where(full[top, d - L + 1:d + 1].mean(1) >= .8, hv, v)
        w = np.where(v > 0, np.sign(s) / np.maximum(v, 1e-4), 0); g = np.abs(w).sum()
        if g == 0: continue
        w /= g; sw = (w[:, None] * x).sum(0).std() * 365 ** .5
        if L and full[top, d - L + 1:d + 1].mean() >= .8: sw = np.sqrt(((w[:, None, None] * H0[top, d - L + 1:d + 1]).sum(0) ** 2).sum() / L * 365)
        T[top, d] = w * (min(1.5, .2 / sw) if sw > 0 else 0)
    c = np.cumsum(T, 1); c[:, 7:] = c[:, 7:] - c[:, :-7]; return c / 7, big
a, c_, z = dn(2021, 1), dn(2025, 1), ND - 1; per = lambda x: x.mean() / x.std(ddof=1) * 365 ** .5; yr = lambda y, i, j: [round(1000 * float(y[max(i, dn(q, 1)):min(j, dn(q + 1, 1))].mean()), 2) for q in range(2021, 2027) if dn(q, 1) < j and dn(q + 1, 1) > i]
def line(lab, T, big, i, j, lag=1): y, t, H = run(T, big, lag); print(f'{lab:20}', show(y[i:j]), f'yearly swing {y[i:j].std() * 365 ** .5:.0%}, invested {np.abs(H[:, i:j]).sum(0).mean():.2f}, traded {t[i:j].mean():.2f}', 'by year', yr(y, i, j)); return y
def against(y, y0, i, j): k = y0[i:j].std() / y[i:j].std(); e = y[i:j] * k - y0[i:j]; v, v0 = np.cumprod(1 + y[i:j] * k), np.cumprod(1 + y0[i:j]); dd = lambda v: (1 - v / np.maximum.accumulate(v)).max(); print(f'   at the same swing: ahead per risk {per(y[i:j]) - per(y0[i:j]):+.3f}, $ {1000 * e.mean():+.3f} a day, t {e.mean() / e.std(ddof=1) * len(e) ** .5:.1f}, worst drop {dd(v):.0%} against {dd(v0):.0%}')
b = book('base'); print('markets', n, 'without an hourly file', len(miss), miss[:8]); i = N.index('BTC') if 'BTC' in N else N.index('BTCUSDT'); k = np.isfinite(r[i]) & (full[i] == 1); print('Bitcoin: day moves rebuilt from hours, largest gap', f'{np.abs(np.prod(1 + H0[i][k], 1) - 1 - r[i][k])[60:].max():.5f}', 'on', k.sum(), 'days')
if MODE == 'design':
    print('same as the earlier code:', bool(np.allclose(run(b[0], b[1])[0], run(*answers(30))[0]))); y0 = line('base', *b, a, c_)
    for q in ('H30', 'H10', 'B10'): y = line(q, *book(q), a, c_); against(y, y0, a, c_)
else:
    q = book(ARG[4])
    for lag in (1, 2): y0 = line(f'kept base, lag {lag}', *b, c_, z, lag); y = line(f'kept {ARG[4]}, lag {lag}', *q, c_, z, lag); against(y, y0, c_, z)
