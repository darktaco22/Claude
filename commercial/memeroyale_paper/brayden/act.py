"""The acting engine: plain Python, no Blender. Everybody is a paper puppet of loose parts (legs, body, two arms, head) on pins; this file says where every part lies at any moment.
Read off the user's recordings, frame by frame: a new drawing every second frame; the head moves with nearly every word and leans to one side for a phrase; ONE arm talks, glides out in two drawings, beats
on the stressed words, drops between phrases; the upper body leans on planted feet; whoever listens stands dead still and only moves the pupils; after the big line nothing moves at all.
Lines carry their acting inside the text (scene1.py):  <R emo=mad>we had *three players   R L S U W C P D = arms, * = stressed word, other tags: emo= look= view= hop wig blink a=l,r"""
import hashlib
import json
import os
import re
import wave
import numpy as np
FPS = 24
SC = int(os.environ.get('SC', 1))
D_ = os.environ.get('BRAY', '/root/bray')
J = json.load(open(f'{D_}/time{SC}.json'))
LN, WD, BZ, END = J['lines'], J['words'], J['biz'], J['end']
A = lambda i, d=0: LN[i][0] + d
Z = lambda i, d=0: LN[i][0] + LN[i][1] + d
W = lambda i, n, d=0: WD[i][n][1] + d
rng = np.random.default_rng(11 + SC)
GROWN = {'NURSE', 'DAD', 'DUMMYDAD', 'MOM', 'GRANDMA', 'DOCTOR', 'COOK', 'TERNUS', 'SUNDAR', 'TOLY', 'GUY', 'BRO', 'BRO2', 'BRO3', 'BRO4', 'MASSEUR', 'MAN', 'WOMAN', 'DIANE', 'C1', 'C2', 'C3', 'C4', 'C5', 'C6', 'C7', 'C8'}
# where the pins are: hip, shoulder (front), shoulder (side), neck, middle of the head above it, sleeve
PIN = {0: (.30, (.70, 1.06), (.20, 1.02), 1.18, .76, .50), 1: (1.30, (.60, 2.40), (.10, 2.36), 2.50, .76, 1.06)}
ARMS = dict(D=(8, 8), R=(8, 66), L=(66, 8), S=(64, 64), U=(116, 116), W=(-30, -30), C=(8, -40), CL=(-40, 8), P=(8, 92), PL=(92, 8), RH=(8, 112), LH=(112, 8), O=(40, 40))
AMP = dict(furious=1.5, mad=1.25, shock=1.0, happy=1.25, proud=.9, worried=.85, sad=.7, blank=.22, sus=.6, smug=.8, innocent=.8, calm=.75)
WALK = 2 * 4 / FPS                                                # two steps


def shapes(i):
    """Mouths from the sound, 12 a second."""
    w = wave.open(f'{D_}/vo2/{i}.wav')
    x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(float) / 32768
    sr, n = w.getframerate(), w.getframerate() // 12
    f = [x[a:a + n] for a in range(0, len(x), n)]
    e = np.array([np.sqrt((q * q).mean() + 1e-12) for q in f])
    zc = np.array([(np.diff(np.sign(q)) != 0).mean() for q in f])
    e /= np.percentile(e, 95)
    o, last = [], ''
    for v, z in zip(e, zc):
        m = 'shut' if v < .10 else 'small' if v < .24 else 'ee' if z > .13 else 'yell' if v > .92 else 'oh' if z < .032 else 'wide' if v > .66 else 'talk'
        if m == last and m != 'shut':                           # never the same open mouth twice
            m = dict(yell='wide', talk='oh', oh='talk', ee='talk', small='o', wide='talk')[m]
        o.append(m)
        last = m
    return o


SH = {i: shapes(i) for i in LN}


