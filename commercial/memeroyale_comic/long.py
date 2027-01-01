# The long version, read by film.py into its own names: the Glitch hunts Pepe through the games of Imagine until every hero stands together (see LONG.md).
import serpent  # noqa: E402
import worlds as Wd  # noqa: E402
from serpent import Serpent, curve  # noqa: E402
MALLX = ('mall_code', 'mall_w', 'mall_s', 'mall_sky', 'mall_fl', 'mall_grass')
keep = lambda O: [o for o in O if not o.name.startswith(MALLX)]
GR = 'ualSprint_Loop'


def enter(f, n, a=7, b=6, go=True):
    """Every world is entered and left through a door of light: white and pulled at both ends."""
    i, o = 1 - smooth(f / a), smooth((f - (n - 1 - b)) / b) if go else 0
    return dict(white=min(1, .95 * i ** 2 + .95 * o ** 2), zoom=.14 * i + .18 * o, chroma=.006 * i + .008 * o)


def shake(f, k, s=1.0):
    return Vector((math.sin(f * 2.9 * s) + .5 * math.sin(f * 5.3), math.sin(f * 2.1 * s + 2) * .6, math.cos(f * 3.7 * s) + .5 * math.sin(f * 4.9 + 1))) * k


RUNL = 21.0                                                        # the meme's run: frames of a whole stride are taken from the clip


def run(P, q, pos, h, face='grit', lean=(0, 0, 0), head=(0, 0, 0), v=1.25, hands=None, pitch=0, roll=0):
    """A meme's sprint: the clip's legs, arms that pump with them, the body bouncing and swaying."""
    a0, a1 = P.t.clips['run'].frame_range
    w = (q * v) / (a1 - a0) * 2 * math.pi
    s = math.sin(w)
    A_ = [('LeftArm', (.48, -.62 * s, -.62)), ('LeftForeArm', (.18, -.72 - .25 * s, .42 + .30 * s)), ('RightArm', (-.48, .62 * s, -.62)), ('RightForeArm', (-.18, -.72 + .25 * s, .42 - .30 * s))]
    if hands:
        A_ = [a for a in A_ if a[0] not in {k[0] for k in hands}] + list(hands)
    p = Vector(pos) + Vector((0, 0, .05 * abs(math.cos(w))))
    P.act(dict(clip=('run', a0 + (q * v) % (a1 - a0)), aims=A_, turn={'Spine': (lean[0], lean[1] + 5 * s, lean[2] + 12 * s), 'Head': (head[0], head[1] - 3 * s, head[2] - 9 * s)}), tuple(p), h, face=face, pitch=pitch, roll=roll + 2.5 * s)


def bone(P, n):
    """Where a bone of a meme is now: (head, tail, matrix)."""
    bpy.context.view_layer.update()
    b = next(b for b in P.t.arm.pose.bones if b.name.endswith(n))
    M = P.t.arm.matrix_world
    return M @ b.head, M @ b.tail, M @ b.matrix


class Baton:
    """The baton of Baton Factory: it carries the light of every game it has been in."""

    def __init__(s, col='3dff7a', L=.95):
        M = dict(g=Wd.m('bn_g', col, 27), w=Wd.m('bn_w', 'ffffff', 27), d=Wd.m('bn_d', '1c4a3a', 27))
        s.o = serpent.put('baton', serpent.boxes('baton', [('g', (0, 0, 0), (.10, L, .10), None), ('g', (0, 0, 0), (.10, L, .10), serpent.ry(.785)), ('w', (0, L / 2, 0), (.15, .08, .15), None), ('w', (0, -L / 2, 0), (.15, .08, .15), None), ('d', (0, -.1, 0), (.125, .16, .125), None)], M), False)

    def at(s, p, d, k=1.0, spin=0.0):
        d = Vector(d).normalized()
        s.o.hide_render = k < .02
        s.o.matrix_world = Matrix.Translation(p) @ d.to_track_quat('Y', 'Z').to_matrix().to_4x4() @ Matrix.Rotation(spin, 4, 'X') @ Matrix.Scale(max(k, .01), 4)

    def hold(s, P, d=(0, -.35, .95), k=1.0, side='Right', slide=.28):
        a, b, _ = bone(P, side + 'Hand')
        c = a.lerp(b, .55)
        d = Vector(d).normalized()
        s.at(c + d * slide * k, d, k)
        return c


FIRE = [('ff8a2e', 1), ('ffd76a', 1), ('ff4a2a', 1), ('3a2a3a', 0), ('5a4a58', 0)]
DIGI = [('37e0ff', 1), ('ff2f8e', 1), ('ffffff', 1), ('1d1240', 0), ('35206e', 0)]


def guests(spec, n=0, pepe=None):
    L = crowd(spec)
    if n:
        clear(L, n, pepe)
    return L


