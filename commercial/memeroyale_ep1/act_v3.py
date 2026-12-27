"""The third cut: every moment of the two big fights gets the camera that belongs to it (cuts inside shots, cameras fixed to weapons and bodies, the victim's eyes,
a crash zoom, time standing still), plus two new exchanges and more effects. Shots keep their place; CUTS = [(first frame, camera)] replaces the old camera piece by piece.
Loaded last (core.ACTS)."""
import math

import numpy as np

import act_b as B
import act_c as C_
import act_x as A
from act_x import F, Fast, X, blow, chest, flurry, gone, gut, head, neon, rush, trail, whip
from core import J_, P, SHOTS as S, Mount, Shot, acc, ease, keys, mix, shot, snap

V = lambda *a: np.array(a, float)
UP = V(0, 0, 1)
G3 = ('1f9a4c', '8cff8a', 'ffffff')


def cam(loc, look, lens=24, roll=0.0, fish=0.0):
    return dict(loc=tuple(float(q) for q in loc), look=tuple(float(q) for q in look), lens=lens, roll=roll, fish=fish)


def fwd(J, who, bone='Head'):
    """The way somebody faces, on the floor plane (from the eyes' side of the head: the bone's z in this rig)."""
    R = np.array(J[who][bone + ':R'])
    f = R[:, 2] * V(1, 1, 0)
    n = np.linalg.norm(f)
    return f / n if n > .15 else V(0, 1, 0)


def ecu(J, who, dist, az=0.0, up=0.0, lens=34, roll=0.0, fish=0.0, dx=0.0, dz=0.0):
    """A close-up that finds the face: dist metres in front of the eyes, az degrees round to the side, up metres higher; dx, dz slide the picture."""
    e, d = J_(J, who, 'Eye'), J_(J, who, 'Eye', 1) - J_(J, who, 'Eye')
    d = d * V(1, 1, .35)
    d = d / np.linalg.norm(d)
    a = math.radians(az)
    d = V(d[0] * math.cos(a) + d[1] * math.sin(a), d[1] * math.cos(a) - d[0] * math.sin(a), d[2])
    r = V(-d[1], d[0], 0)
    return cam(e + d * dist + UP * up, e + r * dx + UP * dz, lens, roll, fish)


def add(name, over=None, **k):
    """Change a shot of the earlier cuts: new cameras (CUTS), values, and effects laid over its own."""
    c = S[name]
    for a, b in k.items():
        setattr(c, a, b)
    if over:
        old = getattr(c, 'over', None)
        c.over = (lambda s, q, img: over(s, q, old(s, q, img))) if old else over
    return c


def seg0(s, c, i):
    """Frames since piece i began, or None if this is another piece."""
    j, a, b = s.seg(c.n)
    return c.n - a if j == i else None


# ================================================================== the street
# Apu, down: 1 his own eyes, hands coming; 2 his face; 3 from between their feet
def b03_pov(s, n, k, J):
    h = J_(J, 'apu', 'Head', 1)
    w = .035 * math.sin(n * 1.1)
    return cam(h + V(w, .32, .10 + .02 * math.sin(n * .7)), h + V(.35 * math.sin(n * .24), 1.6, 1.25), 14, 7 * math.sin(n * .3), .22)


def b03_face(s, n, k, J):
    h = J_(J, 'apu', 'Head') * .45 + J_(J, 'apu', 'Head', 1) * .55
    u = k / 17
    return cam(h + V(.28 - .05 * u, 1.0 - .18 * u, .12), h + V(0, 0, .02), 34, -8 + 4 * u)


add('b03', CUTS=[(0, Mount(b03_pov)), (18, Mount(b03_face)), (36, [(0, (-1.15, 2.75, .22), (.05, 0, .62), 21, -9), (1, (-.75, 2.45, .20), (.05, 0, .66), 21, -3, 'lin')])], rate=2)


# the bat: down its length to the one who holds it
def b04_bat(s, n, k, J):
    g, t = J_(J, 'bonk', 'prop'), J_(J, 'bonk', 'prop', 1)
    h = J_(J, 'bonk', 'Head', 1)
    u = ease(k / 20)
    q = ecu(J, 'bonk', mix(1.75, .95, u), mix(-38, -16, u), mix(.35, .02, u), 30, 14 - 12 * u, .1)
    return dict(q, look=mix(tuple(t + (g - t) * .3), q['look'], ease(k / 9)))


def b04_over(s, c, img):
    E = X()
    L = E.Layer()
    E.streaks(L.c, c.slow, ['ffe9a0', 'ffffff'], 14, 12, a=.35, thick=(1, 7))
    return E.over(img, L, c.chars)


add('b04', b04_over, CUTS=[(0, Mount(b04_bat))], rate=1)


# BONK: 1 the charge, between a Paper Hand's legs; 2 on the bat; 3 flying backwards with the one he hit; 4 low behind him, looking after it
def b05_bat(s, n, k, J):
    g, t = J_(J, 'bonk', 'prop'), J_(J, 'bonk', 'prop', 1)
    d = (t - g) / np.linalg.norm(t - g)
    a = (g + t) / 2 - J_(J, 'bonk', 'Head')                    # away from the head, square to the bat
    a = a - d * (a @ d) + UP * .35 * (1 - abs(d[2]))
    a = a / np.linalg.norm(a)
    u = ease((k - 2) / 2.5)                                    # wound up: his face over the bat. Coming down: the enemy rushes up at us
    h = J_(J, 'w0', 'Head')
    v = h - t
    v = v / max(.01, np.linalg.norm(v))
    p0, p1 = g + (t - g) * .28 + a * .17, g + (t - g) * .45 - v * .30 + UP * .16
    return cam(mix(p0, p1, u), mix(t + d * .9 + a * .03, h * .7 + t * .3, u), mix(14, 15, u), 8 * math.sin(k * .9), .35)


def b05_fly(s, n, k, J):
    h = J_(J, 'w0', 'Spine2')
    u = k / 15
    return cam(h + V(.55 - .2 * u, 1.25, -.05 - .10 * u), h + V(-.12, -1.0, -.10), 17, -12 + 26 * u, .25)


def b05_over(s, c, img):
    E, f, H = X(), F(), s.HIT
    k = c.n - H
    L = E.Layer()
    if k < 0:
        f.edge(c, L, 'bonk', ('fff6d0', 'ffb02a'), 4)
        if c.n >= 7:
            E.focus(L.c, 960, 500, c.seed, 'ffffff', 80, 560, 220, a=.55)
    if 2 <= k < 34:
        f.shards3d(c, L, (0, 1.2, 1.3), 34, k / 24, 5, 4.6, 3.2, .085, ('ffd23a', 'c8402a'))
        f.cracks3d(c, L, (0, .3, 0), 2.6, snap(k / 6), 4, 9, 'ffd0a0')
    if 2 <= k < 19:
        E.streaks(L.c, c.seed, ['ffffff', 'ffd0a0', '3a0c24'], 46, 90 if False else 4 * math.sin(k), a=.55, thick=(2, 20))
    return E.over(img, L, c.chars)


add('b05', b05_over, CUTS=[(0, [(0, (.42, 2.2, .24), (0, -.6, .95), 20, 9), (1, (.36, 1.9, .24), (0, -.2, 1.05), 20, 4, 'lin')]), (7, Mount(b05_bat)), (17, Mount(b05_fly)),
                             (33, [(0, (.95, -1.75, .42), (-.05, 2.4, 2.3), 20, -9), (1, (.80, -1.55, .36), (-.05, 2.6, 2.9), 20, -4, 'lin')])], NEAR=.10)


# up, through the clouds
def b06_over(s, c, img):
    E, f = X(), F()
    L = E.Layer()
    for i, n0 in enumerate((3, 8, 13)):
        k = c.n - n0
        if 0 <= k < 20:
            x, y = c.cam((20 + n0 * 4.2, 6 + n0 * 1.35, 9 + n0 * 2.05 - n0 * n0 * .012))
            E.ring(L.c, x, y, 40 + 22 * k, 26 * (1 - k / 20), 'fff0f4', .9, .55, i)
    f.clouds(c, L, .8, 3, 'f0a0a0', '8a2848', '3a0c2a', 5, 200, 26, True)
    return E.over(img, L, c.chars)


add('b06', b06_over)


# Popcat, from the other end: 1 you are one of them, jumping at the little cat, and then you are not; 2 over the cat's shoulder, the next ones; 3 into the mouth
B7 = (9, 27, 43)


def b07_pov(s, n, k, J):
    h = J_(J, 'popcat', 'Head')
    q = n - B7[0]
    a, z = V(.55, 3.3, 1.75), V(.02, 1.02, 1.28)
    if q < 1:
        u = acc(n / B7[0], 1.7)
        p = a + (z - a) * u
        return cam(p + V(.05 * math.sin(n * 1.9), 0, .05 * abs(math.sin(n * 1.6))), h + V(.05, .1, .10), 17, -10 + 14 * u, .18)
    u = snap(q / 10, 2.4)
    p = z + (V(1.0, 4.9, 2.7) - z) * u
    return cam(p, h + V(.1, .2, .1 + 1.1 * u), 17, 4 + 62 * u, .18)


