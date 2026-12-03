"""THE MEMETRIX III: the Sky Docks and the airship (SCRIPT.md 5, the dogfight).

    import docks3; ship = docks3.build_airship(); world = docks3.build_sky_docks()

The aero-system pack's airship is a balloon with a glass capsule (no deck for a gun crew), so the ship is built here:
a sky-pirate airship with a planked deck (the cast fights and rides on it), bulwark railings, a ship's wheel at the
stern, a twin-barrel deck gun at the bow, two engine nacelles with props and exhaust, and a long fabric envelope
above on rigging struts. Everything hangs off one root empty (fly it, roll it: the crew parented to it rides along).

The world: floating islands (procedural rock undersides, grass tops, the pack's trees), the docks (the pack's
hexagon platforms, station tower and glowing pink/yellow rings), a golden-hour sky, a sea of cloud far below and
cumulus banks between the islands.
"""
import math
import os
import random

import bmesh
import bpy
from mathutils import Euler, Matrix, Vector, noise

import atmos
import sets3

PM = os.path.join(os.environ.get('W', os.path.expanduser('~/mx_work')), 'ext3', 'pm', 'aero-system')
L, BEAM, DEPTH = 16.0, 5.2, 2.4                # hull length (y), beam (x), depth below the deck
DECK_Z = 0.0                                    # the deck is the ship root's z = 0 (the cast stands on it)
GUN_AT = Vector((0.0, 5.3, 0.0))
WHEEL_AT = Vector((0.0, -5.6, 0.0))


def pm(name, loc=(0, 0, 0), rot_z=0.0, scale=1.0, c=None):
    """Import an aero-system glb under one empty."""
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
    return root, [o for o in new if o.type == 'MESH']


def _obj(name, me, m, c, parent=None, smooth=True):
    for p in me.polygons:
        p.use_smooth = smooth
    ob = bpy.data.objects.new(name, me)
    if m is not None:
        ob.data.materials.append(m)
    c.objects.link(ob)
    if parent is not None:
        ob.parent = parent
    return ob


def _tube(name, pts, r, m, c, parent=None, sides=8):
    """A tube through points (rails, rigging)."""
    cu = bpy.data.curves.new(name, 'CURVE')
    cu.dimensions = '3D'
    cu.bevel_depth = r
    cu.bevel_resolution = 2
    sp = cu.splines.new('POLY')
    sp.points.add(len(pts) - 1)
    for i, p in enumerate(pts):
        sp.points[i].co = (*p, 1)
    ob = bpy.data.objects.new(name, cu)
    ob.data.materials.append(m)
    c.objects.link(ob)
    if parent is not None:
        ob.parent = parent
    return ob


