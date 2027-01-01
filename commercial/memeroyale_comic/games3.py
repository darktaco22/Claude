# Skyhop and A Hundred Blades on the motion layer, read by film.py after games2.py.
JUMP = lambda ph: (lambda f, s: Mo.sample('Sprint_Loop', (.21 + ph + .05 * (f - s) / 8) % .6667, True))


@shot(133, 'hop')
def hop():
    """A cub has fallen off the tower in the sky. Up they go, block after block, the little one on his back; every block gives under his feet and throws him on."""
    O, g = Wd.skyhop()
    P, Li, C = Pepe('grit', grip=True), Lights(5), Chick(.30)
    cb, ma = cub('cub', .50), cub('ma', 1.5, 15)
    G.lights((205, 46), (30, 24), (110, -10))
    H_, ST, N = Wd.HOPS[4:], 16.6, 133                             # eight jumps, a beat and a half each: time enough to see every trick
    tp = serpent.boxes('top', [('c', (.9, -3.0, 20.79), (5.2, 3.2, .4), None), ('t', (.9, -3.0, 20.4), (4.4, 2.6, .4), None), ('p', (.9, -3.0, 20.05), (2.2, 1.4, .3), None)], dict(c=Wd.m('tp_c', 'ffd24a'), t=Wd.m('tp_t', 'fff2e0'), p=Wd.m('tp_p', 'ff7ab0', 27)))
    serpent.put('top', tp)                                           # the same last block as in the next shot, and she waits at the same place
    Pf = [Wd.Burst(14, [('ffffff', 0), ('ffe27a', 1)], seed=i, size=(.05, .16), name=f'pf{i}', floor=None, grav=3) for i in range(9)]

    def where(f):
        k = min(len(H_) - 1.001, max(0, f / ST))
        i = int(k)
        u = k - i
        a_, b = Vector(H_[i]), Vector(H_[i + 1])
        w = min(1, max(0, (u - .18) / .82))
        p = a_.lerp(b, w)
        p.z += 1.15 * 4 * w * (1 - w)
        return p, w, i, u
    HD = [math.degrees(math.atan2(b[0] - a_[0], b[1] - a_[1])) for a_, b in zip(H_, H_[1:])]
    for i in range(1, len(HD)):                                      # no heading ever jumps a full turn
        while HD[i] - HD[i - 1] > 180:
            HD[i] -= 360
        while HD[i] - HD[i - 1] < -180:
            HD[i] += 360
    An = []
    for h_ in H_:                                                   # where each block lies round the tower
        q_ = math.degrees(math.atan2(h_[1] - 1.2, h_[0]))
        while An and q_ < An[-1] - 180:
            q_ += 360
        An.append(q_)
    AN = Mo.keys(*[(k, q_) for k, q_ in enumerate(An)])
    hd = Mo.keys(*[((i + .55) * ST, h_) for i, h_ in enumerate(HD)])
    a = Mo.Act(Mo.Rig(P), N)
    a.path, a.to, a.air = (lambda f: tuple(where(f)[0][:2])), hd, lambda f: where(f)[0].z + Tk.up(f)
    a.feet = lambda f: 0.0
    a.play(-14, Mo.clip('NinjaJump_Idle_Loop', 1, loop=True))
    SHOW = ['front', 'splits', 'wheel', 'spin', 'back', 'sit', 'cork', 'layout', 'star']
    Tk = Tricks(a, [((i + .18) * ST, (i + 1) * ST, k) for i, k in enumerate(SHOW)])
    con = lambda f: max(0, 1 - abs(((f / ST + .5) % 1) - .5 - .10) * ST / 2.0)      # how deep he sits in the landing
    air_ = lambda f: where(f)[1] * (1 - where(f)[1]) * 4
    a.dip = lambda f: .34 * con(f)
    a.sq = lambda f: 1 - .09 * con(f) + .06 * max(0, 1 - abs(where(f)[1] - .25) * 5)
    a.mods += [('Spine', lambda f: (12 - 10 * air_(f) - 6 * Tk.env(f)[1], 0, 0)), ('Head', lambda f: (-10, 0, 0))]
    a.reach[:0] = [dict(side='Left', at=local(a, .50, -.34, .92), w=lambda f: .9 * (1 - Tk.env(f)[1])), dict(side='Right', at=local(a, -.50, -.34, .92), w=lambda f: .9 * (1 - Tk.env(f)[1]))]
    a.look = dict(at=lambda f: Vector(H_[min(len(H_) - 1, where(f)[2] + 2)]) + Vector((0, 0, .8)), w=lambda f: .7 * (1 - Tk.env(f)[1]))
    a.bake()
    print(a.report('hop pepe'), flush=True)
    back = []                                                        # the cub hangs on behind: it comes after every jump, a little late
    v = Vector()
    c0 = None
    for f in range(-14, N + 1):
        D, P_, M = a.J[f]
        t = M @ (P_['Spine2'] + D['Spine2'] @ Vector((0, .40, -.10)))
        c0 = t.copy() if c0 is None else c0
        v = (v + (t - c0) * .42) * .62
        c0 = c0 + v
        c0 = t + (c0 - t) * min(1, .22 / max(.01, (c0 - t).length))
        back.append(c0.copy())

    Cl = [Wd.Burst(10, [(c, 1)], seed=60 + i, size=(.04, .11), floor=None, name=f'cl{i}', up=.8, grav=5) for i, c in enumerate(('ff5a8a', 'ffd24a', '4ac8ff', '7ae05a'))]

    def draw(f):
        Mo.grip(P, 'Left', .1), Mo.grip(P, 'Right', .1)
        p, w, i, u = where(f)
        a.show(f, 'shout' if .2 < w < .8 and i % 3 != 1 else 'happy' if i in (3, 5) else 'grit')
        r = a.tilt(f)
        cb(back[f + 14], hd(f) - r[2], r[0] - 10 - 14 * (w - .5), r[1] + 5 * math.sin(f * .8))      # he hangs on through all of it
        ma(Vector((2.25, -2.65, 21.76)) + Vector((0, 0, .10 * abs(math.sin(f * .28)))), 238, 0, 4 * math.sin(f * .28))
        Li.go(a.joint('Hips', f) - Vector((0, 0, .62)), f, 5)
        birdie(C, a, Tk, f, .06 * air_(f))
        for j, b in enumerate(Pf):
            b.go(Vector(H_[j]) + Vector((0, 0, .05)), f - (j * ST + .4), v=3.5, drag=3, life=16)
        for j, b in enumerate(Cl):                                   # a puff of colour at the top of a trick
            n_ = [k for k in range(8) if k % 4 == j and (k + .6) * ST <= f]
            t_ = (n_[-1] + .6) * ST if n_ else 999
            b.go(where(t_)[0] + Vector((0, 0, 1.0 + Tk.up(t_))) if n_ else (0, 0, -50), f - t_, v=5, drag=2.5, life=16)
        e = f / 132
        W_ = [where(min(140, max(0, f + k)))[0] for k in range(-6, 7)]
        m_ = sum(W_, Vector()) / 13
        c_ = m_.lerp(where(f)[0] + Vector((0, 0, Tk.up(f))), .45)    # half with him, half calm
        an = math.radians(AN(f / ST) + 34 - 26 * e)                    # ahead of him on his way round: we see his face
        r_ = 7.6 - 1.3 * math.sin(math.pi * e)
        return dict(cam=((math.cos(an) * r_, 1.2 + math.sin(an) * r_, m_.z + 1.5 - .9 * math.sin(f / 21) - .8 * e), (c_.x * .92, 1.2 + (c_.y - 1.2) * .92, c_.z + .75), 24, -12 + 22 * e), look={}, focus=6)
    return draw, O


