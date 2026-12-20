"""Film 3's gag kit: the exaggerated, cartoon-pushed props the jokes lean on (rain, money rain, smoke and steam puffs,
a tumbleweed, a speech bubble, signs and screens, a red-face tint, a bunny suit). Everything is keyed in place, with
no particle caches, so any frame renders on its own (workers render chunks out of order)."""
import math
import os
import random

import bpy
from mathutils import Euler, Matrix, Vector

import common as C

TEX3 = os.path.join(C.W, 'tex3')


def T(name):
    return os.path.join(TEX3, name)


def emis(name, color, strength=3.0):
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    em = nt.nodes.new('ShaderNodeEmission')
    em.inputs['Color'].default_value = (*color[:3], 1)
    em.inputs['Strength'].default_value = strength
    nt.links.new(em.outputs[0], out.inputs['Surface'])
    return m


def alpha_img(name, path, emit=0.0, rough=0.6):
    """Image with its alpha cut out (bubbles, chat, decals); emit > 0 makes it self-lit like a screen."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    ti = nt.nodes.new('ShaderNodeTexImage')
    ti.image = bpy.data.images.load(path, check_existing=True)
    ti.extension = 'CLIP'
    nt.links.new(ti.outputs['Color'], b.inputs['Base Color'])
    nt.links.new(ti.outputs['Alpha'], b.inputs['Alpha'])
    b.inputs['Roughness'].default_value = rough
    if emit:
        nt.links.new(ti.outputs['Color'], b.inputs['Emission Color'])
        b.inputs['Emission Strength'].default_value = emit
    m.blend_method = 'HASHED'
    return m


def screen(name, w, h, loc, path, rot=(90, 0, 0), emit=1.2):
    """A glowing screen (image as emission) of w x h metres standing up facing -Y with the default rot."""
    return C.plane(name, w, h, loc, C.image_mat(f'{name}_m', path, emit), rot=rot)


def keys(obj, path, frames, interp=None):
    """frames: [(frame, value), ...]; obj.<path> is set to each value and keyed."""
    for f, v in frames:
        setattr(obj, path, v)
        obj.keyframe_insert(path, frame=max(1, int(f)))
    if interp:
        set_interp(obj, interp)


def set_interp(obj, kind):
    ad = obj.animation_data
    if ad and ad.action:
        for fc in ad.action.fcurves:
            for k in fc.keyframe_points:
                k.interpolation = kind


def key_socket(sock, frames, interp=None):
    """Key a node input's default_value: frames [(frame, value)]."""
    for f, v in frames:
        sock.default_value = v
        sock.keyframe_insert('default_value', frame=f)
    if interp:
        nt = sock.id_data
        if nt.animation_data and nt.animation_data.action:
            for fc in nt.animation_data.action.fcurves:
                for k in fc.keyframe_points:
                    k.interpolation = interp


