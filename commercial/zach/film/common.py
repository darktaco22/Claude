"""Shared building blocks for the Zach film (vertical 9:16, 24 fps, Cycles).

Every set script builds one .blend holding only its own shots on the film's global timeline:
    blender -b --factory-startup -P film/sets/<set>.py -- OUT.blend
Shots come from edl.py; cameras are planned with tools/cine.py (cine.solve once per shot, cine.place per frame) and
switched by timeline markers.
"""
import math
import os
import sys

import bpy
from mathutils import Euler, Matrix, Quaternion, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
ZACH = os.path.dirname(HERE)
TOOLS = os.path.join(os.path.dirname(ZACH), 'tools')
for p in (HERE, ZACH, TOOLS):
    if p not in sys.path:
        sys.path.insert(0, p)
import cine          # noqa: E402
import people        # noqa: E402
import zach          # noqa: E402
import edl           # noqa: E402

W = os.environ.get('ZW', '/root/zach_work')
PH = os.path.join(W, 'ph')
TEX = os.path.join(W, 'tex')
FPS = edl.FPS
RES = (720, 1280)


# ---------------------------------------------------------------- scene
def new_scene(samples=12):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    sc.cycles.samples = samples
    sc.cycles.adaptive_threshold = 0.05
    sc.cycles.use_light_tree = True
    sc.cycles.use_denoising = True
    sc.cycles.denoiser = 'OPENIMAGEDENOISE'
    sc.cycles.max_bounces = 4
    sc.cycles.diffuse_bounces = 2
    sc.cycles.glossy_bounces = 2
    sc.cycles.transmission_bounces = 4
    sc.cycles.transparent_max_bounces = 12
    sc.cycles.caustics_reflective = sc.cycles.caustics_refractive = False
    sc.render.use_persistent_data = True
    sc.render.resolution_x, sc.render.resolution_y = RES
    sc.render.resolution_percentage = 100
    sc.render.fps = FPS
    sc.view_settings.view_transform = 'AgX'
    sc.view_settings.look = 'AgX - Medium High Contrast'
    sc.render.image_settings.file_format = 'PNG'
    sc.frame_start, sc.frame_end = 1, edl.N_FRAMES
    # bloom on very bright things only (glowing eyes, sparks, neon): compositor fog glow above a high threshold
    sc.use_nodes = True
    nt = sc.node_tree
    rl, comp = nt.nodes['Render Layers'], nt.nodes['Composite']
    gl = nt.nodes.new('CompositorNodeGlare')
    gl.glare_type = 'FOG_GLOW'
    gl.quality = 'HIGH'
    gl.threshold = 6.0
    gl.size = 7
    nt.links.new(rl.outputs['Image'], gl.inputs['Image'])
    nt.links.new(gl.outputs['Image'], comp.inputs['Image'])
    return sc


def world_hdri(name, strength=1.0, rot_deg=0.0, visible=True, tint=(1, 1, 1)):
    sc = bpy.context.scene
    w = bpy.data.worlds.new('world')
    sc.world = w
    w.use_nodes = True
    nt = w.node_tree
    bg = nt.nodes['Background']
    env = nt.nodes.new('ShaderNodeTexEnvironment')
    env.image = bpy.data.images.load(os.path.join(PH, name, f'{name}_2k.exr'), check_existing=True)
    mp = nt.nodes.new('ShaderNodeMapping')
    mp.inputs['Rotation'].default_value = (0, 0, math.radians(rot_deg))
    tc = nt.nodes.new('ShaderNodeTexCoord')
    nt.links.new(tc.outputs['Generated'], mp.inputs['Vector'])
    nt.links.new(mp.outputs['Vector'], env.inputs['Vector'])
    mix = nt.nodes.new('ShaderNodeMix')
    mix.data_type = 'RGBA'
    mix.blend_type = 'MULTIPLY'
    mix.inputs['Factor'].default_value = 1.0
    mix.inputs[7].default_value = (*tint, 1)
    nt.links.new(env.outputs['Color'], mix.inputs[6])
    nt.links.new(mix.outputs[2], bg.inputs['Color'])
    bg.inputs['Strength'].default_value = strength
    if not visible:
        w.cycles_visibility.camera = False
    return w


