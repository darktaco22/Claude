# Meme Race, the runs between the doors and War City on the motion layer, read by film.py after desert.py. Rules as in arcadia.py: everything on ones, effects start at contacts, no smear on a whole picture.
E_ = Mo.ease


def local(a, x, y, z):
    """A point in his own space (he looks along -y, his left is +x), for reaches."""
    return lambda f: a.world(f) @ Vector((x(f) if callable(x) else x, y(f) if callable(y) else y, z(f) if callable(z) else z))


def pulse(f, t, n):
    """0 before t, up at t, gone after n frames."""
    return math.exp(-(f - t) / n * 2.5) if f >= t else 0.0


class Jet:
    """Fire that keeps streaming out of one end: cubes born at the tip, thrown along d, shrinking on the way."""

    def __init__(s, cols, n=90, seed=3, size=(.08, .22), name='jet'):
        g = random.Random(seed)
        M = {c: Wd.m('b_' + c, c, 27) for c in cols}
        me = {c: Wd.boxes(f'{name}_{c}', [(c, (0, 0, 0), (1, 1, 1), None)], M) for c in cols}
        s.L = [(Wd.put(f'{name}{i}', me[cols[0 if i % 3 else 1 + i % (len(cols) - 1)]], False), g.random(), g.uniform(0, 6.283), g.uniform(.1, 1) ** .5, g.uniform(*size), g.uniform(.10, .16)) for i in range(n)]

    def go(s, p, d, f, k=1.0, L=2.2, R=.38):
        q = Vector(d).normalized().to_track_quat('Y', 'Z')
        for o, u0, a, r, z, sp in s.L:
            u = (u0 + f * sp) % 1
            o.hide_render = k < .03 or u > .2 + .8 * k
            v = Vector((math.cos(a + u * 3) * r * R * u ** .8, L * k * u, math.sin(a + u * 3) * r * R * u ** .8))
            o.matrix_world = Matrix.Translation(Vector(p) + q @ v) @ Matrix.Rotation(a + f * .5, 4, 'XYZ'[int(a * 7) % 3]) @ Matrix.Scale(z * (1 - u) ** .7 * (.5 + .5 * k), 4)


