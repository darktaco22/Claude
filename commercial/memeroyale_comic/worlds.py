"""The other games of Imagine, each a small stage built from the same cubes, for the long version. Every function returns (objects the pen may trace, extras)."""
import math
import random

import bpy
import numpy as np
from mathutils import Matrix, Vector
import mall
import guests as Gu
from serpent import boxes, put, rx, ry, rz
Q, K = mall.Q, mall.K
X, Y, Z = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))


def m(name, col, idm=22, **k):
    return Q.mat('wd_' + name, col, idm, **dict(dict(grain=False), **k))


def terrain(name, x0, x1, y0, y1, n, h, mat, uv=6):
    V = [(x0 + (x1 - x0) * i / (n - 1), y0 + (y1 - y0) * j / (n - 1)) for i in range(n) for j in range(n)]
    V = [(x, y, h(x, y)) for x, y in V]
    F = [(i * n + j, (i + 1) * n + j, (i + 1) * n + j + 1, i * n + j + 1) for i in range(n - 1) for j in range(n - 1)]
    return Q.mesh('mall_' + name, V, F, [(0, 0)] * (4 * len(F)), mat, False)


def disc(name, c, r, mat, face=-Y, n=64):
    f = Vector(face).normalized()
    u = f.cross(Z).normalized() if abs(f.z) < .9 else X
    v = u.cross(f)
    P = [tuple(Vector(c) + (u * math.cos(a) + v * math.sin(a)) * r) for a in np.linspace(0, 2 * math.pi, n, endpoint=False)]
    return Q.mesh('mall_sky_' + name, P, [tuple(range(n))], [(0, 0)] * n, mat, False)


def skyring(tex, R=170, z=46, h=130, n=16, arc=(0, 360), name='sky'):
    """A round painted sky of cards."""
    q = mall.Quads()
    for i in range(n):
        a = 2 * math.pi * i / n
        if not arc[0] <= math.degrees(a) <= arc[1]:
            continue
        w = Vector((math.sin(a), math.cos(a), 0))
        q.quad('sky', w * R + Z * z, w.cross(Z) * -1, Z, 2 * R * math.tan(math.pi / n) * 1.01, h, (i / 8 % 1, 0, i / 8 % 1 + .125, 1))
    return q.done(dict(sky=Q.mat('wd_' + name, idm=27, tex=tex)))


def cloud(g, c, w, mat):
    L = []
    for i in range(9):
        k = (i - 4) / 4
        s = w * (.34 - .16 * abs(k)) * g.uniform(.8, 1.2)
        L.append((mat, Vector(c) + Vector((k * w * .5, g.uniform(-.1, .1) * w, s * .3)), (s, s * .8, s * .8), rz(g.uniform(0, 1.5))))
    return L


LOOSE = []                                                          # every small loose piece there is (bursts, his lights): film.tidy keeps them off the faces and off the lens
FIRE_ = []                                                          # muzzle fire: (object, half its size); only kept off the faces


class Burst:
    """Cubes thrown out of one point: explosions, broken walls, splashes. fire(i, point, frame, speed)."""

    def __init__(s, n, cols, seed=1, size=(.06, .3), floor=0.0, name='burst', up=.6, grav=9.0, spread=1.0):
        g = random.Random(seed)
        M = {c: m('b_' + c, c, 27 if k else 22) for c, k in cols}
        me = {c: boxes(f'{name}_{c}', [(c, (0, 0, 0), (1, 1, 1), None)], M) for c, k in cols}
        s.L, s.floor, s.grav = [], floor, grav
        for i in range(n):
            a, e = g.uniform(0, 2 * math.pi), g.uniform(-.25, 1) * up + .05
            d = Vector((math.cos(a) * spread, math.sin(a) * spread, e * 1.6)) * g.uniform(.25, 1)
            c = cols[g.randrange(len(cols))][0]
            s.L.append((put(f'{name}{i}', me[c], False), d, g.uniform(*size), g.uniform(-14, 14)))
        LOOSE.extend(l[0] for l in s.L)

    def go(s, p, age, v=12.0, drag=1.2, bias=(0, 0, 0), life=1e9):
        """age in frames since it went off; v metres a second."""
        t = max(0, age) / 24
        k = (1 - math.exp(-drag * t)) / drag
        for i, (o, d, z, sp) in enumerate(s.L):
            o.hide_render = age < 0 or age > life
            c = Vector(p) + (d * v + Vector(bias)) * k - Z * (.5 * s.grav * t * t)
            if s.floor is not None and c.z < s.floor + z / 2:
                c.z = s.floor + z / 2
            g = max(.02, min(1, 1 - (age - life * .6) / (life * .4))) if life < 1e8 and age > life * .6 else 1
            o.matrix_world = Matrix.Translation(c) @ Matrix.Rotation(sp * min(t, 1.6), 4, 'XYZ'[i % 3]) @ Matrix.Scale(z * g, 4)


