"""The maglev roof fight (sequence 2, film 0:56-1:16): Anon and Michi back to back on the lead car's roof in the
gale, Liquidators diving and leaping at them. The roof is world z = 0 (the run set is built at z = -roof height),
so choreo's grounding and the review's floor checks work unchanged. The roof is 3.1 m wide: fighters stay within
|x| < 1.2 (checked in post()).

Beats (SCRIPT.md 2 / FIGHT CHOREOGRAPHY, Train roof): back to back, alternating strikes - jab-cross into a
roundhouse, a knee into a haymaker; Michi cartwheel-flips across the car to dodge a dive; Anon's front kick sends
the last shark off the train (it shatters against a passing sponsor ring in the edit).

build() -> dict(fighters, t1, solve, post)
"""
import math
import os
import sys

import bpy
from mathutils import Vector

import choreo

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

ANON_AT, MICHI_AT = (0.25, -1.6), (-0.25, -3.6)       # back to back on the lead car, Anon facing the nose (+y)
BEATS = []
SIZE = {'011_Rectashark_Art': 0.7, '026_Tribird_Art': 0.6}


def face(frm, to):
    return choreo.dir_yaw(Vector((to[0] - frm[0], to[1] - frm[1], 0)))


def build():
    bpy.ops.wm.open_mainfile(filepath='/root/mx_work/chars.blend')
    sc = bpy.context.scene
    keep = [bpy.data.objects['zcat_rig'], bpy.data.objects['michi_rig']]
    for ob in list(sc.objects):
        if ob not in keep and ob.parent not in keep:
            bpy.data.objects.remove(ob)
    for a in keep:
        a.animation_data_clear()
    A = choreo.Fighter(keep[0], 'anon')
    M = choreo.Fighter(keep[1], 'michi')
    BEATS.clear()
    # bots: birds dive from ahead/behind and above, sharks leap up from the car's sides (start below the roof edge)
    A.play(0.0, 'guard', at=ANON_AT, face=0.0 + math.pi)   # dir_yaw: pi faces +y
    s = A.play(1.0, 'jab_cross', face=face(ANON_AT, (0.0, 6.0)))
    BEATS.append(('anon', s, 'RightHand', '026_Tribird_Art', (0.2, 9.0, 4.5), 1.2, 'birdA jab-cross'))
    s = A.play(2.2, 'roundhouse', face=face(ANON_AT, (3.0, -1.0)))
    BEATS.append(('anon', s, 'RightFoot', '011_Rectashark_Art', (4.2, -1.2, -1.6), 1.4, 'sharkA roundhouse'))
    s = A.play(3.6, 'knee', face=face(ANON_AT, (0.2, 4.0)))
    BEATS.append(('anon', s, 'RightFoot', '026_Tribird_Art', (-0.5, 8.0, 3.5), 0.8, 'birdB knee'))
    s = A.play(4.6, 'haymaker', face=face(ANON_AT, (-3.0, -0.5)))
    BEATS.append(('anon', s, 'RightHand', '011_Rectashark_Art', (-4.2, -0.6, -1.6), 1.4, 'sharkB haymaker'))
    s = A.play(6.2, 'front_kick', face=face(ANON_AT, (2.5, 2.5)))
    BEATS.append(('anon', s, 'RightFoot', '011_Rectashark_Art', (4.0, 3.5, -1.6), 1.3, 'sharkC front kick'))
    A.then('guard')
    M.play(0.0, 'guard', at=MICHI_AT, face=0.0)               # facing the rear (-y)
    s = M.play(1.5, 'jab_cross', face=face(MICHI_AT, (0.0, -8.0)))
    BEATS.append(('michi', s, 'RightHand', '026_Tribird_Art', (-0.2, -11.0, 4.0), 1.0, 'birdC jab-cross'))
    M.play(2.7, 'cartwheel_flip', face=face(MICHI_AT, (0.0, -9.0)))      # along the car (across it went off the edge)
    s = M.play(4.0, 'roundhouse', face=face(MICHI_AT, (-3.0, -4.0)))
    BEATS.append(('michi', s, 'RightFoot', '011_Rectashark_Art', (-4.0, -4.6, -1.6), 1.4, 'sharkD roundhouse'))
    s = M.play(5.4, 'high_kick', face=face(MICHI_AT, (0.0, -7.0)))
    BEATS.append(('michi', s, 'RightFoot', '026_Tribird_Art', (0.6, -10.0, 4.8), 1.0, 'birdD high kick'))
    s = M.play(6.8, 'spin_kick', face=face(MICHI_AT, (2.5, -5.0)))       # (jump_spin_kick's left leg pops 54 deg)
    BEATS.append(('michi', s, 'LeftFoot', '026_Tribird_Art', (4.0, -8.0, 3.0), 0.8, 'birdE spin kick'))
    M.then('guard')
    return dict(fighters=[A, M], t1=9.0, post=post,
                solve=dict(radius={'anon': 0.3, 'michi': 0.28}, head_r={'anon': 0.24, 'michi': 0.22}))


def post(fighters, coll=None, report=True):
    """Bots meet the blows (first contact on the strike frame), then shatter; reports roof-edge excursions."""
    import bots
    by = {F.name: F for F in fighters}
    out = []
    for k, (fn, seg, limb, model, start, arc, label) in enumerate(BEATS):
        F = by[fn]
        fr = int(round(choreo.strike_time(seg) * 30)) + 1
        tip = choreo.tip_world(F.arm, limb, fr)
        body = [o for o in F.arm.children_recursive if o.type == 'MESH' and not o.hide_render]
        arm, mesh = bots.import_bot(model, tuple(start), 0.0, height=SIZE[model], coll=coll)
        root = arm
        while root.parent is not None:
            root = root.parent
        b = bots.Bot(arm, model, seed=k)
        b.cycle(0.0, fr / 30.0, 'fly' if 'bird' in label else 'run', 1.3)
        b.lunge(fr / 30.0 - 0.05)
        b.bake(0.0, fr / 30.0 + 0.2)
        sh = bots.meet(root, mesh, tip, fr, Vector(start), arc=arc, seed=k, power=5.0, others=body)
        if report:
            print('BEAT %-22s frame %3d tip (%.2f %.2f %.2f) first contact %.3f m%s' % (
                label, fr, tip.x, tip.y, tip.z, bots.meet.last_gap,
                '' if bots.meet.last_gap < 0.15 else '   CHOREOGRAPHY ERROR'))
        out.append((label, fr, tip, root, mesh, sh))
    # roof edges: the car is 3.1 m wide
    sc = bpy.context.scene
    worst = 0.0
    for f in range(1, 9 * 30, 3):
        sc.frame_set(f)
        for F in fighters:
            hp = F.arm.matrix_world @ F.arm.pose.bones[choreo.PRE + 'Hips'].head
            worst = max(worst, abs(hp.x))
    if report:
        print('ROOF max |x| of the hips %.2f m (edge at 1.55)%s' % (worst, '   OFF THE ROOF' if worst > 1.2 else ''))
    return out
