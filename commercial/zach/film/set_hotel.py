"""Hotel room, 28 hours after surgery: the first cursor moved by thought, the laugh, the emotional push-in."""
import math
import random

import bpy
from mathutils import Vector

import common as C

SW, SH = 0.31, 0.194          # screen size in metres (1280x800 texture)


def laptop(loc, rot_z=180, tex='laptop_cursor.png', name='lap'):
    root = C.link(bpy.data.objects.new(f'{name}_root', None))
    shell = C.mat('laptop_shell', (0.55, 0.56, 0.58), 0.3, metal=0.6)
    keys = C.mat('laptop_keys', (0.05, 0.05, 0.06), 0.6)
    C.box(f'{name}_base', (0.34, 0.24, 0.018), (0, 0, 0.009), shell, bevel=0.004).parent = root
    C.box(f'{name}_kb', (0.29, 0.11, 0.002), (0, 0.035, 0.0185), keys).parent = root
    C.box(f'{name}_pad', (0.1, 0.06, 0.001), (0, -0.075, 0.0182), C.mat('pad', (0.4, 0.4, 0.42), 0.4)).parent = root
    piv = C.link(bpy.data.objects.new(f'{name}_hinge', None))
    piv.parent = root
    piv.location = (0, 0.118, 0.018)
    piv.rotation_euler = (math.radians(-14), 0, 0)
    C.box(f'{name}_lid', (0.34, 0.01, 0.225), (0, 0.006, 0.1125), shell, bevel=0.004).parent = piv
    scr = C.plane(f'{name}_screen', SW, SH, (0, -0.0005, 0.118), C.image_mat(f'{name}_scr', f'{C.TEX}/{tex}', emit=1.6),
                  rot=(90, 0, 0))
    scr.parent = piv
    root.location = loc
    root.rotation_euler = (0, 0, math.radians(rot_z))
    bpy.context.view_layer.update()
    return root, scr


def cursor(scr, name='cursor'):
    pts = [(0, 0), (0, -0.017), (0.0042, -0.0132), (0.0072, -0.0195), (0.0098, -0.0183), (0.0068, -0.0122), (0.0122, -0.0122)]
    me = bpy.data.meshes.new(name)
    me.from_pydata([(x, y, 0) for x, y in pts], [], [list(range(len(pts)))])
    o = C.link(bpy.data.objects.new(name, me))
    o.data.materials.append(C.mat('cursor_white', emit=(1, 1, 1), emit_strength=2.5))
    me2 = bpy.data.meshes.new(name + '_edge')
    c = Vector((0.004, -0.009, 0))
    me2.from_pydata([tuple((Vector((x, y, 0)) - c) * 1.28 + c + Vector((0, 0.0008, -0.0004))) for x, y in pts], [],
                    [list(range(len(pts)))])
    e = C.link(bpy.data.objects.new(name + '_edge', me2))
    e.data.materials.append(C.mat('cursor_black', (0, 0, 0), 0.5))
    e.parent = o
    o.parent = scr
    return o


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
    C.cyl('cup', 0.04, 0.1, (0.72, -0.7, 0.81), C.mat('cup', (0.95, 0.95, 0.95), 0.3))
    root, scr = laptop((0.3, -0.66, 0.76))

    z = C.zach_actor('godspeed')
    z.place((0.3, 0.2), 180)
    sh = {s['id']: s for s in C.shots_for('hotel')}
    # the cursor wanders from target to target (positions match gfx.laptop_desktop)
    rnd = random.Random(5)
    targets = [(rnd.uniform(160, 1120), rnd.uniform(140, 680)) for _ in range(9)]
    def local(px, py):
        return Vector(((px / 1280 - 0.5) * SW, (0.5 - py / 800) * SH, 0.0012))
    cur = cursor(scr)
    path = [(sh['h1']['f0'], (640, 400)), (sh['h1']['f0'] + 10, (600, 430)), (sh['h1']['f0'] + 26, targets[0]),
            (sh['h2']['f0'] + 6, targets[2]), (sh['h2']['f0'] + 30, targets[4]), (sh['h3']['f0'] + 20, targets[5]),
            (sh['h4']['f0'] + 8, (targets[6][0] - 120, targets[6][1] + 60)), (sh['h4']['f0'] + 34, targets[6]),
            (sh['h5']['f1'], targets[6])]
    wob = random.Random(2)
    for f, (px, py) in path:
        cur.location = local(px + wob.uniform(-6, 6), py + wob.uniform(-6, 6))
        cur.keyframe_insert('location', frame=f)
    bpy.context.view_layer.update()
    scr_w = scr.matrix_world
    centre = scr_w @ Vector((0, 0, 0))
    t6 = scr_w @ local(*targets[6])
    C.PROPS['screen'] = ((centre.x, centre.y, centre.z), 0.0)

    def pose(f, h, smile=0.65, jaw=0.0):
        C.zach_pose(z, f, head=(h[0], h[1] + 9, h[2]), smile=smile, jaw=jaw)     # looking down at the laptop
    C.idle_keys(z, sh['h1']['f0'], sh['h2']['f1'], lambda f, h: pose(f, h), every=24, amp=1.2, seed=4)
    # the laugh: head back, jaw pumping
    f = sh['h3']['f0']
    k = 0
    while f <= sh['h3']['f1']:
        up = 1 if k % 2 == 0 else 0
        C.zach_pose(z, f, head=(2 * math.sin(k), -6 - 3 * up, 2 * math.sin(k * 0.7)), smile=1.25, jaw=4 + 6 * up)
        f += 3
        k += 1
    C.idle_keys(z, sh['h4']['f0'], sh['h5']['f1'], lambda f, h: pose(f, (h[0] * 0.5, h[1] * 0.5 - 7, h[2]), smile=0.45),
                every=30, amp=1.0, seed=6)

    actors = {'zach': z}
    head = Vector((0.3, 0.2, 0)) + Vector((0, -C.cine.EYE_FWD.get('zach', 0.1), z.eye))
    specs = {
        'h1': dict(subject='zach', look_at=tuple(centre), cam_at=(0.42, -0.2, 1.08), cam_at1=(0.40, -0.26, 1.06), lens=32,
                   frame=(0, 0), fstop=4.0, focus=0.55, light_at=tuple(centre), light_h=0.6),
        'h2': dict(subject='zach', look_at=tuple(centre), cam_at=(0.98, 0.16, 1.36), cam_at1=(0.93, 0.1, 1.34), lens=30,
                   frame=(-0.22, -0.05), fstop=2.8, focus=1.55, light_at=(0.3, -0.2, 0)),
        'h3': dict(subject='zach', size='CU', bearing=-28, angle=2, lens=60, frame='left', move='push', amount=0.05, fstop=2.2,
                   ignore=('lap_lid', 'lap_screen', 'desk_top')),
        'h4': dict(subject='zach', look_at=tuple(t6), cam_at=tuple(t6 + Vector((0.05, 0.20, 0.06))),
                   cam_at1=tuple(t6 + Vector((0.04, 0.15, 0.045))), lens=50, frame=(0.0, 0.0), fstop=8.0, focus=0.19,
                   light_at=tuple(t6), light_h=0.5),
        'h5': dict(subject='zach', size='MCU', bearing=-14, angle=-10, lens=70, frame='right', move='push', amount=0.22,
                   fstop=2.0, ignore=('lap_lid', 'lap_screen', 'desk_top', 'cup')),
    }
    C.build_cameras('hotel', actors, specs, shake=0.35)
    C.shot_lights('hotel', actors, specs, mood='dawn', power=0.08, key_side=-1)