@shot(84, 'coast')
def race2():
    """Last on the coast road, the gate in sight. He stands on the truck's bed like a surfer, one hand on the roof, and points the baton out behind: it goes off like a rocket,
    the nose comes up, and they fly past both of the others and through the gate."""
    O, g = Wd.coast()
    T = Truck()
    P, Ba, Li, C = Pepe('shout', grip=True), Baton(), Lights(3), Chick(.30)
    ex = []
    GY, ON, N = 84, 26, 84
    for i, (u, hh, x, y, to) in enumerate((('o/mr_riviera-villa-1', 11, -42, 62, 110), ('o/mr_porto-campanile', 17, -47, 84, 90), ('o/mr_riviera-villa-2', 10, -43, 104, 100), ('o/mr_imagine', 2.1, 2.1, 0, 0), ('o/mr_turbo-race-gantry', 8.6, 0, GY, 0), ('o/mr_cartoon', 1.9, 0, 0, 0))):
        q_ = Gu.Guest(u, h=hh, idm=22, smooth=2)
        q_.place((x, y, -1 if i < 3 else 0), to)
        ex.append(q_)
    G.lights((228, 42), (40, 24), (140, 10))
    Jt = Jet(['3dff7a', 'ffffff', 'b8ffb0', 'ffe27a'])
    Cf = [Wd.Burst(120, [('ffffff', 1), ('ff4a4a', 1), ('ffe27a', 1), ('37e0ff', 1), ('3dff7a', 1)], seed=50 + i, size=(.06, .24), floor=None, name=f'cf{i}', up=1.3, grav=3) for i in range(2)]

    def truck(f):
        b = max(0, f - ON)
        sw = 1.5 * smooth((f - ON - 4) / 22) * (1 - smooth((f - 56) / 18))      # out to the left of the two in front, and back in
        x = -1.2 + .5 * math.sin(f / 9) - sw
        pt = 11 * E_(b / 7) * (1 - E_((b - 15) / 9)) - 2.5 * pulse(f, ON + 25, 8) + .5 * math.sin(f * .9)
        dx = (.5 / 9 * math.cos(f / 9) - 1.5 / 22 * (ON + 4 < f < ON + 26) * 1.2)
        return Vector((x, .86 * f + .0060 * b * b, .02 + .02 * math.sin(f * 1.3) + .14 * math.sin(math.pi * min(1, max(0, b / 24))))), pt, 2.0 * math.sin(f / 9) + 30 * dx * .4

    def bed(f):
        p, pt, rl = truck(f)
        return Matrix.Translation(p) @ Matrix.Rotation(math.pi, 4, 'Z') @ Matrix.Rotation(math.radians(-pt), 4, 'X') @ Matrix.Rotation(math.radians(rl), 4, 'Y') @ Matrix.Translation((0, 1.20, 1.02))
    a = Mo.Act(Mo.Rig(P), N, ground=lambda x, y: 0.0)
    a.carry = bed
    a.path, a.to = (lambda f: (0, .05)), Mo.keys((0, 205), (12, 212), (ON - 8, 262), (ON + 4, 268), (ON + 24, 250), (83, 225))
    a.lock = lambda f: 0.0 if 11 < f < ON - 4 else 1.0
    a.play(-14, Mo.clip('Sword_Idle', 1.1, loop=True))
    push = lambda f: E_((f - ON) / 5) * (1 - .55 * E_((f - ON - 18) / 16))
    a.dip = lambda f: .16 + .03 * math.sin(f * 1.3) + .20 * push(f)
    back = lambda f: E_((f - ON + 11) / 10)
    a.mods += [('Spine', lambda f: (8 + 6 * push(f) + 2 * math.sin(f * .9) * push(f), -12 * push(f), -14 * back(f))), ('Head', lambda f: (0, 0, 0))]
    a.reach += [dict(side='Left', at=lambda f: Vector((.05, -.60, 1.02)), w=lambda f: 1.0),
                dict(side='Right', at=lambda f: Vector((-.42, -.05, 1.25)).lerp(Vector((-.20, .58, .92 + .02 * math.sin(f * 2.1) * push(f))), back(f)), w=lambda f: 1.0)]
    a.look = dict(at=lambda f: Vector((-.5, -7, 1.3)).lerp(Vector((-.9, 3.5, 1.0)), E_((f - 8) / 9) * (1 - E_((f - ON - 7) / 9))), w=lambda f: .9)
    a.sq = Mo.keys((0, 1), (ON - 6, 1), (ON - 1, .93), (ON + 4, 1.05), (ON + 14, 1))
    a.bake()
    print(a.report('race2 pepe'), flush=True)

    def draw(f):
        b = max(0, f - ON)
        p, pt, rl = truck(f)
        T.place(p, 0, -pt, rl)
        M = bed(f)
        k1, k2 = smooth((truck(f)[0].y - (.86 * f + 7.2)) / 3 + 1), 0
        ex[3].place((2.3 + .25 * math.sin(f / 7), .84 * f + 7.2, .02 + .02 * math.sin(f * 1.1)), 4 * math.cos(f / 7), math.sin(f * .9), 3 * math.sin(f / 7))
        ex[5].place((2.2 - .3 * math.sin(f / 8), .83 * f + 16.5, .02 + .02 * math.sin(f * 1.3)), -4 * math.cos(f / 8), math.sin(f * .8), 3 * math.sin(f / 8))
        Mo.grip(P, 'Right', 1.0), Mo.grip(P, 'Left', .7)
        a.show(f, 'grit' if f < ON else 'shout' if f < 70 else 'happy')
        s = back(f)
        d = (M.to_3x3() @ Vector((-.15 * (1 - s) - .05, .96 * s - .15 * (1 - s), 1 - .92 * s))).normalized()
        hd = a.hand('Right', f)
        Ba.at(hd + d * .18, d)
        Li.go(a.joint('Hips', f) - Vector((0, 0, .62)), f, 3)
        perch(C, a, f, 0, .05 * abs(math.sin(f * 1.1)) * push(f))
        tip = hd + d * 1.0
        Jt.go(tip - d * .1, d + Vector((0, -.25, .04)), f, E_((f - ON) / 3) * (1 + .5 * pulse(f, ON, 8)) * (1 - E_((f - 74) / 6)))
        for i, o in enumerate(Cf):
            o.go(((-4, 4)[i], GY, 5), f - 68, v=13, bias=(0, 10, 2), drag=1.0)
        e = f / 83
        bo = E_(b / 8) * (1 - .6 * E_((b - 20) / 20))
        cx = Mo_race[0](f)
        cm = Vector((p.x + cx, p.y + Mo_race[1](f), Mo_race[2](f)))
        return dict(cam=(cm + shake(f, .010 + .05 * pulse(f, ON, 9)), (p.x * .55, p.y + Mo_race[3](f), 1.95 + .9 * smooth((f - 44) / 30)), 21 - 5 * bo, 7 - 13 * e), look=dict(white=.9 * smooth((f - 78) / 5)), focus=5)
    return draw, O


Mo_race = (Mo.keys((0, 4.3), (20, 3.7), (30, 2.6), (46, -.4), (83, -1.9)), Mo.keys((0, -3.3), (20, -3.5), (28, -4.0), (36, -5.9), (56, -5.2), (83, -4.6)), Mo.keys((0, 1.9), (26, 1.75), (36, 1.5), (83, 2.3)), Mo.keys((0, 2.0), (24, 1.5), (40, 5), (83, 7)))


