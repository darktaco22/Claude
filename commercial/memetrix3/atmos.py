"""Atmosphere for the Episode 3 sets: real skies, height fog with aerial perspective, cloud decks, moving mist, aviation
lights, sweeping searchlights, dust motes in light shafts. Each function adds to the current scene and returns what it
made; the sets call them (sets3.build_maglev_run, sets3.light_server_farm).

    import atmos
    atmos.night_sky(world)                         # starry sky + city light-pollution glow at the horizon
    atmos.height_fog(centre, size, base_z, ...)    # volume: thick in the streets, thinning with height; drifts
    atmos.cloud_deck(z0, z1, size, ...)            # a broken low cloud layer lit from below by the city
    atmos.aviation_lights(towers, ...)             # blinking red beacons on tower tops (they scroll with the towers)
    atmos.searchlights(towers, ...)                # volumetric beams sweeping the sky from rooftops
    atmos.dust_motes(centre, size, ...)            # drifting dust that sparkles in sun shafts
    atmos.day_sky(world, hdri)                     # a daylight HDRI seen through windows, low fill

Volumes are costly in Cycles: tune() raises the volume step size to keep render times sane.
"""
import math
import os
import random

import bpy
from mathutils import Vector

EXT = os.path.join(os.environ.get('W', os.path.expanduser('~/mx_work')), 'ext3')


def _hdri(name):
    for d in (os.path.join(EXT, 'hdri'), os.path.join(os.path.dirname(EXT), 'ext', 'hdri')):
        p = os.path.join(d, name + '_2k.hdr')
        if os.path.exists(p):
            return bpy.data.images.load(p, check_existing=True)
    return None


def _frame_value(nt, scale=1.0 / 30.0, name='time'):
    """A Value node driven by the scene frame (seconds at 30 fps): animates shaders without Python drivers' cost."""
    v = nt.nodes.new('ShaderNodeValue')
    v.name = v.label = name
    d = v.outputs[0].driver_add('default_value').driver
    d.expression = 'frame * %g' % scale
    return v


def tune(sc=None, step=4.0, max_steps=192):
    sc = sc or bpy.context.scene
    sc.cycles.volume_step_rate = step
    sc.cycles.volume_preview_step_rate = step
    sc.cycles.volume_max_steps = max_steps


