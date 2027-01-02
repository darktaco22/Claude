# The battlefield, read by film.py into its own names. Blows come from Episode 1's reviewed duel c5b (see ../memetrix3/fights/ep1_troll.py), moved here as they are.
import arena  # noqa: E402
HOLE = Vector((0, 21, 25))                                          # where the net opens: over the north wall
LIGHT = [o for o in ('mall_wall', 'mall_cap', 'mall_dark', 'mall_ban', 'mall_gold', 'mall_purple', 'mall_rock', 'mall_road', 'mall_hole', 'mall_fire', 'mall_fire2')]
HX = lambda h: [int(h[i:i + 2], 16) for i in (0, 2, 4)]
MIXC = lambda a, b, u: '%02x%02x%02x' % tuple(int(p + (q - p) * u) for p, q in zip(HX(a), HX(b)))


def weather(u):
    """Noon to storm: the light of the net takes the arena over."""
    from looks import L as LK
    a, b = LK['war'], LK['storm']
    o = {k: MIXC(a[k], b[k], u) for k in ('amb', 'key', 'rim', 'fill', 'edge')}
    o['haze'] = (MIXC(a['haze'][0], b['haze'][0], u), a['haze'][1] + (b['haze'][1] - a['haze'][1]) * u, a['haze'][2])
    return o


class Meme:
    """One of the game's memes with their own clips."""

    def __init__(s, uid, idm, scale=1.0, face=None, far=False):
        s.t, s.k = E.Toon(uid, (0, 0, 0), 180, scale, face=face, idm=idm), scale
        G.rich(s.t, .55)
        for o in s.t.meshes:                                       # the pen's copy of someone far away stays coarse: twelve fine ones need 9 GB
            G.proxy(o, 0 if far else 1, 2 if far else 4)

    def act(s, clip, f, pos, h, aims=(), turn=None, hips=(0, 0, 0), pitch=0, roll=0, sc=None):
        a0, a1 = s.t.clips[clip].frame_range
        fr = min(f, a1) if clip in K.ONE_SHOT else a0 + f % max(1, a1 - a0)
        A.put(s.t, A.key(s.t, clip, fr, aims, hips, turn))
        k = sc or (1, 1, 1)
        s.t.root.scale = tuple(s.k * q for q in k)
        A.place(s.t, pos, h, pitch, roll)


def duel(name='c5b', **kw):
    from duelmap import drawing
    os.environ.setdefault('ACTS', 'act_c,act_x,act_v3')
    import core
    S = core.make(name)
    R = {w: E.Rig(S.fighter(w, id=i + 1, **(kw if w == 'troll' else {})), i) for i, w in enumerate(('pepe', 'troll'))}
    for r in R.values():
        G.rich(r.t, .55)
        for o in r.t.meshes:
            G.proxy(o)

    def show(n):
        for p in (S.fighter(w) for w in S.SHEET):
            R[p['uid']].p = p
            R[p['uid']].pose(drawing(n, name))
        bpy.context.view_layer.update()

    def hits(n, keep=5):
        """World points of the blows of the last frames: [(point, age, attacker)]."""
        o = []
        for h, q in S.HITS.items():
            if 0 <= n - h < keep and q[1]:
                show(h)
                j = [Vector(v) for v in R[q[0]].joints()[q[1]]]
                o.append((list(j[0].lerp(j[1], .25) if 'Hand' in q[1] else j[0]), n - h, q[0]))         # at the knuckles: the bone's tip lies behind the other's head
        show(n)
        return o
    return S, R, show, hits


