"""Act F: all in. Every meme gets up, everything the city has left goes into one candle."""
import math

import numpy as np

from core import P, Shot, acc, ease, mix, plate, shot, snap
from sets_data import GREAT
from talk import talk
import act_b as B
import act_d as D
import act_e as Q

G = Q.G
SL = .55
FAR = dict(haze=('10343f', 210, .82), far=.55)


def X():
    import ecomp
    return ecomp


def F():
    import efx
    return efx


def PK(q):
    import poses
    return poses.key('pepe', q)


def UP(spread=.25):
    """Both arms overhead."""
    import poses
    return dict(clip='idle', ph=0, aims=poses.arm('Left', (spread, -.10, .95), (.02, -.12, .99)) + poses.arm('Right', (-spread, -.10, .95), (-.02, -.12, .99)) + [('LeftUpLeg', (.16, -.30, -.94)), ('RightUpLeg', (-.16, .10, -.98)), ('LeftLeg', (.05, .40, -.90)), ('RightLeg', (-.05, .55, -.83))], turn={'Head': (-12, 0, 0)})


def fire(c, L, p, d, ln, w, k=1.0, cols=None):
    """A falling red candle with its trail."""
    E, f = X(), F()
    p, d = np.array(p, float), np.array(d, float) / np.linalg.norm(d)
    f.ribbon(L, c, [p - d * ln * (3.6 - 3.4 * u) + (0, 0, .12 * ln * math.sin(u * 9 + c.t * .5)) for u in np.linspace(0, 1, 9)], w * .55 * k, ('8a1430', 'ff7a3a'))
    f.candle3(L, c, p, d, ln, w, *([cols] if cols else []))


@shot
class f01(Shot):
    """One of them moves. Then another."""
    bars, size, subj, light, rate = 1.5, 'WS', 'fallen', 'ash', 2
    look = dict(sun=(230, 26), rim=('8dff9a', 90, 8), lit=(1.02, 1.08, .98))
    setk = dict(rubble=1.2)
    CAM = [(0, (3.6, -4.5, .80), (3.2, 5, 1.35), 30, 3), (1, (-3.2, -4.5, .95), (-2.6, 5, 1.55), 30, -2, 'io')]

    def cast(s):
        o = []
        for i, (u, x, y, h) in enumerate(D.FALLEN):
            t = 4 + int((7 - x) / 12.5 * 34)                  # the camera finds each of them on the way up
            q = 43 if u == 'popcat' else 62
            K = [(0, dict(clip='die', ph=q)), (t, dict(clip='die', ph=q)), (t + 6, dict(clip='die', ph=q * .66), 'in_'), (t + 11, dict(clip='die', ph=q * .4), 'lin'), (t + 16, dict(clip='die', ph=q * .15), 'lin'), (t + 22, dict(clip='ready', ph=6), 'out2'), (t + 60, dict(clip='ready', ph=30), 'lin')]
            o.append(P(u, (x, y, 0), lambda n, h=h, t=t: h + ((200 - h + 180) % 360 - 180) * ease((n - t) / 18), keys=K))
        return o

    def fx(s, c):
        E = X()
        k = E.ease(c.u * 1.3)
        img = c.base()
        img = c.glow(img, (960, 420), 1300, '3aff80', .26 * k, False)
        img = c.motes(c.motes(img, 'ash', int(50 * (1 - k)), 3, None, .8), 'spark', int(50 * k), 5, None, 1.0, 1.2)
        return c.finish(img)


LINE = (('swordcat', -3.35), ('popcat', -2.35), ('bonk', -1.45), ('pepe', -.42), ('giga', .62), ('pudgy', 1.72), ('thisisfine', 2.62), ('toshi', 3.45))


@shot
class f02(Shot):
    """Long lens. All of them, side by side."""
    bars, size, subj, light, rate = 1.25, 'LS', 'everyone', 'hope', 2
    look = dict(sun=(330, 30), rim=('c8ffb0', 90, 10), haze=('2a7a68', 90, .9))
    setk = dict(rubble=.8)
    CAM = [(0, (.05, -27, .55), (.05, 0, 1.20), 128, 0), (1, (.05, -25, .50), (.05, 0, 1.24), 128, 0, 'lin')]

    def cast(s):
        return [P(u, lambda n, x=x, i=i: (x, 1.2 + .5 * ((i * 3) % 4) - .026 * n, 0), 180, id=1, clip='walk', ph=i * 9, sp=.75, scale=G if u == 'giga' else 1.0, face='angry' if u == 'pepe' else 'serious' if u == 'giga' else None) for i, (u, x) in enumerate(LINE)] + \
            [P('moodeng', lambda n: (-1.0, 8.2 - .026 * n, 0), 180, clip='walk', scale=1.35), P('michi', lambda n: (2.2, 6.0 - .026 * n, 0), 180, clip='walk', ph=12), P('cate', lambda n: (-3.0, 6.0 - .026 * n, 0), 180, clip='walk', ph=3)]

    def fx(s, c):
        E = X()
        img = c.rays(c.base(), 960, 330, 'b8ffb0', .55, 16, 3, matte=c.chars)
        L = E.Layer()
        y = 1085
        E.smoke(L.c, [(x, y + 60 * math.sin(x * .01), 90 + 30 * math.sin(x * .037 + c.n * .05)) for x in range(-60, 2000, 90)], lit='9fd8c0', mid='4a8a80', ink='1c4048')
        img = E.over(img, L, c.chars)
        return c.finish(c.motes(img, 'spark', 60, 8, None, 1.0, 1.3))


@shot
class f03(Shot):
    """The Whale answers with everything it has."""
    bars, size, subj, light, rate = .75, 'EWS', 'whale', 'hope', 2
    look = dict(FAR, sun=(200, 20))
    setk = dict(rubble=.6)
    CAM = [(0, (1.6, -8, .6), (0, 60, 40), 17, -6), (1, (1.5, -7, .6), (0, 60, 41), 17, -6, 'lin')]
    PLANE = 60

    def cast(s):
        return [B.big_whale(-60)]

    def fx(s, c):
        E, f = X(), F()
        img = c.eyeglow(c.base(), 'whale', 'ff3020', 2)
        L = E.Layer()
        g = np.random.default_rng(12)
        R = []
        for i in range(46):
            t0 = g.uniform(-16, 26)
            a = np.array([g.uniform(-90, 90), 260, g.uniform(150, 330)])
            b = np.array([g.uniform(-16, 16), g.uniform(-2, 46), 0])
            u = (c.n - t0) / 26
            if 0 < u < 1:
                R.append((a + (b - a) * u, b - a, u))
        for p, d, u in sorted(R, key=lambda q: -q[0][1]):
            fire(c, L, p, d, 9, 2.6)
        img = E.over(img, L)
        img = c.glow(img, (960, 260), 900, 'ff4030', .30, False)
        c.shake(5 + 6 * c.u)
        return c.finish(img)


