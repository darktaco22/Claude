"""Cold open (film 3): a black void, one hard top light. v1 starts on Zach's eyes and pulls back slowly ("There is a
computer in this man's brain."); v2 is a dead-still MCU ("He's fine with it.") while a tiny blue status LED blinks
twice under the skin of his temple, like a laptop that is asleep."""
import bpy
from mathutils import Vector

import common as C
import f3kit as K
import zach


def build():
    C.world_color((0.0, 0.0, 0.0), 0.0)
    C.plane('void_floor', 30, 30, (0, 0, 0), C.mat('void_floor', (0.012, 0.012, 0.014), 0.18))
    sh = {s['id']: s for s in C.shots_for('void')}
    z = C.zach_actor('godspeed')
    z.place((0, 0), 180)
    f0, f1 = sh['v1']['f0'], sh['v2']['f1']
    C.idle_keys(z, f0, sh['v1']['f1'], lambda f, h: C.zach_pose(z, f, head=(h[0], h[1], h[2]), smile=0.35), every=30,
                amp=0.8, seed=3)
    C.zach_pose(z, sh['v2']['f0'], head=(0, 1, 0), smile=0.45)
    C.zach_pose(z, f1, head=(0, 1, 0), smile=0.5)
    # status LED under the skin of both temples, blinking twice in v2
    bpy.context.view_layer.update()
    led = K.emis('led_blue', (0.15, 0.5, 1.0), 0.0)
    em = led.node_tree.nodes['Emission'].inputs['Strength']
    b0 = sh['v2']['f0'] + 14
    K.key_socket(em, [(1, 0.0), (b0, 0.0), (b0 + 1, 22.0), (b0 + 5, 22.0), (b0 + 6, 0.0), (b0 + 12, 0.0), (b0 + 13, 22.0),
                      (b0 + 17, 22.0), (b0 + 18, 0.0)], 'CONSTANT')
    for side, sx in (('R', -1),):          # the near temple only (v2 looks at his right side)
        e = zach._world_head(z.rig, f'Bip01 {side}Eye')
        p = e + Vector((0.062 * sx, 0.03, -0.012))
        o = C.sphere(f'led{side}', 0.0022, p, led, seg=12)
        lt = C.point(f'ledlight{side}', p + Vector((0.01 * sx, -0.005, 0)), 0.0, (0.15, 0.5, 1.0), 0.002)
        K.keys(lt.data, 'energy', [(1, 0.0), (b0, 0.0), (b0 + 1, 0.06), (b0 + 5, 0.06), (b0 + 6, 0.0), (b0 + 12, 0.0),
                                   (b0 + 13, 0.06), (b0 + 17, 0.06), (b0 + 18, 0.0)], 'CONSTANT')
        C.bone_parent(lt, z.rig, 'Bip01 Head', lt.matrix_world.copy())
        o.visible_shadow = False
        C.bone_parent(o, z.rig, 'Bip01 Head', o.matrix_world.copy())
    # a hard top key and a cold rim: the void reads as a stage
    C.area('void_top', (0.0, -0.35, 3.2), (0, -0.1, 1.1), 0.6, 200.0, (1.0, 0.95, 0.9))
    C.area('void_eyes', (0.35, -1.3, 1.2), (0, 0, 1.25), 0.5, 26.0, (1.0, 0.93, 0.85))     # under the brim: the eyes read
    C.area('void_rim', (0.9, 1.4, 1.8), (0, 0, 1.2), 0.8, 140.0, (0.55, 0.7, 1.0))
    actors = {'zach': z}
    specs = {
        'v1': dict(subject='zach', size='ECU', angle='eye', bearing=0, move='pull', amount=3.4, scale=0.78, lens=55, frame=(0, 0.05),
                   fstop=4.0, ease='in', look_offset=(0, 0, 0.0), mood='night', light=0.25),
        'v2': dict(subject='zach', size='MCU', angle=-4, bearing=22, lens=65, frame='right', fstop=2.0, mood='night',
                   light=0.25),
    }
    C.build_cameras('void', actors, specs, shake=0.12)
    C.shot_lights('void', actors, specs, mood='night', power=0.25, key_side=-1)