def pop_in(obj, f, scale=None, overshoot=1.25, dur=6):
    """Cartoon pop: zero, overshoot, settle."""
    s = Vector(scale or obj.scale)
    for fr, k in ((1, 0.0), (f - 1, 0.0), (f + dur // 2, overshoot), (f + dur, 1.0)):
        obj.scale = s * k
        obj.keyframe_insert('scale', frame=max(1, fr))


def show_between(obj, f0, f1):
    C.key_vis(obj, [(f0, f1)])


# ---------------------------------------------------------------- weather and debris (looping falling meshes)
def falling(name, kind, centre, size, n, f0, f1, fall=6.0, seed=1, material=None, piece=(0.004, 0.25), spin=False):
    """A block of n pieces (rain streaks or bills) that falls by `fall` metres per second and loops: one mesh twice
    the block height, moved down at constant speed with a repeating curve. centre/size: the box it fills."""
    rnd = random.Random(seed)
    sx, sy, sz = size
    verts, faces = [], []
    for i in range(n):
        x = centre[0] + rnd.uniform(-sx / 2, sx / 2)
        y = centre[1] + rnd.uniform(-sy / 2, sy / 2)
        for copy in (0, 1):
            z = centre[2] + rnd.uniform(-sz / 2, sz / 2) + copy * sz
            b = len(verts)
            if kind == 'rain':
                w, h = piece
                verts += [(x - w, y, z), (x + w, y, z), (x + w, y, z + h), (x - w, y, z + h)]
            else:                                    # bills/confetti: small tilted rectangles
                w, h = piece
                rz, rx = rnd.uniform(0, 6.28), rnd.uniform(-1.2, 1.2)
                M = Euler((rx, rnd.uniform(-0.6, 0.6), rz)).to_matrix()
                for cx, cy in ((-w, -h), (w, -h), (w, h), (-w, h)):
                    v = M @ Vector((cx, cy, 0))
                    verts.append((x + v.x, y + v.y, z + v.z))
            faces.append((b, b + 1, b + 2, b + 3))
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    uv = me.uv_layers.new()
    for i, l in enumerate(me.loops):
        uv.data[i].uv = ((0, 0), (1, 0), (1, 1), (0, 1))[l.vertex_index % 4]
    o = C.link(bpy.data.objects.new(name, me))
    if material:
        me.materials.append(material)
    o['cine_ignore'] = True
    o.visible_shadow = kind != 'rain'
    period = sz / fall * C.FPS
    o.location = (0, 0, 0)
    o.keyframe_insert('location', index=2, frame=1)
    o.location.z = -sz
    o.keyframe_insert('location', index=2, frame=1 + period)
    fc = o.animation_data.action.fcurves.find('location', index=2)
    for k in fc.keyframe_points:
        k.interpolation = 'LINEAR'
    fc.modifiers.new('CYCLES')
    if spin:
        o.rotation_euler = (0, 0, 0)
        o.keyframe_insert('rotation_euler', index=2, frame=1)
        o.rotation_euler.z = 0.0
    C.key_vis(o, [(f0, f1)])
    return o


def puffs(name, origin, f0, f1, n=14, color=(0.85, 0.85, 0.85), spread=0.4, rise=1.2, size=(0.15, 0.6), seed=3,
          dirn=(0, 0, 1), alpha=0.85, emit=0.0):
    """Cartoon smoke / steam / dust: soft spheres that bloom out along dirn, grow and vanish. Born between f0 and f1."""
    rnd = random.Random(seed)
    m = bpy.data.materials.new(f'{name}_m')
    m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*color, 1)
    b.inputs['Roughness'].default_value = 1.0
    b.inputs['Alpha'].default_value = alpha
    if emit:
        b.inputs['Emission Color'].default_value = (*color, 1)
        b.inputs['Emission Strength'].default_value = emit
    m.blend_method = 'HASHED'
    d = Vector(dirn).normalized()
    objs = []
    for i in range(n):
        o = C.sphere(f'{name}{i}', 1.0, origin, m, seg=16)
        o['cine_ignore'] = True
        o.visible_shadow = False
        b0 = f0 + (f1 - f0) * i / max(1, n - 1) + rnd.uniform(-1, 1)
        life = rnd.uniform(14, 26)
        side = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-0.3, 0.3))) * spread
        p0 = Vector(origin) + side * 0.2
        p1 = Vector(origin) + d * rise * rnd.uniform(0.6, 1.2) + side
        r0, r1 = size[0] * rnd.uniform(0.6, 1.0), size[1] * rnd.uniform(0.7, 1.2)
        for f, loc, r in ((1, p0, 0.0), (b0 - 1, p0, 0.0), (b0, p0, r0), (b0 + life * 0.6, p0.lerp(p1, 0.7), r1 * 0.85),
                          (b0 + life, p1, 0.0)):
            o.location = loc
            o.scale = (r, r, r * 0.85)
            o.keyframe_insert('location', frame=max(1, int(f)))
            o.keyframe_insert('scale', frame=max(1, int(f)))
        objs.append(o)
    return objs


def tumbleweed(name, path, f0, f1, r=0.12):
    """A wire tumbleweed rolling along a straight path [(x, y, z) start, end] between f0 and f1."""
    o = C.sphere(name, r, path[0], C.mat('tumble_m', (0.42, 0.3, 0.16), 0.9), seg=10)
    w = o.modifiers.new('wire', 'WIREFRAME')
    w.thickness = 0.012
    o.modifiers.new('sub', 'SUBSURF').levels = 1
    a, b = Vector(path[0]), Vector(path[1])
    rolls = (b - a).length / (2 * math.pi * r)
    ax = (b - a).normalized().cross(Vector((0, 0, 1)))
    for f, u in ((f0, 0.0), (f1, 1.0)):
        p = a.lerp(b, u)
        p.z += abs(math.sin(u * math.pi * 3)) * r * 0.8         # small hops
        o.location = p
        o.rotation_euler = (Matrix.Rotation(-u * rolls * 2 * math.pi, 4, ax)).to_euler()
        o.keyframe_insert('location', frame=f)
        o.keyframe_insert('rotation_euler', frame=f)
    set_interp(o, 'LINEAR')
    o['cine_ignore'] = True
    return o


def bubble(name, loc, width, face_dir, path=None, emit=0.6):
    """Speech-bubble billboard (comic) facing direction face_dir (a world vector toward the camera)."""
    # F3_CLEAN=1 builds the no-cursing cut (HOLY COW)
    path = path or T('f3_bubble_clean.png' if os.environ.get('F3_CLEAN') else 'f3_bubble.png')
    o = C.plane(name, width, width * 0.64, loc, alpha_img(f'{name}_m', path, emit=emit))
    fd = Vector(face_dir).normalized()
    o.rotation_euler = fd.to_track_quat('Z', 'Y').to_euler()
    o.visible_shadow = False
    o['cine_ignore'] = True
    return o


