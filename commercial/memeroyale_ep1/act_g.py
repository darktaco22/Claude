"""Act G: dawn, the credits, and what is on the moon."""
import math

import numpy as np

from core import P, Shot, acc, ease, mix, plate, shot, snap
from talk import talk
import act_a as A
import act_e as Q

G = Q.G


def X():
    import ecomp
    return ecomp


def F():
    import efx
    return efx


def PK(q):
    import poses
    return poses.key('pepe', q)


@shot
class g01(Shot):
    """Morning. The Great Candle is green again."""
    bars, size, subj, light, rate = 2.0, 'EWS', 'city', 'dawn', 3
    look = dict(sun=(150, 30))
    setk = dict(rubble=.25)
    CAM = [(0, (1.2, -22, 21), (0, 60, 47), 24, 0), (.8, (1.4, -10.5, 1.45), (.2, 20, 5.0), 26, 0, 'io'), (1, (1.35, -10.1, 1.40), (.2, 20, 5.0), 26, 0, 'lin')]

    def cast(s):
        q = (('bonk', -2.4, .4, 10), ('popcat', -1.3, 1.6, 350), ('swordcat', .2, .8, 5), ('pudgy', 1.5, .2, 340), ('moodeng', 3.6, 2.4, 330), ('thisisfine', -3.6, 1.8, 15), ('michi', .9, 2.6, 355), ('toshi', -.5, 3.2, 8), ('cate', -2.2, 3.4, 12), ('pnut', 2.4, 1.4, 350))
        return [P(u, (x, y, 0), h, clip='win' if i % 3 != 2 else 'idle', ph=i * 13, sp=.8) for i, (u, x, y, h) in enumerate(q)]

    def fx(s, c):
        E = X()
        img = c.candle_glow(c.base(), 'b8ffc0', .45)
        img = c.motes(img, 'petal', 46, 4, None, .5, 1.1)
        img = c.finish(img)
        return img + (1 - img) * (1 - E.ease(c.n / 18)) * .55


class Bowl(Shot):
    set, light, SETSHADOW = 'stall', 'dawn', False


@shot
class g02(Bowl):
    """Something very small falls out of the sky."""
    bars, size, subj, rate, IN = 1.25, 'ECU', 'bowl', 1, 20
    look = dict(sun=(200, 46))
    CAM = [(0, (.30, -.62, 1.50), (.5, .20, 1.17), 44, -3), (1, (.33, -.52, 1.44), (.5, .20, 1.16), 46, -3, 'lin')]

    def cast(s):
        I = s.IN
        z = lambda n: 1.085 + max(0, I - n) * .085 if n < I else 1.00 + .020 * math.exp(-(n - I) / 9) * math.cos((n - I) * .55)
        return [P('whale', lambda n: (.5, .215, z(n)), lambda n: 200 + (n * 31 if n < I else (I * 31 + 10 * math.sin((n - I) * .3))) % 360 if n < I else 172 + 8 * math.sin(n * .2), id=1, scale=.15, sp=.6, pitch=lambda n: 0 if n >= I else 24 * math.sin(n))]

    def fx(s, c):
        E = X()
        img = c.base()
        k = c.n - s.IN
        x, y = c.cam((.5, .20, 1.15))
        if k >= 0:
            L = E.Layer()
            for i in range(3):
                r = 40 + 22 * (k - i * 5)
                if r > 40:
                    E.ring(L.c, x, y, min(r, 290), 16 * max(0, 1 - (k - i * 5) / 16), 'fff4d8', .9, .52, i)
            if k < 22:
                g = np.random.default_rng(4)
                for i in range(22):                            # soup
                    a, v = g.uniform(-2.7, -.45), g.uniform(16, 44)
                    px, py = x + math.cos(a) * v * k * .8, y + math.sin(a) * v * k + 1.9 * k * k
                    r = g.uniform(8, 24) * (1 - k / 26)
                    L.c.drawCircle(px, py, r + 5, E.fill('5a2a20'))
                    L.c.drawCircle(px, py, r, E.fill(('ffb050', 'ffd890')[i % 2]))
            img = E.over(img, L)
            L = E.Layer()
            z = E.V.pop(c.n, s.IN)
            if z:
                E.big(L, 'ポチャン', 1470, 250, 170 * min(z, 1.3), 'ffffff', out2='3a8ad8', rot=8)
            img = E.over(img, L)
        else:
            L = E.Layer()
            u, v = c.px('whale', 'Head')
            for i in range(-2, 3):
                L.c.drawLine(u + i * 38, v - 120, u + i * 38, v - 520 - 60 * abs(i), E.stroke('ffffff', 6, .8))
            img = E.over(img, L, c.m[..., 1])
        c.bump(s.IN, 0, 18, 4)
        return c.finish(img)