# ------------------------------------------------------------ what everybody does: keys on channels
class Puppet:
    def __init__(s, who, x, y, k=.9, name=None, **q):
        s.who, s.name, s.keys = who, name or who, {}
        s.fx, s.walks, s.beats, s.blinks, s.lines, s.heads = [], [], [], [], [], []
        s.at(-9, x=x, y=y, k=k, view='front', face=1, emo='calm', look=None, arms=(8, 8), tilt=0, lean=0, hx=0, nod=0, on=1, mouth=None, cry=0, behind=0, hold=None, cover=0, out=None, beard=0, made=0, sit=0, rot=0)
        s.at(-9, **q)

    def at(s, t, **q):
        for c, v in q.items():
            s.keys.setdefault(c, []).append((t, ARMS[v] if c == 'arms' and isinstance(v, str) else v))
        return s

    def get(s, c, t):
        v = None
        for a, b in s.keys_[c]:
            if a > t + 1e-6:
                break
            v = b
        return v

    def glide(s, c, t, n=4):
        """Two drawings from pose to pose, quick out, soft in."""
        a = b = s.keys_[c][0][1]
        t0 = -99
        for q, v in s.keys_[c]:
            if q > t + 1e-6:
                break
            u = min(1, max(0, (q - t0) * FPS / n))                # where the last glide had got to
            a, b, t0 = np.add(a, np.multiply(np.subtract(b, a), 1 - (1 - u) ** 2)), v, q
        u = min(1, (t - t0) * FPS / n)
        return np.add(a, np.multiply(np.subtract(b, a), 1 - (1 - u) ** 2))

    def hop(s, t, n=1, h=.20, gap=.25, dur=.21):
        for i in range(n):
            s.fx.append(('hop', t + i * gap, t + i * gap + dur, h))
        return s

    def wiggle(s, a, b, amp=5, arms=16):
        s.fx.append(('wig', a, b, amp, arms))
        return s

    def shudder(s, a, b, amp=.022):
        s.fx.append(('sob', a, b, amp))
        return s

    def walk(s, a, b, x, y, k, view='side', face=1, rock=5.5, bounce=.07, stop='front', pace=1):
        """A stiff rock from side to side. The puppet is cut from the side or from behind for the way it goes."""
        x0, y0, k0 = (s.pos(a)[c] for c in 'xyk')
        s.walks.append((a, b, (x0, y0, k0), (x, y, k), rock, bounce, pace))
        s.at(a, view=view, face=face, arms=(12, 12)).at(b, x=x, y=y, k=k)
        if stop:
            s.at(b, view=stop, arms=(8, 8))
        return s

    def pos(s, t):
        s.sort()
        q = {c: s.get(c, t) for c in 'xyk'}
        for a, b, p, r, *_ in s.walks:
            if a <= t < b:
                u = (t - a) / (b - a)
                q = {c: m + (n - m) * u for c, m, n in zip('xyk', p, r)}
        return q

    def sort(s):
        s.keys_ = {c: sorted(v, key=lambda q: q[0]) for c, v in s.keys.items()}


CAST = {}


def say(i, marked, who, lead=.09):
    """Puts the acting written into a line on its words."""
    p, n, side = CAST[who], 0, 1 if rng.random() < .5 else -1
    toks = re.findall(r'<[^>]*>|\S+', marked)
    ws, tags = WD[i], []
    emo = None
    for q in toks:
        if q[0] == '<':
            tags += q[1:-1].split()
            continue
        t = ws[n][1]
        for g in tags:
            c, _, v = g.partition('=')
            if c in ARMS:
                p.at(t - lead, arms=c)
            elif c == 'a':
                p.at(t - lead, arms=tuple(map(float, v.split(','))))
            elif c == 'emo':
                p.at(t - lead, emo=v)
            elif c == 'look':
                p.at(t - lead, look=eval(v) if v[0] == '(' else None if v == 'auto' else v)
            elif c == 'view':
                p.at(t - lead, view=v.strip('+-'), face=-1 if v[-1] == '-' else 1)
            elif c == 'hop':
                p.hop(t - .02, int(v or 1))
            elif c == 'wig':
                p.wiggle(t - .02, t + float(v or .5))
            elif c == 'blink':
                p.blinks.append((t - .12, float(v or .20)))
            else:
                raise SystemExit(f'{i}: unknown tag {g}')
        tags = []
        word = q.lstrip('*')
        assert re.sub(r'\W', '', word) == re.sub(r'\W', '', ws[n][0]), (i, word, ws[n][0])
        p.beats.append((t, q[0] == '*'))
        # the head: a side for the phrase, a jolt for the word
        p.heads.append((t - .04, side * rng.uniform(2.0, 5.5) + rng.uniform(-2.5, 2.5), side * -rng.uniform(.01, .07) + rng.uniform(-.03, .03), rng.uniform(-.035, .03) - .045 * (q[0] == '*')))
        if word[-1] in ',.!?':
            side = -side
        n += 1
    assert n == len(ws), (i, n, len(ws))
    p.lines.append((LN[i][0], LN[i][0] + LN[i][1], i))
    p.heads.append((LN[i][0] + LN[i][1] + .02, 0, 0, 0))


