"""Act B: Paper Hands. The memes hold the street."""
import math

import numpy as np

from core import P, Shot, acc, ease, mix, plate, shot, snap
from talk import talk

RED = '2a0d1c'


def X():
    import ecomp
    return ecomp


def F():
    import efx
    return efx


def big_whale(z=-300, **k):
    """The Whale standing behind the city, as seen from the street."""
    d = dict(scale=420, id=19, sp=.4)
    d.update(k)
    return P('whale', (0, 640, z), 180, **d)


BACK = dict(haze=('6a1430', 210, .82), far=.62)


def ph(name, pos, h, **k):
    """A Paper Hand."""
    d = dict(shadow='ff2030', clip='run', sp=1.3)
    d.update(k)
    return P('wojak', pos, h, name=name, **d)


REACH = [('LeftArm', (.35, -.90, .05)), ('RightArm', (-.35, -.90, .15)), ('LeftForeArm', (.05, -.95, .20)), ('RightForeArm', (-.05, -.95, .05))]


def horde(n, x0, x1, y0, y1, h=180, v=(0, -.16), seed=3, pre='w', aims=REACH, **k):
    """n Paper Hands spread over a patch of street, all running with velocity v (metres a frame)."""
    g = np.random.default_rng(seed)
    out = []
    for i in range(n):
        a, b = x0 + (x1 - x0) * ((i * .618) % 1), y0 + (y1 - y0) * (i + g.uniform(.1, .9)) / n
        q, s = int(g.integers(0, 18)), g.uniform(.92, 1.12)
        out.append(ph(f'{pre}{i}', (lambda f, a=a, b=b: (a + v[0] * f, b + v[1] * f, 0)), h + g.uniform(-10, 10), ph=q, sp=g.uniform(1.2, 1.5), scale=s, aims=aims if i % 3 else ()))
    return out


def eyes(c, img, size=1.0, trail=0):
    for k in c.J['eyes']:
        if k[0] in 'wv' and k[1:].isdigit():
            for p in c.eye(k):
                z = c.cam.scale(c.j(k, 'Head')) / 900 * size
                img = one_eye(c, img, p, max(.22, min(3, z)), trail)
    return img


def one_eye(c, img, p, z, trail=0):
    E = X()
    if not (0 <= p[0] < E.W and 0 <= p[1] < E.H):
        return img
    img = c.glow(img, p, 52 * z, 'ff2030', .8, False)
    L = E.Layer()
    L.c.drawPath(E.poly([(p[0] - 24 * z, p[1] - 5 * z), (p[0], p[1] - 12 * z), (p[0] + 24 * z, p[1] - 4 * z), (p[0], p[1] + 12 * z)]), E.fill('ff3038'))
    L.c.drawOval(E.skia.Rect.MakeLTRB(p[0] - 10 * z, p[1] - 6 * z, p[0] + 10 * z, p[1] + 6 * z), E.fill('fff0d0'))
    if trail:
        L.c.drawPath(E.poly([(p[0], p[1] - 7 * z), (p[0] + trail * z, p[1] - 3 * z), (p[0], p[1] + 7 * z)]), E.fill('ff3038', .55))
    return E.over(img, L)


@shot
class b01(Shot):
    """Everybody runs. What comes behind them does not need to hurry."""
    bars, size, subj = 1.5, 'WS', 'crowd'
    look = BACK
    setk = dict(rubble=.4)
    CAM = [(0, (1.6, -8.0, .55), (0, 12, 4.2), 24, -4), (1, (1.0, -7.2, .55), (0, 12, 4.4), 24, 3, 'lin')]
    HAND = .03

    def cast(s):
        who = ('cate', 'toshi', 'michi', 'slerf', 'zcat', 'lmao', 'pnut', 'pippin')
        x = (-2.6, 1.7, -.6, 3.3, -4.2, .7, 2.6, -1.8)
        y = (2.6, 3.4, 4.6, 5.2, 5.8, 6.8, 7.4, 8.2)
        return [P(u, (lambda f, a=a, b=b, k=k: (a + .1 * math.sin(f * .2 + k), b - .115 * f, 0)), 180, clip='run', ph=k * 5, sp=1.35 + .05 * (k % 3), scale=.95) for k, (u, a, b) in enumerate(zip(who, x, y))] + \
            horde(11, -5.6, 5.6, 12.5, 22, v=(0, -.13)) + [big_whale()]

    def fx(s, c):
        E = X()
        img = eyes(c, c.candle_glow(c.base(), 'ff4030', .5))
        img = c.eyeglow(img, 'whale', 'ff3020', 1.3)
        c.shake(4)
        return c.finish(c.motes(img, 'ember', 40, 1, None, 1.2))


