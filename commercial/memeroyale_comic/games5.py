# The hall on the motion layer, read by film.py after games4.py: landing, the view, the walk, the girl overhead, the dark gate, the hole into Arcadia, nine lights into nine lamps.
NOMALL = ('mall_code', 'mall_w', 'mall_s')
H_X, H_Y = -.7, -62.2                                               # where the net drops him


def people(n, spec, seen=None, name=''):
    """Folk of the hall on planted feet. spec: dict(uid, h, x, y, to, v (m a frame, 0 = stands), do=talk|wave|dance|cheer|idle, gait, look=False). Nobody walks through anybody (apart)."""
    L = []
    for i, s in enumerate(spec):
        c = Mo.Act(Mo.Rig(actor(s['uid'], s['h'], 9 + i % 12)), n, seed=i)
        v, to, do = s.get('v', 0), s['to'], s.get('do', 'idle')
        sn, cs = math.sin(math.radians(to)), math.cos(math.radians(to))
        wob = s.get('wob', 0)
        c.path = s.get('path') or (lambda f, s=s, v=v, sn=sn, cs=cs, wob=wob: (s['x'] + sn * v * f + wob * math.sin(f / 17), s['y'] + cs * v * f))
        c.to = s.get('head') or (lambda f, to=to: to)
        H = c.R.hipz
        if v or s.get('path'):
            c.play(-14, c.gait(s.get('gait', 'Walk_Loop'), .31 * i))
        else:
            c.play(-14, Mo.clip(dict(talk='Idle_Talking_Loop', dance='Dance_Loop', fold='Idle_FoldArms_Loop').get(do, 'Idle_Loop'), 1, t0=.6 * i, loop=True))
        if s.get('stop') is not None:
            c.play(s['stop'], Mo.clip('Idle_Loop', 1, t0=.3 * i, loop=True), 8)
        if seen and s.get('look', True):
            c.look = dict(at=seen, w=(lambda f, t=s.get('from_', 0): .8 * E_((f - t) / 10)))
        if do == 'wave':
            sd = -1 if i % 2 else 1
            c.reach.append(dict(side='Left' if sd > 0 else 'Right', at=lambda f, c=c, H=H, i=i, sd=sd: c.world(f) @ Vector((sd * (.42 + .16 * math.sin(f * (.52 + .03 * (i % 4)) + i)) * H, -.25 * H, 1.95 * H)), w=lambda f, t=s.get('from_', 0): E_((f - t) / 9)))
        elif do == 'cheer':
            c.reach += cheer(c, i, s.get('from_', 0))
        elif do == 'gasp':                                            # both hands to the mouth, and a jump back
            t = s.get('from_', 0)
            c.reach += [dict(side=k, at=lambda f, c=c, H=H, x=x: c.world(f) @ Vector((x * .20 * H, -.80 * H, 1.78 * H)), w=lambda f, t=t: E_((f - t) / 5)) for k, x in (('Left', 1), ('Right', -1))]
            c.air, c.feet = Mo.arc(t, t + 8, .14), lambda f, t=t: 0.0 if t < f < t + 8 else 1.0
        c.bake()
        L.append((s['uid'].split('_')[-1], c))
    apart(name, [(nm, c.path) for nm, c in L], n, .50)
    return L


def hen_walk(c, f, x, y, to, q=0.0, v=0.0):
    """A small hen that potters along: little hops, a peck now and then."""
    b_ = bound(f, 7.0, q, .10)
    c.flap(.6 * b_[3])
    sn, cs = math.sin(math.radians(to)), math.cos(math.radians(to))
    c.put((x + sn * v * f, y + cs * v * f, b_[0]), to, b_[1], 5 * math.sin(f * .4 + q), b_[2])


