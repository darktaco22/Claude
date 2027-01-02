# The race, again (the user, 2027-01-01: "the cars don't look like they are actually driving, some of them are faced in incorrect directions"). Read by film.py after games2.
CARS = {'imagine': ('o/mr_imagine', 1.75, (-.52, .515), .195, .187), 'cartoon': ('o/mr_cartoon', 1.95, (-.292, .32), .08, .074), 'wooden': ('o/mr_wooden', 1.85, (-.502, .469), .172, .166)}
SMOKE = [('ffffff', 0), ('dfe6ff', 0), ('c8d2f0', 0)]


class Car:
    """A racer that drives: nose where it goes (more, when it slides), leaning out of the bend, squatting when it pulls, bouncing on its springs; wheels cut out of the model so that they turn and steer;
    smoke off the back tyres. x(f), y(f): where it is on the road; spun(f): extra degrees, when it loses it."""

    def __init__(s, kind, x, y, drift=2.4, spun=None, seed=0, puffs=14):
        uid, h, wy, wz, wr = CARS[kind]
        s.x, s.y, s.drift, s.spun, s.seed, s.h = x, y, drift, spun or (lambda f: 0.0), seed, h
        g = s.g = Gu.Guest(uid, h=h, idm=12 + seed % 3, smooth=2)      # drawn like the characters: crisp, inked
        o = g.meshes[0]
        bpy.context.view_layer.update()
        M = np.array(o.matrix_world)
        co = np.empty(len(o.data.vertices) * 3)
        o.data.vertices.foreach_get('co', co)
        V_ = co.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]
        hw = np.abs(V_[V_[:, 2] < .3 * h][:, 0]).max()
        s.W = []
        import bmesh
        taken = np.zeros(len(V_), bool)
        for yy in wy:
            for sx in (-1, 1):
                c = Vector((sx * hw * .8, yy * h, wz * h))
                m = (np.hypot(V_[:, 1] - c.y, V_[:, 2] - c.z) < wr * h * 1.04) & (V_[:, 0] * sx > hw * .55)
                me = o.data.copy()
                bm = bmesh.new()
                bm.from_mesh(me)
                bm.verts.ensure_lookup_table()
                bmesh.ops.delete(bm, geom=[v for v in bm.verts if not m[v.index]], context='VERTS')
                bm.to_mesh(me)
                bm.free()
                taken |= m
                w = o.copy()
                w.data = me
                w.name = f'guest_wheel_{kind}_{len(s.W)}'
                K.link(w)
                w.parent, w.matrix_parent_inverse = g.root, Matrix.Identity(4)
                s.W.append((w, Matrix(M.tolist()), c, yy < 0))
        bm = bmesh.new()
        bm.from_mesh(o.data)
        bm.verts.ensure_lookup_table()
        bmesh.ops.delete(bm, geom=[f_ for f_ in bm.faces if all(taken[v.index] for v in f_.verts)], context='FACES')
        bm.to_mesh(o.data)
        bm.free()
        g.meshes += [w[0] for w in s.W]
        s.wy, s.hw = wy[1] * h, hw * .8
        s.P = [(Wd.Burst(7, SMOKE, seed=40 * seed + i, size=(.05, .26), floor=0, up=.5, grav=-.4, name=f'sm{kind}{i}'), 4 * i + 2 * seed) for i in range(puffs)]

    def at(s, f):
        x, y, d = s.x, s.y, .5
        vx, vy = x(f + d) - x(f - d), y(f + d) - y(f - d)
        ax = x(f + 2) - 2 * x(f) + x(f - 2)
        ay = y(f + 2) - 2 * y(f) + y(f - 2)
        st = math.degrees(math.atan2(vx, max(.2, vy)))
        he = max(-42, min(42, st * s.drift)) + s.spun(f)
        bz = .022 * abs(math.sin(f * 1.35 + s.seed)) + .012 * math.sin(f * 2.3 + 2 * s.seed)
        return Vector((x(f), y(f), bz)), he, max(-5, min(5, -60 * ay)) + .5 * math.sin(f * 1.6 + s.seed), max(-11, min(11, 120 * ax)) + .7 * math.sin(f * 1.1 + s.seed), st

    def show(s, f, zz=0.0, tip=0.0):
        p, he, pt, rl, st = s.at(f)
        p.z += zz
        s.g.place(p, he, pt + tip, rl)
        M = s.g.root.matrix_world
        for w, B_, c, fr in s.W:
            steer = Matrix.Rotation(math.radians(max(-30, min(30, (he - st) * .8))), 4, 'Z') if fr else Matrix.Identity(4)
            w.matrix_world = M @ Matrix.Translation(c) @ steer @ Matrix.Rotation(-s.y(f) * .62, 4, 'X') @ Matrix.Translation(-c) @ B_
        n = len(s.P) * 4
        for b, t0 in s.P:                                            # puffs left behind where the tyres were
            t = t0 + n * math.floor((f - t0) / n)
            q, h_, _, _, st_ = s.at(t)
            sl = min(1, abs(h_ - st_) / 18 + .30)
            r = Matrix.Rotation(math.radians(180 - h_), 3, 'Z') @ Vector(((-1, 1)[int(t0 / 4) % 2] * s.hw, s.wy, 0))
            b.go(tuple(q + r + Vector((0, 0, .08))), (f - t) if f - t < 15 * (.5 + .5 * sl) and zz < .05 else -1, v=2.2 * (.4 + sl), bias=(0, 6, 1.0), drag=2.2, life=15)


