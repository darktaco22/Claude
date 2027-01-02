# A Hundred Blades with real sword fighting (the user, 2027-01-01: "during the ninja fight we could show more actual fighting between the ninjas"). The choreography is blades.py and has passed ../memetrix3/review.py.
# Read by film.py after games7.
import blades as Bl
hz = lambda x, y: .6 * math.sin(x / 9) * math.sin(y / 11) * min(1, abs(y - 2) / 14)


def kat(name, glow='f4f8ff'):
    """A katana in the film's paint: the blade a line of light, a little stouter than life so that it reads."""
    o = Bl.katana(name)
    o.data.transform(Matrix.Diagonal((1.7, 1, 1.7, 1)))
    for i, m_ in enumerate(o.data.materials):
        n = m_.name
        o.data.materials[i] = Wd.m('kt_st' + glow, glow, 27) if 'Steel' in n else Wd.m('kt_go', 'ffc83a', 27) if 'Fittings' in n or 'Tsuba' in n else Wd.m('kt_wr', '2a1a34', 27)
    if not o.data.attributes.get('sn'):
        o.data.attributes.new('sn', 'FLOAT_VECTOR', 'POINT')
    return o


SD = Vector((.30, .84, -.45)).normalized()                            # how the scabbard sits in his belt, seen from him


def saya(a):
    """The scabbard at his left hip."""
    o = serpent.put('saya', serpent.boxes('saya', [('k', (0, .47, 0), (.055, .96, .075), None), ('g', (0, .0, 0), (.07, .05, .09), None), ('r', (0, .13, 0), (.075, .07, .10), None)], dict(k=Wd.m('sy_k', '3a1420', 20), g=Wd.m('sy_g', 'ffc83a', 27), r=Wd.m('sy_r', 'd8261c', 20))))

    def go(f):
        R = a.world(f).to_3x3()
        o.matrix_world = Matrix.Translation(mouth(a, f)) @ (R @ SD).to_track_quat('Y', 'Z').to_matrix().to_4x4()
    return go


def mouth(a, f):
    return a.joint('Hips', f) + a.world(f).to_3x3() @ Vector((.23, -.20, .06))


class Swish:
    """The path of a fast blade as one crescent: only while it is fast, thick at the blade and nothing at the tail."""

    def __init__(s, S, col='ffffff', n=7, tail=2.3, fast=.34, wide=.26):
        s.S, s.n, s.tail, s.fast, s.wide = S, n, tail, fast, wide
        me = bpy.data.meshes.new('swish')
        me.from_pydata([(0, 0, 0)] * (2 * n + 2), [], [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(n)])
        me.attributes.new('sn', 'FLOAT_VECTOR', 'POINT')
        me.materials.append(Wd.m('sw_' + col, col, 27))
        s.o = serpent.put('swish', me, False)

    def at(s, f):
        a = int(math.floor(f))
        (p, d), (q, e) = s.S.sword(a), s.S.sword(a + 1)
        u = f - a
        return p.lerp(q, u), d.slerp(e, u)

    def go(s, f):
        (p, d), (q, e) = s.at(f), s.at(f - 1)
        v = ((p + d * .9) - (q + e * .9)).length
        k = smooth((v - s.fast) / .25)
        s.o.hide_render = k < .05
        if k < .05:
            return
        L = []
        for i in range(s.n + 1):
            u = i / s.n
            p, d = s.at(f - s.tail * k * u)
            w = (1 - u) ** .8
            L += [p + d * ((.90 - s.wide * w * k)), p + d * .90]
        s.o.data.vertices.foreach_set('co', np.array([x[:] for x in L]).ravel())
        s.o.data.update()


def ninja(i, path, to, n, strokes, gait=None, dip=.14, stop=None, look=None, ph=None, idm=None, again=None):
    """One of the hundred: hooded, a katana in both hands, never still."""
    g = actor('v_spearman', 1.9, idm or 8 + i % 4)
    x, y = path(n)
    ph = .37 * i if ph is None else ph
    idle = Mo.clip('Sword_Idle', 1.0 + .07 * (i % 4), t0=ph, loop=True)
    plays = (lambda a: [(-14, idle, 6)]) if not gait else (lambda a: [(-14, a.gait(gait, ph), 6)] + ([(stop, idle, 6)] if stop else []) + ([(again, a.gait(gait, ph), 5)] if again else []))
    sway = lambda f: 4 * math.sin(f * .16 + i * 1.9)
    D = dict(path=path, to=to, strokes=strokes, meet={}, reach=.96, floor=hz(x, y) - .036, dip=lambda f: dip + .05 * math.sin(f * .21 + i), plays=plays, mods=[('Spine', lambda f: (8, 0, sway(f)))])
    if look:
        D['look'] = dict(at=look, w=lambda f: .7)
    return Bl.Sword(g, kat(f'n{i}'), D, n, seed=i).bake()