def world_color(color, strength=1.0):
    sc = bpy.context.scene
    w = bpy.data.worlds.new('world')
    sc.world = w
    w.use_nodes = True
    w.node_tree.nodes['Background'].inputs['Color'].default_value = (*color, 1)
    w.node_tree.nodes['Background'].inputs['Strength'].default_value = strength
    return w


# ---------------------------------------------------------------- geometry and materials
def mat(name, color=(0.8, 0.8, 0.8), rough=0.5, metal=0.0, emit=None, emit_strength=1.0, image=None, alpha=False,
        coat=0.0):
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*color[:3], 1)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    b.inputs['Coat Weight'].default_value = coat
    if image:
        ti = nt.nodes.new('ShaderNodeTexImage')
        ti.image = bpy.data.images.load(image, check_existing=True) if isinstance(image, str) else image
        nt.links.new(ti.outputs['Color'], b.inputs['Base Color'])
        if alpha:
            nt.links.new(ti.outputs['Alpha'], b.inputs['Alpha'])
            m.blend_method = 'HASHED'
        if emit is not None:
            nt.links.new(ti.outputs['Color'], b.inputs['Emission Color'])
            b.inputs['Emission Strength'].default_value = emit_strength
    elif emit is not None:
        b.inputs['Emission Color'].default_value = (*emit[:3], 1)
        b.inputs['Emission Strength'].default_value = emit_strength
    return m


def link(o, col=None):
    (col or bpy.context.scene.collection).objects.link(o)
    return o


def box(name, size, loc, material=None, rot=(0, 0, 0), bevel=0.0, col=None):
    import bmesh
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co = Vector((v.co.x * size[0], v.co.y * size[1], v.co.z * size[2]))
    bm.to_mesh(me)
    bm.free()
    o = link(bpy.data.objects.new(name, me), col)
    o.location = loc
    o.rotation_euler = [math.radians(a) for a in rot]
    if bevel:
        m = o.modifiers.new('bevel', 'BEVEL')
        m.width = bevel
        m.segments = 3
        m.limit_method = 'ANGLE'
    if material:
        o.data.materials.append(material)
    return o


def cyl(name, r, h, loc, material=None, rot=(0, 0, 0), verts=32, col=None):
    import bmesh
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=verts, radius1=r, radius2=r, depth=h)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    o = link(bpy.data.objects.new(name, me), col)
    o.location = loc
    o.rotation_euler = [math.radians(a) for a in rot]
    if material:
        o.data.materials.append(material)
    return o


def sphere(name, r, loc, material=None, col=None, seg=24):
    import bmesh
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=seg // 2, radius=r)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    o = link(bpy.data.objects.new(name, me), col)
    o.location = loc
    if material:
        o.data.materials.append(material)
    return o


def plane(name, w, h, loc, material=None, rot=(0, 0, 0), col=None):
    """Plane of w x h in its local XY; with rot=(90,0,0) it stands up facing -Y. UVs 0..1."""
    me = bpy.data.meshes.new(name)
    me.from_pydata([(-w / 2, -h / 2, 0), (w / 2, -h / 2, 0), (w / 2, h / 2, 0), (-w / 2, h / 2, 0)], [], [(0, 1, 2, 3)])
    uv = me.uv_layers.new()
    for i, l in enumerate(me.loops):
        uv.data[i].uv = ((0, 0), (1, 0), (1, 1), (0, 1))[l.vertex_index]
    o = link(bpy.data.objects.new(name, me), col)
    o.location = loc
    o.rotation_euler = [math.radians(a) for a in rot]
    if material:
        o.data.materials.append(material)
    return o


def text(name, body, loc, size=0.2, material=None, rot=(90, 0, 0), font=None, extrude=0.0, align='CENTER'):
    cu = bpy.data.curves.new(name, 'FONT')
    cu.body = body
    cu.size = size
    cu.align_x = align
    cu.align_y = 'CENTER'
    cu.extrude = extrude
    if font:
        cu.font = bpy.data.fonts.load(font, check_existing=True)
    o = link(bpy.data.objects.new(name, cu))
    o.location = loc
    o.rotation_euler = [math.radians(a) for a in rot]
    if material:
        o.data.materials.append(material)
    return o


def font(name):
    return os.path.join(W, 'fonts', name)


