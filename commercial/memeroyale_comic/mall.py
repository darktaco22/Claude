"""The Imagine concourse: a bottomless oval atrium of shops, level on level, every window a game. Long axis y, the promenade bridge at z 0 runs up the middle.
Everything is built from the same cubes and carries the same code. Ids as in town.py: 20 ground, 22 things, 24 far, 26 polished floor, 27 shining."""
import math
import os
import random

import bpy
import numpy as np
from mathutils import Matrix, Vector
import town as Tn
import sets as Q
A, K = Q.A, Q.K
LV, RA, RB, NB = 9.0, 40.0, 92.0, 40                                # level height, half width, half length, bays round the ring
UP, DOWN = 9, 6


def ring(t, r=0.0):
    """Point on the gallery edge, r metres behind it, and the direction to the wall (compass of the outward normal, radians)."""
    x, y = math.cos(t), math.sin(t)
    n = Vector((x / RA, y / RB, 0)).normalized()
    return Vector((RA * x, RB * y, 0)) + n * r, n


def bays(n=NB):
    """Angles with equal steps along the oval."""
    T = np.linspace(0, 2 * math.pi, 4001)
    d = np.hypot(np.diff(RA * np.cos(T)), np.diff(RB * np.sin(T)))
    c = np.r_[0, np.cumsum(d)] / d.sum()
    return [float(np.interp((i + .5) / n, c, T)) for i in range(n)]


class Quads:
    """Collects picture cards and boxes by material so that the set stays a handful of objects."""

    def __init__(s, cut=None):
        s.d, s.cut = {}, cut

    def quad(s, m, c, u, v, w, h, uv=(0, 0, 1, 1)):
        if s.cut and s.cut(c):
            return
        V, F, U = s.d.setdefault(m, ([], [], []))
        b = len(V)
        c, u, v = Vector(c), Vector(u), Vector(v)
        V += [tuple(c - u * w / 2 - v * h / 2), tuple(c + u * w / 2 - v * h / 2), tuple(c + u * w / 2 + v * h / 2), tuple(c - u * w / 2 + v * h / 2)]
        F.append((b, b + 1, b + 2, b + 3))
        x0, y0, x1, y1 = uv
        U += [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]

    def box(s, m, c, n, w, d, h, q=None):
        """Box standing at c (bottom middle), its front turned against n (unit vector to the wall)."""
        c, n, z = Vector(c), Vector(n), Vector((0, 0, 1))
        u = z.cross(n) * 1.0
        m_ = c + z * h / 2
        k = q or max(w, h)
        s.quad(m, m_ - n * d / 2, -u * -1, z, w, h, (0, 0, w / k, h / k))
        s.quad(m, m_ + n * d / 2, -u, z, w, h, (0, 0, w / k, h / k))
        s.quad(m, m_ + u * w / 2, n, z, d, h, (0, 0, d / k, h / k))
        s.quad(m, m_ - u * w / 2, -n, z, d, h, (0, 0, d / k, h / k))
        s.quad(m, c + z * h, u, n, w, d, (0, 0, .01, .01))
        s.quad(m, c, u, -n, w, d, (0, 0, .01, .01))

    def done(s, mats, shadow=False):
        O = []
        for m, (V, F, U) in s.d.items():
            O.append(Q.mesh('mall_' + m, V, F, U, mats[m], shadow))
        s.d = {}
        return O


def bear(name, c, s, yaw, mats):
    """Imagine's cube bear in 3D."""
    o = []
    M = Matrix.Translation(c) @ Matrix.Rotation(math.radians(yaw), 4, 'Z')
    bpy.ops.mesh.primitive_cube_add(size=1)
    b = bpy.context.object
    bv = b.modifiers.new('b', 'BEVEL')
    bv.width, bv.segments = .035, 2
    o.append(b)
    for x in (-.36, .36):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=14, radius=.2, location=(x, .05, .56))
        e = bpy.context.object
        e.scale = (1, .62, 1)
        o.append(e)
    f = Q.card(name + '_face', (0, -.508, -.03), .86, .86, mats['face'], '-y', False)
    for q in o:
        q.data.materials.clear()
        q.data.materials.append(mats['bear'])
        q.data.materials.append(mats['bearside'])
        q.visible_shadow = False
        for p in q.data.polygons:
            p.use_smooth = False
            p.material_index = int(p.normal.x > .6 or p.normal.z < -.6)
        q.name = name
    bpy.context.view_layer.update()
    for q in o + [f]:
        q.matrix_world = M @ Matrix.Scale(s, 4) @ q.matrix_world
    return o + [f]


