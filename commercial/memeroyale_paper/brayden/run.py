"""python3 run.py SCENE LAYERDIR ["t;t;t"] : lays out scene SCENE -> frames<n>.json + parts<n>.json, or single moments -> stills<n>.json + stillparts<n>.json. Times may use A('b01'), Z(..), W('b01', 3), BZ['ward']."""
import importlib
import json
import os
import sys
N, O = sys.argv[1:3]
os.environ['SC'] = N
os.makedirs(O, exist_ok=True)
m = importlib.import_module(f'scene{N}')
from act import A, BZ, END, FPS, PARTS, W, Z
st = len(sys.argv) > 3
if st and sys.argv[3] == 'shots':                               # one still a shot, in its middle
    q = [s[0] if isinstance(s, tuple) else s['t'] for s in m.SHOTS]
    q = [max(0, a) for a in q if a < END] + [END]
    k = float(sys.argv[4]) if len(sys.argv) > 4 else .5
    ts = [round(a + (b - a) * k, 3) for a, b in zip(q, q[1:])]
elif st:
    ts = [float(eval(q)) for q in sys.argv[3].split(';')]
else:
    ts = [i / FPS for i in range(int(round(END * FPS)))]
fr = [(t, *m.frame(t)) for t in ts]
json.dump(fr, open(f'{O}/{"stills" if st else "frames"}{N}.json', 'w'))
json.dump(list(PARTS.values()), open(f'{O}/{"stillparts" if st else "parts"}{N}.json', 'w'))
print('scene', N, len(fr), 'frames', len(PARTS), 'parts', round(END, 1), 's')
