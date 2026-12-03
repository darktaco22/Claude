"""The Neon Shrine (sequence 3): a neonwave pagoda at the top of a long glowing stair, night and rain.

    import shrine3
    info = shrine3.build_neon_shrine(f0=1, f1=600, red_at=None)

Built from Polygonal Mind's tomb-chaser-2 pack (CC0): Cyber_Surroundings_01 (the whole pagoda precinct, 80x80 m) on a
hill; a 4-flight TempleBaseStaircase run down the front to the street; neon ads and electric posts (with sagging wires)
along the stair; the glitch floor in front of the shrine door (tiles that jump and flicker); a city of window towers
ringing the hill below (sets3.facade_material) whose windows can turn red from frame `red_at`; atmos night sky,
knee-height mist, rain streaks, wet ground. The plaza is z = 0; the stair foot at z = -FLIGHTS * 4.5.
"""
import math
import os
import random

import bpy
from mathutils import Vector

import atmos
import sets3

PM = os.path.join(os.environ.get('W', os.path.expanduser('~/mx_work')), 'ext3', 'pm', 'tomb-chaser-2')
FLIGHTS = 4
STEP_RUN, STEP_RISE = 10.2, 4.5


def pm(name, loc, rot_z=0.0, scale=1.0, c=None):
    """Import a tomb-chaser-2 glb under one empty at loc (its own origin), turned rot_z."""
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=os.path.join(PM, name + '.glb'))
    new = [o for o in bpy.data.objects if o not in before]
    root = bpy.data.objects.new(name + '_root', None)
    (c or bpy.context.scene.collection).objects.link(root)
    for o in new:
        if o.parent is None:
            o.parent = root
        if c is not None:
            for u in list(o.users_collection):
                u.objects.unlink(o)
            c.objects.link(o)
    root.location, root.rotation_euler.z, root.scale = loc, rot_z, (scale,) * 3
    bpy.context.view_layer.update()
    return root, [o for o in new if o.type == 'MESH']


def _bbox(meshes):
    pts = [o.matrix_world @ Vector(c) for o in meshes for c in o.bound_box]
    return (Vector([min(p[i] for p in pts) for i in range(3)]), Vector([max(p[i] for p in pts) for i in range(3)]))


def _neon_boost(meshes, k=6.0):
    for m in {m for o in meshes for m in o.data.materials if m and m.use_nodes}:
        for n in m.node_tree.nodes:
            if n.type == 'BSDF_PRINCIPLED' and n.inputs['Emission Strength'].default_value > 0:
                n.inputs['Emission Strength'].default_value *= k


