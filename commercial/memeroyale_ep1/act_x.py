"""The fast fights (second cut). Shots here are slotted into the film by `after` / `instead` (core.load). A blow every 2-4 frames, everything on ones,
the fight travels, both sides hit. Rules: a flurry (1-2 s), one held breath (6-10 frames), the heavy one. Poses are poses.FAST; every shot with HITS goes through the
posed review (memetrix3/fights/ep1_troll.py)."""
import math

import numpy as np

from core import Duel, P, Shot, ease, mix, shot, snap
from act_c import SUN, F, Ring, X, neon
import act_b as B

ROOF_LOW = dict(sun=(155, 32))
GRN, RED_ = ('8cff8a', '1f9a4c'), ('ff5a8a', '7a1a48')
SKY_G = [(0, '0c2a3a'), (.6, '1a7a5a'), (1, '9affa0')]


# ------------------------------------------------------------------ writing a flurry
def flurry(beats, path=lambda n: 0.0, z=lambda n: 0.0, y=lambda n: 0.0, start=None, end=None, hold=1, who='troll'):
    """beats: (frame, attacker 'p'|'t', attack pose, answer pose, limb or None, bone, offset, gap[, extras]). Every beat is a key pose for both, held `hold` frames; between
    beats the bodies snap over. Returns SHEET, HITS. `gap` = distance between the two; path = how the fight moves along x."""
    S = {'pepe': [], who: []}
    H = {}

    def add(n, pp, tp, g, ez, kp, kt):
        S['pepe'].append((n, pp, (path(n) - g / 2, y(n), z(n)), kp, ez))
        S[who].append((n, tp, (path(n) + g / 2, y(n), z(n)), kt, ez))
    if start:
        add(0, start[0], start[1], start[2], 'io', dict(face='angry'), {})
    for b in beats:
        n, a, ap, dp, limb, bone, off, g = b[:8]
        x = b[8] if len(b) > 8 else {}
        f = x.get('face', 'shout' if a == 'p' else 'hurt' if limb and 'block' not in dp else 'grit')
        pp, tp = (ap, dp) if a == 'p' else (dp, ap)
        kp, kt = dict(face=f, pitch=x.get('pp', 0)), dict(pitch=x.get('tp', 0))
        add(n, pp, tp, g, 'in_' if x.get('slow') else 'lin', kp, kt)
        if hold:
            add(n + hold + x.get('hold', 0), pp, tp, g + .03, 'lin', kp, kt)
        if limb:
            at, de = ('pepe', who) if a == 'p' else (who, 'pepe')
            H[n] = (at, limb, de, bone, off)
    if end:
        add(*end[:4], 'io', dict(face=end[4] if len(end) > 4 else 'angry'), {})
    return S, H


# marks on the body, for an attacker who stands at -x (sx=1) or +x (sx=-1)
def head(sx, s=0.0, up=.14):
    return ('Head', (-.13 * sx, s, up))


def chest(sx, s=0.0, up=0.0):
    return ('Spine2', (-.17 * sx, s, up))


def gut(sx, s=0.0, up=.04):
    return ('Spine', (-.18 * sx, s, up))


# ------------------------------------------------------------------ drawing a flurry
def trail(c, img, who_matte=None, ks=(1, 2, 3), tint='ff5a8a', a=.42):
    """After-images: the last drawings stay in the air for a moment, tinted, behind the live one."""
    E = X()
    live = c.chars[..., None]
    for k in ks[::-1]:
        if c.n - k < 0:
            continue
        _, rgb, al, m = c.load(c.S.hold(c.n - k))
        q = m[..., 0:1] * (1 - live) * a * (1 - (k - 1) / (len(ks) + 1))
        img = img * (1 - q) + (rgb * .40 + E.hexc(tint) * .60) * q
    return img


