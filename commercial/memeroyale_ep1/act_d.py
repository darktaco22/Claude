"""Act D: the dump. Everything goes red, then dark, then one small green light."""
import math

import numpy as np

from core import P, Shot, acc, ease, mix, plate, shot, snap
from talk import talk
import act_b as B

BACK = dict(haze=('6a1430', 210, .80), far=.62)
MOUTH = (0, 380, 528)                                         # the Whale's open mouth, standing at (0, 640, -10), scale 420


def X():
    import ecomp
    return ecomp


def F():
    import efx
    return efx


def gather(c, L, x, y, r, seed, n=26, h=('ff3028', 'ffc070')):
    """Streaks of light sucked into a point."""
    E = X()
    g = np.random.default_rng(seed)
    for i in range(n):
        a, ph = g.uniform(0, 6.283), g.uniform(0, 1)
        u = (ph + c.n * .035 * g.uniform(.7, 1.3)) % 1
        r1 = r * (1 - u) * 1.0 + 20
        r0 = r1 + r * .16 * (1 - u) + 10
        ca, sa = math.cos(a + u * .8), math.sin(a + u * .8)
        L.c.drawLine(x + ca * r1, y + sa * r1, x + ca * r0, y + sa * r0, E.stroke(h[i % 2], 2 + 7 * u))


def orb(c, img, x, y, r, seed, cols=('8a0a18', 'ff3028', 'ff9a50', 'fff6d8'), glow='ff2818'):
    E = X()
    img = c.glow(img, (x, y), r * 3.2, glow, .8, False)
    L = E.Layer()
    g = np.random.default_rng(seed)
    for k, h in zip((1.25, 1.0, .74, .48), cols):
        for i in range(9):
            a = g.uniform(0, 6.283)
            L.c.drawCircle(x + math.cos(a) * r * k * .12, y + math.sin(a) * r * k * .12, r * k, E.fill(h))
    return E.over(img, L)


@shot
class d01(Shot):
    """The Whale opens wide. All the red in the city goes in."""
    bars, size, subj, light, rate = 1.25, 'MCU', 'whale', 'red', 2
    set = None
    look = dict(sun=(200, 6), haze=None, lit=(1.0, .72, .70), rim=('ff5a3a', 270, 9))
    CAM = [(0, (70, -330, -30), (0, -40, 48), 40, -5), (1, (62, -300, -30), (0, -40, 50), 40, -8, 'lin')]

    def cast(s):
        return [P('whale', (0, 0, -215), 180, scale=205, id=1, sp=.4, turn=lambda n: {'Head': (-10 * ease(n / 20), 0, 0)})]

    def fx(s, c):
        E = X()
        img = c.eyeglow(c.base(), 'whale', 'ff3020', 2.4)
        e = [np.array(c.cam(q)) for q in c.J['eyes']['whale'][:2]]
        x, y = (e[0] + e[1]) / 2 + (0, .34 * np.linalg.norm(e[1] - e[0]))
        L = E.Layer()
        gather(c, L, x, y, 1100, 3, 40)
        img = E.over(img, L)
        r = 24 + 120 * E.acc(c.u, 1.6)
        img = orb(c, img, x, y, r, c.seed)
        c.shake(2 + 9 * c.u)
        return c.finish(img)


@shot
class d02(Shot):
    """Apu, small, alone, in the middle of all that street."""
    bars, size, subj, rate = .75, 'EWS', 'apu', 2
    look = dict(sun=(10, 40))
    setk = dict(rubble=.5)
    CAM = [(0, (5.2, 9.5, 11.5), (0, .3, .2), 30, 8), (1, (4.9, 8.9, 10.8), (0, .3, .2), 30, 8, 'lin')]

    def cast(s):
        return [P('apu', (0, 0, 0), 5, scale=.8, face='shock', sp=.5, turn={'Head': (-26, 0, 0)})]

    def fx(s, c):
        E = X()
        img = c.base()
        img = 1 - (1 - img) * (1 - E.hexc('ff3a20') * .30 * E.ease(c.u))
        L = E.Layer()
        x, y = c.px('apu', 'Hips')
        E.focus(L.c, x, y, c.slow, '2a0818', 60, 520, 200, a=.6)
        c.shake(3 + 3 * c.u)
        return c.finish(E.over(img, L, c.chars))


