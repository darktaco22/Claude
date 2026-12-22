"""GOLD HOUR, the golf green at dusk (verse 1: "They said I wouldn't last", "Never touch a thing").

Plate: Poly Haven sunset_fairway (8k): the sun just under the horizon at +Y, a soft afterglow. Built near the lens: a
mown putting green with stripes and a fringe, the pin and flag, the cup, a ball that rolls into the cup by itself
(act 'putt'), and scanned grass blades around the ball's path for the low insert. Zach (costa) in the GT chair.
"""
import math
import os

import bmesh
import bpy
from mathutils import Vector

import wkit as K
import common as C
import edl

SET = 'golf'
ROT = float(os.environ.get('GOLF_ROT', 227.8))
HOME = (0.0, 0.0, 180)
PLACE = {'v27': (0.0, 0.0, 60), 'x9': (0.0, 0.0, 200)}
CUP = Vector((1.3, -1.6, 0.0))
BALL0 = Vector((-1.4, -3.4, 0.0214))


def green_mat():
    m = bpy.data.materials.new('green')
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    b.inputs['Roughness'].default_value = 0.9
    b.inputs['Specular IOR Level'].default_value = 0.25
    b.inputs['Sheen Weight'].default_value = 0.15
    b.inputs['Sheen Tint'].default_value = (0.55, 0.8, 0.4, 1)
    tc = nt.nodes.new('ShaderNodeTexCoord')
    # mowing stripes: bands 1.2 m wide, alternate light/dark
    wv = nt.nodes.new('ShaderNodeTexWave')
    wv.wave_type = 'BANDS'
    wv.bands_direction = 'X'
    wv.wave_profile = 'SAW'
    wv.inputs['Scale'].default_value = 0.4
    nt.links.new(tc.outputs['Object'], wv.inputs['Vector'])
    st = nt.nodes.new('ShaderNodeMath')
    st.operation = 'GREATER_THAN'
    st.inputs[1].default_value = 0.5
    nt.links.new(wv.outputs['Fac'], st.inputs[0])
    nz = nt.nodes.new('ShaderNodeTexNoise')
    nz.inputs['Scale'].default_value = 400.0
    nz.inputs['Detail'].default_value = 4.0
    nt.links.new(tc.outputs['Object'], nz.inputs['Vector'])
    big = nt.nodes.new('ShaderNodeTexNoise')
    big.inputs['Scale'].default_value = 0.6
    nt.links.new(tc.outputs['Object'], big.inputs['Vector'])
    c1 = nt.nodes.new('ShaderNodeMix')
    c1.data_type = 'RGBA'
    c1.inputs['A'].default_value = (0.045, 0.13, 0.022, 1)
    c1.inputs['B'].default_value = (0.075, 0.19, 0.035, 1)
    nt.links.new(st.outputs[0], c1.inputs['Factor'])
    c2 = nt.nodes.new('ShaderNodeMix')
    c2.data_type = 'RGBA'
    c2.blend_type = 'MULTIPLY'
    c2.inputs['Factor'].default_value = 0.35
    nt.links.new(c1.outputs['Result'], c2.inputs['A'])
    nt.links.new(nz.outputs['Color'], c2.inputs['B'])
    c3 = nt.nodes.new('ShaderNodeMix')
    c3.data_type = 'RGBA'
    c3.blend_type = 'OVERLAY'
    c3.inputs['Factor'].default_value = 0.25
    nt.links.new(c2.outputs['Result'], c3.inputs['A'])
    nt.links.new(big.outputs['Color'], c3.inputs['B'])
    nt.links.new(c3.outputs['Result'], b.inputs['Base Color'])
    bu = nt.nodes.new('ShaderNodeBump')
    bu.inputs['Strength'].default_value = 0.3
    nt.links.new(nz.outputs['Fac'], bu.inputs['Height'])
    nt.links.new(bu.outputs['Normal'], b.inputs['Normal'])
    return m