# --------------------------------------------------------------------------------------------------- skies
def night_sky(world, hdri='dikhololo_night', strength=0.6, glow=(1.0, 0.42, 0.22), glow_strength=0.9,
              glow_height=0.28, rotation=0.0):
    """A starry night HDRI (Poly Haven, CC0) with a city light-pollution band at the horizon: warm sodium orange
    fading up into magenta, the way a big city lights the underside of the sky."""
    world.use_nodes = True
    nt = world.node_tree
    for n in list(nt.nodes):
        if n.type not in ('OUTPUT_WORLD',):
            nt.nodes.remove(n)
    out = next(n for n in nt.nodes if n.type == 'OUTPUT_WORLD')
    tc = nt.nodes.new('ShaderNodeTexCoord')
    mp = nt.nodes.new('ShaderNodeMapping')
    mp.inputs['Rotation'].default_value = (0, 0, rotation)
    nt.links.new(tc.outputs['Generated'], mp.inputs['Vector'])
    env = nt.nodes.new('ShaderNodeTexEnvironment')
    env.image = _hdri(hdri)
    nt.links.new(mp.outputs['Vector'], env.inputs['Vector'])
    sep = nt.nodes.new('ShaderNodeSeparateXYZ')
    nt.links.new(tc.outputs['Generated'], sep.inputs['Vector'])
    band = nt.nodes.new('ShaderNodeMapRange')                    # 1 at the horizon -> 0 at glow_height
    band.inputs['From Min'].default_value = 0.0
    band.inputs['From Max'].default_value = glow_height
    band.inputs['To Min'].default_value = 1.0
    band.inputs['To Max'].default_value = 0.0
    nt.links.new(sep.outputs['Z'], band.inputs['Value'])
    above = nt.nodes.new('ShaderNodeMath')                       # only above the horizon (below it: dark ground)
    above.operation = 'GREATER_THAN'
    above.inputs[1].default_value = -0.02
    nt.links.new(sep.outputs['Z'], above.inputs[0])
    bandc = nt.nodes.new('ShaderNodeMath')
    bandc.operation = 'MULTIPLY'
    nt.links.new(band.outputs['Result'], bandc.inputs[0])
    nt.links.new(above.outputs[0], bandc.inputs[1])
    pw = nt.nodes.new('ShaderNodeMath')
    pw.operation = 'POWER'
    pw.inputs[1].default_value = 1.8
    nt.links.new(bandc.outputs[0], pw.inputs[0])
    ramp = nt.nodes.new('ShaderNodeValToRGB')                    # magenta high, sodium orange at the horizon
    ramp.color_ramp.elements[0].color = (0.25, 0.06, 0.22, 1)
    ramp.color_ramp.elements[1].color = (*glow, 1)
    nt.links.new(pw.outputs[0], ramp.inputs['Fac'])
    mul = nt.nodes.new('ShaderNodeMix')
    mul.data_type = 'RGBA'
    mul.blend_type = 'MULTIPLY'
    mul.inputs['Factor'].default_value = 1.0
    nt.links.new(ramp.outputs['Color'], mul.inputs['A'])
    nt.links.new(pw.outputs[0], mul.inputs['B'])
    add = nt.nodes.new('ShaderNodeMix')
    add.data_type = 'RGBA'
    add.blend_type = 'ADD'
    nt.links.new(env.outputs['Color'], add.inputs['A'])
    gs = nt.nodes.new('ShaderNodeMix')
    gs.data_type = 'RGBA'
    gs.blend_type = 'MULTIPLY'
    gs.inputs['Factor'].default_value = 1.0
    gs.inputs['B'].default_value = (glow_strength,) * 3 + (1,)
    nt.links.new(mul.outputs['Result'], gs.inputs['A'])
    nt.links.new(gs.outputs['Result'], add.inputs['B'])
    add.inputs['Factor'].default_value = 1.0
    bg = nt.nodes.new('ShaderNodeBackground')
    bg.inputs['Strength'].default_value = strength
    nt.links.new(add.outputs['Result'], bg.inputs['Color'])
    nt.links.new(bg.outputs['Background'], out.inputs['Surface'])
    return world


def day_sky(world, hdri='kloppenheim_06', strength=0.5, rotation=0.0):
    """A daylight HDRI (soft overcast/morning) as the sky through windows and doors, at a low fill strength."""
    world.use_nodes = True
    nt = world.node_tree
    bg = next(n for n in nt.nodes if n.type == 'BACKGROUND')
    tc = nt.nodes.new('ShaderNodeTexCoord')
    mp = nt.nodes.new('ShaderNodeMapping')
    mp.inputs['Rotation'].default_value = (0, 0, rotation)
    env = nt.nodes.new('ShaderNodeTexEnvironment')
    env.image = _hdri(hdri)
    nt.links.new(tc.outputs['Generated'], mp.inputs['Vector'])
    nt.links.new(mp.outputs['Vector'], env.inputs['Vector'])
    nt.links.new(env.outputs['Color'], bg.inputs['Color'])
    bg.inputs['Strength'].default_value = strength
    return world


# --------------------------------------------------------------------------------------------------- volumes
def _volume_box(name, centre, size, coll):
    bpy.ops.mesh.primitive_cube_add(size=1, location=centre)
    ob = bpy.context.object
    ob.name = name
    ob.scale = size
    for c in list(ob.users_collection):
        c.objects.unlink(ob)
    coll.objects.link(ob)
    ob.visible_shadow = False
    ob.hide_viewport = True             # renders, but stays out of scene.ray_cast (camera fitting / occlusion tests)
    return ob


