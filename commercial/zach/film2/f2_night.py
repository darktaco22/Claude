"""Night street (film 2): he meets a friend who knows exactly what he's going through. Two power chairs, side by side,
down a neon street at night. Basically Fast & Furious. If fast was 6 miles an hour (a walker overtakes them), and
everyone was extremely polite (they wait for the walk signal). n7 comes later: "America." A huge flag and fireworks."""
import math
import random

import bpy
from mathutils import Vector

import common as C
import f2motion as M
import zach
from set_living import image_switch

FPS = C.FPS
ZX, FX, WX = 6.0, 6.95, 5.35       # Zach's lane, his friend's, the walker's (right sidewalk, heading -Y)
Y0 = 30.0                           # where they meet
V = 1.25                            # m/s: "fast"
FLAG = Vector((300.0, 0.0, 0.0))


def city(rnd):
    C.world_color((0.02, 0.025, 0.06), 1.0)
    wet = C.mat('wet_asphalt', (0.03, 0.03, 0.035), 0.12)
    C.plane('ground', 80, 80, (0, 10, 0), wet)
    curb = C.mat('curb_n', (0.08, 0.08, 0.09), 0.5)
    C.box('sidewalk_l', (3, 80, 0.15), (-6.5, 10, 0.0), curb)
    # the right sidewalk stops for a side street at y 13.6..20.2; the crossing runs over it
    C.box('sidewalk_r1', (3, 29.8, 0.15), (6.5, 35.1, 0.0), curb)
    C.box('sidewalk_r2', (3, 43.6, 0.15), (6.5, -8.2, 0.0), curb)
    C.plane('side_street', 40, 6.6, (26, 16.9, 0.003), wet)
    white = C.mat('zebra', (0.8, 0.8, 0.78), 0.6)
    for k in range(8):
        C.box(f'zebra{k}', (2.8, 0.4, 0.01), (6.5, 14.2 + k * 0.8, 0.008), white)
    fac = C.facade_mat('facade', f'{C.TEX}/windows.png', emit=2.0)
    for side in (-1, 1):
        y = -6.0
        while y < 50:
            w, d, h = rnd.uniform(5, 9), rnd.uniform(5, 8), rnd.uniform(14, 45)
            if side == 1 and y + w > 13.2 and y < 20.6:
                y = 20.6
                continue
            C.box(f'bld{side}_{int(y)}', (d, w, h), (side * (8 + d / 2 + rnd.uniform(0, 1.5)), y + w / 2, h / 2), fac)
            y += w + rnd.uniform(0.3, 1.5)
    for k in range(4):
        C.box(f'bld_back{k}', (12, 6, rnd.uniform(40, 70)), (-18 + k * 12, 58, 25), fac)
    neon_m = C.mat('neon_magenta', emit=(1.0, 0.1, 0.7), emit_strength=18)
    neon_c = C.mat('neon_cyan', emit=(0.1, 0.85, 1.0), emit_strength=18)
    for k, y in enumerate((26, 34, 42)):
        C.box(f'neon_strip_l{k}', (0.08, 4.0, 0.12), (-7.9, y, 4.0 + k), neon_c)
        C.box(f'neon_strip_r{k}', (0.08, 4.0, 0.12), (7.9, y + 2, 3.5 + k), neon_m)
    for k, y in enumerate((2, 8)):
        C.box(f'neon_strip_rr{k}', (0.08, 4.0, 0.12), (7.9, y, 3.2 + k), neon_c)
    C.area('neon_left', (-3, 26, 4), (6, 26, 1.0), 4.0, 900.0, (1.0, 0.2, 0.8))
    C.area('neon_right', (4, 20, 5), (6.5, 22, 0.8), 4.0, 900.0, (0.15, 0.8, 1.0))
    C.area('street_glow', (5, 26, 9), (6, 24, 0), 10.0, 1200.0, (0.5, 0.45, 0.9))
    # street lamps along the right curb
    pole = C.mat('lamp_pole', (0.05, 0.05, 0.06), 0.4, metal=0.6)
    for k, y in enumerate((36, 26, 9)):
        C.cyl(f'slamp{k}', 0.06, 5.5, (5.15, y, 2.75), pole, verts=10)
        C.box(f'slamp_head{k}', (0.5, 0.22, 0.1), (4.9, y, 5.5), C.mat('slamp_glow', emit=(1, 0.8, 0.5), emit_strength=20))
        C.point(f'slamp_l{k}', (4.9, y, 5.3), 450.0, (1, 0.75, 0.45), 0.3)


