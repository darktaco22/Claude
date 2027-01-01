# The adventure, second half (read by film.py after adv.py): War City, Skyhop, A Hundred Blades, Temple Rush, Arena of Embers, and home.
def swing(u):
    """Arms and direction of the baton for a batter's swing: u 0 wound up, 1 through, 2 finished."""
    K = [((-.55, .30, .55), (-.15, .25, .95), (.15, -.35, .55), (-.45, .05, .85), (-.35, .55, .75)),
         ((-.35, -.85, .05), (.10, -.99, .05), (.40, -.85, .00), (-.15, -.98, .05), (-.15, -.98, .15)),
         ((.25, -.75, .45), (.70, -.35, .60), (.75, -.15, .30), (.40, .25, .85), (.85, .35, .45))]
    i = min(1, int(u))
    w = min(1, u - i)
    a = [Vector(p).lerp(Vector(q), w) for p, q in zip(K[i], K[i + 1])]
    return B.arm(B.RA, tuple(a[0]), tuple(a[1])) + B.arm(B.LA, tuple(a[2]), tuple(a[3])), a[4]


@shot(56, 'front')
def army1():
    """The street is on fire, the squad runs for the wall, tracers over their heads - and he runs with them."""
    O, g = Wd.ruins()
    P, Ba, Li, C = Pepe('grit'), Baton(), Lights(4), Chick(.30)
    V = .135
    sp = [(-2.1, 1.2, 0), (2.0, 2.3, .4), (-3.0, 4.6, .8), (2.9, 5.6, .2)]
    L = crowd([dict(uid='soldier', h=1.85, clip='ualJog_Fwd_Loop', fps=36, way=(lambda q, a=a: (Vector((a[0], a[1] - V * q, 0)), 180, 8, 0)), t0=a[2]) for a in sp])
    G.lights((222, 24), (25, 30), (110, 14))
    T = Wd.Tracers(30)
    E1 = [Wd.Burst(90, FIRE, seed=i, size=(.1, .7), name=f'ex{i}', up=1) for i in range(4)]
    EX = [((-5.5, 9, .5), 8), ((5.6, 5.5, .5), 20), ((-4.4, 1.5, .5), 33), ((1.5, 12, .5), 44)]

    def draw(f):
        q = f // 2 * 2
        y = 2.6 - V * q
        run(P, q, (.1, y, 0), 180, face='shock' if 20 <= f < 42 else 'grit', lean=(20, 0, 0), head=(-14, 0, 0), v=1.4, hands=B.arm(B.RA, (-.45, .30, -.55), (-.25, -.55, .55)))
        Ba.hold(P, (-.2, -.5, .8))
        Li.go((.1, y, 0), f, 4)
        C.ride(P, f)
        step_crowd(L, f)
        yf = -V * f
        T.go([((x, 40, z), (x * .5 + dx, yf - 8, z * .55)) for x, z, dx in ((-9, 5, 2), (8, 6, -1), (-4, 7, -3), (4, 4.5, 3))] + [((11, 24, 7), (-6, yf + 2, 4)), ((-10, 30, 8), (7, yf, 5))], f, every=4, speed=4.5)
        for e_, (p, a) in zip(E1, EX):
            e_.go((p[0], p[1] + yf * .6, p[2]), f - a, v=15, bias=(0, 0, 6))
        e = f / 55
        k = sum(.10 * math.exp(-(f - a) / 4) for _, a in EX if f >= a)
        return dict(cam=(Vector((-.9 + 1.7 * e, -1.9 + yf, .5 + .15 * e)) + shake(f, .015 + k), (.1, 4.5 + yf, 2.5), 18, -8 + 13 * e), look=dict(style=was('news', f, 10, 12, (.5, .55)) or flash('news', f, 44, 3), chroma=.002 + .05 * k, rays=.06), focus=4)
    return draw, O


@shot(104, 'front')
def army2():
    """A shell comes down on the whole squad. He plants his feet, winds up - and bats it out of the park."""
    O, g = Wd.ruins()
    P, Ba, Li, C = Pepe('grit'), Baton(), Lights(5), Chick(.30)
    sp = [(-2.0, 2.3, 168, 'ualCrouch_Idle_Loop'), (1.9, 2.6, 195, 'ualCrouch_Idle_Loop'), (-3.3, 3.9, 175, 'ualPistol_Idle_Loop'), (3.2, 4.3, 190, 'ualPistol_Idle_Loop')]
    L = crowd([dict(uid='soldier', h=1.85, clip=c, at=(x, y, 0), to=h, t0=i * .6) for i, (x, y, h, c) in enumerate(sp)])
    M = dict(b=Wd.m('sh_b', '2a2a3a'), r=Wd.m('sh_r', 'ff4a2a', 27), y=Wd.m('sh_y', 'ffc83a'))
    sh = serpent.put('shell', serpent.boxes('shell', [('b', (0, 0, 0), (.42, .9, .42), None), ('b', (0, 0, 0), (.42, .9, .42), serpent.ry(.785)), ('y', (0, .22, 0), (.50, .12, .50), None), ('r', (0, .58, 0), (.28, .3, .28), None), ('b', (0, -.58, 0), (.9, .3, .06), None), ('b', (0, -.58, 0), (.06, .3, .9), None)], M), False)
    Sm = [Wd.Burst(60, [('ffd76a', 1), ('ff8a2e', 1), ('ffffff', 1)], seed=31 + i, size=(.04, .20), floor=None, name=f'sm{i}', spread=.4, up=.3) for i in range(2)]
    HITB = Wd.Burst(120, [('ffffff', 1), ('ffe27a', 1), ('3dff7a', 1)], seed=5, size=(.04, .22), floor=None, name='hb', grav=3)
    G.lights((222, 30), (20, 26), (110, 12))
    HIT = 38
    A, H_, Z_ = Vector((5.5, -26, 17)), Vector((-.15, -1.05, 1.25)), Vector((-9, -46, 42))
    clk = lambda f: f * .62 if f < 20 else 12.4 + (f - 20) * .30 if f < HIT - 3 else 16.9 + (f - HIT + 3) * 1.03
    TH = clk(HIT)
    w = give((-1.5, 2.0, 1.1), lambda f: Li.spot(4, 5, (0, 0, 0), f), 78, 97, .1)
    Tr = Trail('ff8a3a')

    def draw(f):
        t, q = clk(f), f // 2 * 2
        b = f - HIT
        u = 0 if f < HIT - 5 else (f - HIT + 5) / 5 if f < HIT else 1 + min(1, (f - HIT) / 6)
        back = smooth((f - 66) / 10)
        aims, d = swing(u)
        if b < 24:
            P.act(dict(clip=('ready', 6 + q * .1), aims=aims + poses.WIDE, hips=(0, 0, -.14 if u < 1 else -.08), turn={'Spine': (8, 0, -34 + 34 * min(u, 1) + 30 * max(0, u - 1)), 'Head': (-12 - 14 * max(0, u - 1), 0, 26 - 26 * min(u, 1) - 16 * max(0, u - 1))}), (0, 0, 0), 180, face='grit' if b < 2 else 'shout')
        else:
            P.act(STAND(q, (-8 * (1 - back), 0, 0)), (0, 0, 0), 180 - 30 * back, face='happy' if f < 90 else 'smile')
        if b < 24:
            Ba.hold(P, tuple(d), k=1.25)
        else:
            sling(Ba, P)
        C.ride(P, f, 0, .25 * math.exp(-max(0, b) / 3) * (b >= 0))
        for i, (g_, s) in enumerate(L):                            # the squad gets up and cheers
            s['clip'] = sp[i][3] if b < 26 else 'ualDance_Loop'
        step_crowd(L, f)
        p = A.lerp(H_, t / TH) + Vector((0, 0, 3.0 * math.sin(math.pi * t / TH))) if b < 0 else H_.lerp(Z_, min(1, b / 20))
        v = (H_ - A) if b < 0 else (Z_ - H_)
        sh.hide_render = b > 20
        sh.matrix_world = Matrix.Translation(p) @ v.normalized().to_track_quat('Y', 'Z').to_matrix().to_4x4() @ Matrix.Rotation(f * .25, 4, 'Y')
        for i, s in enumerate(Sm):
            s.go(p - v.normalized() * (.9 + .8 * i), (f * 1.0 + 5 * i) % 9 if b < 20 else -1, v=3, drag=2, life=9)
        HITB.go(H_, b, v=12, drag=2.2)
        gone = f < 97
        p_ = w(f)
        Li.go((0, 0, 0), f, 4 if gone else 5, at={4: p_} if p_ is not None and gone else {})
        Tr.go(lambda t: w(t) if t < 101 else None, f)
        boom_ = math.exp(-max(0, b - 20) / 7) if b >= 20 else 0    # it goes off high over the city: the whole street is lit
        e = f / 103
        k = .14 * math.exp(-max(0, b) / 4) if b >= 0 else .008
        in_ = smooth((f - 12) / 20)
        out = smooth((f - 56) / 24)
        cm = Vector((1.5 - 2.5 * smooth(f / 60) + .9 * out, -6.6 + 1.9 * in_ - .5 * out, .55 + .5 * out))
        col = ('ffe14a', 'ff4a2a', '120a30')
        return dict(cam=(cm + shake(f, k), (0 - .1 * out, .6, 1.95 - .35 * out), 19 + 7 * out, 10 - 16 * smooth(f / 60) + 5 * out), look=dict(style=flash('pop', f, HIT, 6, cols=col), white=.75 * boom_, rays=(.28 if HIT - 12 < f < HIT + 8 else 0) + .3 * boom_, raycol='ffe0a0', aim=tuple(H_) if b < 8 else (0, 2, 2), zoom=.05 if 0 <= b < 7 else 0, held=b < 8, chroma=.03 * k), focus=5)
    return draw, O


