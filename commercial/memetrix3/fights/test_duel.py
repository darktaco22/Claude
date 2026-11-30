"""Test duel: Anon (zcat) vs Agent Jeanphil, ~10 s. Choreography only; solving, QA and review live elsewhere.

build() -> dict(fighters=[...], t1=seconds, solve=dict(...), camera='side')
"""
import math
import bpy
import choreo


def build():
    bpy.ops.wm.open_mainfile(filepath='/root/mx_work/chars.blend')
    sc = bpy.context.scene
    keep = [bpy.data.objects['zcat_rig'], bpy.data.objects['jeanphil_rig']]
    for ob in list(sc.objects):
        if ob not in keep and ob.parent not in keep:
            bpy.data.objects.remove(ob)
    for a in keep:
        a.animation_data_clear()
    A = choreo.Fighter(keep[0], 'anon')
    J = choreo.Fighter(keep[1], 'jean')
    A.play(0, 'guard', at=(-0.55, 0), face=math.pi / 2)
    J.play(0, 'guard', at=(0.55, 0), face=-math.pi / 2)
    A.opponent, J.opponent = J, A
    J.attack(1.2, 'jab', A, bone='Head', aim=(0, 0, 0.65))        # whiffs over the ducking cat
    A.play(0.85, 'duck_under')
    A.attack(2.0, 'uppercut', J, bone='Spine2', power=0.9)
    A.attack(2.6, 'hook', J, bone='Spine2', power=1.0)
    J.then('bounce')
    A.block(3.5, hold=0.5)
    J.attack(3.6, 'cross', A, bone='Head', power=0.8, blocked=True)
    A.attack(4.55, 'roundhouse', J, bone='LeftUpLeg', power=1.0)
    J.attack(5.4, 'haymaker', A, bone='Head', power=1.3)
    A.then('guard')
    A.attack(6.5, 'body_shot', J, bone='Spine', power=1.0)
    A.attack(7.5, 'front_kick', J, bone='LeftUpLeg', power=1.4)
    J.react(7.5, 'fall_back', from_fighter=A)
    A.then('guard')
    return dict(fighters=[A, J], t1=10.0,
                solve=dict(radius={'anon': 0.3, 'jean': 0.3}, head_r={'anon': 0.4, 'jean': 0.18}))