@shot
class b02(Shot):
    """Long lens: a wall of them."""
    bars, size, subj = .75, 'MS', 'horde'
    CAM = [(0, (.3, -16, .8), (0, 6, 1.25), 120, 3), (1, (.3, -15, .8), (0, 6, 1.28), 120, 3, 'lin')]

    def cast(s):
        return horde(12, -2.6, 2.6, 2.0, 13, v=(0, -.10), seed=8)

    def fx(s, c):
        img = eyes(c, c.base(), .85)
        c.shake(5)
        return c.finish(c.motes(img, 'ember', 30, 2, None, 1.5, 1.4))


@shot
class b03(Shot):
    """Apu down, hands closing over him."""
    bars, size, subj = 1.25, 'MS', 'apu'
    look = dict(sun=(20, 50))
    CAM = [(0, (.50, 3.5, 1.75), (-.02, 0, .52), 32, 9), (1, (.36, 2.9, 1.62), (-.02, 0, .52), 32, 6, 'lin')]
    HAND = .012

    def cast(s):
        back = [('LeftArm', (.55, .55, -.62)), ('RightArm', (-.55, .55, -.62)), ('LeftUpLeg', (.30, -.90, .30)), ('RightUpLeg', (-.30, -.90, .25)), ('LeftLeg', (.05, -.55, -.83)), ('RightLeg', (-.05, -.60, -.80))]
        g = [(-1.05, 1.75, 150), (1.10, 1.95, 208), (-1.7, .3, 110), (1.75, .1, 255), (-.95, -1.7, 30), (.9, -1.9, 335)]
        return [P('apu', (0, 0, -.44), 8, scale=.85, clip='idle', aims=back, turn=lambda n: {'Head': (-16, 0, 7 * math.sin(n * .9)), 'Spine1': (-10, 0, 0)}, face='cry')] + \
            [ph(f'w{i}', (lambda f, a=a, b=b: (a * (1 - .006 * f), b * (1 - .008 * f), 0)), h, clip='walk', ph=i * 7, sp=.7, aims=REACH, pitch=6, scale=1.05) for i, (a, b, h) in enumerate(g)]

    def fx(s, c):
        E = X()
        img = eyes(c, c.base(), 1.0)
        L = E.Layer()
        x, y = c.px('apu', 'Head')
        E.focus(L.c, x, y, c.slow, '1c0818', 46, 640, 200, a=.6)
        return c.finish(E.over(img, L, c.chars))


@shot
class b04(Shot):
    """A shadow falls the other way. A bat."""
    bars, size, subj, rate = .5, 'CU', 'bonk', 2
    look = dict(sun=(25, 40), rim=('ffe08a', 130, 8))
    CAM = [(0, (.75, 1.25, .92), (-.05, 0, 1.18), 42, 9), (1, (.66, 1.05, .92), (-.05, 0, 1.20), 42, 6, 'out2')]

    def cast(s):
        return [P('bonk', (0, 0, 0), 0, clip='ready', ph=6, sp=.6)]

    def fx(s, c):
        img = c.motes(c.base(), 'ember', 30, 4)
        return F().glint(c.finish(img), 1330, 250, (c.n - 4) / 14, 1.1, 'ffe9a0')