def ph(aid, loc=(0, 0, 0), rot_z=0.0, scale=1.0, lod='LOD1'):
    """Append a Poly Haven model (already downloaded to PH) under one placed empty. Part offsets are kept."""
    import polyhaven
    objs = polyhaven.append_model(PH, aid, '1k')
    keep = [o for o in objs if o.type == 'MESH' and not any(k in o.name for k in ('geometry', 'geonodes', 'leaf_UV'))]
    lods = [o for o in keep if o.name.endswith(lod)]
    if lods:
        keep = lods
    else:
        keep = [o for o in keep if 'LOD' not in o.name[-5:]] or keep
    root = link(bpy.data.objects.new(f'{aid}_root', None))
    for o in keep:
        mw = o.matrix_world.copy()
        if o.name not in bpy.context.scene.collection.objects:
            link(o)
        o.parent = root
        o.matrix_parent_inverse = Matrix()
        o.matrix_basis = mw
    root.location = loc
    root.rotation_euler = (0, 0, math.radians(rot_z))
    root.scale = (scale,) * 3
    return root


def sun(energy=3.0, rot=(50, 0, -35), color=(1, 0.97, 0.92), angle=3.0):
    d = bpy.data.lights.new('sun', 'SUN')
    d.energy = energy
    d.color = color
    d.angle = math.radians(angle)
    o = link(bpy.data.objects.new('sun', d))
    o.rotation_euler = [math.radians(a) for a in rot]
    return o


def area(name, loc, target, size=1.0, energy=200.0, color=(1, 1, 1), shape='RECTANGLE', size_y=None):
    d = bpy.data.lights.new(name, 'AREA')
    d.shape = shape
    d.size = size
    if size_y:
        d.size_y = size_y
    d.energy = energy
    d.color = color
    o = link(bpy.data.objects.new(name, d))
    o.location = loc
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    return o


def point(name, loc, energy=100.0, color=(1, 1, 1), radius=0.1):
    d = bpy.data.lights.new(name, 'POINT')
    d.energy = energy
    d.color = color
    d.shadow_soft_size = radius
    o = link(bpy.data.objects.new(name, d))
    o.location = loc
    return o


def room(name, w, d, h, wall, floor, ceiling=None, open_sides=(), col=None):
    """Box room centred on the origin, floor at z=0. open_sides from {'-y','+y','-x','+x'} are left out."""
    objs = [plane(f'{name}_floor', w, d, (0, 0, 0), floor, col=col)]
    if ceiling is not False:
        objs.append(plane(f'{name}_ceil', w, d, (0, 0, h), ceiling or wall, rot=(180, 0, 0), col=col))
    if '+y' not in open_sides:
        objs.append(plane(f'{name}_wall_n', w, h, (0, d / 2, h / 2), wall, rot=(90, 0, 180), col=col))
    if '-y' not in open_sides:
        objs.append(plane(f'{name}_wall_s', w, h, (0, -d / 2, h / 2), wall, rot=(90, 0, 0), col=col))
    if '+x' not in open_sides:
        objs.append(plane(f'{name}_wall_e', d, h, (w / 2, 0, h / 2), wall, rot=(90, 0, -90), col=col))
    if '-x' not in open_sides:
        objs.append(plane(f'{name}_wall_w', d, h, (-w / 2, 0, h / 2), wall, rot=(90, 0, 90), col=col))
    return objs


# ---------------------------------------------------------------- actors
class Actor:
    """A posable person (Rocketbox rig) under one root empty. Pose while the root sits at the origin facing -Y
    (heading 180), then place the root. `eye` is the eye height above the root (for cine)."""
    def __init__(self, name, rig, root, eye, meshes=()):
        self.name, self.rig, self.root, self.eye, self.meshes = name, rig, root, eye, list(meshes)
        cine.EYES[name] = eye

    def place(self, xy, heading, z=0.0):
        self.root.location = (xy[0], xy[1], z)
        self.root.rotation_euler = (0, 0, math.radians(180 - heading))

    def key_place(self, frame, xy, heading, z=0.0):
        self.place(xy, heading, z)
        self.root.keyframe_insert('location', frame=frame)
        self.root.keyframe_insert('rotation_euler', frame=frame)

    def where(self, t):
        f = t * FPS
        r = self.root
        act = r.animation_data.action if r.animation_data else None
        def val(path, i, cur):
            fc = act.fcurves.find(path, index=i) if act else None
            return fc.evaluate(f) if fc else cur
        loc = tuple(val('location', i, r.location[i]) for i in range(3))
        rz = val('rotation_euler', 2, r.rotation_euler.z)
        return loc, 180 - math.degrees(rz)

    def measure(self):
        """Eye height above the root and how far the eyes sit in front of it (for cine), from the posed eye bones."""
        bpy.context.view_layer.update()
        e = (zach._world_head(self.rig, 'Bip01 LEye') + zach._world_head(self.rig, 'Bip01 REye')) / 2
        inv = self.root.matrix_world.inverted()
        le = inv @ e
        self.eye = le.z
        cine.EYES[self.name] = le.z
        cine.EYE_FWD[self.name] = -le.y            # the root faces -Y
        return le


