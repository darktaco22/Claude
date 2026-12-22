"""GOLD HOUR: a cliff-top villa terrace over the sea at sunset, and the room behind it (TREATMENT.md, verse 1).

Plate: Poly Haven venice_sunset (8k), the sun over the sea at +Y. Built near the lens: travertine terrace, a stone
balustrade at y = 3 that hides where the plate's ground would show, the villa wall at y = -5.5 with an arched door
into a plaster room (sheer curtains), fire bowl, lounge chairs, a marble side table (coin, vase), string lights,
lanterns, Zach (costa) in the GT chair with a tablet on an arm. Shot actions (edl act): dusk, night, lights_on,
roll, jet, coin_spin, live, texts, call, chip, look_up, out_terrace.
"""
import math
import os
import random

import bmesh
import bpy
from mathutils import Matrix, Quaternion, Vector

import wkit as K
import common as C
import edl

SET = 'terrace'
SUN_ROT = float(os.environ.get('TERRACE_ROT', 234.1))     # venice_sunset: sun at u = 0.600, elevation 3.2 deg
STONE = (0.66, 0.58, 0.47)
PLASTER = (0.74, 0.66, 0.55)

# where Zach is for each shot: (x, y, heading); heading 180 = facing the villa with the sun behind him
HOME = (0.0, 0.6, 180)
PLACE = {
    'v1': (-2.0, -7.2, 0), 'v6': (-2.0, -7.2, 0),               # inside, by the curtains, facing the light
    'v11': (-2.0, 1.4, 0),                                       # framed by the doorway, facing the sea
    'v4': (0.0, 1.7, 0), 'x14': (0.0, 1.7, 0),
    'v15': (0.0, 1.6, 90), 'v10': (0.4, 1.0, 150),
    'v18': (1.2, 0.2, 140), 'v16': (1.2, 0.2, 140), 'v17': (1.2, 0.2, 140),
    'v29': (0.0, 1.7, 0), 'v21': (0.0, 1.7, 20),
}
ROLL = {'v7': ((-3.2, 1.9), (-2.2, 1.9), 90), 'v8': ((-3.6, 1.9), (-2.0, 1.9), 90), 'g7': ((-3.2, 1.9), (-2.2, 1.9), 90)}


# ----------------------------------------------------------------------------- materials
def travertine():
    m = bpy.data.materials.new('travertine')
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    b.inputs['Roughness'].default_value = 0.5
    tc = nt.nodes.new('ShaderNodeTexCoord')
    br = nt.nodes.new('ShaderNodeTexBrick')
    br.inputs['Scale'].default_value = 1.0
    br.inputs['Mortar Size'].default_value = 0.006
    br.inputs['Brick Width'].default_value = 0.6
    br.inputs['Row Height'].default_value = 0.6
    br.offset = 0.0
    br.inputs['Color1'].default_value = (*STONE, 1)
    br.inputs['Color2'].default_value = (STONE[0] * 0.92, STONE[1] * 0.9, STONE[2] * 0.86, 1)
    br.inputs['Mortar'].default_value = (STONE[0] * 0.7, STONE[1] * 0.66, STONE[2] * 0.6, 1)
    nt.links.new(tc.outputs['Object'], br.inputs['Vector'])
    vein = nt.nodes.new('ShaderNodeTexNoise')
    vein.inputs['Scale'].default_value = 3.0
    vein.inputs['Detail'].default_value = 8.0
    vein.inputs['Distortion'].default_value = 1.5
    mp = nt.nodes.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (1, 4, 1)
    nt.links.new(tc.outputs['Object'], mp.inputs['Vector'])
    nt.links.new(mp.outputs['Vector'], vein.inputs['Vector'])
    mu = nt.nodes.new('ShaderNodeMix')
    mu.data_type = 'RGBA'
    mu.blend_type = 'MULTIPLY'
    mu.inputs['Factor'].default_value = 0.35
    nt.links.new(br.outputs['Color'], mu.inputs['A'])
    nt.links.new(vein.outputs['Color'], mu.inputs['B'])
    nt.links.new(mu.outputs['Result'], b.inputs['Base Color'])
    pits = nt.nodes.new('ShaderNodeTexVoronoi')
    pits.inputs['Scale'].default_value = 160.0
    nt.links.new(tc.outputs['Object'], pits.inputs['Vector'])
    bu = nt.nodes.new('ShaderNodeBump')
    bu.inputs['Strength'].default_value = 0.15
    nt.links.new(pits.outputs['Distance'], bu.inputs['Height'])
    hb = nt.nodes.new('ShaderNodeBump')
    hb.inputs['Strength'].default_value = 0.4
    hb.inputs['Distance'].default_value = 0.002
    nt.links.new(br.outputs['Fac'], hb.inputs['Height'])
    nt.links.new(bu.outputs['Normal'], hb.inputs['Normal'])
    nt.links.new(hb.outputs['Normal'], b.inputs['Normal'])
    return m