class Portal:
    """A door between games: rings of cubes, turning code, the light of the next world."""

    def __init__(s, R=1.9, col='59ffd0', col2='ffffff', seed=2, n=34):
        g = random.Random(seed)
        M = dict(a=m('po_' + col, col, 27), b=m('po_' + col2, col2, 27), c=m('po_p', 'ff4fb4', 27))
        s.T = []
        for r, k, w in ((1.0, n, .17), (1.17, n, .11), (1.32, n - 6, .07)):
            L = []
            for i in range(k):
                a = 2 * math.pi * i / k
                L.append((g.choice('aaabc'), (math.cos(a) * (r + g.uniform(-.03, .03)), g.uniform(-.06, .06), math.sin(a) * (r + g.uniform(-.03, .03))), (w, w, w), ry(-a)))
            s.T.append(put('portal_r', boxes('portal_r', L, M), False))
        q = mall.Quads()
        for k in range(4):
            q.quad('code', (0, .12 * k + .05, 0), X, Z, 1.9 - .12 * k, 1.9 - .12 * k, (.1 * k, 0, .1 * k + .375, .09))
        q.quad('back', (0, .6, 0), X, Z, 1.9, 1.9)
        s.T += q.done(dict(code=Q.mat('ml_code2', idm=27, tex='ml_code2', alpha=True), back=m('po_' + col, col, 27)))
        s.R = R

    def go(s, p, heading, k, f):
        """heading: where its front looks (180 = -y)."""
        B = Matrix.Translation(p) @ Matrix.Rotation(math.radians(180 - heading), 4, 'Z')
        for i, o in enumerate(s.T):
            o.hide_render = k < .02
            o.matrix_world = B @ Matrix.Rotation(f * (.05 + .03 * i) * (-1) ** i, 4, 'Y') @ Matrix.Scale(s.R * max(k, .01), 4)


