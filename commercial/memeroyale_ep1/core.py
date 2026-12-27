"""Episode core, plain python: the song grid, the shot registry, cameras (on ones), light set-ups, easing. Blender and the compositor both use it."""
import importlib
import json
import math
import os

import numpy as np
BPM = 130.06
BAR = 4 * 60 / BPM                                          # 1.8453 s
FPS = 24
OVER = 2048 / 1920                                          # plates carry a margin so the camera can move on ones between drawings
ACTS = __import__('os').environ.get('ACTS', 'act_a,act_op,act_b,act_c,act_d,act_e,act_f,act_g,act_x,act_v3,act_brawl,act_v4').split(',')                # ACTS=... : other shot files (tests)
SHOTS, ORDER, EXTRA = {}, [], []


def fr(bar):
    return int(round(bar * BAR * FPS))


def shot(cls):
    SHOTS[cls.__name__] = cls
    ORDER.append(cls.__name__)
    return cls


def plate(parent):
    """Extra plates for a shot (another light, another layer): same length as the parent, not in the cut."""
    def f(cls):
        cls.parent = parent
        EXTRA.append(cls.__name__)
        SHOTS[cls.__name__] = cls
        return cls
    return f


def stills(name, k):
    """k drawings spread over a shot, for contact sheets."""
    S = make(name)
    return sorted({S.hold(int((i + .5) / k * S.n)) for i in range(k)})


def place():
    """Shots with `after` or `instead` move to their place in the cut (act_x: the fast fights)."""
    for n in [q for q in ORDER if SHOTS[q].__dict__.get('after') or SHOTS[q].__dict__.get('instead')]:
        a, i = SHOTS[n].__dict__.get('after'), SHOTS[n].__dict__.get('instead')
        if (a or i) not in ORDER:
            continue
        ORDER.remove(n)
        k = ORDER.index(a or i)
        ORDER.insert(k + (1 if a else 0), n)
        if i:
            ORDER.remove(i)


def load():
    """Import every act that exists; give each shot its first bar and frames."""
    if not SHOTS:
        for a in ACTS:
            try:
                importlib.import_module(a)
            except ModuleNotFoundError as e:
                if e.name != a:
                    raise
        place()
    b = 0.0
    for n in ORDER:
        c = SHOTS[n]
        c.b0, c.f0 = b, fr(b)
        b += c.bars
        c.f1 = fr(b)
        c.n = c.f1 - c.f0
    for n in EXTRA:
        c, p = SHOTS[n], SHOTS[SHOTS[n].parent]
        c.bars, c.b0, c.f0, c.f1, c.n = p.bars, p.b0, p.f0, p.f1, p.n
    return b


def make(name):
    load()
    return SHOTS[name]()


# ------------------------------------------------------------------ cameras by cuts and by mounts
class Mount:
    """A camera fixed to something that moves: f(shot, n, k, J) -> dict(loc, look, lens, roll). J = joints of every actor in this drawing ('prop' = [grip, tip] of a
    weapon, name + ':R' = 3x3 of Head / Spine2 / hands). Solved in Blender and kept in the drawing's json, so the picture is never re-projected (rate 1)."""

    def __init__(s, f):
        s.f = f


def keys(K, u):
    """Value of a list of (u, loc, look, lens, roll[, ease]) at u."""
    a = b = K[0]
    for k in K:
        if k[0] <= u:
            a = b = k
        else:
            b = k
            break
    w = 0 if a is b else EASE[b[5] if len(b) > 5 else 'io']((u - a[0]) / (b[0] - a[0]))
    loc, look, lens, roll = (mix(x, y, w) for x, y in zip(a[1:5], b[1:5]))
    return dict(loc=loc, look=look, lens=lens, roll=roll)


def J_(J, who, bone, tail=0):
    return np.asarray(J[who][bone][tail], float)


# ------------------------------------------------------------------ easing
def ease(u):
    u = min(1, max(0, u))
    return u * u * (3 - 2 * u)


def snap(u, p=4):
    u = min(1, max(0, u))
    return 1 - (1 - u) ** p


def acc(u, p=3):
    return min(1, max(0, u)) ** p


EASE = dict(io=ease, out=snap, lin=lambda u: min(1, max(0, u)), in_=acc, out2=lambda u: snap(u, 2), hold=lambda u: 0.0 if u < 1 else 1.0)


def mix(a, b, w):
    if isinstance(a, (int, float)):
        return a + (b - a) * w
    return tuple(x + (y - x) * w for x, y in zip(a, b))


