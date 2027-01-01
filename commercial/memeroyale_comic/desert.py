# The desert on the motion layer, read by film.py last: the truck's leap, the ride on the biggest hen, the smallest one that stays.
FEATH = [('ffffff', 0), ('fff2e0', 0), ('ffd76a', 1)]
SAND = [('e8a04a', 0), ('ffc878', 0), ('ffe6b0', 1), ('c4704a', 0)]


class Hen:
    """A hen without bones that still acts: flank feathers open and close like wings (a shape key), squash, stretch, lean."""

    def __init__(s, h, idm=3):
        s.h = h
        s.g = Gu.Guest('o/chicken', h=h, idm=idm, smooth=3)
        o = s.g.meshes[0]
        me = o.data
        n = len(me.vertices)
        co = np.empty(n * 3)
        me.vertices.foreach_get('co', co)
        co = co.reshape(-1, 3)
        W = np.array(o.matrix_world)
        w = co @ W[:3, :3].T + W[:3, 3]                               # the hen's own space: x across, z up, in metres
        z, x = w[:, 2] / h, w[:, 0] / h
        k = np.clip((np.abs(x) - .17) / .12, 0, 1) * np.clip((z - .25) / .12, 0, 1) * np.clip((.72 - z) / .12, 0, 1)
        k = k * k * (3 - 2 * k)
        v = w + np.stack([np.sign(x) * k * .30 * h, k * .05 * h, k * .24 * h], 1)
        if not me.shape_keys:
            o.shape_key_add(name='Basis')
        sk = o.shape_key_add(name='flap')
        sk.data.foreach_set('co', ((v - W[:3, 3]) @ np.linalg.inv(W[:3, :3]).T).ravel())
        s.o = o
        G.proxy(o, 0, 0)

    def flap(s, v):
        for o in bpy.data.objects:
            if o.type == 'MESH' and o.data == s.o.data or (o.type == 'MESH' and o.name.endswith(s.o.name)):
                if o.data.shape_keys and 'flap' in o.data.shape_keys.key_blocks:
                    o.data.shape_keys.key_blocks['flap'].value = v

    def mat(s, p, to=180, pitch=0, roll=0, sq=1.0):
        return Matrix.Translation(p) @ Matrix.Rotation(math.radians(180 - to), 4, 'Z') @ Matrix.Rotation(math.radians(pitch), 4, 'X') @ Matrix.Rotation(math.radians(roll), 4, 'Y') @ Matrix.Diagonal((1 / math.sqrt(sq), 1 / math.sqrt(sq), sq, 1))

    def put(s, *a, **k):
        s.g.root.matrix_world = s.mat(*a, **k)


def bound(f, T, t0=0.0, H=.4):
    """One bounding hop after the other. -> height, pitch, squash, wings, phase 0..1 since the last contact."""
    u = ((f - t0) / T) % 1
    a = min(1, max(0, (u - .16) / .84))                               # on the ground for the first sixth
    z = H * 4 * a * (1 - a)
    sq = 1 - .16 * math.sin(math.pi * min(1, u / .22)) * (u < .22) + .07 * math.sin(math.pi * min(1, a * 2.2)) * (a > 0)
    return z, -11 * math.cos(math.pi * a) * (a > 0) * min(1, a * 6), sq, max(0, math.sin(2 * math.pi * (a - .05))) * (a > 0), u



