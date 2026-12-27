"""Act E: Giga Chad."""
import math

import numpy as np

from core import P, Shot, acc, ease, mix, plate, shot, snap
from talk import talk
import act_b as B
import act_d as D

G = 1.15                                                      # Giga's scale
SETK = dict(rubble=1.6)


def X():
    import ecomp
    return ecomp


def F():
    import efx
    return efx


def GK(name):
    """Giga's own poses."""
    import poses
    a, L, R = poses.arm, 'Left', 'Right'
    down = a(L, (.34, .02, -.94), (.20, -.18, -.96)) + a(R, (-.34, .02, -.94), (-.20, -.18, -.96))
    q = dict(
        stand=dict(aims=down + poses.STAND, turn={'Head': (-2, 0, 0)}),
        land=dict(aims=a(L, (.60, .10, -.78), (.40, -.20, -.90)) + a(R, (-.60, .10, -.78), (-.40, -.20, -.90)) + poses.WIDE, hips=(0, 0, -.16), turn={'Spine': (12, 0, 0)}),
        stop=dict(aims=a(R, (-.20, -.97, .10), (-.05, -.99, .10), (0, -.35, .94)) + a(L, (.36, .04, -.93), (.22, -.12, -.97)) + poses.WIDE, turn={'Spine': (0, 0, -16), 'Head': (0, 0, 12)}, big={'RightHand': 1.25}),
        stopL=dict(aims=a(L, (.16, -.98, .12), (.03, -.99, .12), (0, -.35, .94)) + a(R, (-.36, .04, -.93), (-.22, -.12, -.97)) + poses.WIDE, turn={'Spine': (4, 0, 14), 'Head': (4, 0, -8)}, big={'LeftHand': 1.35}),
        flick0=dict(aims=a(R, (-.05, -.90, -.10), (.55, -.70, .30)) + a(L, (.36, .04, -.93), (.22, -.12, -.97)) + poses.WIDE, turn={'Spine': (4, 0, -26), 'Head': (0, 0, 20)}, big={'RightHand': 1.25}),
        flick1=dict(aims=a(R, (-.72, -.30, .62), (-.45, -.10, .88)) + a(L, (.36, .04, -.93), (.22, -.12, -.97)) + poses.WIDE, turn={'Spine': (-6, 0, 24), 'Head': (-4, 0, -18)}, big={'RightHand': 1.25}),
        down=dict(aims=down + poses.STAND, turn={'Head': (20, 0, 0), 'Spine': (4, 0, 0)}),
        offer=dict(aims=a(R, (-.20, -.66, -.72), (.02, -.78, -.62), (.0, -.86, -.50)) + a(L, (.34, .02, -.94), (.20, -.18, -.96)) + poses.STAND, turn={'Head': (18, 0, 0), 'Spine': (16, 0, 0)}, big={'RightHand': 1.2}),
    )[name]
    return dict(clip='idle', ph=20, **q)


@shot
class e01(Shot):
    """Apu's eyes: the second beam, straight down."""
    bars, size, subj, light, rate = .75, 'POV', 'beam', 'ash', 2
    look = dict(haze=('2a1024', 210, .72), far=.62, sun=(200, 8))
    setk = SETK
    CAM = [(0, (0, -1.0, .75), (0, 60, 46), 17, -4), (1, (0, -.8, .75), (0, 60, 46), 17, 5, 'lin')]
    PLANE = 60

    def cast(s):
        return [B.big_whale(-10)]

    def fx(s, c):
        E, f = X(), F()
        img = c.eyeglow(c.base(), 'whale', 'ff3020', 2)
        e = [np.array(c.cam(q)) for q in c.J['eyes']['whale'][:2]]
        m = (e[0] + e[1]) / 2 + (0, .30 * np.linalg.norm(e[1] - e[0]))
        u = E.acc((c.n - 3) / 28, 1.7)
        L = E.Layer()
        q = m + (np.array([960, 1900]) - m) * min(1, .1 + u * 1.6)
        f.beam(L, m, q, 50, 60 + 2600 * u, seed=c.seed)
        if q[1] < 1500:                                        # its head: a ball of fire, not a cut end
            f.blast(L, q[0], q[1], 50 + 1500 * u, c.seed, ('d01c2c', 'ff5a30', 'ffc060', 'fffbe8'))
        E.focus(L.c, 960, 560, c.slow, 'ff5a30', 60, 700, 200, a=.6)
        img = c.glow(E.over(img, L), (960, 600), 300 + 1300 * u, 'ff5028', .75, False)
        c.shake(5 + 16 * u)
        img = c.finish(img, bloom=.9)
        return img


