"""THE MEMETRIX III: the inside of THE EXCHANGE (SCRIPT.md 6), from the Quaternius Modular Sci-Fi pack (CC0).

A cathedral-tall hall, 40 m x 56 m, five tiers of wall panels (22 m) with windows in the upper tiers, a nave of
stacked columns, a glass dome over the middle (the smoke whale bursts out through it), hologram order books
scrolling up the walls, consoles/shelves/crates/pods along the walls, double doors at the front (y < 0: the crew
comes in there). THE SELL WALL stands in the middle toward the back: one object per brick (rigid bodies later).

    build_exchange(seed) -> dict(c, bricks, wall_top, wall_centre, door, dome, holo, floor_z)
"""
import math
import os
import random

import bpy
from mathutils import Matrix, Vector

import atmos
import sets3

Q = os.path.join(os.environ.get('W', os.path.expanduser('~/mx_work')), 'ext3', 'quaternius')
HALF_X, HALF_Y = 20.0, 28.0           # inner faces of the walls
TIER = 4.43
TIERS = 5
ROOF_Z = TIER * TIERS
DOME_R = 12.0
WALL_CENTRE = Vector((0.0, 9.0, 0.0))  # the Sell Wall: across the hall, toward the back
BRICK = Vector((0.9, 0.45, 0.45))      # (length, depth, height)
WALL_COLS, WALL_ROWS = 16, 14

_proto = {}
_mats = {}


def _family(name):
    return name.split('.')[0]


def exchange_mats():
    if _mats:
        return _mats
    _mats.update(
        Main=sets3.mat('ex_panel', (0.3, 0.31, 0.34), rough=0.42, metal=0.75, noise=0.35, noise_scale=3.0),
        Material=sets3.mat('ex_panel', (0.3, 0.31, 0.34)),
        DarkGrey=sets3.mat('ex_dark', (0.05, 0.05, 0.06), rough=0.5, metal=0.8, noise=0.3, noise_scale=4.0),
        Pipes=sets3.mat('ex_pipes', (0.12, 0.11, 0.11), rough=0.35, metal=0.9, noise=0.3),
        Accent=sets3.mat('ex_accent', (0.18, 0.02, 0.015), rough=0.35, metal=0.4, emit=(1.0, 0.07, 0.03), strength=0.35),
        DarkAccent=sets3.mat('ex_darkaccent', (0.2, 0.02, 0.02), rough=0.4, metal=0.5, noise=0.25),
        Black=sets3.mat('ex_black', (0.012, 0.012, 0.014), rough=0.6, noise=0.2),
        Light=sets3.mat('ex_light', (0.8, 0.85, 1.0), emit=(0.75, 0.85, 1.0), strength=4.0),   # cold neon vs the red
    )
    g = sets3.mat('ex_glass', (0.05, 0.02, 0.02), rough=0.05, metal=0.0)
    b = g.node_tree.nodes['Principled BSDF']
    b.inputs['Transmission Weight'].default_value = 0.9
    b.inputs['IOR'].default_value = 1.45
    _mats['Glass'] = g
    return _mats


def proto(name):
    """The pack's piece `name` (one object, or several joined under an empty), materials remapped, hidden."""
    if name in _proto:
        return _proto[name]
    with bpy.data.libraries.load(os.path.join(Q, name + '.blend')) as (src, dst):
        dst.objects = src.objects
    obs = [o for o in dst.objects if o and o.type == 'MESH']
    M = exchange_mats()
    for o in obs:
        for i, m in enumerate(o.data.materials):
            if m is not None:
                o.data.materials[i] = M.get(_family(m.name), M['Main'])
    _proto[name] = obs
    return obs


def put(name, loc, rot_z=0.0, c=None, scale=1.0):
    """Linked copies of a piece at loc, turned rot_z about its origin. Returns the objects."""
    out = []
    for p in proto(name):
        o = p.copy()
        c.objects.link(o)
        o.matrix_world = (Matrix.Translation(loc) @ Matrix.Rotation(rot_z, 4, 'Z') @ Matrix.Scale(scale, 4) @
                          p.matrix_world)
        out.append(o)
    return out


