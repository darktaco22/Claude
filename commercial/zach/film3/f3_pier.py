"""The origin (film 3, origin look: olive tee, tan cap; on a bench, before the chair): the end of a long wooden fishing
pier under an approaching storm, a choppy grey sea all round.
p1  "Every superhero has an origin story." low hero angle, Zach on the bench against the storm, slow push.
p2  "Spider-Man got a spider bite." ECU: a fisherman's hand with an absurdly large spider on it; he looks at it.
p3  "Zach got A-L-S." push in on Zach; lightning hits the water right behind him (double flash).
p4  "Medically speaking, not great." a tiny private raincloud parks over his head and rains on him alone."""
import math
import random

import bpy
from mathutils import Vector

import common as C
import f3kit as K


def spider(name, loc, scale=1.0):
    root = C.link(bpy.data.objects.new(name, None))
    blk = C.mat('spider_m', (0.015, 0.012, 0.012), 0.45, coat=0.4)
    red = C.mat('spider_red', (0.6, 0.02, 0.02), 0.4)
    ab = C.sphere(f'{name}_abd', 0.05, (0, 0.05, 0.02), blk)
    ab.scale = (0.85, 1.15, 0.75)
    th = C.sphere(f'{name}_tho', 0.03, (0, -0.02, 0.012), blk)
    dot = C.sphere(f'{name}_dot', 0.012, (0, 0.07, 0.055), red)
    parts = [ab, th, dot]
    for i in range(4):
        for sx in (1, -1):
            a = math.radians(-50 + i * 33)
            knee = Vector((sx * (0.07 * math.cos(a)), -0.02 + 0.07 * math.sin(a), 0.05))
            foot = Vector((sx * (0.13 * math.cos(a)), -0.02 + 0.13 * math.sin(a), -0.01))
            base = Vector((sx * 0.015, -0.02, 0.012))
            for j, (p, q) in enumerate(((base, knee), (knee, foot))):
                d = q - p
                c = C.cyl(f'{name}_leg{i}{sx}{j}', 0.0045, d.length, (p + q) / 2, blk, verts=8)
                c.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
                parts.append(c)
    for p in parts:
        p.parent = root
        p['cine_ignore'] = True
    root.location = loc
    root.scale = (scale,) * 3
    return root


