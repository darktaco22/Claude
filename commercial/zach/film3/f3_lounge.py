"""The lounge, morning (film 3, lounge look: green tee, grey cap). New room: pale oak floor, a long low sofa, a wall of
tall windows, and one huge white globe pendant (the Moon of the history beat matches into it).
l1  "And now. A man cleaning his living room."  crane down from the globe light onto Zach and the vacuum, slow-mo.
l2  "With his fucking thoughts."  CU: dead serious concentration, eyes faintly glowing.
l3  "The robot turns left. Then it goes forward."  straight down on the vacuum: it turns left. It goes forward.
l4  "History."  the room dims, a museum spotlight hits the vacuum, velvet ropes pop up around it.
l5  "His wife films it."  from behind her, phone up, Zach and the vacuum beyond.
l6  "The internet loses its mind."  over her shoulder: the views explode, the phone starts to smoke (-> SMOKE)."""
import math

import bpy
from mathutils import Vector

import common as C
import f3kit as K


def build():
    C.world_color((0.85, 0.9, 1.0), 0.5)
    sh = {s['id']: s for s in C.shots_for('lounge')}
    l = sh
    wall = C.mat('lg_wall', (0.86, 0.85, 0.82), 0.8)
    C.room('lg', 7.0, 7.0, 3.2, wall, C.mat('lg_oak', (0.62, 0.5, 0.36), 0.35), C.mat('lg_ceil', (0.95, 0.95, 0.94), 0.9),
           open_sides=('-x',))
    # the window wall (-x): tall panes of bright morning
    for i in range(4):
        C.plane(f'lg_win{i}', 1.5, 2.6, (-3.5, -2.4 + i * 1.6, 1.45), C.mat('lg_winm', emit=(1, 0.98, 0.94), emit_strength=2.6),
                rot=(90, 0, 90))
        C.box(f'lg_mullion{i}', (0.06, 0.06, 3.2), (-3.48, -3.2 + i * 1.6, 1.6), C.mat('lg_black', (0.02, 0.02, 0.02), 0.4))
    sunl = C.area('lg_sun', (-3.3, 0.0, 1.9), (0.5, 0.0, 0.3), 5.0, 1400.0, (1.0, 0.94, 0.85), size_y=2.6)  # energy keyed below
    # the globe pendant (the match from the Moon)
    globe_m = C.mat('lg_globe', (0.95, 0.95, 0.92), 0.6, emit=(1.0, 0.97, 0.9), emit_strength=4.0)
    globe = C.sphere('lg_globe', 0.45, (0.4, -0.6, 2.45), globe_m, seg=48)
    C.cyl('lg_cord', 0.006, 0.3, (0.4, -0.6, 3.05), C.mat('lg_black', (0.02, 0.02, 0.02), 0.4))
    globe_c = globe.location.copy()
    # sofa, rug, a low table, a plant, art
    sofa = C.mat('lg_sofa', (0.55, 0.52, 0.48), 0.95)
    C.box('lg_sofa_base', (2.8, 0.95, 0.42), (0.6, 2.9, 0.21), sofa, bevel=0.06)
    C.box('lg_sofa_back', (2.8, 0.25, 0.45), (0.6, 3.3, 0.62), sofa, bevel=0.08)
    for i in range(3):
        C.box(f'lg_cushion{i}', (0.85, 0.75, 0.14), (-0.3 + i * 0.9, 2.85, 0.48), sofa, bevel=0.06)
    C.box('lg_rug', (3.4, 2.4, 0.012), (0.5, 0.4, 0.006), C.mat('lg_rug_m', (0.28, 0.3, 0.33), 0.95))
    C.cyl('lg_table', 0.45, 0.04, (2.2, 1.6, 0.4), C.mat('lg_walnut', (0.3, 0.18, 0.1), 0.4))
    C.cyl('lg_table_base', 0.12, 0.38, (2.2, 1.6, 0.19), C.mat('lg_black', (0.02, 0.02, 0.02), 0.4))
    C.plane('lg_art', 1.4, 1.0, (0.6, 3.48, 1.75), C.mat('lg_art_m', (0.75, 0.4, 0.25), 0.8), rot=(90, 0, 180))
    # the vacuum, its route: turn left, then forward
    vac = C.link(bpy.data.objects.new('vac', None))
    C.cyl('vac_body', 0.17, 0.08, (0, 0, 0.045), C.mat('vac_white', (0.92, 0.92, 0.92), 0.3)).parent = vac
    C.cyl('vac_lid', 0.12, 0.012, (0, 0, 0.09), C.mat('vac_black', (0.01, 0.01, 0.012), 0.08, coat=1.0)).parent = vac
    C.box('vac_bumper', (0.2, 0.04, 0.05), (0, -0.16, 0.05), C.mat('vac_black', (0.01, 0.01, 0.012), 0.08)).parent = vac
    ring = K.glow_ring('vac_ring', (0, 0, 0.097), 0.1, (0.2, 0.7, 1.0), 6.0, 0.003, rot=(0, 0, 0))
    ring.parent = vac
    VP = Vector((0.5, -0.4, 0))
    t0, t1 = l['l3']['f0'] + 8, l['l3']['f0'] + 32
    K.keys(vac, 'location', [(1, VP), (t1 + 4, VP), (l['l3']['f1'] - 4, VP + Vector((-0.55, 0, 0)))])
    K.keys(vac, 'rotation_euler', [(1, (0, 0, 0)), (t0, (0, 0, 0)), (t1, (0, 0, math.radians(-90)))])
    vac_end = VP + Vector((-0.55, 0, 0))
    # l4: the room dims, a museum spot, the velvet ropes pop up
    h = l['l4']['f0']
    K.keys(sunl.data, 'energy', [(1, 800.0), (h + 2, 800.0), (h + 8, 140.0)])
    K.key_socket(globe_m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'], [(1, 4.0), (h + 2, 4.0), (h + 8, 0.4)])
    sp = bpy.data.lights.new('museum_spot', 'SPOT')
    sp.spot_size = math.radians(28)
    sp.spot_blend = 0.25
    sp.color = (1.0, 0.9, 0.75)
    spo = C.link(bpy.data.objects.new('museum_spot', sp))
    spo.location = vac_end + Vector((0.2, 0.3, 3.0))
    spo.rotation_euler = (Vector(vac_end) - spo.location).to_track_quat('-Z', 'Y').to_euler()
    K.keys(sp, 'energy', [(1, 0.0), (h + 3, 0.0), (h + 4, 1800.0)], 'CONSTANT')
    brass = C.mat('rope_brass', (0.8, 0.6, 0.2), 0.2, metal=1.0)
    velvet = C.mat('rope_velvet', (0.5, 0.02, 0.05), 0.8)
    posts = []
    for i in range(4):
        a = math.radians(45 + 90 * i)
        p = vac_end + Vector((0.55 * math.cos(a), 0.55 * math.sin(a), 0))
        post = C.link(bpy.data.objects.new(f'stanchion{i}', None))
        C.cyl(f'stan_pole{i}', 0.02, 0.9, (0, 0, 0.45), brass).parent = post
        C.cyl(f'stan_base{i}', 0.12, 0.03, (0, 0, 0.015), brass).parent = post
        C.sphere(f'stan_top{i}', 0.035, (0, 0, 0.92), brass).parent = post
        post.location = p
        K.pop_in(post, h + 6 + i * 3, scale=(1, 1, 1))
        posts.append(p)
    for i in range(4):
        p, q = posts[i], posts[(i + 1) % 4]
        mid = (p + q) / 2 + Vector((0, 0, 0.72))
        d = q - p
        rope = C.cyl(f'rope{i}', 0.018, d.length, mid, velvet)
        rope.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
        rope.scale = (1, 1, 1)
        K.pop_in(rope, h + 16 + i * 2, scale=(1, 1, 1))
    C.text('lg_placard', 'HISTORY\nbrain-driven vacuum, 2026', vac_end + Vector((0.62, -0.62, 0.95)), 0.045,
           C.mat('placard_ink', (0.05, 0.05, 0.05), 0.5), rot=(70, 0, 40), font=C.font('Montserrat[wght].ttf'))
    # Zach and his wife (seen only from behind)
    z = C.zach_actor('lounge')
    z.place((1.5, -1.2), 235)
    K.zpose(z, 1, head=(0, 14, 0), smile=0.3)
    K.zpose(z, l['l2']['f0'], head=(0, 16, 0), smile=0.0, squint=0.3, brows=-0.4)
    K.zpose(z, l['l3']['f1'], head=(-6, 18, 0), smile=0.0, squint=0.4, brows=-0.5)
    K.zpose(z, l['l4']['f0'] + 10, head=(-6, 16, 0), smile=0.7, brows=0.3)
    K.zpose(z, l['l6']['f1'], head=(-6, 14, 0), smile=0.9, brows=0.2)
    C.glow_eyes(z, [(1, 0.0), (l['l2']['f0'] + 6, 0.0), (l['l2']['f0'] + 14, 0.45), (l['l3']['f1'], 0.45), (l['l3']['f1'] + 1, 0.0)])
    wife = C.person('Female_Adult_12', 'wife')
    wife.place((2.6, 0.4), 225)
    C.stand(wife, 'phone', head=(0, 8, 0))
    bpy.context.view_layer.update()
    import zach
    hm = (zach._world_head(wife.rig, 'Bip01 L Hand') + zach._world_head(wife.rig, 'Bip01 R Hand')) / 2
    hd = math.radians(225)
    fwd = Vector((math.sin(hd), math.cos(hd), 0))
    phone, scr = K.phone('wphone', hm + fwd * 0.06 + Vector((0, 0, 0.05)), (0, 0, 0), K.T('f3_views_0.png'), h=0.16)
    phone.rotation_euler = (math.radians(8), 0, math.radians(180 - 225 + 180))
    K.swap_image(scr.data.materials[0], [(1, K.T('f3_views_0.png')), (l['l6']['f0'] + 10, K.T('f3_views_1.png'))])
    C.attach(phone, wife, 'Bip01 R Hand')
    bpy.context.view_layer.update()
    pc = phone.matrix_world.translation.copy()
    K.puffs('phone_smoke', pc + Vector((0, 0, 0.08)), l['l6']['f0'] + 24, l['l6']['f1'], n=40, color=(0.35, 0.35, 0.36), spread=0.06,
            rise=0.7, size=(0.01, 0.07), seed=21, alpha=0.55)
    C.PROPS['vac'] = (tuple(vac_end), 0)
    import cine
    cine.EYES['vac'] = 0.05
    actors = {'zach': z, 'wife': wife}
    zc = Vector((1.5, -1.2, 1.25))
    specs = {
        'l1': dict(subject='zach', cam_at=tuple(globe_c + Vector((0.0, -0.9, -0.05))), cam_at1=(3.2, -3.2, 1.35),
                   look_at=tuple((VP + zc) / 2), lens=26, frame=(0, 0), fstop=5.6, mood='day', light=0.3, ease='smooth',
                   light_at=(1.0, -0.8, 0), key_side=-1, ignore=('lg_globe',)),
        'l2': dict(subject='zach', size='CU', angle=-14, bearing=-30, move='push', amount=0.12, lens=50, frame=(0.12, 0.12), fstop=2.0,
                   mood='day', light=0.35, key_side=-1),
        'l3': dict(subject='zach', cam_at=tuple(VP + Vector((-0.28, 0.02, 1.6))), look_at=tuple(VP + Vector((-0.28, 0, 0))), lens=30,
                   frame=(0, 0), fstop=8, mood='day', light=0.25, light_at=tuple(VP), light_h=0.3, dutch=0),
        'l4': dict(subject='zach', cam_at=tuple(vac_end + Vector((-0.4, -1.7, 0.5))), cam_at1=tuple(vac_end + Vector((-0.3, -1.4, 0.45))),
                   look_at=tuple(vac_end + Vector((0, 0, 0.25))), lens=26, frame=(0, -0.1), fstop=4.0, nolights=True),
        'l5': dict(subject='wife', size='MS', angle=4, bearing=148, lens=28, frame=(0.28, 0.2), fstop=4.0, mood='day', light=0.35,
                   key_side=-1, look_offset=(0, 0, -0.1)),
        'l6': dict(subject='wife', look_at=tuple(pc), cam_at=tuple(pc + Vector((0.08, 0.6, 0.16))), cam_at1=tuple(pc + Vector((0.05, 0.52, 0.13))),
                   lens=35, frame=(0, 0), fstop=2.8, focus=0.55, mood='day', light=0.25, light_at=(2.6, 0.4, 0), key_side=-1),
    }
    C.build_cameras('lounge', actors, specs, shake=0.2)
    C.shot_lights('lounge', actors, specs, mood='day', power=0.35, key_side=-1)