@shot(50, 'dune')
def race1():
    """The cowboy's whole flock has bolted over the ramp. The red truck goes after them: Pepe ducks, and at the top he floats, one hand on the roof, hens flapping all round him."""
    O, h = Wd.dunes()
    Tk = Truck()
    P, Ba, Li = Pepe('shout', grip=True), Baton(), Lights(2)
    G.lights((215, 26), (20, 22), (110, 10))
    C = [0.0]
    for f in range(4 * 60):
        C.append(C[-1] + .25 * (1 - .46 * Mo.ease((f / 4 - 13) / 9)))
    clk = lambda f: C[int(round(f * 4))] if f >= 0 else float(f)
    TOP = 12.6

    def raw(t):
        y = 21 - .80 * t
        a_ = (TOP - y) / 19.2
        if a_ <= 0:
            return y, h(0, y), math.degrees(math.atan2(h(0, y - 1.3) - h(0, y + 1.3), 2.6))
        return y, h(0, TOP) + 7.4 * a_ - 4.6 * a_ * a_, 20 - 26 * smooth(a_ / 1.1)

    def truck(f):
        t = clk(f)
        y, z, _ = raw(t)
        pt = sum(raw(t + i * .5)[2] for i in range(-4, 5)) / 9
        return Vector((0, y, z)), pt, 4 * math.sin(t / 5)

    def bed(f):
        p, pt, rl = truck(f)
        return Matrix.Translation(p) @ Matrix.Rotation(math.radians(-pt), 4, 'X') @ Matrix.Rotation(math.radians(rl), 4, 'Y') @ Matrix.Translation((0, 1.20, 1.02))
    OFF = next(f for f in range(60) if raw(clk(f))[0] <= TOP)
    a = Mo.Act(Mo.Rig(P), 50, ground=lambda x, y: 0.0)
    a.carry = bed
    a.path, a.to = (lambda f: (0, 0)), lambda f: 180 + 8 * math.sin(f / 11)
    fl = lambda f: Mo.ease((f - OFF) / 7)
    a.air = lambda f: .34 * Mo.ease((f - OFF + 1) / 16) + .03 * math.sin(f * .35) * fl(f)
    a.feet = lambda f: 1.0 if f < OFF + 1 else 0.0
    a.play(-14, Mo.clip('Idle_Loop', 1.2, loop=True))
    a.play(OFF, Mo.clip('Jump_Loop', .8, loop=True), 8)
    a.dip = lambda f: .14 + .05 * math.sin(f * 1.3) * (1 - fl(f)) + .34 * Mo.ease((f - OFF + 8) / 6) * (1 - Mo.ease((f - OFF + 1) / 5)) - .14 * fl(f)
    a.mods += [('Spine', lambda f: (12 * (1 - fl(f)) - 4 * fl(f), 0, 5 * math.sin(f * .2))),
               ('LeftUpLeg', lambda f: (0, 0, 0) if f < OFF else (-30 * fl(f) + 9 * math.sin(f * .30) * fl(f), 0, 0)), ('RightUpLeg', lambda f: (0, 0, 0) if f < OFF else (16 * fl(f) + 9 * math.sin(f * .30 + 2) * fl(f), 0, 0)), ('RightLeg', lambda f: (26 * fl(f), 0, 0))]
    a.sq = Mo.keys((0, 1), (OFF - 7, 1), (OFF - 2, .90), (OFF + 4, 1.07), (OFF + 14, 1))
    a.reach += [dict(side='Left', at=lambda f: Vector((.40, -.62, 1.02)), w=lambda f: 1.0),
                dict(side='Right', at=lambda f: Vector((-.62 - .04 * math.sin(f * .3), -.14, 1.02 + .42 * Mo.ease((f - OFF + 2) / 10) + a.air(f))), w=lambda f: 1.0)]
    a.look = dict(at=lambda f: Vector((-2.0 + 4.5 * smooth((f - 18) / 16), -4, 1.5)), w=lambda f: .55)
    a.bake()
    print(a.report('race1 pepe'), 'off', OFF, flush=True)
    g = random.Random(8)
    HN = []
    for i in range(10):
        s_ = (1, -1)[i % 2]
        HN.append((Hen(g.uniform(.6, .9), 3 + i % 9), s_ * (g.uniform(2.1, 3.1) if s_ > 0 else g.uniform(2.4, 5.0)), g.uniform(-3.4, 2.6), g.uniform(-.3, 1.9) if s_ < 0 else g.uniform(-.9, .9), g.uniform(0, 6)))
    Du = Wd.Burst(150, SAND, seed=3, size=(.06, .40), floor=-3, up=.9)
    Fe = Wd.Burst(60, FEATH, seed=7, size=(.05, .13), floor=None, up=1.4, grav=.8, name='fe')

    def draw(f):
        t = clk(f)
        p, pt, rl = truck(f)
        Tk.place(p, 180, -pt, rl)
        Mo.grip(P, 'Right', 1.0), Mo.grip(P, 'Left', .8)
        a.show(f, 'grit' if f < OFF else 'shout' if f < 38 else 'happy')
        d = (bed(f).to_3x3() @ Vector((-.30 + .12 * math.sin(f * .3), -.25, 1))).normalized()
        Ba.at(a.hand('Right', f) + d * .18, d)
        hp = a.joint('Hips', f)
        Li.go(hp - Vector((0, 0, .62)), f, 2)
        for i, (c, x, dy, dz, q) in enumerate(HN):                    # each on its own thrown curve, beating its wings against it
            y = p.y + dy - .10 * (t - 14)
            up_ = smooth((TOP + 1.5 - y) / 4)
            b = math.sin(f * 1.15 + q)
            c.flap(up_ * (.5 + .5 * b))
            hz = bound(f, 7.5, q, .25)
            z = max(h(x, y) + hz[0], p.z + .55 + dz + .10 * b) if up_ > 0 else h(x, y) + hz[0]
            z = h(x, y) + hz[0] + (z - h(x, y) - hz[0]) * up_
            c.put((x, y, z), 180 + 14 * math.sin(q * 3), (-16 + 10 * b) * up_ + hz[1] * (1 - up_), 12 * math.sin(f * .22 + q) * up_, 1 + .05 * b)
        Du.go((0, 12.4, h(0, TOP) + .1), t - clk(OFF), v=10, bias=(0, -4, 3))
        Fe.go((-2.6, p.y - 1, p.z + 1.6), f - OFF - 4, v=6, drag=2)
        e = f / 49
        y = p.y
        cam = Vector((5.3 - .9 * e, y + 2.6 - 4.2 * smooth(e), max(p.z + 1.25, h(5.0, y + 2) + 1.0)))
        cam.z += .05 * math.exp(-max(0, f - OFF) / 4) * math.cos((f - OFF) * 2) if f >= OFF else 0
        return dict(cam=(cam, (.1, y + .55, p.z + 1.85), 22, 9 - 15 * e), look={}, focus=5.5)
    return draw, O


