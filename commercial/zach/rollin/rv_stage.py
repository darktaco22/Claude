"""The light-bank stage (spoken intro, 0:00-0:20): a black void with a glossy floor and haze, seven towers of round
lamps in an arc behind Zach (the Hype Williams light wall). Rows of lamps pop on with the beat; spots in the towers
cut beams through the haze. Zach nods, the chip blinks on "twenty-two", his hands stay dead still for "No hands",
and the chair swangs and hops from "ROLLIN'" on."""
import math
import random

import bpy
from mathutils import Vector

import common as C
import edl
import lightrig
import rvkit as K

lightrig.MOODS['hype'] = ((1.0, 0.9, 0.8), (1.0, 0.88, 0.82), (0.85, 0.3, 0.8), (0.3, 0.55, 1.0))
ROWS = 5
FULL = 14.0


def level(row, t):
    """Brightness (0..1) of a lamp row at cut time t: the light cue sheet of the intro."""
    B = edl.BEAT
    s = {x['id']: x for x in edl.SHOTS}
    if t < s['s2']['t0']:                         # rows pop on bottom to top, one per eighth note
        return 1.0 if t >= row * B / 2 else 0.0
    if t < s['s4']['t0']:
        return 0.55
    if t < s['s5']['t0']:                         # flicker
        k = int(t / (B / 4))
        return 1.0 if random.Random(k * 7 + row).random() > 0.45 else 0.1
    if t < s['s6']['t0']:                         # "No hands": the room goes quiet, the hands are the show
        return 0.22
    if t < s['s9']['t0']:                         # each word punches the wall
        ph = (t % B) / B
        return 1.0 if ph < 0.25 else 0.35
    if t < s['s10']['t0']:                        # ROLLIN': everything full
        return 1.0
    ph = int(t / (B / 2)) % 2                     # chase: odd and even rows trade every eighth
    return 1.0 if (row + ph) % 2 else 0.25