def height_fog(centre, size, base_z, density=0.006, falloff=30.0, ground=4.0, colour=(0.75, 0.72, 0.85),
               drift=(0.0, -45.0, 0.0), patch=0.45, coll=None, name='city_fog'):
    """Aerial perspective + street fog in one volume: density `ground`x thicker at base_z, falling off
    exponentially with height (scale `falloff` m); noise patches (`patch` 0..1) give banks of mist that drift with
    `drift` m/s (the maglev world streams past along -y)."""
    coll = coll or bpy.context.scene.collection
    ob = _volume_box(name, centre, size, coll)
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.remove(nt.nodes['Principled BSDF'])
    out = nt.nodes['Material Output']
    vol = nt.nodes.new('ShaderNodeVolumePrincipled')
    vol.inputs['Color'].default_value = (*colour, 1)
    vol.inputs['Anisotropy'].default_value = 0.4
    tc = nt.nodes.new('ShaderNodeTexCoord')
    sep = nt.nodes.new('ShaderNodeSeparateXYZ')
    geo = nt.nodes.new('ShaderNodeNewGeometry')                  # world position
    nt.links.new(geo.outputs['Position'], sep.inputs['Vector'])
    h = nt.nodes.new('ShaderNodeMath')                           # height above the base
    h.operation = 'SUBTRACT'
    h.inputs[1].default_value = base_z
    nt.links.new(sep.outputs['Z'], h.inputs[0])
    k = nt.nodes.new('ShaderNodeMath')
    k.operation = 'MULTIPLY'
    k.inputs[1].default_value = -1.0 / falloff
    nt.links.new(h.outputs[0], k.inputs[0])
    ex = nt.nodes.new('ShaderNodeMath')
    ex.operation = 'EXPONENT'
    nt.links.new(k.outputs[0], ex.inputs[0])
    gm = nt.nodes.new('ShaderNodeMath')                          # 1 + (ground-1)*exp(-h/falloff)
    gm.operation = 'MULTIPLY_ADD'
    gm.inputs[1].default_value = ground - 1.0
    gm.inputs[2].default_value = 1.0
    nt.links.new(ex.outputs[0], gm.inputs[0])
    # drifting banks
    t = _frame_value(nt)
    off = nt.nodes.new('ShaderNodeCombineXYZ')
    for i, ax in enumerate('XYZ'):
        mul = nt.nodes.new('ShaderNodeMath')
        mul.operation = 'MULTIPLY'
        mul.inputs[1].default_value = -drift[i]
        nt.links.new(t.outputs[0], mul.inputs[0])
        nt.links.new(mul.outputs[0], off.inputs[ax])
    add = nt.nodes.new('ShaderNodeVectorMath')
    add.operation = 'ADD'
    nt.links.new(geo.outputs['Position'], add.inputs[0])
    nt.links.new(off.outputs['Vector'], add.inputs[1])
    nz = nt.nodes.new('ShaderNodeTexNoise')
    nz.inputs['Scale'].default_value = 0.012
    nz.inputs['Detail'].default_value = 4.0
    nz.inputs['Roughness'].default_value = 0.55
    nt.links.new(add.outputs['Vector'], nz.inputs['Vector'])
    pr = nt.nodes.new('ShaderNodeMapRange')
    pr.inputs['From Min'].default_value = 0.35
    pr.inputs['From Max'].default_value = 0.7
    pr.inputs['To Min'].default_value = 1.0 - patch
    pr.inputs['To Max'].default_value = 1.0 + patch
    nt.links.new(nz.outputs['Fac'], pr.inputs['Value'])
    d1 = nt.nodes.new('ShaderNodeMath')
    d1.operation = 'MULTIPLY'
    nt.links.new(gm.outputs[0], d1.inputs[0])
    nt.links.new(pr.outputs['Result'], d1.inputs[1])
    d2 = nt.nodes.new('ShaderNodeMath')
    d2.operation = 'MULTIPLY'
    d2.inputs[1].default_value = density
    nt.links.new(d1.outputs[0], d2.inputs[0])
    nt.links.new(d2.outputs[0], vol.inputs['Density'])
    nt.links.new(vol.outputs['Volume'], out.inputs['Volume'])
    ob.data.materials.append(m)
    return ob