def blow(c, L, n0, x, y, size=1.0, col=('e8433f', 'ffc93c', 'ffffff'), seed=0, dirx=1.0, block=False):
    """What a fast blow leaves: star on the hit, ring, sparks along the strike. Small on purpose: there are ten a second (flash limit)."""
    E = X()
    k = c.n - n0
    if 0 <= k < 2 and not block:
        E.burst(L.c, x, y, (150, 118)[k] * size, n0 + seed, cols=col, n=9, rot=n0)
    if 0 <= k < 2 and block:
        F().star(L, x, y, (190, 120)[k] * size, 'fff6d8', 4, n0 * .7, .12)
    if 0 <= k < 5:
        E.ring(L.c, x, y, (36 + 46 * k) * size, 17 * size * (1 - k / 5), 'ffffff', .85, 1.0, n0)
    if 0 <= k < 7:
        g = np.random.default_rng(n0 + 5)
        for _ in range(7):
            t, v = g.normal(0, .75) + (0 if dirx > 0 else math.pi), g.uniform(.5, 1) * 330 * size
            a, b = snap((k + 1) / 7, 2) * v, snap(max(0, k - 1.5) / 7, 2) * v
            w = 7 * size * (1 - k / 7)
            p, q = (x + math.cos(t) * a, y + math.sin(t) * a), (x + math.cos(t) * b, y + math.sin(t) * b)
            nx, ny = -math.sin(t) * w, math.cos(t) * w
            L.c.drawPath(E.poly([p, (q[0] + nx, q[1] + ny), (q[0] - nx, q[1] - ny)]), E.fill('ffe9a0' if not block else 'fff6d8'))


def whip(c, img, n0, n1, ang=0.0, w=150):
    """Whip-pan blur on the frames next to a cut."""
    E = X()
    k = max(0, 1 - c.n / n0) if n0 and c.n < n0 else max(0, 1 - (c.N - 1 - c.n) / n1) if n1 and c.N - 1 - c.n < n1 else 0
    r = int(w * k)
    if r < 6:
        return img
    K = E.np.zeros((r, r), E.np.float32)
    dx, dy = math.cos(ang) * r / 2, math.sin(ang) * r / 2
    E.cv2.line(K, (int(r / 2 - dx), int(r / 2 - dy)), (int(r / 2 + dx), int(r / 2 + dy)), 1.0, 1)
    return E.cv2.filter2D(img.astype(E.np.float32), -1, K / K.sum(), borderType=E.cv2.BORDER_REFLECT)


def rush(c, img, ang, n=30, cols=('ffffff', 'ff9ab0'), a=.5, seed=None, thick=(2, 16)):
    """Speed lines on twos, behind the fighters."""
    E = X()
    L = E.Layer()
    E.streaks(L.c, c.seed if seed is None else seed, list(cols), n, ang, a=a, thick=thick)
    return E.over(img, L, c.chars)


class Fast(Duel):
    """Camera that runs with the fight, a few frames late (LAG), tilting into it."""
    AIR, KEEP = False, 1
    LAG = 2
    PATH = staticmethod(lambda n: 0.0)
    TINT, BG, ANG = 'ff5a8a', None, 0
    LINES = ('ffffff', 'ff9ab0')

    def view(s, n):
        """(offset of the camera from the fight, offset of the look point, lens, roll)"""
        u = n / max(1, s.n - 1)
        K = s.CAM
        a = b = K[0]
        for k in K:
            if k[0] <= u:
                a = b = k
            else:
                b = k
                break
        w = 0 if a is b else ease((u - a[0]) / (b[0] - a[0])) if len(b) < 6 else snap((u - a[0]) / (b[0] - a[0]), 2)
        return [mix(p, q, w) for p, q in zip(a[1:5], b[1:5])]

    def cam(s, n):
        o, l, lens, roll = s.view(n)
        x = s.PATH(max(0, n - s.LAG))
        kick = sum(math.exp(-(n - h) / 1.6) * (1 if s.HITS[h][0] == 'pepe' else -1) for h in s.HITS if 0 <= n - h < 6)      # every blow knocks the camera along the strike
        return dict(loc=(x + o[0] + .05 * kick, o[1], o[2]), look=(x + l[0] + .09 * kick, l[1], l[2]), lens=lens, roll=roll + .9 * kick)

    def ground(s, c):
        img = neon(c, c.base(), .3)
        return rush(c, img, s.ANG, 26, s.LINES, .45)

    def marks(s, c, L):
        for h, q in s.HITS.items():
            if 0 <= c.n - h < 7:
                try:
                    p = c.load(h)[0]['joints'][q[0]][q[1]][1 if 'Hand' in q[1] else 0] if c.n != h else c.j(q[0], q[1], 1 if 'Hand' in q[1] else 0)
                except Exception:
                    continue
                if c.cam.z(p) < .3:
                    continue
                x, y = c.cam(p)
                d = next(k[1] for k in s.SHEET[q[2]] if k[0] == h)
                green = q[0] == 'pepe'
                blow(c, L, h, x, y, min(1.5, c.cam.scale(p) / 420) * s.SIZE, ('1f9a4c', '8cff8a', 'ffffff') if green else ('a01850', 'ff5a8a', 'ffffff'), 1, 1 if green else -1, 'block' in d)

    SIZE = 1.0

    def words(s, c, L):
        pass

    def fx(s, c):
        E = X()
        img = trail(c, s.ground(c), tint=s.TINT)
        L = E.Layer()
        s.marks(c, L)
        s.words(c, L)
        img = E.over(img, L)
        c.shake(3 + 5 * max([0] + [math.exp(-(c.n - h) / 2.5) for h in s.HITS if c.n >= h]))
        return s.last(c, whip(c, c.finish(img), s.WH[0], s.WH[1], s.WH[2]))
    WH = (3, 3, 0.0)

    def last(s, c, img):
        return img