@shot
class d03(Shot):
    """'Apu!'"""
    bars, size, subj, set, rate = .75, 'CU', 'pepe', 'roof', 2
    look = dict(sun=(150, 30), rim=('ff5a4a', 60, 8))
    setk = dict(broken=True)
    CAM = [(0, (.75, -8.3, 1.0), (0, -5.35, 1.12), 38, -7), (1, (.55, -7.5, 1.0), (0, -5.35, 1.14), 38, -7, 'out2')]

    def cast(s):
        import poses
        return [P('pepe', (0, -5.0, 0), 172, fist=True, id=1, face=lambda n: 'shock' if n < 10 else 'shout', keys=[(0, poses.key('pepe', 'pant2')), (10, poses.key('pepe', 'guard'), 'out2'), (33, poses.key('pepe', 'crouch'), 'in_')])]

    def fx(s, c):
        E = X()
        L = E.Layer()
        x, y = c.px('pepe', 'Head')
        E.focus(L.c, x, y - 60, c.slow, 'ffffff', 60, 700, 180, a=.55 * E.ease((c.n - 8) / 4))
        c.bump(10, 0, 14)
        return c.finish(E.over(c.base(), L, c.chars))


@shot
class d04(Shot):
    """He does not take the stairs."""
    bars, size, subj, set, rate = 1.0, 'WS', 'pepe', 'roof', 1
    look = dict(sun=(170, 34), rim=('ff5a4a', 90, 8))
    setk = dict(broken=True)
    CAM = [(0, (1.6, -13.2, -1.6), (0, -9, 1.0), 22, 12), (.45, (1.3, -13.8, -2.2), (0, -9.6, 1.4), 24, 6), (1, (.7, -15.0, -5.6), (0, -12.6, -1.2), 24, -10, 'in_')]

    def cast(s):
        import poses
        K = lambda q: poses.key('pepe', q)
        return [P('pepe', lambda n: (0, mix(-3.5, -9.0, n / 13) if n < 13 else -9.0 - (n - 13) * .16, 0 if n < 11 else .35 + (n - 13) * .16 - .0135 * (n - 13) ** 2), 180, id=1, fist=True, face='shout',
                  keys=[(0, K('dash')), (11, K('crouch'), 'io'), (15, K('fall'), 'out2'), (28, K('fall')), (43, K('dash'), 'io')], pitch=lambda n: 0 if n < 24 else 60 * ease((n - 24) / 18))]

    def fx(s, c):
        E = X()
        img = c.base()
        L = E.Layer()
        if c.n > 14:
            x, y = c.px('pepe', 'Hips')
            E.streaks(L.c, c.slow, ['ffffff', 'ffb0a0'], int(36 * c.u), 90, 0, 1080, a=.6)
            img = E.over(img, L, c.chars)
        c.shake(2 + 5 * c.u)
        return c.finish(c.motes(img, 'ember', 30, 3, None, 2))


@shot
class d05(Shot):
    """The beam."""
    bars, size, subj, rate = 1.0, 'EWS', 'whale', 2
    look = BACK
    setk = dict(rubble=.5)
    CAM = [(0, (-6.0, -46, 4.0), (0, 60, 36), 17, -5), (1, (-5.0, -42, 3.6), (0, 60, 35), 17, -5, 'lin')]
    PLANE = 90
    GO = 14

    def cast(s):
        return [B.big_whale(-200), P('apu', (0, 0, 0), 0, scale=.8)]

    def fx(s, c):
        E, f = X(), F()
        img = c.eyeglow(c.candle_glow(c.base(), 'ff4030', .5), 'whale', 'ff3020', 2)
        m = c.cam((0, 380, 338))
        k = c.n - s.GO
        if k < 0:
            L = E.Layer()
            gather(c, L, *m, 700, 4, 30)
            return c.finish(orb(c, E.over(img, L), *m, 26 + 30 * E.ease(c.n / s.GO), c.seed))
        t = np.array(c.cam((0, 4, 0)))
        u = E.snap(k / 5)
        p = np.array(m) + (t - np.array(m)) * u
        L = E.Layer()
        f.beam(L, m, p, 30, 30 + 80 * u, seed=c.seed)
        img = E.over(img, L, c.m[..., 2])
        img = orb(c, img, *m, 60, c.seed)
        if k > 4:
            L = E.Layer()
            f.blast(L, t[0], t[1], 60 + 22 * (k - 4), c.seed)
            img = E.over(img, L)
        img = c.glow(img, tuple(p), 500, 'ff4020', .7, False)
        c.bump(s.GO, 0, 40, 5)
        c.shake(10)
        return c.finish(img)


