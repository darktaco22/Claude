"""Question 122, written before the data was read. python3 -I test.py made-up | <folder> design | <folder> kept <F30|F60|P> [cost factor]"""
import json, os, random, statistics as S, sys
H = 3600; N = 'NVDA SNDK SOXL NBIS DRAM TSLA MSFT SKHX'.split(); LEG = 300.
def load(W):
    D = {}
    for s in N + ['GOLD']:
        A, B = (W + 'PAXG.json', W + 'xyz_GOLD.json') if s == 'GOLD' else (W + f'io_{s}.json', W + f'xyz_{s}.json')
        if not (os.path.exists(A) and os.path.exists(B)): continue
        a, b = json.load(open(A)), json.load(open(B)); g = lambda d: ({int(h): v[0] for h, v in d['k'].items()}, {int(h): v for h, v in d['f'].items()}); D[s] = (*g(a), *g(b), .00095 if s == 'GOLD' else .00035, .00025)
    return D
def run(D, kind, a, b, cf=1.):
    """list of (dollars, twin, in, out, price part, funding part, cost); side +1 = long A, short B"""
    op, out = {}, []
    def close(s, h):
        o = op.pop(s); ka, fa, kb, fb, ca, cb = D[s]; e = o['d']; pr = e * (ka[h] / o['a'] - kb[h] / o['b']); fu = -e * sum(fa.get(t, 0) - fb.get(t, 0) for t in range(o['h'] + H, h + H, H)); co = 2 * (ca + cb) * cf; out.append((LEG * (pr + fu - co), s, o['h'], h, LEG * pr, LEG * fu, LEG * co))
    for h in range(a, b, H):
        for s in D:
            ka, fa, kb, fb, ca, cb = D[s]
            if h not in ka or h not in kb: continue
            q = h - H; w = range(q - 23 * H, q + H, H)                                   # the signal is known at the close of the hour before
            if q < a: continue
            if kind[0] == 'F':
                v = [fa[t] - fb[t] for t in w if t in fa and t in fb]
                if len(v) < 20: continue
                g = S.mean(v) * 8760
                if s in op and -op[s]['d'] * g < .10: close(s, h)
                if s not in op and len(op) < 4 and abs(g) > int(kind[1:]) / 100: op[s] = dict(d=-1 if g > 0 else 1, h=h, a=ka[h], b=kb[h])
            else:
                v = [ka[t] / kb[t] for t in w if t in ka and t in kb]
                if len(v) < 20 or q not in ka or q not in kb: continue
                g = ka[q] / kb[q] / S.mean(v) - 1
                if s in op and (-op[s]['d'] * g <= 0 or h - op[s]['h'] >= 48 * H): close(s, h)
                if s not in op and len(op) < 4 and abs(g) > .003: op[s] = dict(d=-1 if g > 0 else 1, h=h, a=ka[h], b=kb[h])
    for s in list(op):
        k = [t for t in D[s][0] if t in D[s][2] and op[s]['h'] < t < b]
        if k: close(s, max(k))
    return out
def show(lab, L, days):
    if not L: print(lab, 'no trades'); return
    m = sum(x[0] for x in L); t, d = {}, {}
    for x in L: t[x[1]] = t.get(x[1], 0) + x[0]; d[x[2] // 86400] = d.get(x[2] // 86400, 0) + x[0]
    print(f"{lab}: {len(L)} trades on {len(d)} days, won {sum(x[0] > 0 for x in L) / len(L):.0%}, ${m:+.2f} = ${m / days:+.3f} a day per $1,000 (price {sum(x[4] for x in L):+.2f}, funding {sum(x[5] for x in L):+.2f}, costs -{sum(x[6] for x in L):.2f}); without the best twin {m - max(t.values()):+.2f}, without the two best days {m - sum(sorted(d.values())[-2:]):+.2f}; held {S.mean((x[3] - x[2]) / H for x in L):.0f} h; by twin", {k: round(v, 1) for k, v in sorted(t.items(), key=lambda q: -q[1])})
if sys.argv[1] == 'made-up':
    for lab, keep in (('lasting funding gaps', .98), ('funding gaps of an hour', .0)):
        R = random.Random(3); D = {}
        for s in N[:5]:
            x = [{}, {}, {}, {}]; v = 100.; f = 0.
            for k in range(1500):
                h = (460000 + k) * H; v *= 1 + R.gauss(0, .006); f = keep * f + R.gauss(0, .00012 * (1 - keep ** 2) ** .5); x[0][h], x[2][h], x[1][h], x[3][h] = v * (1 + R.gauss(0, .0004)), v, f, 0.
            D[s] = (*x, .00035, .00025)
        for k in ('F30', 'F60', 'P'): show(f'{lab} {k}', run(D, k, 460000 * H, 461500 * H), 62.5)
    sys.exit()
D = load(sys.argv[1].rstrip('/') + '/'); a = min(min(set(D[s][0]) & set(D[s][2])) for s in D if s != 'GOLD'); b = max(max(D[s][0]) for s in D) + H; mid = (a + (b - a) // 2) // 86400 * 86400
import time; d = lambda t: time.strftime('%m-%d', time.gmtime(t)); print('twins', len(D), 'design', d(a), 'to', d(mid), 'kept to', d(b))
if sys.argv[2] == 'design':
    for k in ('F30', 'F60', 'P'): show('design ' + k, run(D, k, a, mid), (mid - a) / 86400)
else: cf = float(sys.argv[4]) if len(sys.argv) > 4 else 1.; show(f'kept {sys.argv[3]} costs x{cf:g}', run(D, sys.argv[3], mid, b, cf), (b - mid) / 86400)
