"""Sequence 1 opening (film 0:14-0:28): the crew in the Server Farm before the alarm. Not a fight: staging with
choreo moves on furniture. build() opens chars.blend (keeps Anon, Michi, Mensa, Slerf); place(info) puts them on the
set's furniture once sets3 has built it.

Anon lies on the camp bed and sits up (wake_sit_up, the armature raised onto the mattress); Michi dozes in the folding
chair (sit_chin; the chair is scaled so its seat meets her seated hips); Mensa sits at the monitors on the folding
stool (sit_fidget), facing the screens; Slerf lies in the hammock (lie_back, raised and turned along it).
"""
import math

import bpy
from mathutils import Vector

import choreo

T1 = 14.0


def build():
    bpy.ops.wm.open_mainfile(filepath='/root/mx_work/chars.blend')
    sc = bpy.context.scene
    names = {'zcat_rig': 'anon', 'michi_rig': 'michi', 'mensa_rig': 'mensa', 'slerf_rig': 'slerf'}
    keep = [bpy.data.objects[n] for n in names]
    for ob in list(sc.objects):
        if ob not in keep and ob.parent not in keep:
            bpy.data.objects.remove(ob)
    F = {}
    for a in keep:
        a.animation_data_clear()
        F[names[a.name]] = choreo.Fighter(a, names[a.name])
    return F


def yaw_to(frm, to):
    return choreo.dir_yaw(Vector((to[0] - frm[0], to[1] - frm[1], 0)))


def place(F, info):
    """Stage the crew on the furniture (call after sets3.build/dress). Returns the fighters, ready to solve/bake."""
    o = info['origin']
    bed = info['bed']                                     # (x, y, z of the mattress centre)
    chair = info['chair']
    desk = info['desk']
    hm = info['hammock']
    A, M, N, S = F['anon'], F['michi'], F['mensa'], F['slerf']
    # Anon on the bed: lying along the bed (head toward +y, the pillow), sits up at 3.0 s
    A.play(0.0, 'wake_sit_up', at=(bed.x, bed.y - 0.35), face=math.pi / 2, speed=0.45)   # body along the bed
    A.arm.location.z = o.z + 0.52                         # the mattress top
    # Michi dozing in the chair, turned toward the bed
    M.play(0.0, 'sit_chin', at=(chair.x, chair.y), face=yaw_to((chair.x, chair.y), (bed.x, bed.y)), speed=0.7)
    M.then('sit_chin', speed=0.7)
    # Mensa stands at the monitors ("not turning"): long legs make a human seated pose sit on the desk
    N.play(0.0, 'stand_idle', at=(desk.x - 0.2, desk.y - 0.95), face=math.pi, speed=0.8)
    for _ in range(4):
        N.then('stand_idle', speed=0.8)
    # Slerf in the hammock: lying along it (+y), sunk into the sag
    S.play(0.0, 'lie_back', at=(hm.x, hm.y - 0.45), face=math.pi / 2, speed=0.25)     # along the hammock
    S.arm.location.z = hm.z - o.z
    return F


def settle_hammock(F, info, frame=30):
    """Lower Slerf until his lowest skin point rests 2 cm into the hammock's sag."""
    sc = bpy.context.scene
    sc.frame_set(frame)
    S = F['slerf'].arm
    dg = bpy.context.evaluated_depsgraph_get()
    low = min((ob.evaluated_get(dg).matrix_world @ v.co).z for ob in S.children_recursive if ob.type == 'MESH'
              for v in ob.evaluated_get(dg).to_mesh().vertices)
    S.location.z += (info['hammock'].z - 0.07) - low
    print('OPENING Slerf lowest point %.2f -> %.2f' % (low, info['hammock'].z - 0.07))


def fit_seat(F, info, frame=30):
    """Scale the folding chair (chair_* objects) about the floor so its seat meets Michi's seated hips, and report
    the stool height under Mensa."""
    sc = bpy.context.scene
    sc.frame_set(frame)
    M = F['michi'].arm
    hips = M.matrix_world @ M.pose.bones[choreo.PRE + 'Hips'].head
    seat = info['chair'].z
    want = max(0.12, hips.z - 0.06)
    k = want / seat
    for ob in bpy.data.objects:
        if ob.name.startswith(('chair_seat', 'chair_back', 'chair_leg', 'chair_upright')):
            ob.scale.z *= k
            ob.location.z *= k
    print('OPENING chair seat %.2f -> %.2f (Michi hips %.2f)' % (seat, want, hips.z))
    return k
