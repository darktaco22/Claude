# Arcadia on the motion layer (motion.py), read by film.py last: these replace the first versions of leap, arc1, arc2, arc3.
# Rules: everything on ones; an effect starts at a contact the motion layer reports; a style change has a cause in the picture and opens at that cause.
import motion as Mo
GRASS = [('7cc24a', 0), ('a8e06a', 0), ('ffe07a', 1)]


def ones(L, f):
    """Guests in their own clips, every frame a new drawing."""
    for g, s in L:
        g.sleep(True)
    for i, (g, s) in enumerate(L):
        g.pose(s['clip'], f / 24 + s.get('t0', i * .37), s.get('fps', 24))
        g.place(s['at'], s.get('to', 180))
    for g, s in L:
        g.sleep(False)


def folk(uid, h, idm):
    """One of the Arcadia people, ready for an Act."""
    g = Gu.Guest(AR + uid, h=h, idm=idm, smooth=6)
    for o in g.meshes:
        G.proxy(o, 0, 0)
    return g


class Puffs:
    """Grass and earth kicked up by the steps an Act really takes."""

    def __init__(s, act, cols=GRASS, n=9, size=(.03, .08), name='pf', big=(), t0=-3, v=2.0):
        s.L = []
        for i, (f, k, c) in enumerate([x for x in act.steps if x[0] >= t0]):
            b = f in big or any(abs(f - q) <= 1 for q in big)
            B_ = Wd.Burst(n * 3 if b else n, cols, seed=i + 3, size=(size[0], size[1] * (1.5 if b else 1)), name=f'{name}{i}', floor=c.z - .02, up=.9)
            a = math.radians(act.to(f))
            sp = (Vector((*act.path(f)[:2], 0)) - Vector((*act.path(f - 1)[:2], 0))).length * 24
            s.L.append((f, c, B_, v * (2 if b else 1), Vector((-math.sin(a), -math.cos(a), 0)) * sp * .18))

    def go(s, t):
        for f, c, B_, v, bias in s.L:
            B_.go(c, t - f, v=v, drag=2.5, bias=bias, life=15)


def sway(Bl, p, f, k=1.0, extra=(0, 0), to=250, bunny=True):
    """The balloon and its passenger, smoothly."""
    Bl.g.place(p, 20 + f * .15, 4 * k * math.sin(f * .11) + extra[0], 5 * k * math.sin(f * .083 + 1) + extra[1])
    g, s = Bl.b[0]
    g.hide = not bunny
    for o in g.meshes:
        o.hide_render = not bunny
    if bunny:
        s.update(at=tuple(Vector(p) + Vector((0, 0, BK))), to=to)
        ones(Bl.b, f)