def lookat(loc, look, roll=0.0):
    """Camera-to-world rotation: x right, y up, looking down -z."""
    f = np.asarray(look, float) - np.asarray(loc, float)
    f /= np.linalg.norm(f) + 1e-9
    up = np.array([0, 0, 1.0]) if abs(f[2]) < .9995 else np.array([0, 1.0, 0])
    x = np.cross(f, up)
    x /= np.linalg.norm(x)
    y = np.cross(x, f)
    c, s = math.cos(math.radians(roll)), math.sin(math.radians(roll))
    return np.stack([x * c + y * s, -x * s + y * c, -f], 1)


def wob(n, amp, seed=0):
    """Hand-held drift, smooth on ones."""
    return amp * (math.sin(n * .11 + seed) + .6 * math.sin(n * .27 + seed * 2.3) + .3 * math.sin(n * .53 + seed * 4.1)) / 1.9


# ------------------------------------------------------------------ light set-ups: one colour logic a scene
#   sun (compass, elevation); shade: two shadow multipliers on characters; lit: key colour; rim (colour, screen angle, width)
#   sset: shadow multiplier on sets, stint: tint of sets, haze (colour, distance, max), look = baked facade set, sky
LIGHTS = dict(
    ramen=dict(sun=(18, 38), shade=('5f5f9e', '414280'), lit=(1.06, .95, .80), rim=('ffd08a', 55, 5), sset='4a4a86', stint=(.95, .82, .74), haze=('24386e', 60, .85), look='night', sky='night'),
    night=dict(sun=(200, 40), shade=('6c74b8', '464c90'), lit=(.86, .94, 1.08), rim=('9fe8ff', 60, 5), sset='5a64a4', stint=(.62, .70, .98), haze=('2b4a86', 130, .86), look='night', sky='night'),
    red=dict(sun=(205, 38), shade=('8a4a78', '5a2c60'), lit=(1.06, .92, .90), rim=('ff5a4a', 60, 6), sset='6a3a70', stint=(.92, .70, .78), haze=('b8303c', 130, .84), look='red', sky='red'),
    ash=dict(sun=(215, 30), shade=('5e5a80', '3e3a60'), lit=(.82, .80, .88), rim=('c86a70', 60, 4), sset='4a4468', stint=(.55, .50, .62), haze=('5a3848', 70, .9), look='dead', sky='ash'),
    void=dict(sun=(180, 10), shade=('2c5a5a', '163a40'), lit=(.80, 1.10, .86), rim=('7dffa0', 270, 5), sset='16242c', stint=(.3, .4, .4), haze=None, look='night', sky=None),
    hope=dict(sun=(200, 36), shade=('3f7a80', '285868'), lit=(.98, 1.05, .92), rim=('8dff9a', 90, 6), sset='3a5a70', stint=(.62, .78, .80), haze=('2a7a68', 130, .84), look='hope', sky='hope'),
    dawn=dict(sun=(120, 24), shade=('a89ad0', '7f74b4'), lit=(1.06, 1.0, .92), rim=('fff0c0', 40, 5), sset='a094cc', stint=(1.02, .98, .96), haze=('ffd2b8', 150, .8), look='dawn', sky='dawn'),
    moon=dict(sun=(240, 22), shade=('4a5078', '2a2e50'), lit=(1.0, 1.0, 1.04), rim=('dfe8ff', 150, 5), sset='2c3050', stint=(.86, .88, 1.0), haze=None, look='night', sky='space'),
    flat=dict(sun=(205, 40), shade=('8a86c8', '5e58a4'), lit=None, rim=('ffffff', 60, 5), sset='7f78b4', stint=None, haze=None, look='dawn', sky=None),
)


def P(uid, pos=(0, 0, 0), h=180, **k):
    """Actor spec. Any of pos h face aims turn hips pitch roll scale may be a function of the frame.
    clip/ph/sp: a game clip, its start frame and speed. keys: [(frame, dict(clip, ph, aims, turn, hips), ease)] key poses instead."""
    d = dict(uid=uid, name=uid, pos=pos, h=h, clip='idle', ph=0, sp=1.25, face=None, scale=1.0, id=None, aims=(), turn=None, hips=(0, 0, 0), pitch=0, roll=0,
             fist=False, shadow=None, keys=None, hide=None)
    assert not set(k) - set(d), k
    d.update(k)
    return d


