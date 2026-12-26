"""Act A: the ramen stall, the Whale, the sell-off."""
import math

from core import P, Shot, ease, mix, plate, shot, snap
from talk import talk

SIT = [('LeftUpLeg', (.25, -.95, -.10)), ('RightUpLeg', (-.25, -.95, -.10)), ('LeftLeg', (.05, -.10, -1)), ('RightLeg', (-.05, -.10, -1))]
LEAN = [('LeftArm', (.55, -.45, -.70)), ('RightArm', (-.55, -.45, -.70)), ('LeftForeArm', (-.35, -.92, .10)), ('RightForeArm', (.35, -.92, .10))]        # forearms on the counter
CUP = [('LeftArm', (.55, -.45, -.70)), ('LeftForeArm', (-.35, -.92, .10)), ('RightArm', (-.40, -.62, -.66)), ('RightForeArm', (.35, -.72, .62))]
SEAT = .12


def X():
    import ecomp
    return ecomp


def guest(uid, x, **k):
    d = dict(clip='idle', aims=SIT + LEAN, sp=.6)
    d.update(k)
    return P(uid, (x, -.62, SEAT), 0, **d)


def cook(**k):
    return P('ket', (-.15, 1.28, 0), 180, sp=.7, **k)


def steam(c, img, x, y, h=300, w=60, a=.30, n=5, seed=0, matte=None):
    """Drawn steam: rising ribbons, soft."""
    E = X()
    L = E.Layer()
    for i in range(n):
        ph = i * 1.7 + seed
        t = (c.n * .010 + i / n) % 1
        p, q = [], []
        for j in range(15):
            u = j / 14
            yy = y - h * (t * .5 + u * .75)
            xx = x + (i - n / 2) * w * .5 + math.sin(u * 4 + c.n * .06 + ph) * w * (.3 + u)
            r = w * .30 * math.sin(math.pi * u) * math.sin(math.pi * t)
            p.append((xx - r, yy))
            q.append((xx + r, yy))
        L.c.drawPath(E.poly(p + q[::-1]), E.fill('fff4e0', .8))
    k = E.cv2.GaussianBlur(L.arr(), (0, 0), 7)[..., 3:] * a
    if matte is not None:
        k = k * (1 - matte[..., None])
    return 1 - (1 - img) * (1 - k * E.hexc('ffeccc'))


def shine(c, L, x, y, h='ffe89a', n=4, r0=200):
    """Little manga shine marks round somebody happy."""
    E = X()
    for i in range(n):
        a, r = i * 1.1 - 2.6, r0 + 14 * math.sin(c.t * .9 + i)
        u, v = x + math.cos(a) * r, y + math.sin(a) * r * .8
        k = 22 + 6 * math.sin(c.t * 1.3 + i * 2)
        pts = [(u + math.sin(j * math.pi / 4) * (k if j % 2 == 0 else k * .3), v - math.cos(j * math.pi / 4) * (k if j % 2 == 0 else k * .3)) for j in range(8)]
        L.c.drawPath(E.poly(pts), E.fill(h))


class Stall(Shot):
    set, light, rate, SETSHADOW = 'stall', 'ramen', 3, False

    def warm(s, c, img):
        """Pools of lamp light and the lanterns' halo."""
        for x in (-2.55, 2.55):
            img = c.glow(img, (x, -1.8, 1.98), .75, 'ff8a3c', .55, matte=c.chars * .6)
        for x in (-1.2, 0, 1.2):
            img = c.glow(img, (x, .2, 2.28), .55, 'ffd890', .5, matte=c.chars * .5)
        return img


@shot
class a01(Shot):
    """Night over Candle City; we sink toward the streets."""
    bars, size, subj, set, light, rate = 2.25, 'EWS', 'city', 'street', 'night', 2
    setk = dict(cars=False)
    CAM = [(0, (-30, -150, 118), (6, 330, 128), 26, 0), (1, (-8, -108, 62), (2, 330, 104), 26, 0, 'io')]

    def fx(s, c):
        E = X()
        img = c.candle_glow(c.base(), '4dffa0', .75)
        img = c.motes(img, 'spark', 26, 3, speed=.35, size=.8)
        L = E.Layer()
        k = E.ease((c.sec - .2) / .6) * (1 - E.ease((c.sec - 3.3) / .6))
        if k > 0:
            E.caption(L, 'キャンドルシティ', 120, 210, 74, 'ffffff', a=k)
            E.caption(L, 'CANDLE CITY', 124, 268, 38, 'bfeee0', a=k, face='en')
        return c.finish(E.over(img, L) * E.ease(c.sec / .5))