def marble():
    m = bpy.data.materials.new('marble')
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    b.inputs['Roughness'].default_value = 0.12
    b.inputs['Coat Weight'].default_value = 0.4
    tc = nt.nodes.new('ShaderNodeTexCoord')
    w = nt.nodes.new('ShaderNodeTexWave')
    w.inputs['Scale'].default_value = 3.0
    w.inputs['Distortion'].default_value = 12.0
    w.inputs['Detail'].default_value = 6.0
    nt.links.new(tc.outputs['Object'], w.inputs['Vector'])
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].position = 0.0
    ramp.color_ramp.elements[0].color = (0.45, 0.42, 0.40, 1)
    ramp.color_ramp.elements[1].position = 0.12
    ramp.color_ramp.elements[1].color = (0.86, 0.84, 0.80, 1)
    nt.links.new(w.outputs['Fac'], ramp.inputs['Fac'])
    nt.links.new(ramp.outputs['Color'], b.inputs['Base Color'])
    return m


def curtain_mat():
    m = bpy.data.materials.new('sheer')
    m.use_nodes = True
    nt = m.node_tree
    out = nt.nodes['Material Output']
    b = nt.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (0.9, 0.86, 0.78, 1)
    b.inputs['Roughness'].default_value = 0.8
    tl = nt.nodes.new('ShaderNodeBsdfTranslucent')
    tl.inputs['Color'].default_value = (1.0, 0.9, 0.75, 1)
    tr = nt.nodes.new('ShaderNodeBsdfTransparent')
    m1 = nt.nodes.new('ShaderNodeMixShader')
    m1.inputs[0].default_value = 0.55
    nt.links.new(b.outputs[0], m1.inputs[1])
    nt.links.new(tl.outputs[0], m1.inputs[2])
    m2 = nt.nodes.new('ShaderNodeMixShader')
    m2.inputs[0].default_value = 0.45
    nt.links.new(m1.outputs[0], m2.inputs[1])
    nt.links.new(tr.outputs[0], m2.inputs[2])
    nt.links.new(m2.outputs[0], out.inputs['Surface'])
    m.blend_method = 'HASHED'
    return m


# ----------------------------------------------------------------------------- geometry
def lathe(name, profile, seg=24, mat=None):
    """Turned shape from (r, z) points (a baluster, an urn)."""
    bm = bmesh.new()
    rings = []
    for r, z in profile:
        rings.append([bm.verts.new((math.cos(2 * math.pi * i / seg) * r, math.sin(2 * math.pi * i / seg) * r, z))
                      for i in range(seg)])
    for a, b_ in zip(rings, rings[1:]):
        for i in range(seg):
            j = (i + 1) % seg
            bm.faces.new((a[i], a[j], b_[j], b_[i]))
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    o = C.link(bpy.data.objects.new(name, me))
    if mat:
        me.materials.append(mat)
    return o


def balustrade(y, x0, x1, stone):
    C.box('bal_plinth', (x1 - x0, 0.36, 0.16), ((x0 + x1) / 2, y, 0.08), stone, bevel=0.01)
    C.box('bal_rail', (x1 - x0 + 0.1, 0.32, 0.11), ((x0 + x1) / 2, y, 0.975), stone, bevel=0.015)
    C.box('bal_rail2', (x1 - x0, 0.26, 0.05), ((x0 + x1) / 2, y, 0.895), stone, bevel=0.008)
    prof = [(0.06, 0.16), (0.07, 0.19), (0.05, 0.24), (0.06, 0.32), (0.085, 0.44), (0.09, 0.5), (0.07, 0.6),
            (0.045, 0.7), (0.04, 0.76), (0.055, 0.8), (0.07, 0.84), (0.07, 0.87)]
    proto = lathe('baluster', prof, 20, stone)
    n = int((x1 - x0) / 0.3)
    for i in range(n):
        o = proto if i == 0 else C.link(proto.copy())
        o.location = (x0 + 0.15 + i * 0.3, y, 0)
    for x in (x0, -4.0, 0.0, 4.0, x1):
        C.box('bal_post', (0.34, 0.38, 1.0), (x, y, 0.5), stone, bevel=0.012)


