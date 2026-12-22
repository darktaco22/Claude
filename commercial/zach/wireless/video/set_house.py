"""MONO: a board-formed concrete house on a hilltop in hard sun, palms, the GT car on the drive, the interior (desk
monitor, a wall of screens, a floating stair, a glass wall onto a terrace), and a switchback road far below for the
aerial. Graded black and white in post (TREATMENT.md, verse 2), turning purple at "Purple in the clouds".

Plate: Poly Haven red_hill_curve (8k), sun 34 deg up at +Y. Sky shots (m29-m31) mix to golden_gate_hills (cumulus).
Zach wears the noir look. Coordinates: house x -8..8, y -3..5; terrace to y 8; drive toward -Y; aerial site at
y = -700.
"""
import math
import os
import random

import bmesh
import bpy
from mathutils import Vector

import wkit as K
import common as C
import edl
import gt_car

SET = 'house'
SUN_AZ = -75.0          # sun bearing from +Y (negative = toward -X): hard side light on Zach, clear of the house shadow
ROT = float(os.environ.get('HOUSE_ROT', 250.9 + SUN_AZ))   # red_hill_curve: 250.9 puts its sun at +Y (probe-checked)
SUN_EL = 34.0


def sun_dir():
    a, e = math.radians(SUN_AZ), math.radians(SUN_EL)
    return Vector((math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), math.sin(e)))
SKY_ROT = 234.1
CAR_PARK = (1.6, -9.0, -90)
ZDRIVE = (-0.6, -8.6, 160)
DESK = (-4.0, 2.2, 0)
PLACE = {
    'm2': (-9.8, -3.5, 15), 'm3': (-9.8, -3.5, 15),        # west of the house in the sun: hard side light
    'm5': DESK, 'm6': DESK, 'm7': DESK, 'm8': DESK, 'm26': DESK, 'm27': DESK, 'x6': DESK,
    'm9': (-5.4, -0.6, 270), 'm10': (-5.4, -0.6, 270),
    'm11': (5.0, -2.4, 0), 'm12': (5.0, -2.4, 0),
    'm28': (0.0, 7.2, 0), 'm29': (0.0, 7.2, 0),
    'm13': ZDRIVE, 'm14': ZDRIVE, 'm15': ZDRIVE, 'm16': (-0.1, -10.2, 180), 'm17': ZDRIVE,
}
AERIAL = Vector((0, -700, 0))


# ----------------------------------------------------------------------------- terrain helpers
def centroid(o):
    dg = bpy.context.evaluated_depsgraph_get()
    e = o.evaluated_get(dg)
    me = e.to_mesh()
    pts = [e.matrix_world @ v.co for v in me.vertices]
    e.to_mesh_clear()
    return sum(pts, Vector()) / max(1, len(pts))


def _h(x, y, seed=0):
    """Smooth deterministic hills (metres)."""
    v = 0.0
    for k, (a, f, px, py) in enumerate(((22, 0.006, 0.3, 1.1), (9, 0.017, 2.1, 0.4), (3.5, 0.05, 1.3, 2.7),
                                        (1.2, 0.13, 0.7, 0.2))):
        v += a * math.sin(x * f + px + seed) * math.cos(y * f * 1.3 + py)
    return v


def road_path():
    """Switchbacks climbing a slope (aerial site local coords)."""
    pts = []
    x, y = -120.0, -140.0
    for leg in range(6):
        d = 1 if leg % 2 == 0 else -1
        for i in range(30):
            pts.append(Vector((x + d * i * 7.5, y + i * 0.6, 0)))
        cx, cy = x + d * 29 * 7.5, y + 29 * 0.6 + 22
        for i in range(1, 16):
            a = -math.pi / 2 + math.pi * i / 15
            pts.append(Vector((cx + d * 22 * math.cos(a), cy + 22 * math.sin(a), 0)))
        x, y = cx, cy + 22
    return pts