# ================================================================================================ Skyhop
def cub(name='cub', s=.55, idm=14):
    M = dict(bear=Q.mat(f'sb_bear{idm}', 'ffb4cc' if idm == 14 else 'ead6e2', idm, grain=False), bearside=Q.mat(f'sb_side{idm}', 'e07aa8' if idm == 14 else 'b090dc', idm, grain=False), face=Q.mat(f'sb_face{idm}', idm=idm, tex='ml_face'))
    L = mall.bear(name, (0, 0, 0), s, 0, M)
    base = [o.matrix_world.copy() for o in L]

    def at(p, h, tilt=0, roll=0, sq=1.0):
        T_ = Matrix.Translation(p) @ Matrix.Rotation(math.radians(180 - h), 4, 'Z') @ Matrix.Rotation(math.radians(tilt), 4, 'X') @ Matrix.Rotation(math.radians(roll), 4, 'Y') @ Matrix.Diagonal((1 / math.sqrt(sq), 1 / math.sqrt(sq), sq, 1))
        for o, b in zip(L, base):
            o.matrix_world = T_ @ b
    return at


_hop = None


@shot(89, 'hop')
def hop():
    """A cub has fallen off the tower in the sky. Up they go, block after block, the little one on his back."""
    O, g = Wd.skyhop()
    P, Li, C = Pepe('grit'), Lights(5), Chick(.30)
    cb, ma = cub('cub', .50), cub('ma', 1.5, 15)
    G.lights((205, 46), (30, 24), (110, -10))
    H_ = Wd.HOPS
    ST = 7.4
    Pf = [Wd.Burst(12, [('ffffff', 0), ('ffe27a', 1)], seed=i, size=(.05, .16), name=f'pf{i}', floor=None, grav=3) for i in range(13)]

    def where(f):
        k = min(len(H_) - 1.001, max(0, f / ST))
        i = int(k)
        u = k - i
        a, b = Vector(H_[i]), Vector(H_[i + 1])
        w = min(1, max(0, (u - .18) / .72))
        p = a.lerp(b, w)
        p.z += 1.25 * math.sin(math.pi * w)
        d = b - a
        return p, math.degrees(math.atan2(d.x, d.y)), w, i

    def draw(f):
        p, hd, w, i = where(f)
        if 0 < w < 1:
            up = 1 - 2 * w
            A_ = B.arm(B.RA, (-.60, -.20, .55 + .3 * up), (-.35, -.35, .80)) + B.arm(B.LA, (.75, -.10, .35 + .3 * up), (.60, -.30, .55)) + [('LeftUpLeg', (.15, -.85, -.35 - .3 * up)), ('LeftLeg', (.05, .45, -.85)), ('RightUpLeg', (-.15, .30 * up, -.95)), ('RightLeg', (-.05, .75, -.55))]
            P.act(dict(clip=('run', 8), aims=A_, turn={'Spine': (14, 0, 0), 'Head': (-20 * up, 0, 0)}), tuple(p), hd, face='grit' if i % 2 else 'shout', roll=8 * math.sin(i * 2))
        else:
            P.act('land' if w <= 0 else 'crouch', tuple(p), hd, face='grit')
        a_, b_, M_ = bone(P, 'Spine2')
        R_ = P.t.root.matrix_world.to_3x3().normalized()
        cb(a_.lerp(b_, .6) + R_ @ Vector((0, .50, .05)), hd, -10, 6 * math.sin(f * .8))
        ma(Vector(H_[-1]) + Vector((.0, -.2, .78)) if 0 else Vector((-.2, -3.9, 21.75)), 200, 0, 4 * math.sin(f * .3))
        Li.go(p, f, 5)
        C.ride(P, f)
        for j, b in enumerate(Pf):
            b.go(Vector(H_[j]) + Vector((0, 0, .05)), f - (j * ST + 1.5), v=3.5, drag=3, life=16)
        e = f / 88
        zc = sum(where(min(95, max(0, f + k)))[0].z for k in range(-8, 9)) / 17
        a = math.radians(28 + 55 * (f / ST - 1) + 16 - 30 * e)
        r = 9.6 - 2.4 * math.sin(math.pi * e)
        sty = was('sketch', f, 12, 12, (.5, .5), pap='ffe0ee', pen='5a3ad0')
        return dict(cam=(Vector((math.cos(a) * r, 1.2 + math.sin(a) * r, zc + 3.2 - 2.4 * e)) + shake(f, .012), (p.x * .55, 1.2 + (p.y - 1.2) * .55, zc + .3), 20, -16 + 28 * e), look=dict(style=sty, rays=.05, echo=dict(v=(0, .05), k=.8, cols=('ffffff', 'ff8ac8', 'ffe27a')) if 30 < f < 78 else None), focus=9)
    return draw, O


