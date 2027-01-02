# The ending on the motion layer, read by film.py last (the user, 2027-01-01: "when he kneels he just drops through the floor", "the players behind him float towards him instead of walk").
# He sits down on the gate's step. The girl from Arcadia runs up and holds out her hand; everybody he helped WALKS in on planted feet; they light the big lamp; he runs home.
STEP = .205                                                         # the step's height; its edge is at YD - 1.0
SEAT = YD - 1.03


def gate_floor(x, y):
    return STEP if abs(x) < 1.76 and YD - 1.0 < y < YD + .6 else 0.0


def walkto(p0, p1, t0, t1, end, lead=1.6):
    """Out of a door at p0, a soft curve, and to a stand at p1 looking `end`: path(f), heading(f), both smooth, never sideways. Before t0 he is still on his way (hidden behind the door)."""
    a, b = Vector((*p0, 0)), Vector((*p1, 0))
    L = (b - a).length
    c, d = a + Vector((0, 1, 0)) * L * .35, b - Vector((math.sin(math.radians(end)), math.cos(math.radians(end)), 0)) * min(lead, L * .3)
    N = 200
    C = [a * (1 - u) ** 3 + c * 3 * u * (1 - u) ** 2 + d * 3 * u * u * (1 - u) + b * u ** 3 for u in (i / N for i in range(N + 1))]
    S = [0.0]
    for i in range(N):
        S.append(S[-1] + (C[i + 1] - C[i]).length)
    T = t1 - t0
    v = S[-1] / (T - 7)                                              # full pace, the last 14 frames slow down

    def go(f):
        t = f - t0
        s = v * t if t < T - 14 else v * (T - 14) + v * 7 * (1 - (1 - min(1, (t - T + 14) / 14)) ** 2)
        if s <= 0:
            return a + Vector((0, 1, 0)) * s, 0.0
        i = min(N - 1, int(np.searchsorted(S, s) - 1))
        u = min(1, max(0, (s - S[i]) / max(1e-6, S[i + 1] - S[i])))
        d_ = C[i + 1] - C[i]
        return C[i].lerp(C[i + 1], u), math.degrees(math.atan2(d_.x, d_.y))
    F = range(-40, 260)
    P_, H_ = {f: go(f)[0] for f in F}, [go(f)[1] for f in F]
    H_ = [h_ + (end - h_) * Mo.ease((f - t1 + 9) / 12) for f, h_ in zip(F, H_)]
    k = np.exp(-(np.arange(-5, 6) / 3.0) ** 2)
    H_ = np.convolve(np.pad(H_, 5, 'edge'), k / k.sum(), 'valid')
    return (lambda f: tuple(P_[max(-40, min(259, int(round(f))))][:2])), (lambda f: float(H_[max(0, min(299, int(round(f)) + 40))]))


class Own:
    """A guest on his own bones and clips (the giant, the jaguar): the walk is driven by the ground he covers, and melts into his idle."""

    def __init__(s, g, walk, idle, path, to, stop=None, ifps=24, blend=8):
        full = lambda c: next(k for k in g.acts if k == c or k.startswith(c + '_') or k.endswith(c))
        walk, idle = full(walk), full(idle)
        s.g, s.walk, s.idle, s.path, s.to, s.stop, s.ifps, s.blend = g, walk, idle, path, to, stop, ifps, blend
        T = g.acts[walk].frame_range[1] / 24
        B_ = [b for b in g.arm.pose.bones if not any(q in b.name.lower() for q in ('ik', 'pole', 'ctrl', 'root'))]
        Z = []
        g.place((0, 0, 0), 180)
        for i in range(33):
            g.pose(walk, i / 32 * T, 24)
            bpy.context.view_layer.update()
            M = g.arm.matrix_world
            Z.append([list(M @ b.tail) for b in B_])
        Z = np.array(Z)
        H = Z[:, :, 2].max()
        lo = [j for j in range(len(B_)) if Z[:, j, 2].min() < .07 * H and np.ptp(Z[:, j, 1]) > .04 * H]
        v = []
        for j in lo:
            z, y = Z[:, j, 2], Z[:, j, 1]
            d = np.diff(y) * 32
            on = z[:-1] < z.min() + .2 * np.ptp(z)
            v += list(d[on & (d > 0)])
        s.cyc, s.T = (float(np.median(v)) if v else H), T
        print('OWN', g.uid, walk, 'cycle', round(s.cyc, 2), 'm, feet', len(lo), flush=True)
        s.run, d, q = {}, 0.0, None
        for f in range(-20, 260):
            p = Vector(path(f))
            d += (p - q).length if q else 0
            s.run[f], q = d, p

    def show(s, f):
        g = s.g
        g.sleep(True)
        k = Mo.ease((f - s.stop) / s.blend) if s.stop is not None else 0
        if k < 1:
            g.pose(s.walk, (s.run[int(f)] / s.cyc % 1) * s.T, 24)
        if k > 0:
            A_ = {b.name: (b.location.copy(), b.rotation_quaternion.copy(), b.scale.copy()) for b in g.arm.pose.bones} if k < 1 else None
            g.pose(s.idle, f / 24, s.ifps)
            if A_:
                for b in g.arm.pose.bones:
                    l, q, c = A_[b.name]
                    b.location, b.rotation_quaternion, b.scale = l.lerp(b.location, k), q.slerp(b.rotation_quaternion, k), c.lerp(b.scale, k)
        g.place((*s.path(f), 0), s.to(f))
        g.sleep(False)


def hide(g, v):
    for o in bpy.data.objects:
        if o.type == 'MESH' and (o in g.meshes or any(o.data == m_.data for m_ in g.meshes)):
            o.hide_render = v


def apart(name, L, n, ok=.52):
    """Nobody walks through anybody."""
    for i, (a_, p) in enumerate(L):
        for b_, q in L[:i]:
            d, f = min(((Vector(p(f)) - Vector(q(f))).length, f) for f in range(0, n, 2))
            if d < ok:
                print('CROWD Error', name, a_, b_, round(d, 2), 'm at', f, flush=True)


