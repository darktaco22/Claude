# Baton Factory on the motion layer, read by film.py last. One look from the first picture to the last; sparks and bursts come out of the press and the catch.
BELT = lambda x, y: 1.3
SPARK = [('ffd76a', 1), ('ff8a2e', 1), ('ffffff', 1)]


def heads():
    """The six presses by their place on the line: {y: head}."""
    return {round(o.location.y): o for o in bpy.data.objects if o.name.startswith('phead')}


def drop_(f, hi, lo, t0, t1, p=3):
    """A press: creeps, then falls faster and faster until t1, and shudders."""
    if f < t0:
        return hi
    u = min(1, (f - t0) / (t1 - t0))
    return hi + (lo - hi) * u ** p + (.06 * math.exp(-(f - t1) / 2.5) * math.cos((f - t1) * 2.4) if f > t1 else 0)


def shock(f, t, k):
    return Vector((0, 0, k * math.exp(-(f - t) / 3.6) * math.cos((f - t) * 2.2))) if f >= t else Vector()


@shot(56, 'bat')
def bat1():
    """Out of the door, flat out down the line. A press comes down right in front of him: he goes under it on his back, and it slams shut behind his hat."""
    O, go = Wd.factory()
    P, Li = Pepe('shock', grip=True), Lights(1)
    D = Wd.Portal(R=2.0, col='59ffd0', seed=3)
    go(0)
    HD = heads()
    G.lights((196, 52), (20, 30), (100, 10))
    S0, S1, SLAM, V = 25, 43, 44, .235
    Y = lambda f: 28.0 - V * f - .5 * Mo.ease((f - S0) / 12) + .25 * Mo.ease((f - S1) / 10)
    X = lambda f: .22 * math.sin(f / 9)
    a = Mo.Act(Mo.Rig(P), 56, ground=BELT)
    a.path, a.to = (lambda f: (X(f), Y(f))), lambda f: 180 + 6 * math.cos(f / 9)
    a.play(-14, a.gait('Sprint_Loop'))
    a.play(S0, Mo.clip('Slide_Start', 1.7), 3)
    a.play(S0 + 11, Mo.clip('Slide_Loop', 1, loop=True), 4)
    a.play(S1, Mo.clip('Slide_Exit', 1.5), 3)
    a.play(S1 + 7, a.gait('Sprint_Loop'), 4)
    a.feet = lambda f: 0.0 if f < 2 else 1.0
    a.mods.append(('Spine', lambda f: (8 * (1 - Mo.ease((f - S0) / 4)) + 6 * Mo.ease((f - S1 - 6) / 5), 0, 0)))
    a.sq = Mo.keys((0, 1), (S0 - 4, 1), (S0 - 1, 1.05), (S0 + 4, .96), (S0 + 9, 1), (S1, 1), (S1 + 4, .95), (S1 + 8, 1.02), (S1 + 12, 1))
    a.look = dict(at=lambda f: Vector((0, 20, 2.6)) if f < 32 else Vector((.2, Y(f) - 6, 2.3)), w=lambda f: .7 * (1 - Mo.ease((f - 27) / 5)) + .6 * Mo.ease((f - S1 - 2) / 6))
    a.bake()
    print(a.report('bat1 pepe'), flush=True)
    Sp = [Wd.Burst(26, SPARK, seed=i, size=(.03, .09), name=f'sp{i}', floor=1.3) for i in range(2)]
    Sl = Wd.Burst(110, SPARK, seed=7, size=(.03, .11), name='slam', floor=1.3, up=.8)
    Sk = [Wd.Burst(7, SPARK, seed=20 + i, size=(.02, .06), name=f'sk{i}', floor=1.3, up=.5) for i in range(5)]
    top = lambda p, q: .5 * (p + q + math.sqrt((p - q) ** 2 + .3))

    def draw(f):
        go(f)
        for y, h in HD.items():
            h.location = (0, y, 4.75)
        HD[20].location = (0, 20, drop_(f, 4.75, 1.95, 16, SLAM, 1.8))
        HD[38].location = (0, 38, 1.95 + 2.8 * abs(math.cos(f / 14)))
        a.show(f, 'grit' if f < 17 else 'shock' if f < S0 + 6 else 'shout' if f < SLAM else 'shock' if f < SLAM + 5 else 'grit')
        h = a.joint('Hips', f)
        Li.go((h.x, h.y, h.z - .62), f, 1)
        D.go((0, 28.5, 3.1), 180, 1 - smooth((f - 14) / 10), f)
        for i, s in enumerate(Sp):
            s.go(((-1.7, 1.7)[i], (15, 25)[i], 1.9), f - (30, 3)[i], v=6, drag=2)
        Sl.go((0, 19.2, 1.45), f - SLAM, v=8, bias=(0, -2.5, 1), drag=2.0, life=16)
        for i, s in enumerate(Sk):                                   # his heels strike sparks off the belt while he slides
            t = S0 + 7 + 3 * i
            q = a.ball('Left' if i % 2 else 'Right', t)
            s.go((q.x, q.y, 1.36), f - t, v=2.6, bias=(0, 1.5, .8), drag=2, life=12)
        e = f / 55
        low = smooth((f - S0 + 4) / 10) * (1 - smooth((f - S1) / 9))
        y = sum(Y(f + i) for i in range(-4, 5)) / 9
        cam = Vector((1.25 - 1.9 * e, y - 3.05 - .25 * low, 2.15 - .45 * low + .1 * e)) + shock(f, SLAM, .09)
        return dict(cam=(cam, (.05, y + 2.0, 2.45 - .30 * low), 20, 5 - 9 * e), look=dict(
            echo=dict(way=(tuple(h), tuple(a.joint('Hips', f - 2))), k=.55 * low, cols=('3dffa0', 'ffc83a', 'ff8a2e')) if low > .05 else None), focus=3.2)
    return draw, O


