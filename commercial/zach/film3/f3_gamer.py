"""The 12-year-old (film 3), pushed cartoon-far as the user asked: an RGB gamer bedroom at night.
g1  "Somewhere, a 12-year-old": leaning into the monitor, headset on, button-mashing, mouth open in concentration.
g3  (after "his ass kicked"): ELIMINATED on his screen; his face goes tomato red, steam blasts out of both ears, he
    screams, and every LED strip in the room turns red with him.
g4  (slow-mo): he hauls the controller overhead and spikes it; it flies at the lens and bursts (-> black, the factory)."""
import math

import bpy
from mathutils import Vector

import common as C
import f3kit as K
import zach

SEAT = 0.46


def build():
    C.world_color((0.01, 0.005, 0.02), 0.0)
    wall = C.mat('g_wall', (0.035, 0.03, 0.06), 0.8)
    C.room('groom', 3.6, 3.6, 2.5, wall, C.mat('g_carpet', (0.05, 0.05, 0.07), 0.95))
    sh = {s['id']: s for s in C.shots_for('gamer')}
    g1, g3, g4 = sh['g1'], sh['g3'], sh['g4']
    # RGB strips along the top of three walls and under the desk: cyan/purple, then all red at the meltdown
    led = K.emis('g_led', (0.6, 0.1, 1.0), 9.0)
    col = led.node_tree.nodes['Emission'].inputs['Color']
    K.key_socket(col, [(1, (0.6, 0.1, 1.0, 1)), (g1['f0'] + 12, (0.1, 0.8, 1.0, 1)), (g3['f0'] + 2, (0.1, 0.8, 1.0, 1)),
                       (g3['f0'] + 4, (1.0, 0.03, 0.02, 1))], 'CONSTANT')
    for nm, size, loc in (('n', (3.6, 0.03, 0.03), (0, -1.78, 2.42)), ('e', (0.03, 3.6, 0.03), (1.78, 0, 2.42)),
                          ('w', (0.03, 3.6, 0.03), (-1.78, 0, 2.42)), ('desk', (1.5, 0.02, 0.02), (0, -0.82, 0.7))):
        C.box(f'g_strip_{nm}', size, loc, led)
    for nm, loc in (('a', (1.6, -1.6, 2.2)), ('b', (-1.6, -1.6, 2.2)), ('c', (1.6, 1.4, 2.2))):
        lt = C.point(f'g_glow_{nm}', loc, 60.0, (0.6, 0.1, 1.0), 0.3)
        for f, c in ((1, (0.6, 0.15, 1.0)), (g1['f0'] + 12, (0.15, 0.7, 1.0)), (g3['f0'] + 4, (1.0, 0.05, 0.03))):
            lt.data.color = c
            lt.data.keyframe_insert('color', frame=f)
        for fc in lt.data.animation_data.action.fcurves:
            for k in fc.keyframe_points:
                k.interpolation = 'CONSTANT'
    # desk, a huge monitor, cans, posters
    blk = C.mat('g_black', (0.02, 0.02, 0.025), 0.4)
    C.box('g_desk', (1.6, 0.7, 0.04), (0, -1.15, 0.74), blk, bevel=0.01)
    for sx in (-0.75, 0.75):
        C.box(f'g_dleg{sx}', (0.05, 0.6, 0.72), (sx, -1.15, 0.36), blk)
    C.box('g_mon_back', (1.12, 0.05, 0.64), (0, -1.42, 1.15), blk, bevel=0.01)
    mon = K.screen_seq('g_monitor', 1.06, 0.6, (0, -1.392, 1.15), [(1, K.T('f3_game_play.png')),
                                                                     (g3['f0'], K.T('f3_game_kid.png'))], rot=(90, 0, 180), emit=1.6)
    mon['cine_ignore'] = True
    C.area('g_screen_light', (0, -1.25, 1.15), (0, 0, 1.0), 0.9, 70.0, (0.6, 0.8, 1.0), size_y=0.5)
    can = K.emis('g_can', (0.2, 1.0, 0.25), 1.5)
    for i, (x, y) in enumerate(((0.62, -1.0), (0.7, -1.12), (0.55, -1.2), (-0.65, -1.05))):
        C.cyl(f'g_can{i}', 0.033, 0.12, (x, y, 0.82), can)
    C.plane('g_poster', 0.8, 1.2, (1.79, -0.4, 1.5), C.image_mat('g_post_m', K.T('f3_kid_poster.png'), 0.6), rot=(90, 0, -90))
    C.plane('g_poster2', 0.8, 1.2, (-1.79, 0.3, 1.5), C.image_mat('g_post_m2', K.T('f3_kid_poster.png'), 0.6), rot=(90, 0, 90))
    # gaming chair (red and black, racing style)
    red = C.mat('g_chair_red', (0.5, 0.02, 0.02), 0.45)
    C.box('g_seat', (0.52, 0.5, 0.09), (0, 0.05, SEAT - 0.045), blk, bevel=0.03)
    C.box('g_back', (0.5, 0.1, 0.8), (0, 0.33, SEAT + 0.42), blk, bevel=0.04, rot=(-12, 0, 0))
    C.box('g_back_red', (0.18, 0.11, 0.7), (0, 0.32, SEAT + 0.42), red, bevel=0.02, rot=(-12, 0, 0))
    C.cyl('g_post', 0.03, SEAT - 0.1, (0, 0.05, (SEAT - 0.1) / 2), C.mat('g_chrome', (0.6, 0.6, 0.62), 0.2, metal=1.0))

    # the kid
    fac = []
    kid = C.person('Male_Child_01', 'kid', eye=1.1, tint=K.red_face(fac))
    kid.place((0, 0), 180)
    pad, ledsock = K.controller('g_pad', (0, -0.3, 0.8), color=(0.85, 0.86, 0.9), led=(1.0, 0.15, 0.1))
    K.key_socket(ledsock, [(1, 12.0)])
    # headset first, in a neutral seated pose (props ride the head bone from here)
    K.sit(kid, SEAT, 'controller', lean=10)
    kid.measure()
    bpy.context.view_layer.update()
    e = (zach._world_head(kid.rig, 'Bip01 LEye') + zach._world_head(kid.rig, 'Bip01 REye')) / 2
    hm = C.mat('g_headset', (0.03, 0.03, 0.035), 0.35)
    hled = K.emis('g_hled', (0.1, 0.9, 1.0), 2.5)
    parts = []
    for sx in (1, -1):
        parts.append(C.cyl(f'g_cup{sx}', 0.04, 0.028, e + Vector((0.074 * sx, 0.055, -0.025)), hm, rot=(0, 90, 0)))
        parts.append(C.cyl(f'g_cupled{sx}', 0.016, 0.03, e + Vector((0.077 * sx, 0.055, -0.025)), hled, rot=(0, 90, 0)))
    parts.append(C.box('g_band', (0.16, 0.025, 0.012), e + Vector((0, 0.06, 0.098)), hm, bevel=0.005))
    for o in parts:
        C.bone_parent(o, kid.rig, 'Bip01 Head', o.matrix_world.copy())
    ears = [e + Vector((0.085 * sx, 0.055, -0.02)) for sx in (1, -1)]

    def pose(f, arms, lean, head=(0, 0, 0), jaw=0.0):
        K.sit(kid, SEAT, arms, lean=lean, head=head)
        if jaw:
            K.mouth(kid, jaw)
        C.key_pose(kid, f)
        p = K.hands_mid(kid)
        pad.location = p + Vector((0, -0.03, 0.02))
        pad.keyframe_insert('location', frame=f)
        return p

    # g1: leaning in, mashing (the lean and head jitter every 3 frames)
    for i, f in enumerate(range(g1['f0'], g1['f1'] + 1, 3)):
        pose(f, 'controller', 24 + (3 if i % 2 else 0), head=((-4 if i % 2 else 3), 8, 0), jaw=7)
    # g3: the meltdown, screaming at the ceiling
    pose(g3['f0'], 'controller', 20, head=(0, 6, 0), jaw=5)
    pose(g3['f0'] + 3, 'controller', 2, head=(0, -6, 0), jaw=26)
    pose(g3['f1'], 'controller', 0, head=(4, -8, 3), jaw=28)
    bpy.context.view_layer.update()
    face3 = (zach._world_head(kid.rig, 'Bip01 LEye') + zach._world_head(kid.rig, 'Bip01 REye')) / 2 + Vector((0, 0, -0.03))
    K.key_socket(fac[0], [(1, 0.0), (g3['f0'] + 1, 0.0), (g3['f0'] + 6, 0.92)])
    # g4: overhead, slow, then the spike; the controller leaves his hands and comes at the lens
    pose(g4['f0'], 'overhead', -4, head=(0, -4, 0), jaw=26)
    pose(g4['f0'] + 6, 'overhead', -8, head=(0, -6, 0), jaw=28)
    rel = pose(g4['f0'] + 11, 'spike', 30, head=(0, 18, 0), jaw=26)
    pose(g4['f1'], 'spike', 34, head=(0, 22, 0), jaw=24)
    cam_g4 = Vector((0.8, -0.72, 1.02))
    hit = cam_g4 + (Vector((0, -0.1, 1.0)) - cam_g4).normalized() * 0.12
    for f, p in ((g4['f0'] + 11, rel + Vector((0, -0.05, 0))), (g4['f1'] - 3, hit)):
        pad.location = p
        pad.keyframe_insert('location', frame=f)
    pad.rotation_euler = (0, 0, 0)
    pad.keyframe_insert('rotation_euler', frame=g4['f0'] + 11)
    pad.rotation_euler = (math.radians(260), math.radians(40), math.radians(30))
    pad.keyframe_insert('rotation_euler', frame=g4['f1'] - 3)
    C.key_vis(pad, [(1, g4['f1'] - 3)], scale=(1, 1, 1))
    # it bursts at the lens: chunks fly out past the camera
    import random
    rnd = random.Random(12)
    chunk = C.mat('g_pad_m', (0.04, 0.04, 0.045), 0.35)
    for i in range(10):
        c = C.box(f'g_chunk{i}', (rnd.uniform(0.02, 0.05),) * 3, (0, 0, 0), chunk, bevel=0.004)
        c['cine_ignore'] = True
        p0 = hit
        d = Vector((rnd.uniform(-1, 1), rnd.uniform(-1.4, -0.4), rnd.uniform(-0.6, 1)))
        K.keys(c, 'location', [(g4['f1'] - 3, p0), (g4['f1'] + 1, p0 + d * 0.25)])
        C.key_vis(c, [(g4['f1'] - 2, g4['f1'] + 1)], scale=(1, 1, 1))
    # steam from both ears through the meltdown (fine wisps, not balls)
    for i, p in enumerate(ears):
        sx = 1 if i == 0 else -1
        K.puffs(f'g_steam{i}', p, g3['f0'] + 3, g4['f1'], n=48, color=(0.96, 0.96, 0.98), spread=0.05, rise=0.4,
                size=(0.005, 0.022), seed=5 + i, dirn=(sx * 1.0, 0.15, 0.8), alpha=0.55, emit=0.3)
    actors = {'kid': kid}
    specs = {
        'g1': dict(subject='kid', size='MCU', angle=-6, bearing=40, move='push', amount=0.3, lens=35, frame='left',
                   fstop=2.0, mood='night', light=0.3, key_side=1, ignore=('g_monitor', 'g_mon_back', 'g_desk')),
        'g3': dict(subject='kid', size='CU', angle=-10, bearing=4, lens=40, lens1=60, frame=(0, 0.05), fstop=2.4, dutch=-12,
                   mood='night', light=0.35, key_side=-1, ease='out', ignore=('g_monitor', 'g_mon_back', 'g_desk', 'g_pad_body')),
        'g4': dict(subject='kid', cam_at=tuple(cam_g4), look_at=(0, -0.1, 1.0), lens=22, frame=(0, 0.1), fstop=4.0,
                   focus=0.9, mood='night', light=0.3, light_at=(0, 0, 0), dutch=10),
    }
    C.build_cameras('gamer', actors, specs, shake=0.45)
    C.shot_lights('gamer', actors, specs, mood='night', power=0.3, key_side=1)