def rising(n, seed, lo, hi, spread, top=27.0, center=(0, 21), lens=None, face=None):
    """Cubes the net pulls out of the world: they start on the grass and wind up into the hole. None ever comes between the lens and a face."""
    g = np.random.default_rng(seed)
    cols = ('c', 'p', 'w', 'y', 'g', 'v')
    MT = dict(c=Q.mat('r_c', '49e6ff', 27), p=Q.mat('r_p', 'ff4fb4', 27), w=Q.mat('r_w', 'ffffff', 27), y=Q.mat('r_y', 'ffc24a', 27), g=Q.mat('ar_cg', '86b94a', 22, grain=False), v=Q.mat('ar_cv', '7d7a9a', 22, grain=False))
    L = []
    for i in range(n):
        q = mall.Quads()
        z = g.uniform(lo, hi)
        q.box(cols[i % 6], (0, 0, -z / 2), (1, 0, 0), z, z, z)
        o = q.done(MT)[0]
        o.name = 'cube_%d' % i
        L.append((o, g.uniform(0, 6.28), spread * math.sqrt(g.uniform(.02, 1)), g.uniform(0, 1), g.uniform(-9, 9), g.uniform(.7, 1.4)))

    def way(a, r, z, s):
        w = min(1, z / top)
        rr, an = r * (1 - w) ** .8 + .4, a + 2.6 * w + .25 * s
        return Vector((center[0] * w + math.cos(an) * rr, center[1] * w + math.sin(an) * rr, .15 + z))

    near = [bool(lens) and min((way(a, r, 1.1 * s * s + .5 * s, s) - Vector(lens)).length for s in np.linspace(0, 2.4, 40)) < 1.5 + .0 for o, a, r, t0, sp, v in L]      # never through the lens
    if face:
        A, B = Vector(lens), Vector(face)
        off = lambda p: (p - A - (B - A) * min(1, max(0, (p - A).dot(B - A) / (B - A).length_squared))).length
        near = [b or min(off(way(a, r, 1.1 * s * s + .5 * s, s)) for s in np.linspace(0, 2.4, 90)) < .42 for b, (o, a, r, t0, sp, v) in zip(near, L)]

    def go(t, k):
        """t seconds of pull, k 0..1 how many of them have let go."""
        for i, (o, a, r, t0, sp, v) in enumerate(L):
            s = max(0, t - t0 * 1.6) * v
            z = 1.1 * s * s + .5 * s
            o.hide_render = i / n > k or z > top or s <= 0 or near[i]
            o.matrix_world = Matrix.Translation(way(a, r, z, s)) @ Matrix.Rotation(sp * s * .35, 4, 'XYZ'[i % 3])
    return L, go


def skyhole(c=HOLE, R=10.5):
    """The net, seen from below: turning rings of cubes, sheets of code, a white heart."""
    g = np.random.default_rng(8)
    MT = dict(code=Q.mat('ml_code', idm=27, tex='ml_code', alpha=True), code2=Q.mat('ml_code2', idm=27, tex='ml_code2', alpha=True), w=Q.mat('r_w', 'ffffff', 27), c=Q.mat('r_c', '49e6ff', 27), p=Q.mat('r_p', 'ff4fb4', 27), y=Q.mat('r_y', 'ffc24a', 27), d=Q.mat('r_dark', '1a1252', 27, grain=False), d2=Q.mat('r_dark2', '3a1c8a', 27, grain=False))
    T, NR, DZ = [], 7, 8.0
    for k in range(NR):                                            # a deep pipe: rings of cubes, walls of code between them, white at the far end
        q = mall.Quads()
        r, r1 = R * (1 - .07 * k), R * (1 - .07 * (k + 1))
        n = 46 - 3 * k
        for i in range(n):
            a = 2 * math.pi * i / n
            j = g.uniform(-.06, .06) * R
            s = R * (.10 - .005 * k) * g.uniform(.5, 1.25)
            q.box('cpwyc'[g.integers(0, 5)], (math.cos(a) * (r + j), math.sin(a) * (r + j), g.uniform(-1, 1) + DZ * k), (math.cos(a), math.sin(a), 0), s, s, s)
        for i in range(16):
            a = 2 * math.pi * (i + .5) / 16
            n_ = Vector((math.cos(a), math.sin(a), 0))
            x0, y0 = g.integers(0, 8) / 8, g.random()
            q.quad(('code', 'code2')[i % 2], n_ * r1 * .97 + Vector((0, 0, DZ * (k + .5))), n_.cross(Vector((0, 0, 1))), Vector((0, 0, 1)), r * .39, DZ, (x0, y0, x0 + .25, y0 + .10))
        O = q.done(MT)
        N = 40
        ring = lambda rr, z: [(math.cos(t) * rr, math.sin(t) * rr, z) for t in np.linspace(0, 6.2832, N, endpoint=False)]
        V = ring(r * 1.0, DZ * k) + ring(r1, DZ * (k + 1))
        F = [(i, (i + 1) % N, N + (i + 1) % N, N + i) for i in range(N)]
        if k == NR - 1:
            V += [(0, 0, DZ * NR)]
            o = Q.mesh('mall_heart', V[N:], [(N, (i + 1) % N, i) for i in range(N)], [(0, 0)] * (3 * N), MT['w'], False)
            O.append(o)
            V = V[:2 * N]
        o = Q.mesh('mall_disc', V, F, [(0, 0)] * (4 * N), MT['d' if k % 2 else 'd2'], False)
        T.append((O + [o], k))

    def go(s, f):
        for O, k in T:
            for o in O:
                o.hide_render = s < .02
                o.matrix_world = Matrix.Translation(c) @ Matrix.Rotation(math.radians(-52), 4, 'X') @ Matrix.Rotation(f * (.02 + .012 * k) * (-1) ** k, 4, 'Z') @ Matrix.Diagonal((max(s, .01), max(s, .01), 1, 1))
    return go