@shot
class b05(Shot):
    """BONK."""
    bars, size, subj = 1.25, 'WS', 'bonk'
    look = dict(sun=(120, 36))
    rate = 1
    HIT = 15
    CAM = [(0, (3.4, .55, .65), (.0, .8, 1.10), 26, -5), (.35, (3.1, .55, .60), (0, .85, 1.10), 26, -5), (1, (2.8, .35, .55), (0, 1.0, 1.25), 26, 4, 'out2')]

    def cast(s):
        H = s.HIT
        t = lambda n: 4 + (n * .35 if n < 8 else 2.8 + (n - 8) * 1.45 if n < H + 5 else 2.8 + (H - 3) * 1.45 + (n - H - 5) * .4)
        fly = lambda n: max(0, n - H - 3)
        return [P('bonk', lambda n: (0, mix(-1.4, 0, snap(n / 8)), .25 * math.sin(math.pi * min(1, n / 8))), 0, clip='attack1', ph=t, scale=1.05),
                ph('w0', lambda n: (0, 1.25 + fly(n) * .55, fly(n) * .42), lambda n: 180 + fly(n) * 24, clip='hit', ph=lambda n: min(9, max(0, n - H) * 1.2), pitch=lambda n: -fly(n) * 30, scale=1.1),
                ph('w1', (-1.6, 2.7, 0), 170, clip='ready', aims=REACH), ph('w2', (.5, 4.0, 0), 185, clip='ready', aims=REACH)]

    def fx(s, c):
        E, H = X(), s.HIT
        x, y = c.px('w0', 'Head')
        k = c.n - H
        if k in (0, 1):
            return E.V.impact(c, x, y, hot='ffd23a' if k else 'ffffff', seed=k)
        img = eyes(c, c.base())
        L = E.Layer()
        if 2 <= k < 26:
            hx, hy = c.cam((0, 1.2, 1.55))
            if k < 7:
                E.burst(L.c, hx, hy, 330 * E.snap(k / 5), c.seed)
            E.ring(L.c, hx, hy, 180 + 90 * k, 44 * max(0, 1 - k / 14), 'fff0b0', 1, .9, 1)
            E.sparks(L.c, hx, hy, 3, k / 24, 18, 760, 'ffe08a', 14)
            img = E.over(img, L)
            L = E.Layer()
        z = E.V.pop(c.n, H + 2)
        if z:
            E.big(L, 'BONK!', 610, 300, 330 * z, 'ffe23a', out2='e8433f', rot=-9, face='en')
            E.big(L, 'ゴン', 1560, 830, 230 * z, 'fff3cf', out2='e8433f', rot=8)
        c.bump(H, -30, -40, 4)
        if k >= 2:
            c.shake(12 * math.exp(-k / 9))
        return c.finish(E.over(img, L))


@shot
class b06(Shot):
    """...and he is a star now."""
    bars, size, subj, rate = .75, 'EWS', 'sky', 2
    set = None
    CAM = [(0, (0, 0, 1), (100, 34, 46), 40, -8)]

    def cast(s):
        return [ph('w0', lambda n: (20 + n * 4.2, 6 + n * 1.35, 9 + n * 2.05 - n * n * .012), lambda n: n * 31, clip='hit', ph=5, pitch=lambda n: n * 37)]

    def fx(s, c):
        E = X()
        img = c.base()
        a = c.px('w0', 'Hips')
        if c.n < 22:
            L = E.Layer()
            p0 = c.cam((20, 6, 9))
            E.V.swoosh(L, p0, a, 26, .06, 'fff0e0', None, 1)
            img = E.over(img, L, c.chars)
        k = (c.n - 20) / 12
        if k > 0:
            img = img * 1.0
            img = F().glint(img, *c.cam((20 + 22 * 4.2, 6 + 22 * 1.35, 9 + 22 * 2.05 - 5.8)), k, .75, 'fff0b0')
        L = E.Layer()
        if c.n > 21:
            E.big(L, 'キラーン', 560, 790, 150, 'fff3cf', out2='5a2a8a', rot=-6)
        return c.finish(E.over(img, L))


@shot
class b07(Shot):
    """Popcat: every pop is a wall of air."""
    bars, size, subj, rate = 1.25, 'MS', 'popcat', 2
    look = dict(sun=(150, 38))
    POPS = (8, 16, 24, 30)
    CAM = [(0, (1.7, 2.4, .62), (-.35, 0, 1.05), 26, 6), (1, (1.45, 2.0, .60), (-.35, 0, 1.08), 26, 6, 'lin')]

    def cast(s):
        k = lambda n: max([0] + [math.exp(-(n - f) / 3) for f in s.POPS if n >= f])
        return [P('popcat', (-.55, -.2, 0), 28, clip='ready', turn=lambda n: {'Head': (-14 * k(n) + 6, 0, 0), 'Spine1': (-10 * k(n) + 5, 0, 0)}),
                ph('w1', lambda n: (.55 + .10 * max(0, n - 8), 2.3 + .13 * max(0, n - 8), .012 * max(0, n - 8) ** 1.5), 200, clip='hit', ph=lambda n: min(9, max(0, n - 8)), pitch=lambda n: -4 * max(0, n - 8))]

    def fx(s, c):
        E = X()
        img = eyes(c, c.base())
        x, y = c.px('popcat', 'Head')
        y -= .16 * c.cam.scale(c.j('popcat', 'Head'))
        x += .19 * c.cam.scale(c.j('popcat', 'Head'))           # the mouth, not the ear
        L = E.Layer()
        for i, f in enumerate(s.POPS):
            k = c.n - f
            if 0 <= k < 14:
                for j in range(2):
                    r = (k - j * 2.2) * 105 + 60
                    if r > 0:
                        E.ring(L.c, x + r * .28, y - r * .02, r, 26 * (1 - k / 14), ('ffffff', 'ffd0e8', 'ff9ac8')[j], 1 - k / 14, 1.0, i + j)
                c.zoom *= 1 + .035 * math.exp(-k / 2.5)
            z = E.V.pop(c.n, f, 11)
            if z:
                q = ((330, 260), (1520, 300), (1610, 780), (380, 800))[i]
                E.big(L, 'ポンッ', *q, 190 * min(z, 1.12), 'ffffff', out2='ff4a9a', rot=(-10, 8, -6, 10)[i])
        img = E.over(img, L, c.m[..., 1] * .0)
        return c.finish(img)