def red_face(fac_holder):
    """tint for people.load: the head colour mixes toward tomato red by a keyable factor (the kid's rage)."""
    def tint(nt, sock, _ti):
        mx = nt.nodes.new('ShaderNodeMix')
        mx.data_type = 'RGBA'
        mx.blend_type = 'MULTIPLY'
        mx.inputs['Factor'].default_value = 0.0
        mx.inputs['B'].default_value = (1.0, 0.08, 0.04, 1)
        nt.links.new(sock, mx.inputs['A'])
        fac_holder.append(mx.inputs['Factor'])
        return mx.outputs['Result']
    return {'head': tint}


HEAD_BONES = ('Head', 'Eye', 'Jaw', 'Lip', 'Cheek', 'Mouth', 'Brow', 'Nose', 'MMiddle', 'Ear', 'Tongue', 'Teeth', 'Forehead')


def _drop_head(c):
    """Delete the vertices mostly weighted to the head and face bones (the face shows through the hood)."""
    import bmesh
    names = {g.index: g.name for g in c.vertex_groups}
    me = c.data
    drop = set()
    for v in me.vertices:
        best, bw = None, 0.0
        for g in v.groups:
            if g.weight > bw:
                best, bw = names.get(g.group, ''), g.weight
        if best and any(k in best for k in HEAD_BONES) and 'Neck' not in best:
            drop.add(v.index)
    bm = bmesh.new()
    bm.from_mesh(me)
    bm.verts.ensure_lookup_table()
    bmesh.ops.delete(bm, geom=[bm.verts[i] for i in drop], context='VERTS')
    bm.to_mesh(me)
    bm.free()


def shell(a, name, color=(0.92, 0.93, 0.95), thick=1.6, rough=0.55, head=False):
    """A full-body cover over a person (bunny suit, camo): copies of the skinned meshes pushed out along the normals,
    with one material. The person under it stays (hands and eyes are covered by the shell)."""
    m = C.mat(f'{name}_m', color, rough)
    out = []
    for me in a.meshes:
        c = me.copy()
        c.data = me.data.copy()
        C.link(c)
        c.parent = me.parent
        c.matrix_parent_inverse = me.matrix_parent_inverse.copy()
        for mod in c.modifiers:
            if mod.type == 'ARMATURE':
                mod.object = a.rig
        if not head:
            _drop_head(c)
        dm = c.modifiers.new('puff', 'DISPLACE')
        dm.strength = thick                   # mesh space is centimetres (rig at 0.01)
        dm.mid_level = 0.0
        c.data.materials.clear()
        c.data.materials.append(m)
        for p in c.data.polygons:
            p.material_index = 0
        out.append(c)
    return out


def camo_mat(name='camo'):
    """Woodland camo: three noise thresholds over an olive base (object space, so it rides on the skinned shell)."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    tc = nt.nodes.new('ShaderNodeTexCoord')
    prev = None
    cols = [(0.16, 0.19, 0.08), (0.09, 0.07, 0.04), (0.32, 0.29, 0.17), (0.04, 0.05, 0.03)]
    base = nt.nodes.new('ShaderNodeRGB')
    base.outputs[0].default_value = (*cols[0], 1)
    prev = base.outputs[0]
    for i, c in enumerate(cols[1:]):
        nz = nt.nodes.new('ShaderNodeTexNoise')
        nz.inputs['Scale'].default_value = 0.06 + i * 0.03
        nz.inputs['Detail'].default_value = 3
        nz.inputs['W'].default_value = i * 3.1 if 'W' in nz.inputs else 0
        nt.links.new(tc.outputs['Object'], nz.inputs['Vector'])
        ramp = nt.nodes.new('ShaderNodeValToRGB')
        ramp.color_ramp.interpolation = 'CONSTANT'
        ramp.color_ramp.elements[1].position = 0.55
        nt.links.new(nz.outputs['Fac'], ramp.inputs['Fac'])
        mx = nt.nodes.new('ShaderNodeMix')
        mx.data_type = 'RGBA'
        mx.inputs['B'].default_value = (*c, 1)
        nt.links.new(ramp.outputs['Color'], mx.inputs['Factor'])
        nt.links.new(prev, mx.inputs['A'])
        prev = mx.outputs['Result']
    nt.links.new(prev, b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = 0.85
    return m


def rounded(name, size, loc, material=None, r=0.02, rot=(0, 0, 0)):
    return C.box(name, size, loc, material, rot=rot, bevel=r)


def phone(name, loc, rot, tex, h=0.15):
    """A phone: black slab with a glowing screen on its -Y face (local)."""
    root = C.link(bpy.data.objects.new(f'{name}_root', None))
    body = C.box(f'{name}_body', (h * 0.48, 0.009, h), (0, 0, 0), C.mat('phone_black', (0.02, 0.02, 0.025), 0.25), bevel=0.006)
    scr = C.plane(f'{name}_scr', h * 0.44, h * 0.92, (0, -0.0047, 0), C.image_mat(f'{name}_sm', tex, 1.3), rot=(90, 0, 0))
    for o in (body, scr):
        o.parent = root
    root.location = loc
    root.rotation_euler = [math.radians(v) for v in rot]
    return root, scr


def swap_image(mat, frames):
    """Switch a screen material's image at frames: [(frame, path)] (keyed by duplicating nodes and a mix)."""
    nt = mat.node_tree
    b = nt.nodes['Principled BSDF']
    prev = None
    for i, (f, path) in enumerate(frames):
        ti = nt.nodes.new('ShaderNodeTexImage')
        ti.image = bpy.data.images.load(path, check_existing=True)
        if prev is None:
            prev = ti.outputs['Color']
            continue
        mx = nt.nodes.new('ShaderNodeMix')
        mx.data_type = 'RGBA'
        nt.links.new(prev, mx.inputs['A'])
        nt.links.new(ti.outputs['Color'], mx.inputs['B'])
        key_socket(mx.inputs['Factor'], [(1, 0.0), (f - 1, 0.0), (f, 1.0)], 'CONSTANT')
        prev = mx.outputs['Result']
    nt.links.new(prev, b.inputs['Base Color'])
    nt.links.new(prev, b.inputs['Emission Color'])