# ================================================================================================ between the doors: out of one, across the hall, into the next
def sprint(name, n, kind, nl, cols, chick_, baton_, play):
    def build():
        O = hall()
        P, Li = Pepe('grit', grip=True), Lights(nl)
        Ba = Baton() if baton_ else None
        C = Chick(.30) if chick_ else None
        Y0 = 6.0 if kind != 'over' else 2.0
        V, ON, J0 = .205, 7, n - 12
        D0, D1 = Wd.Portal(R=1.7, col=cols[0], seed=3), Wd.Portal(R=2.0, col=cols[1], seed=5)
        G.lights({'front': (24, 14), 'side': (325, 24)}.get(kind, (215, 42)), (20, 30), (110, 8))
        Y = Mo.onward((-10, Y0 - 10 * V), (0, Y0), (n, Y0 + n * V))
        X = Mo.keys((0, 0), (n * .5, play.get('dodge', 0)), (n, 0))
        a = Mo.Act(Mo.Rig(P), n)
        a.path, a.to = (lambda f: (X(f), Y(f))), lambda f: math.degrees(math.atan2(X(f + 2) - X(f - 2), 4 * V))
        A1, A2 = Mo.arc(-9, ON, .85), Mo.arc(J0, J0 + 22, 1.25)
        HOP = play.get('hop')                                        # something to jump over on the way
        A3 = Mo.arc(HOP - 6, HOP + 6, .62) if HOP else (lambda f: 0.0)
        a.air = lambda f: max(0, A1(f)) + A2(f) + A3(f)
        fly = lambda f: max(0, 1 - E_((f - ON + 5) / 8)) + E_((f - J0 + 2) / 7) + (E_((f - HOP + 8) / 7) * (1 - E_((f - HOP - 1) / 8)) if HOP else 0)
        a.feet = lambda f: 0.0 if f < ON - 1 or f > J0 or (HOP and HOP - 6 < f < HOP + 5) else 1.0
        run_ = a.gait('Sprint_Loop')
        jump = lambda f, s: Mo.sample('Sprint_Loop', .21 + .05 * (f - s) / 14, True)
        a.play(-14, jump)
        a.play(ON - 2, run_, 4)
        if HOP:
            a.play(HOP - 7, jump, 3), a.play(HOP + 5, run_, 4)
        a.play(J0 - 1, jump, 3)
        a.dip = lambda f: .20 * max(0, 1 - abs(f - ON - 2) / 4) + .18 * max(0, 1 - abs(f - J0 + 2) / 3) + (.15 * max(0, 1 - abs(f - HOP - 8) / 4) if HOP else 0)
        a.sq = Mo.keys((0, 1.03), (ON, 1.0), (ON + 2, .91), (ON + 6, 1.02), (J0 - 3, .95), (J0 + 3, 1.07), (n, 1.03))
        a.mods += [('Spine', lambda f: (15, 0, 0)), ('Head', lambda f: (-8, 0, 0)), ('RightUpLeg', lambda f: (-34 * min(1, fly(f)), 0, 0)), ('LeftUpLeg', lambda f: (20 * min(1, fly(f)), 0, 0))]
        a.reach += [dict(side='Left', at=local(a, .66, -.34, 1.16), w=lambda f: .9 * min(1, fly(f))), dict(side='Right', at=local(a, -.60, -.34, 1.16), w=lambda f: .9 * min(1, fly(f)))]
        Tk = Tricks(a, [(0 if False else J0 + 1, J0 + 21, play.get('last', 'leap'))] + ([(HOP - 6, HOP + 6, play.get('trick', 'front'))] if HOP else []), arms=False)
        air0 = a.air
        a.air = lambda f: air0(f) + Tk.up(f)
        a.bake()
        print(a.report(name + ' pepe'), flush=True)
        W = []                                                       # people of the hall: they walk, they turn to look
        for i, (uid, h_, x, y0, to, v) in enumerate(play['folk']):
            c = Mo.Act(Mo.Rig(actor(uid, h_, 9 + i)), n, seed=i)
            sy = math.cos(math.radians(to))
            c.path, c.to = (lambda f, x=x, y0=y0, v=v, sy=sy: (x, Y0 + y0 + sy * v * f)), (lambda f, to=to: to)
            c.play(-14, c.gait('Walk_Loop', .3 * i) if v else Mo.clip('Idle_Loop', 1, t0=.5 * i, loop=True))
            c.look = dict(at=lambda f: Vector((X(f), Y(f), 1.1)), w=lambda f: .8)
            if not v:                                                # the ones who stand cheer him on
                c.reach.append(dict(side='Right', at=(lambda c, H: (lambda f: c.world(f) @ Vector((-(.42 + .16 * math.sin(f * .7)) * H, -.2 * H, 1.95 * H))))(c, c.R.hipz), w=lambda f: E_((f - 4) / 8)))
            c.bake()
            W.append(c)
        bx = None
        if HOP:                                                      # a cart of parcels right in his way
            yb = Y(HOP)
            g = random.Random(4)
            M_ = dict(a=Wd.m('pc_a', 'ffb04a', 22, grain=True), b=Wd.m('pc_b', '37c0e0', 22, grain=True), w=Wd.m('pc_w', 'fff2d8', 22), k=Wd.m('pc_k', '2a2050', 22))
            bx = Wd.put('cart', Wd.boxes('cart', [('k', (0, 0, .16), (1.5, .62, .08), None), ('a', (-.38, 0, .36), (.5, .46, .34), None), ('b', (.22, .02, .34), (.52, .44, .30), None), ('w', (-.38, 0, .54), (.52, .12, .02), None), ('w', (.22, .02, .50), (.12, .46, .02), None)] + [('k', (x, y, .08), (.14, .10, .16), None) for x in (-.6, .6) for y in (-.22, .22)], M_))
            bx.matrix_world = Matrix.Translation((0, yb, 0))
            print(name, 'cart', round(yb, 2), flush=True)
        St = Puffs(a, cols=[('fff2d8', 0), ('9a8ad8', 1)], n=6, size=(.02, .06), big=(ON,), name='ds', v=1.4)

        def draw(f):
            e = f / (n - 1)
            Mo.grip(P, 'Left', .5), Mo.grip(P, 'Right', .5)
            a.show(f, 'shout' if f < ON else 'grit' if f < J0 - 2 else 'shout')
            for c in W:
                c.show(f)
            if Ba:
                sling(Ba, P)
            if C:
                birdie(C, a, Tk, f, .04 * abs(math.sin(f * .6)))
            hp = a.joint('Hips', f)
            Li.go(hp - Vector((0, 0, .62)), f, nl)
            St.go(f)
            D0.go((0, Y0 - .6, 1.5), 0, 1 - smooth((f - 9) / 10), f)
            D1.go((0, Y0 + V * n + .9, 1.95), 180, smooth((f - 8) / 12), f)
            yf, hop_ = Y(f), E_((f - J0) / 11)
            z = a.air(f)
            if kind == 'side':                                     # beside him, the shops streak past; then round to see him go
                cam = (Vector((-3.7 + .9 * e, yf + .9 - 2.9 * smooth(e), 1.0 + .2 * e)) + shake(f, .008), (.2 * (1 - e), yf + .5 + .9 * e, 1.15 + .35 * z), 23, 5 - 8 * e)
            elif kind == 'over':                                   # from above, turning
                cam = (Vector((1.3 - 2.2 * e, yf - 2.6 + .4 * e, 5.4 - 2.9 * e)) + shake(f, .008), (0, yf + 1.3, .8 + .4 * z), 21, -14 + 25 * e)
            else:                                                  # low in front of him, and he goes over us
                yc = yf + 3.5 - .4 * e
                lim = Y0 + V * n - 1.3
                yc = min(yc, lim - .6 * math.exp(-max(0, yc - lim + .6) / .6)) if yc > lim - .6 else yc
                cam = (Vector((1.1 - 1.5 * e, yc, .55)) + shake(f, .010), (X(f) * .5, min(yf, yc - 1.5), 1.25 + .7 * hop_), 21, 7 - 12 * e)
            return dict(cam=cam, look=dict(white=.8 * smooth((f - n + 5) / 4)), focus=4)
        return draw, O
    build.__name__ = name
    shot(n, 'mall')(build)


