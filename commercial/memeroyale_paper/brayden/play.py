"""Scene 1 in motion. blender ... -P play.py -- LAYERDIR [t;t;t]   env: TIME, PART=i/n, RES, SPP ; then comp.py puts the layers together.
Like the real thing: the room is one sheet, everybody is a loose cut-out laid on top. A room or a drawing of somebody is rendered once (named after its contents) and used wherever it comes back.
Rules read off the user's recordings: long takes; bodies slide smoothly, mouths and lids swap; a hand glides into a pose in 3-4 frames and stays there; listeners stand still and only their eyes move;
a walk is a stiff rock from side to side; a joke gets a dead still wide shot."""
import hashlib
import json
import os
import sys
import wave
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import look as K
import rooms as X
from look import N, bpy, cut, joint, np, setup, snap
from lines import L
J = json.load(open(os.environ.get('TIME', '/root/bray/time.json')))
FPS, LN, BZ, END = 24, J['lines'], J['biz'], J['end']
A = lambda i, d=0: LN[i][0] + d
Z = lambda i, d=0: LN[i][0] + LN[i][1] + d
WHO = {i: ('BONK' if L[i][0] == 'BONKTV' else L[i][0]) for i in LN}
rng = np.random.default_rng(12)


# ------------------------------------------------------------ mouths from the sound, 12 a second
def shapes(i):
    w = wave.open(f'/root/bray/vo/{i}.wav')
    x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(float) / 32768
    sr, n = w.getframerate(), w.getframerate() // 12
    f = [x[a:a + n] for a in range(0, len(x), n)]
    e = np.array([np.sqrt((q * q).mean() + 1e-12) for q in f])
    zc = np.array([(np.diff(np.sign(q)) != 0).mean() for q in f])
    e /= np.percentile(e, 95)
    o, last = [], ''
    for v, z in zip(e, zc):
        m = 'shut' if v < .13 else 'ee' if z > .13 else 'yell' if v > .92 else 'oh' if z < .032 else 'talk'
        if m == last and m != 'shut':                           # never the same open mouth three times
            m = dict(yell='talk', talk='oh', oh='talk', ee='talk')[m]
        o.append(m)
        last = m
    return o, e


SH = {i: shapes(i) for i in LN}


def speaking(t):
    for i, (a, d) in LN.items():
        if a <= t < a + d:
            return i
    return None


# ------------------------------------------------------------ hands
POSES = dict(PEPE=[(8, 62), (48, 48), (8, 95), (70, 70), (8, 40)], BONK=[(80, 30), (30, 110), (75, 75), (118, 30), (20, 60)], APU=[(100, 100), (60, 60)], CHILL=[(8, 8)], DIANE=[(8, 8)])
HAND = {c: [(0.0, (8, 8))] for c in POSES}
for i in LN:
    c, (a, d) = WHO[i], LN[i]
    if i[0] == 'n':
        continue
    t, k = a - .08, int(rng.integers(5))
    while t < a + d - .25:
        HAND[c].append((t, POSES[c][k % len(POSES[c])]))
        k += 1 + int(rng.integers(2))
        t += float(rng.uniform(.75, 1.25))
    nxt = min([A(q) for q in LN if A(q) > a], default=END)
    if nxt - (a + d) > .2:
        HAND[c].append((a + d + .15, (8, 8)))


def own(c, *q):                                                  # by hand, over what the dice said
    for a, b, p in q:
        HAND[c] = sorted([h for h in HAND[c] if not a <= h[0] < b] + [(a, p)])


own('PEPE', (A('a01', -.1), A('a01', 1.6), (8, 58)), (A('a18', -.1), Z('a18', .4), (112, 112)), (A('a06', -.1), Z('a07', .3), (8, 8)), (A('a21', -.05), END, (75, 75)), (BZ['stare'], A('a21', -.05), (8, 8)))
own('APU', (A('a03', -.05), Z('a03', .5), (128, 128)), (Z('a03', .5), A('a04', .5), (128, 128)), (A('a04', .5), A('a11', -.1), (8, 8)), (A('a11', -.1), Z('a11', .6), (-30, -30)))
own('BONK', (0, BZ['door'] + .9, (125, 125)), (A('a08'), Z('a08', .2), (118, 118)), (BZ['stare'] - .02, END, (70, 70)), (A('a10', -.1), Z('a10', .2), (60, 60)))


