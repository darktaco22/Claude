# The adventure (ADVENTURE.md), read by film.py after the older shots: Pepe wants to go home, and helps in one game after another. No Glitch.
GAMES_ = [('8adf6a', 'arcadia'), ('3dffa0', 'baton'), ('ffc83a', 'desert'), ('37e0ff', 'race'), ('ff8a3a', 'war'), ('ff6ac0', 'skyhop'), ('ff3a24', 'blades'), ('b8ff6a', 'temple'), ('ffb02e', 'ember')]
HOMEC = 'b06aff'


class Chick:
    """The smallest chicken of the desert. It lives on the brim of his hat from then on."""

    def __init__(s, h=.34):
        s.g = Gu.Guest('o/chicken', h=h, idm=5, smooth=3)
        for o in s.g.meshes:
            G.proxy(o, 0, 0)

    def ride(s, P, f, look=0.0, hop=0.0):
        """On the hat: nods on every step, half a beat late."""
        a, b, M = bone(P, 'Head')
        R_ = P.t.root.matrix_world.to_3x3().normalized()
        u = (b - a).normalized()
        q = f
        p = a + u * CH[2] + R_ @ Vector((CH[0], CH[1], 0)) + Vector((0, 0, .03 * abs(math.sin(q * .45)) + hop))
        d = R_ @ Vector((0, -1, 0))
        s.g.sleep(True)
        s.g.place(p, math.degrees(math.atan2(d.x, d.y)) + look + 8 * math.sin(q * .21), 6 * math.sin(q * .9), 8 * math.sin(q * .45 + 1))
        s.g.sleep(False)


CH = (.27, -.20, .30)


class Lights:
    """What the games gave him: one glowing cube for each, circling him. go(P, f, n): the first n of them."""

    def __init__(s, n=9, k=.8):
        s.L = []
        for i, (c, _) in enumerate(GAMES_[:n]):
            M = dict(a=Wd.m('lt_' + c, c, 27), w=Wd.m('bn_w2', 'ffffff', 27))
            s.L.append(serpent.put(f'light{i}', serpent.boxes('light', [('a', (0, 0, 0), (1, 1, 1), None), ('a', (0, 0, 0), (1, 1, 1), serpent.ry(.785)), ('w', (0, 0, 0), (.62, 1.04, .62), None)], M), False))
        s.k = k
        Wd.LOOSE.extend(s.L)

    def spot(s, i, n, c, f, r=.86):
        a = 2 * math.pi * i / max(n, 3) + f * .085
        return Vector(c) + Vector((math.cos(a) * r, math.sin(a) * r, .72 + .16 * math.sin(a + 1) + .04 * math.sin(f * .2 + i * 2)))      # round his belt: never over the face

    def go(s, c, f, n, gone=(), at=None, size=.12):
        """c: his feet. at: {i: point} for lights that are somewhere else."""
        for i, o in enumerate(s.L):
            p = (at or {}).get(i)
            on = (i < n and i not in gone) or p is not None
            o.hide_render = not on
            p = p if p is not None else s.spot(i, n, c, f)
            o.matrix_world = Matrix.Translation(p) @ Matrix.Rotation(f * .12 + i, 4, 'Z') @ Matrix.Rotation(.6, 4, 'X') @ Matrix.Scale(size * s.k * (1 + .12 * math.sin(f * .5 + i)), 4)


class Trail:
    """Small sparks left by a light on its way."""

    def __init__(s, col, n=16, name='tl'):
        M = {col: Wd.m('lt_' + col, col, 27)}
        me = serpent.boxes('trail', [(col, (0, 0, 0), (1, 1, 1), None)], M)
        s.L = [serpent.put(f'{name}{i}', me, False) for i in range(n)]

    def go(s, way, f):
        """way(f): where the light is at frame f, None before it starts."""
        for i, o in enumerate(s.L):
            p = way(f - .7 * (i + 1))
            o.hide_render = p is None
            if p is not None:
                o.matrix_world = Matrix.Translation(Vector(p) + Vector((.07 * math.sin(i * 2.4 + f), .07 * math.cos(i * 3.1), .07 * math.sin(i * 1.7) - .004 * i * i))) @ Matrix.Rotation(i + f * .2, 4, 'X') @ Matrix.Scale(.05 * (1 - i / len(s.L)), 4)


def give(a, b, t0, t1, up=.9):
    """A light's flight from a to b (points or functions of f) between two frames."""
    def w(f):
        if f < t0:
            return None
        u = smooth((f - t0) / (t1 - t0))
        p, q = (Vector(x(f) if callable(x) else x) for x in (a, b))
        return p.lerp(q, u) + Vector((0, 0, up * math.sin(math.pi * u)))
    return w


DOOR = Vector((0, -12.5, 0))


