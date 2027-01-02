# Temple Rush and the Arena of Embers on the motion layer, read by film.py after games3.py.
from mathutils import Quaternion


def melt(g, P, f, t_):
    """A guest's own clips, one melting into the next. P: [(from frame, clip, speed, loops)]."""
    def one(i):
        t, c, sp, lp = P[i]
        g.pose(c, (f - t) / 24 * sp, 24, loop=lp)
    on = [i for i, p in enumerate(P) if p[0] <= f] or [0]
    i = on[-1]
    k = Mo.ease((f - P[i][0] + 1) / (t_ + 1)) if i else 1
    if k < 1:
        one(i - 1)
        A_ = {b.name: (b.location.copy(), b.rotation_quaternion.copy(), b.scale.copy()) for b in g.arm.pose.bones}
    one(i)
    if k < 1:
        for b in g.arm.pose.bones:
            l, q, c = A_[b.name]
            b.location, b.rotation_quaternion, b.scale = l.lerp(b.location, k), q.slerp(b.rotation_quaternion, k), c.lerp(b.scale, k)


class Gallop:
    """A real gallop for the jaguar, whose own file only knows a walk: fore and hind legs in pairs, the body stretches (phase 0) and gathers (.5), tail against it. The lowest paw is on the ground, plus the bit of flight when it is stretched."""
    # the file's names mislead: limbs 1 are the FORE legs, Spine_0..2 neck and head, Head_0 and bone_19/20 the tail; it looks to its own +x
    FORE, HIND = ('tripo::1_%s_Limb_', ((1.0, 0), (.0, -58), (.0, -40))), ('tripo::0_%s_Limb_', ((.35, 0), (.9, 18), (.0, -50), (.0, 10)))

    def __init__(s, g):
        s.g = g
        g.sleep(True)
        g.pose('preset:quadruped:walk', 0, 24)
        s.Q = {b.name: Quaternion() for b in g.arm.pose.bones}
        for b in g.arm.pose.bones:
            b.location, b.rotation_quaternion = (0, 0, 0), s.Q[b.name]
        g.sleep(False)
        g.root.matrix_world = Matrix()
        s.z = []
        for i in range(24):
            s.pose(i / 24)
            bpy.context.view_layer.update()
            dg, lo = bpy.context.evaluated_depsgraph_get(), 9
            for o in g.meshes:
                e = o.evaluated_get(dg)
                m = e.to_mesh()
                c = np.empty(len(m.vertices) * 3)
                m.vertices.foreach_get('co', c)
                M = np.array(e.matrix_world)
                lo = min(lo, float((c.reshape(-1, 3) @ M[2, :3] + M[2, 3]).min()))
                e.to_mesh_clear()
            s.z.append(lo)

    def turn(s, n, th):
        """Turn a bone about the animal's own side axis (+ = the far end goes forward)."""
        b = s.g.arm.pose.bones[n]
        ax = b.bone.matrix_local.to_3x3().inverted() @ Vector((0, -1, 0))
        b.rotation_quaternion = s.Q[n] @ Quaternion(s.Q[n].inverted() @ ax, math.radians(th))

    def pose(s, ph):
        w = 2 * math.pi
        for (nm, J), A, p0 in ((s.FORE, 42, .02), (s.HIND, 40, .50)):
            for side, off in (('Left', -.045), ('Right', .045)):
                q = w * (ph - p0 - off)
                sw, fl = A * math.cos(q), max(0, -math.sin(q)) ** 1.2        # swing; folded only on the way forward
                for i, (a, b) in enumerate(J):
                    s.turn(nm % side + str(i), a * sw + b * fl)
        c = math.cos(w * ph)
        s.turn('tripo::Spine_0', -5 * c), s.turn('tripo::Spine_1', -6 * c - 6), s.turn('tripo::Spine_2', 9 * c)
        s.turn('tripo::Head_0', 16 * math.cos(w * (ph - .12))), s.turn('bone_19', 10 * math.cos(w * ph))

    def show(s, ph, at, pitch=0.0, air=0.0):
        s.pose(ph)
        u = ph % 1 * 24
        i = int(u)
        z = s.z[i % 24] + (s.z[(i + 1) % 24] - s.z[i % 24]) * (u - i)
        c = math.cos(2 * math.pi * ph)
        s.g.root.matrix_world = Matrix.Translation((at[0], at[1], air - z + .09 * max(0, c) ** 2)) @ Matrix.Rotation(math.radians(pitch - 4 * math.sin(2 * math.pi * ph)), 4, 'X')