def hands(c, t):
    q = HAND[c]
    k = max(i for i, h in enumerate(q) if h[0] <= t + 1e-6)
    b, a = q[k][1], q[k - 1][1] if k else q[k][1]
    u = min(1, (t - q[k][0]) * FPS / 4)
    u = 1 - (1 - u) ** 2
    return tuple(round(m + (n - m) * u, 1) for m, n in zip(a, b))


# ------------------------------------------------------------ lids
BL = {}
for c in POSES:
    t, BL[c] = float(rng.uniform(.8, 3)), []
    while t < END:
        BL[c].append(t)
        t += float(rng.uniform(2.2, 4.8))
    BL[c] = [b for b in BL[c] if not BZ['stare'] - .2 < b < A('a20')] + [A(i, -.16) for i in LN if WHO[i] == c and rng.random() < .5]
BL['APU'].append(BZ['stare'] + .8)                               # the only thing that moves
blink = lambda c, t: any(b <= t < b + .125 for b in BL[c])

# ------------------------------------------------------------ where everybody is
POS = dict(CHILL=-4.6, PEPE=-1.75, APU=.75, BONK=3.7)
IN = BZ['door']


def walk(t):
    """Bonk comes through the door: x, y, scale, rock, hop"""
    u = np.clip((t - IN - .10) / .85, 0, 1)
    x, y, k = 5.6 + (3.7 - 5.6) * u, -1.15 + (-3.2 + 1.15) * u, .62 + .28 * u
    if 0 < u < 1:
        s = np.sin((t - IN) * 2 * np.pi * 3.4)
        return x, y, k, 8 * np.sign(s) * abs(s) ** .5, .10 * abs(s)
    return x, y, k, 0, 0


# ------------------------------------------------------------ the camera: from, set, x, y, w, end width
EXT = BZ['open'] + J['ext']
CUTS = [(0, 'street', 0, .35, 14.6), (EXT, 'office', 0, -.15, 14.0), (A('a05', -.12), 'office', -3.78, -1.5, 7.0), (BZ['flip'] + .25, 'sign', -.1, 2.25, 4.4), (BZ['door'] - .12, 'office', .35, -.2, 14.2),
        (BZ['news'], 'news', 0, 0, 13.2), (BZ['back'], 'office', -.50, -1.35, 6.1), (A('a13', -.25), 'office', 1.35, -1.35, 9.3), (A('a19', J['turn19']), 'office', 4.2, -1.42, 4.95), (BZ['stare'], 'office', 0, -.15, 14.0), (99999, '', 0, 0, 0)]