@shot
class d06(Shot):
    """Something purple lands between Apu and the light."""
    bars, size, subj, rate = .75, 'MS', 'pepe+apu', 1
    look = dict(sun=(2, 26), rim=('ffd0a0', 90, 12), shade=('5a2048', '3a1238'))
    setk = dict(rubble=.5)
    CAM = [(0, (.75, -3.3, .50), (0, 1.0, 1.15), 25, 5), (1, (.68, -2.9, .48), (0, 1.0, 1.12), 25, 5, 'lin')]
    LAND = 8

    def cast(s):
        import poses
        K = lambda q: poses.key('pepe', q)
        wide = dict(K('guard'), aims=poses.arm('Left', (.98, -.12, .16), (.97, -.18, .20)) + poses.arm('Right', (-.98, -.12, .16), (-.97, -.18, .20)) + poses.WIDE, turn={'Spine': (4, 0, 0)})
        return [P('pepe', lambda n: (0, .75, max(0, (s.LAND - n) * .5)), 0, id=1, face='grit', keys=[(0, K('fall')), (s.LAND, K('land'), 'lin'), (13, K('land')), (19, wide, 'out2'), (33, wide)]),
                P('apu', (-.25, -.55, -.40), 6, id=2, scale=.8, face='shock', aims=[('LeftArm', (.6, -.5, .3)), ('RightArm', (-.6, -.5, .3)), ('LeftForeArm', (-.1, -.4, .9)), ('RightForeArm', (.1, -.4, .9)), ('LeftUpLeg', (.30, -.90, .30)), ('RightUpLeg', (-.30, -.90, .25)), ('LeftLeg', (.05, -.55, -.83)), ('RightLeg', (-.05, -.6, -.8))])]

    def fx(s, c):
        E, f = X(), F()
        x, y = c.cam((0, 30, 9))
        bg = E.V.grad([(0, 'ff5a30'), (.5, 'ffc080'), (1, 'ff7a40')])
        k = E.ease(c.n / s.n)
        img = c.base()
        q = c.a * (1 - c.m[..., :1])                          # street behind burns out as the beam comes
        L = E.Layer()
        f.blast(L, x, y, 180 + 1100 * E.acc(c.u, 1.5), c.seed, ('ff4a28', 'ff8a40', 'ffd890', 'fffbe8'))
        img = E.over(img, L, c.chars)
        img = c.rays(img, x, y, 'ffe0b0', .5 + .5 * k, 16, 3, matte=c.chars)
        if s.LAND <= c.n < s.LAND + 14:
            u, v = c.cam((0, .75, 0))
            L = E.Layer()
            E.smoke(L.c, E.dust(5, u, v, 420, 80, (c.n - s.LAND) / 16), lit='ffe0c0', mid='e07a60', ink='5a1a38')
            img = E.over(img, L, c.chars)
        c.bump(s.LAND, 0, 30)
        c.shake(5 + 12 * c.u)
        img = c.finish(img, bloom=1.0)
        return img + (1 - img) * E.acc(np.clip((c.u - .75) / .25, 0, 1), 1.5) * .95