def perch(C, a, f, look=0.0, hop=0.0):
    """The chick on the brim: fixed to the head itself, whatever the head does; only the chick's own balance moves."""
    hop *= .5                                                                            # small hops: a chick that hangs in the air beside the hat reads as a floating sticker
    D, P, M = a.J[min(max(int(round(f)), a.F[0]), a.F[-1])]
    M = a._c(f) @ M
    q = M.to_quaternion() @ D['Head']
    up = q @ Vector((0, 0, 1))
    p = M @ P['Head'] + q @ Vector(CH) + Vector((0, 0, .02 * abs(math.sin(f * .45)) + hop))
    d = q @ Vector((0, -1, 0))
    C.g.sleep(True)
    C.g.place(p, math.degrees(math.atan2(d.x, d.y)) + look + 6 * math.sin(f * .21), 5 * math.sin(f * .9) + 25 * max(-1, min(1, -(up.x * d.x + up.y * d.y))) * -1, 6 * math.sin(f * .45 + 1))
    C.g.sleep(False)
    return p


def actor(uid, h, idm, v=False):
    g = Gu.soldier(h=h, idm=idm, smooth=6) if uid == 'soldier' else Gu.Guest(uid, h=h, idm=idm, smooth=2 if uid.startswith('ae') else 6, yaw=-90 if uid in ('cowboy', 'explorer_run', 'explorer_idle', 'o/tr_jaguar') else 0)
    if v:                                                            # party.py: he is going to make a peace sign
        guesthand(g)
    for o in g.meshes:
        if len(o.data.vertices) < 60000:
            G.proxy(o, 0, 0)
    return g


# who stands where at the gate, in every shot from here on: (name, model, height, place, walk, idle)
GIRL = (-.06, YD - 2.02)
FRIENDS = [('soldier', 'soldier', 1.85, (-1.95, YD - 3.9), 'Jog_Fwd_Loop', 'Idle_Loop'), ('boss', 'baton', 1.55, (1.95, YD - 2.9), 'Jog_Fwd_Loop', 'Idle_Loop'),
           ('bunny', AR + 'bunny', 1.2, (-1.95, YD - 2.95), 'Sprint_Loop', 'Idle_Loop'), ('samurai', 'samurai', 1.95, (2.95, YD - 3.8), 'Walk_Loop', 'Idle_Loop'),
           ('knight', 'ae_Knight', 1.7, (-3.4, YD - 4.2), 'Jog_Fwd_Loop', 'Idle_Loop'), ('explorer', 'explorer_idle', 1.75, (3.75, YD - 4.9), 'Walk_Loop', 'Idle_Loop'), ('cowboy', 'cowboy', 1.6, (-2.3, YD - 5.1), 'Walk_Loop', 'Idle_Loop')]
JAG = (2.45, YD - 5.3)
GIANT = (-.35, YD - 10.9)


def sit(P, n, t0, t1=None, y=SEAT, x=0.0):
    """An Act that sits down on the step at t0 and gets up again at t1."""
    a = Mo.Act(Mo.Rig(P), n, ground=gate_floor)
    return a


@shot(112, 'mall')
def alone():
    """The gate stays dark. He walks to its step with his head down, turns round and sits. The chick jumps down to his knee and looks at him. Then light falls on both of them, from the hall."""
    O = hall()
    P, Ba, D, C = Pepe('side', grip=True), Baton(), Door(), Chick(.30)
    G.lights((205, 34), (20, 30), (110, 8))
    T1, T2, S0 = 27, 41, 42                                          # at the step; turned round; down
    a = Mo.Act(Mo.Rig(P), 112, ground=gate_floor)
    Y = Mo.onward((-14, SEAT - 1.38), (0, SEAT - .86), (T1 - 6, SEAT - .12), (T1, SEAT))
    a.path = lambda f: (.10 * (1 - Mo.ease(f / T1)), Y(f) if f < T1 else SEAT)
    a.to = Mo.keys((0, 2), (T1 - 4, 2), (T2 - 6, 130), (T2 + 2, 180))
    a.play(-14, a.gait('Walk_Loop'))
    a.play(T1, Mo.clip('Walk_Loop', .8, loop=True), 4)               # two small steps on the spot carry him round
    a.play(T2 - 1, Mo.clip('Idle_Loop', 1, loop=True), 4)
    a.play(S0, Mo.clip('Sitting_Enter', 1.15), 5)
    a.play(S0 + 27, Mo.clip('Sitting_Idle_Loop', 1, loop=True), 8)
    a.lock = lambda f: 1 - Mo.ease((f - T1 + 4) / 4) * (1 - Mo.ease((f - T2 - 1) / 6))      # he turns on small steps: no foot is held while he goes round
    down = lambda f: Mo.ease((f - 2) / 10) * (1 - Mo.ease((f - 92) / 7))
    sat = lambda f: Mo.ease((f - S0 - 8) / 14)
    a.mods += [('Spine', lambda f: (9 * down(f) + 7 * sat(f) * down(f) + 1.5 * math.sin(f * .12) * sat(f), 0, 0)), ('Head', lambda f: (17 * down(f), 0, 0))]
    a.look = dict(at=lambda f: Vector((.25, YD - 5, .9)) if f > 88 else a.world(f) @ Vector((.22, -.42, .42)), w=lambda f: max(Mo.ease((f - 70) / 8) * (1 - Mo.ease((f - 84) / 5)), Mo.ease((f - 91) / 7)))
    lap = lambda x: (lambda f: a.world(f) @ Vector((x, -.30, .44)))
    a.reach += [dict(side='Right', at=lap(-.17), w=lambda f: Mo.ease((f - S0 - 14) / 12)), dict(side='Left', at=lap(.27), w=lambda f: Mo.ease((f - S0 - 16) / 12))]
    a.bake()
    print(a.report('alone pepe'), 'leg', round(a.R.leg, 3), 'hip', round(a.R.hipz, 3), flush=True)
    K0, K1 = 62, 74
    Sp = Wd.Burst(46, RAIN, seed=4, size=(.03, .10), grav=.25, up=.5, floor=0)
    kn = lambda f: a.joint('LeftLeg', f) + Vector((.0, .03, .085))

    def draw(f):
        D.go(f, [1] * 9)
        k = smooth((f - 82) / 16)
        G.lights((205, 34 - 10 * k), (20 + 8 * k, 30 + 12 * k), (110 + 60 * k, 8 + 22 * k))      # the doors behind us: warm light climbs up over them
        a.show(f, 'calm' if f < 62 else 'side' if f < 90 else 'shock' if f < 108 else 'smile_o')
        Mo.grip(P, 'Right', .55), Mo.grip(P, 'Left', .4)
        sling(Ba, P)
        perch(C, a, f, 50 * smooth((f - 50) / 6) * (f < K0))
        if f >= K0:                                                  # down onto his knee, a good look at him, and round to the light
            p0 = C.g.root.matrix_world.translation.copy()
            u = min(1, (f - K0) / (K1 - K0))
            p = p0.lerp(kn(f), smooth(u)) + Vector((0, -.16 * math.sin(math.pi * u), .22 * math.sin(math.pi * u)))
            ti = math.sin(min(1, max(0, (f - K1 - 2) / 8)) * math.pi) * 20
            hop_ = .07 * abs(math.sin((f - 92) * .42)) * (f > 92)
            C.g.place(p + Vector((0, 0, hop_)), 20 + 165 * smooth((f - 87) / 6), 14 * math.sin(math.pi * u) * (u < 1) + 5 * math.sin(f * .5) * (u >= 1), ti)
        Sp.go((.6, YD - 6.5, 1.6), f - 84, v=3.0, drag=.9, bias=(-.3, 13, .8), life=40)
        e = smooth(f / 111)
        cam = Vector((1.15 - .70 * e, YD - 4.7 + 1.05 * e, .60 + .10 * e))
        return dict(cam=(cam, (.02, SEAT, .93 - .20 * e), 27 + 1 * e, -3 + 3 * e), look=dict(blackout=(5.0 + 60 * k, 400, .30 + .65 * k), pool=.50 * (1 - k)), focus=3.2)
    return draw, O