@shot
class a02(Stall):
    """Empty shot: the curtain breathes, a lantern, steam."""
    bars, size, subj = 1.25, 'CU', 'lantern'
    CAM = [(0, (-1.0, -4.6, 1.75), (-1.75, -1.7, 2.08), 62, -2), (1, (-.75, -4.5, 1.72), (-1.55, -1.7, 2.08), 62, -2, 'lin')]

    def cast(s):
        return [cook()]

    def fx(s, c):
        return c.finish(steam(c, s.warm(c, c.base()), 1250, 900, 620, 130, .34, 6))


@shot
class a03(Stall):
    """The two regulars from behind; the Great Candle burns over the roof."""
    bars, size, subj = 1.75, 'WS', 'pepe+chill'
    CAM = [(0, (1.75, -6.4, .85), (.15, 0, 1.95), 27, 0), (1, (1.25, -5.9, .90), (.10, 0, 1.92), 27, 0, 'lin')]

    def cast(s):
        return [guest('pepe', -.5, turn={'Spine1': (10, 0, 0), 'Head': (16, 0, 0)}, face='sad'),
                guest('chillguy', .55, ph=20, turn=lambda n: {'Head': (0, 0, 28 * ease((n - 14) / 12))}), cook()]

    def fx(s, c):
        img = s.warm(c, c.candle_glow(c.base(), '4dffa0', .55))
        x, y = c.cam((-.7, 1.9, 1.4))
        return c.finish(steam(c, img, x, y, 420, 70, .3, 5, matte=c.chars))


@shot
class a04(Stall):
    """Pepe over the bowl: 'I gave him everything I had.'"""
    bars, size, subj = 1.25, 'MCU', 'pepe'
    look = dict(sun=(330, 38))
    CAM = [(0, (-1.10, 1.05, 1.28), (-.52, -.66, 1.27), 44, 2), (1, (-.98, .84, 1.27), (-.52, -.66, 1.28), 44, 2, 'lin')]

    def cast(s):
        return [guest('pepe', -.5, turn={'Spine1': (6, 0, 0), 'Head': (-3, 0, 10)}, face=talk('a04', 'PEPE', 'sad')), guest('chillguy', .55, ph=20)]

    def fx(s, c):
        x, y = c.cam((-.5, .22, 1.16))
        return c.finish(steam(c, s.warm(c, c.base()), x + 60, y + 120, 620, 110, .30, 5))


@shot
class a05(Stall):
    """The bowl from above; the number of the day floats up in the steam."""
    bars, size, subj = 1.0, 'ECU', 'bowl'
    CAM = [(0, (-.5, -.02, 1.62), (-.5, .20, 1.06), 40, 0), (1, (-.5, .02, 1.56), (-.5, .20, 1.06), 40, 7, 'lin')]

    def cast(s):
        return [guest('pepe', -.5, face='sad')]

    def fx(s, c):
        E = X()
        img = steam(c, s.warm(c, c.base()), 960, 900, 700, 190, .26, 6)
        f = c.n - 9
        if f >= 0:
            L = E.Layer()
            k = E.snap(f / 5)
            E.text(L.c, '-1', 960, 610 - f * 1.6, 330 * (1 + .5 * (1 - k)), 'ff5a5a', out='17131f', ow=34, out2='fff4dc', ow2=62, a=min(1, k * 1.5), skew=.1)
            img = E.over(img, L)
        return c.finish(img)


@shot
class a06(Stall):
    """Chill Guy, mouth never moving. The line the whole story hangs on."""
    bars, size, subj = 1.75, 'MS', 'chill'
    look = dict(sun=(330, 40))
    CAM = [(0, (-1.25, 1.35, 1.42), (.36, -.62, 1.38), 42, 0), (1, (-1.12, 1.18, 1.40), (.40, -.62, 1.39), 44, 0, 'lin')]

    def cast(s):
        return [guest('pepe', -.5, turn=lambda n: {'Spine1': (10, 0, 0), 'Head': (6 - 9 * ease((n - 48) / 10), 0, -26 * ease((n - 48) / 10))}, face=lambda n: 'sad' if n < 50 else 'calm'),
                P('chillguy', (.55, -.62, SEAT), 0, keys=[(0, dict(aims=SIT + CUP, turn={'Head': (0, 0, 8)})), (17, dict(aims=SIT + CUP, turn={'Head': (6, 0, 14)})),
                                                         (22, dict(aims=SIT + LEAN, turn={'Head': (0, 0, 26)}), 'out2'), (70, dict(aims=SIT + LEAN, ph=12, turn={'Head': (2, 0, 28)}))])]

    def fx(s, c):
        x, y = c.cam((.5, .22, 1.16))
        return c.finish(steam(c, s.warm(c, c.base()), x, y, 460, 70, .28, 4))


