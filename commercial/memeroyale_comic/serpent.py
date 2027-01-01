"""The Glitch: a serpent of broken black cubes that came out of the same hole as Pepe. It follows any path, eats worlds, and is the same object in every game.
S = Serpent(R=2.2, n=46); S.go(way, u, f, jaw=.4): way(s) -> point s metres along its path, u = where the head is."""
import math
import random

import bpy
import numpy as np
from mathutils import Matrix, Vector
import mall
Q, K = mall.Q, mall.K
CUBE = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
CORN = [Vector(q) - Vector((.5, .5, .5)) for q in ((0, 0, 0), (1, 0, 0), (1, 1, 0), (0, 1, 0), (0, 0, 1), (1, 0, 1), (1, 1, 1), (0, 1, 1))]


def boxes(name, L, mats, shadow=True):
    """One mesh from [(material key, centre, size, rotation or None, taper)], all kinds of material in it. taper: how much the +y end shrinks."""
    V, F, MI, keys = [], [], [], []
    for b in L:
        k, c, s = b[:3]
        r = b[3] if len(b) > 3 and b[3] else None
        t = b[4] if len(b) > 4 else 1
        if k not in keys:
            keys.append(k)
        o = len(V)
        for q in CORN:
            w = t if q.y > 0 else 1
            p = Vector((q.x * s[0] * w, q.y * s[1], q.z * s[2] * w))
            V.append(tuple(Vector(c) + (r @ p if r else p)))
        F += [tuple(o + i for i in f) for f in CUBE]
        MI += [keys.index(k)] * 6
    me = bpy.data.meshes.new(name)
    me.from_pydata(V, [], F)
    for k in keys:
        me.materials.append(mats[k])
    me.polygons.foreach_set('material_index', MI)
    me.update()
    return me


def put(name, me, shadow=True):
    o = K.link(bpy.data.objects.new(name, me))
    o.visible_shadow = shadow
    return o


def ry(a):
    return Matrix.Rotation(a, 3, 'Y')


def rx(a):
    return Matrix.Rotation(a, 3, 'X')


def rz(a):
    return Matrix.Rotation(a, 3, 'Z')


def mats():
    return dict(a=Q.mat('gl_a', '2a1a5e', 23, grain=False), b=Q.mat('gl_b', '4a2f9a', 23, grain=False), c=Q.mat('gl_c', '181040', 23, grain=False), d=Q.mat('gl_d', '7a52d8', 23, grain=False),
                p=Q.mat('gl_p', 'ff2f8e', 28), q=Q.mat('gl_q', '37e0ff', 28), w=Q.mat('gl_w', 'ffffff', 28), m=Q.mat('gl_m', 'ff1f5e', 28), h=Q.mat('gl_h', 'ffd0f0', 28), t=Q.mat('gl_t', '4a0a2c', 28), u=Q.mat('gl_u', '9a1244', 28))


def voxels(fn, lo, hi, c, pick, g, jit=.10, hollow=True):
    """Cubes of size c on the skin of a solid: fn(x, y, z arrays) -> distance-like value (< 0 inside). pick(x, y, z, depth, g) -> material key."""
    ax = [np.arange(l + c / 2, h, c) for l, h in zip(lo, hi)]
    P = np.stack(np.meshgrid(*ax, indexing='ij'), -1)
    I = fn(P[..., 0], P[..., 1], P[..., 2]) < 0
    pad = np.pad(I, 1)
    full = np.ones_like(I)
    for d in range(3):
        for k in (-1, 1):
            full &= np.roll(pad, k, d)[1:-1, 1:-1, 1:-1]
    L = []
    for p in P[I & (~full if hollow else True)]:
        k = pick(*p, g)
        z = c * g.uniform(.80, 1.06) * (1.0 if k not in 'pqwm' else .96)
        L.append((k, tuple(p + np.array([g.uniform(-jit, jit) * c for _ in range(3)])), (z, z, z * g.uniform(.9, 1.1)), None))
    return L


def ell(x, y, z, c, r):
    return np.sqrt(((x - c[0]) / r[0]) ** 2 + ((y - c[1]) / r[1]) ** 2 + ((z - c[2]) / r[2]) ** 2) - 1