def coastset():
    ex = []
    for u, hh, x, y, to in (('o/mr_riviera-villa-1', 11, -42, 62, 110), ('o/mr_porto-campanile', 17, -47, 84, 90), ('o/mr_riviera-villa-2', 10, -43, 104, 100)):
        q_ = Gu.Guest(u, h=hh, idm=22, smooth=2)
        q_.place((x, y, -1), to)
        ex.append(q_)
    return ex


def onbed(T, truck):
    def bed(f):
        p, pt, rl, he = truck(f)
        return Matrix.Translation(p) @ Matrix.Rotation(math.radians(180 - he), 4, 'Z') @ Matrix.Rotation(math.radians(-pt), 4, 'X') @ Matrix.Rotation(math.radians(rl), 4, 'Y') @ Matrix.Translation((0, 1.20, 1.02))
    return bed


@shot(89, 'coast')
def race0():
    """The race is on. We are on the road right in front of them, going backwards: the bear leads, the log and the girl in the teapot car trade paint behind it, bump, and the log fishtails in its own
    smoke and catches it (never round: a car that faces the wrong way looks like a mistake). Out of the smoke comes the red truck, Pepe standing on the back; it takes them on the outside and roars past the lens."""
    O, g = Wd.coast()
    ex = coastset()
    T = Truck(idm=15)
    P, Ba, Li, C = Pepe('grit', grip=True), Baton(), Lights(3), Chick(.30)
    G.lights((140, 40), (320, 26), (230, 12))
    N, V, HIT = 89, .80, 30
    bear = Car('imagine', Mo.keys((-20, .4), (0, 1.5), (13, -.9), (28, 1.0), (44, 2.5), (56, 3.0), (72, 3.0), (100, 2.0)), lambda f: 15.2 + V * f + .6 * math.sin(f * .07), seed=0)
    kx = Mo.keys((-20, 2.6), (0, 2.5), (14, 1.3), (22, 1.9), (HIT, .55), (40, 2.2), (60, 2.9), (100, 2.6))
    lx = Mo.keys((-20, -1.6), (0, -1.5), (14, -.4), (22, -1.4), (HIT, -.85), (40, -2.4), (56, -1.9), (100, -1.2))
    toon = Car('cartoon', kx, lambda f: 11.6 + V * f + .5 * math.sin(f * .11 + 1) + 1.2 * smooth((f - HIT) / 30), seed=1)
    log = Car('wooden', lx, lambda f: 11.2 + V * f - 3.6 * smooth((f - HIT - 2) / 22) + 1.5 * smooth((f - 60) / 24), spun=lambda f: -24 * math.sin(max(0, f - HIT - 1) * .36) * math.exp(-max(0, f - HIT - 1) / 11), seed=2)
    tx = Mo.keys((-20, 0), (0, .4), (18, -.6), (34, .5), (48, .75), (64, .35), (88, .1), (100, .1))
    ty = lambda f: 1.0 + V * f + 14.5 * smooth((f - 22) / 66) + .004 * max(0, f - 40) ** 2

    def truck(f):
        vx, ax = tx(f + .5) - tx(f - .5), tx(f + 2) - 2 * tx(f) + tx(f - 2)
        return Vector((tx(f), ty(f), .02 + .03 * abs(math.sin(f * 1.2)))), 1.4 * smooth((f - 24) / 10) + .6 * math.sin(f * 1.5), max(-9, min(9, 100 * ax)) + .8 * math.sin(f * .9), max(-26, min(26, math.degrees(math.atan2(vx, .9)) * 2.0))
    bed = onbed(T, truck)
    a = Mo.Act(Mo.Rig(P), N, ground=lambda x, y: 0.0)
    a.carry = bed
    a.path, a.to = (lambda f: (0, .05)), lambda f: 184 + 10 * math.sin(f * .09)
    a.play(-14, Mo.clip('Sword_Idle', 1.1, loop=True))
    a.dip = lambda f: .16 + .04 * math.sin(f * 1.2) + .12 * pulse(f, 50, 10)
    a.mods += [('Spine', lambda f: (10 + 2 * math.sin(f * 1.1), -1.6 * truck(f)[2], 0))]
    a.reach += [dict(side='Left', at=lambda f: Vector((.14, -.62, 1.02)), w=lambda f: 1.0), dict(side='Right', at=lambda f: Vector((-.50, -.10 - .14 * smooth((f - 46) / 8), 1.05 + .28 * smooth((f - 46) / 8) + .05 * math.sin(f * .5))), w=lambda f: 1.0)]
    a.look = dict(at=lambda f: Vector((.8 * math.sin(f * .08), -7, 1.2)), w=lambda f: .8)
    a.bake()
    print(a.report('race0 pepe'), flush=True)
    Hb = Wd.Burst(60, [('ffe27a', 1), ('ffffff', 1), ('ff8a2e', 1)], seed=5, size=(.03, .12), floor=0, up=.8, name='bump')
    Tp = [(Wd.Burst(7, SMOKE, seed=300 + i, size=(.06, .30), floor=0, up=.5, grav=-.4, name=f'tp{i}'), 4 * i) for i in range(12)]

    def draw(f):
        for c in (bear, toon):
            c.show(f)
        log.show(f, tip=0)
        p, pt, rl, he = truck(f)
        T.place(p, he, -pt, rl, steer=he * .6)
        Mo.grip(P, 'Right', 1.0), Mo.grip(P, 'Left', .8)
        a.show(f, 'grit' if f < 44 else 'shout')
        d = (bed(f).to_3x3() @ Vector((-.22, -.20 - .5 * smooth((f - 46) / 8), 1))).normalized()
        Ba.at(a.hand('Right', f) + d * .2, d)
        Li.go(a.joint('Hips', f) - Vector((0, 0, .62)), f, 3)
        perch(C, a, f, 0, .05 * abs(math.sin(f * 1.1)))
        bp = Vector(((kx(HIT) + lx(HIT)) / 2, 11.7 + V * HIT, .75))
        Hb.go(tuple(bp), f - HIT, v=5, bias=(0, 14, 1), drag=1.5, life=20)
        for b, t0 in Tp:
            t = t0 + 48 * math.floor((f - t0) / 48)
            q = truck(t)[0]
            b.go((q.x + (-.75, .75)[(t0 // 4) % 2], q.y - 1.6, .1), f - t if f - t < 14 else -1, v=3, bias=(0, 7, 1), drag=2.2, life=14)
        e = smooth(f / 88)
        fy = 21.0 + V * f - 4.5 * smooth((f - 30) / 50)              # the camera car gives way: they come up to it and go by
        kk = math.exp(-max(0, f - HIT) / 4) * (f >= HIT)
        up_ = smooth((f - 46) / 14) * (1 - smooth((f - 74) / 12))       # the lens goes up and turns with Pepe as he flies past, then back to the three
        w_ = .80 * smooth((f - 54) / 11) * (1 - smooth((f - 71) / 8))
        at_ = Vector((.35 + .5 * smooth((f - 40) / 30), fy - 8.5, .95 + .25 * e + .5 * up_)).lerp(a.joint('Head', f) + Vector((0, 0, -.1)), w_)
        return dict(cam=(Vector((-1.9 + .9 * math.sin(f * .045) - .35 * up_, fy, .85 + .5 * e + 1.15 * up_)) + shake(f, .010 + .05 * kk), at_, 21, -6 + 9 * e), look=dict(white=0), focus=6)
    return draw, O


@shot(84, 'coast')
def race2():
    """Last on the coast road, the gate in sight. He points the baton out behind: it goes off like a rocket, the nose comes up, and the truck flies past all three. The wash of it spins the bear round like a
    top; the log hangs on to its wheel. Through the gate, first."""
    O, g = Wd.coast()
    ex = coastset()
    GY, ON, N = 88, 26, 84
    gt = Gu.Guest('o/mr_turbo-race-gantry', h=8.6, idm=22, smooth=2)
    gt.place((0, GY, 0), 0)
    T = Truck(idm=15)
    P, Ba, Li, C = Pepe('shout', grip=True), Baton(), Lights(3), Chick(.30)
    G.lights((228, 42), (40, 24), (140, 10))
    Jt = Jet(['3dff7a', 'ffffff', 'b8ffb0', 'ffe27a'])
    Cf = [Wd.Burst(120, [('ffffff', 1), ('ff4a4a', 1), ('ffe27a', 1), ('37e0ff', 1), ('3dff7a', 1)], seed=50 + i, size=(.06, .24), floor=None, name=f'cf{i}', up=1.3, grav=3) for i in range(2)]
    yt = lambda f: .86 * f + .0060 * max(0, f - ON) ** 2
    rival = lambda y0, v: (lambda f: y0 + v * f)
    bear = Car('imagine', Mo.keys((-20, 2.6), (0, 2.0), (16, 2.9), (34, 1.7), (52, 2.4), (100, 2.6)), lambda f: 7.4 + .84 * f - 2.6 * smooth((f - 46) / 20), spun=lambda f: 360 * Mo.ease((f - 45) / 30), seed=0)
    toon = Car('cartoon', Mo.keys((-20, .4), (0, 1.0), (18, .1), (34, 1.3), (50, 3.0), (70, 2.5), (100, 2.8)), rival(13.0, .835), seed=1)
    log = Car('wooden', Mo.keys((-20, 2.6), (0, 3.0), (14, 1.9), (30, 3.1), (48, 2.2), (62, 3.3), (100, 2.2)), rival(18.2, .83), seed=2)
    tx = Mo.keys((-20, -.6), (0, -1.0), (12, .2), (24, -1.0), (38, -2.9), (56, -2.5), (72, -.7), (100, -.4))

    def truck(f):
        b = max(0, f - ON)
        vx, ax = tx(f + .5) - tx(f - .5), tx(f + 2) - 2 * tx(f) + tx(f - 2)
        pt = 12 * E_(b / 7) * (1 - E_((b - 15) / 9)) - 3 * pulse(f, ON + 25, 8) + .5 * math.sin(f * .9)
        return Vector((tx(f), yt(f), .02 + .03 * abs(math.sin(f * 1.3)) + .20 * math.sin(math.pi * min(1, max(0, b / 24))))), pt, max(-9, min(9, 110 * ax)) + .8 * math.sin(f * 1.1), max(-24, min(24, math.degrees(math.atan2(vx, .9)) * 2.2))
    bed = onbed(T, truck)
    a = Mo.Act(Mo.Rig(P), N, ground=lambda x, y: 0.0)
    a.carry = bed
    a.path, a.to = (lambda f: (0, .05)), Mo.keys((0, 205), (12, 212), (ON - 8, 262), (ON + 4, 268), (ON + 24, 250), (88, 225))
    a.lock = lambda f: 0.0 if 11 < f < ON - 4 else 1.0
    a.play(-14, Mo.clip('Sword_Idle', 1.1, loop=True))
    push = lambda f: E_((f - ON) / 5) * (1 - .55 * E_((f - ON - 18) / 16))
    a.dip = lambda f: .16 + .03 * math.sin(f * 1.3) + .20 * push(f)
    back = lambda f: E_((f - ON + 11) / 10)
    a.mods += [('Spine', lambda f: (8 + 6 * push(f) + 2 * math.sin(f * .9) * push(f), -12 * push(f) - 1.3 * truck(f)[2], -14 * back(f)))]
    a.reach += [dict(side='Left', at=lambda f: Vector((.05, -.60, 1.02)), w=lambda f: 1.0),
                dict(side='Right', at=lambda f: Vector((-.50, -.10, .98)).lerp(Vector((-.20, .58, .74 + .02 * math.sin(f * 2.1) * push(f))), back(f)) - Vector((0, 0, .16 * math.sin(math.pi * back(f)))), w=lambda f: 1.0)]
    a.look = dict(at=lambda f: Vector((-.5, -7, 1.3)).lerp(Vector((-.9, 3.5, 1.0)), E_((f - 8) / 9) * (1 - E_((f - ON - 7) / 9))), w=lambda f: .9)
    a.sq = Mo.keys((0, 1), (ON - 6, 1), (ON - 1, .93), (ON + 4, 1.05), (ON + 14, 1))
    a.free = True
    a.bake()
    print(a.report('race2 pepe'), flush=True)
    Tp = [(Wd.Burst(7, SMOKE, seed=300 + i, size=(.06, .30), floor=0, up=.5, grav=-.4, name=f'tp{i}'), 4 * i) for i in range(12)]

    def draw(f):
        b = max(0, f - ON)
        for c in (bear, toon, log):
            c.show(f)
        p, pt, rl, he = truck(f)
        T.place(p, he, -pt, rl, steer=he * .6)
        M = bed(f)
        Mo.grip(P, 'Right', 1.0), Mo.grip(P, 'Left', .7)
        a.show(f, 'grit' if f < ON else 'shout' if f < 74 else 'happy')
        s = back(f)
        d = (M.to_3x3() @ Vector((-.15 * (1 - s) - .05 - .62 * s, .96 * s - .15 * (1 - s), (1 - s) ** 1.7 + .05))).normalized()
        hd = a.hand('Right', f)
        Ba.at(hd + d * .18, d)
        Li.go(a.joint('Hips', f) - Vector((0, 0, .62)), f, 3)
        perch(C, a, f, 0, .05 * abs(math.sin(f * 1.1)) * push(f))
        tip = hd + d * 1.0
        Jt.go(tip - d * .1, d + Vector((.15, -.10, .02)), f, E_((f - ON) / 3) * (1 + .5 * pulse(f, ON, 8)) * (1 - E_((f - 78) / 6)))
        for b_, t0 in Tp:
            t = t0 + 48 * math.floor((f - t0) / 48)
            q = truck(t)[0]
            b_.go((q.x + (-.75, .75)[(t0 // 4) % 2], q.y - 1.6, .1), f - t if f - t < 14 and q.z < .12 else -1, v=3, bias=(0, 7, 1), drag=2.2, life=14)
        for i, o in enumerate(Cf):
            o.go(((-4, 4)[i], GY, 5), f - 74, v=13, bias=(0, 10, 2), drag=1.0)
        e = f / 88
        bo = E_(b / 8) * (1 - .6 * E_((b - 20) / 20))
        cm = Vector((p.x + Mo_race[0](f), p.y + Mo_race[1](f), Mo_race[2](f)))
        return dict(cam=(cm + shake(f, .010 + .05 * pulse(f, ON, 9)), (p.x * .55, p.y + Mo_race[3](f), 1.95 + .9 * smooth((f - 48) / 30)), 21 - 5 * bo, 7 - 13 * e), look=dict(white=.9 * smooth((f - 78) / 5)), focus=5)
    return draw, O
