"""Neon city at night (film 2): December 15th. He launches a meme coin with his mind (glow eyes), 413 people follow
him in, the chart goes up so hard it leaves the planet and hits the moon, everyone cheers. "In crypto." k8 comes back
later: the coin again, with his thoughts."""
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
    S = lambda i: sh[f'k{i}']
    C.idle_keys(z, S(1)['f0'], S(6)['f1'], lambda f, h: C.zach_pose(z, f, head=h, smile=0.8), every=24, amp=1.5, seed=31)
    C.zach_pose(z, S(7)['f0'], head=(0, 1, 0), smile=0.15)
    C.zach_pose(z, S(7)['f1'], head=(0, 1, 0), smile=0.15)
    C.idle_keys(z, S(8)['f0'], S(8)['f1'], lambda f, h: C.zach_pose(z, f, head=(h[0], h[1] - 4, h[2]), smile=0.9),
                every=20, amp=1.2, seed=33)
    g0 = S(2)['f0'] + 10
    g8 = S(8)['f0'] + 6
    C.glow_eyes(z, [(1, 0), (g0, 0), (g0 + 5, 1.0), (S(5)['f1'], 1.0), (S(5)['f1'] + 1, 0), (g8 - 1, 0), (g8 + 5, 1.0),
                    (S(8)['f1'], 1.0)], color=(0.6, 0.95, 1.0))

    # the coin rises behind him and turns (k2..k5), and again in k8
    coin = C.link(bpy.data.objects.new('coin_root', None))
    gold = C.mat('coin_gold', (1.0, 0.72, 0.25), 0.25, metal=1.0)
    face = C.mat('coin_face', image=f'{C.TEX}/coin.png', rough=0.3, emit=0, emit_strength=0.6)
    face.node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value = 0.8
    C.cyl('coin_edge', 1.2, 0.16, (0, 0, 0), gold, rot=(90, 0, 0), verts=96).parent = coin
    C.disc('coin_front', 1.19, (0, -0.081, 0), face, rot=(90, 0, 0)).parent = coin
    C.disc('coin_back', 1.19, (0, 0.081, 0), face, rot=(-90, 0, 180)).parent = coin
    coin['cine_ignore'] = True
    c0 = S(2)['f0']
    c8 = S(8)['f0']
    for f, zc, rz in ((1, -1.5, 0), (c0, -1.5, 0), (c0 + 30, 2.9, 20), (S(4)['f0'], 3.1, 45), (S(4)['f0'] + 16, 6.5, 70),
                      (S(7)['f1'], 7.0, 90), (c8 - 1, -1.5, 0), (c8 + 4, -1.5, 0), (c8 + 26, 2.9, 25), (S(8)['f1'], 3.0, 40)):
        coin.location = (0, 4.5, zc)
        coin.rotation_euler = (0, 0, math.radians(rz))
        coin.keyframe_insert('location', frame=f)
        coin.keyframe_insert('rotation_euler', frame=f)
    fc = coin.animation_data.action.fcurves
    for c in fc:
        for kp in c.keyframe_points:
            if abs(kp.co.x - (S(7)['f1'])) < 0.5:
                kp.interpolation = 'CONSTANT'
    cl = C.point('coin_light', (0, 3.6, 2.6), 0.0, (1.0, 0.75, 0.3), 0.5)
    for f, e in ((c0, 0), (c0 + 30, 300), (S(4)['f0'], 300), (S(4)['f0'] + 16, 0), (c8 + 4, 0), (c8 + 26, 300),
                 (S(8)['f1'], 300)):
        cl.data.energy = e
        cl.data.keyframe_insert('energy', frame=f)

    # 413 followers: glowing silhouettes popping in behind him, back rows first (k3), cheering in k6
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
    f3 = S(3)['f0']
    f6 = S(6)['f0']
    k = 0
    fols = []
    for row in range(8):
        n = 9 - (row % 2) + row
        for col in range(n):
            x = (col - (n - 1) / 2) * 0.9 + rnd.uniform(-0.15, 0.15)
            y = 2.2 + row * 1.25 + rnd.uniform(-0.2, 0.2)
            b = bases[k % len(bases)]
            c = C.clone_person(b, f'fol{k}', holo)
            arms = ['down', 'cheer', 'down', 'phone', 'hips'][k % 5]
            C.stand(c, arms)
            C.key_pose(c, 1)
            c.place((x, y), 180 + rnd.uniform(-12, 12))
            on = f3 + 2 + int((7 - row) * 6 + rnd.uniform(0, 6))
            r = c.root
            for f, s in ((1, 0.0), (on - 1, 0.0), (on + 3, 1.06), (on + 6, 1.0)):
                r.scale = (s, s, s)
                r.keyframe_insert('scale', frame=f)
            r['cine_ignore'] = True
            # the cheer: arms up and a bounce, out of step with each other
            ph = rnd.randint(0, 5)
            C.key_pose(c, f6 - 1)
            for j, f in enumerate(range(f6 + ph, S(6)['f1'] + 1, 6)):
                C.stand(c, 'cheer', head=(rnd.uniform(-10, 10), -12, 0))
                C.key_pose(c, f)
                r.location.z = 0.12 if j % 2 == 0 else 0.0
                r.keyframe_insert('location', index=2, frame=f)
            fols.append(c)
            k += 1
    print('followers', k)

    # the chart: a green line that draws itself and goes vertical (k4), then leaves the planet (k5) and hits the moon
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
    green = C.mat('chart_green', emit=(0.1, 1.0, 0.35), emit_strength=14)
    chart.data.materials.append(green)
    f4 = S(4)['f0']
    for f, v in ((1, 0.0), (f4 - 1, 0.0), (f4 + 30, 1.0)):
        cu.bevel_factor_end = v
        cu.keyframe_insert('bevel_factor_end', frame=f)
    chart['cine_ignore'] = True
    top = Vector((3.3 * 0.85 - 0.9, 7.0, 1.2 + 9.5 * 0.8))
    MOON = Vector((14.0, 70.0, 62.0))
    cu2 = bpy.data.curves.new('chart_sky', 'CURVE')
    cu2.dimensions = '3D'
    cu2.bevel_depth = 0.35
    sp2 = cu2.splines.new('BEZIER')
    sp2.bezier_points.add(1)
    p0, p1 = sp2.bezier_points
    p0.co, p1.co = top, MOON - (MOON - top).normalized() * 9.0
    p0.handle_right = top + Vector((0.3, 3, 14))
    p0.handle_left = top - Vector((0.3, 3, 14))
    p1.handle_left = p1.co - (MOON - top).normalized() * 12
    p1.handle_right = p1.co + (MOON - top).normalized() * 2
    sky = C.link(bpy.data.objects.new('chart_sky', cu2))
    sky.data.materials.append(green)
    f5 = S(5)['f0']
    hit = f5 + 26
    for f, v in ((1, 0.0), (f5 - 1, 0.0), (hit, 1.0)):
        cu2.bevel_factor_end = v
        cu2.keyframe_insert('bevel_factor_end', frame=f)
    for c in (cu, cu2):
        for fcu in c.animation_data.action.fcurves:
            for kp in fcu.keyframe_points:
                kp.interpolation = 'SINE'
                kp.easing = 'EASE_IN'
    sky['cine_ignore'] = True
    # the moon, only in the sky for k5 (and the wides after it), with an impact flash and a wobble
    mm = bpy.data.materials.new('moon')
    mm.use_nodes = True
    nt = mm.node_tree
    bsdf = nt.nodes['Principled BSDF']
    vor = nt.nodes.new('ShaderNodeTexVoronoi')
    vor.inputs['Scale'].default_value = 6.0
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].color = (0.35, 0.35, 0.36, 1)
    ramp.color_ramp.elements[1].color = (0.85, 0.85, 0.82, 1)
    nt.links.new(vor.outputs['Distance'], ramp.inputs['Fac'])
    nt.links.new(ramp.outputs['Color'], bsdf.inputs['Base Color'])
    nt.links.new(ramp.outputs['Color'], bsdf.inputs['Emission Color'])
    bsdf.inputs['Emission Strength'].default_value = 0.6
    moon = C.sphere('moon', 9.0, tuple(MOON), mm, seg=48)
    moon['cine_ignore'] = True
    for f, dx in ((hit - 1, 0), (hit + 2, 1.6), (hit + 4, -1.2), (hit + 6, 0.8), (hit + 9, 0)):
        moon.location = MOON + Vector((dx, 0, dx * 0.4))
        moon.keyframe_insert('location', frame=f)
    C.sparks(tuple(MOON - (MOON - top).normalized() * 9.0), hit, hit + 24, n=120, seed=41, speed=14.0,
             color=(0.3, 1.0, 0.5), life=(10, 22), name='moon_hit', size=0.25)
    boom = C.point('moon_flash', tuple(MOON - (MOON - top).normalized() * 11.0), 0.0, (0.5, 1.0, 0.6), 2.0)
    for f, e in ((hit - 1, 0), (hit, 2.0e5), (hit + 10, 0)):
        boom.data.energy = e
        boom.data.keyframe_insert('energy', frame=f)
    C.PROPS['moon'] = (tuple(MOON - Vector((0, 0, 9))), 180)

    actors = {'zach': z}
    nolook = ('coin_edge', 'coin_front', 'coin_back', 'chart', 'chart_sky', 'moon')
    specs = {
        # high establishing down the street at the DMR sign, Zach small at the bottom; cranes down
        'k1': dict(subject='zach', look_at=(0.0, 14.0, 7.0), cam_at=(3.2, -15.0, 8.5), cam_at1=(2.4, -12.5, 4.2),
                   lens=18, fstop=8.0, mood='night', ignore=nolook),
        'k2': dict(subject='zach', size='MCU', angle=-24, bearing=-22, move='push', amount=0.15, lens=32, frame=(0, 0.0),
                   fstop=2.8, mood='night', ignore=nolook),
        'k3': dict(subject='zach', size='MLS', angle=-4, bearing=22, move='pull', amount=0.8, lens=24, frame=(0, -0.1),
                   fstop=4.0, mood='night', ignore=nolook, clutter_max=0.6),
        # low in front of him, the chart drawing itself up behind his head
        'k4': dict(subject='zach', look_at=(-0.6, 7.0, 4.2), cam_at=(1.0, -3.3, 0.55), cam_at1=(0.85, -2.8, 0.6),
                   lens=20, fstop=5.6, mood='night', ignore=nolook),
        # from behind the crowd, very low, looking up the line as it leaves for the moon
        'k5': dict(subject='zach', look_at=(5.0, 40.0, 34.0), cam_at=(-3.0, -9.0, 0.6), cam_at1=(-2.6, -8.0, 0.9),
                   lens=16, fstop=8.0, mood='night', light_at=(0, 0, 0)),
        'k6': dict(subject='zach', size='WS', angle=8, bearing=-25, lens=20, frame=(0, -0.2), fstop=5.6, scale=1.6,
                   move='arc', amount=20, mood='night', ignore=nolook, clutter_max=0.8, shake='HANDYCAM_RUN',
                   shake_amt=0.9),
        'k7': dict(subject='zach', size='CU', angle=6, bearing=-10, lens=85, frame='center', fstop=2.0, mood='night',
                   ignore=nolook, clutter_max=0.6, locked=True),
        'k8': dict(subject='zach', size='MS', angle=-14, bearing=18, move='push', amount=0.2, lens=28, frame=(0, -0.1),
                   fstop=3.2, mood='night', ignore=nolook, clutter_max=0.6),
    }
    C.build_cameras('coin', actors, specs, shake=0.35)
    C.shot_lights('coin', actors, specs, mood='night', power=0.15, key_side=1)