@shot(80, 'hop')
def hop2():
    """On the very top. The cub jumps into its mother's arms, and she bounces for joy until the whole block shakes: Pepe has to wave his arms to stay on. All the clouds of the evening lie below them."""
    O, g = Wd.skyhop()
    P, Li, C = Pepe('smile', grip=True), Lights(6), Chick(.30)
    cb, ma = cub('cub', .50), cub('ma', 1.5, 15)
    T, N = Vector((0, -3.0, 21.0)), 80
    M = dict(c=Wd.m('tp_c', 'ffd24a'), t=Wd.m('tp_t', 'fff2e0'), p=Wd.m('tp_p', 'ff7ab0', 27))
    top = serpent.put('top', serpent.boxes('top', [('c', (T.x + .9, T.y, T.z - .21), (5.2, 3.2, .4), None), ('t', (T.x + .9, T.y, T.z - .6), (4.4, 2.6, .4), None), ('p', (T.x + .9, T.y, T.z - .95), (2.2, 1.4, .3), None)], M))
    G.lights((205, 40), (30, 30), (110, -6))
    X, ME = T + Vector((-.75, 0, 0)), T + Vector((2.25, .35, .76))
    Ht = Wd.Burst(26, [('ff6ac0', 1), ('ffffff', 1), ('ffe27a', 1)], seed=4, size=(.05, .16), floor=None, grav=-1, name='ht')
    w = give(ME + Vector((-.9, -.3, .2)), lambda f: Li.spot(5, 6, X, f), 44, 66, .1)
    Tr = Trail('ff6ac0')
    BO = (25, 34, 43)                                                # she lands
    mz = lambda f: max([0] + [.42 * 4 * u * (1 - u) for t in BO for u in [(f - t + 9) / 9] if 0 < u < 1])
    tilt = lambda f: sum(2.6 * math.exp(-(f - t) / 7) * math.sin((f - t) * .55) for t in BO if f >= t)
    Q_ = lambda f: Matrix.Translation(T + Vector((.9, 0, 0))) @ Matrix.Rotation(math.radians(tilt(f)), 4, 'Y') @ Matrix.Translation(-T - Vector((.9, 0, 0)))
    wob = lambda f: E_((f - 24) / 4) * (1 - E_((f - 48) / 8))
    a = Mo.Act(Mo.Rig(P), N, ground=lambda x, y: T.z)
    a.carry = Q_
    a.path, a.to = (lambda f: (X.x, X.y)), Mo.keys((0, 92), (52, 92), (64, 118), (80, 118))
    a.play(-14, Mo.clip('Idle_Loop', 1, loop=True))
    a.tilt = lambda f: (-9 * math.sin((f - 24) * .42) * wob(f), 0, 0)
    a.dip = lambda f: .12 * wob(f)
    a.reach += [dict(side=s, at=local(a, x, lambda f, x=x: -.12 + .34 * math.cos((f - 24) * .62 + (x > 0) * 3.1), lambda f, x=x: 1.16 + .26 * math.sin((f - 24) * .62 + (x > 0) * 3.1)), w=wob) for s, x in (('Left', .58), ('Right', -.58))]
    UP = [(t + .5, t + 8, .20 + .05 * i) for i, t in enumerate(BO)] + [(53, 60, .16), (66, 77, .62)]      # every time she lands he is thrown up too; the light comes, and he jumps for joy
    Tk = Tricks(a, [(66, 77, 'star')])
    a.air = lambda f: sum(Mo.arc(*q)(f) for q in UP)
    a.feet = lambda f: 0.0 if any(q[0] < f < q[1] for q in UP) else 1.0
    d0 = a.dip
    a.dip = lambda f: d0(f) + sum(.16 * max(0, 1 - abs(f - q[0] + 1.5) / 3) + .18 * max(0, 1 - abs(f - q[1] - 1.5) / 3) for q in UP)
    gone = lambda f: E_((f - 3) / 5) * (1 - E_((f - 19) / 5))           # both arms go up with the cub: jump!
    a.reach += [dict(side=s, at=local(a, x, -.40, lambda f: .95 + .75 * E_((f - 6) / 6)), w=gone) for s, x in (('Left', .26), ('Right', -.26))]
    a.reach.append(dict(side='Right', at=local(a, lambda f: -.50 - .13 * math.sin(f * .62), -.16, 1.30), w=lambda f: E_((f - 54) / 6) * (1 - E_((f - 63) / 3)) + E_((f - 76) / 4)))
    a.look = dict(at=lambda f: cubpos(f) + Vector((0, 0, .3)), w=lambda f: .9)
    s0, s1 = X + Vector((.62, -.25, .26)), ME + Vector((-.05, -.05, 1.03))      # onto her head, between the ears

    def cubpos(f):
        u = min(1, max(0, (f - 7) / 14))
        p = s0.lerp(s1, u) + Vector((0, 0, .75 * 4 * u * (1 - u)))
        return p + Vector((0, 0, mz(f) * (u >= 1)))
    a.bake()
    print(a.report('hop2 pepe'), flush=True)

    def draw(f):
        M_ = Q_(f)
        top.matrix_world = M_
        u = min(1, max(0, (f - 7) / 14))
        pre = max(0, 1 - abs(f - 5) / 3)
        cb(M_ @ cubpos(f), 100 + 138 * u, 22 * math.cos(math.pi * u) * (0 < u < 1), 5 * math.sin(f * .3) * (u >= 1), 1 - .20 * pre + .10 * (0 < u < .5))
        hug = E_((f - 17) / 7)
        sq = 1 - .10 * sum(max(0, 1 - abs(f - t - 1) / 3) for t in BO) + .05 * (mz(f) > .1)
        ma(M_ @ (ME + Vector((-.10 * hug, 0, mz(f) + .02 * math.sin(f * .25)))), 238, 8 * hug, 4 * math.sin(f * .3), sq)
        a.show(f, 'smile' if f < 24 else 'shock' if f < 48 else 'smile_o' if f < 58 else 'happy')
        perch(C, a, f, 0, .10 * abs(math.sin(f * .6)) * wob(f))
        p, hp = w(f), a.joint('Hips', f) - Vector((0, 0, .62))
        Li.go(hp, f, 6 if f >= 66 else 5, at={5: p} if p is not None and f < 66 else {})
        Tr.go(lambda t: w(t) if t < 70 else None, f)
        Ht.go(ME + Vector((-.5, -.5, .6)), f - 21, v=2.5, drag=2, life=34)
        e = smooth(f / 79)
        sh = Vector((0, 0, .05 * sum(math.exp(-(f - t) / 3) * math.cos((f - t) * 1.6) for t in BO if f >= t)))
        return dict(cam=(Vector((T.x + .6 - .5 * e, T.y - 4.4 - 1.5 * e, T.z + 1.1 + .5 * e)) + sh, (T.x + .80, T.y, T.z + 1.0 + .1 * e), 25 - 1 * e, 4 - 5 * e), look={}, focus=5)
    return draw, O


