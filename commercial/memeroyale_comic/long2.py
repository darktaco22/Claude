# Second half of the long version, read by film.py after long.py: Moon Brawl, Temple Rush, Ember Keep, the dark, the hall of heroes, home.
SPLASH = [('ff2f8e', 1), ('ff4a7a', 1), ('2a0f4a', 0), ('ffffff', 1), ('5a1a8a', 0)]
FX = lambda ms, c=('8cff8a', 'ff5a8a'), r=.36: [(p, dict(age=a, col=c[0] if w == 'pepe' else c[1], r=r)) for p, a, w in ms]


def pour(n, seed, src, at, cols=('1d1240', '35206e', 'ff2f8e', '5a1a8a')):
    """Cubes that run out of one place and build something up in another: go(f, t0, t1)."""
    g = random.Random(seed)
    M = {c: Wd.m('b_' + c, c, 27 if c == 'ff2f8e' else 22) for c in cols}
    me = {c: serpent.boxes(f'pour{seed}_{c}', [(c, (0, 0, 0), (1, 1, 1), None)], M) for c in cols}
    L = []
    for i in range(n):
        w = g.random()
        L.append((serpent.put(f'pour{seed}_{i}', me[cols[g.randrange(len(cols))]], False), w, Vector((g.gauss(0, .17) * (1.3 - .5 * w), g.gauss(0, .12), .05 + 1.65 * w)), g.uniform(.05, .17), g.uniform(0, 1), Vector((g.uniform(-2.5, 2.5), g.uniform(-2, 2), g.uniform(-.5, 2.0)))))

    def go(f, t0, t1, gone=1e9):
        for o, w, p, z, r, b in L:
            a = t0 + (t1 - t0) * (.72 * w + .28 * r) - 9
            u = min(1, max(0, (f - a) / 13))
            e = u * u * (3 - 2 * u)
            s0, s1 = Vector(src(f) if callable(src) else src), Vector(at) + p
            c = s0.lerp(s1, e) + b * math.sin(math.pi * e)
            k = z * (1 - min(1, max(0, (f - gone) / 7)))
            o.hide_render = u <= 0 or k < .004
            o.matrix_world = Matrix.Translation(c) @ Matrix.Rotation(r * 9 * (1 - e), 4, 'XYZ'[int(r * 99) % 3]) @ Matrix.Scale(max(.004, k), 4)
    return go


def sling(Ba, P):
    """The baton across his back, out of the way of his fists. P: anything with .t (a Toon)."""
    a, b, M = bone(P, 'Spine2' if any(x.name.endswith('Spine2') for x in P.t.arm.pose.bones) else 'Spine1')
    R_ = P.t.root.matrix_world.to_3x3().normalized()
    back = R_ @ Vector((0, 1, 0))                                  # the memes look down their own -y
    Ba.at(a.lerp(b, .5) + back * .27, R_ @ Vector((.62, .05, .78)), .9)


class Motes:
    """Loose cubes that never quite settle on what the Glitch has built."""

    def __init__(s, n=22, seed=5):
        g = random.Random(seed)
        M = {c: Wd.m('b_' + c, c, 27) for c in ('ff2f8e', '37e0ff')}
        me = {c: serpent.boxes('mote_' + c, [(c, (0, 0, 0), (1, 1, 1), None)], M) for c in M}
        s.L = [(serpent.put(f'mote{i}', me['37e0ff' if i % 4 == 0 else 'ff2f8e'], False), g.uniform(0, 6.28), g.uniform(.38, .75), g.uniform(.1, 1.9), g.uniform(.025, .075), g.uniform(.5, 1.6)) for i in range(n)]

    def go(s, p, f, k=1.0):
        for o, a, r, z, w, v in s.L:
            q = f // 2 * 2
            on = (int(q * .5 + a * 9) % 5) != 0
            o.hide_render = not on or k <= 0
            an = a + .11 * v * q
            o.matrix_world = Matrix.Translation(Vector(p) + Vector((math.cos(an) * r, math.sin(an) * r, z + .1 * math.sin(q * .2 + a)))) @ Matrix.Rotation(an, 4, 'Z') @ Matrix.Scale(w * k if k > 0 else .01, 4)


