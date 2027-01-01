"""Question 126. python3 -I test.py <young data folder> design | kept <S20|S40|TILT>"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ARG = sys.argv[:]; __file__ = HERE + '/../trendwide/test.py'; exec(open(__file__).read().split("a, c, z = dn(2021, 1)")[0]); MODE = ARG[2]      # P V F B r cv have run show
fc = np.cumsum(np.nan_to_num(F), 1); f7 = fc.copy(); f7[:, 7:] = fc[:, 7:] - fc[:, :-7]; f7 = f7 / 7 * 365                                       # yearly rate a long pays, last 7 days
def book(kind):
    T = np.zeros((n, ND)); big = np.zeros((n, ND), bool); left = []
    for d in range(60, ND):
        ok = have[:, d] & (d - B >= 60) & np.all([have[:, d - k] for k in LOOK], 0); vol = np.where(ok, cv[:, d + 1] - cv[:, d - 29], 0); top = np.argsort(-vol, kind='stable')[:30]; top = top[vol[top] > 0]; big[top, d] = True
        if len(top) < 5: continue
        x = np.nan_to_num(r[top, d - 29:d + 1]); s = sum(np.sign(P[top, d] - P[top, d - k]) for k in LOOK); v = x.std(1); w = np.where(v > 0, np.sign(s) / np.maximum(v, 1e-4), 0); paid = np.sign(s) * f7[top, d]
        if kind[0] == 'S': w = np.where(paid > int(kind[1:]) / 100, 0, w); left.append(np.mean(paid > int(kind[1:]) / 100))
        elif kind == 'TILT': w = w * np.clip(1 - paid / .40, .5, 1.5)
        g = np.abs(w).sum()
        if g == 0: continue
        w /= g; sw = (w[:, None] * x).sum(0).std() * 365 ** .5; T[top, d] = w * (min(1.5, .2 / sw) if sw > 0 else 0)
    c = np.cumsum(T, 1); c[:, 7:] = c[:, 7:] - c[:, :-7]; return c / 7, big, np.mean(left) if left else 0
a, c_, z = dn(2021, 1), dn(2025, 1), ND - 1; per = lambda x: x.mean() / x.std(ddof=1) * 365 ** .5; yr = lambda y, i, j: [round(1000 * float(y[max(i, dn(q, 1)):min(j, dn(q + 1, 1))].mean()), 2) for q in range(2021, 2027) if dn(q, 1) < j and dn(q + 1, 1) > i]
def line(lab, T, big, i, j, lag=1): y, t, H = run(T, big, lag); fu = -(H[:, i - 1:j - 1] * F[:, i:j]).sum(0); print(f'{lab:22}', show(y[i:j]), f'funding {1000 * fu.mean():+.2f} a day, traded {t[i:j].mean():.2f}', 'by year', yr(y, i, j)); return y
b = book('base'); chk = run(*answers(30))[0]
if MODE == 'design':
    y0 = line('base', b[0], b[1], a, c_); print('same as the earlier code:', bool(np.allclose(run(b[0], b[1])[0], chk)))
    for k in ('S20', 'S40', 'TILT'): q = book(k); y = line(k, q[0], q[1], a, c_); print(f'   ahead per risk {per(y[a:c_]) - per(y0[a:c_]):+.4f}, left out {q[2]:.0%} of positions')
else:
    k = ARG[3]; q = book(k)
    for lag in (1, 2): y0 = line(f'kept base, lag {lag}', b[0], b[1], c_, z, lag); y = line(f'kept {k}, lag {lag}', q[0], q[1], c_, z, lag); e = y[c_:z] - y0[c_:z]; print(f'   difference $ {1000 * e.mean():+.3f} a day, t {e.mean() / e.std(ddof=1) * len(e) ** .5:.1f}, per risk {per(y[c_:z]) - per(y0[c_:z]):+.2f}')