@shot(70, 'arc2')
def leap():
    """He jumps through the wall. On the other side Arcadia is only a sketch - until his feet touch it: from there the paint runs out over the whole world."""
    H, props, hgt, gx, y0 = meadow()
    gr = lambda x, y: hgt(x, y) if x > gx else 0.0
    P, Bl = Pepe('shock', grip=True), Balloon()
    G.lights((215, 42), (70, 30), (160, 15))
    OFF, ON = 4, 19
    bp = lambda f: Vector((gx + 7.6 + .035 * f, y0 + 1.5 + .012 * f, 1.4 + .045 * f))
    a = Mo.Act(Mo.Rig(P), 70, ground=gr)
    X = Mo.onward((-14, -2.2), (OFF, 2.4), (ON, gx + 1.15), (ON + 3, gx + 1.24), (ON + 14, gx + 1.3), (ON + 27, gx + 1.68), (56, gx + 1.72), (62, gx + 2.05), (70, gx + 3.3))
    a.path, a.to = (lambda f: (X(f), y0 - .1)), Mo.keys((0, 90), (30, 90), (46, 82), (60, 84))
    a.air = Mo.arc(OFF, ON, .75)
    a.feet = lambda f: 0.0 if OFF < f < ON - 1 else 1.0
    a.play(-14, a.gait('Sprint_Loop'))
    a.play(OFF - 1, lambda f, s: Mo.sample('Sprint_Loop', .21 + .05 * (f - s) / 16, True), 4)
    a.play(ON - 3, Mo.clip('NinjaJump_Land', 1.0), 3)
    a.play(ON + 12, a.gait('Walk_Loop'), 6)
    a.play(ON + 23, Mo.clip('Idle_Loop', 1, loop=True), 6)
    a.play(58, a.gait('Sprint_Loop'), 6)
    a.force = [(ON, ON + 12)]
    a.mods.append(('Spine', lambda f: (14 * Mo.ease((f - 2) / 6) * (1 - Mo.ease((f - ON + 4) / 8)) + 14 * Mo.ease((f - 53) / 6), 0, 0)))
    fl = lambda f: Mo.ease((f - OFF + 1) / 5) * (1 - Mo.ease((f - ON + 5) / 5))
    a.mods += [('RightUpLeg', lambda f: (-34 * fl(f), 0, 0)), ('LeftUpLeg', lambda f: (20 * fl(f), 0, 0))]
    a.dip = lambda f: .16 * max(0, 1 - abs(f - OFF + 2) / 3) + .22 * Mo.ease((f - 52) / 5) * (1 - Mo.ease((f - 58) / 5))
    a.sq = Mo.keys((0, 1), (OFF - 2, .95), (OFF + 3, 1.07), (ON - 5, 1.0), (ON + 1, 1.02), (ON + 3, .88), (ON + 7, 1.03), (ON + 11, 1))
    up = lambda s: (lambda f: a.world(f) @ Vector(((.62 if s == 'Left' else -.55), -.35, 1.18)))
    w = lambda f: Mo.ease((f - OFF + 1) / 6) * (1 - Mo.ease((f - ON + 4) / 6))
    a.reach += [dict(side='Left', at=up('Left'), w=w), dict(side='Right', at=up('Right'), w=w)]
    a.look = dict(at=lambda f: bp(f) + Vector((0, 0, 1.0)), w=lambda f: Mo.ease((f - ON - 9) / 10))
    a.bake()
    print(a.report('leap pepe'), flush=True)
    Pf = Puffs(a, big=(ON,))
    hit = next((c for f, k, c in a.steps if f >= ON - 3), Vector((X(ON), y0, 0)))
    rh, fx = folk('redhood', 1.3, 5), folk('fox', 1.2, 6)
    at, af = (gx + 3.9, y0 - 1.75), (gx + 5.4, y0 + 2.0)
    b = Mo.Act(Mo.Rig(rh), 70, ground=hgt)
    b.path, b.to = (lambda f: at), Mo.keys((0, 285), (31, 285), (47, 422))
    b.play(-14, Mo.clip('Idle_Loop', 1.2, loop=True))
    b.air = lambda f: .10 * abs(math.sin(f * .30)) ** 1.2 if f < 31.4 else 0.0
    b.feet = lambda f: 1.0 if f > 31 else 0.0
    b.dip = lambda f: .10 * (1 - abs(math.sin(f * .30))) if f < 32 else 0.0
    b.reach = [dict(side='Right', at=lambda f: b.world(f) @ Vector((-.30 + .16 * math.sin(f * .62), -.12, 1.22)), w=lambda f: 1 - Mo.ease((f - 27) / 12)),
               dict(side='Right', at=lambda f: b.world(f) @ Vector((-.10, -.52, .92 + .02 * math.sin(f * .5))), w=lambda f: Mo.ease((f - 36) / 12))]
    b.look = dict(at=lambda f: Vector((X(f), y0, 1.0)).lerp(bp(f) + Vector((0, 0, 1.3)), Mo.ease((f - 32) / 9)))
    b.bake()
    print(b.report('leap girl'), flush=True)
    c = Mo.Act(Mo.Rig(fx), 70, ground=hgt)
    c.path, c.to = (lambda f: af), lambda f: 70
    c.play(-14, Mo.clip('Idle_Loop', 1.4, t0=.7, loop=True))
    c.reach = [dict(side=k, at=lambda f, x=x: c.world(f) @ Vector((x, -.24, .78 + .012 * math.sin(f * .7)))) for k, x in (('Left', .30), ('Right', -.30))]
    c.look = dict(at=lambda f: bp(f) + Vector((0, 0, 1.3)))
    c.bake()

    def draw(f):
        a.show(f, 'grit' if f < OFF + 2 else 'shout' if f < ON else 'grit' if f < ON + 7 else 'shock')
        b.show(f)
        c.show(f)
        Pf.go(f)
        sway(Bl, bp(f), f)
        e = smooth(f / 69)
        k = smooth((f - ON) / 16)
        r = smooth((f - ON - 4) / 40)
        sh = .05 * math.exp(-max(0, f - ON) / 3.5) if f >= ON else 0
        return dict(cam=(Vector((gx - 1.4 + 1.9 * r, y0 - 2.5 - 1.1 * r, .85 - .10 * r)) + Vector((0, 0, sh * math.cos((f - ON) * 2.1))), (gx + 5.2 - .3 * r, y0 + .6 - .5 * r, 1.5 + .22 * r), 20, 5 - 8 * e),
                    look=dict(style=dict(kind='water', clear=k, only=1, figure=True, aim=tuple(hit)) if k < 1 else None), focus=5)
    return draw, keep(H)