@shot(67, 'bat')
def bat3():
    """The boss, his foot caught in the belt, the press coming down on him. Pepe takes him from behind at full speed: both shoot out on their backs, and the press hits nothing."""
    O, go = Wd.factory()
    P, Li = Pepe('shout', grip=True), Lights(1)
    go(0)
    HD = heads()
    for o in bpy.data.objects:                                     # the next press would stand between the lens and them
        if o.name.startswith(('phead', 'pframe')) and o.location.y < 3:
            o.hide_render = o.hide_viewport = True
    G.lights((168, 18), (30, 32), (262, 12))
    bt = Gu.Guest('baton', h=1.55, idm=4, smooth=6)
    for o in bt.meshes:
        G.proxy(o, 0, 0)
    HIT, SLAM, V = 20, 31, .285
    glide = lambda f, tau: V * (min(f, SLAM) - HIT) + (V * tau * (1 - math.exp(-(f - SLAM) / tau)) if f > SLAM else 0)
    BY = lambda f: 11.0 - (glide(f, 8.5) if f > HIT else 0)
    GAP = .36                                                          # chest to back: this close, and it stays so all the way down the line
    PY = lambda f: 11.0 + GAP + V * (HIT - f) if f <= HIT else BY(f) + GAP + .30 * Mo.ease((f - 46) / 10)
    b = Mo.Act(Mo.Rig(bt), 67, ground=BELT)
    b.path, b.to = (lambda f: (-.12, BY(f))), Mo.keys((0, 180), (54, 180), (66, 118))
    b.play(-14, Mo.clip('Fixing_Kneeling', 1.5, t0=1.2, loop=False))
    b.play(HIT, Mo.clip('Slide_Start', 2.2, t0=.18), 3)
    b.play(HIT + 9, Mo.clip('Slide_Loop', 1, loop=True), 3)
    b.play(50, Mo.clip('Slide_Exit', .9), 4)
    b.play(58, Mo.clip('Idle_Loop', 1, loop=True), 7)
    b.look = dict(at=lambda f: Vector((0, 11, 2.4)) if f < HIT else Vector((.28, PY(f), 2.3)), w=lambda f: .55 * (1 - Mo.ease((f - HIT + 2) / 4)) * (f > 8) * Mo.ease((f - 8) / 5) + .9 * Mo.ease((f - 56) / 7))
    b.mods += [('Spine2', lambda f: (-16 * Mo.ease((f - HIT) / 2) * (1 - Mo.ease((f - HIT - 3) / 8)), 0, 0)), ('Spine', lambda f: (0, 9 * math.sin(f * 1.1) * (f < HIT), 0))]
    b.sq = Mo.keys((0, 1), (HIT, 1), (HIT + 2, .90), (HIT + 6, 1.05), (HIT + 10, 1))
    fl = lambda f: Mo.ease((f - HIT - 2) / 4) * (1 - Mo.ease((f - 42) / 9))          # he throws his arms up, going down the line
    b.reach += [dict(side=k, local=True, at=lambda f, x=x, p=p: Vector((x, .22 + .08 * math.sin(f * .8 + p), .92 + .06 * math.sin(f * .9 + p))), w=fl) for k, x, p in (('Left', .44, 0), ('Right', -.44, 1.7))]
    b.bake()
    print(b.report('bat3 boss'), flush=True)
    a = Mo.Act(Mo.Rig(P), 67, ground=BELT)
    a.path, a.to = (lambda f: (-.10 + .30 * (1 - Mo.ease(f / 15)) + .42 * Mo.ease((f - 46) / 12), PY(f))), Mo.keys((0, 180), (52, 180), (64, 192))
    a.play(-14, a.gait('Sprint_Loop'))
    a.play(HIT - 3, Mo.clip('Slide_Start', 2.0), 3)
    a.play(HIT + 7, Mo.clip('Slide_Loop', 1, loop=True), 3)
    a.play(46, Mo.clip('Slide_Exit', 1.0), 4)
    a.play(55, Mo.clip('Idle_Loop', 1, loop=True), 6)
    a.mods.append(('Spine', lambda f: (10 * (1 - Mo.ease((f - HIT + 6) / 5)) + 24 * Mo.ease((f - HIT + 6) / 5) * (1 - Mo.ease((f - 42) / 8)), 0, 0)))
    a.mods.append(('Head', lambda f: (0, 0, -34 * Mo.ease((f - HIT + 4) / 4) * (1 - Mo.ease((f - 42) / 8)))))      # cheek against his back
    on = lambda f: Mo.ease((f - HIT + 5) / 5) * (1 - Mo.ease((f - 53) / 8))          # they stay on him and help him up: let go at 43 his hand went across the other one's face
    a.reach += [dict(side=k, at=lambda f, k=k, x=x: b.joint('Spine1', f) + Vector((x, -.02, .06 - .10 * Mo.ease((f - 44) / 6))), w=on) for k, x in (('Left', .25), ('Right', -.25))]      # both arms round his middle, and they hold on
    a.look = dict(at=lambda f: b.joint('Head', f) + Vector((0, 0, .15)), w=lambda f: .75)
    a.sq = Mo.keys((0, 1), (HIT - 1, 1.04), (HIT + 2, .92), (HIT + 6, 1.02), (HIT + 9, 1))
    a.bake()
    print(a.report('bat3 pepe'), flush=True)
    Sl = Wd.Burst(150, SPARK, seed=4, size=(.03, .12), name='slam', floor=1.3, up=.8)
    Hi = Wd.Burst(40, [('ffe07a', 1), ('ffffff', 1), ('3dffa0', 1)], seed=9, size=(.03, .08), name='hit', floor=1.3, up=.9)
    Sk = [Wd.Burst(8, SPARK, seed=20 + i, size=(.02, .06), name=f'sk{i}', floor=1.3, up=.5) for i in range(7)]

    def draw(f):
        go(f * .5)
        for y, h in HD.items():
            h.location = (0, y, 4.75)
        HD[11].location = (0, 11, drop_(f, 4.5, 1.95, 2, SLAM))
        b.show(f)
        a.show(f, 'grit' if f < HIT - 6 else 'shout' if f < SLAM else 'shock' if f < 46 else 'smile')
        h = a.joint('Hips', f)
        Li.go((h.x, h.y, h.z - .62), f, 1)
        Sl.go((0, 10.2, 1.45), f - SLAM, v=9, bias=(0, -3, 1), drag=2.0, life=20)
        Hi.go(tuple((a.hand('Left', HIT) + a.hand('Right', HIT)) / 2), f - HIT, v=5, drag=2.4, bias=(0, -4, 0))
        for i, s in enumerate(Sk):
            t = HIT + 6 + 3 * i
            q = b.ball('Left' if i % 2 else 'Right', t)
            s.go((q.x, q.y, 1.36), f - t, v=2.8, bias=(0, 1.5, .8), drag=2, life=12)
        y = sum(w * BY(f + i) for i, w in zip(range(-6, 7), WIN)) / sum(WIN)
        g, e = smooth((f - HIT + 2) / 14), f / 66
        w = smooth((f - 44) / 18)
        sd = smooth((f - 4) / 12) * (1 - w)                          # from the side: the body check has to be SEEN to land
        cam = Vector((1.75 + .30 * g - .5 * w + .55 * sd, y - 2.9 - .25 * g - .15 * w + 1.9 * sd, 2.25 + .05 * g - .12 * sd)) + shock(f, HIT, .05) + shock(f, SLAM, .15)
        return dict(cam=(cam, (.10 + .05 * g, y + 1.25 - .55 * g, 2.25 - .22 * g + .12 * w), 22, 6 - 9 * e), look=dict(
            echo=dict(way=(tuple(h), tuple(a.joint('Hips', f - 2))), k=.5 * smooth((f - HIT) / 4) * (1 - smooth((f - SLAM) / 9)), cols=('3dffa0', 'ffc83a', 'ff8a2e')) if HIT < f < SLAM + 9 else None,
            marks=[(tuple((a.hand('Left', HIT) + a.hand('Right', HIT)) / 2), dict(r=.38, age=f - HIT, col='ffe14a'))] if 0 <= f - HIT < 5 else []), focus=3.4)
    return draw, O