def screen_seq(name, w, h, loc, frames, rot=(90, 0, 0), emit=1.2):
    """A screen whose picture changes at frames [(frame, path), ...] (the first applies from frame 1)."""
    o = C.plane(name, w, h, loc, None, rot=rot)
    m = bpy.data.materials.new(f'{name}_m')
    m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (0, 0, 0, 1)
    b.inputs['Emission Strength'].default_value = emit
    b.inputs['Roughness'].default_value = 0.3
    swap_image(m, frames)
    o.data.materials.append(m)
    return o


def cloud(name, loc, scale=1.0, color=(0.25, 0.27, 0.3), seed=4):
    rnd = random.Random(seed)
    m = C.mat(f'{name}_m', color, 1.0)
    root = C.link(bpy.data.objects.new(name, None))
    for i in range(9):
        s = C.sphere(f'{name}_{i}', rnd.uniform(0.22, 0.4), (rnd.uniform(-0.5, 0.5), rnd.uniform(-0.18, 0.18),
                                                             rnd.uniform(-0.08, 0.14)), m, seg=16)
        s.parent = root
        s['cine_ignore'] = True
    root.location = loc
    root.scale = (scale,) * 3
    return root


def glow_ring(name, loc, r, color, strength=8.0, thick=0.01, rot=(90, 0, 0)):
    cu = bpy.data.curves.new(name, 'CURVE')
    cu.dimensions = '3D'
    cu.bevel_depth = thick
    sp = cu.splines.new('NURBS')
    pts = [(r * math.cos(2 * math.pi * i / 16), r * math.sin(2 * math.pi * i / 16), 0, 1) for i in range(16)]
    sp.points.add(len(pts) - 1)
    for p, c in zip(sp.points, pts):
        p.co = c
    sp.use_cyclic_u = True
    o = C.link(bpy.data.objects.new(name, cu))
    o.location = loc
    o.rotation_euler = [math.radians(v) for v in rot]
    o.data.materials.append(emis(f'{name}_m', color, strength))
    return o


