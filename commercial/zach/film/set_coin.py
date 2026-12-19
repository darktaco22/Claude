"""Neon city at night: launch a meme coin with your mind. Eyes glow, the DMR coin rises, 400 followers appear,
the chart goes vertical. Then the deadpan: in crypto."""
import math
import random

import bpy
from mathutils import Vector

import common as C


def build():
    C.world_color((0.02, 0.025, 0.06), 1.0)
    wet = C.mat('wet_asphalt', (0.03, 0.03, 0.035), 0.12)
    C.plane('ground', 80, 80, (0, 10, 0), wet)
    C.box('sidewalk_l', (3, 80, 0.15), (-6.5, 10, 0.0), C.mat('curb_n', (0.08, 0.08, 0.09), 0.5))
    C.box('sidewalk_r', (3, 80, 0.15), (6.5, 10, 0.0), C.mat('curb_n', (0.08, 0.08, 0.09), 0.5))
    rnd = random.Random(11)
    fac = C.facade_mat('facade', f'{C.TEX}/windows.png', emit=2.0)
    for side in (-1, 1):
        y = -6.0
        while y < 50:
            w, d, h = rnd.uniform(5, 9), rnd.uniform(5, 8), rnd.uniform(14, 45)
            C.box(f'bld{side}_{int(y)}', (d, w, h), (side * (8 + d / 2 + rnd.uniform(0, 1.5)), y + w / 2, h / 2), fac)
            y += w + rnd.uniform(0.3, 1.5)
    for k in range(4):
        C.box(f'bld_back{k}', (12, 6, rnd.uniform(40, 70)), (-18 + k * 12, 58, 25), fac)
    neon_m = C.mat('neon_magenta', emit=(1.0, 0.1, 0.7), emit_strength=18)
    neon_c = C.mat('neon_cyan', emit=(0.1, 0.85, 1.0), emit_strength=18)
    C.text('dmr_sign', 'DMR', (0, 30, 16), size=9.0, material=neon_m, font=C.font('Ultra-Regular.ttf'), extrude=0.15)
    C.text('dmr_sign2', "DEAD MAN ROLLIN'", (0, 29.8, 10.8), size=2.2, material=neon_c, font=C.font('Anton-Regular.ttf'),
           extrude=0.05)
    for k, y in enumerate((4, 12, 20)):
        C.box(f'neon_strip_l{k}', (0.08, 4.0, 0.12), (-7.9, y, 4.0 + k), neon_c)
        C.box(f'neon_strip_r{k}', (0.08, 4.0, 0.12), (7.9, y + 2, 3.5 + k), neon_m)
    C.area('neon_left', (-5, -1, 3), (0, 0, 1.2), 3.0, 500.0, (1.0, 0.2, 0.8))
    C.area('neon_right', (5, 1, 3), (0, 0, 1.2), 3.0, 500.0, (0.15, 0.8, 1.0))
    C.area('street_glow', (0, 6, 8), (0, 2, 0), 8.0, 900.0, (0.5, 0.45, 0.9))

    z = C.zach_actor('godspeed')
    z.place((0, 0), 180)
    sh = {s['id']: s for s in C.shots_for('coin')}
    C.idle_keys(z, sh['n1']['f0'], sh['n5']['f1'], lambda f, h: C.zach_pose(z, f, head=h, smile=0.8), every=24, amp=1.5,
                seed=31)
    C.zach_pose(z, sh['n5']['f0'], head=(0, 1, 0), smile=0.15)
    C.zach_pose(z, sh['n5']['f1'], head=(0, 1, 0), smile=0.15)
    g0 = sh['n2']['f0'] + 8
    C.glow_eyes(z, [(1, 0), (g0, 0), (g0 + 5, 1.0), (sh['n4']['f1'], 1.0), (sh['n4']['f1'] + 1, 0)], color=(0.6, 0.95, 1.0))

    # the coin rises behind him and turns
    coin = C.link(bpy.data.objects.new('coin_root', None))
    gold = C.mat('coin_gold', (1.0, 0.72, 0.25), 0.25, metal=1.0)
    face = C.mat('coin_face', image=f'{C.TEX}/coin.png', rough=0.3, emit=0, emit_strength=0.6)
    face.node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value = 0.8
    C.cyl('coin_edge', 1.2, 0.16, (0, 0, 0), gold, rot=(90, 0, 0), verts=96).parent = coin
    C.disc('coin_front', 1.19, (0, -0.081, 0), face, rot=(90, 0, 0)).parent = coin
    C.disc('coin_back', 1.19, (0, 0.081, 0), face, rot=(-90, 0, 180)).parent = coin
    coin['cine_ignore'] = True
    c0 = sh['n2']['f0']
    for f, zc, rz in ((1, -1.5, 0), (c0, -1.5, 0), (c0 + 30, 2.9, 20), (sh['n4']['f0'], 3.1, 45), (sh['n4']['f0'] + 16, 6.5, 70), (sh['n5']['f1'], 7.0, 90)):
        coin.location = (0, 4.5, zc)
        coin.rotation_euler = (0, 0, math.radians(rz))
        coin.keyframe_insert('location', frame=f)
        coin.keyframe_insert('rotation_euler', frame=f)
    C.point('coin_light', (0, 3.6, 2.6), 0.0, (1.0, 0.75, 0.3), 0.5)
    cl = bpy.data.objects['coin_light']
    for f, e in ((c0, 0), (c0 + 30, 300), (sh['n4']['f0'], 300), (sh['n4']['f0'] + 16, 0)):
        cl.data.energy = e
        cl.data.keyframe_insert('energy', frame=f)

    # 400 followers: glowing silhouettes popping in behind him, back rows first
    holo = C.mat('holo', (0.02, 0.08, 0.15), 0.4, emit=(0.1, 0.5, 1.0), emit_strength=0.35)
    bases = []
    for av in ('Male_Adult_01', 'Female_Adult_01', 'Male_Adult_09', 'Female_Adult_02'):
        try:
            p = C.person(av, f'fb_{av}')
            p.place((0, -50), 180)
            for mm in p.meshes:
                for slot in mm.material_slots:
                    slot.link = 'OBJECT'
                    slot.material = holo
            bases.append(p)
        except Exception as e:
            print('follower', av, e)
    f3 = sh['n3']['f0']
    k = 0
    for row in range(5):
        for col in range(7 - (row % 2)):
            x = (col - (6 - (row % 2)) / 2) * 0.95 + rnd.uniform(-0.15, 0.15)
            y = 2.2 + row * 1.3 + rnd.uniform(-0.2, 0.2)
            b = bases[k % len(bases)]
            c = C.clone_person(b, f'fol{k}', holo)
            C.stand(c, ['down', 'cheer', 'down', 'phone', 'hips'][k % 5])
            c.place((x, y), 180 + rnd.uniform(-12, 12))
            on = f3 + 2 + int((4 - row) * 7 + rnd.uniform(0, 6))
            r = c.root
            for f, s in ((1, 0.0), (on - 1, 0.0), (on + 3, 1.06), (on + 6, 1.0)):
                r.scale = (s, s, s)
                r.keyframe_insert('scale', frame=f)
            r['cine_ignore'] = True
            k += 1

    # the chart: a green line that draws itself and goes vertical
    pts = [(-4.5, 0.8), (-3.5, 1.0), (-2.8, 0.9), (-2.0, 1.4), (-1.3, 1.2), (-0.6, 2.0), (0.1, 1.8), (0.8, 3.0),
           (1.4, 2.7), (2.0, 4.6), (2.5, 4.3), (3.0, 7.0), (3.3, 9.5)]
    cu = bpy.data.curves.new('chart', 'CURVE')
    cu.dimensions = '3D'
    cu.bevel_depth = 0.12
    sp = cu.splines.new('POLY')
    sp.points.add(len(pts) - 1)
    for p, (x, zz) in zip(sp.points, pts):
        p.co = (x * 0.85 - 0.9, 0, 1.2 + zz * 0.8, 1)
    chart = C.link(bpy.data.objects.new('chart', cu))
    chart.location = (0, 7.0, 0)
    chart.data.materials.append(C.mat('chart_green', emit=(0.1, 1.0, 0.35), emit_strength=14))
    f4 = sh['n4']['f0']
    for f, v in ((1, 0.0), (f4 - 1, 0.0), (f4 + 30, 1.0)):
        cu.bevel_factor_end = v
        cu.keyframe_insert('bevel_factor_end', frame=f)
    chart['cine_ignore'] = True

    actors = {'zach': z}
    nolook = ('coin_edge', 'coin_front', 'coin_back', 'chart')
    specs = {
        'n1': dict(subject='zach', size='WS', angle=16, bearing=12, move='crane', amount=-10, lens=22, frame=(0, -0.35),
                   fstop=5.6, scale=1.9, mood='night', ignore=nolook),
        'n2': dict(subject='zach', size='MCU', angle=-10, bearing=8, move='push', amount=0.15, lens=38, frame=(0, 0.0),
                   fstop=2.8, mood='night', ignore=nolook),
        'n3': dict(subject='zach', size='MLS', angle=-4, bearing=22, move='pull', amount=0.6, lens=26, frame=(0, -0.05),
                   fstop=4.0, mood='night', ignore=nolook, clutter_max=0.6),
        'n4': dict(subject='zach', size='MS', angle=-16, bearing=-12, lens=22, frame=(0, -0.42), fstop=4.0, move='push',
                   amount=0.1, mood='night', ignore=nolook, clutter_max=0.6),
        'n5': dict(subject='zach', size='CU', angle=0, bearing=0, lens=70, frame='center', fstop=2.2, mood='night',
                   ignore=nolook, clutter_max=0.6),
    }
    C.build_cameras('coin', actors, specs, shake=0.35)
    C.shot_lights('coin', actors, specs, mood='night', power=0.15, key_side=1)
