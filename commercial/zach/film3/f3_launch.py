"""The coin (film 3, stream look: red tee, grey cap): a launch pad at a blazing dawn. A white rocket whose nose is a
giant gold coin stands in its gantry.
x1  "He launches a crypto coin."  low wide: Zach in front of the rocket like a mission commander.
x2  "Just by thinking about it."  CU, eyes glow; behind him the engines light and the rocket goes; he never looks.
x3  "3 days later, it's made him over $80,000."  money rains down on the pad, the scoreboard counter races up.
x4  "Holy shit."  CU: eyebrows up, eyes glowing, a comic speech bubble pops up next to him."""
import math
import random

import bpy
from mathutils import Vector

import common as C
import f3kit as K

RK = Vector((0.0, 9.0, 0.0))      # rocket base


def build():
    C.world_hdri('the_sky_is_on_fire', 0.9, rot_deg=200)
    C.sun(2.5, (82, 0, 160), (1.0, 0.62, 0.35), 3.0)
    sh = {s['id']: s for s in C.shots_for('launch')}
    x = sh
    C.plane('pad_ground', 200, 200, (0, 0, -0.01), C.mat('pad_sand', (0.35, 0.3, 0.25), 0.9))
    C.cyl('pad', 14.0, 0.3, (0, 6.0, 0.0), C.mat('pad_conc', (0.55, 0.55, 0.53), 0.7), verts=64)
    for i in range(4):
        a = math.radians(45 + 90 * i)
        C.box(f'pad_stripe{i}', (0.3, 9.0, 0.01), (6 * math.cos(a) * 0 + 0, 6.0, 0.16), C.mat('pad_yel', (0.9, 0.7, 0.02), 0.6),
              rot=(0, 0, math.degrees(a)))
    # the rocket
    white = C.mat('rk_white', (0.92, 0.92, 0.9), 0.35)
    black = C.mat('rk_black', (0.02, 0.02, 0.02), 0.4)
    rk = C.link(bpy.data.objects.new('rocket', None))
    C.cyl('rk_body', 0.9, 12.0, (0, 0, 7.0), white, verts=48).parent = rk
    C.cyl('rk_band', 0.91, 0.5, (0, 0, 11.5), black, verts=48).parent = rk
    C.cyl('rk_band2', 0.91, 0.3, (0, 0, 3.0), black, verts=48).parent = rk
    for i in range(4):
        a = math.radians(90 * i)
        fin = C.box(f'rk_fin{i}', (0.08, 1.4, 2.2), (1.1 * math.sin(a), 1.1 * math.cos(a), 1.9), black, rot=(0, 0, -math.degrees(a)))
        fin.parent = rk
    for i in range(3):
        a = math.radians(120 * i)
        C.cyl(f'rk_nozzle{i}', 0.32, 0.6, (0.4 * math.sin(a), 0.4 * math.cos(a), 0.7), C.mat('rk_steel', (0.3, 0.3, 0.32), 0.3, metal=1),
              verts=24).parent = rk
    coin_m = C.image_mat('rk_coin_m', K.T('f3_coin.png'), 0.4)
    coin_m.node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value = 0.8
    coin_m.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = 0.25
    edge = C.mat('rk_coin_edge', (0.85, 0.6, 0.12), 0.25, metal=1.0)
    C.cyl('rk_coin_rim', 1.5, 0.3, (0, 0, 14.5), edge, rot=(90, 0, 0), verts=64).parent = rk
    for sy, rx in ((-0.152, 90), (0.152, -90)):
        d = C.disc(f'rk_coin_face{sy}', 1.5, (0, sy, 14.5), coin_m, rot=(rx, 0, 0 if sy < 0 else 180))
        d.parent = rk
    rk.location = RK
    rk.rotation_euler = (0, 0, math.radians(180))
    # the gantry: a steel lattice tower beside it
    steel = C.mat('gantry', (0.55, 0.12, 0.08), 0.5, metal=0.6)
    for sx in (-0.7, 0.7):
        for sy in (-0.7, 0.7):
            C.box(f'gt_leg{sx}{sy}', (0.15, 0.15, 17.0), (3.2 + sx, RK.y + 1.0 + sy, 8.5), steel)
    for k in range(16):
        C.box(f'gt_rung{k}', (1.55, 1.55, 0.12), (3.2, RK.y + 1.0, 1.0 + k * 1.05), steel)
    # ignition at x2: flames and smoke; the rocket rises through x3
    ig = x['x2']['f0'] + 14
    flame = K.emis('rk_flame', (1.0, 0.55, 0.15), 30.0)
    flames = []
    for i in range(3):
        a = math.radians(120 * i)
        bpy.ops.mesh.primitive_cone_add(vertices=16, radius1=0.45, depth=3.0, location=(0.4 * math.sin(a), 0.4 * math.cos(a), -1.0),
                                        rotation=(math.pi, 0, 0))     # flames point down
        f = bpy.context.active_object
        f.name = f'rk_flame{i}'
        f.data.materials.append(flame)
        f.parent = rk
        f.location = (0.4 * math.sin(a), 0.4 * math.cos(a), -1.0)
        f.visible_shadow = False
        f['cine_ignore'] = True
        f.scale = (0, 0, 0)
        f.keyframe_insert('scale', frame=1)
        f.keyframe_insert('scale', frame=ig - 1)
        for k, fr in enumerate(range(ig, x['x3']['f1'], 2)):
            s = 1.0 + 0.15 * ((k * 7 + i * 3) % 5) / 4
            f.scale = (s, s, s * 1.1)
            f.keyframe_insert('scale', frame=fr)
        flames.append(f)
    fl = C.point('rk_fire_light', RK + Vector((0, -1.5, 1.0)), 0.0, (1.0, 0.55, 0.2), 1.5)
    K.keys(fl.data, 'energy', [(1, 0.0), (ig - 1, 0.0), (ig + 2, 60000.0), (x['x3']['f0'] + 30, 20000.0), (x['x3']['f1'], 0.0)])
    K.puffs('rk_smoke', RK + Vector((0, 0, 0.5)), ig, x['x3']['f0'] + 40, n=40, color=(0.75, 0.72, 0.7), spread=6.0, rise=2.0,
            size=(0.8, 2.6), seed=41, dirn=(0, -1, 0.3), alpha=0.9)
    lift = ig + 10
    K.keys(rk, 'location', [(1, RK), (lift, RK), (x['x3']['f0'] + 20, RK + Vector((0, 0, 9))), (x['x3']['f1'], RK + Vector((0, 0, 140)))])
    for fc in rk.animation_data.action.fcurves:
        for k in fc.keyframe_points:
            k.interpolation = 'BEZIER'
            k.easing = 'EASE_IN'
    # money rain and the scoreboard (x3)
    rnd = random.Random(8)
    bill_m = C.mat('bill_green', (0.36, 0.55, 0.3), 0.75)
    K.falling('money', 'bill', (0.0, -1.0, 4.0), (9.0, 9.0, 8.0), 900, x['x3']['f0'] + 8, x['x3']['f1'] + 60, fall=2.2, seed=12,
              material=bill_m, piece=(0.078, 0.033))
    board = C.box('board_frame', (3.4, 0.2, 1.0), (-3.2, 1.0, 3.6), C.mat('board_black', (0.02, 0.02, 0.02), 0.4), rot=(0, 0, 18))
    C.cyl('board_pole', 0.1, 3.2, (-3.2, 1.08, 1.6), C.mat('board_pole_m', (0.4, 0.4, 0.42), 0.4, metal=0.8))
    frames = [(1, K.T('f3_count_0.png'))]
    f0, f1 = x['x3']['f0'] + 10, x['x3']['f1'] - 16
    for i in range(1, 10):
        u = (i / 9) ** 0.6
        frames.append((int(f0 + (f1 - f0) * u), K.T(f'f3_count_{i}.png')))
    cnt = K.screen_seq('board', 3.2, 0.8, (0, 0, 0), frames, emit=2.2)
    cnt.parent = board
    cnt.location = (0, -0.105, 0)
    cnt.rotation_euler = (math.radians(90), 0, 0)
    bpy.context.view_layer.update()
    board_c = board.matrix_world.translation.copy()
    # Zach
    z = C.zach_actor('stream')
    z.place((0.0, 0.0), 180)
    K.zpose(z, 1, head=(0, -4, 0), smile=0.2, hands='joystick')
    K.zpose(z, x['x2']['f0'], head=(0, -2, 0), smile=0.05, squint=0.3, hands='joystick')
    K.zpose(z, x['x2']['f1'], head=(0, -2, 0), smile=0.1, squint=0.35, hands='joystick')
    K.zpose(z, x['x3']['f0'] + 20, head=(-22, -18, 0), smile=0.5, hands='joystick')
    K.zpose(z, x['x3']['f1'], head=(-28, -20, 0), smile=0.7, hands='joystick')
    K.zpose(z, x['x4']['f0'], head=(0, -4, 0), smile=0.3, hands='joystick')
    K.zpose(z, x['x4']['f0'] + 4, head=(0, -8, 0), smile=0.0, jaw=12, brows=1.0, hands='joystick')
    K.zpose(z, x['x4']['f1'], head=(2, -9, 0), smile=0.2, jaw=11, brows=1.0, hands='joystick')
    C.glow_eyes(z, [(1, 0.0), (x['x2']['f0'] + 4, 0.0), (x['x2']['f0'] + 10, 0.55), (x['x2']['f1'], 0.55), (x['x2']['f1'] + 1, 0.0),
                    (x['x4']['f0'] + 3, 0.0), (x['x4']['f0'] + 6, 0.75), (x['x4']['f1'], 0.6)], size=0.0095)
    bpy.context.view_layer.update()
    import zach
    eye = (zach._world_head(z.rig, 'Bip01 LEye') + zach._world_head(z.rig, 'Bip01 REye')) / 2
    # the speech bubble, up and to his left, facing the x4 camera
    cam4 = eye + Vector((0.18, -0.85, 0.0))
    bp = eye + Vector((-0.08, -0.08, 0.26))
    bub = K.bubble('bubble', bp, 0.34, cam4 - bp)
    K.pop_in(bub, x['x4']['f0'] + 6, scale=(1, 1, 1), overshoot=1.3, dur=6)
    actors = {'zach': z}
    specs = {
        'x1': dict(subject='zach', cam_at=(1.3, -4.6, 0.35), cam_at1=(1.1, -4.0, 0.4), look_at=(0.0, 4.0, 5.2), lens=18, frame=(0, 0),
                   fstop=8, mood='dawn', light=0.4, light_at=(0, 0, 0), key_side=-1, ease='inout'),
        'x2': dict(subject='zach', size='CU', angle=-6, bearing=-12, lens=60, frame=(0, 0.0), fstop=2.0, mood='dawn', light=0.35,
                   key_side=-1),
        'x3': dict(subject='zach', cam_at=(2.6, -4.2, 1.0), cam_at1=(2.4, -3.9, 1.2), look_at=tuple((Vector((0, 0, 1.6)) + board_c) / 2),
                   lens=22, frame=(0, 0), fstop=5.6, mood='dawn', light=0.4, light_at=(0, 0, 0), key_side=-1),
        'x4': dict(subject='zach', cam_at=tuple(cam4), look_at=tuple(eye + Vector((-0.08, 0, 0.06))), lens=40, frame=(0, 0), fstop=2.8,
                   focus=0.86, mood='dawn', light=0.35, light_at=(0, 0, 0), key_side=-1, ignore=('bubble',)),
    }
    C.build_cameras('launch', actors, specs, shake=0.3)
    C.shot_lights('launch', actors, specs, mood='dawn', power=0.4, key_side=-1)