@shot(80, 'hop')
def hop2():
    """On the very top. The cub jumps across to its mother; all the clouds of the evening lie below them."""
    O, g = Wd.skyhop()
    P, Li, C = Pepe('smile'), Lights(6), Chick(.30)
    cb, ma = cub('cub', .50), cub('ma', 1.5, 15)
    T = Vector((0, -3.0, 21.0))
    M = dict(c=Wd.m('tp_c', 'ffd24a'), t=Wd.m('tp_t', 'fff2e0'), p=Wd.m('tp_p', 'ff7ab0', 27))
    serpent.put('top', serpent.boxes('top', [('c', (T.x + .9, T.y, T.z - .21), (5.2, 3.2, .4), None), ('t', (T.x + .9, T.y, T.z - .6), (4.4, 2.6, .4), None), ('p', (T.x + .9, T.y, T.z - .95), (2.2, 1.4, .3), None)], M))
    G.lights((205, 40), (30, 30), (110, -6))
    X, ME = T + Vector((-.55, 0, 0)), T + Vector((2.25, .35, .76))
    Ht = Wd.Burst(26, [('ff6ac0', 1), ('ffffff', 1), ('ffe27a', 1)], seed=4, size=(.05, .16), floor=None, grav=-1, name='ht')
    w = give(ME + Vector((-.9, -.3, .2)), lambda f: Li.spot(5, 6, X, f), 44, 66, .1)
    Tr = Trail('ff6ac0')

    def draw(f):
        q = f // 2 * 2
        u = min(1, max(0, (q - 8) / 14))
        s0, s1 = X + Vector((.55, -.35, .26)), T + Vector((.95, -.55, .26))
        if q < 24:
            cb(s0.lerp(s1, u) + Vector((0, 0, .9 * math.sin(math.pi * u))), 128, 20 * math.cos(math.pi * u) * (0 < u < 1), 0)
        else:
            h_ = abs(math.sin((q - 24) * .33))
            cb(s1 + Vector((0, 0, .22 * h_)), 128 + 40 * smooth((q - 46) / 8), 0, 6 * math.sin(q * .3), 1 + .12 * (h_ - .5))
        hug = smooth((q - 20) / 8)
        ma(ME + Vector((-.10 * hug, 0, .03 * math.sin(q * .25))), 238, 8 * hug, 4 * math.sin(q * .3))
        P.act(STAND(q, (6, 0, -4)), tuple(X), 82, face='smile' if q < 50 else 'blink' if q in (50, 51) else 'happy')
        C.ride(P, f)
        p = w(f)
        Li.go(X, f, 6 if f >= 66 else 5, at={5: p} if p is not None and f < 66 else {})
        Tr.go(lambda t: w(t) if t < 70 else None, f)
        Ht.go(T + Vector((1.5, -.3, 1.0)), f - 24, v=2.5, drag=2, life=34)
        e = smooth(f / 79)
        return dict(cam=((T.x + .6 - .5 * e, T.y - 4.6 - 1.6 * e, T.z + 1.1 + .5 * e), (T.x + .85, T.y, T.z + 1.02 + .1 * e), 25 - 1 * e, 4 - 5 * e), look=dict(style=dict(kind='sketch', k=smooth((f - 58) / 16), at=(.5, .55), kw=dict(pap='ffe0ee', pen='5a3ad0')), rays=.06), focus=5)
    return draw, O


# ================================================================================================ A Hundred Blades
def petals(n=220, seed=3, cols=('ff3a24',)):
    g = random.Random(seed)
    ME = [serpent.boxes('pt_' + c, [('pe', (0, 0, 0), (.12, .03, .09), None)], dict(pe=Wd.m('pt_' + c, c, 27))) for c in cols]
    L = [(serpent.put(f'pt{i}', ME[i % len(ME)], False), g.random(), Vector((g.gauss(0, 1), g.gauss(0, 1), g.gauss(.4, .7)))) for i in range(n)]

    def go(src, f):
        """src: [(x, y, height, frame it bursts)]"""
        for i, (o, u, v) in enumerate(L):
            x, y, h, t0 = src[i % len(src)]
            t = f - t0
            o.hide_render = t < 0
            if t >= 0:
                k = 1 - math.exp(-t / 9)
                p = Vector((x, y, u * h)) + v * 1.5 * k + Vector((.07 * t, 0, .012 * t + .1 * math.sin(t * .3 + i)))
                o.matrix_world = Matrix.Translation(p) @ Matrix.Rotation(i + t * .2, 4, 'XYZ'[i % 3]) @ Matrix.Scale(.7 + u, 4)
    return go


@shot(67, 'ink')
def sam1():
    """A red sun. One swordsman in the grass, and a hundred spears walking out of the mist towards him. Pepe comes running and stands beside him."""
    O, go = Wd.blades()
    P, Ba, Li, C = Pepe('shock'), Baton(), Lights(6), Chick(.30)
    L = crowd([dict(uid='samurai', h=1.95, clip='ualSword_Idle', at=(1.15, 1.6, 0), to=8)])
    g = random.Random(5)
    R_ = [(x + g.uniform(-.5, .5), y, g.uniform(0, 1)) for y in (17, 21) for x in range(-9, 13, 3)]
    N = crowd([dict(uid='v_spearman', h=1.9, clip='walk', t0=t, smooth=2, way=(lambda q, x=x, y=y: (Vector((x, y - .055 * q, 0)), 180, 0, 0))) for x, y, t in R_[:12]])
    G.lights((20, 20), (350, 26), (200, 12))
    V = .15

    def draw(f):
        q = f // 2 * 2
        go(f)
        y = -2.4 + 0
        if q < 30:
            run(P, q, (-.95, y + V * q * .9, 0), 4, face='grit', lean=(16, 0, 0), head=(-8, 0, 0), v=1.4)
            pp = (-.95, y + V * q * .9, 0)
        else:
            pp = (-.95, y + V * 27, 0)
            k = smooth((q - 30) / 8)
            P.act(dict(clip=('ready', 6 + q * .3), aims=B.arm(B.RA, (-.45, -.2, -.75), (-.25, -.7, .35)) + B.arm(B.LA, (.45, -.2, -.75), (.1, -.8, .2)) + poses.WIDE, hips=(0, 0, -.06), turn={'Spine': (4, 0, 0), 'Head': (-6, 0, -46 * k * (1 - smooth((q - 54) / 6)))}), pp, 4, face='grit')
        Ba.hold(P, (-.2, -.2, 1))
        Li.go(pp, f, 6)
        C.ride(P, f)
        step_crowd(L, f)
        step_crowd(N, f)
        e = f / 66
        return dict(cam=((.05 + .4 * e, -5.0 + 1.1 * e, .42 + .2 * e), (.35, 20, 5.2 - 1.4 * e), 19, 3 - 5 * e), look=dict(style=was('sumi', f, 20, 16, (.5, .5))), focus=5)
    return draw, O


@shot(38, 'ink')
def sam2():
    """Close: the thumb pushes, the steel comes out, an eye opens over the collar."""
    O, go = Wd.blades()
    L = crowd([dict(uid='samurai', h=1.95, clip='ualSword_Block', at=(0, 1.6, 0), to=180)])
    g, _ = L[0]
    G.lights((222, 24), (15, 30), (110, 10))

    def draw(f):
        q = f // 2 * 2
        go(f)
        g.sleep(True)
        g.pose('ualSword_Block', max(0, q - 8) / 24 * .8, loop=False)
        g.place((0, 1.6, 0), 180 + 6)
        g.sleep(False)
        e = f / 37
        return dict(cam=(Vector((-.95 + .45 * e, -.55 + .25 * e, 1.25 + .2 * e)) + shake(f, .006), (.12, 1.7, 1.52), 30, -5 + 4 * e), look=dict(rays=.0 + .25 * smooth((f - 26) / 8), raycol='ffd8b0', aim=(0, 1.6, 1.6), style=flash('sumi', f, 30, 9)), focus=2.3)
    return draw, O