def finish():
    """Blinks nobody ordered; everything in order of time."""
    for p in CAST.values():
        t = float(rng.uniform(.8, 3))
        while t < END:
            if not any(a <= t < b for a, b in QUIET) and not any(q[1] - .2 < t < q[2] + .1 for q in p.fx):
                p.blinks.append((t, .125))
            t += float(rng.uniform(2.2, 4.8))
        p.sort()
        p.heads.sort(key=lambda q: q[0])
        p.lines.sort()


QUIET = []                                                        # pauses in which only ordered blinks happen


def speaker(t):
    for w, p in CAST.items():
        for a, b, i in p.lines:
            if a <= t < b:
                return w, i
    return None, None


def last_speaker(t):
    q = [(a, w) for w, p in CAST.items() for a, b, i in p.lines if a <= t]
    return max(q)[1] if q else None


# ------------------------------------------------------------ parts and where they lie
def aff(x=0, y=0, r=0, k=1):
    c, s = np.cos(np.radians(r)) * k, np.sin(np.radians(r)) * k
    return np.array([[c, -s, x], [s, c, y], [0, 0, 1.0]])


WING = dict(legs=(-1.35, -.2, 1.05, 1.65), body=(-.85, 1.1, .85, 2.95), arm=(-1.5, -1.5, 1.5, 1.5), head=(-1.25, -1.4, 1.25, 1.55), hat=(-1.25, -1.4, 1.25, 1.55))
WIN = dict(legs=(-1.1, -.5, 1.1, .7), body=(-1.15, .05, 1.15, 1.60), arm=(-.95, -.95, .95, .95), head=(-1.62, -1.12, 1.62, 1.62), hat=(-1.62, -1.12, 1.62, 2.16))
PPU = 400
PARTS = {}


def part(kind, win, **q):
    k = ('cut', kind, win, tuple(sorted(q.items())))
    n = hashlib.md5(repr(k).encode()).hexdigest()[:16]
    PARTS[n] = dict(name=n, kind=kind, win=win, ppu=PPU, args=q)
    return n


def plate(kind, win, ppu, alpha=0, **q):
    k = ('plate', kind, win, ppu, tuple(sorted(q.items())))
    n = hashlib.md5(repr(k).encode()).hexdigest()[:16]
    PARTS[n] = dict(name=n, kind=kind, win=win, ppu=ppu, args=q, alpha=alpha)
    return n