class Tracers:
    """Fire across the field: short bright needles between two points, a new set every shot."""

    def __init__(s, n, col='ffe27a', size=(.05, 1.3), name='tr'):
        M = dict(a=m('tr_' + col, col, 27))
        me = boxes('tracer', [('a', (0, 0, 0), (size[0], size[1], size[0]), None)], M)
        s.L = [put(f'{name}{i}', me, False) for i in range(n)]

    def go(s, pairs, f, every=5, speed=5.5):
        """pairs: [(from, to)], each gun fires every few frames; the needle flies speed metres a frame."""
        for i, o in enumerate(s.L):
            a, b = pairs[i % len(pairs)]
            a, b = Vector(a), Vector(b)
            k = i // len(pairs)
            t = (f + i * 1.7) % (every * (1 + len(s.L) // len(pairs) // 2)) - k * .8 * every / max(1, len(s.L) / len(pairs))
            d = b - a
            x = t * speed
            o.hide_render = not 0 < x < d.length
            o.matrix_world = Matrix.Translation(a + d.normalized() * x) @ d.to_track_quat('Y', 'Z').to_matrix().to_4x4()


# ---------------------------------------------------------------------------------------------- Baton Factory
def factory(seed=4, press=2):
    g = random.Random(seed)
    M = dict(wall=m('f_wall', '2f5a5c', 24), wall2=m('f_wall2', '3d7270', 24), dk=m('f_dk', '16282e'), mt=m('f_mt', '8fa6a4'), mt2=m('f_mt2', '55706e'), ye=m('f_ye', 'f2b632'), fl=m('f_fl', '3c5a58', 20, grain=True), belt=m('f_belt', '20303a'), gr=m('f_gr', '3dff7a', 27), or_=m('f_or', 'ff8a2e', 27), wh=m('f_wh', 'eafff0', 27), red=m('f_red', 'ff4a3a'))
    L = [('fl', (0, 30, -.25), (60, 120, .5), None)]
    for s in (-1, 1):                                              # walls: ribs, pipes, lit windows
        for i in range(14):
            y = -20 + i * 8
            L += [('wall', (s * 17, y, 9), (1, 7.8, 18), None), ('dk', (s * 16.2, y + 4, 9), (.9, .8, 18), None), ('wh' if i % 3 else 'gr', (s * 16.4, y, 11), (.2, 5.4, 2.6), None), ('wall2', (s * 16.3, y, 4), (.5, 6.6, 4.4), None)]
            for k in range(3):
                L.append(('mt2' if k % 2 else 'mt', (s * (15.4 - .3 * k), y, 7 + .7 * k), (.45, 8, .45), None))
        L.append(('ye', (s * 13.2, 30, 13.6), (.5, 110, .8), None))
        L.append(('dk', (s * 9.5, 30, 6.4), (2.6, 110, .25), None))      # gangways
        for i in range(36):
            L.append(('ye', (s * 8.3, -20 + i * 3, 7.0), (.08, .08, 1.1), None))
        L.append(('ye', (s * 8.3, 30, 7.5), (.1, 110, .1), None))
    for i in range(14):                                            # roof trusses and lamps
        y = -20 + i * 8
        L += [('dk', (0, y, 16.5), (34, .5, .9), None), ('mt2', (0, y, 18.4), (34, .6, .5), None)]
        for x in (-7, 0, 7):
            L += [('dk', (x, y, 15.1), (1.5, 1.5, .5), None), ('wh', (x, y, 14.8), (1.2, 1.2, .14), None)]
    for x in (-6.2, 6.2):                                          # side lines
        L += [('belt', (x, 30, .95), (2.6, 110, .24), None), ('ye', (x - 1.4, 30, 1.0), (.18, 110, .36), None), ('ye', (x + 1.4, 30, 1.0), (.18, 110, .36), None)]
        for i in range(37):
            L.append(('mt2', (x, -22 + i * 3, .42), (2.2, .3, .84), None))
    # the main line he runs on
    L += [('belt', (0, 30, 1.15), (4.2, 110, .3), None), ('ye', (-2.25, 30, 1.2), (.24, 110, .5), None), ('ye', (2.25, 30, 1.2), (.24, 110, .5), None)]
    for i in range(37):
        L += [('mt2', (0, -22 + i * 3, .5), (3.8, .4, 1.0), None), ('or_' if i % 4 == 0 else 'mt', (2.4, -22 + i * 3, 1.2), (.1, .5, .26), None), ('or_' if i % 4 == 0 else 'mt', (-2.4, -22 + i * 3, 1.2), (.1, .5, .26), None)]
    for i in range(50):
        s = g.choice((-1, 1))
        z = g.uniform(.5, 1.3)
        L.append((g.choice(['red', 'ye', 'mt', 'gr']), (s * g.uniform(10.6, 14.5), g.uniform(-18, 80), z / 2), (z, z, z), rz(g.uniform(0, 1.5))))
    O = [put('factory', boxes('factory', L, M))]
    # presses over the lines
    PR = []
    fr, hd = boxes('pframe', [('dk', (-3.1, 0, 3.2), (.9, 1.8, 6.4), None), ('dk', (3.1, 0, 3.2), (.9, 1.8, 6.4), None), ('ye', (0, 0, 6.6), (7.4, 2.2, 1.0), None), ('gr', (0, -1.14, 6.6), (4.6, .1, .34), None)], M), boxes('phead', [('mt', (0, 0, .5), (3.9, 1.7, 1.0), None), ('ye', (0, 0, .06), (4.1, 1.9, .16), None), ('mt2', (0, 0, 2.6), (.8, .8, 3.4), None), ('or_', (0, -.9, .5), (2.6, .1, .2), None)], M)
    for i in range(6):
        y = press + i * 9
        a, b = put('pframe', fr), put('phead', hd)
        a.location = (0, y, 0)
        PR.append((b, y, i))
        O += [a, b]
    gear_ = boxes('gear', [('ye', (0, 0, 0), (3.0, .5, 3.0), ry(a)) for a in (0, .785, .39, 1.18)] + [('mt2', (0, -.3, 0), (1.4, .4, 1.4), ry(a)) for a in (0, .785)] + [('dk', (math.cos(a) * 1.95, 0, math.sin(a) * 1.95), (.55, .55, .55), ry(-a)) for a in np.linspace(0, 6.283, 12, endpoint=False)], M)
    GE = []
    for i in range(10):
        o = put('gear', gear_)
        GE.append((o, Vector(((-1) ** i * 15.0, 2 + i * 7.5, 10.5)), (-1) ** i, g.uniform(.9, 1.6)))
        O.append(o)
    ba = boxes('baton_i', [('gr', (0, 0, 0), (1.1, .16, .16), None), ('wh', (.5, 0, 0), (.14, .22, .22), None), ('wh', (-.5, 0, 0), (.14, .22, .22), None)], M)
    IT = []
    for i in range(70):
        o = put('bt_item', ba, False)
        IT.append((o, (-6.2, 6.2)[i % 2], (i // 2) * 2.4, g.uniform(-.5, .5)))

    def go(f):
        for b, y, i in PR:
            t = (f / 22 + i * .37) % 1
            z = 1.95 + 2.8 * (1 - min(1, t / .12) ** 2 if t < .12 else 0 if t < .3 else ((t - .3) / .7) ** .6)
            b.location = (0, y, z if i % 2 else max(z, 1.95))
        for o, p, d, s in GE:
            o.matrix_world = Matrix.Translation(p) @ Matrix.Rotation(math.pi / 2, 4, 'Z') @ Matrix.Rotation(f * .06 * d, 4, 'Y') @ Matrix.Scale(s, 4)
        for o, x, y, a in IT:
            o.matrix_world = Matrix.Translation((x, -18 + (y + f * .09 * (1 if x < 0 else -1)) % 84, 1.18)) @ Matrix.Rotation(a, 4, 'Z')
    return O, go


# ---------------------------------------------------------------------------------------------- Dune Rampage
def dunes(seed=3):
    g = random.Random(seed)
    def h(x, y):
        v = 2.6 * math.sin(x / 17 + .6 * math.sin(y / 23)) + 1.9 * math.sin(y / 15 + 1.1 * math.sin(x / 29)) + .5 * math.sin((x + y) / 6.3)
        k = max(0, 1 - abs(x) / 12)                                # the track
        t = min(1, max(0, (31 - y) / 19))
        r = 4.4 * t * t * (1 if y > 12 else max(0, 1 - (12 - y) / 1.3))                                     # the kicker he leaves from: it climbs toward -y and ends at 12
        return v * (1 - .8 * k) * min(1, .35 + abs(x) / 40 + abs(y) / 90) + r * max(0, 1 - (abs(x) / 9) ** 2) - 1
    M = dict(s=m('d_sand', 'e8a04a', 20, grain=True), r=m('d_rock', 'a8553a'), r2=m('d_rock2', 'c4704a'), f=m('d_fl', 'ff4a3a'), f2=m('d_fl2', '37e0ff'), w=m('d_w', 'fff4dc'), g=m('d_g', '5a8a4a'))
    O = [terrain('dune', -110, 110, -60, 190, 150, h, M['s'])]
    L = []
    for i in range(26):                                            # mesas
        a = g.uniform(-1.25, 1.25)
        r = g.uniform(90, 170)
        x, y, w, t = math.sin(a) * r, math.cos(a) * r, g.uniform(8, 26), g.uniform(10, 34)
        for k in range(4):
            L.append(('r2' if k % 2 else 'r', (x, y, t * (k + .5) / 4 - 2), (w * (1 - .12 * k), w * .8 * (1 - .12 * k), t / 4 * 1.02), rz(g.uniform(-.1, .1) + i)))
    for i in range(16):                                            # flags along the jump
        for s in (-1, 1):
            y = -40 + i * 7
            x = s * 9.5
            L += [('w', (x, y, h(x, y) + 1.7), (.1, .1, 3.4), None), ('f' if i % 2 else 'f2', (x + .6 * s, y, h(x, y) + 3.0), (1.2, .06, .8), None)]
    for i in range(40):
        x, y = g.uniform(-50, 50), g.uniform(-30, 90)
        if abs(x) > 11:
            z = g.uniform(.4, 1.8)
            L.append(('r', (x, y, h(x, y) + z * .2), (z, z, z * .8), rz(i)))
        if i % 3 == 0 and abs(x) > 11:
            z = g.uniform(1.6, 3.2)
            L += [('g', (x + 2, y, h(x + 2, y) + z / 2), (.4, .4, z), None), ('g', (x + 2.5, y, h(x + 2, y) + z * .6), (.8, .3, .3), None), ('g', (x + 2.8, y, h(x + 2, y) + z * .75), (.3, .3, z * .4), None)]
    O.append(put('mesas', boxes('mesas', L, M)))
    return O, h


# ---------------------------------------------------------------------------------------------- Meme Race: the coast
def coast(seed=6):
    g = random.Random(seed)
    M = dict(sea=m('c_sea', '2f9ad8', 20), sea2=m('c_sea2', '9fe8ff', 27), road=m('c_road', '5a5a78', 20), line=m('c_line', 'ffffff'), st=m('c_st', 'e8cfa0', 22, grain=True), st2=m('c_st2', 'c49a74', 22, grain=True), rd=m('c_rd', 'ff4a4a'), wh=m('c_wh', 'ffffff'), cl=m('c_cl', 'b8805c', 24, grain=True), gr=m('c_gr', '6aa04a', 24, grain=True))
    L = [('sea', (0, 100, -14.2), (700, 700, .4), None), ('road', (0, 100, -.2), (9, 420, .4), None)]
    for i in range(140):
        L.append(('line', (0, -100 + i * 3, .02), (.16, 1.5, .03), None))
        for s in (-1, 1):
            L.append(('rd' if i % 2 else 'wh', (s * 4.7, -100 + i * 3, .35), (.5, 3, .7), None))
    for i in range(18):                                            # arches
        y = -90 + i * 20
        L += [('st', (0, y, -7.6), (6.4, 3.0, 14), None), ('st2', (0, y, -13.4), (8, 4.4, 1.6), None), ('st', (0, y + 10, -1.2), (8.6, 20, 1.6), None)]
        for k in range(5):
            a = math.pi * (k + .5) / 5
            L.append(('st2', (0, y + 10 - math.cos(a) * 8.0, -8.4 + math.sin(a) * 6.0), (7.6, 3.2, 1.3), rx(-(math.pi / 2 - a))))
    for i in range(260):
        L.append(('sea2', (g.uniform(-170, 170), g.uniform(-60, 320), -13.96), (g.uniform(1, 7), .25, .05), None))
    for i in range(46):                                            # the cliffs on the left
        y = -60 + i * 9
        t = 14 + 12 * abs(math.sin(i * .7)) + g.uniform(0, 6)
        x = -52 - 12 * math.sin(i * .33) - g.uniform(0, 8)
        L += [('cl', (x - 10, y, t / 2 - 15), (30, 11, t), rz(g.uniform(-.2, .2))), ('gr', (x - 11, y, t - 14.6), (28, 10.6, 1.0), rz(g.uniform(-.2, .2)))]
    return [put('coast', boxes('coast', L, M))], g


# ---------------------------------------------------------------------------------------------- the army shooters: a city at dusk
def ruins(seed=5):
    g = random.Random(seed)
    M = dict(gr=m('r_gr', '6a5a5c', 20, grain=True), a=m('r_a', '8a7468', 22, grain=True), b=m('r_b', '6e5c62', 22, grain=True), c=m('r_cc', 'a08a78', 22, grain=True), dk=m('r_dk', '2c2434'), fi=m('r_fi', 'ff8a2e', 27), fi2=m('r_fi2', 'ffd76a', 27), sb=m('r_sb', 'b89a6a'), gn=m('r_gn', '5e6a3a'), wi=m('r_wi', 'ffb45a', 27))
    L = [('gr', (0, 30, -.25), (140, 170, .5), None)]
    for s in (-1, 1):
        for i in range(9):
            y, w, d, H = -14 + i * 12, g.uniform(8, 11), g.uniform(8, 12), g.uniform(8, 24)
            x = s * (13 + d / 2 + (g.uniform(0, 3)))
            k = g.choice('abc')
            nf = int(H / 3)
            for fl in range(nf):
                z = fl * 3
                cut = fl >= nf - 2
                for p in range(4):                                 # piers of the front
                    if cut and g.random() < .4:
                        continue
                    L.append((k, (x - s * d / 2, y - w / 2 + w * (p + .5) / 4, z + 1.5), (.7, w / 4 * .46, 3), None))
                L.append((k, (x - s * d / 2, y, z + .35), (.8, w, .7), None))
                L.append(('dk' if g.random() < .85 else 'wi', (x - s * (d / 2 - .8), y, z + 1.7), (.2, w * .96, 2.4), None))
            L.append((g.choice('abc'), (x + s * 1.0, y, H / 2 - .6), (d - 1.2, w * .98, H - 1.2), None))
            for p in range(7):                                     # broken top
                z = g.uniform(.5, 2.4)
                L.append((k, (x + g.uniform(-d / 2, d / 2) * .9, y + g.uniform(-w / 2, w / 2), H - .8 + z / 2), (g.uniform(.8, 2.2), g.uniform(.8, 2.2), z), None))
    for i in range(150):                                           # rubble lies off the lane
        x, y = g.choice((-1, 1)) * g.uniform(5.2, 12.5), g.uniform(-20, 90)
        z = g.uniform(.15, 1.1)
        L.append((g.choice(['a', 'b', 'c', 'dk']), (x, y, z * .3), (z, z * .8, z * .7), rz(i) @ rx(g.uniform(-.4, .4))))
    for cx, cy, a in ((-4.6, 3, 0), (4.8, 8, 0), (-5.0, 15, 0), (4.6, 22, 0)):           # sandbags
        for r in range(4):
            for k in range(6 - r):
                L.append(('sb', (cx + (k - (5 - r) / 2) * .78, cy, .18 + r * .34), (.74, .5, .32), rz(g.uniform(-.1, .1))))
    for i in range(5):                                             # burning wrecks
        x, y = (-9, 10, -10, 9.5, -8)[i], (8, 20, 32, 42, 54)[i]
        L += [('dk', (x, y, .8), (2.4, 4.6, 1.1), rz(.3 * i)), ('dk', (x, y + .2, 1.6), (2.0, 2.4, .9), rz(.3 * i))]
        for k in range(16):
            z = g.uniform(.25, .7)
            L.append((g.choice(['fi', 'fi', 'fi2']), (x + g.uniform(-.9, .9), y + g.uniform(-1.2, 1.2), 1.9 + k * .17), (z, z, z * 1.5), rz(k)))
    return [put('ruins', boxes('ruins', L, M))], g


# ---------------------------------------------------------------------------------------------- Skyhop Tower
HOPS = [(3.0, -1.4, 0), (2.6, 2.6, 1.4), (-.2, 5.6, 2.9), (-3.3, 4.0, 4.5), (-3.9, .4, 6.2), (-1.6, -2.4, 7.9), (2.0, -2.2, 9.6), (4.2, .8, 11.4), (2.4, 3.8, 13.2), (-1.0, 4.9, 15.0), (-3.9, 2.4, 16.9), (-3.4, -1.3, 18.9), (0, -3.0, 21.0)]


def skyhop(seed=7):
    g = random.Random(seed)
    cols = ('ff5a8a', 'ffd24a', '4ac8ff', '7ae05a', 'ff8a3c', 'b06aff')
    M = {f'c{i}': m(f's_c{i}', c) for i, c in enumerate(cols)}
    M.update(t=m('s_t', 'fff2e0'), t2=m('s_t2', 'ffc9d8'), w=m('s_w', 'ffffff', 24), w2=m('s_w2', 'dfe8ff', 24), y=m('s_y', 'ffe27a', 27), p=m('s_p', 'ff7ab0', 27))
    L = []
    for i in range(30):                                            # the tower's core, one ring of blocks a floor
        for k in range(8):
            a = 2 * math.pi * (k + .5 * (i % 2)) / 8
            L.append(('t' if (i + k) % 3 else 't2', (math.cos(a) * 1.15, math.sin(a) * 1.15 + 1.2, -10 + i * 1.5), (.95, .95, 1.44), rz(a)))
        if i % 4 == 0:
            L.append((f'c{i // 4 % 6}', (0, 1.2, -10 + i * 1.5), (3.6, 3.6, .34), rz(.785 * (i % 2))))
    for i, p in enumerate(HOPS):
        c = f'c{i % 6}'
        L += [(c, Vector(p) - Z * .2, (2.1, 2.1, .4), rz(i)), ('t', Vector(p) - Z * .5, (1.7, 1.7, .25), rz(i)), ('y' if i % 2 else 'p', Vector(p) - Z * .72, (.9, .9, .2), rz(i))]
    for i in range(60):                                            # other islands, far
        a, r = g.uniform(0, 6.28), g.uniform(16, 70)
        c = Vector((math.cos(a) * r, math.sin(a) * r, g.uniform(-18, 40)))
        w = g.uniform(1.5, 5)
        L += [(f'c{i % 6}', c, (w, w, w * .3), rz(a)), ('t', c - Z * w * .35, (w * .7, w * .7, w * .5), rz(a))]
    for i in range(44):
        a, r = g.uniform(0, 6.28), g.uniform(28, 110)
        L += cloud(g, (math.cos(a) * r, math.sin(a) * r, g.uniform(-34, 44)), g.uniform(8, 26), g.choice(['w', 'w2']))
    return [put('skyhop', boxes('skyhop', L, M))] + [], g


# ---------------------------------------------------------------------------------------------- A Hundred Blades: ink and one red sun
def blades(seed=8):
    g = random.Random(seed)
    M = dict(gr=m('k_gr', '2a1420', 20), bl=m('k_bl', '160a14'), t=m('k_t', '3a1a22'), red=m('k_red', 'd8261c'), sun=m('k_sun', 'ff3a24', 27), pe=m('k_pe', 'ff6a4a', 27), ro=m('k_ro', '241018'))
    hl = lambda x, y: .6 * math.sin(x / 9) * math.sin(y / 11) * min(1, abs(y - 2) / 14) + .0
    O = [terrain('field', -70, 70, -20, 90, 70, hl, M['gr']), disc('sun', (4, 120, 27), 31, M['sun'])]
    L = []
    for i in range(2600):                                          # the tall grass leans with the wind
        x, y = g.uniform(-26, 26), g.uniform(-9, 48)
        if abs(x) < 4.5 and -3 < y < 8:
            if g.random() < .8:
                continue
        t = g.uniform(.3, .9) * (1 if abs(y) > 3 else .6)
        if y < -1.2 and abs(x) < 8:                                # never a blade in front of the lens
            continue
        L.append((g.choice(['bl', 't', 't']), (x, y, hl(x, y) + t / 2), (.035, .03, t), ry(.35 + g.uniform(-.15, .15)), 1))
    for s in (-1, 1):                                              # the gate
        L.append(('red', (4 + s * 4.6, 30, 5), (.95, .95, 10.5), ry(-.03 * s)))
    L += [('red', (4, 30, 8.0), (11.0, .7, .8), None), ('bl', (4, 30, 10.6), (14.4, 1.3, .9), None), ('red', (4, 30, 9.9), (13.0, .9, .7), None), ('red', (4, 30, 9.0), (.7, .6, 1.4), None)]
    for i in range(14):                                            # bare pines
        x, y = g.choice((-1, 1)) * g.uniform(13, 34), g.uniform(18, 60)
        t = g.uniform(7, 15)
        L.append(('bl', (x, y, t / 2), (.5, .5, t), ry(g.uniform(-.12, .12))))
        for k in range(5):
            w = g.uniform(2.5, 5.5)
            L.append(('bl', (x + g.uniform(-1, 1), y, t * (.5 + .12 * k)), (w, 1.6, .5), ry(g.uniform(-.1, .1))))
    O.append(put('blades', boxes('blades', L, M, False), False))
    pe = boxes('petal', [('pe', (0, 0, 0), (.09, .02, .07), None)], M)
    PE = [(put('petal', pe, False), Vector((g.uniform(-12, 12), g.uniform(-6, 16), g.uniform(0, 7))), g.uniform(0, 6)) for _ in range(150)]

    def go(f):
        for o, p, a in PE:
            t = f / 24
            c = Vector(((p.x + 2.6 * t + .5 * math.sin(t * 2 + a) + 12) % 24 - 12, p.y, (p.z - .55 * t + .2 * math.sin(t * 3 + a)) % 7))
            o.matrix_world = Matrix.Translation(c) @ Matrix.Rotation(a + t * 3, 4, 'XYZ'[int(a) % 3])
    return O, go


# ---------------------------------------------------------------------------------------------- Moon Brawl: the ring in the sky
def moonstage(seed=9):
    g = random.Random(seed)
    M = dict(st=m('mo_st', '6a5a9a', 22, grain=True), st2=m('mo_st2', '4a3c7a', 22, grain=True), top=m('mo_top', '8a78c0', 20, grain=True), moon=m('mo_moon', 'ff9a3c', 27), cr=m('mo_cr', 'f07a2c', 27), cr2=m('mo_cr2', 'ffb25c', 27), ro=m('mo_ro', '33285c'), la=m('mo_la', 'ffd76a', 27), rd=m('mo_rd', 'e0453a'), gr=m('mo_gr', '5aa08a'), pk=m('mo_pk', 'ff8ac0'))
    O = [disc('moon', (0, 150, 26), 52, M['moon'])]
    for i in range(16):
        a, r = g.uniform(0, 6.28), 46 * math.sqrt(g.random())
        O.append(disc('crater', (math.cos(a) * r, 149 - .05 * i, 26 + math.sin(a) * r), g.uniform(2, 7.5), M['cr' if i % 3 else 'cr2'], n=24))
    L = [('top', (0, 0, -.2), (17, 8, .4), None), ('st', (0, 0, -.75), (17.6, 8.6, .8), None), ('rd', (0, -4.25, -.5), (17.2, .2, .34), None)]
    for i in range(70):                                            # the rock below
        x, y = g.uniform(-8, 8), g.uniform(-3.6, 3.6)
        t = (1 - (x / 9.5) ** 2) * (1 - (y / 5) ** 2) * g.uniform(4, 9) + .6
        L.append((g.choice(['st2', 'ro', 'st']), (x, y, -1 - t / 2), (g.uniform(1.4, 2.8), g.uniform(1.4, 2.4), t), rz(g.uniform(-.3, .3))))
    for s in (-1, 1):                                              # lantern posts and a little gate behind
        for y in (-3.2, 3.4):
            L += [('ro', (s * 7.6, y, 1.4), (.24, .24, 2.8), None), ('la', (s * 7.6, y, 2.9), (.55, .55, .7), None), ('ro', (s * 7.6, y, 3.35), (.8, .8, .16), None)]
        L.append(('rd', (s * 2.9, 3.5, 2.0), (.42, .42, 4.2), None))
    L += [('rd', (0, 3.5, 4.2), (8.2, .5, .5), None), ('ro', (0, 3.5, 4.75), (9.4, .8, .4), None), ('rd', (0, 3.5, 3.4), (6.4, .3, .3), None)]
    for i in range(22):                                            # other islands
        a, r = g.uniform(-1.3, 1.3), g.uniform(26, 90)
        c = Vector((math.sin(a) * r, math.cos(a) * r, g.uniform(-16, 26)))
        w = g.uniform(3, 9)
        L += [('top', c, (w, w * .7, .5), None), ('st2', c - Z * w * .25, (w * .8, w * .55, w * .5), rz(i)), ('ro', c - Z * w * .6, (w * .45, w * .35, w * .5), rz(i))]
        for k in range(3):
            d = c + Vector((g.uniform(-.3, .3) * w, 0, 0))
            L += [('ro', d + Z * 1.2, (.3, .3, 2.4), None), ('pk', d + Z * 2.9, (w * .28, w * .25, w * .2), rz(k)), ('pk', d + Z * 2.4 + X * .6, (w * .2, w * .2, w * .16), rz(k))]
    O.append(put('moonstage', boxes('moonstage', L, M)))
    return O, g


# ---------------------------------------------------------------------------------------------- Temple Rush
def temple(seed=10):
    g = random.Random(seed)
    M = dict(fl=m('t_fl', 'b8a06a', 20, grain=True), fl2=m('t_fl2', '94804e', 20, grain=True), a=m('t_a', 'a8a07a', 22, grain=True), b=m('t_b', '7e805a', 22, grain=True), mo=m('t_mo', '5a8a3a', 22), go=m('t_go', 'ffc83a'), g2=m('t_g2', '2f6a3c', 24), g3=m('t_g3', '4a9a4a', 24), tr=m('t_tr', '4a3a2c'), fi=m('t_fi', 'ffb03a', 27), ge=m('t_ge', '4affb0', 27))
    L = []
    for i in range(44):                                            # the causeway: slabs, a few gone
        for k in range(3):
            if 0 < i < 43 and g.random() < .06 and k != 1:
                continue
            L.append((g.choice(['fl', 'fl', 'fl2']), ((k - 1) * 2.3, -24 + i * 2.6, -.3 + g.uniform(-.04, .04)), (2.24, 2.52, .6), None))
    L.append(('b', (0, 33, -2.6), (6.4, 118, 4.0), None))
    L.append(('g2', (0, 30, -7), (160, 200, .4), None))
    for i in range(13):                                            # columns with capitals, every third one broken
        for s in (-1, 1):
            y, x = -20 + i * 8, s * 5.2
            t = 9.5 if (i + (s > 0)) % 3 else g.uniform(3, 6)
            for k in range(int(t / 1.2)):
                L.append(('a' if k % 2 else 'b', (x, y, -1 + k * 1.2), (1.7 - .05 * k, 1.7 - .05 * k, 1.16), rz(g.uniform(-.05, .05))))
            L += [('b', (x, y, -3.5), (2.6, 2.6, 5), None)]
            if t > 9:
                L += [('a', (x, y, 8.7), (2.5, 2.5, .7), None), ('go', (x - s * .9, y, 5.0), (.12, .7, .7), None)]
            if i % 2 == 0:
                L += [('tr', (x - s * 1.1, y, 2.4), (.5, .16, .16), None)] + [('fi', (x - s * 1.4, y + g.uniform(-.1, .1), 2.6 + k * .18), (.34 - .07 * k, .34 - .07 * k, .34), rz(k)) for k in range(4)]
            if g.random() < .7:
                L.append(('mo', (x, y, g.uniform(1, 5)), (1.84, 1.84, .5), None))
    for i in range(6):
        L += [('b', (0, -4 + i * 24, 9.6), (13.4, 2.0, 1.2), None), ('go', (0, -5.05 + i * 24, 9.6), (1.4, .1, .8), None)]
    for i in range(190):                                           # jungle
        s, y = g.choice((-1, 1)), g.uniform(-30, 130)
        x = s * g.uniform(11, 48)
        t = g.uniform(5, 17) + abs(x) * .12
        L.append(('tr', (x, y, t / 2 - 7), (.7, .7, t), None))
        for k in range(3):
            w = g.uniform(2.6, 6)
            L.append((g.choice(['g2', 'g3', 'g3', 'mo']), (x + g.uniform(-1.6, 1.6), y + g.uniform(-1.6, 1.6), t - 7 + k * w * .32), (w, w, w * .6), rz(g.uniform(0, 1.5))))
    for k in range(9):                                             # the pyramid at the end
        w = 44 - k * 4.4
        L.append(('a' if k % 2 else 'b', (0, 122, -4 + k * 3.4), (w, w, 3.4), None))
    L += [('ge', (0, 104, 29), (5, 2, 5), None)]
    return [put('temple', boxes('temple', L, M))], g


# ---------------------------------------------------------------------------------------------- Arena of Embers
def embers(seed=12):
    g = random.Random(seed)
    M = dict(fl=m('e_fl', '4a3a5e', 20, grain=True), la=m('e_la', 'ff7a1e', 27), la2=m('e_la2', 'ffd04a', 27), a=m('e_a', '6a4a8a', 22, grain=True), b=m('e_b', '4a3068', 22, grain=True), dk=m('e_dk', '22163a'), go=m('e_go', 'ffb02e'), ba=m('e_ba', 'c0283a'))
    L = [('la', (0, 20, -2.4), (220, 220, .3), None)]
    for i in range(9):                                             # one round floor of slabs, lava between them
        for j in range(-9, 10):
            x, y = j * 2.5 + (i % 2) * 1.25, -11 + i * 2.6
            if math.hypot(x / 1.5, y - 1) < 12.5:
                L.append(('fl', (x, y, -.6), (2.36, 2.46, 1.2), rz(g.uniform(-.02, .02))))
    for i in range(44):
        a = 2 * math.pi * i / 44
        r = 24
        x, y = math.cos(a) * r * 1.3, math.sin(a) * r + 4
        if y < -6:
            continue
        t = g.uniform(9, 13)
        L += [('a' if i % 2 else 'b', (x, y, t / 2 - 2), (3.8, 2.6, t), rz(a)), ('dk', (x * .955, y * .955, 3.4), (1.6, 1.4, 4.2), rz(a)), ('a', (x, y, t - 1.4), (1.6, 2.8, 1.4), rz(a))]
        if i % 4 == 0:
            L += [('b', (x * 1.12, y * 1.12, 11), (6, 6, 26), rz(a)), ('a', (x * 1.12, y * 1.12, 24.6), (7, 7, 1.6), rz(a)), ('dk', (x * 1.12, y * 1.12, 27.4), (4.4, 4.4, 4.5), rz(a)), ('ba', (x * .93, y * .93, 7.0), (2.0, .3, 5.0), rz(a + 1.57))]
    for i in range(90):
        a, r = g.uniform(0, 6.28), g.uniform(15, 40)
        L.append(('la2', (math.cos(a) * r * 1.3, math.sin(a) * r, -2.2), (g.uniform(.5, 3), .4, .1), rz(a)))
    O = [put('embers', boxes('embers', L, M))]
    sp = boxes('spark', [('la2', (0, 0, 0), (.07, .07, .07), None)], M)
    SP = [(put('spark', sp, False), g.uniform(-16, 16), g.uniform(-9, 18), g.uniform(0, 12), g.uniform(.8, 2.4)) for _ in range(160)]

    def go(f):
        for o, x, y, z, v in SP:
            t = f / 24
            o.matrix_world = Matrix.Translation((x + .5 * math.sin(t * 2 + z), y, -1.5 + (z + v * t) % 12)) @ Matrix.Rotation(t * 4 + z, 4, 'X')
    return O, go
