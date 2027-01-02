# The gate of his own game, the first time (the user, 2027-01-02: "have him try to walk through it and he hits his head on the portal like it's a glass door ... That's how he realizes he will have to do the quest
# to unlock it. But at first he doesn't know that"). door1: he sees the sign and marches at it; door2: bonk; gate: he touches it, and the lock lights up: 0/9. Read by film.py last.
# a.to = 0 looks along +y: his RIGHT hand is at +x. (The old door2 had them swapped: both arms went through his chest.)
GLASS = YD + .05


def gate_ramp(y):
    """The body goes up onto the step smoothly; the feet find the real edge."""
    return STEP * E_((y - YD + 1.35) / .6)


def on_step(a):
    a.air = lambda f: gate_ramp(a.path(f)[1]) - gate_floor(*a.path(f)[:2])


class Ripple:
    """What a knock does to the glass: rings of small squares run outwards in its plane, and a short star at the place itself."""

    def __init__(s, n=3, name='rp', cols=('b06aff', '37e0ff', 'ffffff'), r0=.10):
        s.L, s.r0 = [], r0
        for k in range(n):
            c = cols[k % len(cols)]
            M = dict(a=Wd.m('rp_' + c, c, 27))
            s.L.append([serpent.put(f'{name}{k}{j}', serpent.boxes('ring', [('a', (math.cos(t) , 0, math.sin(t)), (z, .02, z), serpent.ry(-t)) for t in np.linspace(0, 2 * math.pi, 34, endpoint=False)], M), False) for j, z in enumerate((.085, .055, .030, .014))])
        M = dict(w=Wd.m('rp_w', 'ffffff', 27), y=Wd.m('rp_y', 'ffe27a', 27))
        s.star = serpent.put(name + 'star', serpent.boxes('rstar', [('wy'[i % 2], (math.cos(t) * (1.16 + .10 * (i % 2)), 0, math.sin(t) * (1.16 + .10 * (i % 2))), (.085, .34 + .2 * (i % 2), .03), serpent.ry(-t) @ Matrix.Rotation(-math.pi / 2, 3, 'Z'), .1) for i, t in enumerate(np.linspace(.1, 2 * math.pi + .1, 14, endpoint=False))], M), False)

    def go(s, p, age, R=1.5, life=24, star=0.0):
        for k, L in enumerate(s.L):
            u = (age - 2.5 * k) / life
            on = 0 <= u < 1
            j = min(3, int(max(0, u) * 4))
            for i, o in enumerate(L):
                o.hide_render = not (on and i == j)
                r = s.r0 + (R - .22 * k) * (1 - (1 - max(0, min(1, u))) ** 2)
                o.matrix_world = Matrix.Translation(p) @ Matrix.Rotation(.2 * k + .01 * age, 4, 'Y') @ Matrix.Diagonal((r, 1, r, 1))
        s.star.hide_render = not (star and 0 <= age < 5)
        z = star * (.72 + .11 * age)
        s.star.matrix_world = Matrix.Translation(p) @ Matrix.Diagonal((z, 1, z, 1))


PIX = dict(lock=('..###..', '.#...#.', '.#...#.', '#######', '###o###', '###o###', '#######'), zero=('###', '#.#', '#.#', '#.#', '###'), slash=('..#', '..#', '.#.', '#..', '#..'), nine=('###', '#.#', '###', '..#', '###'))


