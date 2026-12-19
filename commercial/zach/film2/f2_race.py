"""The #EndALS 5K, May 2024: runners line up, stampede off the line, the Texas sun is enormous, one runner sweats in
slow motion ("Voluntarily."), and the finish line erupts. Zach isn't shown here (we don't know if he ran)."""
import math
import random

import bpy
from mathutils import Vector

import common as C
import f2motion as M

AVS = ('Male_Adult_01', 'Female_Adult_01', 'Male_Adult_09', 'Female_Adult_02', 'Male_Adult_11', 'Male_Adult_20')


def banner(name, img_front, img_back, loc, w=8.6, h=1.8):
    """Double-sided banner across the course: front faces +Y (the camera ahead of the runners), back faces -Y."""
    C.plane(f'{name}_f', w, h, (loc[0], loc[1] + 0.02, loc[2]), C.image_mat(f'{name}_fm', img_front, emit=0.25, rough=0.7),
            rot=(90, 0, 180))
    C.plane(f'{name}_b', w, h, (loc[0], loc[1] - 0.02, loc[2]), C.image_mat(f'{name}_bm', img_back, emit=0.25, rough=0.7),
            rot=(90, 0, 0))
    post = C.mat('arch_post', (0.9, 0.9, 0.92), 0.4)
    for sx in (-1, 1):
        C.cyl(f'{name}_post{sx}', 0.12, loc[2] + h / 2 + 0.2, (loc[0] + sx * (w / 2 + 0.1), loc[1], (loc[2] + h / 2 + 0.2) / 2), post)


def sweat(path, f0, f1, n=70, seed=5, name='sweat', g=-1.4):
    """Slow-motion sweat flicked off a running head: path(f) -> head position. Drops on keyed ballistic arcs."""
    rnd = random.Random(seed)
    m = C.mat(f'{name}_m', (0.8, 0.9, 1.0), 0.05, emit=(0.75, 0.88, 1.0), emit_strength=2.5)
    for i in range(n):
        b = rnd.randint(f0, f1 - 8)
        p = path(b) + Vector((rnd.uniform(-0.07, 0.07), rnd.uniform(-0.05, 0.05), rnd.uniform(-0.02, 0.08)))
        v = Vector((rnd.uniform(-0.9, 0.9), rnd.uniform(-0.4, 0.5), rnd.uniform(0.3, 1.2)))
        o = C.sphere(f'{name}{i}', rnd.uniform(0.004, 0.008), p, m, seg=8)
        life = rnd.randint(14, 26)
        for f, s in ((1, 0.0), (b - 1, 0.0)):
            o.scale = (s, s, s)
            o.keyframe_insert('scale', frame=f)
        for k in range(0, life + 1, 2):
            t = k / C.FPS
            o.location = p + v * t + Vector((0, 0, 0.5 * g * t * t))
            o.keyframe_insert('location', frame=b + k)
            o.scale = (1, 1, 1.6)
            o.keyframe_insert('scale', frame=b + k)
        o.scale = (0, 0, 0)
        o.keyframe_insert('scale', frame=b + life + 1)
        for fc in o.animation_data.action.fcurves:
            if fc.data_path == 'scale':
                for kp in fc.keyframe_points:
                    kp.interpolation = 'CONSTANT'