def villa(stone, plaster):
    """Wall at y = -5.5 facing +Y: an arched door (x -2.8..-1.2), two tall windows, cornice, shutters."""
    y, T, H = -5.5, 0.4, 6.0
    door = (-2.8, -1.2, 3.0)
    wins = [(1.0, 2.2, 0.9, 3.0), (3.6, 4.8, 0.9, 3.0), (-5.6, -4.4, 0.9, 3.0)]
    # wall pieces between openings (columns of wall), then lintels and sills
    xs = sorted([-8.0, 8.0, door[0], door[1]] + [w[0] for w in wins] + [w[1] for w in wins])
    opens = [(door[0], door[1], 0.0, door[2])] + [(a, b_, z0, z1) for a, b_, z0, z1 in wins]
    for a, b_ in zip(xs, xs[1:]):
        op = next((o for o in opens if abs(o[0] - a) < 1e-6 and abs(o[1] - b_) < 1e-6), None)
        if op is None:
            C.box('wall', (b_ - a, T, H), ((a + b_) / 2, y, H / 2), plaster)
        else:
            if op[2] > 0:
                C.box('wall_sill', (b_ - a, T, op[2]), ((a + b_) / 2, y, op[2] / 2), plaster)
            top = op[3] + (0.55 if op[2] == 0 else 0.0)
            C.box('wall_lintel', (b_ - a, T, H - top), ((a + b_) / 2, y, (H + top) / 2), plaster)
            # stone surround
            C.box('surround_l', (0.14, T + 0.06, op[3] - op[2]), (a - 0.07, y, (op[2] + op[3]) / 2), stone, bevel=0.01)
            C.box('surround_r', (0.14, T + 0.06, op[3] - op[2]), (b_ + 0.07, y, (op[2] + op[3]) / 2), stone, bevel=0.01)
            C.box('surround_t', (b_ - a + 0.28, T + 0.06, 0.16), ((a + b_) / 2, y, op[3] + 0.08), stone, bevel=0.01)
            if op[2] == 0:   # door: an arch filled with a fanlight above
                C.box('fan', (b_ - a, 0.05, 0.55), ((a + b_) / 2, y - 0.1, op[3] + 0.36),
                      K.pbr('fanlight', (0.05, 0.05, 0.05), 0.1, metal=0.8))
            else:
                C.box('sill_stone', (b_ - a + 0.24, T + 0.12, 0.08), ((a + b_) / 2, y + 0.04, op[2] - 0.04), stone, bevel=0.01)
                sh = K.pbr('shutter', (0.30, 0.33, 0.27), 0.6, noise=0.15, noise_scale=30)
                for sx, x in ((-1, a - 0.55), (1, b_ + 0.55)):
                    o = C.box('shutter', (0.62, 0.05, op[3] - op[2] - 0.06), (x, y + 0.24, (op[2] + op[3]) / 2), sh, bevel=0.005)
                    for k in range(14):
                        C.box('slat', (0.56, 0.02, 0.012), (x, y + 0.27, op[2] + 0.2 + k * (op[3] - op[2] - 0.4) / 13),
                              sh, rot=(30, 0, 0))
                gl = K.pbr('glass', (0.02, 0.025, 0.03), 0.02, metal=0.0, coat=1.0)
                C.box('pane', (b_ - a, 0.02, op[3] - op[2]), ((a + b_) / 2, y - 0.08, (op[2] + op[3]) / 2), gl)
    C.box('cornice', (16.4, T + 0.3, 0.25), (0, y + 0.1, H - 0.12), stone, bevel=0.03)
    C.box('base_band', (16.0, T + 0.06, 0.3), (0, y + 0.03, 0.15), stone, bevel=0.01)


def room(plaster, stone):
    """The room behind the door: y -5.7..-10.5, x -6..2, 3.6 high; polished stone floor; sheer curtains in the door."""
    floor = K.pbr('room_floor', (0.52, 0.46, 0.39), 0.18, coat=0.3, noise=0.12, noise_scale=3)
    C.box('room_floor', (8, 4.8, 0.05), (-2, -8.1, -0.025), floor)
    C.box('room_ceiling', (8, 4.8, 0.1), (-2, -8.1, 3.65), plaster)
    C.box('room_back', (8, 0.2, 3.7), (-2, -10.5, 1.85), plaster)
    C.box('room_w', (0.2, 4.8, 3.7), (-6, -8.1, 1.85), plaster)
    C.box('room_e', (0.2, 4.8, 3.7), (2, -8.1, 1.85), plaster)
    cm = curtain_mat()
    for k, (x0, x1) in enumerate(((-2.78, -2.05), (-1.95, -1.22))):
        bm = bmesh.new()
        nx, nz = 24, 30
        g = {}
        for i in range(nx + 1):
            for j in range(nz + 1):
                x = x0 + (x1 - x0) * i / nx
                z = 3.0 * j / nz
                dy = 0.035 * math.sin(i / nx * math.pi * 7 + k) + 0.05 * (1 - j / nz) * math.sin(i * 0.7 + k * 2)
                g[i, j] = bm.verts.new((x, -5.75 + dy, z))
        for i in range(nx):
            for j in range(nz):
                bm.faces.new((g[i, j], g[i + 1, j], g[i + 1, j + 1], g[i, j + 1]))
        me = bpy.data.meshes.new('curtain')
        bm.to_mesh(me)
        bm.free()
        for p in me.polygons:
            p.use_smooth = True
        o = C.link(bpy.data.objects.new(f'curtain{k}', me))
        me.materials.append(cm)
        o['sway'] = k
    # furniture
    C.ph('modern_arm_chair_01', (-4.4, -9.0, 0), rot_z=30)
    C.ph('coffee_table_round_01', (-3.6, -8.3, 0))
    C.ph('ceramic_vase_01', (-3.6, -8.3, 0.42), scale=0.9)
    lamp = bpy.data.lights.new('room_bounce', 'AREA')
    lamp.size, lamp.energy, lamp.color = 2.5, 120, (1.0, 0.82, 0.62)
    lo = C.link(bpy.data.objects.new('room_bounce', lamp))
    lo.location = (-2, -6.2, 3.4)
    lo.rotation_euler = (math.radians(30), 0, 0)


