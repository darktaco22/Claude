"""Question 119, written before the gaps were looked at. python3 -I test.py made-up | <folder> count | <folder> design | <folder> kept <x> [delay hours]"""
import json, math, os, random, statistics as S, sys
T = 'TSLA NVDA SPY QQQ MSTR CRCL HOOD GOOGL AAPL COIN AMZN META PLTR AMD'.split(); H = 3600; COST = 2 * (.0025 + .0010 + .00045 + .0005); USD = 125.; HOLD = 120; X = (.010, .015, .025)
def load(W):
    D = {}
    for s in T:
        if not os.path.exists(W + s + '.json'): continue
        d = json.load(open(W + s + '.json'))
        if not d.get('pool'): continue
        t = {int(h): (q[3], q[4]) for h, q in d['token'].items() if q[3] > 0}; p = {int(h): q[1] for h, q in d['perp'].items()}; D[s] = (t, p, {int(h): f for h, f in d['funding'].items()})
    return D
def gaps(t, p):
    """hour -> log(token / perp) less its median of the 336 hours before (at least 200 of them traded)"""
    R = {h: math.log(t[h][0] / p[h]) for h in t if h in p and t[h][1] >= 2000}; G = {}
    for h in sorted(R):
        w = [R[k] for k in range(h - 336 * H, h, H) if k in R]
        if len(w) >= 200: G[h] = R[h] - S.median(w)
    return G
def run(D, G, x, a, b, delay=1, side=1):
    """side -1 = the mirror (token too dear), shown only as a check of the method; never traded (a token can't be shorted)"""
    hrs = sorted({h for s in G for h in G[s] if a <= h < b}); openp = {}; out = []
    if not hrs: return out
    for h in range(hrs[0], hrs[-1] + H, H):
        for s in list(openp):
            o = openp[s]; t, p, f = D[s]; g = G[s].get(h)
            if o.get('leave') is None and ((g is not None and side * g > -x / 4) or h - o['h'] >= HOLD * H): o['leave'] = h + delay * H
            if o.get('leave') is not None and h >= o['leave'] and h in t and h in p:
                r = side * (t[h][0] / o['t'] - 1 - (p[h] / o['p'] - 1)) + side * sum(f.get(k, 0) for k in range(o['h'] + H, h + H, H)); out.append((USD * (r - COST), s, o['h'], h, r)); del openp[s]
        for s in G:
            if s in openp or len(openp) >= 4: continue
            g = G[s].get(h - delay * H); t, p, f = D[s]
            if g is not None and side * g < -x and h in t and h in p and t[h][1] >= 2000 and h - delay * H >= a: openp[s] = dict(h=h, t=t[h][0], p=p[h])
    for s, o in openp.items():                                    # still open at the end: closed at the last common price
        t, p, f = D[s]; k = [q for q in t if q in p and o['h'] < q < b]
        if k: h = max(k); r = side * (t[h][0] / o['t'] - p[h] / o['p']) + side * sum(f.get(q, 0) for q in range(o['h'] + H, h + H, H)); out.append((USD * (r - COST), s, o['h'], h, r))
    return out
def show(lab, L, days):
    if not L: print(lab, 'no trades'); return
    m = sum(x[0] for x in L); by = {}
    for x in L: by[x[1]] = by.get(x[1], 0) + x[0]
    top = max(by.values()); print(f"{lab}: {len(L)} trades on {len({x[2] // 86400 for x in L})} days, won {sum(x[0] > 0 for x in L) / len(L):.0%}, ${m:+.2f} = ${m / days:+.3f} a day per $1,000; before costs ${m + len(L) * USD * COST:+.2f}; without the best token ${m - top:+.2f}; held {S.mean((x[3] - x[2]) / H for x in L):.0f} h")
def madeup(kind, seed):
    R = random.Random(seed); D = {}
    for s in T[:6]:
        t, p, f = {}, {}, {}; v = 100.; g = 0.
        for k in range(3000):
            v *= math.exp(R.gauss(0, .006)); h = (460000 + k) * H
            if kind == 'pulls back': g = g * .9 + R.gauss(0, .006)
            elif kind == 'no pull': g = g + R.gauss(0, .0015)
            else: g = R.gauss(0, .002)
            t[h] = (v * math.exp(g), 9000.); p[h] = v; f[h] = 0.
        D[s] = (t, p, f)
    return D
if sys.argv[1] == 'made-up':
    for kind in ('pulls back', 'no pull', 'only noise'):
        D = madeup(kind, 5); G = {s: gaps(D[s][0], D[s][1]) for s in D}; h = sorted({h for s in G for h in G[s]})
        for x in X: show(f'{kind} {x:.1%}', run(D, G, x, h[0], h[-1] + H), (h[-1] - h[0]) / 86400)
    sys.exit()
W = sys.argv[1].rstrip('/') + '/'; D = load(W); G = {s: gaps(D[s][0], D[s][1]) for s in D}; h = sorted({h for s in G for h in G[s]}); a, b = h[0], h[-1] + H; mid = (a + (b - a) // 2) // 86400 * 86400
if sys.argv[2] == 'count':
    print(len(D), 'tokens, design half', round((mid - a) / 86400), 'days')
    for s in G:
        g = [G[s][k] for k in sorted(G[s]) if k < mid]; hs = [k for k in sorted(G[s]) if k < mid]; n = {}
        for x in X:
            c = 0; on = False
            for v in g:
                if v < -x and not on: c += 1; on = True
                elif v > -x / 4: on = False
            n[x] = c
        if g: q = sorted(g); print(s, len(g), 'hours', 'usual gap', f'{S.pstdev(g):.2%}', 'lowest 1%', f'{q[len(q) // 100]:.2%}', 'separate times under -1 / -1.5 / -2.5%:', list(n.values()))
elif sys.argv[2] == 'design':
    for x in X: show(f'design {x:.1%}', run(D, G, x, a, mid), (mid - a) / 86400)
    for x in X: show(f'  mirror (check only) {x:.1%}', run(D, G, x, a, mid, side=-1), (mid - a) / 86400)
else:
    x = float(sys.argv[3]); L = run(D, G, x, mid, b, int(sys.argv[4]) if len(sys.argv) > 4 else 1); show(f'kept {x:.1%}', L, (b - mid) / 86400)