@shot(110, 'ink')
def sam3():
    """One step, one cut through empty air - and the wind of it turns a hundred spears into petals. He bows to Pepe; Pepe bows too, and the chick."""
    O, go = Wd.blades()
    P, Ba, Li, C = Pepe('shock'), Baton(), Lights(7), Chick(.30)
    L = crowd([dict(uid='samurai', h=1.95, clip='ualSword_Dash', at=(0, 0, 0), to=90)])
    g, _ = L[0]
    rn = random.Random(5)
    SP = [(-6.6, 8.2), (-3.9, 8.8), (-1.2, 8.0), (1.6, 8.8), (4.3, 8.1), (7.0, 8.9), (-5.2, 11.6), (-2.4, 11.2), (.5, 11.8), (3.1, 11.3), (6.0, 11.9)]
    N = crowd([dict(uid='v_spearman', h=1.9, clip='idle', t0=rn.random(), smooth=2, at=(x, y, 0), to=180 + 10 * rn.uniform(-1, 1)) for x, y in SP])
    G.lights((222, 26), (350, 26), (150, 12))
    CUT_ = 24
    Pt = petals()
    wave = lambda x: CUT_ + 3 + 1.1 * (x + 7)                       # the gust runs from left to right through the line
    SRC = [(x, y, 1.9, wave(x) + (3 if y > 10 else 0)) for x, y in SP]
    sl = serpent.put('slash', serpent.boxes('slash', [('w', (0, 0, 0), (26, .05, .10), None), ('w', (0, .05, 0), (17, .05, .20), None)], dict(w=Wd.m('sl', 'ffffff', 27))), False)
    SX, PX = (2.7, 2.3, 0), (-1.3, .9, 0)
    w = give((1.1, 1.7, 1.1), lambda f: Li.spot(6, 7, PX, f), 84, 104, .1)
    Tr = Trail('ff3a24')

    def draw(f):
        q = f // 2 * 2
        b = f - CUT_
        go(f * (1 if b < 0 else .5))
        k = smooth((f - 13) / 10)
        k2 = smooth((f - 52) / 12)
        g.sleep(True)
        if b < 0:
            g.pose('ualSword_Dash', .05 + max(0, q - 12) / 24, loop=False)
        else:
            g.pose('ualSword_Idle', (q - CUT_) / 24)
        bow = smooth((q - 66) / 6) * (1 - smooth((q - 82) / 6))
        g.place((-4.6 + 7.3 * k - 1.3 * k2, 2.3 - .5 * k2, 0), 90 + 160 * k2, 16 * bow)
        g.sleep(False)
        for i, (g_, s) in enumerate(N):
            s['at'] = (*SP[i], 0 if f < SRC[i][3] else -60)
        step_crowd(N, f)
        Pt(SRC, f)
        bw = smooth((q - 70) / 6) * (1 - smooth((q - 86) / 6))
        if b < 34:
            P.act('crouch', PX, 30, face='shock')
        else:
            P.act(STAND(q, (30 * bw, 0, 0), (34 * bw, 0, 0)), PX, 30 + 44 * k2, face='shock' if f < 62 else 'calm' if f < 90 else 'happy')
        sling(Ba, P) if b >= 34 else Ba.hold(P, (-.2, .1, 1))
        C.ride(P, f)
        p = w(f)
        Li.go(PX, f, 7 if f >= 104 else 6, at={6: p} if p is not None and f < 104 else {})
        Tr.go(lambda t: w(t) if t < 108 else None, f)
        sl.hide_render = not 0 <= b < 8
        sl.matrix_world = Matrix.Translation((.6, 5.0, 1.55)) @ Matrix.Rotation(math.radians(-7), 4, 'Y') @ Matrix.Diagonal((1, 1, max(.05, 1.2 - .15 * b), 1))
        e = f / 109
        x = -1.6 + 2.0 * smooth((f - 11) / 14) - .2 * k2
        out = smooth((f - 50) / 20)
        sty = dict(kind='sumi', k=1) if 2 <= b < 16 else dict(kind='sumi', k=1 - smooth((b - 16) / 12)) if 16 <= b < 28 else None
        return dict(cam=(Vector((x + .3 * e, -5.0 + .5 * e + .9 * out, .62 + .55 * out)) + shake(f, .06 * math.exp(-max(0, b) / 4) if b >= 0 else 0), (x * .6, 7, 2.5 - 1.1 * out), 21 + 2 * out, -5 + 9 * e), look=dict(invert=1.0 if b in (0, 1) else 0, style=sty, rays=.4 * math.exp(-max(0, b) / 6) if b >= 0 else 0, raycol='ffffff', aim=(.6, 6, 1.7), zoom=.04 if 13 < f < 24 else 0), focus=5)
    return draw, O


# ================================================================================================ Temple Rush
def boulder(R=2.35, seed=4):
    g = random.Random(seed)
    M = dict(a=Wd.m('bo_a', 'b0a888', 22, grain=True), b=Wd.m('bo_b', '8c8a68', 22, grain=True), c=Wd.m('bo_c', '6a6a50', 22, grain=True), m=Wd.m('bo_m', '5a8a3a', 22), y=Wd.m('bo_y', 'ffc83a', 22))
    L = [('c', (0, 0, 0), (R * 1.25,) * 3, None)]
    n = 130
    for i in range(n):
        z = 1 - 2 * (i + .5) / n
        a = i * 2.39996
        r = math.sqrt(1 - z * z)
        d = Vector((math.cos(a) * r, math.sin(a) * r, z))
        L.append((g.choice(['a', 'a', 'b', 'b', 'c', 'm'] if i % 9 else ['y']), d * (R - .34 + g.uniform(-.05, .05)), (.74, .74, .7), d.to_track_quat('Z', 'Y').to_matrix().to_4x4()))
    o = serpent.put('boulder', serpent.boxes('boulder', L, M))

    def at(p, roll):
        o.matrix_world = Matrix.Translation(p) @ Matrix.Rotation(roll, 4, 'X')
    return at


@shot(89, 'jungle')
def temple1():
    """Down the causeway with the explorer and the jaguar, and behind them the thing every temple keeps for its guests: round, and as wide as the road."""
    O, g = Wd.temple()
    P, Ba, Li, C = Pepe('grit'), Baton(), Lights(7), Chick(.30)
    V = .20
    Y0 = 30
    jag = lambda q: (Vector((2.3 - .9 * smooth((q - 40) / 20), Y0 - 1.1 - V * 1.05 * q, 1.0 * math.sin(math.pi * min(1, max(0, (q - 46) / 20))))), 180, -18 * math.cos(math.pi * min(1, max(0, (q - 46) / 20))) if 46 < q < 66 else 0, 0)
    L = crowd([dict(uid='explorer_run', h=1.75, yaw=-90, clip=None, way=lambda q: (Vector((-1.7, Y0 + .7 - V * q, 0)), 180, 8, 0)), dict(uid='o/tr_jaguar', h=1.15, yaw=-90, clip='preset:quadruped:walk', fps=80, way=jag)])
    ex = L[0][0]
    if ex.acts:
        L[0][1]['clip'] = next(iter(ex.acts))
    bo = boulder()
    G.lights((212, 50), (25, 34), (110, 15))
    Bu = [Wd.Burst(70, [('a8a07a', 0), ('7e805a', 0), ('d8c89a', 0), ('5a8a3a', 0)], seed=40 + i, size=(.08, .5), name=f'cl{i}', floor=0, up=1) for i in range(5)]

    def draw(f):
        q = f // 2 * 2
        y = Y0 - V * q
        back = smooth((f - 20) / 5) * (1 - smooth((f - 34) / 5))
        run(P, q, (.25 + .3 * math.sin(q / 9), y, 0), 180, face='shock' if 20 < f < 44 else 'shout' if f > 62 else 'grit', lean=(16, 0, 0), head=(-10, 0, 55 * back), v=1.5)
        Ba.hold(P, (-.2, -.3, .9))
        Li.go((.25, y, 0), f, 7)
        C.ride(P, f)
        step_crowd(L, f)
        yf = Y0 - V * f
        gap = 11.0 - 5.0 * smooth(f / 80)
        bz = abs(math.sin(f * .16)) * .55
        bo((0, yf + gap, 2.35 + bz), (f * V + 5 * smooth(f / 80)) / 2.35)
        for i, b in enumerate(Bu):
            a = 2 + 19.6 * i
            b.go((0, Y0 - V * a + 11.0 - 5.0 * smooth(a / 80), .2), f - a, v=9, bias=(0, -3, 3))
        e = f / 88
        k = .05 * max(0, 1 - bz * 3) + .01
        return dict(cam=(Vector((-.7 + 1.9 * e, yf - 3.9 + .3 * math.sin(f / 15), .55 + .25 * e)) + shake(f, k), (.1, yf + 3, 2.15), 18, -7 + 12 * e), look=dict(style=was('sketch', f, 14, 14, (.5, .5), pap='ecd9a8', pen='4a2a14'), held=1, zoom=.018, aim=(0, yf + 8, 3)), focus=4)
    return draw, O


