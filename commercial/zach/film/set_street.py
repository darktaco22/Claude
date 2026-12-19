"""Sunny sidewalk: Dead Man Rollin' rolling at the camera, a low wheel pass, a low hero push, an overhead."""
import math

import bpy

import common as C


def build():
    C.world_hdri('wide_street_01', 1.0, rot_deg=0)
    C.sun(2.3, rot=(48, 0, 35))
    walk = C.mat('sidewalk', (0.36, 0.35, 0.33), 0.85)
    road = C.mat('asphalt', (0.07, 0.07, 0.075), 0.75)
    curb = C.mat('curb', (0.62, 0.6, 0.57), 0.8)
    grass = C.mat('grass', (0.12, 0.25, 0.06), 0.9)
    C.plane('walk', 3.2, 80, (0, -10, 0.0), walk)
    for i in range(40):                                        # expansion joints
        C.box(f'joint{i}', (3.2, 0.012, 0.003), (0, -50 + i * 2.0, 0.0), C.mat('joint', (0.3, 0.3, 0.28), 0.9))
    C.box('curb', (0.2, 80, 0.15), (-1.7, -10, 0.0), curb)
    C.plane('road', 14, 80, (-8.8, -10, -0.07), road)
    for i in range(14):
        C.box(f'lane{i}', (0.15, 3.0, 0.004), (-6.0, -48 + i * 6.0, -0.068), C.mat('lane', (0.85, 0.8, 0.5), 0.6))
    C.plane('lawn', 10, 80, (6.6, -10, 0.0), grass)
    C.box('hedge', (0.8, 60, 1.0), (2.3, -10, 0.5), C.mat('hedge', (0.06, 0.16, 0.04), 0.9), bevel=0.2)
    for k, y in enumerate((-14, -2, 10)):
        try:
            C.ph('street_lamp_01', (1.75, y, 0), rot_z=90)
        except Exception as e:
            print('lamp', e)
    for y in (-8, 4, 16):
        try:
            C.ph('potted_plant_01', (1.6, y, 0), scale=1.6)
        except Exception as e:
            print('plant', e)
    C.cyl('hydrant', 0.11, 0.6, (1.5, -5.5, 0.3), C.mat('hydrant', (0.7, 0.05, 0.03), 0.4))
    C.sphere('hydrant_cap', 0.11, (1.5, -5.5, 0.6), C.mat('hydrant', (0.7, 0.05, 0.03), 0.4))

    z = C.zach_actor('godspeed', hands='joystick')
    sh = {s['id']: s for s in C.shots_for('street')}
    f0, f1 = sh['s1']['f0'], sh['s4']['f1']
    y0, speed = 7.0, 1.25
    z.key_place(f0, (0.1, y0), 180)
    z.key_place(f1, (0.1, y0 - speed * (f1 - f0) / C.FPS), 180)
    for fc in z.root.animation_data.action.fcurves:
        for k in fc.keyframe_points:
            k.interpolation = 'LINEAR'
    C.idle_keys(z, f0, f1, lambda f, h: C.zach_pose(z, f, head=h, smile=0.75, hands='joystick'), every=24, amp=2.2, seed=3)
    actors = {'zach': z}
    specs = {
        's1': dict(subject='zach', cam_at=(0.7, -1.2, 0.95), lens=35, frame=(0, 0.2), fstop=4.0),
        's2': dict(subject='zach', eye=0.32, distance=1.25, bearing=-100, angle=-4, lens=22, frame=(0.1, -0.2),
                   move='track', lead=False, fstop=2.8, focus=1.2, light_h=1.2),
        's3': dict(subject='zach', size='MS', angle=-28, bearing=-28, move='push', amount=0.22, lens=28, frame='center', fstop=2.8),
        's4': dict(subject='zach', size='WS', angle=82, bearing=0, move='crane', amount=6, lens=24, frame=(0, 0), fstop=8.0,
                   scale=0.75),
    }
    C.build_cameras('street', actors, specs, shake=0.45)
    C.shot_lights('street', actors, specs, mood='day', power=0.08, key_side=1, rim=False)