def halves(R=2.35, seed=4):
    """The same boulder as boulder(), cut in two: at(p, roll, open) lets the halves fall apart to both sides; something shines inside."""
    g = random.Random(seed)
    M = dict(a=Wd.m('bo_a', 'b0a888', 22, grain=True), b=Wd.m('bo_b', '8c8a68', 22, grain=True), c=Wd.m('bo_c', '6a6a50', 22, grain=True), m=Wd.m('bo_m', '5a8a3a', 22), y=Wd.m('bo_y', 'ffc83a', 22), g=Wd.m('bo_g', 'ffe27a', 27), h=Wd.m('bo_h', 'b8ff6a', 27))
    L = {-1: [('c', (-R * .315, 0, 0), (R * .62, R * 1.25, R * 1.25), None)], 1: [('c', (R * .315, 0, 0), (R * .62, R * 1.25, R * 1.25), None)]}
    n = 130
    for i in range(n):
        z = 1 - 2 * (i + .5) / n
        a = i * 2.39996
        r = math.sqrt(1 - z * z)
        d = Vector((math.cos(a) * r, math.sin(a) * r, z))
        L[1 if d.x > 0 else -1].append((g.choice(['a', 'a', 'b', 'b', 'c', 'm'] if i % 9 else ['y']), d * (R - .34 + g.uniform(-.05, .05)), (.74, .74, .7), d.to_track_quat('Z', 'Y').to_matrix().to_4x4()))
    for s in (-1, 1):                                                # crystals on the cut faces
        for _ in range(46):
            a, r = g.uniform(0, 6.283), R * .78 * g.random() ** .5
            L[s].append((g.choice('ggh'), (s * .03, math.cos(a) * r, math.sin(a) * r), (.10, g.uniform(.12, .34), g.uniform(.12, .34)), Matrix.Rotation(a, 4, 'X')))
    H = {s: serpent.put(f'bouldr{s}', serpent.boxes(f'bouldr{s}', L[s], M)) for s in (-1, 1)}

    def at(p, roll, open_=0.0):
        for s, o in H.items():
            th = math.radians(58) * open_                            # each rolls outward over its own edge on the floor
            piv = Vector((s * .15, 0, -R + .1))
            o.matrix_world = Matrix.Translation(Vector(p) + Vector((s * 1.25 * open_, 0, 0))) @ Matrix.Translation(piv) @ Matrix.Rotation(s * th, 4, 'Y') @ Matrix.Translation(-piv) @ Matrix.Rotation(roll, 4, 'X')
    return at