@shot(92, 'jungle')
def temple2():
    """He stops. Turns. Drives the baton into the stone and leans on it. Everything shakes - and the boulder stands still, one finger from his nose."""
    O, g = Wd.temple()
    P, Ba, Li, C = Pepe('grit'), Baton(), Lights(8), Chick(.30)
    Y = 20
    L = crowd([dict(uid='explorer', h=1.75, yaw=-90, clip=None, at=(-2.0, Y - 2.6, 0), to=20), dict(uid='o/tr_jaguar', h=1.15, yaw=-90, clip='preset:quadruped:walk', fps=6, at=(2.2, Y - 2.4, 0), to=335)]) if ('explorer' in (getattr(Gu, 'KNOWN', ()) or ())) else crowd([dict(uid='explorer_run', h=1.75, yaw=-90, clip=None, fps=3, at=(-2.2, Y - 1.5, 0), to=20), dict(uid='o/tr_jaguar', h=1.15, yaw=-90, clip='preset:quadruped:walk', fps=6, at=(-3.2, Y + .4, 0), to=150)])
    bo = boulder()
    G.lights((215, 46), (25, 34), (110, 15))
    HIT = 20
    Sp = Wd.Burst(120, [('3dff7a', 1), ('ffe27a', 1), ('ffffff', 1), ('a8a07a', 0)], seed=4, size=(.03, .12), floor=0, up=1)
    Du = Wd.Burst(90, [('d8c89a', 0), ('a8a07a', 0)], seed=8, size=(.05, .20), floor=0, up=.6, name='du')
    w = give((-1.5, Y - 1.9, 1.15), lambda f: Li.spot(7, 8, (0, Y, 0), f), 66, 86, .1)
    Tr = Trail('b8ff6a')

    def draw(f):
        q = f // 2 * 2
        b = max(0, f - HIT)
        s = math.exp(-b / 7)
        gap = 2.35 + .75 + (.33 * (HIT - f) if f < HIT else -.18 * (1 - s) + .05 * math.sin(f * 1.9) * s)
        py = Y - .55 * (1 - math.exp(-b / 6)) * (f >= HIT)
        bo((0, py + gap, 2.35), -(gap) / 2.35)
        rel = smooth((q - 48) / 10)
        if f < 48:
            A_ = B.arm(B.RA, (-.15, -.90, -.10), (.02, -.97, -.05)) + B.arm(B.LA, (.15, -.90, -.15), (-.02, -.97, -.10)) + [('LeftUpLeg', (.2, -.55, -.80)), ('LeftLeg', (.02, .15, -.98)), ('RightUpLeg', (-.15, .62, -.76)), ('RightLeg', (-.05, .55, -.80))]
            P.act(dict(clip=('ready', 6), aims=A_, hips=(0, 0, -.16), turn={'Spine': (22 - 6 * (1 - s), 0, 0), 'Head': (-22, 0, 0)}), (0, py, 0), 0, face='grit')
        else:
            P.act(STAND(q, (-14 * (1 - rel), 0, 0)), (0, py, 0), 0 + 150 * rel, face='shock' if f < 58 else 'blink' if f < 60 else 'happy')
        Ba.at((.0, py + .74, .95), (0, .45, 1) if f < 9 else (.0, -.50, .86), 1.9)
        C.ride(P, f, 0, .12 * s * (f >= HIT))
        Li.go((0, py, 0), f, 8 if f >= 86 else 7, at={7: w(f)} if w(f) is not None and f < 86 else {}, gone=tuple(range(7)) if f < 50 else ())
        Tr.go(lambda t: w(t) if t < 90 else None, f)
        step_crowd(L, f)
        Sp.go((0, py + .8, .2), f - HIT, v=10, drag=1.6)
        Du.go((0, py + 2.2, .2), f - HIT, v=5, bias=(-2, 2, 1), drag=2)
        k = (.13 * s if f >= HIT else .03)
        e = f / 91
        out = smooth((f - 44) / 18)
        cm = Vector((5.6 - .7 * smooth(f / 30), Y - 1.6 - .2 * e, .85)).lerp(Vector((.7, Y - 4.6, 1.15)), out)
        return dict(cam=(cm + shake(f, k), Vector((0, Y + 1.15, 1.75)).lerp(Vector((-.15, Y, 1.25)), out), 21 + 5 * out, -9 + 12 * smooth(f / 40) - 3 * out), look=dict(style=flash('sketch', f, HIT, 7, out=8, pap='ecd9a8', pen='4a2a14', lights=True), chroma=.01 * s if f >= HIT else 0, rays=.35 * s if f >= HIT else 0, raycol='ffe6a0', aim=(0, Y + .8, 1)), focus=4)
    return draw, O


# ================================================================================================ Arena of Embers
def sword(k=1.0):
    M = dict(s=Wd.m('sw_s', 'e8f0ff', 22), g=Wd.m('sw_g', 'ffc83a', 22), r=Wd.m('sw_r', 'c0283a', 22), e=Wd.m('sw_e', 'ffffff', 27))
    o = serpent.put('sword', serpent.boxes('sword', [('s', (0, 0, .75), (.16, .05, 1.5), None), ('e', (0, 0, .75), (.05, .07, 1.45), None), ('g', (0, 0, 1.52), (.62, .12, .12), None), ('r', (0, 0, 1.74), (.09, .09, .36), None), ('g', (0, 0, 1.96), (.18, .14, .14), None)], M))

    def at(p, d, spin=0):
        o.matrix_world = Matrix.Translation(p) @ Vector(d).normalized().to_track_quat('Z', 'Y').to_matrix().to_4x4() @ Matrix.Rotation(spin, 4, 'Y') @ Matrix.Scale(k, 4)
    at.o = o
    return at