@shot
class d07(Shot):
    """No sound. A line drawing coming apart."""
    bars, size, subj, light, rate = 1.0, 'MS', 'pepe', 'flat', 2
    set = None
    CAM = [(0, (.3, -3.0, .9), (0, 0, 1.0), 34, 0), (1, (.3, -3.3, .9), (0, 0, 1.0), 34, 0, 'lin')]

    def cast(s):
        import poses
        w = dict(poses.key('pepe', 'guard'), aims=poses.arm('Left', (.98, -.12, .16), (.97, -.18, .20)) + poses.arm('Right', (-.98, -.12, .16), (-.97, -.18, .20)) + poses.WIDE, turn={'Spine': (4, 0, 0)})
        w2 = dict(w, turn={'Spine': (-12, 0, 0), 'Head': (-20, 0, 0)})
        return [P('pepe', (0, 0, 0), 0, id=1, face='grit', keys=[(0, w), (43, w2, 'lin')])]

    def fx(s, c):
        E, f = X(), F()
        q = c.rgb + (1 - c.a)
        img = 1 - f.inklines(q, 'ffffff', '000000', 1.4) * .92
        x, y = c.px('pepe', 'Spine1')
        g = np.random.default_rng(4)
        u = E.ease((c.n - 8) / 34)
        out = img.copy()                                       # the drawing blows toward us in strips
        for i in range(90):
            yy, xx, h, w = int(g.uniform(0, E.H - 60)), int(g.uniform(300, E.W - 400)), int(g.uniform(10, 46)), int(g.uniform(60, 300))
            t = max(0, u * 1.5 - g.uniform(0, 1))
            if t > 0:
                out[yy:yy + h, xx:xx + w] = 1
                dx, dy = int((xx - x) * t * .9), int(-t * 260 - 60 * t * g.uniform(0, 3))
                a, b = np.clip(yy + dy, 0, E.H - h), np.clip(xx + dx, 0, E.W - w)
                out[a:a + h, b:b + w] = np.minimum(out[a:a + h, b:b + w], img[yy:yy + h, xx:xx + w])
        return out * (1 - .0) + 0