@shot(89, 'jungle')
def temple1():
    """Down the causeway with the explorer and the big cat, and behind them the thing every temple keeps for its guests: round, and as wide as the road. A fallen column lies across; all three go over it, the stone goes through it."""
    O, g = Wd.temple()
    P, Ba, Li, C = Pepe('grit', grip=True), Baton(), Lights(7), Chick(.30)
    N, V, Y0, HOP = 89, .215, 30, 50
    YC = Y0 - V * HOP                                                # the column
    gap = lambda f: 11.0 - 5.6 * smooth(f / 80)
    col = serpent.put('column', serpent.boxes('column', [('a', (0, 0, .26), (4.6, .46, .46), None), ('a', (0, 0, .26), (4.6, .46, .46), Matrix.Rotation(.785, 4, 'X')), ('b', (-2.4, 0, .30), (.3, .72, .60), None), ('b', (2.4, 0, .30), (.3, .72, .60), None), ('m', (.6, .02, .56), (1.1, .34, .06), None)],
                                                    dict(a=Wd.m('cl_a', 'c8bf98', 22, grain=True), b=Wd.m('cl_b', '9a946c', 22, grain=True), m=Wd.m('cl_m', '5a8a3a', 22))))
    col.matrix_world = Matrix.Translation((0, YC, 0)) @ Matrix.Rotation(.10, 4, 'Z')
    Cr = Wd.Burst(130, [('c8bf98', 0), ('9a946c', 0), ('5a8a3a', 0)], seed=3, size=(.10, .55), floor=0, up=1, name='cr')
    TC = next(f for f in range(N + 40) if Y0 - V * f + gap(f) - 2.2 <= YC)      # the stone reaches it

    def runner(act, x, dy, h, hop, clip_='Sprint_Loop', wv=0.0):
        act.path, act.to = (lambda f: (x + wv * math.sin(f / 9), Y0 + dy - V * f)), lambda f: 180 - math.degrees(math.atan2(wv / 9 * math.cos(f / 9), V))
        act.air = Mo.arc(hop - 7, hop + 7, h)
        act.feet = lambda f: 0.0 if hop - 7 < f < hop + 6 else 1.0
        act.play(-14, act.gait(clip_, .4 * dy)), act.play(hop - 8, JUMP(0), 3), act.play(hop + 6, act.gait(clip_, .4 * dy), 4)
        act.dip = lambda f: .16 * max(0, 1 - abs(f - hop + 9) / 3) + .20 * max(0, 1 - abs(f - hop - 9) / 4)
    a = Mo.Act(Mo.Rig(P), N)
    runner(a, .25, 0, .78, HOP, wv=.3)
    a.sq = Mo.keys((0, 1), (HOP - 12, 1), (HOP - 9, .94), (HOP - 3, 1.06), (HOP + 4, 1), (HOP + 9, .92), (HOP + 14, 1))
    back = lambda f: E_((f - 18) / 6) * (1 - E_((f - 36) / 6)) + E_((f - 70) / 6)
    a.mods += [('Spine', lambda f: (14, 0, 0))]
    a.look = dict(at=lambda f: Vector((.5, Y0 - V * f + gap(f), 2.6)).lerp(Vector((.2, Y0 - V * f - 6, 1.0)), 1 - back(f)), w=lambda f: back(f) * .8)
    fl = lambda f: E_((f - HOP + 9) / 6) * (1 - E_((f - HOP - 2) / 7))
    a.reach += [dict(side='Left', at=local(a, .66, -.30, 1.18), w=fl)]
    a.bake()
    x_ = Mo.Act(Mo.Rig(actor('explorer_run', 1.75, 9)), N, seed=2)
    hx_ = int(round(HOP + .7 / V))
    runner(x_, -1.7, .7, .62, hx_)
    x_.mods.append(('Spine', lambda f: (10, 0, 0)))
    x_.bake()
    print(a.report('temple1 pepe')), print(x_.report('temple1 explorer'), 'stone at the column', TC, flush=True)
    jg = actor('o/tr_jaguar', 1.05, 14)
    J = Gallop(jg)
    JH = HOP - 1.2 / V
    jz = Mo.arc(JH - 9, JH + 9, .95)
    jp = lambda f: .64 + (f - JH + 9) * V / 2.3 if f < JH - 9 else .64 + .74 * (f - JH + 9) / 18 if f < JH + 9 else 1.38 + (f - JH - 9) * V / 2.3      # one long stretched leap over the gap
    bo = boulder()
    G.lights((212, 50), (25, 34), (110, 15))
    Du = Puffs(a, cols=[('d8c89a', 0), ('a8a07a', 0)], n=7, size=(.03, .09), big=(HOP + 7,), name='du')
    GR = [Wd.Burst(40, [('a8a07a', 0), ('7e805a', 0), ('d8c89a', 0)], seed=40 + i, size=(.05, .28), name=f'cl{i}', floor=0, up=1) for i in range(6)]

    def draw(f):
        Mo.grip(P, 'Right', 1.0), Mo.grip(P, 'Left', .4)
        a.show(f, 'shock' if 18 < f < 42 else 'shout' if f > 62 or HOP - 7 < f < HOP + 7 else 'grit')
        x_.show(f)
        J.show(jp(f), (2.0, Y0 - 1.2 - V * f), -16 * math.cos(math.pi * min(1, max(0, (f - JH + 9) / 18))) * (JH - 9 < f < JH + 9), jz(f))
        d = (a.world(f).to_3x3() @ Vector((-.25, -.55, .75))).normalized()
        Ba.at(a.hand('Right', f) + d * .18, d)
        Li.go(a.joint('Hips', f) - Vector((0, 0, .62)), f, 7)
        perch(C, a, f, 180 * back(f) * (f < 60), .05 * abs(math.sin(f * .7)))
        Du.go(f)
        yf = Y0 - V * f
        by = yf + gap(f)
        rl = (f * V + 5.6 * smooth(f / 80)) / 2.35
        hump = abs(math.sin(rl * 2.0))                                # it is not quite round: it thumps
        bo((0, by, 2.30 + .16 * hump), rl)
        for i, b in enumerate(GR):
            t = 3 + 15 * i
            b.go((0, Y0 - V * t + gap(t) - 1.4, .2), f - t, v=7, bias=(0, -4, 2), life=26)
        col.hide_render = f >= TC
        Cr.go((0, YC, .3), f - TC, v=12, bias=(0, -7, 3), drag=1.2)
        e = f / 88
        k = .035 * max(0, 1 - hump * 2.5) + .10 * pulse(f, TC, 10) + .004
        return dict(cam=(Vector((-.7 + 1.9 * smooth(e), yf - 3.9 + .3 * math.sin(f / 15), .55 + .25 * e)) + shake(f, k), (.1, yf + 3, 2.05), 18, -7 + 12 * e), look={}, focus=4)
    return draw, O


