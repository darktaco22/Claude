"""Factory hall event: Zach rolls up to a robot vacuum booth and asks to drive it with his brain. They say yes.
Bluetooth icon over his head on the punchline."""
import math

import bpy
from mathutils import Vector

import common as C

CROWD = [('Male_Adult_01', (-3.2, 3.0), 120), ('Female_Adult_01', (-2.6, 3.6), 240), ('Male_Adult_09', (3.0, 1.5), 200),
         ('Female_Adult_02', (3.6, 2.1), 250), ('Male_Adult_11', (-4.0, -2.5), 60), ('Male_Adult_20', (4.2, -3.0), 300)]


def bluetooth_icon(loc, size=0.28):
    root = C.link(bpy.data.objects.new('bt_root', None))
    blue = C.mat('bt_blue', (0.05, 0.35, 1.0), 0.3, emit=(0.1, 0.45, 1.0), emit_strength=1.2)
    white = C.mat('bt_white', emit=(1, 1, 1), emit_strength=2.5)
    C.box('bt_badge', (size, size * 0.18, size * 1.25), (0, 0, 0), blue, bevel=size * 0.3).parent = root
    s = size * 0.36
    pts = [(-0.5, 0.5), (0.5, -0.5), (0, -1.0), (0, 1.0), (0.5, 0.5), (-0.5, -0.5)]
    cu = bpy.data.curves.new('bt_rune', 'CURVE')
    cu.dimensions = '3D'
    cu.bevel_depth = size * 0.045
    sp = cu.splines.new('POLY')
    sp.points.add(len(pts) - 1)
    for p, (x, zz) in zip(sp.points, pts):
        p.co = (x * s, 0, zz * s, 1)
    rune = C.link(bpy.data.objects.new('bt_rune', cu))
    rune.data.materials.append(white)
    rune.parent = root
    rune.location = (0, -size * 0.1, 0)
    root.location = loc
    root.rotation_euler = (0, 0, math.pi)          # rune toward the camera (he faces +Y, the lens is in front)
    root['cine_ignore'] = True
    return root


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
    fa, fb = sh['x1']['f0'], sh['x3']['f0'] + 6
    z.key_place(fa, (0.0, -1.8), 0)
    z.key_place(fb, (0.0, 2.75), 0)
    for fc in z.root.animation_data.action.fcurves:
        for kp in fc.keyframe_points:
            kp.interpolation = 'SINE'
            kp.easing = 'EASE_OUT'
    C.idle_keys(z, sh['x1']['f0'], sh['x5']['f1'], lambda f, h: C.zach_pose(z, f, head=h, smile=0.75, hands='joystick'),
                every=26, amp=1.6, seed=12)
    # the rep: listening, then a big nod yes
    f4 = sh['x4']['f0']
    for f, h in ((sh['x1']['f0'], (0, 2, 0)), (sh['x3']['f0'], (0, 4, 0)), (f4 + 2, (0, 0, 0)), (f4 + 8, (0, 14, 0)),
                 (f4 + 14, (0, -2, 0)), (f4 + 20, (0, 12, 0)), (f4 + 27, (0, 0, 0)), (sh['x5']['f1'], (2, 2, 0))):
        C.stand(rep1, 'down', head=h)
        C.key_pose(rep1, f)
    for i, p in enumerate(crowd):
        for k, f in enumerate(range(sh['x1']['f0'], sh['x5']['f1'] + 1, 36)):
            C.stand(p, ['down', 'phone', 'down', 'hips', 'down', 'phone'][i], head=((k % 3 - 1) * 9, 2, 0))
            C.key_pose(p, f)
    # Bluetooth badge pops in over his head on the punchline
    bt = bluetooth_icon((0, 2.75, 1.76))
    f5 = sh['x5']['f0'] + 14
    for f, s in ((f5 - 1, 0.0), (f5, 0.0), (f5 + 4, 1.25), (f5 + 7, 0.92), (f5 + 10, 1.0)):
        bt.scale = (s, s, s)
        bt.keyframe_insert('scale', frame=f)
    for k in range(0, sh['x5']['f1'] - f5 + 1, 8):
        bt.location = (0, 2.75, 1.82 + 0.02 * math.sin(k / 8 * math.pi))
        bt.keyframe_insert('location', frame=f5 + k)
    g = C.point('bt_glow', (0, 2.6, 1.82), 0.0, (0.2, 0.5, 1.0), 0.1)
    for f, e in ((f5 - 1, 0), (f5 + 4, 15), (sh['x5']['f1'], 15)):
        g.data.energy = e
        g.data.keyframe_insert('energy', frame=f)

    actors = {'zach': z, 'rep1': rep1, 'rep2': rep2}
    for i, p in enumerate(crowd):
        actors[p.name] = p
    specs = {
        'x1': dict(subject='zach', size='EWS', angle=14, bearing=-158, move='crane', amount=-8, lens=24, frame=(0, -0.35),
                   fstop=8.0, scale=0.55, light_h=1.3),
        'x2': dict(subject='zach', size='MLS', angle=-6, bearing=-78, move='track', lens=30, frame='right', fstop=3.5),
        'x3': dict(subject='rep1', over='zach', lens=50, frame=(-1 / 3, 1 / 3), fstop=2.8, light_h=1.7),
        'x4': dict(subject='rep1', size='MCU', bearing=22, angle=0, lens=65, frame='right', move='push', amount=0.06,
                   fstop=2.2, light_h=1.7, ignore=('counter', 'counter_top', 'vac_display', 'vac_display_top')),
        'x5': dict(subject='zach', size='MS', angle=-24, bearing=-24, move='push', amount=0.15, lens=30, frame=(0, 0.05),
                   fstop=2.8, ignore=('bt_badge', 'bt_rune', 'counter', 'counter_top')),
    }
    C.build_cameras('hall', actors, specs, shake=0.4)
    C.shot_lights('hall', actors, specs, mood='day', power=0.12, key_side=-1)