def ground(mat):
    """A gently rolling disc of green, 60 m across, sloping away from the camera side toward the plate's horizon."""
    bm = bmesh.new()
    nr, na = 60, 96
    rings = []
    for i in range(nr + 1):
        r = 30.0 * (i / nr) ** 1.6
        ring = []
        for j in range(na):
            a = 2 * math.pi * j / na
            x, y = r * math.cos(a), r * math.sin(a)
            z = 0.12 * math.sin(x * 0.25) * math.cos(y * 0.2) - 0.004 * r * r * 0.05 - (0.3 * (r / 30) ** 2)
            if r < 6:
                z *= r / 6
            ring.append(bm.verts.new((x, y, z)))
        rings.append(ring)
    centre = bm.verts.new((0, 0, 0))
    for j in range(na):
        bm.faces.new((centre, rings[0][j], rings[0][(j + 1) % na])) if False else None
    for a_, b_ in zip(rings, rings[1:]):
        for j in range(na):
            k = (j + 1) % na
            bm.faces.new((a_[j], a_[k], b_[k], b_[j]))
    bmesh.ops.delete(bm, geom=[centre], context='VERTS')
    bmesh.ops.contextual_create(bm, geom=rings[0])
    me = bpy.data.meshes.new('green')
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    o = C.link(bpy.data.objects.new('green', me))
    me.materials.append(mat)
    return o


def pin():
    white = K.pbr('pin_white', (0.85, 0.85, 0.82), 0.4)
    C.cyl('pin', 0.008, 2.2, (CUP.x, CUP.y, 1.1), white, verts=12)
    flag = K.pbr('flag', (0.75, 0.62, 0.34), 0.8)      # sand-coloured flag, no marks
    bm = bmesh.new()
    nx, nz = 16, 8
    g = {}
    for i in range(nx + 1):
        for j in range(nz + 1):
            x = 0.5 * i / nx
            g[i, j] = bm.verts.new((CUP.x + x, CUP.y + 0.04 * math.sin(i / nx * 5), 2.18 - 0.34 * j / nz))
    for i in range(nx):
        for j in range(nz):
            bm.faces.new((g[i, j], g[i + 1, j], g[i + 1, j + 1], g[i, j + 1]))
    me = bpy.data.meshes.new('flag')
    bm.to_mesh(me)
    bm.free()
    o = C.link(bpy.data.objects.new('flag', me))
    me.materials.append(flag)
    o.modifiers.new('sol', 'SOLIDIFY').thickness = 0.003
    # the cup: a dark disc and a white liner ring
    C.cyl('cup_hole', 0.054, 0.004, (CUP.x, CUP.y, 0.001), K.pbr('cup_dark', (0.005, 0.005, 0.005), 0.9), verts=40)
    C.cyl('cup_liner', 0.056, 0.006, (CUP.x, CUP.y, -0.002), white, verts=40)


def ball():
    m = K.pbr('ball', (0.9, 0.9, 0.88), 0.3, coat=0.4)
    nt = m.node_tree
    vo = nt.nodes.new('ShaderNodeTexVoronoi')
    vo.inputs['Scale'].default_value = 650.0
    tc = nt.nodes.new('ShaderNodeTexCoord')
    nt.links.new(tc.outputs['Object'], vo.inputs['Vector'])
    bu = nt.nodes.new('ShaderNodeBump')
    bu.inputs['Strength'].default_value = 0.18
    bu.inputs['Distance'].default_value = 0.0006
    bu.invert = True
    nt.links.new(vo.outputs['Distance'], bu.inputs['Height'])
    nt.links.new(bu.outputs['Normal'], nt.nodes['Principled BSDF'].inputs['Normal'])
    return C.sphere('ball', 0.0214, BALL0, m, seg=32)


