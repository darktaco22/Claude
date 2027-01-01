# Third part of the long version, read by film.py after long2.py: the dark, the heroes of every game, the last fight, home.
def hall(path=None, r=8.0):
    """The concourse. path = points the camera or the beast passes: what hangs in the way (bridges, cases) is left out within r metres."""
    pts = [Vector(p) for p in path] if path else []

    def cut(c):
        c = Vector(c)
        if not pts or abs(c.z) < 2.5 and abs(c.x) < 6:                 # the promenade itself stays
            return False
        if abs(c.x) < 3.2 and min(abs(c.y - p.y) + abs(c.z - p.z) for p in pts) < r + 3:       # a cross bridge: its middle stands for all of it
            return True
        return min((c - p).length for p in pts) < r
    O, M = mall.build(cut=cut if pts else None)
    return keep(O)


YP = -30.0                                                         # where he lands in the dark; the promenade is x -4.4..4.4
DK = dict(blackout=(7, 400, .03))


def fallpose(s):
    return [('LeftArm', (.8, -.2, .5 + .3 * s)), ('RightArm', (-.8, -.2, .2 - .3 * s)), ('LeftUpLeg', (.35, -.5 - .2 * s, -.7)), ('RightUpLeg', (-.35, .2 + .2 * s, -.8)), ('LeftLeg', (.1, .5, -.8)), ('RightLeg', (-.1, .6, -.6))]


# ================================================================================================ the dark
@shot(44, 'dead')
def dark1():
    """Back in the hall, high up. It lies round the whole place, and shop after shop goes out. He falls past us."""
    O = hall()
    P, Ba = Pepe('shock'), Baton()
    S = Serpent(R=4.4, n=64, seed=3)
    G.lights((200, 30), (10, 26), (110, 5))
    way = lambda s: Vector((27 * math.sin(s / 29), -38 - 27 * math.cos(s / 29), 27 - .10 * s))
    D = Wd.Portal(R=2.2, col='ff6a1e', col2='ffd76a', seed=3)

    def draw(f):
        t = f / 24
        p = Vector((1.0, -44 + 1.5 * t, 46 - 7 * t - 6.5 * t * t))
        s = math.sin(f * .6)
        P.act(dict(clip=('run', 8), aims=fallpose(s), turn={'Spine': (-10, 0, 0), 'Head': (-24, 0, 10 * s)}), tuple(p), 190 + 2.2 * f, face='shock', pitch=-62 + 8 * s, roll=14 * math.sin(f / 6))
        Ba.hold(P, (-.2, 0, 1))
        S.go(way, 92 + 1.1 * f, f, jaw=.6, shake=1.2)
        D.go((1.0, -44, 49), 180, 1 - smooth((f - 8) / 8), f)
        e = f / 43
        return dict(cam=(p + Vector((.7 - 1.0 * e, -1.1 - .3 * e, 2.5 + .6 * e)) + shake(f, .03), p + Vector((.1, .7, -1.6)), 19, 12 - 30 * e), look=dict(enter(f, 44, a=6, go=False), blackout=(max(9, 120 * (1 - e) ** 1.5), 400, .05), chroma=.003 * e, held=1, zoom=.05, at=(.5, .5)), focus=4)
    return draw, O