@shot(156, 'mall')
def lineup():
    """Doors burn open in the hall. The girl from Arcadia is the first: she runs up and holds out her hand, and he takes it and gets up. Behind her they all come walking: the squad, the boss,
    the swordsman, the knight, the explorer with the big cat, the cowboy, and out of the biggest door the giant. It drives its fork into the floor (the whole hall hops), and gives him a nod. He nods back."""
    O = hall()
    P, Ba, C = Pepe('shock', grip=True), Baton(), Chick(.30)
    Dg = Door()
    N, SL = 156, 110                                                  # SL: the fork goes in
    G.lights((142, 32), (290, 26), (60, 12))
    DA, DB, DG, DK_ = (-2.9, YD - 9.6), (3.0, YD - 9.2), (.9, YD - 6.4), (-.4, YD - 15.5)
    Ds = [(Wd.Portal(R=r, col=c, seed=3 + i), p, t, z) for i, (p, r, c, t, z) in enumerate([((*DA, 1.45), 1.6, 'ffb02e', 2, 84), ((*DB, 1.45), 1.6, '37e0ff', 0, 999), ((*DG, 1.05), 1.15, '3dffa0', -6, 24), ((*DK_, 3.3), 3.7, 'ff6a2e', 16, 999),
                                                                                     ((-13, YD - 21, 9), 3.4, 'ff6ac0', 10, 999), ((13, YD - 19, 11), 3.4, '8adf6a', 20, 999), ((9, YD - 27, 21), 3.0, 'ffc83a', 28, 999)])]
    # him: on the step, then up on her hand
    A0, UP0 = 46, 60
    hd = lambda f: Vector((.13, SEAT - .46, .66 + .24 * Mo.ease((f - UP0 - 2) / 16)))
    a = Mo.Act(Mo.Rig(P), N, ground=gate_floor)
    a.path, a.to = (lambda f: (0, SEAT - .05 * Mo.ease((f - UP0) / 14))), Mo.keys((0, 180), (38, 180), (52, 172), (90, 172), (104, 186))
    a.play(-14, Mo.clip('Sitting_Idle_Loop', 1, loop=True))
    a.play(UP0, Mo.clip('Sitting_Exit', 1.1), 5)
    a.play(UP0 + 16, Mo.clip('Idle_Loop', 1, loop=True), 14)
    a.mods += [('Spine', lambda f: (10 * Mo.ease((f - UP0 + 6) / 8) * (1 - Mo.ease((f - UP0 - 8) / 12)) - 6 * math.exp(-((f - 6) / 5) ** 2), 0, 0))]
    a.sq = Mo.keys((0, 1), (UP0 + 14, 1), (UP0 + 20, 1.04), (UP0 + 27, 1))
    a.mods.append(('Head', lambda f: (22 * up_(f, 136, 146, 6, 7), 0, 0)))      # he nods back
    a.mods.append(('Spine', lambda f: (8 * up_(f, 136, 146, 6, 7), 0, 0)))
    lap = lambda x: (lambda f: a.world(f) @ Vector((x, -.30, .44)))
    a.reach += [dict(side='Right', at=lap(-.17), w=lambda f: 1 - Mo.ease((f - UP0 + 4) / 9)), dict(side='Left', at=lap(.27), w=lambda f: 1 - Mo.ease((f - 46) / 8)),
                dict(side='Left', at=hd, w=lambda f: Mo.ease((f - 50) / 9) * (1 - Mo.ease((f - 92) / 14)))]
    # she runs, stops, holds out her hand
    gp, gt = walkto(DG, GIRL, -4, 44, 2)
    b = Mo.Act(Mo.Rig(actor(AR + 'redhood', 1.3, 5)), N)
    b.path, b.to = gp, gt
    b.play(-14, b.gait('Sprint_Loop')), b.play(34, b.gait('Walk_Loop'), 6), b.play(43, Mo.clip('Idle_Loop', 1.2, loop=True), 6)
    b.reach.append(dict(side='Right', at=lambda f: hd(f) + Vector((.0, -.03, .0)), w=lambda f: Mo.ease((f - 39) / 11) * (1 - Mo.ease((f - 92) / 14))))
    b.look = dict(at=lambda f: Vector((0, SEAT - .1, .95 + .3 * Mo.ease((f - UP0) / 16))), w=lambda f: .9)
    b.mods.append(('Spine', lambda f: (11 * Mo.ease((f - 42) / 8) * (1 - Mo.ease((f - UP0 - 4) / 14)) - 7 * Mo.ease((f - UP0) / 6) * (1 - Mo.ease((f - UP0 - 14) / 10)), 0, 0)))
    wave(b, 'Left', 104, 999, 1, .8)
    alive(b, 1, 70)
    jolt(b, SL + 2, .15)
    b.bake()
    a.look = dict(at=lambda f: (Vector((.6, YD - 7, 1.1)).lerp(b.joint('Head', f), Mo.ease((f - 14) / 14))).lerp(Vector((-.5, YD - 9, 3.6)), Mo.ease((f - 88) / 10)), w=lambda f: .95 * (1 - .6 * up_(f, 136, 146, 6, 7)))
    alive(a, 0, 92, 130)
    jolt(a, SL + 1, .12)
    a.bake()
    print(a.report('lineup pepe')), print(b.report('lineup girl'), flush=True)
    hero_ = [('girl', gp)]
    WAY = dict(soldier=(DA, 4, 74), boss=(DB, 2, 72), bunny=(DG, 9, 62), samurai=(DB, 17, 94), knight=(DA, 16, 92), explorer=(DB, 32, 106), cowboy=(DA, 30, 104))
    Ac = []
    for i, (nm, uid, h_, at, wk, idl) in enumerate(FRIENDS):
        dr_, t0, t1 = WAY[nm]
        p_, t_ = walkto(dr_, at, t0, t1, math.degrees(math.atan2(-at[0], SEAT - at[1])))
        g = actor(uid, h_, 6 + i)
        c = Mo.Act(Mo.Rig(g), N, seed=i)
        c.path, c.to = p_, t_
        c.play(-14, c.gait(wk, mirror=.37 * i)), c.play(t1 - 3, Mo.clip(idl, 1.1, t0=.3 * i, loop=True), 8)
        c.look = dict(at=lambda f: Vector((0, SEAT, 1.05)), w=lambda f: .7)
        if nm == 'bunny':                                            # he cannot stand still
            c.reach += cheer(c, 1, 64, .24, .5)
        elif nm == 'soldier':
            salute(c, t1 - 2, t1 + 26), wave(c, 'Right', t1 + 34, 999, 1)
        elif nm == 'boss':
            wave(c, 'Right', 46, 92, 2), alive(c, 2, t1 + 6)
        elif nm == 'cowboy':
            wave(c, 'Right', 58, 999, 0, 1.2), alive(c, 3, t1 + 4)
        elif nm == 'samurai':
            bow(c, t1 + 2, t1 + 20), wave(c, 'Left', SL + 20, 999, 3, .7)
        elif nm == 'knight':
            c.reach += cheer(c, 2, t1 + 4, .20, .55)
        elif nm == 'explorer':
            wave(c, 'Left', 70, 999, 1, 1.1), alive(c, 1, t1 + 4)
        jolt(c, SL + 1 + i % 3, .17)
        c.bake()
        print(c.report('lineup ' + nm), flush=True)
        Ac.append((nm, g, c, p_, t0, dr_))
        hero_.append((nm, p_))
    jg = actor('o/tr_jaguar', 1.05, 14)
    jp, jt = walkto(DB, JAG, 40, 110, -20)
    J = Own(jg, 'preset:quadruped:walk', 'preset:quadruped:walk', jp, jt)
    dg = actor('ae_Big_Demon', 6.0, 15)
    dp, dt = walkto(DK_, GIANT, 26, 86, 0)
    K_ = Giant(dg, dp, dt, 82, T=SL, nods=[(121, 134, 50, 9), (146, 150, 24, 6)])
    FK = Vector((GIANT[0] - Giant.FORK.x, GIANT[1] - Giant.FORK.y, 0))
    Du = Wd.Burst(150, [('ffe27a', 1), ('ff8a4a', 1), ('ffffff', 1), ('8a5cff', 1), ('37e0ff', 1)], seed=12, size=(.05, .24), up=1.1, floor=0, grav=7)
    apart('lineup', hero_ + [('jaguar', jp), ('pepe', lambda f: a.path(f))], N)
    St = Wd.Burst(26, RAIN, seed=6, size=(.02, .05), grav=.9, up=.5, floor=0)
    cx, cy, cz = Mo.keys((0, 1.05), (30, 1.60), (54, 2.45), (78, 2.55), (94, 1.55), (111, .74), (155, .95)), Mo.keys((0, YD - .25), (30, YD - .85), (54, YD - 1.42), (78, YD - 1.42), (94, YD - .95), (111, YD - .26), (155, YD - .30)), Mo.keys((0, 1.28), (54, .98), (78, 1.08), (111, 2.20), (155, 2.06))
    tx, ty, tz = Mo.keys((0, -.5), (30, -.25), (54, 0), (78, -.05), (111, -.42), (155, -.36)), Mo.keys((0, YD - 5), (30, YD - 2.4), (54, SEAT - .48), (78, SEAT - .62), (94, YD - 3.4), (111, YD - 6), (155, YD - 6)), Mo.keys((0, 1.15), (30, .95), (54, .86), (78, 1.04), (111, 1.98), (155, 1.98))

    def draw(f):
        Dg.go(f, [1] * 9)
        a.show(f, 'shock' if f < 40 else 'smile_o' if f < 62 else 'smile' if f < 84 else 'shock' if f < 120 else 'smile' if f < 134 else 'happy')
        b.show(f)
        hide(b.R.who, f < 1)
        Mo.grip(P, 'Left', .65 * smooth((f - 52) / 6) * (1 - smooth((f - 93) / 5))), Mo.grip(P, 'Right', .5)
        for nm, g, c, p_, t0, dr_ in Ac:
            c.show(f)
            hide(g, p_(f)[1] < dr_[1] - .25)
        J.show(f), hide(jg, jp(f)[1] < DB[1] - .2)
        K_.show(f), hide(dg, dp(f)[1] < DK_[1] - .4), hidefork(K_, dp(f)[1] < DK_[1] - .4)
        Du.go(tuple(FK), f - SL, v=8.5, drag=2.0, life=34)
        kick = math.exp(-max(0, f - SL) / 4.5) * (f >= SL)
        for Dp, p, t, z in Ds:
            Dp.go(p, 0, smooth((f - t) / 9) * (1 - smooth((f - z) / 8)), f)
        sling(Ba, P)
        perch(C, a, f, 0, .09 * abs(math.sin(f * .45)) * smooth((f - 62) / 10) + .5 * Mo.arc(SL + 2, SL + 14, 1)(f))
        St.go((.2, SEAT - .5, .95), f - UP0 - 3, v=1.5, drag=2, life=22)
        return dict(cam=(Vector((cx(f), cy(f), cz(f))) + shake(f, .07 * kick), (tx(f), ty(f), tz(f)), 21 + 4 * smooth((f - 26) / 26) - 7 * smooth((f - 80) / 24) + 2.5 * smooth((f - 112) / 40), 4 - 6 * smooth(f / 111) + 2 * smooth((f - 112) / 40)), look={}, focus=3)
    return draw, O