def capsule(x, y, z, a, b, ra, rb):
    a, b = np.array(a, float), np.array(b, float)
    d = b - a
    t = np.clip(((x - a[0]) * d[0] + (y - a[1]) * d[1] + (z - a[2]) * d[2]) / (d @ d), 0, 1)
    return np.sqrt((x - a[0] - t * d[0]) ** 2 + (y - a[1] - t * d[1]) ** 2 + (z - a[2] - t * d[2]) ** 2) - (ra + (rb - ra) * t)


def skull(x, y, z):
    X_ = np.abs(x)
    v = np.minimum(ell(X_, y, z, (0, .30, .46), (.98, 1.10, .66)), ell(X_, y, z, (0, 1.35, .30), (.70, 1.20, .40)))       # cranium, snout
    v = np.minimum(v, ell(X_, y, z, (.50, .98, .84), (.30, .78, .24)))                                                 # brows
    v = np.minimum(v, ell(X_, y, z, (.34, 2.28, .46), (.24, .30, .22)))                                                # nostrils
    v = np.minimum(v, ell(X_, y, z, (.90, .05, .10), (.34, .85, .50)))                                                 # jaw muscles
    for a, b, ra, rb in (((.62, .10, .95), (.92, -.80, 1.65), .22, .15), ((.92, -.80, 1.65), (.98, -1.75, 1.85), .15, .05), ((1.05, -.1, .35), (1.55, -.95, .55), .18, .12), ((1.55, -.95, .55), (1.72, -1.75, .35), .12, .04), ((.25, -.1, 1.1), (.28, -.7, 1.55), .13, .05)):
        v = np.minimum(v, capsule(X_, y, z, a, b, ra, rb) * 2)
    v = np.maximum(v, -(z - .06 + .02 * np.cos(y * 3)))                                                                 # flat palate
    return np.maximum(v, -ell(X_, y, z, (.66, 1.52, .66), (.20, .40, .13)))                                             # eye sockets


def chin(x, y, z):
    X_ = np.abs(x)
    v = np.minimum(ell(X_, y, z, (0, .9, -.10), (.74, 1.45, .36)), ell(X_, y, z, (0, 2.05, -.20), (.36, .34, .30)))
    for a, b in (((.55, .2, -.3), (.75, -.5, -.62)), ((.0, 1.5, -.35), (.0, 1.15, -.78))):
        v = np.minimum(v, capsule(X_, y, z, a, b, .14, .04) * 2)
    return np.maximum(v, z + .04)


def fang(c, h, w, down=1, lean=0.0, mk='h'):
    """A tooth: three tapered blocks."""
    L = []
    for i in range(3):
        k = 1 - i / 3
        L.append((mk, (c[0], c[1] + lean * i / 3, c[2] - down * h * (i + .5) / 3), (w * k, w * k, h / 3 * 1.02), None))
    return L