@shot(45, 'dead')
def dark2():
    """The floor. The baton rolls away from his hand, and its light goes."""
    O = hall()
    P, Ba = Pepe('hurt'), Baton()
    G.lights((215, 40), (20, 30), (110, 5))
    Bu = Wd.Burst(60, [('6d5cff', 1), ('2c2468', 0), ('ffffff', 1)], seed=5, size=(.03, .16))

    def draw(f):
        q = f // 2 * 2
        if f < 6:
            P.act(dict(clip=('run', 8), aims=fallpose(.5), turn={'Head': (-20, 0, 0)}), (0, YP, 3.6 * (1 - f / 6)), 150, face='shock', pitch=30)
        else:
            a0, a1 = P.t.clips['die'].frame_range
            b = math.exp(-(q - 6) / 5) * abs(math.cos((q - 6) / 2.4))
            P.act(dict(clip=('die', a1 - 1)), (0, YP, -.20 + .22 * b), 150, face='hurt')
        u = smooth((f - 7) / 24)
        Ba.at((-.75 - .9 * u, YP - 1.2 - .9 * u, .09 + .35 * abs(math.sin(f * .55)) * math.exp(-max(0, f - 7) / 5)), (1, .35 + .5 * u, 0), 1 if f > 6 else 0, spin=f * .5)
        Bu.go((0, YP, .1), f - 6, v=7, drag=2)
        lv = (1 - smooth((f - 24) / 8)) * (1 if f < 20 else (.35 if (f // 2) % 3 == 1 else 1))
        for m_ in ('bn_g', 'bn_w'):
            tint(m_, ('3dff7a', 'ffffff')[m_ == 'bn_w'], .10 + .90 * lv)
        k = .14 * math.exp(-max(0, f - 6) / 4) if f >= 6 else 0
        e = f / 44
        return dict(cam=(Vector((-2.0 + .15 * e, YP - 4.3 + .3 * e, .38)) + shake(f, k), (-.6, YP, .75 - .2 * e), 27, 6 - 4 * e), look=dict(DK, pool=.75, aim=(-.4, YP, .4)), focus=3)
    return draw, O


def tint(name, col, k):
    """A lamp's strength: its painted colour times k. Works on every kind of paint the film uses."""
    for m_ in bpy.data.materials:
        if m_.name.split('.')[0] == name:
            for n_ in m_.node_tree.nodes:
                for i_ in n_.inputs:
                    if i_.type == 'RGBA' and not i_.is_linked:
                        key = f'{n_.name}|{i_.name}'
                        if key not in m_:
                            m_[key] = list(i_.default_value)
                        c = m_[key]
                        i_.default_value = (c[0] * k, c[1] * k, c[2] * k, 1)


@shot(89, 'dead')
def alone1():
    """One small light in an enormous dark. Then the dark opens its eyes."""
    O = hall()
    P, Ba = Pepe('side'), Baton()
    G.lights((180, 70), (20, 30), (110, 5))
    M = dict(e=Wd.m('gl_eye', 'ff2f6e', 28), w=Wd.m('gl_eyw', 'ffd0e0', 28))
    me = serpent.boxes('eyes', [('e', (-.42, 0, 0), (.5, .1, .15), serpent.ry(-.35)), ('e', (.42, 0, 0), (.5, .1, .15), serpent.ry(.35)), ('w', (-.38, -.04, 0), (.14, .1, .09), None), ('w', (.38, -.04, 0), (.14, .1, .09), None)], M)
    g = random.Random(6)
    EY = []
    for i in range(44):
        a, r = g.uniform(-1.25, 1.25), g.uniform(8, 38)
        p = Vector((math.sin(a) * r, YP + math.cos(a) * r, g.uniform(.5, 1 + r * .42)))
        EY.append((serpent.put(f'ey{i}', me, False), p, 34 + 40 * (i / 44) ** .8 + g.uniform(-2, 2), g.uniform(.6, 1.3) * (r / 15) ** .6, g.uniform(20, 60)))

    def draw(f):
        q = f // 2 * 2
        for m_, c in (('bn_g', '3dff7a'), ('bn_w', 'ffffff')):
            tint(m_, c, .10)
        up = smooth((q - 4) / 18)
        look = smooth((q - 46) / 8)
        P.act(B.pz('idle', 10 + q * .3, B.arm(B.LA, (.35, -.35, -.85), (.05, -.6, -.75)) + B.arm(B.RA, (-.35, -.35, -.85), (-.05, -.6, -.75)) + [('LeftUpLeg', (.25, -.80, -.55)), ('LeftLeg', (.02, .25, -.97)), ('RightUpLeg', (-.2, -.1, -.97)), ('RightLeg', (-.05, .95, -.25))], (34 - 46 * look, 0, 24 * look * math.sin((q - 50) / 9)), (22 - 16 * up, 0, 0), (0, 0, -.42)), (0, YP, 0), 168, face='side' if q < 46 else 'shock')
        Ba.hold(P, (-.9, -.35, .12))
        for o, p, t, k, bl in EY:
            v = smooth((f - t) / 3) * (0 if (f + bl * 3) % bl < 3 and f > t + 8 else 1)
            o.hide_render = v < .05
            o.matrix_world = Matrix.Translation(p + Vector((.1 * math.sin(f * .05 + bl), 0, .1 * math.sin(f * .07 + bl)))) @ Matrix.Diagonal((k, k, k * max(v, .05), 1))
        e = smooth(f / 88)
        return dict(cam=((.9 - .6 * e, YP - 10.5 + 6.1 * e, 4.2 - 3.3 * e), (0, YP + 1.0, 1.1 + .45 * e), 24, -3 + 4 * e), look=dict(DK, blackout=(5, 400, .02), pool=.85, aim=(0, YP, 1.0)), focus=4)
    return draw, O


@shot(67, 'dead')
def alone2():
    """It comes down to him, opens, and closes round him. He stands up anyway."""
    O = hall()
    P, Ba = Pepe('shock'), Baton()
    S = Serpent(R=3.0, n=46, seed=3)
    way = curve([(-50, 40, 30), (-30, 30, 26), (-8, 24, 19), (10, 12, 15), (11, -4, 12), (4, -14, 8.0), (.6, YP + 9.5, 4.6), (0, YP + 4.6, 2.9), (0, YP + 1, 2.3)])
    G.lights((180, 60), (355, 30), (110, 5))

    def draw(f):
        q = f // 2 * 2
        for m_, c in (('bn_g', '3dff7a'), ('bn_w', 'ffffff')):
            tint(m_, c, .10)
        st = smooth((q - 30) / 14)
        kneel = [('LeftUpLeg', (.25, -.80 + .8 * st, -.55 - .4 * st)), ('LeftLeg', (.02, .25 - .2 * st, -.97)), ('RightUpLeg', (-.2, -.1, -.97)), ('RightLeg', (-.05, .95 - .9 * st, -.25 - .7 * st))]
        P.act(B.pz('idle', 10 + q * .3, B.arm(B.LA, (.45, -.15, -.85), (.15, -.4, -.85)) + B.arm(B.RA, (-.50, -.15, -.80), (-.25, -.5, -.75)) + kneel, (-18 - 8 * st, 0, 0), (10 - 12 * st, 0, 0), (0, 0, -.42 * (1 - st))), (0, YP, 0), 4, face='shock')
        Ba.hold(P, (-.5, -.8, .1))
        S.go(way, way.length - 15 + 10.5 * smooth(f / 46) + 1.2 * smooth((f - 52) / 12), f, jaw=.15 + .85 * smooth((f - 20) / 24) - .25 * smooth((f - 56) / 9), look=(0, YP - 2, .8), shake=1.1)
        e = f / 66
        return dict(cam=(Vector((-.85 + .5 * e, YP - 3.4 + .5 * e, .62)) + shake(f, .018 * smooth((f - 20) / 20)), (.1, YP + 5, 2.35 - .2 * e), 20, -6 + 6 * e), look=dict(DK, blackout=(5, 400, .02), chroma=.004 * e, fade=.0), focus=3.5)
    return draw, O


@shot(21, 'dead')
def spark():
    """His hand, the dead baton. One green spark."""
    P, Ba = Pepe('grit'), Baton()
    G.lights((215, 30), (20, 30), (110, 5))
    Sp = Wd.Burst(30, [('3dff7a', 1), ('ffffff', 1)], seed=4, size=(.008, .03), floor=None, grav=1)

    def draw(f):
        on = f >= 9
        lv = .10 if not on else (1.0 if f < 11 else .35 if f < 13 else min(1, .5 + .06 * (f - 13)))
        for m_, c in (('bn_g', '3dff7a'), ('bn_w', 'ffffff')):
            tint(m_, c, lv)
        P.act(dict(clip=('ready', 6), aims=B.arm(B.RA, (-.30, -.30, -.85), (.45, -.85, .10)) + B.arm(B.LA, (.45, -.20, -.80), (.10, -.85, .05)), turn={'Head': (26 - 30 * smooth((f - 11) / 5), 0, -6), 'Spine': (4, 0, 0)}), (0, 0, 0), 185, face='side' if f < 11 else 'grit')
        hd = Ba.hold(P, (.96, -.06, .22), slide=.30)
        Sp.go(hd + Vector((.3, -.08, .08)), f - 9, v=2.2, drag=3)
        h_ = bone(P, 'Head')[0]
        e = f / 20
        return dict(cam=(h_ + Vector((.42 - .1 * e, -1.75 + .12 * e, -.12)), h_ + Vector((.02, 0, .08)), 33, 8 - 4 * e), look=dict(rays=.4 * math.exp(-max(0, f - 9) / 5) if on else 0, raycol='8cffb0', aim=tuple(hd + Vector((.3, 0, .05))), white=.25 if f == 9 else 0, pool=.8 if not on else .8 - .5 * min(1, (f - 8) / 6)), focus=1.6)
    return draw, []


# ================================================================================================ the heroes
@shot(45, 'glitch')
def save():
    """The jaws close - on a fist the size of a car."""
    O = hall()
    P, Ba = Pepe('shock'), Baton()
    L = crowd([dict(uid='ae_Big_Demon', h=7.0, clip='Punch', at=(-3, YP + 3, 0), to=90, smooth=2)])
    dm = L[0][0]
    S = Serpent(R=2.6, n=46, seed=3)
    way = curve([(50, 50, 30), (36, 30, 24), (22, 12, 17), (11, -4, 9.5), (4, -15, 5.6), (.9, YP + 7, 4.0), (.3, YP + 3, 3.2), (0, YP + .5, 2.8)])
    D = Wd.Portal(R=3.6, col='ff6a1e', col2='ffd76a', seed=3)
    G.lights((205, 34), (20, 30), (110, 5))
    HIT = 7
    Bu = Wd.Burst(200, DIGI + FIRE[:3], seed=12, size=(.06, .5), up=1)

    def draw(f):
        q = f // 2 * 2
        b = f - HIT
        D.go((-4.6, YP + 4.4, 3.7), 90, smooth((f + 4) / 7), f)
        dm.sleep(True)
        if q < 32:
            dm.pose('Punch', .30 + q / 24 * .9, loop=False)
        else:
            dm.pose('Idle', (q - 32) / 24)
        dm.place((-4.9 + 2.0 * smooth((f + 2) / 8), YP + 4.0, 0), 90 + 40 * smooth((f - 26) / 10))
        dm.sleep(False)
        u = way.length - 2.2 if b < 0 else way.length - 2.2 - 26 * (1 - math.exp(-b / 7))
        S.go(way, u, f, jaw=.75 - .4 * smooth(f / 6) if b < 0 else .95, look=(0, YP - 3, 1.5) if b < 0 else (30, 10, 26), shake=1 + 4 * (b >= 0))
        Bu.go((0, YP + 3.4, 3.4), b, v=17, bias=(10, 0, 3), drag=1.1)
        P.act('crouch' if f < 24 else 'guard', (0, YP, 0), 6, face='shock')
        Ba.hold(P, (-.4, .1, 1))
        e = f / 44
        k = .18 * math.exp(-max(0, b) / 6) if b >= 0 else 0
        return dict(cam=(Vector((1.9 - 1.0 * e, YP - 5.0 + .6 * e, .55)) + shake(f, k), (-.5 + .3 * e, YP + 4, 3.0), 18, 9 - 13 * e), look=dict(blackout=(14, 400, .10), invert=1.0 if b in (0, 1) else 0, duo=('140824', 'ffe0b0', '3dff7a') if b in (2, 3, 4) else None, rays=.5 * math.exp(-max(0, b) / 7) if b >= 0 else 0, raycol='ffd76a', aim=(0, YP + 3.4, 3.4)), focus=4)
    return draw, O


POPS = [('baton', 1.55, 'ualIdle_FoldArms_Loop', .25, 'BATON FACTORY', ('0c5a4a', '3dffa0', 'ffe27a'), 0), ('soldier', 1.85, 'ualPistol_Aim_Neutral', .2, 'WAR CITY', ('6a2a1e', 'ff8a3a', 'ffe27a'), 0), ('samurai', 1.95, 'ualSword_Regular_A', .15, 'BLADES', ('4a0810', 'ff3a24', 'ffe8d0'), 0), (AR + 'redhood', 1.3, 'wave', .3, 'ARCADIA', ('1a6a5a', '8adf6a', 'fff0b0'), 0),
        ('explorer_run', 1.75, None, .2, 'TEMPLE RUN' if 0 else 'TEMPLE', ('1f5a3a', 'ffc83a', 'b8ffb0'), -90), ('ae_Knight', 1.7, '1H_Melee_Attack_Chop', .2, 'EMBER KEEP', ('3a1a5a', 'ff7a1e', 'ffd04a'), 0), ('o/mr_imagine', 1.5, None, 0, 'MEME RACE', ('1a4aa8', '5fd4ff', 'ffffff'), 0), ('memes', 1, 'win', .5, 'MEME ROYALE', ('3a1a8a', 'ff4fb4', '4aff6a'), 0)]


def pop(i):
    uid, h, clip, t0, name, cols, yaw = POPS[i]

    def build():
        M_ = []
        if uid == 'memes':
            for u, x, y, k in (('giga', -1.05, .5, 1.15), ('troll', 1.0, .3, 1.0), ('popcat', 0, -.35, .95)):
                M_.append((Meme(u, 2 + len(M_), k), x, y))
        else:
            L = crowd([dict(uid=uid, h=h, yaw=yaw, clip=clip, at=(0, 0, 0), to=180)])
            if clip is None and L[0][0].acts:
                L[0][1]['clip'] = next(iter(L[0][0].acts))
        G.lights((215, 34), (40, 36), (120, 10))

        def draw(f):
            q = f
            if M_:
                for t, x, y in M_:
                    t.act('win', 20 + q * 2.2, (x, y, 0), 180 - 14 * x)
            else:
                g_, s = L[0]
                g_.sleep(True)
                if s['clip']:
                    g_.pose(s['clip'], t0 + f / 24)
                car = 'mr_' in uid
                g_.place((0, 0, 0), (180 + (-52 if car else 16 - 2.2 * f)), 0, 0)
                g_.sleep(False)
            z = 1 - .5 * math.exp(-f / 2.0)
            H_ = h if not M_ else 1.9
            e = f / 11
            d = 3.3 * H_ / 1.8 * (1.6 if 'mr_' in uid else 1)
            s_ = (-1) ** i
            return dict(cam=((s_ * .7, -d * (1.0 - .06 * e), H_ * .38), (0, 0, H_ * .62), 27, s_ * (9 - 3 * e)), look=dict(splash=dict(age=f, cols=cols, i=i), hud=[dict(kind='cap', t=name, age=f + 2, n=99, y=700, col=cols[2], size=96)], white=.8 * max(0, 1 - f / 2)), focus=0)
        return draw, []
    return build


for i_ in range(8):
    f_ = pop(i_)
    f_.__name__ = f'pop{i_ + 1}'
    shot(11 if i_ % 8 else 12, 'moon')(f_)
    SHOTS_ = globals().get('SHOTS')

CAST = [('soldier', 1.85, 'ualPistol_Idle_Loop', 0), ('samurai', 1.95, 'ualSword_Idle', 0), ('baton', 1.55, 'ualIdle_Loop', 0), (AR + 'redhood', 1.3, 'idle', 0), ('ae_Knight', 1.7, '2H_Melee_Idle', 0), ('o/tr_jaguar', 1.15, 'preset:quadruped:walk', -90), ('explorer_run', 1.75, None, -90), ('cowboy', 1.6, 'preset:biped:idle', -90), (AR + 'bunny', 1.35, 'idle', 0), ('soldier', 1.85, 'ualPistol_Idle_Loop', 0)]
RUNS = {'soldier': ('ualJog_Fwd_Loop', 34), 'samurai': ('ualSprint_Loop', 24), 'baton': ('ualSprint_Loop', 26), AR + 'redhood': ('walk', 56), AR + 'bunny': ('walk', 56), 'ae_Knight': ('Running_A', 30), 'o/tr_jaguar': ('preset:quadruped:walk', 72), 'cowboy': ('preset:biped:idle', 24)}


def heroes(places, head=0, running=0.0, pick=None, **kw):
    """The cast of the games at places [(x, y)], facing `head`; running = metres a frame."""
    L = []
    for i, (x, y) in enumerate(places):
        uid, h, clip, yaw = CAST[(pick[i] if pick else i) % len(CAST)]
        s = dict(uid=uid, h=h, clip=clip, yaw=yaw, t0=i * .41, **kw)
        if running and uid in RUNS:
            s['clip'], s['fps'] = RUNS[uid]
        a = math.radians(head)
        s['way'] = lambda q, x=x, y=y: (Vector((x + math.sin(a) * running * q, y + math.cos(a) * running * q, 0)), head, 8 if running else 0, 0)
        L.append(s)
    C = crowd(L)
    for g_, s in C:
        if s['clip'] is None and g_.acts:
            s['clip'] = next(iter(g_.acts))
    return C


@shot(89, 'hope')
def lineup():
    """Doors burn open all over the hall behind him; they come and stand with him, one game after another."""
    O = hall()
    P, Ba = Pepe('shock'), Baton()
    PL = [(-1.5, YP - 1.6), (1.55, YP - 1.5), (-2.9, YP - 2.0), (2.95, YP - 2.2), (-.75, YP - 3.0), (3.5, YP - 3.9), (.95, YP - 3.2), (-3.7, YP - 3.6)]
    L = heroes(PL)
    T, Gg = Meme('troll', 11), Meme('giga', 12, 1.15, far=True)
    dm = crowd([dict(uid='ae_Big_Demon', h=6.2, clip='Idle', at=(-1.2, YP - 9.5, 0), to=4, smooth=2)])
    g = random.Random(4)
    Ds = [(Wd.Portal(R=r, col=c, seed=3 + i), p, t) for i, (p, r, c, t) in enumerate([((-3.2, YP - 13, 3.0), 2.6, 'ff6a1e', 0), ((3.3, YP - 12, 2.6), 2.2, '3dff7a', 5), ((-13, YP - 20, 9), 3.4, '37e0ff', 10), ((13, YP - 18, 11), 3.4, 'ff4fb4', 15), ((-9, YP - 24, 18), 3.0, 'ffe27a', 22), ((9, YP - 26, 21), 3.0, '8a7cff', 28), ((0, YP - 27, 14), 3.6, 'ffffff', 34)])]
    G.lights((28, 34), (195, 26), (300, 8))

    def draw(f):
        q = f // 2 * 2
        step_crowd(L, f)
        step_crowd(dm, f)
        for i, (g_, s) in enumerate(L):                            # each of them walks the last metres out of the light into the line
            k = 1 - smooth((f - 2 - 5 * i) / 22)
            if k > 0:
                x, y = PL[i]
                g_.place((x, y - 7 * k, 0), 0, 0, 0)
        T.act('idle', 8 + q * .5, (-.55, YP - 1.0 - 5 * (1 - smooth((f - 30) / 16)), 0) if 0 else (4.0, YP - .9, 0), 350)
        Gg.act('ready', 8 + q * .5, (-4.0, YP - .8, 0), 8)
        for D, p, t in Ds:
            D.go(p, 0, smooth((f - t) / 9), f)
        up = smooth((q - 52) / 12)
        P.act(dict(clip=('ready', 6 + q * .3), aims=B.arm(B.RA, (-.40, -.25 * (1 - up), -.6 + 1.5 * up), (-.15, -.6 * (1 - up), .25 + .9 * up)) + B.arm(B.LA, (.45, -.15, -.75), (.25, -.55, .25)) + poses.WIDE, turn={'Spine': (2, 0, 6), 'Head': (-8 * up, 0, 34 * smooth((q - 16) / 8) * (1 - smooth((q - 40) / 8)))}), (0, YP, 0), 0, face='shock' if q < 30 else 'smile' if q < 50 else 'grit')
        Ba.hold(P, (-.1, -.1, 1))
        e = smooth(f / 88)
        a = math.radians(-34 + 52 * e)
        return dict(cam=((math.sin(a) * (4.0 + 1.6 * e), YP + math.cos(a) * (3.4 + 1.9 * e), .55 + .1 * e), (-.1, YP - 2.0, 1.75 + .5 * e), 20, 6 - 8 * e), look=dict(blackout=(20 + 70 * e, 400, .12), rays=.16 * up, raycol='8cffb0', aim=(-.3, YP, 2.4)), focus=4)
    return draw, O


@shot(67, 'hope')
def charge():
    """Everybody, straight at us."""
    O = hall()
    P, Ba = Pepe('shout'), Baton()
    V = .20
    PL = [(-1.5, YP - 1.4), (1.7, YP - 1.9), (-3.0, YP - 3.0), (3.2, YP - 3.3), (-.9, YP - 3.9), (2.3, YP - 5.2), (.7, YP - 4.3), (-2.4, YP - 5.6)]
    L = heroes(PL, 0, V)
    T, Gg = Meme('troll', 11), Meme('giga', 12, 1.15, far=True)
    dm = crowd([dict(uid='ae_Big_Demon', h=6.0, clip='Run', fps=20, way=lambda q: (Vector((.4, YP - 10.5 + V * q, 0)), 0, 0, 0), smooth=2)])
    Tr = Wd.Tracers(18)
    G.lights((28, 34), (195, 26), (300, 8))
    Cu = Wd.Burst(70, [('3dff7a', 1), ('37e0ff', 1), ('ffe27a', 1), ('ff4fb4', 1)], seed=8, size=(.05, .2), grav=1, up=1)

    def draw(f):
        q = f // 2 * 2
        step_crowd(L, f)
        step_crowd(dm, f)
        y = YP + V * q
        T.act('run', q * 1.3, (3.9, y - .3, 0), 0)
        Gg.act('run', q * 1.3 + 5, (-3.9, y - .6, 0), 0)
        run(P, q, (.1, y, 0), 0, face='shout', lean=(18, 0, 0), head=(-12, 0, 0), v=1.5, hands=B.arm(B.RA, (-.45, -.2, .75), (-.25, -.3, .9)))
        Ba.hold(P, (-.25, -.35, .9))
        yf = YP + V * f
        Tr.go([(Vector((-3.0, yf - 2.6, 1.5)), Vector((2, yf + 30, 9))), (Vector((2.3, yf - 4.8, 1.5)), Vector((-2, yf + 30, 9)))], f, every=4, speed=3.5)
        Cu.go((0, YP + 7, .2), f - 20, v=9, drag=.8)
        e = f / 66
        return dict(cam=(Vector((1.5 - 2.4 * e, yf + 3.5 + .5 * e, .42 + .2 * e)) + shake(f, .022), (.05, yf - 3, 1.95), 19, 7 - 13 * e), look=dict(blackout=(70, 400, .2), held=1, zoom=.03, aim=(0, yf - 14, 2.2), rays=.1, raycol='8cffb0', white=smooth((f - 61) / 5)), focus=4)
    return draw, O


@shot(66, 'hope')
def clash():
    """From the side: the wave of heroes and the beast, a metre apart - and then not."""
    O = hall()
    P, Ba = Pepe('shout'), Baton()
    Y = 8.0
    HIT = 44
    S = Serpent(R=3.2, n=50, seed=3)
    way = lambda s: Vector((9 * math.sin(s / 20) * smooth(s / 30), Y + s, 4.6 + 9 * smooth(s / 40) + 2.5 * math.sin(s / 9) * smooth(s / 20))) if s > 0 else Vector((0, Y + s, 4.6))
    wy = lambda u: way(-u)
    PL = [(-1.2, Y - 6.4), (1.9, Y - 8.0), (2.2, Y - 9.9), (-1.8, Y - 11.4), (.4, Y - 13.4)]
    J = lambda q, x, y, i: min(1, max(0, (q - 24 - 2 * i) / 20))
    L = heroes(PL, 0, .17, pick=[1, 0, 4, 2, 5])
    for i, (g_, s) in enumerate(L):
        x, y = PL[i]
        s['way'] = lambda q, x=x, y=y, i=i: (Vector((x, y - 2.4 + .17 * min(q, HIT + 2), (2.2, 2.9, 3.2, 1.3, 1.6)[i] * math.sin(math.pi * .55 * J(q, x, y, i)))), 0, 10 - 16 * J(q, x, y, i), 0)
    G.lights((300, 34), (120, 26), (30, 5))
    Bu = Wd.Burst(240, DIGI + [('3dff7a', 1), ('ffe27a', 1)], seed=12, size=(.06, .6), up=1, floor=None)

    def draw(f):
        q = f // 2 * 2
        step_crowd(L, f)
        j = min(1, max(0, (q - 24) / 20))
        p = Vector((0, Y - 6.6 + .17 * min(q, HIT + 2), 3.4 * math.sin(math.pi * .55 * j)))
        if j <= 0:
            run(P, q, tuple(p), 0, face='shout', lean=(18, 0, 0), head=(-12, 0, 0), v=1.5)
        else:
            P.act(dict(clip=('run', 8), aims=B.arm(B.RA, (-.35, .25, .9), (-.1, .45, .85)) + B.arm(B.LA, (.6, -.6, .35), (.3, -.8, .4)) + B.LEGS, turn={'Spine': (-14 + 40 * smooth((q - 38) / 6), 0, 10), 'Head': (-8, 0, 0)}), tuple(p), 0, face='shout')
        Ba.hold(P, (-.2, .35, .9) if q < 40 else (-.1, -.8, .5))
        b = f - HIT
        S.go(wy, -26 + 24.6 * smooth(f / HIT) ** 1.6 - (0 if b < 0 else 5 * (1 - math.exp(-b / 6))), f, jaw=.3 + .65 * smooth((f - 14) / 16) if b < 0 else .6, shake=1.3 + 3 * (b >= 0))
        Bu.go((0, Y + .4, 3.6), b, v=22, drag=1.2, bias=(-4, 0, 2))
        e = f / 65
        k = .2 * math.exp(-max(0, b) / 7) if b >= 0 else .012
        return dict(cam=(Vector((-9.5 + 1.2 * e, Y - 5.0 + 3.4 * e, 1.1)) + shake(f, k), (0, Y - 2.6 + 2.4 * e, 3.0), 20, 6 - 9 * e), look=dict(blackout=(80, 400, .2), invert=1.0 if b in (0, 1) else 0, duo=('0d0828', 'e8ffe8', '3dff7a') if b in (2, 3, 4, 5) else None, rays=.55 * math.exp(-max(0, b) / 8) if b >= 0 else 0, raycol='8cffb0', aim=(0, Y + .4, 3.6), white=smooth((f - 58) / 7)), focus=7)
    return draw, [o for o in O if 'rail' not in o.name or True]
