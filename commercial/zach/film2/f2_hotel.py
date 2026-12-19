"""Hotel room, 28 hours later (film 2): the first cursor by thought, the laugh that shakes the building, the mouse
pointer, "Honestly? Fair." """
import math
import random

import bpy
from mathutils import Vector

import common as C
from set_hotel import laptop, cursor, SW, SH


def build():
    C.world_color((0.9, 0.92, 1.0), 0.1)
    wall = C.mat('hotel_wall', (0.62, 0.55, 0.46), 0.85)
    carpet = C.mat('hotel_carpet', (0.22, 0.2, 0.22), 0.95)
    C.room('hotel', 5.5, 5.5, 2.7, wall, carpet, C.mat('hotel_ceil', (0.85, 0.83, 0.8), 0.9))
    # window wall (-x): daylight through sheers
    C.plane('hotel_window', 2.2, 1.6, (-2.74, -0.6, 1.4), C.mat('h_win', emit=(1, 0.98, 0.94), emit_strength=2.2), rot=(90, 0, 90))
    C.area('hotel_sun', (-2.6, -0.6, 1.5), (0.3, 0.0, 1.0), 2.0, 260.0, (1, 0.96, 0.9), size_y=1.5)
    cur = C.mat('curtain', (0.55, 0.42, 0.3), 0.9)
    for y in (-1.95, 0.75):
        C.box(f'curtain{y}', (0.08, 0.5, 2.3), (-2.68, y, 1.25), cur, bevel=0.03)
    # bed, headboard, art, nightstand + lamp behind him
    C.box('bed_base', (1.7, 2.1, 0.42), (-1.0, 1.65, 0.21), C.mat('bed_base', (0.2, 0.16, 0.13), 0.7), bevel=0.03)
    C.box('duvet', (1.72, 1.7, 0.16), (-1.0, 1.45, 0.5), C.mat('duvet', (0.93, 0.93, 0.9), 0.9), bevel=0.06)
    C.box('runner', (1.74, 0.4, 0.17), (-1.0, 0.95, 0.51), C.mat('runner', (0.35, 0.18, 0.12), 0.8), bevel=0.05)
    for x in (-1.4, -0.6):
        C.box(f'pillow{x}', (0.6, 0.3, 0.16), (x, 2.45, 0.66), C.mat('duvet', (0.93, 0.93, 0.9), 0.9), bevel=0.07)
    C.box('headboard', (1.9, 0.08, 1.1), (-1.0, 2.71, 0.85), C.mat('headboard', (0.3, 0.24, 0.2), 0.6), bevel=0.02)
    C.plane('hotel_art', 1.0, 0.75, (-1.0, 2.74, 1.85), C.mat('art', image=f'{C.TEX}/hotel_art.png', rough=0.5), rot=(90, 0, 0))
    try:
        C.ph('ClassicNightstand_01', (0.35, 2.45, 0), rot_z=180)
    except Exception as e:
        print('nightstand', e)
    C.cyl('lamp_base', 0.07, 0.4, (0.35, 2.45, 0.78), C.mat('brass', (0.8, 0.6, 0.3), 0.3, metal=1.0))
    C.cyl('lamp_shade', 0.17, 0.25, (0.35, 2.45, 1.1), C.mat('shade', (0.95, 0.88, 0.75), 0.8, emit=(1, 0.8, 0.55),
                                                                  emit_strength=1.5))
    C.point('lamp_bulb', (0.35, 2.45, 1.08), 25.0, (1, 0.75, 0.5), 0.08)
    # desk in front of him with the laptop facing him
    table = C.mat('desk', (0.33, 0.22, 0.14), 0.45)
    C.box('desk_top', (1.2, 0.62, 0.04), (0.3, -0.78, 0.74), table, bevel=0.005)
    for dx in (-0.55, 0.55):
        for dy in (-0.27, 0.27):
            C.box(f'desk_leg{dx}{dy}', (0.04, 0.04, 0.72), (0.3 + dx, -0.78 + dy, 0.36), table)
    cup = C.cyl('cup', 0.04, 0.1, (0.72, -0.7, 0.81), C.mat('cup', (0.95, 0.95, 0.95), 0.3))
    root, scr = laptop((0.3, -0.66, 0.76))

    z = C.zach_actor('godspeed')
    z.place((0.3, 0.2), 180)
    sh = {s['id']: s for s in C.shots_for('hotel')}
    rnd = random.Random(5)
    targets = [(rnd.uniform(160, 1120), rnd.uniform(140, 680)) for _ in range(9)]
    def local(px, py):
        return Vector(((px / 1280 - 0.5) * SW, (0.5 - py / 800) * SH, 0.0012))
    cur = cursor(scr)
    h2, h5 = sh['h2']['f0'], sh['h5']['f0']
    path = [(1, (640, 400)), (h2, (640, 400)), (h2 + 14, (600, 430)), (h2 + 34, targets[0]), (h2 + 60, targets[2]),
            (sh['h4']['f1'], targets[4]), (h5, (targets[6][0] - 160, targets[6][1] + 70)), (h5 + 30, targets[6]),
            (sh['h6']['f1'], targets[6])]
    wob = random.Random(2)
    for f, (px, py) in path:
        cur.location = local(px + wob.uniform(-6, 6), py + wob.uniform(-6, 6))
        cur.keyframe_insert('location', frame=f)
    bpy.context.view_layer.update()
    scr_w = scr.matrix_world
    centre = scr_w @ Vector((0, 0, 0))
    t2 = scr_w @ local(*targets[0])
    t6 = scr_w @ local(*targets[6])

    def pose(f, h, smile=0.65, jaw=0.0):
        C.zach_pose(z, f, head=(h[0], h[1] + 9, h[2]), smile=smile, jaw=jaw)
    C.idle_keys(z, sh['h1']['f0'], sh['h2']['f1'], lambda f, h: pose(f, h), every=24, amp=1.2, seed=4)
    # the laugh (h3, h4): head back, jaw pumping, bigger in h4
    f, k = sh['h3']['f0'], 0
    while f <= sh['h4']['f1']:
        up = 1 if k % 2 == 0 else 0
        big = 1.6 if f >= sh['h4']['f0'] else 1.0
        C.zach_pose(z, f, head=(2 * math.sin(k), (-6 - 3 * up) * big, 2 * math.sin(k * 0.7)), smile=1.25,
                    jaw=(4 + 6 * up) * big)
        f += 3
        k += 1
    C.idle_keys(z, sh['h5']['f0'], sh['h5']['f1'], lambda f, h: pose(f, (h[0] * 0.5, h[1] * 0.5 - 7, h[2]), smile=0.5),
                every=30, amp=1.0, seed=6)
    C.zach_pose(z, sh['h6']['f0'], head=(-3, 0, -4), smile=0.9)
    C.zach_pose(z, sh['h6']['f0'] + 14, head=(-5, -3, -7), smile=1.2)
    C.zach_pose(z, sh['h6']['f1'], head=(-5, -3, -7), smile=1.2)
    # the room shakes with the laugh (h4): lamp, art, cup, curtains rattle
    rr = random.Random(9)
    shakers = [bpy.data.objects[n] for n in ('lamp_shade', 'lamp_base', 'hotel_art', 'headboard')] + [cup]
    h40, h41 = sh['h4']['f0'], sh['h4']['f1']
    for o in shakers:
        base_loc, base_rot = o.location.copy(), o.rotation_euler.copy()
        for f in (h40 - 1, h41 + 1):
            o.location, o.rotation_euler = base_loc, base_rot
            o.keyframe_insert('location', frame=f)
            o.keyframe_insert('rotation_euler', frame=f)
        for f in range(h40, h41 + 1, 2):
            o.location = base_loc + Vector((rr.uniform(-0.012, 0.012), rr.uniform(-0.012, 0.012), rr.uniform(0, 0.01)))
            o.rotation_euler = (base_rot.x + rr.uniform(-0.03, 0.03), base_rot.y + rr.uniform(-0.05, 0.05), base_rot.z)
            o.keyframe_insert('location', frame=f)
            o.keyframe_insert('rotation_euler', frame=f)
    # the art ends up crooked
    art = bpy.data.objects['hotel_art']
    art.rotation_euler.y = math.radians(9)
    art.keyframe_insert('rotation_euler', frame=h41 + 2)

    actors = {'zach': z}
    specs = {
        'h1': dict(subject='zach', size='WS', angle=12, bearing=-140, lens=20, frame=(0, -0.05), fstop=5.6, move='push',
                   amount=0.12, scale=1.2, ignore=('lap_lid', 'lap_screen', 'desk_top')),
        'h2': dict(subject='zach', look_at=tuple(t2), cam_at=tuple(t2 + Vector((0.05, 0.24, 0.07))),
                   cam_at1=tuple(t2 + Vector((0.04, 0.17, 0.05))), lens=45, frame=(0.0, 0.0), fstop=8.0, focus=0.22,
                   light_at=tuple(t2), light_h=0.5),
        'h3': dict(subject='zach', size='CU', bearing=-28, angle=-8, lens=60, frame='left', move='push', amount=0.05,
                   fstop=2.2, ignore=('lap_lid', 'lap_screen', 'desk_top')),
        'h4': dict(subject='zach', size='MLS', angle=6, bearing=34, lens=24, frame=(0, 0), fstop=4.0, scale=1.2,
                   shake='HANDYCAM_RUN', shake_amt=1.6, ignore=('lap_lid', 'lap_screen', 'desk_top', 'cup')),
        'h5': dict(subject='zach', look_at=tuple(t6), cam_at=tuple(t6 + Vector((0.04, 0.26, 0.07))),
                   cam_at1=tuple(t6 + Vector((0.03, 0.19, 0.05))), lens=45, frame=(0.0, 0.0), fstop=8.0, focus=0.22,
                   light_at=tuple(t6), light_h=0.5),
        'h6': dict(subject='zach', size='MCU', bearing=-14, angle=-10, lens=70, frame='right', move='push', amount=0.2,
                   fstop=2.0, ignore=('lap_lid', 'lap_screen', 'desk_top', 'cup')),
    }
    C.build_cameras('hotel', actors, specs, shake=0.35)
    C.shot_lights('hotel', actors, specs, mood='dawn', power=0.08, key_side=-1)
