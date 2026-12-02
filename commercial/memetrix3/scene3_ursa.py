"""THE MEMETRIX III, sequence 2 finale: Ursazilla and the candle flight (SCRIPT.md 2, after "Still. Here.").
Builds W/ursa.blend and edl_ursa.json (same format as the raid/roof EDLs).

    blender -b -P scene3_ursa.py

The train stands still at the origin, roof at z = 0, and the city streams past along -y at SPEED (sets3.build_maglev_run),
so everything that belongs to the city (Ursazilla included) is keyed moving at -SPEED.
Beats (scene seconds):
  0.0  Ursazilla, a 40 m armoured bear standing in the street beside the guideway far ahead, paw raised
  T_SLAM  the paw slams down across the guideway (the train is heading straight into it)
  m31 "Slerf. Faster." / s31 "...This... IS... faster." over Anon and Michi on the roof
  T_JUMP  Anon jumps, lights the green candle (ep 2's chart candle) and flies at the SELL visor, flying-kick pose
  T_HIT   the visor explodes into red glass (slow motion); the giant topples backwards away from the track
  the train blasts through the gap under the falling arm.
"""
import json
import math
import os
import sys

import bpy
from mathutils import Matrix, Quaternion, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, '..', 'tools'))
sys.path.insert(0, os.path.join(HERE, '..', 'memetrix'))
import bears  # noqa: E402
import bots  # noqa: E402
import choreo  # noqa: E402
import cine  # noqa: E402
import sets3  # noqa: E402
import shots_raid  # noqa: E402

W = os.environ.get('W', os.path.expanduser('~/mx_work'))
OUT = os.path.join(W, 'ursa.blend')
EDL = os.path.join(HERE, 'edl_ursa.json')
VO = json.load(open(os.path.join(HERE, 'pack', 'vo', 'vo.json')))
FPS = 30
SPEED = 45.0
ROOF_H = 0.12 + 3.1
STREET_Z = -ROOF_H - 9.0
URSA_X, URSA_H = 9.5, 34.0
T_SLAM, T_JUMP, T_HIT = 2.0, 4.2, 5.6
T1 = 9.5
PAW_OVER = (-1.0, 3.0)          # the paw's target over the guideway: x, z (relative to the bear's own y)


def fr(t):
    return int(round(t * FPS)) + 1


# --------------------------------------------------------------------------- world
bpy.ops.wm.open_mainfile(filepath='/root/mx_work/chars.blend')
sc = bpy.context.scene
keep = [bpy.data.objects['zcat_rig'], bpy.data.objects['michi_rig']]
for ob in list(sc.objects):
    if ob not in keep and ob.parent not in keep:
        bpy.data.objects.remove(ob)
for a in keep:
    a.animation_data_clear()
anon, michi = keep
info = sets3.build_maglev_run(origin=(0, 0, -ROOF_H), speed=SPEED, f0=1, f1=fr(T1) + 30)
# thinner fog here: Ursazilla stands 90-300 m off and the roof-fight density (0.0055) swallowed it whole
for n in bpy.data.materials['city_fog'].node_tree.nodes:
    if n.type == 'MATH' and n.operation == 'MULTIPLY' and abs(n.inputs[1].default_value - 0.0055) < 1e-6:
        n.inputs[1].default_value = 0.0018


def bake_clip(arm, keys, name):
    """keys: [(t0, t1, move, mode)] mode 'play' (clip time = scene time from t0) or 'hold' (strike frame held).
    Bone rotations only, in place (the object carries the travel)."""
    act = bpy.data.actions.new(name)
    hb = arm.data.bones[choreo.PRE + 'Hips']
    fcs, prev = {}, {}

    def put(path, i, grp, f, v):
        k = (path, i)
        if k not in fcs:
            fcs[k] = act.fcurves.new(path, index=i, action_group=grp)
        fcs[k].keyframe_points.insert(f, v, options={'FAST'})
    for f in range(1, fr(T1) + 1):
        t = (f - 1) / FPS
        seg = next((k for k in keys if k[0] <= t < k[1]), keys[-1])
        c = choreo.clip(arm, seg[2])
        i = (c.strike or c.n - 1) if seg[3] == 'hold' else min(c.n - 1, int((t - seg[0]) * FPS))
        hr, hp, loc = c.at(i)
        vals = dict(loc)
        vals[hb.name] = (hb.matrix_local.to_3x3().inverted() @ hr).to_quaternion()
        for k, v in vals.items():
            if k not in arm.pose.bones:
                continue
            if k in prev and prev[k].dot(v) < 0:
                v = -v
            prev[k] = v
            for j in range(4):
                put('pose.bones["%s"].rotation_quaternion' % k, j, k, f, v[j])
        lw = hb.matrix_local.to_3x3().inverted() @ (Vector((hb.head_local.x, hb.head_local.y, hp.z)) - hb.head_local)
        for j in range(3):
            put('pose.bones["%s"].location' % hb.name, j, hb.name, f, lw[j])
    for c_ in act.fcurves:
        c_.update()
    arm.animation_data_create()
    arm.animation_data.action = act
    for pb in arm.pose.bones:
        pb.rotation_mode = 'QUATERNION'