def pose(p, t, eye_on, place=None):
    """Everything about a puppet at t. Drawings change on twos; walks, hops and rocking run on ones."""
    d = np.floor(t * FPS / 2 + 1e-6) * 2 / FPS
    g = lambda c: p.get(c, d)
    q = dict(p.pos(t), view=g('view'), face=g('face'), emo=g('emo'), rot=float(p.glide('rot', d)), lift=0, step=0, m='shut', blink=0, seed=0, hold=g('hold'), cover=g('cover'), out=g('out'), beard=g('beard'), made=g('made'), sit=g('sit'))
    mine = (place or {}).get(p.name)
    if mine:
        q.update(mine)
    arms = np.array(p.glide('arms', d), float)
    tilt, lean, hx, nod = (float(p.glide(c, d)) for c in ('tilt', 'lean', 'hx', 'nod'))
    amp = AMP[q['emo']]
    line = next((i for a, b, i in p.lines if a <= t < b), None)
    h = [k for k in p.heads if k[0] <= d + 1e-6]
    if h:                                                         # one drawing on the way, then there
        b, a = h[-1], h[-2] if len(h) > 1 else (0, 0, 0, 0)
        u = .55 if (d - b[0]) * FPS < 2 else 1
        s = amp * 1.0
        tilt += s * (a[1] + (b[1] - a[1]) * u)
        hx += s * (a[2] + (b[2] - a[2]) * u)
        nod += s * (a[3] + (b[3] - a[3]) * u)
        lean += s * .34 * (a[1] + (b[1] - a[1]) * u)
    if line:
        n = SH[line]
        q['m'] = n[min(len(n) - 1, max(0, int((d - A(line)) * 12 + .5)))]
        if q['emo'] in ('mad', 'furious') and q['m'] == 'ee':
            q['m'] = 'snarl'
        if q['emo'] == 'blank' and q['m'] in ('yell', 'wide'):
            q['m'] = 'talk'
        q['seed'] = sum(1 for b, _ in p.beats if b <= d) % 2
    elif g('mouth'):
        q['m'] = g('mouth')
    for b, stress in p.beats:                                     # hands: up just before the word, down on it
        if stress and -.18 <= d - b < .16:
            v = 13 if d - b < -.02 else -9
            arms += np.where(np.abs(arms) > 24, np.sign(arms) * v, 0)
    for f, a, b, *v in p.fx:
        if a <= t < b:
            if f == 'hop':
                u = (t - a) / (b - a)
                q['lift'] += v[0] * 4 * u * (1 - u)
            if f == 'wig':
                i = int((t - a) * FPS / 2)
                q['rot'] += v[0] * (1, -1)[i % 2]
                arms += np.array([1, -1]) * v[1] * (1, -1)[i % 2]
            if f == 'sob':
                i = int((t - a) * FPS / 2)
                q['x'] += v[0] * (1, -1)[i % 2]
                nod += -.05 * (i % 6 < 2)
    for a, b, _, _, rock, bounce, pace in p.walks:
        if a <= t < b:
            s = np.sin((t - a) * 2 * np.pi / WALK * pace)
            q['rot'] += rock * np.sign(s) * abs(s) ** .6
            q['lift'] += bounce * abs(s)
            q['step'] = int(np.sign(s)) if abs(s) > .35 else 0
            if q['view'] == 'side' and q['hold']:
                arms = np.array([62, 0])
            elif q['view'] == 'side':
                arms = np.array([12 + 26 * s, 0])
            else:
                arms = np.array([10 + 10 * s, 10 - 10 * s])
    q['blink'] = int(any(a <= t < a + n for a, n in p.blinks))
    lk = g('look')
    if lk is None:
        lk = eye_on
    if isinstance(lk, str):
        if lk == p.name or lk not in CAST or not CAST[lk].get('on', t):
            lk = (0, 0)
        else:
            c = (place or {}).get(lk, {}).get('x', CAST[lk].pos(t)['x']) - q['x']
            o_ = CAST[lk]
            e = lambda n, r: r['y'] + (3.3 if n in GROWN else 1.95) * r['k']
            v = e(o_.who, {**o_.pos(t), **(place or {}).get(lk, {})}) - e(p.who, q)            # up to the tall ones, down to the small ones
            lk = (.078 * np.sign(c), .055 * np.sign(v) if abs(v) > .8 else 0)
    q['look'] = tuple(round(float(v), 3) for v in (lk or (0, 0)))
    q['turn'] = round(.55 * np.sign(q['look'][0]) * (abs(q['look'][0]) > .05), 2)
    if q['view'] == 'side':
        q['look'], q['turn'] = (0, q['look'][1]), 0
    if p.who == 'COOK' and q['m'] in ('talk', 'wide', 'yell', 'oh', 'ee', 'o'):    # his lips barely move
        q['m'] = 'small'
    q['cry'] = int(d * 8) % 9 if g('cry') else None
    q.update(arms=arms, tilt=tilt, lean=lean, hx=hx, nod=nod)
    return q


