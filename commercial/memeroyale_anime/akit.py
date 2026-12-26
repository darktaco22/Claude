"""Anime render kit (inside Blender). Cycles writes flat data layers, one sample a pixel at 2x size, no noise:
  alb  flat paint (cel texture + drawn face)      sn  smoothed shading normal (world)      idm  id of character / set part
  Combined  white under one hard sun = cast shadows      Normal, Depth  for the ink lines
cel.py turns them into the picture. Characters are posed on twos by the driver (render.py)."""
import math
import os
import sys

import bpy
import numpy as np
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
COMM = os.path.dirname(HERE)
for p in (HERE, COMM + '/tools', COMM + '/memeroyale_song/video'):
    if p not in sys.path:
        sys.path.insert(0, p)
import kit as K  # noqa: E402
W = os.environ.get('ANI', '/root/ani')
R = math.radians
IDS = {}
SMOOTH = dict(pepe=(26, 44), giga=(3, 16), moodeng=(18, 30))              # smoothing passes: body, head
DECAL = dict(pepe=(-0.25, 1.47, 0.5), giga=(-0.1, 1.66, 0.2))
HEADZ = dict(pepe=1.0, giga=1.47)
RES = (2880, 1620)


def scene(res=RES):
    sc = K.scene(1, res)
    c = sc.cycles
    c.samples, c.use_adaptive_sampling, c.use_denoising = 1, False, False
    c.max_bounces = c.diffuse_bounces = c.glossy_bounces = 0
    c.transparent_max_bounces = 4
    c.pixel_filter_type, c.filter_width = 'BLACKMAN_HARRIS', 0.01
    sc.render.film_transparent = True
    sc.render.use_motion_blur = False
    im = sc.render.image_settings
    im.file_format, im.color_depth, im.exr_codec = 'OPEN_EXR_MULTILAYER', '16', 'ZIP'
    vl = sc.view_layers[0]
    vl.use_pass_z = vl.use_pass_normal = True
    vl.use_pass_object_index = False
    for n, t in (('alb', 'COLOR'), ('sn', 'COLOR'), ('idm', 'VALUE')):
        a = vl.aovs.add()
        a.name, a.type = n, t
    IDS.clear()
    clip_pose.pc = {}                                         # curves of the last scene are freed memory
    return sc


def sun(az, el):
    """The one hard light: compass azimuth (0 = from +Y, 90 = from +X) and elevation, degrees."""
    d = Vector((math.sin(R(az)) * math.cos(R(el)), math.cos(R(az)) * math.cos(R(el)), math.sin(R(el))))
    l = bpy.data.lights.new('sun', 'SUN')
    l.energy, l.angle = math.pi, 0.0
    o = K.link(bpy.data.objects.new('sun', l))
    o.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
    bpy.context.scene['sun'] = tuple(d)
    return d


def lin(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c) + (1,)


def base_mat(name, idm):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out, dif = nt.nodes.new('ShaderNodeOutputMaterial'), nt.nodes.new('ShaderNodeBsdfDiffuse')
    dif.inputs['Color'].default_value = (1, 1, 1, 1)
    nt.links.new(dif.outputs[0], out.inputs[0])
    A = {}
    for n in ('alb', 'sn', 'idm'):
        a = nt.nodes.new('ShaderNodeOutputAOV')
        a.aov_name = n
        A[n] = a
    A['idm'].inputs['Value'].default_value = idm
    return m, nt, A


def vec01(nt, sock):
    """-1..1 vector -> 0..1 colour."""
    v = nt.nodes.new('ShaderNodeVectorMath')
    v.operation = 'MULTIPLY_ADD'
    v.inputs[1].default_value = v.inputs[2].default_value = (.5, .5, .5)
    nt.links.new(sock, v.inputs[0])
    return v.outputs[0]


def paint(name, col, idm=20, tex=None):
    """Flat set paint. tex(nt) -> colour socket, for patterned surfaces."""
    m, nt, A = base_mat(name, idm)
    if tex:
        nt.links.new(tex(nt), A['alb'].inputs['Color'])
    else:
        A['alb'].inputs['Color'].default_value = lin(col)
    nt.links.new(vec01(nt, nt.nodes.new('ShaderNodeNewGeometry').outputs['Normal']), A['sn'].inputs['Color'])
    return m


def image(path, ext='REPEAT', interp='Linear'):
    im = bpy.data.images.load(path, check_existing=True)
    return im