@shot
class d08(Shot):
    """From far away, a second sun."""
    bars, size, subj, light, rate = 1.5, 'EWS', 'city', 'red', 4
    setk = dict(cars=False)
    CAM = [(0, (-60, -190, 120), (6, 60, 40), 26, 3), (1, (-64, -204, 126), (6, 60, 44), 26, 3, 'lin')]

    def fx(s, c):
        E, f = X(), F()
        img = c.base()
        x, y = c.cam((0, 40, 0))
        r = 760 * E.snap((c.n + 2) / 60, 2.2)
        L = E.Layer()
        for i in range(2):                                     # shock front rolling out over the roofs
            q = c.n - 6 - i * 10
            if q > 0:
                E.ring(L.c, x, y, r * 1.1 + q * 26, 60 * max(0, 1 - q / 50), 'ffe0c0', .85 * max(0, 1 - q / 50), .30, i)
        f.blast(L, x, y - r * .25, r, c.t // 2, ('6a1230', 'f0482c', 'ffb858', 'fffbe0'))
        g = np.random.default_rng(6)
        pf = []
        for i in range(34):                                    # skirt of dust
            a = i / 34 * math.pi
            rr = r * 1.12 + 60 * g.uniform(-1, 1)
            pf.append((x + math.cos(a) * rr * 1.25, y + math.sin(a) * rr * .30 + 20, r * g.uniform(.10, .19) + 6))
        E.smoke(L.c, sorted(pf, key=lambda p: p[1]), lit='ffc8a0', mid='c85a58', ink='4a1030', lw=5)
        img = E.over(img, L)
        img = c.rays(img, x, y - r * .3, 'ffd090', .55, 18, 5)
        img = c.finish(img, bloom=.9)
        c.shake(9 * math.exp(-c.n / 26))
        a = E.ease((c.sec - 1.9) / .8)
        img = img * (1 - a)
        return img + (1 - img) * max(0, 1 - c.n / 7) * .95


FALLEN = [('bonk', -5.2, 1.0, 40), ('popcat', -2.9, 2.6, 300), ('swordcat', -.7, .6, 100), ('thisisfine', 1.7, 2.4, 210), ('moodeng', 4.7, 3.4, 70), ('pudgy', 3.4, .4, 330), ('toshi', 6.9, 1.2, 20)]


@shot
class d09(Shot):
    """Ash. The camera goes past them one by one. Behind them the Great Candle goes out."""
    bars, size, subj, light, rate = 2.5, 'WS', 'fallen', 'ash', 3
    look = dict(sun=(300, 26))
    setk = dict(rubble=1.6)
    CAM = [(0, (-5.6, -4.6, 1.05), (-4.4, 4, 1.25), 30, 0), (1, (3.2, -4.6, 1.15), (3.0, 6, 1.9), 30, 0, 'io')]

    def cast(s):
        return [P(u, (x, y, 0), h, clip='die', ph=43 if u == 'popcat' else 62, sp=0, scale=1.0) for u, x, y, h in FALLEN]

    def fx(s, c):
        E = X()
        img = c.base()
        a = .55 * (1 - E.ease((c.sec - 2.0) / 1.2)) * (1 if c.sec < 1.8 or (c.n // 3) % 3 else .4)
        if a > .02:
            img = c.candle_glow(img, 'ff5040', a)
        img = c.finish(c.motes(img, 'ash', 90, 3, None, .8, 1.3))
        return img * E.ease((c.n - 2) / 16)


@shot
class d10(Shot):
    """'Pepe? Get up. Please.'"""
    bars, size, subj, light, rate = 1.75, 'MS', 'apu+pepe', 'ash', 2
    look = dict(sun=(120, 34))
    setk = dict(rubble=1.6)
    CAM = [(0, (2.0, -1.55, 1.75), (-.15, -.1, .30), 34, 0), (1, (1.75, -1.35, 1.55), (-.22, -.05, .34), 35, 0, 'lin')]

    def cast(s):
        kn = [('LeftUpLeg', (.18, -.55, -.80)), ('RightUpLeg', (-.18, -.55, -.80)), ('LeftLeg', (.05, .92, -.35)), ('RightLeg', (-.05, .92, -.35))]
        sh = lambda n: [('LeftArm', (.30, -.78, -.52)), ('RightArm', (-.30, -.78, -.52)), ('LeftForeArm', (-.10, -.86, -.48 + .10 * math.sin(n * .7))), ('RightForeArm', (.10, -.86, -.48 + .10 * math.sin(n * .7)))]
        return [P('pepe', (.0, -.85, 0), 0, clip='die', ph=43 if u == 'popcat' else 62, sp=0, id=1, face='hurt'),
                P('apu', (-.75, .15, -.30), 105, id=2, scale=.8, clip='idle', aims=lambda n: kn + sh(n if 18 < n < 60 else 18), turn=lambda n: {'Spine1': (16, 0, 0), 'Head': (6 - 10 * ease((n - 60) / 10), 0, 0)}, face=talk('d10', 'APU', 'cry'))]

    def fx(s, c):
        E = X()
        img = c.motes(c.base(), 'ash', 60, 5, None, .7, 1.2)
        img = c.finish(img)
        L = E.Layer()
        k = c.n - 6
        if 0 <= k < 60:
            z = E.V.pop(c.n, 6)
            E.text(L.c, '-99%', 1480, 330 - k * .8, 170 * z, 'ff5a5a', out='17131f', ow=20, out2='fff4dc', ow2=36, a=min(1, (60 - k) / 14), skew=.1)
        return E.over(img, L)


@shot
class d11(Shot):
    """Nowhere. 'I only did one.'"""
    bars, size, subj, light, rate = 1.5, 'WS', 'pepe', 'void', 3
    set = None
    look = dict(sun=(20, 60), lit=(.62, .80, .92), rim=('5ab0c0', 90, 4))
    CAM = [(0, (.2, -3.4, 1.0), (0, 0, .95), 34, -10), (1, (.2, -4.2, 1.0), (0, 0, .95), 34, 8, 'lin')]

    def cast(s):
        fl = [('LeftArm', (.72, .30, .50)), ('RightArm', (-.72, .30, .55)), ('LeftForeArm', (.55, -.10, .82)), ('RightForeArm', (-.55, -.05, .84)), ('LeftUpLeg', (.18, -.62, .35)), ('RightUpLeg', (-.18, -.45, .10)), ('LeftLeg', (.05, .30, .75)), ('RightLeg', (-.05, .55, .45))]
        return [P('pepe', lambda n: (0, 0, .40 - .004 * n), 70, id=1, clip='idle', sp=.4, aims=fl, pitch=-62, face=talk('d11', 'PEPE', 'sad'), turn={'Head': (-14, 0, 0)})]

    def fx(s, c):
        E = X()
        y, x = np.ogrid[0:E.H, 0:E.W]
        r = np.hypot((x - 960) / 1100, (y - 500) / 720)[..., None].astype(np.float32)
        bg = E.hexc('0e2a38') * np.clip(1 - r, 0, 1) + E.hexc('03050a')
        L = E.Layer()
        E.text(L.c, '-1', 1180, 860, 900 + c.n * 2, '12384a', a=.75, skew=.1)
        bg = E.over(bg, L)
        img = c.finish(c.motes(c.behind(None, bg), 'ash', 26, 8, c.chars, -.4, .8), vig=.5)
        return img * min(E.ease(c.n / 10), 1 - E.ease((c.n - s.n + 8) / 8) * .999)


@shot
class d12(Shot):
    """In all that dark, one light that did not go out."""
    bars, size, subj, light, rate = 2.0, 'CU', 'apu', 'ash', 2
    look = dict(sun=(8, 6), shade=('5a6a88', '36425f'), lit=(.86, 1.02, .82), rim=('7dffa0', 270, 6))
    setk = dict(rubble=1.6)
    CAM = [(0, (.25, 1.95, .62), (0, 0, .62), 34, 0), (1, (.18, 1.5, .64), (0, 0, .66), 36, 0, 'io')]
    ON = 18

    def cast(s):
        cup = [('LeftArm', (.45, -.55, -.70)), ('RightArm', (-.45, -.55, -.70)), ('LeftForeArm', (-.86, -.46, .20)), ('RightForeArm', (.86, -.46, .20)), ('LeftUpLeg', (.18, -.55, -.80)), ('RightUpLeg', (-.18, -.55, -.80)), ('LeftLeg', (.05, .92, -.35)), ('RightLeg', (-.05, .92, -.35))]
        return [P('apu', (0, 0, -.30), 0, id=1, scale=.86, clip='idle', sp=.5, aims=cup, turn=lambda n: {'Head': (16 - 20 * ease((n - 26) / 14), 0, 0)}, face=talk('d12', 'APU', 'cry', {0: 'cry', 30: 'brave'}))]

    def fx(s, c):
        E, f = X(), F()
        k = E.ease((c.n - s.ON) / 14) * (.92 + .08 * math.sin(c.n * .9))
        x, y = [(a + b) / 2 for a, b in zip(c.px('apu', 'LeftHand', 1), c.px('apu', 'RightHand', 1))]
        y -= 60
        dark = c.base() * np.array([.55, .55, .72], np.float32)
        img = dark * (1 - k) + c.base() * k
        img = c.motes(img, 'ash', 50, 9, None, .6, 1.2)
        if k > .02:
            img = c.glow(img, (x, y), 520 * k, '3aff80', .42, False)
            L = E.Layer()
            h = 92 * k
            for w, hh, col in ((40, h * 1.1, '17402a'), (32, h * 1.02, '4aff8a'), (15, h * .86, 'e8ffe0')):
                L.c.drawRect(E.skia.Rect.MakeLTRB(x - w, y - hh, x + w, y + hh * .7), E.fill(col))
            L.c.drawRect(E.skia.Rect.MakeLTRB(x - 4, y - h * 1.7, x + 4, y - h * .9), E.fill('c8ffc0'))
            img = E.over(img, L)
            img = c.motes(img, 'spark', int(22 * k), 4, None, .5, .9)
        img = c.finish(img, bloom=.8)
        return f.glint(img, x, y, (c.n - s.ON) / 16, .7, '9affb0')


@shot
class d13(Shot):
    """'Again.'"""
    bars, size, subj, light, rate = .75, 'LS', 'whale', 'ash', 2
    look = dict(haze=('2a1024', 210, .72), far=.62, sun=(200, 8), rim=('ff4a3a', 270, 6))
    setk = dict(rubble=1.6)
    CAM = [(0, (1.6, -6.0, .5), (0, 60, 44), 17, 6), (1, (1.5, -5.4, .5), (0, 60, 47), 18, 6, 'lin')]
    PLANE = 60

    def cast(s):
        return [B.big_whale(-10)]

    def fx(s, c):
        E = X()
        img = c.eyeglow(c.base(), 'whale', 'ff3020', 2.4)
        e = [np.array(c.cam(q)) for q in c.J['eyes']['whale'][:2]]
        x, y = (e[0] + e[1]) / 2 + (0, .30 * np.linalg.norm(e[1] - e[0]))
        L = E.Layer()
        gather(c, L, x, y, 900, 6, 34)
        img = orb(c, E.over(img, L), x, y, 20 + 70 * c.u, c.seed)
        c.shake(3 + 6 * c.u)
        return c.finish(c.motes(img, 'ash', 40, 4))
