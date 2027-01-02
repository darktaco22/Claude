# The battlefield's three quiet shots on the motion layer, read by film.py after games5.py (the blows themselves, war1, stay Episode 1's reviewed duel).
GAZE = lambda f: HOLE + Vector((1.5 * math.sin(f / 9), 0, 1.2 * math.cos(f / 7)))


def crew(far=True):
    """Both armies as they stand in war1's last frame, each able to look up and to run for it: step(f, look(i, f) 0..1, away(i) = frame he starts to run or None)."""
    C = army()

    def step(f, look, away=None):
        for t, d, y, x, i in C:
            v, g = look(i, f), (max(0, f - away(i)) if away else 0)
            s_ = .5 * max(0, g - 5) ** 2 / 8 if g < 13 else .5 * 64 / 8 + (g - 13) * 1.0      # eased into the run
            s_ *= .19
            turn_ = E_(g / 6)
            h0 = 90 if d < 0 else 270
            if g <= 2:
                t.act('ready', 88 + f * (1 - .7 * v) + i * 7, (d * LINE(i), y, 0), h0, turn={'Head': (-30 * v, 0, 0), 'Spine': (-7 * v, 0, 0)})
            else:
                t.act('run', g * 1.2 + i * 7, (d * (LINE(i) + s_), y, 0), h0 + 180 * turn_ * (1 if i % 2 else -1))
    return step


@shot(56, 'war')
def war2():
    """Close: something hums. His fists sink, cubes lift off the grass round him, one rises past his nose and he follows it with his eyes, up and up. Behind him one after another stops fighting."""
    O, M = arena.build()
    P, step = Pepe('grit', grip=True), crew()
    C, go = rising(90, 3, .04, .16, 3.2, center=(0, 0), lens=(.4, -2.4, .9), face=(-.05, 0, 1.28))
    a = Mo.Act(Mo.Rig(P), 56)
    a.path, a.to = (lambda f: (0, 0)), lambda f: 196 - 8 * E_((f - 12) / 14)
    a.play(-14, Mo.clip('Sword_Idle', 1.2, loop=True)), a.play(14, Mo.clip('Idle_Loop', 1, loop=True), 14)
    up = lambda f: E_((f - 24) / 18)
    gd = lambda f: 1 - E_((f - 12) / 13)
    a.reach += [dict(side='Left', at=local(a, .22, -.52, lambda f: 1.14 + .03 * math.sin(f * .7)), w=gd), dict(side='Right', at=local(a, -.26, -.44, lambda f: 1.10 + .03 * math.sin(f * .7 + 1)), w=gd),
                dict(side='Right', at=local(a, -.34, -.50, lambda f: 1.02 + .18 * up(f)), w=lambda f: .8 * E_((f - 30) / 12))]      # a hand out to the cubes
    a.dip = lambda f: .08 * gd(f)
    nose = lambda f: Vector((-.10 - .15 * math.sin(f / 9), -.75, .35 + 1.35 * E_((f - 14) / 20) + .05 * max(0, f - 30)))
    a.look = dict(at=lambda f: Vector((1.2, -3.0, 1.1)).lerp(nose(f), E_((f - 11) / 7)).lerp(Vector((0, -7, 12)), E_((f - 36) / 10)), w=lambda f: .9 - .38 * E_((f - 32) / 12))
    a.bake()
    print(a.report('war2 pepe'), flush=True)
    one = Wd.put('ncube', Wd.boxes('ncube', [('c', (0, 0, 0), (1, 1, 1), None)], dict(c=Q.mat('r_c', '49e6ff', 27))))

    def draw(f):
        w = smooth((f - 8) / 34)
        Mo.grip(P, 'Left', gd(f)), Mo.grip(P, 'Right', gd(f))
        a.show(f, 'grit' if f < 12 else 'side' if f < 22 else 'shock')
        step(f, lambda i, f: smooth((f - 16 - 2.2 * i) / 12))
        go(max(0, f - 8) / 24, 1)
        one.hide_render = f < 13
        one.matrix_world = Matrix.Translation(nose(f)) @ Matrix.Rotation(f * .13, 4, 'Z') @ Matrix.Rotation(f * .08, 4, 'X') @ Matrix.Scale(.085 * max(.02, smooth((f - 12) / 5)), 4)
        arena.weather(w)
        G.lights((205, 48 + 30 * w), (35, 26), (120, 20))
        return dict(cam=((.55 - .25 * w, -2.55 + .35 * w, .95 - .1 * w), (-.05, 0, 1.28 + .12 * w), 27, 3 + 6 * w), look=weather(w), focus=2.4)
    return draw, [o for o in O if o.name.split('.')[0] in LIGHT]