sprint('dash1', 44, 'side', 2, ('3dffa0', 'ffc83a'), False, True, dict(folk=[(AR + 'merchant', 1.6, 3.3, 7.0, 180, .028), (AR + 'fox', 1.2, 2.5, 4.2, 250, 0), ('soldier', 1.85, 3.4, 10.5, 180, .034)], hop=22, trick='front'))
sprint('dash2', 44, 'front', 4, ('37e0ff', 'ff8a3a'), True, True, dict(folk=[('samurai', 1.95, -2.9, 2.2, 0, .034), (AR + 'bunny', 1.2, 2.3, 1.0, 300, 0), ('baton', 1.55, 3.2, -1.5, 0, .034), (AR + 'merchant', 1.6, -3.3, -2.5, 20, 0)], dodge=.25, last='twist'))
sprint('dash3', 44, 'over', 6, ('ff6ac0', 'ff3a24'), True, True, dict(folk=[(AR + 'redhood', 1.3, -2.4, 3.5, 90, 0), ('cowboy', 1.6, 2.9, 7.5, 180, .022), (AR + 'bunny', 1.2, -2.6, 8.2, 120, 0)], hop=20, dodge=0, trick='wheel', last='spin'))


# ================================================================================================ War City
def squad(n, sp, clip_, V, h=1.85):
    L = []
    for i, (x, y, ph) in enumerate(sp):
        c = Mo.Act(Mo.Rig(actor('soldier', h, 6 + i)), n, seed=i)
        L.append(c)
        c.path, c.to = (lambda f, x=x, y=y, i=i: (x + .16 * math.sin(f * .11 + 2 * i), y - V * f - .25 * math.sin(f * .06 + i))), lambda f, i=i: 180 + 9 * math.sin(f * .11 + 2 * i + 1.5)
        c.play(-14, c.gait(clip_, ph))
    return L


