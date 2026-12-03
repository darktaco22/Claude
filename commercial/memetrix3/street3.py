"""THE MEMETRIX III: Capitulation Street (SCRIPT.md 0 cold open at night in the rain, 4 Capitulation at dawn).

    import street3; info = street3.build_street(mode='dawn', f0=1, f1=600)

A straight city street along y (the camera looks down -y toward the horizon): road x -6..6, sidewalks to x = +-9,
continuous street walls of brick apartment buildings assembled from the Poly Haven modular facade kit (3 m bays,
3 m floors, door bays on the ground floor), street lamps along both curbs, parked covered cars, hydrants, bins and
bags, a bus bench at the east curb and a steaming manhole in the road beside it. Past y = -130 the street goes on as
plain procedural blocks to the horizon, where THE EXCHANGE floats red above a cloud deck (dawn only).
"""
import math
import os
import random

import bpy
from mathutils import Euler, Vector

import atmos
import sets3

ROAD, WALK = 6.0, 9.0                       # road half-width, facade line (sidewalks between)
Y0, Y1 = -132.0, 42.0                       # the modelled street (kit facades); blocks beyond to FAR
FAR = -900.0
BENCH = Vector((7.75, 0.0, 0.15))           # the bus bench (east sidewalk, facing the road)
MANHOLE = Vector((3.4, -3.2, 0.0))
BENCH_SQUASH = 0.78                         # seat top 0.35 m over the sidewalk
EXCHANGE = Vector((0.0, -1900.0, 420.0))


def _hide(o):
    o.hide_render = True
    o.hide_viewport = True


# ------------------------------------------------------------------------------------------------ the facade kit
class Kit:
    """The modular facade pieces, imported once (hidden), copied as linked duplicates."""

    def __init__(self, c):
        self.c = c
        root = sets3.import_ph('modular_urban_apartments_facade', (0, 0, 0))
        bpy.context.view_layer.update()
        self.p = {}
        for o in root.children:
            if o.type == 'MESH':
                o.parent = None
                o.matrix_world = __import__('mathutils').Matrix.Identity(4)
                self.p[o.name] = o
                _hide(o)
        bpy.data.objects.remove(root)
        self.tints = {}

    def plaster(self, tint):
        """A tinted copy of the plaster (brick) material: buildings in a row are not all the same brick."""
        key = tuple(round(v, 2) for v in tint)
        if key not in self.tints:
            src = bpy.data.materials['modular_urban_apartments_facade_plaster']
            m = src.copy()
            m.name = 'plaster_%d' % len(self.tints)
            nt = m.node_tree
            b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
            lk = b.inputs['Base Color'].links[0]
            mix = nt.nodes.new('ShaderNodeMix')
            mix.data_type = 'RGBA'
            mix.blend_type = 'MULTIPLY'
            mix.inputs['Factor'].default_value = 1.0
            mix.inputs['B'].default_value = (*tint, 1)
            nt.links.new(lk.from_socket, mix.inputs['A'])
            nt.links.new(mix.outputs['Result'], b.inputs['Base Color'])
            self.tints[key] = m
        return self.tints[key]

    def put(self, name, M, plaster=None):
        src = self.p[name]
        o = src.copy()
        o.hide_render = o.hide_viewport = False
        self.c.objects.link(o)
        o.matrix_world = M
        if plaster is not None:
            for s in o.material_slots:
                if s.material and s.material.name == 'modular_urban_apartments_facade_plaster':
                    s.link = 'OBJECT'
                    s.material = plaster
        return o


def _frame(x_face, y, z, side):
    """Matrix for a kit piece whose bay starts at street position y (bays run +y), on the east (side=+1, facing -x)
    or west (side=-1, facing +x) facade line."""
    from mathutils import Matrix
    if side > 0:
        R = Matrix.Rotation(-math.pi / 2, 4, 'Z')          # kit front (-y) -> -x; kit x [-3, 0] -> y [0, 3]
        return Matrix.Translation((x_face, y, z)) @ R
    R = Matrix.Rotation(math.pi / 2, 4, 'Z')                # kit front -> +x; kit x [-3, 0] -> y [-3, 0]
    return Matrix.Translation((x_face, y + 3.0, z)) @ R