@shot(44, 'mall')
def land():
    """A hole of light opens over the promenade and drops him out of the net, arms and legs going round; he lands on both feet and one hand, and cubes rain with him."""
    O, M = mall.build()
    P = Pepe('shock', grip=True)
    G.lights((330, 34), (165, 30), (80, 5))
    rng = np.random.default_rng(4)
    X = Vector((H_X, H_Y, 5.1))
    MT = dict(code=Q.mat('ml_code', idm=27, tex='ml_code', alpha=True), w=Q.mat('r_w', 'ffffff', 27), c=Q.mat('r_c', '49e6ff', 27), p=Q.mat('r_p', 'ff4fb4', 27), y=Q.mat('r_y', 'ffc24a', 27))
    q = mall.Quads()
    for r, n, w in ((1.75, 30, .30), (2.15, 38, .2), (2.5, 40, .12)):
        for i in range(n):
            a_ = 2 * math.pi * i / n + r
            j = rng.uniform(-.1, .1)
            q.box(['c', 'w', 'p', 'y'][rng.choice(4, p=(.45, .25, .22, .08))], (math.cos(a_) * (r + j), math.sin(a_) * (r + j), rng.uniform(-.15, .15)), (math.cos(a_), math.sin(a_), 0), w, w, w)
    for k in range(5):
        q.quad('code', (0, 0, .2 + .5 * k), (1, 0, 0), (0, 1, 0), 3.2 - .3 * k, 3.2 - .3 * k, (.1 * k, 0, .1 * k + .25, .2))
    q.quad('w', (0, 0, 2.9), (1, 0, 0), (0, 1, 0), 2.2, 2.2)
    R = q.done(MT)
    C = []
    for i in range(46):
        q = mall.Quads()
        z = rng.uniform(.05, .17)
        q.box(['c', 'p', 'w', 'y'][i % 4], (0, 0, 0), (1, 0, 0), z, z, z)
        C.append((q.done(MT)[0], rng.uniform(1.15, 7.2) + .95, rng.uniform(.3, 1.6), rng.uniform(2, 15), rng.uniform(-400, 400), z))
    N, T0, HIT_ = 44, 6, 18
    a = Mo.Act(Mo.Rig(P), N)
    fall = lambda f: max(0.0, 5.4 * (1 - max(0, (f - T0) / (HIT_ - T0)) ** 1.8)) if f < HIT_ else 0.0
    a.path, a.to = (lambda f: (H_X, H_Y)), lambda f: 352 - 46 * (1 - E_((f - 4) / 14))
    a.air = fall
    a.feet = lambda f: 0.0 if f < HIT_ else 1.0
    a.play(-14, Mo.clip('NinjaJump_Idle_Loop', 1.2, loop=True))
    a.play(HIT_ - 2, Mo.clip('NinjaJump_Land', .9), 3)
    a.play(HIT_ + 12, Mo.clip('Crouch_Idle_Loop', 1, loop=True), 10)
    a.tilt = lambda f: (20 * (1 - E_((f - 8) / 9)), 14 * math.sin(f * .5) * (1 - E_((f - 9) / 8)), 0)
    a.dip = lambda f: .07 * pulse(f, HIT_, 16) * E_((f - HIT_ + 1) / 2)      # no deeper: with .30 his short legs and the robe went through the floor
    a.sq = Mo.keys((0, 1.03), (HIT_ - 2, 1.10), (HIT_ + 2, .86), (HIT_ + 7, 1.03), (HIT_ + 12, 1), (N, 1))
    fl = lambda f: 1 - E_((f - HIT_ + 3) / 4)
    wi = lambda f, s: a.world(f) @ Vector((s * (.60 + .05 * math.cos(f * 1.05)), -.10 + .26 * math.sin(f * 1.05 + s), 1.34 + .26 * math.cos(f * 1.05 + s)))
    a.reach += [dict(side='Left', at=lambda f: wi(f, 1), w=fl), dict(side='Right', at=lambda f: wi(f, -1), w=fl),
                dict(side='Right', at=lambda f: Vector((H_X + .30, H_Y + .42, .06)), w=lambda f: E_((f - HIT_ + 2) / 4))]      # one hand on the floor
    a.mods += [('LeftUpLeg', lambda f: (-26 * fl(f) * (1 + .4 * math.sin(f * .9)), 0, 0)), ('RightUpLeg', lambda f: (22 * fl(f) * (1 + .4 * math.sin(f * .9)), 0, 0)),
               ('Head', lambda f: (0, 0, 15 * math.sin((f - HIT_ - 9) * .75) * E_((f - HIT_ - 8) / 3) * (1 - E_((f - HIT_ - 20) / 6))))]      # he shakes it off
    a.bake()
    print(a.report('land pepe'), flush=True)
    Du = Puffs(a, cols=[('fff2d8', 0), ('49e6ff', 1)], n=14, size=(.03, .10), big=(HIT_,), name='dl', v=3.0)

    def draw(f):
        g = 1 - smooth((f - 24) / 12)
        s_ = max(.02, smooth(f / 7) * g * (1 + .05 * math.sin(f * 2.1)))
        for o in R:
            o.matrix_world = Matrix.Translation(X) @ Matrix.Rotation(f * .09, 4, 'Z') @ Matrix.Diagonal((s_, s_, 1 if g > .02 else .01, 1))
            o.hide_render = s_ < .03
        for o, a_, r, t0, sp, z in C:
            t = (f - t0) / 24
            fa = X.z - 1.5 * t - 9 * t * t
            o.hide_render = t < 0
            k = max(0, t - .68)
            o.matrix_world = Matrix.Translation((X.x + math.cos(a_) * (r * .5 + 1.9 * t * r), X.y + math.sin(a_) * (r * .5 + 1.9 * t * r), max(z, fa) if k == 0 else z + abs(math.sin(k * 9)) * .5 * math.exp(-5 * k))) @ Matrix.Rotation(math.radians(sp * min(t, 1.1)), 4, 'XYZ'[int(a_ * 9) % 3]) @ Matrix.Scale(0.02 if t < 0 else 1, 4)
        Mo.grip(P, 'Left', .2), Mo.grip(P, 'Right', .1)
        a.show(f, 'shout' if f < HIT_ - 1 else 'grit' if f < HIT_ + 7 else 'hurt' if f < HIT_ + 20 else 'shock')
        Du.go(f)
        hp = a.joint('Hips', f).z
        k = .10 * math.exp(-max(0, f - HIT_) / 4) if f >= HIT_ else 0
        return dict(cam=((1.15 + k * math.sin(f * 5), -59.2, .55 + k * math.cos(f * 7)), (-.6, H_Y, max(.92, lerp((3.1,), (.92,), smooth((f - 6) / 12))[0], min(hp, 3.1) * .9)), 20 + 3 * smooth((f - 20) / 20), 7), look={}, focus=3)
    return draw, [o for o in O if not o.name.startswith(NOMALL)]