@shot
class f04(Shot):
    """Charge."""
    bars, size, subj, light, rate = 1.25, 'WS', 'everyone', 'hope', 1
    look = dict(sun=(250, 34), rim=('b8ffa0', 60, 7))
    setk = dict(rubble=.5, cars=False)
    V = .17

    def cam(s, n):
        y = -14 + s.V * n
        return dict(loc=(-5.6 + .012 * n, y + 2.0 + .03 * n, .55), look=(0, y + .6 + .012 * n, 1.15), lens=24, roll=-5 + .12 * n)

    def cast(s):
        q = (('giga', -.4, 3.3), ('pepe', -1.1, 1.5), ('bonk', -.2, .2), ('swordcat', -1.5, -.6), ('popcat', .9, 1.0), ('pudgy', 1.6, -.4), ('thisisfine', .4, -1.9), ('cate', 2.2, 2.2), ('michi', 2.4, -2.0), ('toshi', -.8, -2.7), ('lmao', 1.9, -3.4), ('moodeng', 3.4, .6))
        return [P(u, lambda n, x=x, a=a, i=i: (x, -14 + a + (s.V + .004 * ((i * 5) % 7 - 3)) * n, 0), 0, id=1, clip='run', ph=i * 5, sp=1.35, scale=G if u == 'giga' else 1.3 if u == 'moodeng' else 1.0, face='shout' if u == 'pepe' else 'serious' if u == 'giga' else None) for i, (u, x, a) in enumerate(q)]

    def fx(s, c):
        E, f = X(), F()
        img = c.base()
        L = E.Layer()
        E.streaks(L.c, c.slow, ['ffffff', 'b8ffb0'], 22, 1, 0, 1080, (2, 9), a=.45)
        for i, (t, y, x) in enumerate(((6, -9.5, 6.0), (20, -5.5, 5.2), (34, -8.0, 6.4), (44, -2.5, 5.6))):
            p = np.array([x, y, 0.])
            k = c.n - t
            if -7 < k < 0:
                fire(c, L, p + np.array([.6, 1.5, 2.2]) * (-k) * 1.2, (-.6, -1.5, -2.2), 1.7, .5)
            elif 0 <= k < 18:
                u, v = c.cam(p)
                z = c.cam.scale(p) if c.cam.z(p) > .5 else 0
                if z:
                    f.blast(L, u, v - z * .5 * k / 9, z * (1.0 + .10 * k), c.seed)
                    E.smoke(L.c, E.dust(i, u, v, z * 3.2, z * .7, k / 18), lit='c8d8c8', mid='6a8a88', ink='1c3a44')
                if k == 0:
                    c.bump(t, 0, 20, 4)
        img = E.over(img, L, c.chars)
        c.shake(4)
        return c.finish(c.motes(img, 'spark', 40, 9, None, 1.5))


class _hit(Shot):
    """One meme, one candle."""
    bars, size, light, rate, HIT = .75, 'MS', 'hope', 1, 12
    set = None

    def bg(s, c, cols, line, ang, n=46):
        E = X()
        return c.behind(None, E.V.speedbg(c, cols, line, ang, n))


@shot
class f05(_hit):
    """Bonk: out of the park."""
    subj, look = 'bonk', dict(sun=(190, 38), rim=('ffb070', 60, 8))
    CAM = [(0, (-.5, -3.5, .55), (.15, 0, 1.05), 30, -7), (1, (-.4, -3.1, .55), (.05, 0, 1.08), 30, 6, 'io')]

    def cast(s):
        return [P('bonk', (0, 0, 0), 190, id=1, keys=[(0, dict(clip='attack1', ph=6)), (8, dict(clip='attack1', ph=8)), (s.HIT, dict(clip='attack1', ph=16.6), 'in_'), (14, dict(clip='attack1', ph=17.6), 'lin'), (20, dict(clip='attack1', ph=19), 'out2'), (33, dict(clip='attack1', ph=20))])]

    def fx(s, c):
        E, f = X(), F()
        img = s.bg(c, [(0, '1a6a5a'), (1, '7ae08a')], ['ffffff', 'd8ffb0'], -20)
        k = c.n - s.HIT
        L = E.Layer()
        h = np.array([.15, -.95, 1.15])
        if k < 0:
            fire(c, L, h + np.array([.75, -.30, .40]) * (1.75 - k * .30), (-.75, .30, -.40), 1.5, .5)
        else:
            fire(c, L, h + np.array([.55, 1.6, .85]) * (1.0 + k * .8), (.55, 1.6, .85), 1.5, .5)
            if k > 10:
                u, v = c.cam(h + np.array([.55, 1.6, .85]) * 14)
                f.star(L, u, v, 150 * math.sin(min(1, (k - 10) / 9) * math.pi), n=4)
            x, y = c.cam(h)
            E.ring(L.c, x, y, 90 + 70 * k, 60 * max(0, 1 - k / 10), 'ffffff', 1, .9)
            if k < 9:
                f.star(L, x, y, 330 * (1 - k / 9), n=8, rot=.2)
        img = E.over(img, L, c.m[..., 1] if k < 0 else None)
        L = E.Layer()
        z = E.V.pop(c.n, s.HIT)
        if z:
            E.big(L, 'カキーン！', 640, 900, 215 * min(z, 1.3), 'fff3cf', out2='1f9a4c', rot=-6)
        c.bump(s.HIT, 40, -20, 5)
        img = E.over(img, L)
        return c.finish(c.flash(img, s.HIT, a=.45, dec=1.2))


@shot
class f06(_hit):
    """Swordcat: two halves."""
    subj, look = 'swordcat', dict(sun=(170, 36), rim=('ff8a9a', 60, 8))
    CAM = [(0, (.5, -3.2, .75), (0, 0, 1.0), 30, 8), (1, (.4, -2.9, .70), (0, 0, 1.05), 30, -4, 'io')]

    def cast(s):
        return [P('swordcat', (0, 0, 0), 180, id=1, keys=[(0, dict(clip='attack2', ph=3)), (8, dict(clip='attack2', ph=7)), (s.HIT, dict(clip='attack2', ph=14), 'in_'), (16, dict(clip='attack2', ph=18), 'out2'), (33, dict(clip='attack2', ph=20))])]

    def fx(s, c):
        E, f = X(), F()
        img = s.bg(c, [(0, '1a2a5a'), (1, 'b83a5a')], ['ffffff', 'ffb0c0'], 62)
        k = c.n - s.HIT
        B_, L = E.Layer(), E.Layer()
        if k < 0:
            fire(c, B_, np.array([0, .2, 1.3]) + np.array([.25, 2.2, 1.0]) * (-k) * .5, (-.25, -2.2, -1.0), 2.2, .8)
        else:
            for sx in (-1, 1):                                 # the halves go by on either side
                p = np.array([sx * (.35 + .10 * k), .2 - .26 * k, 1.35 + sx * .02 * k])
                if c.cam.z(p) > .4:
                    f.candle3(L, c, p, (sx * .35, -.9, -.2 + .05 * k * sx), 1.3, .55)
        img = E.over(img, B_, c.m[..., 1])
        if 0 <= k < 12:
            f.cut(L, (250, 960), (1700, 90), 26 * (1 - k / 12), 1, 'ffffff', 'ff3a50')
        if k >= 0:
            E.sparks(L.c, 960, 520, 5, k / 20, 26, 900, 'fff0d0', 11, 44)
        z = E.V.pop(c.n, s.HIT + 2)
        if z:
            E.big(L, '斬', 1560, 780, 400 * min(z, 1.3), 'ffffff', out2='e8203a', rot=7)
        c.bump(s.HIT, 30, 26, 4)
        return c.finish(E.over(img, L))