def build():
    C.world_hdri('wide_street_01', 1.1, rot_deg=180)
    C.sun(3.4, rot=(55, 0, 0), color=(1.0, 0.93, 0.8))
    road = C.mat('asphalt', (0.08, 0.08, 0.085), 0.75)
    C.plane('road', 12, 220, (0, 40, 0), road)
    for i in range(36):
        C.box(f'lane{i}', (0.15, 2.0, 0.004), (0, -60 + i * 6.0, 0.002), C.mat('lane', (0.9, 0.85, 0.55), 0.6))
    C.plane('walk_l', 4, 220, (-8, 40, 0.06), C.mat('sidewalk', (0.42, 0.41, 0.38), 0.85))
    C.plane('walk_r', 4, 220, (8, 40, 0.06), C.mat('sidewalk', (0.42, 0.41, 0.38), 0.85))
    C.plane('lawns', 80, 220, (0, 40, -0.01), C.mat('grass', (0.14, 0.26, 0.07), 0.9))
    C.box('start_line', (9, 0.25, 0.006), (0, 0, 0.003), C.mat('paint_white', (0.95, 0.95, 0.95), 0.6))
    C.box('finish_line', (9, 0.25, 0.006), (0, 40, 0.003), C.mat('paint_white', (0.95, 0.95, 0.95), 0.6))
    rw = C.mat('barrier_red', (0.75, 0.06, 0.06), 0.5)
    ww = C.mat('barrier_white', (0.92, 0.92, 0.92), 0.5)
    for k, y in enumerate(range(-10, 60, 3)):
        for sx in (-1, 1):
            C.box(f'barrier{sx}_{k}', (0.1, 2.6, 0.9), (sx * 5.2, y, 0.45), rw if k % 2 else ww)
    cone = C.mat('cone', (1.0, 0.35, 0.02), 0.5)
    for k in range(10):
        C.cyl(f'cone{k}', 0.12, 0.45, (-4.6 if k % 2 else 4.6, 4 + k * 4, 0.22), cone)
    for y in (-14, 12, 52):
        for sx in (-1, 1):
            try:
                C.ph('street_lamp_01', (sx * 7.0, y, 0), rot_z=90 * sx)
            except Exception as e:
                print('lamp', e)
    banner('start', f'{C.TEX}/race_banner.png', f'{C.TEX}/race_banner.png', (0, 0, 3.6))
    banner('finish', f'{C.TEX}/race_banner.png', f'{C.TEX}/race_finish.png', (0, 40, 3.6))
    # the sun. In Texas. In May. (low behind the runners for the r4 silhouette)
    sh = {s['id']: s for s in C.shots_for('race')}
    # only in r4, high in the frame (in every other shot it sat dead centre as a white blob)
    sun_disc = C.sphere('sun_disc', 34.0, (-4, -212, 130), C.mat('sun_disc', emit=(1.0, 0.82, 0.45), emit_strength=40), seg=48)
    sun_disc['cine_ignore'] = True
    C.key_vis(sun_disc, [(sh['r4']['f0'], sh['r4']['f1'])])
    rnd = random.Random(22)
    # runners: a few rigs, cloned into a field
    bases = []
    for av in AVS:
        try:
            p = C.person(av, f'rb_{av}')
            p.place((0, -200), 0)
            bases.append(p)
        except Exception as e:
            print('runner', av, e)
    runners = []
    k = 0
    for row in range(5):
        for col in range(5):
            x = (col - 2) * 1.5 + rnd.uniform(-0.3, 0.3)
            y = -1.0 - row * 1.3 + rnd.uniform(-0.25, 0.25)
            b = bases[k % len(bases)]
            r = C.clone_person(b, f'run{k}')
            runners.append((r, x, y))
            k += 1
    f1s = sh['r2']['f1']
    g0, g1 = sh['r3']['f0'], sh['r4']['f1']
    h0, h1 = sh['r6']['f0'], sh['r6']['f1']
    for i, (r, x, y) in enumerate(runners):
        # lined up: weight shifts and nervous bounces
        for kk, f in enumerate(range(1, f1s + 1, 10)):
            C.stand(r, ['down', 'hips', 'down', 'down', 'hips'][i % 5],
                    head=(rnd.uniform(-10, 10), rnd.uniform(-4, 3), 0))
            C.key_pose(r, f)
            r.key_place(f, (x, y), rnd.uniform(-6, 6), z=0.03 * ((kk + i) % 2))
        sp = rnd.uniform(3.0, 3.8)
        M.gait(r, g0, g1, (x, y), rnd.uniform(-3, 3), sp, run=True, phase=rnd.uniform(0, 6.28), step=2)
        # at the finish they come through the arch
        M.gait(r, h0, h1, (x, 29.0 + y * 1.4), rnd.uniform(-3, 3), sp * 0.85, run=True, phase=rnd.uniform(0, 6.28), step=2)
    # spectators at the finish, cheering
    specs_p = []
    for i in range(10):
        b = bases[(i + 2) % len(bases)]
        s = C.clone_person(b, f'fan{i}')
        sx = -1 if i % 2 else 1
        xy = (sx * (5.9 + rnd.uniform(0, 0.6)), 38.5 + (i // 2) * 1.6 + rnd.uniform(-0.3, 0.3))
        hd = 270 if sx > 0 else 90
        for kk, f in enumerate(range(h0, h1 + 1, 6)):
            C.stand(s, 'cheer' if (kk + i) % 3 else 'wave', head=(rnd.uniform(-15, 15), -6, 0))
            C.key_pose(s, f)
            s.key_place(f, xy, hd + rnd.uniform(-20, 20), z=0.06 * ((kk + i) % 2))
        specs_p.append(s)
    for col, seed in (((1, 0.1, 0.1), 1), ((1, 1, 1), 2), ((0.1, 0.3, 1.0), 3), ((1, 0.8, 0.1), 4)):
        C.sparks(Vector((0, 40, 4.4)), h0 + 4, h1, n=45, seed=seed, speed=3.0, color=col, life=(30, 60),
                 name=f'confetti{seed}', size=0.03)
    # the hero runner for "Voluntarily." (slow motion, sweating, his own lane)
    hero = C.person('Male_Adult_09', 'hero')
    q0, q1 = sh['r5']['f0'], sh['r5']['f1']
    hs = (2.6, 14.0)
    M.gait(hero, q0 - 4, q1, hs, 0, 0.75, run=True, step=1, head=(0, -4, 0))
    hero.key_place(1, (40, 0), 0)
    hero.key_place(q0 - 5, (40, 0), 0)
    for fc in hero.root.animation_data.action.fcurves:
        for kp in fc.keyframe_points:
            if kp.co.x < q0 - 4:
                kp.interpolation = 'CONSTANT'
    def head_at(f):
        loc, _ = hero.where(f / C.FPS)
        return Vector(loc) + Vector((0, 0.06, 1.66))
    sweat(head_at, q0, q1, n=90)

    actors = {'run12': runners[12][0], 'hero': hero}
    specs = {
        'r1': dict(subject='run12', size='EWS', angle=34, bearing=8, move='crane', amount=-7, lens=22, frame=(0, -0.1),
                   fstop=8.0, scale=0.7),
        'r2': dict(subject='run12', look_at=(0, 0, 3.5), cam_at=(1.8, 4.2, 1.0), cam_at1=(1.6, 3.6, 1.0), lens=24,
                   frame=(0, 0), fstop=8.0, focus=5.0, light_at=(0, 0, 0)),
        'r3': dict(subject='run12', look_at=(0.2, 1.5, 0.7), cam_at=(0.6, 6.5, 0.22), cam_at1=(0.6, 6.5, 0.2), lens=20,
                   frame=(0, 0), fstop=5.6, focus=4.5, light_at=(0, 2, 0), shake='HANDYCAM_RUN', shake_amt=0.8),
        'r4': dict(subject='run12', look_at=(0, -40, 9), cam_at=(1.2, 13.0, 0.35), cam_at1=(1.2, 13.0, 0.5), lens=24,
                   frame=(0, 0), fstop=8.0, focus=8.0, light_at=(0, 6, 0), light=0.05),
        'r5': dict(subject='hero', size='MCU', bearing=72, angle=-4, move='track', lens=55, frame='left', fstop=2.0,
                   lead=True),
        'r6': dict(subject='run12', look_at=(0, 38.5, 1.6), cam_at=(1.6, 49.0, 1.4), cam_at1=(1.4, 47.0, 1.45), lens=26,
                   frame=(0, 0), fstop=8.0, focus=9.0, light_at=(0, 40, 0), ignore=('finish_f', 'finish_b')),
    }
    C.build_cameras('race', actors, specs, shake=0.45)
    C.shot_lights('race', actors, specs, mood='day', power=0.06, key_side=1, rim=False)