class Shot:
    bars, size, subj = 1.0, 'MS', ''
    set, light = 'street', 'red'
    rate = 2                                                # frames a drawing is held: 1 action, 2 acting, 3-4 mood
    ink = 2.6
    look = {}                                               # overrides on the light
    setk = {}                                               # arguments for the set builder
    CAM = [(0, (0, -6, 1.5), (0, 0, 1), 35, 0)]             # (u 0..1, position, look point, lens, roll[, easing into this key])
    SETSHADOW = True                                          # False: the set lets the key light through (interiors)
    HAND = 0.0                                              # hand-held amount, metres
    LAG = 0
    CUTS = None                                             # [(first frame, camera)]: cuts inside the shot. camera: CAM keys over that piece, f(s, n, k, m) -> dict, a Mount, or None (the shot's own)

    def __init__(s):
        s.name = type(s).__name__
        if s.CUTS:
            own, hold = s.cam, s.hold
            s.cam = lambda n: s.cutcam(n, own)
            s.hold = lambda n: max(s.seg(n)[1], hold(n))

    def seg(s, n):
        """(which piece, its first frame, its last + 1) at frame n."""
        if not s.CUTS:
            return 0, 0, s.n
        i = max(j for j, c in enumerate(s.CUTS) if c[0] <= max(0, n))
        return i, s.CUTS[i][0], s.CUTS[i + 1][0] if i + 1 < len(s.CUTS) else s.n

    def mount(s, n):
        c = s.CUTS[s.seg(n)[0]][1] if s.CUTS else None
        return c.f if isinstance(c, Mount) else None

    def cutcam(s, n, own):
        i, a, b = s.seg(n)
        c = s.CUTS[i][1]
        if c is None:
            return own(n)
        if isinstance(c, Mount):
            return dict(loc=(0, -6, 1.5), look=(0, 0, 1), lens=35, roll=0)
        if callable(c):
            return c(s, n, n - a, b - a)
        q = keys(c, (n - a) / max(1, b - a - 1))
        if s.HAND:
            q['loc'] = tuple(v + wob(n, s.HAND * w, p) for v, w, p in zip(q['loc'], (1, 1, .7), (1, 5, 9)))
        return q

    @property
    def lt(s):
        return {**LIGHTS[s.light], **s.look}

    def hold(s, n):
        r = s.rate(n) if callable(s.rate) else s.rate
        return n // r * r

    def cast(s):
        return []

    def prep(s, E):
        """Extra geometry, in Blender."""

    def move(s, E, n):
        """Extra animation, in Blender, after the actors are posed."""

    def cam(s, n):
        u = n / max(1, s.n - 1)
        K = s.CAM
        a = b = K[0]
        for k in K:
            if k[0] <= u:
                a = b = k
            else:
                b = k
                break
        w = 0 if a is b else EASE[b[5] if len(b) > 5 else 'io']((u - a[0]) / (b[0] - a[0]))
        loc, look, lens, roll = (mix(x, y, w) for x, y in zip(a[1:5], b[1:5]))
        if s.HAND:
            loc = (loc[0] + wob(n, s.HAND, 1), loc[1] + wob(n, s.HAND, 5), loc[2] + wob(n, s.HAND * .7, 9))
            look = (look[0] + wob(n, s.HAND * .8, 3), look[1], look[2] + wob(n, s.HAND * .6, 7))
        return dict(loc=loc, look=look, lens=lens, roll=roll)

    def fx(s, c):
        return c.finish(c.base())


# ------------------------------------------------------------------ hand-posed fights, with in-betweens
_nud = None


def nudge(k, who):
    """Positions settled by the fight review (memetrix3/fights/ep1_troll.py)."""
    global _nud
    if _nud is None:
        p = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'duel_nudges.json')
        _nud = json.load(open(p)) if os.path.exists(p) else {}
    return _nud.get(k, {}).get(who, (0, 0, 0))


class Duel(Shot):
    """SHEET = {fighter: [(frame, pose, (x, y, z), dict(pitch, h, face, roll), ease into this key)]}, along the x axis. HITS = {frame: (attacker, limb, struck, bone, offset)}."""
    set, light, rate = 'roof', 'red', 1
    SHEET, HITS = {}, {}
    H0 = dict(pepe=90, troll=270, giga=270)

    def track(s, who, f, d):
        """Value of a field at a frame, eased like the pose."""
        K = s.SHEET[who]

        def at(k):
            if f == 'pos':
                return tuple(a + b for a, b in zip(k[2], nudge(f'{s.name}:{k[0]}', who)))
            return (k[3] if len(k) > 3 else {}).get(f, d)

        def g(n):
            a = b = K[0]
            for k in K:
                if k[0] <= n:
                    a = b = k
                else:
                    b = k
                    break
            if a is b or f == 'face':
                return at(a)
            return mix(at(a), at(b), EASE[b[4] if len(b) > 4 else 'io']((n - a[0]) / (b[0] - a[0])))
        return g

    def fighter(s, who, name=None, **k):
        import poses
        t = lambda f, d: s.track(who, f, d)
        q = dict(name=name or who, keys=[(a[0], poses.key(who, a[1]), a[4] if len(a) > 4 else 'io') for a in s.SHEET[who]], fist=True, pitch=t('pitch', 0), roll=t('roll', 0), face=t('face', 'angry') if who == 'pepe' else None)
        q.update(k)
        return P(who, t('pos', 0), t('h', s.H0[who]), **q)

    def cast(s):
        return [s.fighter(w) for w in s.SHEET]