def wet_ground(c, size=900, z=0.0, name='wet_street'):
    """Black wet asphalt with rain ripples (animated voronoi rings in the bump) and puddle patches (low roughness)."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (0.018, 0.018, 0.022, 1)
    tc = nt.nodes.new('ShaderNodeTexCoord')
    pud = nt.nodes.new('ShaderNodeTexNoise')                      # puddles: mirror-like, the rest damp
    pud.inputs['Scale'].default_value = 0.08
    nt.links.new(tc.outputs['Object'], pud.inputs['Vector'])
    r = nt.nodes.new('ShaderNodeMapRange')
    r.inputs['From Min'].default_value, r.inputs['From Max'].default_value = 0.45, 0.6
    r.inputs['To Min'].default_value, r.inputs['To Max'].default_value = 0.35, 0.04
    nt.links.new(pud.outputs['Fac'], r.inputs['Value'])
    nt.links.new(r.outputs['Result'], b.inputs['Roughness'])
    vor = nt.nodes.new('ShaderNodeTexVoronoi')                     # ripples: expanding rings, re-seeded by time
    vor.voronoi_dimensions = '4D'
    vor.feature = 'DISTANCE_TO_EDGE'
    vor.inputs['Scale'].default_value = 3.0
    nt.links.new(tc.outputs['Object'], vor.inputs['Vector'])
    t = atmos._frame_value(nt, scale=1.0 / 30.0 * 2.5)
    nt.links.new(t.outputs[0], vor.inputs['W'])
    bump = nt.nodes.new('ShaderNodeBump')
    bump.inputs['Strength'].default_value = 0.15
    nt.links.new(vor.outputs['Distance'], bump.inputs['Height'])
    nt.links.new(bump.outputs['Normal'], b.inputs['Normal'])
    return sets3.plane(name, (size, size), (0, 0, z), (0, 0, 0), m, c)


def rain(c, centre, size=(60, 60), top=25.0, count=60000, fall=11.0, f0=1, f1=600, seed=3, name='rain'):
    """Rain streaks: thin bright drops falling at `fall` m/s from a sheet `top` m up (motion blur draws the streak),
    over a size-metre area around centre. Particles, so the whole storm is one object."""
    bpy.ops.mesh.primitive_plane_add(size=1, location=(centre[0], centre[1], centre[2] + top))
    em = bpy.context.object
    em.name = name + '_sheet'
    em.scale = (size[0], size[1], 1)
    for u in list(em.users_collection):
        u.objects.unlink(em)
    c.objects.link(em)
    em.show_instancer_for_render = False
    bpy.ops.mesh.primitive_cylinder_add(radius=0.0025, depth=0.6, vertices=4)       # long and thin: reads as streaks
    drop = bpy.context.object
    drop.name = name + '_drop'
    for u in list(drop.users_collection):
        u.objects.unlink(drop)
    c.objects.link(drop)
    dm = bpy.data.materials.new(name + '_drop')
    dm.use_nodes = True
    db = dm.node_tree.nodes['Principled BSDF']
    db.inputs['Base Color'].default_value = (0.8, 0.85, 0.95, 1)
    db.inputs['Transmission Weight'].default_value = 0.7
    db.inputs['Roughness'].default_value = 0.05
    db.inputs['Emission Color'].default_value = (0.6, 0.7, 1.0, 1)
    db.inputs['Emission Strength'].default_value = 0.4
    drop.data.materials.append(dm)
    drop.hide_render = True
    # no motion blur on the rain: particles are born and die every frame, and Embree's motion BVH segfaults on the
    # changing instance set now and then (the drops are modelled as streaks already)
    em.cycles.use_motion_blur = False
    drop.cycles.use_motion_blur = False
    drop.location = (0, 0, -500)
    ps = em.modifiers.new('rain', 'PARTICLE_SYSTEM').particle_system
    st = ps.settings
    st.count = count
    st.frame_start, st.frame_end = f0 - int(top / fall * 30) - 5, f1
    st.lifetime = int((top + 5) / fall * 30)
    st.emit_from = 'FACE'
    st.normal_factor = 0.0
    st.object_align_factor = (0.4, 0.0, -fall)                 # a little wind
    st.effector_weights.gravity = 0.0
    st.render_type = 'OBJECT'
    st.instance_object = drop
    st.use_rotations = True
    st.rotation_mode = 'VEL'
    st.particle_size = 1.0
    st.size_random = 0.5
    ps.seed = seed
    return em


def city_ring(c, z_street, rng, n=80, r0=110.0, r1=280.0, red_at=None, red_frames=90):
    """Window towers ringing the hill. From frame red_at, every facade's lit windows turn red, block by block."""
    towers = []
    k = 0
    while len(towers) < n:
        a = rng.uniform(0, 2 * math.pi)
        r = rng.uniform(r0, r1)
        x, y = r * math.cos(a), r * math.sin(a)
        if -195 < y < -40 and abs(x) < 70 + (-y - 40) * 0.5:       # an open avenue in front of the stair (cameras);
            continue                                               # past it, the far skyline Giga looks out on
        w, d, h = rng.uniform(12, 30), rng.uniform(12, 30), rng.uniform(25, 110)
        towers.append(sets3.box('shrine_tower%d' % k, (w, d, h), (x, y, z_street + h / 2), sets3.facade_material(k), c))
        towers[-1]['r'] = r                                        # (box() bakes the position into the mesh)
        k += 1
    if red_at is not None:
        # every tower has its own facade material: tint each one, the far blocks first, the red sweeping in towards
        # the shrine over red_frames (each block takes a third of that to turn)
        for t in towers:
            m = t.active_material
            nt = m.node_tree
            b = nt.nodes['Principled BSDF']
            tx = next(n for n in nt.nodes if n.type == 'TEX_IMAGE')
            mix = nt.nodes.new('ShaderNodeMix')
            mix.data_type = 'RGBA'
            mix.blend_type = 'MULTIPLY'
            mix.inputs['B'].default_value = (1.0, 0.08, 0.05, 1)
            nt.links.new(tx.outputs['Color'], mix.inputs['A'])
            nt.links.new(mix.outputs['Result'], b.inputs['Emission Color'])
            far = (t['r'] - r0) / (r1 - r0)                          # 0 near .. 1 far
            s0 = red_at + int((1.0 - far) * red_frames * 0.67)
            for f, v in ((s0, 0.0), (s0 + red_frames // 3, 1.0)):
                mix.inputs['Factor'].default_value = v
                mix.inputs['Factor'].keyframe_insert('default_value', frame=f)
    return towers


def build_neon_shrine(f0=1, f1=600, red_at=None, seed=5, rain_on=True):
    rng = random.Random(seed)
    c = sets3.coll('SET_neon_shrine')
    sc = bpy.context.scene
    info = {}
    # the precinct: plaza at z = 0
    root, ms = pm('Cyber_Surroundings_01', (0, 0, 0), c=c)
    lo, hi = _bbox(ms)
    root.location.z -= lo.z + 2.1                                 # its plaza sits 2.1 m above the mesh bottom
    _neon_boost(ms, 6.0)
    bpy.context.view_layer.update()
    lo, hi = _bbox(ms)
    info['precinct'] = (lo, hi)
    # the hill: a stone plinth under the plaza, and a straight stair down its front (-y) to the street, its step
    # noses edged with neon (alternating magenta / cyan), posts and ads standing beside it every few metres
    drop = STEP_RISE * FLIGHTS
    stone = sets3.mat('shrine_stone', (0.07, 0.065, 0.075), rough=0.55, noise=0.5, noise_scale=3.0)
    sets3.box('shrine_plinth', (hi.x - lo.x + 4, hi.y - lo.y + 4, drop), ((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, -drop / 2 - 0.05),
              stone, c)
    rise, run = 0.18, 0.32
    n_steps = int(round(drop / rise))
    neon = [sets3.mat('step_neon_m', (0, 0, 0), emit=(1.0, 0.15, 0.7), strength=12.0),
            sets3.mat('step_neon_c', (0, 0, 0), emit=(0.1, 0.9, 1.0), strength=12.0)]
    W = 7.0
    for k in range(n_steps):
        z = -rise * (k + 1)
        y = lo.y - 2 - run * k
        sets3.box('step%d' % k, (W, run, rise), (0, y - run / 2, z + rise / 2), stone, c)
        if k % 2 == 0:
            sets3.box('step_edge%d' % k, (W, 0.03, 0.025), (0, y - run + 0.015, z + rise + 0.012), neon[(k // 2) % 2], c)
    y_foot = lo.y - 2 - run * n_steps
    for sd in (-1, 1):                                            # side walls
        sets3.box('stair_wall%d' % sd, (0.6, lo.y - 2 - y_foot, 1.0), (sd * (W / 2 + 0.3), (lo.y - 2 + y_foot) / 2, -drop / 2),
                  stone, c, rot=(math.atan2(drop, lo.y - 2 - y_foot), 0, 0))
    for k in range(6):                                            # posts and ads climbing beside it
        u = (k + 0.5) / 6
        y = lo.y - 2 - (lo.y - 2 - y_foot) * u
        z = -drop * u
        for sd in (-1, 1):
            pm('ElectricPost0%d_Art' % (1 + k % 2), (sd * (W / 2 + 1.5), y, z), c=c)
            if k % 2 == 0:
                ad, ams = pm('Ad0%d_Art' % (1 + (k + (sd > 0)) % 4), (sd * (W / 2 + 3.2), y - 2.0, z + 0.5), c=c)
                _neon_boost(ams, 8.0)
    info['stair'] = dict(top=(0, lo.y - 2, 0), foot=(0, y_foot, -drop), rise=rise, run=run, width=W)
    z_street = -STEP_RISE * FLIGHTS
    # the glitch floor in front of the shrine door (top of the stair): flickering, tiles hop on random frames
    gf, gms = pm('GlitchFloor_Art', (0, lo.y + 6.0, 0.02), c=c)
    _neon_boost(gms, 0.35)                                          # (2.5 blew out to a white star; 0.9 still glared)
    for f in range(f0, f1 + 1, 3):
        on = rng.random() < 0.22
        gf.location.z = 0.02 + (rng.uniform(0.05, 0.25) if on else 0.0)
        gf.location.x = rng.uniform(-0.3, 0.3) if on else 0.0
        gf.keyframe_insert('location', frame=f)
    for fc in gf.animation_data.action.fcurves:
        for kp in fc.keyframe_points:
            kp.interpolation = 'CONSTANT'
    info['glitch_floor'] = gf
    # street, city, sky, mist, rain
    wet_ground(c, z=z_street)
    info['towers'] = city_ring(c, z_street, rng, red_at=red_at)
    w = sc.world or bpy.data.worlds.new('shrine_world')
    sc.world = w
    atmos.night_sky(w, strength=0.35, glow=(0.9, 0.2, 0.55), glow_strength=1.0)   # magenta-cyan city glow
    atmos.height_fog((0, 0, z_street + 60), (600, 600, 140), z_street, density=0.004, falloff=35.0, ground=4.0,
                     colour=(0.75, 0.7, 0.9), drift=(1.5, 0.5, 0.0), coll=c)
    atmos.height_fog((0, lo.y + 10, 0.6), (60, 50, 1.6), -0.2, density=0.022, falloff=0.45, ground=3.0,
                     colour=(0.6, 0.62, 0.72), drift=(0.6, 0.2, 0.0), patch=0.6, coll=c, name='knee_mist')
    if rain_on:
        info['rain'] = rain(c, (0, lo.y, 0), size=(70, 90), f0=f0, f1=f1)
    info['beacons'] = atmos.aviation_lights(info['towers'], coll=c)
    # key lights: magenta and cyan neon spill from the ads, a cool moon
    for loc, col, e in (((-9, lo.y - 4, 4), (1.0, 0.2, 0.7), 900), ((9, lo.y - 4, 4), (0.2, 0.9, 1.0), 900)):
        bpy.ops.object.light_add(type='AREA', location=loc)
        L = sets3.link(bpy.context.object, c)
        L.data.energy, L.data.color, L.data.size = e, col, 4.0
        L.rotation_euler = (Vector((0, lo.y + 4, 1)) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    bpy.ops.object.light_add(type='SUN')
    moon = sets3.link(bpy.context.object, c)
    moon.data.energy, moon.data.color = 0.12, (0.6, 0.7, 1.0)
    moon.rotation_euler = (0.9, 0.2, 0.6)
    atmos.tune(sc)
    info['z_street'] = z_street
    return info


# --- holograms (the stair fight's giant ad, and the JeanWhale broadcast) -----------------------------------------

def holo_material(name, image=None, tint=(0.25, 0.9, 1.0), strength=6.0, alpha=0.6, lines=90.0, f0=1, f1=600,
                  seed=0, on_at=None):
    """A hologram: the image's luminance (or flat) as tinted emission, horizontal scanlines (world z), a bright
    rim (fresnel), see-through; brightness flickers on random frames. on_at: dark before that frame, then a
    glitchy switch-on over 8 frames."""
    rng = random.Random(seed)
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.remove(nt.nodes['Principled BSDF'])
    out = nt.nodes['Material Output']
    em = nt.nodes.new('ShaderNodeEmission')
    em.inputs['Color'].default_value = (*tint, 1)
    tr = nt.nodes.new('ShaderNodeBsdfTransparent')
    mix = nt.nodes.new('ShaderNodeMixShader')
    # luminance of the image (or 1)
    lum_out = None
    if image is not None:
        tx = nt.nodes.new('ShaderNodeTexImage')
        tx.image = image
        uv = nt.nodes.new('ShaderNodeTexCoord')
        nt.links.new(uv.outputs['UV'], tx.inputs['Vector'])
        bw = nt.nodes.new('ShaderNodeRGBToBW')
        nt.links.new(tx.outputs['Color'], bw.inputs['Color'])
        lift = nt.nodes.new('ShaderNodeMapRange')                   # keep the darks faintly visible
        lift.inputs['To Min'].default_value = 0.18
        nt.links.new(bw.outputs['Val'], lift.inputs['Value'])
        lum_out = lift.outputs['Result']
    # scanlines on world height
    geo = nt.nodes.new('ShaderNodeNewGeometry')
    sep = nt.nodes.new('ShaderNodeSeparateXYZ')
    nt.links.new(geo.outputs['Position'], sep.inputs['Vector'])
    t = atmos._frame_value(nt, scale=1.0 / 30.0)
    roll = nt.nodes.new('ShaderNodeMath')                          # the lines roll upwards
    roll.operation = 'MULTIPLY_ADD'
    roll.inputs[1].default_value = -0.4
    nt.links.new(t.outputs[0], roll.inputs[0])
    nt.links.new(sep.outputs['Z'], roll.inputs[2])
    sc_ = nt.nodes.new('ShaderNodeMath')
    sc_.operation = 'MULTIPLY'
    sc_.inputs[1].default_value = lines
    nt.links.new(roll.outputs[0], sc_.inputs[0])
    sn = nt.nodes.new('ShaderNodeMath')
    sn.operation = 'SINE'
    nt.links.new(sc_.outputs[0], sn.inputs[0])
    band = nt.nodes.new('ShaderNodeMapRange')
    band.inputs['From Min'].default_value = -1.0
    band.inputs['To Min'].default_value = 0.45
    nt.links.new(sn.outputs[0], band.inputs['Value'])
    # rim
    fr = nt.nodes.new('ShaderNodeLayerWeight')
    fr.inputs['Blend'].default_value = 0.35
    rim = nt.nodes.new('ShaderNodeMath')
    rim.operation = 'MULTIPLY_ADD'
    rim.inputs[1].default_value = 1.6
    rim.inputs[2].default_value = 1.0
    nt.links.new(fr.outputs['Facing'], rim.inputs[0])
    k = nt.nodes.new('ShaderNodeMath')
    k.operation = 'MULTIPLY'
    nt.links.new(band.outputs['Result'], k.inputs[0])
    nt.links.new(rim.outputs[0], k.inputs[1])
    if lum_out is not None:
        k2 = nt.nodes.new('ShaderNodeMath')
        k2.operation = 'MULTIPLY'
        nt.links.new(k.outputs[0], k2.inputs[0])
        nt.links.new(lum_out, k2.inputs[1])
        k = k2
    st = nt.nodes.new('ShaderNodeMath')                              # x flicker strength (keyed)
    st.operation = 'MULTIPLY'
    st.inputs[1].default_value = strength
    nt.links.new(k.outputs[0], st.inputs[0])
    nt.links.new(st.outputs[0], em.inputs['Strength'])
    a = nt.nodes.new('ShaderNodeMath')                               # opacity follows the lines too
    a.operation = 'MULTIPLY'
    a.inputs[1].default_value = alpha
    nt.links.new(band.outputs['Result'], a.inputs[0])
    nt.links.new(a.outputs[0], mix.inputs['Fac'])
    nt.links.new(tr.outputs[0], mix.inputs[1])
    nt.links.new(em.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs['Surface'])
    sock = st.inputs[1]
    for f in range(f0, f1 + 1):
        v = strength
        if on_at is not None and f < on_at:
            v = 0.0
        elif on_at is not None and f < on_at + 8:
            v = strength * rng.choice((0.0, 0.3, 1.4, 0.6, 2.0))
        elif rng.random() < 0.07:
            v = strength * rng.uniform(0.15, 0.6)
        sock.default_value = v
        sock.keyframe_insert('default_value', frame=f)
    for fc in nt.animation_data.action.fcurves:
        for kp in fc.keyframe_points:
            kp.interpolation = 'CONSTANT'
    return m


def holo_panel(c, centre, size=(11.0, 13.0), yaw=0.0, image=None, f0=1, f1=600, off_at=None, seed=3):
    """A giant free-standing hologram screen (a vertical plane, a thin glowing frame), facing -y turned by yaw.
    off_at: it glitches out there (the broadcast cuts in)."""
    w, h = size
    bpy.ops.mesh.primitive_plane_add(size=1.0)
    ob = sets3.link(bpy.context.object, c)
    ob.name = 'holo_panel'
    ob.scale = (w, h, 1)
    ob.rotation_euler = (math.pi / 2, 0, yaw)
    ob.location = Vector(centre) + Vector((0, 0, h / 2 + 0.5))
    m = holo_material('holo_panel', image, tint=(1.0, 0.25, 0.75), strength=4.0, alpha=0.55, lines=60.0,
                      f0=f0, f1=f1, seed=seed)
    if off_at is not None:
        fcs = m.node_tree.animation_data.action.fcurves
        for fc in fcs:
            for kp in fc.keyframe_points:
                if kp.co.x >= off_at + 6:
                    kp.co.y = 0.0
                elif kp.co.x >= off_at:
                    kp.co.y *= (0.0, 2.5, 0.2, 1.8, 0.0, 0.6)[int(kp.co.x - off_at)]
    ob.data.materials.append(m)
    ob.visible_shadow = False
    return ob


def jeanwhale_holo(c, at, height=10.0, yaw=0.0, on_at=1, f0=1, f1=600,
                   chars=os.path.join(os.environ.get('W', os.path.expanduser('~/mx_work')), 'bear_src.blend')):
    # (a copy of chars.blend: appending from the file the scene was opened from segfaults)
    """JeanWhale on the broadcast: Jeanphil appended from chars.blend, scaled to `height`, standing still (a slow
    idle), every surface turned to a cyan hologram, his glasses two glowing white bars. Switches on at on_at."""
    import choreo
    with bpy.data.libraries.load(chars, link=False) as (src, dst):
        dst.objects = [n for n in src.objects if n in ('jeanphil_rig', 'jeanphil')]
    rig = next(o for o in dst.objects if o.type == 'ARMATURE')
    for o in dst.objects:
        c.objects.link(o)
    mesh = next(o for o in dst.objects if o.type == 'MESH')
    img = next((n.image for m in mesh.data.materials if m and m.use_nodes for n in m.node_tree.nodes
                if n.type == 'TEX_IMAGE' and n.image), None)
    hm = holo_material('jeanwhale_holo', img, tint=(0.3, 0.95, 1.0), strength=5.0, alpha=0.7, lines=7.0,
                       f0=f0, f1=f1, seed=9, on_at=on_at)
    mesh.data.materials.clear()
    mesh.data.materials.append(hm)
    mesh.visible_shadow = False
    for f, hide in ((0, True), (on_at - 1, True), (on_at, False)):     # (an emission of 0 still left grey stripes)
        mesh.hide_render = hide
        mesh.keyframe_insert('hide_render', frame=f)
    rig.animation_data_clear()
    shades = jean_shades(rig, mesh, c, glow_at=on_at + 7, f0=f0, glow=25.0)
    for f, hide in ((0, True), (on_at + 5, True), (on_at + 6, False)):   # nothing to see before the broadcast
        shades.hide_render = hide
        shades.keyframe_insert('hide_render', frame=f)
    J = choreo.Fighter(rig, 'jeanwhale')
    J.play(0.0, 'stand_idle', at=(0.0, 0.0), face=yaw, speed=0.5)
    J.then('stand_idle', speed=0.5)
    rig.animation_data_create()
    rig.animation_data.action = J.bake(0.0, (f1 - 1) / 30.0)       # (bake does not assign the action)
    bpy.context.view_layer.update()
    zs = [(mesh.matrix_world @ Vector(v)).z for v in mesh.bound_box]
    k = height / max(1e-6, max(zs) - min(zs))
    rig.scale = rig.scale * k
    rig.location = Vector(at)
    return rig, mesh, shades


def jean_shades(rig, mesh, c, glow_at, f0=1, glow=25.0):
    """Jeanphil's black shades (the textures are a photo scan without them): two lenses and a bridge on the head
    bone, fitted to the face by ray casts at the eye line (probe: eyes at z 1.465, x -0.056 / +0.048 on the 1.68 m
    rig, in rest space), black until glow_at, then glowing white (the frost of the possession)."""
    import bmesh
    import choreo
    from mathutils import Matrix
    ez, ex = 1.465, (-0.056, 0.048)
    ys = []
    for x in ex:                                          # mesh space = the rig's rest space
        hit, loc, *_ = mesh.ray_cast(Vector((x, -2.0, ez)), Vector((0, 1, 0)))
        ys.append(loc.y if hit else -0.16)
    yf = min(ys) - 0.014
    gm = bpy.data.materials.new('jeanwhale_glasses')
    gm.use_nodes = True
    b = gm.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (0.02, 0.02, 0.02, 1)
    b.inputs['Roughness'].default_value = 0.08
    b.inputs['Emission Color'].default_value = (1, 1, 1, 1)
    for f, v in ((f0, 0.0), (glow_at - 1, 0.0), (glow_at, glow)):
        b.inputs['Emission Strength'].default_value = v
        b.inputs['Emission Strength'].keyframe_insert('default_value', frame=f)
    for fc in gm.node_tree.animation_data.action.fcurves:
        for kp in fc.keyframe_points:
            kp.interpolation = 'CONSTANT'
    bm = bmesh.new()
    for cx, sx, sz in ((ex[0], 0.06, 0.04), (ex[1], 0.06, 0.04), ((ex[0] + ex[1]) / 2, 0.05, 0.008)):
        r = bmesh.ops.create_cube(bm, size=1.0)
        bmesh.ops.scale(bm, vec=(sx, 0.012, sz), verts=r['verts'])
        bmesh.ops.translate(bm, vec=(cx, yf, ez + (0.012 if sz < 0.01 else 0.0)), verts=r['verts'])
    me = bpy.data.meshes.new('jeanwhale_shades')
    bm.to_mesh(me)
    bm.free()
    shades = bpy.data.objects.new('jeanwhale_shades', me)
    c.objects.link(shades)
    me.materials.append(gm)
    shades.parent = rig
    shades.parent_type = 'BONE'
    shades.parent_bone = choreo.PRE + 'Head'
    bpy.context.view_layer.update()
    pb = rig.pose.bones[choreo.PRE + 'Head']             # rest space -> where the head is now
    shades.matrix_world = rig.matrix_world @ pb.matrix @ pb.bone.matrix_local.inverted()
    return shades
