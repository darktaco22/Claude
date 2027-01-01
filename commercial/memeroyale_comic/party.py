# Life in the crowd at the gate (the user, 2027-01-01: "the devil thing at the end can stick his pitch fork into the ground and give Pepe a nod", "some jumping, some approaching Pepe and shaking his hand
# like baton, some waving, some giving him a peace sign"). Read by film.py right after ending.py: hands that make a peace sign, the giant with a real fork, and the little things guests do.
from mathutils import Quaternion  # noqa: E402
VCOL = dict(redhood='ce5d35', bunny='978766', cowboy='cc875d', explorer='db9067', baton='caa179', samurai='6b4630', soldier='6a5236', knight='828d92', pepe='4f9b3c')


def nohand(o, pick, wrist):
    """A shape key that draws the hand back into the sleeve: the sculpted V takes its place. o's rest mesh, pick(index, co) -> in the hand?"""
    me = o.data
    n = len(me.vertices)
    co = np.empty(n * 3)
    me.vertices.foreach_get('co', co)
    co = co.reshape(-1, 3)
    for k, (m, w) in {k: (pick(k, co), np.array(wrist[k])) for k in wrist}.items():
        if not m.any():
            continue
        if not me.shape_keys:
            o.shape_key_add(name='Basis')
        c = co.copy()
        c[m] = w + (c[m] - w) * .03
        sk = o.shape_key_add(name='no' + k)
        sk.data.foreach_set('co', c.ravel())


def guesthand(g):
    """Both hands of a guest, by the bones that carry them."""
    for o in g.meshes:
        if not o.vertex_groups:
            continue
        ids, wr = {}, {}
        for k, a in (('Left', 'l'), ('Right', 'r')):
            N = [k.lower() + 'hand', 'hand_' + a, a + '_hand', 'hand.' + a, 'wrist.' + a] + [f'{q}_0{i}_{a}' for q in ('index', 'middle', 'ring', 'pinky', 'thumb') for i in (1, 2, 3)]
            ids[k] = {v.index for v in o.vertex_groups if any(v.name.lower().endswith(q) for q in N)}
            b = next((b for b in g.arm.data.bones if any(b.name.lower().endswith(q) for q in N[:4])), None)
            if b and ids[k]:
                wr[k] = o.matrix_world.inverted() @ (g.arm.matrix_world @ b.head_local)
        if not wr:
            continue
        W = [[(q.group, q.weight) for q in v.groups] for v in o.data.vertices]
        nohand(o, lambda k, co: np.array([sum(w for i, w in v if i in ids[k]) > .5 for v in W]), wr)


_fk = Mo.fistkey


def _fist(P):                                                        # Pepe's own hands can go the same way
    _fk(P)
    nohand(P.t.o, lambda k, co: co[:, 0] * (1 if k == 'Left' else -1) > .752, dict(Left=(.752, 0, .89), Right=(-.752, 0, .89)))


Mo.fistkey = _fist


def setkey(c, name, v):
    """The key on the character and on the pen's copy of him."""
    M_ = {c.R.who.t.o.data.name} if c.R.pepe else {o.data.name for o in c.R.who.meshes}
    N = {o.name for o in ([c.R.who.t.o] if c.R.pepe else c.R.who.meshes)}
    for o in bpy.data.objects:
        if o.type == 'MESH' and (o.name in N or o.name.replace('ink_', '', 1).split('.0')[0] in {x.split('.0')[0] for x in N} or o.data.name in M_) and o.data.shape_keys and name in o.data.shape_keys.key_blocks:
            o.data.shape_keys.key_blocks[name].value = v


def sunny(o, nn, M):
    """The paint reads normals in the WORLD ('sn'): a thing that turns needs them turned with it."""
    R_ = np.array(M.to_quaternion().to_matrix())
    o.data.attributes['sn'].data.foreach_set('vector', (nn @ R_.T).astype(np.float32).ravel())
    o.data.update()