@shot
class b08(Shot):
    """From above: a ring of them, one cat in the middle."""
    bars, size, subj, rate = 1.0, 'WS', 'swordcat', 2
    look = dict(sun=(70, 34))
    CAM = [(0, (0, -.5, 7.6), (0, 0, .3), 32, 0), (1, (0, -.5, 6.6), (0, 0, .3), 32, 16, 'lin')]

    def cast(s):
        o = []
        for i in range(12):
            a = i / 12 * 6.283 + (.13 if i % 2 else 0)
            r = 3.5 + (i % 3) * .5
            o.append(ph(f'w{i}', (lambda f, a=a, r=r: (math.sin(a) * (r - .046 * f), math.cos(a) * (r - .046 * f), 0)), math.degrees(a) + 180, ph=i * 5, aims=REACH))
        return [P('swordcat', (0, 0, 0), 180, clip='ready', sp=.6)] + o

    def fx(s, c):
        E = X()
        img = c.base()
        L = E.Layer()
        E.focus(L.c, 960, 540, c.slow, '1c0818', 60, 700, 160, a=.7)
        return c.finish(E.over(img, L, c.chars))


@shot
class b09(Shot):
    """Black. White cuts."""
    bars, size, subj, light, rate, plates = .75, 'GFX', 'cuts', 'void', 1, False
    set = None

    def fx(s, c):
        E = X()
        f = F()
        img = E.np.zeros((E.H, E.W, 3), E.np.float32) + E.hexc('07060c')
        L = E.Layer()
        C_ = [((-60, 860), (1980, 180)), ((1980, 940), (-60, 260)), ((240, -60), (1500, 1140)), ((-60, 520), (1980, 610)), ((1640, -60), (420, 1140)), ((-60, 200), (1980, 760))]
        for i, (a, b) in enumerate(C_):
            k = c.n - 3 - i * 3
            if k >= 0:
                f.cut(L, a, b, 15 * max(.25, 1 - k / 26), E.snap((k + 1) / 4), 'ffffff', 'ff3a50')
        if c.n > 5:
            x = E.mix(-200, 2200, E.snap((c.n - 5) / 20, 2))
            E.sparks(L.c, x, 540, 4, .3, 12, 260, 'ffffff', 8)
        return E.over(img, L)


@shot
class b10(Shot):
    """The blade goes home. Then they fall apart."""
    bars, size, subj, rate = 1.25, 'MS', 'swordcat', 2
    look = dict(sun=(330, 30), rim=('ff8a6a', 60, 7))
    GO = 24
    CAM = [(0, (-.75, 2.3, .55), (.25, -.9, 1.02), 30, -4), (1, (-.70, 2.1, .55), (.25, -.9, 1.04), 30, -4, 'lin')]

    def cast(s):
        q = [(-1.7, -2.3), (-.65, -3.4), (.9, -2.6), (2.0, -3.6), (.2, -4.8), (-2.6, -4.6)]
        return [P('swordcat', (0, 0, 0), 8, keys=[(0, dict(clip='attack2', ph=17)), (12, dict(clip='attack2', ph=20)), (24, dict(clip='ready', ph=3), 'in_'), (54, dict(clip='ready', ph=9))])] + \
            [ph(f'w{i}', (a, b, 0), 0, clip='attack1', ph=8 + i * 2, sp=0, aims=REACH, hide=lambda n, i=i: n >= s.GO + 2 + i * 2) for i, (a, b) in enumerate(q)]

    def fx(s, c):
        E, f = X(), F()
        img = eyes(c, c.base())
        k = c.n - s.GO
        L, B = E.Layer(), E.Layer()
        if -3 <= k < 3:
            for i in range(6):
                x, y = c.cam((*((-1.7, -2.3), (-.65, -3.4), (.9, -2.6), (2.0, -3.6), (.2, -4.8), (-2.6, -4.6))[i], 1.0))
                f.cut(L, (x - 200, y + 90 - 40 * (i % 3)), (x + 200, y - 90 + 40 * (i % 3)), 7, 1, 'ffffff', 'ff3a50')
        for i, (a, b) in enumerate(((-1.7, -2.3), (-.65, -3.4), (.9, -2.6), (2.0, -3.6), (.2, -4.8), (-2.6, -4.6))):
            u = (k - 2 - i * 2) / 26
            if 0 <= u < 1:
                x, y = c.cam((a, b, .95))
                z = c.cam.scale((a, b, .95)) / 420
                f.paper(B, 40 + i, x, y, u, 30, 560 * z, 460 * z, 40 * z)
        img = E.over(img, B, c.m[..., 1])
        img = E.over(img, L, c.m[..., 1])
        if 0 <= k < 12:
            img = f.glint(img, *c.px('swordcat', 'RightHand'), k / 12, .8)
        L = E.Layer()
        z = E.V.pop(c.n, s.GO)
        if z:
            E.big(L, 'チンッ', 1530, 300, 170 * z, 'ffffff', out2='2a3a9a', rot=6)
        c.bump(s.GO, 0, 10)
        return c.finish(E.over(img, L))


