"""Shots of Into Imagine (the drawn part). A shot is a function returning draw(f) -> (camera, look extras) after building its set.
blender -b --factory-startup --python-use-system-env -P film.py -- SHOT OUT i n [step] [height]     writes OUT/0000.exr/.json; paint.py turns them into pictures."""
import json
import math
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import bpy  # noqa: E402
import numpy as np  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402
import gink as G  # noqa: E402
import town  # noqa: E402,F401
import mall  # noqa: E402
import guests as Gu  # noqa: E402
import board as B  # noqa: E402
E, A, K, poses, Q = G.E, G.A, G.K, G.poses, mall.Q
SHOTS = {}


def shot(n, look):
    def d(f):
        SHOTS[f.__name__] = (f, n, look)
        return f
    return d


def smooth(u):
    u = min(1, max(0, u))
    return u * u * (3 - 2 * u)


def lerp(a, b, u):
    return tuple(x + (y - x) * u for x, y in zip(a, b))


def path(keys, f):
    """Smooth way through [(frame, (x, y, z)), ...] (Catmull-Rom)."""
    if f <= keys[0][0]:
        return Vector(keys[0][1])
    for i in range(len(keys) - 1):
        (a, p), (b, q) = keys[i], keys[i + 1]
        if f <= b:
            u = (f - a) / (b - a)
            o, r = Vector(keys[max(0, i - 1)][1]), Vector(keys[min(len(keys) - 1, i + 2)][1])
            p, q = Vector(p), Vector(q)
            return .5 * (2 * p + (q - o) * u + (2 * o - 5 * p + 4 * q - r) * u * u + (3 * p - o - 3 * q + r) * u ** 3)
    return Vector(keys[-1][1])


class Pepe:
    def __init__(s, face='calm', grip=False):
        s.t = E.Toon('pepe', (0, 0, 0), 180, 1, face=face, idm=1)
        if grip:                                                   # hands that can close: motion.grip(P, side, 0..1)
            import motion
            motion.fistkey(s)
        G.rich(s.t, .55)
        for o in s.t.meshes:
            G.proxy(o)

    def act(s, pose, pos, h, face=None, pitch=0, roll=0):
        q = dict(poses.POSES['pepe'][pose]) if isinstance(pose, str) else pose
        for g in Gu.GUESTS:
            g.sleep(True)
        p = A.key(s.t, q['clip'][0], q['clip'][1], q.get('aims', ()), q.get('hips', (0, 0, 0)), q.get('turn'))
        A.put(s.t, p)
        A.place(s.t, pos, h, pitch, roll)
        if face:
            s.t.face(face)
        for g in Gu.GUESTS:
            g.sleep(False)


# ------------------------------------------------------------------------------------------------ the ride through the internet
RIDE = 168


def rail(s):
    """Centre of the data pipe s metres down the line."""
    return Vector((46 * math.sin(s / 95) + 14 * math.sin(s / 31 + 1), s, 34 * math.sin(s / 120 + .6) + 10 * math.sin(s / 41)))