def sit(a, seat_z=0.48, arms='lap', lean=5.0, head=(0, 0, 0)):
    """Seat a Rocketbox person (not Zach) on a seat of height seat_z at its root. arms: lap, controller (held at the
    chest), overhead (both hands up high), spike (arms thrown down and forward), wide (arms flung out), mug."""
    import zach
    from mathutils import Quaternion
    A = zach.aim
    with C.posing(a):
        rig = a.rig
        C.reset_pose(rig)
        zach.rotate_world(rig, 'Bip01 Spine', Quaternion((1, 0, 0), math.radians(lean)))
        for s, sx in (('L', 1), ('R', -1)):
            A(rig, f'Bip01 {s} Thigh', (0.1 * sx, -1, -0.02))
            A(rig, f'Bip01 {s} Calf', (0.03 * sx, -0.2, -1))
            A(rig, f'Bip01 {s} Foot', (0.05 * sx, -1, -0.15))
        P = {
            'lap': ((0.14, -0.1, -1), (-0.4, -0.72, -0.56), (-0.35, -0.7, -0.62)),
            'controller': ((0.14, -0.35, -0.93), (-0.5, -0.85, 0.15), (-0.55, -0.8, 0.1)),
            'overhead': ((0.25, -0.15, 0.95), (-0.15, -0.2, 1), (-0.2, -0.2, 1)),
            'spike': ((0.2, -0.9, -0.35), (-0.15, -0.6, -0.8), (-0.1, -0.4, -0.9)),
            'wide': ((0.95, -0.2, 0.25), (0.8, -0.1, 0.6), (0.7, 0, 0.7)),
            'mug': ((0.14, -0.3, -0.95), (-0.15, -0.75, 0.6), (-0.1, -0.6, 0.8)),
        }[arms]
        for s, sx in (('L', 1), ('R', -1)):
            up, fo, ha = P
            if arms == 'mug' and s == 'L':
                up, fo, ha = (0.14, -0.1, -1), (-0.4, -0.72, -0.56), (-0.35, -0.7, -0.62)
            A(rig, f'Bip01 {s} UpperArm', (up[0] * sx, up[1], up[2]))
            A(rig, f'Bip01 {s} Forearm', (fo[0] * sx, fo[1], fo[2]))
            A(rig, f'Bip01 {s} Hand', (ha[0] * sx, ha[1], ha[2]))
        zach.curl_fingers(rig, 'L', 40)
        zach.curl_fingers(rig, 'R', 40)
        if any(head):
            C.turn_head(a, *head)
        bpy.context.view_layer.update()
        hip = zach._world_head(rig, 'Bip01 L Thigh')
        rig.location.z += (seat_z + 0.08) - hip.z
        bpy.context.view_layer.update()


def mouth(a, jaw_deg):
    """Open a Rocketbox person's jaw (scream, laugh) on top of the current pose."""
    import zach
    from mathutils import Quaternion
    with C.posing(a):
        zach.rotate_world(a.rig, 'Bip01 MJaw', Quaternion((1, 0, 0), math.radians(jaw_deg)))


def hands_mid(a):
    """World point between the two hands (where a held controller sits)."""
    import zach
    bpy.context.view_layer.update()
    return (zach._world_head(a.rig, 'Bip01 L Hand') + zach._world_head(a.rig, 'Bip01 R Hand')) / 2


def controller(name, loc, color=(0.04, 0.04, 0.045), led=(0.2, 0.6, 1.0)):
    """A generic game controller: body, two grips, sticks, a light bar."""
    root = C.link(bpy.data.objects.new(f'{name}_root', None))
    m = C.mat(f'{name}_m', color, 0.35)
    parts = [C.box(f'{name}_body', (0.15, 0.06, 0.03), (0, 0, 0), m, bevel=0.012)]
    for sx in (1, -1):
        g = C.cyl(f'{name}_grip{sx}', 0.022, 0.08, (0.055 * sx, 0.035, -0.008), m, rot=(80, 0, 15 * sx))
        st = C.cyl(f'{name}_stick{sx}', 0.009, 0.014, (0.03 * sx, 0.0, 0.02), C.mat('stick_m', (0.1, 0.1, 0.1), 0.6))
        parts += [g, st]
    bar = C.box(f'{name}_led', (0.06, 0.004, 0.006), (0, -0.031, 0.008), emis(f'{name}_ledm', led, 0.0))
    parts.append(bar)
    for p in parts:
        p.parent = root
        p['cine_ignore'] = True
    root.location = loc
    return root, bar.data.materials[0].node_tree.nodes['Emission'].inputs['Strength']


def zpose(a, frame, head=(0, 0, 0), smile=0.6, jaw=0.0, squint=0.0, brows=0.0, hands='lap', bed=False):
    """Zach's pose like common.zach_pose, plus squint (0..1: lids close toward a gunslinger stare) and brows
    (-1 knit down .. +1 shot up, the Holy shit face)."""
    import zach
    from mathutils import Quaternion
    z = a.z
    with C.posing(a):
        if bed:
            C._pose_bed(a)
        else:
            zach.pose_seated(z, hands)
        if any(head):
            C.turn_head(a, *head)
        zach.smile(z, smile)
        if jaw:
            zach.rotate_world(a.rig, 'Bip01 MJaw', Quaternion((1, 0, 0), math.radians(jaw)))
        rig = a.rig
        for s in ('L', 'R'):
            if squint:
                zach._nudge(rig, f'Bip01 {s}EyeBlinkTop', Vector((0, 0, -0.0045 * squint)))
                zach._nudge(rig, f'Bip01 {s}EyeBlinkBottom', Vector((0, 0, 0.0025 * squint)))
            if brows:
                for b, k in (('InnerEyebrow', 1.0), ('OuterEyebrow', 0.8)):
                    zach._nudge(rig, f'Bip01 {s}{b}', Vector((0, 0, 0.007 * brows * k)))
                if brows > 0:
                    zach._nudge(rig, f'Bip01 {s}EyeBlinkTop', Vector((0, 0, 0.002 * brows)))
        if brows:
            zach._nudge(rig, 'Bip01 MMiddleEyebrow', Vector((0, 0, 0.006 * brows)))
    C.key_pose(a, frame)