def b07_mouth(s, n, k, J):
    h = J_(J, 'popcat', 'Head')
    f = V(math.sin(math.radians(28)), math.cos(math.radians(28)), 0)
    u = ease(k / 17)
    m = h + f * .30 + UP * .12
    return cam(m + f * mix(1.25, .42, u) + V(.12, 0, -.10) * (1 - u), m - f * .1, mix(28, 22, u), mix(-14, 4, u), .15)


class b07(S['b07']):
    """Popcat, from where they stand: the last thing they ever see."""
    after = instead = None
    POPS = B7
    rate = 1
    CUTS = [(0, Mount(b07_pov)), (19, [(0, (-1.75, -.65, 1.75), (.35, 2.2, 1.0), 21, 9), (1, (-1.55, -.45, 1.60), (.35, 2.4, 1.10), 21, 3, 'lin')]), (37, Mount(b07_mouth))]

    def cast(s):
        k = lambda n: max([0] + [math.exp(-(n - f) / 3) for f in s.POPS if n >= f])
        pre = lambda n: max([0] + [ease(1 - (f - n) / 5) for f in s.POPS if 0 < f - n < 5])        # he breathes in first
        o = [P('popcat', (-.55, -.2, 0), 28, clip='ready', turn=lambda n: {'Head': (-16 * k(n) + 8 * pre(n) + 4, 0, 0), 'Spine1': (-10 * k(n) + 8 * pre(n) + 2, 0, 0)}, scale=lambda n: 1 + .07 * k(n) - .04 * pre(n))]
        B70, B71 = s.POPS[:2]

        def me(n):                                             # my own arms, in front of my own eyes
            c = b07_pov(s, min(n, B70), n, {'popcat': {'Head': [[-.5, -.15, 1.05], [0, 0, 0]]}})
            d = V(*c['look']) - V(*c['loc'])
            return tuple(V(*c['loc']) - d / np.linalg.norm(d) * V(1, 1, 0) * .34 - UP * 1.42)
        o.append(B.ph('w1', me, 197, clip='attack1', ph=8, sp=0, aims=[('LeftArm', (.16, -.96, -.08)), ('RightArm', (-.16, -.96, -.02)), ('LeftForeArm', (-.10, -.93, .30)), ('RightForeArm', (.10, -.90, .36))], hide=lambda n: n > B70 + 1, scale=1.0))
        for i, (x, y, z, t) in enumerate(((.55, 1.9, .55, 0), (-.45, 2.7, .30, 2), (1.25, 2.9, .75, 3), (.1, 3.9, .15, 5))):       # the next four are in the air when it comes
            f0 = B71 + t
            o.append(B.ph(f'w{i + 2}', lambda n, x=x, y=y, z=z: (x, y - .16 * (min(n, B71 + 1) - B71 + 8) + 1.2, z + .02 * (n - 19)), 180 + 14 * (-1) ** i, clip='attack1', ph=6 + 2 * i, sp=0, aims=B.REACH if i % 2 else (), pitch=14, hide=lambda n, f0=f0: n < 18 or n >= f0 + 1))
        return o

    def fx(s, c):
        E, f = X(), F()
        img = B.eyes(c, c.base())
        i, a, b = s.seg(c.n)
        P0 = V(*c.j('popcat', 'Head')) + V(.14, .27, .12)
        x, y = c.cam(P0)
        z = c.cam.scale(P0)
        q = c.n - s.POPS[i]
        if q in (0, 1) and i < 2:
            return E.V.impact(c, x, y, hot=('ffffff', 'ff9ac8')[q], seed=i)
        L = E.Layer()
        if q < 0:                                              # everything is pulled towards the mouth first
            E.focus(L.c, x, y, c.seed, '2a0c20', 70, 520, 240, a=.5 * ease((q + 8) / 8))
            for j in range(3):
                r = z * (.25 + .22 * ((-q + j * 3) % 9))
                E.ring(L.c, x, y, r, 7, 'ffd0e8', .5, 1.0, j)
            img = E.over(img, L, c.chars)
            if i == 2:
                img = c.glow(img, (x, y), 120 + 18 * (q + 8), 'ff9ac8', .5, False)
        else:
            for j in range(4):                                 # walls of air
                r = z * (.30 + .42 * (q - j * 1.6))
                if q - j * 1.6 > 0:
                    E.ring(L.c, x, y, r, z * .17 * max(0, 1 - q / 14), ('ffffff', 'ffd0e8', 'ff9ac8', 'ffffff')[j], max(0, 1 - q / 14), 1.0, i + j)
            E.focus(L.c, x, y, c.seed, 'ffffff', 80, 480 + 20 * q, 240, a=max(0, .75 - q / 16))
            img = E.over(img, L, c.m[..., 0] if i == 1 else None)
            L = E.Layer()
            if i == 0:                                         # that was me: hands first, then the rest, straight up past the lens
                g = np.random.default_rng(7)
                for j in range(150):
                    t = (q + g.uniform(-1, 3)) / 11
                    if t <= 0:
                        continue
                    a_, r_ = g.uniform(0, 6.28), g.uniform(.3, 1.2)
                    px, py = 960 + math.cos(a_) * (180 + 1300 * r_ * t), 620 + math.sin(a_) * (150 + 900 * r_ * t)
                    R, t_ = g.uniform(8, 62) * (1.15 - .6 * t), g.uniform(0, 6) + q * .35
                    if R > 1:
                        pg = [(px + math.cos(t_ + e * 1.57) * R, py + math.sin(t_ + e * 1.57) * R * .62) for e in range(4)]
                        L.c.drawPath(E.poly(pg), E.stroke('4a1a28', 3))
                        L.c.drawPath(E.poly(pg), E.fill(('2a0d1c', 'fff4ec', 'ffb8b0', '7a2038', 'ff3038')[j % 5]))
            if i == 1:
                for j, (wx, wy, wz, t) in enumerate(((.55, 1.9, .55, 0), (-.45, 2.7, .30, 2), (1.25, 2.9, .75, 3), (.1, 3.9, .15, 5))):
                    u = (q - t) / 20
                    if 0 <= u < 1:
                        p = (wx, wy, wz + 1.1)
                        X_, Y_ = c.cam(p)
                        f.paper(L, 60 + j, X_, Y_, u, 46, 560, 420, 44)
                        E.smoke(L.c, E.dust(70 + j, X_, Y_ + 120, 240, 60, u, 8), lit='ffe0e8', mid='c86a90', ink='4a1a38') if u < .7 else None
            f.shards3d(c, L, (P0[0] + .3, P0[1] + 1.2, .1), 26, q / 24, 3 + i, 4.5, 3.6, .09)
            f.cracks3d(c, L, (P0[0], P0[1], 0), 3.4, snap(q / 5), 5 + i, 10, 'ffb0d0') if i == 1 else None
            img = E.over(img, L)
        L = E.Layer()
        w = E.V.pop(c.n, s.POPS[i], 13)
        if w:
            E.big(L, ('ポンッ', 'POP!', 'ポンッ！！')[i], (1500, 1460, 960)[i], (250, 260, 880)[i], (230, 300, 260)[i] * min(w, 1.2), 'ffffff', out2='ff4a9a', rot=(9, 7, -4)[i], **({'face': 'en'} if i == 1 else {}))
        img = E.over(img, L)
        for t in s.POPS:
            c.bump(t, 0, -50, 3)
        c.shake(18 * math.exp(-q / 6) if q >= 0 else 2)
        img = c.finish(img)
        return img + (1 - img) * max(0, (q - 5) / 5) * .92 if i == 0 and q > 5 else img            # and then only white


S['b07'] = b07


# Swordcat: 1 the eyes; 2 the ring from above, spinning up
def b08_eyes(s, n, k, J):
    u = snap(k / 14, 2)
    return ecu(J, 'swordcat', mix(1.05, .62, u), 8, -.02, 40, mix(9, 5, u))


def b08_top(s, n, k, m):
    u = k / m
    return cam((0, -.4, mix(3.2, 8.2, snap(u, 2.4))), (0, 0, .3), 30, mix(-70, 26, snap(u, 2)))


def b08_over(s, c, img):
    E, f = X(), F()
    if s.seg(c.n)[0] == 0:
        for p in c.eye('swordcat')[:0]:
            pass
        x, y = c.px('swordcat', 'Head', 1)
        L = E.Layer()
        E.streaks(L.c, c.slow, ['ffffff', 'ff8a9a'], 26, 0, a=.4, thick=(2, 12))
        img = E.over(img, L, c.chars)
        return f.glint(img, 960 + 250, 420, (c.n - 7) / 8, 1.2, 'ffffff') if c.n >= 7 else img
    return img


add('b08', b08_over, CUTS=[(0, Mount(b08_eyes)), (15, b08_top)])


# the blade goes home: 1 along the steel; 2 the hilt; 3 behind the cat, they come apart
def b10_steel(s, n, k, J):
    u = ease(k / 24)
    return ecu(J, 'swordcat', mix(1.25, .60, u), mix(-34, -12, u), mix(-.10, .0, u), 36, mix(14, 4, u))


class b10(S['b10']):
    after = instead = None
    LATE = 8
    CUTS = [(0, Mount(b10_steel)), (28, [(0, (-.45, 2.75, .40), (.42, -1.2, 1.08), 26, -7), (1, (-.40, 2.35, .38), (.42, -1.2, 1.12), 26, -3, 'lin')])]
    rate = 1

    def cast(s):
        o = super(S['b10'], s).cast()
        for i, p in enumerate(o[1:]):
            p['hide'] = lambda n, i=i: n >= s.GO + s.LATE + 4 + i * 2
        return o