def brandish(i, n, a='guard', b='high', T=26):
    """They keep showing their blades, each in his own time."""
    K, t, k = [], -20 - (7 * i) % T, 0
    while t < n + 30:
        K += [(t, (a, b)[k % 2]), (t + T * .55, (a, b)[k % 2])]
        t, k = t + T + (i * 5) % 9, k + 1
    return K


def holds(H):
    """Film frame -> frame of the choreography: the picture stands for a moment on a hit."""
    def tm(f):
        n = 0
        for _ in range(int(f)):
            H_ = tm.left
            if H_.get(n, 0) > 0:
                H_[n] -= 1
            else:
                n += 1
        return n

    def go(f):
        tm.left = dict(H)
        return tm(f)
    return go


PET = ('ff3a24', 'ffb0a0', 'ffe8e0')
SPARK = [('ffe27a', 1), ('ffffff', 1), ('ff8a2e', 1)]


@shot(111, 'ink')
def sam4():
    """The captain of the hundred comes out of the line. Three clashes, blade against blade; they lock, face to face, until the old man throws him back; the captain leaps with the sun behind him, his sword
    goes into the ground, and the old man is already past him. One breath. Then there are only petals."""
    O, go = Wd.blades()
    ga, gb = actor('samurai', 1.95, 5), actor('kagehira', 2.0, 9)
    A_, B_ = Bl.duel(ga, gb, kat('a'), kat('b', 'ffd0c0'))
    G.lights((215, 30), (345, 30), (120, 14))
    tm = holds({11: 1, 22: 1, 28: 1, 74: 1, 78: 2})
    R_ = [ninja(i, (lambda f, x=x, y=y: (x + .10 * math.sin(f * .06 + i), y)), (lambda f, x=x, y=y: math.degrees(math.atan2(-x, -y))), 111, brandish(i, 111), look=lambda f: Vector((Bl.MID(f), 0, 1.3))) for i, (x, y) in enumerate(((-6.4, 6.6), (-4.2, 8.0), (-1.6, 8.8), (1.7, 8.9), (4.5, 8.1), (6.8, 6.7)))]
    Sa = saya(A_.a)
    Sw = [Swish(A_, 'ffffff'), Swish(B_, 'ff8a6a')]
    Sp = {c: Wd.Burst(26, SPARK, seed=c, size=(.02, .07), floor=0, up=.9, grav=7, name=f'sk{c}') for c in Bl.CLASH}
    Lk = Wd.Burst(20, SPARK, seed=77, size=(.015, .05), floor=0, up=.8, grav=7, name='lk')
    Ea = Wd.Burst(60, [('5a2a2a', 0), ('8a4a3a', 0), ('ff6a4a', 1)], seed=9, size=(.05, .20), floor=0, up=1.2, grav=8, name='ea')
    Pt = petals(280, 5, PET)
    HP = {c: Bl.gap(A_, B_, c)[1] for c in Bl.CLASH}
    kb = B_.k
    hk, dk = B_.sword(Bl.GONE)
    cam = [(0, (1.5, -5.4, .42)), (10, (.7, -4.2, .62)), (22, (-1.0, -3.7, 1.0)), (34, (-.75, -3.1, 1.30)), (44, (.25, -2.45, 1.38)), (54, (.65, -3.3, 1.05)), (66, (.9, -4.4, .40)), (76, (-.2, -4.5, .50)), (88, (-2.0, -4.0, .80)), (106, (-2.9, -3.5, 1.05))]
    at = [(0, (0, 0, 1.5)), (10, (0, 0, 1.35)), (34, (0, 0, 1.30)), (44, (.02, 0, 1.42)), (54, (-.4, 0, 1.25)), (64, (-.7, 0, 1.75)), (70, (-.35, 0, 1.75)), (76, (-.3, -.2, 1.10)), (90, (-1.1, -.3, 1.05)), (106, (-1.2, -.3, 1.15))]

    def draw(f):
        n = tm(f)
        go(f)
        A_.show(n), B_.show(n), Sa(n)
        gone = n - Bl.GONE
        for o in gb.meshes:
            o.hide_render = gone >= 1
        if gone >= 1:                                                # only his sword is left, standing in the ground
            a = 9 * math.exp(-gone / 5) * math.sin(gone * 1.3)
            kb.matrix_world = Matrix.Translation(hk + dk * .38) @ Matrix.Rotation(math.radians(a), 4, 'X') @ Matrix.Translation(-dk * .38) @ (dk.to_track_quat('Y', 'Z').to_matrix().to_4x4()) @ Matrix.Scale(Bl.K_, 4)
        Pt([(Bl.BX(90) + .18 * math.cos(i), .18 * math.sin(i), 1.5, Bl.GONE + (i % 3)) for i in range(7)], n)
        for s in Sw:
            s.go(n)
        for r in R_:
            r.show(f)
        for c, b in Sp.items():
            b.go(HP[c], n - c, v=5.5, drag=1.5, life=16)
        q = n - Bl.BIND[0]
        lp = Bl.gap(A_, B_, n)[1] if 0 <= q <= 13 else Vector((0, 0, 1.4))
        Lk.go(lp, q % 5 if 0 <= q <= 13 else -1, v=3.2, drag=1.5, life=8)
        Ea.go((Bl.BX(74) + .95, 0, .05), n - Bl.LAND, v=6, drag=1.6, life=30)
        kick = sum(math.exp(-(n - c) / 2.5) for c in Bl.CLASH + (Bl.LAND,) if n >= c)
        m = [(HP[c], dict(age=n - c, col='ffe2b0', r=.34)) for c in Bl.CLASH if 0 <= n - c < 5]
        cut = n - Bl.CUT
        return dict(cam=(path(cam, n) + shake(f, .006 + .045 * kick + (.012 if 0 <= q <= 13 else 0)), path(at, n), 23 + 5 * smooth((n - 36) / 8) * (1 - smooth((n - 50) / 8)), -5 + 9 * smooth(n / 44) - 8 * smooth((n - 58) / 20)),
                    look=dict(marks=m, white=.35 * math.exp(-max(0, cut) / 1.2) if cut >= 0 else 0), focus=4)
    return draw, O