@shot(132, 'mall')
def reveal():
    """He gets up from the landing; the camera rises behind his hat and the place opens up: everybody from every game is out walking, talking, dancing."""
    O, M = mall.build()
    P = Pepe('shock', grip=True)
    N = 110
    a = Mo.Act(Mo.Rig(P), N)
    a.path, a.to = (lambda f: (H_X, H_Y)), lambda f: 352 + 16 * E_((f - 20) / 30)
    a.play(-14, Mo.clip('Crouch_Idle_Loop', 1, loop=True)), a.play(8, Mo.clip('Idle_Loop', 1, loop=True), 18)
    a.dip = lambda f: .10 * (1 - E_((f - 4) / 14))
    a.reach.append(dict(side='Right', at=lambda f: Vector((H_X + .30, H_Y + .42, .06)), w=lambda f: 1 - E_((f - 1) / 9)))
    a.reach.append(dict(side='Right', at=lambda f: a.world(f) @ Vector((-.33, -.16, 1.30)), w=lambda f: E_((f - 54) / 9) * (1 - E_((f - 88) / 9))))      # he pushes his hat up to see
    a.mods += [('Spine', lambda f: (-7 * E_((f - 24) / 14), 0, 0))]
    a.look = dict(at=lambda f: Vector((-.5, -58, .8)).lerp(Vector((6 * math.sin(max(0, f - 30) / 22), -50, 5.5)), E_((f - 12) / 16)), w=lambda f: .85 * E_((f - 6) / 8))
    a.bake()
    print(a.report('reveal pepe'), flush=True)
    V = .052
    L = people(N, [dict(uid='baton', h=1.55, x=2.6, y=-42, to=180, v=V), dict(uid=AR + 'redhood', h=1.25, x=-2.7, y=-57.5, to=4, v=V * .8), dict(uid=AR + 'bunny', h=1.3, x=-3.3, y=-50.6, to=130, do='talk', look=False),
                   dict(uid=AR + 'fox', h=1.2, x=-2.5, y=-51.3, to=310, do='talk', look=False), dict(uid='samurai', h=1.95, x=1.5, y=-55.5, to=0, v=V), dict(uid='soldier', h=1.85, x=.15, y=-34, to=180, v=.12, gait='Jog_Fwd_Loop'),
                   dict(uid='soldier', h=1.85, x=.25, y=-31.6, to=180, v=.12, gait='Jog_Fwd_Loop'), dict(uid='cowboy', h=1.5, x=3.3, y=-50.5, to=250, do='dance', look=False), dict(uid=AR + 'merchant', h=1.6, x=-1.4, y=-44, to=182, v=V)], name='reveal')
    HN = [(Hen(.7, 24), 2.8, -52.5, 200, 1.0), (Hen(.55, 25), 2.2, -51.6, 120, 4.0)]
    G.lights((222, 30), (20, 28), (120, 5))
    cam = [(0, (1.5, -64.6, .55)), (40, (1.3, -65.0, 1.0)), (132, (.9, -66.9, 1.9))]
    at = [(0, (-.5, -61.5, 1.0)), (36, (-.5, -58, 2.2)), (80, (-.6, -50, 4.9)), (132, (-.6, -50, 4.6))]

    def draw(f):
        Mo.grip(P, 'Left', .2), Mo.grip(P, 'Right', .2)
        a.show(min(f, N), 'shock')
        for nm, c in L:
            c.show(min(f, N))
        for c, x, y, to, q_ in HN:
            hen_walk(c, f, x, y, to, q_)
        return dict(cam=(path(cam, f), path(at, f), 20 - 3 * smooth(f / 90), -3 * smooth(f / 80)), look={}, focus=4)
    return draw, [o for o in O if not o.name.startswith(NOMALL)]