def mist_wisps(centre, size, speed=45.0, density=0.06, cover=0.3, stretch=4.0, coll=None, name='mist_wisps'):
    """Fine mist right around the train, stretched along the track and streaming past at `speed` (m/s, along -y):
    near the lens the drift reads as speed, so the train cuts through it (motion blur streaks it further)."""
    coll = coll or bpy.context.scene.collection
    ob = _volume_box(name, centre, size, coll)
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.remove(nt.nodes['Principled BSDF'])
    vol = nt.nodes.new('ShaderNodeVolumePrincipled')
    vol.inputs['Color'].default_value = (0.8, 0.8, 0.9, 1)
    vol.inputs['Anisotropy'].default_value = 0.5
    geo = nt.nodes.new('ShaderNodeNewGeometry')
    t = _frame_value(nt)
    sh = nt.nodes.new('ShaderNodeMath')
    sh.operation = 'MULTIPLY'
    sh.inputs[1].default_value = speed
    nt.links.new(t.outputs[0], sh.inputs[0])
    off = nt.nodes.new('ShaderNodeCombineXYZ')
    nt.links.new(sh.outputs[0], off.inputs['Y'])
    add = nt.nodes.new('ShaderNodeVectorMath')
    nt.links.new(geo.outputs['Position'], add.inputs[0])
    nt.links.new(off.outputs['Vector'], add.inputs[1])
    sq = nt.nodes.new('ShaderNodeVectorMath')                     # stretch the wisps along the track
    sq.operation = 'MULTIPLY'
    sq.inputs[1].default_value = (1.0, 1.0 / stretch, 1.0)
    nt.links.new(add.outputs['Vector'], sq.inputs[0])
    nz = nt.nodes.new('ShaderNodeTexNoise')
    nz.inputs['Scale'].default_value = 0.12
    nz.inputs['Detail'].default_value = 6.0
    nz.inputs['Roughness'].default_value = 0.65
    nt.links.new(sq.outputs['Vector'], nz.inputs['Vector'])
    cov = nt.nodes.new('ShaderNodeMapRange')
    cov.inputs['From Min'].default_value = 1.0 - cover
    cov.inputs['From Max'].default_value = 1.0 - cover * 0.4
    cov.inputs['To Max'].default_value = density
    nt.links.new(nz.outputs['Fac'], cov.inputs['Value'])
    nt.links.new(cov.outputs['Result'], vol.inputs['Density'])
    nt.links.new(vol.outputs['Volume'], nt.nodes['Material Output'].inputs['Volume'])
    ob.data.materials.append(m)
    return ob


def cloud_deck(z0, z1, size, centre_xy=(0, 0), density=0.05, cover=0.5, drift=(0.0, -45.0, 0.0),
               underlight=(1.0, 0.45, 0.25), underlight_strength=0.04, coll=None, name='cloud_deck'):
    """A broken low cloud layer between z0 and z1: billowing noise, thinning at top and bottom, a faint warm
    emission on its underside (the city's glow), drifting with `drift`."""
    coll = coll or bpy.context.scene.collection
    ob = _volume_box(name, (centre_xy[0], centre_xy[1], (z0 + z1) / 2), (size[0], size[1], z1 - z0), coll)
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.remove(nt.nodes['Principled BSDF'])
    vol = nt.nodes.new('ShaderNodeVolumePrincipled')
    vol.inputs['Color'].default_value = (0.8, 0.8, 0.88, 1)
    vol.inputs['Anisotropy'].default_value = 0.3
    geo = nt.nodes.new('ShaderNodeNewGeometry')
    t = _frame_value(nt)
    off = nt.nodes.new('ShaderNodeCombineXYZ')
    for i, ax in enumerate('XYZ'):
        mul = nt.nodes.new('ShaderNodeMath')
        mul.operation = 'MULTIPLY'
        mul.inputs[1].default_value = -drift[i]
        nt.links.new(t.outputs[0], mul.inputs[0])
        nt.links.new(mul.outputs[0], off.inputs[ax])
    add = nt.nodes.new('ShaderNodeVectorMath')
    nt.links.new(geo.outputs['Position'], add.inputs[0])
    nt.links.new(off.outputs['Vector'], add.inputs[1])
    nz = nt.nodes.new('ShaderNodeTexNoise')
    nz.inputs['Scale'].default_value = 0.008
    nz.inputs['Detail'].default_value = 8.0
    nz.inputs['Roughness'].default_value = 0.6
    nt.links.new(add.outputs['Vector'], nz.inputs['Vector'])
    cov = nt.nodes.new('ShaderNodeMapRange')
    cov.inputs['From Min'].default_value = 1.0 - cover * 0.9 - 0.1
    cov.inputs['From Max'].default_value = 1.0 - cover * 0.5
    nt.links.new(nz.outputs['Fac'], cov.inputs['Value'])
    sep = nt.nodes.new('ShaderNodeSeparateXYZ')                   # vertical profile: 0 at z0 and z1, 1 mid
    nt.links.new(geo.outputs['Position'], sep.inputs['Vector'])
    u = nt.nodes.new('ShaderNodeMapRange')
    u.inputs['From Min'].default_value = z0
    u.inputs['From Max'].default_value = z1
    nt.links.new(sep.outputs['Z'], u.inputs['Value'])
    prof = nt.nodes.new('ShaderNodeMath')
    prof.operation = 'SINE'
    pi_ = nt.nodes.new('ShaderNodeMath')
    pi_.operation = 'MULTIPLY'
    pi_.inputs[1].default_value = math.pi
    nt.links.new(u.outputs['Result'], pi_.inputs[0])
    nt.links.new(pi_.outputs[0], prof.inputs[0])
    d1 = nt.nodes.new('ShaderNodeMath')
    d1.operation = 'MULTIPLY'
    nt.links.new(cov.outputs['Result'], d1.inputs[0])
    nt.links.new(prof.outputs[0], d1.inputs[1])
    d2 = nt.nodes.new('ShaderNodeMath')
    d2.operation = 'MULTIPLY'
    d2.inputs[1].default_value = density
    nt.links.new(d1.outputs[0], d2.inputs[0])
    nt.links.new(d2.outputs[0], vol.inputs['Density'])
    em = nt.nodes.new('ShaderNodeMath')                          # underside glow, only where there is cloud
    em.operation = 'MULTIPLY'
    em.inputs[1].default_value = underlight_strength
    nt.links.new(d1.outputs[0], em.inputs[0])
    vol.inputs['Emission Color'].default_value = (*underlight, 1)
    nt.links.new(em.outputs[0], vol.inputs['Emission Strength'])
    nt.links.new(vol.outputs['Volume'], nt.nodes['Material Output'].inputs['Volume'])
    ob.data.materials.append(m)
    return ob


