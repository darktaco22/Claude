# Last part of the long version, read by film.py after long3.py: time stops, every game's light goes into one baton, the God candle, the end of the Glitch, home.
GC = [('3dff7a', 1), ('b8ffb0', 1), ('ffffff', 1)]
RAIN = [('3dff7a', 1), ('37e0ff', 1), ('ffe27a', 1), ('ff4fb4', 1), ('ffffff', 1), ('8a7cff', 1)]


class Stream:
    """Light on its way: a string of cubes from one point to another, always flowing."""

    def __init__(s, col, n=26, seed=1):
        g = random.Random(seed)
        M = {col: Wd.m('st_' + col, col, 27), 'w': Wd.m('bn_w2', 'ffffff', 27)}
        me = {c: serpent.boxes(f'st_{c}', [(c, (0, 0, 0), (1, 1, 1), None)], M) for c in M}
        s.L = [(serpent.put(f'st{seed}_{i}', me['w' if i % 6 == 0 else col], False), i / n, g.uniform(.04, .13), g.uniform(0, 6.28), g.uniform(.05, .35)) for i in range(n)]
        s.b = Vector((g.uniform(-2, 2), g.uniform(-1, 1), g.uniform(1.5, 3.5)))

    def go(s, a, b, f, k, sp=.022):
        a, b = Vector(a), Vector(b)
        for o, u0, z, an, r in s.L:
            u = (u0 + f * sp) % 1
            c = a.lerp(b, u) + s.b * math.sin(math.pi * u) + Vector((math.cos(an + u * 9), 0, math.sin(an + u * 9))) * r * math.sin(math.pi * u)
            on = u < k * 1.02
            o.hide_render = not on
            o.matrix_world = Matrix.Translation(c) @ Matrix.Rotation(an + f * .1, 4, 'XYZ'[int(an * 9) % 3]) @ Matrix.Scale(z * (1 - .5 * u), 4)


class Candle:
    """The God candle: a green tower of light that climbs out of the deep."""

    def __init__(s, w=3.4, h=90):
        M = dict(g=Wd.m('cn_g', '2fe06a', 27), g2=Wd.m('cn_g2', '57ff8e', 27), w=Wd.m('cn_w', 'e8ffe8', 27), d=Wd.m('cn_d', '0f6a3a', 27))
        L = []
        for i in range(int(h / 3)):
            z = -1.5 - i * 3
            L += [('g' if i % 2 else 'g2', (0, 0, z), (w, w, 2.86), None), ('d', (0, 0, z - 1.5), (w * .97, w * .97, .2), None)]
            for k in (-1, 1):
                L += [('w', (k * w * .5, -w * .5, z), (.22, .22, 2.9), None), ('w', (k * w * .5, w * .5, z), (.22, .22, 2.9), None)]
        L += [('w', (0, 0, -.05), (w * 1.02, w * 1.02, .14), None), ('g', (0, 0, .0), (w * .94, w * .94, .16), None)]
        s.o, s.w = serpent.put('candle', serpent.boxes('candle', L, M), False), w

    def at(s, p):
        s.o.matrix_world = Matrix.Translation(p)


def air(i, s=0.0):
    """A handful of mid-air drawings for a meme."""
    return [B.arm(B.RA, (-.45, .1, .9), (-.15, .3, .9)) + B.arm(B.LA, (.7, -.5, .2), (.4, -.8, .3)), B.arm(B.RA, (-.8, -.2, .3), (-.4, -.6, .6)) + B.arm(B.LA, (.8, .1, .4), (.5, -.2, .8))][i % 2] + [('LeftUpLeg', (.2, -.8, -.45)), ('LeftLeg', (.05, .5, -.8)), ('RightUpLeg', (-.15, .35, -.9)), ('RightLeg', (-.05, .85, -.45))]