# --------------------------------------------------------------------------- Ursazilla
Y_SLAM = 250.0                                   # how far ahead the paw comes down: still ~90 m ahead at the hit
y0 = Y_SLAM + SPEED * T_SLAM                     # its y at t = 0 (it scrolls toward the train with the city)
ursa, umesh = bears.import_bear((URSA_X, y0, STREET_Z), -math.pi / 2, height=URSA_H, name='ursa')
ursa.rotation_mode = 'XYZ'
# the visor faces become their own object: it is what explodes
vis_idx = next(i for i, m in enumerate(umesh.data.materials) if m and m.name.startswith('sell_visor'))
for o in bpy.context.selected_objects:
    o.select_set(False)
bpy.context.view_layer.objects.active = umesh
umesh.select_set(True)
bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='DESELECT')
umesh.active_material_index = vis_idx
bpy.ops.object.material_slot_select()
bpy.ops.mesh.separate(type='SELECTED')
bpy.ops.object.mode_set(mode='OBJECT')
visor = next(o for o in bpy.context.selected_objects if o is not umesh)
visor.name = 'ursa_visor'
# pose: guard idle, then the slam; the left arm aims at a point over the rails on the slam
for pb in ursa.pose.bones:
    pb.rotation_mode = 'QUATERNION'
bake_clip(ursa, [(0.0, T_SLAM - 0.6, 'guard', 'play'), (T_SLAM - 0.6, T1, 'haymaker', 'play')], 'ursa:act')


def aim_keys(arm, chain, target_of_t, f0, f1, weight_of_t):
    """Overlay: bend `chain` bones so they point at target(t) (world), blended by weight(t); keyed every frame."""
    act = arm.animation_data.action
    for f in range(f0, f1 + 1):
        t = (f - 1) / FPS
        sc.frame_set(f)
        w = weight_of_t(t)
        if w <= 0:
            continue
        tgt = arm.matrix_world.inverted() @ Vector(target_of_t(t))
        for bn, bw in chain:
            pb = arm.pose.bones[choreo.PRE + bn]
            bpy.context.view_layer.update()
            m = pb.matrix.copy()
            y = (m.to_3x3() @ Vector((0, 1, 0))).normalized()
            d = (tgt - m.translation).normalized()
            q = Quaternion().slerp(y.rotation_difference(d), w * bw)
            rm = q.to_matrix().to_4x4()
            pb.matrix = Matrix.Translation(m.translation) @ rm @ Matrix.Translation(-m.translation) @ m
            bpy.context.view_layer.update()
            pb.keyframe_insert('rotation_quaternion', frame=f)


def paw_target(t):
    y = y0 - SPEED * t
    return (PAW_OVER[0], y - 8.0, PAW_OVER[1] + max(0.0, (T_SLAM - t)) * 14.0)    # raised high, then down on the beam


def paw_w(t):
    return min(1.0, max(0.0, (t - (T_SLAM - 1.2)) / 0.6)) * (1.0 if t < T_HIT else max(0.0, 1 - (t - T_HIT) / 1.2))


# travel with the city; topple backwards (away from the track) after the hit, slow at first like a falling tower
for f in range(1, fr(T1) + 1):
    t = (f - 1) / FPS
    ursa.location = (URSA_X, y0 - SPEED * t, STREET_Z)
    u = max(0.0, t - T_HIT)
    # (euler XYZ: the tilt about local X happens before the yaw; -X tilt + yaw -90 deg = falling toward world +x)
    ursa.rotation_euler = (-min(math.radians(80), 0.2 * u * u), 0.0, -math.pi / 2 + ursa.get('rz0', 0.0))
    ursa.keyframe_insert('location', frame=f)
    ursa.keyframe_insert('rotation_euler', frame=f)
aim_keys(ursa, (('Spine1', 0.3), ('Spine2', 0.3), ('LeftArm', 1.0), ('LeftForeArm', 1.0), ('LeftHand', 1.0)),
         paw_target, fr(T_SLAM - 1.3), fr(T_HIT + 1.3), paw_w)     # it leans into the reach