def fire(at):
    """Fire bowl flames: a few emissive flame cards with an animated noise mask (inserts are shot at f/2)."""
    m = bpy.data.materials.new('flame')
    m.use_nodes = True
    nt = m.node_tree
    out = nt.nodes['Material Output']
    nt.nodes.remove(nt.nodes['Principled BSDF'])
    tc = nt.nodes.new('ShaderNodeTexCoord')
    mp = nt.nodes.new('ShaderNodeMapping')
    nt.links.new(tc.outputs['Generated'], mp.inputs['Vector'])
    loc = mp.inputs['Location']
    for f, z in ((1, 0.0), (edl.N_FRAMES, -edl.N_FRAMES / 24 * 1.6)):
        loc.default_value = (0, z, 0)
        loc.keyframe_insert('default_value', frame=f)
    for fc in m.node_tree.animation_data.action.fcurves:
        for k in fc.keyframe_points:
            k.interpolation = 'LINEAR'
    nz = nt.nodes.new('ShaderNodeTexNoise')
    nz.inputs['Scale'].default_value = 4.0
    nz.inputs['Detail'].default_value = 6.0
    nz.inputs['Distortion'].default_value = 2.0
    nt.links.new(mp.outputs['Vector'], nz.inputs['Vector'])
    sep = nt.nodes.new('ShaderNodeSeparateXYZ')
    nt.links.new(tc.outputs['Generated'], sep.inputs['Vector'])
    # flame shape: wide at the base, a tongue above; noise eats the edges
    gx = nt.nodes.new('ShaderNodeMath')
    gx.operation = 'SUBTRACT'
    gx.inputs[1].default_value = 0.5
    nt.links.new(sep.outputs['X'], gx.inputs[0])
    ax = nt.nodes.new('ShaderNodeMath')
    ax.operation = 'ABSOLUTE'
    nt.links.new(gx.outputs[0], ax.inputs[0])
    wdt = nt.nodes.new('ShaderNodeMath')
    wdt.operation = 'MULTIPLY_ADD'
    wdt.inputs[1].default_value = -0.42
    wdt.inputs[2].default_value = 0.48
    nt.links.new(sep.outputs['Y'], wdt.inputs[0])
    sh = nt.nodes.new('ShaderNodeMath')
    sh.operation = 'SUBTRACT'
    nt.links.new(wdt.outputs[0], sh.inputs[0])
    nt.links.new(ax.outputs[0], sh.inputs[1])
    nn = nt.nodes.new('ShaderNodeMath')
    nn.operation = 'MULTIPLY_ADD'
    nn.inputs[1].default_value = 0.5
    nt.links.new(nz.outputs['Fac'], nn.inputs[0])
    nt.links.new(sh.outputs[0], nn.inputs[2])
    mask = nt.nodes.new('ShaderNodeMapRange')
    mask.inputs['From Min'].default_value, mask.inputs['From Max'].default_value = 0.22, 0.42
    nt.links.new(nn.outputs[0], mask.inputs['Value'])
    hot = nt.nodes.new('ShaderNodeValToRGB')
    hot.color_ramp.elements[0].color = (1.0, 0.18, 0.02, 1)
    hot.color_ramp.elements[1].color = (1.0, 0.58, 0.22, 1)
    nt.links.new(mask.outputs['Result'], hot.inputs['Fac'])
    em = nt.nodes.new('ShaderNodeEmission')
    em.inputs['Strength'].default_value = 7.0
    nt.links.new(hot.outputs['Color'], em.inputs['Color'])
    tr = nt.nodes.new('ShaderNodeBsdfTransparent')
    mx = nt.nodes.new('ShaderNodeMixShader')
    nt.links.new(mask.outputs['Result'], mx.inputs[0])
    nt.links.new(tr.outputs[0], mx.inputs[1])
    nt.links.new(em.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs['Surface'])
    m.blend_method = 'BLEND'
    cards = []
    for k in range(4):
        a = k * math.pi / 4
        o = C.plane(f'flame{k}', 0.5, 0.55, (at[0], at[1], at[2] + 0.27), m, rot=(90, 0, math.degrees(a)))
        o.visible_shadow = False
        cards.append(o)
    lt = bpy.data.lights.new('fire_light', 'POINT')
    lt.energy, lt.color, lt.shadow_soft_size = 140, (1.0, 0.45, 0.12), 0.25
    lo = C.link(bpy.data.objects.new('fire_light', lt))
    lo.location = (at[0], at[1], at[2] + 0.35)
    return cards, lo