class Toon(K.Actor):
    """A game character repainted for anime."""

    def __init__(self, name, uid, pos=(0, 0, 0), heading=180.0, scale=1.0, face=None, idm=None):
        super().__init__(name, uid, pos, heading, scale)
        self.idm = idm or {'pepe': 1, 'giga': 2, 'moodeng': 3}[uid]
        self.o = o = self.meshes[getattr(self, 'main', 0)]
        me = o.data
        n = len(me.vertices)
        co = np.empty(n * 3)
        me.vertices.foreach_get('co', co)
        M = np.array(self.lean.matrix_world.inverted() @ o.matrix_world)
        self.rest = rest = co.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]
        nr = np.empty(n * 3)
        me.vertices.foreach_get('normal', nr)
        nr = nr.reshape(-1, 3) @ M[:3, :3].T
        nr /= np.linalg.norm(nr, axis=1, keepdims=True) + 1e-9
        for nm, v in (('rest', rest), ('restn', nr), ('sn', nr)):
            a = me.attributes.new(nm, 'FLOAT_VECTOR', 'POINT')
            a.data.foreach_set('vector', v.astype(np.float32).ravel())
        e = np.empty(len(me.edges) * 2, int)
        me.edges.foreach_get('vertices', e)
        self.e = e.reshape(-1, 2)
        self.deg = np.bincount(e, minlength=n)[:, None].astype(float)
        self.head = np.clip((rest[:, 2] - HEADZ.get(uid, 9)) / 0.04, 0, 1)[:, None]
        if uid == 'pepe':                                # the hat keeps its folds
            self.head *= np.clip((1.36 - rest[:, 2]) / 0.03, 0, 1)[:, None]
        m, nt, A = base_mat('toon_' + name, self.idm)
        N = nt.nodes
        at = {}
        for k in ('rest', 'restn', 'sn'):
            at[k] = N.new('ShaderNodeAttribute')
            at[k].attribute_name = k
        t = N.new('ShaderNodeTexImage')
        t.image = image(f'{W}/tex/{uid}_flat.png')
        col = t.outputs['Color']
        self.decal = None
        if uid in DECAL:
            x0, z0, s = DECAL[uid]
            sep, comb = N.new('ShaderNodeSeparateXYZ'), N.new('ShaderNodeCombineXYZ')
            nt.links.new(at['rest'].outputs['Vector'], sep.inputs[0])

            def lin_(sock, a, b):
                q = N.new('ShaderNodeMath')
                q.operation = 'MULTIPLY_ADD'
                q.inputs[1].default_value, q.inputs[2].default_value = a, b
                nt.links.new(sock, q.inputs[0])
                return q.outputs[0]
            nt.links.new(lin_(sep.outputs[0], 1 / s, -x0 / s), comb.inputs[0])
            nt.links.new(lin_(sep.outputs[2], 1 / s, 1 - z0 / s), comb.inputs[1])
            d = self.decal = N.new('ShaderNodeTexImage')
            d.extension, d.interpolation = 'CLIP', 'Cubic'
            nt.links.new(comb.outputs[0], d.inputs[0])
            front = N.new('ShaderNodeMath')
            front.operation = 'LESS_THAN'
            front.inputs[1].default_value = 0.0
            nt.links.new(sep.outputs[1], front.inputs[0])
            a = N.new('ShaderNodeMath')
            a.operation = 'MULTIPLY'
            nt.links.new(front.outputs[0], a.inputs[0])
            nt.links.new(d.outputs['Alpha'], a.inputs[1])
            mx = N.new('ShaderNodeMix')
            mx.data_type = 'RGBA'
            nt.links.new(a.outputs[0], mx.inputs[0])
            nt.links.new(col, mx.inputs[6])
            nt.links.new(d.outputs['Color'], mx.inputs[7])
            col = mx.outputs[2]
            tag = N.new('ShaderNodeMath')                    # id + 0.3 where the drawn face can be: no extra ink there
            tag.operation = 'MULTIPLY_ADD'
            tag.inputs[1].default_value, tag.inputs[2].default_value = 0.3, self.idm
            hz = N.new('ShaderNodeMath')
            hz.operation = 'GREATER_THAN'
            hz.inputs[1].default_value = HEADZ[uid]
            nt.links.new(sep.outputs[2], hz.inputs[0])
            hy = N.new('ShaderNodeMath')
            hy.operation = 'MULTIPLY'
            nt.links.new(hz.outputs[0], hy.inputs[0])
            nt.links.new(front.outputs[0], hy.inputs[1])
            nt.links.new(hy.outputs[0], tag.inputs[0])
            nt.links.new(tag.outputs[0], A['idm'].inputs['Value'])
            self.face(face or {'pepe': 'calm', 'giga': 'smirk'}.get(uid, 'happy'))
        nt.links.new(col, A['alb'].inputs['Color'])
        nt.links.new(vec01(nt, at['sn'].outputs['Vector']), A['sn'].inputs['Color'])
        me.materials.clear()
        me.materials.append(m)

    def face(self, kind):
        self.decal.image = image(f'{W}/tex/{self.uid}_{kind}.png')
        return self

    def shade(self):
        """Per frame: smooth the posed skin's normals so the shadow edge is one clean curve, not sculpt noise."""
        dg = bpy.context.evaluated_depsgraph_get()
        ev = self.o.evaluated_get(dg)
        me = ev.to_mesh()
        n = len(me.vertices)
        v, c = np.empty(n * 3), np.empty(n * 3)
        me.vertices.foreach_get('normal', v)
        me.vertices.foreach_get('co', c)
        ev.to_mesh_clear()
        M = np.array(ev.matrix_world)
        v = v.reshape(-1, 3) @ np.linalg.inv(M[:3, :3])
        c = c.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]
        v /= np.linalg.norm(v, axis=1, keepdims=True) + 1e-9
        body, head = SMOOTH[self.uid]

        def smooth(v, k):
            for _ in range(k):
                s = np.stack([np.bincount(self.e[:, 0], v[self.e[:, 1], j], n) + np.bincount(self.e[:, 1], v[self.e[:, 0], j], n) for j in range(3)], 1)
                v = v + s / np.maximum(self.deg, 1)
                v /= np.linalg.norm(v, axis=1, keepdims=True) + 1e-9
            return v
        b = smooth(v, body)
        if self.uid in HEADZ:
            h = smooth(b, max(0, head - body))
            w = self.head[:, 0] > 0.9
            cen = (c[w].min(0) + c[w].max(0)) / 2
            sph = c - cen
            sph /= np.linalg.norm(sph, axis=1, keepdims=True) + 1e-9
            h = h * 0.45 + sph * 0.55
            b = b * (1 - self.head) + h * self.head
            b /= np.linalg.norm(b, axis=1, keepdims=True) + 1e-9
        self.o.data.attributes['sn'].data.foreach_set('vector', b.astype(np.float32).ravel())
        self.o.data.update()