WIN = [math.exp(-(i / 3.0) ** 2) for i in range(-6, 7)]


@shot(45, 'bat')
def bat2():
    """The boss says thank you: he throws him a baton. It turns over and over, Pepe jumps and has it; it lights up, and a light comes out of it for him."""
    O, go = Wd.factory()
    P, Li = Pepe('grit', grip=True), Lights(2)
    go(0)
    HD, Ba, Tr = heads(), Baton(), Trail('3dffa0')
    for o in bpy.data.objects:
        if o.name.startswith(('phead', 'pframe')) and o.location.y < 3:
            o.hide_render = o.hide_viewport = True
    G.lights((208, 50), (30, 32), (100, 10))
    bt = Gu.Guest('baton', h=1.55, idm=4, smooth=6)
    for o in bt.meshes:
        G.proxy(o, 0, 0)
    REL, CATCH = 9, 25
    PX, BX = (-.15, 6.7), (1.35, 3.9)
    b = Mo.Act(Mo.Rig(bt), 45, ground=BELT)
    b.path, b.to = (lambda f: BX), lambda f: 338
    b.play(-14, Mo.clip('Idle_Loop', 1, loop=True))
    b.play(1, Mo.clip('OverhandThrow', 1.0), 3)
    b.play(30, Mo.clip('Idle_Loop', 1, loop=True), 8)
    b.look = dict(at=lambda f: Vector((*PX, 2.6)), w=lambda f: .8)
    b.bake()
    print(b.report('bat2 boss'), flush=True)
    a = Mo.Act(Mo.Rig(P), 45, ground=BELT)
    a.path, a.to = (lambda f: (PX[0] - .25 * Mo.ease((f - 12) / 14), PX[1] + .18 * Mo.ease((f - CATCH) / 8))), Mo.keys((0, 176), (10, 160), (36, 160), (44, 172))
    U0, U1 = 16, 32
    a.air = Mo.arc(U0, U1, .42)
    a.feet = lambda f: 0.0 if U0 < f < U1 - 1 else 1.0
    a.play(-14, Mo.clip('Idle_Loop', 1, loop=True))
    a.play(U0 - 1, Mo.clip('NinjaJump_Start', 1.0, t0=.06), 3)
    a.play(U1 - 2, Mo.clip('NinjaJump_Land', 1.0, t0=.02), 3)
    a.play(U1 + 7, Mo.clip('Idle_Loop', 1, loop=True), 6)
    a.force = [(U1, 44)]
    a.dip = lambda f: .24 * max(0, 1 - abs(f - U0 + 3) / 5)
    a.sq = Mo.keys((0, 1), (U0 - 6, 1), (U0 - 2, .90), (U0 + 3, 1.08), (U1 - 5, 1.0), (U1 + 2, .90), (U1 + 6, 1.03), (U1 + 10, 1))
    fl = lambda f: Mo.ease((f - U0) / 5) * (1 - Mo.ease((f - U1 + 5) / 5))
    a.mods += [('LeftUpLeg', lambda f: (-38 * fl(f), 0, 0)), ('LeftLeg', lambda f: (46 * fl(f), 0, 0)), ('RightUpLeg', lambda f: (14 * fl(f), 0, 0)), ('Spine1', lambda f: (-9 * fl(f), 0, -14 * fl(f)))]
    up = Mo.keys((0, 1.12), (15, 1.15), (CATCH, 1.42), (CATCH + 3, 1.34), (34, 1.28), (44, 1.44))
    a.reach += [dict(side='Right', local=True, at=lambda f: Vector((-.60 + .05 * Mo.ease((f - 34) / 8), -.26 + .16 * Mo.ease((f - CATCH) / 3) * (1 - Mo.ease((f - CATCH - 3) / 6)), up(f))), w=lambda f: Mo.ease((f - 9) / 9)),
                dict(side='Left', local=True, at=lambda f: Vector((.66, -.16, .98)), w=fl)]
    path = {}

    def fly(f):
        """Out of the boss's hand, over and over, into Pepe's."""
        p, q = b.hand('Right', REL), a.hand('Right', CATCH)
        u = (f - REL) / (CATCH - REL)
        x = math.sin(math.pi / 2 * min(1, u * 1.15))                 # over his hat to the far side first, then down into the hand: never across the face
        return Vector((p.x + (q.x - p.x) * x - .16 * math.sin(math.pi * u), p.y + (q.y - p.y) * u, p.z + (q.z - p.z) * u + .95 * math.sin(math.pi * max(0, u) ** 1.35)))
    a.look = dict(at=lambda f: (path.get(f) or Vector((*BX, 2.4))), w=lambda f: .9 * (1 - .6 * Mo.ease((f - CATCH - 8) / 8)), up=16)
    a.bake()                                                         # once for the hand, then again with his eyes on the baton
    for f in range(REL, CATCH + 1):
        path[f] = fly(f)
    for f in range(CATCH + 1, 60):
        path[f] = a.hand('Right', f) + Vector((0, 0, .2))
    a.bake()
    print(a.report('bat2 pepe'), flush=True)
    T0, T1 = CATCH + 3, CATCH + 17
    orb = lambda f: Li.spot(1, 2, (*a.path(f), 1.3), f)
    lit = give(lambda f: a.hand('Right', f) + Vector((0, 0, .45)), orb, T0, T1, .25)
    Sp = Wd.Burst(70, [('3dff7a', 1), ('ffffff', 1), ('b8ffb0', 1)], seed=4, size=(.03, .10), floor=1.3, grav=4)

    def draw(f):
        go(f * .5)
        for y, h in HD.items():
            h.location = (0, y, 4.75)
        HD[11].location = (0, 11, 1.95 + 2.5 * smooth((f - 4) / 40))                     # the press that missed goes up again
        Mo.grip(P, 'Right', Mo.ease((f - CATCH + 1.5) / 2))
        b.show(f)
        a.show(f, 'grit' if f < 12 else 'shout' if f < CATCH else 'smile_o' if f < CATCH + 6 else 'happy')
        k = f - CATCH
        if f < REL:
            h = b.hand('Right', f)
            d = h - b.joint('RightForeArm', f)
            Ba.at(h, d.cross(Vector((0, 0, 1))).cross(d).normalized() + d * .2)
        elif f < CATCH:
            t = math.pi / 2 + .785 * (f - CATCH)
            Ba.at(fly(f), (-.2, math.cos(t), math.sin(t)))
        else:
            sw = .5 * math.exp(-k / 4) * math.cos(k * .9)
            d = Vector((-.2 - .1 * smooth(k / 10), sw - .1, 1)).normalized()
            Ba.at(a.hand('Right', f) + d * .18, d)
        h = a.hand('Right', f)
        Sp.go(tuple(a.hand('Right', CATCH)), k, v=6, drag=2.6, bias=(0, 1.5, 0), life=14)
        p = lit(f) if f < T1 else None
        Li.go((*a.path(f), 1.3), f, 2 if f >= T1 else 1, at={1: p} if p is not None else {})
        Tr.go(lambda t: lit(t) if T0 <= t < T1 + 6 else None, f)
        e = f / 44
        g = smooth((f - 8) / 26)
        cam = Vector((-.15 - .35 * g, 1.55 + 1.75 * g, 2.55 - .15 * g)) + shock(f, CATCH, .05)
        s = (.16, .25, .29, .28, .24, .17, .09)[k] if 0 <= k < 7 else 0
        return dict(cam=(cam, (.25 - .62 * g, 6.6, 2.35 + .25 * g - .22 * smooth((f - 27) / 6) * (1 - smooth((f - 34) / 9))), 21 + 3 * g, 5 - 8 * e), look=dict(
            style=dict(kind='pop', k=s, aim=tuple(h), kw=dict(cols=('b8ffb0', '12b06a', '0c2a2a'))) if s else None,
            marks=[(tuple(h), dict(age=k, col='8cffb0', r=.40))] if 0 <= k < 5 else []), focus=3.6)
    return draw, O
