"""Question 143, fair test. python3 -I replay.py <folder>"""
import json, random, statistics as st, sys, time
W = sys.argv[1]; R = random.Random(1432); g = lambda t: time.strftime('%m-%d %H:%M', time.gmtime(t)); D = {int(k): v for k, v in json.load(open(W + '/solall.json')).items()}; N = {int(k): v for k, v in json.load(open(W + '/nioall.json'))['bars'].items()}; A, Z, MID = 1796083200, max(min(max(D), max(N)), 0), 1797465600; P, last = {}, None
for m in range(min(N), Z + 60, 60):
    if m in N: last = N[m]
    elif last: last = [last[3]] * 4 + [0]
    P[m] = last
def trade(t):                                          # buy at the close of minute t
    e = P[t][3]; half = 0; got = 0.0; peak = e
    for m in range(t + 60, min(t + 12 * 3600, Z) + 60, 60):
        o, h, l, c, _ = P[m]; stop = e * 0.8 if not half else peak * 0.9
        if l <= stop: return got + (1 - half * .5) * (min(stop, o) / e - 1), m, 'stop' if not half else 'trail'
        if not half and h >= 1.25 * e: got = .5 * .25; half = 1; peak = max(1.25 * e, c)
        peak = max(peak, h) if half else peak
        w = [D[q][0] for q in range(m - 4 * 3600, m, 60) if q in D]
        if m in D and len(w) > 200 and D[m][2] >= max(w): return got + (1 - half * .5) * (c / e - 1), m, 'SOL back'
    return got + (1 - half * .5) * (c / e - 1), m, 'time'
def run(j, hi):
    out, free, lastbuy = [], 0, 0
    for m in sorted(D):
        if m < A or m < free or m - lastbuy < 4 * 3600 or m + 13 * 3600 > Z + 12 * 3600 or m + 60 not in P: continue
        w = [D[q][hi] for q in range(m - 900, m + 60, 60) if q in D]
        if len(w) < 12 or D[m][j] > 0.99 * max(w): continue
        r, x, why = trade(m + 60); out.append((m, r - .0224, why)); free, lastbuy = x + 60, m
    return out
for lab, (j, hi) in {'(a) lows, the fastest check': (1, 0), '(b) closes, about as now': (2, 2)}.items():
    O = run(j, hi); v = [x[1] for x in O]; a, b = [x[1] for x in O if x[0] < MID], [x[1] for x in O if x[0] >= MID]; B = sorted(st.mean(R.choices(v, k=len(v))) for _ in range(4000))
    print(f"{lab}: {len(O)} trades, average {st.mean(v):+.2%} (5% to 95%: {B[200]:+.1%} to {B[3800]:+.1%}), won {sum(x > 0 for x in v)}, sum {sum(v):+.0%}; to 12-16 {len(a)} trades sum {sum(a):+.0%}, since {len(b)} trades sum {sum(b):+.0%}; at $95: {95 * sum(v):+.0f} $")