@shot(67, 'arc2')
def arc1():
    """After it, flat out over the meadow, the girl beside him, over a fallen log."""
    H, props, hgt, gx, y0 = meadow()
    P, Bl = Pepe('grit', grip=True), Balloon()
    G.lights((215, 42), (70, 30), (160, 15))
    V, J0, J1 = .19, 27, 40
    X = lambda f: gx + 2.0 + V * f
    Y = y0 + .25
    bp = lambda f: Vector((X(f) + 5.4 - 1.2 * f / 66, y0 + 1.5 - .9 * f / 66, 2.5 + .3 * math.sin(f * .07) + hgt(X(f) + 5, y0)))
    lx = X((J0 + J1) / 2)
    log = Wd.put('log', Wd.boxes('log', [('a', (0, 0, 0), (.30, 1.9, .30), None), ('a', (0, 0, 0), (.30, 1.9, .30), Wd.ry(.785)), ('b', (0, -.96, 0), (.24, .04, .24), None), ('b', (0, .96, 0), (.24, .04, .24), None), ('c', (0, .3, .17), (.22, .5, .08), None)],
                                         dict(a=Wd.m('lg_a', '8a5a3a', 22, grain=True), b=Wd.m('lg_b', 'e8c08a', 22), c=Wd.m('lg_c', '7cc24a', 22))))
    log.matrix_world = Matrix.Translation((lx, Y + .2, hgt(lx, Y) + .14)) @ Matrix.Rotation(.12, 4, 'Z')
    a = Mo.Act(Mo.Rig(P), 67, ground=hgt)
    a.path, a.to = (lambda f: (X(f), Y)), lambda f: 90
    a.air = Mo.arc(J0, J1, .62)
    a.feet = lambda f: 0.0 if J0 < f < J1 - 1 else 1.0
    run_ = a.gait('Sprint_Loop')
    a.play(-14, run_)
    a.play(J0 - 1, lambda f, s: Mo.sample('Sprint_Loop', .21 + .05 * (f - s) / 13, True), 3)
    a.play(J1 - 1, run_, 4)
    fl = lambda f: Mo.ease((f - J0 + 1) / 5) * (1 - Mo.ease((f - J1 + 5) / 5))
    a.mods += [('RightUpLeg', lambda f: (-34 * fl(f), 0, 0)), ('LeftUpLeg', lambda f: (20 * fl(f), 0, 0))]
    a.dip = lambda f: .14 * max(0, 1 - abs(f - J0 + 2) / 3) + .20 * max(0, 1 - abs(f - J1 - 2) / 4)
    a.sq = Mo.keys((0, 1), (J0 - 3, .95), (J0 + 2, 1.06), (J1 - 3, 1.0), (J1 + 2, .93), (J1 + 6, 1.02), (J1 + 9, 1))
    a.mods.append(('Spine', lambda f: (8, 0, 0)))
    w = lambda f: Mo.ease((f - J0 + 1) / 5) * (1 - Mo.ease((f - J1 + 2) / 6))
    a.reach += [dict(side=k, at=lambda f, x=x: a.world(f) @ Vector((x, -.25, 1.05)), w=w) for k, x in (('Left', .72), ('Right', -.72))]
    a.reach.append(dict(side='Left', at=lambda f: a.world(f) @ Vector((.28, -.58, 1.20)), w=lambda f: Mo.ease((f - 47) / 9)))
    a.look = dict(at=lambda f: bp(f) + Vector((0, 0, .6)), w=lambda f: .85)
    a.bake()
    print(a.report('arc1 pepe'), flush=True)
    rh = folk('redhood', 1.35, 5)
    b = Mo.Act(Mo.Rig(rh), 67, ground=hgt)
    Xg = lambda f: X(f) + .45 - .012 * f
    b.path, b.to = (lambda f: (Xg(f), y0 - 1.35)), lambda f: 90
    b.play(-14, b.gait('Sprint_Loop', mirror=.3))
    b.look = dict(at=lambda f: bp(f) + Vector((0, 0, .8)), w=lambda f: .8)
    b.mods.append(('Spine', lambda f: (6, 0, 0)))
    b.bake()
    print(b.report('arc1 girl'), flush=True)
    Pf, Pg = Puffs(a, big=(J1,)), Puffs(b, name='pg', n=6)

    def draw(f):
        a.show(f, 'grit' if f < J0 else 'shout' if f < J1 + 2 else 'grit' if f < 47 else 'shout')
        b.show(f)
        Pf.go(f)
        Pg.go(f)
        sway(Bl, bp(f), f, to=270)
        e = f / 66
        xf = X(f)
        sh = .035 * math.exp(-(f - J1) / 3) * math.cos((f - J1) * 2.2) if f >= J1 else 0
        cam = Vector((xf - 2.9 + .5 * e, y0 - 2.9 + .9 * e, .60 + hgt(xf - 2.5, y0 - 2) + sh))
        return dict(cam=(cam, (xf + 3.2, y0 + .6, 2.2), 18, -6 + 9 * e), look=dict(zoom=.018, held=1, aim=(xf + 60, Y, 2.5)), focus=4)
    return draw, keep(H) + [log]