def string_lights(stone):
    """Bulbs on sagging wires from the wall to lamp posts on the balustrade. Returns the bulb material (keyed)."""
    bulb = K.emis_mat('bulb', (1.0, 0.72, 0.4), 0.0)
    wire = K.pbr('wire', (0.01, 0.01, 0.01), 0.5)
    for x in (-6.0, -2.0, 2.0, 6.0):
        C.cyl('lamp_post', 0.035, 2.0, (x, 3.0, 2.0), K.pbr('iron', (0.02, 0.02, 0.02), 0.4, metal=0.6))
    for x in (-6.0, -2.0, 2.0, 6.0):
        a, b_ = Vector((x * 0.9, -5.3, 3.3)), Vector((x, 3.0, 2.95))
        n = 16
        pts = []
        for i in range(n + 1):
            u = i / n
            p = a.lerp(b_, u)
            p.z -= 0.55 * math.sin(math.pi * u)
            pts.append(p)
        cu = bpy.data.curves.new('wire', 'CURVE')
        cu.dimensions = '3D'
        cu.bevel_depth = 0.004
        sp = cu.splines.new('POLY')
        sp.points.add(len(pts) - 1)
        for i, p in enumerate(pts):
            sp.points[i].co = (*p, 1)
        o = C.link(bpy.data.objects.new('wire', cu))
        cu.materials.append(wire)
        for i in range(1, n):
            C.sphere('bulb', 0.035, pts[i] - Vector((0, 0, 0.06)), bulb, seg=12)
    return bulb


def tablet(a):
    """A tablet on a thin titanium arm from the chair's left armrest, screen facing Zach. Returns (screen obj, value
    node selecting the screen image)."""
    S = 0.52
    root = a.chair
    ti = bpy.data.materials.get('gt_titanium')
    arm = C.box('tab_arm', (0.015, 0.015, 0.30), (0.30, -0.33, S + 0.33), ti, rot=(-25, 0, 0))
    body = C.box('tab_body', (0.21, 0.012, 0.15), (0.24, -0.47, S + 0.50), K.pbr('tab_black', (0.01, 0.01, 0.012), 0.3),
                 rot=(-12, 0, 30), bevel=0.006)
    # screen images (made in build)
    m = bpy.data.materials.new('tab_screen')
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.remove(nt.nodes['Principled BSDF'])
    out = nt.nodes['Material Output']
    sel = nt.nodes.new('ShaderNodeValue')
    sel.name = 'screen_sel'
    uvc = nt.nodes.new('ShaderNodeTexCoord')
    flip = nt.nodes.new('ShaderNodeMapping')        # the plane is seen from its back: mirror u so text reads
    flip.inputs['Location'].default_value = (1, 0, 0)
    flip.inputs['Scale'].default_value = (-1, 1, 1)
    nt.links.new(uvc.outputs['UV'], flip.inputs['Vector'])
    last = None
    for i, nm in enumerate(('home', 'live', 'texts', 'call')):
        im = nt.nodes.new('ShaderNodeTexImage')
        im.image = bpy.data.images.load(os.path.join(K.HERE, 'assets', f'tab_{nm}.png'), check_existing=True)
        nt.links.new(flip.outputs['Vector'], im.inputs['Vector'])
        if last is None:
            last = im.outputs['Color']
            continue
        cmp = nt.nodes.new('ShaderNodeMath')
        cmp.operation = 'COMPARE'
        cmp.inputs[1].default_value = i
        cmp.inputs[2].default_value = 0.1
        nt.links.new(sel.outputs[0], cmp.inputs[0])
        mx = nt.nodes.new('ShaderNodeMix')
        mx.data_type = 'RGBA'
        nt.links.new(cmp.outputs[0], mx.inputs['Factor'])
        nt.links.new(last, mx.inputs['A'])
        nt.links.new(im.outputs['Color'], mx.inputs['B'])
        last = mx.outputs['Result']
    em = nt.nodes.new('ShaderNodeEmission')
    em.inputs['Strength'].default_value = 1.6
    nt.links.new(last, em.inputs['Color'])
    nt.links.new(em.outputs[0], out.inputs['Surface'])
    scr = C.plane('tab_screen', 0.195, 0.135, (0, 0, 0), m)
    scr.parent = body
    scr.location = (0, -0.0065, 0)
    scr.rotation_euler = (math.radians(90), 0, math.radians(180))
    for o in (arm, body):
        o.parent = root
        o.matrix_parent_inverse = root.matrix_world.inverted()
    return scr, sel


