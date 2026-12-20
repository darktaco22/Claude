"""The reading nook, 2025 (film 3, nook look: grey tee, navy cap): a sunlit corner, sage walls, a built-in bookcase,
a window seat with cushions. An eye-tracking screen on an arm in front of his face, the tracker bar under it.
n1  "Soon he's typing with his eyes."  MS: Zach and the screen on its arm.
n2  "One letter per stare."  over his shoulder onto the keyboard: H lights... (it takes a while).
n3  "Every text is a staring contest"  western ECU of his eyes, narrowing (warm, hard side light).
n4  "with a computer."  the reverse: ECU of the tracker bar's red eye; a tumbleweed rolls across the shelf below.
n5  (beat) back on his eyes: they narrow all the way.
n6  "Then Neuralink calls."  the phone on his chair buzzes (NEURALINK calling); push into the glow (-> FLASH)."""
import math

import bpy
from mathutils import Vector

import common as C
import f3kit as K


def build():
    C.world_color((0.75, 0.82, 0.95), 0.4)
    sage = C.mat('nook_wall', (0.42, 0.5, 0.4), 0.85)
    C.room('nook', 4.2, 4.2, 2.6, sage, C.mat('nook_floor', (0.42, 0.3, 0.2), 0.4), C.mat('nook_ceil', (0.92, 0.92, 0.9), 0.9))
    sh = {s['id']: s for s in C.shots_for('nook')}
    n = sh
    white = C.mat('nook_white', (0.85, 0.84, 0.8), 0.6)
    # window seat on the left wall with a big sunny window
    C.plane('nook_window', 1.8, 1.4, (-2.09, -0.2, 1.45), C.mat('nook_win', emit=(1, 0.96, 0.88), emit_strength=3.0),
            rot=(90, 0, 90))
    for dz in (0.75, 2.15):
        C.box(f'nook_wframe{dz}', (0.08, 1.9, 0.06), (-2.06, -0.2, dz), white)
    C.box('nook_wseat', (0.55, 2.0, 0.45), (-1.82, -0.2, 0.225), white, bevel=0.01)
    for i, c in enumerate(((0.7, 0.35, 0.2), (0.25, 0.4, 0.55), (0.85, 0.75, 0.5))):
        C.box(f'nook_cushion{i}', (0.15, 0.45, 0.4), (-1.95, -0.85 + i * 0.6, 0.65), C.mat(f'nook_cush{i}', c, 0.95), bevel=0.06,
              rot=(0, -12, 0))
    C.area('nook_sun', (-1.9, -0.2, 1.5), (0.5, -0.2, 0.9), 1.5, 420.0, (1.0, 0.9, 0.75), size_y=1.2)
    # built-in bookcase on the back wall (+y), books in rows
    import random
    rnd = random.Random(5)
    C.box('nook_case', (2.4, 0.35, 2.3), (0.6, 1.92, 1.15), white)
    for r in range(5):
        z0 = 0.2 + r * 0.44
        C.box(f'nook_shelf{r}', (2.3, 0.3, 0.025), (0.6, 1.88, z0), white)
        x = -0.5
        while x < 1.7:
            w = rnd.uniform(0.025, 0.05)
            h = rnd.uniform(0.22, 0.34)
            C.box(f'nook_book{r}_{x:.2f}', (w, 0.22, h), (x, 1.86, z0 + h / 2 + 0.013),
                  C.mat(f'nook_bk{rnd.randrange(6)}', rnd.choice([(0.5, 0.1, 0.08), (0.1, 0.2, 0.4), (0.6, 0.5, 0.3),
                                                                 (0.15, 0.3, 0.2), (0.8, 0.75, 0.65), (0.2, 0.2, 0.22)]), 0.7))
            x += w + 0.004
    C.cyl('nook_pot', 0.16, 0.32, (1.55, -1.4, 0.16), C.mat('nook_potm', (0.8, 0.45, 0.3), 0.7))
    for i in range(7):
        a = i * 0.9
        leaf = C.sphere(f'nook_leaf{i}', 0.12, (1.55 + 0.14 * math.cos(a), -1.4 + 0.14 * math.sin(a), 0.5 + 0.05 * i),
                        C.mat('nook_leafm', (0.08, 0.3, 0.08), 0.6), seg=10)
        leaf.scale = (1.4, 0.5, 0.35)
        leaf.rotation_euler = (0.3, 0, a)

    z = C.zach_actor('nook')
    z.place((0, 0), 180)
    # the eye-tracking screen on its arm, in front of his face; the tracker bar with its red eye under it
    bpy.context.view_layer.update()
    import zach
    eye = (zach._world_head(z.rig, 'Bip01 LEye') + zach._world_head(z.rig, 'Bip01 REye')) / 2
    sc = eye + Vector((0, -0.62, -0.12))
    blk = C.mat('nook_black', (0.02, 0.02, 0.025), 0.3)
    C.box('trk_frame', (0.44, 0.03, 0.29), sc + Vector((0, -0.012, 0)), blk, bevel=0.008, rot=(8, 0, 0))
    C.area('trk_glow', sc + Vector((0, 0.12, -0.05)), tuple(eye), 0.35, 6.0, (0.85, 0.9, 1.0))
    scr = K.screen_seq('trk_screen', 0.41, 0.256, sc + Vector((0, 0.005, 0.0)),
                       [(1, K.T('f3_trk_0.png')), (n['n2']['f0'] + 14, K.T('f3_trk_h.png')), (n['n3']['f0'], K.T('f3_trk_0.png'))],
                       rot=(82, 0, 180), emit=1.3)
    bar = C.box('trk_bar', (0.3, 0.03, 0.022), sc + Vector((0, 0.0, -0.165)), blk, bevel=0.006)
    reye = C.sphere('trk_redeye', 0.0065, sc + Vector((0, 0.016, -0.165)), K.emis('trk_red', (1.0, 0.05, 0.03), 18.0), seg=12)
    for dx in (-0.1, 0.1):
        C.sphere(f'trk_ir{dx}', 0.004, sc + Vector((dx, 0.016, -0.165)), C.mat('trk_irm', (0.15, 0.02, 0.02), 0.2), seg=10)
    arm_a = Vector((0.33, -0.15, 0.62))
    arm_b = sc + Vector((0.12, -0.03, -0.08))
    d = arm_b - arm_a
    a1 = C.cyl('trk_arm', 0.014, d.length, (arm_a + arm_b) / 2, C.mat('trk_armm', (0.3, 0.3, 0.32), 0.3, metal=1), verts=12)
    a1.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
    redeye = sc + Vector((0, 0.016, -0.165))    # (matrix_world of a fresh object is identity until a view-layer update)
    # a little shelf under the screen for the tumbleweed's run (n4)
    # (lower than the bar: at bar height the tumbleweed rolled straight through the n4 lens)
    C.box('trk_shelf', (0.6, 0.18, 0.02), sc + Vector((0, 0.04, -0.3)), C.mat('nook_wood', (0.45, 0.3, 0.18), 0.5))
    tw0 = sc + Vector((-0.45, 0.05, -0.245))
    tw1 = sc + Vector((0.5, 0.05, -0.245))
    K.tumbleweed('tumbleweed', (tw0, tw1), n['n4']['f0'] + 2, n['n4']['f1'], r=0.045)
    # the phone in the chair's mount
    dev = bpy.data.objects['permobil_device']
    bpy.context.view_layer.update()
    dm = dev.matrix_world.copy()
    ph = C.plane('ph_call', 0.074, 0.15, (0, 0, 0), C.image_mat('ph_call_m', K.T('f3_phone_call.png'), 1.6))
    ph.parent = dev
    ny = (dm.to_3x3() @ Vector((0, 1, 0))).normalized()
    toward = 1 if ny.dot(eye - dm.translation) > 0 else -1          # the device face that looks at his eyes
    ph.location = (0, 0.0062 * toward, 0)
    ph.rotation_euler = (math.radians(-90 * toward), 0, 0)
    K.keys(ph, 'scale', [(1, (0, 0, 0)), (n['n6']['f0'] - 1, (0, 0, 0)), (n['n6']['f0'], (1, 1, 1))], 'CONSTANT')
    bpy.context.view_layer.update()
    phone_c = ph.matrix_world.translation.copy()
    phone_n = (eye - phone_c).normalized()
    # it buzzes: the device shakes in little bursts
    base = dev.rotation_euler.copy()
    f = n['n6']['f0']
    i = 0
    while f < n['n6']['f1']:
        on = (i // 4) % 2 == 0
        dev.rotation_euler = (base.x, base.y + (math.radians(2.5) * (1 if i % 2 else -1) if on else 0), base.z)
        dev.keyframe_insert('rotation_euler', frame=f)
        f += 1
        i += 1
    glow = C.point('ph_glow', phone_c + phone_n * 0.05, 0.0, (0.6, 0.7, 1.0), 0.05)
    K.keys(glow.data, 'energy', [(1, 0.0), (n['n6']['f0'] - 1, 0.0), (n['n6']['f0'], 3.0), (n['n6']['f1'], 9.0)])

    # Zach: steady, eyes on the screen; the squint builds through the showdown
    C.idle_keys(z, n['n1']['f0'], n['n2']['f1'], lambda f, h: K.zpose(z, f, head=(h[0], 6 + h[1], h[2]), smile=0.2),
                every=24, amp=1.0, seed=11)
    K.zpose(z, n['n3']['f0'], head=(0, -2, 0), smile=0.0, squint=0.25, brows=-0.3)
    K.zpose(z, n['n3']['f1'], head=(0, -2, 0), smile=0.0, squint=0.55, brows=-0.6)
    K.zpose(z, n['n5']['f0'], head=(0, -2, 0), smile=0.0, squint=0.6, brows=-0.7)
    K.zpose(z, n['n5']['f1'], head=(0, -2, 0), smile=0.0, squint=0.95, brows=-1.0)
    K.zpose(z, n['n6']['f0'], head=(-6, 10, 0), smile=0.1, squint=0.0, brows=0.4)
    K.zpose(z, n['n6']['f1'], head=(-12, 14, 0), smile=0.2, squint=0.0, brows=0.5)
    scr_c = scr.matrix_world.translation.copy()
    actors = {'zach': z}
    specs = {
        'n1': dict(subject='zach', size='MS', angle=4, bearing=-140, move='arc', amount=14, lens=32, frame='right', fstop=2.8,
                   mood='day', light=0.35, key_side=-1, ignore=('trk_frame', 'trk_screen', 'trk_arm')),
        'n2': dict(subject='zach', look_at=tuple(scr_c), cam_at=tuple(eye + Vector((0.16, 0.2, 0.05))),
                   cam_at1=tuple(eye + Vector((0.12, 0.08, 0.02))), lens=35, frame=(0, 0), fstop=2.8, focus=0.65,
                   light_at=(0, 0, 0), mood='day', light=0.2),
        'n3': dict(subject='zach', size='ECU', angle=-14, bearing=0, lens=85, scale=1.1, frame=(0, 0.0), fstop=4.0,
                   mood='dawn', light=0.4, key_side=1, dutch=0, ignore=('trk_frame', 'trk_screen', 'trk_arm', 'trk_bar',
                                                                       'trk_redeye', 'trk_shelf')),
        'n4': dict(subject='zach', look_at=tuple(redeye + Vector((0, 0, -0.06))), cam_at=tuple(redeye + Vector((0.03, 0.36, 0.06))),
                   cam_at1=tuple(redeye + Vector((0.02, 0.3, 0.05))), lens=40, frame=(0, 0), fstop=4.0, focus=0.33,
                   light_at=tuple(redeye), light_h=0.2, mood='dawn', light=0.15),
        'n5': dict(subject='zach', size='ECU', angle=-14, bearing=0, lens=85, scale=0.85, move='push', amount=0.15,
                   frame=(0, 0.0), fstop=4.0, mood='dawn', light=0.4, key_side=1, ignore=('trk_frame', 'trk_screen', 'trk_arm',
                                                                                         'trk_bar', 'trk_redeye', 'trk_shelf')),
        'n6': dict(subject='zach', look_at=tuple(phone_c), cam_at=tuple(phone_c + phone_n * 0.28 + Vector((-0.16, 0, 0.06))),
                   cam_at1=tuple(phone_c + phone_n * 0.1 + Vector((-0.02, 0, 0.02))), lens=30, frame=(0, 0), fstop=2.4,
                   focus=0.25, light_at=(0, 0, 0), mood='day', light=0.25, ease='in'),
    }
    C.build_cameras('nook', actors, specs, shake=0.2)
    C.shot_lights('nook', actors, specs, mood='day', power=0.35, key_side=-1)