# --------------------------------------------------------------------------- Anon and Michi on the roof
ANON_AT, MICHI_AT = Vector((0.2, -1.0, 0.0)), Vector((-0.5, -2.6, 0.0))
for a in (anon, michi):
    a.rotation_mode = 'XYZ'
anon.location, michi.location = ANON_AT, MICHI_AT
anon.rotation_euler.z = michi.rotation_euler.z = math.pi          # facing the nose (+y)
bake_clip(michi, [(0.0, T1, 'guard', 'play')], 'michi:act')
bake_clip(anon, [(0.0, T_JUMP, 'guard', 'play'), (T_JUMP, T_JUMP + 0.35, 'flying_kick', 'play'),
                 (T_JUMP + 0.35, T1, 'flying_kick', 'hold')], 'anon:act')
# the visor's world position at the hit (it scrolls) -> the flight path: a jump, then a straight green streak
sc.frame_set(fr(T_HIT))
_ev = visor.evaluated_get(bpy.context.evaluated_depsgraph_get())        # deformed (it leans): not the rest pose
vis_hit = sum((_ev.matrix_world @ v.co for v in _ev.data.vertices), Vector()) / len(_ev.data.vertices)
foot_off = Vector((0, 0, 0.9))                                      # the flying foot leads: aim the body just short
p_jump = ANON_AT + Vector((0, 0.6, 2.2))
for f in range(1, fr(T1) + 1):
    t = (f - 1) / FPS
    if t < T_JUMP:
        p = ANON_AT
    elif t < T_JUMP + 0.35:
        u = (t - T_JUMP) / 0.35
        p = ANON_AT.lerp(p_jump, u) + Vector((0, 0, 0.6 * math.sin(math.pi * u)))
    elif t <= T_HIT:
        u = (t - T_JUMP - 0.35) / (T_HIT - T_JUMP - 0.35)
        p = p_jump.lerp(vis_hit - foot_off, u * u * (3 - 2 * u) * 0.3 + u * 0.7)
    else:                                                           # through the glass and on, slowing
        d = (vis_hit - p_jump).normalized()
        p = vis_hit - foot_off + d * 6.0 * (1 - math.exp(-(t - T_HIT) * 1.5))
    anon.location = p
    if t >= T_JUMP + 0.2:
        d = (vis_hit - p_jump)
        anon.rotation_euler = (0.0, 0.0, math.atan2(d.x, -d.y))     # rig front is -y: R_z(a)(0,-1) = (sin a, -cos a)
    anon.keyframe_insert('location', frame=f)
    anon.keyframe_insert('rotation_euler', frame=f)

# the green candle in his left hand: lit (trail and rings) from just after the jump
import mxsets  # noqa: E402
coll = sc.collection
cand = mxsets.candle('green_candle', 'green', coll, size=2.2, trail=5.0, rings=True, glow=2.5)
cand.parent, cand.parent_type, cand.parent_bone = anon, 'BONE', choreo.PRE + 'LeftForeArm'   # (no hand bones: at the wrist)
cand.location = (0, 0, 0)
for ch in cand.children:
    lit = '_trail' in ch.name or '_ring' in ch.name
    ch.hide_render = lit
    ch.keyframe_insert('hide_render', frame=1)
    if lit:
        ch.hide_render = False
        ch.keyframe_insert('hide_render', frame=fr(T_JUMP + 0.3))
bpy.ops.object.light_add(type='POINT', location=(0, 0, 0))
glow = bpy.context.object
glow.name = 'candle_glow'
glow.data.color, glow.data.shadow_soft_size = (0.2, 1.0, 0.35), 0.3
glow.parent = cand
for f, e in ((1, 0.0), (fr(T_JUMP + 0.25), 0.0), (fr(T_JUMP + 0.4), 3000.0), (fr(T_HIT + 0.5), 3000.0),
             (fr(T_HIT + 1.5), 800.0)):
    glow.data.energy = e
    glow.data.keyframe_insert('energy', frame=f)

# --------------------------------------------------------------------------- the hit: red glass, a flash
shards = bots.shatter(visor, fr(T_HIT), vis_hit, Vector((0.6, 0.4, 0.3)), n=60, power=9.0, life=2.5,
                      whole=False)                          # only the visor goes: the giant stays, and falls