class Gun:
    """A soldier's rifle, really in his hands: at the shoulder (aim), across the chest at the run (carry), or pumped over his head (joy). Make it before c.bake()."""
    AIM, CARRY = ((.02, -1, -.02), (0, 0, 1)), ((.60, -.26, .70), (-.70, -.25, .55))

    def __init__(s, c, aim, joy=lambda f: 0.0, kick=lambda f: 0.0):
        s.c, s.P = c, {}
        g = c.R.who
        o = next(o for o in g.meshes if 'rifle' in o.name)
        bpy.context.view_layer.update()
        s.k = o.matrix_world.to_scale().x
        s.L = [o] + [q for q in bpy.data.objects if q.name.startswith('ink_' + o.name)]
        for q in s.L:
            q.parent = None
        c.curl = dict(Right=52, Left=46)

        def pose(f, J):
            if f in s.P:
                return
            W = c.world(f).to_3x3()
            j, a = joy(f), aim(f) * (1 - joy(f))
            d = (Vector(s.CARRY[0]).lerp(Vector(s.AIM[0]), a).lerp(Vector((-.16, -.10, 1)), j)).normalized()
            u = Vector(s.CARRY[1]).lerp(Vector(s.AIM[1]), a)
            d, u = (W @ d).normalized(), W @ u
            u = (u - d * u.dot(d)).normalized()
            sh, ch = J('RightArm'), (J('LeftArm') + J('RightArm')) / 2
            A_ = sh + W @ Vector((.05, -.10, .03)) * s.k + d * (.40 - .05 * kick(f)) * s.k
            C_ = ch + W @ Vector((0, -.33, -.20 + .02 * math.sin(f * .6))) * s.k
            T_ = sh + W @ Vector((-.16, -.14, .56 + .09 * math.sin(f * .55))) * s.k + d * .05 * s.k + u * .10 * s.k
            s.P[f] = (C_.lerp(A_, a).lerp(T_, j), d, u)
        s.pose = pose
        grip = lambda f: s.P[f][0] - s.P[f][1] * .05 * s.k - s.P[f][2] * .09 * s.k
        guard = lambda f: s.P[f][0] + s.P[f][1] * .16 * s.k - s.P[f][2] * .05 * s.k
        c.reach += [dict(side='Right', at=grip, body=pose, w=lambda f: 1.0), dict(side='Left', at=guard, body=pose, w=lambda f: 1 - joy(f))]
        c.mods.append(('Spine1', lambda f: (0, 0, -20 * aim(f) * (1 - joy(f)))))     # left shoulder ahead, or that hand does not get to the fore-end

    def muzzle(s, f):
        o, d, u = s.P[f]
        return o + d * .67 * s.k + u * .04 * s.k, d

    def show(s, f):
        o, d, u = s.P[f]
        y = -d
        M = Matrix((y.cross(u), y, u)).transposed().to_4x4()
        for q in s.L:
            q.matrix_world = Matrix.Translation(o) @ M @ Matrix.Scale(s.k, 4)


class Flash:
    """Fire at the muzzles: a short star and a tracer, each rifle in its own beat."""

    def __init__(s, n):
        M = dict(a=Wd.m('mz_a', 'fff0b0', 27), b=Wd.m('mz_b', 'ff9a2e', 27))
        B = [('a', (0, .17, 0), (.09, .36, .09), None, .1)]
        for i in range(6):                                           # six short tongues round one long one
            R = serpent.ry(i * math.pi / 3) @ Matrix.Rotation(math.radians(58 if i % 2 else 48), 3, 'X')
            B.append(('b', tuple(R @ Vector((0, .11, 0))), (.07, .22 if i % 2 else .17, .07), R, .1))
        me = serpent.boxes('muzzle', B, M)
        ms = serpent.boxes('tracr', [('a', (0, 0, 0), (.025, 1.3, .025), None)], M)
        s.L = [(serpent.put(f'mz{i}', me, False), serpent.put(f'tr{i}', ms, False)) for i in range(n)]
        Wd.FIRE_ += [(o, .34) for o, t in s.L]

    def go(s, L, f, on):
        for i, (c, (o, t)) in enumerate(zip(L, s.L)):
            k = (f + 3 * i) % (5 + i % 2)
            go = on(i)
            p, d = c.gun.muzzle(f)
            o.hide_render, t.hide_render = not (go and k < 2), not (go and k < 4)
            o.matrix_world = Matrix.Translation(p) @ d.to_track_quat('Y', 'Z').to_matrix().to_4x4() @ Matrix.Rotation(f * 1.7, 4, 'Y') @ Matrix.Scale(1 - .3 * k, 4)
            t.matrix_world = Matrix.Translation(p + d * (1.5 + 4.5 * k)) @ d.to_track_quat('Y', 'Z').to_matrix().to_4x4()


def kickback(i):
    """The jolt of each shot, in step with Flash."""
    return lambda f: max(0, 1 - ((f + 3 * i) % (5 + i % 2)) / 2.5)


