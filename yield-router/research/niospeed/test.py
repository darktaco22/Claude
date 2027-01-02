"""Question 143. python3 -I test.py <repo folder> <data folder>"""
import json, random, statistics as st, sys, time
b, W = sys.argv[1:3]; R = random.Random(143); f = lambda t: time.strftime('%m-%d %H:%M:%S', time.gmtime(t)); S = json.load(open(b + '/live/live_paper.json')); N = [x for x in S['trades'] if x['sym'] == 'NIO']
sol = {int(k): v for k, v in json.load(open(W + '/sol.json')).items()}; nio = {int(k): v for k, v in json.load(open(W + '/nio.json')).items()}; K = sorted(nio)
def px(t):                                            # NIO's last close at the END of minute t, no older than 30 minutes
    for m in range(t, t - 1800, -60):
        if m in nio: return nio[m][3]
def touch(t, j):                                      # j = 1 low against highs, 2 closes only
    for m in range(t // 60 * 60 - 1800, t // 60 * 60 + 60, 60):
        w = [sol[q] for q in range(m - 900, m + 60, 60) if q in sol]
        if m in sol and len(w) >= 12 and sol[m][j] <= 0.99 * max(x[0 if j == 1 else 2] for x in w): return m
Z = []
for x in N:
    if 'bearish' in (x.get('why') or ''): print(f(x['t_in']), 'news trigger, left out'); continue
    t = int(x['t_in']); a, c = touch(t, 1), touch(t, 2); m = t // 60 * 60
    if a is None: print(f(t), 'no touch in the candles'); continue
    p0 = px(a); path = {k: px(a + 60 * k) / p0 - 1 for k in (1, 2, 3, 5, 10, 30)} if p0 and all(px(a + 60 * k) for k in (1, 2, 3, 5, 10, 30)) else None; fill = px(m); one = px(a + 60); Z.append((t, t - (a + 60), t - (c + 60) if c else None, path, fill / one - 1 if fill and one and m >= a + 60 else 0.0 if fill and one else None, px(a) / px(a - 300) - 1 if px(a) and px(a - 300) else None, x['pnl']))
    print(f(t), 'delay', Z[-1][1], 's; closes', Z[-1][2], 's; waiting cost', None if Z[-1][4] is None else f'{Z[-1][4]:+.1%}', 'NIO before the touch (5 min)', None if Z[-1][5] is None else f'{Z[-1][5]:+.1%}', 'result $', round(x['pnl'], 1))
d = sorted(z[1] for z in Z); print(f'\n{len(Z)} purchases: delay after the touch median {st.median(d):.0f} s, a quarter over {d[int(.75 * len(d))]} s, longest {d[-1]} s')
Q = [z for z in Z if z[3]]; print('NIO after the touch minute:', {f'{k} min': f'{st.mean(z[3][k] for z in Q):+.2%}' for k in (1, 2, 3, 5, 10, 30)}, 'n', len(Q))
for lab, Y in (('all', Z), ('since 12-14', [z for z in Z if z[0] > 1797206400])):
    v = [z[4] for z in Y if z[4] is not None]; D = sorted(st.mean(R.choices(v, k=len(v))) for _ in range(5000)); print(f'{lab}: waiting cost {st.mean(v):+.2%} a trade (n {len(v)}), 5% to 95%: {D[250]:+.2%} to {D[4750]:+.2%}; without the largest {st.mean(sorted(v)[:-1]):+.2%}')
