"""Zach's power chair as a Houston slab, built to fit the seated body so nothing clips.

    import slabchair
    slabchair.pose_legs(z)                              # calves forward onto the footplates (after zach.pose_seated)
    parts = slabchair.build(person_objs, rig)           # measures the dressed body, builds the chair around it

Candy-blue shell over metallic flake with a clear coat; chrome; swangas (wire wheels whose spokes poke out in a
cone) on whitewall tyres; tufted white leather seat and back; neon underglow; a popped trunk at the rear with a neon
DEAD MAN ROLLIN' sign and two speakers; a gold-knob joystick. Seat front faces -Y like the avatar. Returns the list
of chair objects, all children of an empty 'rv_chair' (move that to drive the chair: swangin', hops)."""
import math
import os
import sys

import bmesh
import bpy
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import zach  # noqa: E402

CANDY = (0.02, 0.10, 0.62)


# ----------------------------------------------------------------------------- materials
def candy_mat(name='rv_candy', colour=CANDY):
    """Candy paint: bright metallic flake base, a deeply tinted glossy clear coat on top, a hint of thin-film shift."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    b = n['Principled BSDF']
    b.inputs['Base Color'].default_value = (min(1, colour[0] * 2.2 + 0.05), min(1, colour[1] * 2.2 + 0.05),
                                            min(1, colour[2] * 1.4 + 0.1), 1)
    b.inputs['Metallic'].default_value = 1.0
    b.inputs['Roughness'].default_value = 0.32
    b.inputs['Coat Weight'].default_value = 1.0
    b.inputs['Coat Roughness'].default_value = 0.015
    b.inputs['Coat IOR'].default_value = 1.55
    b.inputs['Coat Tint'].default_value = (*colour, 1)
    b.inputs['Thin Film Thickness'].default_value = 260.0
    b.inputs['Thin Film IOR'].default_value = 1.4
    tc = n.new('ShaderNodeTexCoord')
    fl = n.new('ShaderNodeTexVoronoi')            # metal flake: each cell tilts the base normal a little
    fl.inputs['Scale'].default_value = 2600.0
    l.new(tc.outputs['Object'], fl.inputs['Vector'])
    bump = n.new('ShaderNodeBump')
    bump.inputs['Strength'].default_value = 0.25
    bump.inputs['Distance'].default_value = 0.0005
    l.new(fl.outputs['Distance'], bump.inputs['Height'])
    l.new(bump.outputs['Normal'], b.inputs['Normal'])
    return m


def chrome_mat(name='rv_chrome'):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (0.93, 0.93, 0.95, 1)
    b.inputs['Metallic'].default_value = 1.0
    b.inputs['Roughness'].default_value = 0.04
    return m


def plain(name, colour, rough=0.6, metal=0.0, emit=None, strength=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*colour, 1)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    if emit:
        b.inputs['Emission Color'].default_value = (*emit, 1)
        b.inputs['Emission Strength'].default_value = strength
    return m


def tufted_mat(name='rv_tuft', colour=(0.86, 0.85, 0.82)):
    """Diamond-stitched leather: two crossed wave bands make the diamond grid; the seams sink in (bump)."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    b = n['Principled BSDF']
    b.inputs['Base Color'].default_value = (*colour, 1)
    b.inputs['Roughness'].default_value = 0.38
    b.inputs['Coat Weight'].default_value = 0.3
    tc = n.new('ShaderNodeTexCoord')
    maxn = n.new('ShaderNodeMath')
    maxn.operation = 'MINIMUM'
    for k, rot in enumerate((45, -45)):
        mp = n.new('ShaderNodeMapping')
        mp.inputs['Rotation'].default_value = (math.radians(90), 0, math.radians(rot))
        l.new(tc.outputs['Object'], mp.inputs['Vector'])
        wv = n.new('ShaderNodeTexWave')
        wv.wave_type = 'BANDS'
        wv.wave_profile = 'SAW'
        wv.inputs['Scale'].default_value = 9.0
        l.new(mp.outputs['Vector'], wv.inputs['Vector'])
        sq = n.new('ShaderNodeMath')
        sq.operation = 'PINGPONG'
        sq.inputs[1].default_value = 0.5
        l.new(wv.outputs['Fac'], sq.inputs[0])
        l.new(sq.outputs[0], maxn.inputs[k])
    bump = n.new('ShaderNodeBump')
    bump.inputs['Strength'].default_value = 0.7
    bump.inputs['Distance'].default_value = 0.01
    l.new(maxn.outputs[0], bump.inputs['Height'])
    l.new(bump.outputs['Normal'], b.inputs['Normal'])
    return m


