"""Zach's den at night (film 3, den look: maroon tee). New room: a deep green slatted media wall, a wall TV, a walnut
coffee table with a console and a controller, a brass floor lamp, a tall window on the city.
d1  "Laptop."  snap CU: the laptop on the side table wakes up by itself.
d2  "TV."      snap CU: the TV pops on (his game).
d3  "Xbox."    snap CU: the controller on the table lights up. Nobody is holding it.
d4  "All with his brain." wide: everything running, Zach perfectly still in the middle of it.
d6  "not touching the controller." low across the table: the untouched controller sharp in front, racks to Zach
    laughing his head off, eyes faintly glowing; his game behind the camera still winning."""
import math

import bpy
from mathutils import Vector

import cine
import common as C
import f3kit as K


def build():
    C.world_color((0.01, 0.012, 0.02), 0.0)
    wall = C.mat('den_wall', (0.12, 0.11, 0.1), 0.85)
    C.room('den', 5.0, 5.0, 2.6, wall, C.mat('den_floor', (0.09, 0.06, 0.04), 0.35), C.mat('den_ceil', (0.05, 0.05, 0.05), 0.9))
    sh = {s['id']: s for s in C.shots_for('den')}
    # media wall: deep green panel with vertical walnut slats
    green = C.mat('den_green', (0.02, 0.07, 0.05), 0.7)
    walnut = C.mat('den_walnut', (0.2, 0.1, 0.05), 0.45)
    C.box('den_panel', (3.2, 0.04, 2.6), (0, -2.47, 1.3), green)
    for i in range(30):
        C.box(f'den_slat{i}', (0.035, 0.03, 2.6), (-1.6 + 0.11 * i, -2.43, 1.3), walnut)
    C.box('den_console_unit', (2.4, 0.4, 0.45), (0, -2.25, 0.225), walnut, bevel=0.01)
    C.box('den_tv_frame', (1.5, 0.05, 0.86), (0, -2.38, 1.38), C.mat('den_tv_black', (0.01, 0.01, 0.012), 0.2))
    tv = K.screen_seq('den_tv', 1.44, 0.81, (0, -2.352, 1.38), [(1, K.T('f3_black.png')), (sh['d2']['f0'] + 3, K.T('f3_game_zplay.png')),
                                                                (sh['d6']['f0'], K.T('f3_game_zach.png'))], rot=(90, 0, 180), emit=1.4)
    tvlight = C.area('den_tv_light', (0, -2.2, 1.38), (0, 0, 1.1), 1.4, 0.0, (0.55, 0.75, 1.0), size_y=0.8)
    K.keys(tvlight.data, 'energy', [(1, 0.0), (sh['d2']['f0'] + 2, 0.0), (sh['d2']['f0'] + 3, 160.0)], 'CONSTANT')
    # the console in the unit, the controller on the coffee table
    C.box('den_xbox', (0.3, 0.3, 0.07), (0.7, -2.2, 0.485), C.mat('den_xbox_m', (0.9, 0.9, 0.9), 0.4), bevel=0.01)
    xled = C.box('den_xled', (0.012, 0.004, 0.012), (0.62, -2.351, 0.49), K.emis('den_xled_m', (1, 1, 1), 0.0))
    K.key_socket(xled.data.materials[0].node_tree.nodes['Emission'].inputs['Strength'], [(1, 0.0), (sh['d3']['f0'] + 2, 0.0),
                                                                                        (sh['d3']['f0'] + 3, 30.0)], 'CONSTANT')
    TOP = 0.42
    C.box('den_ctable', (1.1, 0.6, 0.05), (0, -1.15, TOP - 0.025), walnut, bevel=0.01)
    for sx in (-0.5, 0.5):
        for sy in (-0.25, 0.25):
            C.cyl(f'den_cleg{sx}{sy}', 0.022, TOP - 0.05, (sx, -1.15 + sy, (TOP - 0.05) / 2), C.mat('den_brass', (0.7, 0.5, 0.2), 0.3, metal=1))
    pad, padled = K.controller('den_pad', (0.1, -1.08, TOP + 0.02), color=(0.06, 0.06, 0.065), led=(0.2, 0.9, 0.3))
    pad.rotation_euler = (0, 0, math.radians(-14))
    K.key_socket(padled, [(1, 0.0), (sh['d3']['f0'] + 2, 0.0), (sh['d3']['f0'] + 3, 14.0)], 'CONSTANT')
    C.cyl('den_mug', 0.04, 0.09, (-0.35, -1.25, TOP + 0.045), C.mat('den_mug_m', (0.85, 0.85, 0.8), 0.3))
    # side table with the laptop, angled at him
    C.cyl('den_stable', 0.25, 0.04, (0.85, -0.55, 0.6), walnut)
    C.cyl('den_stable_leg', 0.03, 0.58, (0.85, -0.55, 0.29), C.mat('den_brass', (0.7, 0.5, 0.2), 0.3, metal=1))
    lap = C.link(bpy.data.objects.new('den_laptop', None))
    C.box('den_lap_base', (0.32, 0.22, 0.015), (0, 0, 0.0075), C.mat('den_alu', (0.6, 0.6, 0.62), 0.3, metal=0.8)).parent = lap
    lid = C.box('den_lap_lid', (0.32, 0.01, 0.21), (0, 0.11, 0.11), C.mat('den_alu', (0.6, 0.6, 0.62), 0.3, metal=0.8), rot=(-12, 0, 0))
    lid.parent = lap
    scr = K.screen_seq('den_lap_scr', 0.3, 0.19, (0, 0.104, 0.11), [(1, K.T('f3_black.png')), (sh['d1']['f0'] + 3, K.T('f3_laptop.png'))],
                       rot=(78, 0, 0), emit=1.3)
    scr.parent = lap
    lap.location = (0.85, -0.55, 0.62)
    lap.rotation_euler = (0, 0, math.radians(-120))
    # brass floor lamp (warm practical) and the window on the city
    C.cyl('den_lamp_pole', 0.015, 1.6, (-1.3, -0.4, 0.8), C.mat('den_brass', (0.7, 0.5, 0.2), 0.3, metal=1))
    C.cyl('den_lamp_shade', 0.2, 0.25, (-1.3, -0.4, 1.65), C.mat('den_shade', (0.95, 0.85, 0.65), 0.8, emit=(1, 0.75, 0.45),
                                                                    emit_strength=1.2))
    C.point('den_lamp', (-1.3, -0.4, 1.6), 55.0, (1.0, 0.7, 0.4), 0.15)
    C.plane('den_window', 1.6, 1.8, (-2.49, -0.2, 1.4), C.image_mat('den_win_m', K.T('f3_skyline.png'), 1.0), rot=(90, 0, 90))
    C.box('den_rug', (2.6, 1.8, 0.01), (0, -0.9, 0.005), C.mat('den_rug_m', (0.25, 0.22, 0.2), 0.95))

    z = C.zach_actor('den')
    z.place((0, 0), 180)
    d = sh
    # dead still through d1-d4 (only a blink-free micro drift), then the laugh
    C.zach_pose(z, d['d1']['f0'], head=(0, 2, 0), smile=0.4)
    C.zach_pose(z, d['d4']['f1'], head=(0, 2, 0), smile=0.45)
    f = d['d6']['f0']
    i = 0
    while f <= d['d6']['f1']:
        C.zach_pose(z, f, head=(3 + (2 if i % 2 else -2), -6 if i % 2 else -2, 2), smile=1.45, jaw=13 if i % 2 else 6)
        f += 3
        i += 1
    C.glow_eyes(z, [(1, 0.0), (d['d6']['f0'] + 4, 0.0), (d['d6']['f0'] + 10, 0.5)])

    bpy.context.view_layer.update()
    padp = pad.matrix_world.translation.copy()
    lapc = scr.matrix_world.translation.copy()
    lapn = (scr.matrix_world.to_3x3() @ Vector((0, 0, 1))).normalized()
    C.PROPS['pad'] = (tuple(padp), 0)
    cine.EYES['pad'] = 0.0
    actors = {'zach': z}
    specs = {
        'd1': dict(subject='zach', look_at=tuple(lapc), cam_at=tuple(lapc + lapn * 0.42 + Vector((0.08, 0, 0.05))),
                   cam_at1=tuple(lapc + lapn * 0.34 + Vector((0.06, 0, 0.04))), lens=35, frame=(0, 0), fstop=2.4, focus=0.4,
                   light_at=tuple(lapc), light_h=0.3, mood='night', light=0.15),
        'd2': dict(subject='zach', look_at=(0, -2.35, 1.38), cam_at=(0.55, -0.75, 1.2), cam_at1=(0.5, -0.95, 1.22), lens=40,
                   frame=(0, 0), fstop=2.8, focus=1.6, light_at=(0, -2, 0), mood='night', light=0.1, dutch=-6),
        'd3': dict(subject='zach', look_at=tuple(padp), cam_at=tuple(padp + Vector((0.18, -0.32, 0.16))),
                   cam_at1=tuple(padp + Vector((0.14, -0.26, 0.12))), lens=40, frame=(0, 0), fstop=2.0, focus=0.36,
                   light_at=tuple(padp), light_h=0.3, mood='night', light=0.12),
        'd4': dict(subject='zach', cam_at=(0.95, 1.15, 1.75), cam_at1=(0.85, 1.35, 1.85), look_at=(0.0, -1.3, 0.95), lens=22,
                   frame=(0, 0), fstop=5.6, mood='night', light=0.45, key_side=1, light_at=(0, 0, 0)),
        'd6': dict(subject='zach', cam_at=tuple(padp + Vector((0.07, -0.3, 0.0))), cam_at1=tuple(padp + Vector((0.06, -0.24, 0.005))),
                   look_at=(0.02, -0.2, 1.02), lens=30, frame=(0, 0.0), fstop=2.0, focus=('rack', 'pad', 'zach', 0.15, 0.55),
                   mood='night', light=0.35, key_side=1, ignore=('den_pad_body',)),
    }
    C.build_cameras('den', actors, specs, shake=0.2)
    C.shot_lights('den', actors, specs, mood='night', power=0.5, key_side=1)