class Serpent:
    def __init__(s, R=2.2, n=46, seed=3, loose=40, name='glitch', fine=1.0):
        g = random.Random(seed)
        s.R, s.n, M = R, n, mats()

        def skin(x, y, z, g):
            w = math.sin(x * 5 + 1) * math.sin(y * 4.2) * math.sin(z * 5.5 + 2)
            if abs(w) < .035 and g.random() < .75:                     # seams where the code shows
                return g.choice('ppq')
            return g.choice('aab') if w > .1 else g.choice('ccab') if w < -.1 else g.choice('bdab')
        s.kind = []
        for v in range(5):                                         # five kinds of ring, along y
            ph = g.uniform(0, 6)

            def tube(x, y, z):
                a = np.arctan2(x, z)
                return np.sqrt(x * x + z * z) - (.98 + .07 * np.sin(6 * a + ph) - .16 * np.abs(y / .5) ** 3)
            L = voxels(tube, (-1.2, -.5, -1.2), (1.2, .5, 1.2), .20 * fine, skin, g, .2)
            for k in range(2):                                     # spines down the back
                h = g.uniform(.5, 1.0)
                for j in range(4):
                    L.append(('p' if j == 3 else 'd' if k else 'b', (0, -.2 + .45 * k - .17 * j * h, 1.0 + h * (j + .5) / 4), (.26 - .05 * j, .30 - .05 * j, h / 4 * 1.05), rx(-.3)))
            for x in (-1, 1):
                if (v + x) % 2:
                    for j in range(4):
                        L.append(('d' if j < 3 else 'q', (x * (1.02 + .17 * j), -.12 - .14 * j, .25), (.18, .30 - .05 * j, .24 - .05 * j), rz(.5 * x)))
            s.kind.append(boxes(f'{name}_k{v}', L, M))
        s.seg = [put(f'{name}_s{i}', s.kind[g.randrange(5)]) for i in range(n)]
        # head: looks along +y, hinge of the jaw at the origin
        c = .105 * fine
        T = voxels(skull, (-2, -2, -.5), (2, 2.8, 2.2), c, skin, g)
        J = voxels(chin, (-1.2, -1, -1.1), (1.2, 2.6, .1), c, skin, g)
        for i in range(9):                                         # palate and floor of the mouth: ribs that burn brighter toward the throat
            y = .12 + i * .235
            w = .70 * math.sqrt(max(.05, 1 - ((y - .9) / 1.75) ** 2))
            k = 'm' if i < 2 else 'u' if i < 4 else 't'
            T += [('t', (0, y, .05), (w * 2, .24, .05), None), (k, (0, y, .0), (w * 1.7, .10, .09), None)]
            J += [('t', (0, y, -.05), (w * 1.9, .24, .05), None), (k, (0, y, .0), (w * 1.6, .10, .09), None)]
        for i in range(8):                                         # tongue of broken light
            J.append(('p' if i < 7 else 'q', (.05 * math.sin(i), .35 + i * .2, .09 + .05 * math.sin(i * .9)), (.34 - .025 * i, .17, .08), None))
        for x in (-1, 1):
            T += [('m', (x * .60, 1.52, .645), (.20, .60, .17), rz(-.18 * x)), ('w', (x * .655, 1.56, .645), (.20, .46, .10), rz(-.18 * x)), ('w', (x * .60, 1.80, .62), (.17, .10, .07), rz(-.18 * x))]
            for i in range(9):                                     # teeth follow the lips
                y = .25 + i * .235
                w = .74 * math.sqrt(max(.02, 1 - ((y - 1.0) / 1.62) ** 2)) - .03
                big = i in (7,)
                T += fang((x * w, y, .10), .62 if big else g.uniform(.17, .30), .17 if big else .105, 1, -.05)
                if i < 8:
                    J += fang((x * (w - .09), y + .11, -.05), .46 if i == 7 else g.uniform(.14, .25), .14 if i == 7 else .095, -1, .03)
        for x in (-.16, .16):
            T += fang((x, 2.36, .12), .26, .11)
            J += fang((x * .8, 2.24, -.03), .2, .10, -1)
        s.head, s.jaw = put(name + '_head', boxes(name + '_h', T, M)), put(name + '_jaw', boxes(name + '_j', J, M))
        s.throat = put(name + '_throat', boxes(name + '_t', [('t', (0, -.05, .0), (1.25, .3, .9), None), ('u', (0, .06, .0), (.95, .2, .62), None), ('m', (0, .14, .0), (.62, .14, .40), None), ('w', (0, .20, .0), (.26, .10, .17), None)], M), False)
        s.loose = []
        cu = {k: boxes(f'{name}_c{k}', [(k, (0, 0, 0), (1, 1, 1), None)], M) for k in 'abdpq'}
        for i in range(loose):
            s.loose.append((put(f'{name}_l{i}', cu[g.choice('aabbdpq')]), g.uniform(0, n * .8), g.uniform(0, 6.28), g.uniform(1.25, 2.3), g.choice([.08, .12, .2, .3]), g.uniform(-4, 4)))
        s.objs = s.seg + [s.head, s.jaw, s.throat] + [l[0] for l in s.loose]
        s.gap = .80 * R

    def frame(s, way, u, e=.6):
        p = Vector(way(u))
        t = (Vector(way(u + e)) - Vector(way(u - e))).normalized()
        x = t.cross(Vector((0, 0, 1)))
        x = x.normalized() if x.length > .05 else Vector((1, 0, 0))
        return p, Matrix((x, t, x.cross(t))).transposed().to_4x4()

    def size(s, i):
        k = i / s.n
        return (.86 + .30 * math.sin(min(1, k * 3) * math.pi / 2)) * (1 if k < .55 else 1 - .93 * ((k - .55) / .45) ** 1.25)

    def go(s, way, u, f, jaw=.35, look=None, hide=None, shake=1.0, hs=1.15, grow=1.0):
        """jaw 0..1; look: point the head turns to; hide(p) -> True: pieces there are not there yet; shake: how much it glitches; hs: size of the head."""
        g = random.Random(f // 2 * 131 + 7)
        for i, o in enumerate(s.seg):
            p, M = s.frame(way, u - (i + .55) * s.gap * grow)
            k = s.R * s.size(i) * grow
            off = Vector((g.uniform(-.55, .55), 0, g.uniform(-.3, .3))) * k if g.random() < .10 * shake else Vector()
            o.hide_render = bool(hide and hide(p))
            o.matrix_world = Matrix.Translation(p) @ M @ Matrix.Translation(off) @ Matrix.Rotation(.35 * math.sin(i * .6 + f * .07), 4, 'Y') @ Matrix.Scale(k, 4)
        p, M = s.frame(way, u)
        if look is not None:
            d = (Vector(look) - p).normalized()
            x = d.cross(Vector((0, 0, 1))).normalized()
            M = Matrix((x, d, x.cross(d))).transposed().to_4x4()
        k = s.R * hs * grow
        j = g.uniform(-.03, .03) * shake
        H = Matrix.Translation(p) @ M @ Matrix.Rotation(j, 4, 'Y')
        s.head.matrix_world = H @ Matrix.Rotation(.26 * jaw, 4, 'X') @ Matrix.Scale(k, 4)
        s.jaw.matrix_world = H @ Matrix.Rotation(-.66 * jaw - .02, 4, 'X') @ Matrix.Scale(k, 4)
        s.throat.matrix_world = H @ Matrix.Scale(k * (1 if jaw > .05 else .5), 4)
        hd = bool(hide and hide(p))
        for o in (s.head, s.jaw, s.throat):
            o.hide_render = hd
        for o, i, a, r, z, sp in s.loose:
            q, M = s.frame(way, u - i * s.gap * grow)
            r *= s.R * max(.3, s.size(min(s.n - 1, int(i)))) * grow
            a += sp * f * .012
            q = q + M.to_3x3() @ Vector((math.sin(a) * r, 0, math.cos(a) * r))
            o.hide_render = bool(hide and hide(q))
            o.matrix_world = Matrix.Translation(q) @ Matrix.Rotation(f * sp * .03 + i, 4, 'XYZ'[int(i) % 3]) @ Matrix.Scale(z * s.R * .8, 4)
        return p


def curve(P):
    """Path through points, by metres: way(s). Goes on straight beyond both ends."""
    P = [Vector(p) for p in P]
    L, A = [], []
    for i in range(len(P) - 1):
        o, p, q, r = P[max(0, i - 1)], P[i], P[i + 1], P[min(len(P) - 1, i + 2)]
        for k in range(24):
            u = k / 24
            L.append(.5 * (2 * p + (q - o) * u + (2 * o - 5 * p + 4 * q - r) * u * u + (3 * p - o - 3 * q + r) * u ** 3))
    L.append(P[-1])
    A = [0.0]
    for a, b in zip(L, L[1:]):
        A.append(A[-1] + (b - a).length)
    import bisect

    def way(s):
        if s <= 0:
            return L[0] + (L[0] - L[1]).normalized() * -s
        if s >= A[-1]:
            return L[-1] + (L[-1] - L[-2]).normalized() * (s - A[-1])
        i = bisect.bisect_right(A, s) - 1
        return L[i].lerp(L[i + 1], (s - A[i]) / max(1e-9, A[i + 1] - A[i]))
    way.length = A[-1]
    return way