@shot
class f07(_hit):
    """Popcat: loud."""
    subj, look = 'popcat', dict(sun=(200, 40), rim=('ffe07a', 60, 8))
    CAM = [(0, (-.9, -3.3, .75), (.25, -.3, 1.10), 28, -6), (.35, (-.85, -3.2, .75), (.25, -.3, 1.10), 28, -6), (1, (-.5, -2.5, .95), (.20, -.4, 1.22), 27, 5, 'out2')]

    def cast(s):
        return [P('popcat', (0, 0, 0), 186, id=1, keys=[(0, dict(clip='attack1', ph=1)), (8, dict(clip='attack1', ph=3)), (s.HIT, dict(clip='attack1', ph=8), 'in_'), (33, dict(clip='attack1', ph=9))])]

    def fx(s, c):
        E, f = X(), F()
        img = s.bg(c, [(0, 'e87a2a'), (1, 'ffd84a')], ['ffffff', 'fff0a0'], 0, 30)
        k = c.n - s.HIT
        L = E.Layer()
        x, y = c.px('popcat', 'Head')
        tx, ty = 1430, 330
        if k < 5:
            u = min(1, (c.n + 4) / 20)
            p = np.array([1.5 - .35 * u, .4, 2.0 - .5 * u])
            fire(c, L, p + np.array([1.3, 1.5, 1.2]) * (1 - u) * 1.5, (-1.3, -1.5, -1.2), 1.5, .62)
        else:
            E.V.debris(L, 6, tx, ty, (k - 5) / 20, 34, 1100, 700, 50, col=('ff4a48', 'b81430'))
        if k >= 0:
            for i in range(4):
                r = 80 + 95 * (k - i * 3)
                if r > 80:
                    E.ring(L.c, x + (tx - x) * min(1, r / 900) * .6, y + (ty - y) * min(1, r / 900) * .6, r * .8, 46 * max(0, 1 - (k - i * 3) / 14), 'ffffff', .95, 1.0, i)
        img = E.over(img, L, c.m[..., 1] * .999)
        L = E.Layer()
        z = E.V.pop(c.n, s.HIT)
        if z:
            E.big(L, 'POP!', 430, 330, 330 * min(z, 1.3), 'ffffff', out2='e8433f', rot=-10, face='en')
        c.bump(s.HIT, 0, 30, 5)
        return c.finish(E.over(img, L))


