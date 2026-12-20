"""The live show (film 3, stream look: red tee, grey cap with a dark brim), built to look like his livestream screenshot
(RESEARCH.md): pale grey walls, white bedding with grey-striped pillows, a big pale wedge pillow, a rustic dark-wood
bookcase headboard with cubbies (a row of hardbacks, a couple of generic action figures, a boxed figure, a small
elephant, a picture book, a white charger), and a window on the left with a grey curtain and a misty pine-forest blind.
b1  "Now he hosts a live show from bed."  the phone's view: foot of the bed, chest height, looking slightly down.
b2  "Hundreds of people tune in."  past the phone on its tripod: chat bubbles pour out of the screen into the room."""
import math
import random

import bpy
from mathutils import Vector

import common as C
import f3kit as K

TOP = 0.62          # mattress top


def build():
    C.world_color((0.9, 0.92, 0.95), 0.3)
    sh = {s['id']: s for s in C.shots_for('bed')}
    b = sh
    wall = C.mat('bd_wall', (0.62, 0.63, 0.64), 0.85)
    C.room('bd', 4.4, 4.6, 2.6, wall, C.mat('bd_floor', (0.5, 0.42, 0.34), 0.5), C.mat('bd_ceil', (0.9, 0.9, 0.9), 0.9))
    # the bed
    white = C.mat('bd_sheet', (0.9, 0.9, 0.9), 0.9)
    C.box('bd_frame', (1.7, 2.15, 0.32), (0, 0.15, 0.2), C.mat('bd_wood', (0.22, 0.14, 0.08), 0.6))
    C.box('bd_mattress', (1.6, 2.05, 0.28), (0, 0.15, TOP - 0.14), white, bevel=0.06)
    duvet = C.box('bd_duvet', (1.66, 1.45, 0.12), (0, -0.2, TOP + 0.02), C.mat('bd_duvet_m', (0.93, 0.93, 0.92), 0.95), bevel=0.05)
    # his legs under the covers: a soft hump over them hides the shoe soles that stood up like paddles
    C.box('bd_legs', (0.78, 1.25, 0.34), (0, -0.42, TOP + 0.12), C.mat('bd_duvet_m', (0.93, 0.93, 0.92), 0.95), bevel=0.14)
    # wedge pillow behind his back (pale grey), striped pillows
    wedge_m = C.mat('bd_wedge', (0.82, 0.82, 0.8), 0.95)
    me = bpy.data.meshes.new('bd_wedge')
    w, d, h = 0.8, 0.75, 0.62
    verts = [(-w / 2, -d / 2, 0), (w / 2, -d / 2, 0), (w / 2, d / 2, 0), (-w / 2, d / 2, 0), (-w / 2, d / 2, h), (w / 2, d / 2, h)]
    faces = [(0, 1, 2, 3), (0, 3, 4), (1, 5, 2), (0, 4, 5, 1), (3, 2, 5, 4)]
    me.from_pydata(verts, [], faces)
    wedge = C.link(bpy.data.objects.new('bd_wedge', me))
    wedge.data.materials.append(wedge_m)
    bv = wedge.modifiers.new('bevel', 'BEVEL')
    bv.width = 0.05
    bv.segments = 4
    wedge.location = (0, 0.72, TOP)
    stripe = bpy.data.materials.new('bd_stripe')
    stripe.use_nodes = True
    nt = stripe.node_tree
    wv = nt.nodes.new('ShaderNodeTexWave')
    wv.inputs['Scale'].default_value = 6.0
    wv.bands_direction = 'X'
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.interpolation = 'CONSTANT'
    ramp.color_ramp.elements[0].color = (0.45, 0.46, 0.48, 1)
    ramp.color_ramp.elements[1].color = (0.9, 0.9, 0.9, 1)
    ramp.color_ramp.elements[1].position = 0.5
    nt.links.new(wv.outputs['Fac'], ramp.inputs['Fac'])
    nt.links.new(ramp.outputs['Color'], nt.nodes['Principled BSDF'].inputs['Base Color'])
    for sx in (-0.55, 0.55):
        C.box(f'bd_pillow{sx}', (0.5, 0.3, 0.42), (sx, 1.0, TOP + 0.21), stripe, bevel=0.1, rot=(-12, 0, 0))
    # the bookcase headboard: dark rustic wood, an open top shelf and cubbies
    wood = C.mat('bd_rustic', (0.16, 0.09, 0.05), 0.75)
    HY = 1.32
    C.box('hb_back', (2.0, 0.04, 1.25), (0, HY + 0.13, 0.625 + 0.3), wood)
    C.box('hb_top', (2.0, 0.34, 0.04), (0, HY, 1.55), wood)
    C.box('hb_shelf', (2.0, 0.34, 0.04), (0, HY, 1.2), wood)
    for i in range(5):
        C.box(f'hb_div{i}', (0.04, 0.34, 0.35), (-0.98 + i * 0.49, HY, 1.375), wood)
    for sx in (-1.0, 1.0):
        C.box(f'hb_side{sx}', (0.04, 0.34, 1.6), (sx, HY, 0.8), wood)
    C.plane('hb_books', 1.4, 0.26, (-0.25, HY - 0.05, 1.35), C.image_mat('hb_books_m', K.T('f3_spines.png'), 0.15), rot=(90, 0, 0))
    rnd = random.Random(4)
    for i in range(2):                                   # generic action figures (orange gi, spiky hair)
        x = 0.55 + i * 0.22
        C.cyl(f'fig_body{i}', 0.03, 0.12, (x, HY - 0.02, 1.64 + 0.06), C.mat('fig_orange', (0.9, 0.4, 0.05), 0.5))
        C.sphere(f'fig_head{i}', 0.03, (x, HY - 0.02, 1.64 + 0.15), C.mat('fig_skin', (0.85, 0.65, 0.5), 0.5))
        for k in range(5):
            spike = C.cyl(f'fig_hair{i}{k}', 0.008, 0.06, (x + (k - 2) * 0.012, HY - 0.02, 1.64 + 0.19), C.mat('fig_hair', (0.05, 0.05, 0.05), 0.5),
                          rot=(0, (k - 2) * 25, 0), verts=6)
    C.box('fig_box', (0.18, 0.08, 0.26), (-0.55, HY - 0.02, 1.57 + 0.13), C.mat('fig_box_m', (0.15, 0.35, 0.75), 0.5))
    C.box('pic_book', (0.22, 0.02, 0.22), (0.2, HY - 0.06, 1.57 + 0.11), C.mat('pic_book_m', (0.95, 0.7, 0.2), 0.6), rot=(8, 0, 0))
    try:
        C.ph('carved_wooden_elephant', (-0.2, HY - 0.02, 1.57), rot_z=200, scale=0.7)
    except Exception as e:
        print('elephant', e)
    C.box('charger', (0.05, 0.03, 0.06), (0.85, HY - 0.02, 1.25), C.mat('charger_m', (0.95, 0.95, 0.95), 0.4))
    # the window on the left wall: grey curtain, the forest blind
    C.plane('bd_blind', 1.2, 1.4, (-2.19, 0.2, 1.4), C.mat('bd_blind_m', image=K.T('f3_blind.png'), rough=0.9, emit=1, emit_strength=0.9),
            rot=(90, 0, 90))
    cur = C.mat('bd_curtain', (0.35, 0.36, 0.38), 0.95)
    for i in range(7):
        C.box(f'bd_curtain{i}', (0.06, 0.1, 2.2), (-2.15, -0.75 + 0.07 * i + 0.02 * (i % 2), 1.15), cur, rot=(0, 0, 20 * (i % 2)))
    C.area('bd_window', (-2.0, 0.2, 1.45), (0.3, 0.2, 0.9), 1.3, 150.0, (0.95, 0.97, 1.0), size_y=1.4)
    C.area('bd_ceilingl', (0.3, -0.6, 2.5), (0, 0.2, 0.8), 1.6, 70.0, (1.0, 0.95, 0.88))
    # Zach propped up, head back on the wedge, chatting
    z = C.zach_actor('stream', chair=False)
    z.place((0, 0.48), 180, z=TOP - 0.12)
    f = b['b1']['f0']
    i = 0
    while f <= b['b2']['f1']:
        K.zpose(z, f, head=((-3 if i % 2 else 3), -1 + (3 if i % 3 == 0 else 0), (2 if i % 2 else -1)), smile=0.6 + 0.3 * (i % 2),
                jaw=4 if i % 2 else 0, bed=True)
        f += 14
        i += 1
    # the phone on a tripod at the foot of the bed, looking back at him
    tri = C.mat('bd_tripod', (0.05, 0.05, 0.05), 0.4)
    PH = Vector((0.05, -1.25, 1.12))
    for k in range(3):
        a = math.radians(90 + 120 * k)
        foot = Vector((PH.x + 0.3 * math.cos(a), PH.y + 0.3 * math.sin(a), 0.0))
        dd = PH - Vector((0, 0, 0.1)) - foot
        leg = C.cyl(f'bd_tleg{k}', 0.01, dd.length, (foot + PH - Vector((0, 0, 0.1))) / 2, tri, verts=8)
        leg.rotation_euler = dd.to_track_quat('Z', 'Y').to_euler()
    phone, scr = K.phone('bd_phone', PH, (-6, 0, 180), K.T('f3_phone_apps.png'), h=0.16)
    # chat bubbles pour out of the phone (b2) and drift up and around him
    bubs = []
    for i in range(22):
        m = K.alpha_img(f'chat_m{i}', K.T(f'f3_chat_{i % 12}.png'), emit=1.2)
        img = m.node_tree.nodes['Image Texture'].image
        asp = img.size[0] / max(1, img.size[1])
        o = C.plane(f'chat{i}', 0.09 * asp, 0.09, PH, m)
        o.visible_shadow = False
        o['cine_ignore'] = True
        f0 = b['b2']['f0'] + 2 + i * 2
        tgt = Vector((rnd.uniform(-1.1, 1.1), rnd.uniform(-0.4, 0.9), rnd.uniform(1.0, 2.2)))
        o.rotation_euler = (math.radians(90), 0, math.radians(rnd.uniform(-20, 20)))
        K.keys(o, 'location', [(f0, PH + Vector((0, 0.02, 0.02))), (f0 + 18, tgt), (b['b2']['f1'] + 4, tgt + Vector((0, 0, 0.15)))])
        o.scale = (0, 0, 0)
        o.keyframe_insert('scale', frame=1)
        o.keyframe_insert('scale', frame=f0 - 1)
        o.scale = (1.6, 1.6, 1.6)
        o.keyframe_insert('scale', frame=f0 + 12)
        bubs.append(o)
    actors = {'zach': z}
    import zach
    bpy.context.view_layer.update()
    eye = (zach._world_head(z.rig, 'Bip01 LEye') + zach._world_head(z.rig, 'Bip01 REye')) / 2
    specs = {
        'b1': dict(subject='zach', cam_at=tuple(PH + Vector((0, 0.03, 0.0))), cam_at1=tuple(PH + Vector((0, 0.05, 0.0))),
                   look_at=tuple(eye + Vector((0, 0, -0.14))), lens=34, frame=(0, 0.05), fstop=8, mood='day', light=0.22,
                   light_at=(0, 0.4, 0), key_side=-1),
        'b2': dict(subject='zach', cam_at=tuple(PH + Vector((0.55, -0.6, 0.05))), cam_at1=tuple(PH + Vector((0.45, -0.45, 0.08))),
                   look_at=tuple((PH + eye) / 2 + Vector((0, 0, 0.1))), lens=24, frame=(0, 0), fstop=4.0, focus=1.2, mood='day',
                   light=0.3, light_at=(0, 0.4, 0), key_side=-1, ignore=('bd_phone_body', 'bd_phone_scr')),
    }
    C.build_cameras('bed', actors, specs, shake=0.15)
    C.shot_lights('bed', actors, specs, mood='day', power=0.3, key_side=-1)