# ================================================================================================ Moon Brawl
@shot(67, 'moon')
def moon1():
    """A platform in front of a giant moon. He lands; the Glitch hangs over it, runs out like sand - and the sand stands up and grins."""
    O, g = Wd.moonstage()
    P, T = Pepe('grit'), Meme('troll', 2)
    S = Serpent(R=3.1, n=52, seed=3)
    way = curve([(-70, 84, -20), (-46, 70, 10), (-18, 56, 24), (14, 48, 26), (30, 40, 17), (21, 28, 9), (9, 21, 9.5), (4.4, 14, 7.2)])
    T.t.face('grin') if 0 else None
    Ba, Mo = Baton(), Motes()
    sand = pour(300, 4, (4.0, 11.5, 6.4), (1.6, 0, 0))
    G.lights((215, 40), (20, 30), (110, 5))

    def draw(f):
        q = f // 2 * 2
        if f < 9:
            P.act('fall' if 'fall' in poses.POSES['pepe'] else 'land', (-1.9, 0, 3.6 * (1 - f / 9) ** .8), 90, face='shock')
        elif f < 22:
            P.act('land', (-1.9, 0, 0), 90, face='grit')
        else:
            P.act('guard' if q % 8 < 4 else 'guard2', (-1.9, 0, 0), 90, face='grit')
        k = smooth((f - 42) / 8)
        T.act('idle', 8 + q * .5, (1.6, 0, 0) if f > 41 else (0, 0, -60), 270 - 28 * smooth((f - 50) / 8), turn={'Head': (8 - 12 * k, 0, 0), 'Spine': (4, 0, 0)})
        S.go(way, way.length - 3.5 - 16 * (1 - smooth(f / 26)), f, jaw=.2 + .75 * smooth((f - 12) / 10), look=(1.6, 0, 1), shake=1.3)
        sand(f, 20, 46, 46)
        sling(Ba, P)
        Mo.go((1.6, 0, 0), f, smooth((f - 44) / 6))
        e = f / 66
        return dict(cam=(Vector((-.9 + .9 * e, -8.6 + 2.6 * smooth(f / 60), .75 + .25 * e)) + shake(f, .05 * math.exp(-max(0, f - 9) / 3) if f >= 9 else 0), (.35 - .2 * e, 3, 3.1 - 1.35 * smooth(f / 60)), 21, 5 - 6 * e), look=dict(enter(f, 67, a=6, b=1, go=False)), focus=7)
    return draw, O


@shot(33, 'moon')
def moonvs():
    """The fighting game's own screen: two portraits, racing lines, VS."""
    P, T, Ba, Mo = Pepe('grit'), Meme('troll', 2, face='grin'), Baton(), Motes()
    G.lights((215, 30), (40, 40), (120, 10))

    def draw(f):
        q = f // 2 * 2
        i = 1 - smooth(f / 7)
        P.act(dict(clip=('ready', 6), aims=B.arm(B.LA, (.35, -.75, -.45), (-.1, -.6, .8)) + B.arm(B.RA, (-.45, -.35, -.75), (.2, -.85, .35)) + poses.WIDE, turn={'Spine': (8, 0, 10), 'Head': (-6, 0, 2 * math.sin(q / 5))}), (-1.05 - 3 * i + .004 * f, 0, 0), 148, face='grit')
        T.act('idle', 8 + q * .5, (1.05 + 3 * i - .004 * f, .05, 0), 214, aims=B.arm(B.RA, (-.35, -.75, -.45), (.1, -.6, .8)) + B.arm(B.LA, (.45, -.35, -.75), (-.2, -.85, .35)), turn={'Spine': (8, 0, -8), 'Head': (2, 0, 0)})
        sling(Ba, P)
        Mo.go((1.05 + 3 * i - .004 * f, .05, .3), f)
        return dict(cam=((0, -5.2, 1.25), (0, 0, 1.36), 42, 0), look=dict(vs=dict(age=f), hud=[dict(kind='names', na='PEPE', nb='GLITCH', age=f)], white=max(0, 1 - abs(f - 7) / 3) * .7 if 5 < f < 11 else max(0, (f - 29) / 4)), focus=0)
    return draw, []