@shot(111, 'ink')
def sam5():
    """Two go for Pepe. He holds the first sword off, ducks under the next cut, hops and bonks him; the second comes from behind: a backflip right over him, bonk. Then his back meets somebody's back. The old
    man. They are not enemies. They are all round."""
    O, go = Wd.blades()
    P, Ba, Li, C = Pepe('grit', grip=True), Baton(), Lights(6), Chick(.30)
    g1, g2 = actor('v_spearman', 1.9, 8), actor('v_spearman', 1.9, 10)
    S, U, V = Bl.scuffle(P, g1, g2, lambda H, d: Ba.at(H + d * .28, d), kat('1'), kat('2'))
    a = S.a
    G.lights((215, 30), (345, 30), (120, 14))
    tm = holds({10: 1, 27: 2, 56: 2})
    BX_ = Mo.keys((-20, -7.0), (54, -6.4), (70, -2.35), (72, -2.24), (97, -2.24), (106, -2.75))      # back to back; and then they go
    old = Bl.Sword(actor('samurai', 1.95, 5), kat('s'), dict(path=lambda f: (BX_(f), .02), to=lambda f: 270 + 14 * math.sin(max(0, f - 74) * .25) * (f > 74), strokes=[(-20, 'lowR'), (60, 'lowR'), (70, 'right'), (76, 'guard'), (88, 'guard'), (96, 'right'), (100, 'right'), (106, 'flatL')], meet={},
                       dip=lambda f: .26, plays=lambda q: [(-14, q.gait('Jog_Fwd_Loop', 0, -1), 6), (70, Mo.clip('Sword_Idle', 1, loop=True), 5)], spine=[(-20, 6, 0, 0), (66, 6, 0, 0), (72, -4, 0, 0), (84, 8, 0, 0), (97, 12, 0, 24), (106, 16, 0, -10)]), Bl.N2, 4).bake()
    print(old.a.report('sam5 samurai'), flush=True)
    Sa = saya(old.a)
    ring = ((3.0, 2.6), (1.0, 4.4), (-1.9, 4.9), (-4.9, 4.0), (-6.1, 1.6), (4.6, .6))
    R_ = []
    for i, (x, y) in enumerate(ring):
        d = Vector((x + 1.8, y, 0)).normalized()
        w = Mo.keys((-20, 5.2), (38 + 2 * i, 4.6), (74 + i, 0), (90 + i, 0), (106, -1.1))
        R_.append(ninja(i, (lambda f, x=x, y=y, d=d, w=w: (x + d.x * w(f), y + d.y * w(f))), (lambda f, d=d: math.degrees(math.atan2(-d.x, -d.y))), Bl.N2, [(-20, 'high'), (62 + i, 'high'), (74 + i, 'guard'), (88 + i, 'guard'), (97 + i % 4, 'high'), (110, 'high')], gait='Jog_Fwd_Loop', stop=70 + i, again=90 + i, look=lambda f: Vector((-1.8, 0, 1.3))))
    Sw = [Swish(S, 'f2fff6', fast=.24, wide=.13, tail=1.7), Swish(U, 'ff8a6a'), Swish(V, 'ff8a6a')]
    Sp = Wd.Burst(26, SPARK, seed=3, size=(.02, .07), floor=0, up=.9, grav=7, name='sk')
    Bo = [Wd.Burst(40, [('3dff7a', 1), ('ffffff', 1), ('ffe27a', 1)], seed=5 + i, size=(.03, .12), floor=0, up=.9, grav=5, name=f'bo{i}') for i in (0, 1)]
    P1, P2 = petals(130, 5, PET), petals(130, 9, PET)
    hp = [S.sword(t)[0] + S.sword(t)[1] * .62 for t in (Bl.BLOCK, Bl.BONK, Bl.WHACK)]
    g_ = lambda s, t: s.a.joint('Hips', t)
    cam = [(0, (.3, -4.3, .95)), (12, (.5, -3.7, 1.15)), (26, (1.0, -3.5, .95)), (36, (-.2, -4.3, .55)), (46, (-1.2, -4.8, .55)), (58, (-1.3, -4.0, .95)), (72, (-1.8, -4.1, 1.05)), (84, (-1.75, -3.6, 1.25)), (96, (-1.75, -3.45, 1.05)), (106, (-1.8, -4.3, .75))]
    at = [(0, (.6, 0, 1.10)), (12, (.5, 0, 1.15)), (26, (.5, 0, 1.15)), (36, (-.3, 0, 1.35)), (43, (-.8, 0, 1.85)), (50, (-1.1, 0, 1.25)), (60, (-1.1, 0, 1.15)), (72, (-1.75, 0, 1.15)), (84, (-1.8, 0, 1.12))]

    def draw(f):
        n = tm(f)
        go(f)
        Mo.grip(P, 'Right', 1.0), Mo.grip(P, 'Left', .4)
        S.show(n, 'grit' if n < 22 else 'shout' if n < 31 else 'shock' if n < 38 else 'shout' if n < 60 else 'side' if n < 77 else 'grit' if n < 82 else 'side' if n < 91 else 'grit' if n < 98 else 'shout')
        for s, t, g, k_ in ((U, Bl.BONK + 7, g1, P1), (V, Bl.WHACK + 11, g2, P2)):
            s.show(n)
            for o in g.meshes + [s.k]:
                o.hide_render = n > t
            q = g_(s, t)
            k_([(q.x + .2 * math.cos(i), q.y + .2 * math.sin(i), 1.3, t + 1) for i in range(5)], n)
        old.show(n), Sa(n)
        for r in R_:
            r.show(n)
        for s, t in zip(Sw, (99, Bl.BONK + 6, Bl.WHACK)):
            s.go(n)
            if n > t:
                s.o.hide_render = True
        Sp.go(hp[0], n - Bl.BLOCK, v=5.5, drag=1.5, life=16)
        for b, p, t in zip(Bo, hp[1:], (Bl.BONK, Bl.WHACK)):
            b.go(p, n - t, v=6.5, drag=2, life=20)
        Li.go(a.joint('Hips', n) - Vector((0, 0, .62)), f, 6)
        perch(C, a, n, 0, .10 * (21 < n < 29) + .05 * abs(math.sin(f * .5)))
        kick = sum(math.exp(-(n - c) / 2.5) for c in (Bl.BLOCK, Bl.BONK, Bl.WHACK) if n >= c)
        m = [(p, dict(age=n - c, col='ffe2b0' if c == Bl.BLOCK else '8cff8a', r=.36)) for p, c in zip(hp, (Bl.BLOCK, Bl.BONK, Bl.WHACK)) if 0 <= n - c < 5]
        return dict(cam=(path(cam, n) + shake(f, .006 + .045 * kick), path(at, n), 23 + 2 * smooth((n - 66) / 14), 4 - 8 * smooth(n / 40) + 7 * smooth((n - 52) / 30) - 6 * smooth((n - 94) / 12)), look=dict(marks=m), focus=4)
    return draw, O