class Door:
    """The way home: a gate on the promenade with the sign of his own game, nine lamps for nine games and a big one on top."""

    def __init__(s, at=DOOR):
        M = dict(a=Wd.m('dr_a', '4a3c9a', 22, grain=True), b=Wd.m('dr_b', '33286e', 22, grain=True), g=Wd.m('dr_g', 'ffc83a', 22), off=Wd.m('dr_off', '1c1540', 22), sg=Q.mat('dr_sign', idm=27, tex='ml_s24'))
        L = []
        for k in (-1, 1):
            for i in range(9):
                L.append(('a' if i % 2 else 'b', (k * 2.25, 0, .3 + i * .6), (.95 - .03 * (i % 2), 1.0, .58), None))
            L += [('g', (k * 2.25, 0, 5.5), (1.15, 1.2, .24), None), ('g', (k * 2.25, 0, .1), (1.25, 1.3, .22), None)]
        L += [('b', (0, -.20, .09), (3.52, 1.60, .18), None), ('a', (0, -.20, .19), (3.52, 1.60, .03), None), ('g', (0, -1.0, .17), (3.52, .05, .07), None)]      # one broad step: he sits on it, and it lifts him to the gate
        L += [('a', (0, 0, 5.2), (5.0, .9, .9), None), ('b', (0, 0, 5.85), (3.9, .8, .5), None), ('g', (0, 0, 6.2), (1.5, .8, .3), None)]
        s.P = [Vector((k * 2.25, -.56, .9 + 1.45 * i)) for k in (-1, 1) for i in range(3)] + [Vector((x, -.50, 5.2)) for x in (-1.5, 0, 1.5)]
        s.P = [s.P[i] for i in (0, 3, 1, 4, 2, 5, 6, 8, 7)]
        s.top = Vector((0, -.1, 6.85))
        L += [('off', p + Vector((0, .05, 0)), (.50, .16, .50), None) for p in s.P] + [('off', s.top, (.8, .8, .8), serpent.ry(.785))]
        s.o = [serpent.put('door', serpent.boxes('door', L, M))]
        s.lamp = []
        for i, p in enumerate(s.P):
            c = GAMES_[i][0]
            s.lamp.append(serpent.put(f'lamp{i}', serpent.boxes('lamp', [('a', (0, 0, 0), (.56, .22, .56), None), ('w', (0, -.02, 0), (.34, .24, .34), None)], dict(a=Wd.m('lt_' + c, c, 27), w=Wd.m('bn_w2', 'ffffff', 27))), False))
        s.big = serpent.put('lampbig', serpent.boxes('lampbig', [('a', (0, 0, 0), (.88, .88, .88), serpent.ry(.785)), ('w', (0, -.1, 0), (.6, .76, .6), serpent.ry(.785))], dict(a=Wd.m('lt_' + HOMEC, HOMEC, 27), w=Wd.m('bn_w2', 'ffffff', 27))), False)
        q = mall.Quads()
        q.quad('pic', (0, .15, 2.4), Vector((1, 0, 0)), Vector((0, 0, 1)), 3.6, 4.8, (.12, 0, .88, 1))
        q.quad('sg', (0, -.47, 5.85), Vector((1, 0, 0)), Vector((0, 0, 1)), 3.5, .46)
        s.q = q.done(dict(pic=Q.mat('dr_pic', idm=22, tex='ml_home'), sg=M['sg']))
        for o in s.o + s.lamp + [s.big] + s.q:
            o.matrix_world = Matrix.Translation(at)
        s.at = Vector(at)
        s.Po = Wd.Portal(R=1.75, col=HOMEC, col2='ffffff', seed=3)

    def go(s, f, on=(), top=0.0, open_=0.0):
        """on: {lamp: brightness 0..1}."""
        if isinstance(on, list):
            on = dict(enumerate(on))
        for i, o in enumerate(s.lamp):
            k = (on.get(i, 0) if isinstance(on, dict) else 1.0 * (i in on))
            o.hide_render = k <= .03
            o.matrix_world = Matrix.Translation(s.at + s.P[i]) @ Matrix.Scale(max(.01, min(1, k) + .25 * max(0, k - 1)), 4)
        s.big.hide_render = top <= .03
        s.big.matrix_world = Matrix.Translation(s.at + s.top) @ Matrix.Scale(max(.01, top), 4)
        s.Po.go(s.at + Vector((0, .05, 2.45)), 180, open_, f)


def was(kind, f, hold=5, out=10, at=(.5, .5), **kw):
    """A world is entered in its own hand: drawn in `kind` first, then the torn edge runs back and our painting is there."""
    return None                                                      # off since 2027-01-01 (the user): a whole picture that switches style reads as a filter, not as a story
    k = 1.0 if f < hold else 1 - smooth((f - hold) / out)
    return dict(kind=kind, k=k, at=at, lights=kw.pop('lights', False), kw=kw) if k > 0 else None


def flash(kind, f, t0, n=4, at=(.5, .5), out=3, **kw):
    """The same for a blow or a catch in the middle of a shot."""
    k = 0 if f < t0 else 1.0 if f < t0 + n else 1 - (f - t0 - n + 1) / (out + 1)
    return dict(kind=kind, k=k, at=at, lights=kw.pop('lights', False), kw=kw) if k > 0 else None


STAND = lambda q, head=(0, 0, 0), spine=(0, 0, 0): B.pz('idle', 10 + q * .5, B.IDLE, head, spine)
WALK = lambda q, t0, head=(0, 0, 0): B.pz('walk', 1 + ((q - t0) * 1.25) % 29, (), head, (0, 0, 0))


def hero(h=45, k=34, fill=(20, 30), third=(110, 8)):
    G.lights((180 + h, k), fill, third)


# ================================================================================================ the door home
@shot(78, 'mall')
def door1():
    """At the end of the promenade: the sign of his own game. He runs the last steps. The gate is dark, all its lamps are out."""
    O = hall()
    P, D = Pepe('happy'), Door()
    L = crowd([dict(uid=AR + 'merchant', h=1.6, clip='walk', at=(-3.1, -22, 0), to=180, go=1), dict(uid='samurai', h=1.95, clip='ualWalk_Loop', at=(3.3, -15, 0), to=180, go=1)])
    G.lights((205, 40), (20, 30), (110, 8))
    V = .105

    def draw(f):
        q = f // 2 * 2
        y = -24.5 + V * min(q, 62)
        D.go(f)
        if q < 62:
            run(P, q, (0, y, 0), 0, face='happy', lean=(6, 0, 0), head=(-10, 0, 0), v=1.25)
        else:
            k = smooth((q - 62) / 8)
            P.act(STAND(q, (-16 * k, 0, 0)), (0, -24.5 + V * 62, 0), 0, face='happy')
        step_crowd(L, f)
        e = smooth(f / 77)
        return dict(cam=((1.5 - .9 * e, -28.2 + 5.2 * e, .75 + .15 * e), (0, -13 + .5 * e, 2.9 + .35 * e), 21 + 2 * e, -4 + 4 * e), focus=6)
    return draw, O