# ================================================================================================ A Hundred Blades
@shot(67, 'ink')
def sam1():
    """A red sun. One swordsman in the grass, and a hundred spears walking out of the mist towards him. Pepe comes running, stops beside him, and both look at each other. Then at the spears."""
    O, go = Wd.blades()
    P, Ba, Li, C = Pepe('shock', grip=True), Baton(), Lights(6), Chick(.30)
    N = 67
    g = random.Random(5)
    R_ = [(x + g.uniform(-.5, .5), y, g.uniform(0, 1)) for y in (17, 21) for x in range(-9, 13, 3)][:12]
    SP = []
    for i, (x, y, t) in enumerate(R_):
        q_ = actor('v_spearman', 1.9, 8 + i % 4)
        o_ = Own(q_, 'walk', 'walk', (lambda f, x=x, y=y, t=t: (x, y - .030 * f - .9 * t)), lambda f: 180) if i == 0 else None
        if o_ is None:
            o_ = Own.__new__(Own)
            o_.__dict__.update(SP[0].__dict__)
            o_.g, o_.path, o_.run = q_, (lambda f, x=x, y=y, t=t: (x, y - .030 * f - .9 * t)), {f: .030 * (f + 20) + SP[0].cyc * t for f in range(-20, 260)}
        SP.append(o_)
    G.lights((20, 20), (350, 26), (200, 12))
    Y = Mo.onward((-14, -5.6), (0, -2.9), (18, .35), (26, 1.20), (31, 1.35), (67, 1.35))
    y_ = lambda f: Y(f) if f < 31 else 1.35
    a = Mo.Act(Mo.Rig(P), N)
    a.path, a.to = (lambda f: (-.95, y_(f))), Mo.keys((0, 4), (28, 4), (34, 10), (67, 10))
    a.play(-14, a.gait('Sprint_Loop')), a.play(21, a.gait('Jog_Fwd_Loop'), 5), a.play(29, Mo.clip('Sword_Idle', 1, loop=True), 6)
    a.dip = lambda f: .16 * max(0, 1 - abs(f - 30) / 6) + .05 * E_((f - 32) / 8)
    a.mods += [('Spine', lambda f: (14 * (1 - E_((f - 20) / 8)) - 10 * max(0, 1 - abs(f - 28) / 6), 0, 0))]
    a.reach += [dict(side='Right', at=local(a, -.40, -.26, .88), w=lambda f: E_((f - 24) / 8)), dict(side='Left', at=local(a, .36, -.34, .84), w=lambda f: E_((f - 28) / 8) * .8)]
    SX = (1.15, 1.6)
    b = Mo.Act(Mo.Rig(actor('samurai', 1.95, 5)), N, seed=3)
    b.path, b.to = (lambda f: SX), lambda f: 4
    b.play(-14, Mo.clip('Sword_Idle', .8, loop=True))
    b.look = dict(at=lambda f: Vector((1, 16, 1.5)).lerp(Vector((-.95, 1.35, 1.2)), E_((f - 32) / 8) * (1 - E_((f - 54) / 7))), w=lambda f: .95)
    b.mods.append(('Head', lambda f: (9 * max(0, math.sin((f - 43) / 9 * math.pi)) * (43 < f < 52), 0, 0)))      # he nods, once
    b.bake()
    a.look = dict(at=lambda f: Vector((0, 16, 1.5)).lerp(b.joint('Head', f), E_((f - 35) / 7) * (1 - E_((f - 56) / 6))), w=lambda f: .9)
    a.bake()
    print(a.report('sam1 pepe')), print(b.report('sam1 samurai'), flush=True)
    Du = Puffs(a, cols=[('5a2a2a', 0), ('ff6a4a', 1)], n=8, size=(.03, .07), name='dg', big=(29,))

    def draw(f):
        go(f)
        Mo.grip(P, 'Right', 1.0), Mo.grip(P, 'Left', .6)
        a.show(f, 'grit' if f < 32 else 'shock' if f < 46 else 'smile' if f < 56 else 'grit')
        b.show(f)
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


