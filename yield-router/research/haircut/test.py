"""Question 147. python3 -I test.py <ledger>"""
import json, math, sys, time
import numpy as np
TEST = {'trend book': .58, 'lab trend, double size': 1.16, 'lab chip pairs': 3.0, 'lab chip pairs, double size': 6.0, 'lab chip pairs, calm bigger': 3.65, 'lab cloud pairs': 1.26, 'lab auto pairs': 7.07, 'lab auto pairs, no loners': 6.68, 'lab auto pairs, calm bigger': 3.27, 'lab auto pairs, random twin': .15, 'lab asia pairs': 1.43, 'lab all in one': 6.59, 'lab all in one, careful': 3.3, 'lab all in one, three parts': 1.05, 'lab all in one, five parts': 1.42, 'lab slow trend, whole markets': .27, 'lab paid to hold, whole markets': .85, 'lab strong against weak stocks': .35, 'lab against the crowd': .36, 'lab with the impatient buyers': .44, 'lab funding income': 1.03, 'lab HLP vault': .28, 'lab JLP pool, hedged': .15, 'lab temperature markets': 4.0, 'lab temperature markets, all prices': 8.0}
L = [json.loads(l) for l in open(sys.argv[1])]; end = L[-1]['t']; T = [t for t in range(1798437600, end + 1, 4 * 3600) if any(0 <= t - x['t'] <= 7200 for x in L)]; names = list(TEST); live, days, V = {}, {}, {}
for n in names:
    S = [(r['t'], r['v'][n]) for r in L if n in r['v']]; t0, v0 = S[0]; live[n] = S[-1][1] - 1000.0; days[n] = (S[-1][0] - t0) / 86400 + (1 / 24); V[n] = {t: next((v for a, v in reversed(S) if a <= t), None) for t in T}
X = np.full((len(names), len(T) - 1), np.nan)
for i, n in enumerate(names):
    for k, (a, b) in enumerate(zip(T, T[1:])):
        if V[n][a] and V[n][b]: X[i, k] = (V[n][b] - V[n][a]) / math.sqrt((b - a) / 86400)          # $ per root day
sd = np.array([max(.05, np.sqrt(np.nanmean(x * x))) for x in X]); C = np.eye(len(names))
for i in range(len(names)):
    for j in range(i):
        ok = ~np.isnan(X[i]) & ~np.isnan(X[j]); C[i, j] = C[j, i] = 0.5 * np.mean(X[i][ok] * X[j][ok]) / (sd[i] * sd[j]) if ok.sum() > 5 else 0
wide = len(sys.argv) > 2                                # second run: swing at least tested income / 0.33
if wide: sd = np.maximum(sd, [TEST[n] / .33 for n in names])
print('until', time.strftime('%m-%d %H:%M', time.gmtime(end)), 'steps', len(T) - 1)
d = np.array([days[n] for n in names]); m = np.array([TEST[n] for n in names]); y = np.array([live[n] for n in names])
for i in sorted(range(len(names)), key=lambda i: -(y[i] / d[i] - m[i])): print(f"{names[i].replace('lab ', '')[:34]:34} tested {m[i]:+5.2f}  live {y[i] / d[i]:+6.2f} a day over {d[i]:.1f} days; swing {sd[i]:5.1f} a day; off by {(y[i] - m[i] * d[i]) / (sd[i] * math.sqrt(d[i])):+.1f}")
def k(idx, lab):
    i = np.array(idx); S = C[np.ix_(i, i)] * np.outer(sd[i], sd[i]) * np.sqrt(np.outer(d[i], d[i])); I = np.linalg.pinv(S); x = m[i] * d[i]; v = 1 / (x @ I @ x); h = v * (x @ I @ y[i]); p = (h / v + .5 / .09) / (1 / v + 1 / .09); q = (1 / (1 / v + 1 / .09)) ** .5
    print(f'{lab:28} factor {h:+.2f} give or take {v ** .5:.2f}; with the prior (0.5 +- 0.3): {p:+.2f} +- {q:.2f}; plain sums: live ${y[i].sum():+.0f} against tested ${x.sum():+.0f}')
pair = [i for i, n in enumerate(names) if 'pairs' in n]; mix = [i for i, n in enumerate(names) if 'all in one' in n]; k(range(len(names)), 'all 25'); k([i for i in range(len(names)) if i not in mix], 'without the mixes'); k(pair, 'pair accounts'); k([i for i in range(len(names)) if i not in pair + mix], 'neither pairs nor mixes')