# ================================================================== the roof, first half: he cannot touch him
@shot
class c05(Fast):
    """Fifteen punches in two seconds, right across the roof. Hands behind his back."""
    bars, size, subj = 1.25, 'MS', 'both'
    look, instead = dict(sun=(150, 34)), None
    after = 'c04'
    N = [5 + 3 * i for i in range(14)] + [49]
    PATH = staticmethod(lambda n: -4.6 + 9.4 * ease(n / 58))
    CAM = [(0, (-.6, -3.9, .85), (.1, 0, 1.05), 28, -7), (.5, (.7, -3.0, .70), (.1, 0, 1.12), 25, 5), (1, (1.7, -3.3, 1.0), (0, 0, 1.12), 27, -4)]
    _a = ('jabL', 'jabR', 'bodyR_m', 'hookR', 'jabL', 'bodyR', 'jabR')
    _d = ('dodgeR', 'dodgeL', 'dodgeB', 'dodgeR', 'dodgeL', 'dodgeB', 'dodgeL')
    SHEET, HITS = flurry([(f, 'p', a, d, None, None, None, 1.02 + (.10 if d == 'dodgeB' else 0)) for f, a, d in zip(N, _a * 3, _d * 3)], PATH.__func__ if hasattr(PATH, '__func__') else PATH,
                         start=('hookwind_m', 'dodge0', 1.7), end=(55, 'hookR', 'dodge0', 1.35, 'shock'))

    def marks(s, c, L):
        E = X()
        for i, f in enumerate(s.N):
            q = c.n - f
            if 0 <= q < 3:
                side = 'Left' if s._a[i % 7] in ('jabL', 'bodyR_m') else 'Right'
                E.V.smear(c, L, 'pepe', side, 'fff3d8', '8cff8a', prev=max(0, f - 2), w=.09, back=1.3)
                x, y = c.px('pepe', side + 'Hand', 1)
                E.ring(L.c, x + 8, y, 95 + q * 60, 7 * (1 - q / 3), 'ffffff', .7, .9, i)

    def words(s, c, L):
        E = X()
        for i, f in enumerate(s.N[::3]):
            z = E.V.pop(c.n, f, 7)
            if z:
                E.big(L, 'スッ', (1560, 380, 1600, 330, 1540)[i % 5], (230, 200, 380, 330, 210)[i % 5], 120 * min(z, 1.3), 'fff3cf', out2='4a1238', rot=(-8, 7)[i % 2])