@shot(38, 'ink')
def sam2():
    """Close: he breathes out, the thumb pushes, the steel comes out."""
    O, go = Wd.blades()
    N = 38
    b = Mo.Act(Mo.Rig(actor('samurai', 1.95, 5)), N, seed=3)
    b.path, b.to = (lambda f: (0, 1.6)), Mo.keys((0, 192), (38, 184))
    b.play(-14, Mo.clip('Sword_Idle', .7, loop=True)), b.play(8, Mo.clip('Sword_Block', .85), 8)
    b.dip = lambda f: .05 * E_(f / 8) + .10 * E_((f - 12) / 12)
    b.mods.append(('Spine', lambda f: (-4 * E_(f / 7) + 11 * E_((f - 9) / 10), 0, 0)))
    b.look = dict(at=lambda f: Vector((-.5, -2.0, 1.5)), w=lambda f: E_((f - 10) / 8))
    b.bake()
    print(b.report('sam2 samurai'), flush=True)
    G.lights((222, 24), (15, 30), (110, 10))
    Sp = Wd.Burst(30, [('ffffff', 1), ('ffd8b0', 1)], seed=4, size=(.01, .035), floor=None, up=.5, grav=2)

    def draw(f):
        go(f)
        b.show(f)
        e = smooth(f / 37)
        Sp.go(b.hand('Right', 24) + Vector((0, -.1, .05)), f - 24, v=2.2, drag=3, life=12)
        return dict(cam=(Vector((-.95 + .45 * e, -.55 + .35 * e, 1.25 + .2 * e)), (.10, 1.7, 1.42 - .17 * e), 30 - 2 * e, -5 + 4 * e), look={}, focus=2.3)
    return draw, O