def stand_pose(a, kind, head=(0, 0, 0)):
    """Standing poses beyond common.stand: thumbs (stiff double thumbs-up), binder (both hands holding a binder open at
    the chest), cross (arms crossed), mug (one hand raised holding a mug)."""
    import zach
    A = zach.aim
    with C.posing(a):
        C._stand(a, 'down', (0, 0, 0))
        rig = a.rig
        def side(s, upper, fore, hand):
            sx = 1 if s == 'L' else -1
            A(rig, f'Bip01 {s} UpperArm', (upper[0] * sx, upper[1], upper[2]))
            A(rig, f'Bip01 {s} Forearm', (fore[0] * sx, fore[1], fore[2]))
            A(rig, f'Bip01 {s} Hand', (hand[0] * sx, hand[1], hand[2]))
        if kind == 'thumbs':
            for s in ('L', 'R'):
                side(s, (0.3, -0.35, -0.88), (0.15, -0.95, 0.3), (0.1, -0.5, 0.85))
                zach.curl_fingers(rig, s, 85)
                for c, d in (('Finger0', 'Finger01'), ('Finger01', 'Finger02')):
                    zach.LIMB.setdefault(f'Bip01 {s} {c}', f'Bip01 {s} {d}')
                A(rig, f'Bip01 {s} Finger0', (0.0, -0.1, 1.0))
                A(rig, f'Bip01 {s} Finger01', (0.0, 0.0, 1.0))
        elif kind == 'binder':
            for s in ('L', 'R'):
                side(s, (0.25, -0.3, -0.9), (-0.25, -0.9, 0.35), (-0.35, -0.8, 0.45))
        elif kind == 'cross':
            for s in ('L', 'R'):
                side(s, (0.3, -0.2, -0.92), (-0.85, -0.45, 0.25), (-0.9, -0.3, 0.2))
        if any(head):
            C.turn_head(a, *head)
        bpy.context.view_layer.update()


def robot_arm(name, loc, heading, color=(0.9, 0.38, 0.03)):
    """An industrial welding robot (base, turret, two links, a torch). Returns (turret, torch_tip_empty): key the
    turret's rotation_euler.z to make it turn and watch something."""
    paint = C.mat(f'robot_paint', color, 0.35, coat=0.5)
    dark = C.mat('robot_dark', (0.05, 0.05, 0.055), 0.4)
    root = C.link(bpy.data.objects.new(name, None))
    root.location = loc
    root.rotation_euler = (0, 0, math.radians(180 - heading))
    C.cyl(f'{name}_base', 0.32, 0.3, (0, 0, 0.15), dark).parent = root
    tur = C.link(bpy.data.objects.new(f'{name}_turret', None))
    tur.parent = root
    tur.location = (0, 0, 0.3)
    C.cyl(f'{name}_tur', 0.26, 0.35, (0, 0, 0.17), paint).parent = tur
    sh = C.link(bpy.data.objects.new(f'{name}_shoulder', None))
    sh.parent = tur
    sh.location = (0, 0, 0.4)
    sh.rotation_euler = (math.radians(-25), 0, 0)
    C.box(f'{name}_upper', (0.2, 0.22, 1.1), (0, 0, 0.55), paint, bevel=0.04).parent = sh
    el = C.link(bpy.data.objects.new(f'{name}_elbow', None))
    el.parent = sh
    el.location = (0, 0, 1.1)
    el.rotation_euler = (math.radians(-95), 0, 0)
    C.box(f'{name}_fore', (0.16, 0.16, 0.9), (0, 0, 0.45), paint, bevel=0.03).parent = el
    C.cyl(f'{name}_wrist', 0.08, 0.14, (0, 0, 0.95), dark).parent = el
    C.cyl(f'{name}_torch', 0.025, 0.25, (0, 0, 1.12), C.mat('robot_steel', (0.7, 0.7, 0.72), 0.2, metal=1)).parent = el
    tip = C.link(bpy.data.objects.new(f'{name}_tip', None))
    tip.parent = el
    tip.location = (0, 0, 1.25)
    for o in [root] + list(root.children_recursive):
        o['cine_ignore'] = True
    return tur, tip


# ---------------------------------------------------------------- the factory's showroom of absurd machines (original)
def _face(root, loc, heading):
    root.location = loc
    root.rotation_euler = (0, 0, math.radians(180 - heading))      # front is local -Y, like the people