# ================================================================================================ the bridge of the song: time stops
@shot(133, 'hope')
def frozen():
    """The blow has thrown them all into the air, and there they hang, among ten thousand cubes, while the camera walks through."""
    O = hall()
    P, Ba = Pepe('shock'), Baton()
    PL = [(-2.0, -.6, 1.2, 60, 30), (1.9, 1.6, 1.7, 200, -24), (-1.9, 4.0, 1.9, 130, 30), (2.2, 5.2, 1.0, 230, -30), (-2.7, 7.6, .9, 100, 24), (2.7, 9.0, 2.4, 20, 30)]
    L = heroes([(a, b) for a, b, *_ in PL], pick=[0, 2, 3, 4, 1, 5])
    C = ['ualNinjaJump_Idle_Loop', 'ualNinjaJump_Idle_Loop', 'wave', 'Jump_Idle', 'ualNinjaJump_Idle_Loop', 'preset:quadruped:walk']
    YF = -14
    for i, (g_, s) in enumerate(L):
        x, y, z, h, t_ = PL[i]
        s['clip'], s['fps'], s['t0'] = C[i], 2.0, 6.0 + i
        s['way'] = lambda q, x=x, y=y, z=z, h=h, t_=t_: (Vector((x, YF + y, z + .0035 * q)), h + .10 * q, t_, t_ * .5 + .08 * q)
    T = Meme('troll', 11)
    S = Serpent(R=3.0, n=46, seed=3)
    way = curve([(60, 60, 50), (40, 44, 40), (20, 34, 28), (4, 28, 18), (-3, 20, 11.5), (-1.5, 11, 7.5)])
    G.lights((212, 40), (30, 30), (120, 10))
    g = random.Random(9)
    M = {c: Wd.m('b_' + c, c, 27) for c, k in RAIN}
    me = {c: serpent.boxes(f'hang_{c}', [(c, (0, 0, 0), (1, 1, 1), None)], M) for c in M}
    H_ = []
    for i in range(420):
        p = Vector((g.uniform(-9, 9), YF + g.uniform(-9, 26), g.uniform(.3, 11)))
        if abs(p.x - .3) < 1.0 and p.y < YF + 9 and p.z < 2.6:          # the camera's own path stays clear
            p.x += 2.2 if p.x > .3 else -2.2
        H_.append((serpent.put(f'hang{i}', me[RAIN[g.randrange(6)][0]], False), p, g.choice([.04, .06, .09, .14, .22, .4]), g.uniform(-.03, .03)))

    def draw(f):
        step_crowd(L, f)
        k = f / 132
        for o, p, z, sp in H_:
            o.matrix_world = Matrix.Translation(p + Vector((0, 0, -.0025 * f))) @ Matrix.Rotation(p.x * 3 + sp * f, 4, 'XYZ'[int(p.z * 9) % 3]) @ Matrix.Scale(z, 4)
        T.act('hit', 9, (-1.9, YF + 11.4, 1.6 + .003 * f), 150, aims=air(1), pitch=-24, roll=20 + .1 * f)
        P.act(dict(clip=('run', 8), aims=air(0), turn={'Spine': (-4, 0, 0), 'Head': (-4, 0, 16 * smooth((f - 60) / 50))}), (.75, YF + 13.0 - .012 * f, 2.5 - .006 * f), 186 + .1 * f, face='shock' if f < 84 else 'side' if f < 104 else 'grit', pitch=4 + .05 * f, roll=-16 + .1 * f)
        Ba.at((-.9, YF + 12.6 - .012 * f, 3.6 - .006 * f), (.8, .3, .5), 1, spin=.03 * f)
        S.go(way, way.length - 2 + .006 * f, 40 + f // 24 * 2, jaw=.9, shake=1.5)
        e = smooth(f / 132)
        return dict(cam=((.3 + .5 * math.sin(2.2 * e), YF - 5.6 + 13.4 * e, 1.5 + 1.0 * e), (.2 + .3 * e, YF + 3 + 12 * e, 2.5 + .75 * e), 20 + 4 * e, 9 - 16 * e), look=dict(blackout=(90, 400, .2), white=1 - smooth(f / 12), chroma=.0), focus=5)
    return draw, O


@shot(89, 'hope')
def relay():
    """Every one of them gives what they have: a thread of their own light. It all runs into the baton."""
    O = hall()
    P, Ba = Pepe('side'), Baton()
    PL = [(-2.2, YP + 2.2), (1.9, YP + 2.0), (-3.4, YP + 3.4), (3.6, YP + 2.9), (-1.2, YP + 4.0), (1.5, YP + 5.6)]
    L = heroes(PL, 180, pick=[0, 1, 3, 2, 4, 5])
    T = Meme('troll', 11)
    SC = ['ff8a3a', 'ff3a24', '8adf6a', '3dffa0', 'ffb02e', 'ffc83a', 'ff4fb4', '37e0ff', '8a7cff']
    St = [Stream(c, 30, 10 + i) for i, c in enumerate(SC)]
    SRC = [(x, y, 1.25) for x, y in PL] + [(0, YP + 7, 1.6), (-14, YP + 20, 14), (15, YP + 18, 18)]
    G.lights((205, 40), (30, 34), (120, 10))

    def draw(f):
        q = f // 2 * 2
        step_crowd(L, f)
        T.act('idle', 8 + q * .5, (0, YP + 6.6, 0), 180, aims=[('RightArm', (-.6, -.5, .55)), ('RightForeArm', (-.2, -.5, .85))])
        up = smooth((q - 22) / 30)
        lift = .55 * smooth((f - 58) / 28)
        P.act(dict(clip=('ready', 6 + q * .2), aims=B.arm(B.RA, (-.38, -.35 * (1 - up), -.5 + 1.45 * up), (-.12, -.7 * (1 - up), .25 + .95 * up)) + B.arm(B.LA, (.55, -.10, -.75 + .5 * up), (.35, -.45, -.3 + .6 * up)) + ([('LeftUpLeg', (.16, -.1, -.98)), ('RightUpLeg', (-.14, -.3, -.95)), ('LeftLeg', (.05, .2, -.97)), ('RightLeg', (-.03, .5, -.85))] if lift > .03 else poses.WIDE), turn={'Spine': (-4 * up, 0, 4), 'Head': (-20 * up, 0, 0)}), (0, YP, lift), 178, face='side' if q < 24 else 'shock' if q < 44 else 'smile' if q < 66 else 'grit')
        hd = Ba.hold(P, (-.06, -.1, 1), k=1 + .35 * up)
        tip = hd + Vector((0, 0, .4))
        for i, s in enumerate(St):
            s.go(SRC[i], tip, f, smooth((f - 3 * i) / 22))
        e = smooth(f / 88)
        pl = .5 + .5 * math.sin(f * .45)
        return dict(cam=((-1.5 + 1.8 * e, YP - 3.6 + .5 * e, .55 + .1 * e), (0, YP + .6, 1.35 + .55 * up + lift * .6), 24 - 2 * e, -5 + 7 * e), look=dict(blackout=(34, 400, .12), rays=(.12 + .30 * smooth((f - 40) / 40)) * (.8 + .2 * pl), raycol='b8ffb0', aim=tuple(tip), white=.9 * smooth((f - 82) / 6)), focus=3.6)
    return draw, O


CX, CY = 15.0, -24.0                                                # the candle stands in the open hall beside the promenade


def onback(f, P, Ba, z, h, up=1.0, face='grit'):
    q = f // 2 * 2
    P.act(dict(clip=('ready', 6 + q * .5), aims=B.arm(B.RA, (-.40, -.10, .5 + .5 * up), (-.15, -.15, .95)) + B.arm(B.LA, (.60, -.20, -.50), (.35, -.55, .15)) + poses.WIDE, hips=(0, 0, -.06), turn={'Spine': (4 + 2 * math.sin(q * .9), 0, 6), 'Head': (-14 * up, 0, 0)}), (CX, CY, z), h, face=face)
    Ba.hold(P, (-.12, -.12, 1), k=1.35)


@shot(132, 'hope')
def candle():
    """One green candle. It climbs out of the deep with him on top, and every floor it passes gets its light back."""
    O = hall([(CX, CY + y, z) for z in range(-14, 50, 4) for y in (-4, 4)], 7)
    P, Ba = Pepe('grit'), Baton()
    C = Candle()
    L = heroes([(3.6, CY - 1.4), (3.5, CY + .3), (3.7, CY + 2.0), (3.5, CY + 3.6), (3.6, CY - 3.2)], 90, pick=[0, 2, 3, 1, 4])
    for g_, s in L:
        if s['uid'] == 'soldier' or s['uid'] == 'baton':
            s['clip'] = 'ualDance_Loop'
    G.lights((215, 40), (30, 34), (120, 10))
    Cu = Wd.Burst(120, GC, seed=8, size=(.06, .35), grav=-.6, up=1, floor=None, spread=.6)

    def draw(f):
        step_crowd(L, f)
        e = f / 131
        z = -16 + 30 * smooth(e) + 14 * max(0, e - .6) ** 2 * 6
        C.at((CX, CY, z))
        onback(f, P, Ba, z, 206 - 20 * e, smooth((f - 30) / 20), 'grit' if f < 90 else 'smile')
        Cu.go((CX, CY, z - 6), f % 60, v=9, drag=.6)
        a = math.radians(205 + 60 * e)
        r = 10.5 - 5.2 * smooth(e)
        zc = z + 2.8 - 1.9 * smooth(e)
        return dict(cam=((CX + math.sin(a) * r, CY + math.cos(a) * r, zc), (CX - .2, CY, z + .2 + 1.0 * smooth(e)), 22 + 3 * e, -7 + 12 * e), look=dict(blackout=(10 + 130 * smooth(e) ** 1.3, 400, .10), rays=.22 * smooth((f - 20) / 40), raycol='b8ffb0', aim=(CX, CY, z + 2.4), white=max(0, 1 - f / 7) * .9, zoom=.0), focus=8)
    return draw, O


# ================================================================================================ the last chorus
@shot(44, 'hope')
def rise():
    """From above: the candle shoots up at us, the whole hall falling away below, and the beast turns its head."""
    O = hall([(CX, CY + y, z) for z in range(0, 56, 4) for y in (-4, 4)], 9)
    P, Ba = Pepe('shout'), Baton()
    C = Candle(h=70)
    S = Serpent(R=3.2, n=60, seed=3)
    G.lights((200, 60), (20, 34), (120, 10))

    def draw(f):
        e = f / 43
        z = 8 + 34 * e ** 1.15
        C.at((CX, CY, z))
        onback(f, P, Ba, z, 196, 1, 'shout')
        way = lambda s: Vector((CX + 13 * math.cos(s / 13), CY + 13 * math.sin(s / 13), 10 + .36 * s))
        S.go(way, 46 + 1.55 * f, f, jaw=.4 + .5 * smooth(f / 30), look=(CX, CY, z + 3), shake=1.3)
        return dict(cam=(Vector((CX - 1.3 + 1.0 * e, CY - 2.3 - .5 * e, z + 4.9 - 1.2 * e)) + shake(f, .03), (CX, CY + .5, z + .7), 16, -16 + 34 * e), look=dict(blackout=(140, 400, .3), held=1, zoom=.05, at=(.5, .5), white=max(0, 1 - f / 4)), focus=6)
    return draw, O


@shot(67, 'hope')
def spine():
    """He lands on its neck and runs down the whole length of it with the baton in its back: a green seam opens behind him."""
    P, Ba = Pepe('shout'), Baton()
    S = Serpent(R=2.7, n=70, seed=3)
    way = lambda s: Vector((24 * math.sin(s / 30), -46 + .80 * s, 25 + 6.5 * math.sin(s / 17)))
    O = hall([way(s) + Vector((0, 0, 4)) for s in range(40, 100, 4)], 10)
    G.lights((205, 48), (25, 34), (120, 10))
    Bu = [Wd.Burst(26, GC + DIGI[:2], seed=20 + i, size=(.05, .28), name=f'sm{i}', floor=None, up=1.5, grav=5) for i in range(7)]
    V = .30

    def deck(u):
        p, M = S.frame(way, u)
        X, T_, N = (Vector(M.col[i][:3]) for i in range(3))
        return p, X, T_, N

    def draw(f):
        q = f // 2 * 2
        U = 92 + .15 * f
        S.go(way, U, f, jaw=.9, shake=1.2)
        at = lambda k: U - 13 - V * k * 1.0                         # he runs from the neck to the tail
        p, X, T_, N = deck(at(q))
        r = S.R * 1.13
        foot = p + N * r + X * .55
        h = math.degrees(math.atan2(-T_.x, -T_.y))
        run(P, q, tuple(foot), h, face='shout', lean=(20, 0, 0), head=(-12, 0, 0), v=1.5, hands=B.arm(B.RA, (-.55, .35, -.55), (-.30, .55, -.75)))
        hd = Ba.hold(P, (-.25, .55, -.55), k=1.3)
        for i, b in enumerate(Bu):
            t = 4 + i * 6 + 42 * ((f - 4 - i * 6) // 42 if f > 4 + i * 6 else 0)
            pp, x_, t_, n_ = deck(at(t) + 1.0)
            b.go(pp + n_ * r, f - t, v=8, drag=1.4, life=34)
        p2, X2, T2, N2 = deck(at(f))
        c0 = p2 + N2 * (r + 2.9) - T2 * 4.6 + X2 * (3.4 - 1.2 * f / 66)
        e = f / 66
        return dict(cam=(c0 + shake(f, .035), p2 + N2 * (r + .75) + T2 * 1.2, 20, 9 - 16 * e), look=dict(blackout=(150, 400, .3), held=1, zoom=.03, rays=.14, raycol='b8ffb0', aim=tuple(hd), white=max(0, 1 - f / 4)), focus=4)
    return draw, O


def strike(n, who):
    """One blow from one game: short, loud, from the front."""
    def build():
        O = hall()
        S = Serpent(R=2.5, n=44, seed=3)
        G.lights((212, 38), (25, 30), (120, 10))
        Bu = [Wd.Burst(90, (FIRE[:3] if who == 'army' else GC) + DIGI, seed=5 + i, size=(.06, .55), name=f'k{i}', floor=None, up=1) for i in range(3)]
        X_ = {}
        if who == 'army':
            pl = [(-3.2, YP + .2), (-1.7, YP - .3), (1.5, YP - .2), (3.1, YP + .3)]
            X_['L'] = crowd([dict(uid='soldier', h=1.85, clip='ualPistol_Aim_Up', at=(x, y, 0), to=2, t0=.3 * i) for i, (x, y) in enumerate(pl)] + [dict(uid='baton', h=1.55, clip='ualOverhandThrow', at=(0, YP - 1.0, 0), to=2)])
            X_['T'] = Wd.Tracers(30)
            X_['B'] = [Baton() for _ in range(1)]
        elif who == 'blade':
            X_['L'] = crowd([dict(uid='samurai', h=1.95, clip='ualSword_Dash', at=(0, YP, 0), to=0), dict(uid='ae_Knight', h=1.6, clip='2H_Melee_Attack_Spin', at=(2.4, YP - .6, 0), to=0)])
            X_['s'] = serpent.put('slash', serpent.boxes('slash', [('w', (0, 0, 0), (16, .05, .10), None), ('w', (0, .05, 0), (11, .05, .22), None)], dict(w=Wd.m('sl', 'ffffff', 27))), False)
        else:
            X_['T'] = Truck(3.6)
            X_['D'] = Wd.Portal(R=3.4, col='37e0ff', col2='ffe27a', seed=3)
            X_['L'] = []

        def draw(f):
            q = f // 2 * 2
            e = f / (n - 1)
            look = dict(blackout=(120, 400, .25))
            if who == 'army':
                way = lambda s: Vector((15 * math.sin(s / 15 + 1.2), YP + 62 - s, 15 + 4 * math.sin(s / 9)))
                S.go(way, 38 + .35 * f, f, jaw=.8, shake=2)
                h_ = S.head.matrix_world.translation
                step_crowd(X_['L'], f)
                X_['T'].go([(Vector((x + .1, y + .9, 1.75)), h_ + Vector(((i - 1.5) * 1.3, 0, .4 * i - .6))) for i, (x, y) in enumerate(pl)], f, every=3, speed=5)
                u = min(1, max(0, (f - 7) / 14))
                X_['B'][0].at(Vector((.3, YP - .4, 1.7)).lerp(h_, u) + Vector((0, 0, 3 * math.sin(math.pi * u))), (.3, math.cos(f * .8), math.sin(f * .8)), 1.3 if 0 < u < 1 else 0)
                for i, b in enumerate(Bu):
                    b.go(h_ + Vector(((i - 1) * 2, -1, i * .6)), f - (5, 21, 13)[i], v=12, drag=1.6)
                k = sum(.07 * math.exp(-(f - a) / 4) for a in (5, 13, 21) if f >= a)
                cam = (Vector((-1.9 + 1.5 * e, YP - 4.6 + .4 * e, .6)) + shake(f, .012 + k), (.1, YP + 6, 4.0), 18, -8 + 13 * e)
            elif who == 'blade':
                way = lambda s: Vector((.6 * math.sin(s / 6), YP + 50 - s, 3.7 + 3 * math.sin(s / 11 + .9) * smooth((YP + 50 - s - YP - 8) / 12)))
                b = f - 13
                S.go(way, 36.5 + 5.5 * smooth(f / 13) - (0 if b < 0 else 9 * (1 - math.exp(-b / 6))), f, jaw=.9, shake=1.3 + 3 * (b >= 0))
                (sm, _), (kn, _) = X_['L']
                for g_ in (sm, kn):
                    g_.sleep(True)
                j = smooth(f / 14)
                sm.pose('ualSword_Regular_A' if b > -6 else 'ualSprint_Loop', max(0, (b + 6) / 24) if b > -6 else f / 24, loop=b <= -6)
                sm.place((-1.1 + .9 * j, YP - 3.6 + 5.6 * j, 2.1 * math.sin(math.pi * .6 * j)), 6, 0, 0)
                kn.pose('2H_Melee_Attack_Spin', f / 24, loop=False)
                kn.place((2.0, YP - 2.2 + 3.6 * j, 1.5 * math.sin(math.pi * .6 * j)), -8, 0, 0)
                for g_ in (sm, kn):
                    g_.sleep(False)
                hit = Vector((0, YP + 6.0, 3.8))
                s = X_['s']
                s.hide_render = not 0 <= b < 8
                s.matrix_world = Matrix.Translation(hit - Vector((0, 1.4, 0))) @ Matrix.Rotation(math.radians(-32), 4, 'Y') @ Matrix.Diagonal((1, 1, max(.05, 1.7 - .2 * b), 1))
                Bu[0].go(hit, b, v=15, drag=1.4, bias=(0, -4, 2))
                Bu[1].go(hit + Vector((1, 0, 0)), b - 3, v=10, drag=1.4)
                Bu[2].go((0, 0, -90), -1)
                look.update(invert=1.0 if b in (0, 1) else 0, duo=('0c0408', 'ffe8d0', 'ff3a24') if b in (2, 3) else None, rays=.4 * math.exp(-max(0, b) / 6) if b >= 0 else 0, aim=tuple(hit))
                cam = (Vector((1.6 - .9 * e, YP - 5.9 + .9 * e, .7)) + shake(f, .12 * math.exp(-max(0, b) / 5) if b >= 0 else .01), (0, YP + 3, 2.9), 20, 8 - 13 * e)
            else:
                b = f - 17
                way = lambda s: Vector((22 - .9 * s, YP + 12 + 3 * math.sin(s / 8), 8.5 + 3.5 * math.sin(s / 9 + .5)))
                S.go(way, 22 + .5 * min(f, 17) - (0 if b < 0 else 8 * (1 - math.exp(-b / 6))), f, jaw=.85, shake=1.3 + 3 * (b >= 0))
                h_ = Vector(way(22 + .5 * min(f, 17)))
                u = min(1.0, f / 17)
                a = Vector((-17, YP + 2, 7.5))
                p = a.lerp(h_ + Vector((-2.0, -.6, -1.4)), u) + Vector((0, 0, 2.6 * math.sin(math.pi * u * .8)))
                if b >= 0:
                    p += Vector((-.10 * b, -.10 * b, .12 * b - .012 * b * b))
                X_['T'].place(tuple(p), 62, -16 + 26 * u, -8 + 1.2 * max(0, b))
                X_['D'].go(a + Vector((-1.5, -.8, 1.2)), 62, 1 - smooth((f - 14) / 8), f)
                Bu[0].go(h_, b, v=17, drag=1.3)
                Bu[1].go(h_ + Vector((1, 0, 1)), b - 4, v=12, drag=1.3)
                Bu[2].go((0, 0, -90), -1)
                look.update(invert=1.0 if b in (0, 1) else 0, duo=('0a1a4a', 'e8f8ff', 'ff8a2e') if b in (2, 3) else None, rays=.4 * math.exp(-max(0, b) / 6) if b >= 0 else 0, aim=tuple(h_), held=1, zoom=.03 if b < 0 else 0)
                cam = (Vector((-11.5 + 6.5 * u, YP - 7.5 + 1.0 * e, 7.2 + .8 * e)) + shake(f, .14 * math.exp(-max(0, b) / 5) if b >= 0 else .01), (-9.5 + 9.5 * u, YP + 6, 9.3), 19, -9 + 15 * e)
            look['white'] = max(0, 1 - f / 3) * .8
            return dict(cam=cam, look=look, focus=6)
        return draw, O
    return build


for n_, w_ in (('hita', 'army'), ('hitb', 'blade'), ('hitc', 'truck')):
    f_ = strike(33, w_)
    f_.__name__ = n_
    shot(33, 'hope')(f_)


@shot(45, 'hope')
def gulp():
    """It opens wide enough for a house. He jumps in of his own free will, and we go in after him."""
    P, Ba = Pepe('shout'), Baton()
    S = Serpent(R=3.4, n=40, seed=3)
    way = curve([(-30, CY + 60, 50), (-16, CY + 46, 46), (4, CY + 34, 40), (9, CY + 22, 34), (3, CY + 11, 31), (0, CY + 2, 30), (0, CY - 6, 29.6)])
    O = hall([(0, CY + y, 31) for y in range(-20, 40, 4)], 9)
    G.lights((160, 40), (355, 30), (250, 10))

    def draw(f):
        e = f / 44
        S.go(way, way.length - 11 + 2.5 * smooth(f / 30), f, jaw=.25 + .75 * smooth((f - 2) / 14) - .35 * smooth((f - 34) / 9), look=(0, CY - 30, 32), shake=1.1)
        s = math.sin(f * .5)
        p = Vector((-.5 + .5 * e, CY - 17 + 12.2 * smooth(f / 46) ** 1.1, 32.6 + 1.6 * math.sin(math.pi * e) - 3.9 * e))
        P.act(dict(clip=('run', 8), aims=B.arm(B.RA, (-.30, -.75, .55), (-.10, -.9, .4)) + B.arm(B.LA, (.75, .35, .25), (.55, .6, .2)) + B.LEGS, turn={'Spine': (22, 0, 8), 'Head': (-34, 0, 0)}), tuple(p), 2, face='shout', pitch=40, roll=12 * s)
        Ba.hold(P, (-.1, .9, .35), k=1.35)
        c = p + Vector((1.0 - .8 * e, -4.4 + 1.2 * e, 1.5 - .5 * e))
        c.y = min(c.y, CY - 13.5)
        return dict(cam=(c + shake(f, .03), (0, CY + 4, 31.6), 18, -12 + 20 * e), look=dict(blackout=(170, 400, .4), rays=.25, raycol='b8ffb0', aim=(0, CY + 2, 31), zoom=.03, held=1, white=smooth((f - 41) / 3)), focus=5)
    return draw, O


@shot(45, 'maw')
def inside():
    """Down its throat: a tunnel of broken code, and at the end the one pixel that is wrong."""
    base, sets = ride()
    P, Ba = Pepe('shout'), Baton()
    G.lights((200, 40), (20, 30), (120, 0))
    K_ = serpent.put('core', serpent.boxes('core', [('w', (0, 0, 0), (1, 1, 1), None), ('p', (0, 0, 0), (1.5, .2, 1.5), None), ('p', (0, 0, 0), (.2, 1.5, 1.5), None)], dict(w=Wd.m('co_w', 'ffffff', 28), p=Wd.m('co_p', 'ff2f6e', 28))), False)

    def draw(f):
        d = base(70 + f * 1.3)
        loc, at = Vector(d['cam'][0]), Vector(d['cam'][1])
        t = (at - loc).normalized()
        r = t.cross(Vector((0, 0, 1))).normalized()
        u = r.cross(t)
        k = smooth(f / 38)
        p = loc + t * (2.3 + .6 * k) + r * .6 * math.sin(f / 9) + u * (-.45 + .2 * math.cos(f / 7))
        h = math.degrees(math.atan2(t.x, t.y))
        P.act(dict(clip=('run', 8), aims=B.arm(B.RA, (-.25, -.9, .35), (-.05, -.98, .2)) + B.arm(B.LA, (.7, .5, .1), (.5, .8, .1)) + B.LEGS, turn={'Spine': (10, 0, 0), 'Head': (-30, 0, 0)}), tuple(p), h, face='shout', pitch=64, roll=14 * math.sin(f / 8))
        Ba.at(p + t * 1.25 + r * -.28 + u * .05, t, 1.4, spin=f * .4)
        z = 1.3
        c = loc + t * (120 * (1 - k) ** 1.4 + 7.5)
        K_.matrix_world = Matrix.Translation(c) @ Matrix.Rotation(f * .2, 4, 'Y') @ Matrix.Rotation(f * .13, 4, 'X') @ Matrix.Scale(z, 4)
        lk = dict(d.get('look', {}))
        lk.update(held=1, aim=tuple(c), rays=.2 + .4 * k, raycol='ffd0e0', white=max(0, 1 - f / 4))
        d['look'], d['focus'] = lk, 4
        return d
    return draw, sets


@shot(22, 'maw')
def core():
    """Contact."""
    P, Ba = Pepe('shout'), Baton()
    G.lights((240, 30), (60, 30), (150, 0))
    K_ = serpent.put('core', serpent.boxes('core', [('w', (0, 0, 0), (1, 1, 1), None), ('p', (0, 0, 0), (1.35, .3, 1.35), None), ('p', (0, 0, 0), (.3, 1.35, 1.35), None)], dict(w=Wd.m('co_w', 'ffffff', 28), p=Wd.m('co_p', 'ff2f6e', 28))), False)
    Bu = Wd.Burst(110, GC + DIGI[:3], seed=9, size=(.015, .11), floor=None, up=1.5, grav=0)

    def draw(f):
        b = f - 8
        k = min(1, f / 8)
        x = -2.9 + 1.35 * k
        P.act(dict(clip=('run', 8), aims=B.arm(B.RA, (-.15, -.95, .25), (-.0, -.98, .15)) + B.arm(B.LA, (.6, .7, .1), (.4, .9, .0)) + B.LEGS, turn={'Spine': (20, 0, 14), 'Head': (-16, 0, 0)}), (x, 0, 0), 90, face='shout', pitch=24)
        hd = Ba.hold(P, (.97, 0, .12), k=1.3)
        K_.matrix_world = Matrix.Translation((.55 + .015 * max(0, b), 0, 1.35)) @ Matrix.Rotation(.3 + f * .05, 4, 'Y') @ Matrix.Rotation(.4, 4, 'X') @ Matrix.Scale(1.1 * (1 + .03 * max(0, b) * (f % 2)), 4)
        Bu.go((-.1, -.1, 1.35), b, v=9, drag=1.2)
        e = f / 21
        return dict(cam=(Vector((-.75 + .2 * e, -3.1 + .5 * e, 1.1)) + shake(f, .07 * (b >= 0)), (-.6 + .15 * e, 0, 1.35), 24, -8 + 12 * e), look=dict(invert=1.0 if b in (0, 1, 4) else 0, duo=('12051a', 'e8ffe8', 'ff2f6e') if b in (2, 3, 5, 6, 7) else None, rays=.7 if b >= 0 else .2, raycol='ffffff', aim=(-.1, 0, 1.35), white=smooth((f - 16) / 5)), focus=3)
    return draw, []


@shot(67, 'hope')
def burst():
    """Green light in every seam - and the whole beast lets go at once: ten thousand pieces of other people's games, raining home."""
    O = hall()
    P, Ba = Pepe('shout'), Baton()
    S = Serpent(R=4.2, n=60, seed=3)
    way = lambda s: Vector((24 * math.sin(s / 24), -30 + .62 * s, 27 + 8 * math.sin(s / 15)))
    G.lights((205, 48), (25, 34), (120, 10))
    HIT = 16
    g = random.Random(5)
    D_ = [(Vector((g.gauss(0, 1), g.gauss(0, 1), g.gauss(.5, 1))).normalized() * g.uniform(.25, 1.3), g.uniform(-.25, .25)) for _ in range(900)]
    Bu = [Wd.Burst(260, RAIN, seed=40 + i, size=(.3, 1.9), name=f'rn{i}', floor=None, up=1.3, grav=3) for i in range(4)]
    for m_, c in (('gl_s', '3dff7a'),):
        pass

    def draw(f):
        b = f - HIT
        S.go(way, 92, f, jaw=.95, look=(10, -60, 60), shake=3)
        if b >= 0:
            t = b / 24
            for i, o in enumerate(S.objs):
                d, sp = D_[i % 900]
                p = o.matrix_world.translation.copy()
                q = p + d * 26 * (1 - math.exp(-1.5 * t)) - Vector((0, 0, 2.2 * t * t))
                z = max(.01, 1 - t / .8)
                o.matrix_world = Matrix.Translation(q) @ Matrix.Rotation(sp * b, 4, 'XYZ'[i % 3]) @ Matrix.Translation(-p) @ o.matrix_world @ Matrix.Scale(z, 4)
        for i, bu in enumerate(Bu):
            bu.go(way(90 - 20 * i), f - HIT - 2 * i, v=30, drag=1.0)
        pz = Vector((3.4 - 1.5 * f / 66, -67.2 + 1.6 * f / 66, 21.0 + 2.9 * f / 66 - .9 * smooth(b / 50)))
        s = math.sin(f * .5)
        P.act(dict(clip=('run', 8), aims=air(0), turn={'Spine': (-8, 0, 0), 'Head': (-16, 0, 0)}), tuple(pz) if b > 2 else (0, 0, -90), 190, face='smile', pitch=-10, roll=12 * s)
        Ba.hold(P, (-.1, 0, 1), k=1.35)
        e = f / 66
        k = .5 * math.exp(-max(0, b) / 8) if b >= 0 else .10 * (f / HIT)
        ctr = way(70)
        return dict(cam=(Vector((3 - 4 * e, -74 + 4 * e, 19 + 5 * e)) + shake(f, k), (ctr.x * .45, 0, 28), 17, 8 - 14 * e), look=dict(blackout=(60 + 200 * smooth(b / 30), 400, .25), invert=1.0 if b in (0, 1) else 0, duo=('0a1a2a', 'e8ffe8', '3dff7a') if b in (2, 3, 4) else None, rays=(.25 + .35 * f / HIT) if b < 0 else .6 * math.exp(-b / 14), raycol='b8ffb0', aim=tuple(way(80)), white=max(0, 1 - f / 5) * .9), focus=20)
    return draw, O


@shot(45, 'mall')
def refill():
    """Down through the falling colours: shop after shop, the lamps come back."""
    O = hall()
    G.lights((200, 40), (20, 30), (110, 5))
    Bu = [Wd.Burst(150, RAIN, seed=60 + i, size=(.08, .6), name=f'rf{i}', floor=None, up=1, grav=2.0, spread=1.4) for i in range(3)]

    def draw(f):
        e = f / 44
        u = smooth(e)
        for i, b in enumerate(Bu):
            b.go(((-8, 9, 0)[i], (-50, -34, -14)[i], (26, 20, 24)[i]), f + 18, v=20, drag=.9)
        return dict(cam=((9 - 11 * u, -78 + 30 * u, 30 - 23 * u), (-2 + 2 * u, -20 + 14 * u, 13 - 5 * u), 17, -12 + 14 * u), look=dict(blackout=(4 + 190 * e ** 1.2, 400, .08), chroma=.002, zoom=.012), focus=12)
    return draw, O


@shot(100, 'mall')
def party():
    """Everybody dances."""
    O = hall()
    P, Ba = Pepe('smile'), Baton()
    PL = [(-1.5, YP - 1.5), (1.55, YP - 1.4), (-2.9, YP - 2.3), (3.0, YP - 2.5), (-.7, YP - 3.3), (1.2, YP - 3.9)]
    L = heroes(PL, 0, pick=[0, 2, 3, 1, 4, 6])
    for g_, s in L:
        if s['uid'] in ('soldier', 'samurai', 'baton'):
            s['clip'], s['fps'] = 'ualDance_Loop', 26
        elif s['uid'] == 'ae_Knight':
            s['clip'] = 'Cheer'
        elif s['uid'] == AR + 'redhood':
            s['clip'] = 'wave'
    T, Gg = Meme('troll', 11), Meme('giga', 12, 1.1, far=True)
    dm = crowd([dict(uid='ae_Big_Demon', h=6.2, clip='Wave', at=(-1.0, YP - 9.5, 0), to=4, smooth=2)])
    G.lights((28, 40), (195, 30), (300, 8))
    Cu = [Wd.Burst(120, RAIN, seed=8 + i, size=(.05, .28), name=f'cf{i}', grav=.6, up=1, floor=0) for i in range(2)]

    def draw(f):
        q = f // 2 * 2
        step_crowd(L, f)
        step_crowd(dm, f)
        T.act('win', q * 1.1, (4.0, YP - 1.0, 0), 350)
        Gg.act('win', q * 1.1 + 30, (-4.0, YP - .9, 0), 8)
        b = math.sin(2 * math.pi * f / 22.14)
        s = 1 if int(f / 22.14) % 2 else -1
        P.act(dict(clip=('ready', 6), aims=B.arm(B.RA, (-.45, -.2, .55 + .35 * b), (-.2, -.3, .9)) + B.arm(B.LA, (.55, -.35, .1 - .4 * b), (.2, -.75, .55)) + poses.WIDE, hips=(.10 * b, 0, -.06 - .05 * abs(b)), turn={'Spine': (4, 7 * b, 14 * b), 'Head': (-6, -8 * b, -12 * b)}), (0, YP, 0), 0, face='smile' if f % 44 < 32 else 'shout')
        Ba.hold(P, (-.3 * b, 0, 1))
        for i, c in enumerate(Cu):
            c.go((-3 + 6 * i, YP - 2, 5.5), f + 8 - 20 * i, v=7, drag=1.2)
        e = f / 99
        a = math.radians(24 - 44 * e)
        return dict(cam=((math.sin(a) * 5.2, YP + math.cos(a) * 4.6, .7 + .5 * e), (-.1, YP - 1.9, 1.85), 20, -5 + 8 * e), look=dict(rays=.05), focus=4)
    return draw, O


@shot(78, 'mall')
def bye():
    """The net comes for him, gently this time. He waves; they all wave."""
    O = hall()
    P, Ba = Pepe('smile'), Baton()
    PL = [(-1.7, YP + 2.6), (1.7, YP + 2.5), (-3.0, YP + 3.4), (3.0, YP + 3.6), (-.5, YP + 4.0), (1.3, YP + 4.6)]
    L = heroes(PL, 180, pick=[0, 2, 3, 1, 4, 6])
    for g_, s in L:
        if s['uid'] == AR + 'redhood':
            s['clip'] = 'wave'
        elif s['uid'] == 'ae_Knight':
            s['clip'] = 'Cheer'
    dm = crowd([dict(uid='ae_Big_Demon', h=6.2, clip='Wave', at=(.6, YP + 10, 0), to=180, smooth=2)])
    D = Wd.Portal(R=3.0, col='49e6ff', col2='ffffff', seed=3)
    G.lights((210, 42), (25, 30), (120, 8))
    Cu = Wd.Burst(80, [('49e6ff', 1), ('ffffff', 1), ('3dff7a', 1)], seed=8, size=(.03, .12), grav=-3, up=1, floor=0)

    def draw(f):
        q = f // 2 * 2
        step_crowd(L, f)
        step_crowd(dm, f)
        t = max(0, f - 34)
        z = .9 * smooth(t / 16) + .0052 * max(0, t - 14) ** 2.35
        wv = math.sin(q * .62)
        P.act(B.pz('idle', 10 + q * .5, [('RightArm', (-.70, -.15, .55)), ('RightForeArm', (-.25 + .5 * wv, -.10, .9)), ('LeftArm', (.45, -.1, -.85)), ('LeftForeArm', (.25, -.35, -.85))] + ([('LeftUpLeg', (.16, -.1, -.98)), ('RightUpLeg', (-.14, -.3, -.95)), ('RightLeg', (-.03, .5, -.85))] if t > 4 else []), (-4, 6 * wv, 0), (0, 0, 0)), (0, YP, z), 196 + 150 * smooth((f - 8) / 12) * (1 - smooth((f - 24) / 10)), face='smile')
        sling(Ba, P)
        D.o if 0 else None
        D.go((0, YP + .4, 11.5), 180, smooth((f - 24) / 14), f)
        Cu.go((0, YP, .2), f - 26, v=4, drag=.5)
        e = f / 77
        return dict(cam=((1.0 - .8 * e, YP - 4.6 - .6 * e, .75), (0, YP + 1, 1.5 + .62 * z), 22 - 3 * e, 4 - 5 * e), look=dict(rays=.10 + .2 * smooth((f - 30) / 20), raycol='bff4ff', aim=(0, YP, 9), white=smooth((f - 68) / 9)), focus=4)
    return draw, O


@shot(160, 'mall')
def homepic():
    """Him alone, for the monitor at the end: back in his own game, the baton on his shoulder. He looks round, sees us, waves. Only his cut-out is used (home.py)."""
    P, Ba, C = Pepe('smile'), Baton(), Chick(.30)
    G.lights((205, 40), (30, 34), (110, 12))

    def draw(f):
        q = f // 2 * 2
        b = math.sin(2 * math.pi * f / 44.29)
        w = smooth((q - 34) / 8) * (1 - smooth((q - 66) / 8))                          # the baton goes up once
        u = smooth((q - 92) / 6) * (1 - smooth((q - 128) / 8))                         # and he waves at us, beside his face, never over it
        side = smooth((q - 4) / 6) - 2 * smooth((q - 16) / 6) + smooth((q - 28) / 6)
        P.act(dict(clip=('ready', 6), aims=B.arm(B.RA, (-.50, -.25, -.55 + 1.25 * w), (-.10 - .1 * w, -.55 * (1 - w), .72 + .2 * w)) + B.arm(B.LA, (.55, -.20 - .2 * u, -.70 + .85 * u), (.18 + (.22 + .22 * math.sin(q * .55)) * u, -.45 + .2 * u, -.45 + 1.4 * u)) + poses.WIDE, hips=(.03 * b, 0, -.02 - .02 * abs(b)), turn={'Spine': (0, 3 * b, 0), 'Head': (-4, 4 * b, 26 * side)}), (0, 0, 0), 180, face='smile_o' if q < 28 else 'shout' if q < 72 else 'happy')
        Ba.hold(P, (-.35 * (1 - w) - .1, .45 * (1 - w), .8))
        C.ride(P, f, 0, .05 * abs(math.sin(f * .3)) * (w + u))
        return dict(cam=((0, -6.2, 1.15), (0, 0, .98), 40, 0), matte=True, look=dict(), focus=0)
    return draw, []
