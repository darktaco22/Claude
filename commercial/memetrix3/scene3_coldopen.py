"""THE MEMETRIX III, 0. Cold open, the 3D half (SCRIPT.md 0, film 0:00-0:07). Builds W/coldopen.blend and
edl_coldopen.json.

    blender -b -P scene3_coldopen.py

Capitulation Street at night in the rain (street3, mode 'night'; rain streaks added here). Agent Jeanphil walks up
the east sidewalk and stops under a street lamp. A slow push-in: his black glasses frost white from the edges in.
Extreme close-up on a lens: in it, the Whale's eye opens. "Hello... again." (j00) - and every street lamp down the
block goes out, one after another, toward camera; the last one is his.
"""
import json
import math
import os
import random
import sys

import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, '..', 'tools'))
import choreo  # noqa: E402
import cine  # noqa: E402
import shots_raid  # noqa: E402
import shrine3  # noqa: E402

W = os.environ.get('W', os.path.expanduser('~/mx_work'))
OUT = os.path.join(W, 'coldopen.blend')
EDL = os.path.join(HERE, 'edl_coldopen.json')
VO = json.load(open(os.path.join(HERE, 'pack', 'vo', 'vo.json')))
FPS = 30

T_FROST = 2.9                                              # the frost creeps in from the edges
T_FROST1 = T_FROST + 1.3
T_EYE = T_FROST1 + 0.2                                     # the Whale's eye opens in the lens
T_J00 = T_EYE + 0.8                                        # "Hello... again."
T_OUT = T_J00 + 0.5                                        # the lamps start going out, far to near
DT_OUT = 0.13
choreo.MOVES['stand_idle'] = ('56_07', 22, 72, None, None)


def fr(t):
    return int(round(t * FPS)) + 1


bpy.ops.wm.open_mainfile(filepath=os.path.join(W, 'chars.blend'))
sc = bpy.context.scene
jean = bpy.data.objects['jeanphil_rig']
for ob in list(sc.objects):
    if ob is not jean and ob.parent is not jean:
        bpy.data.objects.remove(ob)
jean.animation_data_clear()
import street3  # noqa: E402
info = street3.build_street(mode='night', f0=1, f1=400)
c = info['c']
lamps = info['lamps']
# his lamp: the east-side one nearest y = 6
mine = min((p for p in lamps if p[1].location.x > 0), key=lambda p: abs(p[1].location.y - 6.0))
LAMP = mine[1].location.copy()
STOP = Vector((LAMP.x + 0.85, LAMP.y - 0.3, 0))           # on the sidewalk, just under the head
START = Vector((STOP.x + 0.1, STOP.y - 3.0, 0))
FACE_CAM = choreo.dir_yaw(Vector((0, 1, 0)))              # up the street, at the camera

# ------------------------------------------------------------------------------------------------- Jeanphil
import sys as _s  # noqa: E402
_s.path.insert(0, os.path.join(HERE, 'fights'))
import sellwall  # noqa: E402
J = choreo.Fighter(jean, 'jeanwhale')
J.play(0.0, 'walk', at=(START.x, START.y), face=FACE_CAM, speed=0.9)
t_arr = sellwall.run_to(J, 0.0, (START.x, START.y), STOP, move='walk', settle='stand_idle', face_end=FACE_CAM)
s = J.play(t_arr + 0.1, 'stand_idle', at=(STOP.x, STOP.y), face=FACE_CAM, speed=0.3, blend=0.5)
T1 = T_OUT + DT_OUT * 14 + 1.4
while s.t1 < T1 + 1.0:
    s = J.then('stand_idle', speed=0.3)
jean.animation_data_create()
jean.animation_data.action = J.bake(0.0, T1 + 1.0)
print('COLD Jeanphil stops at %.2f s' % t_arr)
jean_mesh = next(o for o in jean.children if o.type == 'MESH')
for o in [jean] + list(jean.children):
    for u in list(o.users_collection):
        u.objects.unlink(o)
    c.objects.link(o)
sc.frame_end = fr(T1) + 30
sc.render.fps = FPS

# his shades: black, then the frost grows in from each lens's edges (white, glowing)
shades = shrine3.jean_shades(jean, jean_mesh, c, glow_at=100000, f0=1, glow=0.0)
gm = shades.data.materials[0]
nt = gm.node_tree
b = nt.nodes['Principled BSDF']
ez, ex = 1.465, (-0.056, 0.048)