def friend_actor():
    """His friend: a Rocketbox adult seated in a second power chair, joystick hand."""
    p = C.person('Male_Adult_13', 'friend')
    with C.posing(p):
        zach.pose_seated({'rig': p.rig}, 'joystick')
    chair = zach.build_chair(name='chair2')
    chair.parent = p.root
    p.measure()
    return p


def friend_pose(p, f, head=(0, 0, 0)):
    with C.posing(p):
        zach.pose_seated({'rig': p.rig}, 'joystick')
        if any(head):
            C.turn_head(p, *head)
    C.key_pose(p, f)


def chair_path(f, f2, fstop, fgo):
    """y along the street: still until f2, rolls at V, eases to a stop by fstop, holds, rolls on slower from fgo."""
    if f <= f2:
        return Y0
    y12 = Y0 - V * (fstop - 12 - f2) / FPS
    yhold = y12 - 0.5 * V * 12 / FPS
    if f <= fstop - 12:
        return Y0 - V * (f - f2) / FPS
    if f <= fstop:
        u = (f - (fstop - 12)) / 12
        return y12 - V * 12 / FPS * (u - u * u / 2)        # decelerate to zero over 12 frames
    if f <= fgo:
        return yhold
    return yhold - V * 0.6 * (f - fgo) / FPS


def flag_set(sh):
    """n7: a huge flag waving on a tall pole against the night, fireworks bursting behind it."""
    pole = C.mat('flagpole', (0.8, 0.8, 0.82), 0.25, metal=1.0)
    C.cyl('flagpole', 0.12, 26, tuple(FLAG + Vector((0, 0, 13))), pole, verts=16)
    C.sphere('flagpole_ball', 0.3, tuple(FLAG + Vector((0, 0, 26.2))), C.mat('ball_gold', (1, 0.75, 0.3), 0.2, metal=1.0))
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=60, y_subdivisions=36, size=1.0)
    fl = bpy.context.active_object
    fl.name = 'big_flag'
    fl.scale = (14.0, 8.4, 1)
    bpy.ops.object.transform_apply(scale=True)
    fl.location = FLAG + Vector((7.1, 0, 21.4))
    fl.rotation_euler = (math.radians(90), 0, 0)          # faces -Y, toward the camera
    fl.data.materials.append(C.mat('big_flag_m', image=f'{C.TEX}/flag.png', rough=0.7))
    wv = fl.modifiers.new('wave', 'WAVE')
    wv.use_normal = True
    wv.use_x, wv.use_y = True, False
    wv.height = 1.3
    wv.width = 4.5
    wv.speed = 0.35
    wv.narrowness = 1.0
    wv.start_position_x = -7.0
    wv.time_offset = sh['n7']['f0'] - 90
    fl.modifiers.new('sub', 'SUBSURF').levels = 1
    for p in fl.data.polygons:
        p.use_smooth = True
    fl['cine_ignore'] = True
    C.area('flag_key', tuple(FLAG + Vector((-6, -16, 8))), tuple(FLAG + Vector((6, 0, 21))), 8.0, 9000.0, (1, 0.95, 0.9))
    C.area('flag_up', tuple(FLAG + Vector((8, -6, 2))), tuple(FLAG + Vector((7, 0, 20))), 6.0, 4000.0, (1, 0.85, 0.7))
    C.plane('flag_ground', 120, 120, tuple(FLAG), C.mat('lawn_night', (0.02, 0.05, 0.02), 0.9))
    f0, f1 = sh['n7']['f0'], sh['n7']['f1']
    cols = ((1, 0.2, 0.2), (0.3, 0.5, 1), (1, 1, 1), (1, 0.8, 0.3), (1, 0.25, 0.3), (0.4, 0.6, 1))
    rnd = random.Random(7)
    for k in range(9):
        at = f0 - 6 + int(k * (f1 - f0 + 6) / 9)
        pos = FLAG + Vector((rnd.uniform(-14, 26), rnd.uniform(10, 22), rnd.uniform(24, 40)))
        C.sparks(tuple(pos), at, at + 1, n=90, seed=60 + k, speed=11.0, color=cols[k % len(cols)], life=(14, 26),
                 name=f'fw{k}', size=0.09)
        L = C.point(f'fw_light{k}', tuple(pos), 0.0, cols[k % len(cols)], 1.0)
        for f, e in ((at - 1, 0), (at, 6e4), (at + 8, 0)):
            L.data.energy = e
            L.data.keyframe_insert('energy', frame=f)
    C.PROPS['flag'] = (tuple(FLAG + Vector((7, 0, 0))), 180)