def _root(name):
    return link(bpy.data.objects.new(f'{name}_root', None))


def zach_actor(look='godspeed', name='zach', chair=True, hands='lap'):
    z = zach.build(look, name=name)
    zach.pose_seated(z, hands)
    zach.smile(z, 0.6)
    root = zach.build_chair(z) if chair else _root(name)
    z['rig'].parent = root
    bpy.context.view_layer.update()
    a = Actor(name, z['rig'], root, eye=1.255, meshes=[z['mesh']])
    a.z = z
    a.measure()
    return a


def person(av, name, eye=1.62, tint=None):
    rig, meshes = people.load(av, name=name, tint=tint)
    root = _root(name)
    rig.parent = root
    a = Actor(name, rig, root, eye, meshes)
    stand(a)
    a.measure()
    return a


from contextlib import contextmanager


@contextmanager
def posing(a):
    """Pose helpers aim limbs in world directions for a character facing -Y at the origin: pose there, then put the
    root back where it was (its keys are untouched)."""
    r = a.root
    loc, rot = r.location.copy(), r.rotation_euler.copy()
    r.location, r.rotation_euler = (0, 0, 0), (0, 0, 0)
    bpy.context.view_layer.update()
    try:
        yield
    finally:
        r.location, r.rotation_euler = loc, rot
        bpy.context.view_layer.update()


def reset_pose(rig):
    for pb in rig.pose.bones:
        pb.matrix_basis = Matrix()
    bpy.context.view_layer.update()


def stand(a, arms='down', head=(0, 0, 0)):
    """Standing poses built on the T-pose. arms: down, clipboard, phone, scratch, cheer, point, hips, wave."""
    with posing(a):
        _stand(a, arms, head)


def _stand(a, arms, head):
    rig = a.rig
    reset_pose(rig)
    A = zach.aim
    def side(s, upper, fore, hand=None):
        sx = 1 if s == 'L' else -1
        A(rig, f'Bip01 {s} UpperArm', (upper[0] * sx, upper[1], upper[2]))
        A(rig, f'Bip01 {s} Forearm', (fore[0] * sx, fore[1], fore[2]))
        hd = hand or fore
        A(rig, f'Bip01 {s} Hand', (hd[0] * sx, hd[1], hd[2]))
    if arms in ('down', 'phone', 'clipboard', 'scratch', 'point', 'wave'):
        side('L', (0.17, 0.02, -1), (0.12, -0.22, -1))
        side('R', (0.17, 0.02, -1), (0.12, -0.22, -1))
    if arms == 'clipboard':
        side('L', (0.15, -0.15, -1), (-0.35, -1, -0.15), (-0.5, -1, -0.1))
    if arms == 'phone':      # holding a phone up in front of the face with both hands (filming)
        side('L', (0.25, -0.55, -0.6), (-0.45, -0.75, 0.5), (-0.2, -0.6, 0.8))
        side('R', (0.25, -0.55, -0.6), (-0.45, -0.75, 0.5), (-0.2, -0.6, 0.8))
    if arms == 'scratch':    # right hand scratching the head
        side('R', (0.8, -0.15, 0.45), (-0.88, 0.12, 0.45), (-0.75, 0.35, 0.1))
    if arms == 'point':
        side('R', (0.35, -0.9, 0.05), (0.2, -1, 0.1))
    if arms == 'wave':
        side('R', (0.85, -0.2, 0.3), (0.15, -0.15, 1))
    if arms == 'cheer':
        side('L', (0.35, -0.1, 0.95), (0.2, -0.1, 1))
        side('R', (0.35, -0.1, 0.95), (0.2, -0.1, 1))
    if arms == 'hips':
        side('L', (0.55, 0.1, -0.85), (-0.6, -0.15, -0.3), (-0.4, 0, -0.6))
        side('R', (0.55, 0.1, -0.85), (-0.6, -0.15, -0.3), (-0.4, 0, -0.6))
    zach.curl_fingers(rig, 'L', 18)
    zach.curl_fingers(rig, 'R', 18)
    if any(head):
        turn_head(a, *head)
    bpy.context.view_layer.update()