def building(kit, side, y0, bays, floors, rng, c, dark, lit, doors=(), open_doors=()):
    """One brick apartment building on the facade line: `bays` 3 m bays from y0, `floors` 3 m floors, a door in each
    bay listed in `doors` (bay indices), a dark body behind, a few warm lit windows. Returns its door positions."""
    x = side * WALK
    tint = (rng.uniform(0.62, 1.0), rng.uniform(0.55, 0.85), rng.uniform(0.5, 0.8))
    pl = kit.plaster(tint)
    wtype = rng.choice(['centered_large', 'centered_double', 'centered_small'])
    door_at = []
    for b in range(bays):
        y = y0 + 3.0 * b
        F = lambda z: _frame(x, y, z, side)     # noqa: E731
        kit.put('base_standard_01', F(0.0))
        if b in doors:
            kit.put('wall_door_centered_large_01', F(0.0), pl)
            if b not in open_doors:
                kit.put('door_centered_large_01', F(0.0))
            door_at.append(Vector((x - side * 0.6, y + 1.5, 0.0)))
        else:
            kit.put('wall_window_%s_01' % wtype, F(0.0), pl)
            kit.put('window_%s_01' % wtype, F(0.0))
        kit.put('cornice_standard_standard_01', F(3.0))
        for k in range(1, floors):
            v = '03' if k == floors - 1 else '02'
            kit.put('wall_window_%s_%s' % (wtype, v), F(3.0 * k), pl)
            kit.put('window_%s_%s' % (wtype, v), F(3.0 * k))
            if k < floors - 1:
                kit.put('dado_standard_standard_01', F(3.0 * k + 2.85))
            if rng.random() < 0.14:                      # someone's up early
                sets3.plane('lit', (1.6, 1.9), (x + side * 0.45, y + 1.5, 3.0 * k + 1.25), (math.pi / 2, 0, math.pi / 2),
                            lit, c)
        kit.put('crown_standard_standard_01', F(3.0 * floors))
    H = 3.0 * floors + 0.75
    sets3.box('bldg_body', (12.0, 3.0 * bays, H), (x + side * 6.25, y0 + 1.5 * bays, H / 2), dark, c)
    return door_at


# ------------------------------------------------------------------------------------------------- materials
def asphalt(night=False):
    """Asphalt, damp at dawn (soft sheen, darker puddles), soaked at night (puddles like mirrors)."""
    m = bpy.data.materials.new('street_asphalt')
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    tc = nt.nodes.new('ShaderNodeTexCoord')
    grain = nt.nodes.new('ShaderNodeTexNoise')
    grain.inputs['Scale'].default_value = 40.0
    grain.inputs['Detail'].default_value = 8.0
    nt.links.new(tc.outputs['Object'], grain.inputs['Vector'])
    cr = nt.nodes.new('ShaderNodeValToRGB')
    cr.color_ramp.elements[0].color = (0.035, 0.035, 0.038, 1)
    cr.color_ramp.elements[1].color = (0.085, 0.083, 0.08, 1)
    nt.links.new(grain.outputs['Fac'], cr.inputs['Fac'])
    nt.links.new(cr.outputs['Color'], b.inputs['Base Color'])
    pud = nt.nodes.new('ShaderNodeTexNoise')
    pud.inputs['Scale'].default_value = 0.09
    pud.inputs['Detail'].default_value = 3.0
    nt.links.new(tc.outputs['Object'], pud.inputs['Vector'])
    r = nt.nodes.new('ShaderNodeMapRange')
    r.inputs['From Min'].default_value, r.inputs['From Max'].default_value = (0.5, 0.6) if not night else (0.42, 0.55)
    r.inputs['To Min'].default_value, r.inputs['To Max'].default_value = (0.6, 0.06) if not night else (0.3, 0.02)
    nt.links.new(pud.outputs['Fac'], r.inputs['Value'])
    nt.links.new(r.outputs['Result'], b.inputs['Roughness'])
    bump = nt.nodes.new('ShaderNodeBump')
    bump.inputs['Strength'].default_value = 0.25
    bump.inputs['Distance'].default_value = 0.01
    nt.links.new(grain.outputs['Fac'], bump.inputs['Height'])
    nt.links.new(bump.outputs['Normal'], b.inputs['Normal'])
    return m