@shot(67, 'arc2')
def arc2():
    """Off the top of the rise; time stretches; his hand closes round the rope - that grab is the one big hit of the scene - and the balloon is pulled down by his weight."""
    H, props, hgt, gx, y0 = meadow()
    P, Bl = Pepe('shout', grip=True), Balloon()
    G.lights((215, 40), (40, 26), (110, 15))
    C = [0.0]                                                        # time stretches and lets go again smoothly
    for f in range(4 * 80):
        C.append(C[-1] + .25 * (1 - .60 * Mo.ease((f / 4 - 8) / 7) * (1 - Mo.ease((f / 4 - 40) / 4))))
    clk = lambda f: C[int(round(f * 4))] if f >= 0 else f
    X0, Y = gx + 14.0, y0 + .4
    OFF, CT = 9.0, clk(42)                                             # leaves the ground; grabs the rope (in the scene's own time)
    FC = 42
    Z0 = hgt(X0, Y)
    drop = lambda t: .30 * Mo.ease((t - CT) / 5) + .85 * smooth((t - CT - 3) / 24)
    sw = lambda t: 0.06 * math.sin(t * .1) if t < CT else .06 * math.sin(CT * .1) + .46 * math.sin((t - CT) * .155) * math.exp(-(t - CT) / 38)
    bp = lambda t: Vector((X0 + 4.15 + .012 * t + .5 * smooth((t - CT) / 20), Y, Z0 + 4.15 - drop(t)))
    RL = 1.38
    rope = lambda t, l: bp(t) + Vector((0, 0, .1)) + Vector((math.sin(sw(t)), 0, -math.cos(sw(t)))) * l
    a = Mo.Act(Mo.Rig(P), 67, ground=hgt)
    X = Mo.onward((-14, X0 - 5.3), (OFF, X0), (CT, X0 + 3.55), (CT + 20, X0 + 4.6))
    T = lambda f: clk(f) if f >= 0 else f
    a.path, a.to = (lambda f: (X(T(f)), Y)), lambda f: 90
    fly = Mo.arc(OFF, OFF + 36, 1.55)
    a.air = lambda f: fly(T(f)) if T(f) < CT else fly(CT)
    a.feet = lambda f: 1.0 if T(f) <= OFF else 0.0
    a.play(-14, a.gait('Sprint_Loop'))
    a.play(int(OFF) - 1, lambda f, s: Mo.sample('Sprint_Loop', .20 + .36 * Mo.ease((T(f) - OFF - 1) / 13), True), 4)
    a.play(FC - 1, lambda f, s: Mo.sample('NinjaJump_Idle_Loop', f / 24, True), 7)
    sc = lambda f: math.cos(math.pi * Mo.ease((T(f) - OFF - 1) / 13)) * Mo.ease((T(f) - OFF + 1) / 4) * (1 - Mo.ease((T(f) - CT + 1) / 4))
    a.mods += [('RightUpLeg', lambda f: (-30 * sc(f), 0, 0)), ('LeftUpLeg', lambda f: (30 * sc(f), 0, 0))]
    a.dip = lambda f: .2 * max(0, 1 - abs(T(f) - OFF + 2) / 3)
    a.sq = lambda f: Mo.keys((0, 1), (6, .93), (11, 1.08), (19, 1.02), (CT, 1.05), (CT + 2, 1.10), (CT + 6, .97), (CT + 10, 1))(T(f))
    lag = lambda t: -26 * math.sin((t - CT) * .21 - .9) * math.exp(-(t - CT) / 22) if t > CT else 0
    lag0 = lag(CT + 1e-6)
    a.tilt = lambda f: ((10 * Mo.ease((T(f) - OFF + 2) / 6) * (1 - Mo.ease((T(f) - 16) / 8)) + lag0 * Mo.ease((T(f) - 15) / (CT - 15)) if T(f) <= CT else lag(T(f))), 0, 0)
    a.mods.append(('LeftUpLeg', lambda f: (-.7 * lag(T(f)) if T(f) > CT else 0, 0, 0)))
    a.mods.append(('RightUpLeg', lambda f: (-.45 * lag(T(f) - 1.5) if T(f) > CT else 0, 0, 0)))
    a.hang = dict(side='Left', at=lambda f: rope(T(f), 1.22), w=lambda f: Mo.ease((T(f) - OFF + 1) / (CT - OFF - 1)), dir=(.25, 0, 1), arm=(.30, -.60, 1))
    a.reach = [dict(side='Right', local=True, at=lambda f: Vector((-.66, .12, .95)), w=lambda f: Mo.ease((T(f) - OFF + 3) / 8) * (1 - Mo.ease((T(f) - CT - 1) / 9))),
               dict(side='Right', local=True, at=lambda f: Vector((-.66 - .05 * math.sin(T(f) * .25), .05 - .012 * lag(T(f)), .78 + .06 * math.sin(T(f) * .25 + 1))), w=lambda f: Mo.ease((T(f) - CT - 1) / 10))]
    a.look = dict(at=lambda f: rope(T(f), .2), w=lambda f: Mo.ease((T(f) - 4) / 6) * (1 - .45 * Mo.ease((T(f) - CT) / 8)))
    a.bake()
    print(a.report('arc2 pepe'), 'gap before the grab', round(a.gap[FC - 3], 2), 'from', [round(a.gap[f], 2) for f in (24, 30, 36, 40)], flush=True)
    Pf = Puffs(a, big=(int(OFF) - 2,))
    hit = rope(CT, 1.22)

    def draw(f):
        t = clk(f)
        Mo.grip(P, 'Left', Mo.ease((t - CT + 1.5) / 2))
        a.show(f, 'shout' if f < FC + 10 else 'smile_o' if f < FC + 16 else 'happy')
        sway(Bl, bp(t), f, .35, (0, math.degrees(sw(t)) * .30), to=245)
        Bl.rope(bp(t) + Vector((0, 0, .1)), RL, (math.tan(sw(t)), 0))
        Pf.go(t)
        e = f / 66
        b = f - FC
        k = 0 if b < 0 else (.20, .30, .34, .33, .29, .22, .14, .06)[b] if b < 8 else 0
        h = a.joint('Spine1', f)
        W_ = [(math.exp(-(i / 4.5) ** 2), a.joint('Spine1', f + i)) for i in range(-11, 12)]
        m = sum((w * q for w, q in W_), Vector()) / sum(w for w, q in W_)      # the camera follows with a soft hand: his jump and his swing stay visible
        fist = a.hand('Left', f)
        air = OFF + 1 < t < CT
        sh = Vector((0, 0, .07 * math.exp(-b / 3.5) * math.cos(b * 2.2))) if b >= 0 else Vector()
        g = smooth((t - 4) / 20)
        d = 3.5 + .9 * smooth((f - 10) / 26) + 1.0 * smooth((b - 3) / 20)
        cam = Vector((m.x + .7 - 1.0 * e, Y - d, Z0 + .75 + .35 * g)) + sh
        return dict(cam=(cam, (m.x + .55 * (1 - e), Y, m.z + .30 + .55 * g + .42 * smooth((b - 3) / 18)), 23, 5 - 7 * e),
                    look=dict(style=dict(kind='pop', k=k, aim=tuple(fist)) if k > 0 else None,
                              marks=[(tuple(fist), dict(r=.42, age=b, col='ffe14a'))] if 0 <= b < 5 else [],
                              echo=dict(way=(tuple(h), tuple(a.joint('Spine1', f - (2 if f < 14 else 3)))), k=.62 * smooth((t - OFF - 1) / 3) * (1 - smooth((t - 18) / 6))) if air and t < 24 else None,
                              ), focus=4)
    return draw, keep(H)