@shot
class g03(Bowl):
    """'I didn't order fish.'"""
    bars, size, subj, rate = 1.35, 'MS', 'chill+whale', 3
    look = dict(sun=(20, 40))
    CAM = [(0, (.10, 1.30, 1.42), (.52, -.42, 1.33), 40, 0), (1, (.14, 1.16, 1.41), (.52, -.42, 1.34), 41, 0, 'lin')]

    def cast(s):
        return [P('chillguy', (.55, -.62, A.SEAT), 0, keys=[(0, dict(clip='idle', aims=A.SIT + A.LEAN, turn={'Head': (16, 0, 4)})), (26, dict(clip='idle', aims=A.SIT + A.LEAN, turn={'Head': (18, 0, 4)})), (34, dict(clip='idle', aims=A.SIT + A.LEAN, turn={'Head': (-2, 0, 12)}), 'io'), (70, dict(clip='idle', ph=8, aims=A.SIT + A.LEAN, turn={'Head': (-2, 0, 12)}))]),
                P('whale', (.46, .21, 1.01), lambda n: 20 + 6 * math.sin(n * .5), id=1, scale=.135, sp=1.0, aims=lambda n: [('LeftArm', (.7, -.2, .5 + .3 * math.sin(n * .9))), ('RightArm', (-.7, -.2, .5 - .3 * math.sin(n * .9)))])]

    def fx(s, c):
        E = X()
        x, y = c.cam((.5, .22, 1.16))
        img = A.steam(c, c.base(), x, y, 460, 70, .22, 4)
        L = E.Layer()
        u, v = c.px('whale', 'Head')
        for i in range(3):                                     # it is shouting. Nobody hears it.
            a = -2.3 + i * .72
            r = 95 + 8 * ((c.t + i) % 2)
            L.c.drawLine(u + math.cos(a) * r, v + math.sin(a) * r, u + math.cos(a) * (r + 44), v + math.sin(a) * (r + 44), E.stroke('17131f', 9))
        return c.finish(E.over(img, L))


class Duo(Shot):
    set, light, rate = 'roof', 'dawn', 2
    look = dict(sun=(160, 26), rim=('fff0c0', 60, 5))

    def pair(s, giga='smirk', pepe='calm', hg=0, hp=0):
        st = Q.GK('stand')
        rest = dict(clip='idle', ph=0, sp=.4)
        return [P('giga', (.62, -3.7, 0), 172, id=1, scale=G, clip='idle', sp=.45, face=giga, aims=st['aims'], turn=hg if callable(hg) else {'Head': (0, 0, hg)}),
                P('pepe', (-.62, -3.7, 0), 186, id=2, clip='idle', sp=.5, face=pepe, turn=hp if callable(hp) else {'Head': (0, 0, hp)})]


@shot
class g04(Duo):
    """'Again tomorrow?'"""
    bars, size, subj = 1.6, 'MS', 'giga+pepe'
    CAM = [(0, (-1.0, -8.2, 1.15), (0, -3.7, 1.55), 34, 0), (1, (-.75, -7.6, 1.15), (0, -3.7, 1.55), 34, 0, 'lin')]

    def cast(s):
        return s.pair(talk('g04', 'GIGA', 'serious'), lambda n: 'calm', lambda n: {'Head': (6 * ease((n - 6) / 8), 0, -26 * ease((n - 6) / 8))}, lambda n: {'Head': (-12 * ease((n - 40) / 10), 0, 26 * ease((n - 40) / 10))})

    def fx(s, c):
        return c.finish(c.motes(c.candle_glow(c.base(), 'b8ffc0', .4), 'petal', 40, 6, None, .8, 1.1))