class Lock:
    """A padlock and 0/9 in lit squares on the glass. Every square flies out of the place he touched."""

    def __init__(s, c=(0, 3.62), d=(0, 2.44)):
        g = random.Random(5)
        M = dict(y=Wd.m('lk_y', 'ffc83a', 27), w=Wd.m('lk_w', 'ffffff', 27), r=Wd.m('lk_r', 'ff3a5a', 27), k=Wd.m('lk_k', '6a3a10', 27))
        s.me = {k: serpent.boxes('lk' + k, [(k, (0, 0, 0), (.92, .25, .92), None)], M) for k in M}
        s.L = []

        def art(rows, x0, z0, z, col, t):
            for j, r in enumerate(rows):
                for i, ch in enumerate(r):
                    if ch != '.':
                        s.L.append([(serpent.put('lkp', s.me['k' if ch == 'o' else col], False)), serpent.put('lkr', s.me['k' if ch == 'o' else 'r'], False), Vector((x0 + (i - (len(r) - 1) / 2) * z, 0, z0 + ((len(rows) - 1) / 2 - j) * z)), z, t + g.uniform(0, 5), g.uniform(-1, 1)])
        art(PIX['lock'], c[0], c[1], .19, 'y', 0)
        for k, x in (('zero', -.52), ('slash', 0), ('nine', .52)):
            art(PIX[k], d[0] + x, d[1], .115, 'w', 6)

    def off(s):
        for x in s.L:
            x[0].hide_render = x[1].hide_render = True

    def go(s, p, f, t0, no=()):
        """p: the touched place; t0: the touch; no: frames at which it says no (red, and a shake)."""
        q = max([0] + [1 - (f - t) / 11 for t in no if 0 <= f - t < 11])
        sh = .085 * q * math.sin(f * 2.3)
        for o, r, v, z, t, w in s.L:
            u = (f - t0 - t) / 9
            k = E_(u)
            e = 1 + .35 * math.sin(math.pi * min(1, max(0, u)))
            at = Vector(p).lerp(Vector((0, GLASS - .04, 0)) + v + Vector((sh, 0, 0)), k) + Vector((w * .25, -.30, .1)) * math.sin(math.pi * k)
            for x, on in ((o, q <= .25), (r, q > .25)):
                x.hide_render = not (0 < u and on)
                x.matrix_world = Matrix.Translation(at) @ Matrix.Rotation((1 - k) * 5 * w, 4, 'Y') @ Matrix.Scale(z * e * max(.02, min(1, u * 3)), 4)


@shot(78, 'mall')
def door1():
    """At the end of the promenade: the sign of his own game. Both arms go up, two skips for joy, and he marches straight at the gate without slowing down. It is dark; he does not notice."""
    O = hall()
    P, D = Pepe('happy', grip=True), Door()
    N = 78
    Y = Mo.onward((-14, -24.75), (0, -23.1), (14, -21.45), (40, -18.75), (78, -15.45))
    a = Mo.Act(Mo.Rig(P), N)
    a.path, a.to = (lambda f: (.10 * math.sin(f / 13) * (1 - f / 90), Y(f))), lambda f: 3 * math.sin(f / 9)
    a.play(-14, a.gait('Jog_Fwd_Loop')), a.play(40, a.gait('Walk_Loop'), 8)
    up = lambda f: E_((f - 13) / 6) * (1 - E_((f - 36) / 8))
    for s, x in (('Left', 1), ('Right', -1)):
        a.reach.append(dict(side=s, at=local(a, lambda f, x=x: x * (.60 + .05 * math.sin(f * .8)), -.14, lambda f, x=x: 1.42 + .11 * math.sin(f * .8 + x)), w=up))
    SK = ((15, 25), (26, 36))
    a.air = lambda f: max(Mo.arc(t, u, .26)(f) for t, u in SK)
    a.feet = lambda f: 0.0 if any(t < f < u for t, u in SK) else 1.0
    a.dip = lambda f: .10 * max([0] + [max(0, 1 - abs(f - q) / 3) for q in (14, 25.5, 37)])
    a.sq = Mo.keys((0, 1), (12, 1), (14, .95), (18, 1.05), (25, .96), (29, 1.05), (37, .95), (42, 1), (78, 1))
    a.mods += [('Spine', lambda f: (5 * (1 - E_((f - 8) / 6)) - 7 * E_((f - 42) / 8), 0, 0)), ('Spine1', lambda f: (0, 0, 5 * math.sin(a.run[max(-14, min(N, int(f)))] * 5.2) * E_((f - 42) / 8)))]
    a.look = dict(at=lambda f: Vector((0, YD, 5.6)), w=lambda f: .8 * E_((f - 5) / 7) * (1 - .6 * E_((f - 46) / 10)))
    a.bake()
    print(a.report('door1 pepe'), flush=True)
    y_ = lambda f: Y(f)
    L = people(N, [dict(uid=AR + 'merchant', h=1.6, x=-3.1, y=-19.2, to=180, v=.045), dict(uid='samurai', h=1.95, x=-2.7, y=-14.2, to=180, v=.030), dict(uid=AR + 'bunny', h=1.25, x=2.9, y=-16.6, to=215, do='wave', from_=10)], lambda f: Vector((0, y_(f), 1.1)), 'door1')
    G.lights((205, 40), (20, 30), (110, 8))
    Du = Puffs(a, cols=[('fff2d8', 0), ('9a8ad8', 1)], n=5, size=(.02, .06), big=(25, 26, 36, 37), name='d1', v=1.2)

    def draw(f):
        D.go(f)
        Mo.grip(P, 'Left', .9 * up(f) + .25), Mo.grip(P, 'Right', .9 * up(f) + .25)
        a.show(f, 'happy')
        for nm, c in L:
            c.show(f)
        Du.go(f)
        e = smooth(f / 77)
        return dict(cam=((1.75 - .7 * e, -27.2 + 5.4 * e, .80 + .25 * e), (-.05, -13 + .5 * e, 2.75 - .25 * e), 22 + 4 * e, -4 + 4 * e), look={}, focus=5)
    return draw, O


