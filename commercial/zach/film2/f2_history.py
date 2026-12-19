"""History montage (film 2): "Humanity waited 300,000 years for this moment. Fire. The wheel. The moon landing."
Four places in one scene, far apart on X: a desert dawn with a black slab (y1), a campfire at night (y2), a stone wheel
rolling over rocks (y3), the moon with a flag, a lander and Earth in the sky (y4). The world colour and the sun are
keyed per shot."""
import math
import random

import bpy
from mathutils import Vector

import common as C

X1, X2, X3, X4 = 0.0, 200.0, 400.0, 600.0
FPS = C.FPS


class Mover:
    """A prop on a keyed path, framed by cine like an actor (where(t) -> (feet, heading))."""
    def __init__(self, fn):
        self.fn = fn

    def where(self, t):
        return self.fn(t * FPS)


def grid(name, size, sub, loc, material, disp=0.0, tex_size=1.0, seed=0, ttype='CLOUDS'):
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=sub, y_subdivisions=sub, size=size, location=loc)
    o = bpy.context.active_object
    o.name = name
    o.data.materials.append(material)
    if disp:
        tx = bpy.data.textures.new(f'{name}_tx', ttype)
        tx.noise_scale = tex_size
        if hasattr(tx, 'noise_depth'):
            tx.noise_depth = 2
        m = o.modifiers.new('disp', 'DISPLACE')
        m.texture = tx
        m.strength = disp
        m.texture_coords = 'GLOBAL'
        o.modifiers.new('sub', 'SUBSURF').levels = 1
        for p in o.data.polygons:
            p.use_smooth = True
    return o


def flicker(obj, f0, f1, base, amt, seed, step=2, path='scale'):
    rnd = random.Random(seed)
    for f in range(f0, f1 + 1, step):
        k = 1 + rnd.uniform(-amt, amt)
        obj.scale = (base[0] * (1 + rnd.uniform(-amt, amt) * 0.5), base[1] * (1 + rnd.uniform(-amt, amt) * 0.5), base[2] * k)
        obj.keyframe_insert('scale', frame=f)