SKYHAZE = dict(emhaze=.12)


def army():
    """The memes of both sides, in lanes between the fire bowls (y 4 and 15): [(meme, side, lane, start x, i)]."""
    L = [('swordcat', -1, 6.1, 9.5, 1.0), ('bonk', -1, 9.6, 11.5, 1.0), ('pudgy', -1, 7.9, 12.2, .9), ('popcat', -1, 13.3, 9.0, 1.0), ('chillguy', -1, 11.5, 14.5, 1.0),
         ('floki', 1, 5.7, 10.0, 1.05), ('wojak', 1, 8.9, 11.0, 1.0), ('goat', 1, 12.6, 10.0, 1.1), ('ket', 1, 7.3, 13.5, .9), ('giga', 1, 10.7, 14.0, 1.15)]      # lanes between the fire bowls (y 4 and 15)
    return [(Meme(u, 3 + i, k, far=True), d, y, x, i) for i, (u, d, y, x, k) in enumerate(L)]


LINE = lambda i: 1.5 + .25 * (i % 3)                               # where each of them stops, facing the other side


@shot(89, 'war')
def war1():
    """Out of the net, down through the noon sky, into the middle of it: two armies run at each other, Pepe and the Troll are already trading blows."""
    O, M = arena.build()
    S, R, show, hits = duel()
    C = army()
    G.lights((205, 48), (35, 26), (120, 20))
    T0 = 50
    cam = [(0, (-16, -58, 74)), (16, (-9, -40, 40)), (34, (.6, -17, 8.5)), (48, (3.6, -5.6, 1.15)), (89, (-3.4, -5.0, .8))]
    at = [(0, (0, 2, 0)), (34, (1.2, 3, .6)), (48, (2.2, .6, 1.2)), (89, (-1.4, .6, 1.25))]

    def draw(f):
        n = f - T0
        for t, d, y, x, i in C:
            q = f
            X = max(LINE(i), x + 2.6 - .17 * q)
            go = X > LINE(i)
            t.act('run' if go else 'ready', q * 1.15 + i * 7, (d * X, y, 0), 90 if d < 0 else 270)
        x0 = [S.fighter(w)['pos'](0)[0] if callable(S.fighter(w)['pos']) else 0 for w in ('pepe', 'troll')]
        m = []
        if n < -3:                                                  # they come running too
            show(0)
            q = f
            for w, x, s, h in (('pepe', x0[0], -1, 90), ('troll', x0[1], 1, 270)):
                t = R[w].t
                a0, a1 = t.clips['run'].frame_range
                A.put(t, A.key(t, 'run', a0 + (q * 1.2) % (a1 - a0), (), (0, 0, 0), None))
                A.place(t, (x + s * .17 * (T0 - 3 - q), 0, 0), h)
        else:
            m = [(p, dict(age=a, col='8cff8a' if w == 'pepe' else 'ff5a8a', r=.34)) for p, a, w in hits(max(0, n))] if n >= 0 else (show(0), [])[1]
        kick = sum(math.exp(-k['age'] / 1.5) for p, k in m)
        e = smooth((f - 10) / 36)
        return dict(cam=(path(cam, f) + Vector((.05 * kick, 0, .03 * kick)), path(at, f), 17 + 6 * e, 16 * (1 - smooth(f / 44)) - 5 * smooth((f - 60) / 29) + 1.5 * kick), look=dict(SKYHAZE, marks=m, rays=.55 * (1 - smooth(f / 30)), zoom=.16 * (1 - smooth((f - 20) / 20)) + .03 * kick, white=max(0, 1 - f / 6)), focus=4 if f > 40 else 0)
    return draw, [o for o in O if o.name.split('.')[0] in LIGHT]