def _lane_paint(c, m):
    for y in range(int(Y0), int(Y1), 9):                         # dashed centre line
        sets3.plane('lane', (0.14, 3.0), (0.0, y + 1.5, 0.004), (0, 0, 0), m, c)
    for s in (-1, 1):                                            # edge lines
        sets3.plane('edge_line', (0.12, Y1 - Y0), (s * (ROAD - 0.35), (Y0 + Y1) / 2, 0.004), (0, 0, 0), m, c)


# ------------------------------------------------------------------------------------------------------ steam
def steam(c, at, height=6.0, radius=0.7, density=1.2, rise=0.9, name='manhole_steam'):
    """A column of steam out of a manhole: a volume whose density is noise drifting up at `rise` m/s, thick at the
    cover and widening, thinning with height."""
    ob = atmos._volume_box(name, (at[0], at[1], at[2] + height / 2), (radius * 5, radius * 5, height), c)
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.remove(nt.nodes['Principled BSDF'])
    vol = nt.nodes.new('ShaderNodeVolumePrincipled')
    vol.inputs['Color'].default_value = (0.9, 0.9, 0.92, 1)
    vol.inputs['Anisotropy'].default_value = 0.5
    geo = nt.nodes.new('ShaderNodeNewGeometry')
    rel = nt.nodes.new('ShaderNodeVectorMath')
    rel.operation = 'SUBTRACT'
    rel.inputs[1].default_value = tuple(at)
    nt.links.new(geo.outputs['Position'], rel.inputs[0])
    sep = nt.nodes.new('ShaderNodeSeparateXYZ')
    nt.links.new(rel.outputs[0], sep.inputs['Vector'])
    t = atmos._frame_value(nt)
    up = nt.nodes.new('ShaderNodeMath')
    up.operation = 'MULTIPLY'
    up.inputs[1].default_value = -rise
    nt.links.new(t.outputs[0], up.inputs[0])
    sh = nt.nodes.new('ShaderNodeCombineXYZ')
    nt.links.new(up.outputs[0], sh.inputs['Z'])
    p = nt.nodes.new('ShaderNodeVectorMath')
    p.operation = 'ADD'
    nt.links.new(rel.outputs[0], p.inputs[0])
    nt.links.new(sh.outputs[0], p.inputs[1])
    nz = nt.nodes.new('ShaderNodeTexNoise')
    nz.inputs['Scale'].default_value = 0.9
    nz.inputs['Detail'].default_value = 6.0
    nz.inputs['Roughness'].default_value = 0.6
    nt.links.new(p.outputs[0], nz.inputs['Vector'])
    # radius grows with height: r(z) = radius * (1 + z / 2.5); density ~ smoothstep(1 - d / r) * exp(-z / (h/2.2))
    xy = nt.nodes.new('ShaderNodeCombineXYZ')
    nt.links.new(sep.outputs['X'], xy.inputs['X'])
    nt.links.new(sep.outputs['Y'], xy.inputs['Y'])
    ln = nt.nodes.new('ShaderNodeVectorMath')
    ln.operation = 'LENGTH'
    nt.links.new(xy.outputs[0], ln.inputs[0])
    rz = nt.nodes.new('ShaderNodeMath')
    rz.operation = 'MULTIPLY_ADD'
    rz.inputs[1].default_value = radius / 2.5
    rz.inputs[2].default_value = radius
    nt.links.new(sep.outputs['Z'], rz.inputs[0])
    q = nt.nodes.new('ShaderNodeMath')
    q.operation = 'DIVIDE'
    nt.links.new(ln.outputs[1], q.inputs[0])
    nt.links.new(rz.outputs[0], q.inputs[1])
    # wobble the edge with the noise so the column breaks up
    wob = nt.nodes.new('ShaderNodeMath')
    wob.operation = 'MULTIPLY_ADD'                       # wisps: (noise - 0.4) * 3, clamped
    wob.use_clamp = True
    wob.inputs[1].default_value = 3.0
    wob.inputs[2].default_value = -1.2
    nt.links.new(nz.outputs['Fac'], wob.inputs[0])
    rr = nt.nodes.new('ShaderNodeMapRange')
    rr.interpolation_type = 'SMOOTHSTEP'
    rr.inputs['From Min'].default_value = 1.0
    rr.inputs['From Max'].default_value = 0.0
    nt.links.new(q.outputs[0], rr.inputs['Value'])
    hz = nt.nodes.new('ShaderNodeMath')
    hz.operation = 'MULTIPLY'
    hz.inputs[1].default_value = -2.2 / height
    nt.links.new(sep.outputs['Z'], hz.inputs[0])
    ex = nt.nodes.new('ShaderNodeMath')
    ex.operation = 'EXPONENT'
    nt.links.new(hz.outputs[0], ex.inputs[0])
    d = nt.nodes.new('ShaderNodeMath')
    d.operation = 'MULTIPLY'
    nt.links.new(rr.outputs['Result'], d.inputs[0])
    nt.links.new(ex.outputs[0], d.inputs[1])
    d2 = nt.nodes.new('ShaderNodeMath')
    d2.operation = 'MULTIPLY'
    nt.links.new(d.outputs[0], d2.inputs[0])
    nt.links.new(wob.outputs[0], d2.inputs[1])
    d3 = nt.nodes.new('ShaderNodeMath')
    d3.operation = 'MULTIPLY'
    d3.use_clamp = False
    d3.inputs[1].default_value = density
    nt.links.new(d2.outputs[0], d3.inputs[0])
    nt.links.new(d3.outputs[0], vol.inputs['Density'])
    nt.links.new(vol.outputs['Volume'], nt.nodes['Material Output'].inputs['Volume'])
    ob.data.materials.append(m)
    return ob