@shot
class e02(Shot):
    """Two bare feet."""
    bars, size, subj, light, rate = .75, 'ECU', 'giga', 'ash', 1
    look = dict(sun=(10, 30), rim=('ffc090', 90, 9), lit=(1.1, .82, .72))
    setk = SETK
    CAM = [(0, (.65, -1.6, .16), (0, 0, .34), 26, 9), (1, (.60, -1.45, .15), (0, 0, .36), 26, 9, 'lin')]
    LAND = 5

    def cast(s):
        return [P('giga', lambda n: (0, 0, max(0, (s.LAND - n) * .7)), 0, id=1, scale=G, face='serious', keys=[(0, GK('stand')), (s.LAND, GK('land'), 'lin'), (12, GK('land')), (33, GK('stand'))])]

    def fx(s, c):
        E = X()
        img = c.base()
        k = c.n - s.LAND
        if k >= 0:
            x, y = c.cam((0, 0, 0))
            L = E.Layer()
            g = np.random.default_rng(5)
            for i in range(13):                                # the road breaks
                a = i / 13 * 6.283 + g.uniform(-.2, .2)
                p = [(x, y)]
                for j in range(1, 6):
                    r = j * 170 * E.snap((k + 1) / 5)
                    p.append((x + math.cos(a + g.uniform(-.15, .15)) * r * 1.3, y + math.sin(a + g.uniform(-.15, .15)) * r * .34))
                for w in (15, 7):
                    for u, v in zip(p, p[1:]):
                        L.c.drawLine(*map(float, u), *map(float, v), E.stroke('120c1c' if w == 15 else '3a2a48', w))
            img = E.over(img, L, c.chars)
            L = E.Layer()
            E.V.debris(L, 3, x, y - 20, k / 26, 26, 1000, 640, 34)
            E.smoke(L.c, E.dust(8, x, y + 40, 1000, 150, k / 28, 13), lit='d8c8d4', mid='8a7488', ink='2a1c30')
            E.ring(L.c, x, y, 200 + 150 * k, 50 * max(0, 1 - k / 9), 'fff0e0', 1, .24)
            z = E.V.pop(c.n, s.LAND + 1)
            img = E.over(img, L, c.chars * (1 if k > 3 else 0))
            L = E.Layer()
            E.big(L, 'ドンッ', 1620, 250, 210 * z, 'fff3cf', out2='e8433f', rot=8)
            img = E.over(img, L)
        c.bump(s.LAND, 0, 70, 4)
        return c.finish(img)