@shot(40, 'glitch')
def monster():
    """Model sheet of the Glitch (not in the film)."""
    S = Serpent(R=2.0, n=26, seed=3)
    G.lights((200, 40), (10, 26), (110, 5))
    q = mall.Quads()
    q.quad('g', (0, 0, -3), X3 := Vector((1, 0, 0)), Vector((0, 1, 0)), 200, 200)
    q.done(dict(g=Q.mat('sheet', '6a4ac0', 20)))

    def draw(f):
        way = lambda s: Vector((3.2 * math.sin(s / 7) + 3, -s, 1.2 * math.cos(s / 6)))
        S.go(way, 0, f, jaw=(f % 10) / 10)
        a = math.radians((f // 10) * 42 - 8)
        h = S.head.matrix_world.translation
        return dict(cam=(h + Vector((math.sin(a) * 19, -math.cos(a) * 19, 2.0)), h + Vector((0, -1.0, .9)), 42, 0), look=dict(chroma=0), focus=0)
    return draw, []


# ================================================================================================ the mall: it comes
@shot(66, 'glitch')
def crack():
    """The lamps go out from the far end; something black pours down through the dome, round the hall."""
    O, M = mall.build()
    P = Pepe('shock')
    S = Serpent(R=5.0, n=60, seed=3)
    way = curve([(30, 70, 120), (26, 50, 80), (-14, 46, 52), (-27, 20, 34), (-10, -4, 24), (17, -8, 19), (22, -20, 15), (11, -30, 11), (2, -38, 8.0)])
    G.lights((200, 30), (10, 26), (110, 5))

    def draw(f):
        q = f // 2 * 2
        u = smooth((q - 4) / 14)
        P.act(B.pz('idle', 10 + q * .5, B.IDLE, (-20 * u, 0, 0), (-6 * u, 0, 0)), (.9, -56, 0), 2, face='shock')
        e = f / 65
        S.go(way, 40 + (way.length - 42) * e ** .8, f, jaw=.15 + .75 * smooth((f - 34) / 18))
        k = .05 * smooth((f - 20) / 20)
        return dict(cam=(Vector((-.5 + .3 * e, -61.2 + 1.0 * e, .7)) + shake(f, k * .5), (.9, -46, 6.4), 17, -6 + 5 * e), look=dict(chroma=.001 + .004 * e, blackout=(max(14, 150 * (1 - e) ** 1.3), 400, .10)), focus=6)
    return draw, keep(O)


@shot(45, 'glitch')
def roar():
    """Face to face: the head comes down over the rail, opens, and everything shakes."""
    O, M = mall.build()
    P = Pepe('shock')
    S = Serpent(R=2.7, n=50, seed=3)
    way = curve([(-40, 30, 40), (-20, 20, 34), (4, 4, 27), (14, -14, 20), (8, -22, 13), (3, -29, 9.0), (1.4, -35, 6.0), (1.7, -40, 4.6)])
    G.lights((188, 38), (350, 30), (110, 5))
    Bu = Wd.Burst(70, DIGI, seed=3, size=(.03, .16), grav=1.0, up=.8)

    def draw(f):
        q = f // 2 * 2
        r = smooth((f - 10) / 8)
        P.act(B.pz('hit' if r > .5 else 'idle', 8, B.arm(B.LA, (.75, -.35, .35), (.10, -.55, .80)) + B.arm(B.RA, (-.75, -.35, .35), (-.10, -.55, .80)) if r > .5 else B.IDLE, (-16, 0, 0), (-12 * r, 0, 0)), (-.75, -52.6 - .5 * r, 0), 12, face='shock')
        S.go(way, way.length - 7 + 6.2 * smooth(f / 14) + .3 * math.sin(f * .5), f, jaw=.1 + .85 * r, look=(.6, -60, -.6), shake=1 + 2 * r)
        Bu.go((0, -44, 4.0), f - 10, v=16, bias=(0, -14, -2), drag=.6)
        e = f / 44
        return dict(cam=(Vector((1.15 - .5 * e, -55.9 + .3 * e, .75)) + shake(f, .07 * r), (.45, -46, 3.5), 21, 7 - 6 * e), look=dict(blackout=(16, 400, .08), chroma=.008 * r, rays=.4 * r, zoom=.012 * r, held=.6, raycol='ff8ac0', aim=(1.6, -44, 4.4)), focus=4)
    return draw, keep(O)


@shot(67, 'glitch')
def flee():
    """He runs at us down the promenade, it takes the bridge apart behind him."""
    O, M = mall.build()
    P = Pepe('shock')
    S = Serpent(R=2.1, n=44, seed=3)
    V = .19
    G.lights((350, 34), (170, 30), (80, 5))
    Bu = [Wd.Burst(46, DIGI + [('6d5cff', 1), ('2c2468', 0)], seed=20 + i, size=(.08, .6), name=f'br{i}', floor=None) for i in range(4)]

    def draw(f):
        q = f // 2 * 2
        y = -52 + V * 1.6 * q
        x = .5 * math.sin(q / 13)
        back = smooth((f - 24) / 5) * (1 - smooth((f - 40) / 5))
        run(P, q, (x, y, 0), 2, face='shock', lean=(14, 0, 0), head=(-14, 0, 60 * back), v=1.5)
        yf = -52 + V * 1.6 * f
        way = lambda s: Vector((3.4 * math.sin(s / 11 + 1), s, 3.0 + 1.6 * math.sin(s / 7.5)))
        g = 12.5 - 4.2 * smooth(f / 60)
        S.go(way, yf - g, f, jaw=.55 + .4 * math.sin(f * .45), shake=1.6)
        for i, b in enumerate(Bu):
            a = 6 + 15 * i
            ya = -52 + V * 1.6 * a - 8
            b.go((3.4 * math.sin(ya / 11 + 1), ya, .6), f - a, v=13, bias=(0, 9, 3))
        return dict(cam=(Vector((-1.5 + .9 * math.sin(f / 21), yf + 3.1, .62)) + shake(f, .035), (.2, yf - 2.2, 1.75), 18, -7 + 6 * math.sin(f / 18)), look=dict(blackout=(13, 400, .08), held=1, zoom=.035, aim=(0, yf - 10, 2.4), chroma=.003), focus=3)
    return draw, keep(O)


# ================================================================================================ Arcadia
def meadow(storm=0.0):
    H, props, hgt, gx, y0 = hole(ring=not storm)
    for g in props:
        for o in g.meshes:
            G.proxy(o, 0, 0)
    arena.turning(bpy.data.materials['h_sky'], 'ml_storm', storm)
    return H, props, hgt, gx, y0


@shot(56, 'arc2')
def leap():
    """From inside the game: he dives out of the dark through the hole in the wall, into the grass, daylight on him."""
    H, props, hgt, gx, y0 = meadow()
    P = Pepe('shout')
    L = crowd([dict(uid=AR + 'redhood', h=1.3, clip='wave', at=(gx + 2.6, y0 - 2.4, hgt(gx + 2.6, y0 - 2.4)), to=250), dict(uid=AR + 'bunny', h=1.35, clip='laugh', at=(gx + 3.4, y0 + 2.7, hgt(gx + 3.4, y0 + 2.7)), to=290)])
    S = Serpent(R=2.0, n=24, seed=3)
    way = curve([(-40, y0 + 20, 12), (-22, y0 + 8, 8), (-10, y0 + 1, 4.4), (1.4, y0, 2.9)])
    G.lights((70, 40), (262, 30), (160, 15))
    Bu = Wd.Burst(60, [('59ffd0', 1), ('ffffff', 1), ('ff4fb4', 1), ('7cc24a', 0)], seed=5, size=(.04, .2))
    J = [(0, (1.2, y0 + .2, .5)), (16, (4.6, y0, 1.35)), (34, (gx + 1.9, y0 - .2, .25))]

    def draw(f):
        t = 16 + (f - 16) * .55 if 16 < f < 36 else f if f <= 16 else 27 + (f - 36)          # time stretches while he is in the air
        p = path(J, t)
        if t < 32:
            q = t
            P.act(dict(clip=('run', 8), aims=B.REACH[1] + B.LEGS, turn={'Spine': (26, 0, 0), 'Head': (-30, 0, 0)}), (p.x, p.y, max(.1, p.z)), 92, face='shout', pitch=10 + 10 * (t / 32), roll=6 * math.sin(t / 7))
        else:
            P.act(poses.POSES['pepe']['land'], (gx + 1.9, y0 - .2, hgt(gx + 1.9, y0 - .2)), 92, face='grit')
        step_crowd(L, f)
        S.go(way, way.length - 8 + .15 * f, f, jaw=.5)
        Bu.go((gx - .6, y0, 1.6), t - 14, v=6, bias=(5, 0, 1), drag=1.5)
        e = f / 55
        return dict(cam=(Vector((gx + 5.3 - .5 * e, y0 - 2.4 + 1.2 * e, .55)), (gx - .4, y0 - .05, 1.55 - .3 * e), 20, -8 + 9 * e), look=dict(chroma=.002, rays=.25 * (1 - smooth((t - 26) / 6)), aim=(gx, y0, 2)), focus=4)
    return draw, keep(H)


@shot(67, 'arc2')
def arc1():
    """Across the meadow, the girl in the red hood beside him; the wall of the world breaks open behind them."""
    H, props, hgt, gx, y0 = meadow()
    P = Pepe('grit')
    V = .165
    L = crowd([dict(uid=AR + 'redhood', h=1.35, clip='run' if 0 else 'walk', fps=54, way=lambda q: (Vector((gx + 1.9 + V * q, y0 - 1.9, hgt(gx + 1.9 + V * q, y0 - 1.9))), 90, 10, 0)),
               dict(uid=AR + 'bunny', h=1.35, clip='walk', fps=54, way=lambda q: (Vector((gx + 4.6 + V * q, y0 + 2.0, hgt(gx + 4.6 + V * q, y0 + 2.0))), 84, 10, 0)), dict(uid=AR + 'fox', h=1.2, clip='walk', fps=54, way=lambda q: (Vector((gx + 3.4 + V * q, y0 + 3.4, hgt(gx + 3.4 + V * q, y0 + 3.4))), 84, 10, 0))])
    S = Serpent(R=2.0, n=34, seed=3)
    way = curve([(-44, y0 + 30, 22), (-18, y0 + 12, 9), (-4, y0 + 2, 5), (gx, y0, 3.6), (gx + 5, y0 - 1.0, 5.0), (gx + 10, y0 + .6, 4.2), (gx + 15, y0, 3.9)])
    G.lights((62, 42), (255, 30), (160, 15))
    Bu = Wd.Burst(150, [('59ffd0', 1), ('ff4fb4', 1), ('5344b4', 0), ('8a7cf0', 0), ('3a2c86', 0)], seed=8, size=(.15, .75))

    def draw(f):
        q = f // 2 * 2
        x = gx + 1.9 + V * q
        run(P, q, (x, y0 - .2, hgt(x, y0 - .2)), 92, face='grit' if f < 30 else 'shock', lean=(12, 0, 0), head=(-10, 0, -40 * smooth((f - 24) / 6) * (1 - smooth((f - 40) / 6))), v=1.45)
        step_crowd(L, f)
        b = smooth((f - 12) / 12)
        S.go(way, 46 + 8.5 * b + .135 * max(0, f - 20), f, jaw=.3 + .65 * b * (.7 + .3 * math.sin(f * .5)), hide=lambda p: p.x > gx - .5 and f < 12)
        Bu.go((gx - .4, y0, 3.8), f - 13, v=17, bias=(12, 0, 3))
        arena.turning
        w = smooth((f - 14) / 40)
        bpy.data.materials['h_sky'].node_tree.nodes['turn'].inputs[0].default_value = w
        xf = gx + 1.9 + V * f
        k = .09 * math.exp(-max(0, f - 13) / 7) if f > 12 else 0
        o = weather(w * .8)
        return dict(cam=(Vector((xf + 4.3, y0 - 1.6 + 1.5 * f / 66, .95 + hgt(xf + 4.3, y0) * .8)) + shake(f, k + .012), (xf - 2.0, y0 - .2, 2.1), 19, 5 - 8 * f / 66), look=dict(o, sky=(MIXC('3a90e8', '1a1258', w), MIXC('8ad0ff', '4a24a8', w), MIXC('ffe9b8', 'c23a9a', w)), rays=.15 + .3 * k * 10, aim=(gx, y0, 3.6), zoom=.02), focus=4)
    return draw, keep(H)


@shot(89, 'arc2')
def arc2():
    """The gate at the end of the path is a door to the next game. The great tree goes; she pushes him through."""
    H, props, hgt, gx, y0 = meadow(1.0)
    P = Pepe('shock')
    gate = Vector((gx + 25, y0 - .6, hgt(gx + 25, y0 - .6)))
    D = Wd.Portal(R=2.7, col='3dff7a', seed=3)
    V = .16
    X0 = gx + 10.5
    rh = lambda q: Vector((X0 + 1.0 + V * min(q, 78), y0 - 1.9 + .3 * smooth(q / 60), 0))
    L = crowd([dict(uid=AR + 'redhood', h=1.35, clip='walk', fps=54, way=lambda q: (rh(q) + Vector((0, 0, hgt(rh(q).x, rh(q).y))), 90, 10, 0))])
    S = Serpent(R=2.6, n=44, seed=3)
    way = curve([(gx + 70, y0 + 40, 60), (gx + 52, y0 + 26, 40), (gx + 36, y0 + 13, 24), (gx + 33, y0 + 9, 12), (gx + 29, y0 + 12, 7), (gx + 22, y0 + 9, 9), (gx + 15, y0 + 3.5, 8.5), (gx + 12, y0 + 1, 5.5)])
    G.lights((215, 42), (70, 30), (150, 15))
    Bu = Wd.Burst(170, [('7cc24a', 0), ('5aa06a', 0), ('ff8ab0', 1), ('37e0ff', 1), ('6a4a3a', 0)], seed=9, size=(.2, 1.0), up=1)
    tree = next(g for g in props if 'great_tree' in g.uid)
    T0 = tree.root.matrix_world.copy()

    def draw(f):
        q = f // 2 * 2
        k = smooth((f - 70) / 14)
        x = X0 + V * q
        y = y0 - .2 - .4 * smooth(q / 60)
        z = hgt(x, y) + 1.5 * math.sin(math.pi * min(1, max(0, (q - 72) / 20)))
        if q < 74:
            run(P, q, (x, y, z), 90, face='shock', lean=(14, 0, 0), head=(-26 * smooth((q - 10) / 8) * (1 - smooth((q - 46) / 8)), 0, 0), v=1.45)
        else:
            P.act(dict(clip=('run', 8), aims=B.REACH[1] + B.LEGS, turn={'Spine': (26, 0, 0), 'Head': (-30, 0, 0)}), (x, y, z), 90, face='shout', pitch=14)
        step_crowd(L, f)
        S.go(way, 20 + 75 * (f / 88) ** 1.05, f, jaw=.35 + .6 * smooth((f - 18) / 8) * (.75 + .25 * math.sin(f * .6)))
        b = max(0, f - 26)
        for o in tree.meshes:
            o.hide_render = b > 9
        tree.root.matrix_world = Matrix.Translation((0, 0, -.16 * b)) @ T0 @ Matrix.Rotation(math.radians(-2.2 * b), 4, 'Y')
        Bu.go(Vector((gx + 34, y0 + 11, 9)), f - 27, v=20, bias=(-7, -3, 5))
        D.go(gate + Vector((-.5, 0, 2.7)), 270, smooth((f - 4) / 16) * (1 + .03 * math.sin(f * .8)), f)
        xf = X0 + V * f
        e = f / 88
        kk = .10 * math.exp(-max(0, f - 27) / 8) if f > 26 else 0
        return dict(cam=(Vector((xf - 3.6 + .7 * e, y0 - 1.9 + .5 * e, .9 + hgt(xf - 3.4, y0 - 1.6))) + shake(f, .012 + kk), (xf + 6, y0 + .8 - .9 * e, 4.1 - 1.3 * e), 18, -6 + 9 * e), look=dict(weather(.8), sky=('1a1258', '4a24a8', 'c23a9a'), **enter(f, 89, a=1, b=9)), focus=5)
    return draw, keep(H)


# ================================================================================================ Baton Factory
@shot(45, 'bat')
def bat1():
    """Out of the door onto the main line: presses slam, sparks, he runs under them toward us."""
    O, go = Wd.factory()
    P = Pepe('shock')
    S = Serpent(R=1.7, n=34, seed=3)
    D = Wd.Portal(R=2.0, col='59ffd0', seed=3)
    G.lights((196, 52), (20, 30), (100, 10))
    Sp = [Wd.Burst(26, [('ffd76a', 1), ('ff8a2e', 1), ('ffffff', 1)], seed=i, size=(.03, .09), name=f'sp{i}', floor=1.3) for i in range(3)]
    V = .21

    def draw(f):
        q = f // 2 * 2
        y = lambda k: 27 - V * k * 1.25
        go(f)
        run(P, q, (.25 * math.sin(q / 6), y(q), 1.3), 180, face='shock' if f > 14 else 'grit', lean=(18, 0, 0), head=(-10, 0, 0), v=1.5)
        D.go((0, 30.0, 3.1), 180, 1 - smooth((f - 30) / 8), f)
        S.go(lambda s: Vector((.7 * math.sin(s / 5), 42 - s, 3.3 + .3 * math.sin(s / 4))), 3 + 15.5 * smooth(f / 40) + .1 * f, f, jaw=.35 + .5 * smooth((f - 16) / 8), hide=lambda p: p.y > 30.2)
        for i, s in enumerate(Sp):
            s.go(((-1.6, 1.7, -1.5)[i], (20, 11, 20)[i], 1.9), (f - (3, 15, 24)[i]), v=7, drag=2)
        e = f / 44
        return dict(cam=(Vector((1.5 - 2.2 * e, y(f) - 3.7, 1.75 + .2 * e)) + shake(f, .02), (.1, y(f) + 3, 2.9), 18, -8 + 13 * e), look=dict(enter(f, 45, b=1), held=1), focus=4)
    return draw, O


@shot(45, 'bat')
def bat2():
    """The boss himself on the gangway: he throws, the baton turns over and over, Pepe has it - and it lights up."""
    O, go = Wd.factory(press=12.5)
    P = Pepe('grit')
    L = crowd([dict(uid='baton', h=1.55, clip='ualIdle_Loop', at=(2.0, 8.2, 1.3), to=200)])
    bt, bs = L[0]
    Ba = Baton()
    G.lights((208, 50), (30, 32), (100, 10))
    Sp = Wd.Burst(60, [('3dff7a', 1), ('ffffff', 1), ('b8ffb0', 1)], seed=4, size=(.03, .10), floor=1.3, grav=4)
    CATCH = 25

    def draw(f):
        q = f // 2 * 2
        go(f * (.35 if 10 < f < 30 else 1))
        for g, s in L:
            g.sleep(True)
        bt.pose('ualOverhandThrow', .05 + max(0, q - 1) / 24, loop=False)
        bt.place((2.0, 8.2, 1.3), 205)
        bt.sleep(False)
        k = smooth((f - CATCH + 7) / 7)
        up = smooth((f - CATCH - 2) / 8)
        A_ = B.arm(B.RA, (-.80, -.10, .05 + .60 * k), (-.45 + .1 * k, -.10, .45 + .6 * k)) + B.arm(B.LA, (.45, -.15, -.85), (.20, -.55, -.35))
        P.act(dict(clip=('ready', 6), aims=A_ + poses.WIDE, hips=(0, 0, -.06), turn={'Spine': (4, 0, -12), 'Head': (-16 * k, 0, -18 * (1 - up))}), (-.75, 5.0, 1.3), 178 - 14 * (1 - up), face='shock' if f < CATCH else 'grit' if f < CATCH + 8 else 'smirk' if 0 else 'smile')
        hd = bone(P, 'RightHand')[0]
        if f < CATCH:
            u = max(0, (f - 9) / (CATCH - 9))
            a = Vector((1.6, 7.7, 2.7))
            p = a.lerp(hd, u) + Vector((-.3 * math.sin(math.pi * u), 0, 1.1 * math.sin(math.pi * u)))
            Ba.at(p, (.5, math.cos(f * .7), math.sin(f * .7)), 1 if f >= 9 else 0)
        else:
            Ba.hold(P, (-.25 * (1 - up), -.2, 1))
        Sp.go(hd, f - CATCH, v=7, drag=2.2)
        e = f / 44
        i = max(0, f - CATCH)
        kk = .06 * math.exp(-i / 4) if f >= CATCH else 0
        return dict(cam=(Vector((-1.9 + .8 * e, 1.75 + .35 * e, 1.75)) + shake(f, kk), (-.2, 6.0, 2.62 + .15 * up), 24, 6 - 9 * e), look=dict(enter(f, 45, a=1, b=5), held=1, aim=tuple(hd), rays=.5 * math.exp(-i / 9) if f >= CATCH else .05, raycol='8cffb0', marks=[(tuple(hd), dict(age=i, col='8cffb0', r=.34))] if 0 <= f - CATCH < 5 else []), focus=3.4)
    return draw, O


# ================================================================================================ Dune Rampage, Meme Race
class Truck:
    """The red pickup. Its wheels turn with the road and steer."""

    def __init__(s, h=2.15, idm=22):
        s.g = Gu.Guest('o/pickup', h=h, idm=idm, smooth=2)
        s.L = s.g.dim[1] * s.g.scale
        bpy.context.view_layer.update()
        R_ = s.g.root.matrix_world.inverted()
        s.W = []
        for k in ('fl', 'fr', 'rl', 'rr'):
            q = [o for o in s.g.meshes if any(f'{n}-{k}' in o.name for n in ('rubber', 'steel'))]
            V_ = np.concatenate([np.array([(R_ @ o.matrix_world @ v.co)[:] for v in o.data.vertices]) for o in q])
            B_ = [R_ @ o.matrix_world for o in q]
            for o in q:                                              # hung on the root itself: a parent in between is one picture late
                o.parent, o.matrix_parent_inverse = s.g.root, Matrix.Identity(4)
            s.W.append((q, B_, Vector((V_.min(0) + V_.max(0)) / 2), k[0] == 'f'))

    def place(s, p, heading, pitch=0, roll=0, steer=0.0, spin=None):
        s.g.place(p, heading, pitch, roll)
        M = s.g.root.matrix_world
        an = spin if spin is not None else -abs(p[1]) * .62              # a turn the eye can follow, tied to the road
        if spin is None and heading > 90:
            an = p[1] * .62
        for q, B_, c, fr in s.W:
            T_ = M @ Matrix.Translation(c) @ (Matrix.Rotation(math.radians(steer), 4, 'Z') if fr else Matrix.Identity(4)) @ Matrix.Rotation(an, 4, 'X') @ Matrix.Translation(-c)
            for o, b in zip(q, B_):
                o.matrix_world = T_ @ b


@shot(45, 'dune')
def race1():
    """Dune Rampage: the red truck leaves the ramp over our heads, Pepe on the back with the baton out, the beast through the dune behind him."""
    O, h = Wd.dunes()
    T = Truck()
    P, Ba = Pepe('shout'), Baton()
    S = Serpent(R=2.6, n=34, seed=3)
    G.lights((215, 26), (20, 22), (110, 10))
    Du = Wd.Burst(150, [('e8a04a', 0), ('ffc878', 0), ('ffe6b0', 1), ('c4704a', 0)], seed=3, size=(.06, .45), floor=-3, up=.9)
    D2 = Wd.Burst(170, [('e8a04a', 0), ('ffc878', 0), ('37e0ff', 1), ('ff2f8e', 1)], seed=6, size=(.15, .9), floor=-3, up=1, name='d2')

    def draw(f):
        s_ = f if f < 18 else 18 + (f - 18) * .62                     # time stretches at the top
        y = 21 - .80 * s_
        a_ = max(0, (12.6 - y) / 19.2)                               # seconds in the air at 19 m a second
        if a_ <= 0:
            z, pitch = h(0, y), math.degrees(math.atan2(h(0, y - 1.3) - h(0, y + 1.3), 2.6))
        else:
            z, pitch = h(0, 12.6) + 7.4 * a_ - 4.6 * a_ * a_, 20 - 26 * smooth(a_ / 1.1)
        T.place((0, y, z), 180, -pitch, 4 * math.sin(s_ / 5))
        c, sn = math.cos(math.radians(pitch)), math.sin(math.radians(pitch))
        bed = Vector((0, y + 1.35 * c, z + 1.02 - 1.35 * sn))
        q = f // 2 * 2
        A_ = B.arm(B.RA, (-.55, -.10, .85), (-.30, -.15, .95)) + B.arm(B.LA, (.55, -.70, -.30), (.15, -.85, -.25))
        P.act(dict(clip=('ready', 6), aims=A_ + poses.WIDE, hips=(0, 0, -.12), turn={'Spine': (10 + 3 * math.sin(q), 0, 0), 'Head': (-10, 0, 0)}), tuple(bed), 180, face='shout', pitch=pitch * .6)
        Ba.hold(P, (-.3, -.2, 1))
        S.go(lambda s: Vector((-12.5 + 1.5 * math.sin(s / 9), 70 - s, 8.5 + 4.0 * math.sin(s / 10.5 - 1.2))), 70 - (y + 4.0 - 6 * smooth(f / 44)), f, jaw=.35 + .6 * smooth((f - 8) / 12), look=(-3, y - 6, z + 2), hide=lambda p: p.z < -3)
        Du.go((0, 12.4, 3.6), s_ - 10, v=10, bias=(0, -4, 3))
        D2.go((-12, 18, 1.0), f - 4, v=17, bias=(0, -12, 8))
        e = f / 44
        cy = -10.5
        return dict(cam=(Vector((6.4 - 1.0 * e, y + 3.4 - 3.6 * e, max(z + 1.1, h(6.4, y + 2) + 1.0))) + shake(f, .015), (.1, y + .9, z + 1.55), 21, 9 - 15 * e), look=dict(enter(f, 45, b=3), zoom=.02 + .02 * e, aim=(0, y, z + 1), held=1, rays=.10), focus=8)
    curve_dune = curve([(20, 75, -30), (12, 58, -14), (7, 46, -3), (4, 36, 6.5), (2, 27, 11.5), (0, 20, 11.5), (-1, 12, 9.0)])
    return draw, O


@shot(45, 'coast')
def race2():
    """Meme Race: the coast road at full speed; the beast jumps the bridge like a dolphin."""
    O, g = Wd.coast()
    T = Truck()
    P, Ba = Pepe('shout'), Baton()
    S = Serpent(R=2.3, n=40, seed=3)
    ex = []
    for i, (u, hh, x, y, to) in enumerate((('o/mr_riviera-villa-1', 11, -42, 62, 110), ('o/mr_porto-campanile', 17, -47, 84, 90), ('o/mr_riviera-villa-2', 10, -43, 104, 100), ('o/mr_imagine', 2.1, 2.1, 0, 0), ('o/mr_turbo-race-gantry', 8.6, 0, 74, 0))):
        q_ = Gu.Guest(u, h=hh, idm=22, smooth=2)
        q_.place((x, y, -1 if i < 3 else 0), to)
        ex.append(q_)
    rival = ex[3]
    G.lights((228, 42), (40, 24), (140, 10))
    Sp = [Wd.Burst(130, [('9fe8ff', 1), ('ffffff', 1), ('2f9ad8', 0)], seed=5 + i, size=(.12, .6), floor=None, name=f's{i}', up=1, spread=.5) for i in range(2)]
    V = 1.05

    def draw(f):
        q = f // 2 * 2
        y = V * f
        T.place((-1.2 + .5 * math.sin(f / 9), y, .02 + .03 * math.sin(f * 2.3)), 0, 1.5 * math.sin(f * 1.1), 2.0 * math.sin(f / 9))
        rival.place((2.3, y + 7.2 - .10 * f, .02), 0, math.sin(f * 1.3), 0)
        bed = Vector((-1.2 + .5 * math.sin(f / 9), y - 1.35, 1.04))
        back = 1 - smooth((f - 26) / 8)
        A_ = B.arm(B.RA, (-.75, -.35 * back, .55), (-.45, -.45, .75)) + B.arm(B.LA, (.62, -.35, -.55), (.35, -.60, -.50))
        P.act(dict(clip=('ready', 6), aims=A_ + poses.WIDE, hips=(0, 0, -.14), turn={'Spine': (12 + 3 * math.sin(q * 1.3), 0, 0), 'Head': (-16, 0, 0)}), tuple(bed), 180 - 20 * (1 - back), face='shout' if f > 14 else 'grit')
        Ba.hold(P, (-.3, 0, 1))
        way = lambda s: Vector((34 - s * .78, y * .0 + 30 + .62 * s, -15 + 25 * math.sin(math.pi * min(1.15, max(-.15, s / 74))))) if s > -6 else Vector((34 - s * .78, 30 + .62 * s, -15 + 6 * s * .2 - 3))
        S.go(way, -2 + 1.62 * f, f, jaw=.25 + .7 * smooth((f - 12) / 10) * (.8 + .2 * math.sin(f * .6)), hide=lambda p: p.z < -15.5)
        Sp[0].go((33, 31, -14), f - 1, v=18, bias=(0, 0, 9))
        Sp[1].go((-23, 75, -14), f - 42, v=18, bias=(0, 0, 9))
        e = f / 44
        return dict(cam=(Vector((3.9 - 1.0 * e, y - 6.4 + 1.5 * e, 1.15 + .5 * e)) + shake(f, .025), (-.9 + 1.2 * e, y + 7, 3.1 + 1.4 * math.sin(math.pi * e)), 17, 9 - 15 * e), look=dict(enter(f, 45, a=5, b=6), zoom=.05, aim=(0, y + 60, 2), held=1, rays=.16), focus=5)
    return draw, O


# ================================================================================================ the army shooters
TR = ('ual1',)


@shot(45, 'front')
def army1():
    """Down the burning street with the squad, everybody firing up at it; it comes over the roofs."""
    O, g = Wd.ruins()
    P, Ba = Pepe('grit'), Baton()
    V = .135
    sp = [(-2.1, 1.2, 0), (2.0, 2.3, .4), (-3.0, 4.6, .8), (2.9, 5.6, .2)]
    L = crowd([dict(uid='soldier', h=1.85, clip='ualSprint_Loop' if 0 else 'ualJog_Fwd_Loop', fps=36, way=(lambda q, a=a: (Vector((a[0], a[1] - V * q, 0)), 180, 8, 0)), t0=a[2]) for a in sp])
    S = Serpent(R=3.0, n=46, seed=3)
    way = curve([(60, 95, 20), (34, 80, 34), (12, 62, 26), (-9, 48, 22), (-8, 36, 15), (1, 28, 10), (1, 19, 7.2), (0, 12, 6.0)])
    G.lights((222, 24), (25, 30), (110, 14))
    T = Wd.Tracers(26)
    E1 = [Wd.Burst(80, FIRE, seed=i, size=(.1, .6), name=f'ex{i}', up=1) for i in range(3)]

    def draw(f):
        q = f // 2 * 2
        y = 2.6 - V * q
        run(P, q, (.1, y, 0), 180, face='shout' if 16 < f < 34 else 'grit', lean=(20, 0, 0), head=(-14, 0, 0), v=1.4, hands=B.arm(B.RA, (-.45, .30, -.55), (-.25, -.55, .55)))
        Ba.hold(P, (-.2, -.5, .8))
        step_crowd(L, f)
        S.go(way, 52 + 1.0 * f, f, jaw=.35 + .6 * smooth((f - 10) / 10) * (.8 + .2 * math.sin(f * .7)))
        h_ = S.head.matrix_world.translation
        T.go([(Vector((a[0] + .1, a[1] - V * f - .3, 1.45)), h_ + Vector(((i - 1.5) * 1.2, 0, .5))) for i, a in enumerate(sp)] + [((-10, 30, 8), h_), ((11, 24, 7), h_ + Vector((0, 0, 1)))], f, every=4, speed=4.5)
        for i, e_ in enumerate(E1):
            e_.go(((-5.5, 5.6, -4)[i], (9, 5.5, 2)[i], .5), f - (6, 18, 31)[i], v=15, bias=(0, 0, 6))
        e = f / 44
        k = sum(.10 * math.exp(-(f - a) / 4) for a in (6, 18, 31) if f >= a)
        return dict(cam=(Vector((-.9 + 1.6 * e, -1.9 - V * f, .55)) + shake(f, .015 + k), (.1, 4.5 - V * f, 2.5), 18, -7 + 11 * e), look=dict(enter(f, 45, b=1), chroma=.002 + .05 * k, rays=.06), focus=4)
    return draw, O


@shot(45, 'front')
def army2():
    """It strikes: everything goes up, and time nearly stops while he flies out of the fire at us."""
    O, g = Wd.ruins()
    P, Ba = Pepe('shout'), Baton()
    sp = [(-2.6, 3.2, 50, -35), (2.6, 2.4, 20, 40)]
    fly = lambda u, a: Vector((a[0] * (1 + .5 * u), a[1] - 3.2 * u, .5 + 3.0 * u - 2.0 * u * u))
    clk = lambda f: f if f < 8 else 8 + (f - 8) * .26 if f < 36 else 15.3 + (f - 36)
    L = crowd([dict(uid='soldier', h=1.85, clip='ualJump_Loop' if 0 else 'ualNinjaJump_Idle_Loop' if 0 else 'ualJog_Fwd_Loop', way=(lambda q, a=a: (fly(min(1.0, clk(q) / 20), a), 180 + a[2], 30 - 50 * clk(q) / 20, a[3] * clk(q) / 20)), fps=8) for a in sp])
    S = Serpent(R=2.7, n=40, seed=3)
    way = curve([(30, 70, 40), (10, 50, 26), (-6, 34, 18), (0, 22, 10), (.5, 13, 3.2), (.5, 8, .6)])
    G.lights((222, 24), (14, 20), (110, 14))
    E1 = [Wd.Burst(150, FIRE, seed=i, size=(.08, .55), name=f'ex{i}', up=1) for i in range(2)]

    def draw(f):
        t = clk(f)
        u = min(1, t / 20)
        p = Vector((-.1, 1.6 - 3.6 * u, .35 + 2.3 * u - 1.6 * u * u))
        s = math.sin(t * .5)
        A_ = B.arm(B.RA, (-.55, -.65, .45), (-.35, -.75, .55)) + B.arm(B.LA, (.80, .35, .30), (.65, .45, .45)) + B.LEGS
        P.act(dict(clip=('run', 8), aims=A_, turn={'Spine': (18, 0, 10), 'Head': (-34, 0, -6)}), tuple(p), 182, face='shout', pitch=22 + 24 * u, roll=-10 + 18 * u)
        Ba.hold(P, (-.3, -.7, .4))
        step_crowd(L, f)
        S.go(way, way.length - 9 + 4.5 * smooth(t / 9), f, jaw=.95, look=(.3, -6, 1.5))
        for i, e_ in enumerate(E1):
            e_.go((.3 - 1.0 * i, 6.5 - 2 * i, .3), t - 1 - 2 * i, v=17, bias=(0, -7, 6))
        e = f / 44
        k = .12 * math.exp(-max(0, f - 2) / 4)
        return dict(cam=(Vector((1.25 - 1.7 * e, -5.0 + .5 * e, .95 - .25 * e)) + shake(f, k), (0, .6, 1.75), 21, 9 - 17 * e), look=dict(enter(f, 45, a=3, b=5), chroma=.002 + .03 * k, rays=.28, raycol='ffd76a', aim=(0, 7, 1.5), held=1, zoom=.05 * smooth(1 - f / 10)), focus=5)
    return draw, O


# ================================================================================================ Skyhop Tower
@shot(89, 'hop')
def hop():
    """Up the tower in the sky, block to block; it winds itself round the tower after him."""
    O, g = Wd.skyhop()
    P, Ba = Pepe('grit'), Baton()
    S = Serpent(R=1.25, n=56, seed=3)
    D = Wd.Portal(R=1.7, col='ff4a3a', col2='ffb06a', seed=3)
    G.lights((205, 46), (30, 24), (110, -10))
    H_ = Wd.HOPS
    ST = 9.0                                                       # frames a jump
    Pf = [Wd.Burst(12, [('ffffff', 0), ('ffe27a', 1)], seed=i, size=(.05, .16), name=f'pf{i}', floor=None, grav=3) for i in range(10)]

    def where(f):
        k = min(len(H_) - 2.001, max(0, f / ST))
        i = int(k)
        u = k - i
        a, b = Vector(H_[i]), Vector(H_[i + 1])
        w = min(1, max(0, (u - .18) / .72))
        p = a.lerp(b, w)
        p.z += 1.25 * math.sin(math.pi * w)
        d = b - a
        return p, math.degrees(math.atan2(d.x, d.y)), w, i

    def draw(f):
        q = f if f % 1 == 0 else f
        p, hd, w, i = where(f)
        n = where(min(99, f + ST * .5))[1]
        if 0 < w < 1:
            up = 1 - 2 * w
            A_ = B.arm(B.RA, (-.60, -.20, .55 + .3 * up), (-.35, -.35, .80)) + B.arm(B.LA, (.75, -.10, .35 + .3 * up), (.60, -.30, .55)) + [('LeftUpLeg', (.15, -.85, -.35 - .3 * up)), ('LeftLeg', (.05, .45, -.85)), ('RightUpLeg', (-.15, .30 * up, -.95)), ('RightLeg', (-.05, .75, -.55))]
            P.act(dict(clip=('run', 8), aims=A_, turn={'Spine': (14, 0, 0), 'Head': (-20 * up, 0, 0)}), tuple(p), hd, face='grit' if i % 2 else 'shout', roll=8 * math.sin(i * 2))
        else:
            P.act('land' if w <= 0 else 'crouch', tuple(p), hd, face='grit')
        Ba.hold(P, (-.2, 0, 1))
        R_ = 6.2
        tp = 28 + 55 * (f / ST - 1)                                # his way round the tower in degrees; it is always a sixth of a turn behind and comes closer
        lag = 64 - 22 * smooth(f / 88)
        sp = lambda s: Vector((math.cos(s / R_) * R_, math.sin(s / R_) * R_ + 1.2, 1.4 + 1.65 * (math.degrees(s / R_) + 32) / 55 - 2.6))
        S.go(sp, R_ * math.radians(tp - lag), f, jaw=.35 + .6 * (.5 + .5 * math.sin(f * .28)))
        for j, b in enumerate(Pf):
            b.go(Vector(H_[j]) + Vector((0, 0, .05)), f - (j * ST + 1.5), v=3.5, drag=3, life=16)
        e = f / 88
        zc = sum(where(min(95, max(0, f + k)))[0].z for k in range(-8, 9)) / 17
        a = math.radians(tp + 14 - 30 * e)
        r = 10.6 - 1.2 * math.sin(math.pi * e)
        D.go((0, -3.0, 24.3), 180 + 20, smooth((f - 60) / 12), f)
        return dict(cam=(Vector((math.cos(a) * r, 1.2 + math.sin(a) * r, zc + 4.4 - 1.6 * e)) + shake(f, .012), (p.x * .55, 1.2 + (p.y - 1.2) * .55, zc - .3), 20, -14 + 24 * e), look=dict(enter(f, 89, a=6, b=7), rays=.05), focus=9)
    return draw, O


# ================================================================================================ A Hundred Blades
@shot(67, 'ink')
def sam1():
    """A red sun. One swordsman stands in the grass and does not turn round. Pepe comes running past him; behind them the horizon moves."""
    O, go = Wd.blades()
    P, Ba = Pepe('shock'), Baton()
    L = crowd([dict(uid='samurai', h=1.95, clip='ualSword_Idle', at=(1.15, 1.6, 0), to=8)])
    S = Serpent(R=3.0, n=52, seed=3)
    way = curve([(-90, 92, 30), (-58, 88, 8), (-36, 82, 19), (-14, 76, 24), (6, 70, 13), (22, 62, 15), (16, 50, 20), (5, 42, 15), (3, 34, 7)])
    G.lights((20, 20), (350, 26), (200, 12))
    V = .15

    def draw(f):
        q = f // 2 * 2
        go(f)
        y = 7.4 - V * q
        if q < 46:
            run(P, q, (-.95, y, .0), 180 - 8, face='shock', lean=(16, 0, 0), head=(-8, 0, 0), v=1.4)
        else:
            k = smooth((q - 46) / 10)
            P.act('pant' if k > .6 else 'land', (-.95, 7.4 - V * 46, 0), 172 - 158 * k, face='grit')
        Ba.hold(P, (-.2, -.2, 1))
        step_crowd(L, f)
        S.go(way, 52 + 1.28 * f, f, jaw=.3 + .6 * smooth((f - 40) / 14))
        e = f / 66
        return dict(cam=((-.25 + .5 * e, -4.1 + .7 * e, .42 + .1 * e), (.35, 20, 5.6 - 1.2 * e), 19, 3 - 5 * e), look=enter(f, 67, a=6, b=1, go=False), focus=5)
    return draw, O


@shot(38, 'ink')
def sam2():
    """Close: the thumb pushes, the steel comes out, an eye opens over the collar."""
    O, go = Wd.blades()
    L = crowd([dict(uid='samurai', h=1.95, clip='ualSword_Block', at=(0, 1.6, 0), to=180)])
    g, _ = L[0]
    S = Serpent(R=3.0, n=40, seed=3)
    way = curve([(30, 70, 30), (16, 52, 24), (-4, 40, 16), (-6, 30, 9), (0, 24, 6.5), (0, 20, 6.0)])
    G.lights((222, 24), (15, 30), (110, 10))

    def draw(f):
        q = f // 2 * 2
        go(f)
        g.sleep(True)
        g.pose('ualSword_Block', max(0, q - 8) / 24 * .8, loop=False)
        g.place((0, 1.6, 0), 180 + 6)
        g.sleep(False)
        S.go(way, way.length - 15 + .25 * f, f, jaw=.5 + .4 * math.sin(f * .3))
        e = f / 37
        return dict(cam=(Vector((-.95 + .45 * e, -.55 + .25 * e, 1.25 + .2 * e)) + shake(f, .006), (.12, 1.7, 1.52), 30, -5 + 4 * e), look=dict(rays=.0 + .25 * smooth((f - 26) / 8), raycol='ffd8b0', aim=(0, 1.6, 1.6)), focus=2.3)
    return draw, O


@shot(67, 'ink')
def sam3():
    """One cut. Black, white, red - and the beast slides apart in two halves behind him."""
    O, go = Wd.blades()
    P, Ba = Pepe('shock'), Baton()
    L = crowd([dict(uid='samurai', h=1.95, clip='ualSword_Dash', at=(0, 0, 0), to=90)])
    g, _ = L[0]
    S = Serpent(R=2.3, n=40, seed=3)
    way = curve([(70, 62, 30), (52, 46, 24), (38, 32, 17), (26, 20, 8.5), (17, 12, 4.4), (8, 8.6, 3.5), (-2, 7.8, 3.3), (-16, 7.5, 3.3)])
    G.lights((222, 26), (350, 26), (150, 12))
    CUT_ = 24
    Bu = Wd.Burst(200, [('ff3a24', 1), ('1d1240', 0), ('35206e', 0), ('ffffff', 1), ('ff2f8e', 1)], seed=9, size=(.06, .5), up=1)
    sl = serpent.put('slash', serpent.boxes('slash', [('w', (0, 0, 0), (26, .05, .10), None), ('w', (0, .05, 0), (17, .05, .20), None)], dict(w=Wd.m('sl', 'ffffff', 27))), False)
    C0 = Vector((0, 7.6, 3.35))
    n = Vector((.16, -.10, 1)).normalized()

    def draw(f):
        q = f // 2 * 2
        b = f - CUT_
        go(f * (1 if b < 0 else .4))
        k = smooth((f - 13) / 10)
        g.sleep(True)
        if b < 0:
            g.pose('ualSword_Dash', .05 + max(0, q - 12) / 24, loop=False)
        else:
            g.pose('ualSword_Idle', (q - CUT_) / 24)
        g.place((-4.6 + 7.3 * k, 2.3, 0), 90 if b < 34 else 90 + 50 * smooth((f - CUT_ - 34) / 7))
        g.sleep(False)
        P.act('crouch', (-2.9, -.9, 0), 42, face='shock')
        Ba.hold(P, (-.2, .1, 1))
        S.go(way, way.length - 32 + 18.0 * smooth(f / CUT_) + .02 * max(0, b), f, jaw=.9 if b < 0 else .55, shake=1 if b < 0 else 3)
        a = max(0, b - 5)
        if a > 0:                                                  # everything above the cut slides off, everything below sinks
            for i, o in enumerate(S.objs):
                p = o.matrix_world.translation
                up = (p - C0).dot(n) > -.1 if (p - C0).length < 4.5 else i % 2 == 0
                v = .7 + .6 * ((i * 7) % 5) / 5
                d = (Vector((-.055, -.01, .030)) * a - Vector((0, 0, .0020)) * a * a if up else Vector((.05, 0, -.02)) * a - Vector((0, 0, .0016)) * a * a) * v
                o.matrix_world = Matrix.Translation(d) @ Matrix.Translation(p) @ Matrix.Rotation(.012 * a * v * (1 if up else -1), 4, 'Y') @ Matrix.Translation(-p) @ o.matrix_world
        Bu.go(C0, b - 4, v=13, bias=(0, -2, 3), drag=1.8)
        sl.hide_render = not 0 <= b < 8
        sl.matrix_world = Matrix.Translation(C0 + Vector((0, -2.6, -.2))) @ Matrix.Rotation(math.radians(-9), 4, 'Y') @ Matrix.Diagonal((1, 1, max(.05, 1.6 - .2 * b), 1))
        e = f / 66
        x = -1.6 + 2.0 * smooth((f - 11) / 14)
        return dict(cam=(Vector((x + .3 * e, -4.9 + .5 * e, .62)) + shake(f, .08 * math.exp(-max(0, b) / 4) if b >= 0 else 0), (x * .6, 7, 2.75), 21, -5 + 9 * e), look=dict(enter(f, 67, a=1, b=7), invert=1.0 if b in (0, 1) else 0, duo=('0c0408', 'ffe8d0', 'ff3a24') if b in (2, 3, 4) else None, rays=.5 * math.exp(-max(0, b) / 6) if b >= 0 else 0, raycol='ffffff', aim=tuple(C0), zoom=.04 if 13 < f < 24 else 0), focus=5)
    return draw, O