@shot(120, 'mall')
def walk():
    """He walks up the promenade, mouth open, games passing on both sides. Two soldiers jog past; a hen nearly runs between his feet and he hops over it; the fox waves, he waves back."""
    O, M = mall.build()
    P = Pepe('happy', grip=True)
    N, V, X, Y0, HOP = 114, .050, -.35, -53, 62
    a = Mo.Act(Mo.Rig(P), N)
    Y = lambda f: Y0 + V * f
    a.path, a.to = (lambda f: (X, Y(f))), lambda f: 2 + 5 * math.sin(f / 21)
    a.play(-14, a.gait('Walk_Loop')), a.play(HOP - 7, JUMP(0), 4), a.play(HOP + 5, a.gait('Walk_Loop'), 7)
    a.air, a.feet = Mo.arc(HOP - 6, HOP + 6, .42), lambda f: 0.0 if HOP - 6 < f < HOP + 5 else 1.0
    a.dip = lambda f: .12 * max(0, 1 - abs(f - HOP + 8) / 4) + .15 * max(0, 1 - abs(f - HOP - 8) / 4)
    a.sq = Mo.keys((0, 1), (HOP - 11, 1), (HOP - 8, .94), (HOP - 3, 1.05), (HOP + 3, 1), (HOP + 8, .93), (HOP + 14, 1))
    fl = lambda f: E_((f - HOP + 9) / 5) * (1 - E_((f - HOP - 4) / 8))
    FX = Vector((2.35, Y(92) + 1.2, 0))
    wv = lambda f: E_((f - 84) / 8)
    a.reach += [dict(side='Left', at=local(a, .62, -.22, 1.28), w=fl), dict(side='Right', at=local(a, -.62, -.22, 1.28), w=fl), dict(side='Left', at=local(a, lambda f: .48 + .12 * math.sin(f * .6), -.20, 1.34), w=wv)]
    eye = lambda f: (Vector((-4, Y(f) + 3, 3.2)) if f < 24 else Vector((4, Y(f) + 3, 3.4)) if f < 46 else Vector((X + .1, Y(f) + .9, .2)) if f < 70 else Vector((0, Y(f) + 5, 2.0)) if f < 82 else FX + Vector((0, 0, 1.0)))
    a.look = dict(at=lambda f: sum((eye(f + i) for i in range(-6, 7)), Vector()) / 13, w=lambda f: .9)
    a.mods.append(('Spine', lambda f: (-3, 0, 0)))
    a.bake()
    print(a.report('walk pepe'), flush=True)
    S = [dict(uid='soldier', h=1.85, x=1.25, y=-61.4, to=0, v=.135, gait='Jog_Fwd_Loop'), dict(uid='soldier', h=1.85, x=1.35, y=-63.6, to=0, v=.135, gait='Jog_Fwd_Loop'), dict(uid=AR + 'fox', h=1.2, x=FX.x, y=FX.y, to=215, do='wave', from_=70),
         dict(uid=AR + 'bunny', h=1.3, x=3.0, y=-56.6, to=300, do='talk', look=False), dict(uid=AR + 'merchant', h=1.5, x=2.3, y=-56.0, to=130, do='talk', look=False), dict(uid='samurai', h=1.95, x=-1.75, y=-58.0, to=0, v=.040),
         dict(uid='cowboy', h=1.5, x=-3.3, y=-54.8, to=60, do='dance', look=False), dict(uid='baton', h=1.55, x=-2.4, y=-50.5, to=180, v=.045), dict(uid=AR + 'redhood', h=1.25, x=2.6, y=-50.3, to=180, v=.038)]
    L = people(N, S, lambda f: Vector((X, Y(f), 1.1)), 'walk')
    hn = Hen(.55, 24)
    hy = Y(HOP)
    G.lights((318, 24), (160, 26), (80, 5))

    def draw(f):
        Mo.grip(P, 'Left', .2), Mo.grip(P, 'Right', .2)
        f_ = min(f, N)
        a.show(f_, 'smile_o' if f < 20 else 'shock' if f < HOP + 8 else 'blink' if HOP + 14 <= f < HOP + 17 else 'smile_o' if f < 84 else 'happy')
        for nm, c in L:
            c.show(f_)
        b_ = bound(f, 5.0, 0, .12)                                  # the hen shoots across from his left to his right, wings out
        hn.flap(.9 * b_[3])
        hn.put((X + .1 - .085 * (f - HOP) * (1 if f > HOP - 40 else 1), hy + .05, b_[0]), 270, b_[1], 5 * math.sin(f * .7), b_[2])
        yc = Y(f)
        return dict(cam=((-1.35 + .3 * math.sin(f / 30), yc + 3.0, .92), (.10, yc - .6, 1.36), 24, 4 - 4 * smooth(f / 110)), look={}, focus=3)
    return draw, [o for o in O if not o.name.startswith(NOMALL)]