def mnode(op, a=None, bb=None, clamp=False):
    n = nt.nodes.new('ShaderNodeMath')
    n.operation = op
    n.use_clamp = clamp
    for i, v in ((0, a), (1, bb)):
        if isinstance(v, (int, float)):
            n.inputs[i].default_value = v
        elif v is not None:
            nt.links.new(v, n.inputs[i])
    return n


tc = nt.nodes.new('ShaderNodeTexCoord')
sep = nt.nodes.new('ShaderNodeSeparateXYZ')
nt.links.new(tc.outputs['Object'], sep.inputs[0])
ds = []
for cx in ex:                                             # max-norm distance from each lens centre, 1 at its rim
    dx = mnode('DIVIDE', mnode('ABSOLUTE', mnode('SUBTRACT', sep.outputs['X'], cx).outputs[0]).outputs[0], 0.03)
    dz = mnode('DIVIDE', mnode('ABSOLUTE', mnode('SUBTRACT', sep.outputs['Z'], ez).outputs[0]).outputs[0], 0.02)
    ds.append(mnode('MAXIMUM', dx.outputs[0], dz.outputs[0]))
d = mnode('MINIMUM', ds[0].outputs[0], ds[1].outputs[0])
nz = nt.nodes.new('ShaderNodeTexNoise')                    # ice crystals: a ragged front
nz.inputs['Scale'].default_value = 180.0
nz.inputs['Detail'].default_value = 6.0
nt.links.new(tc.outputs['Object'], nz.inputs['Vector'])
dn = mnode('MULTIPLY_ADD', nz.outputs['Fac'], 0.35)
nt.links.new(d.outputs[0], dn.inputs[2])
prog = nt.nodes.new('ShaderNodeValue')
prog.name = 'frost'
front = mnode('SUBTRACT', 1.25, prog.outputs[0])           # the front moves from the rim (1.25) to the centre (-0.2)
iced = mnode('GREATER_THAN', dn.outputs[0], front.outputs[0])
glow = mnode('MULTIPLY', iced.outputs[0], 7.0)
nt.links.new(glow.outputs[0], b.inputs['Emission Strength'])
mixc = nt.nodes.new('ShaderNodeMixRGB')
mixc.inputs['Color1'].default_value = (0.02, 0.02, 0.02, 1)
mixc.inputs['Color2'].default_value = (0.85, 0.92, 1.0, 1)
nt.links.new(iced.outputs[0], mixc.inputs['Fac'])
nt.links.new(mixc.outputs[0], b.inputs['Base Color'])
nt.links.new(mixc.outputs[0], b.inputs['Emission Color'])
if nt.animation_data:
    nt.animation_data_clear()
for t, v in ((0.0, 0.0), (T_FROST, 0.0), (T_FROST1, 1.45)):
    prog.outputs[0].default_value = v
    prog.outputs[0].keyframe_insert('default_value', frame=fr(t))
# the Whale's eye, opening in the left lens: a dark almond with a cold highlight
bpy.ops.mesh.primitive_circle_add(vertices=32, radius=1.0, fill_type='NGON')
eye = bpy.context.object
eye.name = 'whale_eye'
for u in list(eye.users_collection):
    u.objects.unlink(eye)
c.objects.link(eye)
em = bpy.data.materials.new('whale_eye')
em.use_nodes = True
eb = em.node_tree.nodes['Principled BSDF']
eb.inputs['Base Color'].default_value = (0.01, 0.015, 0.04, 1)
eb.inputs['Roughness'].default_value = 0.05
eye.data.materials.append(em)
eye.parent = shades
eye.rotation_euler = (math.pi / 2, 0, 0)                   # facing -y, out of the lens
yf = min(v.co.y for v in shades.data.vertices) - 0.0008
eye.location = (ex[0], yf, ez)
for t, sz in ((0.0, 0.0), (T_EYE, 0.0), (T_EYE + 0.5, 0.42)):
    eye.scale = (0.016, 0.016 * sz, 1.0)        # local y = world z after the tilt
    eye.keyframe_insert('scale', frame=fr(t))
eye.scale = (0.016, 0.0, 1.0)
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.0016, segments=12, ring_count=8)
hl = bpy.context.object
hl.name = 'whale_eye_glint'
for u in list(hl.users_collection):
    u.objects.unlink(hl)