@shot(92, 'jungle')
def temple2():
    """He skids, turns, plants the baton and leans on it. The stone pushes him back half a metre and stands still, one finger from his nose. He breathes out. Then the chick pecks at it, once, and the whole thing falls apart: it is full of crystal."""
    O, g = Wd.temple()
    P, Ba, Li, C = Pepe('grit', grip=True), Baton(), Lights(8), Chick(.30)
    N, Y, HIT, PK = 92, 20, 20, 52
    bo = halves()
    G.lights((215, 46), (25, 34), (110, 15))
    Sp = Wd.Burst(90, [('3dff7a', 1), ('ffe27a', 1), ('ffffff', 1), ('a8a07a', 0)], seed=4, size=(.03, .12), floor=0, up=1)
    Du = Wd.Burst(90, [('d8c89a', 0), ('a8a07a', 0)], seed=8, size=(.05, .20), floor=0, up=.6, name='du')
    Gl = Wd.Burst(70, [('ffe27a', 1), ('b8ff6a', 1), ('ffffff', 1)], seed=9, size=(.03, .13), floor=0, up=1, name='gl', grav=5)
    push = lambda f: .55 * (1 - math.exp(-max(0, f - HIT) / 6))
    py = lambda f: (Y + 1.15 * (1 - E_((f + 3) / 14)) ** 1.5 if f < HIT else Y - push(f))
    sd = lambda f: 2.35 + .78 + (.33 * (HIT - f) if f < HIT else -.16 * (1 - math.exp(-(f - HIT) / 7)) + .05 * math.sin(f * 1.9) * math.exp(-(f - HIT) / 7))
    by = lambda f: (py(HIT) + sd(f) if f < HIT else py(min(f, 50)) + sd(min(f, 50)))
    a = Mo.Act(Mo.Rig(P), N)
    a.path, a.to = (lambda f: (0, py(f) - .25 * E_((f - 56) / 10))), Mo.keys((0, -130), (3, -90), (12, 0), (54, 0), (57, 0), (68, 148), (92, 150))
    a.lock = lambda f: 1.0 if 12 < f < HIT - 1 or 34 < f < 53 or f > 70 else 0.0
    a.play(-14, Mo.clip('Slide_Loop', 1, still=True)), a.play(2, Mo.clip('Push_Loop', 1, still=True), 9), a.play(44, Mo.clip('Idle_Loop', 1, loop=True), 12)
    a.dip = lambda f: .14 * (1 - E_((f - 42) / 10)) + .07 * pulse(f, HIT, 14)
    a.mods += [('Spine', lambda f: (6 * (1 - E_((f - 42) / 10)) - 10 * pulse(f, 46, 14) * E_((f - 45) / 4), 0, 0))]
    H0 = lambda f: Vector((0, py(f) + .70, .98))                       # the middle of the brace
    Bd = Vector((0, -.50, .86)).normalized()
    hold = lambda f: E_((f - 5) / 7) * (1 - E_((f - 43) / 9))
    a.reach += [dict(side='Right', at=lambda f: H0(f) + Bd * .10 + Vector((.05, -.05, 0)), w=hold), dict(side='Left', at=lambda f: H0(f) + Bd * .34 + Vector((-.05, -.05, 0)), w=hold)]
    wipe = lambda f: E_((f - 46) / 5) * (1 - E_((f - 55) / 5))
    a.reach.append(dict(side='Left', at=local(a, .16, -.36, 1.22), w=wipe))      # phew
    hoo = lambda f: E_((f - 72) / 8)
    a.reach += [dict(side=s, at=local(a, x, -.15, lambda f: 1.52 + .05 * math.sin(f * .8)), w=hoo) for s, x in (('Left', .50), ('Right', -.50))]
    a.look = dict(at=lambda f: Vector((0, by(f) - 2, 1.5)) if f < 66 else Vector((.8, Y - 5, 1.2)), w=lambda f: .8 * (1 - wipe(f)) * (1 if f < 58 else E_((f - 66) / 8)))
    a.bake()
    x_ = Mo.Act(Mo.Rig(actor('explorer_idle', 1.75, 9)), N, seed=2)
    xp = (-2.3, Y - 1.5)
    x_.path, x_.to = (lambda f: xp), lambda f: 30
    x_.play(-14, Mo.clip('Crouch_Idle_Loop', 1, loop=True)), x_.play(40, Mo.clip('Idle_Loop', 1, loop=True), 14)
    x_.reach += [dict(side=s, at=local(x_, x, -.25, 1.05 * x_.R.hipz / .8 + .9), w=lambda f: 1 - E_((f - 36) / 10)) for s, x in (('Left', .22), ('Right', -.22))]
    x_.reach += cheer(x_, 1, PK + 8, .16)
    x_.look = dict(at=lambda f: Vector((0, Y + 1.5, 1.6)), w=lambda f: .9)
    x_.bake()
    print(a.report('temple2 pepe')), print(x_.report('temple2 explorer'), flush=True)
    jg = actor('o/tr_jaguar', 1.05, 14)
    J = Own(jg, 'preset:quadruped:walk', 'preset:quadruped:walk', lambda f: (-3.3, Y + .3 - .0001 * f), lambda f: 130)
    w = give(lambda f: Vector((0, by(f) - .3, 1.5)), lambda f: Li.spot(7, 8, a.joint('Hips', f) - Vector((0, 0, .62)), f), 66, 86, .25)
    Tr = Trail('b8ff6a')

    def draw(f):
        b = max(0, f - HIT)
        s = math.exp(-b / 7)
        Mo.grip(P, 'Right', hold(f)), Mo.grip(P, 'Left', hold(f))
        a.show(f, 'grit' if f < 44 else 'calm' if f < PK + 2 else 'shock' if f < 72 else 'happy')
        x_.show(f)
        J.show(f)
        op = E_((f - PK - 3) / 15) ** 1.4
        bo((0, by(f), 2.35), -(by(f) - Y) / 2.35, op)
        bd = Bd if f > 9 else Vector((0, .45, 1)).lerp(Bd, E_(f / 9))
        fall = E_((f - 47) / 8)
        Ba.at(H0(min(f, 50)).lerp(Vector((.75, Y + .15, .09)), fall), bd.lerp(Vector((1, .25, 0)), fall), 1.9 - .9 * fall)
        hx = a.joint('Head', f)
        p0 = perch(C, a, f, 180 * E_((f - 44) / 5) * (1 - E_((f - PK - 2) / 4)), .12 * s * (f >= HIT) + .09 * abs(math.sin(f * .7)) * hoo(f))
        pk = max(0, 1 - abs(f - PK) / 3)
        if 44 < f < PK + 6:                                          # she leans over the brim and pecks
            C.g.place(p0 + Vector((-.10 * pk, .38 * pk + .12 * E_((f - 45) / 4), .03)), 0, 34 * pk, 0)
        p, hp = w(f), a.joint('Hips', f) - Vector((0, 0, .62))
        Li.go(hp, f, 8 if f >= 86 else 7, at={7: p} if p is not None and f < 86 else {})
        Tr.go(lambda t: w(t) if t < 90 else None, f)
        Sp.go((0, py(HIT) + .8, .2), f - HIT, v=10, drag=1.6, life=40)
        Du.go((0, py(HIT) + 2.2, .2), f - HIT, v=5, bias=(-2, 2, 1), drag=2, life=50)
        Gl.go((0, by(f) - .2, 1.6), f - PK - 5, v=8, drag=1.6)
        k = (.11 * s if f >= HIT else .022) + .05 * pulse(f, PK + 15, 8)
        e = f / 91
        out = smooth((f - 42) / 18)
        cm = Vector((4.6 - .5 * smooth(f / 30), Y - 1.5 - .2 * e, .85)).lerp(Vector((1.0, Y - 4.9, 1.15)), out)
        return dict(cam=(cm + shake(f, k), Vector((0, Y + .85, 1.35)).lerp(Vector((-.25, Y + .2, 1.30)), out), 22 + 3 * out, -8 + 11 * smooth(f / 40) - 3 * out), look={}, focus=4)
    return draw, O