def state(t):
    c = CUTS[max(i for i, c in enumerate(CUTS) if c[0] <= t + 1e-6)]
    cam = (c[2], c[3], c[4])
    shake = (.10, -.08, .05, -.04, .02, 0)[int((t - IN) * FPS)] if 0 <= t - IN < .25 else 0        # the door hits the wall
    sp = speaking(t)
    talk = {}
    if sp:
        o, e = SH[sp]
        m = min(len(o) - 1, int((t - A(sp)) * 12))
        talk[WHO[sp]] = (o[m], -.035 if e[m] > .55 else 0)
    who = WHO[sp] if sp else None
    if not sp:                                                   # look at whoever spoke last
        d = [i for i in LN if A(i) <= t]
        who = WHO[max(d, key=A)] if d else 'PEPE'
    P = {}
    if c[1] == 'news':
        n_ = int((t - c[0]) * 8)
        P['DIANE'] = dict(m=talk.get('DIANE', ('shut', 0))[0], look=(.07, -.03), turn=.7, blink=blink('DIANE', t), nod=talk.get('DIANE', (0, 0))[1])
        P['BONK'] = dict(m=talk.get('BONK', ('sad', 0))[0], look=(-.06, .03) if t > A('n02') else (0, 0), turn=-.6 if t > A('n02') else 0, blink=blink('BONK', t), cry=n_ % 9, nod=talk.get('BONK', (0, 0))[1])
        d = t - A('n01') - J['phone']                            # the phone drops in on "Meme Royale"
        P['phone'] = None if d < 0 else round(4.4 * (1 - min(1, d / .25)) ** 2, 3)
        P['money'] = 184200 + int((t - c[0]) * 6) * 1370
    elif c[1] in ('office', 'sign'):
        for q, x in POS.items():
            if q == 'BONK' and t < IN:
                continue
            tgt = dict(PEPE='BONK' if t > IN else 'APU', APU='PEPE', CHILL='PEPE', BONK='PEPE')[q] if q == who else who
            if q == 'PEPE' and sp in ('a01', 'a02'):
                tgt = None
            if q == 'PEPE' and (sp in ('a06',) or A('a05', .5) < t < A('a08') or t > A('a20', .35)):
                tgt = 'CHILL'
            if tgt == q or tgt is None or (tgt == 'BONK' and t < IN):
                s = 0
            else:
                s = np.sign(POS[tgt] - x)
            if t >= BZ['stare'] and t < A('a20'):
                s = 0 if q != 'PEPE' else np.sign(1)
            m, nod = talk.get(q, ('shut', 0))
            P[q] = dict(m=m, look=(round(.075 * s, 3), 0), turn=.55 * s, blink=blink(q, t), nod=nod, arms=hands(q, t))
        if 'APU' in P and BZ['back'] <= t < A('a14'):
            P['APU'].update(cry=int(t * 8) % 9, m=talk.get('APU', ('sad', 0))[0])
        if t > IN:
            x, y, k_, r, h = walk(t)
            P['BONK'].update(x=round(x, 3), y=round(y, 3), k=round(k_, 3), rot=round(r, 1), lift=round(h, 3))
        P['door'] = float(t >= IN and t < BZ['news'])
        P['count'] = '3' if t < BZ['flip'] + .85 else '2'
        P['tv'] = t >= BZ['news']
        if c[1] == 'sign':
            for q in POS:
                P.pop(q, None)
    return c[1], cam, P, shake


FN = dict(CHILL=(K.chill, -3.35, 2.0), PEPE=(K.pepe, -3.35, 2.6), APU=(K.apu, -3.35, 3.2), BONK=(K.bonk, -3.2, 3.8))


def layers(s):
    """What lies on the table for this state, from the bottom up: (key, who is talking)"""
    w, cam, P, _ = s
    if w == 'street':
        return [(('street', cam), 0)]
    if w == 'news':
        return [(('newsback', cam), 0)] + ([(('phone', cam), 0)] if P['phone'] is not None else []) + [((q, cam, 'news', tuple(sorted(P[q].items()))), P[q]['m'] not in ('shut', 'sad')) for q in ('DIANE', 'BONK')] + [(('newsfront', cam, P['money']), 0)]
    return [(('office', 'game', cam, P['count'], P['door'], P['tv']), 0)] + [((q, cam, 'office', tuple(sorted(P[q].items()))), P[q]['m'] not in ('shut', 'sad')) for q in FN if q in P]


name = lambda k: hashlib.md5(repr(k).encode()).hexdigest()[:16]


