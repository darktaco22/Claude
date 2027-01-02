"""Question 129, written before any price was read. python3 -I test.py made-up | <folder> design | <folder> kept <sym,sym,...>"""
import calendar, json, random, statistics as S, sys
Q = 900; A = calendar.timegm((2026, 11, 22, 0, 0, 0)); M = calendar.timegm((2026, 12, 19, 0, 0, 0)); Z = calendar.timegm((2027, 1, 2, 0, 0, 0)); COST = .01
def fill(rows, a, z):
    d = dict(rows); out, p = [], None
    for t in range(a, z, Q): p = d.get(t, p); out.append(p)
    return out
def trade(P, sol, i, n):                                                       # bought at the close of bar i; prices in dollars
    c0 = P[i]
    for j in range(i + 1, min(i + 49, n)):
        r = P[j] / c0 - 1
        if r <= -.20 or j - i >= 48 or sol[j] >= max(sol[max(0, j - 16):j]): return (1 + r) * (1 - COST) / (1 + COST) - 1, j
    return None, n
def run(P, sol, idx, n, delay=0):
    out, free = [], 0
    for i in idx:
        i += delay
        if i < free or i >= n or not P[i]: continue
        r, j = trade(P, sol, i, n)
        if r is not None: out.append((i, r)); free = j
    return out
def study(P, sol, a, z, R, delay=0):                                            # bars a..z-1 may be bought
    trig = [i for i in range(max(a, 1), z) if sol[i] / sol[i - 1] - 1 <= -.01]; T = run(P, sol, trig, z, delay); ok = [i for i in range(a, z - 1) if P[i]]
    if len(T) < 5 or len(ok) < 500: return None
    mu = S.mean(r for _, r in T); D = []
    for _ in range(1000): X = [trade(P, sol, i, z)[0] for i in R.sample(ok, len(T))]; X = [x for x in X if x is not None]; D.append(S.mean(X) if X else 0)
    return dict(n=len(T), mu=mu, rnd=S.mean(D), beat=sum(mu > x for x in D) / 1000, T=T)
if sys.argv[1] == 'made-up':
    R = random.Random(2); n = 2500
    sol = [100.]
    for _ in range(n): sol.append(sol[-1] * (1 + R.gauss(0, .006)))
    for lab, k in (('follows SOL', 0), ('rises after a fall', .03)):
        P = [1.]
        for i in range(1, n + 1): P.append(P[-1] * (1 + sol[i] / sol[i - 1] - 1 + R.gauss(0, .008) + (k if i > 1 and sol[i - 1] / sol[i - 2] - 1 <= -.01 else 0)))
        x = study(P, sol, 0, n, R); print(lab, {a: (round(b, 3) if isinstance(b, float) else b) for a, b in x.items() if a != 'T'})
    sys.exit()
W = sys.argv[1].rstrip('/') + '/'; C = json.load(open(W + 'coins.json')); sol = fill(json.load(open(W + 'sol.json')), A - 86400, Z)[96:]; n = len(sol); m = (M - A) // Q; R = random.Random(129); import os
def usd(d): p = fill(json.load(open(W + 'bars/' + d['id'] + '.json')), A, Z); return [x and x * (s if d['sol'] else 1) for x, s in zip(p, sol)]
if sys.argv[2] == 'design':
    print('SOL falls of 1% in a bar: design', sum(sol[i] / sol[i - 1] - 1 <= -.01 for i in range(1, m)), 'kept', sum(sol[i] / sol[i - 1] - 1 <= -.01 for i in range(m, n))); rows = []
    for d in C:
        if not os.path.exists(W + 'bars/' + d['id'] + '.json'): continue
        P = usd(d); x = study(P, sol, 0, m, R)
        if x: y = study(P, sol, 0, m, R, 1); rows.append((x['mu'] - x['rnd'], d, x, y))
    rows.sort(key=lambda r: -r[0])
    for _, d, x, y in rows: print(f"{d['sym'][:12]:13}{x['n']:3} trades {x['mu']:+.1%}, random {x['rnd']:+.1%}, better than {x['beat']:.0%}; one bar later {y['mu'] if y else 0:+.1%}", 'PICKED' if x['n'] >= 12 and x['mu'] >= .02 and x['beat'] >= .98 else '')
else:
    E, F, B = {}, {}, []
    for d in C:
        if d['sym'] not in sys.argv[3].split(','): continue
        P = usd(d); x = study(P, sol, m, n, R); y = study(P, sol, m, n, R, 1)
        if not x: print(d['sym'], 'too few'); continue
        print(f"kept {d['sym']}: {x['n']} trades {x['mu']:+.1%}, random {x['rnd']:+.1%}, better than {x['beat']:.0%}; one bar later {y['mu'] if y else 0:+.1%}"); B.append(x['beat'])
        if d['id'] != '7SL2VnfYsChvog5oQY9Nmtqu1wceaMiQzWoqoLQpump':
            for i, r in x['T']: E.setdefault(i, []).append(r)
    v = [S.mean(r) for r in E.values()]
    if len(v) > 2: print(f'together without NIO: {len(v)} SOL falls, {S.mean(v):+.1%}, t {S.mean(v) / S.stdev(v) * len(v) ** .5:.1f}')