BONK = 32


@shot(100, 'mall')
def door2():
    """From inside the gate: he comes at us, chin up, sure of it. Bonk. There is glass. His face stays on it for a moment, flat; then he goes over backwards like a plank, and two feet come up. Behind him the rabbit saw it all."""
    O = hall()
    P, D = Pepe('happy', grip=True), Door()
    N = 100
    G.lights((330, 26), (140, 30), (250, 10))
    C = GLASS - .50                                                  # his middle when his mouth is on the glass
    a = Mo.Act(Mo.Rig(P), N, ground=gate_floor)
    Y0 = C - 2.75
    Yw = Mo.onward((-14, Y0 - 1.2), (0, Y0), (BONK, C))
    back = Mo.keys((BONK + 6, 0), (BONK + 18, .95), (N, .95))
    a.path, a.to = (lambda f: (0, Yw(f) if f < BONK else C - back(f))), lambda f: 0
    on_step(a)
    a.play(-14, a.gait('Walk_Loop')), a.play(BONK, Mo.clip('Idle_Loop', .3, loop=True), 3), a.play(BONK + 6, Mo.clip('Hit_Knockback', 1.0), 4), a.play(62, Mo.clip('LayToIdle', 1.0), 8)
    a.lock = lambda f: 1.0 if f < BONK + 5 else 0.0
    flat = lambda f: E_((f - BONK + 1) / 2) * (1 - E_((f - BONK - 6) / 4))
    a.mods += [('Spine', lambda f: (-7 * E_(f / 8) * (1 - E_((f - BONK + 2) / 3)) + 5 * flat(f), 0, 0)), ('Spine1', lambda f: (0, 0, 5 * math.sin(a.run[max(-14, min(N, int(f)))] * 5.2) * (f < BONK))), ('Head', lambda f: (-9 * (1 - E_((f - BONK - 7) / 4)), 0, 0))]
    for s, x in (('Left', 1), ('Right', -1)):                        # the arms fly up against it too, one frame late
        a.reach.append(dict(side=s, at=lambda f, x=x: Vector((-x * .56, GLASS, 1.30 + .05 * x)), dir=(-x * .45, .1, 1), w=lambda f: E_((f - BONK + 1) / 3) * (1 - E_((f - BONK - 6) / 4))))
    a.bake()
    print(a.report('door2 pepe'), flush=True)
    HD = lambda f: Vector((0, YD - .6, 1.4))
    L = people(N, [dict(uid=AR + 'bunny', h=1.25, x=1.45, y=YD - 4.6, to=342, do='gasp', from_=BONK + 2), dict(uid='samurai', h=1.95, x=-2.5, y=YD - 7.5, to=180, v=.03, stop=BONK + 4, from_=BONK + 5), dict(uid=AR + 'merchant', h=1.5, x=.35, y=YD - 15, to=178, v=.04)], HD, 'door2')
    Rp = Ripple(3, r0=.50)
    Zz = [serpent.put(f'dz{i}', serpent.boxes('dz', [('y', (0, 0, 0), (1, 1, 1), None), ('y', (0, 0, 0), (1, 1, 1), serpent.ry(.785))], dict(y=Wd.m('dz_' + 'yw'[i % 2], ('ffe27a', 'ffffff')[i % 2], 27))), False) for i in range(5)]

    def draw(f):
        D.go(f)
        for o in D.q:                                                # we look out through it
            o.hide_render = True
        Mo.grip(P, 'Right', .3 * (f < BONK)), Mo.grip(P, 'Left', .3 * (f < BONK))
        a.show(f, 'happy' if f < BONK else 'hurt' if f < 80 else 'blink' if f < 83 else 'side')
        k = flat(f)                                                  # pressed flat: everything he is gives way along the glass, not through it
        if k > 0:
            r = P.t.root
            r.matrix_world = Matrix.Translation((0, GLASS, 0)) @ Matrix.Diagonal((1 + .10 * k, 1 - .30 * k, 1, 1)) @ Matrix.Translation((0, -GLASS, 0)) @ r.matrix_world
        for nm, c in L:
            c.show(f)
        h = a.joint('Head', f)
        Rp.go((0, GLASS + .02, h.z + .10), f - BONK, R=1.7, life=26, star=.62)
        for i, o in enumerate(Zz):
            t = f * .23 + i * 2 * math.pi / 5
            o.hide_render = f < 68
            o.matrix_world = Matrix.Translation(h + Vector((.52 * math.cos(t), .40 * math.sin(t), .62 + .05 * math.sin(2 * t)))) @ Matrix.Rotation(f * .2 + i, 4, 'Z') @ Matrix.Scale(.062 * E_((f - 67) / 5), 4)
        e = smooth(f / 99)
        j = pulse(f, BONK, 7) * .035 + pulse(f, BONK + 17, 7) * .03
        return dict(cam=((-.45 + .35 * e + j * math.sin(f * 4.1), YD + 2.55 - .25 * e, 1.36 + j * math.cos(f * 5.3)), (.04, YD - 1.0, 1.50 - .20 * smooth((f - 44) / 16)), 30 + 8 * smooth((f - 12) / 20) - 6 * smooth((f - 46) / 20), 2 - 2 * e), look={}, focus=3)
    return draw, O


