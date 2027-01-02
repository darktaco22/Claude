"""Question 142. python3 -I test.py <repo folder> <nio_pos.json> <nio_quotes.json>"""
import json, random, sys, time
b, pf, qf = sys.argv[1:4]; R = random.Random(142); f = lambda t: time.strftime('%m-%d %H:%M', time.gmtime(t)); S = json.load(open(b + '/live/live_paper.json')); T = json.load(open(b + '/live/test_account.json')); P = {int(k): v for k, v in json.load(open(pf)).items()}
N = sorted((x for x in S['trades'] if x['sym'] == 'NIO'), key=lambda x: x['t_in']); X = []; guess = 0
for x in N:
    u = x.get('usd0') or next((p['usd'] for k, p in P.items() if abs(k - x['t_in']) < 120), None)
    if not u: k = min(P, key=lambda k: abs(k - x['t_in'])); u = P[k]['usd']; guess += 1
    X.append((x['t_in'], u, x['pnl'] / u))
r = [x[2] for x in X]; n = len(r); av = lambda v: sum(v) / len(v); print(f'{n} trades, size guessed for {guess}; sizes', [round(x[1]) for x in X]); print('results %', [round(100 * a) for a in r])
new = [x[2] for x in X if x[0] > 1798433520]; s = sorted(r); print(f'average {av(r):+.1%}; halves {av(r[:n // 2]):+.1%} / {av(r[n // 2:]):+.1%}; without the two best {av(s[:-2]):+.1%}; new exits ({len(new)}) {av(new):+.1%}; money lost when wrong {av([a for a in r if a < 0]):+.1%}, won {sum(a > 0 for a in r)}')
D = sorted(av(R.choices(r, k=n)) for _ in range(10000)); q = lambda p: D[int(p * len(D))]; print(f'redrawn average: 5% {q(.05):+.1%}, quarter {q(.25):+.1%}, middle {q(.5):+.1%}, 95% {q(.95):+.1%}; no edge in {sum(a <= 0 for a in D) / len(D):.1%} of the draws')
C = {}; [C.setdefault(a, []).append(c) for a, c in json.load(open(qf))]; C = {a: av(c) for a, c in C.items()}; print('round trip cost', {a: f'{c:.2%}' for a, c in C.items()})
k = []
for t in T['trades']:
    if t['sym'] != 'NIO': continue
    m = next((x for x in N if abs(x['t_in'] - t['t_in']) < 300), None)
    if m and m.get('usd0'): k.append((f(t['t_in']), round(m['usd0']), round(t['usd0']), m['pnl'] / m['usd0'], t['pnl'] / t['usd0']))
print('copies (main size, test size, main, test):'); [print('  ', a[0], a[1], a[2], f'{a[3]:+.1%} {a[4]:+.1%} ({a[4] - a[3]:+.1%})') for a in k]
z = [a for a in k if a[2] <= 200]; print('copies up to $200:', len(z), 'average difference', f'{av([a[4] - a[3] for a in z]):+.2%}', '; larger:', f'{av([a[4] - a[3] for a in k if a[2] > 200] or [0]):+.2%}')
days = (N[-1]['t_out'] - N[0]['t_in']) / 86400; m = round(n / days * 30); print(f'{n} trades in {days:.0f} days = {m} in 30 days')
def month(size):
    out = []
    for _ in range(10000):
        v = []
        while len(v) < m: i = R.randrange(n); v += [r[(i + j) % n] for j in range(5)]
        v = [size * (a - (C[size] - C[95])) for a in v[:m]]; c = pk = dd = 0.0
        for a in v: c += a; pk = max(pk, c); dd = min(dd, c - pk)
        out.append((c, dd))
    c = sorted(x[0] for x in out); return av(c), c[500], sum(x < 0 for x in c) / len(c), sorted(x[1] for x in out)[500]
for size in (50, 95, 150, 200, 250):
    a = month(size); x = C[size] - C[95]; print(f'${size}: a trade {size * (av(r) - x):+.2f} (low case {size * (q(.25) - x):+.2f}); month {a[0]:+.0f} $, 5% worst {a[1]:+.0f}, losing month {a[2]:.0%}, 5% worst fall {a[3]:.0f}')