class Peace:
    """Two fingers up. A sculpted hand (palm to the viewer) that grows out of the sleeve as the arm comes up; always readable, never edge-on."""

    def __init__(s, c, side, who, size):
        s.c, s.side, s.size = c, side, size
        V_, F_ = [], []

        def blob(a, b, r0, r1, flat=1.0, n=10):
            a, b = Vector(a), Vector(b)
            d = b - a
            L = d.length
            d = d.normalized() if L > 1e-6 else Vector((0, 0, 1))
            u = Vector((0, 1, 0)).cross(d).normalized()
            w = d.cross(u)
            R_ = [(-r0 * math.cos(t), r0 * math.sin(t)) for t in np.linspace(.02, math.pi / 2, 5)] + [(L + r1 * math.sin(t), r1 * math.cos(t)) for t in np.linspace(0, math.pi / 2 - .02, 5)]
            k = len(V_)
            V_.extend(tuple(a + d * z + (u * math.cos(t) + w * math.sin(t) * flat) * q) for z, q in R_ for t in np.linspace(0, 2 * math.pi, n, endpoint=False))
            F_.extend((k + j * n + i, k + j * n + (i + 1) % n, k + (j + 1) * n + (i + 1) % n, k + (j + 1) * n + i) for j in range(len(R_) - 1) for i in range(n))
        blob((0, 0, -.10), (0, 0, .15), .20, .22)                     # wrist
        blob((0, 0, .36), (0, 0, .58), .36, .35, .58)                 # palm
        blob((.17, 0, .72), (.44, .02, 1.50), .125, .105)             # first finger
        blob((-.07, 0, .76), (-.25, .02, 1.60), .13, .11)             # second
        blob((-.27, -.06, .72), (-.25, -.20, .50), .115, .10)         # the other two, folded
        blob((-.40, -.03, .60), (-.37, -.16, .42), .10, .085)
        blob((.33, -.06, .36), (-.06, -.26, .55), .115, .10)          # thumb across them
        if side == 'Left':
            V_ = [(-x, y, z) for x, y, z in V_]
            F_ = [f[::-1] for f in F_]
        n = f'guest_vhand_{who}_{side}_{id(c) % 9999}'
        me = bpy.data.meshes.new(n)
        me.from_pydata(V_, [], F_)
        for p in me.polygons:
            p.use_smooth = True
        me.update()
        me.attributes.new('sn', 'FLOAT_VECTOR', 'POINT')
        nn = np.empty(len(V_) * 3, np.float32)
        me.vertices.foreach_get('normal', nn)
        s.nn = nn.reshape(-1, 3)
        me.materials.append(Gu.repaint(Gu.paintcol(VCOL[who]), 'vhand_' + who, 1 if who == 'pepe' else c.R.who.idm))
        s.o = K.link(bpy.data.objects.new(n, me))
        s.q = G.proxy(s.o, 0, 0)

    def show(s, f, k, wob=0.0):
        """k 0..1: how far the sign is made. Called after c.show(f)."""
        k = min(1, max(0, k))
        for o in (s.o, s.q):
            o.hide_render = k < .02
        setkey(s.c, 'no' + s.side, k)
        if k < .02:
            return
        x = 1 if s.side == 'Left' else -1
        W = s.c.world(f).to_3x3()
        fo, rt = (W @ Vector((0, -1, 0))).normalized(), (W @ Vector((x, 0, 0))).normalized()
        arm = (s.c.joint(s.side + 'Hand', f) - s.c.joint(s.side + 'ForeArm', f)).normalized()
        z = (Vector((0, 0, 1)) * .9 + arm * .35 + rt * (.18 + wob)).normalized()
        y = (-fo - z * (-fo).dot(z)).normalized()                     # palm (-y) to where he looks
        X_ = y.cross(z)
        q = s.size * (.25 + .75 * k)
        M = Matrix((X_, y, z)).transposed().to_4x4()
        M = Matrix.Translation(s.c.joint(s.side + 'Hand', f)) @ M @ Matrix.Scale(q, 4)
        s.o.matrix_world = M
        s.q.matrix_world = M
        sunny(s.o, s.nn, M)


def up_(f, a, b, r=9, q=9):
    return Mo.ease((f - a) / r) * (1 - Mo.ease((f - b) / q))


def peace(c, side, a, b, out=.42, high=None, fw=.45):
    """The arm for a peace sign between two frames, beside the face, never before it."""
    H, x = c.R.hipz, 1 if side == 'Left' else -1
    z = high or c.R.rest['Head'].z / H * 1.0
    c.reach.append(dict(side=side, at=lambda f: c.world(f) @ Vector((x * (out + .03 * math.sin(f * .45)) * H, -fw * H, (z + .03 * math.sin(f * .45 + 1)) * H)), w=lambda f: up_(f, a, b)))
    return lambda f: Mo.ease((f - a - 4) / 5) * (1 - Mo.ease((f - b + 1) / 5))


def wave(c, side, a, b, i=0, big=1.0, sp=.60):
    """A wave from the elbow, beside the head."""
    H, x = c.R.hipz, 1 if side == 'Left' else -1
    z = c.R.rest['Head'].z / H + .35
    c.reach.append(dict(side=side, at=lambda f: c.world(f) @ Vector((x * (.50 + .22 * big * math.sin(f * (sp + .03 * (i % 4)) + i)) * H, -.22 * H, (z + .05 * math.cos(2 * f * sp + i)) * H)), w=lambda f: up_(f, a, b)))
    c.mods.append(('Spine', lambda f: (0, x * 4 * big * math.sin(f * (sp + .03 * (i % 4)) + i) * up_(f, a, b), 0)))