@shot
class e03(Shot):
    """One hand."""
    bars, size, subj, light, rate = 1.75, 'WS', 'giga', 'ash', 2
    look = dict(sun=(8, 22), rim=('ffe0b0', 100, 12), lit=(1.25, .92, .78), shade=('6a3a58', '3e1c40'))
    setk = SETK
    CAM = [(0, (-3.7, -1.25, .55), (0, -.05, 1.25), 25, -7), (1, (-3.2, -1.9, .50), (0, .10, 1.30), 25, -3, 'lin')]

    def cast(s):
        return [P('giga', (0, 0, 0), 0, id=1, scale=G, face='serious', keys=[(0, GK('stopL')), (76, GK('stopL'))]),
                P('apu', (-.35, -1.75, -.35), 0, id=2, scale=.8, face='shock', clip='idle', aims=[('LeftUpLeg', (.30, -.90, .30)), ('RightUpLeg', (-.30, -.90, .25)), ('LeftLeg', (.05, -.55, -.83)), ('RightLeg', (-.05, -.6, -.8)), ('LeftArm', (.6, -.5, .3)), ('RightArm', (-.6, -.5, .3)), ('LeftForeArm', (-.1, -.4, .9)), ('RightForeArm', (.1, -.4, .9))])]

    def fx(s, c):
        E, f = X(), F()
        img = c.base()
        h = np.array(c.j('giga', 'LeftHand', 1)) + (0, .16, 0)
        p, far = np.array(c.cam(h)), np.array(c.cam(h + (0, 14, 6)))
        L = E.Layer()
        if s.seg(c.n)[0] < 2:
            f.beam(L, far, p + (far - p) * .02, 330, 250, seed=c.seed)
        else:                                                  # seen from behind him: the whole mouth of it, coming straight at us
            for i, (r, h_) in enumerate(((900, '7a1420'), (700, 'd8301f'), (520, 'ff7a30'), (360, 'ffc070'), (230, 'fff0d0'))):
                E.burst(L.c, p[0], p[1] - 20, r * (1 + .03 * math.sin(c.seed + i)), c.seed + i, cols=(h_, h_, h_), n=26)
        img = E.over(img, L, c.m[..., 1])
        L = E.Layer()
        f.blast(L, p[0] - 110, p[1], 215, c.seed, ('ff3a28', 'ff8a40', 'ffd890', 'fffbe8'))
        img = E.over(img, L, c.m[..., 1])
        L = E.Layer()                                          # it splits on his palm and runs past him
        g = np.random.default_rng(c.seed)
        for i in range(15):
            a = -1.25 + 2.5 * i / 14
            q = h + np.array([math.sin(a) * 1.5, -5.5, math.cos(a) * 1.7 * (1 if abs(a) < 1.3 else .2)]) * g.uniform(.85, 1.2)
            m = h + np.array([math.sin(a) * 1.05, -.6, math.cos(a) * 1.15])
            w3 = [h * (1 - t) ** 2 + (2 * m - (h + q) / 2) * 2 * t * (1 - t) + q * t * t for t in np.linspace(1, .03, 22)]     # one smooth curve round him
            f.ribbon(L, c, w3, .055, ('ff3028', 'ff9a50'))
            f.ribbon(L, c, w3, .022, ('ffd890', 'fff6d8'))
        img = E.over(img, L, c.m[..., 1] * (1 - 0))
        img = c.glow(img, tuple(p), 380, 'ffa060', .42, False)
        L = E.Layer()
        E.V.burst(L.c, p[0] - 40, p[1], 120, c.seed, cols=('ff5a30', 'ffd090', 'ffffff'), n=15) if hasattr(E.V, 'burst') else E.burst(L.c, p[0] - 40, p[1], 120, c.seed, cols=('ff5a30', 'ffd090', 'ffffff'), n=15)
        img = E.over(img, L, c.m[..., 1] )
        c.shake(7)
        img = c.finish(c.motes(img, 'ember', 60, 7, None, 3), bloom=.8)
        return img + (1 - img) * max(0, 1 - c.n / 6) * .8


@shot
class e04(Shot):
    """He is not impressed."""
    bars, size, subj, light, rate = .75, 'CU', 'giga', 'ash', 2
    look = dict(sun=(12, 24), rim=('ffc890', 60, 9), lit=(1.2, .95, .84), shade=('7a4a68', '4a2648'))
    setk = SETK
    CAM = [(0, (-.72, .95, 1.66), (0, .05, 1.78), 44, 4), (1, (-.66, .85, 1.66), (0, .05, 1.79), 44, 4, 'lin')]

    def cast(s):
        return [P('giga', (0, 0, 0), 0, id=1, scale=G, face='serious', keys=[(0, GK('stand')), (33, GK('stand'))])]

    def fx(s, c):
        E = X()
        L = E.Layer()
        E.streaks(L.c, c.t, ['ff5a30', 'ffb070', 'fff0d0'], 34, 4, 0, 1080, (4, 40), a=.6)
        img = E.over(c.base(), L, c.chars)
        c.shake(4)
        return c.finish(c.motes(img, 'ember', 50, 2, None, 3))