def lay(who, q, base=None):
    """The parts of one puppet, from the bottom up: (name, window, 2x3 matrix into the world). q['hold'] = (side -1/1, prop, turn with the arm 0/1, size)."""
    g = int(who in GROWN)
    hip, sh, shs, neck, up, ln = PIN[g]
    wn = WING if g else WIN
    v, f = q['view'], q['face'] if q['view'] == 'side' else 1
    M = aff(q['x'], q['y'] + q['lift'] * q['k'], q['rot'], q['k'])
    if base is not None:
        M = base @ M
    U = M @ aff(0, hip, q['lean']) @ aff(0, -hip)
    X = {} if g or not q.get('out') else dict(out=q['out'])
    sit = dict(sit=1) if q.get('sit') else {}
    lx = X if not g else {}
    o = [(part('legs', wn['legs'], who=who, view=v, face=f, step=q['step'], **sit, **lx), wn['legs'], M),
         (part('body', wn['body'], who=who, view=v, face=f, **X), wn['body'], U)]
    if q.get('nolegs'):
        o = o[1:]
    if sit and not g:
        o = o[::-1]                                             # legs towards us lie on top
    hold = q.get('hold')
    cover = q.get('cover') and v == 'front'
    for s, a in () if cover else ((1, q['arms'][0]),) if v == 'side' else ((-1, q['arms'][0]), (1, q['arms'][1])):
        a = float(np.clip(a, -45, 156))
        r = int(round(a / 10.0) * 10)
        x, y = (shs[0] * f, shs[1]) if v == 'side' else (sh[0] * s, sh[1])
        A_ = U @ aff(x, y, (a - r) * s * f)
        o.append((part('arm' + '-+'[s > 0], wn['arm'], who=who, view=v, face=f, ang=r, **X), wn['arm'], A_))
        if hold and (hold[0] == s or v == 'side') and v != 'back':
            H = U @ aff(x, y, a * s * f) @ aff(0, -ln - .02, 0 if hold[2] else -a * s * f)
            w = PROP.get(hold[1], (-.8, -.8, .8, .95))
            o.append((plate('prop', w, 300, alpha=1, what=hold[1]), w, H @ aff(0, 0, 0, (hold[3] if len(hold) > 3 else 1))))
    w = wn['hat' if who == 'PEPE' else 'head']
    H = {} if v == 'back' else dict(m=q['m'], emo=q['emo'], look=q['look'], blink=q['blink'], cry=q['cry'], turn=q['turn'] if v == 'front' else 0, seed=q['seed'] if q['m'] != 'shut' else 0)
    if v == 'front':
        H.update({c: 1 for c in ('beard', 'made') if q.get(c)})
    o.append((part('head', w, who=who, view=v, face=f, **H), w, U @ aff(q['hx'], neck, q['tilt']) @ aff(0, up + q['nod'])))
    if cover:                                                   # both hands flat on the eyes
        w = (-1.5, -1.3, 1.5, .7)
        o.append((plate('mitts', w, 300, alpha=1, who=who), w, U @ aff(q['hx'], neck, q['tilt']) @ aff(0, up + q['nod'])))
    return [('part', n, w_, [[round(float(e), 5) for e in r] for r in m[:2]]) for n, w_, m in o]


PROP = {}


def JS(i, t):
    return SH[i][min(len(SH[i]) - 1, max(0, int((t - A(i)) * 12 + .5)))]