def salute(c, a, b):
    H = c.R.rest['Head']
    c.reach.append(dict(side='Right', at=lambda f: c.world(f) @ Vector((-.13, -.17, H.z + .17)), w=lambda f: up_(f, a, b, 6, 7)))
    c.mods.append(('Spine', lambda f: (-5 * up_(f, a, b, 6, 7), 0, 0)))


def bow(c, a, b, deg=36):
    c.mods.append(('Spine', lambda f: (deg * up_(f, a, b, 12, 12), 0, 0)))


def alive(c, i, a=0, b=9999, k=.05):
    """Knees on the beat: nobody ever stands like a statue (11.07 frames a beat)."""
    d0 = c.dip
    c.dip = lambda f: d0(f) + k * (.5 - .5 * math.cos(2 * math.pi * (f / 11.07 + .13 * i))) * up_(f, a, b)
    c.mods.append(('Spine1', lambda f: (0, 3 * math.sin(math.pi * (f / 11.07 + .13 * i)) * up_(f, a, b), 4 * math.sin(math.pi * (f / 11.07 + .13 * i) + 1) * up_(f, a, b))))


def jolt(c, t, h=.13, n=9):
    """The floor kicks: everybody off his feet for a moment."""
    a0, f0 = c.air, c.feet
    c.solid = True
    c.air = lambda f: max(a0(f), Mo.arc(t, t + n, h)(f))
    c.feet = lambda f: 0.0 if t < f < t + n else f0(f)