def gathered(n, seed=0, skip=(), v=()):
    """All of them at their places, looking up at the gate: [(name, guest, Act not yet baked)]."""
    L = []
    for i, (nm, uid, h_, at, wk, idl) in enumerate([('girl', AR + 'redhood', 1.3, (-1.12, YD - 2.45), '', 'Idle_Loop')] + FRIENDS):
        if nm in skip:
            continue
        g = actor(uid, h_, 5 + i, nm in v)
        c = Mo.Act(Mo.Rig(g), n, seed=i)
        c.path, c.to = (lambda f, at=at: at), (lambda f, x=at[0]: -4 * x)
        c.play(-14, Mo.clip(idl, 1.1, t0=.3 * i + seed, loop=True))
        L.append((nm, g, c))
    return L


def cheer(c, i, t0, hgt=.20, w=.50):
    """Arms up and off the ground, each on his own beat."""
    k = .30 + .025 * (i % 3)
    t = t0 + (i * 5) % 9
    c.air = lambda f: hgt * abs(math.sin((f - t) * k)) if f > t else 0.0
    c.feet = lambda f: 1.0 if f <= t else 0.0
    c.dip = lambda f: .16 * (1 - abs(math.sin((f - t) * k))) * Mo.ease((f - t) / 3) if f > t else .16 * Mo.ease((f - t + 6) / 6)
    c.solid, H = True, c.R.hipz                                                           # knees bend on landing, the soles stay on the floor
    return [dict(side=s, at=lambda f, x=x: c.world(f) @ Vector((x * H, -.25 * H, (2.25 + .10 * math.sin((f - t) * 2 * k)) * H)), w=lambda f: Mo.ease((f - t + 5) / 11)) for s, x in (('Left', w), ('Right', -w))]