@shot(112, 'mall')
def door2():
    """His hand on the dark picture. Nothing. His shoulders drop - and then there is warm light on his cheek, from the right."""
    O = hall()
    P, D = Pepe('happy'), Door()
    G.lights((330, 26), (140, 30), (250, 10))
    Y = DOOR.y - 1.05

    def draw(f):
        q = f // 2 * 2
        D.go(f)
        for o in D.o + D.q:                                         # we look through it at him
            o.hide_render = True
        u = smooth((q - 8) / 10) * (1 - smooth((q - 58) / 10))
        tap = .10 * max(0, math.sin((q - 24) * .8)) if 24 < q < 44 else 0
        sad = smooth((q - 50) / 10) * (1 - smooth((q - 80) / 8))
        tr = smooth((q - 80) / 8)
        P.act(B.pz('idle', 10 + q * .4, B.arm(B.RA, (-.30 * u - .2, -.80 * u, -.95 + 1.1 * u), (-.05, -.95 * u - .1 - tap, .25 * u - .9 * (1 - u))) + B.arm(B.LA, (.22, .05, -.98), (.10, -.25, -.95)), (7 * sad - 8 * (1 - sad), 0, -38 * tr), (8 * sad, 0, -10 * tr), (0, 0, -.03 * sad)), (0, Y, 0), 0 + 10 * tr, face='happy' if q < 30 else 'blink' if q in (30, 31, 72, 73) else 'calm' if q < 50 else 'side' if q < 74 else 'smile_o')
        w = smooth((f - 76) / 16)
        G.lights((330 - 236 * w, 26 + 4 * w), (140, 30), (250, 10))
        e = smooth(f / 111)
        return dict(cam=((-.9 + .55 * e, Y + 3.3 - .5 * e, 1.02 + .08 * e), (.05, Y, 1.40), 29 + 3 * e, 3 - 3 * e), look=dict(key=MIXC('ffd9a0', 'fff0c0', w), rays=.10 * w, raycol='fff0b0', at=(.05, .35)), focus=3)
    return draw, O


# ================================================================================================ Arcadia: the balloon
class Balloon:
    """A hot-air balloon that has got away with the little rabbit in it."""

    def __init__(s, h=6.0):
        s.g = Gu.Guest('o/bt_hot-air-balloon', h=h, idm=22, smooth=3)
        s.b = crowd([dict(uid=AR + 'bunny', h=1.15, clip='wave', at=(0, 0, 0), to=180, fps=40)])
        s.r = serpent.put('rope', serpent.boxes('rope', [('r', (0, 0, -.5), (.05, .05, 1.0), None)], dict(r=Wd.m('rp', 'ffe8c0', 22))), False)
        s.h = h

    def go(s, p, f, to=180, sway=1.0, bunny=True):
        q = f // 2 * 2
        rx_, ry_ = 5 * sway * math.sin(q * .11), 6 * sway * math.sin(q * .083 + 1)
        s.g.place(p, 20 + f * .15, rx_, ry_)
        if bunny:
            s.b[0][1].update(at=tuple(Vector(p) + Vector((0, 0, BK))), to=to)
            step_crowd(s.b, f)

    def rope(s, p, l, lean=(0, 0)):
        d = Vector((lean[0], lean[1], -1)).normalized()
        s.r.matrix_world = Matrix.Translation(p) @ (-d).to_track_quat('Z', 'Y').to_matrix().to_4x4() @ Matrix.Diagonal((1, 1, l, 1))
        return Vector(p) + d * l


BK = .62


@shot(70, 'arc2')
def leap():
    """Through the hole in the wall into the grass. The girl in the red hood points up: the balloon is off, and the little one is in it."""
    H, props, hgt, gx, y0 = meadow()
    P, Bl = Pepe('shock'), Balloon()
    at = (gx + 3.9, y0 - 1.7)
    L = crowd([dict(uid=AR + 'redhood', h=1.3, clip='wave', at=(*at, hgt(*at)), to=60, fps=36), dict(uid=AR + 'fox', h=1.2, clip='laugh', at=(gx + 5.2, y0 + 2.0, hgt(gx + 5.2, y0 + 2.0)), to=80)])
    G.lights((215, 42), (70, 30), (160, 15))
    J = [(0, (1.2, y0 + .1, .35)), (12, (4.2, y0, 1.15)), (24, (gx + 2.0, y0 - .2, .05))]

    def draw(f):
        q = f // 2 * 2
        if q < 24:
            p = path(J, q)
            P.act(dict(clip=('run', 8), aims=B.REACH[1] + B.LEGS, turn={'Spine': (18, 0, 0), 'Head': (-20, 0, 0)}), tuple(p), 90, face='shout', pitch=8 - 8 * q / 24)
        else:
            k = smooth((q - 30) / 10)
            X = (gx + 2.0, y0 - .2, hgt(gx + 2.0, y0 - .2))
            P.act('land', X, 90, face='grit') if q < 31 else P.act(STAND(q, (-30 * k, 0, 0), (-8 * k, 0, 0)), X, 78, face='shock')
        step_crowd(L, f)
        bp = Vector((gx + 8.0 + .035 * f, y0 + 1.4 + .012 * f, 1.5 + .045 * f))
        Bl.go(bp, f, 250)
        e = smooth(f / 69)
        return dict(cam=((gx - 1.4 + .5 * e, y0 - 2.5 + .3 * e, .85 + .1 * e), (gx + 5.5, y0 + .7, 1.7 + 1.6 * e), 20, 5 - 8 * e), look=dict(white=max(0, 1 - f / 5) * .9, style=was('water', f, 16, 14, (.35, .6))), focus=5)
    return draw, keep(H)