def coin(at, gold):
    """The DMR coin: a gold disc with raised letters both faces. Returns its pivot empty (spin it)."""
    piv = C.link(bpy.data.objects.new('coin_pivot', None))
    piv.location = at
    d = C.cyl('coin', 0.021, 0.0028, (0, 0, 0), gold, rot=(90, 0, 0), verts=64)
    d.modifiers.new('bev', 'BEVEL').width = 0.0006
    d.parent = piv
    d.location = (0, 0, 0.021)
    for side in (-1, 1):
        t = C.text('coin_dmr', 'DMR', (0, side * 0.0016, 0.021), size=0.012, material=gold,
                   rot=(90, 0, 0 if side < 0 else 180), font=C.font('Anton-Regular.ttf'), extrude=0.0004)
        t.parent = piv
    return piv


def jet(start, end, f0, f1):
    """A small airliner silhouette crossing the sky with a contrail."""
    dark = K.pbr('jet', (0.05, 0.05, 0.055), 0.4, metal=0.4)
    root = C.link(bpy.data.objects.new('jet', None))
    C.cyl('jet_body', 1.9, 32, (0, 0, 0), dark, rot=(0, 90, 0), verts=16).parent = root
    w = C.box('jet_wing', (6, 34, 0.5), (1, 0, 0), dark)
    w.parent = root
    C.box('jet_tail', (3.5, 10, 0.4), (14, 0, 0.5), dark).parent = root
    C.box('jet_fin', (4, 0.4, 6), (14, 0, 3), dark).parent = root
    trail = C.cyl('contrail', 0.9, 160, (95, 0, 0), K.emis_mat('contrail', (1.0, 0.85, 0.75), 0.6), rot=(0, 90, 0), verts=12)
    trail.parent = root
    d = Vector(end) - Vector(start)
    root.rotation_euler = (0, 0, math.atan2(d.y, d.x) + math.pi)
    for f, p in ((f0, start), (f1, end)):
        root.location = p
        root.keyframe_insert('location', frame=f)
    for fc in root.animation_data.action.fcurves:
        for k in fc.keyframe_points:
            k.interpolation = 'LINEAR'
    return root