# --------------------------------------------------------------------------------------------------- city lights
def aviation_lights(towers, min_height=40.0, coll=None, seed=3):
    """A blinking red obstruction beacon on the roof corners of every tall tower (parented: they scroll with it);
    one shared material, each beacon's phase from its object's random value."""
    coll = coll or bpy.context.scene.collection
    m = bpy.data.materials.get('aviation_red')
    if m is None:
        m = bpy.data.materials.new('aviation_red')
        m.use_nodes = True
        nt = m.node_tree
        b = nt.nodes['Principled BSDF']
        b.inputs['Base Color'].default_value = (0.2, 0.0, 0.0, 1)
        b.inputs['Emission Color'].default_value = (1.0, 0.04, 0.02, 1)
        t = _frame_value(nt)
        info = nt.nodes.new('ShaderNodeObjectInfo')
        ph = nt.nodes.new('ShaderNodeMath')
        ph.operation = 'MULTIPLY_ADD'
        ph.inputs[1].default_value = 1.5
        nt.links.new(t.outputs[0], ph.inputs[0])
        nt.links.new(info.outputs['Random'], ph.inputs[2])
        fr_ = nt.nodes.new('ShaderNodeMath')
        fr_.operation = 'FRACT'
        nt.links.new(ph.outputs[0], fr_.inputs[0])
        on = nt.nodes.new('ShaderNodeMath')                      # on for 35 % of each 0.67 s cycle
        on.operation = 'LESS_THAN'
        on.inputs[1].default_value = 0.35
        nt.links.new(fr_.outputs[0], on.inputs[0])
        st = nt.nodes.new('ShaderNodeMath')
        st.operation = 'MULTIPLY_ADD'
        st.inputs[1].default_value = 60.0
        st.inputs[2].default_value = 2.0
        nt.links.new(on.outputs[0], st.inputs[0])
        nt.links.new(st.outputs[0], b.inputs['Emission Strength'])
    out = []
    for tw in towers:
        bb = [Vector(c) for c in tw.bound_box]
        sx = (max(v.x for v in bb) - min(v.x for v in bb)) * tw.scale.x
        sy = (max(v.y for v in bb) - min(v.y for v in bb)) * tw.scale.y
        top = max(v.z for v in bb) * tw.scale.z
        if top * 2 < min_height:
            continue
        for cx, cy in ((-1, -1), (1, 1)):
            bpy.ops.mesh.primitive_uv_sphere_add(radius=0.35, segments=10, ring_count=6)
            b = bpy.context.object
            for c in list(b.users_collection):
                c.objects.unlink(b)
            coll.objects.link(b)
            b.data.materials.append(m)
            b.parent = tw
            b.location = (cx * (sx / 2 - 0.5) / tw.scale.x, cy * (sy / 2 - 0.5) / tw.scale.y,
                          (top + 0.6) / tw.scale.z)
            b.scale = (1 / tw.scale.x, 1 / tw.scale.y, 1 / tw.scale.z)
            b.visible_shadow = False
            out.append(b)
    return out