b10.fx = lambda s, c, old=S['b10'].fx: old(s, c)
S['b10'] = b10


def b10_over(s, c, img):
    E, f = X(), F()
    if s.seg(c.n)[0] == 1:
        k = c.n - 28
        L = E.Layer()
        for i, (a, b) in enumerate(((-1.7, -2.3), (-.65, -3.4), (.9, -2.6), (2.0, -3.6), (.2, -4.8), (-2.6, -4.6))):
            u = (k - 4 - 2 * i) / 22
            if -.2 <= u < .15:
                x, y = c.cam((a, b, 1.0))
                f.cut(L, (x - 260, y + 130 - 40 * (i % 3)), (x + 260, y - 130 + 40 * (i % 3)), 16, 1, 'ffffff', 'ff3a50')
            if 0 <= u < 1:
                x, y = c.cam((a, b, 1.0))
                f.paper(L, 80 + i, x, y, u, 44, 620, 520, 34)
        img = E.over(img, L, c.m[..., 1])
    return img


add('b10', b10_over)


# Pudgy: 2 the pins' side of the lane
def b11_over(s, c, img):
    E, f = X(), F()
    y0 = -18 + c.n * .62
    L = E.Layer()
    for i, a in enumerate((-5.0, -1.0, 4.5)):
        k = c.n - (a + 18) / .62
        if 0 < k < 24:
            f.shards3d(c, L, (-.4, a, .5), 26, k / 24, 20 + i, 3.4, 3.6, .10, ('e8fbff', '7ac0e8'))
    if s.seg(c.n)[0] == 1:
        E.focus(L.c, *c.px('pudgy', 'Head'), c.seed, 'dff6ff', 70, 520, 220, a=.55)
    return E.over(img, L, c.chars if s.seg(c.n)[0] == 1 else None)


add('b11', b11_over, CUTS=[(0, None), (21, [(0, (.42, 9.9, .16), (-.15, 0, .85), 27, 8), (.8, (.40, 9.7, .16), (-.12, 1.5, .80), 25, 4, 'lin'), (1, (.38, 9.9, .14), (-.05, 4.5, .85), 20, -4, 'in_')])])


# This is fine: 1 fire in his eyes; 2 the man himself; 3 from behind, the whole street burning round one small hat
def b12_eyes(s, n, k, J):
    return ecu(J, 'thisisfine', .98 - .016 * k, -10, .0, 34, 5 - .3 * k)


def b12_over(s, c, img):
    E, f = X(), F()
    j, a, b = s.seg(c.n)
    k = c.n - a
    if j == 0:
        return c.glow(img, (960, 1000), 1100, 'ff8a2a', .30, False)
    if j == 2:
        q = c.glow(img, (960, 420), 900, 'ff9a3a', .25, False, c.chars)
        L = E.Layer()
        x, y = c.px('thisisfine', 'Hips')
        for i in range(3):                                     # a ring of fire goes out from him
            r = ((c.n - a) * 26 + i * 260) % 900
            E.ring(L.c, x, y + 160, 120 + r, 30 * (1 - r / 900), 'ffd07a', .7 * (1 - r / 900), .34, i)
        return E.over(q, L, c.chars)
    return img


add('b12', b12_over, look=dict(sun=(48, 26), rim=('ffd25a', 90, 11), shade=('c0583a', '6a2440'), stint=(.34, .20, .34), haze=('4a1030', 80, .9)), HAND=.006,
    CUTS=[(0, Mount(b12_eyes)), (12, [(0, (.32, 2.35, .80), (0, -1.6, 1.08), 34, -6), (1, (.22, 1.85, .80), (0, -1.4, 1.10), 34, -2, 'lin')]), (40, [(0, (.95, -3.6, .32), (-.1, 2.5, 1.7), 19, 8), (1, (.70, -3.9, .26), (-.1, 2.5, 1.85), 19, 2, 'lin')])])


# Moo Deng: 1 they see it coming; 2 the camera is on her head
def b13_face(s, n, k, J):
    u = k / 30
    return ecu(J, 'moodeng', mix(1.55, 1.9, u), mix(-26, 14, ease(u)), -.28, 21, mix(-12, 8, u), .2, dz=.10)


