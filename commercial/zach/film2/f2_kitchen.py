"""Kitchen table (film 2): where does the money go? The fundraiser bar fills (m1), the medical bills get PAID (m2),
later a CU of Zach smiling: "he put a computer in his brain" (m3)."""
import math

import bpy
from mathutils import Vector

import common as C
from set_hotel import laptop, SW, SH

TOP = 0.76


def build():
    C.world_color((0.95, 0.92, 0.88), 0.12)
    C.room('kit', 6, 6, 2.7, C.mat('kit_wall', (0.86, 0.82, 0.74), 0.85), C.mat('kit_floor', (0.55, 0.5, 0.45), 0.35),
           C.mat('kit_ceil', (0.93, 0.92, 0.9), 0.9))
    C.plane('kit_window', 1.8, 1.2, (-2.99, 0.0, 1.55), C.mat('k_win', emit=(1, 0.97, 0.9), emit_strength=2.2), rot=(90, 0, 90))
    C.area('kit_sun', (-2.85, 0.0, 1.6), (0, 0, 0.8), 1.8, 260.0, (1, 0.94, 0.85), size_y=1.2)
    C.area('kit_fill', (1.5, -2.5, 2.5), (0, 0, 0.8), 2.5, 110.0, (0.95, 0.95, 1.0))
    cab = C.mat('cabinet_k', (0.35, 0.45, 0.42), 0.5)
    C.box('counter_back', (4.0, 0.62, 0.9), (0.6, 2.65, 0.45), cab, bevel=0.01)
    C.box('countertop_back', (4.04, 0.66, 0.04), (0.6, 2.65, 0.92), C.mat('stone', (0.85, 0.84, 0.8), 0.25))
    C.box('upper_cab', (4.0, 0.35, 0.75), (0.6, 2.8, 1.95), cab, bevel=0.01)
    C.box('fridge', (0.9, 0.7, 1.85), (2.4, 2.55, 0.925), C.mat('fridge', (0.8, 0.8, 0.82), 0.25, metal=0.6), bevel=0.02)
    C.box('backsplash', (4.0, 0.02, 0.6), (0.6, 2.98, 1.25), C.mat('tile', (0.92, 0.92, 0.9), 0.2))
    wood = C.mat('table_wood', (0.45, 0.3, 0.18), 0.4)
    C.box('table_top', (1.6, 0.95, 0.045), (0, -0.3, TOP - 0.0225), wood, bevel=0.005)
    for dx in (-0.72, 0.72):
        for dy in (-0.38, 0.38):
            C.box(f't_leg{dx}{dy}', (0.06, 0.06, TOP - 0.045), (dx, -0.3 + dy, (TOP - 0.045) / 2), wood)
    for k, (x, rz) in enumerate(((-0.75, 0), (0.75, 0))):
        try:
            C.ph('dining_chair_02', (x * 1.3, -0.3, 0), rot_z=90 if x < 0 else -90)
        except Exception as e:
            print('chair', e)
    C.cyl('mug', 0.045, 0.1, (0.55, -0.15, TOP + 0.05), C.mat('mug', (0.9, 0.3, 0.2), 0.35))
    sh = {s['id']: s for s in C.shots_for('kitchen')}
    # bills spread on the table, each gets a PAID stamp slam
    red = C.mat('paid_red', (0.75, 0.04, 0.04), 0.6)
    spots = [(-0.42, -0.42, 12), (-0.18, -0.55, -8), (-0.5, -0.12, -20), (-0.22, -0.22, 5)]
    slam0 = sh['m2']['f0'] + 3
    for i, (x, y, rz) in enumerate(spots):
        C.plane(f'bill{i}', 0.216, 0.279, (x, y, TOP + 0.001 + i * 0.0015), C.mat(f'bill{i}', image=f'{C.TEX}/bill_{i}.png',
                rough=0.8), rot=(0, 0, rz))
        t = C.text(f'paid{i}', 'PAID', (x, y, TOP + 0.01 + i * 0.0015), size=0.085, material=red,
                   font=C.font('Anton-Regular.ttf'), rot=(0, 0, rz + 18))
        fs = slam0 + i * 5
        for f, s, zz in ((1, 0.0, 0.05), (fs - 1, 0.0, 0.05), (fs, 1.8, 0.03), (fs + 2, 1.0, 0.0), (fs + 4, 1.06, 0.0),
                         (fs + 6, 1.0, 0.0)):
            t.scale = (s, s, s)
            t.location.z = TOP + 0.008 + i * 0.0015 + zz
            t.keyframe_insert('scale', frame=f)
            t.keyframe_insert('location', frame=f)
        t['cine_ignore'] = True
    # the laptop with the fundraiser page; the bar fills
    root, scr = laptop((0.2, -0.02, TOP), rot_z=180, tex='fundraiser.png', name='klap')
    bar = C.box('klap_bar', (1.0, 1.0, 1.0), (0, 0, 0), C.mat('bar_green', (0.1, 0.7, 0.35), 0.4, emit=(0.15, 0.85, 0.4),
                                                               emit_strength=1.5))
    for v in bar.data.vertices:                                  # origin at the bar's left end
        v.co.x += 0.5
    x0 = (660 / 1280 - 0.5) * SW
    x1 = (1220 / 1280 - 0.5) * SW
    yb = (0.5 - 395 / 800) * SH
    bar.parent = scr
    bar.location = (x0, yb, 0.0008)
    f2 = sh['m1']['f0']
    for f, u in ((1, 0.08), (f2 + 3, 0.08), (f2 + 22, 0.7), (sh['m1']['f1'], 1.0)):
        bar.scale = (max(0.001, (x1 - x0) * u), 0.0055, 0.0004)
        bar.keyframe_insert('scale', frame=f)
    bpy.context.view_layer.update()
    sc_c = scr.matrix_world.translation.copy()
    sc_n = (scr.matrix_world.to_3x3() @ Vector((0, 0, 1))).normalized()
    bar_c = scr.matrix_world @ Vector(((x0 + x1) / 2, yb + 0.01, 0))

    z = C.zach_actor('godspeed')
    z.place((0.15, 0.78), 180)
    C.idle_keys(z, sh['m1']['f0'], sh['m3']['f1'], lambda f, h: C.zach_pose(z, f, head=(h[0], h[1] + 6, h[2]), smile=0.8),
                every=26, amp=1.4, seed=41)
    C.zach_pose(z, sh['m3']['f0'], head=(-1, 2, -1), smile=0.9)
    C.zach_pose(z, sh['m3']['f0'] + 14, head=(-4, -4, -3), smile=1.25)
    C.zach_pose(z, sh['m3']['f1'], head=(-4, -4, -3), smile=1.25)
    bills = Vector((-0.33, -0.33, TOP))
    actors = {'zach': z}
    specs = {
        # straight down on the bills: the stamps slam in toward the lens (film 1 shot these at 45 degrees)
        'm2': dict(subject='zach', look_at=tuple(bills), cam_at=tuple(bills + Vector((0.01, -0.03, 0.78))),
                   cam_at1=tuple(bills + Vector((0.01, -0.025, 0.62))), lens=32, frame=(0, 0), fstop=4.0, focus=0.7,
                   light_at=tuple(bills), light_h=0.5, dutch=12),
        # low and from the side, the bar racing across the screen
        'm1': dict(subject='zach', look_at=tuple(bar_c), cam_at=tuple(sc_c + sc_n * 0.36 + Vector((0.22, 0, -0.06))),
                   cam_at1=tuple(sc_c + sc_n * 0.28 + Vector((0.16, 0, -0.05))), lens=30, frame=(0, 0), fstop=2.4,
                   focus=0.38, light_at=tuple(sc_c), light_h=0.5, dutch=-8),
        'm3': dict(subject='zach', size='CU', bearing=28, angle=-14, lens=60, frame='left', move='push', amount=0.12, fstop=2.0,
                   ignore=('klap_lid', 'klap_screen', 'klap_bar', 'table_top')),
    }
    C.build_cameras('kitchen', actors, specs, shake=0.35)
    C.shot_lights('kitchen', actors, specs, mood='dawn', power=0.1, key_side=-1)
