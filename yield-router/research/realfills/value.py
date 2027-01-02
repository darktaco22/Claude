"""Question 146, late fills, averaged prices and value at the best bid. python3 -I value.py <repo folder> <data folder>"""
import json, sys, io, contextlib
b, O = sys.argv[1:3]; src = open(__file__.replace('value.py', 'test.py')).read()
with contextlib.redirect_stdout(io.StringIO()): exec(src)
late = [x for x in S if x['wait'] > 12 * 3600 + 330]; print('filled more than 12 h after the bid:', len(late), 'of', len(S), '; cost', round(sum(x['cost'] for x in late), 1), '; result of the settled ones $', round(sum(x['r'] * x['cost'] for x in late if x['state'] == 'settled'), 2), [f(x['t'] + x['wait']) for x in late][:8])
for x in C['not explained']:
    y = dict(x, paid=x['paid'] + 0.02); print('  with 2 cents for averaged prices:', x['q'][28:60], x['side'], x['paid'], f"{min(1, vol(y, x['t'], x['t'] + 12 * 3600 + 400, False) / x['sh']):.0%}", 'wait h', round(x['wait'] / 3600, 1))
A = json.load(open(b + '/live/weather_all.json')); mid = low = cost = 0.0; E = {}
for p in A['pos']:
    if p['m'] not in M: print('  not loaded, at cost:', p['q'][28:70], p['cost']); mid += p['cost']; low += p['cost']; cost += p['cost']; continue
    m = M[p['m']]; i = p['side'] == 'No'; bid, ask = m['bid'], m['ask']; q = (float(bid) if bid is not None else 0.0) if not i else (1 - float(ask) if ask is not None else 0.0); pr = json.loads(m['pr'])
    if m['closed']: q = float(pr[i])
    mid += p['sh'] * float(pr[i]); low += p['sh'] * q; cost += p['cost']; e = E.setdefault(f(p['end']), [0, 0.0, 0.0, 0.0]); e[0] += 1; e[1] += p['cost']; e[2] += p['sh'] * float(pr[i]); e[3] += p['sh'] * q
print(f"account: paid out {A['real']:+.2f}; open cost {cost:.2f}, middle price {mid:.2f}, best bid {low:.2f}; account at the middle {1000 + A['real'] + mid - cost:.2f}, sold at once {1000 + A['real'] + low - cost:.2f}"); print({k: [round(a, 1) for a in v] for k, v in E.items()})