@shot(67, 'arc2')
def arc1():
    """After it, flat out over the meadow, the girl beside him; the shadow of the balloon runs ahead of them."""
    H, props, hgt, gx, y0 = meadow()
    P, Bl = Pepe('grit'), Balloon()
    V = .165
    rh = lambda q: Vector((gx + 2.6 + V * q, y0 - 1.5, 0))
    L = crowd([dict(uid=AR + 'redhood', h=1.35, clip='walk', fps=54, way=lambda q: (rh(q) + Vector((0, 0, hgt(*rh(q)[:2]))), 90, 10, 0))])
    G.lights((215, 42), (70, 30), (160, 15))

    def draw(f):
        q = f // 2 * 2
        x = gx + 2.2 + V * q
        run(P, q, (x, y0 + .25, hgt(x, y0 + .25)), 90, face='grit' if f < 40 else 'shout', lean=(14, 0, 0), head=(-24, 0, 0), v=1.5)
        step_crowd(L, f)
        xf = gx + 2.2 + V * f
        Bl.go(Vector((xf + 5.6 - 1.0 * f / 66, y0 + 1.5 - .8 * f / 66, 2.5 + .35 * math.sin(f * .07) + hgt(xf + 5, y0))), f, 270)
        e = f / 66
        return dict(cam=(Vector((xf - 3.1 + .5 * e, y0 - 2.6 + 1.0 * e, .65 + hgt(xf - 3, y0 - 2))) + shake(f, .010), (xf + 3.2, y0 + .6, 2.35), 18, -6 + 9 * e), look=dict(zoom=.018, held=1, aim=(xf + 7, y0 + 1, 2.5)), focus=4)
    return draw, keep(H)


