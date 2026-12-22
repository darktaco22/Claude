"""Shared building blocks for the "Wireless Drip" sets (16:9, 24 fps, Cycles). Generic scene machinery (Actor,
cine cameras, Poly Haven loading) comes from film/common.py with this video's edl registered as 'edl'.

A set module (set_<name>.py) defines build() which makes the place, the actor(s) and returns
    dict(actors={'zach': Actor}, points=callable(shot) -> {name: Vector}, shake=float)
build.py then makes one camera per shot (cine.solve once, cine.place per frame) and saves the .blend.
"""
import importlib.util
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ZACH = os.path.dirname(os.path.dirname(HERE))
FILM = os.path.join(ZACH, 'film')
TOOLS = os.path.join(os.path.dirname(ZACH), 'tools')
if 'edl' not in sys.modules or not sys.modules['edl'].__file__.startswith(HERE):
    spec = importlib.util.spec_from_file_location('edl', os.path.join(HERE, 'edl.py'))
    edl = importlib.util.module_from_spec(spec)
    sys.modules['edl'] = edl
    spec.loader.exec_module(edl)
for p in (HERE, FILM, ZACH, TOOLS):
    if p not in sys.path:
        sys.path.insert(0, p)
import bpy  # noqa: E402
from mathutils import Matrix, Quaternion, Vector  # noqa: E402
import common as C  # noqa: E402
import cine  # noqa: E402
import edl  # noqa: E402
import zach  # noqa: E402
import drip  # noqa: E402

FPS = edl.FPS
PH = os.environ.get('ZW', '/root/zach_work') + '/ph'
RES = (1280, 720)


def new_scene(samples=20):
    C.RES = RES
    sc = C.new_scene(samples)
    sc.render.resolution_x, sc.render.resolution_y = RES
    sc.view_settings.look = 'AgX - Base Contrast'
    sc.cycles.max_bounces = 6
    sc.cycles.glossy_bounces = 3
    sc.cycles.transmission_bounces = 6
    sc.cycles.light_sampling_threshold = 0.01
    sc.render.film_transparent = False
    return sc


def hdri(name, res='8k', strength=1.0, rot_deg=0.0, light=1.0):
    """World from a Poly Haven HDRI. `light` scales what the HDRI adds to lighting (not what the camera sees)."""
    sc = bpy.context.scene
    w = bpy.data.worlds.new('world')
    sc.world = w
    w.use_nodes = True
    nt = w.node_tree
    bg = nt.nodes['Background']
    env = nt.nodes.new('ShaderNodeTexEnvironment')
    env.name = 'env'
    env.image = bpy.data.images.load(os.path.join(PH, name, f'{name}_{res}.exr'), check_existing=True)
    mp = nt.nodes.new('ShaderNodeMapping')
    mp.name = 'map'
    mp.inputs['Rotation'].default_value = (0, 0, math.radians(rot_deg))
    tc = nt.nodes.new('ShaderNodeTexCoord')
    nt.links.new(tc.outputs['Generated'], mp.inputs['Vector'])
    nt.links.new(mp.outputs['Vector'], env.inputs['Vector'])
    tint = nt.nodes.new('ShaderNodeMix')
    tint.name = 'tint'
    tint.data_type = 'RGBA'
    tint.blend_type = 'MULTIPLY'
    tint.inputs['Factor'].default_value = 1.0
    tint.inputs['B'].default_value = (1, 1, 1, 1)
    nt.links.new(env.outputs['Color'], tint.inputs['A'])
    nt.links.new(tint.outputs['Result'], bg.inputs['Color'])
    bg.inputs['Strength'].default_value = strength
    # camera rays see the plate at full strength; everything else gets `light` of it
    lp = nt.nodes.new('ShaderNodeLightPath')
    mx = nt.nodes.new('ShaderNodeMath')
    mx.name = 'lightmix'
    mx.operation = 'MULTIPLY_ADD'
    mx.inputs[1].default_value = 1.0 - light
    mx.inputs[2].default_value = light
    nt.links.new(lp.outputs['Is Camera Ray'], mx.inputs[0])
    sm = nt.nodes.new('ShaderNodeMath')
    sm.name = 'strength'
    sm.operation = 'MULTIPLY'
    sm.inputs[1].default_value = strength
    nt.links.new(mx.outputs[0], sm.inputs[0])
    nt.links.new(sm.outputs[0], bg.inputs['Strength'])
    return w


def key_const(sock_owner, path, frames_vals, index=-1):
    """Constant-interpolated keys: [(frame, value)]."""
    for f, v in frames_vals:
        if index >= 0:
            getattr(sock_owner, path)[index] = v
            sock_owner.keyframe_insert(path, index=index, frame=f)
        else:
            setattr(sock_owner, path, v)
            sock_owner.keyframe_insert(path, frame=f)
    ad = sock_owner.id_data.animation_data if hasattr(sock_owner, 'id_data') else sock_owner.animation_data
    if ad and ad.action:
        for fc in ad.action.fcurves:
            for k in fc.keyframe_points:
                k.interpolation = 'CONSTANT'


