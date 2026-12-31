"""Question 105. python3 -I test.py <data.json of tftc.io> <regions data folder> design | final [fake]"""
import datetime as D, json, sys
import numpy as np
J, P, MODE = sys.argv[1], sys.argv[2].rstrip('/') + '/', sys.argv[3]; A0 = D.date(2021, 1, 1).toordinal(); q = json.load(open(J))['days']
p = np.load(P + 'perp/BTCUSDT.npz')['p'].astype(float); f = np.nan_to_num(np.load(P + 'fund/BTCUSDT.npz')['p']); N = len(p); ND = N // 24
day = np.array([D.date.fromisoformat(x['date']).toordinal() - A0 for x in q]); flow = np.array([x['netFlowUsd'] if x['netFlowUsd'] is not None else np.nan for x in q], float); ok = np.isfinite(flow) & (day < ND - 2); day, flow = day[ok], flow[ok]; K = len(day)
at = lambda d, h: p[np.minimum(d * 24 + h - 1, N - 1)]                                       # price at h:00 UTC of day d (the bar h-1 closes then)
if len(sys.argv) > 4:                                                                        # made-up flows: 'luck' = random, 'skill' = knows the next session a little
    z = np.random.default_rng(1).normal(size=K); nx = np.append(at(day[1:] + 1, 4) / at(day[:-1] + 1, 4) - 1, 0); flow = 1e8 * (z + (.5 * nx / nx.std() if sys.argv[4] == 'skill' else 0))
F = np.full(K, np.nan)
for k in range(20, K): F[k] = np.clip(flow[k] / np.mean(np.abs(flow[k - 20:k])), -2, 2)
B = np.array([np.mean(F[k - 4:k + 1]) if k >= 24 else np.nan for k in range(K)]); r5 = np.array([at(day[k], 21) / at(day[k - 5], 21) - 1 if k >= 5 else np.nan for k in range(K)]); C = np.full(K, np.nan)
for k in range(60, K):
    a = max(20, k - 120); s, i = np.polyfit(r5[a:k], F[a:k], 1); C[k] = F[k] - s * r5[k] - i
S = {}
for n, x in (('A one session', F), ('B five sessions', B), ('C surprise', C)): S[n + ', held 1'] = x; S[n + ', held 5'] = np.array([np.mean(x[k - 4:k + 1]) if k >= 4 else np.nan for k in range(K)])
def book(x, h0=4, cost=.00095):
    t = np.zeros(N + 1)
    for k in range(K):
        if not np.isfinite(x[k]): continue
        a = (day[k] + 1) * 24 + h0; b = (day[k + 1] + 1) * 24 + h0 if k + 1 < K else min(N, a + 24); lr = np.diff(np.log(p[a - 721:a])); t[a:b] = np.clip(x[k] / 2 * .2 / (lr.std() * 8760 ** .5), -1.5, 1.5)
    r = np.zeros(N); r[1:] = p[1:] / p[:-1] - 1; h = t[:N]; y = h * r - h * f - cost * np.abs(np.diff(np.concatenate([[0], h]))); return y[:ND * 24].reshape(ND, 24).sum(1), h       # h[i] is held over bar i, set before it opens
d0 = lambda y, m: D.date(y, m, 1).toordinal() - A0; a, c, z = d0(2024, 4), d0(2025, 7), ND
def show(x):
    v = np.cumprod(1 + x); m = [x[i:i + 30].sum() > 0 for i in range(0, len(x) - 29, 30)]; s = x.mean() / x.std(ddof=1) * 365 ** .5
    return f'per risk {s:+.2f}  t {s * (len(x) / 365) ** .5:+.1f}  $ a day {x.mean() * 1000:+.2f}  worst drop {(1 - v / np.maximum.accumulate(v)).max():.0%}  months up {np.mean(m):.0%}'
nx = np.append(at(day[1:] + 1, 4) / at(day[:-1] + 1, 4) - 1, np.nan); g = (day >= a) & (day < c) & np.isfinite(F) & np.isfinite(nx) & np.isfinite(r5)
print('sessions', K, 'design', int(g.sum()), '| link of the flow with the five days before %+.2f, with the next session %+.2f' % (np.corrcoef(F[g], r5[g])[0, 1], np.corrcoef(F[g], nx[g])[0, 1])); best = None
for n, x in S.items():
    raw = book(x, cost=0)[0][a:c]; sg = 1 if raw.sum() > 0 else -1; y = book(sg * x)[0][a:c]; s = y.mean() / y.std() * 365 ** .5; print(f'{n:24s} sign {sg:+d}  {show(y)}')
    if best is None or s > best[0]: best = (s, n, sg)
s, n, sg = best; t = s * ((c - a) / 365) ** .5; print('picked:', n, 'sign', sg, 't %.1f' % t, 'GATE', 'passed' if t >= 1.5 else 'NOT passed: stop')
if MODE == 'final' and t >= 1.5:
    y = book(sg * S[n])[0]; print('kept', show(y[c:z])); print('kept, 12:00', show(book(sg * S[n], 12)[0][c:z])); print('always long, same size, kept', show(book(np.where(np.isfinite(F), 1., np.nan))[0][c:z])); np.save(sys.argv[1] + '.npy', y)