def build(k):
    """One layer in an empty scene. Returns the camera and a border (x0, y0, x1, y1 in world units) or None."""
    N[0] = 0
    for o in [o for o in bpy.data.objects if o.type != 'CAMERA']:
        bpy.data.objects.remove(o)
    for c in list(bpy.data.curves):
        bpy.data.curves.remove(c)
    f, b = joint(None, (0, 0, 0)), None
    if k[0] == 'street':
        X.street()
    elif k[0] == 'office':
        X.office(k[3], k[4], 1 if k[5] else None)
    elif k[0] == 'phone':
        X.phone()
    elif k[0] in ('newsback', 'newsfront'):
        X.news()
        if k[0] == 'newsfront':
            X.lower(k[2])
        bpy.context.view_layer.update()
        for o in bpy.data.objects:
            if o.type != 'CAMERA' and (o.matrix_world.translation.z > 3) != (k[0] == 'newsfront'):
                o.hide_render = True
    else:
        a = dict(k[3])
        if k[2] == 'news':
            b = (-5.2, -4, -.4, 3) if k[0] == 'DIANE' else (0, -4, 4.8, 3)
            if k[0] == 'DIANE':
                K.adult(f, -2.8, -3.75, 'eec4a0', 'e8c24a', 'c23a6a', style='long', collar='f6f4f0', z=3, arms=(14, 14), k=1.12, mad=-.1, **a)
            else:
                K.bonk(f, 2.4, -2.5, suit='34507e', z=3, k=1.12, mad=-.22, lidh=.22, **a)
        else:
            fn, y, z = FN[k[0]]
            a = dict(dict(x=POS[k[0]], y=y, k=.9, z=z), **a)
            if k[0] == 'BONK':
                a.update(suit='34507e')
            if k[0] == 'PEPE' and a['m'] == 'yell':
                a.update(mad=.16, lidh=.10)
            x, y = a.pop('x'), a.pop('y')
            fn(f, x, y, **a)
            b = (x - 2.1, y - .4, x + 2.1, y + 4.2)
    return next(q for q in k if isinstance(q, tuple)), b


if __name__ == '__main__':
    a = sys.argv[sys.argv.index('--') + 1:]
    O = a[0]
    os.makedirs(O, exist_ok=True)
    sc, cam = setup()
    r = sc.render
    r.film_transparent, r.image_settings.color_mode = True, 'RGBA'
    asp = r.resolution_y / r.resolution_x
    ts = [float(eval(q)) for q in a[1].split(';')] if len(a) > 1 else [q / FPS for q in range(int(END * FPS))]
    want, frames = {}, []
    for t in ts:
        s = state(t)
        fr = []
        px = lambda v: round(v / s[1][2] * r.resolution_x)
        rect = lambda q, c, up: [round((v - c[i % 2]) * (1, -1)[i % 2] / c[2] * r.resolution_x + (r.resolution_x, r.resolution_y)[i % 2] / 2 - (px(up) if i % 2 else 0)) for i, v in enumerate(q)]
        for k, talk in layers(s):
            n = name(k)
            want.setdefault(n, k)
            h = hash((int(t * 12), k[0])) if talk else 4          # a cut-out that is touched moves a hair
            if k[0] == 'phone':
                fr.append((n, 0, -px(s[2]['phone'])))
                fr.append(('phone.mp4', *rect(X.PHONE, s[1], s[2]['phone']), int((t - A('n01') - J['phone']) * FPS)))
                continue
            fr.append((n, h % 3 - 1, h // 3 % 3 - 1))
            if k[0] == 'office' and s[1][2] > 5:
                fr.append(('monitor.mp4', *rect(X.MONITOR, s[1], 0), int(t * FPS)))
        frames.append((t, round(s[3] / s[1][2] * r.resolution_x), fr))
    i, n = map(int, os.environ.get('PART', '0/1').split('/'))
    if i == 0:
        json.dump(frames, open(f'{O}/{"stills" if len(a) > 1 else "frames"}.json', 'w'))
    todo = [(q, k) for q, k in list(want.items())[i::n] if not os.path.exists(f'{O}/{q}.png')]
    print('LAYERS', len(want), 'todo', len(todo), flush=True)
    for q, k in todo:
        (x, y, w), b = build(k)
        r.use_border = bool(b)
        if b:
            fx, fy = lambda v: min(1, max(0, (v - x) / w + .5)), lambda v: min(1, max(0, (v - y) / (w * asp) + .5))
            r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = fx(b[0]), fx(b[2]), fy(b[1]), fy(b[3])
            if r.border_max_x - r.border_min_x < .002:           # out of the picture
                r.border_min_x, r.border_max_x = (0, .01) if b[0] < x else (.99, 1)
        snap(sc, cam, f'{O}/{q}.part.png', x, y, w)
        os.replace(f'{O}/{q}.part.png', f'{O}/{q}.png')
    print('DONE part', i, flush=True)