def aerial_site(mat_ground, mat_road):
    path = road_path()
    def road_z(p):
        return 0.55 * (p.y + 140) + 4.0
    # terrain grid, flattened to the road
    N, S = 170, 2.4
    bm = bmesh.new()
    grid = {}
    zs = {}
    from mathutils.kdtree import KDTree
    dense = []
    for k in range(len(path) - 1):
        a, b = path[k], path[k + 1]
        n = max(1, int((b - a).length / 0.75))
        dense += [a.lerp(b, t / n) for t in range(n)]
    kd = KDTree(len(dense))
    for k, p in enumerate(dense):
        kd.insert((p.x, p.y, 0), k)
    kd.balance()
    for i in range(N + 1):
        for j in range(N + 1):
            x, y = -N * S / 2 + i * S, -N * S / 2 + j * S
            z = _h(x, y) + 0.55 * (y + 140)
            co, idx, dd = kd.find((x, y, 0))
            bz = road_z(dense[idx])
            if dd < 14:
                w = max(0.0, min(1.0, (dd - 5) / 9))
                w = w * w * (3 - 2 * w)
                z = bz - 0.5 + (z - bz) * w
            zs[i, j] = z
            grid[i, j] = bm.verts.new((x, y, z))
    for i in range(N):
        for j in range(N):
            bm.faces.new((grid[i, j], grid[i + 1, j], grid[i + 1, j + 1], grid[i, j + 1]))
    me = bpy.data.meshes.new('hills')
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    hills = C.link(bpy.data.objects.new('hills', me))
    me.materials.append(mat_ground)
    hills.location = AERIAL
    # road ribbon with a centre line
    bm = bmesh.new()
    prev = None
    for k, p in enumerate(path):
        q = path[min(k + 1, len(path) - 1)] - path[max(k - 1, 0)]
        side = Vector((-q.y, q.x, 0)).normalized()
        z = road_z(p)
        a = bm.verts.new(p + side * 3.5 + Vector((0, 0, z + 0.1)))
        b = bm.verts.new(p - side * 3.5 + Vector((0, 0, z + 0.1)))
        if prev:
            bm.faces.new((prev[0], prev[1], b, a))
        prev = (a, b)
    me = bpy.data.meshes.new('road')
    bm.to_mesh(me)
    bm.free()
    road = C.link(bpy.data.objects.new('road', me))
    me.materials.append(mat_road)
    road.location = AERIAL
    # scrub: dark bushes scattered on the slope (one mesh, many islands)
    rnd = random.Random(4)
    bm = bmesh.new()
    for n in range(7000):
        x, y = rnd.uniform(-200, 200), rnd.uniform(-200, 200)
        if kd.find((x, y, 0))[2] < 9:
            continue
        z = _h(x, y) + 0.55 * (y + 140)
        r = rnd.uniform(0.35, 1.5) * (1.7 if rnd.random() < 0.08 else 1.0)
        ico = bmesh.ops.create_icosphere(bm, subdivisions=2, radius=r)
        sq = rnd.uniform(0.45, 0.7)
        for v in ico['verts']:                         # lumpy, squat chaparral clumps sunk into the slope
            j = 1.0 + 0.32 * math.sin(v.co.x * 7.1 / r + n) * math.cos(v.co.y * 6.3 / r + 2 * n) * math.sin(v.co.z * 5.0 / r)
            v.co = v.co * j * Vector((1, 1, sq)) + Vector((x, y, z + r * sq * 0.35))
    me = bpy.data.meshes.new('scrub')
    bm.to_mesh(me)
    bm.free()
    sc_ = C.link(bpy.data.objects.new('scrub', me))
    me.materials.append(K.pbr('scrub', (0.03, 0.045, 0.025), 0.9, noise=0.3, noise_scale=2, bump=0.4))
    sc_.location = AERIAL
    world_path = [AERIAL + p + Vector((0, 0, road_z(p))) for p in path]
    return world_path