# ================================================================================================ Arena of Embers
@shot(89, 'ember')
def ember1():
    """The champion of the keep is ten metres tall and out of its mind: it hops about on one leg and roars. The knight runs for his life. Pepe looks up. Then he looks down: there is a sword in its foot."""
    O, go = Wd.embers()
    P, Ba, Li, C = Pepe('shock', grip=True), Baton(), Lights(8), Chick(.30)
    N = 89
    dm = actor('ae_Big_Demon', 8.5, 15)
    G.lights((205, 30), (20, 20), (120, 5))
    ST_ = (-8, 14, 36, 58, 78, 100)
    Bu = [Wd.Burst(34, FIRE[:3] + [('6a4a8a', 0)], seed=12 + i, size=(.05, .24), up=.8, name=f'st{i}') for i in range(4)]
    CL = [(-8, 'Jump', 1.0, False), (14, 'HitReact', .8, False), (36, 'Jump', 1.0, False), (58, 'Punch', .8, False), (78, 'HitReact', .8, False)]

    def hopz(f):
        for a_, b in zip(ST_, ST_[1:]):
            if a_ <= f < b:
                u = max(0, (f - a_ - 7) / (b - a_ - 7))
                return 1.15 * 4 * u * (1 - u), u
        return 0, 0
    a = Mo.Act(Mo.Rig(P), N)
    Yp = Mo.keys((0, -1.1), (6, -.25), (12, 0), (89, 0))
    a.path, a.to = (lambda f: (-.7, Yp(f))), Mo.keys((0, 14), (52, 14), (64, 48), (89, 48))
    a.air = Mo.arc(-9, 5, 1.0)
    a.feet = lambda f: 0.0 if f < 4 else 1.0
    a.play(-14, JUMP(0)), a.play(3, Mo.clip('NinjaJump_Land', 1.1), 3), a.play(16, Mo.clip('Idle_Loop', 1, loop=True), 10)
    bump = lambda f: max([0] + [max(0, 1 - abs(f - t - 3) / 3) for t in ST_[1:]])
    a.air = lambda f: Mo.arc(-9, 5, 1.0)(f) + .16 * (bump(f) if f > 10 else 0)      # every stamp throws him up a little
    a.feet = lambda f: 0.0 if f < 4 or (f > 10 and bump(f) > .05) else 1.0
    a.dip = lambda f: .16 * max(0, 1 - abs(f - 6) / 4) + .10 * max([0] + [max(0, 1 - abs(f - t - 8) / 3) for t in ST_[1:]])
    down = lambda f: E_((f - 50) / 9)
    foot = lambda f: Vector((1.9 + .4 * math.sin(f * .14), 7.0, .3 + hopz(f)[0]))
    a.look = dict(at=lambda f: Vector((1.4, 8.0, 7.2 + hopz(f)[0])).lerp(foot(f), down(f)), w=lambda f: E_((f - 7) / 7) * .95)
    a.reach += [dict(side='Right', at=local(a, -.42, -.22, .86), w=lambda f: 1.0), dict(side='Left', at=lambda f: a.world(f) @ Vector((.16, -.50, 1.18)), w=lambda f: E_((f - 62) / 7))]      # he points at it
    a.bake()
    kn = Mo.Act(Mo.Rig(actor('ae_Knight', 1.7, 9)), N, seed=4)
    kn.path, kn.to = (lambda f: (2.9 - .016 * f + .25 * math.sin(f / 8), 5.6 - .135 * f)), lambda f: 184 - 12 * math.cos(f / 8)
    kn.play(-14, kn.gait('Sprint_Loop'))
    H = kn.R.hipz
    kn.reach += [dict(side=s, at=lambda f, x=x: kn.world(f) @ Vector((x * H, -.1 * H + .12 * H * math.sin(f * .9 + x * 5), 2.35 * H)), w=lambda f: 1.0) for s, x in (('Left', .55), ('Right', -.55))]      # arms in the air
    kn.bake()
    print(a.report('ember1 pepe')), print(kn.report('ember1 knight'), flush=True)
    sw = sword(1.15)

    def draw(f):
        go(f)
        z, u = hopz(f)
        dm.sleep(True)
        melt(dm, CL, f, 7)
        dm.place((1.6 + .5 * math.sin(f * .14), 8.5, z), 190 + 16 * math.sin(f * .09), 0, 5 * math.sin(f * .28))
        dm.sleep(False)
        sw(foot(f) + Vector((-.25, -.1, .05)), Vector((-.28, -.60, .74)))
        kn.show(f)
        for b, s in zip(Bu, ST_[1:]):
            b.go((1.6, 7.0, .2), f - s, v=8, bias=(0, -1, 2), drag=1.6, life=18)
        Mo.grip(P, 'Right', 1.0), Mo.grip(P, 'Left', .6)
        a.show(f, 'shout' if f < 5 else 'shock' if f < 60 else 'side')
        d = (a.world(f).to_3x3() @ Vector((-.35, -.25, .9))).normalized()
        Ba.at(a.hand('Right', f) + d * .18, d)
        Li.go(a.joint('Hips', f) - Vector((0, 0, .62)), f, 8)
        perch(C, a, f, 0, .14 * (bump(f) if f > 10 else 0))
        e = f / 88
        k = sum(.11 * math.exp(-(f - s) / 5) for s in ST_[1:] if f >= s) + .003
        dn = smooth((f - 50) / 14)
        return dict(cam=(Vector((-2.3 + 1.0 * e + 2.3 * dn, -4.9 + .9 * e, .5 + .35 * dn)) + shake(f, k), (.25 + .25 * dn, 4, 3.5 - 1.9 * dn), 16.5 + 7 * dn, -7 + 10 * e), look={}, focus=5)
    return draw, O


