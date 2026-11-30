"""Test duel 2: Michi vs Agent Jeanphil (similar sizes), ~12 s: exchanges, a block each way, a duck, body shots,
kicks, and a knockdown. Choreography only."""
import math
import bpy
import choreo


def build():
    bpy.ops.wm.open_mainfile(filepath='/root/mx_work/chars.blend')
    sc = bpy.context.scene
    keep = [bpy.data.objects['michi_rig'], bpy.data.objects['jeanphil_rig']]
    for ob in list(sc.objects):
        if ob not in keep and ob.parent not in keep:
            bpy.data.objects.remove(ob)
    for a in keep:
        a.animation_data_clear()
    M = choreo.Fighter(keep[0], 'michi')
    J = choreo.Fighter(keep[1], 'jean')
    M.play(0, 'guard', at=(-0.6, 0), face=math.pi / 2)
    J.play(0, 'guard', at=(0.6, 0), face=-math.pi / 2)
    M.opponent, J.opponent = J, M
    J.attack(1.0, 'jab', M, bone='Head', power=0.6)
    M.block(1.9, hold=0.45)
    J.attack(2.0, 'cross', M, bone='Head', power=0.8, blocked=True)
    M.attack(2.8, 'body_shot', J, bone='Spine', power=1.0)
    M.attack(3.4, 'hook', J, bone='Head', power=1.1)
    J.block(4.4, hold=0.45)
    M.attack(4.5, 'jab_cross', J, bone='Head', power=0.8, blocked=True)
    M.play(5.0, 'duck_under')
    J.attack(5.4, 'haymaker', M, bone='Head', aim=(0, 0, 0.35))     # Michi ducks under it
    M.attack(6.3, 'uppercut', J, bone='Head', power=1.2)
    J.attack(7.4, 'front_kick', M, bone='Spine', power=1.0)
    M.attack(8.6, 'roundhouse', J, bone='Spine1', power=1.3)
    M.attack(9.6, 'high_kick', J, bone='Spine2', power=1.5)
    J.react(9.6, 'fall_back', from_fighter=M)
    return dict(fighters=[M, J], t1=12.0,
                solve=dict(radius={'michi': 0.28, 'jean': 0.3}, head_r={'michi': 0.22, 'jean': 0.18}))
