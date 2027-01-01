"""Meme City for the living comic: a roof over a sea of towers, and a neon street. Ids: 20 ground, 22 things, 24 far towers, 26 wet road, 27 shining (signs, windows, lamps)."""
import math
import os

import bpy
import numpy as np
import sets as Q
A, K = Q.A, Q.K
TEX = os.environ.get('TEX', '/dev/shm/gp/tex')
Q.T = lambda n: f'{TEX}/{n}.png' if os.path.exists(f'{TEX}/{n}.png') else f'{A.W}/tex/{n}.png'
RATIO = {}


def sign(n, c, h, face='-y', back='1a0f38'):
    """A sign h metres high with its picture's own proportions, on a dark box."""
    im = bpy.data.images.load(Q.T('sg_' + n), check_existing=True)
    w = h * im.size[0] / im.size[1]
    d = {'-y': (0, -.12), '+y': (0, .12), '-x': (-.12, 0), '+x': (.12, 0)}[face]
    wx, wy = (w + .2, .2) if 'y' in face else (.2, w + .2)
    Q.boxes('sb_' + n, [(c[0], c[1], wx, wy, c[2] - h / 2 - .1, c[2] + h / 2 + .1)], Q.mat('sb_' + n, back, 22, grain=False), shadow=False)
    Q.card('sg_' + n, (c[0] + d[0], c[1] + d[1], c[2]), w, h, Q.mat('sg_' + n, idm=27, tex='sg_' + n), face, False)


def cyl(name, c, r, h, m, n=12, r2=None, shadow=True):
    v = [(c[0] + math.cos(2 * math.pi * i / n) * q, c[1] + math.sin(2 * math.pi * i / n) * q, z) for q, z in ((r, c[2]), (r if r2 is None else r2, c[2] + h)) for i in range(n)]
    f = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)] + [tuple(range(n, 2 * n))]
    return Q.mesh(name, v, f, [(0, 0)] * (5 * n), m, shadow)


def towers(seed=3, base=-95, lo=-60, hi=26, r0=34, r1=640, clear=None):
    """Hundreds of stepped towers with tanks, masts and lit rooms; lower close by, higher far off."""
    rng = np.random.default_rng(seed)
    B = [[] for _ in range(4)]
    tops, mast, red = [], [], []
    s = 30
    for ix in range(-22, 23):
        for iy in range(-22, 23):
            x, y = ix * s + rng.uniform(-5, 5), iy * s + rng.uniform(-5, 5)
            d = math.hypot(x, y)
            if d < r0 or d > r1 or (clear and clear(x, y)):
                continue
            h = lo + (hi - lo) * min(1, d / 260) * rng.uniform(.25, 1.0) + (rng.random() < .10) * rng.uniform(15, 60) * min(1, d / 200)
            w, k, u = rng.uniform(14, 24), int(rng.integers(0, 4)), int(rng.integers(0, 8)) * 3
            z0, yaw = base, rng.choice([0, 0, 0, 12, -9])
            for j in range(int(rng.integers(1, 4))):                # steps
                z1 = base + (h - base) * (1 if j == 2 else (.62, .84)[j] if rng.random() < .8 else 1)
                z1 = max(z1, z0 + 2)
                B[k].append((x, y, w, w * rng.uniform(.8, 1.1), z0, z1, u, yaw))
                z0, w = z1, w * rng.uniform(.58, .8)
            for _ in range(int(rng.integers(1, 4))):
                tops.append((x + rng.uniform(-.3, .3) * w, y + rng.uniform(-.3, .3) * w, rng.uniform(1.5, 4), rng.uniform(1.5, 4), z0, z0 + rng.uniform(1, 4), 0))
            if rng.random() < .4:
                m = rng.uniform(6, 18)
                mast.append((x, y, .5, .5, z0, z0 + m))
                red.append((x, y, 1.1, 1.1, z0 + m, z0 + m + 1.1))
    for k in range(4):
        Q.boxes(f'blk{k}', B[k], Q.mat(f'blk{k}', idm=24, tex=f'blk_{k}'), 24, 3, False)
    Q.boxes('tops', tops, Q.mat('tops', '3a3468', 24, grain=False), shadow=False)
    Q.boxes('mast', mast, Q.mat('mast', '2a2450', 24, grain=False), shadow=False)
    Q.boxes('red', red, Q.mat('red', 'ff4a4a', 27), shadow=False)