class Giant(Own):
    """The big one of the Embers. The fork is a thing of its own: in his fist until he drives it into the floor, and it stays there. He nods from the neck."""
    FORK = Vector((1.30, -1.62, 2.05))                               # where his fist is when it stands in the floor, in his own space
    LIFT = Vector((1.15, -2.0, 5.0))

    def __init__(s, g, path, to, stop, T=None, stood=False, nods=()):
        super().__init__(g, 'Walk', 'Idle', path, to, stop=stop, blend=9)
        s.T, s.stood, s.nods = T, stood, nods
        t = next(o for o in g.meshes if 'Trident' in o.name)
        g.arm.data.pose_position = 'REST'
        g.root.matrix_world = Matrix.Identity(4)
        bpy.context.view_layer.update()
        V_ = np.array([t.matrix_world @ v.co for v in t.data.vertices])
        b = g.arm.data.bones['Middle1.L']
        rest = (g.arm.matrix_world @ b.matrix_local).copy()
        g.arm.data.pose_position = 'POSE'
        butt, tip = V_[V_[:, 1] > V_[:, 1].max() - .5].mean(0), V_[V_[:, 1] < V_[:, 1].min() + .25].mean(0)
        y0 = V_[:, 1].min()
        ax = Vector(tip - butt).normalized()
        u = (rest.translation.y - butt[1]) / (tip[1] - butt[1]) + .04
        org = Vector(butt + (tip - butt) * u)
        zz = ax
        xx = (Vector((1, 0, 0)) - zz * zz.x).normalized()
        C_ = Matrix((xx, zz.cross(xx), zz)).transposed().to_4x4()
        C_.translation = org
        Ci = C_.inverted()
        me = t.data.copy()
        for i, v in enumerate(me.vertices):
            v.co = Ci @ Vector(V_[i])
        s.reach_ = max(v.co.z for v in me.vertices)                  # from his fist to the points
        s.rel = rest.inverted() @ C_
        me.update()
        s.fork = K.link(bpy.data.objects.new('guest_fork', me))
        nn = np.empty(len(me.vertices) * 3, np.float32)
        me.vertices.foreach_get('normal', nn)
        s.nn = nn.reshape(-1, 3)
        s.pen = G.proxy(s.fork, 0, 0)
        for o in list(bpy.data.objects):
            if o.type == 'MESH' and 'Trident' in o.name:
                o.hide_render = o.hide_viewport = True
        g.meshes = [o for o in g.meshes if o != t]
        s.bone = b.name
        print('GIANT fork', round(s.reach_, 2), flush=True)

    def _turn(s, name, q):
        """Turn a bone (and all it carries) by a world turn q about its own joint."""
        A_ = s.g.arm
        pb = A_.pose.bones[name]
        a = A_.matrix_world.to_quaternion()
        r = (a.inverted() @ q @ a).to_matrix().to_4x4()
        h = Matrix.Translation(pb.head)
        pb.matrix = h @ r @ h.inverted() @ pb.matrix
        bpy.context.view_layer.update()

    def _pt(s, name, tail=False):
        pb = s.g.arm.pose.bones[name]
        return s.g.arm.matrix_world @ (pb.tail if tail else pb.head)

    def planted(s, f):
        R_ = s.g.root.matrix_world
        t = f - s.T if s.T is not None else 999
        w = math.radians(7 * math.sin(t * 1.15) * math.exp(-t / 7)) if t > 0 else 0
        M = R_ @ Matrix.Translation((s.FORK.x, s.FORK.y, s.reach_ - .55)) @ Matrix.Rotation(math.radians(5) + w, 4, 'Y') @ Matrix.Rotation(math.pi, 4, 'X')
        return M

    def show(s, f):
        super().show(f)
        g = s.g
        for o in bpy.data.objects:
            if o.type == 'MESH' and 'Trident' in o.name:
                o.hide_render = o.hide_viewport = True
        g.sleep(True)
        bpy.context.view_layer.update()
        R_, T = g.root.matrix_world.copy(), s.T
        X_ = (R_.to_3x3() @ Vector((1, 0, 0))).normalized()
        t = f - T if T is not None else 999
        if T is not None:                                            # the whole back works: up and over, then down with it
            le = -13 * Mo.ease((t + 17) / 10) * (1 - Mo.ease((t + 5) / 4)) + 17 * Mo.ease((t + 5) / 5) * (1 - Mo.ease((t - 8) / 14))
            if abs(le) > .01:
                s._turn('Abdomen', Quaternion(X_, math.radians(le)))
        n = sum(d * up_(f, a, b, r, r + 2) for a, b, d, r in s.nods)
        if abs(n) > .01:                                             # a slow, deep nod
            s._turn('Torso', Quaternion(X_, math.radians(.35 * n)))
            s._turn('Neck', Quaternion(X_, math.radians(.35 * n)))
            s._turn('Head', Quaternion(X_, math.radians(.55 * n)))
        held = g.arm.matrix_world @ g.arm.pose.bones[s.bone].matrix @ s.rel
        if s.stood:
            M = s.planted(f)
        elif T is None or t < -18:
            M = held
        else:
            P_ = s.planted(f)
            up = R_ @ Matrix.Translation(s.LIFT) @ Matrix.Rotation(math.radians(-14), 4, 'X') @ Matrix.Rotation(math.pi, 4, 'X')
            k = Mo.ease((t + 18) / 11)
            p = held.translation.lerp(up.translation, k) + (R_.to_3x3() @ Vector((.5, -.5, 0))) * math.sin(math.pi * k)
            q = held.to_quaternion().slerp(up.to_quaternion(), k)
            if t > -4:
                d = min(1, max(0, (t + 4) / 4)) ** 1.6
                p, q = up.translation.lerp(P_.translation, d), up.to_quaternion().slerp(P_.to_quaternion(), d)
            M = Matrix.Translation(p) @ q.to_matrix().to_4x4()
            if t >= 0:
                M = P_
        M = Matrix.Translation(M.translation) @ M.to_quaternion().to_matrix().to_4x4()
        for o in (s.fork, s.pen):
            o.matrix_world = M
        sunny(s.fork, s.nn, M)
        w = 0 if (s.stood or T is None) else Mo.ease((t + 18) / 6) * (1 - Mo.ease((t - 15) / 13))
        if w > 0:                                                    # his arm follows the fork, not the other way round
            S_, E_1, H_1 = s._pt('UpperArm.L'), s._pt('LowerArm.L'), s._pt('Middle1.L')
            tg = H_1.lerp(M.translation, w)
            a, b = (E_1 - S_).length, (H_1 - E_1).length
            d = tg - S_
            L = min(d.length, (a + b) * .995)
            d = d.normalized()
            out = (R_.to_3x3() @ Vector((1, .25, -.55)))
            out = (out - d * out.dot(d)).normalized()
            x = (a * a - b * b + L * L) / (2 * L)
            e = S_ + d * x + out * math.sqrt(max(0, a * a - x * x))
            s._turn('UpperArm.L', (E_1 - S_).rotation_difference(e - S_))
            E_1, H_1 = s._pt('LowerArm.L'), s._pt('Middle1.L')
            s._turn('LowerArm.L', (H_1 - E_1).rotation_difference(S_ + d * L - E_1))
        g.sleep(False)
        return M


def hidefork(K_, v):
    K_.fork.hide_render = K_.pen.hide_render = v
