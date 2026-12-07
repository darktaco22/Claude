"""THE MEMETRIX III: the Crystal Desert (SCRIPT.md 7, the duel and the sunrise).

    import desert3; info = desert3.build_crystal_desert(glow_at=(f0, f1))

A Moebius desert at sunrise: rolling peach dunes to the horizon (a procedural displaced grid), the Polygonal Mind
crystal-crossroads ruins at the centre (tiled floors half under the sand, arches, columns, stairs, solar patterns), giant
crystal clusters scattered out to 150 m, a dune ridge behind the arena (the crowd comes over its crest). The crystals
get a glassy pink / teal material of their own, whose glow turns green over `glow_at` (frames). The pack's toon
outline shells (Outliner_Mat, inverted hulls) are stripped on import: in Cycles they render as black skins.

Layout: the arena is centred at the origin, the Whale lands at +y, Anon stands at -y; the ridge crest runs along
y = RIDGE_Y at height RIDGE_Z behind Anon; the sun rises low behind the ridge (-y), so the crowd on the crest is a
silhouette from the arena side.
"""
import math
import os
import random

import bmesh
import bpy
from mathutils import Vector, noise

import atmos

PM = os.path.join(os.environ.get('W', os.path.expanduser('~/mx_work')), 'ext3', 'pm', 'crystal-crossroads')
RIDGE_Y, RIDGE_Z = -18.0, 3.0
SUN_DIR = Vector((0.1, -1.0, 0.06)).normalized()     # towards the sun: low (4 deg) behind the ridge
_CACHE = {}


def _strip_outlines(o):
    bad = [i for i, s in enumerate(o.material_slots)
           if s.material and s.material.name.startswith(('Outliner_Mat', 'Shadows_Mat'))]
    if not bad:
        return
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.material_index in bad], context='FACES')
    bm.to_mesh(o.data)
    bm.free()


def _source(name):
    """Import a glb once (outlines stripped, transforms applied: 1 unit = 1 m, z up); later calls reuse the mesh."""
    if name in _CACHE:
        return _CACHE[name]
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=os.path.join(PM, name + '.glb'))
    new = [o for o in bpy.data.objects if o not in before]
    mesh = next(o for o in new if o.type == 'MESH')
    mw = mesh.matrix_world.copy()
    mesh.parent = None
    mesh.data.transform(mw)
    mesh.matrix_world.identity()
    _strip_outlines(mesh)
    for o in new:
        if o is not mesh:
            bpy.data.objects.remove(o)
    for u in list(mesh.users_collection):
        u.objects.unlink(mesh)
    _CACHE[name] = mesh.data
    bpy.data.objects.remove(mesh)
    return _CACHE[name]


def place(name, loc, rot_z=0.0, scale=1.0, c=None, tilt=(0.0, 0.0), label=None):
    o = bpy.data.objects.new(label or name, _source(name))
    (c or bpy.context.scene.collection).objects.link(o)
    o.location = loc
    o.rotation_euler = (tilt[0], tilt[1], rot_z)
    o.scale = (scale,) * 3
    return o


# ------------------------------------------------------------------------------------------------- materials
def sand_mat():
    m = bpy.data.materials.get('desert_sand')
    if m:
        return m
    m = bpy.data.materials.new('desert_sand')
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    b.inputs['Roughness'].default_value = 0.92
    tc = nt.nodes.new('ShaderNodeTexCoord')
    mp = nt.nodes.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (1.0, 3.5, 1.0)          # wind ripples: stretched noise across y
    nt.links.new(tc.outputs['Object'], mp.inputs['Vector'])
    rip = nt.nodes.new('ShaderNodeTexWave')
    rip.inputs['Scale'].default_value = 1.4
    rip.inputs['Distortion'].default_value = 6.0
    rip.inputs['Detail'].default_value = 2.0
    nt.links.new(mp.outputs['Vector'], rip.inputs['Vector'])
    bump = nt.nodes.new('ShaderNodeBump')
    bump.inputs['Strength'].default_value = 0.25
    bump.inputs['Distance'].default_value = 0.02
    nt.links.new(rip.outputs['Fac'], bump.inputs['Height'])
    nt.links.new(bump.outputs['Normal'], b.inputs['Normal'])
    nz = nt.nodes.new('ShaderNodeTexNoise')
    nz.inputs['Scale'].default_value = 0.05
    nt.links.new(tc.outputs['Object'], nz.inputs['Vector'])
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].color = (0.62, 0.36, 0.24, 1)     # peach-ochre (Moebius)
    ramp.color_ramp.elements[1].color = (0.80, 0.55, 0.40, 1)
    nt.links.new(nz.outputs['Fac'], ramp.inputs['Fac'])
    nt.links.new(ramp.outputs['Color'], b.inputs['Base Color'])
    return m