def shade_all():
    bpy.context.view_layer.update()
    for a in K.ACTORS.values():
        if isinstance(a, Toon):
            a.shade()


def camera(loc, look, lens=50, roll=0.0):
    sc = bpy.context.scene
    cam = sc.camera
    if cam is None:
        cam = K.link(bpy.data.objects.new('cam', bpy.data.cameras.new('cam')))
        cam.data.clip_start, cam.data.clip_end = 0.05, 5000
        sc.camera = cam
    cam.data.lens = lens
    cam.location = loc
    q = (Vector(look) - Vector(loc)).to_track_quat('-Z', 'Y')
    cam.rotation_mode = 'QUATERNION'
    cam.rotation_quaternion = q @ Matrix.Rotation(R(roll), 3, 'Z').to_quaternion()
    return cam


# ------------------------------------------------------------------ key poses (animation is keyed on twos, from code)
PRE = 'mixamorig:'


def clip_pose(act, f, scale=1.0):
    """Every bone's basis from an action at frame f: {bone: (loc, quat)}."""
    if 'pc' not in clip_pose.__dict__:
        clip_pose.pc = {}
    key = act.name_full
    if key not in clip_pose.pc:
        d = {}
        for fc in act.fcurves:
            if '"' not in fc.data_path:
                continue
            d.setdefault(fc.data_path.split('"')[1], {})[(fc.data_path.rsplit('.', 1)[1], fc.array_index)] = fc
        clip_pose.pc[key] = d
    from mathutils import Quaternion
    out = {}
    for b, c in clip_pose.pc[key].items():
        g = lambda p, i, z: c[(p, i)].evaluate(f) if (p, i) in c else z
        q = Quaternion([g('rotation_quaternion', i, 1.0 if i == 0 else 0.0) for i in range(4)])
        q.normalize()
        out[b] = (Vector([g('location', i, 0.0) for i in range(3)]) / scale, q)
    return out


def blend(a, b, w):
    if w <= 0:
        return a
    if w >= 1:
        return b
    return {k: (a[k][0].lerp(b[k][0], w), a[k][1].slerp(b[k][1], w)) if k in a and k in b else (a.get(k) or b[k]) for k in set(a) | set(b)}