def roof(E, look=None):
    """Our roof at z 0, its front edge at y = -6.5; the city lies south and north of it."""
    towers()
    Q.great_candle('hope', -30, '7dffa0')
    c = Q.mat('conc', '8f86b8', 20)
    d = Q.mat('dark', '3b3466', 22)
    me = Q.mat('metal', '6f7fb0', 22)
    wd = Q.mat('wood', 'a0694e', 22)
    Q.plane('floor', -11, 11, -6.5, 13, 0, c)
    Q.boxes('body', [(0, 3.25, 22, 19.5, -95, -.02)], Q.mat('body', idm=24, tex='blk_2'), 24, 3, False)
    Q.boxes('par', [(0, -6.35, 22, .5, 0, .42), (-10.8, 3.2, .5, 19.5, 0, .9), (10.8, 3.2, .5, 19.5, 0, .9), (0, 12.8, 22, .5, 0, .9)], Q.mat('par', 'a79cc8', 22))
    Q.boxes('cope', [(0, -6.35, 22.2, .66, .42, .54), (-10.8, 3.2, .66, 19.6, .9, 1.0), (10.8, 3.2, .66, 19.6, .9, 1.0), (0, 12.8, 22.2, .66, .9, 1.0)], Q.mat('cope', 'cfc4e0', 22))
    Q.boxes('hut', [(-6.2, 8, 5, 5, 0, 3.2)], Q.mat('hut', 'b0577c', 22))
    Q.boxes('hutroof', [(-6.2, 8, 5.5, 5.5, 3.2, 3.5)], d)
    Q.boxes('door', [(-5.4, 5.45, 1.2, .12, 0, 2.2)], Q.mat('door', '2c6a8c', 22))
    Q.boxes('lamp', [(-5.4, 5.35, .5, .3, 2.45, 2.7)], Q.mat('lamp', 'ffe08a', 27), shadow=False)
    Q.boxes('ac', [(5.6, 2.2, 1.9, 1.5, .15, 1.45), (8.0, 2.4, 1.9, 1.5, .15, 1.45), (-8.6, 1.0, 1.6, 1.4, .1, 1.3)], me)
    Q.boxes('acf', [(5.6, 1.42, 1.3, .06, .35, 1.25), (8.0, 1.62, 1.3, .06, .35, 1.25), (-8.6, .28, 1.1, .06, .3, 1.1)], d)
    for i, (x, y) in enumerate(((-1.2, 0), (1.2, 0), (-1.2, 2.2), (1.2, 2.2))):      # water tower
        cyl(f'leg{i}', (6.6 + x, 8.2 + y, 0), .11, 3.0, d, 6)
    cyl('tank', (6.6, 9.3, 3.0), 2.0, 3.0, wd, 16)
    cyl('tankroof', (6.6, 9.3, 6.0), 2.2, 1.3, d, 16, .05)
    for z in (3.5, 4.4, 5.3):
        cyl(f'hoop{z}', (6.6, 9.3, z), 2.05, .1, d, 16)
    sign('bill', (-.2, 11.5, 5.2), 3.6)                                 # billboard on posts
    Q.boxes('post', [(x, 11.8, .22, .22, 0, 7.0) for x in (-4.4, -1.4, 1.2, 4.0)] + [(-.2, 11.0, 9.6, .5, 3.1, 3.2)], d)
    Q.boxes('vent', [(-2.9, 3.6, .7, .7, 0, 1.0), (2.6, 6.2, .8, .8, 0, .8)], me)
    Q.boxes('ventcap', [(-2.9, 3.6, 1.0, 1.0, 1.1, 1.25), (2.6, 6.2, 1.1, 1.1, .9, 1.05)], d)
    P = [(-10.8, -3, 3.4), (-4, .5, 2.55), (3, 0, 2.6), (10.8, -3, 3.5)]   # a string of bulbs across the roof
    Q.boxes('poles', [(-10.6, -3, .1, .1, 0, 3.5), (10.6, -3, .1, .1, 0, 3.6)], d)
    bulbs, pts = [], []
    for a, b in zip(P, P[1:]):
        for i in range(9):
            u = i / 9
            p = [a[j] + (b[j] - a[j]) * u for j in range(3)]
            p[2] -= 1.3 * u * (1 - u)
            pts.append(p)
            if i % 2 == 0:
                bulbs.append((p[0], p[1], .13, .13, p[2] - .2, p[2] - .04))
    Q.wire('string', pts + [P[-1]], .014, d)
    Q.boxes('bulbs', bulbs, Q.mat('bulbs', 'ffdc7a', 27), shadow=False)