@shot
class b11(Shot):
    """Pudgy, belly down, at sixty miles an hour."""
    bars, size, subj, rate = 1.0, 'MS', 'pudgy', 1
    look = dict(sun=(130, 34), rim=('bfeaff', 60, 7))
    setk = dict(cars=False)

    def cam(s, n):
        y = -18 + n * .62
        return dict(loc=(2.05 - .012 * n, y + 1.7, .42), look=(-.05, y + .15, .62), lens=22, roll=-7 + n * .2)

    def cast(s):
        y = lambda n: -18 + n * .62
        out = [P('pudgy', lambda n: (.05 * math.sin(n * .5), y(n), .30 + .03 * abs(math.sin(n * .8))), 0, clip='ready', ph=4, sp=.3, pitch=70, turn={'Head': (-58, 0, 0), 'Spine1': (-14, 0, 0)}, scale=.95,
                 aims=[('LeftArm', (.8, .35, .3)), ('RightArm', (-.8, .35, .3)), ('LeftForeArm', (.8, .4, .2)), ('RightForeArm', (-.8, .4, .2))])]
        for i, a in enumerate((-10.5, -5.0, -1.0, 4.5)):
            x = -.75 if i % 2 else -.45
            t = (a + 18) / .62
            k = lambda n, t=t: max(0, n - t)
            out.append(ph(f'w{i}', (lambda n, x=x, a=a, k=k, i=i: (x * (1 + .26 * k(n)), a + .30 * k(n), .20 * k(n) - .006 * k(n) ** 2)), 180, clip='hit', ph=3, pitch=lambda n, k=k: 14 * k(n), aims=REACH))
        return out

    def fx(s, c):
        E, f = X(), F()
        img = eyes(c, c.base())
        y0 = -18 + c.n * .62
        L = E.Layer()
        for i in range(9):                                    # the ice road rises behind
            y = y0 - .9 - i * .75
            for sx in (-1, 1):
                p = (sx * .62, y, 0)
                if c.cam.z(p) > .5:
                    x, yy = c.cam(p)
                    z = c.cam.scale(p)
                    f.ice(L, int(y * 10) % 97 + (sx > 0) * 100, x, yy, .8 * z, .85 * z, 4, .15, min(1, .35 + i * .25))
        E.streaks(L.c, c.slow, ['ffffff', 'bfeaff'], 22, 176, 0, 1080, (2, 12), a=.55)
        img = E.over(img, L, c.chars)
        img = c.motes(img, 'ash', 30, 6, None, 5)
        c.shake(5)
        return c.finish(img)