def blades(around, n=9000, r=0.9, seed=3, near=None, near_n=0, near_r=(0.7, 0.35)):
    """Short mown grass blades near the ball path (the low insert sees the turf at 4 cm)."""
    import random
    rnd = random.Random(seed)
    bm = bmesh.new()
    for i in range(n + near_n):
        if i < n:
            u = rnd.random()
            # gaussian spread: density fades out with no visible patch edge
            p = around[0].lerp(around[1], u) + Vector((rnd.gauss(0, r * 0.6), rnd.gauss(0, r * 0.6), 0))
        else:
            p = Vector(near) + Vector((rnd.gauss(0, near_r[0] * 0.55), rnd.gauss(0, near_r[1] * 0.8), 0))
        h = rnd.uniform(0.004, 0.009)
        a = rnd.uniform(0, math.pi)
        dx, dy = math.cos(a) * 0.0012, math.sin(a) * 0.0012
        lean = Vector((rnd.uniform(-0.003, 0.003), rnd.uniform(-0.003, 0.003), 0))
        v1 = bm.verts.new((p.x - dx, p.y - dy, 0))
        v2 = bm.verts.new((p.x + dx, p.y + dy, 0))
        v3 = bm.verts.new(p + lean + Vector((0, 0, h)))
        bm.faces.new((v1, v2, v3))
    me = bpy.data.meshes.new('blades')
    bm.to_mesh(me)
    bm.free()
    o = C.link(bpy.data.objects.new('blades', me))
    me.materials.append(K.pbr('blade', (0.075, 0.19, 0.04), 0.75, noise=0.25, noise_scale=300))
    return o


def build():
    sc = bpy.context.scene
    K.hdri('sunset_fairway', '8k', strength=1.0, rot_deg=ROT, light=1.0)
    g = ground(green_mat())
    pin()
    bl = ball()
    blades((BALL0, CUP), n=60000, near=BALL0 + Vector((0.1, 0.05, 0)), near_n=90000)
    # the afterglow: a soft warm area light low over the horizon at +Y (the plate's sun has set)
    glow = bpy.data.lights.new('afterglow', 'AREA')
    glow.size, glow.energy, glow.color = 12.0, 2500, (1.0, 0.62, 0.38)
    go = C.link(bpy.data.objects.new('afterglow', glow))
    go.location = (0, 40, 3)
    go.rotation_euler = (Vector((0, 0, 1)) - go.location).to_track_quat('-Z', 'Y').to_euler()
    # a warm low key from the afterglow side (+Y): rims Zach for the frontal shots
    rim = C.sun(energy=2.2, rot=(90 - 5, 0, 180), color=(1.0, 0.58, 0.32), angle=2.0)
    a = K.zach_actor('costa')
    shots = edl.shots_of(SET)
    for s in shots:
        f0, f1 = s['f0'], s['f1']
        x, y, h = PLACE.get(s['id'], HOME)
        a.key_place(f0, (x, y), h)
        K.idle(a, f0, f1, smile=0.6 if s['id'] == 'v23' else 0.25, seed=f0)
        if 'putt' in s['act']:      # the ball sets off by itself, slows and drops in the cup
            fa = edl.frame_of(edl.B(s['beat'] + 0.5))
            fb = edl.frame_of(edl.B(s['beat'] + 3.2))
            for f in range(f0, f1 + 1):
                u = min(1.0, max(0.0, (f - fa) / max(1, fb - fa)))
                k = 1 - (1 - u) ** 2.2
                p = BALL0.lerp(CUP, k)
                if f > fb:
                    p = CUP + Vector((0, 0, -0.03))
                d = (CUP - BALL0)
                bl.location = (p.x, p.y, 0.0214 if f <= fb else -0.03)
                bl.rotation_euler = (-k * d.length / 0.0214 * math.cos(math.atan2(d.y, d.x)), k * d.length / 0.0214, 0)
                bl.keyframe_insert('location', frame=f)
                bl.keyframe_insert('rotation_euler', frame=f)
        else:
            bl.location = BALL0
            bl.keyframe_insert('location', frame=f0)
    for fc in a.root.animation_data.action.fcurves:
        for k in fc.keyframe_points:
            k.interpolation = 'CONSTANT'

    def points(s):
        sc.frame_set(s['f0'])
        P = {}
        P['ball'] = BALL0.copy()
        P['cup'] = CUP + Vector((0, 0, 0.02))
        P['ball_cam'] = BALL0 + Vector((-0.35, -0.25, 0.06))
        P['ball_cam1'] = BALL0 + Vector((0.4, -0.45, 0.08))
        return P
    return dict(actors={'zach': a}, points=points, shake=0.2)