def turn_head(a, yaw=0.0, pitch=0.0, roll=0.0):
    """Degrees: yaw + = to the character's left, pitch + = nod down, roll + = tilt to its right."""
    rig = a.rig
    zach.rotate_world(rig, 'Bip01 Neck', Quaternion((0, 0, 1), math.radians(yaw * 0.4)))
    zach.rotate_world(rig, 'Bip01 Head', Quaternion((0, 0, 1), math.radians(yaw * 0.6)))
    zach.rotate_world(rig, 'Bip01 Head', Quaternion((1, 0, 0), math.radians(pitch)))
    zach.rotate_world(rig, 'Bip01 Head', Quaternion((0, 1, 0), math.radians(roll)))


def key_pose(a, frame):
    for pb in a.rig.pose.bones:
        pb.keyframe_insert('rotation_quaternion' if pb.rotation_mode == 'QUATERNION' else 'rotation_euler', frame=frame)
        pb.keyframe_insert('location', frame=frame)
    a.rig.keyframe_insert('location', frame=frame)


def attach(o, a, bone):
    """Parent a prop to a bone keeping where it is now (pose the actor first)."""
    bpy.context.view_layer.update()
    mw = o.matrix_world.copy()
    return bone_parent(o, a.rig, bone, mw)


def bone_parent(o, rig, bone, mw):
    """Parent to a bone and keep world matrix mw. Bone parenting is relative to the bone's TAIL; assigning
    matrix_world after parenting put the glow eyes at the world origin, so set the parent inverse explicitly."""
    o.parent = rig
    o.parent_type = 'BONE'
    o.parent_bone = bone
    bpy.context.view_layer.update()
    pb = rig.pose.bones[bone]
    pm = rig.matrix_world @ pb.matrix @ Matrix.Translation((0, pb.bone.length, 0))
    o.matrix_parent_inverse = pm.inverted()
    o.matrix_basis = mw
    bpy.context.view_layer.update()
    return o


def hand_point(a, side='L'):
    """World position of a hand's middle knuckle and the hand's pointing direction."""
    bpy.context.view_layer.update()
    h = zach._world_head(a.rig, f'Bip01 {side} Hand')
    f = zach._world_head(a.rig, f'Bip01 {side} Finger2')
    return f, (f - h).normalized()


def idle_keys(a, f0, f1, poser, every=30, amp=2.0, seed=1):
    """Small head drift so a held pose never looks frozen. poser(frame, head) poses and keys the actor."""
    import random
    rnd = random.Random(seed)
    f = f0
    while f <= f1:
        poser(f, (rnd.uniform(-amp, amp), rnd.uniform(-amp, amp) * 0.6, rnd.uniform(-amp, amp) * 0.4))
        f += every


def zach_pose(a, frame, head=(0, 0, 0), smile=0.6, jaw=0.0, hands='lap', bed=False):
    """Zach's pose at a frame: seated (or propped up in bed), a head turn, smile amount, jaw open (laugh)."""
    z = a.z
    with posing(a):
        if bed:
            _pose_bed(a)
        else:
            zach.pose_seated(z, hands)
        if any(head):
            turn_head(a, *head)
        zach.smile(z, smile)
        if jaw:
            zach.rotate_world(a.rig, 'Bip01 MJaw', Quaternion((1, 0, 0), math.radians(jaw)))
    key_pose(a, frame)


