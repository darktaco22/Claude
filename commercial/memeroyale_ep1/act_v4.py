"""The third cut, the rest of the film: shots that stood still, hid somebody or looked pasted together. Same tools as act_v3 (cuts inside a shot, cameras that find the face,
effects laid over the shot's own)."""
import math

import numpy as np

import act_f as FF
from act_v3 import UP, V, add, cam, ecu
from act_x import F, X
from core import J_, Mount, SHOTS as S, ease, mix, snap

G = FF.G


def face(who, d0, d1, az0, az1, up0=0.0, up1=0.0, lens=34, r0=0.0, r1=0.0, dur=24, dx=0.0, dz=0.0, pw=None):
    def f(s, n, k, J):
        u = snap(k / dur, pw) if pw else ease(k / dur)
        return ecu(J, who, mix(d0, d1, u), mix(az0, az1, u), mix(up0, up1, u), lens, mix(r0, r1, u), 0, dx, dz)
    return Mount(f)


# Apu, tiny: the camera starts in his face and is thrown up into the sky
add('d02', rate=1, CUTS=[(0, [(0, (.10, 1.15, 1.75), (0, 0, .95), 26, -6), (.22, (.12, 1.25, 1.85), (0, 0, .95), 26, -4, 'lin'), (1, (3.6, 6.8, 11.5), (0, .3, .2), 25, 16, 'io')])])


# Nowhere: slowly closer to him instead of away
add('d11', CUTS=[(0, [(0, (.2, -3.9, 1.0), (.05, 0, .95), 34, -10), (1, (.05, -2.7, 1.05), (.0, 0, .98), 34, 6, 'io')])])


# One hand: 1 the whole of it; 2 past the hand at his face; 3 behind him, it all comes at us
def e03_eye(s, n, k, J):
    e = J_(J, 'giga', 'Eye')
    return cam(e + V(.62 - .006 * k, .85 - .010 * k, -.20), e + V(-.04, 0, -.02), 27, -9 + .5 * k, .08)


def e03_over(s, c, img):
    E, f = X(), F()
    L = E.Layer()
    h = np.array(c.j('giga', 'LeftHand', 1)) + (0, .16, 0)
    for i in range(3):                                         # broken pieces of the red, flying past him
        k = (c.n + 7 * i) % 21
        f.shards3d(c, L, tuple(h + V(0, -.2, 0)), 16, (k + .5) / 24, c.n // 21 * 3 + i, 4.5, 2.0, .05, ('ffd890', 'ff5a30'), 2)
    f.cracks3d(c, L, (0, .1, 0), 3.4, snap(c.n / 20), 4, 12, 'ffb070')
    return E.over(img, L, c.chars)


add('e03', e03_over, rate=1, CUTS=[(0, None), (24, Mount(e03_eye)), (46, [(0, (1.35, -2.9, .35), (.05, .6, 1.35), 20, 9), (1, (.55, -2.5, .30), (.05, .6, 1.40), 20, -3, 'lin')])])

# From the ground up the whole of him, to the eyes
add('e06', CUTS=[(0, [(0, (.45, -1.65, .20), (0, 0, 1.18), 22, -8), (.35, (.42, -1.55, .24), (0, 0, 1.30), 23, -6, 'lin'), (1, (.22, -1.20, 1.28), (0, 0, 1.70), 30, -2, 'io')])])


# All of them: along the row close by, face after face; then the long lens
def f02_row(s, n, k, m):
    u = k / m
    x = mix(-3.6, 1.6, u)
    return cam((x, -1.55 - .026 * n, .92), (x + 1.0, 1.2 - .026 * n, 1.22), 21, mix(-9, 6, u), .1)


add('f02', rate=1, look=dict(sun=(158, 26), rim=('c8ffb0', 270, 10), haze=('2a7a68', 90, .9)),
    CUTS=[(0, f02_row), (30, [(0, (.05, -25, .50), (.05, 0, 1.22), 124, 0), (1, (.05, -21, .45), (.05, 0, 1.26), 124, 0, 'lin')])])


# Charge: 1 beside them at knee height; 2 running backwards in front of them, the street going up behind
def f04_front(s, n, k, m):
    u = k / m
    y = -14 + s.V * n
    return cam((mix(1.3, -1.6, ease(u)), y + mix(7.2, 6.0, u), mix(.35, .75, u)), (.3, y, 1.15), 23, mix(10, -9, u), .12)


def f04_over(s, c, img):
    E, f = X(), F()
    if s.seg(c.n)[0] == 0:
        return img
    BK, L = E.Layer(), E.Layer()
    for i, (t, x, dy) in enumerate(((14, 4.6, -3), (18, -5.0, -6), (23, 1.5, -11), (29, 5.4, -5), (34, -4.4, -4), (39, 3.0, -9))):       # where they were a moment ago
        k = c.n - t
        p = V(x, -14 + s.V * t + dy, 0)
        if 0 <= k < 20 and c.cam.z(p) > 1:
            u, v = c.cam(p)
            z = min(420, c.cam.scale(p))
            E.smoke(BK.c, E.dust(i, u, v, z * 4.4, z * 1.1, k / 20, 9), lit='ffd8b0', mid='8a5a5a', ink='1c2a34')
            f.blast(BK, u, v - z * (.5 + .10 * k), z * (1.0 + .10 * k), c.seed) if k < 9 else None
            f.shards3d(c, L, tuple(p), 26, (k + .5) / 24, i, 6.0, 6.0, .12, ('9ab8a8', '2a3a44'))
    img = E.over(E.over(img, BK, c.chars), L, c.chars)
    L = E.Layer()
    E.focus(L.c, 960, 470, c.seed, 'e8ffd8', 80, 640, 240, a=.55)
    return E.over(img, L)


add('f04', f04_over, CUTS=[(0, None), (13, f04_front)])


# After one frog: he starts big
class _:
    old = S['f12'].cam

    def cam(s, n):
        q = _.old(s, n)
        p = np.array(FF.path(n)) + V(0, .6, .5)
        k = mix(.52, 1.0, ease((n - 20) / 26))                  # close behind him first
        q['loc'] = tuple(p + (np.array(q['loc']) - p) * k)
        return q


S['f12'].cam = _.cam


# THE GOD CANDLE: 1 under his hand, looking up along it; 2 what the Whale sees
add('f16', CUTS=[(0, [(0, (-132, -46, 44), (-150, 0, 66), 22, 12), (1, (-134, -40, 40), (-150, 0, 86), 20, 4, 'lin')]),
                 (22, [(0, (-20, -560, 20), (10, 0, 70), 36, -5), (1, (-20, -660, 0), (10, 0, 90), 33, 2, 'out2')])])