@shot
class g05(Duo):
    """'Tomorrow I'm doing two.'"""
    bars, size, subj = 1.35, 'CU', 'pepe'
    CAM = [(0, (-1.15, -5.8, 1.12), (-.55, -3.7, 1.18), 48, 0), (1, (-1.05, -5.4, 1.12), (-.55, -3.7, 1.18), 48, 0, 'lin')]

    def cast(s):
        return s.pair('smirk', talk('g05', 'PEPE', 'smile'), 0, lambda n: {'Head': (-6, 0, 22 * (1 - ease((n - 30) / 10)))})

    def fx(s, c):
        return c.finish(c.motes(c.base(), 'petal', 26, 7, None, .8, 1.3))


@shot
class g06(Duo):
    """Ting."""
    bars, size, subj = 1.0, 'CU', 'giga'
    CAM = [(0, (1.15, -5.5, 1.72), (.62, -3.7, 1.82), 52, 0), (1, (1.10, -5.35, 1.72), (.62, -3.7, 1.82), 52, 0, 'lin')]

    def cast(s):
        return s.pair(lambda n: 'serious' if n < 12 else 'smirk', 'smile', 6)

    def fx(s, c):
        f = F()
        img = c.finish(c.motes(c.base(), 'petal', 20, 9, None, .8, 1.3))
        e = c.J['eyes']['giga']
        a, b = np.array(c.j('giga', 'Head', 0)), np.array(c.j('giga', 'Head', 1))
        up = (b - a) / np.linalg.norm(b - a)
        x, y = c.cam((np.array(e[0]) + np.array(e[1])) / 2 - up * .075 * G + np.array(e[2]) * .04)
        return f.glint(img, x, y, (c.n - 18) / 16, .8, 'ffffff')