def holo_mat(name, red=0.8, speed=0.004, seed=0):
    """A hologram order book: columns of price rows scrolling upward, green bids/red asks, see-through."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    m.blend_method = 'BLEND'
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    tc = nt.nodes.new('ShaderNodeTexCoord')
    mp = nt.nodes.new('ShaderNodeMapping')
    nt.links.new(tc.outputs['UV'], mp.inputs['Vector'])
    fc = mp.inputs['Location'].driver_add('default_value', 1)
    fc.driver.expression = 'frame*%.5f+%.2f' % (speed, seed * 0.37)
    rows = nt.nodes.new('ShaderNodeTexBrick')                 # the rows: short bars with gaps
    rows.inputs['Scale'].default_value = 1.0
    rows.inputs['Mortar Size'].default_value = 0.012
    rows.inputs['Brick Width'].default_value = 0.09
    rows.inputs['Row Height'].default_value = 0.018
    rows.offset = 0.37
    rows.inputs['Color1'].default_value = (1, 1, 1, 1)
    rows.inputs['Color2'].default_value = (0.25, 0.25, 0.25, 1)
    rows.inputs['Mortar'].default_value = (0, 0, 0, 1)
    nt.links.new(mp.outputs['Vector'], rows.inputs['Vector'])
    rows.inputs['Color1'].default_value = (1, 1, 1, 1)       # per-bar random shade: about half the bars lit
    rows.inputs['Color2'].default_value = (0, 0, 0, 1)
    rows.inputs['Bias'].default_value = 0.0
    bw = nt.nodes.new('ShaderNodeRGBToBW')
    nt.links.new(rows.outputs['Color'], bw.inputs['Color'])
    gt = nt.nodes.new('ShaderNodeMath')
    gt.operation = 'GREATER_THAN'
    gt.inputs[1].default_value = 0.45
    nt.links.new(bw.outputs[0], gt.inputs[0])
    gap = nt.nodes.new('ShaderNodeMath')                      # not on the mortar (the gaps between bars)
    gap.operation = 'SUBTRACT'
    gap.inputs[0].default_value = 1.0
    nt.links.new(rows.outputs['Fac'], gap.inputs[1])
    mul = nt.nodes.new('ShaderNodeMath')
    mul.operation = 'MULTIPLY'
    nt.links.new(gt.outputs[0], mul.inputs[0])
    nt.links.new(gap.outputs[0], mul.inputs[1])
    sep = nt.nodes.new('ShaderNodeSeparateXYZ')              # left (bids) green, right (asks) red
    nt.links.new(tc.outputs['UV'], sep.inputs['Vector'])
    side = nt.nodes.new('ShaderNodeMath')
    side.operation = 'GREATER_THAN'
    side.inputs[1].default_value = 1.0 - red
    nt.links.new(sep.outputs['X'], side.inputs[0])
    col = nt.nodes.new('ShaderNodeMix')
    col.data_type = 'RGBA'
    col.inputs['A'].default_value = (0.15, 1.0, 0.35, 1)
    col.inputs['B'].default_value = (1.0, 0.08, 0.05, 1)
    nt.links.new(side.outputs[0], col.inputs['Factor'])
    em = nt.nodes.new('ShaderNodeEmission')
    em.inputs['Strength'].default_value = 9.0
    nt.links.new(col.outputs['Result'], em.inputs['Color'])
    tr = nt.nodes.new('ShaderNodeBsdfTransparent')
    mix = nt.nodes.new('ShaderNodeMixShader')
    fac = nt.nodes.new('ShaderNodeMath')
    fac.operation = 'MAXIMUM'
    fac.inputs[1].default_value = 0.02                       # a faint panel glow behind the rows
    nt.links.new(mul.outputs[0], fac.inputs[0])
    nt.links.new(fac.outputs[0], mix.inputs['Fac'])
    nt.links.new(tr.outputs[0], mix.inputs[1])
    nt.links.new(em.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs['Surface'])
    return m


def brick_mat():
    """A sell order: dark red glass block, its edges glowing (layer-weight rim), a hot core flicker."""
    m = bpy.data.materials.get('sell_brick')
    if m:
        return m
    m = bpy.data.materials.new('sell_brick')
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (0.08, 0.004, 0.004, 1)
    b.inputs['Roughness'].default_value = 0.2
    b.inputs['Emission Color'].default_value = (1.0, 0.06, 0.03, 1)
    lw = nt.nodes.new('ShaderNodeLayerWeight')
    lw.inputs['Blend'].default_value = 0.35
    ramp = nt.nodes.new('ShaderNodeMapRange')
    ramp.inputs['From Min'].default_value = 0.35
    ramp.inputs['From Max'].default_value = 0.95
    ramp.inputs['To Min'].default_value = 0.25
    ramp.inputs['To Max'].default_value = 4.0
    nt.links.new(lw.outputs['Facing'], ramp.inputs['Value'])
    nt.links.new(ramp.outputs['Result'], b.inputs['Emission Strength'])
    return m


def sell_wall(c, centre=WALL_CENTRE, cols=WALL_COLS, rows=WALL_ROWS, seed=0):
    """THE SELL WALL: running-bond bricks, one object each (bevelled), across x. Returns (bricks, top z)."""
    rng = random.Random(seed)
    me = bpy.data.meshes.new('sell_brick')
    import bmesh
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=(BRICK.x - 0.02, BRICK.y, BRICK.z - 0.02), verts=bm.verts)
    bmesh.ops.bevel(bm, geom=bm.edges[:] + bm.verts[:], offset=0.03, segments=2, affect='EDGES')
    bm.to_mesh(me)
    bm.free()
    me.materials.append(brick_mat())
    for p in me.polygons:
        p.use_smooth = True
    bricks = []
    w = cols * BRICK.x
    for r in range(rows):
        off = (BRICK.x / 2) if r % 2 else 0.0
        n = cols if r % 2 == 0 else cols - 1
        for k in range(n):
            x = centre.x - w / 2 + BRICK.x / 2 + k * BRICK.x + off
            o = bpy.data.objects.new('sellbrick_%02d_%02d' % (r, k), me)
            c.objects.link(o)
            o.location = (x, centre.y + rng.uniform(-0.01, 0.01), centre.z + BRICK.z / 2 + r * BRICK.z)
            o['row'] = r
            bricks.append(o)
    return bricks, centre.z + rows * BRICK.z


def build_exchange(seed=6, f0=1, f1=900):
    rng = random.Random(seed)
    c = sets3.coll('SET_exchange')
    # floor: 2 m tiles, a plain field with a detailed band down the nave and round the Sell Wall
    for ix in range(int(HALF_X)):
        for iy in range(int(HALF_Y)):
            x, y = -HALF_X + 1 + ix * 2, -HALF_Y + 1 + iy * 2
            nave = abs(x) < 7
            put('FloorTile_Basic2' if (nave and (iy % 3 == 0)) else 'FloorTile_Basic', Vector((x, y, 0)),
                rng.choice((0, math.pi / 2, math.pi, 3 * math.pi / 2)) if not nave else 0.0, c)
    # walls: five tiers; windows in the top two; the long sides face in along x, the ends along y
    pieces = ('Wall_1', 'Wall_2', 'Wall_3', 'Wall_4', 'Wall_5')
    door_bay = 0                                              # the front wall's middle bay is the doorway
    for t in range(TIERS):
        z = t * TIER
        for side in (-1, 1):
            for b in range(int(2 * HALF_Y / 4)):
                y = -HALF_Y + 2 + b * 4
                nm = 'Window_Wall_SideA' if t >= 3 else pieces[(b + t) % 5]
                put(nm, Vector((side * (HALF_X + 0.27), y, z)), side * -math.pi / 2, c)
            for b in range(int(2 * HALF_X / 4)):
                x = -HALF_X + 2 + b * 4
                if side < 0 and t == 0 and abs(x) < 2.1:
                    continue
                nm = 'Window_Wall_SideA' if t >= 3 else pieces[(b + 2 * t) % 5]
                put(nm, Vector((x, side * (HALF_Y + 0.27), z)), (0.0 if side < 0 else math.pi), c)
        # wall columns at every joint
        for side in (-1, 1):
            for b in range(int(2 * HALF_Y / 4) + 1):
                put('Column_%d' % (1 + (t % 3)), Vector((side * (HALF_X - 0.1), -HALF_Y + b * 4, z)), 0.0, c)
    # the doors (front wall, middle bay) and a frame round them
    doors = put('Door_Double', Vector((0, -HALF_Y - 0.1, 0)), 0.0, c)
    frame_m = exchange_mats()['DarkGrey']
    sets3.box('ex_door_lintel', (4.2, 0.7, 1.64), (0, -HALF_Y - 0.1, 2.79 + 0.82), frame_m, c)
    for sx in (-1, 1):
        sets3.box('ex_door_jamb', (0.68, 0.7, 2.8), (sx * 1.66, -HALF_Y - 0.1, 1.4), frame_m, c)
    # the nave: two rows of columns to the roof
    for sx in (-1, 1):
        for k in range(7):
            y = -HALF_Y + 4 + k * 8
            for t in range(TIERS):
                put('Column_Slim' if t % 2 else 'Column_2', Vector((sx * 12.0, y, t * TIER)), 0.0, c, scale=1.15)
    # the roof: tiles, open over the dome
    for ix in range(int(HALF_X)):
        for iy in range(int(HALF_Y)):
            x, y = -HALF_X + 1 + ix * 2, -HALF_Y + 1 + iy * 2
            if math.hypot(x, y) < DOME_R + 1.0:
                continue
            for o in put(('RoofTile_Pipes1', 'RoofTile_Vents', 'RoofTile_Details')[(ix * 7 + iy * 3) % 3],
                         Vector((x, y, ROOF_Z)), 0.0, c):
                o.rotation_euler.x = math.pi                     # the detailed side faces down into the hall
    # the dome: glass on a ring beam, ribs
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, radius=DOME_R, location=(0, 0, ROOF_Z))
    dome = bpy.context.object
    for u in list(dome.users_collection):
        u.objects.unlink(dome)
    c.objects.link(dome)
    dome.name = 'ex_dome'
    dome.scale.z = 0.55
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(dome.data)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < -1e-4], context='VERTS')
    bm.to_mesh(dome.data)
    bm.free()
    dome.data.materials.append(exchange_mats()['Glass'])
    ribs = dome.copy()
    ribs.data = dome.data.copy()
    ribs.name = 'ex_dome_ribs'
    c.objects.link(ribs)
    wf = ribs.modifiers.new('wire', 'WIREFRAME')
    wf.thickness = 0.18
    ribs.data.materials[0] = exchange_mats()['DarkGrey']
    bpy.ops.mesh.primitive_torus_add(major_radius=DOME_R + 0.4, minor_radius=0.5, location=(0, 0, ROOF_Z))
    ring = bpy.context.object
    for u in list(ring.users_collection):
        u.objects.unlink(ring)
    c.objects.link(ring)
    ring.name = 'ex_dome_ring'
    ring.data.materials.append(exchange_mats()['Accent'])
    # hologram order books up the long walls (tiers 1-3), one per two bays, each scrolling at its own pace
    holo = []
    for side in (-1, 1):
        for k in range(6):
            y = -HALF_Y + 6 + k * 9.2
            if abs(y - WALL_CENTRE.y) < 3:
                continue
            bpy.ops.mesh.primitive_plane_add(size=1.0)
            pl = bpy.context.object
            for u in list(pl.users_collection):
                u.objects.unlink(pl)
            c.objects.link(pl)
            pl.name = 'ex_holo'
            pl.scale = (6.0, 11.0, 1)
            pl.rotation_euler = (math.pi / 2, 0, side * -math.pi / 2)
            pl.location = (side * (HALF_X - 1.6), y, 3.0 + 5.5 + 0.4)
            pl.data.materials.append(holo_mat('ex_holo_%d_%d' % (side, k), red=rng.uniform(0.55, 0.8),
                                              speed=rng.uniform(0.003, 0.007), seed=k + side))
            pl.visible_shadow = False
            holo.append(pl)
    # props along the walls: consoles, shelves, crates, containers, pods, vessels
    kinds = ('Props_Computer', 'Props_ComputerSmall', 'Props_Shelf_Tall', 'Props_Crate', 'Props_ContainerFull',
             'Props_Pod', 'Props_Vessel_Tall')
    for side in (-1, 1):
        y = -HALF_Y + 2.5
        while y < HALF_Y - 2:
            k = rng.choice(kinds)
            depth = 1.2 if k == 'Props_Pod' else 0.6
            put(k, Vector((side * (HALF_X - 0.8 - depth / 2), y, 0)), side * -math.pi / 2 + rng.uniform(-0.05, 0.05), c)
            if k == 'Props_Crate' and rng.random() < 0.5:
                put('Props_Crate', Vector((side * (HALF_X - 1.1), y + 0.1, 0.81)), rng.uniform(-0.3, 0.3), c)
            y += rng.uniform(1.6, 3.2)
    for k in range(6):                                         # wall details: plates, vents, pipes
        for side in (-1, 1):
            put(('Details_Pipes_Long', 'Details_Vent_4', 'Details_Plate_Details')[k % 3],
                Vector((side * (HALF_X - 0.05), -HALF_Y + 5 + k * 9, 3.2)), side * -math.pi / 2, c)
    # the Sell Wall and its plinth
    bricks, top = sell_wall(c, WALL_CENTRE, seed=seed)
    sets3.box('ex_wall_plinth', (WALL_COLS * BRICK.x + 1.2, 2.0, 0.12), (WALL_CENTRE.x, WALL_CENTRE.y, 0.06),
              exchange_mats()['DarkAccent'], c)
    # light: red strips up in the tiers, a cold shaft down from the dome, haze to carry it
    for side in (-1, 1):
        for k in range(4):
            L = bpy.data.lights.new('ex_red', 'AREA')
            L.shape = 'RECTANGLE'
            L.size, L.size_y = 10.0, 0.4
            L.energy = 150.0
            L.color = (1.0, 0.18, 0.1)
            o = bpy.data.objects.new('ex_red', L)
            c.objects.link(o)
            o.location = (side * (HALF_X - 2.0), -HALF_Y + 7 + k * 14, ROOF_Z - 1.0)
            o.rotation_euler = (0, side * math.radians(35), 0)
    # a cool key from the door side onto the floor in front of the wall: the cast reads against the red
    K = bpy.data.lights.new('ex_key', 'AREA')
    K.shape = 'DISK'
    K.size = 6.0
    K.energy = 2500.0
    K.color = (0.8, 0.88, 1.0)
    ko = bpy.data.objects.new('ex_key', K)
    c.objects.link(ko)
    ko.location = (0.0, WALL_CENTRE.y - 9.0, 7.5)
    ko.rotation_euler = (Vector((0.0, WALL_CENTRE.y - 0.5, 1.2)) - ko.location).to_track_quat('-Z', 'Y').to_euler()
    L = bpy.data.lights.new('ex_dome_light', 'SPOT')
    L.energy = 6.0e5
    L.spot_size = math.radians(42)
    L.spot_blend = 0.6
    L.shadow_soft_size = 3.0
    L.color = (0.75, 0.82, 1.0)
    o = bpy.data.objects.new('ex_dome_light', L)
    c.objects.link(o)
    o.location = (0, 0, ROOF_Z + 9.0)
    L = bpy.data.lights.new('ex_wall_glow', 'POINT')
    L.energy = 6.0e3
    L.color = (1.0, 0.12, 0.06)
    L.shadow_soft_size = 4.0
    o = bpy.data.objects.new('ex_wall_glow', L)
    c.objects.link(o)
    o.location = (WALL_CENTRE.x, WALL_CENTRE.y - 4.0, 3.5)
    for k in range(5):                                         # warm fill from the door end
        L = bpy.data.lights.new('ex_fill', 'AREA')
        L.size = 4.0
        L.energy = 400.0
        L.color = (1.0, 0.6, 0.45)
        o = bpy.data.objects.new('ex_fill', L)
        c.objects.link(o)
        o.location = (-16 + k * 8, -HALF_Y + 3, ROOF_Z - 2.0)
        o.rotation_euler = (math.radians(-40), 0, 0)
    sc = bpy.context.scene
    w = sc.world or bpy.data.worlds.new('exchange_world')
    sc.world = w
    atmos.day_sky(w, hdri='industrial_sunset_02_puresky', strength=0.25, rotation=2.0)
    atmos.height_fog((0, 0, ROOF_Z / 2), (2 * HALF_X - 1, 2 * HALF_Y - 1, ROOF_Z - 0.5), 0.0, density=0.004,
                     falloff=40.0, ground=1.5, colour=(0.7, 0.7, 0.72), drift=(0.0, 0.0, 0.3), patch=0.3,
                     coll=c, name='ex_haze')
    atmos.tune(sc, step=1.0, max_steps=128)
    return dict(c=c, bricks=bricks, wall_top=top, wall_centre=WALL_CENTRE, door=doors, dome=dome, holo=holo,
                floor_z=0.09)