# ----------------------------------------------------------------------------- the house
def house(conc, floor, glass, black):
    """Ground floor (glass wall to +Y), a cantilevered upper volume, a terrace with a glass rail."""
    B = C.box
    B('slab', (17, 12.5, 0.3), (0, 1.75, -0.15), floor)
    B('terrace', (17, 4.0, 0.3), (0, 6.5 + 0.5, -0.15), conc)
    B('roof', (14.9, 9.0, 0.45), (-1.05, 1.0, 3.825), conc)          # a slot over the stair lets a sun blade in
    B('roof_e', (0.7, 9.0, 0.45), (8.15, 1.0, 3.825), conc)
    B('roof_e2', (1.4, 4.0, 0.45), (7.1, 3.5, 3.825), conc)
    B('roof_e3', (1.4, 1.2, 0.45), (7.1, -2.9, 3.825), conc)
    B('wall_s_w', (6.0, 0.35, 3.6), (-5.0, -3.2, 1.8), conc)             # drive side, a slot door at x -2..-1
    B('wall_s_e', (8.9, 0.35, 3.6), (3.55, -3.2, 1.8), conc)
    B('wall_s_top', (1.1, 0.35, 0.8), (-1.45, -3.2, 3.2), conc)
    B('wall_w', (0.35, 8.6, 3.6), (-8.3, 1.0, 1.8), conc)
    B('wall_e', (0.35, 8.6, 3.6), (8.3, 1.0, 1.8), conc)
    B('door', (1.1, 0.08, 2.8), (-1.45, -3.32, 1.4), black)
    # the glass wall at y = 5.2: mullions every 2.4 m, one bay slid open
    for k, x in enumerate([-8 + 2.4 * i for i in range(8)]):
        B('mullion', (0.06, 0.12, 3.6), (x, 5.2, 1.8), black)
        if k != 3:
            B('glass', (2.34, 0.02, 3.5), (x + 1.2, 5.2, 1.8), glass)
    B('mullion', (0.06, 0.12, 3.6), (8.0, 5.2, 1.8), black)
    # upper volume cantilevered over the drive end, with a long slot window
    B('upper', (11, 7.0, 3.0), (-2.5, -1.5, 5.55), conc)
    B('upper_slot', (9.5, 0.06, 0.9), (-2.5, -5.03, 5.4), glass)
    # terrace glass rail
    B('rail', (17, 0.025, 1.05), (0, 8.4, 0.52), glass)
    B('rail_cap', (17, 0.06, 0.05), (0, 8.4, 1.06), black)
    # a concrete garden wall on the west, raking to the sun (palm shadows)
    w = B('garden_wall', (9.0, 0.35, 3.2), (-15.0, 3.0, 1.6), conc)
    w.rotation_euler = (0, 0, math.radians(-SUN_AZ - 8))     # its face turned to the sun


def _wall_palm(along, out):
    """A palm planted `out` metres in front of the garden wall's sunny face, `along` metres along it."""
    r = math.radians(-SUN_AZ - 8)
    n = Vector((-math.sin(r), math.cos(r), 0))
    t = Vector((math.cos(r), math.sin(r), 0))
    p = Vector((-15.0, 3.0, 0)) + n * out + t * along
    return (p.x, p.y, 0)