def neon(E, look=None, seed=5):
    """A street that runs north, wet, every ground floor shining."""
    rng = np.random.default_rng(seed)
    d = Q.mat('dark', '2c2456', 22)
    Q.plane('road', -5.2, 5.2, -40, 200, 0, Q.mat('road', '3c3768', 26, grain=False))
    Q.boxes('walk', [(-7.1, 80, 3.8, 240, -.2, .16), (7.1, 80, 3.8, 240, -.2, .16)], Q.mat('walk', '5b5390', 20))
    Q.boxes('dash', [(0, y, .16, 2.2, 0, .012) for y in range(-30, 120, 5)] + [(x, 3.0, .55, 3.4, 0, .012) for x in np.arange(-4.6, 4.7, 1.15)], Q.mat('dash', 'b9b2e6', 26, grain=False), shadow=False)
    B = [[] for _ in range(4)]
    shop = {k: [] for k in range(4)}
    awn, frame, ledge, ac = [], [], [], []
    for sx in (-1, 1):
        y = -34.0
        while y < 190:
            w = rng.uniform(8, 14)
            h = rng.uniform(13, 30) + (rng.random() < .35) * rng.uniform(10, 40)
            k = int(rng.integers(0, 4))
            x = sx * (9 + 6)
            B[k].append((x, y + w / 2, 12, w - .15, 3.6, h, int(rng.integers(0, 8)) * 3))
            B[(k + 1) % 4].append((x + sx * 1.5, y + w / 2, 9, w * .7, h, h + rng.uniform(3, 12), 3))
            frame.append((x, y + w / 2, 12, w - .1, 0, 3.6))
            ledge.append((x, y + w / 2, 12.5, w, 3.5, 3.8))
            for q in (.3, .7):
                shop[int(rng.integers(0, 4))].append((sx * 8.98, y + w * q, .08, w * .32, .55, 2.6))
            if rng.random() < .7:
                awn.append((sx * 8.3, y + w / 2, 1.5, w * .8, 2.75, 3.0))
            for _ in range(3):
                ac.append((sx * 8.75, y + rng.uniform(.15, .85) * w, .6, .9, (z := rng.uniform(4.6, max(5, h - 2))), z + .7))
            y += w
    for k in range(4):
        Q.boxes(f'blk{k}', B[k], Q.mat(f'blk{k}', idm=22, tex=f'blk_{k}'), 24, 3, False)
        if shop[k]:
            Q.boxes(f'shop{k}', shop[k], Q.mat(f'shop{k}', ('ffc45a', 'ff5aa0', '5ae8ff', 'fff0c0')[k], 27), shadow=False)
    Q.boxes('frame', frame, Q.mat('frame', '3a2c66', 22), shadow=False)
    Q.boxes('ledge', ledge, d, shadow=False)
    Q.boxes('awn', awn, Q.mat('awn', 'c23a6a', 22), shadow=False)
    Q.boxes('acs', ac, Q.mat('acs', '6a7ab4', 22), shadow=False)
    L = [('hodl', -1, 2, 7.0, 4.6), ('ramen', 1, 5, 5.2, 1.5), ('wagmi', -1, 12, 5.6, 1.7), ('pump', 1, 14, 9.0, 5.0), ('gm', -1, 22, 8.0, 2.6), ('dip', 1, 27, 11.0, 8.5), ('moon', 1, 38, 6.0, 2.2), ('ngmi', -1, 34, 11.0, 6.0), ('rug', -1, 48, 7.0, 2.4), ('bonk', 1, 54, 8, 3.0)]
    for n, sx, y, z, h in L:                                         # blades across the pavement, read along the street
        im = bpy.data.images.load(Q.T('sg_' + n), check_existing=True)
        w = h * im.size[0] / im.size[1]
        sign(n, (sx * (8.9 - w / 2), y, z), h)
    m = Q.mat('cable', '140e30', 22, grain=False)
    for i in range(9):
        y, z = -4 + i * 7.5, rng.uniform(7, 12)
        Q.wire(f'cb{i}', [(-9 + 18 * u, y + 3 * u * rng.uniform(-1, 1), z - 5 * u * (1 - u)) for u in np.linspace(0, 1, 9)], .035, m)
    lamps = [(sx * 5.9, y) for y in range(-6, 90, 16) for sx in (-1, 1)]
    Q.boxes('lpost', [(x, y, .14, .14, .1, 5.0) for x, y in lamps] + [(x - math.copysign(.6, x), y, 1.4, .1, 4.95, 5.05) for x, y in lamps], d, shadow=False)
    Q.boxes('lhead', [(x - math.copysign(1.1, x), y, .7, .3, 4.8, 4.94) for x, y in lamps], Q.mat('lhead', 'ffe6b0', 27), shadow=False)
    for i, (x, y, c) in enumerate(((-3.9, 9, 'd8384a'), (3.9, 17, '2f8fd8'), (-3.9, 26, 'e8a83a'))):
        Q.boxes(f'car{i}', [(x, y, 1.8, 4.2, .35, .95)], Q.mat(f'car{i}', c, 22))
        Q.boxes(f'cab{i}', [(x, y + .2, 1.55, 2.2, .95, 1.5)], Q.mat(f'cab{i}', '1c1a48', 22, grain=False))
        Q.boxes(f'whl{i}', [(x + a, y + b, .25, .66, 0, .66) for a in (-.85, .85) for b in (-1.35, 1.35)], m)
        Q.boxes(f'lit{i}', [(x + a, y - 2.12, .36, .06, .6, .78) for a in (-.6, .6)], Q.mat(f'lit{i}', 'ff3a4a', 27), shadow=False)


def build(E, name):
    globals()[name](E)
