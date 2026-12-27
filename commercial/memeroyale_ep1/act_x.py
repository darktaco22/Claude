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
        if c.n - k < c.S.seg(c.n)[1]:                            # nothing from before a cut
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
        E.focus(L.c, 960, 500, c.seed // 2, 'ffffff', 60, 620, 220, a=.32)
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
        i = min(9, (c.n - 2) // 4)
        k = c.n - 2 - 4 * i if c.n >= 2 else (c.n - 2) % 4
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


# ================================================================== the roof, second half: after the uppercut he goes up after him
AIRSET = dict(dz=-60)


def upwind(c, cols=SKY_G, line=('ffffff', '9affb0', '1a5a4a'), ang=84, n=70):
    """Behind the fighters: the painted speed ground of the uppercut, rushing down past them."""
    return c.behind(None, X().V.speedbg(c, cols, list(line), ang, n))


class _air(Fast):
    set, AIR, light = None, True, 'red'
    look = dict(sun=(160, 30), rim=('8dff9a', 90, 8))


@shot
class cga(Shot):
    """He goes up after him."""
    bars, size, subj, set, setk, light, rate, after = .5, 'WS', 'pepe', 'roof', {}, 'red', 1, 'c16'
    look = dict(sun=(160, 30), rim=('8dff9a', 90, 8))

    def z(s, n):
        return .1 if n < 4 else .1 + .55 * (n - 4) + .035 * (n - 4) ** 2

    def cam(s, n):
        u = n / 21
        return dict(loc=(.8 + .7 * u, -1.75, .45 + max(0, s.z(max(0, n - 1)) - .1) * .97), look=(0, 0, s.z(n) + mix(1.05, 1.35, snap(u))), lens=20, roll=mix(-10, 16, ease(u)))

    def cast(s):
        import poses
        K = lambda q: poses.key('pepe', q)
        return [P('pepe', lambda n: (0, 0, s.z(n) if n >= 4 else 0), lambda n: 200 - 5 * n, id=1, fist=True, face=lambda n: 'angry' if n < 4 else 'shout', pitch=lambda n: 0 if n < 4 else -14,
                  keys=[(0, K('crouch')), (3, K('crouch')), (5, K('fly'), 'lin'), (22, K('fly'))])]

    def fx(s, c):
        E = X()
        k = c.n - 4
        img = c.base()
        if k > 1:
            img = trail(c, rush(c, img, 88, 40, ('ffffff', '9affb0'), .55), tint='8cff8a')
        L = E.Layer()
        if k >= 0:
            x, y = c.cam((0, 0, 0))
            hx, hy = c.px('pepe', 'Hips')
            y = min(y, 1500)
            E.V.swoosh(L, (hx - 40 - 6 * k, 1200), (hx, hy + 60), 150 * max(.25, 1 - k / 18), .05, '8cff8a', 'f0ffe0', c.seed)
            E.ring(L.c, x, y, 200 + 140 * k, 44 * max(0, 1 - k / 10), 'f0ffe0', 1, .30)
            E.V.debris(L, 6, x, y, min(1, k / 16), 18, 900, 900, 34, col=('c08aa8', '6a3a62'))
        img = E.over(img, L, c.chars)
        L = E.Layer()
        z = E.V.pop(c.n, 5)
        if z:
            E.big(L, 'ドンッ！', 480, 300, 230 * min(z, 1.25), 'fff3cf', out2='1f9a4c', rot=-8)
        c.bump(4, 0, 60, 4)
        c.shake(6)
        return whip(c, c.finish(E.over(img, L)), 0, 4, math.pi / 2)


@shot
class cgb(_air):
    """Ora. Thirty blows in under three seconds, going up the whole time."""
    bars, size, subj, after = 1.5, 'MS', 'both', 'cga'
    N = [4 + 2 * i for i in range(28)]
    PATH = staticmethod(lambda n: 0.0)
    CAM = [(0, (.6, -3.4, -.2), (.05, 0, 1.05), 27, -12), (.28, (.1, -2.8, .3), (.10, 0, 1.12), 25, -4), (.60, (1.3, -2.5, .9), (.05, 0, 1.12), 25, 9), (1, (-.7, -2.4, 1.0), (.10, 0, 1.12), 24, 14)]
    _a = ('airR', 'airL', 'airUp', 'airL', 'airR', 'airL')
    _d = ('airF', 'airF_m', 'airH', 'airB', 'airF', 'airF_m')
    _t = (head, head, head, gut, head, head)
    SHEET, HITS = flurry([(f, 'p', a, d, 'RightHand' if a in ('airR', 'airUp') else 'LeftHand', *t(1), .95) for f, a, d, t in zip(N, _a * 5, _d * 5, _t * 5)],
                         z=lambda n: .18 * math.sin(n * .21), start=('fly', 'airF', 2.4), end=(65, 'airWind', 'airH', 1.7, 'shout'), hold=0)
    TINT, ANG, LINES, SIZE = '8cff8a', 84, ('ffffff', '9affb0'), .8

    def ground(s, c):
        E = X()
        return upwind(c, SKY_G if (c.n // 22) % 2 == 0 else [(0, '3a0c3a'), (.6, 'b02a5a'), (1, 'ffb07a')], ang=84 if (c.n // 22) % 2 == 0 else 70)

    def fx(s, c):
        E = X()
        img = trail(c, s.ground(c), ks=(1, 2, 3, 4), tint=s.TINT, a=.5)
        L = E.Layer()
        if 4 <= c.n < 60:                                      # the fists that are too quick to draw: a fan of drawn ones between the two
            g = np.random.default_rng(c.n)
            a, b = np.array(c.px('pepe', 'Spine2')), np.array(c.px('troll', 'Spine2'))
            z = c.cam.scale(c.j('troll', 'Spine2'))
            for i in range(8):
                p = b + (g.uniform(-.38, -.02) * z, g.uniform(-.42, .34) * z)
                q = a * .7 + p * .3 + (0, g.uniform(-.1, .2) * z)
                r = g.uniform(.055, .095) * z
                E.V.swoosh(L, tuple(q), tuple(p), r * .95, g.uniform(-.08, .08), '3f8f3a', '9be87a', c.seed + i)
                E.V.fist(L, p[0], p[1], r * 1.12, g)
        img = E.over(img, L)
        L = E.Layer()
        s.marks(c, L)
        for i in range(0, 28, 4):
            z = E.V.pop(c.n, s.N[i], 7)
            if z:
                E.big(L, ('オラ', 'ドド', 'ララ', 'ドガ', 'オラ', 'ララ', 'オラァ')[i // 4], (330, 1580, 420, 1540, 300, 1600, 960)[i // 4], (250, 300, 820, 840, 330, 260, 900)[i // 4], 190 * min(z, 1.25), 'fff3cf', out2='1f9a4c', rot=(-10, 9)[i // 4 % 2])
        c.shake(9)
        return whip(c, c.finish(E.over(img, L)), 3, 0, math.pi / 2)


@shot
class cgc(Shot):
    """From the street: something is happening up there."""
    bars, size, subj, light, rate, after = .5, 'EWS', 'sky', 'red', 1, 'cgb'
    CAM = [(0, (2.2, -9, .5), (.2, 6, 5.2), 22, 6), (1, (2.0, -8.4, .5), (.2, 6, 5.5), 22, 3, 'lin')]
    PLANE = 40

    def cast(s):
        return [P(u, (x, y, 0), h, clip='idle', ph=i * 8, turn={'Head': (-34, 0, 0)}) for i, (u, x, y, h) in enumerate((('chillguy', -1.5, -3.6, 12), ('bonk', .1, -2.6, -4), ('popcat', 1.4, -3.2, -14)))]

    def fx(s, c):
        E = X()
        img = c.base()
        bg = 1 - c.chars
        g = np.random.default_rng(6)
        L = E.Layer()
        for i in range(8):
            k = c.n - i * 3 + 2
            if k < 0:
                continue
            x, y = 960 + 330 * math.sin(i * 2.3), 330 - 24 * i + 90 * math.cos(i * 1.7)
            if k < 3:
                F().star(L, x, y, (210, 150, 90)[k], 'fff6d8', 6, i, .16)
            if k < 16:
                E.ring(L.c, x, y, 50 + 62 * k, 26 * (1 - k / 16), 'fff0e0', .85, .62, i)
                E.sparks(L.c, x, y, i, min(1, k / 14), 10, 280, 'ffe0b0', 9)
            if k >= 3 and i < 7:
                x2, y2 = 960 + 330 * math.sin((i + 1) * 2.3), 330 - 24 * (i + 1) + 90 * math.cos((i + 1) * 1.7)
                w = 16 * max(0, 1 - (k - 3) / 9)
                if w > 1:
                    E.V.swoosh(L, (x, y), (x2, y2), w, .18, '8cff8a', 'ffffff', i)
                    E.V.swoosh(L, (x, y), (x2, y2), w, -.18, 'ff5a8a', 'ffffff', i)
        img = E.over(img, L, c.m.max(axis=2))
        L = E.Layer()
        for i in range(3):
            z = E.V.pop(c.n, 2 + 7 * i, 7)
            if z:
                E.big(L, 'ドン', (430, 1500, 560)[i], (300, 250, 470)[i], 150 * min(z, 1.2), 'fff3cf', out2='e8433f', rot=(-7, 6)[i % 2])
        c.shake(5)
        return c.finish(c.motes(E.over(img, L), 'ember', 30, 3))


@shot
class cgd(Shot):
    """The last one gets a moment."""
    bars, size, subj, set, light, rate, after = .5, 'CU', 'pepe', None, 'red', 1, 'cgc'
    look = dict(sun=(120, 24), rim=('8dff9a', 70, 12))
    CAM = [(0, (1.15, -.95, 1.12), (.05, .02, 1.34), 30, 10), (1, (.92, -.72, 1.16), (.02, .02, 1.36), 30, 3, 'out2')]

    def cast(s):
        import poses
        K = poses.key('pepe', 'airWind')
        return [P('pepe', (0, 0, 0), 90, id=1, fist=True, face=lambda n: 'angry' if n < 10 else 'shout', keys=[(0, K), (22, K)])]

    def fx(s, c):
        E = X()
        x, y = (np.array(c.px('pepe', 'RightHand')) * .6 + np.array(c.px('pepe', 'RightHand', 1)) * .4)
        img = upwind(c, [(0, '0a1a2a'), (.7, '14604a'), (1, '5ae08a')], ang=20, n=40)
        L = E.Layer()
        E.focus(L.c, x, y, c.seed, 'caffc0', 60, 700, 130, a=.7)
        img = E.over(img, L, c.chars)
        k = c.u
        img = c.glow(img, (x, y), 220 + 260 * k, '5cff8a', .75, False)
        L = E.Layer()
        for i in range(4):                                     # it draws the light in
            r = 620 * (1 - ((c.n * 1.6 + i * 6) % 24) / 24)
            E.ring(L.c, x, y, 60 + r, 10, 'caffc0', .6 * (1 - r / 620), 1.0, i)
        for i in range(3):
            t = c.seed * 1.7 + i * 2.1
            E.X.bolt(L.c, (x, y), (x + math.cos(t) * 330, y + math.sin(t) * 260), c.seed + i, 9, 'b8ffb0')
        c.shake(3 + 8 * k)
        return c.finish(E.over(img, L))


@shot
class cge(_air):
    """Through the clouds with it."""
    bars, size, subj, after = 1.0, 'MS', 'both', 'cgd'
    HIT = 7
    SHEET = dict(pepe=[(0, 'airWind', (-1.6, 0, 0), dict(face='shout')), (5, 'airWind', (-1.05, 0, 0), dict(face='shout'), 'lin'), (7, 'airR', (-.48, 0, 0), dict(face='shout'), 'lin'), (20, 'airR', (-.42, 0, 0), dict(face='shout'), 'lin'), (43, 'airR', (-.10, 0, 0), dict(face='shout'), 'out2')],
                 troll=[(0, 'airH', (.55, 0, 0), {}), (5, 'airH', (.50, 0, 0), {}, 'lin'), (7, 'airF', (.47, 0, 0), {}, 'lin'), (20, 'airF', (.53, 0, 0), {}, 'lin'), (30, 'airB', (13, 3, 1.5), {}, 'in_'), (43, 'airB', (30, 9, 3), {}, 'lin')])
    HITS = {7: ('pepe', 'RightHand', 'troll', *head(1))}
    KEEP = 2
    CAM = [(0, (.3, -3.4, .4), (-.3, 0, 1.0), 26, -8), (.14, (.2, -2.6, .7), (.05, 0, 1.15), 27, -8), (.46, (-.1, -2.2, .75), (.05, 0, 1.18), 27, 4, 'lin'), (.60, (-1.9, -2.5, 1.0), (1.4, .3, 1.15), 22, 12, 'lin'), (1, (-2.2, -2.7, 1.1), (1.4, .3, 1.2), 22, 9, 'lin')]
    TINT = '8cff8a'

    def fx(s, c):
        E = X()
        k = c.n - s.HIT
        x, y = c.px('pepe', 'RightHand', 1)
        if 0 <= k < 4:
            return E.V.impact(c, x, y, hot='ffffff' if k < 2 else '8cff8a', seed=0)
        img = upwind(c, ang=4 if k > 0 else 40, n=80)
        L = E.Layer()
        img = trail(c, img, tint=s.TINT)
        if k > 0:
            hx, hy = c.cam((.35, 0, 1.45))
            if k < 16:
                E.burst(L.c, hx, hy, 210 + 7 * k, 5, cols=('1f9a4c', '8cff8a', 'ffffff'), n=13)
            for i in range(4):
                q = k - 4 - i * 4
                if q > 0:
                    E.ring(L.c, hx + i * 40, hy, 130 + 66 * q, 40 * max(0, 1 - q / 15), 'ffffff', .9, 1.7, i)
            E.sparks(L.c, hx, hy, 2, min(1, k / 26), 28, 1000, 'd8ffb0', 15, 40)
            if k > 14:                                         # and he is gone
                tx, ty = c.px('troll', 'Hips')
                E.V.swoosh(L, (hx, hy), (tx, ty), 120 * max(.15, 1 - (k - 14) / 18), -.04, 'd8ffc8', 'ffffff', c.seed)
            img = E.over(img, L, c.chars)
        else:
            img = c.glow(img, (x, y), 260, '5cff8a', .8, False)
        L = E.Layer()
        z = E.V.pop(c.n, s.HIT + 5, 20)
        if z:
            E.big(L, 'ドッゴォォォン！', 980, 900, 200 * min(z, 1.25), 'fff3cf', out2='1f9a4c', rot=-4)
        c.shake(20 * math.exp(-max(0, k) / 9) if k >= 0 else 3)
        return c.finish(E.over(img, L))


# ================================================================== the street: the memes fight back
def gone(n0, x, y, h, v, spin=26, z=.42, g=.02):
    """Where a Paper Hand is after being hit at frame n0: (position function, pitch function)."""
    return (lambda n: (x + v[0] * max(0, n - n0), y + v[1] * max(0, n - n0), max(0, z * max(0, n - n0 - 1) - g * max(0, n - n0) ** 2) if n - n0 < z / g else 0)), (lambda n: -spin * max(0, n - n0 - 1))


@shot
class bfa(Shot):
    """One take, down the whole street, at a run. Something lands every five frames."""
    bars, size, subj, rate, after = 1.25, 'WS', 'team', 1, 'b15'
    look = dict(sun=(300, 36))
    setk = dict(cars=False)
    PLANE = 4
    #      who        y    hit  clip or pose          phases before / at the blow
    ROW = [('pepe', -7.0, 4, 'jabR', 0), ('bonk', -5.2, 10, 'attack1', 17), ('swordcat', -3.4, 16, 'attack2', 14), ('popcat', -1.8, 21, 'attack1', 8), ('pepe', -.2, 27, 'roundR', 0), ('thisisfine', 1.5, 33, 'attack1', 12), ('chillguy', 3.2, 38, 'attack1', 12),
           ('bonk', 4.8, 43, 'attack1', 17), ('pepe', 6.6, 49, 'airR', 0)]

    def cam(s, n):
        y = -8.0 + .275 * n
        return dict(loc=(-3.3 + .25 * math.sin(n * .16), y, .75 + .25 * math.sin(n * .11)), look=(.2, y + 1.1, 1.05), lens=21, roll=9 * math.sin(n * .17))

    def cast(s):
        import poses
        o, K = [], lambda q: poses.key('pepe', q)
        R = [r for r in s.ROW if r[0] == 'pepe']
        ks, ps = [], []
        for i, (_, y, t, q, _p) in enumerate(R):                # Pepe runs through all of it, faster than the camera
            ks += [(max(0, t - 4), K('airWind' if q == 'airR' else 'hookwind_m' if q == 'jabR' else 'guard'), 'lin'), (t, K(q), 'lin'), (t + 5, K(q), 'lin')]
            ps += [(t - 1, y), (t + 6, y + .25)]
        ks.sort(key=lambda k: k[0])

        def py(n):
            if n <= ps[0][0]:
                return ps[0][1] - .5 * (ps[0][0] - n)
            for a, b in zip(ps, ps[1:]):
                if a[0] <= n <= b[0]:
                    return mix(a[1], b[1], (n - a[0]) / max(1, b[0] - a[0]))
            return ps[-1][1]
        o.append(P('pepe', lambda n: (0, py(n), 0 if n < 44 else .25), 20, id=1, fist=True, face='shout', keys=ks))
        for i, (u, y, t, q, p) in enumerate(s.ROW):
            sx = 1 if i % 2 else -1
            hd = 20 if u == 'pepe' else 0
            if u != 'pepe':
                o.append(P(u, (.1, y, 0), hd, name=u + str(i), keys=[(0, dict(clip=q, ph=max(0, p - 9))), (max(0, t - 5), dict(clip=q, ph=p - 7)), (t, dict(clip=q, ph=p), 'in_'), (t + 6, dict(clip=q, ph=p + 2), 'out2'), (55, dict(clip=q, ph=p + 3))]))
            a = math.radians(hd)
            d = 1.02 if u == 'pepe' else 1.25
            x0, y0 = math.sin(a) * d + (0 if u == 'pepe' else .1), y + math.cos(a) * d
            f, pt = gone(t, x0, y0, 0, (.10 + .16 * (i % 3), .40 if i % 2 else .55), z=.36 + .06 * (i % 3))
            o.append(B.ph(f'w{i}', f, 180 + hd, clip='hit', ph=lambda n, t=t: min(8, max(0, n - t) * 2), aims=B.REACH if i % 2 else (), pitch=pt))
        for i in range(5):                                     # and more of them behind, still coming
            o.append(B.ph(f'v{i}', (lambda n, i=i: (3.2 + .5 * (i % 2), -6 + 3.4 * i - .05 * n, 0)), 215, clip='run', ph=i * 5, aims=B.REACH))
        return o

    def fx(s, c):
        E = X()
        img = trail(c, B.eyes(c, c.base()), ks=(1, 2), tint='ffb07a', a=.3)
        img = rush(c, img, 2, 26, ('ffffff', 'ffb0a0'), .45)
        L = E.Layer()
        for i, (u, y, t, q, p) in enumerate(s.ROW):
            k = c.n - t
            if 0 <= k < 7:
                hd = math.radians(20 if u == 'pepe' else 0)
                P_ = (math.sin(hd) * .95 + .1, y + math.cos(hd) * .95, (1.25, 1.35, 1.1, 1.2, 1.1)[i % 5])
                if c.cam.z(P_) < .5:
                    continue
                x_, y_ = c.cam(P_)
                blow(c, L, t, x_, y_, 1.25, {'pepe': ('1f9a4c', '8cff8a', 'ffffff'), 'bonk': ('e8433f', 'ffd23a', 'ffffff'), 'popcat': ('e87a2a', 'fff0a0', 'ffffff')}.get(u, ('e8433f', 'ffc93c', 'ffffff')), i)
                if u == 'swordcat':
                    F().cut(L, (x_ - 420, y_ + 260), (x_ + 520, y_ - 330), 20 * (1 - k / 7), 1, 'ffffff', 'ff3a50')
                if u == 'popcat':
                    for j in range(3):
                        E.ring(L.c, x_, y_, 90 + 75 * (k + j), 24 * (1 - k / 7), 'ffffff', .8, 1.0, j)
                if u == 'thisisfine':
                    for j in range(3):
                        E.V.swoosh(L, (x_ - 160, y_ + 120), (x_ + 170, y_ - 120 + 70 * j), 60 * (1 - k / 7), .3 - .2 * j, 'ff8a2a', 'fff0a0', j + c.seed)
        img = E.over(img, L)
        L = E.Layer()
        T = ['バキッ', 'BONK!', '斬', 'POP!', 'ドガッ', 'ゴォッ', 'ポン', 'BONK!', 'ドゴォッ']
        for i, r in enumerate(s.ROW):
            z = E.V.pop(c.n, r[2], 6)
            if z:
                E.big(L, T[i], (1420, 520)[i % 2], (240, 300, 200)[i % 3], 170 * min(z, 1.25), 'ffe23a' if T[i][0] in 'BP' else 'fff3cf', out2='e8433f', rot=(8, -8)[i % 2], **({'face': 'en'} if T[i][0] in 'BP' else {}))
            c.bump(r[2], (-24, 20)[i % 2], -14, 2)
        c.shake(5)
        return whip(c, c.finish(c.motes(E.over(img, L), 'ember', 40, 3, None, 2)), 3, 3)


@shot
class bfb(Fast):
    """Pepe in the middle of them: left, right, left."""
    bars, size, subj, after, set = .75, 'MS', 'pepe', 'bfa', 'street'
    look = dict(sun=(200, 34))
    setk = dict(cars=False)
    H0 = dict(pepe=90, wojak=270)
    N = [3, 6, 9, 12, 15, 18, 21, 25]
    _k = [('jabR', 'hitF', 'RightHand', head), ('roundR', 'hitB', 'RightFoot', gut), ('hookR', 'hitF', 'RightHand', head), ('bodyR', 'hitB', 'RightHand', gut), ('airR', 'hitF', 'RightHand', head), ('jabL', 'hitF_m', 'LeftHand', head), ('roundR', 'hitB', 'RightFoot', gut), ('heelR', 'hitF', 'RightFoot', head)]
    SHEET = dict(pepe=[(0, 'guard', (0, 0, 0), dict(face='angry', h=90))], wojak=[(0, 'reach', (1.5, 0, 0), dict(h=270))])
    HITS = {}
    for _i, _f in enumerate(N):
        _a, _r, _l, _m = _k[_i]
        _s = 1 if _i % 2 == 0 else -1
        _b, _o = _m(_s)
        SHEET['pepe'] += [(_f, _a, (0, 0, 0), dict(face='shout', h=90 if _s > 0 else 270), 'hold'), (_f + 1, _a, (_s * .05, 0, 0), dict(face='shout', h=90 if _s > 0 else 270), 'lin')]
        SHEET['wojak'] += [(_f, _r, (_s * .98, 0, 0), dict(h=270 if _s > 0 else 90), 'hold'), (_f + 1, _r, (_s * 1.05, 0, 0), dict(h=270 if _s > 0 else 90), 'lin')]
        HITS[_f] = ('pepe', _l, 'wojak', _b, _o)
    SHEET['pepe'].append((32, 'heelR', (-.05, 0, 0), dict(face='shout', h=270), 'lin'))
    SHEET['wojak'].append((32, 'airB', (-4.5, 0, 2.0), dict(h=90), 'lin'))
    CAM = [(0, (.4, -3.4, .55), (0, 0, 1.05), 24, -8), (.5, (-.4, -2.9, .7), (0, 0, 1.08), 24, 8), (1, (.5, -2.9, .5), (-.2, 0, 1.1), 24, -9)]
    TINT, LINES = 'ffb07a', ('ffffff', 'ffb0a0')

    def cast(s):
        o = [s.fighter('pepe', id=1), s.fighter('wojak', id=2, fist=False, shadow='ff2030')]
        for i, f in enumerate(s.N[:-1]):                       # the ones already hit are on their way out
            sx = 1 if i % 2 == 0 else -1
            t0 = f + 2
            o.append(B.ph(f'w{i}', (lambda n, sx=sx, t0=t0, i=i: (sx * (1.25 + .42 * max(0, n - t0)), .35 * (i % 3) + .05 * max(0, n - t0), .30 * max(0, n - t0))), 270 if sx > 0 else 90, clip='hit', ph=6, pitch=lambda n, t0=t0: -30 * max(0, n - t0), hide=lambda n, t0=t0: n < t0 or n > t0 + 12))
        for i in range(6):
            a = 40 + 40 * i
            o.append(B.ph(f'v{i}', (lambda n, a=a: (math.sin(math.radians(a - 140)) * (4.4 - .03 * n), abs(math.cos(math.radians(a - 140))) * 2.4 + 1.6 - .02 * n, 0)), 180 - (a - 140), clip='run', ph=i * 6, aims=B.REACH))
        return o

    def ground(s, c):
        return rush(c, B.eyes(c, c.base()), 0, 26, s.LINES, .45)

    def words(s, c, L):
        E = X()
        for i, f in enumerate(s.N):
            z = E.V.pop(c.n, f, 5)
            if z:
                E.big(L, ('バキッ', 'ドカッ', 'ガッ', 'ドゴッ')[i % 4] if i < 7 else 'ドガァッ', (1560, 360)[i % 2], (250, 330, 220)[i % 3], 150 * min(z, 1.25) * (1.4 if i == 7 else 1), 'fff3cf', out2='1f9a4c', rot=(8, -8)[i % 2])


@shot
class bfc(Shot):
    """Swordcat: five of them, one line."""
    bars, size, subj, rate, after = .5, 'WS', 'swordcat', 1, 'bfb'
    look = dict(sun=(200, 30), rim=('ff8a9a', 60, 8))
    setk = dict(cars=False)
    PT = [(-2.9, 4.6), (2.5, 3.4), (-2.1, 2.2), (1.9, 1.1), (-1.2, .1), (.55, -1.3)]
    PLANE = 5

    def cam(s, n):
        return dict(loc=(.3, -4.4 + .02 * n, mix(2.5, 1.3, ease(n / 21))), look=(.1, 1.2, mix(.75, .95, n / 21)), lens=24, roll=mix(-9, 5, n / 21))

    def at(s, n):
        i = min(4, max(0, (n - 2) // 3))
        u = min(1, max(0, (n - 2 - 3 * i) / 2)) if n < 17 else 1
        return mix(s.PT[i], s.PT[i + 1], u)

    def cast(s):
        o = [P('swordcat', lambda n: (*s.at(n), 0), lambda n: 215 if (max(0, n - 2) // 3) % 2 else 145 if n < 17 else 178, id=1, keys=[(0, dict(clip='attack2', ph=7)), (3, dict(clip='attack2', ph=14), 'lin'), (6, dict(clip='attack2', ph=8), 'lin'), (9, dict(clip='attack2', ph=14), 'lin'), (12, dict(clip='attack2', ph=8), 'lin'),
              (15, dict(clip='attack2', ph=15), 'lin'), (18, dict(clip='attack2', ph=20), 'out2'), (22, dict(clip='attack2', ph=20))])]
        for i in range(5):
            x, y = (s.PT[i][0] + s.PT[i + 1][0]) / 2, (s.PT[i][1] + s.PT[i + 1][1]) / 2
            t = 14 + i // 2
            o.append(B.ph(f'w{i}', (lambda n, x=x, y=y, t=t, i=i: (x + (.26 if x > 0 else -.26) * max(0, n - t), y + .12 * max(0, n - t), .30 * max(0, n - t))), 180, clip='hit', ph=lambda n, i=i: 0 if n < 4 + 3 * i else 5, aims=B.REACH, pitch=lambda n, t=t: -24 * max(0, n - t)))
        return o

    def fx(s, c):
        E, f = X(), F()
        img = trail(c, B.eyes(c, c.base()), ks=(1, 2), tint='ff8a9a', a=.45)
        L = E.Layer()
        for i in range(5):
            k = c.n - (3 + 3 * i)
            if k < 0:
                continue
            a, b = np.array(c.cam((*s.PT[i], (.25, 1.9)[i % 2]))), np.array(c.cam((*s.PT[i + 1], (1.9, .25)[i % 2])))
            f.cut(L, a - (b - a) * .15, b + (b - a) * .15, 26 * max(.22, 1 - k / 16), E.snap((k + 1) / 2), 'ffffff', 'ff3a50')
            if k < 8:
                m = (a + b) / 2
                E.sparks(L.c, m[0], m[1], i, k / 8, 9, 300, 'fff0d0', 10)
        img = E.over(img, L)
        L = E.Layer()
        z = E.V.pop(c.n, 15)
        if z:
            E.big(L, '五連斬', 1450, 260, 210 * min(z, 1.25), 'ffffff', out2='e8203a', rot=6)
        c.bump(14, 26, -20, 3)
        return whip(c, c.finish(E.over(img, L)), 2, 2)


@shot
class bfd(Shot):
    """Goat, Floki, Walter: one each, seven frames each."""
    bars, size, subj, rate, after = .5, 'MS', 'trio', 1, 'bfc'
    look = dict(sun=(300, 36))
    setk = dict(cars=False)
    T = (0, 7, 14)
    WHO = (('goat', 'attack1', 2, 9), ('floki', 'attack2', 8, 17), ('walter', 'attack1', 2, 9))

    def cam(s, n):
        i = min(2, n // 7)
        u = (n - 7 * i) / 7
        x = (i - 1) * 30
        L_ = (((-2.3, -1.3, .55), (0, .9, .95), -10), ((2.2, -1.0, .8), (0, .9, .95), 9), ((-1.7, 2.9, .5), (0, .4, .95), -7))[i]
        return dict(loc=(L_[0][0], L_[0][1] + x + .4 * u, L_[0][2]), look=(L_[1][0], L_[1][1] + x + .3 * u, L_[1][2]), lens=24, roll=L_[2] + 5 * u)

    def cast(s):
        o = []
        for i, (u, q, a, b) in enumerate(s.WHO):
            y, t = (i - 1) * 30, 7 * i + 3
            on = lambda n, i=i: min(2, n // 7) != i
            o.append(P(u, (lambda n, y=y, t=t: (0, y - .16 * max(0, t - n) + .10 * max(0, n - t), 0)), -75 if u == 'goat' else 0, id=i + 1, hide=on, keys=[(0, dict(clip=q, ph=a)), (max(0, t - 3), dict(clip=q, ph=a)), (t, dict(clip=q, ph=b), 'lin'), (t + 5, dict(clip=q, ph=b + 1))]))
            for j in range(3):
                f, p = gone(t + j, (j - 1) * .8 * (j > 0), y + 1.15 + .45 * j, 0, ((j - 1) * .3 * (j > 0), .5), z=.34)
                o.append(B.ph(f'w{3 * i + j}', f, 180, clip='hit', ph=lambda n, t=t + j: min(8, max(0, n - t) * 2), aims=B.REACH, pitch=p, hide=on))
        return o

    def fx(s, c):
        E = X()
        i = min(2, c.n // 7)
        t = 7 * i + 3
        k = c.n - t
        img = B.eyes(c, c.base())
        img = rush(c, img, (6, -6, 4)[i], 36, ('ffffff', ('ffe08a', 'ff9a5a', '8ad8ff')[i]), .6)
        L = E.Layer()
        if k >= 0:
            x, y = c.cam((0, (i - 1) * 30 + 1.0, 1.0))
            blow(c, L, t, x, y, 1.9, (('8a5a1a', 'ffe08a', 'ffffff'), ('e8433f', 'ff9a5a', 'ffffff'), ('1a4a8a', '8ad8ff', 'ffffff'))[i], i)
        img = E.over(img, L)
        L = E.Layer()
        z = E.V.pop(c.n, t, 5)
        if z:
            E.big(L, ('ドーン', 'ガオッ', 'ドスッ')[i], (1440, 480, 1440)[i], 260, 210 * min(z, 1.25), 'fff3cf', out2=('8a5a1a', 'e8433f', '1a4a8a')[i], rot=(7, -7, 7)[i])
        c.shake(8)
        return c.finish(E.over(img, L))


@shot
class bfe(Shot):
    """Back to back, twice round, and nobody gets in."""
    bars, size, subj, rate, after = 1.0, 'MLS', 'team', 1, 'bfd'
    look = dict(sun=(205, 36))
    setk = dict(cars=False)
    PLANE = 4
    HOW = dict(pepe=('jabR', None), bonk=('attack1', 17), swordcat=('attack2', 14), popcat=('attack1', 8), thisisfine=('attack1', 12), chillguy=('attack1', 12))

    def cam(s, n):
        a = math.radians(-60 + 330 * (n / 43) ** .9)
        return dict(loc=(math.sin(a) * 3.5, math.cos(a) * 3.5, mix(.5, 1.7, ease(n / 43))), look=(0, 0, 1.0), lens=22, roll=mix(-10, 10, n / 43))

    def T(s, i):
        return [3 + 2 * i, 17 + 2 * i, 31 + 2 * i]

    def cast(s):
        import poses
        o = []
        for i, (u, a, r, _) in enumerate(B.TEAM):
            q, p = s.HOW[u]
            pk = (lambda w: poses.key('pepe', ('hookwind_m', 'jabR')[w])) if u == 'pepe' else (lambda w, q=q, p=p: dict(clip=q, ph=p if w else max(0, p - 6)))
            ks = [(0, pk(0))]
            for t in s.T(i):
                ks += [(t - 2, pk(0), 'lin'), (t, pk(1), 'lin'), (t + 4, pk(1), 'lin')]
            o.append(P(u, (math.sin(math.radians(a)) * r, math.cos(math.radians(a)) * r, 0), a, name=u, face='shout' if u == 'pepe' else None, fist=u == 'pepe', keys=ks))
            for j, t in enumerate(s.T(i)):
                d = r + (1.0 if u == 'pepe' else 1.2)
                A = math.radians(a)

                def pos(n, A=A, d=d, t=t):
                    if n < t:
                        q_ = d + .26 * (t - n)
                        return (math.sin(A) * q_, math.cos(A) * q_, 0)
                    k = n - t
                    q_ = d + .52 * k
                    return (math.sin(A) * q_, math.cos(A) * q_, max(0, .36 * k - .012 * k * k))
                o.append(B.ph(f'w{3 * i + j}', pos, a + 180, clip='hit', ph=lambda n, t=t: min(8, max(0, n - t) * 2), aims=B.REACH, pitch=lambda n, t=t: -26 * max(0, n - t - 1), hide=lambda n, t=t, pos=pos: n < t - 12 or n > t + 13 or math.dist(pos(n)[:2], s.cam(n)['loc'][:2]) < 1.9))
        return o

    def fx(s, c):
        E = X()
        img = B.eyes(c, c.base())
        img = rush(c, trail(c, img, ks=(1, 2), tint='ffb07a', a=.28), 3, 24, ('ffffff', 'ffb0a0'), .4)
        L = E.Layer()
        for i, (u, a, r, _) in enumerate(B.TEAM):
            for t in s.T(i):
                k = c.n - t
                if 0 <= k < 7:
                    A = math.radians(a)
                    p = (math.sin(A) * (r + .85), math.cos(A) * (r + .85), 1.2)
                    if c.cam.z(p) > .6:
                        x, y = c.cam(p)
                        blow(c, L, t, x, y, .95, ('1f9a4c', '8cff8a', 'ffffff') if u == 'pepe' else ('e8433f', 'ffc93c', 'ffffff'), i)
        x, y = c.cam((0, 0, .02))
        for j in range(3):                                     # the floor feels it
            k = c.n - (3 + 14 * j)
            if 0 <= k < 14:
                E.ring(L.c, x, y, 300 + 110 * k, 30 * (1 - k / 14), 'fff0e0', .7, .32, j)
        img = E.over(img, L, None)
        c.shake(6)
        return whip(c, c.finish(c.motes(img, 'ember', 40, 7, None, 2)), 3, 3)


# ================================================================== the finale: up the tower, through the candles
import act_f as A6                                             # noqa: E402

G_, SL = A6.G, A6.SL


def smash(c, L, n0, p, seed, size=1.0, frm=(0, 2.2, 2.4), lead=7, ln=2.4, w=.75, speed=1.0):
    """A red candle on its way to p, and what is left of it from frame n0."""
    E, f = X(), F()
    k = c.n - n0
    p, d = np.array(p, float), np.array(frm, float)
    if -lead < k < 0:
        A6.fire(c, L, p + d * (-k) * .8 * speed, -d, ln, w)
    elif 0 <= k < 13 and c.cam.z(p) > .5:
        x, y = c.cam(p)
        z = min(330, c.cam.scale(p)) * size
        if k < 2:
            E.burst(L.c, x, y, z * (.62, .46)[k], seed, cols=('1f9a4c', '8cff8a', 'ffffff'), n=9, rot=seed)
        E.ring(L.c, x, y, z * (.35 + .19 * k), z * .07 * max(0, 1 - k / 8), 'ffffff', .7, 1.0, seed) if k < 8 else None
        E.V.debris(L, seed, x, y, k / 13, 10, z * 2.2, z * 1.6, z * .15, col=('ff4a48', 'b81430'))
        E.sparks(L.c, x, y, seed, k / 13, 8, z * 1.5, 'd8ffb0', 10)


@shot
class f9a(Shot):
    """They do not go round them."""
    bars, size, subj, set, light, rate, after = 1.0, 'MS', 'giga+pepe', 'tower', 'hope', 1, 'f09'
    look = dict(sun=(225, 34), rim=('b8ffa0', 60, 7))
    V = .34
    HG, HP = (5, 15, 25, 35), (10, 20, 30, 40)

    def y(s, n):
        return -16 + s.V * n

    def cam(s, n):
        y = s.y(n) + .2
        a = math.radians(mix(-62, 38, ease(n / 43)))            # from ahead on the left, round the front, to the right
        r = mix(3.3, 2.9, n / 43)
        return dict(loc=(math.sin(a) * r, y + math.cos(a) * r, (y + math.cos(a) * r) * SL + mix(.7, 1.1, n / 43)), look=(0, y, y * SL + 1.45), lens=22, roll=mix(-10, 10, ease(n / 43)))

    def cast(s):
        import poses
        o = []
        for u, x, dy, HH, m, sc in (('giga', .62, .45, s.HG, ('airR', 'airL'), G_), ('pepe', -.62, -.35, s.HP, ('airUp', 'airL'), 1.0)):
            K = lambda q, u=u: poses.key(u, q)
            ks = [(0, K('airWind'))]
            for i, t in enumerate(HH):
                ks += [(t - 3, K('airWind' if i % 2 == 0 else 'airWind_m'), 'lin'), (t, K(m[i % 2]), 'lin'), (t + 4, K(m[i % 2]), 'lin')]
            hop = lambda n, HH=HH: .15 + .75 * max(0, math.sin(math.pi * ((n - HH[0] + 5) % 10) / 10))
            o.append(P(u, (lambda n, x=x, dy=dy, hop=hop: (x, s.y(n) + dy, (s.y(n) + dy) * SL + hop(n))), 0, id=1 if u == 'giga' else 2, scale=sc, fist=True, face='serious' if u == 'giga' else 'shout', pitch=14, keys=ks))
        return o

    def fx(s, c):
        E = X()
        img = trail(c, rush(c, c.base(), 28, 34, ('ffffff', 'b8ffb0'), .5), tint='8cff8a', a=.35)
        L = E.Layer()
        for HH, x, dy, h in ((s.HG, .62, .45, 2.3), (s.HP, -.62, -.35, 2.0)):
            for i, t in enumerate(HH):
                y = s.y(t) + dy + 1.0
                smash(c, L, t, (x, y, y * SL + h), t, 1.15)
        img = E.over(img, L, c.chars * .55)
        L = E.Layer()
        for i, t in enumerate(sorted(s.HG + s.HP)):
            z = E.V.pop(c.n, t, 5)
            if z and i % 2 == 0:
                E.big(L, ('ドッ', 'バゴッ', 'ドガッ', 'バキッ')[i // 2 % 4], (420, 1520)[i // 2 % 2], 250, 170 * min(z, 1.25), 'fff3cf', out2='1f9a4c', rot=(-8, 8)[i // 2 % 2])
            c.bump(t, (18, -18)[i % 2], -16, 2)
        c.shake(5)
        return whip(c, c.finish(c.motes(E.over(img, L), 'spark', 40, 4, None, 1.8)), 3, 3, .5)


class _bar(Shot):
    """One of them, a storm of blows, candles coming apart on every one."""
    bars, size, light, rate, set = .75, 'MS', 'hope', 1, None
    look = dict(sun=(200, 36), rim=('b8ffa0', 60, 8))
    WHO, SC, HITS_, MOV, COL = 'giga', G_, (), (), [(0, '10343f'), (.6, '1f8a6a'), (1, 'c8ffb0')]

    def cast(s):
        import poses
        K = lambda q: poses.key(s.WHO, q)
        ks = [(0, K('airWind'))]
        for t, (m, l) in zip(s.HITS_, s.MOV):
            ks += [(t, K(m), 'lin'), (t + 1, K(m), 'lin')]
        return [P(s.WHO, lambda n: (.05 * math.sin(n * 1.9), .06 * math.sin(n * 2.7), 0), 180, id=1, scale=s.SC, fist=True, face='serious' if s.WHO == 'giga' else 'shout', keys=ks)]

    def front(s, c, img):
        return img

    def fx(s, c):
        E = X()
        img = trail(c, c.behind(None, E.V.speedbg(c, s.COL, ['ffffff', 'b8ffb0'], s.ANG, 60)), ks=(1, 2, 3), tint='8cff8a', a=.5)
        B_, L = E.Layer(), E.Layer()
        for i, (t, (m, l)) in enumerate(zip(s.HITS_, s.MOV)):
            k = c.n - t
            if -6 < k < 0:                                     # incoming, behind him still
                g = np.random.default_rng(i)
                d = np.array([g.uniform(-.8, .8), -1.6, g.uniform(.1, .9)])
                A6.fire(c, L, np.array([0, -1.2, 1.4]) + d * (-k) * .7, -d, 1.5, .5)
            elif 0 <= k < 13:
                try:
                    p = c.load(t)[0]['joints'][s.WHO][l][1 if 'Hand' in l else 0] if k else c.j(s.WHO, l, 1 if 'Hand' in l else 0)
                except Exception:
                    p = c.j(s.WHO, l, 0)
                smash(c, L, t, np.array(p) + (0, -.10, 0), i, .9)
        img = E.over(img, L, c.chars * .7)
        img = s.front(c, img)
        L = E.Layer()
        for i, t in enumerate(s.HITS_[::3]):
            z = E.V.pop(c.n, t, 6)
            if z:
                E.big(L, s.TXT[i % len(s.TXT)], (400, 1540)[i % 2], (270, 320, 840, 800)[i % 4], 190 * min(z, 1.25), 'fff3cf', out2='1f9a4c', rot=(-9, 9)[i % 2])
        c.shake(8)
        return whip(c, c.finish(c.motes(E.over(img, L), 'spark', 30, 5, None, 2)), 2, 3)


def armfist(L, sx, sy, x, y, r, seed, h=('e2f2d2', '93bda8', '14262a')):
    """A drawn arm and fist, from the shoulder out: a tapering forearm that smears off, knuckles along the strike, two tones and ink."""
    E = X()
    k = E.skia
    d = math.atan2(y - sy, x - sx)
    ln = math.hypot(x - sx, y - sy)
    L.c.save()
    L.c.translate(x, y)
    L.c.rotate(math.degrees(d))
    if math.cos(d) < 0:                                        # thumb side stays down
        L.c.scale(1, -1)
    w = max(4, r * .10)
    for i, o in enumerate((-.34, .02, .36)):                   # the arm is only speed
        L.c.drawPath(E.poly([(-r * .7, (o - .30) * r), (-r * .7, (o + .30) * r), (-ln * (.80 + .1 * i), o * r * .3)]), E.fill(h[i % 2], (.95, .75, .85)[i]))
    p = k.Path()
    p.moveTo(-r * 1.15, -r * .52)
    p.quadTo(-r * .2, -r * 1.06, r * .45, -r * .92)
    for i in range(4):
        y0 = -r * .92 + i * r * .46
        p.quadTo(r * 1.08, y0 + r * .20, r * .56, y0 + r * .46)
    p.quadTo(-r * .3, r * 1.10, -r * 1.15, r * .50)
    p.close()
    L.c.drawPath(p, E.stroke(h[2], w * 1.6))
    L.c.drawPath(p, E.fill(h[1]))
    L.c.save()
    L.c.clipPath(p, k.ClipOp.kIntersect, True)
    L.c.drawOval(k.Rect.MakeLTRB(-r * 1.4, -r * 1.5, r * 1.1, r * .32), E.fill(h[0]))
    L.c.restore()
    for i in range(1, 4):
        y0 = -r * .92 + i * r * .46
        L.c.drawLine(r * .02, y0 + r * .04, r * .58, y0, E.stroke(h[2], w * .8))
    t = k.Path()
    t.moveTo(-r * .75, r * .42)
    t.quadTo(-r * .1, r * .02, r * .34, r * .26)
    t.quadTo(r * .30, r * .62, -r * .35, r * .72)
    L.c.drawPath(t, E.fill(h[1]))
    L.c.drawPath(t, E.stroke(h[2], w * .8))
    L.c.restore()


@shot
class f9b(_bar):
    """Giga Chad does not hurry either. It only looks like it."""
    subj, after, ANG = 'giga', 'f9a', 86
    HITS_ = tuple(range(3, 33, 2))
    MOV = tuple(zip(('jabR', 'jabL', 'bodyR', 'jabL', 'airR', 'airL') * 3, ('RightHand', 'LeftHand', 'RightHand', 'LeftHand', 'RightHand', 'LeftHand') * 3))
    TXT = ('フンッ', 'ドドド', 'フンッ', 'ドドド', 'ドガッ')

    def front(s, c, img):
        """Too many arms: all of them pumping, out past the lens on both sides."""
        E = X()
        if c.n < 3:
            return img
        L = E.Layer()
        x, y = c.px(s.WHO, 'Spine2')
        E.focus(L.c, x, y, c.seed // 2, 'ffffff', 44, 560, 200, a=.25)
        img = E.over(img, L, c.chars)
        L = E.Layer()
        m = [c.load(q)[0]['joints'][s.WHO]['Spine2'][0] for q in range(max(0, c.n - 8), min(s.n, c.n + 9))]
        ax, ay = c.cam(np.mean(m, 0))                          # the fan hangs on where he is on average, not on every jolt of his chest
        Q = []
        for i in range(10):                                    # every arm stays in its lane for sixteen frames and pumps there: new lanes every frame strobe (flash limit)
            q = c.n + 3 * i
            g = np.random.default_rng(q // 16 * 31 + i)
            sd = 1 if i % 2 else -1
            a = -.78 + 1.6 * (i // 2 + g.uniform(.1, .9)) / 5 + .03 * math.sin(c.n * 2.3 + i)
            d = g.uniform(560, 860) * (.66, .98, 1.0, .97, .90, .84, .78, .70)[q % 8]
            Q.append((g.uniform(62, 116), x + sd * 95, y - 10, ax + sd * (95 + math.cos(a) * d), ay + math.sin(a) * d * .85))
        for i, (R, sx, sy, px, py) in enumerate(sorted(Q)):
            armfist(L, sx, sy, px, py, R, i, ('cfe6c4', '86b09a', '14262a'))
        return E.over(img, L, c.chars * (1 - np.clip(np.abs(np.arange(c.chars.shape[1]) - x)[None, :] / 150 - .7, 0, 1)))

    CAM = [(0, (.35, -2.35, 1.20), (0, 0, 1.36), 21, -9), (.5, (0, -2.05, 1.25), (0, 0, 1.40), 20, 4, 'lin'), (1, (-.35, -1.85, 1.35), (0, 0, 1.44), 19, 10, 'lin')]


@shot
class f9c(_bar):
    """Pepe: feet, fists, all of it."""
    subj, after, ANG, WHO, SC = 'pepe', 'f9b', 18, 'pepe', 1.0
    HITS_ = (3, 6, 9, 11, 13, 15, 18, 21, 24, 26, 28, 30)
    MOV = (('roundR', 'RightFoot'), ('heelR', 'RightFoot'), ('airR', 'RightHand'), ('airL', 'LeftHand'), ('airR', 'RightHand'), ('airL', 'LeftHand'), ('kickR', 'RightFoot'), ('airUp', 'RightHand'), ('heelR_m', 'LeftFoot'), ('airR', 'RightHand'), ('airL', 'LeftHand'), ('airUp', 'RightHand'))
    TXT = ('ドガッ', 'オラッ', 'ドドド', 'バキッ')
    COL = [(0, '1a2a5a'), (.6, '1f8a8a'), (1, 'd8ffb0')]
    CAM = [(0, (-1.6, -2.6, .5), (0, 0, 1.0), 24, 9), (.5, (.2, -2.7, .9), (0, 0, 1.05), 23, -7, 'lin'), (1, (1.5, -2.3, .5), (0, 0, 1.12), 23, 9, 'lin')]


@shot
class f9d(Shot):
    """Back to back at the top of it."""
    bars, size, subj, set, light, rate, after = 1.5, 'MLS', 'giga+pepe', 'tower', 'hope', 1, 'f9c'
    look = dict(sun=(215, 36), rim=('b8ffa0', 60, 7))
    Y = 6.0
    PLANE = 5
    HG = tuple(range(4, 52, 4))
    HP = tuple(range(6, 54, 4))

    def cam(s, n):
        a = math.radians(-115 + 300 * (n / 65))
        r = mix(2.9, 3.5, ease(n / 65))
        y = s.Y
        return dict(loc=(math.sin(a) * r, y + math.cos(a) * r, y * SL + mix(1.2, 2.9, ease(n / 65)) + max(0, math.cos(a)) * r * SL * .55), look=(0, y, y * SL + 1.25), lens=22, roll=mix(-9, 9, n / 65))

    def cast(s):
        import poses
        o = []
        for u, h, dy, HH, m, sc in (('giga', 90, .40, s.HG, ('jabR', 'jabL', 'hookR', 'airUp'), G_), ('pepe', 270, -.40, s.HP, ('airR', 'roundR', 'airL', 'heelR'), 1.0)):
            K = lambda q, u=u: poses.key(u, q)
            ks = [(0, K('guard' if u == 'pepe' else 'blockX'))]
            for i, t in enumerate(HH):
                ks += [(t, K(m[i % 4]), 'lin'), (t + 2, K(m[i % 4]), 'lin')]
            ks += [(58, K('blockX'), 'io'), (66, K('blockX'))]
            o.append(P(u, (.34 if u == 'giga' else -.34, s.Y, s.Y * SL + .02), (lambda n, h=h: h + 14 * math.sin(n * .25)), id=1 if u == 'giga' else 2, scale=sc, fist=True, face='serious' if u == 'giga' else 'shout', keys=ks))
        return o

    def fx(s, c):
        E = X()
        img = trail(c, c.base(), tint='8cff8a', a=.4)
        B_, L = E.Layer(), E.Layer()
        o = np.array([0, s.Y, s.Y * SL])
        for sx, HH in ((1, s.HG), (-1, s.HP)):
            for i, t in enumerate(HH):
                g = np.random.default_rng(t)
                a = g.uniform(-.7, .7)
                d = np.array([sx * math.cos(a), math.sin(a), g.uniform(.4, 1.1)])
                p = o + np.array([sx * 1.35, .5 * math.sin(a), g.uniform(1.0, 1.8)])
                near = c.cam.z(p) < c.cam.z(o + (0, 0, 1.2))
                smash(c, L if near else B_, t, p, t, .85, d * 2.4, 6, 2.0, .6)
        img = E.over(img, B_, c.chars)
        img = E.over(img, L)
        k = c.n - 54                                           # and then both at once
        if k >= 0:
            L = E.Layer()
            x, y = c.cam(o + (0, 0, 1.0))
            z = c.cam.scale(o + (0, 0, 1.0))
            for j in range(3):
                q = k - 2 * j
                if q >= 0:
                    E.ring(L.c, x, y, z * (.8 + .75 * q), z * .24 * max(0, 1 - q / 12), 'e8ffd8', .95, .8, j)
            E.V.debris(L, 5, x, y, min(1, k / 12), 34, 1500, 1000, 46, col=('ff4a48', 'b81430'))
            img = E.over(img, L, c.chars)
            img = c.glow(img, (x, y), 900, '6cffa0', .5 * max(0, 1 - k / 12), False)
        L = E.Layer()
        for i, t in enumerate(s.HG[::3]):
            z = E.V.pop(c.n, t, 7)
            if z:
                E.big(L, ('ドガッ', 'バゴッ', 'ドドド', 'ドゴッ')[i], (400, 1540)[i % 2], (250, 820)[i // 2 % 2], 180 * min(z, 1.25), 'fff3cf', out2='1f9a4c', rot=(-8, 8)[i % 2])
        z = E.V.pop(c.n, 55)
        if z:
            E.big(L, 'ドォォォン！', 960, 900, 230 * min(z, 1.25), 'fff3cf', out2='1f9a4c', rot=-4)
        c.bump(54, 0, -46, 5)
        c.shake(5 + (14 * math.exp(-k / 6) if k >= 0 else 0))
        return whip(c, c.finish(c.motes(E.over(img, L), 'spark', 50, 5, None, 1.6)), 3, 0, .4)