@shot(67, 'ink')
def sam1():
    """A red sun. One swordsman in the grass, and a hundred of the hooded ones coming out of the mist with their swords up. Pepe comes running, stops beside him, and both look at each other. Then at them."""
    O, go = Wd.blades()
    P, Ba, Li, C = Pepe('shock', grip=True), Baton(), Lights(6), Chick(.30)
    N = 67
    g = random.Random(5)
    SP = []
    for i, (x, y) in enumerate([(x + g.uniform(-.6, .6), y + g.uniform(-.8, .8)) for y in (15, 19) for x in range(-9, 13, 3)][:14]):
        v = .060 + .012 * (i % 3)
        SP.append(ninja(i, (lambda f, x=x, y=y, v=v: (x + .15 * math.sin(f * .05 + i), y - v * f)), lambda f: 180, N, brandish(i, N), gait='Walk_Loop', idm=8 + i % 4))
    G.lights((20, 20), (350, 26), (200, 12))
    Y = Mo.onward((-14, -5.6), (0, -2.9), (18, .35), (26, 1.20), (31, 1.35), (67, 1.35))
    y_ = lambda f: Y(f) if f < 31 else 1.35
    a = Mo.Act(Mo.Rig(P), N)
    a.path, a.to = (lambda f: (-.95, y_(f))), Mo.keys((0, 4), (28, 4), (34, 10), (67, 10))
    a.play(-14, a.gait('Sprint_Loop')), a.play(21, a.gait('Jog_Fwd_Loop'), 5), a.play(29, Mo.clip('Sword_Idle', 1, loop=True), 6)
    a.dip = lambda f: .16 * max(0, 1 - abs(f - 30) / 6) + .05 * E_((f - 32) / 8) + .04 * math.sin(f * .3) * E_((f - 34) / 6)
    a.mods += [('Spine', lambda f: (14 * (1 - E_((f - 20) / 8)) - 10 * max(0, 1 - abs(f - 28) / 6), 0, 0))]
    a.reach += [dict(side='Right', at=local(a, -.40, -.26, .88), w=lambda f: E_((f - 24) / 8)), dict(side='Left', at=local(a, .36, -.34, .84), w=lambda f: E_((f - 28) / 8) * .8)]
    SX = (1.15, 1.6)
    b = Mo.Act(Mo.Rig(actor('samurai', 1.95, 5)), N, seed=3)
    b.path, b.to = (lambda f: SX), lambda f: 4 - 6 * math.sin(max(0, f - 10) * .05)
    b.play(-14, Mo.clip('Sword_Idle', .8, loop=True))
    b.curl = dict(Left=40, Right=25)
    b.look = dict(at=lambda f: Vector((1, 16, 1.5)).lerp(Vector((-.95, 1.35, 1.2)), E_((f - 32) / 8) * (1 - E_((f - 54) / 7))), w=lambda f: .95)
    b.mods.append(('Head', lambda f: (9 * max(0, math.sin((f - 43) / 9 * math.pi)) * (43 < f < 52), 0, 0)))      # he nods, once
    b.reach.append(dict(side='Left', at=lambda f: b.world(f) @ Vector((.27, -.24, 1.03)), w=lambda f: 1.0))      # his hand rests on the scabbard
    b.bake()
    Sa = saya(b)
    kb = kat('s')
    a.look = dict(at=lambda f: Vector((0, 16, 1.5)).lerp(b.joint('Head', f), E_((f - 35) / 7) * (1 - E_((f - 56) / 6))), w=lambda f: .9)
    a.bake()
    print(a.report('sam1 pepe')), print(b.report('sam1 samurai'), flush=True)
    Du = Puffs(a, cols=[('5a2a2a', 0), ('ff6a4a', 1)], n=8, size=(.03, .07), name='dg', big=(29,))

    def draw(f):
        go(f)
        Mo.grip(P, 'Right', 1.0), Mo.grip(P, 'Left', .6)
        a.show(f, 'grit' if f < 32 else 'shock' if f < 46 else 'smile' if f < 56 else 'grit')
        b.show(f), Sa(f)
        sheathed(kb, b, f)
        for s in SP:
            s.show(f)
        d = (a.world(f).to_3x3() @ Vector((-.25, -.45, .85))).normalized()
        Ba.at(a.hand('Right', f) + d * .18, d)
        Li.go(a.joint('Hips', f) - Vector((0, 0, .62)), f, 6)
        perch(C, a, f, 60 * E_((f - 36) / 5) * (1 - E_((f - 56) / 5)))
        Du.go(f)
        e = smooth(f / 66)
        return dict(cam=((.05 + .4 * e, -5.0 + 1.5 * e, .42 + .3 * e), (.35, 20, 5.2 - 1.9 * e), 19 + 2 * e, 3 - 5 * e), look={}, focus=5)
    return draw, O


