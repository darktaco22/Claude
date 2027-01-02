"""Question 144. python3 -I test.py <folder> design|check [rule]"""
import json, random, statistics as st, sys, time
W, part = sys.argv[1:3]; only = sys.argv[3:]; R = random.Random(144); old = part == 'design'; g = lambda t: time.strftime('%m-%d %H:%M', time.gmtime(t))
D = {int(k): v for k, v in json.load(open(W + ('/solold.json' if old else '/solall.json'))).items()}; N = {int(k): v for k, v in json.load(open(W + ('/nioold.json' if old else '/nioall.json')))['bars'].items()}; A = max(1792540800, min(N)) if old else 1796083200; Z = min(max(D), max(N)); P, last = {}, None
for m in range(min(N), Z + 60, 60):
    if m in N: last = N[m]
    elif last: last = [last[3]] * 4 + [0]
    P[m] = last
def trade(t):
    e = P[t][3]; half = 0; got = 0.0; peak = e; m = t; c = e
    for m in range(t + 60, min(t + 12 * 3600, Z) + 60, 60):
        o, h, l, c, _ = P[m]; stop = e * 0.8 if not half else peak * 0.9
        if l <= stop: return got + (1 - half * .5) * (min(stop, o) / e - 1), m
        if not half and h >= 1.25 * e: got = .5 * .25; half = 1; peak = max(1.25 * e, c)
        peak = max(peak, h) if half else peak
        w = [D[q][0] for q in range(m - 4 * 3600, m, 60) if q in D]
        if m in D and len(w) > 200 and D[m][2] >= max(w): return got + (1 - half * .5) * (c / e - 1), m
    return got + (1 - half * .5) * (c / e - 1), m
def run(drop, wait):
    out, free, buy = [], 0, 0
    for m in sorted(D):
        if m < A or m < free or m - buy < 4 * 3600: continue
        w = [D[q][2] for q in range(m - 900, m + 60, 60) if q in D]
        if len(w) < 12 or D[m][2] > (1 - drop) * max(w): continue
        k = m + 60 * wait
        if wait and (k not in D or D[k][2] > D[m][2]): continue
        if k + 60 not in P: continue
        r, x = trade(k + 60); out.append((m, r - .0224)); free, buy = x + 60, k
    return out
RULES = {'now': (.01, 0), 'W3': (.01, 3), 'W5': (.01, 5), 'D': (.015, 0)}; print(part, g(A), 'to', g(Z), 'NIO minutes', len(N)); S = {}
for k, a in RULES.items():
    if only and k not in only + ['now']: continue
    O = run(*a); v = [x[1] for x in O]; B = sorted(st.mean(R.choices(v, k=len(v))) for _ in range(4000)); h = (A + Z) / 2; S[k] = sum(v)
    print(f"{k:4} {len(v)} trades, average {st.mean(v):+.2%} ({B[200]:+.1%} to {B[3800]:+.1%}), won {sum(x > 0 for x in v)}, sum {sum(v):+.0%}, halves {sum(x[1] for x in O if x[0] < h):+.0%} / {sum(x[1] for x in O if x[0] >= h):+.0%}, without the two best {sum(sorted(v)[:-2]):+.0%}")
print('best', max(S, key=S.get))