def interior(floor, black):
    B = C.box
    wood = K.pbr('walnut', (0.12, 0.07, 0.04), 0.35, noise=0.25, noise_scale=12, bump=0.05)
    B('desk', (2.4, 0.9, 0.05), (DESK[0], DESK[1] + 1.05, 0.74), wood, bevel=0.01)
    for x in (-1.1, 1.1):
        B('desk_leg', (0.05, 0.8, 0.72), (DESK[0] + x, DESK[1] + 1.05, 0.36), black)
    # monitor (faces -Y toward Zach)
    mon = bpy.data.materials.new('monitor')
    mon.use_nodes = True
    nt = mon.node_tree
    nt.nodes.remove(nt.nodes['Principled BSDF'])
    im = nt.nodes.new('ShaderNodeTexImage')
    im.image = bpy.data.images.load(os.path.join(K.HERE, 'assets', 'mon_desktop.png'), check_existing=True)
    em = nt.nodes.new('ShaderNodeEmission')
    em.inputs['Strength'].default_value = 2.2
    nt.links.new(im.outputs['Color'], em.inputs['Color'])
    nt.links.new(em.outputs[0], nt.nodes['Material Output'].inputs['Surface'])
    B('mon_body', (1.62, 0.04, 0.72), (DESK[0], DESK[1] + 1.32, 1.24), black, bevel=0.01)
    scr = C.plane('mon_screen', 1.56, 0.666, (DESK[0], DESK[1] + 1.298, 1.24), mon, rot=(90, 0, 0))
    B('mon_stand', (0.06, 0.06, 0.4), (DESK[0], DESK[1] + 1.36, 0.95), black)
    # the cursor: a small white arrow just in front of the screen (keyed by the shots)
    me = bpy.data.meshes.new('cursor')
    s = 0.03
    me.from_pydata([(0, 0, 0), (0, 0, -s), (0.28 * s, 0, -0.75 * s), (0.7 * s, 0, -0.72 * s)], [], [(0, 1, 2), (0, 2, 3)])
    cur = C.link(bpy.data.objects.new('cursor', me))
    me.materials.append(K.emis_mat('cursor_white', (1, 1, 1), 6.0))
    cur.location = (DESK[0], DESK[1] + 1.296, 1.3)
    # typed text on the screen (one object per length, visibility keyed)
    typed = []
    msg = 'talkin through the screen'
    for n in range(1, len(msg) + 1):
        t = C.text(f'typed{n:02d}', msg[:n], (DESK[0] - 0.55, DESK[1] + 1.295, 1.02), size=0.045,
                   material=K.emis_mat('type_white', (1, 1, 1), 4.0), rot=(90, 0, 0), align='LEFT')
        t.hide_render = True
        typed.append(t)
    # the screen wall on the west, facing +X: 4 x 3 tiles
    tiles = []
    for k in range(12):
        r, c = divmod(k, 4)
        m = bpy.data.materials.new(f'stream{k}')
        m.use_nodes = True
        nt = m.node_tree
        nt.nodes.remove(nt.nodes['Principled BSDF'])
        im = nt.nodes.new('ShaderNodeTexImage')
        im.image = bpy.data.images.load(os.path.join(K.HERE, 'assets', f'stream_{k:02d}.png'), check_existing=True)
        em = nt.nodes.new('ShaderNodeEmission')
        em.inputs['Strength'].default_value = 2.0
        nt.links.new(im.outputs['Color'], em.inputs['Color'])
        nt.links.new(em.outputs[0], nt.nodes['Material Output'].inputs['Surface'])
        y, z = -2.0 + c * 1.02, 0.9 + r * 0.6
        B('tile_frame', (0.04, 1.0, 0.58), (-8.08, y, z), black)
        tiles.append(C.plane(f'tile{k}', 0.98, 0.552, (-8.055, y, z), m, rot=(90, 0, -90)))
    # floating stair along the east wall: 16 cantilevered treads rising toward +Y to the upper floor slot
    for i in range(16):
        B('tread', (1.3, 0.30, 0.07), (7.45, -2.6 + i * 0.30, 0.22 * (i + 1)), wood, bevel=0.005)

    # furniture, lamps
    C.ph('modern_arm_chair_01', (2.0, 3.2, 0), rot_z=200)
    C.ph('modern_coffee_table_01', (3.2, 2.6, 0))
    C.ph('sofa_03', (4.5, 0.3, 0), rot_z=180)
    C.ph('potted_plant_01', (-7.3, 4.4, 0), scale=1.3)
    lamp = bpy.data.lights.new('interior_fill', 'AREA')
    lamp.size, lamp.energy, lamp.color = 9.0, 420, (1, 1, 1)
    lo = C.link(bpy.data.objects.new('interior_fill', lamp))
    lo.location = (0, 0.5, 3.5)
    for k, (at, aim) in enumerate((((DESK[0] - 0.5, 6.6, 2.6), (DESK[0], DESK[1] - 0.2, 1.1)),
                                   ((-7.0, 6.4, 2.6), (-5.4, -0.6, 1.2)), ((6.0, 6.4, 3.0), (5.0, -1.5, 1.0)))):
        wl = bpy.data.lights.new(f'window_key{k}', 'AREA')       # daylight through the glass wall
        wl.shape, wl.size, wl.size_y = 'RECTANGLE', 3.2, 2.2
        wl.energy, wl.color = 1100, (1.0, 0.98, 0.95)
        wo = C.link(bpy.data.objects.new(f'window_key{k}', wl))
        wo.location = at
        wo.rotation_euler = (Vector(aim) - Vector(at)).to_track_quat('-Z', 'Y').to_euler()
    return scr, cur, typed, tiles