@shot(96, 'mall')
def flyby():
    """He hears wings and looks up: the girl from Arcadia sails over his head, cape out, hens after her. He ducks; her wind takes his hat, he just gets hold of it."""
    O, M = mall.build()
    P = Pepe('shock', grip=True)
    N, OV = 96, 59
    K_ = [(0, (-13, -92, 15)), (26, (-7.5, -74, 9.5)), (48, (-1.9, -57, 4.3)), (60, (.1, -51.6, 2.75)), (74, (2.6, -45.5, 3.6)), (96, (6, -32, 9))]

    def fly(f):
        f = max(0, min(95.9, f))
        i = max(j for j in range(len(K_) - 1) if K_[j][0] <= f)
        P_ = [Vector(K_[max(0, min(len(K_) - 1, j))][1]) for j in (i - 1, i, i + 1, i + 2)]
        u = (f - K_[i][0]) / (K_[i + 1][0] - K_[i][0])
        return .5 * (2 * P_[1] + (P_[2] - P_[0]) * u + (2 * P_[0] - 5 * P_[1] + 4 * P_[2] - P_[3]) * u * u + (3 * P_[1] - P_[0] - 3 * P_[2] + P_[3]) * u ** 3)
    way = lambda f: sum((fly(f + i) for i in range(-2, 3)), Vector()) / 5
    a = Mo.Act(Mo.Rig(P), N)
    a.path, a.to = (lambda f: (-.25, -52)), Mo.keys((0, 6), (54, 0), (74, 24), (96, 24))
    a.play(-14, Mo.clip('Idle_Loop', 1, loop=True))
    a.lock = lambda f: 1.0 if f < 54 or f > 76 else 0.0
    du = lambda f: E_((f - OV + 9) / 6) * (1 - E_((f - OV - 3) / 10))
    a.dip = lambda f: .24 * du(f)
    a.mods += [('Spine', lambda f: (13 * du(f) - 5 * E_((f - 70) / 8), 0, 0))]
    a.reach.append(dict(side='Right', at=lambda f: a.world(f) @ Vector((-.33, -.16 - .22 * du(f), 1.30 - .24 * du(f))), w=lambda f: E_((f - OV + 7) / 6) * (1 - E_((f - 82) / 9))))
    a.look = dict(at=lambda f: way(f) if f < OV - 3 else Vector((.1, -49, 2.2)).lerp(way(f), E_((f - OV - 2) / 8)) if f >= OV + 2 else Vector((.1, -49, 2.2)).lerp(way(OV - 3), 1 - E_((f - OV + 4) / 6)), w=lambda f: .95 * E_((f - 16) / 9) * (1 - .6 * du(f)) * (1 - .42 * E_((f - OV) / 8)))
    a.bake()
    print(a.report('flyby pepe'), flush=True)
    g = Mo.Act(Mo.Rig(actor(AR + 'redhood', 1.7, 9)), N, seed=2)

    def air_(f):
        p, d = way(f), way(f + 1.5) - way(f - 1.5)
        to = math.degrees(math.atan2(d.x, d.y))
        pt = math.degrees(math.atan2(d.z, math.hypot(d.x, d.y)))
        bank = 16 * math.sin(f * .09)
        return Matrix.Translation(p) @ Matrix.Rotation(math.radians(180 - to), 4, 'Z') @ Matrix.Rotation(math.radians(bank), 4, 'Y') @ Matrix.Rotation(math.radians(80 - pt), 4, 'X') @ Matrix.Translation((0, 0, -.9))
    g.carry = air_
    g.path, g.to, g.feet = (lambda f: (0, 0)), (lambda f: 180), (lambda f: 0.0)
    g.play(-14, Mo.clip('NinjaJump_Idle_Loop', .7, loop=True))
    gh = g.R.hipz
    g.reach += [dict(side=s, at=lambda f, x=x: g.world(f) @ Vector((x * 1.05 * gh, .15 * gh + .10 * gh * math.sin(f * .3), (1.42 + .10 * math.sin(f * .25 + x)) * gh)), w=lambda f: 1.0) for s, x in (('Left', 1), ('Right', -1))]      # arms out like wings
    g.mods += [('LeftUpLeg', lambda f: (8 * math.sin(f * .4), 0, 0)), ('RightUpLeg', lambda f: (-8 * math.sin(f * .4), 0, 0)), ('Head', lambda f: (-38, 0, 0))]
    g.bake()
    print(g.report('flyby girl'), flush=True)
    HN = [(Hen(.75, 20 + i), i) for i in range(1, 6)]
    L = people(N, [dict(uid=AR + 'feather', h=1.3, x=2.6, y=-47.2, to=200, do='wave', from_=36), dict(uid=AR + 'smith', h=1.4, x=-2.9, y=-46.5, to=150, do='cheer', from_=52)], lambda f: way(f), 'flyby')
    Fe = Wd.Burst(26, FEATH, seed=7, size=(.05, .12), floor=0, up=1.0, grav=.6, name='fe')
    G.lights((330, 32), (170, 30), (80, 5))

    def draw(f):
        Mo.grip(P, 'Left', .2), Mo.grip(P, 'Right', .3)
        a.show(f, 'happy' if f < 20 else 'shock' if f < 76 else 'smile_o')
        g.show(f)
        for c, i in HN:
            q = f - 7 - 3.2 * i
            p, d = way(q), way(q + 1) - way(q - 1)
            o = Vector((math.sin(i * 2.1 + f * .11) * 1.2, math.cos(i * 1.3 + f * .09) * .8, .5 + math.sin(i + f * .2) * .5))
            b = math.sin(f * 1.1 + i)
            c.flap(.5 + .5 * b)
            c.put(p + o + Vector((0, 0, .08 * b)), math.degrees(math.atan2(d.x, d.y)), -10 + 8 * b, 12 * math.sin(f * .2 + i))
        for nm, c in L:
            c.show(f)
        Fe.go((.1, -51.4, 3.0), f - OV - 4, v=2.4, drag=2, life=40)
        e = smooth(f / 95)
        sh = Vector((0, 0, .03 * math.cos((f - OV) * 2) * pulse(f, OV, 10)))
        return dict(cam=(Vector((.75 - .2 * e, -49.5 + .25 * e, .62)) + sh, (-.38, -52.2, 1.72 + .28 * smooth((f - 16) / 40) - .22 * smooth((f - 68) / 16)), 20, -6 + 3 * e), look={}, focus=3)
    return draw, [o for o in O if not o.name.startswith(NOMALL)]