# --------------------------------------------------------------------------------------------- THE EXCHANGE
def exchange(c, at=EXCHANGE, scale=1.0):
    """THE EXCHANGE: a colossal inverted ziggurat of black glass floating above the clouds, every ledge edged in red
    light, a red spire and a ring of red windows; a big red light under it tints the cloud deck."""
    glass = sets3.mat('exchange_glass', (0.02, 0.015, 0.015), rough=0.15, metal=0.6)
    red = sets3.mat('exchange_red', (1.0, 0.05, 0.03), emit=(1.0, 0.06, 0.03), strength=60.0)
    win = sets3.mat('exchange_windows', (0.1, 0.01, 0.01), emit=(1.0, 0.12, 0.05), strength=8.0, noise=0.7,
                    noise_scale=0.08)
    s = scale
    z = at.z
    tiers = [(60, 18), (95, 20), (130, 22), (165, 24), (190, 22), (205, 16)]   # (half-width, height), bottom up
    for i, (hw, h) in enumerate(tiers):
        sets3.box('exchange_tier%d' % i, (2 * hw * s, 2 * hw * s, h * s), (at.x, at.y, z + h * s / 2), glass, c)
        sets3.box('exchange_band%d' % i, (2 * hw * s + 1.5, 2 * hw * s + 1.5, 2.2 * s),
                  (at.x, at.y, z + h * s - 1.1 * s), red, c)
        sets3.box('exchange_win%d' % i, (2 * hw * s + 0.6, 2 * hw * s + 0.6, h * s * 0.55),
                  (at.x, at.y, z + h * s * 0.45), win, c)
        z += h * s
    sets3.box('exchange_crown', (300 * s, 300 * s, 40 * s), (at.x, at.y, z + 20 * s), glass, c)
    sets3.box('exchange_crown_band', (302 * s, 302 * s, 3 * s), (at.x, at.y, z + 38 * s), red, c)
    z += 40 * s
    sets3.box('exchange_spire', (8 * s, 8 * s, 220 * s), (at.x, at.y, z + 110 * s), red, c)
    cone = sets3.cyl('exchange_keel', 55 * s, 150 * s, (at.x, at.y, at.z - 70 * s), glass, c, verts=6)
    cone.scale.x = cone.scale.y = 1.0
    sets3.cyl('exchange_keel_glow', 8 * s, 60 * s, (at.x, at.y, at.z - 160 * s), red, c, verts=6)
    L = bpy.data.lights.new('exchange_glow', 'POINT')
    L.energy = 1.2e8                    # a red tint on the haze around it, not on the street
    L.color = (1.0, 0.12, 0.06)
    L.shadow_soft_size = 60.0
    lo = bpy.data.objects.new('exchange_glow', L)
    lo.location = (at.x, at.y + 200, at.z - 120)
    c.objects.link(lo)
    return dict(top=z, bottom=at.z - 160 * s)