@shot
class b12(Shot):
    """The street is on fire. He has a hat."""
    bars, size, subj, rate = 1.5, 'MS', 'thisisfine', 2
    look = dict(sun=(180, 34), rim=('ffb04a', 90, 9), shade=('a8506a', '6a2c50'))
    CAM = [(0, (0, 5.4, 1.0), (0, 0, 1.02), 46, 0), (1, (0, 4.7, 1.0), (0, 0, 1.05), 46, 0, 'lin')]

    def cast(s):
        return [P('thisisfine', lambda n: (.0, -2.0 + .022 * n, 0), 0, clip='walk', sp=.8)] + [ph(f'w{i}', lambda n, a=a, b=b: (a * (1 + .012 * n), b, 0), h, sp=1.3, ph=i * 6, aims=()) for i, (a, b, h) in enumerate(((-2.2, -4, 250), (2.4, -4.6, 110), (3.0, -2.6, 90), (-3.1, -3.0, 270)))]

    def fx(s, c):
        E, f = X(), F()
        img = eyes(c, c.base(), .8)
        img = f.flames(img, c.t, 1010, 980, matte=c.m[..., 1], prof=lambda x: .55 + .45 * E.np.abs(x - .5) * 2 + .10 * E.np.sin(x * 19))
        img = c.rgb * c.m[..., 1:2] + img * (1 - c.m[..., 1:2]) if False else img
        x, y = c.px('thisisfine', 'Spine')
        img = c.glow(img, (x, y), 700, 'ff8a2a', .28, False)
        img = f.flames(img, c.t + 30, 1100, 330, seed=11, prof=lambda x: .35 + .9 * E.np.abs(x - .5) * 2)
        return c.finish(c.motes(img, 'ember', 60, 5, None, 1.4, 1.3))