@shot
class e05(Shot):
    """Flick."""
    bars, size, subj, light, rate = .75, 'WS', 'giga', 'ash', 1
    look = dict(sun=(20, 30), rim=('ffc890', 90, 9), lit=(1.2, .95, .84))
    setk = SETK
    HIT = 9
    CAM = [(0, (1.9, -3.9, .40), (0, .6, 1.6), 21, 6), (.3, (1.9, -3.8, .40), (0, .6, 1.7), 21, 6), (1, (1.8, -3.9, .36), (0, .8, 2.7), 20, -4, 'out2')]

    def cast(s):
        return [P('giga', (0, 0, 0), 0, id=1, scale=G, face='serious', keys=[(0, GK('stop')), (6, GK('flick0'), 'io'), (11, GK('flick1'), 'out'), (33, GK('flick1'))])]

    def fx(s, c):
        E, f = X(), F()
        img = c.base()
        k = c.n - s.HIT
        L = E.Layer()
        h = np.array(c.px('giga', 'RightHand', 1))
        far = h + (np.array(c.cam((0, 60, 34))) - h) * 3
        if k < 2:
            f.beam(L, far, h, 70, 190, seed=c.seed)
            f.blast(L, h[0], h[1], 120, c.seed, ('ff3a28', 'ff8a40', 'ffd890', 'fffbe8'))
            img = c.glow(E.over(img, L, c.m[..., 1]), tuple(h), 420, 'ff8a50', .8, False)
        else:
            sky = np.array([1560, -160.0])
            u = min(1, (k - 1) / 7)
            f.beam(L, h + (sky - h) * max(0, (k - 5) / 12), h + (sky - h) * u, 100 * max(0, 1 - k / 20), 170 * max(0, 1 - k / 20), seed=c.seed)
            img = E.over(img, L, c.m[..., 1])
            if k > 6:
                L = E.Layer()
                f.blast(L, 1500, 130, 330 * E.snap((k - 6) / 10), c.seed)
                img = c.glow(E.over(img, L, c.a[..., 0]), (1500, 130), 700, 'ff6a30', .7, False)
        L = E.Layer()
        z = E.V.pop(c.n, s.HIT + 1)
        if z:
            E.big(L, 'ペシッ', 430, 300, 210 * z, 'fff3cf', out2='2a3a6a', rot=-9)
        c.bump(s.HIT, 36, -30, 4)
        return c.finish(E.over(img, L))


@shot
class e06(Shot):
    """From the ground he is as tall as the towers. 'You did one damage.'"""
    bars, size, subj, light, rate = 1.5, 'MS', 'giga', 'ash', 2
    look = dict(sun=(200, 40), rim=('9fc8e0', 90, 7), lit=(.98, .95, 1.0))
    setk = SETK
    CAM = [(0, (.45, -1.75, .24), (0, 0, 1.30), 23, -6), (1, (.40, -1.6, .22), (0, 0, 1.34), 23, -6, 'lin')]

    def cast(s):
        return [P('giga', (0, 0, 0), lambda n: 180 + 120 * (1 - ease((n + 6) / 16)), id=1, scale=G, face=talk('e06', 'GIGA', 'serious'), keys=[(0, GK('stand')), (14, GK('down'), 'io'), (66, GK('down'))])]

    def fx(s, c):
        E = X()
        img = c.motes(c.base(), 'ash', 50, 12, c.chars, .7, 1.2)
        return c.finish(img)