class Pov(Shot):
    """What it looks like from the other end: fists straight at the lens."""
    size, subj, light, rate = 'POV', 'pepe', 'red', 1
    set = 'roof'
    PUNCH, SL_, X0 = (), 1.34, -.86
    P1 = dict(face='shout')

    def cam(s, n):
        i = sum(n >= q for q in s.PUNCH)
        sg = 1 if i % 2 else -1
        k = snap((n - ([0] + list(s.PUNCH))[i]) / 2.5, 2)
        a = -sg * .11 + 2 * sg * .11 * k                       # he slips each one
        return dict(loc=(.12 + .010 * n, a, s.SL_ - .05 * k), look=(-1.2, a * .25, 1.20), lens=19, roll=sg * (-9 + 18 * k))

    def cast(s):
        import poses
        K = lambda q: poses.key('pepe', q)
        q = [(0, K('hookwind_m'))]
        for i, f in enumerate(s.PUNCH):
            q += [(f, K('povL' if i % 2 == 0 else 'povR'), 'lin'), (f + 1, K('povL' if i % 2 == 0 else 'povR'), 'lin')]
        return [P('pepe', lambda n: (s.X0 + .012 * n, 0, 0), 90, id=1, fist=True, face=s.P1['face'], keys=q)]

    def fx(s, c):
        E = X()
        img = trail(c, neon(c, c.base(), .3), ks=(1, 2), tint='8cff8a', a=.35)
        L = E.Layer()
        E.focus(L.c, 960, 500, c.seed, 'ffffff', 60, 620, 220, a=.55)
        img = E.over(img, L, c.chars)
        L = E.Layer()
        for i, f in enumerate(s.PUNCH):
            q = c.n - f
            if 0 <= q < 3:
                x, y = c.px('pepe', ('Left', 'Right')[i % 2] + 'Hand', 1)
                E.ring(L.c, x, y, 230 + q * 130, 40 * (1 - q / 3), 'ffffff', .9, 1.0, i)
        img = E.over(img, L, c.chars)
        c.shake(8)
        return whip(c, c.finish(img), 2, 2, .3)


@shot
class c5a(Pov):
    """Through the Troll's eyes."""
    bars, after = .5, 'c05'
    look = dict(sun=(110, 34))
    PUNCH = (3, 6, 9, 12, 15, 18)


@shot
class c5b(Fast):
    """He takes his hands out of his pockets."""
    bars, size, subj, after = .75, 'MS', 'both', 'c5a'
    look = ROOF_LOW
    PATH = staticmethod(lambda n: 2.6 - 4.6 * ease(n / 34))
    CAM = [(0, (.9, -3.0, .55), (0, 0, 1.1), 26, 6), (.55, (-.5, -2.8, .75), (0, 0, 1.12), 25, -6), (1, (-1.5, -2.7, 1.2), (0, 0, 1.12), 26, 7)]
    LAG = 1
    SHEET, HITS = flurry([(4, 'p', 'airR', 'blockH', 'RightHand', 'LeftForeArm', (-.06, .03, .12), .95), (7, 't', 'roundR', 'blockK', 'RightFoot', 'LeftForeArm', (.08, 0, .08), 1.05), (11, 'p', 'roundR', 'blockX', 'RightFoot', 'RightForeArm', (-.08, 0, .05), 1.05),
                          (14, 't', 'jabR', 'bob', None, None, None, 1.34), (17, 'p', 'bodyR', 'blockX', 'RightHand', 'RightForeArm', (-.07, 0, .02), .90), (20, 't', 'hookR', 'blockH', 'RightHand', 'LeftForeArm', (.07, 0, .10), .92),
                          (23, 'p', 'airL', 'blockH', 'LeftHand', 'RightForeArm', (-.05, -.03, .10), .90), (27, 'p', 'jabL', 'jabL', 'LeftHand', 'LeftHand', (-.14, 0, 0), 1.6, dict(hold=2))],
                         PATH.__func__ if hasattr(PATH, '__func__') else PATH, start=('guard', 'dodge0', 1.5), end=(32, 'guard', 'blockX', 2.4))

    def words(s, c, L):
        E = X()
        z = E.V.pop(c.n, 27, 9)
        if z:
            E.big(L, 'ガキィン！', 960, 220, 190 * min(z, 1.25), 'fff3cf', out2='e8433f', rot=-5)