# ----------------------------------------------------------------------------- pose + measure
def pose_legs(z):
    """Calves forward and feet flat so the shoes rest on footplates in front of the base."""
    rig = z['rig']
    for s, sx in (('L', 1), ('R', -1)):
        zach.aim(rig, f'Bip01 {s} Calf', (0.03 * sx, -0.48, -1))
        zach.aim(rig, f'Bip01 {s} Foot', (0.06 * sx, -1, -0.05))
    bpy.context.view_layer.update()


def _verts(objs):
    dg = bpy.context.evaluated_depsgraph_get()
    out = []
    for o in objs:
        ev = o.evaluated_get(dg)
        me = ev.to_mesh()
        mw = ev.matrix_world
        out += [mw @ v.co for v in me.vertices]
        ev.to_mesh_clear()
    return out


def measure(person):
    V = _verts(person)
    m = {}
    under = [v for v in V if -0.32 < v.y < -0.02 and abs(v.x) < 0.2]
    m['seat_top'] = min(v.z for v in under)
    m['back'] = []                      # (z, rearmost y) bands for the backrest
    for z0 in [m['seat_top'] + 0.04 + 0.04 * i for i in range(20)]:
        band = [v for v in V if z0 - 0.02 < v.z < z0 + 0.02 and abs(v.x) < 0.17]
        if band:
            m['back'].append((z0, max(v.y for v in band)))
    m['top'] = max(v.z for v in V)
    side = [v for v in V if m['seat_top'] < v.z < m['seat_top'] + 0.3 and v.y > -0.35]
    m['half_w'] = max(abs(v.x) for v in side)
    shoes = [v for v in V if v.z < 0.16 and v.y < -0.3]
    m['shoe_min_z'] = min(v.z for v in shoes) if shoes else 0.08
    m['shoe_y'] = (min(v.y for v in shoes), max(v.y for v in shoes)) if shoes else (-0.75, -0.5)
    m['shoe_x'] = max(abs(v.x) for v in shoes) if shoes else 0.15
    legs = [v for v in V if 0.1 < v.z < m['seat_top'] - 0.02 and v.y < 0.0]
    m['leg_rear_y'] = max(v.y for v in legs) if legs else -0.3      # rearmost point of the calves (base must stay behind it)
    m['calf_x'] = max(abs(v.x) for v in legs) if legs else 0.16
    return m