@shot(104, 'mall')
def relay():
    """Each of them lifts a hand and gives a little of their light. It all runs up into the lamp on top; it bursts on, and the whole hall jumps."""
    O = hall()
    P, Ba, D, C = Pepe('shock', grip=True), Baton(), Door(), Chick(.30)
    N, ON = 104, 64
    SC = ['ff8a3a', '3dffa0', '8adf6a', 'ff3a24', 'ffb02e', 'b8ff6a', 'ffc83a', 'ff6ac0']
    G.lights((205, 40), (30, 34), (120, 10))
    L = gathered(N)
    St = [Stream(SC[i], 44, 10 + i) for i in range(len(L))]
    for s in St:
        s.L = [(o, u, z * 1.7, an, r_) for o, u, z, an, r_ in s.L]
    for i, (nm, g, c) in enumerate(L):
        H, t = c.R.hipz, 2 + 4 * ((i * 3) % 8)
        c.reach += [dict(side='Right', at=lambda f, c=c, H=H: c.world(f) @ Vector((-.24 * H, -.55 * H, 2.0 * H)), w=lambda f, t=t: Mo.ease((f - t) / 9) * (1 - Mo.ease((f - ON - 1) / 10)))]
        c.reach += cheer(c, i, ON + 6, .20 + .05 * (i % 3))
        alive(c, i, 0, ON, .07)
        c.look = dict(at=lambda f: Vector(D.top), w=lambda f: .9)
        c.bake()
        print(c.report('relay ' + nm), flush=True)
    a = Mo.Act(Mo.Rig(P), N, ground=gate_floor)
    a.path, a.to = (lambda f: (0, YD - 2.35)), lambda f: 0
    a.play(-14, Mo.clip('Idle_Loop', 1, loop=True))
    a.look = dict(at=lambda f: Vector(D.top), w=lambda f: 1.0)
    alive(a, 0, 0, ON, .05)
    a.reach += cheer(a, 0, ON + 4, .26, .62)
    a.bake()
    print(a.report('relay pepe'), flush=True)
    Cu = Wd.Burst(220, RAIN, seed=8, size=(.09, .30), grav=.45, up=.4, floor=0)

    def draw(f):
        on = smooth((f - ON + 2) / 7)
        D.go(f, [1] * 9, top=on * (1.45 + .55 * math.exp(-max(0, f - ON - 4) / 5)))
        a.show(f, 'shock' if f < ON + 4 else 'shout' if f < ON + 14 else 'happy')
        Mo.grip(P, 'Left', .2), Mo.grip(P, 'Right', .2)
        for i, (nm, g, c) in enumerate(L):
            c.show(f)
            t = 2 + 4 * ((i * 3) % 8)
            St[i].go(c.hand('Right', min(f, ON)), D.top, f, smooth((f - t - 5) / 22) * (1 - smooth((f - ON - 4) / 8)))
        sling(Ba, P)
        perch(C, a, f, 0, .12 * abs(math.sin(f * .5)) * smooth((f - ON) / 5))
        Cu.go(tuple(D.top + Vector((0, -.5, 0))), f - ON, v=10, drag=1.6, bias=(0, -2.5, 0))
        e = smooth(f / 103)
        pop = math.exp(-max(0, f - ON) / 6) * (f >= ON)
        return dict(cam=(Vector((-.75 + .9 * e, YD - 9.5 + 1.0 * e, 1.15 + .1 * e)) + shake(f, .03 * pop), (0, YD, 2.7 + .95 * smooth((f - 8) / 46)), 16.5 - .8 * pop, -4 + 5 * e), look={}, focus=6)
    return draw, O