def _pose_bed(a, recline=42):
    """Propped up on a wedge pillow, legs out straight, hands on the blanket. Hips end at the origin + 0.1."""
    rig = a.rig
    reset_pose(rig)
    A = zach.aim
    zach.rotate_world(rig, 'Bip01 Spine', Quaternion((1, 0, 0), math.radians(-recline)))
    zach.rotate_world(rig, 'Bip01 Neck', Quaternion((1, 0, 0), math.radians(24)))
    for s, sx in (('L', 1), ('R', -1)):
        A(rig, f'Bip01 {s} Thigh', (0.06 * sx, -1, 0.02))
        A(rig, f'Bip01 {s} Calf', (0.02 * sx, -1, 0.0))
        A(rig, f'Bip01 {s} Foot', (0.05 * sx, -0.3, 0.95))
        A(rig, f'Bip01 {s} UpperArm', (0.28 * sx, -0.4, -0.87))         # down the side of the body
        A(rig, f'Bip01 {s} Forearm', (-0.22 * sx, -1, 0.06))            # resting on the blanket over his lap
        A(rig, f'Bip01 {s} Hand', (-0.3 * sx, -1, -0.08))
    zach.curl_fingers(rig, 'L', 22)
    zach.curl_fingers(rig, 'R', 22)
    bpy.context.view_layer.update()
    hip = zach._world_head(rig, 'Bip01 L Thigh')
    rig.location.z += 0.1 - hip.z
    rig.location.y += -hip.y
    bpy.context.view_layer.update()


# ---------------------------------------------------------------- effects
def glow_eyes(a, keys, color=(1.0, 0.92, 0.75), size=0.0135):
    """Glowing eyes (the reel's escalation beat). keys: [(frame, strength), ...]."""
    m = bpy.data.materials.new(f'{a.name}_glow')
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    em = nt.nodes.new('ShaderNodeEmission')
    em.inputs['Color'].default_value = (*color, 1)
    tr = nt.nodes.new('ShaderNodeBsdfTransparent')
    mix = nt.nodes.new('ShaderNodeMixShader')
    nt.links.new(tr.outputs[0], mix.inputs[1])
    nt.links.new(em.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs['Surface'])
    for f, s in keys:
        em.inputs['Strength'].default_value = s * 9
        em.inputs['Strength'].keyframe_insert('default_value', frame=f)
        mix.inputs['Fac'].default_value = 1.0 if s > 0 else 0.0
        mix.inputs['Fac'].keyframe_insert('default_value', frame=f)
    lights = []
    for side in ('L', 'R'):
        bone = f'Bip01 {side}Eye'
        fwd = (a.root.matrix_world.to_3x3() @ Vector((0, -1, 0))).normalized()
        e = zach._world_head(a.rig, bone)
        h = e + fwd * 0.006                         # the cornea is ~1.9 cm in front of the eye bone
        o = sphere(f'{a.name}_glow{side}', size, h, m)
        o.visible_shadow = False
        bone_parent(o, a.rig, bone, Matrix.Translation(h))
        lt = point(f'{a.name}_eyelight{side}', e + fwd * 0.04, 0.0, color, 0.01)
        bone_parent(lt, a.rig, bone, Matrix.Translation(e + fwd * 0.04))
        for f, s in keys:
            lt.data.energy = 0.35 * s
            lt.data.keyframe_insert('energy', frame=f)
        lights.append(lt)
    return m