@shot(78, 'mall')
def door1():
    """At the end of the promenade: the sign of his own game. He runs the last steps, skids to a stop and looks up. The gate is dark, all its lamps are out."""
    O = hall()
    P, D = Pepe('happy', grip=True), Door()
    N, ST_, V = 78, 56, .135
    Y = Mo.onward((0, -24.6), (ST_ - 12, -24.6 + V * (ST_ - 12)), (ST_, -24.6 + V * (ST_ - 12) + .85), (ST_ + 1, -24.6 + V * (ST_ - 12) + .86))
    YE = Y(ST_ + 1)
    y_ = lambda f: Y(f) if f < ST_ else YE
    a = Mo.Act(Mo.Rig(P), N)
    a.to = lambda f: 0
    a.path = lambda f: (.12 * math.sin(min(f, ST_) / 13), y_(f))
    a.play(-14, a.gait('Jog_Fwd_Loop')), a.play(ST_ - 10, a.gait('Walk_Loop'), 6), a.play(ST_ + 1, Mo.clip('Idle_Loop', 1, loop=True), 8)
    br = lambda f: max(0, 1 - abs(f - ST_ + 5) / 7)
    a.mods += [('Spine', lambda f: (8 * (1 - E_((f - ST_ + 12) / 6)) - 12 * br(f) - 5 * E_((f - ST_) / 8), 0, 0))]
    a.dip = lambda f: .12 * br(f)
    a.reach += [dict(side='Left', at=local(a, .55, -.30, 1.05), w=lambda f: .8 * br(f)), dict(side='Right', at=local(a, -.55, -.30, 1.05), w=lambda f: .8 * br(f))]
    a.look = dict(at=lambda f: Vector((0, YD, 4.0 + 1.9 * E_((f - ST_) / 10))), w=lambda f: .5 + .4 * E_((f - ST_ + 4) / 8))
    a.bake()
    print(a.report('door1 pepe'), flush=True)
    L = people(N, [dict(uid=AR + 'merchant', h=1.6, x=-3.1, y=-20.5, to=180, v=.045), dict(uid='samurai', h=1.95, x=3.3, y=-15.5, to=180, v=.040), dict(uid=AR + 'bunny', h=1.25, x=3.1, y=-20.6, to=230, do='wave', from_=14)], lambda f: Vector((0, y_(f), 1.1)), 'door1')
    G.lights((205, 40), (20, 30), (110, 8))
    Du = Puffs(a, cols=[('fff2d8', 0), ('9a8ad8', 1)], n=5, size=(.02, .06), big=(ST_ - 4,), name='d1', v=1.2)

    def draw(f):
        D.go(f)
        Mo.grip(P, 'Left', .3), Mo.grip(P, 'Right', .3)
        a.show(f, 'happy')
        for nm, c in L:
            c.show(f)
        Du.go(f)
        e = smooth(f / 77)
        return dict(cam=((1.5 - .9 * e, -28.2 + 5.2 * e, .75 + .15 * e), (0, -13 + .5 * e, 2.9 + .35 * e), 21 + 2 * e, -4 + 4 * e), look={}, focus=6)
    return draw, O


@shot(112, 'mall')
def door2():
    """His hand on the dark picture. Nothing. He knocks, he leans his whole weight on it; then his head sinks against it. And there is warm light on his cheek, from the right."""
    O = hall()
    P, D = Pepe('happy', grip=True), Door()
    N = 112
    G.lights((330, 26), (140, 30), (250, 10))
    Y0, PL = YD - .50, YD + .02                                      # the picture's plane, a hand's breadth in front of it
    a = Mo.Act(Mo.Rig(P), N, ground=gate_floor)
    lean = lambda f: E_((f - 46) / 7) * (1 - E_((f - 57) / 7))
    sad = lambda f: E_((f - 57) / 10) * (1 - E_((f - 80) / 8))
    tr = lambda f: E_((f - 79) / 9)
    a.path, a.to = (lambda f: (0, Y0)), lambda f: 62 * E_((f - 92) / 14)
    a.lock = lambda f: 1.0 if f < 90 else 0.0
    a.play(-14, Mo.clip('Idle_Loop', 1, loop=True)), a.play(44, Mo.clip('Push_Loop', 1, still=True), 8), a.play(58, Mo.clip('Idle_Loop', .8, loop=True), 11)
    a.dip = lambda f: .06 * sad(f) + .05 * lean(f)
    kn = lambda f: .11 * max(0, math.sin((f - 24) * .8)) if 24 < f < 43.6 else 0
    hr = lambda f: Vector((-.36, PL - kn(f), 1.20))
    a.reach += [dict(side='Right', at=hr, w=lambda f: E_((f - 5) / 9) * (1 - E_((f - 66) / 12))), dict(side='Left', at=lambda f: Vector((.36, PL, 1.16)), w=lambda f: E_((f - 42) / 6) * (1 - E_((f - 60) / 10)))]
    a.mods += [('Spine', lambda f: (4 * E_((f - 20) / 6) + 9 * lean(f) + 11 * sad(f), 0, 0)), ('Head', lambda f: (15 * sad(f), 0, 0))]
    a.look = dict(at=lambda f: Vector((0, PL + 1.4, 1.75)) if f < 62 else Vector((3.5, YD - 1.2, 1.55)), w=lambda f: .6 * (1 - E_((f - 50) / 8)) if f < 62 else .95 * tr(f))
    a.bake()
    print(a.report('door2 pepe'), flush=True)

    def draw(f):
        D.go(f)
        for o in D.o + D.q:                                         # we look through it at him
            o.hide_render = True
        Mo.grip(P, 'Right', .9 if 23 < f < 45 else .1), Mo.grip(P, 'Left', .1)
        a.show(f, 'smile_o' if f < 18 else 'happy' if f < 30 else 'blink' if f in (30, 31, 72, 73) else 'side' if f < 44 else 'grit' if f < 57 else 'side' if f < 79 else 'shock' if f < 92 else 'smile_o')
        w = smooth((f - 74) / 16)
        G.lights((330 - 236 * w, 26 + 4 * w), (140, 30), (250, 10))
        e = smooth(f / 111)
        return dict(cam=((-.9 + .55 * e, Y0 + 3.3 - .5 * e, 1.18 + .08 * e), (.05, Y0, 1.52), 29 + 3 * e, 3 - 3 * e), look=dict(key=MIXC('ffd9a0', 'fff0c0', w)), focus=3)
    return draw, O