# ================================================================== after the kick in the back: he comes off the wall
@shot
class c7a(Shot):
    """Feet on the wall, and back in."""
    bars, size, subj, set, light, rate, after = .75, 'WS', 'pepe', 'roof', 'red', 1, 'c07'
    look = dict(sun=(200, 30))
    GO = 13

    def cam(s, n):
        G = s.GO
        x, y, z = s.way(max(0, n - 1))
        if n < G + 2:                                          # low, the wall on the right, he comes in from the left
            u = snap(n / 8, 2)
            return dict(loc=(2.0 + .02 * n, .5, .55), look=(mix(x, 3.7, .55 + .25 * u), 4.2, 1.45), lens=mix(25, 31, u), roll=-9 + .3 * n)
        k = n - G - 2                                          # then ahead of him, running backwards, he fills up the frame
        q = ease(k / 14)
        return dict(loc=(x - mix(3.3, 2.35, q), y - mix(2.2, .85, q), mix(.8, .95, q)), look=(x - mix(.55, .8, q), y, z + mix(.30, .22, q)), lens=mix(25, 22, q), roll=mix(12, -10, q))
    PLANE = 3

    def way(s, n):
        G = s.GO
        if n < 6:
            u = n / 6
            return (mix(1.0, 4.48, u), 4.2, mix(1.9, 1.35, u))
        if n < G:
            return (4.48 + .06 * snap((n - 6) / 4), 4.2, 1.35 - .05 * snap((n - 6) / 4))
        k = n - G
        return (4.5 - .44 * k, 4.2 - .07 * k, 1.32 + .01 * k)

    def cast(s):
        import poses
        K = lambda q: poses.key('pepe', q)
        G = s.GO
        return [P('pepe', s.way, lambda n: 90 if n < 6 else 270, id=1, fist=True, face=lambda n: 'hurt' if n < 6 else 'grit' if n < G else 'shout', pitch=lambda n: mix(20, -20, n / 6) if n < 6 else mix(-86, -70, (n - 6) / 7) if n < G else mix(60, 78, min(1, (n - G) / 6)),
                  keys=[(0, K('backhit')), (5, K('fall')), (6, K('wall'), 'lin'), (G - 1, K('wall')), (G + 2, K('fly'), 'out'), (33, K('fly'))])]

    def fx(s, c):
        E, G = X(), s.GO
        img = c.base()
        if c.n > G:
            img = rush(c, trail(c, img, tint='8cff8a'), 4, 34, ('ffffff', 'b8ffb0'), .5)
        L = E.Layer()
        w = (4.9, 4.2, 1.3)
        x, y = c.cam(w)
        z = c.cam.scale(w) if c.cam.z(w) > .3 else 0
        for n0, k_ in ((6, .7), (G, 1.2)):
            k = c.n - n0
            if 0 <= k < 16 and z:
                E.ring(L.c, x, y, z * (.3 + .28 * k * k_), z * .10 * max(0, 1 - k / 9), 'ffffff', .9, 1.0, n0)
                E.V.debris(L, n0, x, y, k / 16, 16, z * 1.6 * k_, z * 1.3, z * .09, col=('c08aa8', '6a3a62'))
        if c.n >= 6 and z:                                     # the wall gives
            g = np.random.default_rng(4)
            r = z * (.55 if c.n < G else .95)
            for i in range(11):
                a = i / 11 * 6.283 + g.uniform(-.2, .2)
                p = [(x + math.cos(a + g.uniform(-.12, .12)) * r * q, y + math.sin(a + g.uniform(-.12, .12)) * r * q) for q in (0, .35, .7, 1)]
                for u, v in zip(p, p[1:]):
                    L.c.drawPath(E.poly([u, (v[0] + 3, v[1] + 3), v]), E.stroke('3a1a3a', 5))
        img = E.over(img, L, c.chars)
        L = E.Layer()
        q = E.V.pop(c.n, G, 14)
        if q:
            E.big(L, 'ダンッ！', 520, 260, 210 * min(q, 1.2), 'fff3cf', out2='1f9a4c', rot=-7)
        c.bump(6, 40, 8, 3), c.bump(G, -60, -10, 3)
        c.shake(4)
        return whip(c, c.finish(E.over(img, L)), 3, 4, 0)


CL = [(-5.2, 1.2), (3.6, 3.4), (-2.6, 5.4), (5.4, 4.6), (-.4, 2.4), (-5.8, 4.4), (2.4, 6.2), (-1.2, 4.2), (4.2, 2.0), (0, 5.0)]             # where they meet, over the roof