# ----------------------------------------------------------------------------------------------- materials
def wood_deck():
    m = bpy.data.materials.get('ship_deck')
    if m:
        return m
    m = bpy.data.materials.new('ship_deck')
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    tc = nt.nodes.new('ShaderNodeTexCoord')
    mp = nt.nodes.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (1.0, 0.12, 1.0)               # planks run along the ship (y)
    nt.links.new(tc.outputs['Object'], mp.inputs['Vector'])
    br = nt.nodes.new('ShaderNodeTexBrick')                            # planks: long bricks, dark seams
    br.inputs['Scale'].default_value = 3.2
    br.inputs['Mortar Size'].default_value = 0.012
    br.inputs['Color1'].default_value = (0.36, 0.22, 0.12, 1)
    br.inputs['Color2'].default_value = (0.27, 0.16, 0.09, 1)
    br.inputs['Mortar'].default_value = (0.05, 0.03, 0.02, 1)
    br.offset = 0.37
    nt.links.new(mp.outputs['Vector'], br.inputs['Vector'])
    gr = nt.nodes.new('ShaderNodeTexWave')                             # grain
    gr.inputs['Scale'].default_value = 9.0
    gr.inputs['Distortion'].default_value = 6.0
    nt.links.new(mp.outputs['Vector'], gr.inputs['Vector'])
    mix = nt.nodes.new('ShaderNodeMix')
    mix.data_type = 'RGBA'
    mix.blend_type = 'MULTIPLY'
    mix.inputs['Factor'].default_value = 0.35
    nt.links.new(br.outputs['Color'], mix.inputs['A'])
    nt.links.new(gr.outputs['Color'], mix.inputs['B'])
    nt.links.new(mix.outputs['Result'], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = 0.7
    bump = nt.nodes.new('ShaderNodeBump')
    bump.inputs['Strength'].default_value = 0.3
    nt.links.new(br.outputs['Fac'], bump.inputs['Height'])
    nt.links.new(bump.outputs['Normal'], b.inputs['Normal'])
    return m


def envelope_mat():
    m = bpy.data.materials.get('ship_envelope')
    if m:
        return m
    m = bpy.data.materials.new('ship_envelope')
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    tc = nt.nodes.new('ShaderNodeTexCoord')
    wv = nt.nodes.new('ShaderNodeTexWave')                             # gore seams around the envelope
    wv.wave_type = 'RINGS'
    wv.rings_direction = 'Y'
    wv.inputs['Scale'].default_value = 1.6
    wv.wave_profile = 'SAW'
    nt.links.new(tc.outputs['Object'], wv.inputs['Vector'])
    st = nt.nodes.new('ShaderNodeMapRange')
    st.inputs['From Min'].default_value = 0.0
    st.inputs['From Max'].default_value = 0.06
    st.inputs['To Min'].default_value = 0.0
    st.inputs['To Max'].default_value = 1.0
    nt.links.new(wv.outputs['Fac'], st.inputs['Value'])
    sep = nt.nodes.new('ShaderNodeSeparateXYZ')                        # a red band along the belly
    nt.links.new(tc.outputs['Object'], sep.inputs['Vector'])
    band = nt.nodes.new('ShaderNodeMapRange')
    band.inputs['From Min'].default_value = -2.9
    band.inputs['From Max'].default_value = -2.6
    nt.links.new(sep.outputs['Z'], band.inputs['Value'])
    c1 = nt.nodes.new('ShaderNodeMix')
    c1.data_type = 'RGBA'
    c1.inputs['A'].default_value = (0.55, 0.08, 0.05, 1)
    c1.inputs['B'].default_value = (0.82, 0.74, 0.6, 1)                # canvas
    nt.links.new(band.outputs['Result'], c1.inputs['Factor'])
    c2 = nt.nodes.new('ShaderNodeMix')
    c2.data_type = 'RGBA'
    c2.inputs['A'].default_value = (0.25, 0.2, 0.15, 1)                # seam
    nt.links.new(st.outputs['Result'], c2.inputs['Factor'])
    nt.links.new(c1.outputs['Result'], c2.inputs['B'])
    nt.links.new(c2.outputs['Result'], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = 0.55
    b.inputs['Sheen Weight'].default_value = 0.4
    return m


# ---------------------------------------------------------------------------------------------- the ship
def _hull_mesh(name):
    """A planked hull lofted along y: U sections, a raked pointed bow, a rounded transom; the deck edge at z 0."""
    rows, cols = 28, 18
    verts, faces = [], []
    for i in range(rows + 1):
        u = i / rows                                             # 0 stern .. 1 bow
        y = -L / 2 + u * L
        w = BEAM / 2 * (math.sin(math.pi * min(1.0, 0.18 + u * 0.95)) ** 0.55 if u > 0.5 else
                        (0.78 + 0.22 * math.sin(math.pi * u)))
        if u > 0.5:
            w = BEAM / 2 * max(0.02, 1 - ((u - 0.5) / 0.5) ** 2.2)
        d = DEPTH * (0.7 + 0.3 * math.sin(math.pi * min(1.0, u * 1.1)))
        if u > 0.85:
            d *= max(0.15, 1 - (u - 0.85) / 0.15 * 0.85)
        sheer = 0.35 * ((u - 0.45) * 2) ** 2                       # the deck edge rises at bow and stern
        for j in range(cols + 1):
            a = math.pi * j / cols                               # 0 = starboard edge .. pi = port edge
            x = w * math.cos(a)
            z = sheer - d * math.sin(a) ** 0.8
            verts.append((x, y, z))
    for i in range(rows):
        for j in range(cols):
            a = i * (cols + 1) + j
            faces.append((a, a + 1, a + cols + 2, a + cols + 1))
    # transom (stern plate) and the deck are separate objects
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.update()
    return me, rows, cols


def build_airship(name='airship', c=None, engines_on=1):
    """The airship. Returns dict(root, gun, gun_pivot, barrels, wheel, props, exhaust, deck_outline, ...)."""
    c = c or sets3.coll('SET_airship')
    root = bpy.data.objects.new(name, None)
    c.objects.link(root)
    hull_m = sets3.mat('ship_hull', (0.18, 0.1, 0.06), rough=0.55, noise=0.4, noise_scale=3.0)
    trim = sets3.mat('ship_brass', (0.85, 0.6, 0.25), rough=0.3, metal=1.0)
    iron = sets3.mat('ship_iron', (0.08, 0.08, 0.09), rough=0.45, metal=0.9, noise=0.3)
    red = sets3.mat('ship_red', (0.55, 0.06, 0.04), rough=0.5)
    me, rows, cols = _hull_mesh(name + '_hull')
    hull = _obj(name + '_hull', me, hull_m, c, root)
    sol = hull.modifiers.new('thick', 'SOLIDIFY')
    sol.thickness = 0.08
    hull.modifiers.new('sub', 'SUBSURF').levels = 1
    # the deck: the hull's edge outline, filled, a hair above the edge
    edge = [Vector(me.vertices[i * (cols + 1)].co) for i in range(rows + 1)] + \
           [Vector(me.vertices[i * (cols + 1) + cols].co) for i in range(rows, -1, -1)]
    bm = bmesh.new()
    vs = [bm.verts.new((p.x * 0.985, p.y, p.z + 0.02)) for p in edge]
    bm.faces.new(vs)
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    dme = bpy.data.meshes.new(name + '_deck')
    bm.to_mesh(dme)
    bm.free()
    deck = _obj(name + '_deck', dme, wood_deck(), c, root, smooth=False)
    deck.modifiers.new('thick', 'SOLIDIFY').thickness = 0.1
    # bulwark rails: posts and two rails along both edges, a brass cap rail
    for side in (0, 1):
        pts = [Vector(me.vertices[i * (cols + 1) + (0 if side == 0 else cols)].co) for i in range(1, rows)]
        for h, r, m in ((0.5, 0.035, iron), (1.0, 0.05, trim)):
            _tube(name + '_rail', [(p.x * 0.97, p.y, p.z + h) for p in pts], r, m, c, root)
        for p in pts[::2]:
            _tube(name + '_post', [(p.x * 0.97, p.y, p.z), (p.x * 0.97, p.y, p.z + 1.0)], 0.035, iron, c, root)
    sterns = [Vector(me.vertices[j].co) for j in range(cols + 1)]
    _tube(name + '_stern_rail', [(p.x * 0.97, p.y + 0.05, p.z + 1.0) for p in sterns[::2]] +
          [(sterns[-1].x * 0.97, sterns[-1].y + 0.05, sterns[-1].z + 1.0)], 0.05, trim, c, root)
    # the transom
    bm = bmesh.new()
    vs = [bm.verts.new((p.x, p.y, p.z)) for p in sterns]
    bm.faces.new(vs)
    tme = bpy.data.meshes.new(name + '_transom')
    bm.to_mesh(tme)
    bm.free()
    _obj(name + '_transom', tme, hull_m, c, root, smooth=False)
    # a red stripe along the hull below the rail
    for side in (0, 1):
        j = 2 if side == 0 else cols - 2
        pts = [Vector(me.vertices[i * (cols + 1) + j].co) for i in range(1, rows)]
        _tube(name + '_stripe', [(p.x * 1.02, p.y, p.z) for p in pts], 0.07, red, c, root)
    # the wheel: a pedestal and a spoked wheel facing the bow
    sets3.box(name + '_binnacle', (0.5, 0.4, 1.0), (WHEEL_AT.x, WHEEL_AT.y + 0.32, 0.5), iron, c)   # forward of the wheel: the helmsman stands aft.parent = root
    wheel = bpy.data.objects.new(name + '_wheel', None)
    c.objects.link(wheel)
    wheel.parent = root
    wheel.location = (WHEEL_AT.x, WHEEL_AT.y, 1.15)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.48, minor_radius=0.035, major_segments=32, minor_segments=8,
                                     rotation=(math.pi / 2, 0, 0))
    tor = bpy.context.object
    for u in list(tor.users_collection):
        u.objects.unlink(tor)
    c.objects.link(tor)
    tor.data.materials.append(sets3.mat('ship_wood_dark', (0.2, 0.11, 0.05), rough=0.5))
    tor.parent = wheel
    tor.location = (0, 0, 0)
    for k in range(8):
        a = k * math.pi / 4
        _tube(name + '_spoke', [(0, 0, 0), (0.66 * math.cos(a), 0, 0.66 * math.sin(a))], 0.025, trim, c, wheel)
    # the deck gun: a ring base, a turret that yaws, twin barrels that pitch; muzzles glow green when firing
    sets3.cyl(name + '_gun_ring', 0.75, 0.25, (GUN_AT.x, GUN_AT.y, 0.125), iron, c).parent = root
    gun = bpy.data.objects.new(name + '_gun_yaw', None)
    c.objects.link(gun)
    gun.parent = root
    gun.location = (GUN_AT.x, GUN_AT.y, 0.25)
    tur = sets3.box(name + '_gun_turret', (0.9, 1.0, 0.7), (0, 0, 0.35), iron, c, bevel=0.06)
    tur.parent = gun
    sets3.box(name + '_gun_shield', (1.3, 0.08, 0.8), (0, 0.55, 0.75), iron, c, bevel=0.03).parent = gun
    piv = bpy.data.objects.new(name + '_gun_pitch', None)
    c.objects.link(piv)
    piv.parent = gun
    piv.location = (0, 0.2, 0.75)
    green = sets3.mat('laser_green', (0.2, 1.0, 0.3), emit=(0.25, 1.0, 0.35), strength=0.0)
    barrels, muzzles = [], []
    for dx in (-0.22, 0.22):
        b = sets3.cyl(name + '_barrel', 0.07, 1.8, (dx, 0.9, 0.0), iron, c, rot=(math.pi / 2, 0, 0), verts=12)
        b.parent = piv
        mz = sets3.cyl(name + '_muzzle', 0.09, 0.12, (dx, 1.82, 0.0), green, c, rot=(math.pi / 2, 0, 0), verts=12)
        mz.parent = piv
        barrels.append(b)
        muzzles.append(mz)
    # handles for the gunner (Mensa stands behind the turret)
    for dx in (-0.35, 0.35):
        _tube(name + '_grip', [(dx, -0.5, 0.75), (dx, -0.75, 0.75)], 0.03, trim, c, gun)
    # the envelope: a long ellipsoid on rigging struts, fins at the tail
    env_z = 7.2
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=1.0)
    env = bpy.context.object
    for u in list(env.users_collection):
        u.objects.unlink(env)
    c.objects.link(env)
    env.name = name + '_envelope'
    env.scale = (3.6, 11.5, 3.6)
    env.location = (0, -0.5, env_z)
    env.parent = root
    for p in env.data.polygons:
        p.use_smooth = True
    env.data.materials.append(envelope_mat())
    for sx in (-1, 1):
        for y in (-5.0, -1.5, 2.0, 5.0):
            _tube(name + '_strut', [(sx * 2.3, y, 0.95), (sx * 2.0, y * 0.95, env_z - 3.2)], 0.035, iron, c, root)
    for a in (0, math.pi / 2, math.pi, 3 * math.pi / 2):
        fin = sets3.box(name + '_fin', (0.12, 3.2, 2.6), (0, 0, 0), red, c, bevel=0.05)
        fin.parent = root
        fin.location = (math.sin(a) * 3.0, -10.2, env_z + math.cos(a) * 3.0)
        fin.rotation_euler = (0, -a, 0)
    # engines: nacelles off the hull sides, props spinning, exhaust glow (lit by engines_on frame)
    eng = sets3.mat('ship_engine', (0.35, 0.33, 0.3), rough=0.35, metal=0.9)
    glow = sets3.mat('ship_exhaust', (1.0, 0.5, 0.15), emit=(1.0, 0.45, 0.12), strength=0.0)
    props, exhaust = [], []
    for sx in (-1, 1):
        x = sx * (BEAM / 2 + 1.1)
        sets3.cyl(name + '_nacelle', 0.5, 2.6, (x, -3.2, 0.9), eng, c, rot=(math.pi / 2, 0, 0), verts=20).parent = root
        _tube(name + '_pylon', [(sx * BEAM / 2 * 0.9, -3.2, 0.3), (x, -3.2, 0.9)], 0.09, iron, c, root)
        hub = bpy.data.objects.new(name + '_prop', None)
        c.objects.link(hub)
        hub.parent = root
        hub.location = (x, -4.6, 0.9)
        for k in range(3):
            bl = sets3.box(name + '_blade', (0.16, 0.04, 1.0), (0, 0, 0.5), iron, c, bevel=0.02)
            bl.parent = hub
            bl.matrix_parent_inverse = Matrix.Identity(4)
            bl.location = (0.5 * math.sin(k * 2.094), 0, 0.5 * math.cos(k * 2.094))
            bl.rotation_euler = (0, k * 2.094, 0)
        props.append(hub)
        ex = sets3.cyl(name + '_exhaust', 0.32, 0.1, (x, -4.55, 0.9), glow, c, rot=(math.pi / 2, 0, 0), verts=20)
        ex.parent = root
        exhaust.append(ex)
    for o in list(c.objects):
        if o.parent is None and o is not root and o.name.startswith(name):
            o.parent = root
    return dict(root=root, gun=gun, gun_pitch=piv, barrels=barrels, muzzles=muzzles, green=green, wheel=wheel,
                props=props, exhaust=exhaust, glow=glow, envelope=env, hull=hull, deck=deck, c=c)