@shot(132, 'arcadia')
def store():
    """A hole in the wall, and through it the game itself, alive. He comes closer step by step; the girl waves him in with both arms. He looks left, looks right - and runs, and jumps."""
    O, M = mall.build(cut=lambda c: c[0] > 5.4 and abs(c[1] + 20) < 75, gate=(-24.2, -15.8))
    H, props, hgt, gx, y0 = hole()
    for g in props:
        for o in g.meshes:
            G.proxy(o, 0, 0)
    P = Pepe('calm', grip=True)
    N, R0, J0 = 132, 92, 118
    a = Mo.Act(Mo.Rig(P), N)
    X = Mo.onward((-14, -1.0), (26, -1.0), (34, -.85), (66, .75), (74, .9), (R0, .9), (R0 + 8, 1.35), (J0, 4.35), (N, 7.2))
    a.path, a.to = (lambda f: (X(f), y0 - .9 + .25 * E_((f - 34) / 50))), Mo.keys((0, 30), (14, 32), (28, 84), (132, 88))
    a.lock = lambda f: 1.0 if f < 13 or f > 30 else 0.0
    a.play(-14, Mo.clip('Idle_Loop', 1, loop=True)), a.play(24, a.gait('Walk_Loop'), 7), a.play(72, Mo.clip('Idle_Loop', 1, loop=True), 8), a.play(R0, a.gait('Sprint_Loop'), 6), a.play(J0 - 1, JUMP(0), 3)
    a.air, a.feet = Mo.arc(J0, J0 + 24, 1.25), lambda f: 0.0 if f > J0 else 1.0
    a.dip = lambda f: .13 * max(0, 1 - abs(f - R0 + 3) / 6) + .17 * max(0, 1 - abs(f - J0 + 2) / 3)
    a.sq = Mo.keys((0, 1), (J0 - 5, 1), (J0 - 2, .93), (J0 + 4, 1.06), (N, 1.02))
    a.mods += [('Spine', lambda f: (-3 * (1 - E_((f - R0) / 6)) + 14 * E_((f - R0) / 6), 0, 0))]
    fl = lambda f: E_((f - J0 + 2) / 6)
    a.reach += [dict(side='Left', at=local(a, .64, -.32, 1.20), w=fl), dict(side='Right', at=local(a, -.62, -.32, 1.20), w=fl),
                dict(side='Right', at=local(a, -.06, -.40, 1.16), w=lambda f: E_((f - 72) / 6) * (1 - E_((f - 84) / 6)))]      # me?
    eye = lambda f: Vector((7, y0 + 1.0, 2.6)) if f < 74 else Vector((1.6, y0 - 6, 1.4)) if f < 80 else Vector((1.6, y0 + 6, 1.4)) if f < 87 else Vector((9, y0, 1.6))
    a.look = dict(at=lambda f: sum((eye(f + i) for i in range(-3, 4)), Vector()) / 7, w=lambda f: .9 * E_((f - 4) / 9))
    a.bake()
    print(a.report('store pepe'), flush=True)
    L = []
    for i, (uid, h, x, y, to, do) in enumerate([('redhood', 1.3, 3.0, -1.3, 275, 'come'), ('bunny', 1.3, 7.2, 2.6, 200, 'talk'), ('purple', 1.35, 7.9, 1.3, 20, 'talk'), ('fisher', 1.3, 9.5, -3.4, 270, 'wave'), ('barley', 1.3, 5.2, 4.4, 250, 'dance')]):
        c = Mo.Act(Mo.Rig(actor(AR + uid, h, 9 + i)), N, ground=hgt, seed=i)
        p_ = (gx + x, y0 + y)
        c.path, c.to = (lambda f, p_=p_: p_), (lambda f, to=to: to)
        c.play(-14, Mo.clip(dict(talk='Idle_Talking_Loop', dance='Dance_Loop').get(do, 'Idle_Loop'), 1, t0=.6 * i, loop=True))
        hz = c.R.hipz
        if do == 'come':                                             # both arms: come, come!
            c.reach += [dict(side=s, at=lambda f, x_=x_, c=c, hz=hz: c.world(f) @ Vector((x_ * .52 * hz, (-.62 + .34 * math.sin(f * .55)) * hz, (1.62 + .30 * math.sin(f * .55)) * hz)), w=lambda f: 1.0) for s, x_ in (('Left', 1), ('Right', -1))]
            c.dip = lambda f: .03 + .03 * math.sin(f * .55)
        if do == 'wave':
            c.reach.append(dict(side='Left', at=lambda f, c=c, hz=hz: c.world(f) @ Vector(((.42 + .16 * math.sin(f * .5)) * hz, -.25 * hz, 1.95 * hz)), w=lambda f: 1.0))
        if do in ('come', 'wave'):
            c.look = dict(at=lambda f: Vector((X(f), y0 - .7, 1.2)), w=lambda f: .85)
        c.bake()
        L.append(c)
    G.lights((246, 42), (70, 30), (160, 15))
    Du = Puffs(a, cols=[('fff2d8', 0), ('9a8ad8', 1)], n=5, size=(.02, .06), big=(J0,), name='ds', v=1.3)

    def draw(f):
        Mo.grip(P, 'Left', .3), Mo.grip(P, 'Right', .3)
        a.show(f, 'calm' if f < 12 else 'shock' if f < 70 else 'side' if f < 88 else 'grit' if f < J0 - 2 else 'shout')
        for c in L:
            c.show(f)
        Du.go(f)
        e = smooth(f / 131)
        r = smooth((f - R0) / 30)
        return dict(cam=((-4.2 + 1.5 * e + 1.3 * r, y0 - 3.9 + 1.9 * e, 1.25 + .2 * e), (6.5, y0 + .3 - .2 * e, 3.3 - 1.75 * e), 17 + 4 * e, -4 * (1 - e)), look={}, focus=5)
    return draw, [o for o in O + H if not o.name.startswith(('mall_code', 'mall_w', 'mall_s', 'mall_sky', 'mall_fl', 'mall_grass'))]


