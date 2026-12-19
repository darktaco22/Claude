"""The kitchen at 3 a.m. (film 3). His wife, only ever from behind.
w1  "His wife can't work a regular job."  from behind at the counter under one pendant: a weekly pill organiser, the wall
    clock at 3:00, a dark window.
w2  "She's on duty around the clock."  wide from behind: the clock hands spin, the window cycles night-dawn-day-dusk-night,
    empty coffee mugs pile up along the counter. She never moves.
w3  "That's the real special forces."  the same spot, now in full tactical gear: helmet, night-vision goggles flipping
    down with a green glow, a shoulder radio blinking; slow push in."""
import math

import bpy
from mathutils import Vector

import common as C
import f3kit as K
import zach

WP = (0.1, 1.45)        # where she stands, facing the counter (+Y)


def build():
    C.world_color((0.02, 0.025, 0.04), 0.2)
    sh = {s['id']: s for s in C.shots_for('kitchen')}
    w = sh
    wall = C.mat('kt_wall', (0.55, 0.57, 0.6), 0.85)
    C.room('kt', 5.0, 5.0, 2.6, wall, C.mat('kt_floor', (0.32, 0.3, 0.28), 0.4), C.mat('kt_ceil', (0.85, 0.85, 0.85), 0.9))
    # the counter run on the back wall (y = 2.5)
    cab = C.mat('kt_cab', (0.13, 0.2, 0.26), 0.5)
    top = C.mat('kt_top', (0.85, 0.84, 0.8), 0.25)
    C.box('kt_base', (4.0, 0.6, 0.86), (0, 2.18, 0.43), cab)
    C.box('kt_top', (4.05, 0.64, 0.04), (0, 2.16, 0.88), top)
    C.box('kt_upper_l', (1.3, 0.35, 0.75), (-1.35, 2.3, 1.9), cab)
    C.box('kt_upper_r', (1.1, 0.35, 0.75), (1.45, 2.3, 1.9), cab)
    C.box('kt_fridge', (0.8, 0.7, 1.9), (-2.05, 1.6, 0.95), C.mat('kt_steel', (0.6, 0.6, 0.62), 0.25, metal=0.9))
    C.box('kt_sink', (0.6, 0.4, 0.02), (0.45, 2.15, 0.905), C.mat('kt_sink', (0.5, 0.5, 0.52), 0.2, metal=1.0))
    # the window above the sink: its sky cycles through a day in w2
    win_m = C.mat('kt_window', emit=(0.08, 0.12, 0.3), emit_strength=1.0)
    C.plane('kt_window', 1.0, 0.8, (0.45, 2.49, 1.55), win_m, rot=(90, 0, 180))
    for dx in (-0.52, 0.0, 0.52):
        C.box(f'kt_mull{dx}', (0.04, 0.04, 0.86), (0.45 + dx, 2.47, 1.55), C.mat('kt_white', (0.9, 0.9, 0.88), 0.4))
    for dz in (-0.42, 0.42):
        C.box(f'kt_sill{dz}', (1.08, 0.06, 0.04), (0.45, 2.46, 1.55 + dz), C.mat('kt_white', (0.9, 0.9, 0.88), 0.4))
    em = win_m.node_tree.nodes['Principled BSDF'].inputs['Emission Color']
    es = win_m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength']
    winl = C.area('kt_winlight', (0.45, 2.3, 1.55), (0.1, 0.5, 0.8), 1.0, 30.0, (0.3, 0.4, 0.9))
    f0, f1 = w['w2']['f0'] + 4, w['w2']['f1'] - 4
    cyc = [((0.08, 0.12, 0.3, 1), 1.0, (0.3, 0.4, 0.9), 30.0),        # night
           ((1.0, 0.55, 0.25, 1), 3.0, (1.0, 0.6, 0.3), 160.0),       # dawn
           ((0.8, 0.9, 1.0, 1), 5.0, (1.0, 0.97, 0.92), 420.0),       # day
           ((1.0, 0.35, 0.15, 1), 3.0, (1.0, 0.45, 0.2), 160.0),      # dusk
           ((0.08, 0.12, 0.3, 1), 1.0, (0.3, 0.4, 0.9), 30.0)]        # night again
    for i, (c, s, lc, e) in enumerate(cyc):
        f = round(f0 + (f1 - f0) * i / (len(cyc) - 1))
        K.key_socket(em, [(f, c)])
        K.key_socket(es, [(f, s)])
        winl.data.color = lc
        winl.data.keyframe_insert('color', frame=f)
        winl.data.energy = e
        winl.data.keyframe_insert('energy', frame=f)
    # one pendant over the counter: the 3 a.m. light
    C.cyl('kt_shade', 0.16, 0.18, (0.1, 1.75, 2.0), C.mat('kt_shade_m', (0.05, 0.05, 0.05), 0.4), verts=24)
    C.sphere('kt_bulb', 0.04, (0.1, 1.75, 1.9), C.mat('kt_bulb_m', emit=(1.0, 0.8, 0.5), emit_strength=20.0))
    pend = C.point('kt_pendant', (0.1, 1.75, 1.85), 70.0, (1.0, 0.78, 0.5), radius=0.05)
    # the wall clock (left of the window): hands at 3:00 in w1, spinning through w2
    C.cyl('kt_clock_rim', 0.17, 0.04, (-0.38, 2.47, 1.85), C.mat('kt_black', (0.02, 0.02, 0.02), 0.4), rot=(90, 0, 0), verts=48)
    C.disc('kt_clock_face', 0.155, (-0.38, 2.445, 1.85), C.image_mat('kt_clock_m', K.T('f3_clock.png'), 0.8), rot=(90, 0, 0))
    hands = []
    for nm, ln, wd, ang in (('hour', 0.085, 0.014, 90), ('min', 0.13, 0.008, 0)):
        piv = C.link(bpy.data.objects.new(f'kt_{nm}', None))
        piv.location = (-0.38, 2.44 - (0.004 if nm == 'min' else 0), 1.85)
        hb = C.box(f'kt_{nm}_hand', (wd, 0.004, ln), (0, 0, ln / 2 - 0.02), C.mat('kt_black', (0.02, 0.02, 0.02), 0.4))
        hb.parent = piv
        piv.rotation_euler = (0, math.radians(ang), 0)       # +Y rotation turns clockwise seen from -Y
        hands.append((piv, ang))
    for piv, ang in hands:
        turns = 2 if piv.name == 'kt_hour' else 24
        K.keys(piv, 'rotation_euler', [(1, (0, math.radians(ang), 0)), (f0, (0, math.radians(ang), 0)),
                                       (f1, (0, math.radians(ang + 360 * turns), 0))])
    # the pill organiser in front of her, the mugs that pile up
    po = C.box('pills', (0.42, 0.12, 0.04), (WP[0], 2.02, 0.92), C.mat('pills_base', (0.9, 0.9, 0.88), 0.4), bevel=0.006)
    C.plane('pills_top', 0.42, 0.12, (WP[0], 2.02, 0.9415), C.image_mat('pills_m', K.T('f3_pills.png'), 0.4))
    mug_cols = [(0.9, 0.9, 0.88), (0.6, 0.12, 0.1), (0.1, 0.25, 0.5), (0.9, 0.7, 0.2), (0.2, 0.4, 0.25), (0.15, 0.15, 0.16)]
    for i in range(14):
        x = -1.85 + i * 0.27 + (0.6 if i > 6 else 0)
        if abs(x - WP[0]) < 0.32:
            continue
        mg = C.cyl(f'mug{i}', 0.045, 0.1, (x, 2.05 + (i % 2) * 0.12, 0.95), C.mat(f'mug_m{i % 6}', mug_cols[i % 6], 0.3), verts=20)
        K.pop_in(mg, round(f0 + (f1 - f0) * (i + 1) / 15), dur=4)
    # her: robe (w1, w2), then tactical (w3) in the same spot
    wife = C.person('Female_Adult_12', 'wife')
    wife.place(WP, 0)
    C.stand(wife, 'clipboard', head=(0, -22, 0))         # head down over the pills
    C.key_pose(wife, 1)
    def olive(nt, sock, ti):
        mx = nt.nodes.new('ShaderNodeMix')
        mx.data_type = 'RGBA'
        mx.blend_type = 'MULTIPLY'
        mx.inputs['Factor'].default_value = 1.0
        mx.inputs[7].default_value = (0.62, 0.72, 0.42, 1)        # the grey ACU pattern pushed toward woodland olive
        nt.links.new(sock, mx.inputs[6])
        return mx.outputs[2]
    op = C.person('Military_Female_01', 'wife_ops', tint={'body': olive, 'equipment': olive, 'helmet': olive})
    op.place(WP, 0)
    C.stand(op, 'down', head=(0, -12, 0))
    C.key_pose(op, 1)
    # helmet, goggles, radio on the operator
    bpy.context.view_layer.update()
    hd = zach._world_head(op.rig, 'Bip01 Head')
    eye = (zach._world_head(op.rig, 'Bip01 LEye') + zach._world_head(op.rig, 'Bip01 REye')) / 2 \
        if op.rig.pose.bones.get('Bip01 LEye') else hd + Vector((0, 0.09, 0.08))
    holder = C.link(bpy.data.objects.new('ops_nvg_holder', None))
    holder.location = hd + Vector((0, 0.11, 0.17))
    C.attach(holder, op, 'Bip01 Head')
    mount = C.link(bpy.data.objects.new('ops_nvg', None))       # flips about the holder's X (world X at attach time)
    mount.parent = holder
    green = K.emis('nvg_green', (0.2, 1.0, 0.25), 0.0)
    for dx in (-0.032, 0.032):
        t = C.cyl(f'ops_tube{dx}', 0.018, 0.07, (dx, 0.03, -0.06), C.mat('ops_black', (0.02, 0.02, 0.02), 0.4), rot=(90, 0, 0), verts=16)
        t.parent = mount
        g = C.disc(f'ops_lens{dx}', 0.016, (dx, 0.066, -0.06), green, rot=(-90, 0, 0), seg=16)
        g.parent = mount
    C.box('ops_arm', (0.03, 0.05, 0.08), (0, 0.0, -0.02), C.mat('ops_black', (0.02, 0.02, 0.02), 0.4)).parent = mount
    g3 = w['w3']['f0']
    # the goggles flip down from up on the helmet, then glow
    K.keys(mount, 'rotation_euler', [(1, (math.radians(80), 0, 0)), (g3 + 10, (math.radians(80), 0, 0)),
                                     (g3 + 16, (0, 0, 0))])
    gs = green.node_tree.nodes['Emission'].inputs['Strength'] if 'Emission' in green.node_tree.nodes else \
        green.node_tree.nodes['Principled BSDF'].inputs['Emission Strength']
    K.key_socket(gs, [(1, 0.0), (g3 + 16, 0.0), (g3 + 18, 25.0)])
    glow = C.point('nvg_light', eye + Vector((0, 0.35, 0)), 0.0, (0.25, 1.0, 0.3), radius=0.05)
    K.keys(glow.data, 'energy', [(1, 0.0), (g3 + 16, 0.0), (g3 + 18, 60.0)])
    K.keys(pend.data, 'energy', [(1, 70.0), (g3 + 16, 70.0), (g3 + 20, 12.0)])
    radio = C.box('ops_radio', (0.05, 0.03, 0.12), (0, 0, 0), C.mat('ops_black', (0.02, 0.02, 0.02), 0.4))
    radio.location = zach._world_head(op.rig, 'Bip01 L Clavicle') + Vector((0.12, 0.02, -0.02))
    C.cyl('ops_antenna', 0.004, 0.2, (0, 0, 0.16), C.mat('ops_black', (0.02, 0.02, 0.02), 0.4)).parent = radio
    led = C.sphere('ops_led', 0.006, (0, -0.016, 0.04), K.emis('ops_red', (1.0, 0.05, 0.02), 30.0))
    led.parent = radio
    C.attach(radio, op, 'Bip01 L Clavicle')
    blinks = [(1, (0, 0, 0))]
    for f in range(g3, w['w3']['f1'] + 4, 12):
        blinks += [(f, (1, 1, 1)), (f + 5, (0, 0, 0))]
    K.keys(led, 'scale', blinks, interp='CONSTANT')
    C.key_vis(wife.root, [(1, w['w2']['f1'] + 1)])
    C.key_vis(op.root, [(w['w3']['f0'], w['w3']['f1'] + 4)])
    actors = {'wife': wife, 'ops': op}
    specs = {
        'w1': dict(subject='wife', size='MS', angle=10, bearing=158, lens=32, frame=(0.12, 0.1), fstop=2.8, mood='night',
                   light=0.12, key_side=1),
        'w2': dict(subject='wife', size='WS', angle=6, bearing=176, lens=24, frame=(0, 0.05), fstop=5.6, mood='night',
                   light=0.08, key_side=1),
        'w3': dict(subject='ops', size='MS', angle=4, bearing=140, move='push', amount=0.3, lens=30, frame=(0.1, 0.08), fstop=2.8,
                   mood='night', light=0.1, key_side=-1, ease='inout'),
    }
    C.build_cameras('kitchen', actors, specs, shake=0.15)
    C.shot_lights('kitchen', actors, specs, mood='night', power=0.12, key_side=1)