c.objects.link(hl)
gl_m = bpy.data.materials.new('whale_glint')
gl_m.use_nodes = True
gl_m.node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value = (0.7, 0.85, 1.0, 1)
gl_m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 20.0
hl.data.materials.append(gl_m)
hl.parent = shades
hl.location = (ex[0] + 0.003, yf - 0.0006, ez + 0.002)
hl.hide_render = True
hl.keyframe_insert('hide_render', frame=1)
hl.hide_render = False
hl.keyframe_insert('hide_render', frame=fr(T_EYE + 0.35))

# ------------------------------------------------------------------------------------- the lamps go out
CAM_Y = STOP.y + 9.0
order = sorted([p for p in lamps if p[1].location.y < CAM_Y + 2], key=lambda p: p[1].location.y)
order = order[-15:]                                         # the 15 nearest the camera (far ones lost in rain)
t_last = T_OUT
bpy.ops.mesh.primitive_uv_sphere_add(radius=1.0, segments=16, ring_count=8, location=(0, 0, -80))
_b = bpy.context.object
bulb_me = _b.data
bm_ = bpy.data.materials.new('lamp_bulb')
bm_.use_nodes = True
bm_.node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value = (1.0, 0.62, 0.3, 1)
bm_.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 30.0
bulb_me.materials.append(bm_)
bpy.data.objects.remove(_b)
for k, (r, lo) in enumerate(order):
    t = T_OUT + k * DT_OUT
    e0 = lo.data.energy
    for tt, e in ((0.0, e0), (t, e0), (t + 0.03, e0 * 1.8), (t + 0.07, 0.0)):   # a last flare, then dark
        lo.data.energy = e
        lo.data.keyframe_insert('energy', frame=fr(tt))
    bulb = bpy.data.objects.new('lamp_bulb', bulb_me)       # the glowing glass under the head
    bulb.location = (lo.location.x, lo.location.y, lo.location.z + 0.05)
    bulb.scale = (0.22, 0.22, 0.07)
    c.objects.link(bulb)
    bulb.hide_render = False
    bulb.keyframe_insert('hide_render', frame=1)
    bulb.hide_render = True
    bulb.keyframe_insert('hide_render', frame=fr(t + 0.07))
    t_last = t
print('COLD lamps out from %.2f to %.2f (%d)' % (T_OUT, t_last, len(order)))

# ------------------------------------------------------------------------------------------------- rain
# two stacked slabs of thin streaks falling at 9 m/s and looping (deterministic at any frame: workers jump around)
import bmesh  # noqa: E402
rm = bpy.data.materials.new('rain')
rm.use_nodes = True
rb = rm.node_tree.nodes['Principled BSDF']
rb.inputs['Base Color'].default_value = (0.8, 0.85, 0.9, 1)
rb.inputs['Emission Color'].default_value = (0.75, 0.8, 0.9, 1)
rb.inputs['Emission Strength'].default_value = 0.3
rb.inputs['Alpha'].default_value = 0.35
rm.blend_method = 'BLEND'
SLAB = 12.0
rng = random.Random(7)
bm = bmesh.new()
for _ in range(5000):
    x = rng.uniform(STOP.x - 14, STOP.x + 3)
    y = rng.uniform(STOP.y - 12, STOP.y + 13)
    z = rng.uniform(0, SLAB)
    ln, w = rng.uniform(0.3, 0.55), 0.0028
    vs = [bm.verts.new(v) for v in ((x - w, y, z), (x + w, y, z), (x + w, y, z + ln), (x - w, y, z + ln))]
    bm.faces.new(vs)
    vs = [bm.verts.new(v) for v in ((x, y - w, z), (x, y + w, z), (x, y + w, z + ln), (x, y - w, z + ln))]
    bm.faces.new(vs)
rain_me = bpy.data.meshes.new('rain')
bm.to_mesh(rain_me)
bm.free()
rain_me.materials.append(rm)
FALL = SLAB / 9.0 * FPS                                    # frames to fall one slab
for k in range(2):
    ob = bpy.data.objects.new('rain_%d' % k, rain_me)
    c.objects.link(ob)
    ob.visible_shadow = False
    for f, z in ((1, SLAB * k), (1 + FALL, SLAB * (k - 1))):
        ob.location = (0, 0, z)
        ob.keyframe_insert('location', index=2, frame=f)
    fc = ob.animation_data.action.fcurves[0]
    for kp in fc.keyframe_points:
        kp.interpolation = 'LINEAR'
    fc.modifiers.new('CYCLES')                             # the slabs swap seamlessly at each wrap (same mesh)
    ob.cycles.use_motion_blur = False                      # (a wrap inside the shutter would smear 12 m)