@shot(67, 'storm')
def war3():
    """From the grass behind them: the sky has a hole, and behind it is the net. The Troll takes a step back; Pepe's hat starts to lift."""
    O, M = arena.build(storm=True)
    P, T = Pepe('shock', grip=True), Meme('troll', 2)
    hole_, step = skyhole(), crew()
    C, go = rising(170, 5, .12, .75, 17, lens=(.15, -7.0, .5))
    G.lights((180, 78), (20, 30), (120, 20))
    a = Mo.Act(Mo.Rig(P), 67)
    a.path, a.to = (lambda f: (-.95, -3.6)), lambda f: 8
    a.play(-14, Mo.clip('Idle_Loop', 1, loop=True))
    a.look = dict(at=GAZE, w=lambda f: .8)
    a.reach += [dict(side='Right', at=lambda f: a.world(f) @ Vector((-.33, -.15, 1.30)), w=lambda f: E_((f - 26) / 9))]      # he holds on to his hat
    a.dip = lambda f: .06 * E_((f - 30) / 12)
    a.mods.append(('Spine', lambda f: (-6 + 8 * E_((f - 30) / 14), 0, 0)))
    a.bake()
    b = Mo.Act(Mo.Rig(T), 67, seed=3)
    yb = Mo.keys((0, -2.9), (30, -2.9), (52, -3.45), (67, -3.45))
    b.path, b.to = (lambda f: (1.25, yb(f))), lambda f: 350
    b.play(-14, Mo.clip('Idle_Loop', 1, t0=.8, loop=True)), b.play(29, lambda f, s: Mo.sample('Walk_Loop', -(f - s) / 24 * .8 % 1.0, True), 6), b.play(51, Mo.clip('Idle_Loop', 1, loop=True), 8)      # backwards
    b.look = dict(at=GAZE, w=lambda f: .7)
    b.bake()
    print(a.report('war3 pepe')), print(b.report('war3 troll'), flush=True)

    def draw(f):
        Mo.grip(P, 'Left', .3), Mo.grip(P, 'Right', .2)
        a.show(f, 'shock')
        b.show(f)
        step(f, lambda i, f: 1, lambda i: 8 + 2 * (i * 7 % 10))
        hole_(smooth((f + 4) / 26) * (1 + .03 * math.sin(f * .6)), f)
        go(f / 24 + .9, .25 + .75 * smooth(f / 40))
        e = f / 66
        return dict(cam=((.25 - .2 * e, -7.4 + .7 * e, .42), (.0, 2.0, 5.3 + .5 * smooth(f / 50)), 15.5, 5 - 8 * e), look=dict(emhaze=.22), focus=5)
    return draw, [o for o in O if o.name.split('.')[0] in LIGHT]