def b13_over(s, c, img):
    E, f = X(), F()
    k = c.n - s.HIT
    L = E.Layer()
    if k > 0:
        for i, (x, y) in enumerate(((-1.6, 2.2), (.9, 2.2), (1.5, 3.2))):
            f.shards3d(c, L, (x, y, .2), 22, k / 24, 30 + i, 4.0, 4.2, .12)
        f.cracks3d(c, L, (-.4, 2.6, 0), 4.0, snap(k / 6), 8, 11)
    else:
        for i in range(3):
            f.shards3d(c, L, (-.9 + i * .9, .2 + i, 0), 8, ((c.n + i * 3) % 9) / 24, c.n // 9 * 5 + i, .8, 2.2, .06)        # the road jumps
    return E.over(img, L, c.chars if k < 0 else None)


add('b13', b13_over, look=dict(sun=(200, 40), shade=('9a6a90', '5a3a64'), rim=('ffd0b0', 60, 7)), CUTS=[(0, [(0, (.55, -.9, .22), (-.2, 6, 1.15), 19, 9), (1, (.35, -.5, .20), (-.35, 4, 1.05), 17, -6, 'in_')]), (24, Mount(b13_face))])


# the six of them: six crash zooms on the beat, then round them at arm's length
LINE6 = [('pepe', 0.0, 0), ('bonk', -1.35, 0), ('swordcat', 1.30, 0), ('thisisfine', -2.60, 0), ('popcat', 2.55, 0), ('chillguy', -3.9, 0)]
COL6 = ('8cff8a', 'ffd23a', 'ff5a6a', 'ff8a2a', 'ff8ac8', 'ffb07a')


def b15_face(s, n, k, J):
    i = min(5, n // 5)
    u = LINE6[i][0]
    q = n - 5 * i
    return ecu(J, u, mix(2.0, (.95, 1.15, .85, 1.0, .95, .95)[i], snap((q + 1) / 3, 2)), (14, -16, 18, -18, 22, -24)[i], -.06, 34, (13, -13)[i % 2] * (1 - .4 * q / 5))


def b15_go(s, n, k, m):
    u = k / m
    return cam((mix(.9, -.4, u), mix(4.3, 4.6, snap(u, 2)), .24), (mix(-.3, -1.6, ease(u)), 0, mix(1.35, 1.15, ease(u * 1.3))), mix(21, 26, ease(u)), mix(-9, 3, u))


class b15(S['b15']):
    """Six faces, six crash zooms. Then they are gone, each a different way: over the lens, up the wall, past your ear. Two of them do not run for anybody."""
    after = instead = None
    look = dict(sun=(300, 34))
    GO = dict(pepe=35, bonk=38, swordcat=41, popcat=44)
    WAY = dict(pepe=lambda k: (.02 * k, .46 * k, .34 * k - .010 * k * k), bonk=lambda k: (-.05 * k - .004 * k * k, .52 * k, .10 * abs(math.sin(k * .5))), swordcat=lambda k: (.44 * k, .34 * k, .20 * k), popcat=lambda k: (.12 * k, .40 * k, max(0, .42 * k - .022 * k * k)))
    CUTS = [(0, Mount(b15_face)), (30, b15_go)]

    def cast(s):
        import poses
        o = []
        for i, (u, x, h) in enumerate(LINE6):
            t = s.GO.get(u)
            if t:
                w = s.WAY[u]
                pos = lambda n, x=x, w=w, t=t: tuple(a + b for a, b in zip((x, 0, 0), w(max(0, n - t))))
                if u == 'pepe':
                    K = dict(keys=[(0, poses.key('pepe', 'guard')), (t - 4, poses.key('pepe', 'guard')), (t - 1, poses.key('pepe', 'crouch')), (t + 3, poses.key('pepe', 'fly'), 'lin'), (90, poses.key('pepe', 'fly'))], face='shout', fist=True)
                else:
                    K = dict(keys=[(0, dict(clip='ready', ph=6)), (t - 3, dict(clip='ready', ph=12))] + [(t + 2 * j, dict(clip='run', ph=(3 * j) % 15), 'lin') for j in range(1, 14)])
                o.append(P(u, pos, h, id=i + 1, pitch=lambda n, t=t, u=u: 0 if n < t else min(58 if u == 'pepe' else 22, 14 * (n - t)), roll=lambda n, t=t, u=u: 0 if n < t or u != 'swordcat' else 24, hide=lambda n, t=t, pos=pos: pos(n)[1] > 5.4 and abs(pos(n)[0]) < 1.6 and pos(n)[2] < 1.2, **K))
            else:
                o.append(P(u, lambda n, x=x: (x + (.9 if x > -3 else .6) * ease((n - 50) / 30), .024 * max(0, n - 48), 0), h, id=i + 1, clip='walk' if u == 'chillguy' else 'idle', ph=i * 9, sp=.8))
        for i in range(8):
            o.append(B.ph(f'w{i}', (lambda n, i=i: (-6 + 1.7 * i, -9 - 1.3 * (i % 3) + .06 * max(0, n - 30), 0)), 0, clip='walk', ph=i * 5, sp=1, aims=B.REACH, hide=lambda n: n < 30))
        return o

    def fx(s, c):
        E, f = X(), F()
        n = c.n
        img = B.eyes(c, c.base())
        if n < 30:
            i = n // 5
            q = n - 5 * i
            bg = E.V.speedbg(c, [(0, '1c0818'), (.55, '5a1236'), (1, COL6[i])], ['ffffff', COL6[i], '1c0818'], (18, -18)[i % 2], 60)
            m = c.chars[..., None]
            img = bg * (1 - m) + img * m
            img = f.aura(c, img, c.chars, ((COL6[i], .35), (COL6[i], .5), ('ffffff', .7)), 120, 26, .8)
            img = c.finish(img)
            return f.fringe(img + (1 - img) * (.65 if q == 0 else 0), 10 - 3 * q)
        L = E.Layer()
        for j, (u, t) in enumerate(s.GO.items()):              # the road breaks where each of them stood; a coloured line where they went
            k = n - t
            if k < 0:
                continue
            x = next(a for b_, a, _ in LINE6 if b_ == u)
            if k < 40:
                f.cracks3d(c, L, (x, 0, 0), 1.7, snap((k + 1) / 5), j, 9, COL6[('pepe', 'bonk', 'swordcat', '', 'popcat').index(u)])
                f.shards3d(c, L, (x, 0, 0), 24, (k + .5) / 24, j, 2.6, 4.4, .07) if k < 20 else None
                X_, Y_ = c.cam((x, 0, .1))
                E.smoke(L.c, E.dust(j, X_, Y_, 340, 80, min(1, k / 22), 8), lit='ffd8c8', mid='c87a88', ink='4a1a38') if k < 22 else None
            col = dict(pepe=('0f7a3a', '58ff7a'), bonk=('c8701a', 'ffd23a'), swordcat=('7a0c28', 'ff3a50'), popcat=('b81a7a', 'ff8ac8'))[u]
            pts = [V(x, 0, .9) + V(*s.WAY[u](q)) for q in range(max(0, k - 14), k + 1)]
            pts = [p for p in pts if c.cam.z(p) > .5]
            if len(pts) > 2 and k < 30:
                f.ribbon(L, c, pts, .26 * max(0, 1 - k / 30), col)
                f.ribbon(L, c, pts, .08 * max(0, 1 - k / 30), (col[1], 'ffffff'))
        img = E.over(img, L, c.chars)
        for t in s.GO.values():
            c.bump(t, 0, 26, 3)
        c.shake(3 + 12 * sum(math.exp(-(n - t) / 3) for t in s.GO.values() if n >= t))
        return c.finish(c.motes(img, 'ember', 40, 7, None, 1.4))


S['b15'] = b15


# the Troll: a crash zoom, from the street to his teeth
def b16_zoom(s, n, k, m):
    u = snap((k - 7) / 6, 3)
    return cam((mix(2.4, .9, u), mix(-15.0, -11.4, u), mix(-2.6, .6, u)), (mix(-.2, 0, u), mix(-8.6, -8.9, u), mix(1.35, 1.86, u)), mix(26, 70, u), mix(9, -8, u))


def b16_over(s, c, img):
    E = X()
    L = E.Layer()
    k = c.n - 7
    if 0 <= k < 9:
        E.focus(L.c, 960, 520, c.seed, 'ffffff', 90, 420, 260, a=.8 * (1 - k / 9))
    return E.over(img, L, c.chars)


add('b16', b16_over, rate=1, CUTS=[(0, b16_zoom), (20, [(0, (.62, -10.55, 1.05), (.02, -8.9, 1.66), 34, 9), (1, (.52, -10.25, 1.05), (.02, -8.9, 1.68), 34, 5, 'lin')])])


# one take down the street, but in among them: the camera swings round every blow and is thrown on to the next
AZ = (-105, -165, -60, -120, -30, -100, -160, -50, -95)
HZ = (.55, 1.55, .40, .95, .35, 1.5, .5, .45, .30)


def bfa_cam(s, n, k, m):
    T = [r[2] for r in s.ROW]
    Y = [r[1] for r in s.ROW]
    pts = [(-3, Y[0] - 1.4, AZ[0] - 40, .4)] + [(t, y, a, h) for t, y, a, h in zip(T, Y, AZ, HZ)] + [(58, Y[-1] + 1.6, AZ[-1] - 10, .3)]
    for p, q in zip(pts, pts[1:]):
        if p[0] <= n <= q[0]:
            u = (n - p[0]) / (q[0] - p[0])
            w = ease(ease(u))
            break
    y, a, h = (mix(p[j], q[j], w) for j in (1, 2, 3))
    r = 1.95 + .75 * math.sin(math.pi * u)                    # pulls out between blows, dives in on them
    A_ = math.radians(a)
    i = max([0] + [j for j, t in enumerate(T) if n >= t - 1])
    kick = math.exp(-max(0, n - T[i]) / 1.8) * (1 if i % 2 else -1) if n >= T[i] else 0
    return cam((.05 + math.sin(A_) * r, y + .55 + math.cos(A_) * r, h + .15 * math.sin(math.pi * u)), (.05, y + .60 + .10 * kick, 1.12), 22, 14 * math.sin(n * .21) + 4 * kick, .1)


def bfa_over(s, c, img):
    E, f = X(), F()
    L, T = E.Layer(), E.Layer()
    for u in ('bonk1', 'bonk7', 'swordcat2'):                  # trails behind the people, blows in front
        if u in c.J['joints']:
            f.edge(c, T, u, ('fff6d0', 'ffb02a') if u[0] == 'b' else ('ffffff', 'ff3a50'), 5)
    for i, (u, y, t, q, p) in enumerate(s.ROW):
        k = c.n - t
        if 0 <= k < 13:
            f.shards3d(c, L, (.1, y + 1.1, 1.0), 15, (k + .5) / 24, i, 3.6, 2.6, .055, ('ffd0a0', '7a2038'))
            f.cracks3d(c, L, (.1, y + .5, 0), 1.7, snap(k / 4), i, 7) if i % 2 else None
    return E.over(E.over(img, T, c.chars), L, None)


add('bfa', bfa_over, CUTS=[(0, bfa_cam)])


# Pepe in the middle: 1 close and low; 2 a fast half circle; 3 on the ground when the last one goes over
def bfb_round(s, n, k, m):
    a = math.radians(205 - 118 * ease(k / m))
    return cam((math.sin(a) * 2.15, math.cos(a) * 2.15, mix(.6, 1.5, k / m)), (0, 0, 1.12), 23, mix(-12, 10, k / m))


def bfb_over(s, c, img):
    E, f = X(), F()
    img = f.aura(c, img, c.m[..., 1], height=110, width=24, a=.75)
    L = E.Layer()
    for i, t in enumerate(s.N):
        k = c.n - t
        if 0 <= k < 12:
            sx = 1 if i % 2 == 0 else -1
            f.shards3d(c, L, (sx * .95, 0, 1.3), 12, (k + .5) / 24, i, 3.4, 2.6, .05, ('b8ffb0', '2a6a4a'))
    k = c.n - 25
    if k >= 0:
        f.cracks3d(c, L, (0, 0, 0), 3.2, snap(k / 4), 3, 10, 'c8ffb0')
    return E.over(img, L)


add('bfb', bfb_over, CUTS=[(0, [(0, (.9, -2.25, .45), (.1, 0, 1.12), 23, -11), (1, (.2, -2.0, .55), (0, 0, 1.15), 23, -3, 'lin')]), (11, bfb_round), (22, [(0, (-1.9, -1.35, .20), (-.05, 0, 1.15), 19, 13), (1, (-1.6, -1.75, .16), (-.5, 0, 1.45), 17, -9, 'lin')])])


# Swordcat: 1 running backwards in front of the blade; 2 on one knee in front of what is left
def bfc_run(s, n, k, m):
    x, y = s.at(max(0, n - 1))
    return cam((x * .35 + .25, y - 2.0, .45 + .02 * n), (x * .85, y, .92), 21, 12 * math.sin(n * 1.05), .15)


def bfc_over(s, c, img):
    E, f = X(), F()
    L = E.Layer()
    f.edge(c, L, 'swordcat', ('ffffff', 'ff2a48'), 5, wide=1.2)
    k = c.n - 14
    if k >= 0:
        for i in range(5):
            x, y = (s.PT[i][0] + s.PT[i + 1][0]) / 2, (s.PT[i][1] + s.PT[i + 1][1]) / 2
            f.shards3d(c, L, (x, y, 1.0), 16, (k + .5) / 24, i, 3.6, 3.4, .07, ('ff8a9a', '4a1028'))
            X_, Y_ = c.cam((x, y, 1.0))
            f.paper(L, i, X_, Y_, min(1, k / 9), 24, 420, 320, 26)
    return E.over(img, L, c.m[..., 1])


add('bfc', bfc_over, CUTS=[(0, bfc_run), (14, [(0, (.10, -2.75, .30), (.55, -1.2, .95), 22, -10), (1, (.16, -2.60, .28), (.55, -1.2, .98), 22, -6, 'lin')])])


# Goat, Floki, Walter: 1 the horns, from the belly they land in; 2 the axe comes up past the lens; 3 straight down
def bfd_cam(s, n, k, m):
    i = min(2, n // 7)
    q, x = n - 7 * i, (i - 1) * 30
    u = q / 7
    if i == 0:
        return cam((.16, x + 2.25 - .25 * u, 1.05), (0, x + .1, .98), 19, -10 + 6 * u, .2)
    if i == 1:
        return cam((.75, x + 2.0, .28), (0, x + .25, 1.10), 20, 12 - 6 * u, .1)
    return cam((.3, x - .25 + .2 * u, 3.5 - .5 * u), (.05, x + .75, .8), 24, -28 + 22 * u)


def bfd_over(s, c, img):
    E, f = X(), F()
    i = min(2, c.n // 7)
    k = c.n - 7 * i - 3
    L = E.Layer()
    if i == 1:
        f.edge(c, L, 'floki', ('fff0c0', 'ff7a2a'), 4)
    if k >= 0:
        y = (i - 1) * 30
        f.shards3d(c, L, (0, y + 1.0, .9), 26, (k + .5) / 24, i, 4.6, 3.2, .08, (('ffe08a', '8a5a1a'), ('ff9a5a', '7a2030'), ('8ad8ff', '1a4a8a'))[i])
        f.cracks3d(c, L, (0, y + .6, 0), 2.8, snap((k + 1) / 3), i, 9)
    return E.over(img, L, c.chars)


add('bfd', bfd_over, CUTS=[(0, bfd_cam), (7, bfd_cam), (14, bfd_cam)])
for _c in (bfd_cam,):                                         # n counts over the whole shot
    pass


# ------------------------------------------------------------------ new: Bonk bats Pepe into the crowd
@shot
class bff(Fast):
    """Pepe takes the bat like a springboard."""
    bars, size, subj, set, light, after = 1.0, 'MS', 'pepe+bonk', 'street', 'red', 'bfd'
    look = dict(sun=(200, 34))
    setk = dict(cars=False)
    H0 = dict(pepe=90, wojak=270)
    AT, GO, HITN, LAND = 7, 10, 15, 28
    XW = (-.15, .75, 1.6, 2.3, 3.0)
    X = staticmethod(lambda n: mix(.4, -2.05, n / 7) if n < 7 else -2.05 if n < 10 else min(3.1, -2.05 + .30 * (n - 10)))
    Z = staticmethod(lambda n: mix(2.1, 1.18, (n / 7) ** 1.4) if n < 7 else 1.18 if n < 10 else 1.18 + .10 * math.sin(min(1, (n - 10) / 17) * math.pi))
    SHEET = dict(pepe=[(0, 'wall', (.4, 0, 2.1), dict(face='angry', pitch=-60, h=90)), (7, 'wall', (-2.05, 0, 1.18), dict(face='grit', pitch=-86, h=90), 'in_'), (10, 'wall', (-2.12, 0, 1.18), dict(face='grit', pitch=-86, h=90)),
                       (12, 'fly', (-1.45, 0, 1.22), dict(face='shout', pitch=72, h=90), 'lin'), (15, 'fly', (-.55, 0, 1.25), dict(face='shout', pitch=74, h=90), 'lin'), (26, 'fly', (2.75, 0, 1.22), dict(face='shout', pitch=74, h=90), 'lin'),
                       (28, 'land', (3.2, 0, 0), dict(face='grit', pitch=0, h=90), 'lin'), (34, 'land', (3.75, 0, 0), dict(face='grit', h=90), 'out2'), (43, 'land', (3.85, 0, 0), dict(face='smile', h=90))],
                 wojak=[(0, 'reach', (.55, 0, 0), dict(h=270)), (13, 'reach', (.50, 0, 0), dict(h=270)), (15, 'airF', (.45, 0, .35), dict(h=270), 'lin'), (18, 'airB', (2.2, .7, 1.8), dict(h=270, pitch=-60), 'lin'), (28, 'airB', (5.0, 2.4, 4.6), dict(h=270, pitch=-420), 'lin'), (43, 'airB', (6, 3, 7), dict(h=270, pitch=-700), 'lin')])
    HITS = {15: ('pepe', 'RightHand', 'wojak', *head(1, 0, .06))}
    TINT, LINES = '8cff8a', ('ffffff', 'b8ffb0')

    def cast(s):
        o = [s.fighter('pepe', id=1), s.fighter('wojak', id=2, fist=False, shadow='ff2030')]
        ph = lambda n: 5 + max(0, min(1, (n - 1) / 8)) * 12.5 + max(0, n - 9) * .5
        o.append(P('bonk', (-3.35, 0, 0), 90, clip='attack1', ph=lambda n: min(ph(n), 22), id=3, scale=1.05))
        for i, x in enumerate(s.XW[1:]):
            t = 15 + int((x - s.XW[0]) / .30)
            f, pt = gone(t, x + .75, (-.30, .32, -.25, .28)[i], 0, (.16, (-.13, .15, -.12, .14)[i]), z=.34)
            o.append(B.ph(f'w{i}', f, 270, clip='ready' if i % 2 else 'hit', ph=lambda n, t=t, i=i: 4 + i if n < t else min(8, 2 * (n - t)), aims=B.REACH, pitch=pt))
        for i in range(5):
            o.append(B.ph(f'v{i}', (lambda n, i=i: (-1.0 + 1.5 * i, 3.4 + .5 * (i % 2) - .02 * n, 0)), 180, clip='run', ph=5 * i, aims=B.REACH))
        return o

    def side(s, n, k, m):
        u = k / m
        return cam((mix(-.7, -1.6, snap(u, 2)), -2.55 + .5 * u, mix(.9, .45, u)), (mix(-1.6, -2.35, snap(u, 2)), 0, 1.28), 22, mix(12, -7, u))

    def ride(s, n, k, J):
        h = J_(J, 'pepe', 'Head')
        u = min(1, k / 6)
        return cam(h + V(-1.25 - .15 * u, -.38, .52), h + V(2.2, .06, -.08), 17, 16 * math.sin(k * .42), .28)

    def lens_(s, n, k, m):
        u = k / m
        return cam((mix(5.6, 5.3, u), -.75, .20), (mix(3.2, 3.8, snap(u, 2)), 0, .72), 23, mix(-10, -4, u))
    CUTS = [(0, side), (11, Mount(ride)), (28, lens_)]

    def ground(s, c):
        return rush(c, B.eyes(c, c.base()), (0, 3, 0)[s.seg(c.n)[0]], 30, s.LINES, .5)

    def fx(s, c):
        E, f = X(), F()
        n, i = c.n, s.seg(c.n)[0]
        if n in (8, 9):
            x, y = c.cam((-2.15, 0, 1.2))
            return E.V.impact(c, x, y, hot=('ffffff', 'ffd23a')[n - 8], seed=n)
        img = trail(c, s.ground(c), tint=s.TINT, a=.45)
        if n >= 10:
            img = f.aura(c, img, height=150, width=30, a=.9)
        L = E.Layer()
        if i == 0 and n >= 10:                                 # the bat's path: the swing only, never over his face
            q = E.Layer()
            f.edge(c, q, 'bonk', ('fff6d0', 'ffb02a'), 3)
            img = E.over(img, q, c.chars)
        if i == 0 and n >= 10:
            f.shards3d(c, L, (-2.2, 0, 1.2), 30, (n - 9) / 24, 3, 4.6, 3.0, .07, ('ffd23a', 'c8402a'))
        for j, x in enumerate(s.XW):                           # one after another, like a bowling lane
            t = 15 + int((x - s.XW[0]) / .30)
            k = n - t
            if 0 <= k < 14:
                p = (x + .75, (0, -.30, .32, -.25, .28)[j], 1.3)
                if c.cam.z(p) > .4:
                    blow(c, L, t, *c.cam(p), min(2.2, c.cam.scale(p) / 420), G3, j)
                f.shards3d(c, L, p, 16, (k + .5) / 24, 40 + j, 4.2, 3.0, .07, ('ffb8b0', '5a1430'))
        if i == 1:
            E.focus(L.c, *c.cam(V(*c.j('pepe', 'Head')) + V(4, 0, 0)), c.seed, 'ffffff', 80, 520, 240, a=.6)
        img = E.over(img, L, None if i != 1 else c.m[..., 1])
        k = n - s.LAND
        L = E.Layer()
        if k >= 0:
            f.cracks3d(c, L, (3.3, 0, 0), 3.4, snap(k / 5), 6, 11, 'c8ffb0')
            x, y = c.cam((3.4, 0, 0))
            E.smoke(L.c, E.dust(8, x, y, 700, 130, k / 20, 12), lit='ffd8c8', mid='c87a88', ink='4a1a38')
            img = E.over(img, L, c.m[..., 1])
            L = E.Layer()
            f.shards3d(c, L, (3.0, 0, .1), 34, k / 24, 12, 4.4, 4.0, .10)
            g = np.random.default_rng(5)
            for j in range(26):                                # what is left of them comes down like tickets
                X_, Y_ = c.cam((mix(-1, 4, g.random()), g.uniform(-1.4, 2.4), 4.5 - (k + g.uniform(0, 18)) * .14 % 4.5))
                r, t_ = g.uniform(6, 26), g.uniform(0, 6) + n * .2
                L.c.drawPath(E.poly([(X_ + math.cos(t_ + e * 1.57) * r, Y_ + math.sin(t_ + e * 1.57) * r * .6) for e in range(4)]), E.fill(('fff4ec', 'ffb8b0', 'd8566a')[j % 3]))
        w = E.V.pop(n, 10, 11)
        if w:
            E.big(L, 'カキーン！', 1380, 300, 250 * min(w, 1.2), 'ffe23a', out2='e8433f', rot=7)
        w = E.V.pop(n, 17, 10)
        if w:
            E.big(L, 'ドガガガッ', 480, 860, 210 * min(w, 1.2), 'fff3cf', out2='1f9a4c', rot=-7)
        w = E.V.pop(n, s.LAND, 14)
        if w:
            E.big(L, 'ズザッ', 430, 280, 210 * min(w, 1.2), 'fff3cf', out2='1f9a4c', rot=-8)
        c.bump(8, 40, -10, 3), c.bump(s.LAND, 0, 50, 4)
        c.shake(6 + 12 * math.exp(-abs(n - 11) / 4) + 10 * math.exp(-max(0, k) / 5) * (k >= 0))
        img = E.over(img, L)
        return c.finish(c.motes(img, 'ember', 40, 9, None, 2))


# ================================================================== the roof
# Pepe drops in: 1 falling with him; 2 from between the Troll's feet; 3 his face comes up
def c01_fall(s, n, k, J):
    h = J_(J, 'pepe', 'Head', 1)
    return cam(h + V(-1.15, -.75, 1.55), h + V(.9, .3, -2.6), 16, 20 - 1.6 * k, .28)


def c01_face(s, n, k, J):
    u = ease(k / 18)
    return ecu(J, 'pepe', mix(1.15, .85, u), mix(34, 22, u), -.12, 32, -10 + 5 * u)


def c01_over(s, c, img):
    E, f = X(), F()
    L = E.Layer()
    j, k = s.seg(c.n)[0], c.n - 16
    if j == 0:
        E.focus(L.c, 960, 640, c.seed, 'ffffff', 80, 500, 240, a=.7)
        f.clouds(c, L, .9, 4, 'f0a0a0', '8a2848', '3a0c2a', 4, 60, 90)
    if j == 1:
        f.cracks3d(c, L, (-2.8, 0, 0), 2.8, snap(k / 5), 2, 10)
        f.shards3d(c, L, (-2.8, 0, .1), 30, max(0, k) / 24, 2, 3.4, 4.2, .09)
    return E.over(img, L, c.chars)


add('c01', c01_over, rate=1, CUTS=[(0, Mount(c01_fall)), (15, [(0, (3.75, -.10, .30), (-2.8, 0, .85), 25, 7), (1, (3.6, -.08, .28), (-2.8, 0, .90), 25, 2, 'lin')]), (37, Mount(c01_face))])


# the launch: 1 the foot; 2 running backwards in front of him
def c04_face(s, n, k, J):
    h = J_(J, 'pepe', 'Eye')
    return cam(h + V(1.05 - .012 * k, -.46, -.26), h + V(-.12, .02, -.10), 17, -12 + 1.1 * k, .25)


def c04_over(s, c, img):
    E, f = X(), F()
    k = c.n - 13
    L = E.Layer()
    if s.seg(c.n)[0] == 0:
        f.cracks3d(c, L, (-4.5, 0, 0), 1.5, snap((c.n - 6) / 5) if c.n > 6 else 0, 5, 9, 'c8ffb0') if c.n > 6 else None
        f.shards3d(c, L, (-4.5, 0, 0), 16, max(0, c.n - 7) / 24, 5, 1.2, 2.4, .05) if c.n > 7 else None
        return E.over(f.aura(c, img, height=140, width=30), L, c.chars)
    img = f.aura(c, img, height=130, width=30)
    f.shards3d(c, L, (-4.4, 0, 0), 30, (k + 1) / 24, 6, 5.0, 3.6, .09)
    return E.over(img, L, c.chars)


add('c04', c04_over, CUTS=[(0, [(0, (-2.75, -1.35, .14), (-4.45, 0, .86), 22, 12), (1, (-3.05, -1.15, .12), (-4.45, 0, .90), 22, 5, 'lin')]), (14, Mount(c04_face))])


# fifteen that miss: 1 close alongside; 2 over his shoulder, the grin moves and nothing else does; 3 over the grin, his face
def ots(a, b, side=-.36, back=.62, up=.20, lens=23, roll=0.0, fish=.1):
    """Over a's shoulder at b."""
    def f(s, n, k, J):
        p, q = J_(J, a, 'Eye') * V(0, 0, 1) + J_(J, a, 'Head') * V(1, 1, 0), J_(J, b, 'Eye') - UP * .08
        d = (q - p) * V(1, 1, 0)
        d /= np.linalg.norm(d) + 1e-9
        n_ = V(-d[1], d[0], 0)
        return cam(p - d * back + n_ * side + UP * up, q + UP * .08, lens, roll + 5 * math.sin(k * .5), fish)
    return Mount(f)


def c05_over(s, c, img):
    E, f = X(), F()
    img = f.aura(c, img, height=100, width=22, a=.6)
    L = E.Layer()
    if s.seg(c.n)[0]:
        E.focus(L.c, *c.px(('pepe', 'troll')[s.seg(c.n)[0] % 2], 'Head'), c.seed, 'ffffff', 50, 560, 220, a=.4)
    return E.over(img, L, c.chars)


add('c05', c05_over, CUTS=[(0, [(0, (-.2, -2.7, .55), (.1, 0, 1.10), 25, -9), (1, (.6, -2.1, .60), (.15, 0, 1.18), 23, 4, 'lin')]), (19, ots('pepe', 'troll', .86, .55, .10, 25, 6)), (38, ots('troll', 'pepe', .82, .60, -.05, 25, -8))])


def _run(K):
    """CAM offsets (from the running fight) over one piece."""
    def f(s, n, k, m):
        q = keys(K, k / max(1, m - 1))
        x = s.PATH(max(0, n - s.LAG))
        kick = sum(math.exp(-(n - h) / 1.6) * (1 if s.HITS[h][0] == 'pepe' else -1) for h in s.HITS if 0 <= n - h < 6)
        return cam((x + q['loc'][0] + .05 * kick, q['loc'][1], q['loc'][2]), (x + q['look'][0] + .09 * kick, q['look'][1], q['look'][2]), q['lens'] * 1.14, q['roll'] + .9 * kick)
    return f


for _n in (0,):
    S['c05'].CUTS[0] = (0, _run(S['c05'].CUTS[0][1]))


def clash_over(s, c, img):
    """Chips off every blow, the floor giving way, his green against the other's pink."""
    E, f = X(), F()
    if s.set == 'roof':
        img = f.aura(c, img, c.m[..., 1], height=110, width=24, a=.7)
        img = f.aura(c, img, c.m[..., 2], (('7a1a48', .5), ('ff5a8a', .7), ('ffe0ec', .9)), 100, 22, .6, 6)
    L, FL = E.Layer(), E.Layer()
    for i, h in enumerate(sorted(s.HITS)):
        k = c.n - h
        if 0 <= k < 14:
            q = s.HITS[h]
            J = f.past(c, h) or c.J['joints']
            if s.seg(h)[0] != s.seg(c.n)[0]:
                continue
            p = J[q[0]][q[1]][1 if 'Hand' in q[1] else 0]
            f.shards3d(c, L, p, 14, (k + .5) / 24, i, 3.4, 2.4, .05, ('ffe0b0', '8a3a5a'))
            if s.set == 'roof' and i % 2 == 0:
                f.cracks3d(c, FL, (p[0], p[1], 0), 1.6, snap(k / 4), i, 7)
    return E.over(E.over(img, FL, c.chars), L, None)


# the first real exchange: 1 low; 2 between them, on the forearm that stops the leg; 3 the two fists
add('c5b', clash_over, CUTS=[(0, _run([(0, (.7, -2.25, .40), (0, 0, 1.12), 22, 9), (1, (.2, -2.05, .55), (0, 0, 1.15), 22, 3, 'lin')])), (10, _run([(0, (-.95, -1.45, 1.45), (.15, 0, 1.15), 21, -13), (1, (-.70, -1.55, 1.2), (.1, 0, 1.15), 21, -5, 'lin')])),
                             (22, _run([(0, (.25, -2.3, .35), (0, 0, 1.12), 23, 11), (1, (-.15, -1.95, .75), (0, 0, 1.22), 26, 4, 'lin')]))])


# nothing there; then the foot: 1 the big one; 2 his face, and who is standing behind it; 3 on the floor beside the kick
def c06_behind(s, n, k, J):
    h = J_(J, 'pepe', 'Eye')
    return cam(h + V(.86 - .012 * k, -.72, -.12), h + V(-.55, .26, .08), 23, 8 - .5 * k)


def c06_over(s, c, img):
    E, f = X(), F()
    k = c.n - s.HIT
    L = E.Layer()
    if s.seg(c.n)[0] == 1 and c.n >= 14:
        img = c.eyeglow(img, 'troll', 'ff3a6a', .7) if False else img
        m = c.m[..., 2:3] * (1 - c.m[..., 1:2])                  # he is only a grin in the dark at first
        img = img * (1 - m * .35 * (1 - ease((c.n - 14) / 8)))
        E.streaks(L.c, c.slow, ['1c0818'], 20, 90, a=.35, thick=(8, 60))
    if k > 2:
        f.shards3d(c, L, (0, 0, 1.0), 30, k / 24, 3, 4.4, 2.8, .07, ('ffd0e0', '8a1a48'))
        f.cracks3d(c, L, (-.6, 0, 0), 3.0, snap(k / 5), 3, 10)
    return E.over(img, L, c.chars)


add('c06', c06_over, CUTS=[(0, [(0, (.55, -2.7, .55), (.32, 0, 1.12), 24, 8), (1, (.75, -2.35, .55), (.45, 0, 1.15), 24, 2, 'lin')]), (14, Mount(c06_behind)), (26, [(0, (.55, -2.05, .18), (-.05, 0, 1.02), 19, -12), (1, (1.6, -2.6, .22), (1.7, 0, 1.1), 20, 7, 'out2')])])


# across the roof: the camera slides with him
def c07_slide(s, n, k, J):
    h = J_(J, 'pepe', 'Hips')
    u = k / 33
    return cam((h[0] + mix(1.75, 1.15, u), h[1] - mix(1.05, 1.30, u), .16), (h[0], h[1], .50), 19, 9 - 16 * u, .2)


def c07_over(s, c, img):
    E, f = X(), F()
    L = E.Layer()
    for i in range(6):
        k = c.n - 6 - 3 * i
        if 0 <= k < 16:
            p = s.cast_pos(6 + 3 * i)
            f.shards3d(c, L, (p[0], p[1], 0), 12, k / 24, i, 1.8, 2.6, .07)
    return E.over(img, L, None)


add('c07', c07_over, CUTS=[(0, Mount(c07_slide))])


# too fast to see: wide, then right in one, wide, then under the last two
CL = A.CL


def c7b_in(j, dx=.5, dy=-1.9, dz=.5, lens=20, roll=10):
    def f(s, n, k, m):
        i = min(9, max(0, (n - 2) // 4))
        x, z = CL[i]
        q = (n - 2) % 4
        return cam((x + dx, dy + .1 * q, z + dz), (x, 0, z + 1.05), lens, roll * (-1) ** i)
    return f


def c7b_over(s, c, img):
    E, f = X(), F()
    L = E.Layer()
    i = min(9, max(0, (c.n - 2) // 4))
    for j in range(max(0, i - 3), i + 1):
        k = c.n - (2 + 4 * j)
        if 0 <= k < 16:
            f.shards3d(c, L, (CL[j][0], 0, CL[j][1] + 1.1), 14, (k + .5) / 24, j, 4.0, 2.4, .07, ('ffe0b0', '8a3a5a'))
    if s.seg(c.n)[0] % 2:
        E.focus(L.c, 960, 500, c.seed, 'ffffff', 80, 480, 260, a=.7)
    return E.over(img, L, c.chars)


add('c7b', c7b_over, CUTS=[(0, None), (14, c7b_in(3)), (22, None), (34, c7b_in(8, -.7, -1.7, .1, 19, -14))])


# ------------------------------------------------------------------ new: both land. The world stops, the camera does not.
SEEDS = np.random.default_rng(12)


@shot
class c7d(Fast):
    """A cross counter, and a second that will not end."""
    bars, size, subj, after = 1.0, 'MS', 'both', 'c7b'
    look = dict(sun=(155, 32), rim=('ffffff', 60, 6))
    STOP, GO = 14, 34
    SHEET, HITS = flurry([(3, 't', 'roundR', 'bob', None, None, None, 1.25), (6, 'p', 'airUp', 'hitF', 'RightHand', *head(1), .92), (9, 't', 'kneeR', 'blockX', 'RightLeg', 'RightForeArm', (.08, 0, .02), .62, dict(pp=-8)),
                          (14, 'p', 'jabR', 'jabR', 'RightHand', *head(1, 0, .10), .95, dict(hold=19, face='grit', pp=-8))], start=('guard', 'jabL', 1.4), end=(43, 'airB', 'airB', 3.4, 'hurt'))
    BITS = [(SEEDS.uniform(-1.9, 1.9), SEEDS.uniform(-1.9, 1.9), SEEDS.uniform(.15, 2.3), SEEDS.uniform(.015, .07), SEEDS.uniform(0, 6)) for _ in range(90)]

    def round(s, n, k, m):
        u = ease(k / (m - 1))
        a = math.radians(178 - 236 * u)
        return cam((math.sin(a) * mix(2.0, 1.75, u), math.cos(a) * mix(2.0, 1.75, u), mix(1.0, 1.95, math.sin(math.pi * u) ** .8)), (0, 0, 1.24), 23, 12 * math.sin(u * 6.28), .08)
    CUTS = [(0, _run([(0, (.8, -2.3, .45), (0, 0, 1.12), 23, -10), (1, (.0, -2.0, .75), (0, 0, 1.15), 24, 4, 'lin')])), (14, round), (34, [(0, (0, -2.6, .35), (0, 0, 1.15), 22, -6), (1, (0, -3.6, .35), (0, 0, 1.2), 22, 5, 'out2')])]

    def fx(s, c):
        E, f = X(), F()
        n = c.n
        x, y = c.px('troll', 'Head')
        if n in (s.STOP, s.STOP + 1):
            return E.V.impact(c, x, y, hot=('ffffff', 'ff5a8a')[n - s.STOP], seed=n)
        if s.seg(n)[0] == 1:                                   # time stands still: ink and two colours, dust and sweat hanging in the air, only the camera goes on
            img = c.base()
            g = (img @ np.array([.3, .59, .11], np.float32))[..., None]
            w = ease((n - s.STOP - 1) / 3) * (1 - ease((n - s.GO + 4) / 3))
            m = c.chars[..., None]
            cold = g * np.array([.42, .46, .82], np.float32) * .85
            img = img * (1 - w * (1 - m)) + cold * w * (1 - m)
            img = img * (1 - m) + np.clip(img * (1 + .45 * w) + .05 * w, 0, 1) * m
            img = f.aura(c, img, c.m[..., 1], height=120, width=26, a=.9 * (1 - .5 * w))
            img = f.aura(c, img, c.m[..., 2], (('7a1a48', .5), ('ff5a8a', .7), ('ffe0ec', .9)), 120, 26, .9 * (1 - .5 * w), 6)
            L = E.Layer()
            hp = V(*c.j('troll', 'Head')) + V(-.1, 0, .12)
            hq = V(*c.j('pepe', 'Head')) + V(.12, 0, .14)
            for q, col in ((hp, '8cff8a'), (hq, 'ff8ab0')):     # the two shock waves, rings frozen in space, seen from every side
                for r, a in ((.30, 1.0), (.55, .7), (.85, .4)):
                    pts = [q + V(0, math.cos(t) * r, math.sin(t) * r) for t in np.linspace(0, 6.283, 40)]
                    if min(c.cam.z(p) for p in pts) > .2:
                        L.c.drawPath(E.poly([c.cam(p) for p in pts]), E.stroke('ffffff', 9 * a, .9 * a))
                        L.c.drawPath(E.poly([c.cam(p) for p in pts]), E.stroke(col, 4 * a, a))
            img = E.over(img, L, c.chars)
            L = E.Layer()
            zs = sorted(s.BITS, key=lambda b: -c.cam.z(b[:3]))
            for i, (a, b, z, r, t) in enumerate(zs):
                if c.cam.z((a, b, z)) < .35:
                    continue
                X_, Y_ = c.cam((a, b, z))
                R = min(150, r * c.cam.scale((a, b, z)))
                q = [(X_ + math.cos(t + e * 2.1 + n * .01) * R, Y_ + math.sin(t + e * 2.1 + n * .01) * R) for e in range(3)]
                L.c.drawPath(E.poly(q), E.stroke('17131f', 4))
                L.c.drawPath(E.poly(q), E.fill(('ffffff', 'ffd8a0', 'b8ffb0', 'ff9ab8')[i % 4]))
            img = E.over(img, L, None)
            c.shake(0)
            return c.finish(img, bloom=.7)
        img = trail(c, s.ground(c), tint=s.TINT)
        L = E.Layer()
        s.marks(c, L) if n < s.STOP else None
        k = n - s.GO
        if k >= 0:                                             # and lets go
            hx, hy = c.cam((0, 0, 1.3))
            for i in range(4):
                r = k - 1.6 * i
                if r > 0:
                    E.ring(L.c, hx, hy, 130 + 150 * r, 54 * max(0, 1 - r / 9), ('ffffff', '8cff8a', 'ff5a8a', 'ffffff')[i], .9, 1.0, i)
            f.cracks3d(c, L, (0, 0, 0), 4.6, snap((k + 1) / 4), 9, 13)
            f.shards3d(c, L, (0, 0, .4), 46, (k + 1) / 24, 9, 6.0, 4.4, .11)
            E.focus(L.c, hx, hy, c.seed, 'ffffff', 90, 460, 260, a=.8)
        img = E.over(clash_over(s, c, img) if n < s.STOP else img, L)
        L = E.Layer()
        w = E.V.pop(n, s.GO)
        if w:
            E.big(L, 'ドォンッ！', 960, 880, 270 * min(w, 1.2), 'fff3cf', out2='e8433f', rot=-4)
        c.shake(24 * math.exp(-k / 5) if k >= 0 else 5)
        return c.finish(E.over(img, L))


# nose to nose: 1 close, coming round; 2 over his shoulder; 3 at the belly
def c7c_a(s, n, k, m):
    u = k / m
    a = math.radians(mix(208, 160, ease(u)))
    return cam((math.sin(a) * 2.2, math.cos(a) * 2.2, mix(1.35, .8, u)), (0, 0, 1.14), 23, mix(-11, 5, u))


add('c7c', clash_over, CUTS=[(0, c7c_a), (12, ots('troll', 'pepe', .62, .55, .04, 23, 9)), (20, ots('pepe', 'troll', .80, .55, .06, 25, -8)), (28, [(0, (.35, -1.85, .38), (-.05, 0, 1.05), 22, 12), (.4, (.15, -1.5, .62), (-.05, 0, 1.02), 24, 7), (1, (-.4, -2.1, .4), (-.35, 0, 1.0), 22, -8, 'out2')])])


# five against one: three sides, close
def c9a_cam(L_, K_, l, r0, r1):
    def f(s, n, k, m):
        u = k / m
        kick = sum(math.exp(-(n - h) / 1.6) * (-1 if s.track('troll', 'h', 270)(h) == 270 else 1) for h in s.HITS if 0 <= n - h < 6)
        return cam((L_[0] + .4 * u + .05 * kick, L_[1] + .2 * u, L_[2]), (K_[0] + .1 * kick, K_[1], K_[2]), l, mix(r0, r1, u) + kick)
    return f


def c9a_top(s, n, k, m):
    return cam((0, -.05, mix(4.0, 3.3, k / m)), (0, 0, .8), 24, mix(-60, 60, k / m))


add('c9a', clash_over, CUTS=[(0, c9a_cam((-.7, -2.15, .50), (0, .05, 1.10), 23, 11, 3)), (12, c9a_top), (22, ots('troll', 'pepe', .74, .60, -.02, 24, 8)), (32, c9a_cam((.2, -2.2, .30), (0, .05, 1.08), 22, -11, 9))])


# through the ones that are not there: the smoke of them, thinner
class c14(S['c14']):
    after = instead = None

    def fx(s, c):
        E, f = X(), F()
        img = neon(c, c.base(), .3)
        L = E.Layer()
        px = lambda n: mix(-2.2, 3.4, ease((n - 7) / 27) ** 1.3)
        E.streaks(L.c, c.seed, ['ffffff', 'ff9ab0'], 34, 2, a=.55 * E.ease((c.n - 6) / 6))
        img = E.over(img, L, c.chars)
        img = f.aura(c, trail(c, img, tint='8cff8a', a=.5), height=120, width=26)
        L = E.Layer()
        for i, x in enumerate(s.XS):                           # each one bursts like a soap bubble full of confetti
            k = c.n - next((q for q in range(40) if px(q) > x - .45), 99)
            p = (x, (.5, -.55, .45)[i], 1.1)
            if 0 <= k < 16 and c.cam.z(p) > .3:
                q, z = c.cam(p), min(900, c.cam.scale(p))
                E.ring(L.c, *q, z * (.35 + .16 * k), z * .07 * (1 - k / 16), 'ffd0e8', .9 * (1 - k / 16), 1.0, i)
                f.shards3d(c, L, p, 34, (k + .5) / 24, i, 3.0, 2.0, .06, ('ffe0ee', 'ff7ab0'), 3)
        img = E.over(img, L, c.m[..., 1])
        L = E.Layer()
        E.focus(L.c, *c.px('t2', 'Head'), c.slow, 'ffffff', 60, 460, 200, a=.6 * E.ease((c.n - 12) / 8))
        c.shake(3 + 8 * c.u)
        return c.finish(E.over(img, L, c.chars))


S['c14'] = c14


# the uppercut: 1 as it was; 2 above the roof, his face comes up at you
def c16_up(s, n, k, J):
    h = J_(J, 'troll', 'Head')
    u = k / 24
    return cam(V(h[0] + .30, h[1] - .55, h[2] + mix(1.5, 1.15, u)), V(h[0] * .55, h[1] * .4, 0), 17, -20 + 60 * u, .25)


def c16_over(s, c, img):
    E, f = X(), F()
    k = c.n - s.HIT
    L = E.Layer()
    if 3 < k < 26:
        f.shards3d(c, L, (0, 0, .3), 34, k / 60, 3, 4.5, 6.0, .08, ('b8ffb0', '2a6a4a'))
    if s.seg(c.n)[0] == 1:
        E.focus(L.c, *c.cam((0, 0, 0)), c.seed, 'eaffd8', 90, 380, 260, a=.6)
        f.clouds(c, L, .8, 2, 'e0ffe8', '3a9a7a', '0c3a3a', 4, 90, -60)
    return E.over(img, L, c.chars)


add('c16', c16_over, CUTS=[(0, None), (33, Mount(c16_up))])


# up in the air: 1 close; 2 the Troll's side of it; 3 from under them, the city behind
def sky_ground(s, c):
    """Behind a fight in the air: the red city turning far below, clouds torn past, speed lines on top. No flat colour."""
    E, f = X(), F()
    img = c.behind(None, c.sky('red')) if False else c.sky('red')
    k = (c.n // 22) % 2
    sp = E.V.speedbg(c, A.SKY_G if k == 0 else [(0, '3a0c3a'), (.6, 'b02a5a'), (1, 'ffb07a')], ['ffffff', ('9affb0', 'ffb0a0')[k], ('1a5a4a', '5a1236')[k]], 84 if k == 0 else 70, 60)
    img = img * .45 + sp * .55
    L = E.Layer()
    f.clouds(c, L, 1.0, 5, ('d8ffe0', 'ffd8c8')[k], ('3a9a7a', 'b04a6a')[k], ('0c3a3a', '3a0c2a')[k], 7, 90, 95)
    img = E.over(img, L)
    return c.rgb + (1 - c.a) * img


S['cgb'].ground = sky_ground


def cgb_face(s, n, k, J):
    h, t = J_(J, 'pepe', 'Eye'), J_(J, 'troll', 'Eye')
    return cam(h + V(-.25, -.62, .10), t + V(0, 0, -.04), 22, 12 * math.sin(k * .3), .2)


def cgb_over(s, c, img):
    E, f = X(), F()
    img = f.aura(c, img, c.m[..., 1], height=170, width=34, a=.85)
    L = E.Layer()
    for i, n0 in enumerate(s.N):
        k = c.n - n0
        if 0 <= k < 12 and s.seg(n0)[0] == s.seg(c.n)[0]:
            f.shards3d(c, L, (.35, 0, 1.45 + .18 * math.sin(n0 * .21)), 7, (k + .5) / 24, i, 4.0, 2.6, .055, ('d8ffb0', '1f9a4c'))
    return E.over(img, L, None)


add('cgb', cgb_over, CUTS=[(0, _run([(0, (.7, -2.6, .1), (.05, 0, 1.10), 24, -14), (1, (.1, -2.05, .6), (.08, 0, 1.18), 23, 2, 'lin')])), (20, Mount(cgb_face)), (38, _run([(0, (-.6, -1.35, -.55), (.1, 0, 1.25), 18, 16), (1, (.7, -1.45, -.35), (.1, 0, 1.25), 18, -10, 'lin')])),
                           (54, _run([(0, (1.2, -1.9, 1.5), (.05, 0, 1.15), 23, -12), (1, (.6, -1.75, 1.2), (.05, 0, 1.2), 23, 6, 'lin')]))])


# the last one: 1 beside it; 2 what it does to a grin; 3 where he goes
def cge_face(s, n, k, J):
    t = J_(J, 'troll', 'Eye')
    return cam(t + V(-.42 + .01 * k, -.92 + .012 * k, .06), t + V(.06, 0, .0), 27, 14 - 1.4 * k, .12)


def cge_over(s, c, img):
    E, f = X(), F()
    k = c.n - s.HIT
    L = E.Layer()
    if k > 3:
        f.shards3d(c, L, (.3, 0, 1.4), 50, k / 34, 3, 5.0, 3.0, .075, ('ffffff', '8cff8a'), 2.0)
        for j in range(3):                                     # rings he goes through, standing in space
            x = 1.6 + 2.6 * j
            pts = [V(x, .35 * j + math.cos(t) * .9, 1.4 + .2 * j + math.sin(t) * .9) for t in np.linspace(0, 6.283, 40)]
            if c.n > 21 + 3 * j and min(c.cam.z(p) for p in pts) > .3:
                L.c.drawPath(E.poly([c.cam(p) for p in pts]), E.stroke('ffffff', 16 - 3 * j, .8))
    img = f.aura(c, img, c.m[..., 1], height=170, width=36, a=.9)
    return E.over(img, L, c.m[..., 1])


add('cge', cge_over, CUTS=[(0, _run([(0, (.2, -2.7, .5), (-.35, 0, 1.12), 25, -9), (1, (.1, -2.2, .7), (.05, 0, 1.2), 25, -4, 'lin')])), (11, Mount(cge_face)), (21, _run([(0, (-1.5, -1.75, .95), (1.2, .2, 1.2), 20, 12), (1, (-1.9, -2.0, 1.05), (1.4, .3, 1.25), 20, 6, 'lin')]))])
