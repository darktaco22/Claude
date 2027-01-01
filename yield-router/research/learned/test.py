"""Question 123, written before any result. python3 -I test.py <young data folder> made-up | design | kept <A|B>"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ARG = sys.argv[:]; __file__ = os.path.join(HERE, '../trendwide/test.py'); exec(open(__file__).read().split("a, c, z = dn(2021, 1)")[0]); MODE = ARG[2]      # P V F B r cv have answers run show
if MODE == 'made-up':                                                       # random prices in which last week's 20-day place pushes the next day a little
    R0 = np.random.default_rng(1); q = np.zeros((n, ND)); LP = np.zeros((n, ND))
    for d in range(1, ND):
        m = LP[:, d - 1] - LP[:, max(0, d - 21)]; u = have[:, d]; z_ = np.zeros(n); z_[u] = (np.argsort(np.argsort(m[u])) / max(u.sum() - 1, 1) - .5); q[:, d] = R0.normal(0, .04, n) + (.012 * z_ if len(ARG) < 4 else 0); LP[:, d] = LP[:, d - 1] + q[:, d]
    P = np.where(have, np.exp(LP), np.nan); r = np.full((n, ND), np.nan); r[:, 1:] = P[:, 1:] / P[:, :-1] - 1; F = np.zeros((n, ND))
ff = P.copy()
for d in range(1, ND): ff[:, d] = np.where(np.isfinite(P[:, d]), P[:, d], ff[:, d - 1])      # a dead coin keeps its last price in the aim
def ma(x, k): x0 = np.nan_to_num(x); c = np.cumsum(x0, 1); g = np.cumsum(np.isfinite(x), 1); c[:, k:], g[:, k:] = c[:, k:] - c[:, :-k], g[:, k:] - g[:, :-k]; return np.where(g >= k, c / k, np.nan)
def ema(x, k):
    o = np.full(x.shape, np.nan); a_ = 2 / (k + 1); p_ = np.full(x.shape[0], np.nan)
    for d in range(x.shape[1]): v = x[:, d]; p_ = np.where(np.isfinite(v), np.where(np.isfinite(p_), p_ + a_ * (v - p_), v), np.nan); o[:, d] = p_
    return o
def roll(x, k, f):
    o = np.full(x.shape, np.nan)
    for d in range(k - 1, x.shape[1]): o[:, d] = f(x[:, d - k + 1:d + 1], 1)                   # a missing day makes it missing
    return o
K = (3, 5, 10, 20, 50, 100, 200); Vn = np.where(have, V, np.nan); S_ = [np.log(P / ma(P, k)) for k in K] + [np.log(np.maximum(Vn, 1) / np.maximum(ma(Vn, k), 1)) for k in K]
dp = np.full((n, ND), np.nan); dp[:, 1:] = P[:, 1:] - P[:, :-1]; up, dw = ma(np.maximum(dp, 0), 14), ma(np.maximum(-dp, 0), 14); S_.append(up / (up + dw + 1e-12)); lo, hi = roll(P, 14, np.min), roll(P, 14, np.max); S_.append((P - lo) / (hi - lo + 1e-12)); mc = ema(P, 12) - ema(P, 26); S_.append((mc - ema(mc, 9)) / P)
m20, s20 = ma(P, 20), roll(P, 20, np.std); S_.append((P - m20) / (roll(P, 20, lambda x, a_: np.abs(x - x.mean(1, keepdims=True)).mean(1)) + 1e-12)); S_.append((P - m20) / (s20 + 1e-12)); ns = len(S_)
def place(v):
    o = np.zeros(len(v)); g = np.isfinite(v); m = g.sum()
    if m > 4: o[g] = np.argsort(np.argsort(v[g], kind='stable'), kind='stable') / (m - 1) - .5
    return o
X, M, Y = np.zeros((ns, n, ND)), np.zeros((n, ND), bool), np.zeros((n, ND)); big = np.zeros((n, ND), bool)
for d in range(60, ND):
    ok = have[:, d] & (d - B >= 60); vol = np.where(ok, cv[:, d + 1] - cv[:, d - 29], 0); t = np.argsort(-vol, kind='stable'); big[t[:30], d] = True; t = t[:60]; t = t[vol[t] > 0]; M[t, d] = True
    for s in range(ns): X[s, t, d] = place(S_[s][t, d])
    if d + 8 < ND: Y[t, d] = place(ff[t, d + 8] / ff[t, d + 1] - 1)
WK = list(range(66, ND - 8, 7)); IC = {d: np.array([np.corrcoef(X[s, M[:, d], d], Y[M[:, d], d])[0, 1] if X[s, M[:, d], d].std() > 0 else 0. for s in range(ns)]) if M[:, d].sum() > 10 else np.zeros(ns) for d in WK}
def book(kind):
    T = np.zeros((n, ND)); w = None; last = -99; log = {}
    for d in range(WK[52] + 8, ND):
        past = [q for q in WK if q + 8 <= d]                                                    # only weeks that are over on day d
        if d - last >= (7 if kind == 'A' else 28):
            last = d
            if kind == 'A': I = np.array([IC[q] for q in past]); tv = I.mean(0) / I.std(0, ddof=1) * len(past) ** .5; w = np.where(np.abs(tv) >= 1, tv, 0)
            else: A_ = np.concatenate([X[:, M[:, q], q].T for q in past]); b_ = np.concatenate([Y[M[:, q], q] for q in past]); w = np.linalg.solve(A_.T @ A_ + len(b_) / 10 * np.eye(ns), A_.T @ b_)
            log[d] = w
        t = np.where(M[:, d])[0]
        if len(t) < 25 or not np.any(w): continue
        sc = w @ X[:, t, d]; o = np.argsort(sc, kind='stable'); k = len(t) // 5; x = np.nan_to_num(r[t, d - 29:d + 1]); v = np.maximum(x.std(1), 1e-4); W_ = np.zeros(len(t)); L_, Q_ = o[-k:], o[:k]; W_[L_] = .5 / v[L_] / (1 / v[L_]).sum(); W_[Q_] = -.5 / v[Q_] / (1 / v[Q_]).sum()
        sw = (W_[:, None] * x).sum(0).std() * 365 ** .5; T[t, d] = W_ * (min(1.5, .2 / sw) if sw > 0 else 0)
    c = np.cumsum(T, 1); c[:, 7:] = c[:, 7:] - c[:, :-7]; return c / 7, log
a, c_, z = dn(2022, 1), dn(2025, 1), ND - 1; names = [f'price/{k}' for k in K] + [f'volume/{k}' for k in K] + ['rsi', 'range', 'macd', 'cci', 'band']; per = lambda x: x.mean() / x.std(ddof=1) * 365 ** .5
trend = run(*answers(30))[0] if MODE != 'made-up' else None
def line(lab, T, i, j, lag=1):
    y, t, H = run(T, big, lag); g = (H[:, i - 1:j - 1] * (np.nan_to_num(r)[:, i:j] - F[:, i:j])).sum(1); print(lab, show(y[i:j]), f'traded a day {t[i:j].mean():.2f}, before costs {1000 * g.sum() / (j - i):+.2f}', '' if trend is None else f'link with trend rule {np.corrcoef(y[i:j], trend[i:j])[0, 1]:+.2f}', 'without the best three coins $%+.2f' % (1000 * (y[i:j].sum() - np.sort(g)[-3:].sum()) / (j - i)), 'by year', [round(1000 * float(y[max(i, dn(q, 1)):min(j, dn(q + 1, 1))].mean()), 2) for q in range(2022, 2027) if dn(q, 1) < j and dn(q + 1, 1) > i]); return y
if MODE in ('design', 'made-up'):
    for k in 'AB': T, log = book(k); line(f'{MODE} {k}', T, a, c_); w = log[max(q for q in log if q < c_)]; print('   strongest at the end:', [(names[i], round(float(w[i]), 2)) for i in np.argsort(-np.abs(w))[:6]])
else: T, log = book(ARG[3]); line('kept ' + ARG[3], T, c_, z); line('  one more day late', T, c_, z, 2); print('trend rule same days', show(trend[c_:z]))