@shot(67, 'storm')
def war4():
    """His feet leave the ground. He paddles, he reaches for the Troll's hand: the Troll has him - and has not. Then the net takes him. The Troll waves."""
    O, M = arena.build(storm=True)
    P, T = Pepe('shock', grip=True), Meme('troll', 2)
    hole_ = skyhole()
    C, go = rising(140, 9, .06, .30, 9, lens=(0, -4.5, .7))
    tr, _ = rising(60, 21, .06, .24, 1)
    G.lights((212, 38), (8, 46), (120, 20))
    GO = 35

    def where(f):
        k = max(0, f - GO)
        w = min(1, (k / 29) ** 1.5)
        lift = .95 * smooth((f + 2) / 28) + .08 * math.sin(f / 3.4) * smooth((f - 8) / 12)
        r = 1.1 * math.sin(math.pi * w ** .7)
        an = k * .42
        return Vector((-.55 * (1 - w) ** 3 + r * math.sin(an), (HOLE.y + 6) * w ** 1.1, lift + (HOLE.z + 4.5 - lift) * w ** .92))
    st = lambda f: E_((f - GO) / 7)                                   # drawn out like taffy, arms first
    a = Mo.Act(Mo.Rig(P), 67)
    a.path, a.air = (lambda f: tuple(where(f)[:2])), lambda f: where(f).z
    a.to = lambda f: 168 + 14 * max(0, f - GO) + 10 * math.sin(f / 9)
    a.feet = lambda f: 0.0
    a.play(-14, Mo.clip('Idle_Loop', 1, loop=True)), a.play(1, Mo.clip('NinjaJump_Idle_Loop', .8, loop=True), 10)
    pd = lambda f: E_((f - 3) / 8) * (1 - st(f))
    a.mods += [('LeftUpLeg', lambda f: (34 * math.sin(f * .85) * pd(f) - 10 * pd(f), 0, 0)), ('RightUpLeg', lambda f: (-34 * math.sin(f * .85) * pd(f) - 10 * pd(f), 0, 0)), ('LeftLeg', lambda f: (16 * pd(f), 0, 0)), ('RightLeg', lambda f: (16 * pd(f), 0, 0)), ('Spine', lambda f: (-16 * st(f), 0, 0))]
    a.tilt = lambda f: (7 * math.sin(f / 5) * pd(f), 9 * math.sin(f / 6.3 + 1) * pd(f), 0)
    a.sq = lambda f: 1 + .42 * st(f)
    TH = Vector((.62, .22, 1.34))                                    # where the two hands nearly meet
    a.reach += [dict(side='Left', at=lambda f: a.world(f) @ Vector((.66, -.15 + .20 * math.sin(f * .8), 1.18 + .24 * math.cos(f * .8))), w=lambda f: pd(f) * (1 - E_((f - 14) / 7))), dict(side='Right', at=lambda f: a.world(f) @ Vector((-.66, -.15 + .20 * math.sin(f * .8 + 2), 1.18 + .24 * math.cos(f * .8 + 2))), w=pd),
                dict(side='Left', at=lambda f: TH + Vector((-.06, 0, .05 + .35 * E_((f - 27) / 8))), w=lambda f: E_((f - 14) / 7) * (1 - E_((f - GO + 2) / 4))),
                dict(side='Left', at=lambda f: a.world(f) @ Vector((.20, -.05, 2.1)), w=st), dict(side='Right', at=lambda f: a.world(f) @ Vector((-.20, -.05, 2.1)), w=st)]
    a.look = dict(at=lambda f: GAZE(f).lerp(Vector((1.1, .3, 1.3)), E_((f - 10) / 7) * (1 - E_((f - 30) / 6))), w=lambda f: .7)
    a.bake()
    b = Mo.Act(Mo.Rig(T), 67, seed=3)
    b.path, b.to = (lambda f: (1.30, .35)), Mo.keys((0, 250), (36, 250), (50, 205), (67, 205))
    b.lock = lambda f: 1.0 if f < 37 or f > 50 else 0.0
    b.play(-14, Mo.clip('Idle_Loop', 1, t0=.8, loop=True))
    b.dip = lambda f: .10 * E_((f - 10) / 8) * (1 - E_((f - 32) / 8))
    wv = lambda f: math.sin(f * .62)
    hb = b.R.hipz / a.R.hipz
    b.reach += [dict(side='Right', at=lambda f: TH + Vector((.08, 0, .30 * E_((f - 28) / 7))), w=lambda f: E_((f - 12) / 8) * (1 - E_((f - 38) / 6))), dict(side='Right', at=lambda f: b.world(f) @ Vector(((-.50 - .14 * wv(f)) * hb, -.15 * hb, 1.42 * hb)), w=lambda f: E_((f - 44) / 7))]
    b.look = dict(at=lambda f: where(min(f, 50)) + Vector((0, 0, 1.1)), w=lambda f: .8)
    b.bake()
    print(a.report('war4 pepe')), print(b.report('war4 troll'), flush=True)

    def draw(f):
        Mo.grip(P, 'Left', .1), Mo.grip(P, 'Right', .1)
        a.show(f, 'shock' if f < 14 else 'grit' if f < 30 else 'shout')
        b.show(f)
        hole_(1 + .03 * math.sin(f * .6), 67 + f)
        go(f / 24 + 2.2, 1)
        for i, (o, an, r, t0, sp, v) in enumerate(tr):               # cubes shed along his way
            b_ = GO + 2 + i * .45
            o.hide_render = f < b_
            c = where(b_) + Vector((math.cos(an), math.sin(an), 0)) * (.25 + .05 * (f - b_)) * r + Vector((0, 0, .05 * max(0, f - b_) ** 1.5))
            o.matrix_world = Matrix.Translation(c) @ Matrix.Rotation(sp * (f - b_) * .03, 4, 'XYZ'[i % 3])
        e = smooth((f - GO + 2) / 13)
        v = (max(0, f - 48) / 19) ** 2.6                             # and the camera goes in after him
        c0, a0 = Vector((.15 - .3 * smooth(f / 40), -4.5 + .6 * smooth(f / 40), .62)), Vector((.15 * (1 - e), .3 + 3.2 * e, 1.35 + .25 * smooth(f / 30) + e * 3.7))
        ax = Vector((0, math.cos(math.radians(38)), math.sin(math.radians(38))))
        cm = c0.lerp(HOLE + ax * 8, v)
        return dict(cam=(cm, cm + (a0 - c0).normalized().lerp(ax, smooth(v * 1.6)) * 10, 21 - 5 * e - 2 * v, -4 + 10 * smooth(f / 60) + 30 * v), look=dict(emhaze=.22, white=.9 * max(0, v - .55) / .45), focus=5)
    return draw, [o for o in O if o.name.split('.')[0] in LIGHT]