sc.frame_set(1)

# --------------------------------------------------------------------------------------------------- render
cam = bpy.data.objects.new('film_cam', bpy.data.cameras.new('film_cam'))
sc.collection.objects.link(cam)
cam.data.clip_start, cam.data.clip_end = 0.01, 2500.0
sc.camera = cam
sc.render.engine = 'CYCLES'
sc.cycles.device = 'CPU'
sc.render.use_motion_blur = True
sc.render.motion_blur_shutter = 0.5
tracks = {}
for f in range(1, sc.frame_end + 1):
    sc.frame_set(f)
    h = jean.matrix_world @ jean.pose.bones[choreo.PRE + 'Hips'].head
    tracks.setdefault('jeanwhale', []).append([h.x, h.y, 0.0, 0.0])
sc.frame_set(fr(T_FROST1))
head = jean.matrix_world @ jean.pose.bones[choreo.PRE + 'Head'].head
lens = Vector((0, 0, 0))                                    # the left lens, averaged over the ECU
ecu = range(fr(T_EYE - 0.2), fr(T_J00 + 0.6) + 1)
for f in ecu:
    sc.frame_set(f)
    lens += shades.matrix_world @ Vector((ex[0], yf, ez)) / len(ecu)
print('COLD head', tuple(round(v, 3) for v in head), 'lens', tuple(round(v, 3) for v in lens))
SHOTS = [
    shots_raid.S('jeanwhale', 0.2, T_FROST - 0.3, cam_at=(STOP.x + 0.5, STOP.y + 4.6, 1.45),
                 cam_at1=(STOP.x + 0.4, STOP.y + 3.8, 1.5), look_at=(STOP.x, STOP.y - 0.6, 1.45), lens=35, fstop=2.8),        # he walks up, stops under the lamp
    shots_raid.S('jeanwhale', T_FROST - 0.3, T_EYE - 0.2,
                 cam_at=(lens.x - 0.05, lens.y + 1.2, lens.z - 0.02), cam_at1=(lens.x - 0.03, lens.y + 0.6, lens.z),
                 look_at=(head.x, head.y, lens.z - 0.03), lens=50, fstop=2.0),    # push in: the frost
    shots_raid.S('jeanwhale', T_EYE - 0.2, T_J00 + 0.6,
                 cam_at=(lens.x - 0.02, lens.y + 0.34, lens.z + 0.006), look_at=(lens.x + 0.02, lens.y, lens.z),
                 lens=85, fstop=8.0, focus=0.34),                                             # the eye opens in the lens
    shots_raid.S('jeanwhale', T_J00 + 0.6, T1, cam_at=(STOP.x - 2.6, CAM_Y + 3.0, 1.2),
                 look_at=(STOP.x - 2.0, STOP.y - 30.0, 3.0), lens=24, fstop=4.0),  # the lamps go out toward us
]
cine.EYES.update({'jeanwhale': 1.55})
cine.FRAME_SCALE = 1.0
sc.render.resolution_x, sc.render.resolution_y = 1920, 1080
shots = [dict(s, cam=dict(s['cam'], subject=s['subject'])) for s in SHOTS]
assert all(a['s1'] <= b['s0'] + 1e-6 for a, b in zip(shots, shots[1:])), 'shots out of order'
frames = shots_raid.film_frames(shots)
cues = [dict(id='j00', t=T_J00)]
hits = dict(stop=t_arr, frost=T_FROST, eye=T_EYE, out=T_OUT, out_dt=DT_OUT, out_n=len(order))
json.dump(dict(fps=24, scene_fps=30, shots=shots, frames=frames, tracks=tracks, eyes=dict(cine.EYES), frame_scale=1.0,
               cues=cues, hits=hits), open(EDL, 'w'))
print('EDL', EDL, 'film frames', len(frames), '(%.1f s)' % (len(frames) / 24))
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
print('SAVED', OUT)