@shot
class e07(Shot):
    """'Yeah. I know.'"""
    bars, size, subj, light, rate = 1.0, 'MCU', 'pepe', 'ash', 2
    look = dict(sun=(330, 44))
    setk = SETK
    CAM = [(0, (.40, 1.05, 1.60), (0, -.15, .52), 32, -9), (1, (.36, .95, 1.48), (0, -.15, .54), 32, -9, 'lin')]

    def cast(s):
        up = [('LeftArm', (.55, .62, -.55)), ('RightArm', (-.55, .62, -.55)), ('LeftForeArm', (.10, .20, -.97)), ('RightForeArm', (-.10, .20, -.97)), ('LeftUpLeg', (.25, -.96, .05)), ('RightUpLeg', (-.25, -.96, .10)), ('LeftLeg', (.05, -.85, -.50)), ('RightLeg', (-.05, -.70, -.70))]
        return [P('pepe', (0, 0, -.42), 15, id=1, clip='idle', sp=.5, aims=up, turn=lambda n: {'Spine1': (-10, 0, 0), 'Head': (-16 + 9 * ease((n - 6) / 14), 0, 0)}, face=talk('e07', 'PEPE', 'hurt', {0: 'hurt', 6: 'sad'}))]

    def fx(s, c):
        return c.finish(c.motes(c.base(), 'ash', 40, 14, None, .7, 1.2))


@shot
class e08(Shot):
    """The chin. The little plaster on the chin."""
    bars, size, subj, light, rate = 1.75, 'CU', 'giga', 'ash', 2
    look = dict(sun=(205, 34), rim=('9affb0', 60, 7), lit=(1.02, .98, .98))
    setk = SETK
    CAM = [(0, (.62, -1.25, 1.42), (0, 0, 1.66), 34, -4), (.5, (.55, -1.05, 1.44), (0, 0, 1.68), 36, -4, 'lin'), (1, (.42, -.72, 1.52), (.01, 0, 1.66), 44, -4, 'io')]

    def cast(s):
        return [P('giga', (0, 0, 0), 176, id=1, scale=G, face=talk('e08', 'GIGA', 'serious', {0: 'serious', 52: 'smirk'}), keys=[(0, GK('down')), (14, dict(GK('down'), turn={'Head': (8, 0, -6)}), 'io'), (77, dict(GK('down'), turn={'Head': (4, 0, -6)}))])]

    def fx(s, c):
        E, f = X(), F()
        img = c.motes(c.base(), 'ash', 40, 16, c.chars, .7, 1.2)
        a, b = np.array(c.j('giga', 'Head', 0)), np.array(c.j('giga', 'Head', 1))
        e = c.J['eyes']['giga']
        fw = np.array(e[2])
        up = (b - a) / np.linalg.norm(b - a)
        ch = (np.array(e[0]) + np.array(e[1])) / 2 - up * .098 * G + fw * .10
        x, y = c.cam(ch)
        z = c.cam.scale(ch)
        L = E.Layer()
        L.c.save()
        x, y = x + .052 * z, y - .012 * z                      # on the jaw, not over its edge
        L.c.translate(x, y)
        L.c.rotate(-24 - 4)
        w, h = .036 * z, .0135 * z
        rr = E.skia.RRect.MakeRectXY(E.skia.Rect.MakeLTRB(-w, -h, w, h), h, h)
        L.c.drawRRect(rr, E.stroke('17131f', 5))
        L.c.drawRRect(rr, E.fill('f0c8a0'))
        L.c.drawRect(E.skia.Rect.MakeLTRB(-w * .34, -h, w * .34, h), E.fill('ffe8d0'))
        for i in (-1, 1):
            L.c.drawCircle(i * w * .15, 0, h * .14, E.fill('c89878'))
        L.c.restore()
        img = c.finish(E.over(img, L))
        return f.glint(img, x, y, (c.n - 48) / 16, .55, 'ffffff')