@shot(67, 'arc2')
def arc2():
    """Off the top of the rise, into the air, time stretches - and his hand closes round the rope."""
    H, props, hgt, gx, y0 = meadow()
    P, Bl = Pepe('shout'), Balloon()
    G.lights((215, 40), (40, 26), (110, 15))
    clk = lambda f: f if f < 12 else 12 + (f - 12) * .42 if f < 44 else 25.4 + (f - 44)
    X0, Y = gx + 14.0, y0 + .4
    CATCH = 25
    Bu = Wd.Burst(40, [('7cc24a', 0), ('ffe07a', 1), ('ff8ab0', 1)], seed=5, size=(.04, .12))

    def draw(f):
        t = clk(f)
        q = clk(f // 2 * 2)
        u = min(1, q / CATCH)
        b = max(0, t - CATCH)
        bp = Vector((X0 + 4.3 + .012 * t, Y, 4.3 - .9 * smooth(b / 20)))
        Bl.go(bp, f, 245, sway=.5)
        end = Bl.rope(bp + Vector((0, 0, .1)), 1.35, (-.25 + .1 * math.sin(t * .2), 0))
        if u < 1:
            hand = Vector((X0 + 4.3 * u, Y, hgt(X0, Y) + 1.9 * math.sin(math.pi * .5 * u) ** 1.0))
            goal = Vector((end.x - .42, Y, end.z - 1.72))
            p = hand.lerp(goal, smooth((u - .5) / .5))
        else:
            p = Vector((end.x - .42, Y, end.z - 1.72))
        r = smooth(u * 1.3)
        A_ = B.arm(B.RA, (-.15, -.55 + .1 * r, .2 + .8 * r), (.05, -.45 + .2 * r, .4 + .6 * r)) + B.arm(B.LA, (.55, .2, .1 + .3 * r), (.45, -.3, .5)) + [('LeftUpLeg', (.15, -.75 + .4 * (b > 0), -.5)), ('LeftLeg', (.05, .5, -.8)), ('RightUpLeg', (-.1, .45, -.9)), ('RightLeg', (-.05, .85, -.5))]
        P.act(dict(clip=('run', 8), aims=A_, turn={'Spine': (10, 0, 0), 'Head': (-34, 0, 0)}), tuple(p), 90, face='shout' if b < 6 else 'smile', pitch=14 * (1 - r), roll=5 * math.sin(t * .2))
        Bu.go((X0, Y, hgt(X0, Y)), t - 1, v=5)
        e = f / 66
        return dict(cam=(Vector((X0 + 2.0 + 1.0 * e, Y - 5.4 + .5 * e, 1.5 + .5 * e)), (X0 + 2.0 + 1.5 * smooth(f / 40), Y, p.z + 1.15 + .9 * smooth(f / 40)), 20, 7 - 9 * e), look=dict(style=flash('pop', f, 43, 5), echo=dict(v=(-.055, .035), k=.8) if 10 < f < 43 else None, rays=.22 * smooth((f - 12) / 6) * (1 - smooth((f - 44) / 8)), raycol='fff6c8', aim=tuple(end), held=1), focus=5)
    return draw, keep(H)


@shot(96, 'arc2')
def arc3():
    """Down again. The two hug; and out of the girl's hands comes a small green light, for him."""
    H, props, hgt, gx, y0 = meadow()
    P, Bl, Li = Pepe('smile'), Balloon(), Lights(1)
    X, Y = gx + 9.5, y0 - .6
    Z0 = hgt(X, Y)
    L = crowd([dict(uid=AR + 'redhood', h=1.3, clip='talkstand', at=(X + 1.45, Y + .30, Z0), to=248), dict(uid=AR + 'bunny', h=1.0, clip='wave', at=(X + 1.75, Y - .55, Z0), to=285, fps=36)])
    G.lights((215, 42), (50, 30), (110, 15))
    Tr = Trail('8adf6a')
    w = give((X + 1.15, Y + .2, Z0 + .95), lambda f: Li.spot(0, 1, (X - .35, Y, Z0), f), 30, 58, .15)

    def draw(f):
        q = f // 2 * 2
        k = smooth((q - 40) / 10)
        P.act(STAND(q, (8 - 16 * k, 0, -6 + 14 * math.sin((q - 50) / 12) * (q > 58)), (0, 0, 0)), (X - .35, Y, Z0), 90, face='smile' if q < 30 else 'smile_o' if q < 66 else 'blink' if q in (66, 67) else 'happy')
        step_crowd(L, f)
        Bl.go(Vector((X + 4.5, Y + 3.0, Z0 - .05)), f, 200, sway=.1, bunny=False)
        p = w(f)
        Li.go((X - .35, Y, Z0), f, 1, at={0: p} if p is not None and f < 58 else {}, gone=() if f >= 30 else (0,))
        Tr.go(lambda t: w(t) if t < 62 else None, f)
        e = smooth(f / 95)
        return dict(cam=((X + .35 - .25 * e, Y - 3.7 + .5 * e, Z0 + 1.15), (X + .55, Y, Z0 + 1.12), 27 + 2 * e, 2 - 2 * e), look=dict(style=dict(kind='water', k=smooth((f - 30) / 14) * (1 - smooth((f - 64) / 14)), at=(.5, .6))), focus=4)
    return draw, keep(H)


# ================================================================================================ Baton Factory
@shot(56, 'bat')
def bat1():
    """A plan on blue paper turns into a factory. Presses slam, sparks fly, somebody is shouting for help down the line: he runs."""
    O, go = Wd.factory()
    P, Li = Pepe('shock'), Lights(1)
    D = Wd.Portal(R=2.0, col='59ffd0', seed=3)
    G.lights((196, 52), (20, 30), (100, 10))
    Sp = [Wd.Burst(26, [('ffd76a', 1), ('ff8a2e', 1), ('ffffff', 1)], seed=i, size=(.03, .09), name=f'sp{i}', floor=1.3) for i in range(3)]
    V = .21

    def draw(f):
        q = f // 2 * 2
        y = lambda k: 27 - V * k * 1.25
        go(f)
        p = (.25 * math.sin(q / 6), y(q), 1.3)
        run(P, q, p, 180, face='shock' if f > 22 else 'grit', lean=(18, 0, 0), head=(-10, 0, 0), v=1.5)
        Li.go(p, f, 1)
        D.go((0, 30.0, 3.1), 180, 1 - smooth((f - 30) / 8), f)
        for i, s in enumerate(Sp):
            s.go(((-1.6, 1.7, -1.5)[i], (20, 11, 20)[i], 1.9), (f - (3, 15, 34)[i]), v=7, drag=2)
        e = f / 55
        return dict(cam=(Vector((1.5 - 2.2 * e, y(f) - 3.7 - .5 * smooth((f - 40) / 10), 1.75 + .2 * e)) + shake(f, .02), (.1, y(f) + 3, 2.9), 18, -8 + 13 * e), look=dict(style=was('blueprint', f, 12, 14, (.5, .45)), held=1, zoom=.012), focus=4)
    return draw, O


def grounded(P, pose, pos, h):
    """A low pose put ON the floor: posed once, its lowest point measured, lifted (or let down) to the floor's height."""
    P.act(pose[0], pos, h, face=pose[1])
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    lo = 1e9
    for o in P.t.meshes:
        if o.hide_render:
            continue
        e = o.evaluated_get(dg)
        M, me = e.matrix_world, e.to_mesh()
        v = np.empty(len(me.vertices) * 3, np.float32)
        me.vertices.foreach_get('co', v)
        if len(v):
            lo = min(lo, float((v.reshape(-1, 3) @ np.array(M)[2, :3] + M[2][3]).min()))
        e.to_mesh_clear()
    P.act(pose[0], (pos[0], pos[1], pos[2] + pos[2] - lo), h, face=pose[1])


@shot(67, 'bat')
def bat3():
    """The boss himself, his foot caught in the belt, and the press coming down. A shoulder, a slide, sparks: nobody under it."""
    O, go = Wd.factory()
    P, Li = Pepe('shout'), Lights(1)
    L = crowd([dict(uid='baton', h=1.55, clip='ualFixing_Kneeling', at=(0, 11, 1.3), to=180)])
    bt = L[0][0]
    go(0)
    hd = next(o for o in bpy.data.objects if o.name.startswith('phead') and abs(o.location.y - 11) < .6)
    for o in bpy.data.objects:                                     # the press between the lens and them would cut his head off
        if o.name.startswith(('phead', 'pframe')) and o.location.y < 3:
            o.hide_render = o.hide_viewport = True
    G.lights((208, 46), (30, 32), (100, 10))
    Sp = Wd.Burst(130, [('ffd76a', 1), ('ff8a2e', 1), ('ffffff', 1)], seed=4, size=(.03, .11), floor=1.3, up=.8)
    HIT, SLAM = 22, 31

    def draw(f):
        q = f // 2 * 2
        go(f * .5)
        z = 4.6 - .35 * smooth(f / 20) - 2.3 * max(0, min(1, (f - SLAM + 6) / 6)) ** 2
        hd.location = (0, 11, z)
        s = 5.4 * (1 - math.exp(-max(0, q - HIT) / 6))
        by = 11 - s
        bt.sleep(True)
        if q < HIT:
            bt.pose('ualFixing_Kneeling', q / 24 * 1.8)
        elif q < 44:
            bt.pose('ualFixing_Kneeling', q / 24 * 1.8)
        elif q < 48:
            bt.pose('ualCrouch_Idle_Loop', q / 24)
        else:
            bt.pose('ualIdle_Loop', q / 24)
        bt.place((-.45 - .35 * smooth((q - 40) / 8), by - .35, 1.3), 180 if q < HIT else 180 - 24 * smooth((q - 44) / 6))
        bt.sleep(False)
        if q < HIT:
            py = 18.5 - (18.5 - 11.9) * (q / HIT)
            run(P, q, (.45, py, 1.3), 180, face='shout', lean=(20, 0, 0), head=(-14, 0, 0), v=1.7)
        else:
            u = smooth((q - 40) / 10)
            push = B.arm(B.RA, (-.20, -.95, .10), (-.05, -.99, .15)) + B.arm(B.LA, (.20, -.95, .10), (.05, -.99, .15))
            x = .45 + .35 * u
            sl = dict(clip=('ready', 6), aims=push + poses.WIDE, turn={'Spine': (-12, 0, 0), 'Head': (6, 0, 0)}, hips=(0, 0, -.16))      # he skids on both feet, pushing
            up = dict(clip=('ready', 6), aims=B.arm(B.RA, (-.50, -.35, -.65), (-.15, -.75, .25)) + B.arm(B.LA, (.60, -.30, -.50), (.35, -.55, .55)) + poses.WIDE, turn={'Spine': (4, 0, 0), 'Head': (-8, 0, 16)}, hips=(0, 0, -.08))
            grounded(P, (sl, 'grit') if q < 46 else (up, 'shock'), (x, by + .75, 1.3), 180 - (14 * u if q >= 46 else 0))
        Li.go((.45, by + .75, 1.3), f, 1, gone=() if f > 46 else (0,))
        Sp.go((0, 10.2, 2.0), f - SLAM, v=11, bias=(0, -7, 1), drag=1.6)
        e = f / 66
        b = max(0, f - SLAM)
        k = .16 * math.exp(-b / 5) if f >= SLAM else .0
        zoom_ = smooth((f - HIT) / 8)
        return dict(cam=(Vector((1.9 - 3.1 * e, 7.0 - 5.0 * zoom_, 1.85 - .2 * e)) + shake(f, k), (0, 10.6 - 2.5 * zoom_, 2.35), 24, 8 - 12 * e), look=dict(style=flash('pop', f, SLAM, 4, cols=('3dffa0', 'ff8a2e', '0c2a2a')), invert=0, chroma=.006 * math.exp(-b / 4) if f >= SLAM else 0, echo=dict(v=(.01, -.05), k=.8, cols=('3dffa0', 'ffc83a', 'ff8a2e')) if HIT <= f < SLAM else None, rays=.3 if HIT <= f < SLAM else 0, aim=(0, 9, 2.4)), focus=5)
    return draw, O


_bat2 = SHOTS['bat2'][0]


@shot(45, 'bat')
def bat2():
    """The boss knows how to say thank you: he throws him a baton. It turns over and over, Pepe has it - and it lights up."""
    dr, O = _bat2()

    def draw(f):
        r = dr(f)
        r['look'].pop('white', None)
        r['look'].update(style=flash('pop', f, 25, 5, cols=('b8ffb0', '12b06a', '0c2a2a')))
        return r
    return draw, O


# ================================================================================================ the desert: Dune Rampage and Chicken Shooter
class Hens:
    def __init__(s, spec, seed=3):
        """spec: [(x, y, size)]"""
        s.sp = spec
        s.C = [Gu.Guest('o/chicken', h=k, idm=3 + i % 9, smooth=3) for i, (x, y, k) in enumerate(spec)]
        for c in s.C:
            for o in c.meshes:
                G.proxy(o, 0, 0)

    def go(s, f, where, to=180):
        """where(i, x, y) -> ground point; they waddle and hop, each on its own beat."""
        q = f // 2 * 2
        for i, (x, y, k) in enumerate(s.sp):
            w = q * .55 + i * 1.7
            p = Vector(where(i, x, y)) + Vector((.1 * math.sin(w), 0, .22 * k * abs(math.sin(w))))
            s.C[i].place(p, to if not callable(to) else to(i), 9 * math.sin(w * 2), 9 * math.cos(w))


@shot(50, 'dune')
def race1():
    """The cowboy's whole flock has bolted. The red truck leaves the ramp over our heads, hens in the air on both sides, Pepe on the back."""
    O, h = Wd.dunes()
    T = Truck()
    P, Ba, Li = Pepe('shout'), Baton(), Lights(2)
    g = random.Random(8)
    HN = Hens([(s * g.uniform(3.2, 6.2), g.uniform(-3, 5), g.uniform(.6, .95)) for i in range(5) for s in (-1, 1)])
    G.lights((215, 26), (20, 22), (110, 10))
    Du = Wd.Burst(150, [('e8a04a', 0), ('ffc878', 0), ('ffe6b0', 1), ('c4704a', 0)], seed=3, size=(.06, .45), floor=-3, up=.9)
    Fe = Wd.Burst(60, [('ffffff', 0), ('fff2e0', 0)], seed=7, size=(.05, .14), floor=None, up=1.4, grav=.8, name='fe')

    def draw(f):
        s_ = f if f < 18 else 18 + (f - 18) * .56                     # time stretches at the top
        y = 21 - .80 * s_
        a_ = max(0, (12.6 - y) / 19.2)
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
        Li.go(bed, f, 2)
        HN.go(f, lambda i, x, dy: (x, y + dy - .06 * f, max(h(x, y + dy), z + .2 + 1.3 * math.sin(i * 1.9) * smooth(a_ * 2))))
        Du.go((0, 12.4, 3.6), s_ - 10, v=10, bias=(0, -4, 3))
        Fe.go((-3.4, 9, 5), f - 14, v=6, drag=2)
        e = f / 49
        return dict(cam=(Vector((6.4 - 1.0 * e, y + 3.4 - 4.0 * e, max(z + 1.1, h(6.4, y + 2) + 1.0))) + shake(f, .015), (.1, y + .6, z + 1.55), 20, 10 - 17 * e), look=dict(style=was('wood', f, 7, 9, (.4, .5), cols=('4a1230', 'e0522e', 'ffb84a', 'fff0c0')), zoom=.02 + .02 * e, aim=(0, y, z + 1), held=1, rays=.10), focus=8)
    return draw, O


@shot(67, 'dune')
def chick():
    """If you cannot catch a hen, ride one: Pepe on the biggest, the whole flock falls in behind him."""
    O, h = Wd.dunes()
    P, Ba, Li = Pepe('shout'), Baton(), Lights(2)
    g = random.Random(3)
    HN = Hens([(0, 0, 2.3)] + [(s * (1.6 + 1.3 * (i // 2)) + g.uniform(-.3, .3), g.uniform(-.4, 4.8) + .5 * (i // 2), g.uniform(.7, 1.15)) for i in range(11) for s in ((-1, 1)[i % 2],)])
    L = crowd([dict(uid='cowboy', h=1.7, yaw=-90, clip='preset:biped:idle', at=(-3.1, -38, 0), to=150)])
    T = Truck()
    G.lights((215, 30), (20, 22), (110, 10))
    Fe = Wd.Burst(70, [('ffffff', 0), ('fff2e0', 0), ('ffd76a', 1)], seed=7, size=(.05, .18), floor=None, up=1.4, grav=1.5)
    V, Y0 = .27, -18

    def draw(f):
        q = f // 2 * 2
        y = Y0 - V * f
        HN.go(f, lambda i, x, dy: (x, y + dy, h(x, y + dy)))
        w = q * .55
        seat = Vector((0, y + .25, h(0, y) + .22 * 2.3 * abs(math.sin(w)) + 1.62))
        A_ = B.arm(B.RA, (-.50, -.10, .75), (-.25, -.2, .95)) + B.arm(B.LA, (.35, -.75, -.45), (.05, -.9, -.35)) + [('LeftUpLeg', (.80, -.45, -.35)), ('LeftLeg', (.15, -.1, -.98)), ('RightUpLeg', (-.80, -.45, -.35)), ('RightLeg', (-.15, -.1, -.98))]
        P.act(dict(clip=('ready', 6), aims=A_, turn={'Spine': (10 + 6 * math.sin(w * 2), 0, 0), 'Head': (-12, 0, 0)}), tuple(seat - Vector((0, 0, .62))), 180, face='shout' if f % 40 < 26 else 'happy')
        Ba.hold(P, (-.3, .1, 1))
        Li.go(seat - Vector((0, 0, .6)), f, 2)
        T.place((-4.6, y + 7.5, h(-4.6, y + 7.5)), 180, 2 * math.sin(f), 2 * math.sin(f * .7))
        L[0][1]['at'] = (-4.5, y + 6.1, h(-4.6, y + 7.5) + 1.0)
        L[0][1]['to'] = 150
        step_crowd(L, f)
        Fe.go((0, y + 1.5, 2), f % 22, v=6, drag=1.5)
        e = f / 66
        a = math.radians(40 - 36 * smooth(e))
        zc = h(0, y)
        return dict(cam=(Vector((math.sin(a) * 6.2, y - math.cos(a) * 6.0, zc + 1.2 + .4 * e)) + shake(f, .02), (0, y + 1.2, zc + 1.95), 21, 8 - 14 * e), look=dict(held=1, zoom=.016, aim=(0, y + 10, zc + 3)), focus=5)
    return draw, O


@shot(96, 'dune')
def chick2():
    """Every hen is home. The smallest one looks up, hops - and sits on his hat. It has made up its mind. The cowboy gives him a light."""
    O, h = Wd.dunes()
    P, Ba, Li, C = Pepe('smile'), Baton(), Lights(3), Chick(.30)
    Y = -24
    Z_ = h(0, Y)
    g = random.Random(5)
    HN = Hens([(s * g.uniform(2.3, 5.5), g.uniform(1.6, 6), g.uniform(.6, 1.1)) for i in range(6) for s in (-1, 1)])
    L = crowd([dict(uid='cowboy', h=1.55, yaw=-90, clip='preset:biped:idle', at=(1.7, Y + .3, h(1.7, Y + .3)), to=245)])
    G.lights((215, 30), (20, 26), (110, 10))
    X = -.35
    w = give((1.35, Y - .1, Z_ + 1.0), lambda f: Li.spot(2, 3, (X, Y, Z_), f), 58, 82, .12)
    Tr = Trail('ffc83a')

    def draw(f):
        q = f // 2 * 2
        look = smooth((q - 26) / 6) * (1 - smooth((q - 50) / 8))
        tr = smooth((q - 54) / 8)
        P.act(STAND(q, (10 * (1 - smooth((q - 20) / 6)) - 16 * look, 0, 22 * tr)), (X, Y, Z_), 180 - 6 * tr, face='side' if q < 24 else 'shock' if q < 44 else 'blink' if q in (44, 45) else 'smile' if q < 70 else 'happy')
        sling(Ba, P)
        HN.go(f, lambda i, x, dy: (x, Y + dy, h(x, Y + dy)), lambda i: 180 + 30 * math.sin(i * 2.1))
        step_crowd(L, f)
        if f < 26:
            C.g.place((X - .9 + .25 * smooth(f / 14), Y - .75, h(X - .9, Y - .75) + .10 * abs(math.sin(f * .7))), 120, 0, 0)
        else:
            C.ride(P, f, 20 * math.sin(f * .1))
            to = C.g.root.matrix_world.translation.copy()
            u = min(1, (f // 2 * 2 - 26) / 12)
            if u < 1:
                s0 = Vector((X - .65, Y - .75, h(X - .65, Y - .75)))
                C.g.place(s0.lerp(to, u) + Vector((0, -.15 * math.sin(math.pi * u), .75 * math.sin(math.pi * u))), 120, 20 * math.sin(f), 0)
        p = w(f)
        Li.go((X, Y, Z_), f, 3 if f >= 82 else 2, at={2: p} if p is not None and f < 82 else {})
        Tr.go(lambda t: w(t) if t < 86 else None, f)
        e = smooth(f / 95)
        return dict(cam=((X + .5 + .1 * e, Y - 3.5 + .35 * e, Z_ + 1.15 + .15 * e), (X + .45, Y, Z_ + 1.32 + .1 * e), 27 + 2 * e, -3 + 4 * e), look=dict(style=flash('pop', f, 38, 7, cols=('ffc83a', 'ff6a2e', '3a1230'))), focus=4)
    return draw, O


# ================================================================================================ Meme Race
@shot(84, 'coast')
def race2():
    """Last on the coast road, the gate in sight. He turns round and holds the baton out behind him: it goes off like a rocket."""
    O, g = Wd.coast()
    T = Truck()
    P, Ba, Li, C = Pepe('shout'), Baton(), Lights(3), Chick(.30)
    ex = []
    GY = 84
    for i, (u, hh, x, y, to) in enumerate((('o/mr_riviera-villa-1', 11, -42, 62, 110), ('o/mr_porto-campanile', 17, -47, 84, 90), ('o/mr_riviera-villa-2', 10, -43, 104, 100), ('o/mr_imagine', 2.1, 2.1, 0, 0), ('o/mr_turbo-race-gantry', 8.6, 0, GY, 0), ('o/mr_cartoon', 1.9, 0, 0, 0))):
        q_ = Gu.Guest(u, h=hh, idm=22, smooth=2)
        q_.place((x, y, -1 if i < 3 else 0), to)
        ex.append(q_)
    G.lights((228, 42), (40, 24), (140, 10))
    Fl = [Wd.Burst(40, [('3dff7a', 1), ('b8ffb0', 1), ('ffffff', 1)], seed=20 + i, size=(.08, .24), floor=None, name=f'fl{i}', up=.5, spread=.35, grav=-1) for i in range(5)]
    Cf = [Wd.Burst(120, [('ffffff', 1), ('ff4a4a', 1), ('ffe27a', 1), ('37e0ff', 1), ('3dff7a', 1)], seed=50 + i, size=(.06, .24), floor=None, name=f'cf{i}', up=1.3, grav=3) for i in range(2)]
    ON = 26

    def draw(f):
        q = f // 2 * 2
        b = max(0, f - ON)
        y = .86 * f + .0060 * b * b
        x = -1.2 + .5 * math.sin(f / 9)
        T.place((x, y, .02 + .03 * math.sin(f * 2.3)), 0, 1.5 * math.sin(f * 1.1) - 4 * smooth(b / 6) * (1 - smooth((b - 14) / 10)), 2.0 * math.sin(f / 9))
        ex[3].place((2.3, .86 * f + 7.2 - .02 * f, .02), 0, math.sin(f * 1.3), 0)
        ex[5].place((-.6 + 3.1 * 0, .86 * f + 15.5, .02), 0, math.sin(f * 1.1), 0) if 0 else ex[5].place((2.2, .86 * f + 17.5, .02), 0, math.sin(f * 1.1), 0)
        bed = Vector((x, y - 1.35, 1.04))
        s = smooth((q - ON + 8) / 7)
        A_ = B.arm(B.RA, (-.35, .30 + .6 * s, .55 - .65 * s), (-.10, .35 + .6 * s, .75 - .75 * s)) + B.arm(B.LA, (.62, -.35, -.55), (.35, -.60, -.50))
        P.act(dict(clip=('ready', 6), aims=A_ + poses.WIDE, hips=(0, 0, -.14), turn={'Spine': (12 + 3 * math.sin(q * 1.3), 0, 0), 'Head': (-12, 0, -24 * s * (1 - smooth(b / 14)))}), tuple(bed), 0, face='grit' if f < ON else 'shout')
        hd_ = Ba.hold(P, (-.1 * (1 - s), -.9 * s, 1 - .9 * s), k=1.15)
        Li.go(bed, f, 3)
        C.ride(P, f)
        for i, o in enumerate(Fl):
            a = (b + i * 2) % 10
            o.go(Vector((x - .3, y - 2.6 + .9 * a * .86, 1.55)), a if b > i * 2 else -1, v=5, bias=(0, -22, 0), drag=2.4, life=10)
        for i, o in enumerate(Cf):
            o.go(((-4, 4)[i], GY, 5), f - 68, v=13, bias=(0, 10, 2), drag=1.0)
        e = f / 83
        bo = smooth(b / 9)
        cm = Vector((3.3 - 5.0 * smooth((f - 30) / 40), y - 5.3 - 1.0 * bo + 1.5 * smooth((f - 40) / 30), 1.35 + .9 * e))
        return dict(cam=(cm + shake(f, .02 + .03 * bo), (x * .4, y + 6, 2.3 + .9 * e), 18 - 3.5 * bo + 2 * e, 9 - 17 * e), look=dict(style=was('pixel', f, 12, 12, (.5, .5)) or flash('pop', f, ON, 4, cols=('b8ffb0', '37e0ff', '0a1a4a')), white=.9 * smooth((f - 78) / 5), zoom=.014 + .016 * bo, aim=(0, y + 60, 2), held=1, rays=.10 + .12 * bo), focus=5)
    return draw, O


@shot(30, 'mall')
def sheet():
    """Model sheet of the new pieces (not in the film)."""
    O = hall()
    P, C, Li, D = Pepe('smile'), Chick(), Lights(), Door()
    bl = Gu.Guest('o/bt_hot-air-balloon', h=5, idm=22, smooth=3)
    bn = crowd([dict(uid=AR + 'bunny', h=1.0, clip='wave', at=(4, -20, 0), to=180)])
    G.lights((205, 40), (30, 34), (110, 12))

    def draw(f):
        D.go(f, {i: 1 for i in range(f // 3)}, 0)
        P.act(B.pz('idle', 10, B.IDLE), (0, -18, 0), 180 if f < 15 else 130, face='smile')
        C.ride(P, f)
        Li.go((0, -18, 0), f, 9 if f < 15 else 2)
        bl.place((-3.2, -18, .5), 180)
        bn[0][1]['at'] = (-3.2, -18, 1.0)
        step_crowd(bn, f)
        if f < 15:
            return dict(cam=((0, -24, 1.6), (0, -14, 2.7), 24, 0), focus=0)
        return dict(cam=((.6, -21.2, 1.7), (0, -18, 1.6), 50, 0), focus=0)
    return draw, O