@shot
class f08(Shot):
    """Two passengers."""
    bars, size, subj, light, rate = 1.0, 'WS', 'moodeng', 'hope', 1
    look = dict(sun=(205, 34), rim=('b8ffa0', 60, 7))
    setk = dict(rubble=.5, cars=False)

    def cam(s, n):
        y = 7.5 - .20 * n
        return dict(loc=(4.3 - .022 * n, y - 3.9 + .02 * n, .50), look=(0, y + .75, 1.75), lens=25, roll=7 - .2 * n)

    def cast(s):
        import poses
        y = lambda n: 7.5 - .20 * n
        b = lambda n: .16 * abs(math.sin(n * .42))
        surf = dict(clip='idle', ph=0, aims=poses.arm('Left', (.90, .10, .10), (.80, -.40, .20)) + poses.arm('Right', (-.55, -.10, -.83), (-.10, -.70, -.70)) + [('LeftUpLeg', (.45, -.15, -.88)), ('RightUpLeg', (-.45, -.10, -.88)), ('LeftLeg', (.05, .40, -.91)), ('RightLeg', (-.05, .40, -.91))], turn={'Spine': (10, 0, 0)}, hips=(0, 0, -.12))
        hold = dict(clip='idle', ph=0, aims=poses.arm('Left', (.50, -.60, .60), (.10, -.60, .80)) + poses.arm('Right', (-.90, .20, .30), (-.80, .10, .60)) + [('LeftUpLeg', (.45, -.55, -.70)), ('RightUpLeg', (-.45, -.55, -.70)), ('LeftLeg', (.05, .30, -.95)), ('RightLeg', (-.05, .30, -.95))], turn={'Spine': (8, 0, 0)}, hips=(0, 0, -.16))
        return [P('moodeng', lambda n: (0, y(n), b(n)), 180, id=1, clip='run', sp=1.25, scale=1.5),
                P('giga', lambda n: (.05, y(n) + .75, b(n) + 2.02), 180, id=2, scale=G, face='serious', keys=[(0, surf), (43, surf)]),
                P('pepe', lambda n: (-.12, y(n) + .02, b(n - 1) + 1.96), 180, id=3, face='shout', keys=[(0, hold), (43, hold)])]

    def fx(s, c):
        E, f = X(), F()
        img = c.base()
        L = E.Layer()
        x, y = c.cam((0, 7.9 - .20 * c.n, 0))
        z = c.cam.scale((0, 7.9 - .20 * c.n, 0))
        for i in range(3):
            E.smoke(L.c, E.dust(i + c.t // 5 * 7, x + (i - 1) * z * .7, min(1100, y), z * 1.5, z * .4, ((c.n + i * 5) % 16) / 16, 7), lit='c8e8d0', mid='6aa090', ink='1c4048')
        for i, (t, px, py) in enumerate(((3, -5, 5), (13, 4.5, 3), (24, -4.6, 1), (33, 5, 0))):
            k = c.n - t
            p = np.array([px, py, 0.])
            if -6 < k < 0:
                fire(c, L, p + np.array([0, 2.2, 2.6]) * (-k), (0, -2.2, -2.6), 2.2, .7)
            elif 0 <= k < 14:
                u, v = c.cam(p)
                f.blast(L, u, v - 60, c.cam.scale(p) * (.8 + .09 * k), c.seed)
        img = E.over(img, L, c.chars)
        c.shake(6)
        return c.finish(c.motes(img, 'spark', 40, 2, None, 1.5))


@shot
class f09(Shot):
    """Up the side of a building that fell over."""
    bars, size, subj, set, light, rate = 1.25, 'EWS', 'giga+pepe', 'tower', 'hope', 1
    look = dict(FAR, sun=(210, 36), rim=('b8ffa0', 60, 6))
    PLANE = 16
    V = .30

    def cam(s, n):
        y = -34 + s.V * n
        u = ease(n / 54)
        return dict(loc=(mix(1.9, -.6, u), y - 4.6, (y - 4.6) * SL + mix(.7, .9, u)), look=(mix(-.4, .2, u), y + 12, (y + 12) * SL + mix(2.2, 3.4, u)), lens=mix(23, 21, u), roll=mix(10, -8, u))

    def cast(s):
        y = lambda n: -34 + s.V * n
        return [P('whale', (0, 640, -70), 180, scale=420, id=19, sp=.4),
                P('giga', lambda n: (.95, y(n) + .4, (y(n) + .4) * SL), 0, id=1, scale=G, clip='run', sp=1.4, pitch=16, face='serious'),
                P('pepe', lambda n: (-.85, y(n) - .5, (y(n) - .5) * SL), 0, id=2, clip='run', ph=6, sp=1.5, pitch=14, face='angry')]

    def fx(s, c):
        E, f = X(), F()
        img = c.eyeglow(c.base(), 'whale', 'ff3020', 1.6)
        y0 = -34 + s.V * c.n
        L = E.Layer()
        for i, (t, px, dy) in enumerate(((5, -3.4, 7), (12, 3.6, 9), (20, -2.2, 10), (28, 3.8, 6), (36, -4, 8), (44, 2.6, 9), (52, -3, 9))):
            yy = -34 + s.V * t + dy
            p = np.array([px, yy, yy * SL])
            k = c.n - t
            if -10 < k < 0:
                fire(c, L, p + np.array([0, 2.2, 2.4]) * (-k), (0, -2.2, -2.4), 2.6, .8)
            elif 0 <= k < 16:
                u, v = c.cam(p)
                if c.cam.z(p) > 1:
                    f.blast(L, u, v - 40, c.cam.scale(p) * (.7 + .08 * k), c.seed)
                    E.V.debris(L, i, u, v, k / 16, 14, 420, 420, 20)
        img = E.over(img, L, c.chars)
        L = E.Layer()
        E.focus(L.c, 960, 420, c.slow, 'ffffff', 40, 820, 200, a=.4)
        c.shake(5)
        return c.finish(c.motes(E.over(img, L, c.chars), 'spark', 40, 4, None, 1.6))


@shot
class f10(Shot):
    """'Ready?' 'All in.'"""
    bars, size, subj, set, light, rate = 1.0, 'MS', 'giga+pepe', 'tower', 'hope', 1
    look = dict(sun=(265, 34), rim=('b8ffa0', 60, 7))
    V = .20

    def cam(s, n):
        y = -20 + s.V * n
        return dict(loc=(-3.3, y + 1.9, y * SL + 1.15), look=(0, y + .1, y * SL + 1.18), lens=30, roll=-9 + .06 * n)

    def cast(s):
        y = lambda n: -20 + s.V * n
        return [P('giga', lambda n: (.55, y(n) + .75, (y(n) + .75) * SL), 0, id=1, scale=G, clip='run', sp=1.35, pitch=12, face=talk('f10', 'GIGA', 'serious'), turn=lambda n: {'Head': (0, 0, 24 * ease(n / 5) * (1 - ease((n - 18) / 6)))}),
                P('pepe', lambda n: (-.45, y(n) - .45, (y(n) - .45) * SL), 0, id=2, clip='run', ph=6, sp=1.45, pitch=12, face=talk('f10', 'PEPE', 'angry', {0: 'angry', 32: 'smile'}), turn=lambda n: {'Head': (0, 0, -20 * ease((n - 12) / 5) * (1 - ease((n - 34) / 6)))})]

    def fx(s, c):
        E = X()
        L = E.Layer()
        E.streaks(L.c, c.slow, ['ffffff', 'b8ffb0'], 26, 28, 0, 1080, (2, 10), a=.45)
        c.shake(3)
        return c.finish(c.motes(E.over(c.base(), L, c.chars), 'spark', 40, 11, None, 1.8))


@shot
class f11(Shot):
    """Fastball."""
    bars, size, subj, set, light, rate, REL = 1.25, 'WS', 'giga+pepe', 'tower', 'hope', 1, 22
    look = dict(FAR, sun=(215, 34), rim=('b8ffa0', 60, 7))
    PLANE = 8
    CAM = [(0, (-3.9, 29.6, 29.6 * SL + .8), (0, 31.3, 31.3 * SL + 1.7), 26, 9), (.40, (-3.6, 29.6, 29.6 * SL + .8), (0, 31.3, 31.3 * SL + 1.8), 26, 9, 'lin'), (.58, (-1.5, 28.0, 28.0 * SL + .6), (0, 36, 31 * SL + 5.4), 22, -6, 'out2'), (1, (-1.3, 27.6, 27.6 * SL + .6), (0, 36, 31 * SL + 5.8), 22, -6, 'lin')]

    def cast(s):
        import poses
        R_, y0 = s.REL, 31.5
        a, L, R = poses.arm, 'Left', 'Right'
        w = dict(clip='idle', ph=0, aims=a(L, (.30, .30, .90), (.05, .45, .89)) + a(R, (-.30, .30, .90), (-.05, .45, .89)) + [('LeftUpLeg', (.20, -.72, -.66)), ('RightUpLeg', (-.20, .40, -.88)), ('LeftLeg', (.05, -.10, -.99)), ('RightLeg', (-.05, .55, -.83))], turn={'Spine': (-22, 0, 0), 'Head': (-6, 0, 0)}, hips=(0, .10, -.05))
        t = dict(clip='idle', ph=0, aims=a(L, (.20, -.90, .38), (.02, -.92, .38)) + a(R, (-.20, -.90, .38), (-.02, -.92, .38)) + [('LeftUpLeg', (.20, -.80, -.55)), ('RightUpLeg', (-.20, .60, -.77)), ('LeftLeg', (.05, .15, -.98)), ('RightLeg', (-.05, .75, -.66))], turn={'Spine': (30, 0, 0), 'Head': (-28, 0, 0)}, hips=(0, -.20, -.18), big={'LeftHand': 1.2, 'RightHand': 1.2})
        stiff = dict(clip='idle', ph=0, aims=a(L, (.20, -.10, .97), (.05, -.05, .99)) + a(R, (-.20, -.10, .97), (-.05, -.05, .99)) + [('LeftUpLeg', (.08, 0, -1)), ('RightUpLeg', (-.08, 0, -1)), ('LeftLeg', (.02, .06, -1)), ('RightLeg', (-.02, .10, -1))], turn={'Head': (-34, 0, 0)})

        def pp(n):
            if n < R_ - 4:
                return (0, y0 - .55 - .10 * ease(n / 14), y0 * SL + 2.42 - .10 * ease(n / 14))
            u = (n - R_ + 4) / 4
            if u <= 1:
                return (0, y0 - .65 + 1.35 * u, y0 * SL + 2.32 + .45 * math.sin(u * 2.2))
            k = n - R_
            return (0, y0 + .7 + 2.4 * k, y0 * SL + 2.75 + 1.25 * k)
        return [P('whale', (0, 640, -70), 180, scale=420, id=19, sp=.4),
                P('giga', (0, y0, y0 * SL), 0, id=1, scale=G, face=lambda n: 'serious' if n < R_ - 5 else 'wide', keys=[(0, w), (R_ - 4, w), (R_, t, 'in_'), (54, t)]),
                P('pepe', pp, 0, id=2, fist=True, face='shout', keys=[(0, stiff), (54, stiff)], pitch=lambda n: mix(98, 66, ease((n - R_ + 4) / 4)))]

    def fx(s, c):
        E, f = X(), F()
        img = c.eyeglow(c.base(), 'whale', 'ff3020', 1.6)
        k = c.n - s.REL
        L = E.Layer()
        if k < 0:
            x, y = c.px('giga', 'Hips')
            E.focus(L.c, x, y, c.slow, '12303a', 46, 700, 200, a=.6)
            img = E.over(img, L, c.chars)
        else:
            x, y = c.px('pepe', 'Hips')
            for i in range(3):
                q = np.array([0, 33 + i * 7, 31.5 * SL + 3.0 + i * 3.6])
                r = k - i * 2
                if r > 0:
                    u, v = c.cam(q)
                    E.ring(L.c, u, v, c.cam.scale(q) * (.5 + .22 * r), 34 * max(0, 1 - r / 16), 'ffffff', .95, .8, i)
            f.ribbon(L, c, [(0, 32 + u * 2.4 * k, 31.5 * SL + 2.8 + u * 1.25 * k) for u in np.linspace(0, 1, 8)], .32, ('4aff8a', 'e0ffd8'))
            img = E.over(img, L, c.m[..., 1])
            L = E.Layer()
            z = E.V.pop(c.n, s.REL)
            if z:
                E.big(L, 'ブォンッ', 1330, 850, 240 * min(z, 1.3), 'fff3cf', out2='1f9a4c', rot=-8)
            img = E.over(img, L)
        c.bump(s.REL, 0, -50, 5)
        c.shake(3)
        return c.finish(c.flash(img, s.REL, a=.4, dec=1.2))


def path(n):
    """Pepe's way through the candles."""
    return np.array([3.2 * math.sin(n * .115) + 1.2 * math.sin(n * .05 + 1), 1.9 * n, 2.4 * math.sin(n * .085 + .8) + .25 * n])


@shot
class f12(Shot):
    """A hundred candles, all of them after one frog."""
    bars, size, subj, set, light, rate = 1.75, 'WS', 'pepe', 'air', 'hope', 1
    look = dict(sun=(210, 40), rim=('b8ffa0', 60, 7))
    setk = dict(great=False)
    PLANE = 6

    def cam(s, n):
        u = n / 76
        p = path(n)
        a = math.radians(mix(200, 20, ease(u * 1.05)))         # from behind, under, to in front
        r = mix(4.6, 5.0, ease(u))
        q = path(n - 1.5)
        return dict(loc=tuple(q + (math.sin(a) * r * .9, math.cos(a) * r, mix(-1.7, .8, ease(u)))), look=tuple(p + (0, .6, .5)), lens=mix(22, 26, u), roll=22 * math.sin(n * .085))

    def cast(s):
        import poses
        a = poses.arm
        fly = dict(clip='idle', ph=0, aims=a('Left', (.30, -.05, .95), (.05, -.05, .99)) + a('Right', (-.70, .10, -.70), (-.40, .20, -.90)) + [('LeftUpLeg', (.10, -.20, -.97)), ('RightUpLeg', (-.12, .20, -.97)), ('LeftLeg', (.02, .30, -.95)), ('RightLeg', (-.02, .20, -.98))], turn={'Head': (-44, 0, 0)})
        fly2 = dict(fly, aims=a('Left', (.80, .10, -.50), (.60, .20, -.75)) + a('Right', (-.30, -.05, .95), (-.05, -.05, .99)) + fly['aims'][-4:])
        return [P('pepe', lambda n: tuple(path(n)), 0, id=1, fist=True, face=lambda n: 'grit' if n < 40 else 'shout', keys=[(0, fly), (30, fly), (38, fly2, 'io'), (60, fly2), (68, fly, 'io'), (80, fly)], pitch=72, roll=lambda n: 40 * math.sin(n * .115 + 1.2) + 360 * ease((n - 30) / 14))]

    def fx(s, c):
        E, f = X(), F()
        img = c.base()
        l = img.max(2, keepdims=True)                          # the sky whips past: lower its highlights so it does not strobe
        img = img * E.np.where(l > .50, (.50 + .42 * (l - .50)) / E.np.maximum(l, 1e-3), 1) * (1 - c.chars[..., None]) + img * c.chars[..., None]
        L, T = E.Layer(), E.Layer()
        f.ribbon(L, c, [path(c.n - 14 + i) - (0, .7, 0) for i in range(14)], .15, ('4aff8a', 'e0ffd8'))
        g = np.random.default_rng(21)
        R = []
        for i in range(36):                                    # each comes in from ahead, bends, misses
            t = g.uniform(4, 74)
            o = g.normal(0, 1, 3) * (1, .2, 1)
            o = o / np.linalg.norm(o) * g.uniform(1.0, 2.6)
            st = g.uniform(-1, 1, 3) * (26, 0, 16) + (0, 62, 4)
            en = o * 1.5 + np.array([0, -g.uniform(2.5, 11), 0])

            def at(n, t=t, o=o, st=st, en=en):
                u = (n - t) / 20
                sw = np.array([1, 0, 1]) * .8 * math.sin(u * 4 + t) * min(1, abs(u) * 2)
                if u < 0:                                      # it comes from ahead, misses, turns and hunts him
                    return path(t) + o + st * abs(u) ** 1.25 + sw
                return path(n) + o + en * snap(min(1, u / 1.2), 2) + sw
            u = (c.n - t) / 20
            if -1.1 < u < 2.4:
                R.append((at, c.n))
        for at, n in sorted(R, key=lambda q: -c.cam.z(q[0](q[1]))):
            p = at(n)
            back = [q for q in (at(n - 7 + k) for k in range(8)) if c.cam.z(q) > 2.2]      # never a white sheet across the lens (flash limit)
            tgt = L if c.cam.z(p) > c.cam.z(path(c.n)) else T
            f.ribbon(tgt, c, back, .13, ('4a9c8c', '9ad8bc'))
            f.candle3(tgt, c, p, at(n + .5) - at(n - .5), 1.5, .42)
        for i, (t, dx, dz) in enumerate(((20, 2.4, 1.0), (33, -2.6, -1.2), (47, 2.0, -1.6), (60, -2.2, 1.6))):
            k = c.n - t
            if 0 <= k < 14:
                p = path(t) + (dx, 4, dz)
                if c.cam.z(p) > 1:
                    x, y = c.cam(p)
                    f.blast(L, x, y, c.cam.scale(p) * (.4 + .11 * k), c.seed)
        img = E.over(img, L, c.m[..., 1])
        img = E.over(img, T)
        c.shake(4)
        return c.finish(img)


@shot
class f13(Shot):
    """'Everybody! Hold!' and behind Apu the windows come on, green."""
    bars, size, subj, light, rate = 1.0, 'MS', 'apu', 'hope', 2
    look = dict(sun=(200, 34), rim=('b8ffa0', 90, 9))
    setk = dict(rubble=.8)
    CAM = [(0, (.9, -2.5, .42), (0, .4, 1.15), 24, -6), (1, (.6, -2.9, .35), (0, .4, 1.45), 23, 5, 'io')]

    def cast(s):
        import poses
        up = dict(clip='idle', ph=0, aims=poses.arm('Left', (.30, -.20, .93), (.02, -.15, .98)) + poses.arm('Right', (-.55, -.10, -.83), (-.35, -.35, -.87)) + poses.WIDE, turn={'Head': (-14, 0, 0)})
        dn = dict(up, aims=poses.arm('Left', (.35, -.60, -.70), (-.20, -.80, .55)) + poses.arm('Right', (-.35, -.60, -.70), (.20, -.80, .55)) + poses.WIDE, turn={'Head': (0, 0, 0)})
        return [P('apu', (0, 0, 0), 175, id=1, scale=.9, face=talk('f13', 'APU', 'brave'), keys=[(0, dn), (6, dn), (12, up, 'out2'), (43, up)])]

    def fx(s, c):
        E = X()
        img = c.base()
        g = np.random.default_rng(9)
        for i in range(34):
            k = c.n - 12 - i * .8
            sd = -1 if i % 2 else 1
            p = np.array([sd * 11, g.uniform(4, 60), g.uniform(4.6, 20)])
            if k > 0 and c.cam.z(p) > 1:
                z = c.cam.scale(p)
                img = c.glow(img, tuple(c.cam(p)), 2.4 * z, '4aff8a', .55 * E.ease(k / 4), False) if z * 2.4 < 700 else img
        x, y = c.px('apu', 'LeftHand', 1)
        y += 60
        k = E.ease((c.n - 4) / 8)
        img = c.glow(img, (x, y), 420 * k, '3aff80', .34, False)
        L = E.Layer()
        for w, h, col in ((24, 74, '17402a'), (18, 68, '4aff8a'), (8, 56, 'e8ffe0')):
            L.c.drawRect(E.skia.Rect.MakeLTRB(x - w, y - h, x + w, y + h * .5), E.fill(col))
        if c.n > 12:
            E.focus(L.c, x, y, c.slow, 'e0ffd8', 40, 760, 200, a=.45)
        img = E.over(img, L)
        c.bump(12, 0, 14, 5)
        return c.finish(c.motes(img, 'spark', 60, 4, None, 1.6))


@shot
class f14(Shot):
    """Every light in the city lets go of its window and goes up."""
    bars, size, subj, light, rate = 1.25, 'EWS', 'city', 'hope', 4
    setk = dict(cars=False, poles=False, road=False, signs=False)
    CAM = [(0, (-70, -230, 90), (8, 60, 92), 22, -3), (1, (-60, -215, 70), (8, 60, 156), 22, 2, 'io')]

    def fx(s, c):
        E, f = X(), F()
        img = c.candle_glow(c.base(), '4aff8a', .9 * E.ease(c.u * 1.6))
        T = np.array([0, 40, 262.])
        g = np.random.default_rng(5)
        L = E.Layer()
        for i in range(150):
            a, d = g.uniform(-1.9, 1.9), g.uniform(30, 420)
            p = np.array([math.sin(a) * d, math.cos(a) * d, g.uniform(5, 60)])
            t = g.uniform(0, 44)
            u = (c.n - t) / 34
            if u <= 0:
                continue
            sw = np.array([math.sin(i) * 40, math.cos(i) * 40, 0])
            at = lambda q: p + (T - p) * np.array([q ** 2, q ** 2, q ** 1.3]) + sw * math.sin(min(1, q) * math.pi)
            q1, q0 = min(1, u), max(0, min(1, u) - .16)
            if u - .16 < 1:
                f.ribbon(L, c, [at(q0 + (q1 - q0) * w) for w in np.linspace(0, 1, 7)], 1.5, ('2ae87a', 'e8ffe0'))
                if q1 < 1:
                    x, y = c.cam(at(q1))
                    L.c.drawCircle(x, y, 5, E.fill('f4fff0'))
        x, y = c.cam(T)
        k = E.ease((c.n - 26) / 28)
        img = c.rays(img, x, y, '9affb0', .8 * k, 18, 3)
        img = c.glow(E.over(img, L), (x, y), 90 + 420 * k, '7dffa0', .9 * max(k, .1), False)
        L = E.Layer()
        f.star(L, x, y, 40 + 230 * k * (.9 + .1 * math.sin(c.n)), n=4)
        return c.finish(E.over(img, L), bloom=.9)


@shot
class f15(Shot):
    """It has a weight."""
    bars, size, subj, set, light, rate = 1.0, 'MS', 'pepe', None, 'hope', 2
    look = dict(sun=(180, 66), lit=(1.05, 1.18, .95), rim=('e8ffc8', 90, 9), shade=('2f6a6c', '1c4452'))
    CAM = [(0, (.55, -2.5, .10), (0, 0, 1.45), 30, -8), (1, (.45, -3.2, -.10), (0, 0, 1.75), 27, 4, 'io')]

    def cast(s):
        return [P('pepe', lambda n: (0, 0, .02 * math.sin(n * .4)), 182, id=1, face=lambda n: 'calm' if n < 14 else 'grit', keys=[(0, UP(.4)), (20, UP(.25), 'io'), (43, UP(.25))])]

    def fx(s, c):
        E, f = X(), F()
        a, b = np.array(c.j('pepe', 'LeftHand', 1)), np.array(c.j('pepe', 'RightHand', 1))
        h = (a + b) / 2
        x, y = c.cam(h + (0, 0, .1))
        k = E.ease((c.n - 3) / 26)
        img = c.rays(c.base(), x, y, 'b8ffb0', .8 * k, 16, 3, matte=c.m[..., 1])
        L = E.Layer()
        D.gather(c, L, x, y - 40, 1200, 8, 60, ('4aff8a', 'f0ffe0'))
        ln = .1 + 3.4 * k
        f.candle3(L, c, h + (0, .05, .12 + ln * .5), (0, 0, 1), ln, .12 + .62 * k, f.GREEN, wick=.18)
        img = E.over(img, L, c.m[..., 1])
        img = c.glow(img, (x, y - 100), 700 * k, '6aff9a', .6, False)
        c.shake(2 + 5 * k)
        return c.finish(c.motes(img, 'spark', 70, 2, None, 2.2, 1.4), bloom=.85)


@shot
class f16(Shot):
    """THE GOD CANDLE."""
    bars, size, subj, set, light, rate = 1.75, 'EWS', 'candle+whale', 'air', 'hope', 2
    look = dict(sun=(300, 40), haze=('123c48', 420, .62), far=.60, rim=('c8ffb0', 90, 5), lit=(.66, .82, .74))
    setk = dict(dz=-210, great=False)
    PLANE = 560
    CAM = [(0, (-20, -560, 20), (10, 0, 70), 36, -4), (1, (-20, -610, 10), (10, 0, 84), 34, -1, 'io')]
    C0 = np.array([-150, 0, 40.])

    def cast(s):
        return [P('whale', (150, 60, -215), 238, scale=205, id=1, sp=.4, turn={'Head': (-12, 0, 0)}),
                P('pepe', tuple(s.C0), 100, id=2, scale=17, face='grit', keys=[(0, UP()), (80, UP())])]

    def fx(s, c):
        E, f = X(), F()
        k = E.V.back((c.n - 4) / 16) if hasattr(E.V, 'back') else E.snap((c.n - 4) / 18)
        h = s.C0 + (0, 0, 36)
        x, y = c.cam(h + (0, 0, 60))
        img = c.rays(c.base(), x, y, 'c8ffb0', .75, 20, 5, matte=c.chars)
        img = c.eyeglow(img, 'whale', 'ff3020', 1.0)
        img = c.glow(img, (x, y), 760, '5aff90', .55, False)
        L = E.Layer()
        ln = max(8, 150 * k)
        f.candle3(L, c, h + (0, 0, ln * .5 + 4), (0, 0, 1), ln, 8 + 38 * k, f.GREEN, wick=.22)
        img = E.over(img, L, c.m[..., 2])
        img = c.glow(img, tuple(c.cam(h + (0, 0, 80))), 420, '9affb0', .35, False)
        L = E.Layer()
        z = E.V.pop(c.n, 26)
        if z:
            E.big(L, '神', 850, 380, 380 * min(z, 1.3), 'f4ffe8', out='10261c', out2='1fae5a', rot=-6)
            E.text(L.c, 'GOD CANDLE', 850, 630, 74 * min(z, 1.15), 'f4ffe8', out='10261c', ow=14, skew=.12)
        img = E.over(img, L)
        c.shake(4)
        c.bump(26, 0, 22, 5)
        return c.finish(c.motes(img, 'spark', 60, 7, None, 1.4), bloom=.8)


@shot
class f17(Shot):
    """'Wait. Wait!'"""
    bars, size, subj, set, light, rate = .85, 'MCU', 'whale', None, 'hope', 2
    look = dict(sun=(200, 34), haze=None, lit=(.70, .98, .78), rim=('e8ffc8', 90, 8))
    CAM = [(0, (66, -330, 60), (0, -30, 62), 42, 6), (1, (58, -290, 66), (0, -30, 62), 44, 9, 'lin')]

    def cast(s):
        hd = [('LeftArm', (.55, -.70, .20)), ('RightArm', (-.55, -.70, .20)), ('LeftForeArm', (.10, -.60, .80)), ('RightForeArm', (-.10, -.60, .80))]
        return [P('whale', (0, 0, -215), lambda n: 180 + 4 * math.sin(n * .55), scale=205, id=1, sp=.4, aims=hd, turn=lambda n: {'Head': (-6, 0, 7 * math.sin(n * .6))})]

    def fx(s, c):
        E = X()
        img = c.behind(None, E.V.speedbg(c, [(0, '1a6458'), (1, '4ad88a')], ['5cc89a', '86e0a8'], 90, 26))
        img = c.eyeglow(img, 'whale', 'ff6040', 1.6)
        L = E.Layer()
        g = np.random.default_rng(3)
        for i in range(7):                                     # sweat
            u = ((c.n * .045 + g.uniform(0, 1)) % 1)
            x = 960 + (1 if i % 2 else -1) * (330 + 330 * u + g.uniform(-40, 40))
            y = 250 + g.uniform(-60, 200) - 150 * u + 420 * u * u
            r = 24 + 14 * g.uniform(0, 1)
            pt = E.skia.Path()
            pt.moveTo(x, y - r * 1.9); pt.cubicTo(x + r * .4, y - r * .8, x + r, y - r * .4, x + r, y); pt.arcTo(E.skia.Rect.MakeLTRB(x - r, y - r, x + r, y + r), 0, 180, False); pt.cubicTo(x - r, y - r * .4, x - r * .4, y - r * .8, x, y - r * 1.9); pt.close()
            L.c.drawPath(pt, E.stroke('17131f', 7))
            L.c.drawPath(pt, E.fill('bfeaff'))
            L.c.drawCircle(x - r * .3, y, r * .28, E.fill('ffffff'))
        c.shake(5)
        return c.finish(E.over(img, L))


@shot
class f18(Shot):
    """HOLD."""
    bars, size, subj, set, light, rate = .85, 'ECU', 'pepe', None, 'hope', 2
    look = dict(sun=(200, 60), lit=(1.05, 1.18, .95), rim=('e8ffc8', 60, 12), shade=('2f6a6c', '1c4452'))
    CAM = [(0, (.30, -1.45, 1.22), (0, 0, 1.22), 40, -10), (1, (.22, -1.12, 1.20), (0, 0, 1.17), 40, -12, 'lin')]

    def cast(s):
        return [P('pepe', (0, 0, 0), 180, id=1, face='shout', keys=[(0, UP()), (40, UP())])]

    def fx(s, c):
        E = X()
        img = c.behind(None, E.V.speedbg(c, [(0, '0e4a48'), (1, '7dffa0')], ['ffffff', 'e0ffd0'], 90, 60))
        L = E.Layer()
        x, y = c.px('pepe', 'Head')
        E.focus(L.c, x, y, c.t, 'ffffff', 70, 660, 160, a=.8)
        c.shake(10)
        return c.finish(E.over(img, L, c.m[..., 1]), bloom=.9)


@shot
class f19(Shot):
    """The last stroke, as a line drawing."""
    bars, size, subj, set, light, rate = 1.0, 'WS', 'pepe+whale', None, 'flat', 2
    look = dict(sun=(280, 40))
    CAM = [(0, (-20, -560, 40), (0, 0, 60), 36, 6), (1, (30, -330, 60), (55, 0, 70), 36, -8, 'in_')]

    def cast(s):
        p = lambda n: (mix(-170, 40, acc(n / 43, 1.6)), 0, mix(150, 62, acc(n / 43, 1.6)))
        return [P('whale', (150, 60, -215), 262, scale=205, id=1, sp=.2, turn={'Head': (-8, 0, 0)}),
                P('pepe', p, 90, id=2, scale=17, face='shout', keys=[(0, UP()), (44, UP())], pitch=lambda n: 95)]

    def fx(s, c):
        E, f = X(), F()
        img = f.inklines(c.rgb + (1 - c.a) * .5, 'ffffff', '05060a', 1.3)
        a = np.array(c.j('pepe', 'LeftHand', 1))
        b = np.array(c.j('pepe', 'RightHand', 1))
        h = (a + b) / 2
        d = np.array([.92, 0, -.38])
        L = E.Layer()
        f.candle3(L, c, h + d * 62, d, 110, 32, ('0c2a1a', '08160e', '7dffa0'), wick=.25)
        x, y = c.cam(h)
        g = np.random.default_rng(c.seed)
        dd = np.array(c.cam(h + d * 10)) - np.array(c.cam(h))
        dd = dd / np.linalg.norm(dd)
        nn = np.array([-dd[1], dd[0]])
        for i in range(46):
            q = np.array([x, y]) + nn * g.uniform(-620, 620) - dd * g.uniform(-900, 900)
            l = g.uniform(200, 900)
            L.c.drawLine(*map(float, q), *map(float, q - dd * l), E.stroke('ffffff', g.uniform(1, 5), .8))
        img = E.over(img, L, c.m[..., 2])
        c.shake(5)
        return img


@shot
class f20(Shot):
    """Silence. A flat line on a black chart. Then it goes straight up."""
    bars, size, subj, set, light, rate = 1.0, 'INS', 'line', None, 'flat', 4
    CAM = [(0, (0, -3, 1), (0, 0, 1), 35, 0), (1, (0, -3, 1), (0, 0, 1), 35, 0)]

    def fx(s, c):
        E = X()
        img = np.zeros((E.H, E.W, 3), np.float32) + E.hexc('05060a')
        L = E.Layer()
        for i in range(1, 8):
            L.c.drawLine(0, i * 135, 1920, i * 135, E.stroke('18242a', 2))
        for i in range(1, 14):
            L.c.drawLine(i * 137, 0, i * 137, 1080, E.stroke('18242a', 2))
        g = np.random.default_rng(3)
        N, u = 120, min(1, c.n / 27)
        P_ = [(1330 * i / N, 760 + (g.uniform(-1, 1) * 9 if i % 5 == 0 else 0)) for i in range(int(N * u) + 1)]
        up = E.acc((c.n - 30) / 10, 2)
        if c.n > 30:
            P_.append((1330 + 40 * up, 760 - 860 * up))
        for a, b in zip(P_, P_[1:]):
            for w, h, al in ((16, '1f9a4c', .35), (6, '7dffa0', 1)):
                L.c.drawLine(*a, *b, E.stroke(h, w, al))
        x, y = P_[-1]
        img = c.glow(E.over(img, L), (x, y), 130 + 800 * up, '7dffa0', .8, False)
        L = E.Layer()
        L.c.drawCircle(x, y, 9, E.fill('f0ffe8'))
        img = E.over(img, L)
        w = np.clip((c.n - 39) / 5, 0, 1)
        return img + (1 - img) * w


@plate('f21')
class f21d(Shot):
    """The same city a moment later: dawn."""
    light, rate = 'dawn', 4
    setk = dict(cars=False, poles=False, road=False, signs=False)
    CAM = [(0, (-70, -230, 92), (6, 60, 104), 22, 2), (1, (-74, -246, 98), (6, 60, 122), 22, 0, 'out2')]


@shot
class f21(Shot):
    """Green, all the way up. And the sky opens."""
    bars, size, subj, light, rate = 2.0, 'EWS', 'city', 'hope', 4
    setk = dict(cars=False, poles=False, road=False, signs=False)
    CAM = f21d.CAM

    def fx(s, c):
        E, f = X(), F()
        d = c.alt('f21d')
        x, y = c.cam((0, 100, 0))
        _, y1 = c.cam((0, 100, 200))
        k = c.n
        w = 620 * E.snap(k / 16, 2) * (1 - E.ease((k - 40) / 34))
        L = E.Layer()
        g = np.random.default_rng(c.seed)
        for q, col in ((1.0, '1f9a4c'), (.80, '4aff8a'), (.52, 'c8ffb8'), (.26, 'ffffff')):   # the pillar
            ys = np.linspace(-40, y + 30, 26)
            l = [(x - w / 2 * q * (1 + .06 * g.normal()) - (0 if v < y - 90 else (v - y + 90) * 1.6 * q), v) for v in ys]
            r = [(x + w / 2 * q * (1 + .06 * g.normal()) + (0 if v < y - 90 else (v - y + 90) * 1.6 * q), v) for v in ys]
            if w > 3:
                L.c.drawPath(E.poly(l + r[::-1]), E.fill(col))
        # dawn spreads from the hole the pillar makes in the clouds
        Y, X_ = np.ogrid[0:E.H, 0:E.W]
        r = np.hypot((X_ - x) / 1.25, Y - 120).astype(np.float32) + 26 * np.sin(np.arctan2(Y - 120, X_ - x) * 13 + k * .02)
        R = 1700 * E.ease((k - 16) / 50)
        m = np.clip((R - r) / 60, 0, 1)[..., None].astype(np.float32)
        a, b = c.finish(c.candle_glow(c.base(), '4aff8a', .8), light='hope'), d.finish(d.candle_glow(d.base(), 'b8ffc0', .5), light='dawn')
        img = a * (1 - m) + b * m
        ed = np.clip(1 - np.abs(R - 30 - r) / 34, 0, 1)[..., None] * (1 if 0 < R < 1650 else 0)
        img = img + (E.hexc('f4ffe0') - img) * ed.astype(np.float32) * .9
        img = E.over(img, L)
        img = c.glow(img, (x, y - 200), 300 + w * 1.2, '9affb0', .75 * min(1, w / 200), False)
        L = E.Layer()
        if w > 3:                                             # cloud at its foot, not a cut edge
            E.smoke(L.c, [(x + (w * .5 + 190) * u, y + 26 + 22 * math.sin(i * 2.1) - 40 * (1 - abs(u)), (120 + 34 * math.sin(i * 1.7)) * min(1, .35 + w / 500)) for i, u in enumerate(np.linspace(-1, 1, 9))], lit='f4ffe8', mid='9af0b8', ink='1f7a4c')
        for i in range(3):
            t = k - 2 - i * 7
            if 0 < t < 40:
                E.ring(L.c, x, y, t * 44, 70 * (1 - t / 40), 'f0ffe0', .9 * (1 - t / 40), .28, i)
        img = E.over(img, L)
        img = c.motes(img, 'spark' if k < 44 else 'petal', 60, 3, None, 1.2)
        c.shake(12 * math.exp(-k / 22))
        img = np.clip(img, 0, 1)
        return img + (1 - img) * max(0, 1 - k / 9)