def build():
    C.world_color((0.0, 0.0, 0.0), 0.0)
    sc = bpy.context.scene
    sh = {s['id']: s for s in C.shots_for('stage')}
    t_end = sh['s12']['t1']
    # glossy black floor
    fl = C.mat('stage_floor', (0.01, 0.01, 0.012), 0.12)
    C.plane('stage_floor', 40, 40, (0, 0, 0), fl)
    # the light wall: 7 towers on an arc behind him, each a frame with 3 x ROWS round lamps
    row_mats = [K.emis(f'stage_row{r}', (1.0, 0.86, 0.7), 0.0) for r in range(ROWS)]
    frame_m = C.mat('stage_tower', (0.02, 0.02, 0.022), 0.35, metal=0.6)
    rim_m = C.mat('stage_lamp_rim', (0.6, 0.6, 0.62), 0.2, metal=1.0)
    spots = []
    for i, ang in enumerate((-72, -48, -24, 0, 24, 48, 72)):
        a = math.radians(ang)
        R = 4.2
        pos = Vector((math.sin(a) * R, math.cos(a) * R, 0))
        face = (-pos).normalized()
        yaw = math.atan2(face.x, -face.y)
        tower = C.box(f'tower{i}', (1.05, 0.25, 2.9), pos + Vector((0, 0, 1.45)), frame_m, rot=(0, 0, math.degrees(yaw)))
        for r in range(ROWS):
            for c in (-1, 0, 1):
                z = 0.42 + r * 0.55
                p = pos + Vector((math.cos(yaw) * c * 0.32, math.sin(yaw) * c * 0.32, z)) + face * 0.13
                d = C.disc(f'lamp{i}_{r}_{c}', 0.12, p, row_mats[r], rot=(90, 0, math.degrees(yaw)))
                C.disc(f'lamprim{i}_{r}_{c}', 0.145, p - face * 0.005, rim_m, rot=(90, 0, math.degrees(yaw)))
        sp = bpy.data.lights.new(f'beam{i}', 'SPOT')
        sp.energy, sp.color, sp.spot_size, sp.spot_blend, sp.shadow_soft_size = 0.0, (1.0, 0.88, 0.72), math.radians(18), 0.3, 0.05
        so = C.link(bpy.data.objects.new(f'beam{i}', sp))
        so.location = pos + Vector((0, 0, 2.6)) + face * 0.3
        so.rotation_euler = (Vector((0, 0, 1.0)) - so.location).to_track_quat('-Z', 'Y').to_euler()
        spots.append(so)
    # haze
    hz = bpy.data.materials.new('stage_haze')
    hz.use_nodes = True
    nt = hz.node_tree
    nt.nodes.remove(nt.nodes['Principled BSDF'])
    vol = nt.nodes.new('ShaderNodeVolumePrincipled')
    vol.inputs['Density'].default_value = 0.018
    vol.inputs['Anisotropy'].default_value = 0.55
    nt.links.new(vol.outputs[0], nt.nodes['Material Output'].inputs['Volume'])
    C.box('stage_haze', (16, 16, 7), (0, 0, 3.49), hz)
    sc.cycles.volume_step_rate = 4.0
    sc.cycles.volume_max_steps = 96
    # the cue sheet: key every row and the beams on a 1/16 grid
    step = edl.BEAT / 4
    t = 0.0
    while t <= t_end + step:
        f = K.fr(t)
        for r in range(ROWS):
            s_ = K.strength_socket(row_mats[r])
            s_.default_value = FULL * level(r, t)
            s_.keyframe_insert('default_value', frame=f)
        avg = sum(level(r, t) for r in range(ROWS)) / ROWS
        for so in spots:
            so.data.energy = 2500 * avg
            so.data.keyframe_insert('energy', frame=f)
        t += step
    for m in row_mats:
        for fc in m.node_tree.animation_data.action.fcurves:
            for kp in fc.keyframe_points:
                kp.interpolation = 'CONSTANT'
    for so in spots:
        for fc in so.data.animation_data.action.fcurves:
            for kp in fc.keyframe_points:
                kp.interpolation = 'CONSTANT'

    # Zach
    a = K.zach_rv()
    a.place((0, 0), 180)
    K.hold(a, 0, sh['s2']['t0'], head=(0, 10, 0), grin=0.0, every=0.9)                 # head down, a silhouette
    K.groove(a, sh['s2']['t0'], sh['s4']['t0'], swang=0, sway=0, roll=0, nod=4)
    K.groove(a, sh['s4']['t0'], sh['s5']['t0'], swang=0, sway=0, roll=0, nod=7)
    K.hold(a, sh['s5']['t0'], sh['s6']['t0'], head=(0, 4, 0), grin=0.0, amp=0.4, every=1.3)   # "No hands": still
    K.groove(a, sh['s6']['t0'], sh['s9']['t0'], swang=0, sway=0, roll=0, nod=9, grin=0.4)
    K.groove(a, sh['s9']['t0'], t_end, swang=9, hop=0.06, nod=7, grin=lambda t: 1.0 if t < sh['s10']['t0'] else 0.7)
    f8 = sh['s8']['f0']                                    # a hop on "man" (the chair is otherwise still)
    # the groove for s9 keys the chair from a beat early: clear those so the chair is dead still before ROLLIN'
    fs = K.fr(sh['s9']['t0']) - 1
    for fc in a.swang.animation_data.action.fcurves:
        for kp in [k for k in fc.keyframe_points if k.co.x < fs][::-1]:
            fc.keyframe_points.remove(kp)
    K.still_chair(a, 0, sh['s9']['t0'] - 0.05)
    for df, dz in ((0, 0.0), (3, 0.07), (6, 0.045), (9, 0.0)):
        a.swang.location = (0, 0, dz)
        a.swang.keyframe_insert('location', index=2, frame=f8 + df)
    K.chip(a, [6.20, 6.50])

    # cameras: hands and wheel are inserts (cam_at / look_at), the rest follow Zach
    bpy.context.view_layer.update()
    sc.frame_set(sh['s5']['f0'])
    watch = bpy.data.objects['rv_watch_case'].matrix_world.translation.copy()
    hands = watch + Vector((-0.07, -0.02, 0.0))                 # between the hands in his lap, watch at the right of frame
    caps = [o for o in bpy.data.objects if o.name.endswith('_cap') and o.type == 'MESH' and o.matrix_world.translation.z < 0.4]
    wheel = min(caps, key=lambda o: (o.matrix_world.translation.y + (0 if o.matrix_world.translation.x < 0 else 9))
                ).matrix_world.translation.copy()           # front swanga on his right (-X)
    print('STAGE watch', tuple(round(v, 3) for v in watch), 'wheel', tuple(round(v, 3) for v in wheel))
    specs = {
        's1': dict(subject='zach', size='EWS', angle=-6, bearing=8, move='push', amount=0.25, lens=35, frame='center',
                   fstop=4.0, mood='hype', light=0.12),
        's2': dict(subject='zach', size='MS', angle='low', bearing=-35, move='arc', amount=18, lens=40, frame='left',
                   fstop=2.8, mood='hype', light=0.3),
        's3': dict(subject='zach', size='CU', angle=-4, bearing=75, move='push', amount=0.12, lens=85, frame='center',
                   fstop=2.2, mood='hype', light=0.3, look_offset=(-0.05, 0, 0)),
        's4': dict(subject='zach', size='WS', angle='eye', bearing=-25, move='arc', amount=45, lens=28, frame='center',
                   fstop=4.0, mood='hype', light=0.3),
        's5': dict(subject='zach', look_at=tuple(hands), cam_at=tuple(watch + Vector((0.36, -0.40, 0.22))),
                   cam_at1=tuple(watch + Vector((0.30, -0.33, 0.18))), lens=50, fstop=4.0, mood='hype', light=0.25),
        's6': dict(subject='zach', size='MCU', angle=-35, bearing=10, lens=12, frame='center', mood='hype', light=0.3),
        's7': dict(subject='zach', size='MCU', angle='eye', bearing=88, move='push', amount=0.1, lens=65, frame='left',
                   fstop=2.0, mood='hype', light=0.3),
        's8': dict(subject='zach', size='MS', angle='high', bearing=-20, lens=35, frame='center', fstop=4.0, mood='hype',
                   light=0.3),
        's9': dict(subject='zach', size='CU', angle=-12, bearing=-8, move='push', amount=0.15, lens=12, frame='center',
                   mood='hype', light=0.35),
        's10': dict(subject='zach', size='WS', angle=-8, bearing=30, move='arc', amount=-50, lens=24, frame='center',
                    fstop=4.0, mood='hype', light=0.3),
        's11': dict(subject='zach', look_at=tuple(wheel + Vector((0.05, 0.05, 0.12))), cam_at=tuple(wheel + Vector((-0.55, -0.6, -0.08))),
                    cam_at1=tuple(wheel + Vector((-0.75, -0.45, -0.06))), lens=20, fstop=4.0, mood='hype', light=0.3),
        's12': dict(subject='zach', size='MCU', angle='low', bearing=20, move='push', amount=0.1, lens=50, frame='right',
                    fstop=2.0, mood='hype', light=0.3),
    }
    for v in specs.values():
        v.setdefault('height', 1.45)                        # seated: frame sizes on a seated body
    actors = {'zach': a}
    C.build_cameras('stage', actors, specs, shake=0.15)
    K.fisheye(['s6', 's9'])
    C.shot_lights('stage', actors, specs, mood='hype', power=0.3, key_side=-1, height=1.3)
    solids = [o for o in a.chair if o.type == 'MESH' and not any(k in o.name for k in ('sign', 'neon', 'spk'))]
    K.clip_gate(a, solids, every=12, label='stage')