# ----------------------------------------------------------------------------- build
def build():
    sc = bpy.context.scene
    w = K.hdri('red_hill_curve', '8k', strength=1.0, rot_deg=ROT, light=1.0)
    # second plate for the sky shots, mixed in per shot
    nt = w.node_tree
    env2 = nt.nodes.new('ShaderNodeTexEnvironment')
    env2.image = bpy.data.images.load(os.path.join(K.PH, 'golden_gate_hills', 'golden_gate_hills_8k.exr'), check_existing=True)
    mp2 = nt.nodes.new('ShaderNodeMapping')
    mp2.inputs['Rotation'].default_value = (0, 0, math.radians(SKY_ROT))
    nt.links.new(nt.nodes['Texture Coordinate'].outputs['Generated'], mp2.inputs['Vector'])
    nt.links.new(mp2.outputs['Vector'], env2.inputs['Vector'])
    mix = nt.nodes.new('ShaderNodeMix')
    mix.name = 'skymix'
    mix.data_type = 'RGBA'
    nt.links.new(nt.nodes['env'].outputs['Color'], mix.inputs['A'])
    nt.links.new(env2.outputs['Color'], mix.inputs['B'])
    nt.links.new(mix.outputs['Result'], nt.nodes['tint'].inputs['A'])
    conc = K.ph_mat('concrete_wall_006', 0.45)
    floor = K.ph_mat('concrete_floor_worn_001', 0.35)
    asph = K.ph_mat('asphalt_02', 0.25)
    glass = bpy.data.materials.new('house_glass')
    glass.use_nodes = True
    gb = glass.node_tree.nodes['Principled BSDF']
    gb.inputs['Transmission Weight'].default_value = 1.0
    gb.inputs['Roughness'].default_value = 0.0
    gb.inputs['Base Color'].default_value = (0.9, 0.92, 0.92, 1)
    black = K.pbr('house_black', (0.012, 0.012, 0.013), 0.4, metal=0.5)
    dry = K.pbr('dry_grass', (0.20, 0.17, 0.10), 0.95, noise=0.35, noise_scale=3, bump=0.6)
    # hilltop: dry grass falling away beyond 30 m; the paved drive
    bm = bmesh.new()
    N, S = 90, 2.0
    g = {}
    for i in range(N + 1):
        for j in range(N + 1):
            x, y = -N * S / 2 + i * S, -N * S / 2 + j * S
            r = math.hypot(x, y)
            z = -0.03 - max(0.0, r - 28) ** 1.5 * 0.08 + 0.15 * math.sin(x * 0.3) * math.cos(y * 0.25) * min(1, r / 20)
            g[i, j] = bm.verts.new((x, y, z))
    for i in range(N):
        for j in range(N):
            bm.faces.new((g[i, j], g[i + 1, j], g[i + 1, j + 1], g[i, j + 1]))
    me = bpy.data.meshes.new('hilltop')
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    hill = C.link(bpy.data.objects.new('hilltop', me))
    me.materials.append(dry)
    C.box('drive', (7.0, 30.0, 0.06), (0.5, -18.0, 0.0), asph)
    C.box('court', (14.0, 8.0, 0.06), (0.0, -7.5, 0.005), asph)
    house(conc, floor, glass, black)
    for o in bpy.data.objects:                 # sun through the glass (no caustics in Cycles): glass casts no shadow
        if o.name.startswith(('glass', 'upper_slot', 'rail')) and o.type == 'MESH':
            o.visible_shadow = False
    scr, cur, typed, tiles = interior(floor, black)
    # palms: along the drive, in the garden behind the raking wall
    palms, fronds = {}, []
    for k, (p, h, ln) in enumerate((((5.2, -6.0, 0), 9.5, (0.5, -0.3)), ((5.4, -13.0, 0), 8.2, (0.3, 0.4)),
                                    ((-4.6, -11.5, 0), 10.5, (-0.6, 0.2)), ((-4.8, -18.0, 0), 8.8, (-0.3, -0.5)),
                                    (_wall_palm(-1.6, 10.0), 9.0, (0.4, 0.3)), (_wall_palm(1.4, 7.6), 7.4, (-0.2, 0.6)))):
        root, crown, frs = K.palm(f'palm{k}', p, h, ln, seed=k + 3)
        palms[k] = crown
        fronds += frs
    # the car
    car = gt_car.build('gt', (CAR_PARK[0], CAR_PARK[1], 0), CAR_PARK[2])
    car2 = gt_car.build('gt_far', (0, 0, 0), 0)
    road_mat = K.pbr('road_far', (0.05, 0.05, 0.05), 0.85, noise=0.2, noise_scale=0.5)
    path = aerial_site(dry, road_mat)
    # Zach
    a = K.zach_actor('noir')
    shots = edl.shots_of(SET)
    sel_sky = nt.nodes['skymix'].inputs['Factor']
    drl = car['drl'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength']
    for s in shots:
        f0, f1, act = s['f0'], s['f1'], s['act']
        x, y, h = PLACE.get(s['id'], ZDRIVE)
        a.key_place(f0, (x, y), h)
        if s['id'] in ('m30',):
            K.idle(a, f0, f1, head=(0, -4, 0), head1=(4, -24, 0), smile=0.2, seed=f0)
        elif s['id'] in ('m10',):
            K.idle(a, f0, f1, head=(0, 6, 0), smile=0.1, seed=f0, amp=0.8)
        else:
            K.idle(a, f0, f1, smile=0.15, seed=f0)
        sel_sky.default_value = 1.0 if s['id'] in ('m29', 'm30', 'm31') else 0.0
        sel_sky.keyframe_insert('default_value', frame=f0)
        drl.default_value = 5.0
        drl.keyframe_insert('default_value', frame=f0)
        # the car: parked unless it leaves (m21) or climbs the far road (m25)
        if 'car_away' in act:
            fa = edl.frame_of(edl.B(s['beat'] + 1))
            car['root'].location = (CAR_PARK[0], CAR_PARK[1], 0)
            car['root'].rotation_euler = (0, 0, math.radians(CAR_PARK[2]))
            car['root'].keyframe_insert('location', frame=f0)
            car['root'].keyframe_insert('rotation_euler', frame=f0)
            gt_car.drive(car, [(CAR_PARK[0], CAR_PARK[1]), (1.2, -20), (-1.0, -34), (-6.0, -46)], fa, f1)
        else:
            car['root'].location = (CAR_PARK[0], CAR_PARK[1], 0)
            car['root'].rotation_euler = (0, 0, math.radians(CAR_PARK[2]))
            car['root'].keyframe_insert('location', frame=f0)
            car['root'].keyframe_insert('rotation_euler', frame=f0)
        if 'aerial' in act:
            pts2 = [(p.x, p.y) for p in path]
            i0 = 40
            seg = pts2[i0:i0 + 10]
            car2['root'].location.z = path[i0].z
            gt_car.drive(car2, seg, f0, f1, ease_in=False)
            for k in car2['root'].animation_data.action.fcurves:
                pass
            zfc = None
            for f in range(f0, f1 + 1, 4):        # follow the road's height
                u = (f - f0) / max(1, f1 - f0)
                j = min(len(seg) - 1, int(u * (len(seg) - 1)))
                car2['root'].location.z = path[i0 + j].z
                car2['root'].keyframe_insert('location', index=2, frame=f)
        if 'cursor' in act:
            for f, (cx, cz) in ((f0, (-0.4, 1.38)), (f0 + 12, (0.1, 1.30)), (f0 + 20, (0.35, 1.18)), (f1, (0.38, 1.17))):
                if f <= f1:
                    cur.location = (DESK[0] + cx, DESK[1] + 1.296, cz)
                    cur.keyframe_insert('location', frame=f)
        if 'typing' in act:
            for n, t in enumerate(typed):
                fon = f0 + 4 + n * 1.4
                for f, hide in ((f0, True), (int(fon), False), (int(fon + 1.4) if n + 1 < len(typed) else f1 + 1, True)):
                    t.hide_render = hide
                    t.keyframe_insert('hide_render', frame=f)
        if 'palm_sway' in act or 'bird' in act or 'birds' in act or True:
            pass
        if 'bird' in act:      # one bird crosses the sun disc (m22) or the palms (x11)
            sd = sun_dir()
            mid = Vector((0, 7.6, 1.0)) + sd * 25 if s['id'] == 'm22' else Vector((4.0, -6.0, 10.5))
            dur = (f1 - f0) / 24
            side = Vector((sd.y, -sd.x, 0)).normalized()
            K.birds(1, mid + side * 12 + Vector((0, 0, -0.75)), 0.3, f0, f1, seed=f0,
                    drift=tuple(-side * 24 / max(0.5, dur)),
                    size=0.7, name=f'bird_{s["id"]}', speed=0.0)
        if 'birds' in act:
            K.birds(9, (0, 24, 14), 9.0, f0, f1, seed=f0, size=0.55, name=f'flock_{s["id"]}')
    for fc in a.root.animation_data.action.fcurves:          # Zach holds his place through each shot
        for k in fc.keyframe_points:
            k.interpolation = 'CONSTANT'
    K.sway(fronds, 1, edl.N_FRAMES, amp=3.5, period=3.2, step=4)
    for idb in (w.node_tree, car['drl'].node_tree):
        ad = idb.animation_data
        if ad and ad.action:
            for fc in ad.action.fcurves:
                for k in fc.keyframe_points:
                    k.interpolation = 'CONSTANT'

    sun = sun_dir()

    def points(s):
        sc.frame_set(s['f0'])
        bpy.context.view_layer.update()
        P = {}
        R = car['root'].matrix_world
        crown = palms[0]
        base = Vector((crown.x, crown.y, 0)) if s['id'] == 'm1' else Vector((crown.x, crown.y, 0))
        P['palm_top'] = crown + Vector((0, 0, 0.6))
        P['palm_cam'] = Vector((5.2, -6.0, 0)) + Vector((-1.1, -1.5, 0.35))   # at the trunk, looking up it
        wall = bpy.data.objects['garden_wall']
        nrm = wall.matrix_world.to_3x3() @ Vector((0, 1, 0))
        P['wall_shadow'] = wall.matrix_world @ Vector((0.5, 0.18, 0.15))
        P['wall_cam'] = P['wall_shadow'] + nrm * 3.6 + Vector((0.8, 0, -0.2))
        P['monitor'] = Vector((DESK[0] + 0.25, DESK[1] + 1.296, 1.22))
        if s['id'] in ('m7',):          # ECU: the cursor arriving on the wallet
            P['monitor'] = Vector((DESK[0] + 0.36, DESK[1] + 1.296, 1.17))
        if s['id'] in ('m27',):         # ECU: the text typing itself
            P['monitor'] = Vector((DESK[0] - 0.32, DESK[1] + 1.296, 1.03))
        P['mon_cam'] = Vector((DESK[0] - 0.9, DESK[1] + 0.2, 1.35))
        P['mon_cam2'] = Vector((DESK[0] + 0.05, DESK[1] + 0.85, 1.20))
        P['screens'] = Vector((-8.05, -0.5, 1.5))
        P['screens_cam'] = Vector((-5.2, -2.8, 1.1))
        P['screens_cam1'] = Vector((-5.2, 1.4, 1.1))
        P['stairs'] = Vector((7.45, 0.4, 1.4))
        P['stairs_cam'] = Vector((5.2, -2.9, 0.25))
        P['stairs_top'] = Vector((7.45, 2.4, 3.9))
        P['stairs_cam2'] = Vector((5.6, -2.5, 1.0))
        P['stairs_cam3'] = Vector((5.8, -2.2, 0.9))
        P['car_rear'] = R @ Vector((-2.32, 0.0, 0.70))
        ls = R.to_3x3().inverted() @ sun
        sy = 1.0 if ls.y > 0 else -1.0                 # pass on the sunny flank, high, raking light on the paint
        P['car_rear'] = R @ Vector((-2.15, 0.15 * sy, 0.66))        # the tail bar and the rear haunch
        P['car_cam0'] = R @ Vector((-3.75, 1.75 * sy, 1.05))
        P['car_cam1'] = R @ Vector((-3.95, 0.85 * sy, 0.95))
        P['car_light'] = R @ Vector((2.12, -0.56, 0.56))
        P['car_cam2'] = R @ Vector((2.9, -1.1, 0.62))
        P['car_cam3'] = R @ Vector((2.85, -0.4, 0.60))
        wl = bpy.data.objects.get('zach_gt_drive1')
        cw = R @ Vector((gt_car.AXLE_F, -gt_car.TRACK, gt_car.WHEEL_R))
        P['wheels'] = (wl.matrix_world.translation + cw) / 2 if wl else cw
        P['wheels_cam'] = P['wheels'] + Vector((-2.2, -1.6, -0.05))
        P['car_go'] = Vector((0.6, -26, 0.6))
        P['car_go_cam'] = Vector((-1.6, -8.0, 1.1))
        P['sun_cam'] = Vector((0, 7.6, 1.0))
        P['sun'] = P['sun_cam'] + sun * 60
        P['hands'] = K.bone_point(a, 'Bip01 R Hand', (0.05, 0, 0))
        P['hands_cam'] = P['hands'] + Vector((0.35, -0.55, 0.30))
        P['road'] = path[44]
        P['aerial_cam0'] = path[40] + Vector((-55, -45, 85))
        P['aerial_cam1'] = path[48] + Vector((-35, -50, 95))
        P['sky'] = Vector((0, 60, 55))
        P['sky_cam'] = Vector((0, 6.5, 1.3))
        P['sky_cam2'] = Vector((0.5, 6.0, 1.2))
        P['sky_cam3'] = Vector((0.5, 6.5, 4.0))
        P['wrist'] = centroid(bpy.data.objects['wd_bangle']) if 'wd_bangle' in bpy.data.objects else P['hands']
        P['wrist_cam'] = P['wrist'] + Vector((0.25, -0.25, 0.15))
        P['wrist_cam1'] = P['wrist'] + Vector((0.18, -0.28, 0.10))
        # m19: the Cuban links in hard sun (the noir sleeve hides the bangle)
        cub = bpy.data.objects['wd_cuban']
        dg = bpy.context.evaluated_depsgraph_get()
        e = cub.evaluated_get(dg)
        me = e.to_mesh()
        cp = [e.matrix_world @ v.co for v in me.vertices]
        e.to_mesh_clear()
        Rz = a.root.matrix_world.to_3x3()
        fwd = (Rz @ Vector((0, -1, 0))).normalized()
        low = sorted(cp, key=lambda p: p.z)[: max(1, len(cp) // 8)]
        P['cuban'] = sum(low, Vector()) / len(low)
        sx = Rz @ Vector((1, 0, 0))
        P['cuban_cam'] = P['cuban'] + fwd * 0.30 + sx * 0.10 + Vector((0, 0, 0.05))
        P['cuban_cam1'] = P['cuban'] + fwd * 0.30 - sx * 0.04 + Vector((0, 0, 0.07))
        return P
    sc.frame_set(1)
    return dict(actors={'zach': a}, points=points, shake=0.18)