def engines(ship, f_on, f0=1, f1=900, rpm=900.0):
    """Exhaust glow off until f_on, then a flare and a steady burn; props idle slowly, then spin up."""
    g = ship['glow'].node_tree.nodes['Principled BSDF']
    for f, v in ((f0, 0.0), (f_on, 0.0), (f_on + 4, 60.0), (f_on + 14, 25.0)):
        g.inputs['Emission Strength'].default_value = v
        g.inputs['Emission Strength'].keyframe_insert('default_value', frame=f)
    for hub in ship['props']:
        hub.rotation_mode = 'XYZ'
        ang = 0.0
        prev = f0
        for f in range(f0, f1 + 1, 2):
            spd = (0.08 if f < f_on else min(1.0, 0.08 + (f - f_on) / 30.0)) * rpm / 60.0 * 2 * math.pi / 30.0
            ang += spd * (f - prev)
            prev = f
            hub.rotation_euler.y = ang
            hub.keyframe_insert('rotation_euler', index=1, frame=f)


# --------------------------------------------------------------------------------------------- the world
def rock_mat():
    m = bpy.data.materials.get('island_rock')
    if m:
        return m
    m = bpy.data.materials.new('island_rock')
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    geo = nt.nodes.new('ShaderNodeNewGeometry')
    sep = nt.nodes.new('ShaderNodeSeparateXYZ')
    nt.links.new(geo.outputs['Normal'], sep.inputs['Vector'])
    up = nt.nodes.new('ShaderNodeMapRange')                            # grass where the surface faces up
    up.inputs['From Min'].default_value = 0.55
    up.inputs['From Max'].default_value = 0.75
    nt.links.new(sep.outputs['Z'], up.inputs['Value'])
    tc = nt.nodes.new('ShaderNodeTexCoord')
    nz = nt.nodes.new('ShaderNodeTexNoise')
    nz.inputs['Scale'].default_value = 0.6
    nz.inputs['Detail'].default_value = 10.0
    nt.links.new(tc.outputs['Object'], nz.inputs['Vector'])
    strata = nt.nodes.new('ShaderNodeTexWave')                         # layered rock
    strata.wave_type = 'BANDS'
    strata.bands_direction = 'Z'
    strata.inputs['Scale'].default_value = 0.35
    strata.inputs['Distortion'].default_value = 8.0
    nt.links.new(tc.outputs['Object'], strata.inputs['Vector'])
    rr = nt.nodes.new('ShaderNodeValToRGB')
    rr.color_ramp.elements[0].color = (0.16, 0.11, 0.08, 1)
    rr.color_ramp.elements[1].color = (0.48, 0.36, 0.26, 1)
    nt.links.new(strata.outputs['Fac'], rr.inputs['Fac'])
    gr = nt.nodes.new('ShaderNodeValToRGB')
    gr.color_ramp.elements[0].color = (0.08, 0.2, 0.04, 1)
    gr.color_ramp.elements[1].color = (0.28, 0.45, 0.1, 1)
    nt.links.new(nz.outputs['Fac'], gr.inputs['Fac'])
    mx = nt.nodes.new('ShaderNodeMix')
    mx.data_type = 'RGBA'
    nt.links.new(up.outputs['Result'], mx.inputs['Factor'])
    nt.links.new(rr.outputs['Color'], mx.inputs['A'])
    nt.links.new(gr.outputs['Color'], mx.inputs['B'])
    nt.links.new(mx.outputs['Result'], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = 0.9
    bump = nt.nodes.new('ShaderNodeBump')
    bump.inputs['Strength'].default_value = 0.5
    nt.links.new(nz.outputs['Fac'], bump.inputs['Height'])
    nt.links.new(bump.outputs['Normal'], b.inputs['Normal'])
    return m


def island(name, at, r, depth, c, seed=0, rough=0.35):
    """A floating island: a grassy top of radius r (gently domed) over a jagged rock underside tapering `depth` m
    down to a point, noise-displaced so no two are alike."""
    rng = random.Random(seed)
    rings, segs = 14, 48
    bm = bmesh.new()
    off = Vector((rng.uniform(-50, 50), rng.uniform(-50, 50), rng.uniform(-50, 50)))
    grid = []
    for i in range(rings + 1):                                   # top: centre to rim
        rr = r * i / rings
        row = []
        for j in range(segs if i else 1):
            a = 2 * math.pi * j / segs
            p = Vector((rr * math.cos(a), rr * math.sin(a), 0))
            h = 0.06 * r * (1 - (rr / r) ** 2) + 0.8 * noise.noise(p * 0.08 + off)
            row.append(bm.verts.new((p.x, p.y, h)))
        grid.append(row)
    for i in range(1, rings + 1):                                # underside: rim down to the tip
        u = i / rings
        rad = r * (1 - u) ** 0.65 * (1.03 if i == 1 else 1.0)
        z = -depth * u ** 1.15
        row = []
        for j in range(segs):
            a = 2 * math.pi * j / segs
            p = Vector((math.cos(a), math.sin(a), 0))
            k = 1 + rough * noise.noise(p * 2.0 + Vector((0, 0, u * 3)) + off) + 0.15 * noise.noise(p * 7 + off)
            row.append(bm.verts.new((p.x * rad * k, p.y * rad * k, z + 1.5 * noise.noise(p * 3 + off))))
        grid.append(row)
    tip = bm.verts.new((0, 0, -depth * 1.08))
    for j in range(segs):                                        # centre fan
        bm.faces.new((grid[0][0], grid[1][j], grid[1][(j + 1) % segs]))
    for i in range(1, len(grid) - 1):
        for j in range(segs):
            a, b_ = grid[i][j], grid[i][(j + 1) % segs]
            c_, d = grid[i + 1][(j + 1) % segs], grid[i + 1][j]
            if i == rings:                                       # rim: top ring -> first underside ring
                bm.faces.new((a, d, c_, b_))
            else:
                bm.faces.new((a, d, c_, b_) if i > rings else (a, b_, c_, d))
    for j in range(segs):
        bm.faces.new((grid[-1][j], tip, grid[-1][(j + 1) % segs]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = _obj(name, me, rock_mat(), c)
    ob.location = at
    return ob


def build_sky_docks(seed=21, course=600.0, f0=1, f1=900):
    """The world for the dogfight: the docks at the origin (the airship moored at y = 0, flying +y), islands along
    the course to y = course, sky, cloud sea, cumulus. Returns dict(c, islands, rings, dock)."""
    rng = random.Random(seed)
    c = sets3.coll('SET_sky_docks')
    # the docks: a big island under the moored ship's port side, hexagon platforms, the station, the rings
    isl = [island('dock_island', (-36, 2, -9), 24, 40, c, seed=1)]          # port side, clear of the moored hull
    hx, _ = pm('Aero_Ground_Hexagons_02_Art', (-19.0, 0.0, -0.6), 0.0, 1.0, c)   # pads clear of the hull (beam 5.2)
    hx2, _ = pm('Aero_Ground_Hexagons_01_Art', (-19.0, 16.0, -0.6), 0.3, 1.0, c)
    st, _ = pm('Aero_Station_01_Art', (-38.0, 6.0, -5.0), 0.4, 1.4, c)
    rings = []
    # rings stood up with their axis along y. The pink one straddles the lane: the ship flies through it
    for k, (nm, at, s) in enumerate((('Aero_Station_PinkRing_Art', (0, 60, 6), 3.6),   # the hole fits the ship
                                     ('Aero_Station_YellowRing_Art', (38, 120, 22), 2.4),
                                     ('Aero_Station_Ring_Art', (-36, 215, 6), 2.6))):
        r, ms = pm(nm, at, 0.0, s, c)
        r.rotation_euler.x = math.pi / 2                         # the pack's rings lie flat: stand them up
        rings.append((r, ms))
    for k in range(3):
        pm('Aero_Lampost_01', (-16 - k * 5, -6.0 + k * 7.0, -0.6), 0.0, 0.45, c)
    # islands down the course: big and small, staggered left/right, some the ship threads between
    y = 40.0
    while y < course + 150:
        for side in (-1, 1):
            if rng.random() < 0.75:
                r = rng.uniform(8, 26)
                x = side * (r + rng.uniform(16, 42))             # a clear lane down the middle for the ship
                z = rng.uniform(-30, 25)
                isl.append(island('island_%d' % len(isl), (x, y + rng.uniform(-15, 15), z), r, r * rng.uniform(1.3, 2.2), c,
                                  seed=len(isl) + seed))
        y += rng.uniform(45, 70)
    tree, tms = pm('Tree_01_Art', (0, 0, -500), 0.0, 1.0, c)
    for m in {m for o in tms for m in o.data.materials if m}:        # (the pack's leaves render black here)
        if ('Leaves' in m.name or 'Wall' in m.name) and m.use_nodes:   # the canopy is the 'wall' material
            b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
            for lk in list(b.inputs['Base Color'].links):
                m.node_tree.links.remove(lk)
            b.inputs['Base Color'].default_value = (0.22, 0.42, 0.1, 1)
    for ob in isl:
        R = ob.dimensions.x / 2
        for k in range(int(R / 5)):
            a, rr = rng.uniform(0, 6.28), rng.uniform(0.2, 0.75) * R
            t = sets3.dupli(tree, (ob.location.x + rr * math.cos(a), ob.location.y + rr * math.sin(a),
                                   ob.location.z + 0.2), (0, 0, rng.uniform(0, 6.28)), c=c)
            t.scale = (rng.uniform(0.35, 0.6),) * 3
    # sky: golden hour, a warm low sun ahead-left, a sea of cloud far below, cumulus banks among the islands
    sc = bpy.context.scene
    w = sc.world or bpy.data.worlds.new('docks_world')
    sc.world = w
    atmos.day_sky(w, hdri='industrial_sunset_02_puresky', strength=0.9, rotation=0.6)
    sun = bpy.data.lights.new('golden_sun', 'SUN')
    sun.energy = 3.5
    sun.color = (1.0, 0.72, 0.45)
    sun.angle = math.radians(1.5)
    so = bpy.data.objects.new('golden_sun', sun)
    so.rotation_euler = Euler((math.radians(76), 0, math.radians(200)))
    c.objects.link(so)
    atmos.cloud_deck(-120.0, -70.0, (2400, 2400), centre_xy=(0, course / 2), density=0.05, cover=0.65,
                     drift=(0.0, 0.0, 0.0), underlight=(1.0, 0.6, 0.35), underlight_strength=0.0, coll=c,
                     name='cloud_sea')
    for side in (-1, 1):                                         # cumulus banks beside the course, never on it
        atmos.cloud_deck(-25.0, 35.0, (220, course + 300), centre_xy=(side * 150, course / 2 + 60), density=0.02,
                         cover=0.45, drift=(3.0, 0.0, 0.0), underlight=(1.0, 0.6, 0.35), underlight_strength=0.0,
                         coll=c, name='cumulus')
    atmos.tune(sc, step=2.0, max_steps=200)
    return dict(c=c, islands=isl, rings=rings, dock=dict(hexagons=hx, station=st))