@shot(56, 'front')
def army1():
    """The street is on fire, the squad runs for the wall, tracers over their heads, and he runs with them, one hand on his hat when it bangs close by."""
    O, g = Wd.ruins()
    P, Ba, Li, C = Pepe('grit', grip=True), Baton(), Lights(4), Chick(.30)
    N, V = 56, .150
    L = squad(N, [(-2.7, 2.1, 0), (2.0, 2.3, .4), (-3.0, 4.6, .8), (2.9, 5.6, .2)], 'Jog_Fwd_Loop', V)
    BANG = (8, 20, 33, 44)
    for i, c in enumerate(L):
        c.mods.append(('Spine', lambda f, i=i: (12 + 10 * max(pulse(f - 1 - i, t, 14) * E_((f - 1 - i - t) / 3) for t in BANG), 0, 0)))
        c.fire = lambda f, i=i: (f + 11 * i) % 30 < 17
        c.gun = Gun(c, aim=lambda f, i=i: E_(((f + 11 * i) % 30 + 3) / 5) * (1 - E_(((f + 11 * i) % 30 - 16) / 5)) + E_(((f + 11 * i) % 30 - 25) / 7), kick=lambda f, c=c, i=i: kickback(i)(f) * c.fire(f))
        c.bake()
        print(c.report(f'army1 soldier {i}'), flush=True)
    Fl = Flash(4)
    a = Mo.Act(Mo.Rig(P), N)
    a.path, a.to = (lambda f: (.1 + .12 * math.sin(f / 9), 2.6 - V * f)), lambda f: 180
    a.play(-14, a.gait('Sprint_Loop'))
    duck = lambda f: E_((f - 33) / 5) * (1 - E_((f - 47) / 8))
    a.dip = lambda f: .22 * duck(f)
    a.mods += [('Spine', lambda f: (16 + 12 * duck(f), 0, 0)), ('Head', lambda f: (-10 + 8 * duck(f), 0, 0))]
    a.reach += [dict(side='Left', at=lambda f: a.world(f) @ Vector((.30, -.40, 1.26 - .12 * duck(f))), w=duck), dict(side='Right', at=local(a, -.44, lambda f: -.12 + .10 * math.sin(f * .55), lambda f: .86 + .04 * math.sin(f * 1.1)), w=lambda f: .85)]
    a.look = dict(at=lambda f: Vector((1.5, 2.6 - V * f - 3, 2.5)) if f > 26 else Vector((-3.5, 2.6 - V * f - 4, 2.2)), w=lambda f: .45 * E_((f - 20) / 5) * (1 - duck(f)))
    a.bake()
    print(a.report('army1 pepe'), flush=True)
    G.lights((222, 24), (25, 30), (110, 14))
    T = Wd.Tracers(30)
    E1 = [Wd.Burst(80, FIRE, seed=i, size=(.08, .40), name=f'ex{i}', up=1) for i in range(4)]
    EX = [((-5.5, 9, .5), BANG[0]), ((5.6, 5.5, .5), BANG[1]), ((-4.6, 1.5, .5), BANG[2]), ((1.5, 12, .5), BANG[3])]
    Du = Puffs(a, cols=[('8a7a70', 0), ('ffb04a', 1)], n=7, size=(.03, .08), name='du')

    def draw(f):
        Mo.grip(P, 'Right', 1.0), Mo.grip(P, 'Left', .4)
        a.show(f, 'shock' if 20 <= f < 42 else 'grit')
        for c in L:
            c.show(f), c.gun.show(f)
        Fl.go(L, f, lambda i: L[i].fire(f))
        d = (a.world(f).to_3x3() @ Vector((-.25, -.55 + .15 * math.sin(f * .55), .75))).normalized()
        Ba.at(a.hand('Right', f) + d * .18, d)
        Li.go(a.joint('Hips', f) - Vector((0, 0, .62)), f, 4)
        perch(C, a, f, 0, .05 * abs(math.sin(f * .7)))
        Du.go(f)
        yf = -V * f
        T.go([((x, 40, z), (x * .5 + dx, yf - 8, z * .55)) for x, z, dx in ((-9, 5, 2), (8, 6, -1), (-4, 7, -3), (4, 4.5, 3))] + [((11, 24, 7), (-6, yf + 2, 4)), ((-10, 30, 8), (7, yf, 5))], f, every=4, speed=4.5)
        for e_, (p, t) in zip(E1, EX):
            e_.go((p[0], p[1] - V * t, p[2]), f - t, v=15, bias=(0, 0, 6))
        e = f / 55
        k = sum(.085 * math.exp(-(f - t) / 4) for _, t in EX if f >= t)
        return dict(cam=(Vector((-.9 + 1.7 * smooth(e), -1.9 + yf, .5 + .15 * e)) + shake(f, .008 + k), (.1, 4.5 + yf, 2.35), 18, -7 + 11 * e), look={}, focus=4)
    return draw, O