def searchlights(towers, n=5, energy=2.5e6, colour=(0.85, 0.9, 1.0), sweep=0.35, f0=1, f1=600, coll=None, seed=11):
    """Spot lights on tall rooftops throwing beams up into the fog/clouds, sweeping slowly (keyed). Parented to the
    towers, so they scroll with the city."""
    coll = coll or bpy.context.scene.collection
    rng = random.Random(seed)
    tall = sorted(towers, key=lambda t: -max(Vector(c).z for c in t.bound_box) * t.scale.z)[:max(n * 2, n)]
    rng.shuffle(tall)
    out = []
    for tw in tall[:n]:
        top = max(Vector(c).z for c in tw.bound_box) * tw.scale.z
        bpy.ops.object.light_add(type='SPOT')
        L = bpy.context.object
        for c in list(L.users_collection):
            c.objects.unlink(L)
        coll.objects.link(L)
        L.data.energy, L.data.color = energy, colour
        L.data.spot_size, L.data.spot_blend, L.data.shadow_soft_size = math.radians(4.0), 0.3, 0.3
        L.parent = tw
        L.location = (0, 0, (top + 1.0) / tw.scale.z)
        L.scale = (1 / tw.scale.x, 1 / tw.scale.y, 1 / tw.scale.z)
        ph, sp = rng.uniform(0, 6.28), rng.uniform(0.25, 0.5)
        for f in range(f0, f1 + 1, 6):
            t = f / 30.0
            L.rotation_euler = (math.radians(20) + sweep * math.sin(t * sp + ph),
                                sweep * math.cos(t * sp * 0.7 + ph), 0.0)
            L.keyframe_insert('rotation_euler', frame=f)
        out.append(L)
    return out


# --------------------------------------------------------------------------------------------------- interiors
def dust_motes(centre, size, count=4000, coll=None, seed=2, name='dust_motes'):
    """Fine dust hanging in the air, drifting (brownian): invisible in shadow, it sparkles where sun shafts cross."""
    coll = coll or bpy.context.scene.collection
    em = _volume_box(name + '_emitter', centre, size, coll)
    em.display_type = 'WIRE'
    bpy.ops.mesh.primitive_ico_sphere_add(radius=0.004, subdivisions=1)
    mote = bpy.context.object
    mote.name = name + '_mote'
    for c in list(mote.users_collection):
        c.objects.unlink(mote)
    coll.objects.link(mote)
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (0.9, 0.85, 0.75, 1)
    b.inputs['Roughness'].default_value = 0.4
    b.inputs['Sheen Weight'].default_value = 1.0
    mote.data.materials.append(m)
    mote.hide_render = True                                      # only the instances render
    ps = em.modifiers.new('dust', 'PARTICLE_SYSTEM').particle_system
    st = ps.settings
    st.count = count
    st.frame_start, st.frame_end = -200, -199                     # all born before the shot, already drifting
    st.lifetime = 5000
    st.emit_from = 'VOLUME'
    st.distribution = 'RAND'
    st.normal_factor = 0.0
    st.effector_weights.gravity = 0.0
    st.brownian_factor = 0.04
    st.render_type = 'OBJECT'
    st.instance_object = mote
    st.particle_size = 1.0
    st.size_random = 0.7
    st.use_rotations = False
    em.show_instancer_for_render = False                         # the box itself never renders
    ps.seed = seed
    return em