def moonfight(name, n, cam, hp, t0, shadow=True):
    """One reviewed duel on the stage. cam(f, middle) -> (camera, target, lens, roll); hp(n) -> (pepe, before, glitch, before)."""
    O, g = Wd.moonstage()
    S, R, show, hits = duel(name)
    G.lights((215, 40), (20, 30), (110, 5))
    Bu = [Wd.Burst(26, SPLASH, seed=30 + i, size=(.03, .13), name=f'h{i}', grav=5) for i in range(5)]
    HL = sorted(S.HITS)
    Ba, Mo = Baton(), Motes()

    def draw(f):
        show(f)
        ms = hits(f)
        kick = sum(math.exp(-a / 1.5) for p, a, w in ms)
        for i, h in enumerate(HL):
            b = Bu[i % 5]
            if 0 <= f - h < 12 and not any(0 <= f - j < f - h for j in HL[i + 5:i + 6]):
                p = next((Vector(p) for p, a, w in hits(f, 13) if a == f - h), None)
                if p is not None and S.HITS[h][0] == 'pepe':
                    b.go(p, f - h, v=6, drag=2, life=12)
                    b.used = f
        for b in Bu:
            if getattr(b, 'used', None) != f:
                b.go((0, 0, -50), -1)
        show(f)
        pp = [Vector(S.fighter(w)['pos'](f) if callable(S.fighter(w)['pos']) else S.fighter(w)['pos']) for w in ('pepe', 'troll')]
        mid = (pp[0] + pp[1]) / 2
        sling(Ba, R['pepe'])
        Mo.go(pp[1], t0 + f)
        c, a, l, r = cam(f, mid)
        a_, a1, b_, b1 = hp(f)
        return dict(cam=(Vector(c) + shake(f, .03 * kick), a, l, r + 1.2 * kick), look=dict(marks=FX(ms), zoom=.02 * kick, hud=[dict(kind='bars', na='PEPE', nb='GLITCH', a=a_, a1=a1, b=b_, b1=b1, time=99 - (t0 + f) // 8)] + extra(f)), focus=4)
    extra = lambda f: []
    return draw, O, S


def drain(H, who, v0, step):
    """Health after the blows so far, and the white ghost that follows it."""
    def hp(f):
        t = [h for h in sorted(H) if H[h][2] == who]
        v = v0 - step * sum(h <= f for h in t)
        w = v0 - step * sum(smooth((f - h - 5) / 6) for h in t if h <= f)
        return max(.03, v), max(.03, w)
    return hp


@shot(44, 'moon')
def moon2():
    """ROUND 1: toe to toe, too fast for the eye."""
    box = {}
    def hp(f):
        return box['p'](f) + box['t'](f)
    def cam(f, m):
        e = f / 43
        a = math.radians(-20 + 46 * smooth(e))
        return m + Vector((math.sin(a) * 4.3, -math.cos(a) * 4.3, 1.0 - .35 * e)), m + Vector((0, 0, 1.18)), 27, 6 - 12 * e
    draw, O, S = moonfight('c7c', 44, cam, hp, 0)
    box['p'], box['t'] = drain(S.HITS, 'pepe', 1.0, .05), drain(S.HITS, 'troll', 1.0, .07)

    def d2(f):
        r = draw(f)
        r['look']['hud'].append(dict(kind='word', t='FIGHT!', age=f, n=12, y=745, size=190))
        return r
    return d2, O


@shot(45, 'moon')
def moon3():
    """It is everywhere at once: gone, behind him, gone, above him."""
    box = {}
    def hp(f):
        return box['p'](f) + box['t'](f)
    K_ = [(0, (-2.6, -3.2, 1.0), 24, 5), (9, (2.9, -2.9, .5), 24, -8), (19, (-.6, -4.0, 2.6), 27, 7), (29, (2.4, -3.0, .45), 22, -9), (38, (-1.5, -3.9, .9), 26, 4)]
    def cam(f, m):
        t, c, l, r = next(k for k in reversed(K_) if f >= k[0])
        u = (f - t) / 10
        return Vector(c) * (1 - .10 * u), (.05, 0, 1.15), l, r * (1 - .4 * u)
    draw, O, S = moonfight('c9a', 45, cam, hp, 44)
    box['p'], box['t'] = drain(S.HITS, 'pepe', .62, .05), (lambda f: (.45, .45))
    sm = [Wd.Burst(34, [('1d1240', 0), ('35206e', 0), ('ff2f8e', 1)], seed=60 + i, size=(.05, .2), name=f'tp{i}', grav=-1, up=1, spread=.5) for i in range(4)]
    T_ = [(k[0], k[2]) for k in S.SHEET['troll']]
    J = [(t1, a, b) for (t0, a), (t1, b) in zip(T_, T_[1:]) if (Vector(a) - Vector(b)).length > 1.9]       # where it jumps: a puff of cubes at both ends

    def d2(f):
        r = draw(f)
        on = [j for j in J if 0 <= f - j[0] < 8][-2:]
        for i in range(4):
            j = on[i // 2] if i // 2 < len(on) else None
            sm[i].go(Vector(j[1 + i % 2]) + Vector((0, 0, 1.0)) if j else (0, 0, -50), f - j[0] if j else -1, v=5, drag=3, life=8)
        return r
    return d2, O


@shot(55, 'moon')
def moon4():
    """The baton answers. One uppercut from the floor: K.O."""
    box = {}
    def hp(f):
        return (.14, .14, .45 if f < 7 else .0001, .45 if f < 12 else max(.0001, .45 * (1 - smooth((f - 12) / 12))))
    def cam(f, m):
        if f < 7:
            return Vector((-2.3 + .1 * f, -2.5, .35)), (-.1, 0, 1.0), 26, -8
        e = (f - 7) / 47
        u = smooth((f - 24) / 26)
        return Vector((1.6 - .9 * e, -3.3 - 1.3 * u, .40)), (.25 + .5 * u, .2 * u, 1.35 + 1.9 * u), 21, 10 - 12 * smooth(e)
    draw, O, S = moonfight('c16', 55, cam, hp, 89)
    Bb = Wd.Burst(170, SPLASH + [('3dff7a', 1)], seed=77, size=(.05, .35), up=1.4, grav=6)

    def d2(f):
        r = draw(f)
        Bb.go((.45, 0, 1.6), f - 7, v=12, bias=(2, 2, 6), drag=1.4)
        L = r['look']
        i = f - 7
        L.update(invert=1.0 if i in (0, 1) else 0, duo=('0d0828', 'fff0d0', 'ff2f6e') if i in (2, 3, 4) else None, rays=.5 * math.exp(-max(0, i) / 8) if i >= 0 else 0, raycol='8cffb0', aim=(.4, 0, 1.5), **enter(f, 55, a=1, b=5))
        L['hud'].append(dict(kind='word', t='K.O.', age=f - 24, n=40, y=430, size=270, rot=-7))
        return r
    return d2, O


# ================================================================================================ Temple Rush
@shot(89, 'jungle')
def temple1():
    """Down the causeway with the explorer and the jaguar; columns go over like skittles behind them; over the gap."""
    O, g = Wd.temple()
    P, Ba = Pepe('grit'), Baton()
    V = .20
    Y0 = 30
    jag = lambda q: (Vector((2.3 - .9 * smooth((q - 40) / 20), Y0 - 1.6 - V * 1.05 * q + .5, 2.2 * math.sin(math.pi * min(1, max(0, (q - 46) / 20))))), 180, -18 * math.cos(math.pi * min(1, max(0, (q - 46) / 20))) if 46 < q < 66 else 0, 0)
    L = crowd([dict(uid='explorer_run', h=1.75, yaw=-90, clip=None, way=lambda q: (Vector((-1.7, Y0 + .7 - V * q, 0)), 180, 8, 0)), dict(uid='o/tr_jaguar', h=1.15, yaw=-90, clip='preset:quadruped:walk', fps=80, way=jag)])
    ex = L[0][0]
    if ex.acts:
        L[0][1]['clip'] = next(iter(ex.acts))
    S = Serpent(R=2.3, n=46, seed=3)
    G.lights((212, 50), (25, 34), (110, 15))
    Bu = [Wd.Burst(80, [('a8a07a', 0), ('7e805a', 0), ('ffc83a', 0), ('ff2f8e', 1), ('37e0ff', 1)], seed=40 + i, size=(.12, .8), name=f'cl{i}', floor=0) for i in range(4)]

    def draw(f):
        q = f // 2 * 2
        y = Y0 - V * q
        back = smooth((f - 20) / 5) * (1 - smooth((f - 34) / 5))
        run(P, q, (.25 + .3 * math.sin(q / 9), y, 0), 180, face='shock' if 20 < f < 40 else 'shout' if f > 62 else 'grit', lean=(16, 0, 0), head=(-10, 0, 55 * back), v=1.5)
        Ba.hold(P, (-.2, -.3, .9))
        step_crowd(L, f)
        yf = Y0 - V * f
        way = lambda s: Vector((3.9 * math.sin(s / 10), 100 - s, 4.6 + 2.0 * math.sin(s / 6.3)))
        S.go(way, 100 - (yf + 11.5 - 3.5 * smooth(f / 80)), f, jaw=.4 + .5 * (.5 + .5 * math.sin(f * .33)), shake=1.4)
        for i, b in enumerate(Bu):
            a = 8 + 20 * i
            b.go(((-1) ** i * 4.6, Y0 - V * a + 10.5, 3.0), f - a, v=12, bias=((-1) ** i * -5, -6, 2))
        e = f / 88
        k = sum(.07 * math.exp(-(f - a) / 5) for a in (8, 28, 48, 68) if f >= a)
        return dict(cam=(Vector((-.7 + 1.9 * e, yf - 3.9 + .3 * math.sin(f / 15), .55 + .35 * e)) + shake(f, .012 + k), (.1, yf + 3, 2.25), 18, -7 + 12 * e), look=dict(enter(f, 89, a=6, b=7), held=1, zoom=.018, aim=(0, yf + 8, 3)), focus=4)
    return draw, O


# ================================================================================================ Chicken Shooter
@shot(33, 'dune')
def chick():
    """Nobody planned this: Pepe on a giant chicken, a hundred more on both sides, the cowboy holding his hat."""
    O, h = Wd.dunes()
    P, Ba = Pepe('shout'), Baton()
    g = random.Random(3)
    SP = [(0, 0, 2.3)] + [(s * (1.5 + 1.25 * (i // 2)) + g.uniform(-.3, .3), g.uniform(-.6, 4.5) + .5 * (i // 2), g.uniform(.7, 1.15)) for i in range(11) for s in ((-1, 1)[i % 2],)]
    C = [Gu.Guest('o/chicken', h=k, idm=3 + i % 9, smooth=3) for i, (x, y, k) in enumerate(SP)]
    L = crowd([dict(uid='cowboy', h=1.7, yaw=-90, clip='preset:biped:idle', at=(-3.1, -38, 0), to=150)])
    S = Serpent(R=2.6, n=40, seed=3)
    G.lights((215, 30), (20, 22), (110, 10))
    Fe = Wd.Burst(70, [('ffffff', 0), ('fff2e0', 0), ('ffd76a', 1)], seed=7, size=(.05, .18), floor=None, up=1.4, grav=1.5)
    V = .30
    Y0 = -24

    def draw(f):
        q = f // 2 * 2
        y = Y0 - V * f
        for i, (x, dy, k) in enumerate(SP):
            w = (q * .55 + i * 1.7)
            z = h(x, y + dy) + .22 * k * abs(math.sin(w))
            C[i].place((x + .1 * math.sin(w), y + dy, z), 180, 9 * math.sin(w * 2), 9 * math.cos(w))
        w = q * .55
        seat = Vector((0, y + .25, h(0, y) + .22 * 2.3 * abs(math.sin(w)) + 1.62))
        A_ = B.arm(B.RA, (-.50, -.10, .75), (-.25, -.2, .95)) + B.arm(B.LA, (.35, -.75, -.45), (.05, -.9, -.35)) + [('LeftUpLeg', (.80, -.45, -.35)), ('LeftLeg', (.15, -.1, -.98)), ('RightUpLeg', (-.80, -.45, -.35)), ('RightLeg', (-.15, -.1, -.98))]
        P.act(dict(clip=('ready', 6), aims=A_, turn={'Spine': (10 + 6 * math.sin(w * 2), 0, 0), 'Head': (-12, 0, 0)}), tuple(seat - Vector((0, 0, .62))), 180, face='shout')
        Ba.hold(P, (-.3, .1, 1))
        L[0][1]['at'] = (-3.1, y - 1.2, h(-3.1, y - 1.2))
        step_crowd(L, f)
        S.go(lambda s: Vector((3.5 * math.sin(s / 11), 60 - s, 5 + 2.0 * math.sin(s / 9))), 60 - (y + 17 - 4 * f / 32), f, jaw=.5 + .4 * math.sin(f * .4))
        Fe.go((0, y + 1.5, 2), f % 16, v=6, drag=1.5)
        e = f / 32
        return dict(cam=(Vector((3.9 - 1.5 * e, y - 5.2 + .4 * e, h(0, y - 6) + 1.45)) + shake(f, .03), (0, y + 2, h(0, y) + 1.75), 21, 8 - 14 * e), look=dict(enter(f, 33, a=4, b=4), held=1, zoom=.02, aim=(0, y + 10, 3)), focus=5)
    return draw, O


# ================================================================================================ Ember Keep
@shot(89, 'ember')
def ember1():
    """The keep's champion is ten metres tall and does not like visitors. Lucky for him, it hates that thing more."""
    O, go = Wd.embers()
    P, Ba = Pepe('shock'), Baton()
    L = crowd([dict(uid='ae_Big_Demon', h=8.5, clip='Idle', at=(4.0, 7.5, 0), to=215, smooth=2)])
    dm = L[0][0]
    S = Serpent(R=2.4, n=46, seed=3)
    way = curve([(-60, 60, 30), (-40, 46, 24), (-22, 36, 20), (-12, 26, 15), (-9, 17, 9), (-6, 9.5, 5.5), (-2.0, 6.2, 5.0)])
    G.lights((205, 30), (20, 20), (120, 5))
    HIT = 44
    Bu = Wd.Burst(190, DIGI + FIRE[:3], seed=12, size=(.1, .7), up=1)
    Em = Wd.Burst(60, [('ff7a1e', 1), ('ffd04a', 1)], seed=3, size=(.04, .14), grav=-2.5, floor=None, up=1)

    def draw(f):
        q = f // 2 * 2
        go(f)
        dm.sleep(True)
        if q < 30:
            dm.pose('Idle', q / 24)
        else:
            dm.pose('Punch', max(0, (q - 30) / 24 * .80), loop=False) if q < 62 else dm.pose('Idle', (q - 62) / 24)
        dm.place((4.0 - 1.2 * smooth((f - 34) / 10), 7.5 - .6 * smooth((f - 34) / 10), 0), 215 + 62 * smooth((f - 20) / 12))
        dm.sleep(False)
        b = f - HIT
        if f < HIT:
            u = way.length - 22 + 21 * smooth(f / HIT) ** 1.5
        else:
            u = way.length - 1 - 24 * (1 - math.exp(-b / 7))
        S.go(way, u, f, jaw=.3 + .65 * smooth((f - 16) / 10) if b < 0 else .9, look=(-1, -6, 1.2) if b < 0 else (-20, 20, 22), shake=1.4 + 3 * math.exp(-max(0, b) / 8) * (b >= 0))
        Bu.go((-1.2, 5.6, 5.2), b, v=18, bias=(-9, 0, 4), drag=1.1)
        Em.go((0, 3, .2), f + 20, v=5, drag=.4)
        d = smooth((f - HIT + 4) / 5)
        P.act('crouch' if f > HIT - 5 else 'land' if f < 9 else B.pz('idle', 10 + q * .5, B.IDLE, (-26 * smooth((f - 9) / 8), 0, 0), (-6, 0, 0)), (-.6, 0, 0), 10 + 20 * d, face='shock')
        Ba.hold(P, (-.3, 0, 1))
        e = f / 88
        k = .16 * math.exp(-max(0, b) / 6) if b >= 0 else .05 * abs(math.sin(f * .2)) * smooth((f - 20) / 20)
        iv = b in (0, 1)
        return dict(cam=(Vector((-2.3 + 1.6 * e, -4.9 + .7 * e, .5)) + shake(f, k), (.35 - .4 * smooth(f / 50), 4, 3.55 + .3 * e), 16.5, -7 + 12 * e), look=dict(enter(f, 89, a=6, b=7), invert=1.0 if iv else 0, duo=('140824', 'ffe0b0', 'ff5a1e') if b in (2, 3) else None, rays=.45 * math.exp(-max(0, b) / 7) if b >= 0 else 0, raycol='ffd76a', aim=(-1.2, 5.6, 5.2)), focus=5)
    return draw, O