@shot(133, 'mall')
def thanks():
    """Thank you, everybody. The boss marches up and shakes his hand, far too hard: he comes off the floor with every shake. Then the girl gives him a peace sign and he gives one back. Behind them
    nobody keeps still: they jump, wave, salute, bow; the cat trots through, and the giant, its fork standing beside it, nods."""
    O = hall()
    P, Ba, C = Pepe('smile_o', grip=True), Baton(), Chick(.30)
    G.lights((35, 34), (200, 34), (330, 16))
    N, S0, S1 = 133, 30, 66                                          # the handshake: from, to
    PX, BX_ = Vector((-.26, YD - 2.62, 0)), Vector((.46, YD - 2.70, 0))
    a = Mo.Act(Mo.Rig(P), N)
    L = gathered(N, 2.0, v=('girl', 'explorer', 'soldier'))
    Ac = {nm: (g, c) for nm, g, c in L}
    b = Ac['boss'][1]
    PER = 8.6
    am = lambda f: up_(f, S0 + 5, S1 - 3, 3, 4)
    pump = lambda f: math.sin((f - S0 - 5) / PER * 2 * math.pi) * am(f)
    hd = lambda f: Vector((.085, YD - 2.52, .70 + .15 * pump(f)))
    # him
    a.path = lambda f: (PX.x, PX.y)
    a.to = Mo.keys((0, 128), (16, 104), (S0, 76), (S1 + 6, 76), (S1 + 18, -62), (106, -58), (116, 8), (132, 8))
    a.play(-14, Mo.clip('Idle_Loop', 1, loop=True))
    lift = lambda f: .17 * max(0, pump(f)) * (f > S0 + 10)
    a.air = lambda f: lift(f) + Mo.arc(112, 122, .16)(f) + Mo.arc(122, 132, .16)(f)
    a.feet = lambda f: 0.0 if lift(f) > .012 or 112 < f < 132 else 1.0
    a.lock = lambda f: 1.0 if f < S0 + 9 else 0.0
    a.solid = True
    a.dip = lambda f: .12 * max(0, -pump(f)) + .10 * up_(f, 106, 111, 5, 2)
    a.sq = lambda f: 1 + .07 * max(0, pump(f)) - .05 * max(0, -pump(f))
    alive(a, 0, S1 + 10, 108)
    a.reach += [dict(side='Right', at=lambda f: hd(f) + Vector((.055, 0, 0)), w=lambda f: up_(f, S0 - 7, S1, 8, 5)),      # his hand is short and sits close to the wrist: 5 cm further, or they shake air
                dict(side='Right', at=local(a, lambda f: -.36 + .07 * math.sin(f * 2.3), -.34, lambda f: .80 + .04 * math.sin(f * 2.3 + 1)), w=lambda f: up_(f, S1 + 1, S1 + 13, 4, 5))]      # ow: shaking it out
    pv = peace(a, 'Left', 88, 999, .62, None, .40)
    a.reach.append(dict(side='Right', at=local(a, -.52, -.12, 1.25), w=lambda f: Mo.ease((f - 110) / 6)))
    a.look = dict(at=lambda f: b.joint('Head', f).lerp(Ac['girl'][1].joint('Head', f), Mo.ease((f - S1 - 5) / 10)).lerp(Vector((.2, YD + 2, 1.5)), Mo.ease((f - 108) / 8)), w=lambda f: .9)
    # the boss: a businessman
    bp, bt = walkto((2.35, YD - 3.35), tuple(BX_[:2]), -6, 29, -74, lead=.7)
    b.path, b.to = bp, Mo.keys((0, bt(0)), (8, bt(8)), (16, bt(16)), (24, bt(24)), (30, -74), (S1 + 8, -74), (S1 + 22, -18), (132, -18))
    b.seq = []
    b.play(-14, b.gait('Walk_Loop')), b.play(25, Mo.clip('Idle_Loop', 1.1, loop=True), 7)
    b.lock = lambda f: 1.0 if f < S1 + 6 or f > S1 + 24 else 0.0
    b.dip = lambda f: .05 * max(0, -pump(f)) + .03 * up_(f, S0 + 4, S1, 4, 6)
    b.mods.append(('Spine', lambda f: (9 * up_(f, S0 - 8, S1, 8, 7) - 7 * pump(f), 0, 0)))
    b.reach.append(dict(side='Right', at=lambda f: hd(f) + Vector((-.03, 0, .01)), w=lambda f: up_(f, S0 - 12, S1, 11, 6)))
    b.look = dict(at=lambda f: a.world(f) @ Vector((0, 0, 1.0)), w=lambda f: .9 * (1 - Mo.ease((f - S1 - 8) / 10)))
    wave(b, 'Right', S1 + 24, 999, 2, .9), alive(b, 2, S1 + 24, k=.08)
    # the rest of them
    Vs = []
    for i, (nm, g, c) in enumerate(L):
        if nm == 'boss':
            continue
        c.look = dict(at=lambda f: a.world(f) @ Vector((0, 0, 1.0)), w=lambda f: .85)
        if nm == 'girl':
            c.path = lambda f: (-1.22 + .08 * Mo.ease((f - 70) / 14), YD - 2.95)
            c.to = Mo.keys((0, 40), (70, 40), (88, 24), (132, 20))
            alive(c, 1, k=.09)
            Vs.append((Peace(c, 'Right', 'redhood', .165), peace(c, 'Right', 74, 999, .62, 1.72, .50)))
            c.lock = lambda f: 1.0 if f < 66 or f > 92 else 0.0
        elif nm == 'bunny':
            c.path = lambda f: (-1.95, YD - 2.95)
            c.reach += cheer(c, 1, 0, .34, .5)
        elif nm == 'soldier':
            salute(c, 4, 34), alive(c, 2, k=.06)
            Vs.append((Peace(c, 'Right', 'soldier', .23), peace(c, 'Right', 50, 999, .50, 1.95, .40)))
            for t in (62, 73, 84, 95, 106, 117):
                jolt(c, t, .12, 9)
        elif nm == 'samurai':
            bow(c, 16, 40), alive(c, 3, k=.05), wave(c, 'Left', 62, 999, 3, .8)
        elif nm == 'knight':
            c.reach += cheer(c, 2, 6, .30, .55)
        elif nm == 'explorer':
            Vs.append((Peace(c, 'Left', 'explorer', .22), peace(c, 'Left', 14, 999, .46, 2.0, .30)))
            alive(c, 1, k=.09)
        elif nm == 'cowboy':
            wave(c, 'Right', 0, 999, 0, 1.3), alive(c, 3, k=.09)
            for t in (40, 51, 90, 101, 112):
                jolt(c, t, .16, 10)
        if nm in ('girl', 'cowboy', 'samurai', 'explorer') :
            for t in (111, 122):
                jolt(c, t + i % 2, .15, 9)
    Vp = Peace(a, 'Left', 'pepe', .17)
    for nm, g, c in L:
        if nm != 'boss':
            c.bake()
            print(c.report('thanks ' + nm), flush=True)
    b.bake(), a.bake()
    print(b.report('thanks boss')), print(a.report('thanks pepe'), flush=True)
    jg = actor('o/tr_jaguar', 1.05, 14)
    jp, jt = walkto(JAG, (1.45, YD - 4.35), -4, 74, -12)
    J = Own(jg, 'preset:quadruped:walk', 'preset:quadruped:walk', jp, jt)
    K_ = Giant(actor('ae_Big_Demon', 6.0, 15), lambda f: (GIANT[0] - .45, GIANT[1]), lambda f: 0, -99, stood=True, nods=[(20, 27, 26, 7), (98, 110, 46, 9)])
    apart('thanks', [('jaguar', jp), ('boss', bp)] + [(nm, c.path) for nm, g, c in L if nm != 'boss'] + [('pepe', a.path)], N, .46)
    Cu = Wd.Burst(150, RAIN, seed=8, size=(.03, .15), grav=.35, up=.8, floor=0)
    St = Wd.Burst(30, RAIN, seed=6, size=(.015, .05), grav=.9, up=.6, floor=0)
    E1 = Mo.keys((0, 0), (24, 0), (66, .12), (100, 1), (133, 1.08))

    def draw(f):
        a.show(f, 'smile_o' if f < S0 + 2 else 'shock' if f < S1 + 3 else 'side' if f < S1 + 13 else 'smile' if f < 92 else 'happy')
        Mo.grip(P, 'Right', .7 * up_(f, S0 - 3, S1, 4, 4) + .1), Mo.grip(P, 'Left', .15 * (1 - pv(f)))
        Vp.show(f, pv(f), .06 * math.sin(f * .5))
        for nm, g, c in L:
            c.show(f)
        for v_, k_ in Vs:
            v_.show(f, k_(f), .05 * math.sin(f * .45 + 1))
        J.show(f), K_.show(f)
        sling(Ba, P)
        perch(C, a, f, 0, .30 * max(0, pump(f)) + .22 * abs(math.sin(f * .28)) * (f > 108))
        Cu.go((0, YD - 5, 5.2), (f + 10) % 70, v=6, drag=1.2, life=64)
        St.go(hd(f), f - S0 - 2, v=1.6, drag=2, life=20)
        e = E1(f)
        cam = Vector((.16 - .28 * e, YD - .62 + .34 * e, 1.06 + .54 * e)) + shake(f, .010 * abs(pump(f)))
        return dict(cam=(cam, (.02 - .12 * e, YD - 2.7 - 1.6 * e, .93 + .51 * e), 19.5 - 1.5 * e, 3 * math.sin(f / 133 * math.pi) - 2), look={}, focus=2.2)
    return draw, O


