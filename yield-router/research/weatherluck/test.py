"""Question 132. python3 -I test.py <live folder>"""
import collections, json, random, re, statistics as S, sys, time
L = [json.loads(l) for l in open(sys.argv[1] + '/weather_all_log.jsonl')]; d = json.load(open(sys.argv[1] + '/weather_all.json')); R = random.Random(132); pl = lambda x: x['cost'] * x['r']; f = lambda t: time.strftime('%m-%d', time.gmtime(t))
print('settled', len(L), 'from', f(min(x['t'] for x in L)), 'paid in', round(sum(x['cost'] for x in L)), 'profit', round(sum(map(pl, L)), 2), f"= {sum(map(pl, L)) / sum(x['cost'] for x in L):+.1%}", '| book', round(d['val'], 2), 'real', round(d['real'], 2), 'open', len(d['pos']), 'worth', round(sum(p['now'] for p in d['pos']), 2), 'paid', round(sum(p['cost'] for p in d['pos']), 2))
def cl(key, lab):
    G = collections.defaultdict(float); C = collections.defaultdict(float)
    for x in L: G[key(x)] += pl(x); C[key(x)] += x['cost']
    v = list(G.values()); n = len(v); m = sum(v); se = sum((g - m * C[k] / sum(C.values())) ** 2 for k, g in G.items()) ** .5; print(f'by {lab}: {n} groups, {sum(x > 0 for x in v)} up, t {m / se if se else 0:.1f}, best {max(G, key=G.get)} {max(v):+.2f}, worst {min(G, key=G.get)} {min(v):+.2f}, without the best {m - max(v):+.2f}'); return G
city = lambda x: re.search(r'temperature in (.+?) be ', x['q'])[1]; cl(lambda x: x['ev'], 'event'); D = cl(lambda x: f(x['end']), 'day'); cl(city, 'city'); print({k: round(v, 2) for k, v in sorted(D.items())})
E = collections.defaultdict(list)
for x in L: E[x['ev']].append(x)
def draw():
    s = 0
    for v in E.values():
        ys, no = [x for x in v if x['side'] == 'Yes'], [x for x in v if x['side'] == 'No']; P = {x['m']: x['paid'] if x['side'] == 'Yes' else 1 - x['paid'] for x in v}; u, a, hit = R.random() * max(1, sum(P.values())), 0, None      # at most one step comes true
        for m, p in P.items():
            a += p
            if u < a: hit = m; break
        for x in v: s += x['sh'] * ((x['m'] == hit) if x['side'] == 'Yes' else (x['m'] != hit)) - x['cost']
    return s
real = sum(map(pl, L)); X = sorted(draw() for _ in range(20000)); print(f'fair draws: middle {X[10000]:+.1f}, middle 90% {X[1000]:+.1f} to {X[19000]:+.1f}, as good as ours {sum(x >= real for x in X) / 20000:.1%}')
def part(lab, g): v = [x for x in L if g(x)]; c = sum(x['cost'] for x in v); print(f"  {lab:14} {len(v):3} trades, {sum(x['won'] > .5 for x in v)} won, expected at the price paid {sum(x['paid'] for x in v):.1f}, profit {sum(map(pl, v)):+.2f} ({sum(map(pl, v)) / c if c else 0:+.1%})")
part('Yes', lambda x: x['side'] == 'Yes'); part('No', lambda x: x['side'] == 'No')
for a, b in ((0, .2), (.2, .5), (.5, .8), (.8, 1.01)): part(f'paid {a:.1f}-{min(b, 1):.1f}', lambda x: a <= x['paid'] < b)