def mech(name, loc, heading, accent=(0.95, 0.45, 0.05), eye=(0.2, 0.9, 1.0)):
    """A 6 m industrial mech, front -Y. Returns (root, head_pivot, core_emission_socket)."""
    body = C.mat(f'{name}_body', (0.13, 0.14, 0.16), 0.35, metal=0.7)
    acc = C.mat(f'{name}_acc', accent, 0.4, coat=0.4)
    dark = C.mat('mech_dark', (0.03, 0.03, 0.035), 0.5)
    root = C.link(bpy.data.objects.new(name, None))
    parts = []
    for sx in (-0.75, 0.75):
        parts += [C.box(f'{name}_foot{sx}', (0.95, 1.5, 0.35), (sx, -0.15, 0.18), dark, bevel=0.08),
                  C.box(f'{name}_shin{sx}', (0.6, 0.7, 1.6), (sx, 0, 1.15), body, bevel=0.1),
                  C.box(f'{name}_shinplate{sx}', (0.5, 0.12, 1.1), (sx, -0.38, 1.2), acc, bevel=0.04),
                  C.sphere(f'{name}_knee{sx}', 0.36, (sx, -0.05, 2.0), dark),
                  C.box(f'{name}_thigh{sx}', (0.62, 0.7, 1.3), (sx, 0.05, 2.7), body, bevel=0.1)]
    parts += [C.box(f'{name}_pelvis', (2.0, 1.1, 0.6), (0, 0.05, 3.45), dark, bevel=0.1),
              C.box(f'{name}_torso', (2.6, 1.6, 1.7), (0, 0.05, 4.5), body, bevel=0.25),
              C.box(f'{name}_chestplate', (1.6, 0.15, 0.9), (0, -0.78, 4.65), acc, bevel=0.06)]
    core_m = emis(f'{name}_core', eye, 6.0)
    parts.append(C.cyl(f'{name}_core', 0.28, 0.08, (0, -0.86, 4.6), core_m, rot=(90, 0, 0), verts=24))
    for sx in (-1, 1):
        parts += [C.box(f'{name}_pauldron{sx}', (1.0, 1.25, 0.65), (sx * 1.65, 0.05, 5.15), acc, bevel=0.18),
                  C.box(f'{name}_upperarm{sx}', (0.55, 0.55, 1.4), (sx * 1.7, 0.05, 4.15), body, bevel=0.08),
                  C.cyl(f'{name}_cannon{sx}', 0.3, 1.6, (sx * 1.7, -0.55, 3.25), dark, rot=(90, 0, 0), verts=16),
                  C.cyl(f'{name}_muzzle{sx}', 0.18, 0.05, (sx * 1.7, -1.36, 3.25), emis(f'{name}_muz', eye, 4.0), rot=(90, 0, 0),
                        verts=16)]
    for p in parts:
        p.parent = root
    head = C.link(bpy.data.objects.new(f'{name}_head', None))
    head.parent = root
    head.location = (0, 0, 5.45)
    for p in (C.box(f'{name}_skull', (0.85, 0.85, 0.6), (0, 0, 0.32), body, bevel=0.12),
              C.box(f'{name}_visor', (0.72, 0.06, 0.14), (0, -0.43, 0.36), emis(f'{name}_eye', eye, 12.0)),
              C.cyl(f'{name}_antenna', 0.02, 0.6, (0.3, 0.15, 0.9), dark, verts=8)):
        p.parent = head
    _face(root, loc, heading)
    for o in [root] + list(root.children_recursive):
        o['cine_ignore'] = True
    return root, head, core_m.node_tree.nodes['Emission'].inputs['Strength']


def robodog(name, color=(0.85, 0.85, 0.82)):
    """A quadruped robot about knee height, front -Y. Returns (root, [hip pivots FL, FR, BL, BR])."""
    shell_m = C.mat(f'{name}_shell', color, 0.35, coat=0.6)
    dark = C.mat('dog_dark', (0.03, 0.03, 0.035), 0.5)
    root = C.link(bpy.data.objects.new(name, None))
    for p in (C.box(f'{name}_body', (0.3, 0.7, 0.2), (0, 0, 0.5), shell_m, bevel=0.06),
              C.box(f'{name}_head', (0.22, 0.24, 0.16), (0, -0.44, 0.58), shell_m, bevel=0.05),
              C.box(f'{name}_eyes', (0.18, 0.02, 0.04), (0, -0.565, 0.6), emis('dog_eye', (0.2, 0.9, 1.0), 10.0)),
              C.cyl(f'{name}_tail', 0.012, 0.25, (0, 0.4, 0.68), dark, rot=(-30, 0, 0), verts=8)):
        p.parent = root
    hips = []
    for sy in (-0.26, 0.26):
        for sx in (-0.14, 0.14):
            h = C.link(bpy.data.objects.new(f'{name}_hip{sx}{sy}', None))
            h.parent = root
            h.location = (sx, sy, 0.45)
            C.box(f'{name}_leg{sx}{sy}', (0.06, 0.07, 0.44), (0, 0, -0.22), dark, bevel=0.02).parent = h
            C.sphere(f'{name}_paw{sx}{sy}', 0.04, (0, 0, -0.44), dark).parent = h
            hips.append(h)
    for o in [root] + list(root.children_recursive):
        o['cine_ignore'] = True
    return root, hips