@shot(56, 'war')
def war2():
    """Close: something hums. The light turns, cubes lift off the grass round him, he looks up."""
    O, M = arena.build()
    P, C_ = Pepe('grit'), army()
    C, go = rising(90, 3, .04, .16, 3.2, center=(0, 0), lens=(.4, -2.4, .9))
    G.lights((205, 48), (35, 26), (120, 20))

    def draw(f):
        q = f // 2 * 2
        u, w = smooth((q - 12) / 14), smooth((f - 8) / 34)
        P.act(B.pz('ready', 6 + q * .4, (), (-34 * u, 0, 10 * math.sin(q / 9) * (1 - u)), (-8 * u, 0, 0)), (0, 0, 0), 196 - 8 * u, face='grit' if q < 12 else 'side' if q < 18 else 'shock')
        for t, d, y, x, i in C_:                                     # behind him the war stops: one after another they look up too
            v = smooth((q - 16 - 2.2 * i) / 12)
            t.act('ready', 88 + q * (1 - .8 * v) + i * 7, (d * LINE(i), y, 0), 90 if d < 0 else 270, turn={'Head': (-30 * v, 0, 0), 'Spine': (-7 * v, 0, 0)})
        go(max(0, f - 8) / 24, 1)
        arena.weather(w)
        G.lights((205, 48 + 30 * w), (35, 26), (120, 20))
        return dict(cam=((.55 - .25 * w, -2.55 + .35 * w, .95 - .1 * w), (-.05, 0, 1.28 + .12 * w), 27, 3 + 6 * w), look=dict(weather(w), chroma=.004 * w), focus=2.4)
    return draw, [o for o in O if o.name.split('.')[0] in LIGHT]


