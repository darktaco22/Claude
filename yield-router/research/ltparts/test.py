"""Question 138. python3 test.py (in yield-router; reads git)"""
import collections, json, os, subprocess, sys, time
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../..'); git = lambda *a: subprocess.run(['git', *a], cwd=R, capture_output=True, text=True).stdout
H = [l.split() for l in git('log', '--format=%H %ct', '--since=2026-12-23T00:30:00Z', '--', 'tracker_data/state.json').strip().split('\n')]; p = subprocess.Popen(['git', 'cat-file', '--batch'], cwd=R, stdin=subprocess.PIPE, stdout=subprocess.PIPE); S = {}
for h, _ in H:
    p.stdin.write(f'{h}:yield-router/tracker_data/state.json\n'.encode()); p.stdin.flush(); q = p.stdout.readline().split(); b = p.stdout.read(int(q[2])); p.stdout.read(1)
    try: T = json.loads(b)
    except ValueError: continue
    P = T['plan']
    if P['last_t'] > 1797984000 and P.get('resize_tag'): S[P['last_t']] = (P, (T.get('carry_variants') or {}).get('unhedged', {}).get('val'), (T.get('trend_book') or {}).get('val'))
K = sorted(S); ymd = lambda t: time.strftime('%m-%d %H:%M', time.gmtime(t)); print(len(K), 'hours from', ymd(K[0]), 'to', ymd(K[-1]), 'total', round(S[K[0]][0]['_view']['total'], 2), '->', round(S[K[-1]][0]['_view']['total'], 2))
def parts(P, s):
    b = P['books'][s]; st = b['stack']; px = P['_view']['spot'].get(s) or 0; stack = (st['coin'] * st['last_px'] + st['margin']) if st else 0; return b['spot_units'] * px, stack, b['reserve'] + (b.get('saved') or 0), b['interest'], b['spot_units'], px
PL = collections.defaultdict(lambda: [0., 0., 0.]); D = collections.defaultdict(float); by = collections.defaultdict(lambda: [0., 0., 0.])
for a, b in zip(K, K[1:]):
    for s in S[b][0]['books']:
        x, y = parts(S[a][0], s), parts(S[b][0], s); inc = y[3] - x[3]; spot = y[0] - x[0]; stack = y[1] - x[1]
        if abs(y[4] - x[4]) > 1e-9 * max(1, x[4]): spot = x[4] * ((y[5] or x[5]) - x[5])          # units changed: price move of the old units; the rest is a flow
        flow = (y[2] - x[2]) - inc                                                          # cash in or out of the reserve that is no income
        if S[a][0]['books'][s]['stack'] and not S[b][0]['books'][s]['stack']: stack = flow - (x[4] * y[5] if y[4] == 0 and x[4] else 0) - x[1]
        for i, v in enumerate((spot, stack, inc)): PL[s][i] += v; by['farm' if b <= 1798426800 else 'trend'][i] += v
tot = [sum(v[i] for v in PL.values()) for i in range(3)]; chg = S[K[-1]][0]['_view']['total'] - S[K[0]][0]['_view']['total']; print('book      coins  hedged  reserve   sum')
for s, v in sorted(PL.items(), key=lambda q: sum(q[1])): print(f'{s:8} {v[0]:+6.2f} {v[1]:+7.2f} {v[2]:+8.2f} {sum(v):+7.2f}')
print('all     ', ' '.join(f'{x:+7.2f}' for x in tot), f'{sum(tot):+7.2f}', f'| change of the total {chg:+.2f}'); print({k: [round(x, 2) for x in v] for k, v in by.items()})
P0, P1 = S[K[0]][0], S[K[-1]][0]; print('coins since the reset:', {s: f"{P1['_view']['spot'][s] / P0['_view']['spot'][s] - 1:+.0%}" for s in P1['books'] if P0['_view']['spot'].get(s)}); print('share now: coins', round(sum(parts(P1, s)[0] for s in P1['books']), 1), 'hedged', round(sum(parts(P1, s)[1] for s in P1['books']), 1), 'reserve', round(sum(parts(P1, s)[2] for s in P1['books']), 1))
sw = min(K, key=lambda t: abs(t - 1798426800)); f = lambda i, a, b: S[b][i] / (S[a][i] or next(S[t][i] for t in K if t > a and S[t][i])) - 1; print('since the switch', ymd(sw), f'unhedged farm {f(1, sw, K[-1]):+.2%}, trend book {f(2, sw, K[-1]):+.2%}; before it: farm {f(1, K[0], sw):+.2%}, trend {f(2, K[0], sw):+.2%}')
dd = collections.OrderedDict()
for t in K: dd[t // 86400] = t
E = list(dd.values()); r = [(S[b][0]['_view']['total'] / S[a][0]['_view']['total'] - 1, S[b][0]['_view']['spot']['SOL'] / S[a][0]['_view']['spot']['SOL'] - 1) for a, b in zip(E, E[1:])]; m = [sum(x[i] for x in r) / len(r) for i in (0, 1)]; cov = sum((x[0] - m[0]) * (x[1] - m[1]) for x in r); print(f'{len(r)} days: a 10% fall of SOL costs the account about {10 * cov / sum((x[1] - m[1]) ** 2 for x in r):.1f}%, link {cov / (sum((x[0] - m[0]) ** 2 for x in r) * sum((x[1] - m[1]) ** 2 for x in r)) ** .5:.2f}')
for s in ('SOL', 'ZEC', 'PUMP', 'JUP'):                                                     # the hedged parts hour by hour: price, funding and the jumps when the short is reset
    mv = []; price = other = 0.
    for a, b in zip(K, K[1:]):
        x, y = S[a][0]['books'][s]['stack'], S[b][0]['books'][s]['stack']
        if not x or not y: continue
        dv = (y['coin'] * y['last_px'] + y['margin']) - (x['coin'] * x['last_px'] + x['margin']); pr = (x['coin'] - x['short']) * (y['last_px'] - x['last_px'])
        if y['moves'] != x['moves']: mv.append((ymd(b), round(dv - pr, 2), round(x['short'] * y['last_px'] / max(1e-9, x['margin'] - x['short'] * (y['last_px'] - x['last_px'])), 2)))
        else: other += dv - pr
        price += pr
    print(s, f'hedged part: price {price:+.2f}, funding and staking {other:+.2f}, resets {len(mv)} cost {sum(m[1] for m in mv):+.2f}', mv[:12])
