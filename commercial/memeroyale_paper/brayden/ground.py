"""python3 ground.py SCENE : nobody stands on, in or behind a piece of furniture that is painted on the back wall's sheet. The floor plan of every set: (what, left, right, y of its feet). Someone whose shoes are
further up than a thing's feet, at the same x, seems to stand on it: move the thing, make it a front layer, or let the person sit on it. Exit 1 if anything is found."""
import importlib
import os
import sys
os.environ['SC'] = sys.argv[1]
PLAN = dict(
    office=[('desk', -4.7, 1.2, -1.52), ('fan', .2, .5, -1.53), ('merch', 1.9, 3.15, -1.35), ('box', 3.25, 4.2, -1.45), ('bin', -7.1, -6.3, -1.62), ('servers', -6, -4.95, -1.1), ('bucket', 6.7, 7.2, -1.75), ('boxes', 6.8, 8.6, -2.55), ('files', -8.1, -7.0, -2.35)],
    reception=[('cooler', -8.4, -7.7, -1.45), ('wet floor sign', 7.3, 8.1, -3.4), ('plant', 6.3, 7.2, -2.6)],
    ward=[('drawers', -4.95, -1.2, -1.40), ('drip', 2.6, 3.36, -1.52), ('tanks', 4.3, 5.3, -1.52), ('machine', 7.35, 8.75, -2.7), ('beds', .0, 0, -1.3)],
    john_office=[('plant', -8.5, -7.5, -3.0), ('bin', 1.45, 2.05, -3.05), ('bookcase', 5.75, 8.35, -1.05)],
    playground=[('football', -8.8, -7.0, -1.58), ('bean bags', -7.1, -5.45, -1.58), ('counter', -2.6, 2.0, -1.08), ('plant', -3.5, -2.8, -1.45), ('ball pit', .15, 4.85, -1.64), ('bin', 7.2, 7.9, -1.55), ('cooler', 8.0, 8.7, -1.5)],
    solana=[('standing desk', -1.35, 2.2, -1.35), ('computer', -.55, 0, -1.50), ('whiteboard', 3.0, 6.9, -1.52), ('bin', 2.45, 3.05, -1.5), ('plant', 7.7, 8.7, -1.55), ('hoodies', -8.8, -7.2, -1.55), ('robot', 5.2, 6.0, -2.85)],
    corridor=[('bench', -7.75, -6.05, -1.52), ('bench', 6.3, 8.0, -1.52), ('cart', -8.7, -7.3, -1.55), ('wheelchair', -5.6, -4.3, -1.52), ('bin', 2.8, 3.4, -1.5), ('machine', 4.6, 6.2, -1.25), ('candles', -7.5, -3.5, -1.46), ('candles', 2.1, 6.1, -1.46)])
FLOOR = dict(john_office=-2.6, home=-1.4)                         # where the wall ends and the floor begins; everywhere else at -1.0. Feet above that line stand on the WALL, whatever the furniture says
m = importlib.import_module('scene' + sys.argv[1])
import act
bad, seen, t = {}, 0, 0
while t < act.END:
    act.SEEN = {}
    cam, o = m.frame(t)
    kind = act.PARTS[o[0][1]]['kind'] if o[0][0] == 'plate' else ''
    for c, p in act.SEEN.items():
        if (kind in PLAN or kind in FLOOR) and not p.get('sit') and p['y'] > FLOOR.get(kind, -1.0) + .02 and abs(p['x'] - cam[0]) < cam[2] / 2 + .5:
            bad.setdefault((kind, c, 'NO FLOOR THERE'), []).append((round(t, 2), round(p['x'], 2), round(p['y'], 2)))
        if kind not in PLAN or p.get('sit') or getattr(m.CAST[c], 'zy', None) is not None or abs(p['x'] - cam[0]) > cam[2] / 2 + .5 or p['y'] < -3.9:
            continue
        seen += 1
        w = .50 * p['k']
        for n, a, b, y in PLAN[kind]:
            if p['x'] + w > a and p['x'] - w < b and y < p['y'] + .06:
                bad.setdefault((kind, c, n), []).append((round(t, 1), round(p['x'], 2), round(p['y'], 2)))
    t += .25
print('scene', sys.argv[1], seen, 'pairs of shoes looked at,', len(bad), 'on furniture')
for k, v in bad.items():
    print('  ', *k, 'at', v[0], '...', v[-1], len(v), 'times')
sys.exit(bool(bad))
