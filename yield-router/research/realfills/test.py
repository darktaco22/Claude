"""Question 146. python3 -I test.py <repo folder> <data folder>"""
import json, statistics as st, sys, time
b, O = sys.argv[1:3]; M = json.load(open(O + '/markets.json')); T = json.load(open(O + '/trades.json')); f = lambda t: time.strftime('%m-%d %H:%M', time.gmtime(t))
S = [dict(json.loads(l), state='settled') for l in open(b + '/live/weather_all_log.jsonl')]; S = [x for x in S if x['book'] == 'all'] + [dict(x, state='open') for x in json.load(open(b + '/live/weather_all.json'))['all']]
S = [x for x in S if x['m'] in M and M[x['m']]['c'] in T]            # bought after the loading: left out
def vol(x, t0, t1, strict):
    m = M[x['m']]; i = x['side'] == 'No'; me, ot = m['tok'][i], m['tok'][1 - i]; lim = x['paid'] - (0.0006 if strict else -0.0006); v = 0.0
    for t, tok, side, p, sz in T[m['c']]:
        if t0 < t <= t1 and ((tok == me and side == 'SELL' and p <= lim) or (tok == ot and side == 'BUY' and 1 - p <= lim)): v += sz
    return v
C = {}
for x in S:
    a = x['t'] + x['wait']; full = (x['t'], x['t'] + 12 * 3600 + 400); w = (a - 420, a + 30); r, s = vol(x, *full, False), vol(x, *full, True); x['poll'] = vol(x, *w, False) > 0; x['k'] = 'sure' if s >= x['sh'] * .999 else 'first in line only' if r >= x['sh'] * .999 else 'not explained'; x['share'] = min(1, r / x['sh']); C.setdefault(x['k'], []).append(x)
print(len(S), 'steps', {k: len(v) for k, v in C.items()}, '; a trade at our price or lower in the five minutes of the noted fill:', f"{sum(x['poll'] for x in S) / len(S):.1%}")
for x in C.get('not explained', [])[:12]: print('   not explained', f(x['t']), x['q'][:70], x['side'], x['paid'], 'shares', round(x['sh'], 1), f"reachable {x['share']:.0%}", 'wait', x['wait'])
def show(lab, v):
    if len(v) < 3: return
    r = [x['r'] for x in v]; cost = sum(x['cost'] for x in v); g = sum(x['r'] * x['cost'] for x in v); ev = {}
    for x in v: ev.setdefault((x['ev'], x['t'] // 86400), []).append(x['r'])
    e = [st.mean(q) for q in ev.values()]; t = st.mean(e) / (st.stdev(e) / len(e) ** .5); print(f'{lab:34} {len(v)} steps, {len(e)} events: {st.mean(r):+.1%} a step, ${g:+.1f} on ${cost:.0f} ({g / cost:+.1%}), won {sum(x["won"] == 1 for x in v)}, t by event {t:+.1f}')
Z = [x for x in S if x['state'] == 'settled']; show('settled, all', Z)
for k in C: show('settled, ' + k, [x for x in Z if x['k'] == k])
for d in sorted({x['t'] // 86400 for x in Z}): show('   bids of ' + f(d * 86400)[:5], [x for x in Z if x['t'] // 86400 == d]); show('      of it sure', [x for x in Z if x['t'] // 86400 == d and x['k'] == 'sure'])