def sheathed(k, a, f, out=0.0):
    d = a.world(f).to_3x3() @ SD
    k.matrix_world = Matrix.Translation(mouth(a, f) - d * out) @ d.to_track_quat('Y', 'Z').to_matrix().to_4x4() @ Matrix.Scale(Bl.K_, 4) @ Matrix.Translation((0, .02, 0))


@shot(38, 'ink')
def sam2():
    """Close: he breathes out, the thumb pushes, and the steel comes out, one long white line."""
    O, go = Wd.blades()
    N, OUT = 38, 15
    k = kat('s')
    dr = Mo.keys((0, 0), (8, .03), (OUT, .05), (OUT + 5, .62), (OUT + 7, .9), (38, .9))      # how far it is drawn
    w = lambda f: E_((f - OUT - 4) / 4)
    Bl.ST.update(hip=((.20, -.40, 1.10), (-.30, -.84, .45)), cutR=((-.46, -.34, 1.22), (-.86, -.40, .30)), front=((-.12, -.46, 1.20), (-.05, -.62, .78)))
    D = dict(path=lambda f: (0, 1.6), to=Mo.keys((0, 196), (OUT, 200), (26, 176), (38, 180)), strokes=[(-20, 'hip'), (OUT + 4, 'hip'), (OUT + 9, 'cutR'), (29, 'cutR'), (35, 'front'), (38, 'front')], meet={}, two=False,
             dip=lambda f: .05 * E_(f / 8) + .16 * E_((f - 8) / 8) + .06 * E_((f - 18) / 5), plays=lambda q: [(-14, Mo.clip('Sword_Idle', .7, loop=True), 6)],
             mods=[('Spine', lambda f: (-4 * E_(f / 6) + 15 * E_((f - 6) / 9), 0, 20 * E_((f - 6) / 8) * (1 - E_((f - OUT - 2) / 5)) - 20 * E_((f - OUT - 2) / 5) * (1 - E_((f - 28) / 6))))],
             look=dict(at=lambda f: Vector((-.5, -2.0, 1.45)), w=lambda f: E_((f - 4) / 7)), w=lambda f: w(f) if f > OUT + 3 else 0.0)
    S = Bl.Sword(actor('samurai', 1.95, 5), None, D, N, 3)
    b = S.a
    grip_ = lambda f: mouth(b, f) + b.world(f).to_3x3() @ (-SD * (dr(f) + .12))
    b.reach.insert(0, dict(side='Right', at=lambda f: GP(f), w=lambda f: E_((f - 1) / 7) * (1 - w(f))))
    b.reach.append(dict(side='Left', at=lambda f: b.world(f) @ Vector((.26, -.24, 1.0 - .10 * E_((f - 8) / 8))), w=lambda f: 1 - E_((f - 27) / 6)))
    b.reach.append(dict(side='Left', at=lambda f: S.hilt(f) - S.want(f) * .20, w=lambda f: E_((f - 27) / 6)))
    hip = lambda f: b.world(f) @ Vector((0, 0, b.R.hipz - b.dip(f) * b.R.leg))
    GP = lambda f: hip(f) + b.world(f).to_3x3() @ (Vector((.23, -.20, .06)) - SD * (min(dr(f), .5) + .12))
    b.bake()
    Sa = saya(b)
    print(b.report('sam2 samurai'), flush=True)
    G.lights((222, 24), (15, 30), (110, 10))
    Sw = Swish(S, 'ffffff', fast=.2)
    Sp = Wd.Burst(40, [('ffffff', 1), ('ffd8b0', 1)], seed=4, size=(.01, .04), floor=None, up=.5, grav=2)

    def draw(f):
        go(f)
        b.show(f), Sa(f)
        u = smooth((f - OUT - 3) / 4)
        if u <= 0:
            sheathed(k, b, f, dr(f))
        else:
            H, d, M = S.frame(f)
            d0 = b.world(f).to_3x3() @ SD
            q = d0.to_track_quat('Y', 'Z').slerp(M.to_quaternion(), u)
            k.matrix_world = Matrix.Translation(H) @ q.to_matrix().to_4x4() @ Matrix.Scale(Bl.K_, 4) @ Matrix.Translation((0, .12, 0))
        Sw.go(f)
        if f < OUT + 7:
            Sw.o.hide_render = True
        e = smooth(f / 37)
        Sp.go(mouth(b, OUT + 2), f - OUT - 1, v=3.2, drag=3, life=14)
        x = smooth((f - OUT) / 9)
        return dict(cam=(Vector((-1.05 + .55 * e, -.75 - .55 * x, 1.05 + .2 * e)) + shake(f, .02 * math.exp(-max(0, f - OUT - 2) / 4) * (f > OUT + 1)), (.12 * (1 - x), 1.7, 1.12 + .18 * x), 29 - 5 * x, -5 + 6 * e), look=dict(white=.22 * math.exp(-max(0, f - OUT - 6) / 1.3) * (f >= OUT + 6)), focus=2.3)
    return draw, O