def build():
    rnd = random.Random(11)
    city(rnd)
    sh = {s['id']: s for s in C.shots_for('night')}
    z = C.zach_actor('godspeed', hands='joystick')
    fr = friend_actor()
    f1, f2 = sh['n1']['f0'], sh['n2']['f0']
    fstop = sh['n6']['f0'] - 10
    fgo = sh['n6']['f0'] + 44
    fend = sh['n6']['f1'] + 2
    # n1: Zach waits; his friend rolls up from behind on his left and stops beside him
    for f in range(max(1, f1 - 2), fend + 1):
        y = chair_path(f, f2, fstop, fgo)
        z.key_place(f, (ZX, y), 180)
        if f < f2:
            u = min(1.0, (f - f1) / 40)
            u = u * u * (3 - 2 * u)
            fr.key_place(f, (FX + 1.6 * (1 - u), Y0 + 3.2 * (1 - u)), 180 + 25 * (1 - u))
        else:
            fr.key_place(f, (FX, chair_path(f, f2, fstop, fgo)), 180)
    for a in (z, fr):
        C.hold_interp(a.root, 'LINEAR')
    # heads: they look at each other in n1, ahead while rolling, at the walker in n5, at the signal in n6
    f5, f6 = sh['n5']['f0'], sh['n6']['f0']
    for f, hz, hf in ((f1, (0, 2, 0), (0, 0, 0)), (f1 + 34, (-40, 0, 0), (35, 0, 0)), (f2 - 4, (-35, -2, 0), (30, 0, 0)),
                      (f2 + 6, (0, 0, 0), (0, 0, 0)), (f5, (0, 0, 0), (0, 0, 0)), (f5 + 12, (32, 0, 0), (25, 0, 0)),
                      (f5 + 30, (10, 0, 0), (8, 0, 0)), (f6 + 4, (0, -8, 0), (0, -8, 0)), (f6 + 40, (0, -8, 0), (0, -8, 0)),
                      (f6 + 46, (-20, 0, 0), (18, 0, 0)), (sh['n6']['f1'], (-20, 0, 0), (18, 0, 0))):
        C.zach_pose(z, f, head=hz, smile=0.9, hands='joystick')
        friend_pose(fr, f, hf)
    # the walker: overtakes both chairs mid n5 at a perfectly ordinary pace, then waits at the crossing too
    w = C.person('Female_Adult_03', 'walker')
    tpass = (f5 + sh['n5']['f1']) / 2
    ypass = chair_path(int(tpass), f2, fstop, fgo) - 0.6
    vw = 1.8
    wf0 = f1
    wstart = ypass + vw * (tpass - wf0) / FPS
    wstop_y = chair_path(fstop, f2, fstop, fgo) - 0.4
    wf1 = wf0 + int((wstart - wstop_y) / vw * FPS)
    M.gait(w, wf0, wf1, (WX, wstart), 180, vw, run=False)
    C.stand(w, 'down', head=(0, 4, 0))
    C.key_pose(w, wf1 + 4)
    w.key_place(wf1 + 4, (WX, wstop_y), 180)
    C.stand(w, 'phone', head=(0, 14, 0))
    C.key_pose(w, wf1 + 20)
    C.key_pose(w, fgo - 2)
    M.gait(w, fgo, fend, (WX, wstop_y), 180, 1.4, run=False)
    w.key_place(max(1, wf0 - 1), (WX, wstart), 180)
    # the crossing signal on the far corner: the hand, then the walking man
    sig_m = image_switch('sig_m', f'{C.TEX}/sig_stop.png', f'{C.TEX}/sig_walk.png', [(1, 0.0), (f6 + 36, 1.0)], emit=4.0)
    C.cyl('sig_pole', 0.06, 3.0, (8.0, 13.4, 1.5), C.mat('sig_pole_m', (0.12, 0.12, 0.1), 0.5), verts=10)
    C.box('sig_box', (0.42, 0.22, 0.42), (8.0, 13.55, 2.75), C.mat('sig_box_m', (0.1, 0.1, 0.08), 0.5))
    C.plane('sig_face', 0.36, 0.36, (8.0, 13.67, 2.75), sig_m, rot=(90, 0, 180))
    C.point('sig_glow', (8.0, 13.9, 2.75), 25.0, (1, 0.5, 0.2), 0.2)
    C.PROPS['signal'] = ((8.0, 13.55, 0), 0)
    flag_set(sh)

    n4a, n4b = sh['n4']['f0'], sh['n4']['f1']
    n4_y = chair_path((n4a + n4b) // 2, f2, fstop, fgo)
    y_end = chair_path(n4b, f2, fstop, fgo)
    n4_cam0 = ((ZX + FX) / 2 - 0.55, y_end - 2.1, 0.16)
    n4_cam1 = ((ZX + FX) / 2 - 0.5, y_end - 1.7, 0.18)
    n4_look = ((ZX + FX) / 2, n4_y, 0.85)
    actors = {'zach': z, 'friend': fr, 'walker': w}
    specs = {
        'n1': dict(subject='zach', size='MS', angle=-6, bearing=-35, lens=32, frame=(0.12, -0.05), fstop=3.5, mood='night',
                   **{'with': ('friend',)}, move='push', amount=0.08),
        'n2': dict(subject='zach', size='MLS', angle=8, bearing=172, lens=28, frame=(0.15, -0.1), fstop=4.0, mood='night',
                   **{'with': ('friend',)}),
        'n3': dict(subject='friend', size='MS', angle=-14, bearing=-70, move='track', lens=26, frame='right', fstop=3.2,
                   mood='night', **{'with': ('zach',)}),
        # Fast & Furious: the lens almost on the road ahead of them, both chairs bearing down on it
        'n4': dict(subject='zach', look_at=n4_look, cam_at=n4_cam0, cam_at1=n4_cam1, lens=16, fstop=2.8, mood='night',
                   focus=2.0, shake='HANDYCAM_RUN', shake_amt=1.1, light_at=(ZX, n4_y, 0)),
        'n5': dict(subject='zach', size='WS', angle=4, bearing=-90, lens=24, frame=(0, -0.1), fstop=4.0, mood='night',
                   move='track', **{'with': ('friend', 'walker')}),
        'n6': dict(subject='zach', size='MLS', angle=2, bearing=165, lens=30, frame=(-0.1, -0.05), fstop=4.0, mood='night',
                   locked=True, **{'with': ('friend', 'walker')}),
        'n7': dict(subject='flag', look_at=tuple(FLAG + Vector((6, 0, 20))), cam_at=tuple(FLAG + Vector((-4, -26, 1.2))),
                   cam_at1=tuple(FLAG + Vector((-2.5, -22, 1.0))), lens=20, fstop=8.0, nolights=True),
    }
    C.build_cameras('night', actors, specs, shake=0.35)
    C.shot_lights('night', actors, specs, mood='night', power=0.15, key_side=1)