@shot(67, 'storm')
def war3():
    """From the grass behind them: the sky has a hole, and behind it is the net."""
    O, M = arena.build(storm=True)
    P, T = Pepe('shock'), Meme('troll', 2)
    hole, C_ = skyhole(), army()
    C, go = rising(170, 5, .12, .75, 17, lens=(.15, -7.0, .5))
    G.lights((180, 78), (20, 30), (120, 20))

    def draw(f):
        q = f // 2 * 2
        P.act(B.pz('idle', 10 + q * .5, B.IDLE, (-34, 0, 5 * math.sin(q / 8)), (-10, 0, 0)), (-.95, -3.6, 0), 8)
        T.act('idle', 8 + q * .5, (1.25, -2.9, 0), 350, turn={'Head': (-22, 0, 0), 'Spine': (-6, 0, 0)})
        for t, d, y, x, i in C_:                                     # the armies run for it
            g = max(0, q - 8 - 2 * (i * 7 % 10))
            if g <= 0:
                t.act('ready', 100 + q * .2 + i * 7, (d * LINE(i), y, 0), 90 if d < 0 else 270, turn={'Head': (-30, 0, 0), 'Spine': (-7, 0, 0)})
            else:
                t.act('run', g * 1.25 + i * 7, (d * (LINE(i) + .20 * g), y, 0), 270 if d < 0 else 90)
        hole(smooth((f + 4) / 26) * (1 + .03 * math.sin(f * .6)), f)
        go(f / 24 + .9, .25 + .75 * smooth(f / 40))
        e = f / 66
        return dict(cam=((.25 - .2 * e, -7.4 + .7 * e, .42), (.0, 2.0, 5.3 + .5 * smooth(f / 50)), 15.5, 5 - 8 * e), look=dict(held=1, aim=tuple(HOLE), zoom=.006 + .022 * e, emhaze=.22, rays=.06 + .14 * e), focus=5)
    return draw, [o for o in O if o.name.split('.')[0] in LIGHT]


@shot(67, 'storm')
def war4():
    """His feet leave the ground. The Troll waves. Then the net takes him."""
    O, M = arena.build(storm=True)
    P, T = Pepe('shock'), Meme('troll', 2)
    hole = skyhole()
    C, go = rising(140, 9, .08, .5, 9, lens=(0, -4.5, .7))
    tr, _ = rising(60, 21, .06, .24, 1)
    G.lights((212, 38), (8, 46), (120, 20))
    GO = 35

    def where(f):
        k = max(0, f - GO)
        w = min(1, (k / 29) ** 1.5)
        lift = .9 * smooth(f / 26) + .10 * math.sin(f / 3.4) * smooth((f - 8) / 12)
        r = 1.1 * math.sin(math.pi * w ** .7)
        a = k * .42
        return Vector((-.8 * (1 - w) ** 3 + r * math.sin(a), (HOLE.y + 6) * w ** 1.1, lift + (HOLE.z + 4.5 - lift) * w ** .92))

    def draw(f):
        q = f // 2 * 2 if f < GO else f
        k = max(0, q - GO)
        p = where(q)
        s = math.sin(q * .9)
        AM = [('LeftArm', (.75, -.15, -.1 + .6 * s)), ('RightArm', (-.75, -.15, -.1 - .6 * s)), ('LeftUpLeg', (.18, -.5 * s, -.85)), ('RightUpLeg', (-.18, .5 * s, -.85)), ('LeftLeg', (.05, .4 - .2 * s, -.85)), ('RightLeg', (-.05, .4 + .2 * s, -.85))]
        st = smooth(k / 8)
        if st > 0:                                                 # drawn out like taffy, arms first
            AM = [('LeftArm', (.25, -.05, 1)), ('RightArm', (-.25, -.05, 1)), ('LeftForeArm', (.05, 0, 1)), ('RightForeArm', (-.05, 0, 1)), ('LeftUpLeg', (.10, .1, -1)), ('RightUpLeg', (-.10, -.1, -1)), ('LeftLeg', (.02, .1, -1)), ('RightLeg', (-.02, .1, -1))]
        P.act(B.pz('idle', 10, AM, (-20 * st, 0, 12 * math.sin(q / 4) * (1 - st)), (0, 0, 0)), tuple(p), 190 + 14 * k, roll=6 * s * (1 - st))
        g = 1
        P.t.root.scale = (g * (1 - .22 * st), g * (1 - .22 * st), g * (1 + .55 * st))
        wv = math.sin(q * .62)
        up = smooth((q - 12) / 10)
        T.act('idle', 8 + q * .5, (1.15, .35, 0), 205, aims=[('RightArm', (-.75, -.15, -.6 + 1.15 * up)), ('RightForeArm', (-.25 + .5 * wv * up, -.15, -.8 + 1.75 * up))] if up > 0 else (), turn={'Head': (-24 * smooth((q - 8) / 20) - 14 * st, 0, 12), 'Spine': (-4, 0, 0)})
        hole(1 + .03 * math.sin(f * .6), 67 + f)
        go(f / 24 + 2.2, 1)
        for i, (o, a, r, t0, sp, v) in enumerate(tr):                # cubes shed along his way
            b = GO + 2 + i * .45
            o.hide_render = f < b
            c = where(b) + Vector((math.cos(a), math.sin(a), 0)) * (.25 + .05 * (f - b)) * r + Vector((0, 0, .05 * max(0, f - b) ** 1.5))
            o.matrix_world = Matrix.Translation(c) @ Matrix.Rotation(sp * (f - b) * .03, 4, 'XYZ'[i % 3])
        e = smooth((f - GO + 2) / 13)
        v = max(0, f - 48) / 19                                      # and the camera goes in after him
        v = v ** 2.6
        c0, a0 = Vector((.15 - .3 * smooth(f / 40), -4.7 + .5 * smooth(f / 40), .62)), Vector((.05 * (1 - e), .3 + 3.2 * e, 1.35 + .25 * smooth(f / 30) + e * 3.7))
        ax = Vector((0, math.cos(math.radians(38)), math.sin(math.radians(38))))      # the axis of the pipe
        c1 = HOLE + ax * 8
        cm = c0.lerp(c1, v)
        return dict(cam=(cm, cm + (a0 - c0).normalized().lerp(ax, smooth(v * 1.6)) * 10, 21 - 5 * e - 2 * v, -4 + 10 * smooth(f / 60) + 30 * v), look=dict(held=.9, aim=tuple(HOLE + ax * 50), zoom=.006 + .05 * e + .08 * v, emhaze=.22, rays=.08 + .34 * e, white=.9 * max(0, v - .55) / .45, chroma=.002 + .006 * e), focus=5)
    return draw, [o for o in O if o.name.split('.')[0] in LIGHT]