# ----------------------------------------------------------------------------- build
def zach_points(a):
    """Named points on Zach (world, at the pose the set holds)."""
    bpy.context.view_layer.update()
    P = {}
    P['zach_head'] = K.bone_point(a, 'Bip01 Head', (0, 0, 0.06))
    def obj_c(name):
        o = bpy.data.objects[name]
        dg = bpy.context.evaluated_depsgraph_get()
        e = o.evaluated_get(dg)
        if o.type == 'MESH':
            me = e.to_mesh()
            pts = [e.matrix_world @ v.co for v in me.vertices]
            e.to_mesh_clear()
        else:
            pts = [o.matrix_world @ Vector(cn) for cn in o.bound_box]
        return sum(pts, Vector()) / len(pts), pts
    P['pendant'], _ = obj_c('wd_22')
    P['pendant'] = P['pendant'] + Vector((0, 0, 0.028))     # the medallion's face sits above its bound centre
    c, pts = obj_c('wd_tennis_stones')
    front = sorted(pts, key=lambda p: p.z)[: len(pts) // 6]
    P['chain'] = sum(front, Vector()) / len(front) + Vector((0, 0, 0.04))
    P['_tennis'] = pts
    P['wrist'], _ = obj_c('wd_bangle')
    P['wheel'] = bpy.data.objects['zach_gt_drive1'].matrix_world.translation.copy()
    P['tablet'] = bpy.data.objects['tab_screen'].matrix_world.translation.copy()
    return P


def local(a, v):
    """A vector in Zach's frame (x his left, y behind him, z up; he faces -Y) to world."""
    return a.root.matrix_world.to_3x3() @ Vector(v)


def build():
    sc = bpy.context.scene
    K.hdri('venice_sunset', '8k', strength=1.0, rot_deg=SUN_ROT, light=0.6)
    stone = K.pbr('limestone', STONE, 0.75, noise=0.12, noise_scale=6, bump=0.1)
    plaster = K.pbr('plaster', PLASTER, 0.9, noise=0.08, noise_scale=2.5, bump=0.06)
    C.box('terrace', (16, 9.5, 0.2), (0, -1.75, -0.1), travertine())
    balustrade(3.0, -8.0, 8.0, stone)
    villa(stone, plaster)
    room(plaster, stone)
    pit = C.ph('stone_fire_pit', (2.3, 0.7, 0), scale=1.0)
    cards, fl = fire((2.3, 0.7, 0.25))
    C.ph('modern_arm_chair_01', (3.3, 1.5, 0), rot_z=-120)
    C.ph('modern_arm_chair_01', (3.4, -0.3, 0), rot_z=-60)
    for x in (-7.0, -3.6, 0.2, 5.6):
        C.ph('potted_plant_02', (x, -4.9, 0), scale=1.4)
    # marble side table with the coin and a vase, at Zach's right
    mb = marble()
    C.cyl('side_top', 0.32, 0.03, (-0.95, 0.15, 0.6), mb, verts=48)
    C.cyl('side_stem', 0.05, 0.6, (-0.95, 0.15, 0.3), mb)
    C.cyl('side_foot', 0.22, 0.03, (-0.95, 0.15, 0.015), mb, verts=48)
    C.ph('brass_vase_03', (-1.08, 0.25, 0.615), scale=0.6)
    gold = K.pbr('coin_gold', (1.0, 0.74, 0.36), 0.18, metal=1.0)
    cp = coin(Vector((-0.86, 0.06, 0.615)), gold)
    import cine
    C.PROPS['coin'] = ((-0.86, 0.06, 0.0), 0.0)        # a focus target for the rack in v20
    cine.EYES['coin'] = 0.637
    bulb = string_lights(stone)
    for x, y in ((1.6, 1.8), (3.0, 0.1), (-3.5, -4.6), (-0.6, -4.6)):
        C.cyl('lantern', 0.08, 0.3, (x, y, 0.15), K.pbr('lantern_glass', (0.9, 0.8, 0.6), 0.1))
        C.sphere('lantern_glow', 0.04, (x, y, 0.16), bulb, seg=12)
    # sun lamp along the plate's sun (over the sea at +Y, 3 deg up)
    sun = C.sun(energy=4.0, rot=(90 - 6, 0, 180), color=(1.0, 0.66, 0.38), angle=1.2)
    # Zach
    a = K.zach_actor('costa')
    scr, sel = tablet(a)
    # per-shot place, pose, time of day
    shots = edl.shots_of(SET)
    W = sc.world.node_tree
    for s in shots:
        f0, f1 = s['f0'], s['f1']
        x, y, h = PLACE.get(s['id'], HOME)
        if s['id'] in ROLL:
            p0, p1, h = ROLL[s['id']]
            a.key_place(f0, p0, h)
            a.key_place(f1, p1, h)
        else:
            a.key_place(f0, (x, y), h)
        act = s['act']
        head = (0, 0, 0)
        if 'look_up' in act:
            K.idle(a, f0, f1, head=(0, -6, 0), head1=(8, -22, 0), smile=0.5, seed=f0)
        else:
            K.idle(a, f0, f1, head=head, smile=0.25 if s['id'] not in ('v23', 'o5') else 0.7, seed=f0)
        night = 'night' in act or s['beat'] >= 153 and s['beat'] < 160 or s['id'] in ('x2', 'x3', 'x5', 'g13')
        dusk = 'dusk' in act or 'lights_on' in act
        strength = 0.12 if night else (0.45 if dusk else 1.0)
        W.nodes['strength'].inputs[1].default_value = strength
        W.nodes['strength'].inputs[1].keyframe_insert('default_value', frame=f0)
        W.nodes['tint'].inputs['B'].default_value = (0.55, 0.62, 1.0, 1) if night else (1, 1, 1, 1)
        W.nodes['tint'].inputs['B'].keyframe_insert('default_value', frame=f0)
        sun.data.energy = 0.0 if night else (1.6 if dusk else 4.0)
        sun.data.keyframe_insert('energy', frame=f0)
        on = 14.0 if night else 0.0
        bs = bulb.node_tree.nodes['Principled BSDF'].inputs['Emission Strength']
        bs.default_value = on
        bs.keyframe_insert('default_value', frame=f0)
        if 'lights_on' in act:      # on the next beat, every light at once
            fon = edl.frame_of(edl.B(s['beat'] + 1))
            bs.default_value = 14.0
            bs.keyframe_insert('default_value', frame=fon)
        fl.data.energy = 140 if (night or dusk) else 60
        fl.data.keyframe_insert('energy', frame=f0)
        sel.outputs[0].default_value = {'live': 1, 'texts': 2, 'call': 3}.get(next((k for k in ('live', 'texts', 'call') if k in act), ''), 0)
        sel.outputs[0].keyframe_insert('default_value', frame=f0)
        if 'coin_spin' in act:
            for f in range(f0, f1 + 1, 2):
                t = (f - f0) / 24
                cp.rotation_euler = (math.radians(6 * math.sin(t * 9)), 0, t * 40.0 * (1 - 0.25 * t))
                cp.keyframe_insert('rotation_euler', frame=f)
        if 'jet' in act:
            jet((260, 340, 70), (-120, 330, 62), f0, f1)
    for ad in (W.animation_data, sun.data.animation_data, bulb.node_tree.animation_data, fl.data.animation_data,
               sel.id_data.animation_data):
        if ad and ad.action:
            for fc in ad.action.fcurves:
                if fc.data_path.startswith('nodes["fl') or 'Mapping' in fc.data_path:
                    continue
                for k in fc.keyframe_points:
                    k.interpolation = 'CONSTANT'
    for fc in a.root.animation_data.action.fcurves:          # Zach holds his place through each shot
        for k in fc.keyframe_points:
            roll = any(s['id'] in ROLL and s['f0'] == int(k.co[0]) for s in shots)
            k.interpolation = 'LINEAR' if roll else 'CONSTANT'
    # named points for the cameras: computed per shot at that shot's place
    def points(s):
        sc.frame_set(s['f0'])
        bpy.context.view_layer.update()
        P = zach_points(a)
        hd = P['zach_head']
        P['pend_cam'] = P['pendant'] + local(a, (0.06, -0.30, 0.03))
        P['pend_cam1'] = P['pendant'] + local(a, (-0.03, -0.26, 0.02))
        # v5: the side run of the tennis chain, low and against the sun (the sleeve hides the bangle)
        Rz = a.root.matrix_world.to_3x3()
        side = sorted(P['_tennis'], key=lambda p: -(Rz.inverted() @ (p - P['chain'])).x)[:40]
        P['chain_side'] = sum(side, Vector()) / len(side)
        P['chain_side_cam'] = P['chain_side'] + local(a, (-0.10, -0.26, -0.07))
        P['chain_side_cam1'] = P['chain_side'] + local(a, (-0.04, -0.27, -0.05))
        P['chain_low_cam'] = P['chain'] + local(a, (-0.20, -0.30, -0.12))   # v5: low, from his right, into the sun
        P['chain_low_cam1'] = P['chain'] + local(a, (-0.14, -0.33, -0.10))
        P['chain_cam'] = P['chain'] + local(a, (0.25, -0.42, 0.06))
        P['chain_cam1'] = P['chain'] + local(a, (0.15, -0.36, 0.04))
        P['wrist_cam'] = P['wrist'] + local(a, (0.12, -0.14, 0.22))
        P['wrist_cam1'] = P['wrist'] + local(a, (0.06, -0.17, 0.20))
        P['wheel_cam'] = P['wheel'] + local(a, (0.75, -0.5, 0.05))
        P['wheel_cam1'] = P['wheel'] + local(a, (0.7, -0.15, 0.08))
        if s['id'] in ROLL:   # the chair moves: aim at the wheel through the shot's motion
            sc.frame_set(s['f1'])
            bpy.context.view_layer.update()
            w1 = bpy.data.objects['zach_gt_drive1'].matrix_world.translation.copy()
            P['wheel_cam1'] = w1 + local(a, (0.75, -0.2, 0.05))
            sc.frame_set(s['f0'])
        P['tablet_cam'] = P['tablet'] + local(a, (-0.25, -0.45, 0.25))
        P['tablet_cam2'] = P['tablet'] + local(a, (-0.05, -0.2, 0.08))
        P['sky_jet'] = Vector((60, 335, 66))
        P['sky_cam'] = Vector((0.5, 1.6, 1.3))
        P['door_view'] = hd
        P['door_cam'] = Vector((-2.0, -9.6, 1.4))
        P['door_cam1'] = Vector((-2.0, -9.0, 1.35))
        P['fire'] = Vector((2.3, 0.7, 0.55))
        P['fire'] = Vector((2.3, 0.7, 0.45))
        P['fire_cam'] = P['fire'] + Vector((-0.95, -1.35, 0.32))      # far enough that the bowl and flames fit
        P['pend_fire_cam'] = P['pendant'] + (P['pendant'] - Vector((2.3, 0.7, 0.6))).normalized() * -0.0 + local(a, (0.08, -0.28, 0.02))
        P['coin'] = Vector((-0.86, 0.06, 0.64))
        P['coin_cam'] = Vector((-0.70, -0.20, 0.70))
        P['coin_cam2'] = Vector((-1.30, -0.22, 0.70))   # coin in the foreground, Zach behind it (rack)
        P['bird_cam'] = hd + Vector((0.1, 0.4, 5.5))
        P['bird_cam1'] = hd + Vector((0.1, 0.4, 7.5))
        return P
    sc.frame_set(1)
    return dict(actors={'zach': a}, points=points, shake=0.22)