@shot(67, 'dune')
def chick():
    """If you cannot catch a hen, ride one: Pepe on the biggest, bounding over the sand, the baton going round like a lasso, and the whole flock falls in behind him."""
    O, h = Wd.dunes()
    P, Ba, Li = Pepe('shout', grip=True), Baton(), Lights(2)
    G.lights((215, 30), (20, 22), (110, 10))
    V, Y0, T, T0, H = .27, -18, 11.4, 2.5, .52
    Y = lambda f: Y0 - V * f
    gz = lambda f: sum(h(0, Y(f + i)) for i in range(-3, 4)) / 7
    Big = Hen(2.3, 3)

    def hen(f):
        z, pt, sq, wg, u = bound(f, T, T0, H)
        return Big.mat((0, Y(f), gz(f) + z), 180, pt * .9, 2.5 * math.sin(2 * math.pi * (f - T0) / (2 * T)), sq)
    seat = lambda f: hen(f) @ Matrix.Translation((0, .10, 1.10))
    a = Mo.Act(Mo.Rig(P), 67, ground=lambda x, y: 0.0)
    a.carry = lambda f: Matrix.Translation(seat(f).translation) @ seat(f).to_quaternion().to_matrix().to_4x4()
    hz = lambda f: bound(f, T, T0, H)[0]
    a.air = lambda f: .55 * max(0, hz(f - 2.2) - hz(f)) * .8                  # he leaves the saddle when she drops away under him
    a.feet = lambda f: 0.0
    a.play(-14, Mo.clip('Sitting_Idle_Loop', 1, loop=True))
    sp = lambda s: (lambda f: (14 + 6 * math.sin(2 * math.pi * (f - T0) / T + 1), -44 * s, 0))
    a.mods += [('LeftUpLeg', sp(1)), ('RightUpLeg', sp(-1)), ('LeftLeg', lambda f: (-24 + 9 * math.sin(2 * math.pi * (f - T0) / T), 0, 0)), ('RightLeg', lambda f: (-24 + 9 * math.sin(2 * math.pi * (f - T0) / T + .5), 0, 0)),
               ('Spine', lambda f: (10 - 9 * math.cos(2 * math.pi * (f - T0 - 1.5) / T), 0, 6 * math.sin(f * .18)))]
    la = lambda f: f * .52
    a.reach += [dict(side='Left', at=lambda f: Vector((.16, -.60, .42)), w=lambda f: 1.0),
                dict(side='Right', at=lambda f: Vector((-.52 + .15 * math.cos(la(f)), -.06 + .15 * math.sin(la(f)), 1.22 + a.air(f))), w=lambda f: 1.0)]
    a.look = dict(at=lambda f: Vector((.6 - 1.6 * smooth((f - 30) / 20), -5, 1.0)), w=lambda f: .7)
    a.bake()
    print(a.report('chick pepe'), flush=True)
    g = random.Random(3)
    FL = [(Hen(g.uniform(.65, 1.05), 4 + i % 9), (-1, 1)[i % 2] * (1.55 + 1.15 * (i // 2) * .8) + g.uniform(-.15, .15), .6 + .95 * (i // 2) + g.uniform(-.3, .3), g.uniform(6.2, 8.4), g.uniform(0, 8)) for i in range(11)]
    Tk = Truck()
    cb = Gu.Guest('cowboy', h=1.7, yaw=-90, idm=9, smooth=6)
    for o in cb.meshes:
        G.proxy(o, 0, 0)
    tp = lambda f: Vector((-4.9, Y(f) + 7.5, sum(h(-4.9, Y(f) + 7.5 + i) for i in (-1, 0, 1)) / 3 + .05 * math.sin(f * .9)))
    c = Mo.Act(Mo.Rig(cb), 67, ground=lambda x, y: 0.0)
    c.carry = lambda f: Matrix.Translation(tp(f)) @ Matrix.Rotation(math.radians(1.5 * math.sin(f * .8)), 4, 'Y') @ Matrix.Translation((0, 1.20, 1.02))
    c.to = lambda f: 168
    c.play(-14, Mo.clip('Idle_Loop', 1.3, loop=True))
    c.dip = lambda f: .08 + .03 * math.sin(f * .9)
    c.reach.append(dict(side='Right', at=lambda f: Vector((-.40 + .22 * math.sin(f * .55), -.1, 1.75)), w=lambda f: 1.0))
    c.bake()
    St = [Wd.Burst(26, SAND, seed=30 + i, size=(.05, .20), floor=-9, up=.9, name=f'st{i}') for i in range(6)]
    Fe = [Wd.Burst(12, FEATH, seed=50 + i, size=(.05, .13), floor=None, up=1.4, grav=1.2, name=f'fe{i}') for i in range(6)]

    def draw(f):
        z, pt, sq, wg, u = bound(f, T, T0, H)
        Big.g.root.matrix_world = hen(f)
        Big.flap(.15 + .85 * wg)
        Mo.grip(P, 'Right', 1.0), Mo.grip(P, 'Left', .9)
        a.show(f, 'shout' if f % 46 < 30 else 'happy')
        d = Vector((.55 * math.cos(la(f) + .5), .55 * math.sin(la(f) + .5), .75)).normalized()
        Ba.at(a.hand('Right', f) + d * .22, d)
        hp = a.joint('Hips', f)
        Li.go(hp - Vector((0, 0, .50)), f, 2)
        for cc, x, dy, t_, q in FL:
            y = Y(f) + dy + .35 * math.sin(f * .06 + q)
            b_ = bound(f, t_, q, .22 * cc.h + .1)
            cc.flap(.9 * b_[3])
            cc.put((x, y, h(x, y) + b_[0]), 180 + 7 * math.sin(f * .1 + q), b_[1] * .9, 6 * math.sin(f * .4 + q), b_[2])
        Tk.place(tp(f), 180, 0, 1.5 * math.sin(f * .8))
        c.show(f)
        for i in range(6):                                           # sand where she lands, feathers where she lifts
            t = T0 + T * i
            St[i].go((0, Y(t) - .1, h(0, Y(t)) + .05), f - t, v=5, bias=(0, 2.5, 1), drag=2, life=20)
            Fe[i].go((0, Y(t + 3) + .6, gz(t + 3) + 1.5), f - t - 3, v=4, bias=(0, 1, 0), drag=2, life=26)
        e = f / 66
        y, zc = Y(f), gz(f)
        az = math.radians(42 - 34 * smooth(e))
        return dict(cam=(Vector((math.sin(az) * 5.3, y - math.cos(az) * 5.2, max(zc + 1.25 + .35 * e, h(math.sin(az) * 5.3, y - math.cos(az) * 5.2) + .8))), (0, y + .9, zc + 2.05 + .30 * z), 21, 8 - 13 * e), look={}, focus=4.5)
    return draw, O


@shot(96, 'dune')
def chick2():
    """Every hen is home. The smallest one looks up at him, gathers itself, hops - and sits on his hat. He rolls his eyes up at it. The cowboy holds out a light; both touch their hats."""
    O, h = Wd.dunes()
    P, Ba, Li, C = Pepe('smile', grip=True), Baton(), Lights(3), Chick(.30)
    Y, X = -24, -.35
    Z_ = h(0, Y)
    G.lights((215, 30), (20, 26), (110, 10))
    U0, U1, L0, L1 = 24, 37, 58, 82
    c0 = Vector((X - .72, Y - .70, h(X - .72, Y - .70)))
    cb = Gu.Guest('cowboy', h=1.55, yaw=-90, idm=9, smooth=6)
    for o in cb.meshes:
        G.proxy(o, 0, 0)
    W = (1.55, Y + .15)
    c = Mo.Act(Mo.Rig(cb), 96, ground=h)
    c.path, c.to = (lambda f: W), lambda f: 232
    c.play(-14, Mo.clip('Idle_Loop', 1, loop=True))
    c.look = dict(at=lambda f: Vector((X, Y, Z_ + 1.3)), w=lambda f: .8)
    off = lambda f: Mo.ease((f - 46) / 9) * (1 - Mo.ease((f - 64) / 9))
    brim = lambda f: Mo.ease((f - 74) / 7) * (1 - Mo.ease((f - 90) / 8))
    c.reach += [dict(side='Right', local=True, at=lambda f: Vector((-.16, -.56, .98)), w=off), dict(side='Left', local=True, at=lambda f: Vector((.24, -.27, 1.50)), w=brim)]
    c.mods.append(('Spine1', lambda f: (7 * off(f) + 8 * brim(f), 0, 0)))
    c.bake()
    print(c.report('chick2 cowboy'), flush=True)
    a = Mo.Act(Mo.Rig(P), 96, ground=h)
    a.path, a.to = (lambda f: (X, Y)), Mo.keys((0, 184), (46, 184), (60, 158), (96, 156))
    a.play(-14, Mo.clip('Idle_Loop', 1, loop=True))
    wc = lambda f: 1 - Mo.ease((f - 26) / 7)                        # the chick, then up at his own hat, then the cowboy
    wu = lambda f: Mo.ease((f - 27) / 7) * (1 - Mo.ease((f - 48) / 7))

    def eye(f):
        u = max(0, min(1, (f - U0) / (U1 - U0)))
        q = c0 + Vector((.3 * u, 0, .2 + 1.5 * u))
        top = Vector((X, Y - .8, Z_ + 2.3))
        return q.lerp(top, smooth((f - 30) / 7)).lerp(Vector((W[0], W[1], Z_ + 1.25)), smooth((f - 48) / 9))
    a.look = dict(at=eye, w=lambda f: .95 - .45 * wu(f))
    a.dip = lambda f: .10 * wc(f) + .07 * math.exp(-max(0, f - U1) / 4) * math.cos(max(0, f - U1) * .9) * (f >= U1)
    a.mods += [('Spine', lambda f: (11 * wc(f) - 6 * wu(f) + 7 * Mo.ease((f - 74) / 7) * (1 - Mo.ease((f - 90) / 8)), -6 * wc(f), 0))]
    a.sq = Mo.keys((0, 1), (U1 - 1, 1), (U1 + 2, .93), (U1 + 6, 1.03), (U1 + 10, 1))
    a.reach += [dict(side='Right', local=True, at=lambda f: Vector((-.44, -.34, 1.22)), w=lambda f: Mo.ease((f - 76) / 7) * (1 - Mo.ease((f - 91) / 8)))]
    a.bake()
    print(a.report('chick2 pepe'), flush=True)
    g = random.Random(5)
    HN = [(Hen(g.uniform(.6, 1.05), 4 + i % 9), (1, -1)[i % 2] * (1.9 + .62 * (i // 2)) + g.uniform(-.1, .1) + .3, 2.0 + 1.1 * ((i * 5) % 4) + g.uniform(-.2, .2), g.uniform(8, 11), g.uniform(0, 9)) for i in range(10)]
    w = give(lambda f: c.hand('Right', f) + Vector((0, 0, .12)), lambda f: Li.spot(2, 3, (X, Y, Z_), f), L0, L1, .15)
    Tr = Trail('ffc83a')
    Fe = Wd.Burst(16, [('ffe07a', 1), ('fff2c0', 0)], seed=4, size=(.02, .06), floor=None, up=1.2, grav=1.0, name='fe')

    def draw(f):
        a.show(f, 'smile' if f < U0 + 3 else 'shock' if f < 44 else 'blink' if f in (44, 45) else 'smile' if f < 70 else 'happy')
        c.show(f)
        sling(Ba, P)
        for cc, x, dy, t_, q in HN:                                  # pecking, looking up, a hop now and then
            u = ((f / 24 * .55 + q) % 2.2)
            pk = math.sin(math.pi * min(1, u / .5)) ** 2 if u < .5 else 0
            b_ = bound(f, t_, q, .10) if (q % 3) < 1 else (0, 0, 1, 0, 0)
            cc.flap(.7 * b_[3])
            cc.put((x, Y + dy, h(x, Y + dy) + b_[0]), 180 + 38 * math.sin(q * 2.1) + 5 * math.sin(f * .09 + q), 26 * pk + b_[1], 3 * math.sin(f * .2 + q), b_[2])
        perch(C, a, f, 14 * math.sin(f * .1) * smooth((f - U1 - 4) / 8), .05 * abs(math.sin((f - U1) * .55)) * math.exp(-(f - U1) / 7) if f >= U1 else 0)
        if f < U1:
            to, R_ = C.g.root.matrix_world.translation.copy(), C.g.root.matrix_world.to_quaternion()
            u = max(0, (f - U0) / (U1 - U0))
            p = c0.lerp(to, u) + Vector((-.10 * math.sin(math.pi * u), -.16 * math.sin(math.pi * u), .55 * math.sin(math.pi * u)))
            p.z += .05 * abs(math.sin(f * .55)) * (f < U0 - 7)
            cr = Mo.ease((f - U0 + 7) / 5) * (1 - Mo.ease((f - U0) / 2))          # it gathers itself first
            sq = 1 - .30 * cr + .22 * math.sin(math.pi * min(1, u * 1.6)) * (u > 0) * (u < .62)
            M = Matrix.Translation(p) @ Matrix.Rotation(math.radians(180 - 128 + 20 * math.sin(f * .25) * (f < U0 - 7)), 4, 'Z').to_quaternion().slerp(R_, smooth(u)).to_matrix().to_4x4()
            C.g.root.matrix_world = M @ Matrix.Rotation(math.radians(-24 * (1 - cr) * (f < U0) - 20 * math.sin(math.pi * u)), 4, 'X') @ Matrix.Diagonal((1 / math.sqrt(sq), 1 / math.sqrt(sq), sq, 1))
        land = C.g.root.matrix_world.translation
        Fe.go(tuple(land), f - U1, v=2.0, drag=2.4, life=20)
        p = w(f) if f < L1 else None
        pre = smooth((f - 47) / 6)
        if f < L0 and pre > 0:
            p = c.hand('Right', f) + Vector((0, 0, .12))
        Li.go((X, Y, Z_), f, 3 if f >= L1 else 2, at={2: p} if p is not None else {})
        if f < L0 and pre > 0:
            o = Li.L[2]
            o.matrix_world = o.matrix_world @ Matrix.Scale(max(.01, pre), 4)
        Tr.go(lambda t: w(t) if L0 <= t < L1 + 6 else None, f)
        e = smooth(f / 95)
        g_ = smooth((f - 44) / 18)
        return dict(cam=((X + .15 + .50 * g_, Y - 3.05 - .45 * g_ + .2 * e, Z_ + 1.20 + .10 * e), (X + .05 + .62 * g_, Y, Z_ + 1.22 + .10 * e), 27, -3 + 4 * e), look=dict(
            marks=[(tuple(land), dict(r=.24, age=f - U1, col='ffe14a'))] if 0 <= f - U1 < 5 else []), focus=3.6)
    return draw, O
