"""Question 128, written before its prices were loaded. python3 -I test2.py fresh <deadline2> | kept <deadline> <deadline3>"""
import json, os, statistics as S, sys
MODE, DIRS = sys.argv[1], sys.argv[2:]; exec(open(os.path.dirname(os.path.abspath(__file__)) + '/test.py').read().split("if sys.argv[1] == 'made-up'")[0]); L, H = [], {}
for d in DIRS: L += json.load(open(d.rstrip('/') + '/list.json')); H.update({x['id']: x['h'] for x in map(json.loads, open(d.rstrip('/') + '/hist.jsonl'))})
L = [m for m in L if (str(deadline(m)) >= CUT) == (MODE == 'kept')]; print('questions', len(L), 'with prices', sum(bool(H.get(m['id'])) for m in L))
for w in (.01, .02, .03):
    T = [x for x in trades(L, H, w) if x['k'] == 30 and x['z'] == 'low']; show(f'{MODE}, {w * 100:.0f} cent over the price', T); G = {}
    for x in T: G.setdefault(x['end'][:7], []).append(x['r'])
    a = [x['r'] for x in T]; mu = S.mean(a); se = sum(sum(r - mu for r in v) ** 2 for v in G.values()) ** .5 / len(a); print(f'   all trades {mu:+.1%}, t grouped by month {mu / se:.1f}, months up {sum(sum(v) > 0 for v in G.values())} of {len(G)}', {k: (len(v), f'{S.mean(v):+.0%}') for k, v in sorted(G.items())} if w == .01 else '')