def build():
    C.world_hdri('approaching_storm', 0.6, rot_deg=150, tint=(0.5, 0.55, 0.62))
    C.sun(1.2, (55, 0, 30), (0.85, 0.9, 1.0), 6.0)
    sh = {s['id']: s for s in C.shots_for('pier')}
    p1, p2, p3, p4 = sh['p1'], sh['p2'], sh['p3'], sh['p4']
    # the sea: an animated ocean surface well below the deck
    bpy.ops.mesh.primitive_plane_add(size=2, location=(0, 0, -1.8))
    sea = bpy.context.active_object
    sea.name = 'pier_sea'
    oc = sea.modifiers.new('ocean', 'OCEAN')
    oc.resolution = 10
    oc.spatial_size = 60
    oc.size = 2.0
    oc.wave_scale = 1.6
    oc.choppiness = 1.2
    oc.wind_velocity = 18
    oc.time = 0.0
    oc.keyframe_insert('time', frame=1)
    oc.time = 160 / 24
    oc.keyframe_insert('time', frame=161)
    for fc in sea.animation_data.action.fcurves:
        for k in fc.keyframe_points:
            k.interpolation = 'LINEAR'
        fc.modifiers.new('CYCLES')
    sea.data.materials.append(C.mat('pier_water', (0.03, 0.05, 0.055), 0.06))
    sea['cine_ignore'] = True
    # the pier: weathered planks on posts, a rail, the bench at the end
    wood = C.mat('pier_wood', (0.26, 0.2, 0.14), 0.85)
    dark = C.mat('pier_post', (0.13, 0.1, 0.08), 0.9)
    rnd = random.Random(2)
    for i in range(70):
        y = 2.0 - i * 0.2
        C.box(f'pier_plank{i}', (3.0, 0.18, 0.05), (rnd.uniform(-0.02, 0.02), y, -0.025), wood, rot=(0, 0, rnd.uniform(-0.6, 0.6)))
    for i in range(8):
        y = 2.0 - i * 2.0
        for sx in (-1.55, 1.55):
            C.cyl(f'pier_post{i}{sx}', 0.11, 3.2, (sx, y, -0.9), dark, verts=12)
            C.cyl(f'pier_rpost{i}{sx}', 0.04, 1.0, (sx, y, 0.5), dark, verts=8)
    for sx in (-1.55, 1.55):
        C.box(f'pier_rail{sx}', (0.07, 14.0, 0.06), (sx, -5.0, 1.0), wood)
    C.box('pier_rail_end', (3.2, 0.07, 0.06), (0, 2.05, 1.0), wood)
    C.box('bench_seat', (1.5, 0.45, 0.06), (0, 0.18, 0.49), wood, bevel=0.01)
    C.box('bench_back', (1.5, 0.06, 0.4), (0, 0.42, 0.85), wood, bevel=0.01, rot=(-10, 0, 0))
    for sx in (-0.65, 0.65):
        C.box(f'bench_leg{sx}', (0.07, 0.4, 0.46), (sx, 0.2, 0.23), dark)
    # fisherman's gear: a rod propped on the rail, a bucket, a cooler
    rod = C.cyl('pier_rod', 0.008, 3.0, (1.45, -1.6, 1.4), C.mat('rod_m', (0.05, 0.05, 0.06), 0.3), rot=(0, -55, 0), verts=8)
    rod['cine_ignore'] = True
    C.cyl('pier_bucket', 0.16, 0.32, (1.2, -2.3, 0.16), C.mat('bucket_m', (0.75, 0.5, 0.1), 0.6))
    C.box('pier_cooler', (0.5, 0.32, 0.36), (-1.1, -1.7, 0.18), C.mat('cooler_m', (0.12, 0.35, 0.6), 0.5), bevel=0.03)

    z = C.zach_actor('origin', chair=False)
    z.place((0, 0), 180)
    C.idle_keys(z, p1['f0'], p3['f1'], lambda f, h: C.zach_pose(z, f, head=(h[0] - 4, h[1] - 3, h[2]), smile=0.2),
                every=24, amp=2.0, seed=7)
    C.zach_pose(z, p4['f0'], head=(0, 4, 0), smile=0.0)
    C.zach_pose(z, p4['f0'] + 14, head=(0, 8, 0), smile=0.0)
    C.zach_pose(z, p4['f1'], head=(0, 9, 0), smile=0.0)
    # the fisherman and the spider
    fm = C.person('Male_Adult_14', 'fisher')
    C.stand(fm, 'point', head=(-12, 22, 0))
    fm.place((1.0, -2.1), 230)
    bpy.context.view_layer.update()
    hp, hd = C.hand_point(fm, 'R')
    sp = spider('spider', hp + Vector((0, 0, 0.035)), 1.1)
    sp.rotation_euler = (0, 0, math.radians(200))
    K.keys(sp, 'rotation_euler', [(p2['f0'], (0, 0, math.radians(200))), (p2['f0'] + 20, (0, 0, math.radians(214))),
                                   (p2['f1'], (0, 0, math.radians(206)))])
    spc = sp.location.copy()
    # p3: lightning into the sea right behind him, a double flash
    bolt_pts = [Vector((2.6, 9.0, 9.0))]
    for i in range(9):
        q = bolt_pts[-1] + Vector((rnd.uniform(-0.9, 0.9), rnd.uniform(-0.3, 0.3), -1.2))
        bolt_pts.append(q)
    cu = bpy.data.curves.new('bolt', 'CURVE')
    cu.dimensions = '3D'
    cu.bevel_depth = 0.05
    spl = cu.splines.new('POLY')
    spl.points.add(len(bolt_pts) - 1)
    for p, q in zip(spl.points, bolt_pts):
        p.co = (*q, 1)
    bolt = C.link(bpy.data.objects.new('bolt', cu))
    bolt.data.materials.append(K.emis('bolt_m', (0.75, 0.85, 1.0), 60.0))
    bolt['cine_ignore'] = True
    hit = p3['f0'] + 9
    C.key_vis(bolt, [(hit, hit + 2), (hit + 5, hit + 6)])
    fl = C.point('bolt_flash', (2.0, 6.0, 4.0), 0.0, (0.8, 0.88, 1.0), 1.0)
    K.keys(fl.data, 'energy', [(1, 0.0), (hit - 1, 0.0), (hit, 90000.0), (hit + 3, 0.0), (hit + 5, 60000.0), (hit + 7, 0.0)],
           'CONSTANT')
    K.puffs('bolt_splash', (bolt_pts[-1].x, bolt_pts[-1].y, -1.6), hit, hit + 3, n=10, color=(0.85, 0.9, 0.95), spread=1.2,
            rise=2.5, size=(0.2, 0.6), seed=9)
    # p4: his own little raincloud
    cl = K.cloud('raincloud', (0.0, -0.1, 1.95), 0.5, (0.32, 0.34, 0.38))
    K.keys(cl, 'location', [(p4['f0'], (0.9, -0.6, 2.6)), (p4['f0'] + 10, (0.0, -0.1, 1.95))])
    C.key_vis(cl, [(p4['f0'], p4['f1'])], scale=(0.5, 0.5, 0.5))
    rain = K.falling('pier_rain', 'rain', (0.0, -0.1, 1.15), (0.5, 0.3, 1.5), 90, p4['f0'] + 10, p4['f1'], fall=7.0, seed=3,
                     material=C.mat('rain_m', (0.75, 0.82, 0.9), 0.1), piece=(0.0015, 0.12))
    actors = {'zach': z, 'fisher': fm}
    specs = {
        'p1': dict(subject='zach', size='MS', angle=-24, bearing=12, move='push', amount=0.15, lens=24, frame=(0.0, 0.2),
                   fstop=4.0, mood='day', light=0.35, key_side=-1),
        'p2': dict(subject='fisher', look_at=tuple(spc), cam_at=tuple(spc + Vector((-0.5, -0.3, 0.05))),
                   cam_at1=tuple(spc + Vector((-0.4, -0.24, 0.05))), lens=40, frame=(0, -0.3), fstop=2.8, focus=0.3,
                   light_at=tuple(spc), light_h=0.2, mood='day', light=0.2),
        'p3': dict(subject='zach', size='MCU', angle=-6, bearing=-14, move='push', amount=0.3, lens=40, frame='right',
                   fstop=2.8, mood='day', light=0.35, key_side=1),
        'p4': dict(subject='zach', size='MLS', angle=4, bearing=8, lens=28, frame=(0, -0.12), fstop=5.6, mood='day', light=0.35,
                   key_side=1, ignore=('raincloud',)),
    }
    C.build_cameras('pier', actors, specs, shake=0.3)
    C.shot_lights('pier', actors, specs, mood='day', power=0.35, key_side=-1)
