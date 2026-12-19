"""X Takeover hall (film 2): Zach rolls up to the robot vacuum booth with one question. Nobody had ever asked them
that. The crowd turns. They said yes."""
import math

import bpy
from mathutils import Vector

import common as C
from set_hall import CROWD, bluetooth_icon

EXTRA = [('Male_Adult_02', (-1.7, 0.6), 150), ('Female_Adult_04', (1.6, 0.2), 200), ('Male_Adult_05', (-1.2, -1.0), 120),
         ('Female_Adult_06', (1.3, -1.6), 230), ('Male_Adult_13', (-2.6, -0.8), 80), ('Female_Adult_01', (2.6, -0.4), 280)]   # behind him, in the x7 view


def build():
    C.world_hdri('photo_studio_loft_hall', 0.6, rot_deg=40, visible=False)
    C.world_color((0.75, 0.78, 0.82), 0.25)
    concrete = C.mat('hall_floor', (0.42, 0.42, 0.42), 0.4)
    wall = C.mat('hall_wall', (0.80, 0.80, 0.80), 0.8)
    C.room('hall', 32, 32, 11, wall, concrete, C.mat('hall_ceil', (0.25, 0.26, 0.28), 0.8))
    steel = C.mat('truss', (0.12, 0.12, 0.13), 0.5, metal=0.8)
    for x in range(-14, 15, 7):
        C.box(f'beam{x}', (0.35, 32, 0.6), (x, 0, 10.4), steel)
    for i, x in enumerate(range(-12, 13, 4)):
        for j, y in enumerate(range(-12, 13, 4)):
            C.box(f'light{i}_{j}', (1.6, 0.25, 0.06), (x, y, 9.0), C.mat('hall_tube', emit=(1, 1, 1), emit_strength=6.0))
    C.area('hall_top', (0, 0, 9.5), (0, 0, 0), 14.0, 2600.0, (1, 0.98, 0.95))
    C.area('hall_side', (-10, -8, 5), (0, 3, 1), 6.0, 1200.0, (0.9, 0.95, 1.0))
    C.plane('banner', 12.0, 3.0, (0, 15.9, 6.2), C.image_mat('banner_m', f'{C.TEX}/banner.png', emit=1.2), rot=(90, 0, 0))
    # more people in the hall for the EWS, and a couple of display cars and robots as set dressing
    for k, (x, y) in enumerate(((-7, 8), (7.5, 9), (-9, -1), (9, 2))):
        C.box(f'disp_base{k}', (3.2, 3.2, 0.12), (x, y, 0.06), C.mat('disp_base', (0.06, 0.06, 0.07), 0.3))
        C.box(f'disp_car{k}', (1.9, 4.2, 0.9), (x, y, 0.62), C.mat(f'disp_car{k}', [(0.85, 0.85, 0.88), (0.05, 0.05, 0.06),
              (0.6, 0.05, 0.05), (0.2, 0.3, 0.6)][k], 0.2, metal=0.7, coat=1.0), bevel=0.35)
        C.box(f'disp_cab{k}', (1.6, 2.2, 0.55), (x, y - 0.2, 1.25), C.mat('disp_glass', (0.02, 0.02, 0.03), 0.05, coat=1.0),
              bevel=0.25)
    # the booth
    C.box('booth_back', (3.6, 0.1, 2.4), (0, 5.2, 1.2), C.mat('booth_white', (0.92, 0.92, 0.92), 0.5))
    C.plane('booth_sign', 3.2, 1.0, (0, 5.14, 2.0), C.image_mat('booth_m', f'{C.TEX}/booth.png', emit=0.9), rot=(90, 0, 0))
    C.box('counter', (2.2, 0.6, 1.0), (0, 4.1, 0.5), C.mat('counter_dark', (0.08, 0.08, 0.09), 0.4), bevel=0.02)
    C.box('counter_top', (2.3, 0.66, 0.04), (0, 4.1, 1.02), C.mat('booth_white', (0.92, 0.92, 0.92), 0.5))
    C.cyl('vac_display', 0.17, 0.09, (0.55, 4.05, 1.09), C.mat('vac_white', (0.95, 0.95, 0.95), 0.25, coat=0.8))
    C.cyl('vac_display_top', 0.06, 0.02, (0.55, 4.05, 1.14), C.mat('vac_dark', (0.03, 0.03, 0.04), 0.3))
    for k, (x, y) in enumerate(((-1.4, 2.8), (1.6, 3.0))):
        C.cyl(f'stanchion{k}', 0.03, 1.0, (x, y, 0.5), steel)
        C.cyl(f'stanchion_base{k}', 0.16, 0.03, (x, y, 0.015), steel)
    C.box('rope', (3.0, 0.03, 0.03), (0.1, 2.9, 0.95), C.mat('rope', (0.6, 0.05, 0.05), 0.6))
    bpy.data.objects['rope'].hide_render = True

    rep1 = C.person('Business_Male_01', 'rep1')
    rep1.place((-0.45, 4.65), 180)
    rep2 = C.person('Business_Female_01', 'rep2')
    rep2.place((0.6, 4.6), 195)
    C.stand(rep2, 'hips')
    crowd = []
    for i, (av, xy, hd) in enumerate(CROWD):
        try:
            p = C.person(av, f'crowd{i}')
            p.place(xy, hd)
            C.stand(p, ['down', 'phone', 'down', 'hips', 'down', 'phone'][i])
            crowd.append(p)
        except Exception as e:
            print('crowd', av, e)

    z = C.zach_actor('godspeed', hands='joystick')
    sh = {s['id']: s for s in C.shots_for('hall')}
    extra = []
    for i, (av, xy, hd) in enumerate(EXTRA):
        try:
            p = C.person(av, f'extra{i}')
            p.place(xy, hd)
            C.stand(p, ['phone', 'down', 'hips', 'phone', 'down', 'down'][i])
            extra.append(p)
        except Exception as e:
            print('extra', av, e)
    fa, fb = sh['x1']['f0'], sh['x3']['f0'] + 6
    z.key_place(fa, (0.0, -1.8), 0)
    z.key_place(fb, (0.0, 2.75), 0)
    for fc in z.root.animation_data.action.fcurves:
        for kp in fc.keyframe_points:
            kp.interpolation = 'SINE'
            kp.easing = 'EASE_OUT'
    C.idle_keys(z, sh['x1']['f0'], sh['x5']['f1'], lambda f, h: C.zach_pose(z, f, head=h, smile=0.55, hands='joystick'),
                every=26, amp=1.6, seed=12)
    # x6..x8: dead serious face, then a smile on "they said yes"
    C.zach_pose(z, sh['x6']['f0'], head=(0, 4, 0), smile=0.25, hands='joystick')
    C.zach_pose(z, sh['x8']['f0'] + 6, head=(0, 2, 0), smile=0.3, hands='joystick')
    C.zach_pose(z, sh['x8']['f0'] + 16, head=(-3, -4, 0), smile=1.2, hands='joystick')
    C.zach_pose(z, sh['x8']['f1'], head=(-3, -4, 0), smile=1.2, hands='joystick')
    # the reps: listening, frozen stare in x6 (both), slow look at each other, then a big nod in x8
    f6, f8 = sh['x6']['f0'], sh['x8']['f0']
    for f, h in ((sh['x1']['f0'], (0, 2, 0)), (sh['x3']['f0'], (0, 4, 0)), (sh['x5']['f1'], (0, 6, 0)), (f6 + 4, (0, 8, 0)),
                 (f6 + 26, (0, 8, 0)), (f6 + 40, (30, 6, 0)), (sh['x7']['f1'], (30, 6, 0)), (f8, (0, 4, 0)),
                 (f8 + 6, (0, 16, 0)), (f8 + 12, (0, -4, 0)), (f8 + 18, (0, 14, 0)), (f8 + 25, (0, 0, 0)),
                 (sh['x8']['f1'], (0, 2, 0))):
        C.stand(rep1, 'down', head=h)
        C.key_pose(rep1, f)
    for f, h, arms in ((sh['x1']['f0'], (0, 2, 0), 'hips'), (f6 - 1, (0, 4, 0), 'hips'), (f6 + 4, (0, 8, 0), 'down'),
                       (f6 + 26, (0, 8, 0), 'down'), (f6 + 40, (-30, 6, 0), 'down'), (sh['x7']['f1'], (-30, 6, 0), 'down'),
                       (f8, (0, 4, 0), 'down'), (f8 + 8, (0, 12, 0), 'cheer'), (sh['x8']['f1'], (0, 0, 0), 'cheer')):
        C.stand(rep2, arms, head=h)
        C.key_pose(rep2, f)
    # x7: the whole crowd turns to look at him at once
    f7 = sh['x7']['f0']
    zpos = Vector((0.0, 2.75))
    people = crowd + extra
    arms_of = {}
    for i, p in enumerate(people):
        arms_of[p] = ['down', 'phone', 'down', 'hips', 'down', 'phone'][i % 6]
        for k, f in enumerate(range(sh['x1']['f0'], f7 + 1, 36)):
            C.stand(p, arms_of[p], head=((k % 3 - 1) * 9, 2, 0))
            C.key_pose(p, f)
        # rotate the whole body toward Zach (heading keyed on the root)
        xy = Vector(p.root.location[:2])
        d = zpos - xy
        target = math.degrees(math.atan2(d.x, d.y))
        p.root.keyframe_insert('rotation_euler', index=2, frame=f7 + 2 + (i % 3))
        p.root.rotation_euler.z = -math.radians(target)
        p.root.keyframe_insert('rotation_euler', index=2, frame=f7 + 8 + (i % 3))
        C.stand(p, 'down', head=(0, 6, 0))
        C.key_pose(p, f7 + 8 + (i % 3))
        C.key_pose(p, sh['x8']['f1'])
    # Bluetooth badge pops in over his head on "they said yes"
    bt = bluetooth_icon((0, 2.75, 1.76))
    f5 = sh['x8']['f0'] + 12
    for f, s in ((f5 - 1, 0.0), (f5, 0.0), (f5 + 4, 1.25), (f5 + 7, 0.92), (f5 + 10, 1.0)):
        bt.scale = (s, s, s)
        bt.keyframe_insert('scale', frame=f)
    g = C.point('bt_glow', (0, 2.6, 1.82), 0.0, (0.2, 0.5, 1.0), 0.1)
    for f, e in ((f5 - 1, 0), (f5 + 4, 15), (sh['x8']['f1'], 15)):
        g.data.energy = e
        g.data.keyframe_insert('energy', frame=f)
    for k, col in enumerate(((1, 0.8, 0.2), (0.2, 0.6, 1), (1, 0.3, 0.4))):
        C.sparks((0, 3.6, 3.2), f8 + 10, f8 + 40, n=60, seed=20 + k, speed=2.5, color=col, life=(20, 40),
                 name=f'hconf{k}', size=0.02)

    actors = {'zach': z, 'rep1': rep1, 'rep2': rep2}
    for p in people:
        actors[p.name] = p
    rep_ign = ('counter', 'counter_top', 'vac_display', 'vac_display_top')
    specs = {
        'x1': dict(subject='zach', size='EWS', angle=34, bearing=150, move='crane', amount=-12, lens=20, frame=(0, -0.3),
                   fstop=8.0, scale=0.55, light_h=1.3),
        'x2': dict(subject='zach', size='MLS', angle=-10, bearing=80, move='track', lens=28, frame='left', fstop=3.2),
        'x3': dict(subject='zach', size='CU', angle=-4, bearing=-30, move='push', amount=0.06, lens=60, frame='left',
                   fstop=2.0),
        # over Zach's right shoulder to the rep (Zach at (0, 2.75) facing +Y, rep1 at (-0.45, 4.65))
        'x4': dict(subject='rep1', look_at=(-0.4, 4.65, 1.58), cam_at=(0.42, 2.05, 1.42), cam_at1=(0.38, 2.2, 1.42),
                   lens=40, fstop=2.8, focus=2.75, light_h=1.7),
        'x5': dict(subject='rep1', size='MCU', bearing=-28, angle=-6, lens=65, frame='left', move='push', amount=0.08,
                   fstop=2.2, light_h=1.7, ignore=rep_ign),
        # Zach's eye line: both reps frozen, then they look at each other
        'x6': dict(subject='rep1', look_at=(0.08, 4.62, 1.45), cam_at=(0.05, 2.95, 1.3), lens=30, fstop=4.0,
                   focus=1.7, light_h=1.6, locked=True, ignore=rep_ign),
        # from behind the counter: the whole hall turns to look at him
        'x7': dict(subject='zach', look_at=(0.0, 0.4, 1.2), cam_at=(0.12, 4.9, 2.05), cam_at1=(0.1, 4.85, 1.92),
                   lens=18, fstop=5.6, focus=2.0, light_at=(0, 2.75, 0), light_h=1.3),
        'x8': dict(subject='zach', size='MS', angle=-24, bearing=-24, move='push', amount=0.15, lens=30, frame=(0, 0.05),
                   fstop=2.8, ignore=('bt_badge', 'bt_rune', 'counter', 'counter_top')),
    }
    C.build_cameras('hall', actors, specs, shake=0.4)
    C.shot_lights('hall', actors, specs, mood='day', power=0.12, key_side=-1)