@shot(96, 'arc2')
def arc3():
    """Down again. The little one runs into the girl's arms; out of her hands comes a small green light, and he catches it."""
    H, props, hgt, gx, y0 = meadow()
    P, Bl, Li = Pepe('smile', grip=True), Balloon(), Lights(1)
    G.lights((215, 42), (50, 30), (110, 15))
    X, Y = gx + 9.5, y0 - .6
    Z0 = hgt(X, Y)
    PX, GX = (X - .40, Y), (X + 1.20, Y + .30)
    BN = 22                                                          # the rabbit is there
    T0, T1, T2 = 40, 54, 72                                          # the light leaves her hands, is caught, joins him
    a = Mo.Act(Mo.Rig(P), 96, ground=hgt)
    a.path, a.to = (lambda f: PX), Mo.keys((0, 78), (20, 78), (34, 88), (96, 90))
    a.play(-14, Mo.clip('Idle_Loop', 1, loop=True))
    a.play(75, Mo.clip('Yes', 1.15), 8)
    palm = lambda f: a.world(f) @ Vector((-.24, -.56, .70))
    give_ = lambda f: Vector((GX[0] - .36, GX[1] - .10, Z0 + .74 + .015 * math.sin(f * .3)))
    orb = lambda f: Li.spot(0, 1, (*PX, Z0), f)

    def light(f):
        if f < 30:
            return None
        if f < T0:
            return give_(f)
        if f < T1:
            u = (f - T0) / (T1 - T0)
            return give_(T0).lerp(palm(T1) + Vector((0, 0, .10)), u * u * (3 - 2 * u)) + Vector((0, 0, .42 * 4 * u * (1 - u)))
        if f < T2 - 8:
            return palm(f) + Vector((.02, 0, .11 - .07 * got(f) + .008 * math.sin((f - T1) * .5)))
        return (palm(f) + Vector((.02, 0, .11))).lerp(orb(f), smooth((f - T2 + 8) / 14))
    got = lambda f: math.exp(-(f - T1) / 4) * math.sin((f - T1) * .9) if f > T1 else 0
    a.reach = [dict(side='Right', at=lambda f: palm(f) - Vector((0, 0, .07 * got(f))), w=lambda f: Mo.ease((f - T0 + 2) / 11) * (1 - Mo.ease((f - T2 + 3) / 10)), dir=(1, 0, .22))]
    a.look = dict(at=lambda f: bun(f).lerp(Vector((*GX, Z0 + 1.0)), Mo.ease((f - 22) / 8)).lerp(light(f) or Vector((*GX, Z0 + 1.0)), Mo.ease((f - T0) / 6) * (1 - Mo.ease((f - T2) / 8))), w=lambda f: 1 - .8 * Mo.ease((f - 74) / 8))
    a.dip = lambda f: .06 * max(0, got(f))
    bx, by = Mo.keys((-6, X + 4.1), (BN, GX[0] + .54)), Mo.keys((-6, Y + 2.0), (BN, GX[1] - .48))
    bun = lambda f: Vector((bx(f), by(f), Z0 + .6))
    rh, bn = folk('redhood', 1.3, 5), folk('bunny', 1.0, 6)
    b = Mo.Act(Mo.Rig(rh), 96, ground=hgt)
    b.path, b.to = (lambda f: GX), Mo.keys((0, 105), (18, 118), (24, 120), (36, 262), (96, 264))
    b.play(-14, Mo.clip('Idle_Loop', 1.1, loop=True))
    b.dip = lambda f: .20 * Mo.ease((f - 8) / 8) * (1 - Mo.ease((f - 26) / 8))
    b.reach = [dict(side=k, at=lambda f, x=x: b.world(f) @ Vector((x * .42, -.38, .62)), w=lambda f: Mo.ease((f - 2) / 8) * (1 - Mo.ease((f - 23) / 7))) for k, x in (('Left', 1), ('Right', -1))]
    b.reach += [dict(side=k, at=lambda f, x=x: b.world(f) @ Vector((x * .10, -.36, .66 + .10 * smooth((f - T0 + 4) / 6) * (1 - smooth((f - T0 - 4) / 10)))), w=lambda f: Mo.ease((f - 27) / 8) * (1 - Mo.ease((f - T0 - 8) / 12)), dir=(-.9, .1 * x, .25)) for k, x in (('Left', 1), ('Right', -1))]
    b.look = dict(at=lambda f: bun(f).lerp(Vector((*PX, Z0 + 1.15)), Mo.ease((f - 27) / 8)))
    c = Mo.Act(Mo.Rig(bn), 96, ground=hgt)
    hop = lambda f: abs(math.sin((f - BN) * .33))
    c.path = lambda f: (bx(f), by(f))
    c.to = Mo.keys((-6, 235), (BN - 2, 238), (BN + 12, 268), (96, 270))
    c.play(-14, c.gait('Jog_Fwd_Loop'))
    c.play(BN - 3, Mo.clip('Idle_Loop', 1.5, loop=True), 4)
    c.air = lambda f: .16 * hop(f) if BN < f < BN + 28.5 else 0
    c.feet = lambda f: 0.0 if BN < f < BN + 28 else 1.0
    c.dip = lambda f: .16 * (1 - hop(f)) if BN < f < BN + 28.5 else 0
    c.reach = [dict(side=k, at=lambda f, x=x: c.world(f) @ Vector((x * .36, -.12, .86)), w=lambda f: Mo.ease((f - 6) / 6) * (1 - Mo.ease((f - BN - 26) / 8))) for k, x in (('Left', 1), ('Right', -1))]
    c.look = dict(at=lambda f: Vector((*GX, Z0 + .95)).lerp(light(f) or Vector((*PX, Z0 + 1.1)), Mo.ease((f - T0 + 4) / 8)))
    for q, n in ((b, 'girl'), (c, 'rabbit'), (a, 'pepe')):
        q.bake()
        print(q.report('arc3 ' + n), flush=True)
    d_ = min((math.hypot(bx(f) - GX[0], by(f) - GX[1]), f) for f in range(96))
    print('ACT arc3 girl to rabbit %.2f at %d' % d_)
    Pc = Puffs(c, name='pc', n=6)
    Tr = Trail('8adf6a')

    def draw(f):
        for q in (a, b, c):
            q.show(f, *(('smile' if f < 42 else 'smile_o' if f < 70 else 'blink' if f in (70, 71) else 'happy',) if q is a else ()))
        sway(Bl, Vector((X + 4.9, Y + 3.0, Z0 - .05)), f, .12, to=200, bunny=False)
        Pc.go(f)
        p = light(f)
        Li.go((*PX, Z0), f, 1, at={0: p} if p is not None else {}, gone=(0,) if p is None else ())
        if 30 <= f < 38:                                             # it grows in her hands
            o = Li.L[0]
            o.matrix_world = o.matrix_world @ Matrix.Scale(smooth((f - 29) / 8), 4)
        Tr.go(lambda t: light(t) if T0 < t < T2 + 10 else None, f)
        e = smooth(f / 95)
        return dict(cam=((X + .55 - .35 * e, Y - 3.5 + .65 * e, Z0 + 1.05), (X + .72 - .10 * e, Y, Z0 + 1.00), 26 + 2 * e, 2 - 2 * e),
                    look=dict(marks=[(tuple(palm(T1) + Vector((0, 0, .1))), dict(r=.16, age=f - T1, col='8adf6a'))] if T1 <= f < T1 + 5 else []), focus=4)
    return draw, keep(H)