def image_mat(name, path, emit=1.0, rough=0.3):
    """Screen-like material: the image as emission (phones, TVs, signs)."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    ti = nt.nodes.new('ShaderNodeTexImage')
    ti.image = bpy.data.images.load(path, check_existing=True)
    nt.links.new(ti.outputs['Color'], b.inputs['Base Color'])
    nt.links.new(ti.outputs['Color'], b.inputs['Emission Color'])
    b.inputs['Emission Strength'].default_value = emit
    b.inputs['Roughness'].default_value = rough
    b.inputs['Base Color'].default_value = (0, 0, 0, 1)
    return m


# ---------------------------------------------------------------- cameras
def shots_for(set_name):
    return [s for s in edl.SHOTS if s['set'] == set_name]


def build_cameras(set_name, actors, specs, shake=0.25):
    """One camera per shot: cine.solve once, cine.place per frame, a marker binds it at the shot's first frame.
    specs: shot id -> cine shot dict. actors: name -> Actor (for where())."""
    import shakify
    sc = bpy.context.scene
    def where(name, t):
        if name in actors:
            return actors[name].where(t)
        return PROPS[name]
    notes = []
    for s in shots_for(set_name):
        spec = dict(specs[s['id']])
        f0, f1 = s['f0'], s['f1']
        t0, t1 = f0 / FPS, f1 / FPS
        sc.frame_set(f0)
        solved, note = cine.solve(spec, where, sc, t0, t1, ignore=tuple(spec.pop('ignore', ())))
        notes.append(f"{s['id']}: {note}")
        cam = link(bpy.data.objects.new(f"cam_{s['id']}", bpy.data.cameras.new(f"cam_{s['id']}")))
        cam.data.clip_start = 0.02
        for f in range(f0, f1 + 1):
            sc.frame_set(f)
            u = (f - f0) / max(1, f1 - f0)
            cine.place(cam, solved, u, f / FPS, where, sc)
            bpy.context.view_layer.update()
            if shake and not solved.get('locked'):
                shakify.apply(cam, solved.get('shake', 'INVESTIGATION'), f, fps=FPS, influence=solved.get('shake_amt', shake))
            cam.keyframe_insert('location', frame=f)
            cam.keyframe_insert('rotation_quaternion', frame=f)
            cam.data.keyframe_insert('lens', frame=f)
            cam.data.dof.keyframe_insert('focus_distance', frame=f)
        mk = sc.timeline_markers.new(s['id'], frame=f0)
        mk.camera = cam
        if sc.camera is None:
            sc.camera = cam
    print('\n'.join('SOLVE ' + n for n in notes))
    return notes


PROPS = {}     # name -> (feet, heading) for props a shot frames (inserts)


def shot_lights(set_name, actors, specs, mood='day', power=0.5, key_side=-1, rim=True, height=1.5):
    """A light rig per shot (key, soft key, fill, rims and an eye catch-light), placed from that shot's camera and
    switched on only during the shot: every shot is lit for its own angle, as on a film set."""
    import lightrig
    sc = bpy.context.scene
    for s in shots_for(set_name):
        spec = specs[s['id']]
        if spec.get('nolights'):
            continue
        f0, f1 = s['f0'], s['f1']
        sc.frame_set((f0 + f1) // 2)
        cam = bpy.data.objects[f"cam_{s['id']}"]
        sub = spec.get('light_at') or spec['subject']
        if isinstance(sub, str):
            feet = actors[sub].where(sc.frame_current / FPS)[0] if sub in actors else PROPS[sub][0]
        else:
            feet = sub
        rig = lightrig.rig(Vector(feet), cam, height=spec.get('light_h', height), key_side=spec.get('key_side', key_side),
                           mood=spec.get('mood', mood), power=spec.get('light', power), name=f"L_{s['id']}", rim=rim)
        lights = list(rig.values())
        if spec.get('eye_light', True):
            lights.append(lightrig.eye_light(cam, Vector(feet), height=spec.get('light_h', height), name=f"E_{s['id']}"))
        for o in lights:
            e = o.data.energy
            for f, v in ((f0 - 1, 0.0), (f0, e), (f1, e), (f1 + 1, 0.0)):
                if f < 1:
                    continue
                o.data.energy = v
                o.data.keyframe_insert('energy', frame=f)
            for fc in o.data.animation_data.action.fcurves:
                for k in fc.keyframe_points:
                    k.interpolation = 'CONSTANT'


def save(path):
    sc = bpy.context.scene
    for o in sc.objects:
        if o.type == 'LIGHT':
            o.visible_camera = False
    fr = sorted(f for s in shots_for(sc.get('set_name', '')) for f in range(s['f0'], s['f1'] + 1))
    sc['frames'] = ' '.join(map(str, fr))
    bpy.ops.wm.save_as_mainfile(filepath=path, compress=False)
    print('SAVED', path, len(fr), 'frames')


def out_path():
    argv = sys.argv
    return argv[argv.index('--') + 1] if '--' in argv else None


def sparks(origin, f0, f1, n=70, seed=7, speed=2.2, color=(1.0, 0.42, 0.08), life=(8, 18), name='spark', size=0.007):
    """Deterministic spark shower: small hot streaks on keyed ballistic paths (no particle cache to bake)."""
    import random
    rnd = random.Random(seed)
    m = mat(f'{name}_hot', (1, 0.5, 0.1), emit=color, emit_strength=14.0)
    out = []
    for i in range(n):
        birth = rnd.randint(f0, max(f0, f1 - 6))
        span = rnd.randint(*life)
        v = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(0.2, 1.2))).normalized() * speed * rnd.uniform(0.5, 1.3)
        o = sphere(f'{name}{i}', 1.0, origin, m, seg=8)
        o.visible_shadow = False
        o.scale = (0, 0, 0)
        o.keyframe_insert('scale', frame=birth - 1)
        p = Vector(origin)
        for k in range(0, span + 1, 2):
            t = k / FPS
            pos = p + v * t + Vector((0, 0, -4.9 * t * t))
            vel = (v + Vector((0, 0, -9.8 * t)))
            o.location = pos
            o.rotation_mode = 'QUATERNION'
            o.rotation_quaternion = vel.to_track_quat('Z', 'Y')
            s = size * (1 - k / (span + 1)) + size * 0.35
            o.scale = (s, s, s * 6)
            o.keyframe_insert('location', frame=birth + k)
            o.keyframe_insert('rotation_quaternion', frame=birth + k)
            o.keyframe_insert('scale', frame=birth + k)
        o.scale = (0, 0, 0)
        o.keyframe_insert('scale', frame=birth + span + 1)
        o['cine_ignore'] = True
        out.append(o)
    return out


def hold_interp(obj, kind='LINEAR'):
    if obj.animation_data and obj.animation_data.action:
        for fc in obj.animation_data.action.fcurves:
            for k in fc.keyframe_points:
                k.interpolation = kind


def clone_person(a, name, material=None):
    """A cheap copy of a posed person (shared mesh data, own rig object) for crowds. material overrides every slot."""
    root = _root(name)
    rig = a.rig.copy()
    link(rig)
    rig.parent = root
    rig.name = name
    meshes = []
    for m in a.meshes:
        c = m.copy()
        link(c)
        c.parent = rig
        for mod in c.modifiers:
            if mod.type == 'ARMATURE':
                mod.object = rig
        if material:
            for slot in c.material_slots:
                slot.link = 'OBJECT'
                slot.material = material
        meshes.append(c)
    b = Actor(name, rig, root, a.eye, meshes)
    cine.EYES[name] = a.eye
    return b


def disc(name, r, loc, material=None, rot=(0, 0, 0), seg=64):
    """Flat round face with UVs filling 0..1 (coin faces, badges)."""
    verts = [(0, 0, 0)] + [(r * math.cos(2 * math.pi * i / seg), r * math.sin(2 * math.pi * i / seg), 0) for i in range(seg)]
    faces = [(0, 1 + i, 1 + (i + 1) % seg) for i in range(seg)]
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    uv = me.uv_layers.new()
    for i, l in enumerate(me.loops):
        x, y, _ = verts[l.vertex_index]
        uv.data[i].uv = (x / (2 * r) + 0.5, y / (2 * r) + 0.5)
    o = link(bpy.data.objects.new(name, me))
    o.location = loc
    o.rotation_euler = [math.radians(v) for v in rot]
    if material:
        o.data.materials.append(material)
    return o


def facade_mat(name, image, scale=(1 / 16, 1 / 16, 1 / 32), emit=2.5, base=(0.02, 0.022, 0.03)):
    """Building facade: window texture box-projected from object coordinates (boxes here have no UVs)."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    tc = nt.nodes.new('ShaderNodeTexCoord')
    mp = nt.nodes.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = scale
    ti = nt.nodes.new('ShaderNodeTexImage')
    ti.image = bpy.data.images.load(image, check_existing=True)
    ti.projection = 'BOX'
    ti.projection_blend = 0.0
    nt.links.new(tc.outputs['Object'], mp.inputs['Vector'])
    nt.links.new(mp.outputs['Vector'], ti.inputs['Vector'])
    nt.links.new(ti.outputs['Color'], b.inputs['Emission Color'])
    b.inputs['Emission Strength'].default_value = emit
    b.inputs['Base Color'].default_value = (*base, 1)
    b.inputs['Roughness'].default_value = 0.3
    return m


def key_vis(obj, frames, scale=None):
    """Show an object only inside frame ranges [(f0, f1), ...] by keyed scale (keeps its own scale)."""
    s = tuple(obj.scale) if scale is None else scale
    obj.scale = (0, 0, 0)
    obj.keyframe_insert('scale', frame=1)
    for f0, f1 in frames:
        obj.scale = (0, 0, 0)
        obj.keyframe_insert('scale', frame=f0 - 1)
        obj.scale = s
        obj.keyframe_insert('scale', frame=f0)
        obj.keyframe_insert('scale', frame=f1)
        obj.scale = (0, 0, 0)
        obj.keyframe_insert('scale', frame=f1 + 1)
    for fc in obj.animation_data.action.fcurves:
        if fc.data_path == 'scale':
            for k in fc.keyframe_points:
                k.interpolation = 'CONSTANT'