@shot(104, 'mall')
def door3():
    """Nine lights, nine lamps. He throws them up, left hand, right hand, and each one finds its place. He looks at the big one on top and waits. It stays dark."""
    O = hall()
    P, Ba, D, Li, C = Pepe('happy', grip=True), Baton(), Door(), Lights(9), Chick(.30)
    G.lights((160, 36), (20, 30), (250, 8))
    N, X = 104, Vector((0, YD - 3.4, 0))
    T0 = [8 + 6.5 * i for i in range(9)]
    a = Mo.Act(Mo.Rig(P), N)
    a.path, a.to = (lambda f: (X.x, X.y)), lambda f: 4 * math.sin(f / 11) * (1 - E_((f - 66) / 10))
    a.play(-14, Mo.clip('Idle_Loop', 1, loop=True))
    sd = lambda i: 1 if i % 2 else -1                                # which hand throws
    bounce = lambda f: max([0] + [max(0, 1 - abs(f - t - 1) / 4) for t in T0])
    sad = lambda f: E_((f - 86) / 10)
    a.dip = lambda f: .07 * bounce(f) + .05 * sad(f)
    a.mods += [('Spine', lambda f: (-4 + 12 * sad(f), sum(7 * sd(i) * max(0, 1 - abs(f - t) / 6) for i, t in enumerate(T0)), 0)), ('Head', lambda f: (14 * sad(f), 0, 0))]

    def thr(f, s):                                                   # low by the hip, up past the shoulder, down again
        v = 0
        for i, t in enumerate(T0):
            if sd(i) == s:
                v = max(v, E_((f - t + 4) / 5) * (1 - E_((f - t - 3) / 6)))
        return v
    on_ = lambda f: E_(f / 7) * (1 - E_((f - 70) / 9))
    for s, x in (('Right', -1), ('Left', 1)):
        a.reach.append(dict(side=s, at=lambda f, x=x: a.world(f) @ Vector((x * (.40 + .06 * thr(f, x)), -.34 - .06 * thr(f, x), .92 + .56 * thr(f, x))), w=on_))
    W = [give((lambda f, i=i: a.hand('Left' if sd(i) > 0 else 'Right', f) + Vector((0, .10, .14)) if f > T0[i] - 1 else Li.spot(i, 9, X, f)), D.at + D.P[i] + Vector((0, -.2, 0)), T0[i], T0[i] + 13, 1.0 + .2 * (i % 3)) for i in range(9)]

    def eye(f):
        i = min(8, max(0, int((f - 6) / 6.5)))
        return D.at + D.P[i] if f < 72 else Vector((0, YD, 6.85))
    a.look = dict(at=lambda f: sum((eye(f + k) for k in range(-3, 4)), Vector()) / 7, w=lambda f: .85 * (1 - sad(f)))
    a.bake()
    print(a.report('door3 pepe'), flush=True)

    def draw(f):
        on = [smooth((f - t - 12) / 4) + .8 * pulse(f, t + 14, 8) * (f >= t + 13) for t in T0]
        D.go(f, on)
        at = {}
        for i in range(9):
            if T0[i] - 5 <= f < T0[i]:                                # it comes into his hand first
                u = E_((f - T0[i] + 5) / 5)
                at[i] = Li.spot(i, 9, X, f).lerp(a.hand('Left' if sd(i) > 0 else 'Right', f) + Vector((0, .10, .14)), u)
            elif T0[i] <= f < T0[i] + 14 and W[i](f) is not None:
                at[i] = W[i](f)
        Li.go(X, f, 9, gone=tuple(i for i in range(9) if f >= T0[i] + 14), at=at)
        Mo.grip(P, 'Left', .2), Mo.grip(P, 'Right', .2)
        a.show(f, 'grit' if f < 62 else 'happy' if f < 86 else 'calm' if f < 94 else 'side')
        sling(Ba, P)
        perch(C, a, f, 0, .04 * bounce(f))
        e = smooth(f / 103)
        o = smooth((f - 54) / 36)                                    # from his side, so that we see him throw; then round behind him, up to the dark lamp
        an = math.radians(118 + 58 * o)
        rr = 3.3 + 1.3 * o
        cm = Vector((math.sin(an) * rr, X.y + math.cos(an) * rr, .85 + .5 * o + .1 * e))
        return dict(cam=(cm, Vector((-.15, YD - 1.3, 2.0)).lerp(Vector((0, YD, 3.5)), o), 17 + 3 * o, -5 + 5 * e), look={}, focus=5)
    return draw, O