# ------------------------------------------------------------------ credits: four still pictures, the song over them
class Card(Shot):
    """One drawing, a slow camera, the names beside it."""
    bars, light, rate, SIDE = 1.75, 'dawn', 999, 0
    TEXT = ()

    def fx(s, c):
        E = X()
        img = c.finish(c.base())
        g = E.np.random.default_rng(3).normal(0, 1, (E.H // 2, E.W // 2)).astype(E.np.float32)
        g = E.cv2.resize(E.cv2.GaussianBlur(g, (0, 0), 1.2), (E.W, E.H))[..., None]
        lum = img.mean(-1, keepdims=True)
        img = (lum + (img - lum) * .72) * .92 + E.hexc('fff0d8') * .08 + g * .035       # printed on paper
        x = E.np.linspace(0, 1, E.W, dtype=E.np.float32)[None, :, None]
        d = E.np.clip((x - .52) / .26, 0, 1) if s.SIDE else E.np.clip((.48 - x) / .26, 0, 1)
        img = img * (1 - .62 * d) + E.hexc('241a3a') * .62 * d
        L = E.Layer()
        x0 = 1230 if s.SIDE else 130
        y = 540 - len(s.TEXT) * 62 + 40
        for i, (a, b) in enumerate(s.TEXT):
            k = E.ease((c.n - 4 - i * 4) / 10)
            E.caption(L, a, x0, y, 30, 'ffd8a0', a=k, face='en')
            E.caption(L, b, x0, y + 56, 52, 'ffffff', a=k, face='en')
            y += 124
        img = E.over(E.np.clip(img, 0, 1), L)
        return img * E.ease(c.n / 6)


@shot
class k01(Card):
    """Breakfast."""
    size, subj, set, SIDE, SETSHADOW = 'WS', 'stall', 'stall', 1, False
    look = dict(sun=(330, 40))
    TEXT = (('BASED ON THE GAME', 'MEME ROYALE'), ('EPISODE ONE', 'THE RED CANDLE'), ('RAMEN', 'KET'))
    CAM = [(0, (-1.25, 2.2, 1.75), (-.50, -.65, 1.14), 24, 0), (1, (-1.12, 2.15, 1.75), (-.42, -.65, 1.14), 24, 0, 'lin')]

    def cast(s):
        g = lambda u, x, **k: A.guest(u, x, **k)
        return [g('pepe', 1.5, face='happy', turn={'Head': (4, 0, 14)}), g('chillguy', .55, ph=9, turn={'Head': (6, 0, -34)}), P('apu', (-.42, -.62, .22), 350, scale=.8, clip='idle', aims=A.SIT + A.LEAN, face='happy'),
                P('whale', (.46, .21, 1.01), 20, id=1, scale=.135)]


@shot
class k02(Card):
    """Training."""
    size, subj, set, SIDE = 'WS', 'giga+pepe', 'roof', 0
    look = dict(sun=(160, 30))
    TEXT = (('PEPE', 'ONE DAMAGE'), ('GIGA CHAD', 'ALL THE OTHER DAMAGE'), ('CHILL GUY', 'NO DAMAGE'))
    CAM = [(0, (-.2, -8.2, 1.0), (-.55, -3.7, 1.30), 30, 0), (1, (-.05, -8.1, 1.0), (-.42, -3.7, 1.30), 30, 0, 'lin')]

    def cast(s):
        import poses
        return [P('giga', (.95, -3.7, 0), 262, id=1, scale=G, face='smirk', keys=[(0, Q.GK('stand')), (99, Q.GK('stand'))]),
                P('pepe', (-.05, -3.7, 0), 88, id=2, fist=True, face='angry', keys=[(0, PK('hook')), (99, PK('hook'))])]

    def fx(s, c):
        E = X()
        img = super().fx(c)
        L = E.Layer()
        x, y = c.px('giga', 'Head', 1)
        E.text(L.c, '1', x + 130, y - 30, 190, 'fff3cf', out='17131f', ow=20, out2='e8433f', ow2=36, skew=.1)
        return E.over(img, L) * E.ease(c.n / 6)


@shot
class k03(Card):
    """Troll is helping to clean up."""
    size, subj, set, SIDE = 'WS', 'troll+bonk', 'street', 1
    look = dict(sun=(210, 36))
    setk = dict(rubble=1.0)
    TEXT = (('VOICES', 'SYNTHETIC, EVERY ONE'), ('DRAWN IN', 'BLENDER'), ('TROLL', 'PROBLEM SOLVED'))
    CAM = [(0, (-.3, -4.4, .9), (.75, 0, 1.05), 31, 0), (1, (-.45, -4.3, .9), (.62, 0, 1.05), 31, 0, 'lin')]

    def cast(s):
        sweep = dict(clip='idle', ph=0, aims=[('LeftArm', (.30, -.70, -.65)), ('RightArm', (-.30, -.70, -.65)), ('LeftForeArm', (-.10, -.75, -.65)), ('RightForeArm', (.10, -.75, -.65)), ('LeftUpLeg', (.30, -.75, -.60)), ('RightUpLeg', (-.30, -.10, -.95)), ('LeftLeg', (.05, .10, -1)), ('RightLeg', (-.05, .80, -.60))], turn={'Spine': (34, 0, 0), 'Head': (-20, 0, -20)}, hips=(0, 0, -.16))
        return [P('troll', (-.25, 0, 0), 150, id=1, keys=[(0, sweep), (99, sweep)]), P('bonk', (-1.55, .7, 0), 130, id=2, clip='ready', ph=6), P('swordcat', (1.0, 1.6, 0), 200, clip='idle', ph=10)]


@shot
class k04(Card):
    """Everybody in the picture."""
    bars, size, subj, set = 2.25, 'WS', 'everyone', 'street'
    look = dict(sun=(200, 40))
    setk = dict(rubble=.2)
    CAM = [(0, (0, -8.4, 1.35), (0, 0, 1.25), 34, 0), (1, (0, -7.7, 1.35), (0, 0, 1.25), 34, 0, 'lin')]

    def cast(s):
        fr_ = (('pudgy', -2.3), ('apu', -1.25), ('pepe', -.30), ('popcat', 1.9))
        mid = (('swordcat', -2.9), ('bonk', -1.75), ('chillguy', -.75), ('giga', .75), ('thisisfine', 2.75), ('troll', 3.6))
        bk = (('toshi', -3.3), ('michi', -2.1), ('cate', -1.0), ('pnut', .1), ('lmao', 1.5), ('ket', -4.2))
        f = dict(pepe='smile', apu='star', giga='smirk')
        o = [P(u, (x, 0, 0), 180 - x * 4, clip='win' if u != 'popcat' else 'idle', ph=30, face=f.get(u), scale=.8 if u == 'apu' else 1) for u, x in fr_]
        o += [P(u, (x, 1.25, 0), 180 - x * 4, clip='idle' if u in ('chillguy', 'giga') else 'ready', ph=8, face=f.get(u), scale=G if u == 'giga' else 1) for u, x in mid]
        return o + [P(u, (x, 2.5, .25), 180 - x * 3, clip='win', ph=20) for u, x in bk] + [P('moodeng', (2.6, 3.4, 0), 190, clip='idle', scale=1.6)]

    def fx(s, c):
        E = X()
        img = c.finish(c.motes(c.base(), 'petal', 40, 3, None, .5, 1.2))
        lum = img.mean(-1, keepdims=True)
        img = (lum + (img - lum) * .85) * .94 + E.hexc('fff0d8') * .06
        k = E.ease((c.sec - 1.2) / .6)
        y = E.np.linspace(0, 1, E.H, dtype=E.np.float32)[:, None, None]
        img = img * (1 - .5 * k * E.np.clip((y - .72) / .2, 0, 1))
        L = E.Layer()
        E.caption(L, 'THANK YOU FOR HOLDING', 960, 985, 76, 'ffffff', a=k, align='c', face='en')
        img = E.over(E.np.clip(img, 0, 1), L)
        return img * E.ease(c.n / 6) * (1 - E.ease((c.n - s.n + 14) / 13))


# ------------------------------------------------------------------ the moon
@shot
class h01(Shot):
    """Very quiet. The Earth, small. A flag."""
    bars, size, subj, set, light, rate = 1.75, 'EWS', 'moon', 'moon', 'moon', 4
    CAM = [(0, (0, -14, 2.0), (3.5, 10, 6.0), 26, 0), (1, (0, -12, 1.6), (3.0, 10, 5.4), 26, 0, 'lin')]

    def fx(s, c):
        E = X()
        return c.finish(c.base()) * E.ease((c.n - 6) / 24)


@shot
class h02(Shot):
    """It is not alone up there."""
    bars, size, subj, set, light, rate = 3.0, 'WS', 'them', 'moon', 'moon', 3
    look = dict(sun=(18, 26), lit=(.60, .66, .95), shade=('10122a', '0a0b1c'), rim=('8fb0ff', 60, 5))
    CAM = [(0, (0, -9.5, .8), (0, 0, 2.5), 25, 0), (1, (0, -8.6, .8), (0, 0, 2.6), 25, 0, 'lin')]
    WHO = ((0, 0, 1.55, 14), (-3.1, 2.2, 1.35, 42), (3.2, 2.0, 1.4, 48), (-6.0, 5.0, 1.5, 56), (6.2, 5.2, 1.5, 60))

    def cast(s):
        return [P('whale', (x, y, 0), 180 - x * 3, name=f't{i}', scale=k * 1.35, sp=.3, ph=i * 11) for i, (x, y, k, t) in enumerate(s.WHO)]

    def fx(s, c):
        E = X()
        img = c.base()
        img = img * (1 - c.chars[..., None] * .55) if c.chars.ndim == 2 else img * (1 - c.chars * .55)
        for i, (x, y, k, t) in enumerate(s.WHO):
            if c.n >= t:
                img = c.eyeglow(img, f't{i}', 'ff3020', (1.1 if i == 0 else .75) * E.snap((c.n - t + 1) / 6))
        img = c.finish(img)
        k = E.ease((c.sec - 3.6) / .5)
        img = img * (1 - k)
        L = E.Layer()
        k2 = E.ease((c.sec - 3.9) / .3) * (1 - E.ease((c.n - s.n + 8) / 7))
        E.caption(L, '次回につづく', 960, 520, 92, 'ffffff', align='c', a=k2)
        E.caption(L, 'TO BE CONTINUED', 960, 610, 40, 'ff8a80', align='c', a=k2, face='en')
        return E.over(img, L)