@shot(89, 'ember')
def ember1():
    """The champion of the keep is ten metres tall and out of its mind. The knight runs. Pepe looks - and looks down: it is standing on one leg."""
    O, go = Wd.embers()
    P, Ba, Li, C = Pepe('shock'), Baton(), Lights(8), Chick(.30)
    L = crowd([dict(uid='ae_Big_Demon', h=8.5, clip='Idle', at=(1.6, 8.5, 0), to=190, smooth=2)])
    kn = crowd([dict(uid='ae_Knight', h=1.7, clip='Running_A', fps=34, way=lambda q: (Vector((2.6 - .012 * q, 5.2 - .135 * q, 0)), 184, 0, 0))])
    dm = L[0][0]
    G.lights((205, 30), (20, 20), (120, 5))
    ST_ = (14, 36, 58, 78)
    Bu = [Wd.Burst(70, FIRE[:3] + [('6a4a8a', 0)], seed=12 + i, size=(.08, .5), up=1, name=f'st{i}') for i in range(4)]

    def draw(f):
        q = f // 2 * 2
        go(f)
        dm.sleep(True)
        dm.pose('HitReact' if (f // 22) % 2 else 'Punch', ((q % 22) / 24) * .85, loop=False)
        a = max([0] + [1 - abs(f - s) / 7 for s in ST_])            # it comes down on its good leg again and again
        dm.place((1.6 + .5 * math.sin(f * .14), 8.5, .9 * max(0, math.sin(max(0, (f - 3) % 22 - 2) / 9 * math.pi)) * ((f - 3) % 22 < 11)), 190 + 18 * math.sin(f * .09), 0, 5 * math.sin(f * .28))
        dm.sleep(False)
        step_crowd(kn, f)
        for b, s in zip(Bu, ST_):
            b.go((1.6, 7.0, .2), f - s, v=11, bias=(0, -4, 3))
        down = smooth((f - 52) / 10)
        P.act('land' if f < 9 else B.pz('idle', 10 + q * .5, B.IDLE, (-24 * smooth((f - 9) / 8) + 30 * down, 0, 0), (-6 + 6 * down, 0, 0)), (-.7, 0, 0), 14, face='shock')
        Ba.hold(P, (-.3, 0, 1))
        Li.go((-.7, 0, 0), f, 8)
        C.ride(P, f)
        e = f / 88
        k = sum(.13 * math.exp(-(f - s) / 5) for s in ST_ if f >= s) + .006
        return dict(cam=(Vector((-2.3 + 1.6 * e, -4.9 + .9 * e, .5)) + shake(f, k), (.25, 4, 3.5 - .9 * down), 16.5 + 2 * down, -7 + 12 * e), look=dict(style=was('sketch', f, 16, 14, (.55, .45), pap='170c26', pen='ffb45a') or flash('sketch', f, 58, 4, pap='170c26', pen='ffb45a'), chroma=.02 * k, rays=.10), focus=5)
    return draw, O


@shot(112, 'ember')
def ember2():
    """A sword in its foot, that was all. One, two - out it comes. The giant puts the foot down, very carefully. And smiles."""
    O, go = Wd.embers()
    P, Li, C = Pepe('grit'), Lights(9), Chick(.30)
    L = crowd([dict(uid='ae_Big_Demon', h=8.5, clip='Idle', at=(1.5, 4.6, 0), to=196, smooth=2)])
    kn = crowd([dict(uid='ae_Knight', h=1.7, clip='Cheer', at=(3.6, .4, 0), to=215)])
    dm = L[0][0]
    sw = sword(1.15)
    G.lights((212, 34), (20, 26), (120, 8))
    OUT = 34
    F0 = Vector((.55, 2.75, .35))                                  # where it sticks
    D0 = Vector((-.28, -.84, .36)).normalized()
    Bu = Wd.Burst(70, [('ffe27a', 1), ('ffffff', 1)], seed=12, size=(.04, .2), up=1, floor=0)
    PX = Vector((-.34, .48, 0))
    w = give(lambda f: Vector((1.0, 2.4, 4.4)), lambda f: Li.spot(8, 9, PX, f), 78, 104, .1)
    Tr = Trail('ffb02e')

    def draw(f):
        q = f // 2 * 2
        go(f)
        b = f - OUT
        dm.sleep(True)
        if f < OUT:
            dm.pose('Idle', q / 24)
        elif f < 62:
            dm.pose('HitReact', (q - OUT) / 24, loop=False)
        else:
            dm.pose('Wave' if f > 84 else 'Yes', (q - 62 if f <= 84 else q - 84) / 24)
        dm.place((1.5, 4.6, 0), 196, 0, 0)
        dm.sleep(False)
        pull = abs(math.sin(q * .36)) if f < OUT - 6 else 1
        s_ = .20 * pull if f < OUT else .2
        if f < OUT + 10:
            lean = 10 + 22 * pull
            fall = smooth((b) / 7) if b >= 0 else 0
            A_ = B.arm(B.RA, (-.10, -.93, .05), (.05, -.97, .15)) + B.arm(B.LA, (.10, -.93, .05), (-.05, -.97, .15)) + [('LeftUpLeg', (.25, -.62, -.72)), ('LeftLeg', (.05, -.1, -.99)), ('RightUpLeg', (-.25, -.45, -.82)), ('RightLeg', (-.05, .0, -.99))]
            pp = PX - Vector((.02, .10, 0)) * pull - Vector((.1, .55, 0)) * fall
            P.act(dict(clip=('ready', 6), aims=A_, hips=(0, .10 * pull, -.20 - .22 * fall), turn={'Spine': (-lean * .6, 0, 0), 'Head': (6, 0, 0)}), tuple(pp), 20, face='grit' if b < 0 else 'shock')
        else:
            up = smooth((q - OUT - 10) / 12)
            pp = PX - Vector((.12, .65, 0)) * (1 - up)
            P.act(STAND(q, (-34 * up, 0, 0), (-8 * up, 0, 0)), tuple(pp), 20, face='shock' if f < 66 else 'smile_o' if f < 84 else 'happy')
        if b < 0:
            sw(F0 + D0 * (.10 * pull + .25 * smooth((f - OUT + 8) / 8)), D0)
        else:
            u = min(1, b / 20)
            sw(F0.lerp(Vector((-2.3, -.3, .05)), u) + Vector((0, 0, 2.6 * math.sin(math.pi * u) + (.0 if u < 1 else 0))), (math.sin(u * 9) * (1 - u) - .15, -.1, math.cos(u * 9) if u < 1 else -1) if u < 1 else (.15, .1, 1))
        C.ride(P, f, 0, .2 * math.exp(-max(0, b) / 4) * (b >= 0))
        step_crowd(kn, f)
        Bu.go(F0, b, v=9, drag=2)
        p = w(f)
        Li.go(PX, f, 9 if f >= 104 else 8, at={8: p} if p is not None and f < 104 else {}, gone=tuple(range(8)) if f < 52 else ())
        Tr.go(lambda t: w(t) if t < 108 else None, f)
        out = smooth((f - 44) / 22)
        e = f / 111
        cm = Vector((-3.1 + .4 * e, -1.5, .85)).lerp(Vector((-1.7, -5.2, .7)), out)
        return dict(cam=(cm + shake(f, .10 * math.exp(-max(0, b) / 4) if b >= 0 else .006), Vector((.1, 1.6, 1.25)).lerp(Vector((.45, 3, 3.5)), out), 22 - 5 * out, -7 + 9 * e), look=dict(style=flash('pop', f, OUT, 6, cols=('ffb02e', 'c0283a', '170c26')), rays=.10 * smooth((f - 62) / 10), raycol='ffd76a', aim=(1.2, 3, 6)), focus=4)
    return draw, O


# ================================================================================================ home
YD = DOOR.y
HOMEPL = [(-1.75, YD - 3.0), (1.75, YD - 2.9), (-2.75, YD - 3.7), (2.85, YD - 3.8), (-3.75, YD - 4.5), (3.8, YD - 4.6), (-2.3, YD - 5.0), (2.35, YD - 5.1)]      # the middle stays free: we look along it at him


@shot(104, 'mall')
def door3():
    """Nine lights, nine lamps. They leave him one by one and find their places. The big one on top stays dark."""
    O = hall()
    P, Ba, D, Li, C = Pepe('happy'), Baton(), Door(), Lights(9), Chick(.30)
    G.lights((205, 40), (20, 30), (110, 8))
    X = Vector((0, YD - 3.4, 0))
    T0 = [8 + 6.5 * i for i in range(9)]
    W = [give((lambda f, i=i: Li.spot(i, 9, X, f)), D.P[i] + Vector((0, -.2, 0)), T0[i], T0[i] + 13, 1.0 + .2 * (i % 3)) for i in range(9)]

    def draw(f):
        q = f // 2 * 2
        on = [smooth((f - t - 12) / 4) for t in T0]
        D.go(f, on)
        at = {i: W[i](f) for i in range(9) if W[i](f) is not None and f < T0[i] + 14}
        Li.go(X, f, 9, gone=tuple(i for i in range(9) if f >= T0[i] + 14), at=at)
        sad = smooth((q - 84) / 10)
        P.act(STAND(q, (-22 + 30 * sad, 0, 10 * math.sin(q * .12) * (1 - sad)), (-6 + 10 * sad, 0, 0)), tuple(X), 0, face='happy')
        sling(Ba, P)
        C.ride(P, f)
        e = smooth(f / 103)
        return dict(cam=((1.7 - 1.5 * e, X.y - 3.6 - .9 * e, .9 + .5 * e), (0, YD, 2.95 + .55 * e), 20, -5 + 5 * e), look=dict(rays=.10 * smooth((f - 30) / 40)), focus=5)
    return draw, O


@shot(112, 'mall')
def alone():
    """He sits down in front of it. The chick looks at the gate, at him, and comes closer. That is when it gets light behind them."""
    O = hall()
    P, Ba, D, C = Pepe('side'), Baton(), Door(), Chick(.30)
    G.lights((350, 30), (160, 30), (270, 8))
    X = Vector((0, YD - 1.7, 0))
    SIT = [('LeftUpLeg', (.35, -.93, -.05)), ('LeftLeg', (.10, -.70, -.68)), ('RightUpLeg', (-.35, -.93, -.05)), ('RightLeg', (-.10, -.70, -.68))]

    def draw(f):
        q = f // 2 * 2
        D.go(f, [1] * 9)
        for o in D.o + D.q + D.lamp:
            o.hide_render = True
        sit = smooth((q - 6) / 12)
        tr = smooth((q - 84) / 10)
        legs = [(n_, tuple(Vector(v).lerp(Vector((.12 if v[0] > 0 else -.12, -.1, -.98)), 1 - sit))) for n_, v in SIT]
        P.act(B.pz('idle', 10 + q * .3, B.arm(B.LA, (.30, -.45, -.80), (-.10, -.85, -.15)) + B.arm(B.RA, (-.30, -.45, -.80), (.10, -.85, -.15)) + legs, (6 * (1 - tr) - 6, 0, 50 * tr), (12 * sit - 8 * tr, 0, 14 * tr), (0, .10 * sit, -.60 * sit)), tuple(X), 0, face='calm' if q < 22 else 'side' if q < 84 else 'shock')
        sling(Ba, P)
        C.ride(P, f, 60 * smooth((f - 44) / 6) * (1 - smooth((f - 62) / 6)) + 170 * smooth((f - 76) / 6))
        k = smooth((f - 68) / 22)
        G.lights((350, 30), (160 + 20 * k, 30), (270 - 90 * k, 8 + 16 * k))
        e = smooth(f / 111)
        return dict(cam=((-.75 + .6 * e, X.y + 3.5 - .35 * e, .30 + .25 * e), (.0, X.y, .80 + .12 * e), 27, -2 + 3 * e), look=dict(blackout=(5.5 + 60 * k, 400, .22 + .5 * k), pool=.80 * (1 - k), rays=.10 * k, raycol='fff0c0', aim=(0, X.y, .9) if k < .5 else (0, X.y - 12, 2.8)), focus=3.2)
    return draw, O


@shot(112, 'mall')
def lineup():
    """Doors burn open all over the hall. Everyone he helped comes through: the girl and the rabbit, the boss, the cowboy, the squad, the swordsman, the explorer, the giant."""
    O = hall()
    P, Ba, C = Pepe('shock'), Baton(), Chick(.30)
    Y = YD - 2.0
    PL = [(-1.35, Y - 2.0), (2.15, Y - 1.9), (-2.45, Y - 2.5), (3.0, Y - 1.7), (.15, Y - 3.3), (3.9, Y - 3.4), (1.2, Y - 3.1), (-3.75, Y - 2.7)]      # worked out as bearings from the last camera: 5-7 degrees between neighbours
    L = heroes(PL)
    dm = crowd([dict(uid='ae_Big_Demon', h=6.2, clip='Wave', at=(-1.2, Y - 10.5, 0), to=4, smooth=2)])
    Ds = [(Wd.Portal(R=r, col=c, seed=3 + i), p, t) for i, (p, r, c, t) in enumerate([((-3.2, Y - 14, 3.0), 2.6, 'ffb02e', 0), ((3.3, Y - 13, 2.6), 2.2, '3dffa0', 5), ((-13, Y - 21, 9), 3.4, '37e0ff', 10), ((13, Y - 19, 11), 3.4, 'ff6ac0', 15), ((-9, Y - 25, 18), 3.0, 'ffc83a', 22), ((9, Y - 27, 21), 3.0, 'ff8a3a', 28), ((0, Y - 28, 14), 3.6, '8adf6a', 33)])]
    G.lights((28, 34), (195, 26), (300, 8))

    def draw(f):
        q = f // 2 * 2
        step_crowd(L, f)
        step_crowd(dm, f)
        for i, (g_, s) in enumerate(L):
            k = 1 - smooth((f - 2 - 5 * i) / 24)
            if k > 0:
                x, y = PL[i]
                g_.place((x, y - 7 * k, 0), 0, 0, 0)
        for D, p, t in Ds:
            D.go(p, 0, smooth((f - t) / 9), f)
        tr = smooth((q - 4) / 10)
        P.act(STAND(q, (-6, 0, 30 * math.sin((q - 20) * .09) * (1 - smooth((q - 70) / 8)) * (q > 20)), (0, 0, 0)), (0, Y, 0), 180 * 0 + 168 * tr * (1 - smooth((q - 76) / 10)), face='shock' if q < 72 else 'blink' if q < 74 else 'smile' if q < 92 else 'happy')
        sling(Ba, P)
        C.ride(P, f, 0, .06 * abs(math.sin(f * .5)) * smooth((f - 30) / 10))
        e = smooth(f / 111)
        a = math.radians(-34 + 52 * e)
        return dict(cam=((math.sin(a) * (4.0 + 1.6 * e), Y + math.cos(a) * (3.4 + 1.9 * e), .6 + .15 * e), (-.1, Y - 2.0, 1.72 + .5 * e), 20, 6 - 8 * e), look=dict(panels=None, style=flash('pop', f, 26, 5, cols=('ffc83a', 'ff6ac0', '120a30')) if 0 else None), focus=4)
    return draw, O


@shot(104, 'mall')
def relay():
    """Each of them gives what they have. It all runs up into the lamp on top, and the lamp lights."""
    O = hall()
    P, Ba, D, C = Pepe('shock'), Baton(), Door(), Chick(.30)
    L = heroes(HOMEPL, 0, pick=[0, 2, 3, 1, 4, 6, 7, 5])
    SC = ['ff8a3a', '3dffa0', '8adf6a', 'ff3a24', 'ffb02e', 'b8ff6a', 'ffc83a', 'ff6ac0', '37e0ff']
    St = [Stream(c, 30, 10 + i) for i, c in enumerate(SC)]
    SRC = [(x, y, 1.25) for x, y in HOMEPL] + [(9, YD - 14, 9)]
    X = Vector((0, YD - 2.3, 0))
    G.lights((205, 40), (30, 34), (120, 10))

    def draw(f):
        q = f // 2 * 2
        step_crowd(L, f)
        on = smooth((f - 62) / 10)
        D.go(f, [1] * 9, top=on)
        for i, s in enumerate(St):
            s.go(SRC[i], D.top, f, smooth((f - 3 * i) / 24) )
        P.act(STAND(q, (-26, 0, 6 * math.sin(q * .2)), (-8, 0, 0)), tuple(X), 0, face='shock')
        sling(Ba, P)
        C.ride(P, f)
        e = smooth(f / 103)
        pl = .5 + .5 * math.sin(f * .45)
        return dict(cam=((-.9 + .8 * e, YD - 8.6 + 1.3 * e, 1.25 + .2 * e), (0, YD, 3.05 + .5 * e), 18.5 + .5 * e, -5 + 6 * e), look=dict(rays=(.10 + .35 * on) * (.8 + .2 * pl), raycol='e8d0ff', aim=tuple(D.top), white=.85 * smooth((f - 96) / 7)), focus=6)
    return draw, O


@shot(112, 'mall')
def home2():
    """The gate is open. He looks back at them all once more, waves, and the chick waves too; then he goes home."""
    O = hall()
    P, Ba, D, C = Pepe('smile'), Baton(), Door(), Chick(.30)
    L = heroes(HOMEPL, 0, pick=[0, 2, 3, 1, 4, 6, 7, 5])
    for g_, s in L:
        if s['uid'] in (AR + 'redhood', AR + 'bunny'):
            s['clip'] = 'wave'
        elif s['uid'] == 'ae_Knight':
            s['clip'] = 'Cheer'
    G.lights((210, 40), (25, 30), (110, 10))
    X = Vector((0, YD - 1.9, 0))
    Cu = Wd.Burst(120, RAIN, seed=8, size=(.03, .16), grav=.4, up=1, floor=0)

    def draw(f):
        q = f // 2 * 2
        step_crowd(L, f)
        D.go(f, [1] * 9, top=1, open_=smooth((f - 2) / 16))
        wv = math.sin(q * .62)
        tr = smooth((q - 56) / 10)
        if q < 64:
            P.act(B.pz('idle', 10 + q * .5, [('RightArm', (-.70, -.15, .55)), ('RightForeArm', (-.25 + .5 * wv, -.10, .9)), ('LeftArm', (.45, -.1, -.85)), ('LeftForeArm', (.25, -.35, -.85))], (-4, 6 * wv, 0), (0, 0, 0)), tuple(X), 176 * (1 - tr), face='smile_o' if q < 30 else 'happy')
        else:
            y = X.y + .060 * (q - 64)
            P.act(WALK(q, 64, (0, 0, 0)), (0, y, 0), 0, face='smile')
        sling(Ba, P)
        C.ride(P, f, 0, .08 * abs(math.sin(f * .6)))
        Cu.go((0, YD - 4, 4.5), f % 56, v=7, drag=1.2)
        e = smooth(f / 111)
        return dict(cam=((.55 - .5 * e, X.y - 4.6 + 1.3 * e, 1.15 + .2 * e), (0, YD, 1.95 - .05 * e), 21, 4 - 5 * e), look=dict(rays=.10, raycol='f0e0ff', aim=(0, YD, 2.3), white=smooth((f - 98) / 12)), focus=4)
    return draw, O


# ================================================================================================ between the doors: he runs across the hall
def dash(name, n, kind, nl, cols, chick_, baton_):
    def build():
        O = hall()
        P, Li = Pepe('grit'), Lights(nl)
        Ba = Baton() if baton_ else None
        C = Chick(.30) if chick_ else None
        Y0 = 6.0 if kind != 'over' else 2.0
        V = .17
        D0, D1 = Wd.Portal(R=1.7, col=cols[0], seed=3), Wd.Portal(R=2.0, col=cols[1], seed=5)
        L = crowd([dict(uid=AR + 'merchant', h=1.6, clip='walk', at=(3.5 if kind == 'side' else -3.0, Y0 + 9, 0), to=180, go=1), dict(uid=AR + 'bunny', h=1.2, clip='idle', at=(3.2, Y0 + 5.5, 0), to=200), dict(uid='samurai', h=1.95, clip='ualWalk_Loop', at=(3.1, Y0 + 13, 0), to=180, go=1)])
        G.lights({'front': (24, 14), 'side': (325, 24)}.get(kind, (215, 42)), (20, 30), (110, 8))
        J = n - 12

        def draw(f):
            q = f // 2 * 2
            y = Y0 + V * 1.25 * q
            hop_ = max(0, min(1, (q - J) / 12))
            z = 1.1 * math.sin(math.pi * min(1, max(0, (6 - q) / 12 + .0))) * (q < 6) + .9 * math.sin(math.pi * .5 * hop_)
            run(P, q, (0, y, z), 0, face='shout' if (f // 20) % 2 else 'grit', lean=(18, 0, 0), head=(-12, 0, 26 * math.sin(q * .11) * (kind != 'front')), v=1.55)
            if Ba:
                sling(Ba, P)
            if C:
                C.ride(P, f, 0, .05 * abs(math.sin(f * .6)))
            Li.go((0, y, z), f, nl)
            D0.go((0, Y0 - .9, 1.5), 0, 1 - smooth((f - 8) / 10), f)
            D1.go((0, Y0 + V * 1.25 * n + .7, 1.75), 180, smooth((f - 10) / 12), f)
            step_crowd(L, f)
            e = f / (n - 1)
            yf = Y0 + V * 1.25 * f
            if kind == 'side':                                     # beside him, the shops streak past
                cam = (Vector((-3.6 + .5 * e, yf + .4 - 1.4 * e, 1.0 + .15 * e)) + shake(f, .012), (.2, yf + .7, 1.3), 23, 7 - 11 * e)
            elif kind == 'over':                                   # from above, turning
                cam = (Vector((1.2 - 2.0 * e, yf - 2.2 + .5 * e, 5.6 - 2.2 * e)) + shake(f, .012), (0, yf + 1.3, .9), 21, -16 + 30 * e)
            else:                                                  # low in front of him
                yc = yf + 3.5 - .4 * e                              # never through the way out: it brakes before it and he leaps over the lens
                lim = Y0 + V * 1.25 * n - 1.0
                yc = min(yc, lim - .6 * math.exp(-max(0, yc - lim + .6) / .6)) if yc > lim - .6 else yc
                cam = (Vector((.9 - 1.6 * e, yc, .5)) + shake(f, .014), (0, min(yf, yc - 1.5), 1.45 + .5 * hop_), 20, 8 - 14 * e)
            w = .05 if kind != 'front' else .0
            return dict(cam=cam, look=dict(held=1, zoom=.012, echo=dict(v=(-.055, .012) if kind == 'side' else (0, .05), k=.85), chroma=.002, white=.8 * smooth((f - n + 5) / 4)), focus=4)
        return draw, O
    build.__name__ = name
    shot(n, 'mall')(build)


dash('dash1', 44, 'side', 2, ('3dffa0', 'ffc83a'), False, True)
dash('dash2', 44, 'front', 4, ('37e0ff', 'ff8a3a'), True, True)
dash('dash3', 44, 'over', 6, ('ff6ac0', 'ff3a24'), True, True)
