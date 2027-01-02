# More to do in every game (the user, 2027-01-01: "multiple additions we could add to make the video a bit longer and also more entertaining"). Read by film.py last.
Bl.ST.update(wR=((-.44, .02, 1.22), (-.62, .52, .58)), wL=((.05, -.60, .84), (.95, .10, .06)), hitF=((-.05, -.56, 1.10), (.10, -.98, .16)), hitUp=((-.22, -.44, 1.46), (-.10, -.45, .90)), fin=((.06, -.62, .84), (.98, -.08, .02)), finR=((-.50, -.22, 1.34), (-.90, .10, .42)))


@shot(89, 'front')
def army3():
    """At the sandbags. The squad fires over the top; three grenades come back, one a beat and a half, and Pepe plays ball: forehand, backhand, and one over his head with a full turn. They go off a long way away."""
    O, g = Wd.ruins()
    P, Ba, Li, C = Pepe('grit', grip=True), Baton(), Lights(5), Chick(.30)
    N = 89
    G.lights((214, 28), (25, 30), (110, 14))
    bag = [Wd.m('bg_a', 'b08a5a', 22, grain=True), Wd.m('bg_b', '8f6c48', 22, grain=True)]
    rn = random.Random(3)
    B_ = [(('a', 'b')[(i + j) % 2], (-3.9 + .62 * i + .31 * (j % 2), -.95 + rn.uniform(-.04, .04), .13 + .22 * j), (.60, .36, .23), Matrix.Rotation(rn.uniform(-.08, .08), 3, 'Z')) for j in range(3) for i in range(13) if not (j == 2 and i in (5, 6, 7))]
    O = O + [Wd.put('bags', Wd.boxes('bags', B_, dict(a=bag[0], b=bag[1])))]
    HIT = (20, 42, 66)
    px = Mo.keys((0, 0), (10, -.18), (20, -.10), (32, .22), (42, .16), (56, -.05), (66, 0), (89, 0))
    a_turn = Mo.keys((0, 0), (50, 0), (68, 360), (89, 360))
    PT = {HIT[0]: (-.42, -.95, 1.12), HIT[1]: (.52, -.92, 1.18), HIT[2]: (-.05, -.78, 1.72)}
    D = dict(path=lambda f: (px(f), 0), to=lambda f: 180 + a_turn(f), reach=.80, tall=.86, two=False, air=lambda f: Mo.arc(58, 73, .42)(f) + .0, feet=lambda f: 0.0 if 57 < f < 73 else 1.0, lock=lambda f: 1.0,
             strokes=[(-20, 'wR'), (14, 'wR'), (HIT[0], 'hitF'), (25, 'fin'), (34, 'wL'), (37, 'wL'), (HIT[1], 'hitF'), (47, 'finR'), (56, 'wR'), (60, 'wR'), (HIT[2], 'hitUp'), (71, 'hitUp'), (78, 'win'), (89, 'win')],
             meet={t: ((lambda f, t=t: Vector(PT[t]) + Vector((px(t), 0, 0))), t) for t in HIT},
             dip=lambda f: .12 + .04 * math.sin(f * .5) + .16 * max(0, 1 - abs(f - 13) / 6) + .16 * max(0, 1 - abs(f - 36) / 6) + .34 * max(0, 1 - abs(f - 55) / 5) + .30 * max(0, 1 - abs(f - 75) / 5) + .07 * (f > 79) * (1 - math.cos((f - 79) * .9)),
             spine=[(-20, 6, 0, -18), (13, 8, 0, -26), (20, 14, 0, 6), (26, 8, 0, 26), (36, 8, 0, 28), (42, 14, 0, -4), (48, 8, 0, -26), (56, 18, 0, -24), (66, -10, 0, 8), (72, 12, 0, 20), (80, 4, 0, 0), (89, 2, 0, 0)],
             plays=lambda q: [(-14, Mo.clip('Sword_Idle', 1.1, loop=True), 6)], more=[dict(side='Left', at=lambda f: A.world(f) @ Vector((.48, -.22, 1.02)), w=lambda f: .7)],
             look=dict(at=lambda f: gren(f) if f < 74 else Vector((1.6, -.2, 1.5)), w=lambda f: .8 * (1 - E_((f - 53) / 4) * (1 - E_((f - 68) / 4))), up=10))
    S = Bl.Sword(P, lambda H, d: Ba.at(H + d * .28, d), D, N)
    A = S.a
    far = {HIT[0]: (-16, -40, 7), HIT[1]: (17, -44, 9), HIT[2]: (-4, -50, 16)}

    def one(t, f):
        """A grenade: thrown from over there, bounces off the baton, and back."""
        h = Vector(PT[t]) + Vector((px(t), 0, 0))
        if f <= t:
            u = (f - t + 26) / 26
            s = Vector((h.x * 6, -19, 1.0))
            return s.lerp(h, u) + Vector((0, 0, 5.2 * 4 * u * (1 - u) * .9))
        u = (f - t) / 17
        return h.lerp(Vector(far[t]), u) + Vector((0, 0, 4 * u * (1 - u) * 3))

    def gren(f):
        t = next((t for t in HIT if f <= t + 7), HIT[-1])
        return one(t, f)
    S.a.free = True
    S.bake()
    print(A.report('army3 pepe'), flush=True)
    M = dict(g=Wd.m('gr_g', '3a5a3a', 20), y=Wd.m('gr_y', 'ffd24a', 27), r=Wd.m('gr_r', 'ff4a2a', 27))
    Gr = {t: serpent.put(f'gren{t}', serpent.boxes('gren', [('g', (0, 0, 0), (.20, .26, .20), None), ('g', (0, 0, 0), (.20, .26, .20), serpent.ry(.785)), ('y', (0, .16, 0), (.10, .08, .10), None), ('r', (0, 0, 0), (.27, .05, .27), None)], M), False) for t in HIT}
    Tr = {t: Wd.Burst(9, [('ffe27a', 1), ('ffffff', 1)], seed=t, size=(.03, .09), floor=None, name=f'gt{t}', grav=1, up=.4) for t in HIT}
    Hb = {t: Wd.Burst(44, [('3dff7a', 1), ('ffffff', 1), ('ffe27a', 1)], seed=t + 1, size=(.03, .12), floor=0, up=.9, grav=5, name=f'hh{t}') for t in HIT}
    Ex = {t: Wd.Burst(90, FIRE, seed=t + 2, size=(.5, 2.0), floor=None, name=f'xx{t}', up=1.1, grav=2) for t in HIT}
    L, Fl = [], Flash(4)
    for i, (x, y, h) in enumerate([(-1.9, -.15, 168), (1.85, -.10, 192), (-3.15, .1, 174), (3.1, .15, 186)]):
        c = Mo.Act(Mo.Rig(actor('soldier', 1.85, 6 + i)), N, seed=i)
        c.path, c.to = (lambda f, x=x, y=y, i=i: (x + .05 * math.sin(f * .13 + 2 * i), y)), (lambda f, h=h, i=i: h + 10 * math.sin(f * .07 + 1.7 * i))
        c.play(-14, Mo.clip('Pistol_Idle_Loop', 1.2, t0=.6 * i, loop=True))
        dk = lambda f, i=i: max([0] + [E_((f - t + 11 + i) / 5) * (1 - E_((f - t - 2 - i) / 5)) for t in HIT if (HIT.index(t) + i) % 2 == 0])      # the ones it comes at duck
        rc = lambda f, i=i: max(0, 1 - ((f + 3 * i) % (5 + i % 2)) / 2.5)
        c.dip = lambda f, dk=dk, i=i: .10 + .62 * dk(f) + .03 * math.sin(f * .4 + i)
        c.mods += [('Spine', lambda f, dk=dk, rc=rc: (6 + 20 * dk(f) - 4 * rc(f) * (1 - dk(f)), 0, 0)), ('Head', lambda f, dk=dk: (14 * dk(f), 0, 0))]
        c.look = dict(at=lambda f, x=x: Vector((x * 2.5, -20, 1.6)).lerp(Vector((px(f), 0, 1.2)), E_((f - 74) / 7)), w=lambda f, dk=dk: .8 * (1 - dk(f)))
        up_ = lambda f, i=i: E_((f - 75 - i) / 6)                    # at the end rifle and fist go up
        c.gun = Gun(c, aim=lambda f, dk=dk: 1 - dk(f), joy=up_, kick=lambda f, rc=rc, dk=dk: rc(f) * (dk(f) < .1) * (f < 76))
        c.reach.append(dict(side='Left', at=(lambda c: (lambda f: c.world(f) @ Vector((.50, -.12, 1.80 + .12 * math.sin(f * .9)))))(c), w=up_))
        c.solid = True
        c.bake()
        c.dk = dk
        print(c.report(f'army3 soldier {i}'), flush=True)
        L.append(c)
    T = Wd.Tracers(20)

    def draw(f):
        Mo.grip(P, 'Right', 1.0), Mo.grip(P, 'Left', .4)
        near = min(abs(f - t) for t in HIT)
        S.show(f, 'shout' if near < 5 else 'grit' if f < 76 else 'happy')
        for c in L:
            c.show(f), c.gun.show(f)
        Fl.go(L, f, lambda i: L[i].dk(f) < .1 and f < 76 and (f + 9 * i) % 26 < 18)
        for t in HIT:
            p = one(t, f)
            b = f - t
            Gr[t].hide_render = not -26 <= b <= 17
            Gr[t].matrix_world = Matrix.Translation(p) @ Matrix.Rotation(f * .9, 4, 'X') @ Matrix.Rotation(f * .5, 4, 'Y')
            v = one(t, f + .5) - one(t, f - .5)
            Tr[t].go(p - v, (f % 5) if -26 < b <= 17 else -1, v=1.5, drag=2, life=6)
            Hb[t].go(Vector(PT[t]) + Vector((px(t), 0, 0)), b, v=7, drag=2.2, bias=(0, -3, 1), life=18)
            Ex[t].go(far[t], b - 17, v=20, drag=1.6, life=26)
        Li.go(A.joint('Hips', f) - Vector((0, 0, .62)), f, 5)
        perch(C, A, f, 0, .18 * sum(pulse(f, t, 8) for t in HIT) + .05 * abs(math.sin(f * .5)))
        T.go([((9, -40, 6), (-6, 20, 4)), ((-10, -36, 5), (5, 20, 5)), ((3, -40, 8), (-2, 20, 6))], f, every=5, speed=4.5)
        kick = sum(math.exp(-(f - t) / 2.5) for t in HIT if f >= t) + .7 * sum(math.exp(-(f - t - 17) / 5) for t in HIT if f >= t + 17)
        m = [(Vector(PT[t]) + Vector((px(t), 0, 0)), dict(age=f - t, col='8cff8a', r=.36)) for t in HIT if 0 <= f - t < 5]
        e = smooth(f / 88)
        return dict(cam=(Vector((1.5 - 3.0 * e, -4.3 + .5 * math.sin(f / 28), 1.05 + .35 * math.sin(f / 23))) + shake(f, .006 + .035 * kick), (.05, 0, 1.22 + .12 * smooth((f - 52) / 8) * (1 - smooth((f - 70) / 8))), 21 + 2 * e, 5 - 10 * e), look=dict(marks=m), focus=4)
    return draw, O