def crystal_mat(name, colour, glow_at=None, glow_green=(0.05, 1.0, 0.2)):
    """Glassy crystal: tinted, a little translucent, an inner glow that goes green over glow_at = (f0, f1)."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*colour, 1.0)
    b.inputs['Roughness'].default_value = 0.12
    b.inputs['Transmission Weight'].default_value = 0.55
    b.inputs['IOR'].default_value = 1.55
    b.inputs['Coat Weight'].default_value = 0.6
    mix = nt.nodes.new('ShaderNodeMixRGB')
    mix.inputs['Color1'].default_value = (*colour, 1.0)
    mix.inputs['Color2'].default_value = (*glow_green, 1.0)
    nt.links.new(mix.outputs['Color'], b.inputs['Emission Color'])
    lw = nt.nodes.new('ShaderNodeLayerWeight')                     # glow strongest on the facets' edges
    lw.inputs['Blend'].default_value = 0.35
    mul = nt.nodes.new('ShaderNodeMath')
    mul.operation = 'MULTIPLY_ADD'
    nt.links.new(lw.outputs['Facing'], mul.inputs[0])
    mul.inputs[1].default_value = 1.0
    mul.inputs[2].default_value = 0.3
    k = nt.nodes.new('ShaderNodeValue')
    k.name = 'glow'
    k2 = nt.nodes.new('ShaderNodeMath')
    k2.operation = 'MULTIPLY'
    nt.links.new(mul.outputs[0], k2.inputs[0])
    nt.links.new(k.outputs[0], k2.inputs[1])
    nt.links.new(k2.outputs[0], b.inputs['Emission Strength'])
    keys = [(1, 0.0, 0.25)]
    if glow_at:
        keys += [(glow_at[0], 0.0, 0.25), (glow_at[1], 1.0, 0.9)]
    for f, g, e in keys:
        mix.inputs['Fac'].default_value = g
        mix.inputs['Fac'].keyframe_insert('default_value', frame=f)
        k.outputs[0].default_value = e
        k.outputs[0].keyframe_insert('default_value', frame=f)
    return m


def _set_mat(o, m):
    o.data = o.data.copy()
    o.data.materials.clear()
    o.data.materials.append(m)


# ---------------------------------------------------------------------------------------------------- ground
def dunes(c, size=700.0, n=260, seed=7):
    """The desert floor: a displaced grid. Flat (z ~ 0) inside the arena (r < 16 m), the ridge behind it (y =
    RIDGE_Y, crest RIDGE_Z), rolling dunes beyond, a little lower towards the horizon."""
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=n, y_segments=n, size=size / 2)
    off = Vector((seed * 13.1, seed * 7.7, 0))
    for v in bm.verts:
        x, y = v.co.x, v.co.y
        r = math.hypot(x, y * 0.8)
        flat = min(1.0, max(0.0, (r - 16.0) / 22.0))
        flat = flat * flat * (3 - 2 * flat)
        d = noise.noise(Vector((x / 55.0, y / 38.0, 0)) + off) * 6.0 + noise.noise(Vector((x / 14.0, y / 11.0, 1)) + off) * 1.2
        d = max(-1.0, d + 2.0) * (1.0 - min(1.0, r / 340.0) * 0.6)
        ridge = RIDGE_Z * math.exp(-((y - RIDGE_Y) / 4.0) ** 2)        # the arena side: steep, flat ground by y -9
        ridge *= 1.0 + 0.12 * noise.noise(Vector((x / 9.0, 0.5, 3)))
        z = max(ridge, d * flat) + noise.noise(Vector((x / 3.0, y / 3.0, 2))) * 0.04
        if y < RIDGE_Y:                                            # behind the crest: the back slope, then dunes
            z = max(z, RIDGE_Z * math.exp(-((y - RIDGE_Y) / 10.0) ** 2))
        v.co.z = z
    me = bpy.data.meshes.new('desert_dunes')
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    o = bpy.data.objects.new('desert_dunes', me)
    c.objects.link(o)
    me.materials.append(sand_mat())
    return o


def ground_z(dune_ob, x, y):
    """Height of the dunes at (x, y) (a ray cast from above)."""
    hit, loc, *_ = dune_ob.ray_cast(Vector((x, y, 200.0)), Vector((0, 0, -1)))
    return loc.z if hit else 0.0


# ------------------------------------------------------------------------------------------------------ build
def build_crystal_desert(seed=31, glow_at=None, c=None):
    rng = random.Random(seed)
    sc = bpy.context.scene
    c = c or bpy.data.collections.new('crystal_desert')
    if c.name not in sc.collection.children:
        sc.collection.children.link(c)
    ground = dunes(c, seed=seed % 11)
    pink = crystal_mat('crystal_pink', (0.95, 0.42, 0.62), glow_at)
    teal = crystal_mat('crystal_teal', (0.25, 0.85, 0.82), glow_at)
    crystals = []
    # the arena: tiled floors half sunk in the sand, a ruined colonnade, arches, stairs
    place('Floor_Tiles_Large', (0.0, 0.0, -0.1), rot_z=0.3, c=c)
    place('Floor_Tiles_Medium', (14.0, 15.0, -0.12), rot_z=1.1, c=c)
    place('Floor_Tiles_Medium', (-16.0, 10.0, -0.12), rot_z=-0.4, c=c)
    place('Pattern_Solar', (0.0, 1.5, 0.02), rot_z=0.0, scale=1.0, c=c)
    for k in range(7):                                             # the colonnade along the arena's east side
        a = -0.9 + k * 0.3
        p = (15.0 * math.sin(a) + 4, 15.0 * math.cos(a) * 0.9, 0.0)
        name = 'Column_Regular' if k % 3 != 1 else 'Column_SmallBroken_01'
        place(name, p, rot_z=rng.uniform(0, 6.28), scale=1.6, c=c, tilt=(rng.uniform(-0.04, 0.04), 0.0))
    for p, r, s in (((-11.0, 14.0, 0.0), 0.5, 2.2), ((14.0, -11.0, 0.0), -0.3, 1.8), ((-30.0, 40.0, 0.0), 1.2, 3.5)):
        place('Arc', p, rot_z=r, scale=s, c=c)
    place('Platform_Stairs_01', (-14.0, -4.0, -0.3), rot_z=1.7, scale=1.3, c=c)
    place('Platform_03', (20.0, 2.0, -0.4), rot_z=0.2, scale=1.4, c=c)
    place('Platform_Stairs_02', (24.0, 30.0, -0.4), rot_z=2.4, scale=2.0, c=c)
    # the crystals: two giant clusters framing the Whale's landing, then out to the horizon
    big = [((-9.0, 24.0), 1.6, pink), ((12.0, 28.0), 2.0, teal), ((-28.0, 6.0), 1.3, teal), ((30.0, -6.0), 1.5, pink),
           ((-48.0, 60.0), 3.2, pink), ((55.0, 70.0), 3.6, teal), ((-90.0, 20.0), 3.0, teal), ((95.0, 15.0), 2.8, pink),
           ((0.0, 120.0), 5.0, pink), ((-140.0, 110.0), 5.5, teal), ((150.0, 120.0), 4.5, pink)]
    for k, ((x, y), s, m) in enumerate(big):
        o = place('Crystal_Cluster' if k % 2 else 'Crystal_ClusterSurrounded', (x, y, ground_z(ground, x, y) - 0.4 * s),
                  rot_z=rng.uniform(0, 6.28), scale=s, c=c, tilt=(rng.uniform(-0.1, 0.1), rng.uniform(-0.1, 0.1)))
        _set_mat(o, m)
        crystals.append(o)
    for k in range(90):                                            # small ones: clumps around the arena and out
        a = rng.uniform(0, 6.28)
        r = rng.choice((rng.uniform(11, 26), rng.uniform(26, 120)))
        x, y = r * math.sin(a), r * math.cos(a)
        if abs(y - RIDGE_Y) < 6 and abs(x) < 25:                   # keep the crest clear for the crowd
            continue
        nm = 'Crystal_Small_0%d' % rng.randint(1, 4)
        o = place(nm, (x, y, ground_z(ground, x, y) - 0.2), rot_z=rng.uniform(0, 6.28),
                  scale=rng.uniform(0.8, 2.2) * (1 + r / 80.0), c=c, tilt=(rng.uniform(-0.3, 0.3), rng.uniform(-0.3, 0.3)))
        _set_mat(o, pink if rng.random() < 0.55 else teal)
        crystals.append(o)
    for k in range(14):                                            # sand drifts against the ruins
        a = rng.uniform(0, 6.28)
        r = rng.uniform(12, 30)
        if r * math.cos(a) < 0 and abs(r * math.sin(a)) < 12:          # keep the final wide's foreground clear
            continue
        place('Dune_Sand', (r * math.sin(a), r * math.cos(a), -0.15), rot_z=rng.uniform(0, 6.28),
              scale=rng.uniform(1.5, 3.0), c=c)
    # sky and sun: sunrise behind the ridge
    world = sc.world or bpy.data.worlds.new('World')
    sc.world = world
    atmos.day_sky(world, hdri='qwantani_dusk_2_puresky', strength=0.35, rotation=math.atan2(SUN_DIR.x, -SUN_DIR.y))
    sun_d = bpy.data.lights.new('desert_sun', 'SUN')
    sun_d.energy, sun_d.color, sun_d.angle = 7.0, (1.0, 0.62, 0.36), math.radians(0.8)
    sun = bpy.data.objects.new('desert_sun', sun_d)
    c.objects.link(sun)
    sun.rotation_euler = (-SUN_DIR).to_track_quat('-Z', 'Y').to_euler()
    bpy.ops.mesh.primitive_uv_sphere_add(radius=14.0, location=tuple(SUN_DIR * 600.0))   # the sun itself, rising
    disc = bpy.context.object
    disc.name = 'sun_disc'
    for u in list(disc.users_collection):
        u.objects.unlink(disc)
    c.objects.link(disc)
    sm = bpy.data.materials.new('sun_disc')
    sm.use_nodes = True
    sn = sm.node_tree
    sn.nodes.remove(sn.nodes['Principled BSDF'])
    em = sn.nodes.new('ShaderNodeEmission')
    em.inputs['Color'].default_value = (1.0, 0.72, 0.4, 1.0)
    em.inputs['Strength'].default_value = 40.0
    sn.links.new(em.outputs[0], sn.nodes['Material Output'].inputs['Surface'])
    disc.data.materials.append(sm)
    disc.visible_shadow = False
    for x, s_, m in ((-9.5, 1.1, teal), (10.0, 1.3, pink), (-17.0, 1.6, pink), (18.5, 1.4, teal)):   # flanking the crest
        y = RIDGE_Y - 3.5
        o = place('Crystal_Cluster', (x, y, ground_z(ground, x, y) - 0.5), rot_z=rng.uniform(0, 6.28), scale=s_, c=c,
                  tilt=(rng.uniform(-0.08, 0.08), rng.uniform(-0.08, 0.08)))
        _set_mat(o, m)
        crystals.append(o)
    fog = atmos.height_fog((0, 0, 20), (900, 900, 60), 0.0, density=0.0012, falloff=25.0, ground=3.0,
                           colour=(1.0, 0.8, 0.66), drift=(1.5, 0.0, 0.0), patch=0.25, coll=c, name='desert_haze')
    return dict(coll=c, ground=ground, crystals=crystals, sun=sun, disc=disc, fog=fog, pink=pink, teal=teal)


def dissolve(m, t0, dur, edge_col, strength=30.0, scale=3.5, reverse=False, spread=0.0):
    """Burn a material away from t0 over dur s (a noise threshold eats it; the burning edge glows edge_col), or with
    reverse=True, build it up out of nothing the same way (materialise). Object Info random staggers objects by up
    to `spread` s."""
    nt = m.node_tree
    out = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL' and n.is_active_output)
    surf = out.inputs['Surface'].links[0].from_socket

    def math_(op, a=None, b=None, clamp=False):
        n = nt.nodes.new('ShaderNodeMath')
        n.operation = op
        n.use_clamp = clamp
        for i, v in ((0, a), (1, b)):
            if isinstance(v, (int, float)):
                n.inputs[i].default_value = v
            elif v is not None:
                nt.links.new(v, n.inputs[i])
        return n
    tv = atmos._frame_value(nt)
    oi = nt.nodes.new('ShaderNodeObjectInfo')
    td = math_('MULTIPLY_ADD', oi.outputs['Random'], spread)
    td.inputs[2].default_value = t0
    k = math_('DIVIDE', math_('SUBTRACT', tv.outputs[0], td.outputs[0]).outputs[0], dur, clamp=True)
    kk = math_('MULTIPLY_ADD', k.outputs[0], -1.0) if reverse else k
    if reverse:
        kk.inputs[2].default_value = 1.0
    tc = nt.nodes.new('ShaderNodeTexCoord')
    nz = nt.nodes.new('ShaderNodeTexNoise')
    nz.inputs['Scale'].default_value = scale
    nz.inputs['Detail'].default_value = 4.0
    nt.links.new(tc.outputs['Object'], nz.inputs['Vector'])
    thr = math_('MULTIPLY_ADD', kk.outputs[0], 1.25)
    thr.inputs[2].default_value = -0.12
    vis = math_('GREATER_THAN', nz.outputs['Fac'], thr.outputs[0])
    ad = math_('ABSOLUTE', math_('SUBTRACT', nz.outputs['Fac'], thr.outputs[0]).outputs[0])
    edge = nt.nodes.new('ShaderNodeMapRange')
    edge.inputs['From Max'].default_value = 0.07
    edge.inputs['To Min'].default_value = 1.0
    edge.inputs['To Max'].default_value = 0.0
    nt.links.new(ad.outputs[0], edge.inputs['Value'])
    live = math_('MULTIPLY', math_('GREATER_THAN', k.outputs[0], 0.001).outputs[0],
                 math_('LESS_THAN', k.outputs[0], 0.999).outputs[0])
    es = math_('MULTIPLY', math_('MULTIPLY', edge.outputs['Result'], live.outputs[0]).outputs[0], strength)
    em = nt.nodes.new('ShaderNodeEmission')
    em.inputs['Color'].default_value = edge_col
    nt.links.new(es.outputs[0], em.inputs['Strength'])
    add = nt.nodes.new('ShaderNodeAddShader')
    nt.links.new(surf, add.inputs[0])
    nt.links.new(em.outputs[0], add.inputs[1])
    tr = nt.nodes.new('ShaderNodeBsdfTransparent')
    mix = nt.nodes.new('ShaderNodeMixShader')
    nt.links.new(vis.outputs[0], mix.inputs['Fac'])
    nt.links.new(tr.outputs[0], mix.inputs[1])
    nt.links.new(add.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs['Surface'])
    return m