POKE = (23, 37)


@shot(101, 'mall')
def gate():
    """Up again, a hand on his sore head. He leans in, puts a finger on the nothing: a ring runs over it. Again, harder: a padlock lights up, and 0/9, and it says no. Nine empty lamps blink round the gate, one after the other. Oh.
    And then there is warm light on his cheek, from the right."""
    O = hall()
    P, D = Pepe('hurt', grip=True), Door()
    N, X0, Y0 = 101, -.12, YD - .72
    a = Mo.Act(Mo.Rig(P), N, ground=gate_floor)
    a.path, a.to = (lambda f: (X0, Y0)), lambda f: 38 * E_((f - 91) / 12)
    a.lock = lambda f: 1.0 if f < 90 else 0.0
    a.play(-14, Mo.clip('Idle_Loop', 1, loop=True))
    p1, p2 = POKE
    Q_ = Vector((X0 + .26, GLASS, 1.36))                             # where the finger lands: in front of his RIGHT shoulder
    rest_ = Vector((X0 + .42, Y0 + .36, 1.22))

    CA, CB = 45, 79                                                  # the cuts: his profile | the whole gate from behind him | his face through the glass

    def fing(f):
        k = max(E_((f - p1 + 5) / 5) * (1 - E_((f - p1 - 1) / 3)), E_((f - p2 + 4) / 4) * (1 - E_((f - p2 - 2) / 4)))
        return rest_.lerp(Q_, k) + Vector((0, -.10 * max(0, 1 - abs(f - p2 + 6) / 3), 0))
    sore = lambda f: 1 - E_((f - 8) / 8)
    shr = lambda f: E_((f - 69) / 5) * (1 - E_((f - 83) / 6))
    a.reach += [dict(side='Right', at=local(a, lambda f: -.40 + .03 * math.sin(f * .9), -.17, 1.36), w=sore),
                dict(side='Right', at=fing, w=lambda f: E_((f - 10) / 7) * (1 - E_((f - p2 - 5) / 8))),
                dict(side='Right', at=local(a, -.60, -.30, 1.12), w=shr), dict(side='Left', at=local(a, .60, -.30, 1.12), w=shr)]
    lean = lambda f: E_((f - 9) / 9) * (1 - E_((f - p2 - 1) / 5))
    jump_ = lambda f: max(0, 1 - abs(f - p2 - 7) / 7)
    a.mods += [('Spine', lambda f: (11 * lean(f) - 9 * jump_(f) - 4 * E_((f - 44) / 8) * (1 - E_((f - 80) / 6)), 0, 0)), ('Head', lambda f: (17 * max(0, 1 - abs(f - 88) / 3.5), 0, 9 * shr(f)))]
    a.dip = lambda f: .05 * lean(f) + .05 * shr(f)
    LK = Vector((0, GLASS, 2.7))
    eye = lambda f: Q_ if f < p2 + 2 else LK if f < 54 else D.at + D.P[min(8, max(0, int((f - 54) / 1.9)))] if f < 73 else Vector((0, GLASS, 2.6)) if f < 81 else Vector((0, GLASS + 1.5, 1.62)) if f < 92 else Vector((3.4, YD + 1.3, 1.6))
    a.look = dict(at=lambda f: sum((eye(f + i) for i in range(-3, 4)), Vector()) / 7, w=lambda f: .9 * E_((f - 6) / 8))
    a.bake()
    print(a.report('gate pepe'), flush=True)
    R1, R2, K_ = Ripple(2, 'ra'), Ripple(3, 'rb'), Lock()

    def draw(f):
        T = [54 + 1.9 * i for i in range(9)]
        on = {i: .78 * max(0, 1 - abs(f - t - 1.5) / 3.2) for i, t in enumerate(T)}
        on = {i: max(v, .78 * max(0, 1 - abs(f - 75.5) / 4)) for i, v in on.items()}        # and once all together
        D.go(f, on)
        Mo.grip(P, 'Right', .12 if f < 10 or f > 44 else .55), Mo.grip(P, 'Left', .15)
        a.show(f, 'hurt' if f < 9 else 'side' if f < p2 else 'shock' if f < 84 else 'blink' if f < 86 else 'smile' if f < 93 else 'shock' if f < 97 else 'smile_o')
        R1.go(Q_ + Vector((0, -.03, 0)), f - p1, R=.75, life=16, star=.14)
        R2.go(Q_ + Vector((0, -.03, 0)), f - p2, R=1.35, life=22, star=.20)
        K_.go(Q_, f, p2, no=(p2 + 16, p2 + 33))
        w = smooth((f - 90) / 8)
        for o in D.q:
            o.hide_render = f >= CB
        if f >= CB:                                                  # the same light as when he hit it; then the warm one from the hole in the wall
            K_.off()
            G.lights((330 + 66 * w, 26 + 4 * w), (140, 30), (250, 10))
            e = smooth((f - CB) / (N - CB))
            cam = ((-.30 + .12 * e, YD + 2.15 - .30 * e, 1.50), (X0 + .06, Y0, 1.50), 32, 0)
        elif f >= CA:
            G.lights((205, 40), (20, 30), (110, 8))
            e = smooth((f - CA) / (CB - CA))
            cam = ((1.15 - .45 * e, YD - 8.9 + .8 * e, .85), (-.05, YD, 2.95), 21, 0)
        else:
            G.lights((118, 34), (330, 30), (200, 10))
            e = smooth(f / CA)
            cam = ((2.35 - .25 * e, YD - 2.35, 1.22), (.22, YD - .45, 1.50), 31, -2 + 2 * e)
        return dict(cam=cam, look=dict(key=MIXC('ffd9a0', 'fff0c0', w)), focus=3)
    return draw, O
