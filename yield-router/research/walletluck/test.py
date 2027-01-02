"""Question 137. python3 test.py (in yield-router; reads the book ledger and state.json)"""
import collections, json, os, random, re, sys, time
B = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../'); sys.path.insert(0, B); import wallet_book as WB
L = [json.loads(l) for l in open(B + 'tracker_data/book_ledger.jsonl')]; T = json.load(open(B + 'tracker_data/state.json')); R = random.Random(137); AV = list(WB.ORIG); day = lambda t: time.strftime('%Y-%m-%d', time.gmtime(t))
def rets(name):                                                                     # result of each day, from the last value of the day before to the last of the day; deposits taken out
    E, D = {}, collections.defaultdict(float); last = None
    for x in L:
        v = x['v'].get(name)
        if v is not None: E[day(x['t'])] = v
        dep = (x.get('dep') or {}).get(name)
        if dep is not None:
            if last is not None: D[day(x['t'])] += dep - last
            last = dep
    K = sorted(E); return {b: (E[b] - D.get(b, 0)) / E[a] - 1 for a, b in zip(K, K[1:])}
G = {a: rets(WB.ledger_name(a)) for a in AV}; W = {}
for x in T['wallet']['log']:
    m = re.match(r'(\d{4}-\d\d-\d\d) wallet re-split: (.*?); moved \$([\d,]+) \(fees \$([\d.]+)', x); W[m[1]] = ({p.rsplit(' ', 1)[0]: float(p.rsplit(' ', 1)[1][:-1]) / 100 for p in m[2].split(', ')}, float(m[4]))
D = [d for d in sorted(W) if d < day(time.time())]; print('days', len(D), D[0], D[-1], '; avenues with a result on the first and last day', [a for a in AV if D[0] in G[a]], sum(D[-1] in G[a] for a in AV))
live = lambda d: [a for a in AV if d in G[a]]; earn = lambda w, d: 1000 * sum(s * G[a][d] for a, s in w.items() if a in G and d in G[a])
c = {d: earn(W[d][0], d) for d in D}; put = {d: sum(s for a, s in W[d][0].items() if a in G) for d in D}; eq = {d: 1000 * put[d] * sum(G[a][d] for a in live(d)) / len(live(d)) for d in D}; real = sum(c.values()); base = sum(eq.values()); fee = sum(W[d][1] for d in D)
def draw():
    s = 0
    for d in D: q = live(d); R.shuffle(q); w = [x for a, x in W[d][0].items() if a in G]; s += 1000 * sum(x * G[a][d] for x, a in zip(w, q))
    return s
X = sorted(draw() for _ in range(20000)); e = [c[d] - eq[d] for d in D]; m = sum(e) / len(e); sd = (sum((x - m) ** 2 for x in e) / (len(e) - 1)) ** .5
print(f"chosen shares {real:+.1f} $ per 1,000 before costs; equal shares, as much invested {base:+.1f}; choice added {real - base:+.1f} (t {m / sd * len(e) ** .5:.1f}), moving cost {fee:.1f}; better than {sum(x < real for x in X) / 20000:.0%} of random deals (middle {X[10000]:+.1f})")
print('by avenue, sum of daily results in %:', {a: round(100 * sum(G[a][d] for d in D if d in G[a]), 1) for a in AV}); f = lambda a, b: [d for d in D if a <= d <= b]
for a, b in (('2026-12-08', '2026-12-18'), ('2026-12-19', '2027-01-01')): print(a, b, f'chosen {sum(c[d] for d in f(a, b)):+.1f}, equal {sum(eq[d] for d in f(a, b)):+.1f}, fees {sum(W[d][1] for d in f(a, b)):.1f}')
once = 1000 * sum(sum(W[D[i // 7 * 7]][0].get(a, 0) * G[a].get(d, 0) for a in AV) for i, d in enumerate(D)); print(f'shares renewed only every 7th day: {once:+.1f} before costs (shown only)')
g = {k: rets(k) for k in ('wallet', 'wallet_signals')}; K = sorted(set(g['wallet']) & set(g['wallet_signals'])); K = [d for d in K if d < day(time.time())]; e = [1000 * (g['wallet_signals'][d] - g['wallet'][d]) for d in K]; m = sum(e) / len(e); sd = (sum((x - m) ** 2 for x in e) / (len(e) - 1)) ** .5; print(f"signals minus plain: {sum(e):+.1f} $ in {len(e)} days, t {m / sd * len(e) ** .5:.1f}, fees {T['wallet_signals']['moved_cost']:.1f} against {T['wallet']['moved_cost']:.1f}")
P = [x['px'] for x in T['allocator']['log']] + [T['allocator']['last_px']]; r = [b / a - 1 for a, b in zip(P, P[1:])]; n = len(r); val = lambda k: 1000 * .3333 * sum(r[k:]); print('allocator: SOL', f'{P[-1] / P[0] - 1:+.1%}', '; the move to one third SOL made', round(val(5), 1), '; rank of the real day among', n, 'days:', 1 + sum(val(k) > val(5) for k in range(n)))
late = [d for d in D if d >= '2026-12-24']; X = []                                  # the pool books counted too little price loss before 12-23 15:00
for _ in range(5000):
    s = 0
    for d in late: q = live(d); R.shuffle(q); s += 1000 * sum(x * G[a][d] for x, a in zip([x for a, x in W[d][0].items() if a in G], q))
    X.append(s)
z = sum(c[d] for d in late); print(f"only days with corrected pool books ({len(late)}): chosen {z:+.1f}, equal {sum(eq[d] for d in late):+.1f}, fees {sum(W[d][1] for d in late):.1f}, better than {sum(x < z for x in X) / 5000:.0%} of random deals")