@shot
class c7b(Duel):
    """Too fast to see: only the places where they meet."""
    bars, size, subj, after = 1.0, 'EWS', 'both', 'c7a'
    look = dict(sun=(200, 28))
    AIR, KEEP, STEP = True, 1, 4
    _p = [('fist', 'jabR'), ('kickR', 'blockX'), ('airL', 'blockH'), ('blockX', 'kick'), ('airUp', 'blockX')]
    CAM = [(0, (-1.5, -13.5, 1.0), (0, 0, 3.0), 26, -5), (1, (1.8, -11.5, .9), (0, 0, 3.4), 26, 6)]
    PLANE = 13
    SHEET = dict(pepe=[(0, 'fist', (-9, 0, 2), dict(face='shout'))], troll=[(0, 'jabR', (9, 0, 2), {})])
    HITS = {}
    for _i, (_x, _z) in enumerate(CL):
        _n, (_a, _b) = 2 + 4 * _i, _p[_i % 5]
        SHEET['pepe'] += [(_n, _a, (_x - .5, 0, _z), dict(face='shout'), 'hold'), (_n + 2, _a, (_x - .56, 0, _z), dict(face='shout'), 'lin')]
        SHEET['troll'] += [(_n, _b, (_x + .5, 0, _z), {}, 'hold'), (_n + 2, _b, (_x + .56, 0, _z), {}, 'lin')]
        HITS[_n] = (('troll', 'RightFoot', 'pepe', 'RightForeArm', (.08, 0, .04)) if _b == 'kick' else
                    ('pepe', {'fist': 'RightHand', 'kickR': 'RightFoot', 'airL': 'LeftHand', 'airUp': 'RightHand'}[_a], 'troll', {'jabR': 'RightHand', 'blockX': 'RightForeArm', 'blockH': 'LeftForeArm', 'airDn': 'LeftHand'}[_b], (-.14 if _b in ('jabR', 'airDn') else -.07, 0, .03)))

    def cam(s, n):
        u = n / (s.n - 1)
        i = min(9, max(0, (n - 2) // s.STEP))
        a, b = CL[max(0, i - 1)], CL[i]
        k = snap((n - 2 - i * s.STEP + 1) / 4, 2)
        tx, tz = mix(a, b, k)
        return dict(loc=(-1.5 + 3.3 * u, -12.6 + 2.6 * u, .9), look=(tx * .42, 0, 2.2 + tz * .35), lens=26, roll=-5 + 11 * u + (tx * .5))

    def fx(s, c):
        E = X()
        i = (c.n - 2) // 4
        k = (c.n - 2) % 4
        up = c.n >= 2 and k < 3
        img = neon(c, c.base() if up else c.rgb * (1 - c.m[..., 0:1]) + (1 - c.a) * c.sky() + 0, .35)
        if not up:                                             # between two meetings they are only light
            q = E.cv2.dilate(c.m[..., 0], E.np.ones((5, 5), E.np.uint8))[..., None]
            img = img * (1 - q) + c.sky() * q
        L = E.Layer()
        P_ = [E.np.array(c.cam((x, 0, z + .9))) for x, z in CL]
        for j in range(max(0, i - 3), min(9, i + 1)):           # the way there: two ribbons, green and pink, crossing
            age = c.n - (2 + 4 * j) - 2
            if age < 0:
                continue
            a, b = P_[j], P_[j + 1]
            f = min(1, (age + 1) / 2)
            wd = 26 * max(0, 1 - age / 11)
            if wd > 1:
                for sg, (h, d) in ((1, GRN), (-1, RED_)):
                    E.V.swoosh(L, a, a + (b - a) * f, wd, sg * .16, h, 'ffffff', j)
        for j in range(max(0, i - 4), i + 1):
            age = c.n - (2 + 4 * j)
            x, y = P_[j]
            if age < 2:
                E.burst(L.c, x, y, (170, 120)[age], j, cols=('e8433f', 'ffc93c', 'ffffff'), n=10, rot=j)
            E.ring(L.c, x, y, 60 + 52 * age, 22 * max(0, 1 - age / 13), 'ffffff', .8, .92, j) if age < 13 else None
            E.sparks(L.c, x, y, j, min(1, age / 14), 9, 300, 'ffe0b0', 8) if age < 14 else None
        img = E.over(img, L, c.chars if up else None)
        L = E.Layer()
        for j in range(10):
            z = E.V.pop(c.n, 2 + 4 * j, 5)
            if z and j % 2 == 0:
                x, y = P_[j]
                E.big(L, ('ガッ', 'ドッ', 'ギンッ', 'バッ', 'ガガッ')[j // 2], x + (210 if x < 960 else -210), y - 90, 110 * min(z, 1.2), 'fff3cf', out2='e8433f', rot=(-9, 8)[j // 2 % 2])
        c.shake(5)
        return whip(c, c.finish(E.over(img, L)), 3, 3, .5)


@shot
class c7c(Fast):
    """Nose to nose. Everything they have. Then one low one."""
    bars, size, subj, after = 1.0, 'MS', 'both', 'c7b'
    look = ROOF_LOW
    HOT = 34
    SHEET, HITS = flurry([(3, 'p', 'airL', 'blockH', 'LeftHand', 'RightForeArm', (-.05, -.03, .10), .90), (6, 't', 'kneeR', 'blockX', 'RightLeg', 'RightForeArm', (.08, 0, .02), .62), (9, 'p', 'butt', 'hitF', 'Head', 'Spine2', (-.24, 0, -.02), .80), (12, 't', 'hookR', 'hitF', 'RightHand', *head(-1), .92),
                          (15, 'p', 'airL', 'hitF_m', 'LeftHand', *head(1), .92), (17, 'p', 'airR', 'hitF', 'RightHand', *head(1), .92), (20, 't', 'jabL', 'hitF_m', 'LeftHand', *head(-1, 0, .17), .95), (22, 't', 'jabR', 'hitF', 'RightHand', *head(-1, 0, .17), .95),
                          (25, 'p', 'roundR', 'blockX', 'RightFoot', 'RightForeArm', (-.08, 0, .05), 1.05), (28, 't', 'jabL', 'slipR', None, None, None, 1.45), (34, 't', 'bodyR', 'hitB', 'RightHand', *gut(-1), .86, dict(hold=5, slow=1, face='shock'))],
                         start=('jabR', 'blockH', 1.3), end=(43, 'airB', 'bodyR', 1.25, 'hurt'))

    def cam(s, n):
        u = n / (s.n - 1)
        a = math.radians(mix(200, 128, ease(u * 1.12)) if n < s.HOT else mix(200, 128, 1) - 6 * snap((n - s.HOT) / 8))
        r = mix(3.1, 2.5, ease(u))
        kick = sum(math.exp(-(n - h) / 1.6) * (1 if s.HITS[h][0] == 'pepe' else -1) for h in s.HITS if 0 <= n - h < 6)
        return dict(loc=(math.sin(a) * r, math.cos(a) * r, mix(1.5, .5, ease(u))), look=(.07 * kick, 0, mix(1.12, 1.0, u)), lens=26, roll=mix(-9, 9, ease(u)) + kick)

    def last(s, c, img):
        k = c.n - s.HOT
        if k in (0, 1):
            x, y = c.px('troll', 'RightHand', 1)
            return X().V.impact(c, x, y, hot='ffffff', seed=2)
        return img

    def words(s, c, L):
        E = X()
        z = E.V.pop(c.n, s.HOT + 2)
        if z:
            E.big(L, 'ドスッ', 460, 250, 230 * min(z, 1.2), 'fff3cf', out2='e8206a', rot=-9)


# ================================================================== five against one (instead of three single hits)
@shot
class c9a(Fast):
    """From the right, from behind, from everywhere. Eleven in under two seconds."""
    bars, size, subj, instead = 1.0, 'MS', 'both', 'c09'
    look = ROOF_LOW
    N = [3, 6, 9, 13, 16, 19, 23, 26, 29, 33, 38]
    _k = [('jabR', 'hitF', 'RightHand', head), ('roundR', 'backhit', 'RightFoot', chest), ('bodyR', 'hitB', 'RightHand', gut), ('jabL', 'hitF_m', 'LeftHand', head), ('heelR', 'hitB', 'RightFoot', gut)]
    SHEET = dict(pepe=[(0, 'guard', (0, 0, 0), dict(face='grit', h=90))], troll=[(0, 'jabL', (2.2, 0, 0), dict(h=270))])
    HITS = {}
    for _i, _f in enumerate(N):
        _a, _r, _l, _m = _k[_i % 5]
        _s = 1 if _i % 2 == 0 else -1                           # side the blow comes from (+x, -x)
        _big = _i == 10
        if _big:
            _a, _r, _l, _m = 'heelR', 'hitB', 'RightFoot', gut
        if _r == 'backhit':
            _s = -1
        _r2 = _r if _r == 'backhit' or _s > 0 else _r
        _h = 90 if _r == 'backhit' or _s > 0 else 270           # he turns to face the one who hits him, except the one in the back
        _b, _o = _m(-_s)
        SHEET['pepe'] += [(_f, _r2, (0, 0, .02 if _r == 'backhit' else 0), dict(face='hurt' if _i % 3 else 'shock', h=_h), 'hold' if SHEET['pepe'][-1][3]['h'] != _h else 'lin'), (_f + 1, _r2, (-_s * .06, 0, .02 if _r == 'backhit' else 0), dict(face='hurt', h=_h), 'lin')]
        SHEET['troll'] += [(max(SHEET['troll'][-1][0] + 1, _f - 2), 'jabL' if _a != 'jabR' else 'jabL', (_s * 1.75, 0, 0), dict(h=270 if _s > 0 else 90), 'hold'), (_f, _a, (_s * 1.0, 0, 0), dict(h=270 if _s > 0 else 90), 'lin')]
        HITS[_f] = ('troll', _l, 'pepe', _b, _o)
    SHEET['pepe'].append((43, 'airB', (-.35, 0, .10), dict(face='hurt', h=90), 'out2'))
    SHEET['troll'].append((43, 'heelR', (.95, 0, 0), dict(h=270), 'lin'))
    TINT = 'ff5a8a'

    def cast(s):
        import poses
        K = lambda q: poses.key('troll', q)
        o = [s.fighter('pepe', id=1), s.fighter('troll', id=2)]
        for i in range(4):                                     # the others wait their turn, laughing, and dart through
            a = 25 + 95 * i
            o.append(P('troll', lambda n, a=a, i=i: (math.sin(math.radians(a + n * 2.2)) * 2.7, abs(math.cos(math.radians(a + n * 2.2))) * 1.6 + 1.1, 0), lambda n, a=a: 180 + 30 * math.sin(n * .2 + a), name=f't{i}', id=10 + i, fist=True,
                       keys=[(0, K('laugh1')), (7, K('jabR')), (12, K('laugh2')), (20, K('laugh1')), (27, K('jabL')), (34, K('laugh2')), (43, K('laugh1'))]))
        return o

    def cam(s, n):
        i = sum(n >= q for q in (0, 13, 26)) - 1
        u = (n - (0, 13, 26)[i]) / 13
        L_, K_, l, r0, r1 = [((-1.0, -3.1, .6), (0, .1, 1.05), 26, 9, 3), ((1.3, -2.9, 1.7), (0, .1, .95), 25, -14, -6), ((-.3, -3.0, .5), (0, .1, .95), 25, 6, -8)][i]
        kick = sum(math.exp(-(n - h) / 1.6) * (-1 if s.track('troll', 'h', 270)(h) == 270 else 1) for h in s.HITS if 0 <= n - h < 6)
        return dict(loc=(L_[0] + .5 * u + .05 * kick, L_[1] + .25 * u, L_[2]), look=(K_[0] + .10 * kick, K_[1], K_[2]), lens=l, roll=mix(r0, r1, u) + kick)

    def last(s, c, img):
        k = c.n - s.N[-1]
        if k in (0, 1):
            x, y = c.px('troll', 'RightFoot')
            return X().V.impact(c, x, y, hot='ffffff', seed=3)
        return img

    def words(s, c, L):
        E = X()
        for i, f in enumerate(s.N[:-1:2]):
            z = E.V.pop(c.n, f, 6)
            if z:
                E.big(L, ('バキッ', 'ガッ', 'ドゴッ', 'バシッ', 'ドカッ')[i], (1540, 380, 1560, 360, 1500)[i], (240, 260, 330, 230, 300)[i], 150 * min(z, 1.25), 'fff3cf', out2='e8433f', rot=(9, -9)[i % 2])
        z = E.V.pop(c.n, 40)
        if z:
            E.big(L, 'ドガァッ', 1420, 860, 220 * min(z, 1.2), 'fff3cf', out2='e8206a', rot=-7)
