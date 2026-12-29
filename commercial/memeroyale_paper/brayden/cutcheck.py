"""python3 cutcheck.py SCENE : shots out of order, too short, too long, and jump cuts (same room, nearly the same frame twice running)."""
import importlib
import os
import sys
os.environ['SC'] = sys.argv[1]
m = importlib.import_module('scene' + sys.argv[1])
from act import A, END, LN
S = m.SHOTS
bad = 0
for i, s in enumerate(S):
    e = S[i + 1]['t'] if i + 1 < len(S) else END
    d, k = e - s['t'], s['cam']
    w = [f'{n}{max(0, s["t"] - a):+.1f}' for n, (a, l) in LN.items() if a < e and a + l > s['t']]
    n = []
    if d < .7:
        n.append(f'SHORT {d:.2f}')
    if d > 9:
        n.append(f'LONG {d:.1f}')
    if i:
        p, q = S[i - 1]['cam'][-1][1], k[0][1]
        if S[i - 1]['room'] == s['room'] and s['room'] != 'close' and abs(p[0] - q[0]) + abs(p[1] - q[1]) < .22 * q[2] and .72 < p[2] / q[2] < 1.38 and not s['front'] and not S[i - 1]['front']:
            n.append(f'JUMP {p} {q}')
    if n:
        bad += 1
        print(f'{sys.argv[1]} shot {i} {s["t"]:.2f} {s["room"]}', *n, w)
print(sys.argv[1], len(S), 'shots', bad, 'to look at')