@shot
class b13(Shot):
    """Moo Deng does not brake."""
    bars, size, subj, rate = 1.25, 'WS', 'moodeng', 1
    look = dict(sun=(200, 40))
    HIT = 22
    CAM = [(0, (.7, -3.6, .30), (0, 6, 1.3), 17, 7), (.42, (.6, -3.3, .28), (-.1, 5, 1.25), 17, 7), (.62, (.55, -3.6, .26), (-.45, 3, 1.35), 17, -5, 'io'), (1, (.5, -3.7, .26), (-.55, 3, 1.40), 17, -7, 'lin')]

    def cast(s):
        H = s.HIT
        k = lambda n: max(0, n - H)
        o = [P('moodeng', lambda n: (-.35 - .55 * ease((n - H) / 24), 13.5 - n * .48 if n < H else 13.5 - H * .48 - 2.6 * (1 - math.exp(-(n - H) / 13)), .16 * abs(math.sin(n * .5))), 180, clip='run', sp=1.2, scale=1.25)]
        for i, (a, b) in enumerate(((-1.75, 1.7), (-1.55, 2.8), (.95, 1.9), (.75, 2.7), (1.55, 3.6), (-2.5, 3.7))):
            t = 2 - (b - 1.9)
            q = lambda n, b=b: max(0, n - H + (b - 1.9) * 2)
            o.append(ph(f'w{i}', (lambda n, a=a, b=b, q=q: (a + (a + .4) * .16 * q(n) + .02 * q(n) * (1 if a > -.4 else -1), b - .10 * q(n), .30 * q(n) - .010 * q(n) ** 2)), 0, clip='ready' if i % 2 else 'hit', ph=i, aims=REACH,
                        pitch=lambda n, q=q, i=i: q(n) * (22 + 4 * i), roll=lambda n, q=q, i=i: q(n) * (9 if i % 2 else -11)))
        return o

    def fx(s, c):
        E, H = X(), s.HIT
        k = c.n - H
        img = eyes(c, c.base())
        x, y = c.px('moodeng', 'Hips')
        L = E.Layer()
        _, yf = c.cam(E.np.array(c.j('moodeng', 'Hips')) * (1, 1, 0) + (0, .6, 0))
        z = c.cam.scale(c.j('moodeng', 'Hips'))
        for i in range(3):
            E.smoke(L.c, E.dust(i + c.t // 5 * 7, x + (i - 1) * z * .5, min(1100, yf), z * 1.0, z * .30, ((c.n + i * 5) % 16) / 16, 7), lit='ffd8c8', mid='c87a88', ink='4a1a38')
        img = E.over(img, L, c.chars)
        if k == 0:
            return E.V.impact(c, x, y, hot='ffffff')
        L = E.Layer()
        if 0 < k < 16:
            E.burst(L.c, x, y, 420 * E.snap(k / 4), c.seed, n=15) if k < 3 else None
            E.focus(L.c, x, y, c.slow, 'ffffff', 60, 620, 200, a=.6 * (1 - k / 16))
        g = E.V.pop(c.n, H + 1)
        if g:
            E.big(L, 'ドドドド', 1240, 130, 170 * min(g, 1.3), 'fff3cf', out2='6a4ac8', rot=-3)
        c.shake(6 if k < 0 else 14 * math.exp(-k / 9) + 3)
        return c.finish(E.over(img, L))


class _split(Shot):
    size, subj, rate, light, turn = 'CU', 'trio', 2, 'flat', None
    set = None
    bars = .75

    def cast(s):
        return [P(s.uid, (0, 0, 0), 0, clip=s.clip, ph=s.ph, sp=1.1, turn=s.turn)]


@shot
class b14(_split):
    """Three more, three slashes of screen."""
    uid, clip, ph, look = 'goat', 'attack1', 6, dict(sun=(330, 36))
    CAM = [(0, (-.6, 1.9, .8), (0, 0, 1.15), 36, -6), (1, (-.55, 1.75, .8), (0, 0, 1.17), 36, -6, 'lin')]

    def fx(s, c):
        E, f = X(), F()
        out = E.np.zeros((E.H, E.W, 3), E.np.float32) + E.hexc('17131f')
        C_ = [('e8433f', '7a1230'), ('ffb82a', 'd8561a'), ('3aa8e8', '1a3a9a')]
        for i, nm in enumerate(('b14', 'b14b', 'b14c')):
            u = E.snap((c.n - i * 3 + 1) / 6)
            if u <= 0:
                continue
            q = c if i == 0 else c.alt(nm)
            bg = E.V.speedbg(q, [(0, C_[i][0]), (1, C_[i][1])], ['ffffff', C_[i][0]], -68, 34)
            im = q.finish(q.behind(None, bg), vig=0)
            x0 = i * 640
            pts = [(x0 + 150 + 8, -10), (x0 + 790 - 8, -10), (x0 + 490 - 8, 1090), (x0 - 150 + 8, 1090)]
            if i == 0:
                pts[0], pts[3] = (-20, -10), (-20, 1090)
            if i == 2:
                pts[1], pts[2] = (1940, -10), (1940, 1090)
            m, _ = f.panel(None, pts)
            im = E.np.roll(im, (x0 - 640), 1)
            dy = int((1 - u) * 1100) * (1 if i % 2 else -1)
            if dy:
                im, m = E.np.roll(im, dy, 0), E.np.roll(m, dy, 0)
                (m.__setitem__(slice(None, dy), 0) if dy > 0 else m.__setitem__(slice(dy, None), 0))
            out = out * (1 - m) + im * m
        return out


@plate('b14')
class b14b(_split):
    uid, clip, ph, look = 'floki', 'attack2', staticmethod(lambda n: 7 + 1.1 * min(n, 16)), dict(sun=(20, 36))
    turn = dict(Head=(-34, 0, 0), Spine2=(-8, 0, 0))
    CAM = [(0, (.2, 2.0, .75), (0, 0, 1.05), 36, 5), (1, (.18, 1.85, .75), (0, 0, 1.07), 36, 5, 'lin')]


@plate('b14')
class b14c(_split):
    uid, clip, ph, look = 'walter', 'attack1', 7, dict(sun=(30, 36))
    CAM = [(0, (.7, 1.9, .85), (0, 0, 1.12), 36, -4), (1, (.65, 1.75, .85), (0, 0, 1.14), 36, -4, 'lin')]


TEAM = [('pepe', 0, .55, 0), ('bonk', 60, .62, 0), ('swordcat', 118, .60, 0), ('chillguy', 180, .66, 0), ('popcat', 240, .62, 0), ('thisisfine', 300, .60, 0)]


@shot
class b15(Shot):
    """Back to back; the camera goes round them."""
    bars, size, subj, rate = 1.75, 'MLS', 'team', 1
    look = dict(sun=(205, 36))
    setk = dict(cars=False)

    def cam(s, n):
        u = n / max(1, s.n - 1)
        a = math.radians(-70 + 125 * ease(u))
        return dict(loc=(math.sin(a) * 3.6, math.cos(a) * 3.6, .55 + .25 * u), look=(0, 0, 1.0), lens=24, roll=-6 + 9 * u)

    def cast(s):
        o = [P(u, (math.sin(math.radians(a)) * r, math.cos(math.radians(a)) * r, 0), a, clip='ready' if u != 'chillguy' else 'idle', ph=i * 9, sp=1.0, face='angry' if u == 'pepe' else None, fist=u == 'pepe') for i, (u, a, r, _) in enumerate(TEAM)]
        for i in range(8):
            a = i / 8 * 6.283 + .2
            o.append(ph(f'w{i}', (lambda f, a=a: (math.sin(a) * (7.4 - .02 * f), math.cos(a) * (7.4 - .02 * f), 0)), math.degrees(a) + 180, clip='walk', ph=i * 5, sp=1, aims=REACH))
        return o

    def fx(s, c):
        E = X()
        img = eyes(c, c.base())
        L = E.Layer()
        E.streaks(L.c, c.slow, ['ffffff', 'ffb0a0'], 12, 3, a=.25, thick=(2, 8))
        img = E.over(img, L, c.chars)
        return c.finish(c.motes(img, 'ember', 40, 7, None, 1.4))


@shot
class b16(Shot):
    """Up on the roof, somebody is enjoying this."""
    bars, size, subj, set, rate = 1.5, 'LS', 'troll', 'roof', 2
    look = dict(sun=(20, 30), rim=('ff7a5a', 90, 7))
    CAM = [(0, (2.4, -15.0, -2.6), (-.2, -8.6, 1.35), 30, 7), (.45, (2.3, -14.6, -2.5), (-.2, -8.6, 1.4), 30, 7), (.55, (1.0, -11.0, .2), (0, -8.8, 1.62), 42, 7, 'io'), (1, (.95, -10.8, .2), (0, -8.8, 1.64), 42, 7, 'lin')]

    def cast(s):
        return [P('troll', (0, -8.95, .35), 180, sp=.6, aims=[('LeftArm', (.45, .10, -.88)), ('RightArm', (-.45, .10, -.88)), ('LeftForeArm', (-.35, -.55, -.62)), ('RightForeArm', (.35, -.55, -.62))], turn=lambda n: {'Head': (6, 0, 10 * math.sin(n * .10))})]

    def fx(s, c):
        E = X()
        img = c.base()
        if c.u > .5:
            img = c.eyeglow(img, 'troll', 'ff5030', .7)
        if c.u > .56:
            L = E.Layer()
            E.big(L, 'ニヤリ', 420, 330, 150, 'fff3cf', out2='4a1238', rot=-8)
            img = E.over(img, L)
        return c.finish(c.motes(img, 'ember', 30, 8))


@shot
class b17(Shot):
    """'He's mine.' And the street is a long way down."""
    bars, size, subj, rate = 1.25, 'MCU', 'pepe', 2
    look = dict(sun=(30, 34), rim=('ff8a5a', 120, 7))
    GO = 32
    CAM = [(0, (-.40, 1.55, .78), (.05, 0, 1.18), 38, -6), (.55, (-.36, 1.38, .78), (.05, 0, 1.20), 38, -6, 'lin'), (.66, (-.50, 2.6, .35), (0, 0, 1.0), 24, 4, 'io'), (1, (-.50, 2.7, .35), (0, 0, 1.6), 24, 4, 'out2')]

    def cast(s):
        G = s.GO
        return [P('pepe', lambda n: (0, 0, 0 if n < G + 4 else (n - G - 4) * .85), 0, fist=True, face=lambda n: 'calm' if n < 5 else talk('b17', 'PEPE', 'angry')(n),
                  keys=[(0, dict(clip='ready', ph=0, turn={'Head': (14, 0, 0)})), (6, dict(clip='ready', ph=4, turn={'Head': (-14, 0, 0)}), 'out2'), (26, dict(clip='ready', ph=14, turn={'Head': (-14, 0, 0)})),
                        (G + 2, dict(clip='ready', ph=16, hips=(0, 0, -.34), turn={'Head': (-20, 0, 0), 'Spine1': (24, 0, 0)}), 'io'),
                        (G + 5, dict(clip='ready', ph=18, hips=(0, 0, .05), turn={'Head': (-30, 0, 0)}, aims=[('LeftArm', (.4, .3, -.9)), ('RightArm', (-.4, .3, -.9)), ('LeftUpLeg', (.1, .1, -1)), ('RightUpLeg', (-.1, .1, -1)), ('LeftLeg', (0, .1, -1)), ('RightLeg', (0, .1, -1))]), 'lin')])]

    def fx(s, c):
        E = X()
        k = c.n - s.GO - 4
        img = c.base()
        if k >= 0:
            x, y = c.cam((0, 0, 0))
            L = E.Layer()
            E.V.swoosh(L, (x, y), (x, y - 420 - k * 260), 120 * max(.1, 1 - k / 12), .0, 'e8ffd0', '8cff8a', 1) if k < 9 else None
            E.smoke(L.c, E.dust(6, x, y + 10, 900, 170, k / 22, 13), lit='ffd8c8', mid='c87a88', ink='4a1a38')
            E.ring(L.c, x, y, 200 + 130 * k, 40 * max(0, 1 - k / 10), 'fff0e0', 1, .30)
            E.V.debris(L, 6, x, y, k / 16, 14, 760, 560, 30)
            img = E.over(img, L, c.chars if k < 3 else None)
        c.bump(s.GO + 4, 0, 46, 4)
        return c.finish(c.motes(img, 'ember', 40, 9))