bpy.ops.object.light_add(type='POINT', location=tuple(vis_hit))
flash = bpy.context.object
flash.name = 'visor_flash'
flash.data.color, flash.data.shadow_soft_size = (1.0, 0.15, 0.08), 2.0
flash.parent = ursa
flash.matrix_parent_inverse = ursa.matrix_world.inverted()
for f, e in ((fr(T_HIT) - 1, 0.0), (fr(T_HIT), 3.0e5), (fr(T_HIT) + 4, 8.0e4), (fr(T_HIT) + 20, 0.0)):
    flash.data.energy = e
    flash.data.keyframe_insert('energy', frame=f)
print('URSA y0 %.1f, visor at the hit (%.1f %.1f %.1f), shards %d' % (y0, vis_hit.x, vis_hit.y, vis_hit.z,
                                                                       len(shards or [])))
sc.frame_set(fr(T_SLAM) + 6)
paw = ursa.matrix_world @ ursa.pose.bones[choreo.PRE + 'LeftHand'].head
print('PAW after the slam (%.1f %.1f %.1f)' % tuple(paw))

# --------------------------------------------------------------------------- render setup, shots, EDL
sc.frame_start, sc.frame_end = 1, fr(T1)
sc.render.fps = FPS
sc.render.engine = 'CYCLES'
sc.cycles.device = 'CPU'
sc.render.use_motion_blur = True
sc.render.motion_blur_shutter = 0.5
anon['actor'], michi['actor'], ursa['actor'] = 'anon', 'michi', 'ursa'
tracks = {n: [] for n in ('anon', 'michi', 'ursa', 'visor')}
for f in range(1, fr(T1) + 1):
    sc.frame_set(f)
    for nm, a in (('anon', anon), ('michi', michi)):
        h = a.matrix_world @ a.pose.bones[choreo.PRE + 'Hips'].head
        tracks[nm].append([h.x, h.y, h.z if nm == 'anon' else 0.0, 180.0])
    tracks['ursa'].append([URSA_X, ursa.location.y, STREET_Z, 90.0])
    vc = ursa.matrix_world @ ursa.pose.bones[choreo.PRE + 'Head'].head
    tracks['visor'].append([vc.x, vc.y, vc.z, 90.0])
S = shots_raid.S
t_m31 = T_SLAM + 0.5
t_s31 = t_m31 + VO['m31']['dur'] + 0.2
SHOTS = [
    S('ursa', 0.0, T_SLAM + 0.5, cam_at=(1.7, -4.0, 2.4), look_at=(4.0, y0 - SPEED * 1.2, 14.0), lens=85, fstop=11.0),
    S('ursa', T_SLAM + 0.5, t_s31, cam_at=(-0.8, 3.5, 0.6), look_at=(-0.2, -1.5, 1.1), lens=35, fstop=2.8),
    S('ursa', t_s31, T_JUMP + 0.4, cam_at=(2.6, 1.5, 0.5), look_at=(0.2, -1.0, 1.4), lens=24, fstop=4.0),
    S('anon', T_JUMP + 0.4, T_HIT - 0.3, cam_at=(0.6, -6.0, 2.2), look_at=tuple(vis_hit), lens=50, fstop=11.0),  # off the roof at it
    S('visor', T_HIT - 0.3, T_HIT + 1.0, cam_at=(-1.2, -2.0, 2.2), look_at=tuple(vis_hit), lens=70, fstop=8.0,
      slow=[(T_HIT, 0.15, 0.4)], hold=[T_HIT]),      # from the train: the visor rushes in and bursts (a city-fixed
                                                     # camera can't hold it: the giant passes at 45 m/s)
    S('ursa', T_HIT + 1.0, T1 - 0.2, cam_at=(-10.5, -30.0, 4.0), cam_at1=(-10.5, -24.0, 5.0), look_at=(12.0, 30.0, 14.0),
      lens=24, fstop=8.0),                                   # the train blasts under the falling arm
]
cine.EYES.update({'anon': 1.24, 'michi': 1.30, 'ursa': 34.0, 'visor': 0.0})
sc.render.resolution_x, sc.render.resolution_y = 1920, 1080
shots = [dict(s, cam=dict(s['cam'], subject=s['subject'])) for s in SHOTS]
frames = shots_raid.film_frames(shots)
json.dump(dict(fps=24, scene_fps=30, shots=shots, frames=frames, tracks=tracks, eyes=dict(cine.EYES),
               frame_scale=1.0, cues=[dict(id='m31', t=t_m31), dict(id='s31', t=t_s31)],
               hits={'slam': T_SLAM, 'jump': T_JUMP, 'hit': T_HIT}), open(EDL, 'w'))
print('EDL', EDL, 'film frames', len(frames), '(%.1f s)' % (len(frames) / 24))
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
print('SAVED', OUT)