@shot
class a07(Stall):
    """Apu comes flying in, low and wide."""
    bars, size, subj, rate = 1.25, 'MLS', 'apu', 2
    look = dict(sun=(30, 38))
    CAM = [(0, (-.95, -1.45, .34), (-2.1, -4.4, .80), 19, -4), (.35, (-.95, -1.40, .34), (-1.75, -2.9, .80), 19, 3, 'out2'), (1, (-.98, -1.30, .36), (-1.75, -2.9, .82), 20, 3, 'lin')]

    def cast(s):
        up = [('LeftArm', (.75, -.25, .62)), ('RightArm', (-.75, -.25, .62)), ('LeftForeArm', (.35, -.30, .90)), ('RightForeArm', (-.35, -.30, .90))]
        return [P('apu', lambda n: (mix(-2.6, -1.72, snap(n / 12, 3)), mix(-9, -2.75, snap(n / 12, 3)), .10 * abs(math.sin(n * .42)) if n > 13 else 0), 28, scale=.72, clip='run',
                  ph=lambda n: n * 2.4 if n < 12 else 4, face=talk('a07', 'APU', 'star'), aims=lambda n: up if n > 9 else ())]

    def fx(s, c):
        E = X()
        img = c.base()
        if c.n < 12:
            L = E.Layer()
            E.streaks(L.c, c.slow, ['ffe0a0', 'ffffff'], 26, 86, a=.5 * (1 - c.n / 12))
            img = E.over(img, L, c.chars)
        if 8 <= c.n < 30:
            x, y = c.cam((-1.72, -2.75, 0))
            L = E.Layer()
            E.smoke(L.c, E.dust(5, x, y, 420, 95, (c.n // 2 * 2 - 8) / 22), lit='d8d4ec', mid='9a98c4', ink='3a3868')
            img = E.over(img, L, c.chars)
        c.bump(10, 0, 22)
        return c.finish(s.warm(c, img))


@shot
class a08(Stall):
    """'You're the greatest meme in the world!'"""
    bars, size, subj, rate = 1.5, 'MS', 'apu+pepe', 2
    look = dict(sun=(300, 40))
    CAM = [(0, (-3.20, .10, 1.10), (-1.16, -1.34, 1.00), 35, 0), (1, (-3.05, .06, 1.10), (-1.18, -1.34, 1.00), 37, 0, 'lin')]

    def cast(s):
        up = lambda n: [('LeftArm', (.8, -.2, .45 + .25 * math.sin(n * .5))), ('RightArm', (-.8, -.2, .45 - .25 * math.sin(n * .5))), ('LeftForeArm', (.3, -.35, .9)), ('RightForeArm', (-.3, -.35, .9))]
        return [P('pepe', (-.5, -.62, SEAT), 318, aims=SIT + LEAN, sp=.6, turn={'Head': (6, 0, 30)}, face=lambda n: 'sad' if n < 34 else 'smile'),
                P('apu', (-1.55, -1.75, .10), 22, scale=.72, sp=1.6, aims=up, hips=lambda n: (0, 0, .05 * abs(math.sin(n * .5))), face=talk('a08', 'APU', 'star')), guest('chillguy', .55, ph=30)]

    def fx(s, c):
        E = X()
        L = E.Layer()
        x, y = c.px('apu', 'Head', 1)
        shine(c, L, x, y + 60)
        return c.finish(E.over(s.warm(c, c.base()), L, c.chars))


@shot
class a09(Stall):
    """Rings in the broth. Something heavy is moving."""
    bars, size, subj = 1.0, 'ECU', 'bowl'
    CAM = [(0, (-.5, -.26, 1.38), (-.5, .22, 1.10), 62, 0), (1, (-.5, -.22, 1.36), (-.5, .22, 1.10), 62, 0, 'lin')]

    def fx(s, c):
        E = X()
        img = s.warm(c, c.base())
        L = E.Layer()
        x, y = c.cam((-.5, .22, 1.145))
        r0 = .135 * c.cam.scale((-.5, .22, 1.145))
        for k in range(2):
            for i in range(3):
                f = c.n - (3 + k * 20) - i * 4
                if 0 <= f < 22:
                    u = E.snap(f / 22, 2)
                    E.ring(L.c, x, y, r0 * u * .92, 16 * (1 - u) + 4, 'fff6d0', .9 * (1 - u * .6), .56, i)
        c.bump(3, 0, 16, 2.4)
        c.bump(23, 0, 16, 2.4)
        if c.n > 3:
            E.big(L, 'ズズ…', 1560, 240, 130, 'fff4dc', out2='3a2468', rot=6)
        return c.finish(steam(c, E.over(img, L), 960, 800, 560, 120, .24, 4))


@shot
class a10(Stall):
    """The cook looks up. The lanterns stutter."""
    bars, size, subj = 1.0, 'MCU', 'ket'
    look = dict(sun=(160, 40))
    CAM = [(0, (.12, -.62, 1.36), (-.13, 1.28, 1.34), 42, 0), (1, (.10, -.50, 1.35), (-.13, 1.28, 1.36), 42, 0, 'lin')]

    def cast(s):
        return [cook(turn=lambda n: {'Head': (10 - 30 * ease((n - 14) / 6), 0, 14 * ease((n - 14) / 6))})]

    def fx(s, c):
        img = s.warm(c, c.base())
        g = X().np.random.default_rng(c.n // 5).uniform(.62, 1) if c.n > 6 else 1
        c.shake(2.5 + c.n * .12)
        return c.finish(img * g)


@shot
class a11(Shot):
    """They step into the street and look up; wind."""
    bars, size, subj, light = 1.25, 'WS', 'pepe+apu+chill', 'night'
    look = dict(sun=(8, 26), rim=('9fe8ff', 120, 6))
    CAM = [(0, (.55, 3.1, .34), (.02, -.4, 1.18), 24, -5), (1, (.42, 2.6, .30), (.02, -.4, 1.30), 23, -5, 'lin')]
    HAND = .012

    def cast(s):
        up = lambda k: (lambda n: {'Head': (-k * ease((n - 4) / 12), 0, 0)})
        return [P('pepe', (0, 0, 0), 2, turn=up(24), face=lambda n: 'calm' if n < 14 else 'shock'), P('apu', (-.95, .25, 0), 8, scale=.72, turn=up(30), face='shock'), P('chillguy', (1.05, -.25, 0), 350, turn=up(14))]

    def fx(s, c):
        E = X()
        L = E.Layer()
        E.streaks(L.c, c.slow, ['bfe0ff'], 12, -8, a=.35, thick=(2, 6))
        c.shake(2 + 5 * c.u)
        return c.finish(c.motes(E.over(c.base(), L, c.chars), 'paper', 14, 4, c.chars, 1.6))


@shot
class a12(Shot):
    """It rises behind the Great Candle, and keeps rising."""
    bars, size, subj, light, rate = 2.5, 'EWS', 'whale', 'night', 2
    look = dict(sun=(14, 34), haze=('141a46', 210, .80), far=.62)
    CAM = [(0, (1.3, -11, .7), (0, 60, 14), 21, 0), (.30, (1.2, -10.4, .7), (0, 60, 22), 21, 0), (1, (1.0, -9.6, .6), (0, 60, 37), 19, 0, 'io')]
    PLANE = 60

    def cast(s):
        return [P('pepe', (0, -2, 0), 0, turn={'Head': (-20, 0, 0)}), P('apu', (-1.1, -1.6, 0), 4, scale=.72), P('chillguy', (1.15, -2.3, 0), 356),
                P('whale', lambda n: (0, 640, mix(-640, -10, ease(n / 96))), 180, scale=420, id=19, sp=.5)]

    def fx(s, c):
        E = X()
        img = c.candle_glow(c.base(), '4dffa0', .6)
        k = E.ease((c.n - 70) / 24)
        if k > .1:
            img = c.eyeglow(img, 'whale', 'ff3020', 1.5 * k)
        c.shake(1.5 + 5 * E.ease(c.n / 96))
        return c.finish(c.motes(img, 'paper', 10, 4, None, 1.4))


@shot
class a13(Shot):
    """An eye opens."""
    bars, size, subj, light, rate = .75, 'ECU', 'whale', 'red', 2
    set = None
    look = dict(sun=(225, 24), haze=None, lit=(.72, .72, .9))
    CAM = [(0, (-250, -210, 66), (-52, -44, 66), 62, -6), (1, (-236, -196, 66), (-52, -44, 66), 72, -6, 'lin')]

    def cast(s):
        return [P('whale', (0, 0, -205), 180, scale=205, id=1, sp=.4)]

    def fx(s, c):
        E = X()
        img = c.base()
        k = E.snap((c.n - 6) / 5)
        if k > 0:
            for x, y in c.eye('whale'):
                L = E.Layer()
                L.c.drawPath(E.poly([(x - 62, y), (x, y - 50 * k), (x + 62, y), (x, y + 50 * k)]), E.fill('ff2a18'))
                L.c.drawPath(E.poly([(x - 14, y), (x, y - 40 * k), (x + 14, y), (x, y + 36 * k)]), E.fill('fff4c0'))
                img = E.over(c.glow(img, (x, y), 330 * k, 'ff2010', .85, False), L)
                img = c.flare(img, x, y, 'ff4030', .9 * k, .7)
        c.bump(6, 0, 26)
        return c.finish(img)


@shot
class a14(Shot):
    """'SELL.'"""
    bars, size, subj, light, rate = 1.25, 'CU', 'whale', 'red', 2
    set = None
    look = dict(sun=(150, 20), haze=None, lit=(1.0, .82, .82), rim=('ff5a3a', 270, 8))
    CAM = [(0, (-190, -330, -40), (-10, -10, 30), 38, 6), (1, (-172, -298, -40), (-10, -10, 36), 38, 6, 'lin')]

    def cast(s):
        return [P('whale', (0, 0, -215), 180, scale=205, id=1, sp=.4, turn=lambda n: {'Head': (8 * snap((n - 8) / 6), 0, 0)})]

    def fx(s, c):
        E = X()
        img = c.eyeglow(c.base(), 'whale', 'ff3020', 2.6)
        k = c.n - 9
        if k >= 0:
            L = E.Layer()
            E.focus(L.c, 960, 520, c.slow, '1c0818', 70, 640, 200, a=.75)
            z = 1 + .9 * (1 - E.snap(k / 4))
            E.big(L, '売', 400, 420, 520 * z, 'fff0dc', out2='d01c2c', rot=-7)
            E.big(L, 'SELL.', 1490, 800, 280 * z, 'fff0dc', out2='d01c2c', rot=-4, face='en')
            img = E.over(img, L)
            c.shake(9 * math.exp(-k / 14))
        c.bump(9, 10, 44, 3.5)
        return c.finish(img)


class _turn(Shot):
    size, subj, rate, setk = 'EWS', 'city', 4, dict(cars=False)
    CAM = [(0, (-26, -120, 70), (4, 330, 104), 25, 2), (1, (-24, -112, 66), (4, 330, 104), 25, 2, 'lin')]


@shot
class a15(_turn):
    """The Great Candle goes red and the red runs through the whole city toward us."""
    bars, light = 1.5, 'red'

    def fx(s, c):
        E = X()
        import sets_data as D
        R = c.candle_glow(c.base(), 'ff4030', .9)
        q = c.alt('a15n')
        G = q.candle_glow(q.base(), '4dffa0', .6)
        x, y = c.cam((*D.GREAT, 60))
        yy, xx = E.np.ogrid[0:E.H, 0:E.W]
        d = E.np.hypot((xx - x) * .8, (yy - y) * 1.5) - E.X.noise(5, 120)[:E.H, :E.W] * 170
        r = 2300 * E.acc((c.n - 8) / 48, 1.8)
        k = E.np.clip((r - d) / 24, 0, 1)[..., None]
        img = c.finish(G, light='night') * (1 - k) + c.finish(R, light='red') * k
        edge = E.np.exp(-((r - d) / 34) ** 2)[..., None] * (r > 4)
        return E.np.clip(img + edge * E.hexc('ff9050') * .8, 0, 1)


@plate('a15')
class a15n(_turn):
    light = 'night'


@shot
class a16(Shot):
    """Pepe, the red coming up his face."""
    bars, size, subj, light, rate = .75, 'CU', 'pepe', 'red', 2
    look = dict(sun=(12, 30), rim=('ff5a4a', 120, 7))
    CAM = [(0, (.18, 1.55, 1.10), (0, 0, 1.24), 42, 5), (1, (.12, 1.15, 1.12), (0, 0, 1.25), 42, 5, 'out2')]

    def cast(s):
        return [P('pepe', (0, 0, 0), 0, face='shock', sp=.5, turn={'Head': (-8, 0, 0)}), P('chillguy', (1.35, -.9, 0), 350)]

    def fx(s, c):
        E = X()
        q = c.base()
        img = c.motes(q, 'ember', 40, 2, None, 1.2)
        d = E.np.clip((c.u * 1.5 - .15) * E.H - E.np.arange(E.H)[::-1][:, None], -60, 60) / 120 + .5
        img = q * E.np.array([.36, .48, .8], E.np.float32) * (1 - d[..., None]) + img * d[..., None]
        c.shake(3)
        return c.finish(img * (1 if c.n < s.n - 2 else .15))