def put(actor, pose):
    actor.arm.animation_data_clear()
    for pb in actor.arm.pose.bones:
        pb.rotation_mode = 'QUATERNION'
        v = pose.get(pb.name, (Vector(), Matrix().to_quaternion()))
        pb.location, pb.rotation_quaternion, pb.scale = v[0], v[1], (v[2] if len(v) > 2 else (1, 1, 1))


def key(actor, clip, f, aims=(), hips=(0, 0, 0), turn=None):
    """A key pose: a clip's frame, then bones aimed along directions in the character's own space (x its left, -y ahead, z up).
    aims: (bone, dir) or (bone, dir, twist degrees). hips: shift in metres. turn: {bone: (x, y, z) extra degrees, character axes}."""
    p = clip_pose(actor.clips[clip] if clip in actor.clips else bpy.data.actions[clip], f)
    put(actor, p)
    up = bpy.context.view_layer.update
    P = actor.arm.pose.bones
    if any(hips):
        up()
        m = P[PRE + 'Hips'].matrix.copy()
        m.translation += Vector(hips)
        P[PRE + 'Hips'].matrix = m
    for b, r in (turn or {}).items():
        if PRE + b not in P:
            continue
        up()
        m = P[PRE + b].matrix.copy()
        t = m.translation.copy()
        rot = Matrix.Rotation(R(r[2]), 3, 'Z') @ Matrix.Rotation(R(r[1]), 3, 'Y') @ Matrix.Rotation(R(r[0]), 3, 'X')
        P[PRE + b].matrix = Matrix.Translation(t) @ (rot @ m.to_3x3()).to_4x4()
    for a in aims:
        if PRE + a[0] not in P:                               # some rigs have no hand bones
            continue
        up()
        m = P[PRE + a[0]].matrix.copy()
        t = m.translation.copy()
        d = Vector(a[1]).normalized()
        q = m.to_3x3().col[1].normalized().rotation_difference(d)
        r = q.to_matrix() @ m.to_3x3()
        if len(a) > 2:
            r = Matrix.Rotation(R(a[2]), 3, d) @ r
        P[PRE + a[0]].matrix = Matrix.Translation(t) @ r.to_4x4()
    up()
    return {b.name: (b.location.copy(), b.rotation_quaternion.copy()) for b in P}


def joint(actor, bone, tail=False):
    b = actor.arm.pose.bones[PRE + bone]
    return actor.arm.matrix_world @ (b.tail if tail else b.head)


def place(actor, pos, heading=None, pitch=0.0, roll=0.0):
    """Root position, compass heading, whole-body pitch (positive leans ahead) about the feet."""
    actor.root.location = pos
    if heading is not None:
        actor.root.rotation_euler = (0, 0, R(180 - heading))
    actor.lean.rotation_euler = (R(pitch), R(roll), 0)


def fists(actor, side=0, amount=1.0):
    import hands
    me = actor.o.data
    n = len(me.vertices)
    co = np.empty(n * 3)
    me.vertices.foreach_get('co', co)
    me.vertices.foreach_set('co', hands.curl(co.reshape(-1, 3), actor.uid, side, amount).ravel())
    me.update()


def quad(name, w, h, tex, idm=9):
    """A card: a double-sided picture plane, centred, facing -Y, upright."""
    me = bpy.data.meshes.new(name)
    me.from_pydata([(-w / 2, 0, -h / 2), (w / 2, 0, -h / 2), (w / 2, 0, h / 2), (-w / 2, 0, h / 2)], [], [(0, 1, 2, 3)])
    me.uv_layers.new().data.foreach_set('uv', [0, 0, 1, 0, 1, 1, 0, 1])

    def f(nt):
        t, u, mx, g = nt.nodes.new('ShaderNodeTexImage'), nt.nodes.new('ShaderNodeTexImage'), nt.nodes.new('ShaderNodeMix'), nt.nodes.new('ShaderNodeNewGeometry')
        t.image, u.image = image(tex), image(tex.replace('.png', '_back.png'))
        mx.data_type = 'RGBA'
        nt.links.new(g.outputs['Backfacing'], mx.inputs[0])
        nt.links.new(t.outputs[0], mx.inputs[6])
        nt.links.new(u.outputs[0], mx.inputs[7])
        return mx.outputs[2]
    me.materials.append(paint(name, '', idm, f))
    return K.link(bpy.data.objects.new(name, me))