@shot(78, 'net')
def fall():
    """In the pipe: he tumbles through the net, covers and code racing past."""
    base, sets = ride()
    P = Pepe('shock')
    G.lights((200, 40), (20, 30), (120, 0))

    def draw(f):
        d = base(40 + f)
        loc, at = Vector(d['cam'][0]), Vector(d['cam'][1])
        t = (at - loc).normalized()
        r = t.cross(Vector((0, 0, 1))).normalized()
        u = r.cross(t)
        q = f
        k = smooth(f / 20)
        s = math.sin(q * .55)
        dist = 2.75 + .7 * k + 5 * smooth((f - 60) / 18)
        p = loc + t * dist + r * (.15 * dist * math.sin(f / 9.5)) + u * (.07 * dist * math.cos(f / 7.3) - .04 * dist)       # where his belly should be
        AM = [('LeftArm', (.8, -.2, .5 + .3 * s)), ('RightArm', (-.8, -.2, .2 - .3 * s)), ('LeftUpLeg', (.35, -.5 - .2 * s, -.7)), ('RightUpLeg', (-.35, .2 + .2 * s, -.8)), ('LeftLeg', (.1, .5, -.8)), ('RightLeg', (-.1, .6, -.6))]
        h = math.degrees(math.atan2(-t.x, -t.y))
        P.act(B.pz('idle', 10, AM, (-10 + 8 * s, 0, 14 * math.sin(f / 5)), (0, 0, 0)), tuple(p), h + 26 * math.sin(f / 8), face='shock' if f % 22 > 3 else 'hurt', pitch=18 * math.sin(f / 10), roll=f * 5.5 - 40)
        bpy.context.view_layer.update()
        P.t.root.location += p - (P.t.arm.matrix_world @ P.t.arm.pose.bones[next(q.name for q in P.t.arm.pose.bones if q.name.endswith('Hips'))].head)
        bpy.context.view_layer.update()
        lk = dict(d.get('look', {}))
        lk['white'], lk['held'] = smooth((f - 68) / 9), 1
        d['look'], d['focus'] = lk, 4
        return d
    return draw, sets