@shot(112, 'mall')
def home2():
    """The gate is open. He waves, they wave; then he turns, runs, one foot on the step, and jumps through."""
    O = hall()
    P, Ba, D, C = Pepe('smile', grip=True), Baton(), Door(), Chick(.30)
    G.lights((210, 40), (25, 30), (110, 10))
    N, R0, J0, J1 = 112, 58, 84, 98
    X0 = YD - 2.9
    a = Mo.Act(Mo.Rig(P), N, ground=gate_floor)
    Y = Mo.onward((0, X0), (R0 - 1, X0), (R0 + 8, X0 + .35), (J0, YD - 1.05), (J1, YD + .9), (J1 + 20, YD + 3))
    a.path, a.to = (lambda f: (0, Y(f))), Mo.keys((0, 176), (40, 176), (R0, 4), (70, 0), (112, 0))
    a.play(-14, Mo.clip('Idle_Loop', 1, loop=True))
    a.play(44, Mo.clip('Walk_Loop', .9, loop=True), 4)
    a.play(R0 + 1, a.gait('Sprint_Loop'), 5)
    a.play(J0 - 1, lambda f, s: Mo.sample('Sprint_Loop', .21 + .05 * (f - s) / 14, True), 3)
    a.air = lambda f: (Mo.arc(J0, J1 + 4, .80)(f) - (gate_floor(0, Y(f)) if f > J0 else 0) + .62 * Mo.ease((f - J0) / 10))
    a.feet = lambda f: 0.0 if f > J0 else 1.0
    a.dip = lambda f: .18 * max(0, 1 - abs(f - J0 + 2) / 3) + .14 * max(0, 1 - abs(f - R0) / 4)
    wv = lambda f: math.sin(f * .62)
    a.reach += [dict(side='Right', at=lambda f: a.world(f) @ Vector((-.52 - .13 * wv(f), -.12, 1.30 + .02 * wv(f))), w=lambda f: Mo.ease((f - 2) / 8) * (1 - Mo.ease((f - 42) / 8))),
                dict(side='Left', at=lambda f: a.world(f) @ Vector((.60, -.3, 1.18)), w=lambda f: Mo.ease((f - J0 + 1) / 5)), dict(side='Right', at=lambda f: a.world(f) @ Vector((-.58, -.3, 1.18)), w=lambda f: Mo.ease((f - J0 + 1) / 5))]
    a.mods += [('Spine', lambda f: (12 * Mo.ease((f - R0) / 6), 5 * wv(f) * Mo.ease((f - 4) / 8) * (1 - Mo.ease((f - 40) / 8)), 0))]
    a.look = dict(at=lambda f: Vector((.2 + 1.4 * math.sin(f * .07), YD - 6.5, 1.5)), w=lambda f: .8 * (1 - Mo.ease((f - 40) / 8)))
    a.bake()
    print(a.report('home2 pepe'), flush=True)
    L = gathered(N, 1.0, v=('girl', 'cowboy'))
    Vs = []
    for i, (nm, g, c) in enumerate(L):
        H = c.R.hipz
        c.look = dict(at=lambda f: Vector((0, min(YD, Y(f)), 1.2)), w=lambda f: .9)
        if nm == 'girl':                                             # she runs along with him to the step, and there she stops and jumps
            y_ = Mo.onward((-14, YD - 2.45), (R0 + 3, YD - 2.45), (R0 + 10, YD - 2.2), (J0 + 2, YD - 1.42), (J0 + 8, YD - 1.38), (140, YD - 1.38))
            c.path, c.to = (lambda f, y_=y_: (-1.12 + .16 * Mo.ease((f - R0) / 20), y_(f))), (lambda f: 50 * (1 - Mo.ease((f - R0 + 4) / 9)))
            c.play(R0 + 3, c.gait('Jog_Fwd_Loop'), 5), c.play(J0 + 4, Mo.clip('Idle_Loop', 1.2, loop=True), 6)
            c.lock = lambda f: 0.0 if R0 - 6 < f < R0 + 4 else 1.0
            Vs.append((Peace(c, 'Right', 'redhood', .165), peace(c, 'Right', 8, R0 - 4, .62, 1.72, .50)))
            alive(c, 1, 0, R0, .09)
            wave(c, 'Left', J0 + 2, 999, 1, 1.2)
            jolt(c, J0 + 9, .20, 10), jolt(c, J0 + 19, .20, 10)
        elif nm == 'bunny':
            c.reach += cheer(c, 1, 2, .34, .5)
        elif nm == 'boss':
            wave(c, 'Right', 4, 999, 2, 1.1), alive(c, 2, k=.08)
            for t_ in (28, 39, 72, 83, 94):
                jolt(c, t_, .11, 9)
        elif nm == 'soldier':
            salute(c, 0, 34)
            c.reach += cheer(c, i, 50)
        elif nm == 'samurai':                                        # a bow
            bow(c, 14, 40), wave(c, 'Left', 58, 999, 3, .9), alive(c, 3)
        elif nm == 'cowboy':
            Vs.append((Peace(c, 'Left', 'cowboy', .20), peace(c, 'Left', 4, 999, .5, 2.0, .3)))
            alive(c, 0, k=.09)
        else:
            c.reach += cheer(c, i, 6, .28)
        c.bake()
        print(c.report('home2 ' + nm), flush=True)
    Cu = Wd.Burst(120, RAIN, seed=8, size=(.03, .16), grav=.4, up=1, floor=0)
    Sp = Wd.Burst(110, RAIN, seed=21, size=(.04, .17), grav=.5, up=.6, floor=0)      # the gate splashes when he goes through it

    GO = next(f for f in range(J0, N) if Y(f) > YD + .25)           # he is through
    print('THROUGH', GO, flush=True)

    def draw(f):
        D.go(f, [1] * 9, top=1, open_=smooth((f - 2) / 16) * (1 + .10 * math.exp(-max(0, f - J1) / 4) * (f >= J1 - 1)))
        a.show(f, 'smile_o' if f < 24 else 'happy' if f < R0 else 'shout')
        hide_ = f >= GO
        for o in bpy.data.objects:
            if hide_ and o.type == 'MESH' and (o == P.t.o or o.data == P.t.o.data):
                o.hide_render = True
        for nm, g, c in L:
            c.show(f)
        for v_, k_ in Vs:
            v_.show(f, k_(f), .05 * math.sin(f * .45 + 1))
        sling(Ba, P)
        perch(C, a, f, 0, .08 * abs(math.sin(f * .6)))
        Cu.go((0, YD - 4, 4.5), f % 56, v=7, drag=1.2)
        Sp.go((0, YD - .15, 1.75), f - GO, v=5.5, drag=1.6)
        e, u = smooth(f / J0), max(0.0, (f - J0 - 3) / (N - J0 - 3))
        rush = u * u * (1.6 - .6 * u)                               # the camera jumps after him
        return dict(cam=((.62 - .56 * e - .06 * rush, X0 - 3.9 + 1.3 * e + 3.3 * rush, 1.05 - .15 * e + .95 * rush), (0, YD - .8 * (1 - e) + .8 * rush, 1.55 - .25 * e + .62 * smooth((f - J0 + 4) / 16)), 21 - 2 * rush, 4 - 4 * e + 7 * rush), look=dict(white=smooth((f - 104) / 7)), focus=4)
    return draw, O