def drone(name, led=(1.0, 0.2, 0.1)):
    root = C.link(bpy.data.objects.new(name, None))
    dark = C.mat('drone_dark', (0.04, 0.04, 0.045), 0.4)
    for p in (C.box(f'{name}_body', (0.16, 0.16, 0.06), (0, 0, 0), dark, bevel=0.02),
              C.sphere(f'{name}_led', 0.02, (0, -0.08, 0), emis(f'drone_led{led}', led, 15.0))):
        p.parent = root
    for sx in (-0.13, 0.13):
        for sy in (-0.13, 0.13):
            C.box(f'{name}_arm{sx}{sy}', (0.02, 0.02, 0.02), (sx / 2, sy / 2, 0), dark).parent = root
            C.cyl(f'{name}_rotor{sx}{sy}', 0.055, 0.004, (sx, sy, 0.03), C.mat('drone_rotor', (0.06, 0.06, 0.065), 0.4),
                  verts=16).parent = root
    for o in [root] + list(root.children_recursive):
        o['cine_ignore'] = True
    return root


def walker_car(name, loc, heading, paint=(0.7, 0.05, 0.06)):
    """A sports car standing on four mechanical legs. Returns (root, body_pivot) - key the pivot to bow."""
    car_m = C.mat(f'{name}_paint', paint, 0.2, coat=1.0)
    glass = C.mat('wc_glass', (0.02, 0.025, 0.03), 0.05, metal=0.3)
    dark = C.mat('mech_dark', (0.03, 0.03, 0.035), 0.5)
    root = C.link(bpy.data.objects.new(name, None))
    for sx in (-0.75, 0.75):
        for sy in (-1.3, 1.3):
            for p in (C.box(f'{name}_thigh{sx}{sy}', (0.18, 0.18, 1.1), (sx * 1.25, sy, 1.55), dark, rot=(0, 25 * (1 if sx > 0 else -1), 0)),
                      C.sphere(f'{name}_knee{sx}{sy}', 0.13, (sx * 1.5, sy, 1.0), dark),
                      C.box(f'{name}_shin{sx}{sy}', (0.15, 0.15, 1.0), (sx * 1.5, sy, 0.5), dark),
                      C.cyl(f'{name}_foot{sx}{sy}', 0.2, 0.08, (sx * 1.5, sy, 0.04), dark, verts=12)):
                p.parent = root
    body = C.link(bpy.data.objects.new(f'{name}_bodypiv', None))
    body.parent = root
    body.location = (0, 0, 2.0)
    for p in (C.box(f'{name}_lower', (1.85, 4.4, 0.55), (0, 0, 0.2), car_m, bevel=0.18),
              C.box(f'{name}_cab', (1.5, 2.0, 0.45), (0, 0.35, 0.65), glass, bevel=0.18),
              C.box(f'{name}_lights', (1.5, 0.04, 0.08), (0, -2.21, 0.3), emis('wc_head', (1.0, 0.95, 0.85), 20.0))):
        p.parent = body
    _face(root, loc, heading)
    for o in [root] + list(root.children_recursive):
        o['cine_ignore'] = True
    return root, body


def connect_prompt(name, loc, face_to, f_on, f_off, w=0.9):
    """The CONNECT? holo panel: pops in at f_on facing face_to, flickers out at f_off."""
    p = C.plane(name, w, w * 520 / 900, (0, 0, 0), alpha_img(f'{name}_m', T('f3_connect.png'), emit=2.5), rot=(90, 0, 0))
    p.location = loc
    d = Vector(face_to) - Vector(loc)
    p.rotation_euler = (math.radians(90), 0, math.atan2(d.x, -d.y))
    p.visible_shadow = False
    p['cine_ignore'] = True
    s = Vector((1, 1, 1))
    frames = [(1, s * 0), (f_on - 1, s * 0), (f_on + 2, s * 1.2), (f_on + 4, s), (f_off, s), (f_off + 1, s * 0),
              (f_off + 2, s), (f_off + 3, s * 0)]
    for f, v in frames:
        p.scale = v
        p.keyframe_insert('scale', frame=f)
    return p
