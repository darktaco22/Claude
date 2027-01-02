"""Question 141. python3 -I test.py <ledger> <SMH candles json>"""
import json, math, random, sys, time
import numpy as np
L = [json.loads(l) for l in open(sys.argv[1])]; SMH = {int(t): p for t, p in json.load(open(sys.argv[2])).items()}; g = lambda t: time.strftime('%m-%d %H:%M', time.gmtime(t)); rng = random.Random(141)
def table(t0, step=4 * 3600):
    T = [t for t in range(t0, L[-1]['t'] + 1, step) if any(0 <= t - x['t'] <= 7200 for x in L)]; V = {}
    for t in T:
        r = next(x for x in reversed(L) if x['t'] <= t)
        for k, v in r['v'].items(): V.setdefault(k, {})[t] = v - (r['dep'].get(k) or 0)
        q = max(a for a in SMH if a + 3600 <= t); V.setdefault('= chip stocks (SMH)', {})[t] = SMH[q]
    R = {}
    for k, v in V.items():
        if any(v.get(t) is None for t in T): continue
        x = np.array([v[b] / v[a] - 1 for a, b in zip(T, T[1:])])
        if (abs(x) > 2e-5).mean() >= 0.5: R[k] = x
    return T, R
def groups(names, C, mark=0.6):
    G = [[i] for i in range(len(names))]
    while len(G) > 1:
        b = max(((np.mean([C[i, j] for i in G[a] for j in G[c]]), a, c) for a in range(len(G)) for c in range(a + 1, len(G))))
        if b[0] < mark: break
        G[b[1]] += G[b[2]]; del G[b[2]]
    return sorted(G, key=len, reverse=True)
def bets(X): e = np.linalg.eigvalsh(np.corrcoef(X)); return e.sum() ** 2 / (e ** 2).sum(), e[-1] / e.sum()
for label, t0 in (('from 12-29 12:00', 1798545600), ('from 12-24 04:00', 1798084800)):
    T, R = table(t0); n = len(T) - 1; M = [k for k in ('playbook BTC hold', 'playbook SOL hold', '= chip stocks (SMH)') if k in R]; names = [k for k in R if k not in M]; X = np.array([R[k] for k in names]); C = np.corrcoef(X); b, top = bets(X)
    Z = [bets(np.array([np.roll(x, rng.randrange(n)) for x in X])) for _ in range(1000)]
    print(f'\n=== {label} to {g(T[-1])}: {n} steps, {len(names)} books that move\nbets {b:.1f}, biggest common part {top:.0%}; same books with shifted times: bets {np.mean([z[0] for z in Z]):.1f}, biggest part {np.mean([z[1] for z in Z]):.0%} (95% under {np.quantile([z[1] for z in Z], .95):.0%})')
    for q in groups(names, C):
        x = np.mean([X[i] / X[i].std() for i in q], axis=0); mk = '  '.join(f"{m.replace('playbook ', '').replace('= ', '')} {np.corrcoef(x, R[m])[0, 1]:+.2f}" for m in M)
        print(f"[{len(q)}] {', '.join(names[i] + f' {100 * (np.prod(1 + X[i]) - 1):+.1f}%' for i in q)}\n      link with {mk}")
    a = [names.index(k) for k in ('coin books (real)', 'short-term trader (real)') if k in names]
    if len(a) == 2: print('the two real accounts with each other', round(C[a[0], a[1]], 2), '; with the trend book', [round(C[i, names.index('trend book')], 2) for i in a] if 'trend book' in names else '')