# --------------------------------------------------------------------------------------------- the street
def build_street(mode='dawn', f0=1, f1=600, seed=12, open_doors=None):
    """Build the street. mode 'dawn' (grey early light, damp, the Exchange on the horizon) or 'night' (rain, wet,
    every lamp on). open_doors: {(side, building index, bay)} doors left open (grey Wojaks step out of them)."""
    rng = random.Random(seed)
    night = mode == 'night'
    c = sets3.coll('SET_street')
    kit = Kit(c)
    dark = sets3.mat('bldg_dark', (0.03, 0.028, 0.027), rough=0.9)
    lit = sets3.mat('window_lit', (0.9, 0.6, 0.3), emit=(1.0, 0.62, 0.32), strength=3.0 if not night else 5.0)
    concrete = sets3.mat('sidewalk', (0.32, 0.31, 0.3), rough=0.85, noise=0.35, noise_scale=3.0)
    curb = sets3.mat('curb', (0.42, 0.41, 0.4), rough=0.8, noise=0.3)
    paint = sets3.mat('lane_paint', (0.75, 0.72, 0.6), rough=0.6, noise=0.5, noise_scale=12.0)
    road = sets3.plane('road', (2 * ROAD + 0.2, Y1 - FAR), (0, (Y1 + FAR) / 2, 0.0), (0, 0, 0), asphalt(night), c)
    _lane_paint(c, paint)
    for s in (-1, 1):
        sets3.box('sidewalk', (WALK - ROAD + 0.4, Y1 - FAR, 0.15), (s * (ROAD + WALK + 0.4) / 2, (Y1 + FAR) / 2, 0.075),
                  concrete, c)
        sets3.box('curb', (0.22, Y1 - FAR, 0.16), (s * (ROAD + 0.11), (Y1 + FAR) / 2, 0.08), curb, c)
    # street walls: buildings of 3-6 bays, 4-6 floors, both sides
    doors = {}
    for side in (-1, 1):
        y, i = Y0, 0
        while y < Y1:
            bays = rng.randint(3, 6)
            floors = rng.randint(4, 6)
            dset = {rng.randrange(bays)} | ({rng.randrange(bays)} if bays > 4 else set())
            od = {b for (sd, bi, b) in (open_doors or ()) if sd == side and bi == i}
            doors[(side, i)] = building(kit, side, y, bays, floors, rng, c, dark, lit, dset | od, od)
            y += 3.0 * bays
            i += 1
    # beyond: plain blocks down to the horizon (procedural window facades), both sides
    for side in (-1, 1):
        y = Y0
        while y > FAR:
            d = rng.uniform(14, 34)
            h = rng.uniform(14, 42)
            m = sets3.facade_material(rng.randrange(4))
            sets3.box('far_block', (14.0, d - 0.6, h), (side * (WALK + 7.0), y - d / 2, h / 2), m, c)
            y -= d
    # lamps along both curbs (staggered), warm sodium heads; on at night, still on at dawn
    lamp_src = sets3.import_ph('street_lamp_01', (0, 0, 0), c=c)
    lamps = []
    for side in (-1, 1):
        for k, y in enumerate(range(int(Y1) - 4, int(Y0) - 60, -16)):
            yy = y + (8 if side < 0 else 0)
            r = sets3.dupli(lamp_src, (side * (ROAD + 0.45), yy, 0.15), (0, 0, 0), c=c) if lamps else lamp_src
            if r is lamp_src:
                r.location = (side * (ROAD + 0.45), yy, 0.15)
            L = bpy.data.lights.new('lamp', 'POINT')
            L.energy = 450.0 if not night else 900.0
            L.color = (1.0, 0.68, 0.38)
            L.shadow_soft_size = 0.25
            lo = bpy.data.objects.new('lamp_light', L)
            lo.location = (side * (ROAD + 0.45), yy, 3.75)
            c.objects.link(lo)
            lamps.append((r, lo))
    # props: covered cars at the curbs, hydrants, bins, bags, a payphone, utility boxes, barriers
    car = sets3.import_ph('covered_car', (0, 0, 0), c=c)
    cars = 0
    for side in (-1, 1):
        y = Y1 - 6
        while y > Y0 + 6:
            if rng.random() < 0.55 and abs(y - BENCH.y) > 9 and abs(y - MANHOLE.y) > 6:
                at = (side * (ROAD - 1.15), y, 0.0)
                rot = (0, 0, rng.uniform(-0.03, 0.03) + (math.pi if side < 0 else 0))
                if cars == 0:
                    car.location, car.rotation_euler = at, Euler(rot)
                else:
                    sets3.dupli(car, at, rot, c=c)
                cars += 1
            y -= rng.uniform(5.5, 9.0)
    if cars == 0:
        for o in [car] + list(car.children_recursive):
            bpy.data.objects.remove(o)

    def scatter(name, n, xs, zrot=True, keep=None):
        src = sets3.import_ph(name, (0, 0, 0), c=c, keep=keep)
        if src is None:
            return
        for k in range(n):
            side = rng.choice((-1, 1))
            y = rng.uniform(Y0 + 4, Y1 - 4)
            if abs(y - BENCH.y) < 3.5:
                y += 7.0
            at = (side * rng.uniform(*xs), y, 0.15)
            rot = (0, 0, rng.uniform(0, 6.28) if zrot else (math.pi / 2 if side > 0 else -math.pi / 2))
            if k == 0:
                src.location, src.rotation_euler = at, Euler(rot)
            else:
                sets3.dupli(src, at, rot, c=c)

    scatter('fire_hydrant', 6, (6.5, 6.8), keep=['fire_hydrant_aged', 'fire_hydrant_cap_01_aged',
                                                  'fire_hydrant_cap_02_aged'])
    scatter('trashbag', 22, (7.8, 8.7))
    scatter('utility_box_01', 5, (8.5, 8.7), zrot=False)
    scatter('metal_trash_can', 7, (8.2, 8.6), keep=['metal_trash_can_rust'])
    scatter('concrete_road_barrier', 3, (6.6, 7.2))
    scatter('exterior_aircon_unit', 6, (8.6, 8.7), zrot=False, keep=['exterior_aircon_unit_rusted'])
    phone = sets3.import_ph('korean_public_payphone_01', (WALK - 0.25, BENCH.y - 9.0, 1.2), (0, 0, -math.pi / 2), c=c)
    # the bus stop: bench at the east curb facing the road (-x), a shelter roof and a timetable post
    bench = sets3.import_ph('modular_street_seating', (0, 0, 0), c=c,
                            keep=['seat', 'back', 'leg', 'arm_rest_01', 'support'])
    if bench is not None:
        bench.location = BENCH
        bench.rotation_euler = Euler((0, 0, -math.pi / 2))        # kit front (-y) -> the road (-x)
        bench.scale.z *= BENCH_SQUASH                              # a low bench: the seated mocap sits low
    steel = sets3.mat('shelter_steel', (0.12, 0.13, 0.14), rough=0.4, metal=0.9)
    glass = sets3.mat('shelter_glass', (0.6, 0.65, 0.7), rough=0.05)
    glass.node_tree.nodes['Principled BSDF'].inputs['Transmission Weight'].default_value = 0.9
    sets3.box('shelter_roof', (1.7, 4.6, 0.08), (BENCH.x + 0.2, BENCH.y, 2.6), steel, c)
    for dy in (-2.2, 2.2):
        sets3.box('shelter_post', (0.08, 0.08, 2.45), (BENCH.x + 0.8, BENCH.y + dy, 1.37), steel, c)
    sets3.box('shelter_back', (0.03, 4.3, 1.9), (BENCH.x + 0.85, BENCH.y, 1.3), glass, c)
    # the manhole and its steam
    mh = sets3.import_ph('water_manhole_cover', (MANHOLE.x, MANHOLE.y, 0.0), c=c)
    st = steam(c, MANHOLE + Vector((0, 0, 0.05)), height=7.0, radius=0.55, density=0.45 if not night else 0.4)
    vents = [st]
    for k in range(3):                                             # more drains steaming down the block
        y = -22.0 - 28.0 * k
        sets3.dupli(mh, (rng.uniform(-2.5, 2.5), y, 0.0), c=c)
        vents.append(steam(c, Vector((0, y, 0.05)), height=6.0, radius=0.5, density=0.3, name='steam%d' % k))
    # sky, sun and fog
    sc = bpy.context.scene
    w = sc.world or bpy.data.worlds.new('street_world')
    sc.world = w
    ex = None
    if night:
        atmos.night_sky(w, hdri='dikhololo_night', strength=0.25)
        fog = atmos.height_fog(centre=(0, -150, 40), size=(500, 1400, 100), base_z=0.0, density=0.002, falloff=10.0,
                               ground=6.0, colour=(0.7, 0.72, 0.8), drift=(0.0, 0.6, 0.0), coll=c, name='street_fog')
    else:
        atmos.day_sky(w, hdri='qwantani_dusk_2_puresky', strength=0.35, rotation=math.pi)
        _desaturate_world(w, 0.45)
        sun = bpy.data.lights.new('dawn_sun', 'SUN')
        sun.energy = 0.8
        sun.color = (1.0, 0.78, 0.62)
        sun.angle = math.radians(3.0)
        so = bpy.data.objects.new('dawn_sun', sun)
        so.rotation_euler = Euler((math.radians(84), 0, math.radians(180)))     # low, from down the street (-y)
        c.objects.link(so)
        fog = atmos.height_fog(centre=(0, -700, 220), size=(1400, 3000, 440), base_z=0.0, density=0.00045,
                               falloff=9.0, ground=14.0, colour=(0.72, 0.74, 0.8), drift=(0.6, 0.3, 0.0), coll=c,
                               name='street_fog')
        ex = exchange(c)
        atmos.cloud_deck(300.0, 345.0, (2400, 700), centre_xy=(0, -2000), density=0.025, cover=0.5,
                         drift=(1.5, 0.0, 0.0), coll=c)            # a band of cloud under it, at the horizon only
    atmos.tune(sc, step=2.0, max_steps=256)
    return dict(c=c, kit=kit, doors=doors, lamps=lamps, bench=BENCH.copy(), manhole=MANHOLE.copy(), steam=vents,
                exchange=ex, phone=phone, road=road, fog=fog)


def _desaturate_world(w, sat):
    """Grey the dawn sky: the HDRI through a saturation control (the script's 'grey early light')."""
    nt = w.node_tree
    bg = next(n for n in nt.nodes if n.type == 'BACKGROUND')
    lk = bg.inputs['Color'].links[0]
    hs = nt.nodes.new('ShaderNodeHueSaturation')
    hs.inputs['Saturation'].default_value = sat
    nt.links.new(lk.from_socket, hs.inputs['Color'])
    nt.links.new(hs.outputs['Color'], bg.inputs['Color'])