def per_shot(set_name, sock, path, value_of):
    """Key a socket/property to value_of(shot) for the duration of each shot (constant)."""
    for s in edl.shots_of(set_name):
        setattr(sock, path, value_of(s))
        sock.keyframe_insert(path, frame=s['f0'])
    ad = sock.id_data.animation_data
    if ad and ad.action:
        for fc in ad.action.fcurves:
            for k in fc.keyframe_points:
                k.interpolation = 'CONSTANT'


def zach_actor(look='costa', name='zach'):
    a = drip.zach_drip(look, name)
    act = C.Actor(name, a['rig'], a['root'], eye=1.25, meshes=[a['mesh']] + [p for p in a['parts'] if p and p.type == 'MESH'])
    act.z = a['z']
    act.parts, act.chair, act.look = a['parts'], a['chair'], look
    for o in act.meshes:
        o['cine_owner'] = name
    act.measure()
    return act


def pose_zach(a, frame, head=(0, 0, 0), smile=0.3, breath=0.0):
    """Seated, hands in the lap, head turn (yaw, pitch, roll degrees), a small chest rise for breathing."""
    z = a.z
    with C.posing(a):
        zach.pose_seated(z, 'lap')
        if breath:
            zach.rotate_world(a.rig, 'Bip01 Spine2', Quaternion((1, 0, 0), math.radians(-breath)))
        if any(head):
            C.turn_head(a, *head)
        if smile:
            zach.smile(z, smile)
    C.key_pose(a, frame)


def idle(a, f0, f1, head=(0, 0, 0), head1=None, smile=0.3, seed=1, amp=1.5, every=18):
    """A living hold: slow breathing and a small head drift (or a head move from head to head1)."""
    import random
    rnd = random.Random(seed)
    f = f0
    while True:
        u = (f - f0) / max(1, f1 - f0)
        h = head if head1 is None else tuple(head[i] + (head1[i] - head[i]) * cine.ease(u) for i in range(3))
        jitter = (rnd.uniform(-amp, amp), rnd.uniform(-amp, amp) * 0.5, rnd.uniform(-amp, amp) * 0.3)
        pose_zach(a, f, tuple(h[i] + jitter[i] for i in range(3)), smile, breath=0.8 * math.sin(f / FPS * 2 * math.pi / 4.2))
        if f >= f1:
            break
        f = min(f1, f + every)


def resolve(cam, pts):
    """Replace named points in a shot dict by coordinates."""
    d = dict(cam)
    for k in ('look_at', 'look_at1', 'cam_at', 'cam_at1'):
        if isinstance(d.get(k), str):
            d[k] = tuple(pts[d[k]])
    if isinstance(d.get('focus'), tuple) and d['focus'] and d['focus'][0] == 'rack':
        pass
    return d


def cameras(set_name, actors, points, shake=0.2):
    """cine cameras for every shot of the set. Inserts (cam_at) are locked (no solve); handheld shake per set."""
    specs = {}
    for s in edl.shots_of(set_name):
        cam = resolve(s['cam'], points(s))
        cam.setdefault('height', 1.35)
        if 'cam_at' in cam:
            cam.setdefault('shake_amt', shake * 0.6)
        specs[s['id']] = cam
    for name in list(actors):
        pass
    return C.build_cameras(set_name, actors, specs, shake=shake)


def emis_mat(name, color, strength=5.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*color[:3], 1)
    b.inputs['Emission Color'].default_value = (*color[:3], 1)
    b.inputs['Emission Strength'].default_value = strength
    return m


def pbr(name, color, rough=0.5, metal=0.0, coat=0.0, noise=0.0, noise_scale=8.0, bump=0.0):
    """Principled material with optional colour variation and bump from noise (object space)."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*color, 1)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    b.inputs['Coat Weight'].default_value = coat
    if noise or bump:
        tc = nt.nodes.new('ShaderNodeTexCoord')
        nz = nt.nodes.new('ShaderNodeTexNoise')
        nz.inputs['Scale'].default_value = noise_scale
        nz.inputs['Detail'].default_value = 6.0
        nt.links.new(tc.outputs['Object'], nz.inputs['Vector'])
        if noise:
            mr = nt.nodes.new('ShaderNodeMapRange')
            mr.inputs['To Min'].default_value = 1 - noise
            mr.inputs['To Max'].default_value = 1 + noise
            nt.links.new(nz.outputs['Fac'], mr.inputs['Value'])
            mu = nt.nodes.new('ShaderNodeMix')
            mu.data_type = 'RGBA'
            mu.blend_type = 'MULTIPLY'
            mu.inputs['Factor'].default_value = 1.0
            mu.inputs['A'].default_value = (*color, 1)
            nt.links.new(mr.outputs['Result'], mu.inputs['B'])
            nt.links.new(mu.outputs['Result'], b.inputs['Base Color'])
        if bump:
            bu = nt.nodes.new('ShaderNodeBump')
            bu.inputs['Strength'].default_value = bump
            nt.links.new(nz.outputs['Fac'], bu.inputs['Height'])
            nt.links.new(bu.outputs['Normal'], b.inputs['Normal'])
    return m


def world_point(obj, local=(0, 0, 0)):
    bpy.context.view_layer.update()
    return obj.matrix_world @ Vector(local)


def bone_point(a, bone, offset=(0, 0, 0)):
    bpy.context.view_layer.update()
    return a.rig.matrix_world @ a.rig.pose.bones[bone].head + Vector(offset)