@shot(110, 'ink')
def sam3():
    """All of them at once. He lets them come; then one dash, one cut from side to side, and the wind of it turns a hundred swords into petals. He walks back and bows to Pepe; Pepe bows too, and the chick nearly
    falls off his hat."""
    O, go = Wd.blades()
    P, Ba, Li, C = Pepe('shock', grip=True), Baton(), Lights(7), Chick(.30)
    N, CUT_ = 110, 24
    rn = random.Random(5)
    wave = lambda x: CUT_ + 2 + .9 * (x + 7)                        # the gust runs from left to right through the line
    SP, SRC = [], []
    for i, (x, y) in enumerate([(-6.6, 8.2), (-3.9, 8.8), (-1.2, 8.0), (1.6, 8.8), (4.3, 8.1), (7.0, 8.9), (-5.2, 11.6), (-2.4, 11.2), (.5, 11.8), (3.1, 11.3), (6.0, 11.9)]):
        t = wave(x) + (3 if y > 10 else 0)
        v = .085 + .01 * (i % 3)
        yy = lambda f, y=y, v=v, t=t: y - v * min(f, t) + 1.6       # they run at him until the wind takes them
        SP.append((ninja(i, (lambda f, x=x, yy=yy: (x, yy(f))), lambda f: 180, N, [(-20, 'high'), (14 + i % 5, 'high'), (22 + i % 5, 'guard'), (110, 'guard')], gait='Jog_Fwd_Loop'), t))
        SRC.append((x, yy(t), 1.9, t))
    G.lights((222, 26), (350, 26), (150, 12))
    Pt = petals(300, 3, PET)
    sl = serpent.put('slash', serpent.boxes('slash', [('w', (0, 0, 0), (26, .05, .10), None), ('w', (0, .05, 0), (17, .05, .20), None)], dict(w=Wd.m('sl', 'ffffff', 27))), False)
    PX_ = (-1.3, .9)
    bx, by = Mo.keys((0, -4.6), (11, -4.75), (14, -4.3), (22, 2.1), (28, 2.7), (40, 2.75), (66, .62), (110, .55)), Mo.keys((0, 2.3), (40, 2.3), (66, 1.75), (110, 1.75))
    bow = lambda f, t: E_((f - t) / 8) * (1 - E_((f - t - 15) / 9))
    Bl.ST.update(low1=((-.34, -.10, .86), (-.35, -.05, -.90)))
    D = dict(path=lambda f: (bx(f), by(f)), to=Mo.keys((0, 90), (34, 90), (48, 200), (52, 256), (62, 250), (72, 238), (110, 238)), meet={}, two=False,
             strokes=[(-20, 'right'), (10, 'right'), (14, 'left'), (19, 'left'), (25, 'flatR'), (34, 'flatR'), (44, 'low1'), (110, 'low1')],
             plays=lambda q: [(-14, Mo.clip('Sword_Idle', .8, loop=True), 6), (9, Mo.clip('Sword_Dash', 1.35), 4), (32, Mo.clip('Sword_Idle', .8, loop=True), 9), (44, q.gait('Walk_Loop'), 6), (63, Mo.clip('Idle_Loop', 1, loop=True), 7)],
             feet=lambda f: 0.0 if 13 < f < 23 else 1.0, dip=lambda f: .30 * E_((f - 2) / 9) * (1 - E_((f - 30) / 10)),
             mods=[('Spine', lambda f: (20 * bow(f, 68), 0, 0)), ('Spine1', lambda f: (20 * bow(f, 68), 0, 0)), ('Head', lambda f: (12 * bow(f, 68), 0, 0))],
             look=dict(at=lambda f: Vector((*PX_, 1.1)), w=lambda f: E_((f - 48) / 8) * (1 - bow(f, 66))))
    S = Bl.Sword(actor('samurai', 1.95, 5), kat('s'), D, N, 3)
    b = S.a
    b.reach.append(dict(side='Left', at=lambda f: S.hilt(f) - S.want(f) * .20, w=lambda f: 1 - E_((f - 19) / 4)))
    S.bake()
    Sa, Sw = saya(b), Swish(S, 'ffffff')
    a = Mo.Act(Mo.Rig(P), N)
    a.path, a.to = (lambda f: PX_), Mo.keys((0, 30), (44, 34), (62, 66), (110, 66))
    a.play(-14, Mo.clip('Crouch_Idle_Loop', 1, loop=True)), a.play(44, Mo.clip('Idle_Loop', 1, loop=True), 14)
    a.mods += [('Spine', lambda f: (20 * bow(f, 74) - 14 * pulse(f, CUT_ + 1, 16) * E_((f - CUT_) / 3), 0, 0)), ('Spine1', lambda f: (20 * bow(f, 74), 0, 0)), ('Head', lambda f: (14 * bow(f, 74), 0, 0))]
    a.reach.append(dict(side='Left', at=lambda f: a.world(f) @ Vector((.33, -.14, 1.30)), w=lambda f: E_((f - CUT_) / 4) * (1 - E_((f - CUT_ - 14) / 9))))      # he holds his hat in the gust
    a.look = dict(at=lambda f: b.joint('Head', f), w=lambda f: .9 * (1 - bow(f, 72)))
    a.bake()
    print(a.report('sam3 pepe')), print(b.report('sam3 samurai'), flush=True)
    w = give(lambda f: b.hand('Left', f), lambda f: Li.spot(6, 7, (*PX_, 0), f), 84, 104, .1)
    Tr = Trail('ff3a24')

    def draw(f):
        q = f - CUT_
        go(f * (1 if q < 0 else .5))
        S.show(f), Sa(f), Sw.go(f)
        for s, t in SP:
            s.show(f)
            for o in s.g.meshes + [s.k]:
                o.hide_render = f >= t
        Pt(SRC, f)
        Mo.grip(P, 'Left', .4), Mo.grip(P, 'Right', .3)
        a.show(f, 'shock' if f < 62 else 'calm' if f < 92 else 'happy')
        sling(Ba, P)
        slip = bow(f, 75)
        perch(C, a, f, 40 * math.sin(f * .7) * slip, .10 * abs(math.sin(f * .8)) * slip)
        p = w(f)
        Li.go(a.joint('Hips', f) - Vector((0, 0, .62)), f, 7 if f >= 104 else 6, at={6: p} if p is not None and f < 104 else {})
        Tr.go(lambda t: w(t) if t < 108 else None, f)
        sl.hide_render = not 0 <= q < 8
        sl.matrix_world = Matrix.Translation((.6, 5.0, 1.55)) @ Matrix.Rotation(math.radians(-7), 4, 'Y') @ Matrix.Diagonal((1, 1, max(.05, 1.2 - .15 * q), 1))
        e = f / 109
        x = -1.6 + 2.0 * smooth((f - 12) / 13) - .9 * smooth((f - 46) / 22)
        out = smooth((f - 48) / 22)
        return dict(cam=(Vector((x + .3 * e, -4.5 + .5 * e + .7 * out, .62 + .55 * out)) + shake(f, .05 * math.exp(-max(0, q) / 4) if q >= 0 else 0), (x * .6 + .05 * out, 7, 2.5 - 1.1 * out), 21 + 3 * out, -5 + 9 * e), look=dict(white=.55 * math.exp(-max(0, q) / 1.6) if q >= 0 else 0), focus=5)
    return draw, O