def flame_mat(name, strength, seed):
    """Emission that fades out with height and breaks up in noise: a tongue of flame, not a solid glowing ball."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    tc = nt.nodes.new('ShaderNodeTexCoord')
    sep = nt.nodes.new('ShaderNodeSeparateXYZ')
    nt.links.new(tc.outputs['Generated'], sep.inputs[0])
    col = nt.nodes.new('ShaderNodeValToRGB')
    el = col.color_ramp.elements
    el[0].position, el[0].color = 0.0, (1.0, 0.78, 0.32, 1)
    el[1].position, el[1].color = 0.75, (0.85, 0.12, 0.01, 1)
    mid = el.new(0.35)
    mid.color = (1.0, 0.38, 0.04, 1)
    nt.links.new(sep.outputs['Z'], col.inputs['Fac'])
    em = nt.nodes.new('ShaderNodeEmission')
    em.inputs['Strength'].default_value = strength
    nt.links.new(col.outputs['Color'], em.inputs['Color'])
    nz = nt.nodes.new('ShaderNodeTexNoise')
    nz.noise_dimensions = '4D'
    nz.inputs['Scale'].default_value = 3.5
    nz.inputs['Detail'].default_value = 3.0
    nz.inputs['W'].default_value = seed
    nt.links.new(tc.outputs['Object'], nz.inputs['Vector'])
    # alpha = (1 - z) * 1.6 - 0.55 + noise * 0.7, clamped
    inv = nt.nodes.new('ShaderNodeMath'); inv.operation = 'MULTIPLY_ADD'
    nt.links.new(sep.outputs['Z'], inv.inputs[0]); inv.inputs[1].default_value = -1.6; inv.inputs[2].default_value = 1.05
    add = nt.nodes.new('ShaderNodeMath'); add.operation = 'MULTIPLY_ADD'; add.use_clamp = True
    nt.links.new(nz.outputs['Fac'], add.inputs[0]); add.inputs[1].default_value = 0.7
    nt.links.new(inv.outputs[0], add.inputs[2])
    ramp = nt.nodes.new('ShaderNodeMath'); ramp.operation = 'SMOOTH_MIN'
    tr = nt.nodes.new('ShaderNodeBsdfTransparent')
    mix = nt.nodes.new('ShaderNodeMixShader')
    nt.links.new(add.outputs[0], mix.inputs['Fac'])
    nt.links.new(tr.outputs[0], mix.inputs[1])
    nt.links.new(em.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs['Surface'])
    nt.nodes.remove(ramp)
    # the noise drifts upward over time: key W
    nz.inputs['W'].keyframe_insert('default_value', frame=1)
    nz.inputs['W'].default_value = seed + 40.0
    nz.inputs['W'].keyframe_insert('default_value', frame=4000)
    for fc in nt.animation_data.action.fcurves:
        for kp in fc.keyframe_points:
            kp.interpolation = 'LINEAR'
    return m


def earth_mat():
    m = bpy.data.materials.new('earth')
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    nz = nt.nodes.new('ShaderNodeTexNoise')
    nz.inputs['Scale'].default_value = 2.2
    nz.inputs['Detail'].default_value = 6.0
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].position = 0.5
    ramp.color_ramp.elements[0].color = (0.02, 0.12, 0.45, 1)
    ramp.color_ramp.elements[1].position = 0.56
    ramp.color_ramp.elements[1].color = (0.12, 0.35, 0.1, 1)
    e = ramp.color_ramp.elements.new(0.7)
    e.color = (0.95, 0.95, 0.95, 1)
    nt.links.new(nz.outputs['Fac'], ramp.inputs['Fac'])
    nt.links.new(ramp.outputs['Color'], b.inputs['Base Color'])
    nt.links.new(ramp.outputs['Color'], b.inputs['Emission Color'])
    b.inputs['Emission Strength'].default_value = 0.35
    b.inputs['Roughness'].default_value = 0.6
    return m


def build():
    w = C.world_color((0.9, 0.5, 0.3), 0.6)
    bg = w.node_tree.nodes['Background']
    sh = {s['id']: s for s in C.shots_for('history')}
    sun = C.sun(3.0, rot=(84, 0, 180), color=(1, 0.65, 0.35), angle=2.0)
    # world and sun per shot: dawn, night, day, space
    looks = {'y1': ((0.95, 0.52, 0.28), 0.7, 3.5, (84, 0, 180), (1, 0.62, 0.32)),
             'y2': ((0.01, 0.015, 0.04), 0.3, 0.05, (60, 0, 30), (0.5, 0.6, 1.0)),
             'y3': ((0.55, 0.72, 0.95), 0.9, 4.0, (45, 0, -40), (1, 0.97, 0.9)),
             'y4': ((0.0, 0.0, 0.0), 0.0, 6.0, (70, 0, -60), (1, 1, 1))}
    for sid, (col, st, se, srot, scol) in looks.items():
        f = sh[sid]['f0']
        bg.inputs['Color'].default_value = (*col, 1)
        bg.inputs['Strength'].default_value = st
        bg.inputs['Color'].keyframe_insert('default_value', frame=f)
        bg.inputs['Strength'].keyframe_insert('default_value', frame=f)
        sun.data.energy = se
        sun.data.color = scol
        sun.data.keyframe_insert('energy', frame=f)
        sun.data.keyframe_insert('color', frame=f)
        sun.rotation_euler = [math.radians(a) for a in srot]
        sun.keyframe_insert('rotation_euler', frame=f)
    for o in (w, sun.data, sun):
        C.hold_interp(o, 'CONSTANT')
    C.hold_interp(w.node_tree, 'CONSTANT')

    # ---------------------------------------------------------- y1: desert dawn, a black slab, a huge low sun
    sand = C.mat('sand', (0.78, 0.52, 0.3), 0.9)
    grid('dunes', 400, 160, (X1, 60, 0), sand, disp=2.6, tex_size=18.0, seed=1)
    C.box('slab', (1.6, 0.4, 3.6), (X1, 0, 1.6), C.mat('slab', (0.005, 0.005, 0.006), 0.08, coat=1.0))
    C.disc('dawn_sun', 22.0, (X1 + 18, 180, 6), C.mat('dawn_sun', emit=(1, 0.55, 0.2), emit_strength=6.0), rot=(90, 0, 0))
    C.PROPS['slab'] = ((X1, 0, 0), 180)

    # ---------------------------------------------------------- y2: campfire at night
    dirt = C.mat('dirt', (0.12, 0.09, 0.07), 0.95)
    grid('night_ground', 80, 80, (X2, 0, 0), dirt, disp=0.25, tex_size=1.5)
    rocks = C.mat('rock', (0.28, 0.27, 0.25), 0.9)
    for i in range(10):
        a = 2 * math.pi * i / 10
        C.sphere(f'ring{i}', 0.13, (X2 + 0.55 * math.cos(a), 0.55 * math.sin(a), 0.06), rocks, seg=10)
    logm = C.mat('log', (0.22, 0.13, 0.07), 0.8)
    for i in range(5):
        a = 2 * math.pi * i / 5
        lg = C.cyl(f'log{i}', 0.05, 0.75, (X2 + 0.15 * math.cos(a), 0.15 * math.sin(a), 0.2), logm, verts=10,
                   rot=(0, 62, math.degrees(a)))
    fs = sh['y2']['f0'] - 2
    fe = sh['y2']['f1'] + 2
    # tongues of flame: tapered cones with a fading, noisy emission (solid emissive spheres read as a pink blob)
    for i in range(7):
        a = 2 * math.pi * i / 7
        r = 0.0 if i == 0 else 0.09
        h = 0.95 if i == 0 else 0.55 + 0.25 * random.Random(i).random()
        bpy.ops.mesh.primitive_cone_add(vertices=16, radius1=0.17 if i == 0 else 0.1, radius2=0.0, depth=1.0,
                                        location=(X2 + r * math.cos(a), r * math.sin(a), 0.12))
        fl = bpy.context.active_object
        fl.name = f'flame{i}'
        fl.data.transform(__import__('mathutils').Matrix.Translation((0, 0, 0.5)))
        fl.data.materials.append(flame_mat(f'flame{i}', 4.0 if i == 0 else 3.0, seed=i * 7.0))
        fl.rotation_euler = (math.radians(8) * math.sin(a), math.radians(8) * math.cos(a), 0) if i else (0, 0, 0)
        for poly in fl.data.polygons:
            poly.use_smooth = True
        flicker(fl, fs, fe, (1.0, 1.0, h), 0.18, seed=i)
    glow = C.point('fire_light', (X2, 0, 0.9), 320.0, (1, 0.5, 0.15), 0.3)
    rnd = random.Random(3)
    for f in range(fs, fe + 1, 2):
        glow.data.energy = 320 * (1 + rnd.uniform(-0.3, 0.3))
        glow.data.keyframe_insert('energy', frame=f)
    C.sparks((X2, 0, 0.6), sh['y2']['f0'] - 4, sh['y2']['f1'], n=80, seed=11, speed=1.6, color=(1, 0.5, 0.1),
             life=(12, 24), name='fire_spark', size=0.012)
    C.PROPS['fire'] = ((X2, 0, 0), 180)

    # ---------------------------------------------------------- y3: the stone wheel rolls across a rocky plain
    grass = C.mat('dry_grass', (0.28, 0.26, 0.13), 0.95)
    grid('plain', 200, 120, (X3, 40, 0), grass, disp=0.5, tex_size=4.0)
    for i in range(40):
        rr = random.Random(100 + i)
        sy = rr.choice((-1, 1))
        C.sphere(f'stone{i}', rr.uniform(0.08, 0.35), (X3 + rr.uniform(-8, 8), sy * rr.uniform(0.9 if sy > 0 else 4.5, 9), 0.03),
                 rocks, seg=8)
    R = 0.55
    wheel = C.cyl('wheel', R, 0.22, (0, 0, 0), C.mat('wheel_stone', (0.5, 0.48, 0.44), 0.95), verts=40, rot=(0, 90, 0))
    hub = C.cyl('wheel_hub', 0.17, 0.34, (0, 0, 0), C.mat('wheel_hub', (0.42, 0.4, 0.37), 0.95), verts=24, rot=(0, 90, 0))
    hole = C.cyl('axle_hole', 0.07, 0.36, (0, 0, 0), C.mat('hole', (0.03, 0.03, 0.03), 0.9), verts=16, rot=(0, 90, 0))
    axle = C.cyl('axle', 0.05, 0.9, (0, 0, 0), C.mat('log', (0.22, 0.13, 0.07), 0.8), verts=10, rot=(0, 90, 0))
    for o in (wheel, hub):
        bv = o.modifiers.new('bevel', 'BEVEL')
        bv.width, bv.segments = 0.03, 2
    root = C.link(bpy.data.objects.new('wheel_root', None))
    for o in (wheel, hub, hole, axle):
        o.parent = root
    w0, w1 = sh['y3']['f0'] - 4, sh['y3']['f1'] + 4
    speed = 2.4 / FPS

    def wheel_at(f):
        x = X3 - 1.6 + (f - w0) * speed
        return x, -(f - w0) * speed / R
    for f in range(w0, w1 + 1):
        x, ang = wheel_at(f)
        bump = 0.03 * abs(math.sin(f * 0.9))
        root.location = (x, 0, R + bump)
        root.rotation_euler = (ang, 0, math.radians(90) + 0.04 * math.sin(f * 0.5))
        root.keyframe_insert('location', frame=f)
        root.keyframe_insert('rotation_euler', frame=f)
    C.hold_interp(root, 'LINEAR')
    mover = Mover(lambda f: ((wheel_at(f)[0], 0, 0), 90))

    # ---------------------------------------------------------- y4: the moon
    regolith = C.mat('regolith', (0.42, 0.41, 0.4), 0.95)
    grid('moon_ground', 300, 160, (X4, 50, 0), regolith, disp=0.8, tex_size=3.0, ttype='VORONOI')
    for i in range(12):
        rr = random.Random(200 + i)
        r = rr.uniform(0.8, 4)
        tor = bpy.ops.mesh.primitive_torus_add(major_radius=r, minor_radius=r * 0.18,
                                               location=(X4 + rr.uniform(-30, 30), rr.uniform(8, 80), 0.0))
        o = bpy.context.active_object
        o.name = f'crater{i}'
        o.scale.z = 0.3
        o.data.materials.append(regolith)
    C.sphere('earth', 7.0, (X4 - 22, 75, 38), earth_mat(), seg=48)
    # the flag: a pole, a crossbar and the stars and stripes (rigid, as on the real thing)
    steel = C.mat('pole', (0.85, 0.85, 0.85), 0.3, metal=1.0)
    C.cyl('pole', 0.02, 2.1, (X4 + 0.6, 2, 1.05), steel, verts=12)
    C.cyl('bar', 0.012, 1.25, (X4 + 1.22, 2, 2.02), steel, verts=8, rot=(0, 90, 0))
    flag = C.plane('moon_flag', 1.2, 0.75, (X4 + 1.22, 2.0, 1.63), C.mat('flag_m', image=f'{C.TEX}/flag.png', rough=0.7),
                   rot=(90, 0, 0))
    # the lander: a gold foil body on four legs
    foil = C.mat('foil', (0.85, 0.62, 0.2), 0.35, metal=1.0)
    grey = C.mat('lander_grey', (0.6, 0.6, 0.62), 0.5)
    LX, LY = X4 - 2.6, 5.5
    C.cyl('lander_body', 1.2, 1.3, (LX, LY, 1.55), foil, verts=8)
    C.box('lander_top', (1.5, 1.5, 0.9), (LX, LY, 2.6), grey, bevel=0.15)
    for i in range(4):
        a = math.pi / 4 + i * math.pi / 2
        fx, fy = LX + 2.0 * math.cos(a), LY + 2.0 * math.sin(a)
        mx, my = LX + 1.0 * math.cos(a), LY + 1.0 * math.sin(a)
        leg = C.cyl(f'leg{i}', 0.05, 1.7, ((fx + mx) / 2, (fy + my) / 2, 0.85), foil, verts=8)
        leg.rotation_euler = (0, math.radians(-38), a)
        C.cyl(f'pad{i}', 0.22, 0.05, (fx, fy, 0.03), grey, verts=16)
    # a few boot prints toward the flag
    boot = C.mat('boot', (0.25, 0.25, 0.25), 0.95)
    for i in range(10):
        C.box(f'print{i}', (0.13, 0.3, 0.01), (LX + 0.9 + i * 0.35, LY - 0.5 - i * 0.33 + (0.12 if i % 2 else -0.12), 0.0),
              boot, rot=(0, 0, 40))
    C.PROPS['flag'] = ((X4 + 1.0, 2, 0), 180)

    actors = {'wheel': mover}
    specs = {
        # low, looking up at the slab with the sun just off its edge; slow push
        'y1': dict(subject='slab', look_at=(X1, 0, 2.4), cam_at=(X1 - 1.3, -7.5, 0.35), cam_at1=(X1 - 0.9, -5.6, 0.45),
                   lens=24, fstop=8.0, nolights=True),
        'y2': dict(subject='fire', look_at=(X2, 0, 0.45), cam_at=(X2 + 0.5, -3.3, 0.85), cam_at1=(X2 + 0.4, -2.8, 0.8),
                   lens=35, fstop=2.8, nolights=True),
        'y3': dict(subject='wheel', size='WS', height=1.0, eye=0.55, bearing=-58, angle=-6, lens=28, frame=(0, -0.05),
                   fstop=5.6, distance=4.2, nolights=True),
        'y4': dict(subject='flag', look_at=(X4 - 0.9, 4.0, 1.5), cam_at=(X4 + 1.6, -2.8, 0.8), cam_at1=(X4 + 1.2, -2.2, 1.0),
                   lens=24, fstop=8.0, nolights=True),
    }
    C.build_cameras('history', actors, specs, shake=0.3)