# ----------------------------------------------------------------------------- geometry
class Kit:
    def __init__(self, root):
        self.root = root
        self.parts = []

    def obj(self, name, me, loc=(0, 0, 0), rot=(0, 0, 0), mat=None, smooth=True):
        o = bpy.data.objects.new(name, me)
        bpy.context.scene.collection.objects.link(o)
        o.location = loc
        o.rotation_euler = rot
        if mat:
            o.data.materials.append(mat)
        if smooth and o.type == 'MESH':
            for p in o.data.polygons:
                p.use_smooth = True
        o.parent = self.root
        self.parts.append(o)
        return o

    def box(self, name, size, loc, mat, bevel=0.02, rot=(0, 0, 0), seg=4):
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0)
        for v in bm.verts:
            v.co = Vector((v.co.x * size[0], v.co.y * size[1], v.co.z * size[2]))
        me = bpy.data.meshes.new(name)
        bm.to_mesh(me)
        bm.free()
        o = self.obj(name, me, loc, rot, mat)
        if bevel:
            b = o.modifiers.new('bev', 'BEVEL')
            b.width = bevel
            b.segments = seg
            b.limit_method = 'NONE'
        return o

    def cyl(self, name, r, depth, loc, mat, rot=(0, 0, 0), seg=40, r2=None, bevel=0.0):
        bm = bmesh.new()
        bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r if r2 is None else r2, depth=depth)
        me = bpy.data.meshes.new(name)
        bm.to_mesh(me)
        bm.free()
        o = self.obj(name, me, loc, rot, mat)
        if bevel:
            b = o.modifiers.new('bev', 'BEVEL')
            b.width = bevel
            b.segments = 3
            b.limit_method = 'ANGLE'
        return o

    def torus(self, name, R, r, loc, mat, rot=(0, 0, 0)):
        bm = bmesh.new()
        seg, rseg = 64, 12
        ring = []
        for i in range(seg):
            u = 2 * math.pi * i / seg
            row = []
            for k in range(rseg):
                v = 2 * math.pi * k / rseg
                row.append(bm.verts.new(((R + r * math.cos(v)) * math.cos(u), (R + r * math.cos(v)) * math.sin(u), r * math.sin(v))))
            ring.append(row)
        for i in range(seg):
            for k in range(rseg):
                bm.faces.new((ring[i][k], ring[(i + 1) % seg][k], ring[(i + 1) % seg][(k + 1) % rseg], ring[i][(k + 1) % rseg]))
        me = bpy.data.meshes.new(name)
        bm.to_mesh(me)
        bm.free()
        return self.obj(name, me, loc, rot, mat)

    def text(self, name, body, size, loc, rot, mat, font=None, extrude=0.002):
        tc = bpy.data.curves.new(name, 'FONT')
        tc.body = body
        tc.size = size
        tc.extrude = extrude
        tc.align_x = 'CENTER'
        tc.align_y = 'CENTER'
        if font and os.path.exists(font):
            tc.font = bpy.data.fonts.load(font, check_existing=True)
        return self.obj(name, tc, loc, rot, mat, smooth=False)


def swanga(k, name, centre, side, r_tyre=0.175, width=0.085, poke=0.10, mats=None):
    """Wire wheel with poking spokes (elbows) on a whitewall tyre. side = +1 wheel on +X (spokes poke +X)."""
    tyre_m, white_m, chrome_m = mats
    rot = (0, math.radians(90), 0)
    k.cyl(f'{name}_tyre', r_tyre, width, centre, tyre_m, rot, seg=64, bevel=0.022)
    # whitewall band on the outer sidewall
    k.torus(f'{name}_ww', r_tyre * 0.80, 0.009, Vector(centre) + Vector((side * width / 2, 0, 0)), white_m,
            (0, math.radians(90), 0))
    lip_r = r_tyre * 0.66
    k.torus(f'{name}_lip', lip_r, 0.007, Vector(centre) + Vector((side * (width / 2 + 0.004), 0, 0)), chrome_m,
            (0, math.radians(90), 0))
    k.cyl(f'{name}_dish', lip_r, 0.012, Vector(centre) + Vector((side * (width / 2 - 0.002), 0, 0)), chrome_m, rot, seg=48)
    # spokes: from the lip ring to the cone apex poking out
    apex = Vector(centre) + Vector((side * (width / 2 + poke), 0, 0))
    bm = bmesh.new()
    nsp = 30
    for i in range(nsp):
        a = 2 * math.pi * i / nsp + (0.06 if i % 2 else -0.06)
        p0 = Vector(centre) + Vector((side * (width / 2 + 0.006), math.cos(a) * lip_r * 0.92, math.sin(a) * lip_r * 0.92))
        p1 = apex + Vector((-side * 0.012, math.cos(a + 0.4) * 0.022, math.sin(a + 0.4) * 0.022))
        _rod(bm, p0, p1, 0.0024)
    me = bpy.data.meshes.new(f'{name}_spokes')
    bm.to_mesh(me)
    bm.free()
    k.obj(f'{name}_spokes', me, mat=chrome_m)
    # the knock-off cap on the tip: a chrome cone + a gold three-bar spinner
    k.cyl(f'{name}_cap', 0.032, 0.03, apex + Vector((-side * 0.004, 0, 0)), chrome_m, (0, math.radians(90 * side), 0), r2=0.016)
    k.box(f'{name}_spin', (0.006, 0.09, 0.012), apex + Vector((side * 0.008, 0, 0)), chrome_m, bevel=0.004)