@shot(104, 'front')
def army2():
    """A shell comes down on the whole squad. He plants his feet, winds up, steps into it and bats it out of the park. It goes off high over the city, and the squad cannot believe it."""
    O, g = Wd.ruins()
    P, Ba, Li, C = Pepe('grit', grip=True), Baton(), Lights(5), Chick(.30)
    N, HIT = 104, 38
    sp = [(-2.0, 2.3, 168, 'Crouch_Idle_Loop'), (1.9, 2.6, 195, 'Crouch_Idle_Loop'), (-3.3, 3.9, 175, 'Pistol_Idle_Loop'), (3.2, 4.3, 190, 'Pistol_Idle_Loop')]
    M = dict(b=Wd.m('sh_b', '2a2a3a'), r=Wd.m('sh_r', 'ff4a2a', 27), y=Wd.m('sh_y', 'ffc83a'))
    sh = serpent.put('shell', serpent.boxes('shell', [('b', (0, 0, 0), (.42, .9, .42), None), ('b', (0, 0, 0), (.42, .9, .42), serpent.ry(.785)), ('y', (0, .22, 0), (.50, .12, .50), None), ('r', (0, .58, 0), (.28, .3, .28), None), ('b', (0, -.58, 0), (.9, .3, .06), None), ('b', (0, -.58, 0), (.06, .3, .9), None)], M), False)
    Sm = [Wd.Burst(60, [('ffd76a', 1), ('ff8a2e', 1), ('ffffff', 1)], seed=31 + i, size=(.04, .20), floor=None, name=f'sm{i}', spread=.4, up=.3) for i in range(2)]
    HITB = Wd.Burst(90, [('ffffff', 1), ('ffe27a', 1), ('3dff7a', 1)], seed=5, size=(.04, .18), floor=None, name='hb', grav=3)
    rm_ = Wd.boxes('tring', [('r', (0, 0, 0), (1, 1, 1), None)], dict(r=Wd.m('tr_r', 'ff3a2a', 27)))
    Ring = [Wd.put(f'tring{i}', rm_, False) for i in range(20)]
    SKY = Wd.Burst(160, FIRE, seed=9, size=(.5, 2.2), floor=None, name='sk', grav=2, up=1)
    G.lights((200, 30), (20, 26), (110, 12))
    A, H_, Z_ = Vector((5.5, -26, 17)), Vector((-.12, -1.12, 1.10)), Vector((-9, -46, 42))
    clk = lambda f: f * .62 if f < 20 else 12.4 + (f - 20) * .30 if f < HIT - 3 else 16.9 + (f - HIT + 3) * 1.03
    TH = clk(HIT)

    def shell(f):
        t, b = clk(f), f - HIT
        return A.lerp(H_, t / TH) + Vector((0, 0, 3.0 * math.sin(math.pi * t / TH))) if b < 0 else H_.lerp(Z_, min(1, b / 20))
    # the swing in his own space: handle and direction of the baton. Wound up over the right shoulder, round through his right, contact ahead of him, finished in front of the chest, the baton out to the left (over the shoulder went through his head)
    hx, hy, hz = Mo.keys((0, -.34), (26, -.42), (31, -.44), (35, -.34), (HIT, -.06), (42, .05), (48, .08), (62, .06)), Mo.keys((0, -.12), (26, .02), (31, .05), (35, -.30), (HIT, -.50), (42, -.52), (48, -.48), (62, -.44)), Mo.keys((0, 1.02), (26, 1.10), (31, 1.10), (35, .96), (HIT, .88), (42, .74), (48, .72), (62, .74))
    dx, dy, dz = Mo.keys((0, -.25), (26, -.15), (31, -.25), (35, -.96), (HIT, -.08), (42, .92), (48, .90), (62, .88)), Mo.keys((0, .25), (26, .55), (31, .70), (35, -.05), (HIT, -.99), (42, -.22), (48, .06), (62, .02)), Mo.keys((0, .94), (26, .82), (31, .66), (35, .22), (HIT, .12), (42, .10), (48, .14), (62, .2))
    a = Mo.Act(Mo.Rig(P), N)
    step_ = Mo.keys((0, 0), (30, 0), (37, -.17), (104, -.17))
    a.path, a.to = (lambda f: (0, step_(f))), Mo.keys((0, 196), (26, 204), (31, 206), (HIT, 176), (46, 158), (62, 160), (74, 180), (82, 148), (104, 148))
    a.lock = lambda f: 1.0 if f < 30 or f > 50 else .9
    a.play(-14, Mo.clip('Sword_Idle', .9, loop=True))
    a.play(56, Mo.clip('Idle_Loop', 1, loop=True), 12)
    a.dip = lambda f: .10 + .13 * E_((f - 6) / 14) * (1 - E_((f - 33) / 5)) + .10 * pulse(f, HIT, 14) - .10 * E_((f - 54) / 10) + .012 * math.sin(f * .6) * (f < 30)
    a.mods += [('Spine', lambda f: (8 * (1 - E_((f - 54) / 10)), 0, -16 * E_((f - 4) / 16) * (1 - E_((f - 31) / 7)) + 20 * E_((f - 33) / 8) * (1 - E_((f - 54) / 12)))), ('Spine1', lambda f: (0, 0, -16 * E_((f - 4) / 16) * (1 - E_((f - 31) / 7)) + 20 * E_((f - 34) / 8) * (1 - E_((f - 54) / 12))))]
    a.sq = Mo.keys((0, 1), (24, 1), (31, .94), (36, 1.05), (41, .96), (47, 1), (104, 1))
    hw = lambda f: 1 - E_((f - 52) / 10)
    H = lambda f: a.world(f) @ Vector((hx(f), hy(f), hz(f)))
    D_ = lambda f: (a.world(f).to_3x3() @ Vector((dx(f), dy(f), dz(f)))).normalized()
    a.reach += [dict(side='Right', at=H, w=hw), dict(side='Left', at=lambda f: H(f) - D_(f) * .15, w=hw)]
    a.look = dict(at=lambda f: shell(f) if f < 60 else Vector((-9, -40, 24)).lerp(Vector((-2.2, 2.2, 1.6)), E_((f - 70) / 10)), w=lambda f: .9, up=6)
    wn = lambda f: E_((f - 84) / 8) * (1 - E_((f - 99) / 8))
    a.reach.append(dict(side='Right', at=local(a, -.42, -.36, 1.18), w=wn))
    a.free = True
    a.bake()
    print(a.report('army2 pepe'), flush=True)
    L, Fl = [], Flash(4)
    for i, (x, y, h, c_) in enumerate([(-1.75, 1.5, 168, 0), (1.75, 1.7, 195, 1), (-3.0, 3.0, 175, 2), (3.0, 3.3, 190, 3)]):
        c = Mo.Act(Mo.Rig(actor('soldier', 1.85, 6 + i)), N, seed=i)
        IN = 15 + 2 * (i % 3)                                        # they come running and firing, throw themselves down, and are up again before it has gone off
        yy = Mo.onward((-14, y + 5.6), (0, y + 2.7 + .2 * i), (IN, y), (104, y))
        xx = Mo.keys((0, x * 1.25), (IN, x), (HIT + 12, x), (HIT + 34, x * .80), (104, x * .80))
        c.path, c.to = (lambda f, xx=xx, yy=yy, IN=IN, y=y: (xx(f), yy(f) if f < IN else y)), (lambda f, h=h: h)
        c.play(-14, c.gait('Jog_Fwd_Loop', .3 * i)), c.play(IN - 2, Mo.clip('Crouch_Idle_Loop', 1.6, t0=.6 * i, loop=True), 4)
        c.play(HIT + 5 + 2 * i, Mo.clip('Idle_Loop', 1.3, t0=.4 * i, loop=True), 6)
        dn = lambda f, i=i, IN=IN: E_((f - IN) / 5) * (1 - E_((f - HIT - 2 - 2 * i) / 5))
        c.mods.append(('Spine', lambda f, i=i, dn=dn: (10 + 24 * dn(f) + (3 * math.sin(f * 2.1 + i)) * dn(f) - 10 * E_((f - HIT - 4) / 6), 0, 5 * math.sin(f * .5 + i) * dn(f))))      # they shake
        c.dip = lambda f, dn=dn, i=i: .16 * dn(f) + .05 * (1 - dn(f)) * abs(math.sin(f * .33 + i))
        JOY = HIT + 12 + (i * 5) % 9
        fist = cheer(c, i, HIT + 12)[0]
        c.gun = Gun(c, aim=lambda f, IN=IN: 1 - E_((f - IN + 4) / 6), joy=lambda f, J=JOY: E_((f - J + 5) / 11), kick=lambda f, i=i, IN=IN: kickback(i)(f) * (f < IN - 2))
        c.reach.append(fist)
        c.reach.append(dict(side='Left', at=(lambda c: (lambda f: c.world(f) @ Vector((.10, -.26, 1.30))))(c), w=lambda f, dn=dn: .9 * dn(f)))      # an arm over the helmet
        c.look = dict(at=lambda f, x=x: Vector((x * 2, -14, 2.0)) if f < 12 else shell(f) if f < 54 else Vector((0, 0, 1.1)), w=lambda f, dn=dn: .85 * (1 - .6 * dn(f)))
        c.solid = True
        c.bake()
        print(c.report(f'army2 soldier {i}'), flush=True)
        L.append(c)
    w = give((-1.5, 2.0, 1.1), lambda f: Li.spot(4, 5, (0, step_(f), 0), f), 78, 97, .1)
    Tr = Trail('ff8a3a')

    def draw(f):
        b = f - HIT
        Mo.grip(P, 'Right', max(hw(f), .3)), Mo.grip(P, 'Left', max(hw(f), .3))
        a.show(f, 'grit' if b < 2 else 'shout' if b < 24 else 'happy' if f < 90 else 'smile')
        if f < 58:
            d = D_(f)
            Ba.at(a.hand('Right', f) + d * .22, d)
        else:
            sling(Ba, P)
        perch(C, a, f, 0, .22 * pulse(f, HIT, 9) + .07 * abs(math.sin(f * .5)) * (f > 62))
        for c in L:
            c.show(f), c.gun.show(f)
        Fl.go(L, f, lambda i: f < 13 + 2 * (i % 3))
        p = shell(f)
        v = (shell(f + .5) - shell(f - .5)) if b != 0 else Z_ - H_
        sh.hide_render = b > 20
        sh.matrix_world = Matrix.Translation(p) @ v.normalized().to_track_quat('Y', 'Z').to_matrix().to_4x4() @ Matrix.Rotation(f * .25, 4, 'Y')
        for i, s in enumerate(Sm):
            s.go(p - v.normalized() * (.9 + .8 * i), (f * 1.0 + 5 * i) % 9 if b < 20 else -1, v=3, drag=2, life=9)
        HITB.go(H_, b, v=10, drag=3.4, bias=(-2, 5, 2), life=20)
        k_ = E_(f / 6) * (f < HIT)
        for i, o in enumerate(Ring):                               # where it is going to land: a ring that closes round him
            an, rr = 2 * math.pi * i / len(Ring) + f * .03, 2.7 - 2.0 * f / HIT
            o.hide_render = k_ < .03
            o.matrix_world = Matrix.Translation((math.cos(an) * rr, -.3 + math.sin(an) * rr, .05)) @ Matrix.Rotation(an, 4, 'Z') @ Matrix.Diagonal((.07, .30 * rr / 2.7 + .08, .05, 1)) @ Matrix.Scale(k_ * (1 + .25 * math.sin(f * 1.4)), 4)
        SKY.go(Z_, b - 20, v=34, drag=1.2, life=46)
        gone, p_ = f < 97, w(f)
        Li.go((0, step_(f), 0), f, 4 if gone else 5, at={4: p_} if p_ is not None and gone else {})
        Tr.go(lambda t: w(t) if t < 101 else None, f)
        boom_ = math.exp(-max(0, b - 20) / 7) if b >= 20 else 0    # it goes off high over the city: the whole street is lit
        k = .12 * math.exp(-max(0, b) / 4) if b >= 0 else .005
        in_, out = smooth((f - 12) / 20), smooth((f - 56) / 24)
        cm = Vector((1.5 - 2.5 * smooth(f / 60) + .9 * out, -6.6 + 1.9 * in_ - .5 * out, .55 + .5 * out))
        return dict(cam=(cm + shake(f, k), (0 - .1 * out, .6, 1.95 - .35 * out), 21 + 6 * out, 10 - 16 * smooth(f / 60) + 5 * out), look=dict(white=.75 * boom_), focus=5)
    return draw, O