def build(E=None, seed=2, hero=None, cut=None, gate=None):
    """cut(centre) -> True leaves a piece out. gate=(y0, y1): opening in the right-hand rail of the promenade."""
    rng = random.Random(seed)
    import mallart_names as MN
    n = len(MN.GAMES)
    M = dict(slab=Q.mat('ml_slab', '2c2468', 22, grain=False), edge=Q.mat('ml_edge', '4fe8ff', 27), edge2=Q.mat('ml_edge2', 'ff4fb4', 27), wall=Q.mat('ml_wall', idm=24, tex='ml_wall'), frame=Q.mat('ml_frame', '6c57c8', 22, grain=False),
             dark=Q.mat('ml_dark', '1c1446', 22, grain=False), rail=Q.mat('ml_rail', 'a89cff', 22, grain=False), floor=Q.mat('ml_floor', idm=26, tex='ml_floor'), gfloor=Q.mat('ml_gfloor', '3a2c86', 20, grain=False),
             code=Q.mat('ml_code', idm=27, tex='ml_code', alpha=True), code2=Q.mat('ml_code2', idm=27, tex='ml_code2', alpha=True), white=Q.mat('ml_white', 'ffffff', 22, grain=False), bear=Q.mat('ml_bear', 'f6f2ff', 27), bearside=Q.mat('ml_bears', 'b9aef0', 27), sole=Q.mat('ml_sole', 'ff9a5a', 27), face=Q.mat('ml_face', idm=27, tex='ml_face'), word=Q.mat('ml_word', idm=27, tex='ml_word', alpha=True),
             green=Q.mat('ml_green', '3dffa0', 27), glass=Q.mat('ml_glass', '7ad8ff', 27), lit=Q.mat('ml_lit', 'ffe6b0', 27))
    for i in range(n):
        M[f'w{i}'], M[f's{i}'] = Q.mat(f'ml_w{i}', idm=27, tex=f'ml_w{i}'), Q.mat(f'ml_s{i}', idm=27, tex=f'ml_s{i}')
    G = Quads(cut)
    Z = Vector((0, 0, 1))
    T = bays()
    step = 6.0                                                     # gallery depth
    for lv in range(-DOWN, UP + 1):
        z = lv * LV
        order = list(range(n))
        rng.shuffle(order)
        for i, t in enumerate(T):
            p, nn = ring(t)
            q, _ = ring(T[(i + 1) % NB])
            o, _ = ring(T[i - 1])
            w = (q - o).length / 2 * 1.04
            u = nn.cross(Z)                                        # right as seen from the atrium
            G.box('slab', p + nn * step / 2 + Z * (z - .9), nn, w * 1.06, step, .9)
            G.quad('gfloor', p + nn * step / 2 + Z * (z + .02), u, nn, w * 1.06, step)
            G.box('edge' if lv % 2 else 'edge2', p - nn * .06 + Z * (z - .55), nn, w * 1.03, .12, .22)
            G.box('rail', p + nn * .15 + Z * (z + 1.05), nn, w * 1.04, .10, .08)
            G.box('rail', p + nn * .15 + Z * (z + .55), nn, w * 1.04, .05, .05)
            for k in (-.5, 0):
                G.box('rail', p + nn * .15 + u * w * k + Z * z, nn, .10, .10, 1.08)
            b = p + nn * step
            for k in (-.28, .28):
                G.quad('sole', p + nn * 2.6 + u * w * k + Z * (z + LV - .93), u, nn, 1.6, .5)
            if (i + lv) % 7 == 3:                                  # a waterfall of code instead of a shop
                G.quad('code' if i % 2 else 'code2', b + Z * (z + LV / 2 - .45), u, Z, w, LV - .9, (0, rng.random(), 1, rng.random() + 1))
                continue
            G.quad('wall', b + nn * .4 + Z * (z + LV / 2 - .45), u, Z, w * 1.05, LV - .9)
            g = order[i % n]
            ww = w * .74
            G.box('frame', b - u * (ww / 2 + .28) + Z * z, nn, .56, 1.1, 7.4)
            G.box('frame', b + u * (ww / 2 + .28) + Z * z, nn, .56, 1.1, 7.4)
            G.box('frame', b + Z * (z + 6.5), nn, ww + 1.1, 1.1, 1.45)
            G.quad(f's{g}', b - nn * .60 + Z * (z + 7.22), u, Z, min(ww + .8, 7.6), min(ww + .8, 7.6) * .156)
            if not (hero and (lv, i) in hero):
                h = 6.4
                a = ww / h
                G.quad(f'w{g}', b + nn * .25 + Z * (z + 3.25), u, Z, ww, h, (max(0, .5 - a / 1.6), 0, min(1, .5 + a / 1.6), 1) if a < .8 else (0, .5 - .4 / a, 1, .5 + .4 / a))
            G.quad('edge', b - nn * .58 + Z * (z + 6.52), u, Z, ww, .08)
            if rng.random() < .5:                                  # a hanging banner over the edge
                G.quad(f's{g}', p - nn * .18 + Z * (z - 1.9 + 1.0), u, Z, 4.2, .66)
    # bridges: the long promenade and cross walks at other levels
    Bx, Gx = [], []

    def bridge(y0, y1, x0, x1, z, along='y', w=9.0):
        if along == 'y':
            c, n_, L = Vector(((x0 + x1) / 2, (y0 + y1) / 2, z)), Vector((1, 0, 0)), y1 - y0
            dl = Vector((0, 1, 0))
        else:
            c, n_, L = Vector(((x0 + x1) / 2, (y0 + y1) / 2, z)), Vector((0, 1, 0)), x1 - x0
            dl = Vector((1, 0, 0))
        G.box('slab', c - Z * 1.0, n_, L, w, .98)
        k = 7.2
        G.quad('floor' if z == 0 else 'gfloor', c, dl if along == 'x' else n_, Vector((0, 1, 0)) if along == 'x' else dl, L if along == 'x' else w, w if along == 'x' else L, (0, 0, (L if along == 'x' else w) / k, (w if along == 'x' else L) / k))
        for s in (-1, 1):
            e = c + n_ * s * w / 2
            G.box('edge' if z == 0 else 'edge2', e + n_ * s * .05 - Z * .6, n_, L, .1, .22)
            SEG = [(-L / 2, L / 2)]
            if gate and z == 0 and along == 'y' and s > 0:
                SEG = [(y0 - c.y, gate[0] - c.y), (gate[1] - c.y, y1 - c.y)]
            for a_, b_ in SEG:
                m_ = e + dl * (a_ + b_) / 2
                G.box('rail', m_ - n_ * s * .15 + Z * 1.05, n_, b_ - a_, .12, .09)
                G.box('glass', m_ - n_ * s * .15 + Z * .12, n_, b_ - a_, .04, .05)
                k_ = max(1, int((b_ - a_) / 3))
                for i in range(k_ + 1):
                    G.box('rail', e - n_ * s * .15 + dl * (a_ + (b_ - a_) * i / k_), n_, .1, .1, 1.1)
    bridge(-RB + 1, RB - 1, 0, 0, 0)
    for y, z in ((-52, 18), (-18, 27), (22, 9), (48, 36), (30, 54), (-36, -18), (10, -27), (60, 18), (-8, 63)):
        bridge(y, y, -RA * math.sqrt(1 - (y / RB) ** 2), RA * math.sqrt(1 - (y / RB) ** 2), z, 'x', 5.0)
    # rivers of code falling the whole height, game cases gliding like lifts
    for i in range(9):
        a = rng.uniform(0, 6.28)
        x, y = math.cos(a) * RA * .72, math.sin(a) * RB * .8
        if abs(x) < 9:
            x = 13 if x > 0 else -13
        w = rng.uniform(1.2, 3.2)
        v = rng.random()
        G.quad('code' if i % 2 else 'code2', (x, y, 15), (1, 0, 0), Z, w, 150, (0, v, w / 6, v + 6))
    for i in range(26):
        a, r = rng.uniform(0, 6.28), rng.uniform(.3, .78)
        c = Vector((math.cos(a) * RA * r, math.sin(a) * RB * r, rng.uniform(-30, 62)))
        if abs(c.x) < 9 and -4 < c.z < 14:
            continue
        g, yaw, s = rng.randrange(n), rng.uniform(-35, 35) + (180 if rng.random() < .25 else 0), rng.uniform(2.2, 4.2)
        nn = Vector((math.sin(math.radians(yaw)), math.cos(math.radians(yaw)), 0))
        G.box('white', c - nn * -.02, nn, s * .84, s * .16, s * 1.06)
        G.quad(f'w{g}', c - nn * s * .085 + Z * s * .53, nn.cross(Z), Z, s * .78, s * .98)
    for _ in range(420):                                           # loose cubes: the place is still being written
        a, r = rng.uniform(0, 6.28), rng.uniform(.25, .95)
        c = Vector((math.cos(a) * RA * r, math.sin(a) * RB * r, rng.uniform(-40, 80)))
        if abs(c.x) < 6 and -2 < c.z < 6:
            continue
        s = rng.choice([.14, .2, .3, .5, .8])
        G.box(rng.choice(['edge', 'edge2', 'white', 'frame', 'green']), c, (0, 1, 0), s, s, s)
    # Baton Corp: a glass block standing in the atrium, its own green strip
    for bx, by in ((-23, 46),):
        for i in range(9):
            G.box('dark', (bx, by, -20 + i * 7), (0, 1, 0), 17, 17, 1.6)
            G.box('lit' if i % 4 else 'green', (bx, by, -18.4 + i * 7), (0, 1, 0), 16.4, 16.4, 5.4 if i % 4 else 5.4)
            for k in range(-4, 5):
                G.box('dark', (bx + k * 2, by - 8.3, -18.4 + i * 7), (0, 1, 0), .35, .2, 5.4)
                G.box('dark', (bx + 8.3, by + k * 2, -18.4 + i * 7), (1, 0, 0), .35, .2, 5.4)
        G.quad('s1', (bx, by - 8.8, 45.5), (1, 0, 0), Z, 20, 3.2)
    O = G.done(M)
    O += bear('bear', (0, 40, 41), 21, -24, M)
    O.append(Q.card('word', (0, 32, 22.5), 32, 7.3, M['word'], '-y', False))
    return O, M
