"""Sunny sidewalk, two chapters:
  the chair (s1, s2)   the power wheelchair arrives like a hero; top speed "aggressive stroll": a walker overtakes him
  what's next (s3-s6)  driving the chair with his mind; eyes glow; San Antonio pedestrians dive out of the way"""
import math

import bpy
from mathutils import Vector

import common as C
import f2motion as M


def build():
    C.world_hdri('wide_street_01', 1.0, rot_deg=0)
    C.sun(2.3, rot=(48, 0, 35))
    walk = C.mat('sidewalk', (0.36, 0.35, 0.33), 0.85)
    C.plane('walk', 3.2, 90, (0, -5, 0.0), walk)
    for i in range(45):
        C.box(f'joint{i}', (3.2, 0.012, 0.003), (0, -50 + i * 2.0, 0.0), C.mat('joint', (0.3, 0.3, 0.28), 0.9))
    C.box('curb', (0.2, 90, 0.15), (-1.7, -5, 0.0), C.mat('curb', (0.62, 0.6, 0.57), 0.8))
    C.plane('road', 14, 90, (-8.8, -5, -0.07), C.mat('asphalt', (0.07, 0.07, 0.075), 0.75))
    for i in range(16):
        C.box(f'lane{i}', (0.15, 3.0, 0.004), (-6.0, -48 + i * 6.0, -0.068), C.mat('lane', (0.85, 0.8, 0.5), 0.6))
    C.plane('lawn', 10, 90, (6.6, -5, 0.0), C.mat('grass', (0.12, 0.25, 0.06), 0.9))
    C.box('hedge', (0.8, 70, 1.0), (2.3, -5, 0.5), C.mat('hedge', (0.06, 0.16, 0.04), 0.9), bevel=0.2)
    for y in (-14, -2, 10, 22):
        try:
            C.ph('street_lamp_01', (1.75, y, 0), rot_z=90)
        except Exception as e:
            print('lamp', e)
    for y in (-8, 4, 16, 28):
        try:
            C.ph('potted_plant_01', (1.6, y, 0), scale=1.6)
        except Exception as e:
            print('plant', e)
    C.cyl('hydrant', 0.11, 0.6, (1.5, -5.5, 0.3), C.mat('hydrant', (0.7, 0.05, 0.03), 0.4))
    sh = {s['id']: s for s in C.shots_for('street')}

    z = C.zach_actor('godspeed', hands='joystick')
    a0, a1 = sh['s1']['f0'], sh['s2']['f1']
    b0, b1 = sh['s3']['f0'], sh['s6']['f1']
    # chapter 1: rolling toward -Y at an aggressive stroll
    z.key_place(1, (0.1, 7.0), 180)
    z.key_place(a0, (0.1, 7.0), 180)
    z.key_place(a1, (0.1, 7.0 - 1.25 * (a1 - a0) / C.FPS), 180)
    # chapter 2: further up the street; creeps in, then rolls at the camera
    y2 = 26.0
    z.key_place(b0, (0.1, y2), 180)
    z.key_place(sh['s6']['f0'], (0.1, y2 - 0.6), 180)
    z.key_place(b1, (0.1, y2 - 0.6 - 2.2 * (b1 - sh['s6']['f0']) / C.FPS), 180)
    C.hold_interp(z.root, 'LINEAR')
    for fc in z.root.animation_data.action.fcurves:
        for kp in fc.keyframe_points:
            if kp.co.x == a1:
                kp.interpolation = 'CONSTANT'
    C.idle_keys(z, a0, a1, lambda f, h: C.zach_pose(z, f, head=h, smile=0.9, hands='joystick'), every=24, amp=2.2, seed=3)
    C.idle_keys(z, b0, b1, lambda f, h: C.zach_pose(z, f, head=(h[0] * 0.4, h[1] * 0.4 - 2, 0), smile=0.7,
                                                     hands='joystick'), every=24, amp=1.4, seed=13)
    g = sh['s4']['f0'] + 6
    C.glow_eyes(z, [(1, 0), (g, 0), (g + 5, 1.0), (b1, 1.0)])

    # the walker who overtakes him (s2): same direction, a little faster
    walker = C.person('Female_Adult_01', 'walker')
    walker.key_place(1, (40, 0), 180)
    M.gait(walker, sh['s1']['f0'] + 6, a1, (0.85, 8.9), 180, 1.75, run=False, head=(14, 0, 0))
    for fc in walker.root.animation_data.action.fcurves:
        for kp in fc.keyframe_points:
            if kp.co.x == 1:
                kp.interpolation = 'CONSTANT'

    # pedestrians ahead of him in chapter 2: stroll, look up, dive aside
    peds = []
    for i, (av, x, y, hd) in enumerate((('Male_Adult_01', 0.6, y2 - 5.0, 0), ('Female_Adult_02', -0.5, y2 - 6.2, 0),
                                        ('Male_Adult_11', 0.2, y2 - 7.6, 180))):
        p = C.person(av, f'ped{i}')
        peds.append(p)
        p.key_place(1, (x, y), hd)
        d0 = sh['s6']['f0'] + 8 + i * 5
        M.gait(p, sh['s5']['f0'] - 30, sh['s5']['f0'] + 6, (x, y - 1.2 * (1 if hd == 0 else -1)), hd, 0.9, run=False,
               phase=i * 2.0)
        # look back at him, alarmed
        with C.posing(p):
            C._stand(p, 'down', ((0 if hd == 0 else 60), -6, 0))
        C.key_pose(p, sh['s5']['f0'] + 12)
        with C.posing(p):
            C._stand(p, 'cheer', ((0 if hd == 0 else 60), -12, 0))
        C.key_pose(p, d0)
        loc, _ = p.where((sh['s5']['f0'] + 6) / C.FPS)
        side = 1 if x > 0.1 else -1
        for f, dx, dz, tilt in ((sh['s5']['f0'] + 7, 0, 0, 0), (d0, 0, 0, 0), (d0 + 5, 0.7, 0.45, 40), (d0 + 10, 1.4, 0.25, 78),
                                (d0 + 13, 1.6, 0.05, 88), (b1, 1.65, 0.05, 90)):
            p.key_place(f, (loc[0] + side * dx, loc[1]), hd, z=dz)
            M.tilt(p, [(f, side * tilt * (1 if hd == 0 else -1))], axis='y')

    actors = {'zach': z, 'walker': walker}
    for p in peds:
        actors[p.name] = p
    specs = {
        's1': dict(subject='zach', size='MS', angle=-26, bearing=-18, move='push', amount=0.2, lens=24, frame=(0, 0.15),
                   fstop=4.0, ease='out'),
        's2': dict(subject='zach', size='MLS', angle=-2, bearing=-95, move='track', lens=32, frame='center', fstop=4.0,
                   lead=False, **{'with': ('walker',)}),
        's3': dict(subject='zach', size='MS', angle=-14, bearing=20, move='push', amount=0.15, lens=30, frame=(0, 0.1), fstop=3.5),
        's4': dict(subject='zach', size=(0.08, 0.12), bearing=0, angle=-8, lens=90, frame=(0, 0.12), move='push', amount=0.1,
                   fstop=2.2),
        's5': dict(subject='zach', look_at=(0.1, y2 - 6.5, 1.3), cam_at=(0.75, y2 + 1.6, 1.55), cam_at1=(0.7, y2 + 1.4, 1.55),
                   lens=35, frame=(0, 0), fstop=5.6, focus=7.0, light_at=(0.1, y2 - 5, 0)),
        's6': dict(subject='zach', size='WS', angle=-20, bearing=8, lens=20, frame=(0, -0.1), fstop=5.6, move='pull',
                   amount=0.4, scale=1.3, ignore=tuple(f'ped{i}_mesh{j}' for i in range(3) for j in range(4))),
    }
    C.build_cameras('street', actors, specs, shake=0.45)
    C.shot_lights('street', actors, specs, mood='day', power=0.08, key_side=1, rim=False)
