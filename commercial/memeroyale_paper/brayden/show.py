"""Shots and layers for scenes 2-9 (scene 1 has its own). A scene file makes its CAST, its SETS (functions: moment, poses, shot -> layers) and calls shot(...) for every camera."""
import act
from act import A, BZ, CAST, END, FPS, JS, LN, PARTS, Puppet, QUIET, W, WD, Z, aff, finish, last_speaker, lay, np, part, plate, pose, say, speaker
SHOTS, SHAKE, SETS = [], [], {}
BACK = dict(small=dict(y=-5.35, k=1.62, view='back'), grown=dict(y=-8.1, k=1.5, view='back'))


def shot(t, room, *cam, hide=(), only=None, front=None, fx=1.9, place=None, base=None, **q):
    """cam: (x, y, width) or (time, (x, y, width)), ... front: who stands in front with the back to us, at x = fx."""
    keys = [(0, cam[0])] if not isinstance(cam[0][1], tuple) else list(cam)
    SHOTS.append(dict(t=t, room=room, cam=keys, hide=hide, only=only, front=front, fx=fx, place=place or {}, base=base, **q))


def camera(t, keys):
    if t <= keys[0][0]:
        c = keys[0][1]
    elif t >= keys[-1][0]:
        c = keys[-1][1]
    else:
        n = max(i for i, k in enumerate(keys) if k[0] <= t)
        (a, p), (b, q) = keys[n], keys[n + 1]
        u = (t - a) / (b - a)
        u = u * u * (3 - 2 * u) if b - a > .5 else 1 - (1 - u) ** 2
        c = tuple(m + (n_ - m) * u for m, n_ in zip(p, q))
    s = sum(a * (0, 1, -.8, .55, -.35, .18, 0)[int((t - q) * FPS) + 1] for q, a in SHAKE if 0 <= (t - q) * FPS < 5)
    return [round(c[0], 4), round(c[1] + s, 4), round(c[2], 4)]


def other(t, c):
    """Whoever talks looks at the last one who did."""
    q = [(a, w) for w, p in CAST.items() for a, b, i in p.lines if a <= t and w != c]
    return max(q)[1] if q else next((w for w in CAST if w != c), None)


def frame(t):
    s = [s for s in SHOTS if s['t'] <= t + 1e-6][-1]
    cam = camera(t, s['cam'])
    place = {c: dict(v) for c, v in s['place'].items()}
    if s['front']:
        place[s['front']] = dict(BACK['grown' if CAST[s['front']].who in act.GROWN else 'small'], x=s['fx'], **place.get(s['front'], {}))
    talk = speaker(t - .20)[0] or last_speaker(t - .20)
    q = {}
    for c, p in CAST.items():
        if p.get('on', t) and c not in s['hide'] and (s['only'] is None or c in s['only'] or c == s['front']):
            q[c] = pose(p, t, talk if talk != c else other(t, c), place)
    whole(q, cam, t)
    act.elbowroom(q, {c: CAST[c].who for c in q})
    act.SEEN = {c: dict(p) for c, p in q.items() if c != s['front']}
    o = SETS[s['room']](t, q, s)
    x0, y0, x1, y1 = PARTS[o[0][1]]['win']                       # never past the edge of the set
    w = min(cam[2], x1 - x0 - .04, (y1 - y0 - .04) * 16 / 9)
    h = w * 9 / 32
    return [round(float(np.clip(cam[0], x0 + w / 2 + .02, x1 - w / 2 - .02)), 4), round(float(np.clip(cam[1], y0 + h + .02, y1 - h - .02)), 4), round(w, 4)], o


def whole(q, cam, t, least=.74):
    """Close shots: nobody is cut in half by the edge. Whoever shows less than `least` of the head, does not speak and does not walk, waits outside."""
    if cam[2] > 10:
        return
    for c in list(q):
        p, w = q[c], 1.30 * q[c]['k']
        seen = (min(cam[0] + cam[2] / 2, p['x'] + w) - max(cam[0] - cam[2] / 2, p['x'] - w)) / (2 * w)
        if seen < least and p['view'] == 'front' and not any(a <= t <= b for a, b, *_ in CAST[c].walks) and speaker(t)[0] != c:
            del q[c]


def flat(kind, win, ppu=270, **q):
    return ('plate', plate(kind, win, ppu, **q))


def at(kind, win, x, y, k=1.0, r=0, ppu=300, base=None, **q):
    """A loose thing with see-through surroundings, put somewhere."""
    M = aff(x, y, r, k)
    if base is not None:
        M = base @ M
    return ('part', plate(kind, win, ppu, alpha=1, **q), win, [[round(float(e), 5) for e in v] for v in M[:2]])


def stack(q, things=(), base=None):
    """Puppets and things in order: whatever stands lower stands in front. things: (y, [layers])."""
    things = [*things, *seats(q)]
    o = [(p['zy'] if 'zy' in p else CAST[c].zy if getattr(CAST[c], 'zy', None) is not None and p['view'] != 'back' else p['y'], n, lay(CAST[c].who, p, base)) for n, (c, p) in enumerate(q.items())]
    o += [(y, 50 + n, i) for n, (y, i) in enumerate(things)]
    return [i for _, _, l in sorted(o, key=lambda v: (-v[0], v[1])) for i in l]


SEAT = .56                                                       # a seat's floor is this far under the soles of whoever sits (times k)
SWIN = (-1.35, -.75, 1.35, 1.75)


def seats(q):
    """sit = ('office', colour[, wide]) in a pose: the seat stands on the floor where the feet were, the person is lifted onto it. -> things for stack()"""
    o = []
    for c, p in q.items():
        s = p.get('sit')
        if not isinstance(s, (tuple, list)):
            continue
        k, y = p['k'], p['y']
        p['y'] = y + SEAT * k
        w = s[2] if len(s) > 2 else 0
        if w is not None:                                        # None: the second one on somebody else's bench
            o.append((y + .004, [at('seat', (SWIN[0], SWIN[1], SWIN[2] + w, SWIN[3]), p['x'], p['y'], k, what=s[0], c=s[1], **(dict(wide=w) if w else {}))]))
        p['zy'] = y
    return o


def twos(t, n=2, f=6):
    """Which of n drawings a crowd shows, f changes a second."""
    return int(t * f) % n


def noises():
    """For mix.py: (time, kind, x) of every step and every landing."""
    o = []
    for c, p in CAST.items():
        for a, b, p0, p1, rock, bounce, pace in p.walks:
            for i in range(int((b - a) / (act.WALK / 2 / pace))):
                o.append((round(a + (i + 1) * act.WALK / 2 / pace - .02, 3), 'step', p0[0], round(min(1, p0[2] / .9), 2)))
        for f, a, b, *v in p.fx:
            if f == 'hop' and v[0] > .1:
                o.append((round(b, 3), 'land', p.pos(a)['x'], v[0]))
    return sorted(o)