@shot(112, 'ember')
def ember2():
    """One, two, three: out it comes. It takes him with it, twice round like a hammer thrower, until he lets go. The giant tries the foot. Nothing hurts! It jumps for joy, twice, and the whole keep jumps with it: Pepe makes a somersault of it. The knight comes running and throws his sword up: to you!"""
    O, go = Wd.embers()
    P, Li, C = Pepe('grit', grip=True), Lights(9), Chick(.30)
    N, OUT, REL = 112, 34, 50
    dm = actor('ae_Big_Demon', 8.5, 15)
    sw = sword(1.15)
    G.lights((212, 34), (20, 26), (120, 8))
    F0 = Vector((.55, 2.75, .35))                                  # where it sticks
    D0 = Vector((-.28, -.84, .46)).normalized()
    Bu = Wd.Burst(70, [('ffe27a', 1), ('ffffff', 1)], seed=12, size=(.04, .2), up=1, floor=0)
    Ld = Wd.Burst(40, [('ffe27a', 1), ('4a3a5e', 0)], seed=14, size=(.03, .12), up=.8, floor=0, name='ld')
    PULLS = ((4, 12), (13, 21), (22, OUT))
    pull = lambda f: max([0] + [math.sin(math.pi * min(1, max(0, (f - a_) / (b - a_)))) if b != OUT else E_((f - a_) / (b - a_)) for a_, b in PULLS if a_ <= f])
    hilt = lambda f: F0 + D0 * (1.72 * 1.15 + .07 * pull(f) + .18 * E_((f - 26) / 8))      # his hands, on the grip
    HX = F0 + D0 * (1.72 * 1.15)
    PX = Vector((HX.x - .06, HX.y - .58, 0))
    spin = lambda f: 720 * (lambda u: u * u * (3 - 2 * u) * .5 + u * .5)(min(1, max(0, (f - OUT) / (REL + 4 - OUT))))
    a = Mo.Act(Mo.Rig(P), N)
    px = lambda f: PX + Vector((-.25, -.35, 0)) * E_((f - OUT) / 9)
    a.path = lambda f: tuple(px(f)[:2])
    turn_ = Mo.keys((0, 6), (68, 6), (80, 158), (92, 150), (101, 118), (112, 118))
    ST_, UP = (56, 72, 88), [(72.5, 79, .22), (89, 99, .55)]          # the giant's jumps; what they do to him
    FIVE = 104
    a.to = lambda f: turn_(f) - spin(f)
    a.lock = lambda f: 1.0 if f < OUT or REL + 12 < f < 68 or f > 102 else 0.0
    Tk = Tricks(a, [(89, 99, 'front')])
    a.air = lambda f: sum(Mo.arc(*q)(f) for q in UP) + Tk.up(f)
    a.feet = lambda f: 0.0 if any(q[0] < f < q[1] for q in UP) else 1.0
    a.play(-14, Mo.clip('Push_Loop', 1, still=True)), a.play(OUT, Mo.clip('Sword_Idle', 1, loop=True), 4), a.play(REL + 4, Mo.clip('Idle_Loop', 1, loop=True), 12)
    sg = lambda f: E_((f - OUT) / 3) * (1 - E_((f - REL) / 4))
    a.tilt = lambda f: (-13 * pull(f) * (f < OUT) - 13 * (1 - E_((f - OUT) / 4)) * (f >= OUT) - 14 * sg(f) + 7 * math.sin((f - REL) * .33) * E_((f - REL) / 5) * (1 - E_((f - REL - 16) / 12)), 7 * math.sin((f - REL) * .33 + 1.5) * E_((f - REL) / 5) * (1 - E_((f - REL - 16) / 12)), 0)
    a.dip = lambda f: .20 * (1 - E_((f - REL - 2) / 10)) + .10 * pull(f) * (f < OUT) + sum(.14 * max(0, 1 - abs(f - q[0] + 1) / 3) + .20 * max(0, 1 - abs(f - q[1] - 2) / 3) for q in UP)
    swing_ = lambda f: a.world(f) @ Vector((0, -.56, .92))
    a.reach += [dict(side='Right', at=lambda f: hilt(f) - D0 * .07 if f < OUT else hilt(OUT).lerp(swing_(f), E_((f - OUT + 1) / 3)) + Vector((0, 0, -.02)), w=lambda f: 1 - E_((f - REL + 1) / 5)),
                dict(side='Left', at=lambda f: hilt(f) + D0 * .10 if f < OUT else hilt(OUT).lerp(swing_(f), E_((f - OUT + 1) / 3)) + Vector((0, 0, .06)), w=lambda f: 1 - E_((f - REL + 1) / 5)),
                dict(side='Right', at=local(a, -.46, -.20, 1.34), w=lambda f: E_((f - 72) / 3) * (1 - E_((f - 79) / 4))), dict(side='Left', at=local(a, .46, -.20, 1.34), w=lambda f: E_((f - 72) / 3) * (1 - E_((f - 79) / 4))),
                 dict(side='Right', at=local(a, -.66, -.30, lambda f: 1.38 + .10 * math.sin((f - FIVE) * .7)), w=lambda f: E_((f - 100) / 4))]
    a.look = dict(at=lambda f: Vector((1.3, 3.6, 6.6)), w=lambda f: .95 * E_((f - REL - 12) / 9) * (1 - E_((f - 78) / 6)))
    a.bake()
    print(a.report('ember2 pepe'), flush=True)
    kn = Mo.Act(Mo.Rig(actor('ae_Knight', 1.7, 9)), N, seed=4)
    kn.path, kn.to = (lambda f: (Mo.onward((0, 3.4), (70, 3.4), (76, 3.0), (94, .78), (112, .78))(f), .5 - .35 * E_((f - 72) / 22))), Mo.keys((0, 292), (68, 292), (77, 268), (92, 262), (101, 236), (112, 236))
    kn.play(-14, Mo.clip('Crouch_Idle_Loop', 1, loop=True)), kn.play(REL + 8, Mo.clip('Idle_Loop', 1, loop=True), 8), kn.play(71, kn.gait('Sprint_Loop'), 5), kn.play(94, Mo.clip('Idle_Loop', 1, loop=True), 7)
    kn.look = dict(at=lambda f: Vector((1.3, 3.6, 6.0)) if REL + 8 < f < 76 else Vector((-.3, .2, 1.2)) if f >= 76 else Vector((.3, 2, 1)), w=lambda f: .8)
    kH = kn.R.hipz
    kn.reach.append(dict(side='Right', at=lambda f: kn.world(f) @ Vector((-.62 * kH, -.25 * kH, (2.2 + .15 * math.sin((f - FIVE) * .7)) * kH)), w=lambda f: E_((f - 97) / 5)))      # the sword goes up: to you!
    kn.bake()
    w = give(lambda f: Vector((1.7, 6.6, 4.6)), lambda f: Li.spot(8, 9, px(f), f), 78, 104, .1)
    Tr = Trail('ffb02e')
    GO = Vector((-2.0, 1.3, .0))                                     # and where it ends up, upright in the floor
    CL = [(-14, 'Idle', 1.0, True), (OUT, 'HitReact', .9, False), (56, 'Jump', 1.0, False), (72, 'Jump', 1.0, False), (90, 'Yes', 1.0, True)]                  # a slow, deep nod (never the fork waved about)
    DL = 16
    Js = [Wd.Burst(40, FIRE[:3] + [('6a4a8a', 0)], seed=32 + i, size=(.05, .24), up=.8, floor=0, name=f'js{i}') for i in range(2)]

    back_ = Mo.keys((0, 0), (62, 0), (72, .48), (78, .48), (88, 1), (112, 1))      # it jumps away from them, so that all of it is in the picture

    def hopz(f):
        for a_, b_ in zip(ST_, ST_[1:]):
            if a_ <= f < b_:
                u = max(0, (f - a_ - 6) / (b_ - a_ - 6))
                return 1.25 * 4 * u * (1 - u)
        return 0

    def blade(f):
        """hilt and direction from the point to the grip."""
        if f < OUT:
            return hilt(f) - D0 * 1.72 * 1.15, D0
        h_ = (a.hand('Right', f) + a.hand('Left', f)) / 2
        d = (h_ - a.joint('Spine1', f))
        d = Vector((d.x, d.y, -.10 * d.length)).normalized()
        out_ = D0.lerp(-d, E_((f - OUT + 1) / 5)).normalized()       # the point swings outward
        return h_ - out_ * 1.72 * 1.15, out_

    def draw(f):
        go(f)
        b = f - OUT
        dm.sleep(True)
        melt(dm, CL, f, 8)
        ft = 1 - E_((f - OUT - 4) / 20)
        dm.place((1.5 + .5 * back_(f), 4.6 + 4.6 * back_(f), hopz(f)), 196, 0, 1.2 * math.sin(f * .5) * ft)
        dm.sleep(False)
        gv = 1 - E_((f - REL + 1) / 5)
        Mo.grip(P, 'Right', max(gv, .2)), Mo.grip(P, 'Left', max(gv, .2))
        a.show(f, 'grit' if f < OUT else 'shout' if f < REL + 2 else 'shock' if f < 70 else 'smile_o' if f < 80 else 'happy')
        for b_, t_ in zip(Js, ST_[1:]):
            b_.go((1.6, 3.4 + 4.6 * back_(t_), .2), f - t_, v=8, bias=(0, -1, 2), drag=1.6, life=18)
        if f <= REL:
            p_, d_ = blade(f)
        else:                                                         # let go: a high arc, and it sticks
            u = min(1, (f - REL) / DL)
            p0, d0 = blade(REL)
            p_ = p0.lerp(GO, u) + Vector((0, 0, 2.3 * 4 * u * (1 - u)))
            an = (1 - u) * 9.4
            d_ = Vector((math.sin(an) * .9 + .12, -.06, math.cos(an))) if u < 1 else Vector((.12 + .10 * math.sin((f - REL - DL) * 1.7) * math.exp(-(f - REL - DL) / 6), -.06, 1))
        sw(p_, d_)
        perch(C, a, f, 0, .16 * pulse(f, OUT, 8) + .05 * abs(math.sin(f * .6)) * sg(f))
        kn.show(f)
        Bu.go(F0, b, v=9, drag=2, life=40)
        Ld.go(tuple(GO + Vector((0, 0, .05))), f - REL - DL, v=4, drag=2, life=26)
        p = w(f)
        Li.go(a.joint('Hips', f) - Vector((0, 0, .62)), f, 9 if f >= 104 else 8, at={8: p} if p is not None and f < 104 else {})
        Tr.go(lambda t: w(t) if t < 108 else None, f)
        out = smooth((f - 40) / 24)
        e = f / 111
        cm = Vector((-3.7 + .5 * e, .9, .90)).lerp(Vector((.95, -3.5, .62)), out)
        k = .07 * math.exp(-max(0, b) / 4) if b >= 0 else .003
        return dict(cam=(cm + shake(f, k + .04 * pulse(f, REL + DL, 6) + sum(.10 * math.exp(-(f - t_) / 5) for t_ in ST_[1:] if f >= t_)), Vector((.3, 1.55, 1.10)).lerp(Vector((.62, 3, 2.05)), out), 21 - 4.2 * out, -7 + 9 * e), look={}, focus=4)
    return draw, O