@shot
class e09(Shot):
    """A hand."""
    bars, size, subj, light, rate = 1.25, 'MS', 'giga+pepe', 'ash', 2
    look = dict(sun=(200, 36), rim=('9affb0', 90, 8))
    setk = SETK
    CLASP = 26
    CAM = [(0, (-3.9, -1.35, .80), (-.2, -.80, .98), 33, 3), (.45, (-3.7, -1.30, .80), (-.2, -.80, .98), 33, 3, 'lin'), (1, (-2.75, -1.15, .95), (-.2, -.84, 1.12), 33, -3, 'out2')]

    def cast(s):
        import poses
        C_ = s.CLASP
        si = [('LeftUpLeg', (.25, -.96, .05)), ('RightUpLeg', (-.25, -.96, .10)), ('LeftLeg', (.05, -.85, -.50)), ('RightLeg', (-.05, -.70, -.70))]
        a = dict(clip='idle', ph=0, aims=[('LeftArm', (.55, .62, -.55)), ('RightArm', (-.55, .62, -.55)), ('LeftForeArm', (.10, .20, -.97)), ('RightForeArm', (-.10, .20, -.97))] + si, turn={'Head': (-24, 0, 0)}, hips=(0, 0, -.42))
        b = dict(clip='idle', ph=0, aims=[('LeftArm', (.55, .62, -.55)), ('LeftForeArm', (.10, .20, -.97)), ('RightArm', (-.02, -.72, .70)), ('RightForeArm', (.06, -.74, .68))] + si, turn={'Head': (-28, 0, 0), 'Spine1': (12, 0, 0)}, hips=(0, 0, -.26))
        u = dict(clip='idle', ph=0, aims=poses.arm('Right', (-.05, -.78, .60), (.08, -.82, .55)) + poses.arm('Left', (.40, .10, -.91), (.18, -.20, -.96)) + poses.STAND, turn={'Head': (-14, 0, 0)}, hips=(0, 0, -.09))
        return [P('giga', (0, 0, 0), 180, id=1, scale=G, face=lambda n: 'serious' if n < C_ else 'smirk', keys=[(0, GK('down')), (12, GK('offer'), 'io'), (C_, GK('offer')), (C_ + 10, dict(GK('offer'), turn={'Head': (12, 0, 0), 'Spine': (4, 0, 0)}), 'io')]),
                P('pepe', lambda n: (-.50, mix(-1.40, -1.06, ease((n - 14) / 10)) + .10 * ease((n - C_ - 1) / 10), 0), 0, id=2, face=lambda n: 'sad' if n < 14 else 'calm' if n < C_ + 4 else 'smile', keys=[(0, a), (14, a), (C_ - 2, b, 'io'), (C_ + 2, b), (C_ + 12, u, 'io'), (55, u)])]

    def fx(s, c):
        E, f = X(), F()
        img = c.motes(c.base(), 'ash', 30, 18, c.chars, .7, 1.2)
        k = c.n - s.CLASP
        if k >= 0:
            x, y = [(a + b) / 2 for a, b in zip(c.px('giga', 'RightHand', 1), c.px('pepe', 'RightHand', 1))]
            img = c.rays(img, x, y, '7dffa0', .7 * math.exp(-k / 26), 16, 3, .01)
            img = c.glow(img, (x, y), 260 + 26 * k, '4aff8a', .75 * math.exp(-k / 30), False)
            L = E.Layer()
            E.ring(L.c, x, y, 60 + 70 * k, 40 * max(0, 1 - k / 14), 'd8ffc8', 1, 1.0)
            E.sparks(L.c, x, y, 4, k / 26, 22, 760, 'b8ffb0', 13, 40)
            z = E.V.pop(c.n, s.CLASP)
            if z and k < 18:
                E.big(L, 'ガシッ', 520, 300, 190 * min(z, 1.25), 'fff3cf', out2='1f9a4c', rot=-8)
            img = E.over(img, L)
            img = c.motes(img, 'spark', 40, 6, None, 1.4)
        c.bump(s.CLASP, 0, 20, 3)
        return c.finish(img)