@shot(110, 'ink')
def sam3():
    """One dash, one cut through empty air, and the wind of it turns a hundred spears into petals. He walks back and bows to Pepe; Pepe bows too, and the chick nearly falls off his hat."""
    O, go = Wd.blades()
    P, Ba, Li, C = Pepe('shock', grip=True), Baton(), Lights(7), Chick(.30)
    N, CUT_ = 110, 24
    rn = random.Random(5)
    SP = [(-6.6, 8.2), (-3.9, 8.8), (-1.2, 8.0), (1.6, 8.8), (4.3, 8.1), (7.0, 8.9), (-5.2, 11.6), (-2.4, 11.2), (.5, 11.8), (3.1, 11.3), (6.0, 11.9)]
    S_ = [(actor('v_spearman', 1.9, 8 + i % 4), rn.random(), 180 + 10 * rn.uniform(-1, 1)) for i in range(len(SP))]
    G.lights((222, 26), (350, 26), (150, 12))
    Pt = petals()
    wave = lambda x: CUT_ + 3 + 1.1 * (x + 7)                       # the gust runs from left to right through the line
    SRC = [(x, y, 1.9, wave(x) + (3 if y > 10 else 0)) for x, y in SP]
    sl = serpent.put('slash', serpent.boxes('slash', [('w', (0, 0, 0), (26, .05, .10), None), ('w', (0, .05, 0), (17, .05, .20), None)], dict(w=Wd.m('sl', 'ffffff', 27))), False)
    PX = (-1.3, .9)
    b = Mo.Act(Mo.Rig(actor('samurai', 1.95, 5)), N, seed=3)
    bx, by = Mo.keys((0, -4.6), (11, -4.75), (14, -4.3), (22, 2.1), (28, 2.7), (40, 2.75), (66, .62), (110, .55)), Mo.keys((0, 2.3), (40, 2.3), (66, 1.75), (110, 1.75))
    b.path, b.to = (lambda f: (bx(f), by(f))), Mo.keys((0, 90), (34, 90), (48, 200), (52, 256), (62, 250), (72, 238), (110, 238))
    b.play(-14, Mo.clip('Sword_Idle', .8, loop=True)), b.play(9, Mo.clip('Sword_Dash', 1.35), 4), b.play(32, Mo.clip('Sword_Idle', .8, loop=True), 9), b.play(44, b.gait('Walk_Loop'), 6), b.play(63, Mo.clip('Idle_Loop', 1, loop=True), 7)
    b.feet = lambda f: 0.0 if 13 < f < 23 else 1.0
    b.dip = lambda f: .30 * E_((f - 2) / 9) * (1 - E_((f - 30) / 10))
    bow = lambda f, t: E_((f - t) / 8) * (1 - E_((f - t - 15) / 9))
    b.mods += [('Spine', lambda f: (20 * bow(f, 68), 0, 0)), ('Spine1', lambda f: (20 * bow(f, 68), 0, 0)), ('Head', lambda f: (12 * bow(f, 68), 0, 0))]
    b.look = dict(at=lambda f: Vector((*PX, 1.1)), w=lambda f: E_((f - 48) / 8) * (1 - bow(f, 66)))
    b.bake()
    a = Mo.Act(Mo.Rig(P), N)
    a.path, a.to = (lambda f: PX), Mo.keys((0, 30), (44, 34), (62, 66), (110, 66))
    a.play(-14, Mo.clip('Crouch_Idle_Loop', 1, loop=True)), a.play(44, Mo.clip('Idle_Loop', 1, loop=True), 14)
    a.mods += [('Spine', lambda f: (20 * bow(f, 74) - 14 * pulse(f, CUT_ + 1, 16) * E_((f - CUT_) / 3), 0, 0)), ('Spine1', lambda f: (20 * bow(f, 74), 0, 0)), ('Head', lambda f: (14 * bow(f, 74), 0, 0))]
    a.reach.append(dict(side='Left', at=lambda f: a.world(f) @ Vector((.33, -.14, 1.30)), w=lambda f: E_((f - CUT_) / 4) * (1 - E_((f - CUT_ - 14) / 9))))      # he holds his hat in the gust
    a.look = dict(at=lambda f: b.joint('Head', f), w=lambda f: .9 * (1 - bow(f, 72)))
    a.bake()
    print(a.report('sam3 pepe')), print(b.report('sam3 samurai'), flush=True)
    w = give(lambda f: b.hand('Right', f), lambda f: Li.spot(6, 7, (*PX, 0), f), 84, 104, .1)
    Tr = Trail('ff3a24')

    def draw(f):
        q = f - CUT_
        go(f * (1 if q < 0 else .5))
        b.show(f)
        for (g_, t, h_), (x, y), s in zip(S_, SP, SRC):
            g_.sleep(True)
            g_.pose('idle', t + f / 24, 24)
            g_.place((x, y, 0 if f < s[3] else -60), h_)
            g_.sleep(False)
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
        return dict(cam=(Vector((x + .3 * e, -4.5 + .5 * e + .7 * out, .62 + .55 * out)) + shake(f, .05 * math.exp(-max(0, q) / 4) if q >= 0 else 0), (x * .6 + .05 * out, 7, 2.5 - 1.1 * out), 21 + 3 * out, -5 + 9 * e), look=dict(white=.22 * pulse(f, CUT_, 5)), focus=5)
    return draw, O