def _rod(bm, a, b, r, seg=6):
    d = b - a
    L = d.length
    q = Vector((0, 0, 1)).rotation_difference(d.normalized())
    ring0, ring1 = [], []
    for i in range(seg):
        t = 2 * math.pi * i / seg
        o = q @ Vector((math.cos(t) * r, math.sin(t) * r, 0))
        ring0.append(bm.verts.new(a + o))
        ring1.append(bm.verts.new(b + o))
    for i in range(seg):
        j = (i + 1) % seg
        bm.faces.new((ring0[i], ring0[j], ring1[j], ring1[i]))


def build(person, rig=None, candy=CANDY):
    m = measure(person)
    root = bpy.data.objects.new('rv_chair', None)
    bpy.context.scene.collection.objects.link(root)
    k = Kit(root)
    candy_m = candy_mat('rv_candy', candy)
    chrome = chrome_mat()
    tuft = tufted_mat()
    tyre = plain('rv_tyre', (0.012, 0.012, 0.013), 0.7)
    white = plain('rv_whitewall', (0.9, 0.9, 0.88), 0.5)
    black = plain('rv_black', (0.015, 0.015, 0.018), 0.4)
    neon_b = plain('rv_neon_blue', (0.1, 0.5, 1.0), 0.3, emit=(0.15, 0.55, 1.0), strength=4.0)
    seat_top = m['seat_top'] - 0.006            # the cushion takes a few mm of the jeans (sitting contact)
    # --- seat cushion and pan
    front_y = -0.31                             # the thighs droop past here toward the knees
    rear_y = 0.02
    k.box('rv_cushion', (2 * m['half_w'] + 0.02, rear_y - front_y, 0.075), (0, (front_y + rear_y) / 2, seat_top - 0.0375),
          tuft, bevel=0.03)
    k.box('rv_seatpan', (2 * m['half_w'] - 0.02, rear_y - front_y - 0.04, 0.04), (0, (front_y + rear_y) / 2, seat_top - 0.095),
          candy_m, bevel=0.012)
    # --- backrest fitted to the back: plane through the rearmost points, tilted
    pts = [(z, y) for z, y in m['back'] if z < m['top'] - 0.30]
    zs = [p[0] for p in pts]
    z_lo, z_hi = seat_top + 0.02, max(zs) + 0.06
    tilt = math.atan2(max(p[1] for p in pts if p[0] > (z_lo + z_hi) / 2) - max(p[1] for p in pts if p[0] <= (z_lo + z_hi) / 2),
                      (z_hi - z_lo) / 2)
    y_face = max(p[1] - math.tan(tilt) * (p[0] - z_lo) for p in pts) + 0.006
    back_h = z_hi - z_lo
    back_t = 0.07
    centre = Vector((0, y_face + back_t / 2 + math.tan(tilt) * back_h / 2, z_lo + back_h / 2))
    k.box('rv_back', (2 * m['half_w'] - 0.02, back_t, back_h), centre, tuft, bevel=0.028, rot=(-tilt, 0, 0))
    shell_c = centre + Vector((0, back_t / 2 + 0.018, 0))
    k.box('rv_backshell', (2 * m['half_w'], 0.03, back_h + 0.03), shell_c, candy_m, bevel=0.012, rot=(-tilt, 0, 0))
    # headrest behind the head (head is the top 30 cm)
    head = [v for v in _verts(person[:1]) if v.z > m['top'] - 0.25 and abs(v.x) < 0.1]
    hy = max(v.y for v in head) + 0.012 if head else y_face + 0.05
    hz = min(v.z for v in head) + 0.09 if head else z_hi + 0.15
    k.box('rv_headrest', (0.27, 0.075, 0.15), (0, hy + 0.0375, hz), tuft, bevel=0.03)
    k.box('rv_headpost', (0.03, 0.03, max(0.05, hz - z_hi)), (0, hy + 0.06, (hz + z_hi) / 2 - 0.04), chrome, bevel=0.005)
    # headrest TV (2005!) on its back: a small screen facing +Y
    k.box('rv_htv', (0.17, 0.02, 0.1), (0, hy + 0.085, hz), black, bevel=0.006)
    k.box('rv_htv_scr', (0.15, 0.002, 0.083), (0, hy + 0.096, hz), plain('rv_tvglow', (0.05, 0.1, 0.2), 0.2,
                                                                       emit=(0.35, 0.6, 1.0), strength=1.2), bevel=0)
    # --- armrests outside the arms
    ax = m['half_w'] + 0.055
    for sx in (1, -1):
        k.box(f'rv_armpad{sx}', (0.075, 0.36, 0.05), (ax * sx, -0.17, seat_top + 0.2), tuft, bevel=0.02)
        k.box(f'rv_armpost{sx}', (0.035, 0.035, 0.2), (ax * sx, -0.06, seat_top + 0.08), chrome, bevel=0.006)
        k.box(f'rv_armtrim{sx}', (0.012, 0.34, 0.012), (ax * sx + sx * 0.04, -0.17, seat_top + 0.2), chrome, bevel=0.004)
    # joystick on the right (-X): chrome stalk, gold knob
    k.box('rv_joybox', (0.07, 0.1, 0.045), (-ax, -0.37, seat_top + 0.245), candy_m, bevel=0.01)
    k.cyl('rv_joystalk', 0.006, 0.05, (-ax, -0.38, seat_top + 0.29), chrome)
    gold = plain('rv_gold_knob', (1.0, 0.7, 0.28), 0.12, metal=1.0)
    knob = bpy.data.meshes.new('rv_knob')
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=14, radius=0.018)
    bm.to_mesh(knob)
    bm.free()
    k.obj('rv_knob', knob, (-ax, -0.38, seat_top + 0.322), mat=gold)
    # --- base: from behind the calves to the rear, low; candy shell with chrome trim
    base_front = m['leg_rear_y'] + 0.03
    base_rear = 0.42
    base_top = seat_top - 0.13
    k.box('rv_base', (0.56, base_rear - base_front, base_top - 0.09), (0, (base_front + base_rear) / 2, (base_top + 0.09) / 2),
          candy_m, bevel=0.04)
    k.box('rv_basetrim', (0.575, base_rear - base_front - 0.04, 0.012), (0, (base_front + base_rear) / 2, base_top - 0.03),
          chrome, bevel=0.005)
    k.box('rv_post', (0.12, 0.12, seat_top - 0.11 - base_top + 0.04), (0, -0.12, (seat_top - 0.11 + base_top) / 2), chrome, bevel=0.01)
    # neon underglow: an emissive tube loop just above the ground, plus a light that throws it on the floor
    for sx in (1, -1):
        k.box(f'rv_neon{sx}', (0.012, base_rear - base_front - 0.08, 0.012), (0.27 * sx, (base_front + base_rear) / 2, 0.085),
              neon_b, bevel=0.005)
    L = bpy.data.lights.new('rv_underglow', 'AREA')
    L.shape = 'RECTANGLE'
    L.size, L.size_y = 0.5, 0.6
    L.energy = 60
    L.color = (0.2, 0.5, 1.0)
    lo = k.obj('rv_underglow', L, (0, (base_front + base_rear) / 2, 0.07), smooth=False)
    lo.visible_camera = False
    # --- wheels: drive swangas at the middle, small chrome casters front and back
    mats = (tyre, white, chrome)
    for sx in (1, -1):
        swanga(k, f'rv_wheel{sx}', (sx * 0.33, 0.02, 0.175), sx, mats=mats)
        for cy in (base_front + 0.04, base_rear - 0.04):
            k.cyl(f'rv_caster{sx}_{cy:.2f}', 0.06, 0.04, (sx * 0.22, cy, 0.06), tyre, (0, math.radians(90), 0), bevel=0.01)
            k.cyl(f'rv_casterhub{sx}_{cy:.2f}', 0.035, 0.046, (sx * 0.22, cy, 0.06), chrome, (0, math.radians(90), 0))
    # --- footplates under the shoes, hangers outside the calves
    fy0, fy1 = m['shoe_y']
    fz = m['shoe_min_z'] - 0.012
    fp = plain('rv_diamondplate', (0.8, 0.8, 0.82), 0.18, metal=1.0)
    k.box('rv_footplate', (2 * m['shoe_x'] + 0.04, fy1 - fy0 + 0.04, 0.014), (0, (fy0 + fy1) / 2, fz), fp, bevel=0.004)
    hx = m['calf_x'] + 0.035
    for sx in (1, -1):
        top = Vector((hx * sx, front_y + 0.04, seat_top - 0.1))
        bot = Vector((hx * sx, (fy0 + fy1) / 2 + 0.03, fz))
        bm = bmesh.new()
        _rod(bm, top, bot, 0.012, seg=12)
        me = bpy.data.meshes.new(f'rv_hanger{sx}')
        bm.to_mesh(me)
        bm.free()
        k.obj(f'rv_hanger{sx}', me, mat=chrome)
    # --- popped trunk on the back: box, lid open, neon sign on the lid, two speakers
    tr_y0, tr_y1 = base_rear - 0.10, base_rear + 0.16
    tr_z0, tr_z1 = base_top - 0.02, base_top + 0.22
    k.box('rv_trunk', (0.5, tr_y1 - tr_y0, tr_z1 - tr_z0), (0, (tr_y0 + tr_y1) / 2, (tr_z0 + tr_z1) / 2), candy_m, bevel=0.015)
    k.box('rv_trunk_in', (0.46, 0.005, tr_z1 - tr_z0 - 0.04), (0, tr_y1 + 0.001, (tr_z0 + tr_z1) / 2), black, bevel=0)
    for sx in (1, -1):
        k.cyl(f'rv_spk{sx}', 0.075, 0.01, (sx * 0.12, tr_y1 + 0.006, (tr_z0 + tr_z1) / 2), chrome, (math.radians(90), 0, 0), r2=0.06)
        k.cyl(f'rv_spkcone{sx}', 0.062, 0.03, (sx * 0.12, tr_y1 + 0.004, (tr_z0 + tr_z1) / 2), black, (math.radians(90), 0, 0), r2=0.02)
    # lid hinged on the top-front edge, swung up and back 70 degrees; sign on its underside faces back and down
    lid_len = tr_y1 - tr_y0 + 0.03
    hinge = Vector((0, tr_y0, tr_z1))
    lid_ang = math.radians(75)
    lid_dir = Vector((0, math.cos(lid_ang), math.sin(lid_ang)))
    lid_c = hinge + lid_dir * (lid_len / 2)
    k.box('rv_lid', (0.52, lid_len, 0.02), lid_c, candy_m, bevel=0.008, rot=(lid_ang, 0, 0))
    under = Vector((0, math.sin(lid_ang), -math.cos(lid_ang)))       # the lid's underside normal (faces back/down)
    k.box('rv_lid_in', (0.48, lid_len - 0.03, 0.003), lid_c + under * 0.012, black, bevel=0, rot=(lid_ang, 0, 0))
    neon_p = plain('rv_neon_pink', (1.0, 0.3, 0.7), 0.3, emit=(1.0, 0.2, 0.65), strength=18.0)
    neon_s = plain('rv_neon_sign_b', (0.1, 0.5, 1.0), 0.3, emit=(0.15, 0.55, 1.0), strength=18.0)
    font = '/root/zach_work/fonts/Anton-Regular.ttf'
    # text on the underside, read from behind: local X -> world -X, local Z (face) -> under, local Y -> up the lid
    t_rot = Matrix((Vector((-1, 0, 0)), lid_dir, under)).transposed().to_euler()
    k.text('rv_sign1', 'DEAD MAN', 0.075, lid_c + under * 0.016 + lid_dir * 0.055, t_rot, neon_p, font, 0.003)
    k.text('rv_sign2', "ROLLIN'", 0.09, lid_c + under * 0.016 - lid_dir * 0.045, t_rot, neon_s, font, 0.003)
    L2 = bpy.data.lights.new('rv_trunkglow', 'POINT')
    L2.energy = 15
    L2.color = (1.0, 0.4, 0.8)
    L2.shadow_soft_size = 0.1
    lg = k.obj('rv_trunkglow', L2, tuple(lid_c + under * 0.15), smooth=False)
    lg.visible_camera = False
    root['fit'] = {k2: (v if not isinstance(v, list) else None) for k2, v in m.items()}
    return [o for o in k.parts]