@shot(RIDE, 'net')
def ride():
    rng = np.random.default_rng(11)
    import mallart_names as MN
    n = len(MN.GAMES)
    M = dict(code=Q.mat('ml_code', idm=27, tex='ml_code', alpha=True), code2=Q.mat('ml_code2', idm=27, tex='ml_code2', alpha=True), c=Q.mat('r_c', '49e6ff', 27), p=Q.mat('r_p', 'ff4fb4', 27), g=Q.mat('r_g', '3dffa0', 27), y=Q.mat('r_y', 'ffc24a', 27), w=Q.mat('r_w', 'ffffff', 27),
             rib=Q.mat('r_rib', '3a2f9a', 22, grain=False), box=Q.mat('r_box', '5a48d8', 22, grain=False), dark=Q.mat('r_dark', '1a1252', 22, grain=False))
    for i in range(n):
        M[f'w{i}'] = Q.mat(f'ml_w{i}', idm=27, tex=f'ml_w{i}')
    q = mall.Quads()

    def frame(s):
        t = (rail(s + 1) - rail(s - 1)).normalized()
        u = t.cross(Vector((0, 0, 1))).normalized()
        return rail(s), t, u, u.cross(t)
    R = 11.0
    for k in range(0, 1500, 10):                                    # ribs, cables and walls of code
        c, t, u, v = frame(k)
        th = k // 10
        for j in range(10):
            a, b = 2 * math.pi * j / 10 + .31, 2 * math.pi * (j + 1) / 10 + .31
            m = (a + b) / 2
            o = u * math.cos(m) + v * math.sin(m)
            w = -u * math.sin(m) + v * math.cos(m)
            if rng.random() < .86:
                x0, y0 = rng.integers(0, 8) / 8, rng.random()
                q.quad(('code', 'code2')[(j + th // 6) % 2], c + o * R * (1.0 if rng.random() < .7 else 1.35) + t * 5, t, w, 10, 6.6, (x0, y0, x0 + .375, y0 + .09))
            q.quad('dark', c + o * R * 1.5 + t * 5, t, w, 10.2, 11.5)
            if th % 2 == 0 and rng.random() < .85:
                q.box('rib', c + o * (R + .2) - Vector((0, 0, .3)), o, 7.0, .5, .6)
            if rng.random() < .17:                                  # a lit game window set in the wall
                g = rng.integers(0, n)
                q.quad(f'w{g}', c + o * (R - 1.2) + t * 5, -w, t, 6, 7.5)
        if th % 7 == 3:                                             # gates of light
            col = 'cpgyw'[(th // 7) % 5]
            for j in range(24):
                a = 2 * math.pi * j / 24
                o = u * math.cos(a) + v * math.sin(a)
                q.box(col, c + o * (R - .6) - Vector((0, 0, .35)), t, .7, .5, .7)
    for j in range(16):                                            # cables that run the whole way
        a, r, col = rng.uniform(0, 6.28), rng.uniform(.55, 1.05) * R, 'cpgcpyc'[j % 7]
        tw, L = rng.uniform(-.006, .006), []
        for k in range(0, 1500, 8):
            c, t, u, v = frame(k)
            b = a + tw * k
            L.append(c + (u * math.cos(b) + v * math.sin(b)) * r)
        o = Q.wire(f'cable{j}', L, rng.choice([.05, .09, .16]), M[col])
    for k in range(900):                                           # packets: little cubes and plates in the stream
        s = rng.uniform(5, 1500)
        c, t, u, v = frame(s)
        a, r, z = rng.uniform(0, 6.28), rng.uniform(.28, .9) * R, rng.choice([.15, .22, .35, .6])
        q.box(('c', 'p', 'g', 'y', 'w', 'box', 'box')[rng.integers(0, 7)], c + (u * math.cos(a) + v * math.sin(a)) * r, t, z, z * rng.choice([1, 1, 6]), z)
    O = q.done(M)
    G.lights((200, 40), (20, 10), (120, -20))

    def draw(f):
        u = f / RIDE
        s = 6 + 1150 * (u ** 1.55)                                 # it only ever gets faster
        c, t, a, b = frame(s)
        d = 24 + 30 * u
        w = Vector((math.sin(f * .9) * .05, 0, math.cos(f * 1.3) * .05)) * (1 + 5 * u)
        roll = 38 * math.sin(s / 150) + 210 * smooth((u - .62) / .3)
        e = rail(s + 90)
        return dict(cam=(c + b * .6 + a * .9 * math.sin(s / 60) + w, rail(s + d), 20 - 7 * u, roll), look=dict(u=u, aim=tuple(e)))
    return draw, [o for o in O if not o.name.startswith(('mall_code', 'mall_w'))]


# ------------------------------------------------------------------------------------------------ the Imagine concourse
def crowd(spec):
    """[dict(uid, h, clip, at=(x, y, z), to=heading, go=walk?, t0, kw)] -> list of (guest, spec) with walking speeds measured from the clip itself."""
    L = []
    for i, s in enumerate(spec):
        mk = Gu.soldier if s['uid'] == 'soldier' else (lambda **k: Gu.Guest(s['uid'], **k))
        g = mk(h=s['h'], idm=2 + i % 17, clip=s.get('clip'), yaw=s.get('yaw', 0), smooth=s.get('smooth', 6))
        s['v'] = g.gait(s['clip']) * s.get('fps', 24) / 24 if s.get('go') else 0
        if s.get('go'):
            print('GAIT', s['uid'], s['clip'], round(s['v'], 2))
        for o in g.meshes:
            if len(o.data.vertices) < 60000:
                G.proxy(o, 0, 0)
        L.append((g, s))
    return L


def clear(L, n, pepe=None):
    """Nobody walks through anybody: every pair of guests (and him) keeps its distance for the whole shot."""
    def at(s, f):
        a = math.radians(s.get('to', 180))
        return Vector(s['at'][:2]) + Vector((math.sin(a), math.cos(a))) * s['v'] * f / 24
    R = lambda s: .42 if 'chicken' in s['uid'] else .5 if s['uid'] in ('soldier', 'samurai') else .40
    T = [(s['uid'], (lambda f, s=s: at(s, f)), R(s)) for g, s in L if 'at' in s] + ([('pepe', lambda f: Vector(pepe(f)[:2]), .45)] if pepe else [])
    for i in range(len(T)):
        for j in range(i):
            d, f = min(((T[i][1](f) - T[j][1](f)).length, f) for f in range(0, n, 3))
            if d < T[i][2] + T[j][2]:
                print('CROWD Error', T[i][0], T[j][0], 'only', round(d, 2), 'm apart at', f)


def step_crowd(L, f):
    """Every guest holds its drawing for two frames, each on its own beat."""
    for g, s in L:
        g.sleep(True)
    for i, (g, s) in enumerate(L):
        q = (f + i % 2) // 2 * 2
        t = q / 24 + s.get('t0', i * .37)
        if s.get('clip'):
            g.pose(s['clip'], t, s.get('fps', 24))
        p, h = Vector(s.get('at', (0, 0, 0))), s.get('to', 180)
        if s.get('go'):
            a = math.radians(h)
            p = p + Vector((math.sin(a), math.cos(a), 0)) * s['v'] * q / 24
        if 'way' in s:
            p, h, pt, rl = s['way'](q)
            g.place(p, h, pt, rl)
        else:
            g.place(p, h)
    for g, s in L:
        g.sleep(False)


AR = 'o/villager_'
STREET = [dict(uid='baton', h=1.55, clip='ualWalk_Loop', at=(2.7, -38, 0), to=180, go=1), dict(uid=AR + 'redhood', h=1.25, clip='walk', at=(-2.7, -55.5, 0), to=5, go=1), dict(uid=AR + 'bunny', h=1.35, clip='wave', at=(-3.2, -50, 0), to=160),
          dict(uid=AR + 'fox', h=1.2, clip='laugh', at=(-2.4, -49.2, 0), to=230), dict(uid='samurai', h=1.95, clip='ualWalk_Loop', at=(1.6, -52, 0), to=0, go=1), dict(uid='soldier', h=1.85, clip='ualJog_Fwd_Loop', at=(.15, -24, 0), to=180, go=1),
          dict(uid='soldier', h=1.85, clip='ualJog_Fwd_Loop', at=(.15, -22.1, 0), to=180, go=1, t0=.3), dict(uid='cowboy', h=1.5, clip='preset:biped:idle', at=(3.4, -46.5, 0), to=250, yaw=-90), dict(uid=AR + 'scarecrow', h=1.3, clip='walk', at=(-1.6, -41, 0), to=182, go=1),
          dict(uid='o/chicken', h=.75, at=(2.9, -47.8, 0), to=120), dict(uid='o/chicken', h=.65, at=(2.75, -48.75, 0), to=40), dict(uid=AR + 'merchant', h=1.6, clip='walk', at=(1.4, -33, 0), to=178, go=1)]


@shot(44, 'mall')
def land():
    """A hole of light opens over the promenade and drops him out of the net; cubes rain with him."""
    O, M = mall.build()
    P = Pepe('shock')
    G.lights((330, 34), (165, 30), (80, 5))
    rng = np.random.default_rng(4)
    X = Vector((-.7, -62.2, 5.1))
    MT = dict(code=Q.mat('ml_code', idm=27, tex='ml_code', alpha=True), w=Q.mat('r_w', 'ffffff', 27), c=Q.mat('r_c', '49e6ff', 27), p=Q.mat('r_p', 'ff4fb4', 27), y=Q.mat('r_y', 'ffc24a', 27))
    q = mall.Quads()
    for r, n, w in ((1.75, 30, .30), (2.15, 38, .2), (2.5, 40, .12)):
        for i in range(n):
            a = 2 * math.pi * i / n + r
            j = rng.uniform(-.1, .1)
            q.box(['c', 'w', 'p', 'y'][rng.choice(4, p=(.45, .25, .22, .08))], (math.cos(a) * (r + j), math.sin(a) * (r + j), rng.uniform(-.15, .15)), (math.cos(a), math.sin(a), 0), w, w, w)
    for k in range(5):
        q.quad('code', (0, 0, .2 + .5 * k), (1, 0, 0), (0, 1, 0), 3.2 - .3 * k, 3.2 - .3 * k, (.1 * k, 0, .1 * k + .25, .2))
    q.quad('w', (0, 0, 2.9), (1, 0, 0), (0, 1, 0), 2.2, 2.2)
    R = q.done(MT)
    C = []
    for i in range(46):
        q = mall.Quads()
        z = rng.uniform(.05, .17)
        q.box(['c', 'p', 'w', 'y'][i % 4], (0, 0, 0), (1, 0, 0), z, z, z)
        o = q.done(MT)[0]
        C.append((o, rng.uniform(1.15, 7.2) + .95, rng.uniform(.3, 1.6), rng.uniform(2, 15), rng.uniform(-400, 400), z))
    PZ = lambda c, n, sp, leg: B.pz(c, n, [('LeftUpLeg', (.28, -.60 * leg, -.75)), ('RightUpLeg', (-.34, -.45 * leg, -.82)), ('LeftLeg', (.05, .55 * leg, -.8)), ('RightLeg', (-.05, .6 * leg, -.8))] if leg else [('LeftArm', (.8, -.2, .6)), ('RightArm', (-.8, -.1, .5)), ('LeftUpLeg', (.35, -.5, -.7)), ('RightUpLeg', (-.3, .3, -.85))], sp[1], sp[0])

    def draw(f):
        u = (f - 9) / 9                                             # the fall: nine frames, on ones
        g = 1 - smooth((f - 24) / 12)                               # the hole closes again
        s_ = max(.02, smooth(f / 7) * g * (1 + .05 * math.sin(f * 2.1)))
        for o in R:
            o.matrix_world = Matrix.Translation(X) @ Matrix.Rotation(f * .09, 4, 'Z') @ Matrix.Diagonal((s_, s_, 1 if g > .02 else .01, 1))
            o.hide_render = s_ < .03
        for o, a, r, t0, sp, z in C:
            t = (f - t0) / 24
            fall = X.z - 1.5 * t - 9 * t * t
            o.hide_render = t < 0
            k = max(0, t - .68)
            o.matrix_world = Matrix.Translation((X.x + math.cos(a) * (r * .5 + 1.9 * t * r), X.y + math.sin(a) * (r * .5 + 1.9 * t * r), max(z, fall) if k == 0 else z + abs(math.sin(k * 9)) * .5 * math.exp(-5 * k))) @ Matrix.Rotation(math.radians(sp * min(t, 1.1)), 4, 'XYZ'[int(a * 9) % 3]) @ Matrix.Scale(0.02 if t < 0 else 1, 4)
        if u < 1:
            z = 5.3 * (1 - max(0, u) ** 1.7)
            P.act(PZ('hit', 12, ((-16, 0, 0), (-20, 0, 0)), 0), (-.7, -62.2, max(.0, z)) if u > -.1 else (0, 0, -60), 352, face='shock', pitch=-38 * (1 - max(0, u)) ** 1, roll=24 * (1 - max(0, u)))
        else:
            q_ = (f - 18) // 2 * 2
            b = math.exp(-q_ / 5) * math.cos(q_ / 2.2)
            w = smooth((q_ - 6) / 22)
            P.act(PZ('idle', 10, ((46 + 10 * b - 4 * w, 0, 0), (26 + 16 * b - 30 * w * (1 if q_ > 12 else .4), 0, 14 * math.sin(max(0, q_ - 12) / 5))), .9 - .8 * w + .2 * max(0, b)), (-.7, -62.2, 0), 352, face='hurt' if q_ < 10 else 'shock')
        k = .10 * math.exp(-max(0, f - 18) / 4) if f >= 18 else 0
        return dict(cam=((1.15 + k * math.sin(f * 5), -59.2, .55 + k * math.cos(f * 7)), (-.6, -62.2, lerp((2.9,), (1.02,), smooth((f - 10) / 9))[0]), 20, 7), focus=3)
    return draw, [o for o in O if not o.name.startswith(('mall_code', 'mall_w', 'mall_s'))]


@shot(132, 'mall')
def reveal():
    """He gets up from the landing; the camera rises behind his hat and the place opens up."""
    O, M = mall.build()
    P = Pepe('shock')
    L = crowd(STREET)
    clear(L, 132, lambda f: (-.7, -62.2))
    G.lights((222, 30), (20, 28), (120, 5))
    pz, cam = B.pz, [(0, (1.5, -64.6, .55)), (40, (1.3, -65.0, 1.0)), (132, (.9, -66.9, 1.9))]
    at = [(0, (-.5, -61.5, 1.0)), (36, (-.5, -58, 2.2)), (80, (-.6, -50, 4.9)), (132, (-.6, -50, 4.6))]

    def draw(f):
        q = f // 2 * 2
        u = smooth((q - 6) / 26)
        P.act(pz('idle', 10 + q * .5, B.IDLE, (30 - 46 * u + 2 * math.sin(q / 9), 0, 10 * math.sin(max(0, q - 40) / 26)), (42 * (1 - u), 0, 0)), (-.7, -62.2, 0), 8)
        step_crowd(L, f)
        return dict(cam=(path(cam, f), path(at, f), 20 - 3 * smooth(f / 90), -3 * smooth(f / 80)), focus=4)
    return draw, [o for o in O if not o.name.startswith(('mall_code', 'mall_w', 'mall_s'))]


@shot(120, 'mall')
def walk():
    """He walks up the promenade, mouth open, games passing on both sides. The camera backs away in front of him."""
    O, M = mall.build()
    P = Pepe('happy')
    S = [dict(uid='baton', h=1.55, clip='ualWalk_Loop', at=(2.35, -56.8, 0), to=180, go=1), dict(uid=AR + 'redhood', h=1.25, clip='walk', at=(-2.3, -56.2, 0), to=2, go=1), dict(uid='samurai', h=1.95, clip='ualWalk_Loop', at=(-1.45, -62.0, 0), to=0, go=1),
         dict(uid=AR + 'bunny', h=1.35, clip='wave', at=(3.3, -55.6, 0), to=330), dict(uid=AR + 'fox', h=1.2, clip='laugh', at=(2.5, -54.5, 0), to=100), dict(uid='soldier', h=1.85, clip='ualJog_Fwd_Loop', at=(1.2, -76, 0), to=0, go=1),
         dict(uid='soldier', h=1.85, clip='ualJog_Fwd_Loop', at=(1.2, -78, 0), to=0, go=1, t0=.3), dict(uid='cowboy', h=1.5, clip='preset:biped:idle', at=(-3.4, -57.6, 0), to=60, yaw=-90), dict(uid='o/chicken', h=.75, at=(-2.9, -58.4, 0), to=200), dict(uid='o/chicken', h=.6, at=(-2.65, -59.3, 0), to=100),
         dict(uid=AR + 'merchant', h=1.6, clip='walk', at=(.25, -60.5, 0), to=181, go=1)]
    L = crowd(S)
    G.lights((318, 24), (160, 26), (80, 5))
    V = 1.15
    clear(L, 120, lambda f: (-.35, -53 + V * f / 24))

    def draw(f):
        q = f // 2 * 2
        y = -53 + V * q / 24
        P.act(B.pz('walk', 1 + (q * 1.25) % 29, (), (-8 + 6 * math.sin(q / 14), 0, 26 * math.sin(q / 19)), (0, 0, 0)), (-.35, y, 0), 2, face='shock' if 30 < q < 74 else 'blink' if q in (28, 76, 104) else 'smile_o' if q < 28 else 'happy' if q > 98 else 'smile')
        step_crowd(L, f)
        yc = -53 + V * f / 24
        return dict(cam=((-1.5 + .3 * math.sin(f / 30), yc + 3.0, .95), (.15, yc - .6, 1.45), 24, 4), focus=3)
    return draw, [o for o in O if not o.name.startswith(('mall_code', 'mall_w', 'mall_s'))]


@shot(96, 'mall')
def flyby():
    """He hears wings, looks up: one of Arcadia's own sails over his head, cape out, chickens after it."""
    O, M = mall.build()
    P = Pepe('shock')
    K_ = [(0, (-13, -92, 15)), (26, (-7.5, -74, 9.5)), (48, (-1.9, -57, 4.3)), (60, (.1, -51.6, 2.75)), (74, (2.6, -45.5, 3.6)), (96, (6, -32, 9))]
    def fly(f):                                                    # out of the depths of the hall, over his hat, past the lens
        f = max(0, min(95.9, f))
        i = max(j for j in range(len(K_) - 1) if K_[j][0] <= f)
        P_ = [Vector(K_[max(0, min(len(K_) - 1, j))][1]) for j in (i - 1, i, i + 1, i + 2)]
        u = (f - K_[i][0]) / (K_[i + 1][0] - K_[i][0])
        return .5 * (2 * P_[1] + (P_[2] - P_[0]) * u + (2 * P_[0] - 5 * P_[1] + 4 * P_[2] - P_[3]) * u * u + (3 * P_[1] - P_[0] - 3 * P_[2] + P_[3]) * u ** 3)
    def way(k, lag, r=.0):
        def w(q):
            p, d = fly(q - lag), fly(q - lag + 1) - fly(q - lag - 1)
            o = Vector((math.sin(k * 2.1 + q * .11) * r, math.cos(k * 1.3 + q * .09) * r, math.sin(k + q * .2) * r * .5))
            return p + o, math.degrees(math.atan2(d.x, d.y)), (78 if k == 0 else 8 * math.sin(q + k)), 14 * math.sin(q * .1 + k)
        return w
    L = crowd([dict(uid=AR + 'redhood', h=1.7, clip='walk', way=way(0, 0), fps=8)] + [dict(uid='o/chicken', h=.8, way=way(i, 7 + 3.2 * i, 1.5)) for i in range(1, 6)] + [dict(uid=AR + 'feather', h=1.3, clip='salute', at=(2.6, -47.2, 0), to=200), dict(uid=AR + 'smith', h=1.4, clip='wave', at=(-2.9, -46.5, 0), to=150)])
    G.lights((330, 32), (170, 30), (80, 5))

    def draw(f):
        q = f // 2 * 2
        u, over = smooth((q - 20) / 12), smooth((q - 50) / 12)
        P.act(B.pz('idle', 10 + q * .5, B.IDLE, ((-24 - 16 * over) * u, 0, 10 * u * (1 - over) + 16 * over), (-7 * u, 0, 0)), (-.25, -52, 0), 0, face='shock' if q > 22 else 'happy')
        step_crowd(L, f)
        e = smooth(f / 95)
        return dict(cam=((.75 - .2 * e, -49.5 + .25 * e, .62), (-.38, -52.2, 1.72 + .28 * smooth((f - 16) / 40)), 20, -6 + 3 * e), focus=3)
    return draw, [o for o in O if not o.name.startswith(('mall_code', 'mall_w', 'mall_s'))]


def hole(y0=-20.0, x0=4.6, ring=False):
    """The wall beside the promenade with a ragged hole in it, and behind it all of Arcadia: meadow, village, great tree, sky."""
    rng = random.Random(6)
    MT = dict(lit=Q.mat('h_lit', '8a7cf0', 22), pink=Q.mat('h_pink', 'ff4fb4', 27), wall=Q.mat('h_wall', '5344b4', 22), wd=Q.mat('h_wd', '3a2c86', 22), edge=Q.mat('h_edge', '59ffd0', 27), sign=Q.mat('h_sign', idm=27, tex='ml_s0'), grass=Q.mat('h_grass', '7cc24a', 20), path=Q.mat('h_path', 'e0c68a', 20), stone=Q.mat('h_st', '9a94b8', 22), fl=Q.mat('h_fl', 'ffe07a', 27), fl2=Q.mat('h_fl2', 'ff8ab0', 27),
              sky=Q.mat('h_sky', idm=27, tex='ml_arcsky'), water=Q.mat('h_w', '9fe8ff', 27), hill=Q.mat('h_hill', '5aa06a', 24, grain=False), hill2=Q.mat('h_hill2', '8ac0a8', 24, grain=False))
    q = mall.Quads()
    X, Z = Vector((1, 0, 0)), Vector((0, 0, 1))
    c, s = .62, .62                                                # the wall is laid of cubes; the hole is where they fell out
    for i in range(-22, 23):
        for k in range(0, 19):
            y, z = i * c, k * s
            r = math.hypot(y / 4.1, (z - 2.5) / 3.6) + .10 * math.sin(i * 1.7 + k) + rng.uniform(-.05, .05)
            if r < 1 or (z < 2.5 and abs(y) < 3.5 + .3 * math.sin(k * 2)):
                continue
            j = rng.uniform(-.03, .10) + (.28 * max(0, 1.28 - r) * rng.random() if r < 1.3 else 0)
            q.box(('lit' if r < 1.22 else 'wall') if rng.random() < .72 else 'wd', (x0 + .55 - j, y0 + y, z), X, c * .97, 1.0, s * .97)
            if r > 1.5 and rng.random() < .05:
                q.box(rng.choice(['edge', 'pink']), (x0 - .0 - j, y0 + y, z + .2), X, c * .5, .1, s * .3)
            if r < 1.13:
                q.box('edge', (x0 + 1.25, y0 + y, z), X, c * .96, .5, s * .96)
    for _ in range(38):                                            # cubes that broke loose hang in the air round the hole
        a, r = rng.uniform(-.3, 3.5), rng.uniform(.95, 1.35)
        z = .12 + rng.choice([.12, .2, .32])
        q.box(rng.choice(['wall', 'wd', 'edge']), (x0 - rng.uniform(.1, 1.3), y0 + math.cos(a) * 4.1 * r, max(.02, 2.5 + math.sin(a) * 3.6 * r)), X, z, z, z)
    q.box('wd', (x0 - .15, y0, 7.35), X, 8.6, .5, 1.7)
    q.quad('sign', (x0 - .42, y0, 8.2), X.cross(Z), Z, 8.2, 1.28)
    # inside
    G_ = x0 + 1.0
    n = 46
    V, F = [], []
    hgt = lambda x, y: .02 + .9 * smooth((x - G_ - 7) / 26) * (1 + .6 * math.sin(y * .22 + 1)) + 1.6 * smooth((abs(y - y0) - 9) / 16)
    for i in range(n):
        for j in range(n):
            x, y = G_ + 46 * (i / (n - 1)) ** 1.4, y0 - 34 + 68 * j / (n - 1)
            V.append((x, y, hgt(x, y)))
    F = [(i * n + j, (i + 1) * n + j, (i + 1) * n + j + 1, i * n + j + 1) for i in range(n - 1) for j in range(n - 1)]
    Q.mesh('mall_meadow', V, F, [(0, 0)] * (4 * len(F)), MT['grass'], False)
    for i in range(34):                                            # the path winds up to the gate
        x = G_ + .5 + i * .8
        y = y0 + 1.6 * math.sin(i / 7)
        q.quad('path', (x, y, hgt(x, y) + .04), (0, 1, 0), (1, 0, 0), 2.0 + .25 * math.sin(i), .86)
    for i in range(420):
        x, y = G_ + rng.uniform(.3, 26), y0 + rng.uniform(-14, 14)
        if abs(y - y0 - 1.6 * math.sin((x - G_) / 5.6)) < 1.2:
            continue
        z = rng.uniform(.05, .11)
        q.box(rng.choice(['fl', 'fl2', 'fl', 'grass', 'grass']), (x, y, hgt(x, y)), X, z, z, rng.uniform(.12, .34))
    for cx, cy, r, h, m in ((60, -22, 26, 13, 'hill2'), (66, 16, 30, 16, 'hill2'), (50, 30, 18, 9, 'hill'), (48, -34, 18, 9, 'hill')):
        v = [(G_ + cx + math.cos(a) * r, y0 + cy + math.sin(a) * r, 0) for a in np.linspace(0, 6.283, 24, endpoint=False)] + [(G_ + cx + math.cos(a) * r * .55, y0 + cy + math.sin(a) * r * .55, h * .8) for a in np.linspace(0, 6.283, 24, endpoint=False)] + [(G_ + cx, y0 + cy, h)]
        f = [(i, (i + 1) % 24, 24 + (i + 1) % 24, 24 + i) for i in range(24)] + [(24 + i, 24 + (i + 1) % 24, 48) for i in range(24)]
        Q.mesh('mall_hill', v, f, [(0, 0)] * (4 * 24 + 3 * 24), MT[m], False)
    if ring:                                                       # inside Arcadia: one sky all the way round and high up, no edges anywhere
        n, r, lo, hi = 48, 112.0, -9.0, 104.0
        at = lambda i: (G_ + r * math.cos(2 * math.pi * i / n), y0 + r * math.sin(2 * math.pi * i / n))
        v = [(*at(i), z) for i in range(n) for z in (lo, hi)]
        f = [(2 * ((i + 1) % n), 2 * i, 2 * i + 1, 2 * ((i + 1) % n) + 1) for i in range(n)]
        u = [c for i in range(n) for c in (((i + 1) * 2 / n, 0), (i * 2 / n, 0), (i * 2 / n, .995), ((i + 1) * 2 / n, .995))]
        Q.mesh('mall_sky_ring', v, f, u, MT['sky'], False)
    else:
        q.quad('sky', (G_ + 95, y0, 26), X.cross(Z), Z, 230, 70)
        for k in (-1, 1):                                          # the same sky, mirrored, round both corners
            q.quad('sky', (G_ + 95 - 57.5, y0 + k * 115, 26), X, Z, 115, 70, (.5, 0, 0 if k > 0 else 1, 1))
    O = q.done(MT)
    P = []
    for uid, h, x, y, to, clip in (('house_tavern', 6.4, 10, 6.6, 120, 0), ('house_alchemist', 5.4, 13, -6.4, 60, 0), ('house_home_a', 4.2, 19, 8.4, 110, 0), ('prop_gate_arch', 8.4, 25, -.6, 90, 0), ('prop_great_tree', 17, 34, 11, 90, 0), ('prop_tower', 11, 31, -11, 90, 0), ('prop_board', 2.3, 3.6, 3.1, 120, 0), ('prop_guardian', 3.2, 6.5, -4.2, 80, 0)):
        g = Gu.Guest('o/' + uid, h=h, idm=22, smooth=3)
        g.place((G_ + x, y0 + y, hgt(G_ + x, y0 + y) - .08), to - 180 + 180)
        P.append(g)
    return O, P, hgt, G_, y0


@shot(132, 'arcadia')
def store():
    """He looks to his right: a hole in the wall, and through it the game itself, alive."""
    O, M = mall.build(cut=lambda c: c[0] > 5.4 and abs(c[1] + 20) < 75, gate=(-24.2, -15.8))
    H, props, hgt, gx, y0 = hole()
    for g in props:
        for o in g.meshes:
            G.proxy(o, 0, 0)
    P = Pepe('calm')
    on = lambda x, y: (gx + x, y0 + y, hgt(gx + x, y0 + y))
    L = crowd([dict(uid=AR + 'redhood', h=1.3, clip='wave', at=on(3.2, -1.3), to=275), dict(uid=AR + 'bunny', h=1.35, clip='talkstand', at=on(7.2, 2.6), to=200), dict(uid=AR + 'purple', h=1.35, clip='talkstand', at=on(7.9, 1.5), to=20), dict(uid=AR + 'fisher', h=1.3, clip='look', at=on(9.5, -3.4), to=270), dict(uid=AR + 'barley', h=1.3, clip='yawn', at=on(5.2, 4.4), to=250)])
    clear(L, 132)
    G.lights((246, 42), (70, 30), (160, 15))

    def draw(f):
        q = f // 2 * 2
        u, w = smooth((q - 4) / 16), smooth((q - 62) / 40)
        x = -.9 + 2.6 * w
        pose = B.pz('walk', 1 + ((q - 62) * 1.25) % 29 if 0 < w < 1 else 10, () if 0 < w < 1 else B.IDLE, (-4, 0, -34 * u * (1 - smooth((q - 40) / 16))), (0, 0, 0))
        P.act(pose, (x, y0 - .9, 0), 20 + 70 * smooth((q - 34) / 20), face='shock' if q > 12 else 'calm')
        step_crowd(L, f)
        e = smooth(f / 131)
        return dict(cam=((-4.2 + 2.9 * e, y0 - 3.9 + 2.3 * e, 1.25 + .4 * e), (6.5, y0 + .5 - .2 * e, 5.3 - 2.65 * e), 17 + 4 * e, -4 * (1 - e)), focus=5)
    return draw, [o for o in O + H if not o.name.startswith(('mall_code', 'mall_w', 'mall_s', 'mall_sky', 'mall_fl', 'mall_grass'))]


exec(compile(open(HERE + '/battle.py').read(), HERE + '/battle.py', 'exec'))                 # war1-4, fall
exec(compile(open(HERE + '/long.py').read(), HERE + '/long.py', 'exec'))                     # the long version
exec(compile(open(HERE + '/long2.py').read(), HERE + '/long2.py', 'exec'))                     # the long version
exec(compile(open(HERE + '/long3.py').read(), HERE + '/long3.py', 'exec'))                     # the long version
exec(compile(open(HERE + '/long4.py').read(), HERE + '/long4.py', 'exec'))                     # the long version
exec(compile(open(HERE + '/adv.py').read(), HERE + '/adv.py', 'exec'))                       # the adventure
exec(compile(open(HERE + '/adv2.py').read(), HERE + '/adv2.py', 'exec'))                     # its second half
exec(compile(open(HERE + '/arcadia.py').read(), HERE + '/arcadia.py', 'exec'))               # Arcadia again, on the motion layer (motion.py)
exec(compile(open(HERE + '/factory.py').read(), HERE + '/factory.py', 'exec'))               # Baton Factory, the same way
exec(compile(open(HERE + '/desert.py').read(), HERE + '/desert.py', 'exec'))               # the desert
exec(compile(open(HERE + '/ending.py').read(), HERE + '/ending.py', 'exec'))               # the gate at the end: he sits down, they all come
exec(compile(open(HERE + '/party.py').read(), HERE + '/party.py', 'exec'))                 # peace signs, waves, the giant's fork
exec(compile(open(HERE + '/games2.py').read(), HERE + '/games2.py', 'exec'))               # race, dashes, War City
for _n in ('tricks', 'games3', 'games4', 'games5', 'games6', 'games7', 'games8', 'games9', 'gate'):                       # tower and blades, temple and arena, the hall
    if os.path.exists(f'{HERE}/{_n}.py'):
        exec(compile(open(f'{HERE}/{_n}.py').read(), f'{HERE}/{_n}.py', 'exec'))


def tidy(f):
    """After the camera is set: a loose piece (burst, light) never fills the lens and never sits on a face. Returns how much it had to do."""
    cam, did = bpy.context.scene.camera, 0.0
    bpy.context.view_layer.update()
    C, w = cam.matrix_world.translation.copy(), 36 / cam.data.lens
    F = []
    for a in Mo.Act.ALL:
        if f in getattr(a, 'J', {}):
            h, n = a.joint('Head', f), a.joint('Neck', f)
            u = (h - n).normalized()
            r = .30 if a.R.pepe else .16
            F.append((h + u * r * .6, r))
    for o, big in [(o, None) for o in Wd.LOOSE] + Wd.FIRE_:
        if o.hide_render:
            continue
        M = o.matrix_world
        p, z = M.translation.copy(), big or M.col[0].xyz.length
        v = p - C
        d = v.length
        k = 1 if big else min(1, 0.03 * w * d / max(z, 1e-6))
        for q, r in F:
            e = q - C
            if d < e.length and v.dot(e) > 0:
                lat = (v * (e.length / d) - e).length - z * .5 * e.length / d
                k = min(k, max(.001, smooth((lat - r * .55) / (r * .6))))
        if k < 1:
            o.matrix_world = M @ Matrix.Scale(k, 4)
            did = max(did, (1 - k) * z / (w * d))
    return did


def main():
    av = sys.argv[sys.argv.index('--') + 1:]
    name, out, i, n = av[0], av[1], int(av[2]), int(av[3])
    step, H = int(av[4]) if len(av) > 4 else 1, int(av[5]) if len(av) > 5 else 1006
    only = [int(x) for x in av[6].split(',')] if len(av) > 6 else None
    res = (round(H * 2400 / 1006 / 2) * 2, H)
    os.makedirs(out, exist_ok=True)
    fn, N, look = SHOTS[name]
    G.scene(res)
    import time
    t0 = time.time()
    draw, sets = fn()
    print('BUILD', round(time.time() - t0, 1), flush=True)
    if os.environ.get('STEPS'):                                      # only the footfalls were wanted
        return
    import faulthandler
    faulthandler.enable()
    gp = G.pencil(crease=110, sets=sets)
    for f in (only or list(range(0, N, step)))[i::n]:
        p = f'{out}/{f:04d}'
        if os.path.exists(p + '.jpg') or os.path.exists(p + '.done'):
            continue
        t0 = time.time()
        G.PEN.hide_viewport = True
        d = draw(f)
        t1 = time.time()
        G.look(*d['cam'])
        t_ = tidy(f)
        if os.environ.get('TIDY'):                                  # only which pictures had something in the way, and how big it was (share of the picture's width)
            if t_ > .004:
                print('TIDY', name, f, round(t_, 3), flush=True)
            continue
        if os.environ.get('PROBE'):                                 # PROBE=x,y (0..1 from the top left): what is at that place in the picture
            bpy.context.view_layer.update()
            c, (u, v) = bpy.context.scene.camera, map(float, os.environ['PROBE'].split(','))
            tr = c.data.view_frame(scene=bpy.context.scene)
            a_, b_ = min(q.x for q in tr), max(q.x for q in tr)
            e_, g_ = min(q.y for q in tr), max(q.y for q in tr)
            r_ = (c.matrix_world.to_3x3() @ Vector((a_ + (b_ - a_) * u, g_ + (e_ - g_) * v, tr[0].z))).normalized()
            o_ = c.matrix_world.translation.copy()
            for _ in range(5):
                h_ = bpy.context.scene.ray_cast(bpy.context.evaluated_depsgraph_get(), o_, r_)
                if not h_[0]:
                    break
                print('PROBE', h_[4].name, 'hidden' if h_[4].hide_render else '', tuple(round(x, 2) for x in h_[1]), [m.name for m in h_[4].data.materials][:3], flush=True)
                o_ = h_[1] + r_ * .02
            return
        k = d.setdefault('look', {})
        if look != 'net' and name != 'fall':                         # ONE finish for the whole painted world (the user, 2027-01-01): no smear, wash or flip on one shot and not on the next
            for q_ in ('zoom', 'held', 'chroma', 'duo', 'invert', 'rays'):
                k.pop(q_, None)
        if 'aim' in k:                                             # where a world point lands in the picture (0..1)
            from bpy_extras.object_utils import world_to_camera_view as wv
            bpy.context.view_layer.update()
            q = wv(bpy.context.scene, bpy.context.scene.camera, Vector(k.pop('aim')))
            k['at'] = (min(1.2, max(-.2, q.x)), min(1.2, max(-.2, 1 - q.y)))
        if k.get('echo') and 'way' in k['echo']:                     # (where he is, where he was): the ghosts lie on the path he really took across the picture
            from bpy_extras.object_utils import world_to_camera_view as wv
            bpy.context.view_layer.update()
            a_, b_ = (wv(bpy.context.scene, bpy.context.scene.camera, Vector(q)) for q in k['echo'].pop('way'))
            k['echo']['v'] = ((b_.x - a_.x) * res[0] / res[1], a_.y - b_.y)
        for q_ in ([k['style']] if isinstance(k.get('style'), dict) else k.get('style') or []):
            if 'aim' in q_:                                          # a style opens where its cause is: a point of the world
                from bpy_extras.object_utils import world_to_camera_view as wv
                bpy.context.view_layer.update()
                a_ = wv(bpy.context.scene, bpy.context.scene.camera, Vector(q_.pop('aim')))
                q_['at'] = (min(1.2, max(-.2, a_.x)), min(1.2, max(-.2, 1 - a_.y)))
        if k.get('marks'):                                          # world points that get an effect painted on them: (x, y, pixels a metre / height)
            from bpy_extras.object_utils import world_to_camera_view as wv
            bpy.context.view_layer.update()
            c, o = bpy.context.scene.camera, []
            for w, m in k['marks']:
                q = wv(bpy.context.scene, c, Vector(w))
                if q.z > .2:
                    o.append(dict(m, x=q.x, y=1 - q.y, s=c.data.lens / 36 * res[0] / q.z / res[1]))
            k['marks'] = o
        G.shoot(p, gp, res, dict(look=look, lookx=d.get('look', {}), focus=d.get('focus', 0), matte=d.get('matte'), f=f))
        open(p + '.done', 'w').close()
        print('FRAME', f, 'pose', round(t1 - t0, 1), 'shoot', round(time.time() - t1, 1), flush=True)


main()
