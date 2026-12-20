"""The clean room (film 3, gown look: light-blue gown top, surgical cap). A new surgical machine, nothing like film 1's:
a tall white column with a boom and a head ringed with blue camera eyes, a tool that hangs from a pivot. A white
corridor outside with a deli-counter ticket sign. A recovery bay off to the side.
c1  "The surgeon is a robot."  the corridor doors slide apart; the ceiling banks clunk on one by one; the machine.
c2  "Zach is patient #22."  the NOW SERVING sign flips 21 -> 22 above him (ding).
c3  "So the robot has practiced."  21 tally marks on its flank; it twirls its drill like a gunslinger and holsters it.
c4  "The only one sweating is the guy who presses start."  a tech in a bunny suit, sweat running down his face,
    his trembling finger over a huge red START button.
c5  "He rolls in a man."  Zach rolls in through a red laser scan curtain.
c6  "He rolls out a cyborg."  out of the doors through fog, hard backlight, eyes lit.
c7  "A day later, he's using his phone."  the recovery bay: the phone on his mount, apps flying.
c8  "No hands."  his hands still in his lap; the phone behind keeps going.
c9  "Doctors gave him a disease with no cure."  the bay's wall screen: 404, CURE NOT FOUND.
c10 "So he got a firmware update."  a holo progress bar over his head fills to 100%, his eyes flash."""
import math

import bpy
from mathutils import Vector

import common as C
import f3kit as K

RX = 30.0          # the recovery bay sits off to the side


def build():
    C.world_color((0.0, 0.0, 0.0), 0.0)
    sh = {s['id']: s for s in C.shots_for('clean')}
    c = sh
    white = C.mat('cr_white', (0.86, 0.88, 0.9), 0.35)
    wall = C.mat('cr_wall', (0.5, 0.53, 0.56), 0.5)
    floor = C.mat('cr_floor', (0.32, 0.34, 0.36), 0.12)
    # theatre (y -1..7) and corridor (y -7..-1), one shell, a dividing wall with sliding doors at y = -1
    C.room('cr', 8.0, 14.0, 3.6, wall, floor, C.mat('cr_ceil', (0.3, 0.32, 0.34), 0.6))
    C.box('cr_div_l', (3.0, 0.2, 3.6), (-2.5, -1.0, 1.8), wall)
    C.box('cr_div_r', (3.0, 0.2, 3.6), (2.5, -1.0, 1.8), wall)
    C.box('cr_div_top', (2.0, 0.2, 1.0), (0, -1.0, 3.1), wall)
    glass = C.mat('cr_glass', (0.6, 0.7, 0.75), 0.05, metal=0.0)
    doors = []
    for sx in (-1, 1):
        d = C.box(f'cr_door{sx}', (1.0, 0.06, 2.6), (0.5 * sx, -1.0, 1.3), white, bevel=0.01)
        C.box(f'cr_door_win{sx}', (0.5, 0.07, 0.4), (0, 0, 0.5), glass).parent = d
        C.box(f'cr_door_stripe{sx}', (1.0, 0.07, 0.06), (0, 0, -0.2), K.emis('cr_cyan', (0.1, 0.8, 1.0), 4.0)).parent = d
        doors.append((d, sx))

    def door_keys(frames):
        for d, sx in doors:
            for f, u in frames:
                d.location.x = 0.5 * sx + 0.95 * sx * u
                d.keyframe_insert('location', index=0, frame=f)
    door_keys([(1, 0.0), (c['c1']['f0'] + 4, 0.0), (c['c1']['f0'] + 16, 1.0), (c['c4']['f1'], 1.0), (c['c5']['f0'], 1.0),
               (c['c6']['f0'], 0.0), (c['c6']['f0'] + 10, 1.0)])
    # ceiling banks: three rows of hex-ish panels that clunk on in c1
    banks = []
    for row in range(3):
        m = K.emis(f'cr_bank{row}', (0.92, 0.97, 1.0), 0.0)
        y = 1.0 + row * 2.0
        for i in range(4):
            C.cyl(f'cr_panel{row}_{i}', 0.4, 0.04, (-2.7 + i * 1.8, y, 3.57), m, verts=6)
        lt = C.area(f'cr_banklight{row}', (0, y, 3.45), (0, y, 0), 4.0, 0.0, (0.92, 0.97, 1.0), size_y=0.8)
        on = c['c1']['f0'] + 14 + row * 6
        K.key_socket(m.node_tree.nodes['Emission'].inputs['Strength'], [(1, 0.0), (on - 1, 0.0), (on, 3.0)], 'CONSTANT')
        K.keys(lt.data, 'energy', [(1, 0.0), (on - 1, 0.0), (on, 70.0)], 'CONSTANT')
    # corridor light (always on), cool
    for y in (-2.5, -5.0):
        C.cyl(f'cr_cpanel{y}', 0.5, 0.04, (0, y, 3.57), K.emis('cr_cpanel', (0.85, 0.92, 1.0), 6.0), verts=6)
        cl = C.area(f'cr_clight{y}', (0, y, 3.45), (0, y, 0), 1.6, 110.0, (0.85, 0.92, 1.0))
        K.keys(cl.data, 'energy', [(1, 110.0), (c['c6']['f0'] - 1, 110.0), (c['c6']['f0'], 6.0), (c['c6']['f1'], 6.0), (c['c6']['f1'] + 1, 110.0)], 'CONSTANT')
    # the machine
    RY = 4.4
    C.cyl('rb_base', 0.55, 0.22, (0, RY + 0.6, 0.11), white, verts=48)
    col = C.box('rb_column', (0.55, 0.55, 2.3), (0, RY + 0.6, 1.36), white, bevel=0.06)
    C.box('rb_stripe', (0.56, 0.56, 0.05), (0, RY + 0.6, 2.1), K.emis('cr_cyan', (0.1, 0.8, 1.0), 4.0))
    C.box('rb_boom', (0.32, 1.7, 0.3), (0, RY - 0.1, 2.45), white, bevel=0.05)
    head = C.box('rb_head', (0.42, 0.42, 0.36), (0, RY - 0.85, 2.2), white, bevel=0.08)
    C.box('rb_visor', (0.34, 0.02, 0.12), (0, RY - 1.07, 2.25), C.mat('rb_black', (0.01, 0.01, 0.012), 0.1))
    for i in range(6):
        a = math.radians(-60 + i * 24)
        C.sphere(f'rb_eye{i}', 0.018, (0.14 * math.sin(a), RY - 1.08, 2.25 + 0.03 * math.cos(a)), K.emis('rb_eyes', (0.2, 0.7, 1.0), 12.0),
                 seg=12)
    pivot = C.link(bpy.data.objects.new('rb_pivot', None))
    pivot.location = (0, RY - 0.85, 2.0)
    steel = C.mat('rb_steel', (0.75, 0.76, 0.78), 0.18, metal=1.0)
    tool = C.cyl('rb_tool', 0.05, 0.22, (0, 0, -0.12), steel)
    bpy.ops.mesh.primitive_cone_add(vertices=16, radius1=0.02, depth=0.14, location=(0, 0, -0.3), rotation=(math.pi, 0, 0))
    bit = bpy.context.active_object
    bit.name = 'rb_bit'
    bit.data.materials.append(steel)
    for o in (tool, bit):
        o.parent = pivot
    # gunslinger twirl in c3: three fast spins about the boom's side axis, then holster
    t0 = c['c3']['f0'] + 22
    K.keys(pivot, 'rotation_euler', [(1, (0, 0, 0)), (t0, (0, 0, 0)), (t0 + 16, (math.radians(3 * 360), 0, 0)),
                                     (t0 + 20, (math.radians(3 * 360 + 12), 0, 0)), (t0 + 24, (math.radians(3 * 360), 0, 0))])
    # 21 tally marks on the column's front face
    ink = C.mat('rb_ink', (0.02, 0.02, 0.02), 0.6)
    face_y = RY + 0.6 - 0.28
    for g in range(5):
        n = 5 if g < 4 else 1
        gx = -0.2 + (g % 3) * 0.17
        gz = 1.55 - (g // 3) * 0.3
        for k in range(min(n, 4)):
            C.box(f'tally{g}_{k}', (0.012, 0.004, 0.2), (gx + k * 0.03, face_y, gz), ink)
        if n == 5:
            C.box(f'tally{g}_x', (0.012, 0.004, 0.24), (gx + 0.045, face_y - 0.002, gz), ink, rot=(0, 62, 0))
    tally_c = Vector((-0.05, face_y, 1.42))
    # the patient pod under the head
    C.box('cr_pod', (0.8, 2.1, 0.12), (0, RY - 0.85, 0.85), white, bevel=0.05)
    C.box('cr_pod_base', (0.4, 1.0, 0.8), (0, RY - 0.85, 0.4), white, bevel=0.05)
    # the laser scan curtain inside the doors (c5)
    laser = K.emis('cr_laser', (1.0, 0.02, 0.02), 10.0)
    lz = []
    for i in range(14):
        lz.append(C.box(f'cr_laser{i}', (2.0, 0.004, 0.004), (0, -0.7, 0.2 + i * 0.14), laser))
    for o in lz:
        o['cine_ignore'] = True
        C.key_vis(o, [(c['c5']['f0'], c['c5']['f1'])])
    C.box('cr_scanframe_l', (0.08, 0.08, 2.4), (-1.0, -0.7, 1.2), white)
    C.box('cr_scanframe_r', (0.08, 0.08, 2.4), (1.0, -0.7, 1.2), white)
    # c6 fog in the theatre and a hard backlight through the doors
    fog = C.box('cr_fog', (6.0, 4.0, 3.0), (0, 1.5, 1.5), None)
    fm = bpy.data.materials.new('cr_fog_m')
    fm.use_nodes = True
    nt = fm.node_tree
    nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    vs = nt.nodes.new('ShaderNodeVolumeScatter')
    vs.inputs['Density'].default_value = 0.015
    nt.links.new(vs.outputs[0], out.inputs['Volume'])
    fog.data.materials.append(fm)
    fog['cine_ignore'] = True
    C.key_vis(fog, [(c['c6']['f0'], c['c6']['f1'])])
    back = C.area('cr_backlight', (0, 3.0, 1.6), (0, -3, 1.2), 1.5, 0.0, (0.75, 0.9, 1.0))
    K.keys(back.data, 'energy', [(1, 0.0), (c['c6']['f0'] - 1, 0.0), (c['c6']['f0'], 800.0), (c['c6']['f1'], 800.0),
                                 (c['c6']['f1'] + 1, 0.0)], 'CONSTANT')
    # corridor: the deli ticket sign on the left wall, chairs
    sign = K.screen_seq('cr_deli', 0.8, 0.4, (-3.955, -4.2, 2.45), [(1, K.T('f3_deli_21.png')), (c['c2']['f0'] + 16, K.T('f3_deli_22.png'))],
                        rot=(90, 0, -90), emit=2.0)
    C.box('cr_deli_box', (0.06, 0.86, 0.46), (-3.99, -4.2, 2.45), C.mat('rb_black', (0.01, 0.01, 0.012), 0.1))
    sign_c = Vector((-3.9, -4.2, 2.45))
    for i in range(3):
        C.box(f'cr_wchair{i}', (0.5, 0.5, 0.45), (-3.6, -5.6 + i * 0.6, 0.225), C.mat('cr_seat', (0.15, 0.5, 0.7), 0.5), bevel=0.03)
    # START console and the tech in a bunny suit
    C.box('cr_console', (0.9, 0.6, 1.0), (2.6, 2.5, 0.5), white, bevel=0.04)
    C.cyl('cr_start_ring', 0.16, 0.06, (2.6, 2.4, 1.03), C.mat('rb_black', (0.01, 0.01, 0.012), 0.1))
    btn = C.cyl('cr_start', 0.13, 0.08, (2.6, 2.4, 1.07), C.mat('cr_red', (0.8, 0.02, 0.02), 0.25, emit=(1, 0.05, 0.03),
                                                                  emit_strength=1.5))
    C.text('cr_start_lbl', 'START', (2.6, 2.4, 1.115), 0.06, C.mat('cr_lblm', (1, 1, 1), 0.4), rot=(0, 0, 180),
           font=C.font('Anton-Regular.ttf'))
    btn_c = Vector((2.6, 2.4, 1.1))
    tech = C.person('Medical_Male_03', 'tech')
    tech.place((2.6, 1.75), 0)
    C.stand(tech, 'point', head=(0, 28, 0))
    K.shell(tech, 'bunny', (0.93, 0.94, 0.96), thick=1.4)
    bpy.context.view_layer.update()
    import zach
    te = (zach._world_head(tech.rig, 'Bip01 LEye') + zach._world_head(tech.rig, 'Bip01 REye')) / 2
    fwd = Vector((0, 1, 0))
    hood = C.sphere('bunny_hood', 0.135, te + Vector((0, -0.04, 0.02)), C.mat('bunny_m', (0.93, 0.94, 0.96), 0.55))
    hood.scale = (1.0, 1.05, 1.15)
    visor = C.sphere('bunny_visor', 0.12, te + fwd * 0.045 + Vector((0, 0, -0.01)),
                     C.mat('bunny_visor_m', (0.85, 0.9, 1.0), 0.03, metal=0.0, coat=1.0))
    visor.scale = (0.85, 0.5, 0.55)
    vb = visor.data.materials[0].node_tree.nodes['Principled BSDF']
    vb.inputs['Alpha'].default_value = 0.12
    visor.data.materials[0].blend_method = 'BLEND'
    visor.visible_shadow = False
    for o in (hood, visor):
        C.bone_parent(o, tech.rig, 'Bip01 Head', o.matrix_world.copy())
        o.hide_render = True     # stills: the visor floated beside the turned head and the hood never showed
    # the hood is cut away in front so the face shows through the visor
    hood_cut = hood.modifiers.new('cut', 'BOOLEAN')
    cutter = C.box('bunny_cutter', (0.2, 0.2, 0.14), te + fwd * 0.12 + Vector((0, 0, -0.01)), None)
    cutter.display_type = 'WIRE'
    cutter.hide_render = True
    C.bone_parent(cutter, tech.rig, 'Bip01 Head', cutter.matrix_world.copy())
    hood_cut.object = cutter
    hood_cut.operation = 'DIFFERENCE'
    # sweat: drops run down his forehead and temple, more and more
    drop_m = C.mat('sweat_m', (0.9, 0.95, 1.0), 0.02)
    drop_m.node_tree.nodes['Principled BSDF'].inputs['Transmission Weight'].default_value = 0.9
    import random
    rnd = random.Random(14)
    for i in range(9):
        x = rnd.uniform(-0.05, 0.05)
        p0 = te + Vector((x, 0.06 + 0.01 * rnd.random(), 0.05 + rnd.uniform(0, 0.03)))
        dr = C.sphere(f'sweat{i}', 0.014, p0, drop_m, seg=10)
        dr.scale = (0.8, 0.6, 1.4)
        f0 = c['c4']['f0'] + 6 + i * 9
        K.keys(dr, 'location', [(f0, p0), (f0 + 26, p0 + Vector((0, 0.005, -0.09)))])
        C.key_vis(dr, [(f0, f0 + 26)], scale=(0.8, 0.6, 1.4))
        dr['cine_ignore'] = True
    # cartoon escalation: sweat spurts from his temples in arcs, and a puddle spreads round his boots
    spurt_m = K.emis('spurt_m', (0.45, 0.75, 1.0), 0.6)     # a touch of glow so the drops read against the white suit
    for side in (-1, 1):
        src = te + Vector((side * 0.075, 0.02, 0.03))
        for i in range(16):
            f0 = c['c4']['f0'] + 30 + i * 4
            out = Vector((side * rnd.uniform(0.12, 0.25), rnd.uniform(-0.05, 0.1), 0))
            dr = C.sphere(f'spurt{side}{i}', 0.016, src, spurt_m, seg=8)
            K.keys(dr, 'location', [(f0, src), (f0 + 5, src + out * 0.6 + Vector((0, 0, 0.05))), (f0 + 12, src + out + Vector((0, 0, -0.35)))])
            C.key_vis(dr, [(f0, f0 + 12)], scale=(1, 1, 1))
            dr['cine_ignore'] = True
    feet = tech.root.location.copy()
    pud = C.disc('sweat_puddle', 0.5, (feet.x, feet.y, 0.004), C.mat('puddle_m', (0.2, 0.32, 0.5), 0.02, metal=0.6))
    K.keys(pud, 'scale', [(1, (0.01, 0.01, 1)), (c['c4']['f0'] + 20, (0.01, 0.01, 1)), (c['c4']['f1'], (1.6, 1.2, 1))])
    pud['cine_ignore'] = True
    # the finger trembles over the button (the whole arm, a few mm)
    for k, f in enumerate(range(c['c4']['f0'], c['c4']['f1'] + 1, 2)):
        tech.root.location = (2.6 + (0.003 if k % 2 else -0.003), 1.75 + 0.002 * (k % 3), 0)
        tech.root.keyframe_insert('location', frame=f)

    # Zach: corridor (c2), rolls in (c5), rolls out (c6); then the recovery bay (c7-c10)
    z = C.zach_actor('gown')
    K.zpose(z, 1, head=(0, 2, 0), smile=0.3)
    z.key_place(1, (-2.9, -4.4), 95)
    z.key_place(c['c4']['f1'], (-2.9, -4.4), 95)
    z.key_place(c['c5']['f0'], (0.0, -3.2), 0)
    z.key_place(c['c5']['f1'], (0.0, 0.2), 0)
    z.key_place(c['c6']['f0'], (0.0, 1.2), 180)
    z.key_place(c['c6']['f1'], (0.0, -2.6), 180)
    z.key_place(c['c7']['f0'], (RX, 0.0), 180)
    C.hold_interp(z.root, 'LINEAR')
    for fc in z.root.animation_data.action.fcurves:
        for k in fc.keyframe_points:
            if k.co.x in (c['c5']['f0'], c['c6']['f0'], c['c7']['f0']):
                k.interpolation = 'CONSTANT'
    K.zpose(z, c['c2']['f0'], head=(0, 2, 0), smile=0.3)
    K.zpose(z, c['c2']['f0'] + 16, head=(-20, -14, 0), smile=0.3, brows=0.4)     # looks up at the sign
    K.zpose(z, c['c2']['f1'], head=(-20, -14, 0), smile=0.6, brows=0.2)
    K.zpose(z, c['c5']['f0'], head=(0, 0, 0), smile=0.2, hands='joystick')
    K.zpose(z, c['c6']['f0'], head=(0, -3, 0), smile=0.1, hands='joystick')
    K.zpose(z, c['c6']['f1'], head=(0, -4, 0), smile=0.25, hands='joystick')
    K.zpose(z, c['c7']['f0'], head=(-14, 8, 0), smile=0.7)
    K.zpose(z, c['c8']['f1'], head=(-14, 9, 0), smile=0.8)
    K.zpose(z, c['c9']['f0'], head=(24, -4, 0), smile=0.0, brows=-0.2)
    K.zpose(z, c['c9']['f1'], head=(24, -4, 0), smile=0.0, brows=-0.3)
    K.zpose(z, c['c10']['f0'], head=(0, -2, 0), smile=0.3)
    K.zpose(z, c['c10']['f0'] + 40, head=(0, -6, 0), smile=0.9, brows=0.3)
    K.zpose(z, c['c10']['f1'], head=(0, -6, 0), smile=0.9, brows=0.3)
    C.glow_eyes(z, [(1, 0.0), (c['c6']['f0'] + 10, 0.0), (c['c6']['f0'] + 18, 1.0), (c['c6']['f1'], 1.0), (c['c6']['f1'] + 1, 0.0),
                    (c['c10']['f0'] + 44, 0.0), (c['c10']['f0'] + 46, 1.4), (c['c10']['f1'], 1.0)])
    # the recovery bay: curtain, monitor, balloons, the wall screen
    C.plane('rb_floor', 6, 6, (RX, 0, 0.001), C.mat('rbay_floor', (0.6, 0.62, 0.62), 0.3))
    C.plane('rb_wall_back', 6, 3, (RX, 1.6, 1.5), C.mat('rbay_wall', (0.78, 0.82, 0.8), 0.7), rot=(90, 0, 180))
    C.plane('rb_wall_front', 6, 3, (RX, -3.0, 1.5), C.mat('rbay_wall', (0.78, 0.82, 0.8), 0.7), rot=(90, 0, 0))
    C.plane('rb_wall_side', 6, 3, (RX + 2.2, 0, 1.5), C.mat('rbay_wall', (0.78, 0.82, 0.8), 0.7), rot=(90, 0, -90))
    C.plane('rb_ceil', 6, 6, (RX, 0, 3.0), C.mat('rbay_ceil', (0.9, 0.9, 0.9), 0.8), rot=(180, 0, 0))
    cur = C.mat('rbay_curtain', (0.3, 0.55, 0.6), 0.9)
    for i in range(12):
        C.box(f'rb_curtain{i}', (0.18, 0.06, 2.4), (RX - 2.0 + 0.002 * i, -2.0 + i * 0.3, 1.3), cur, rot=(0, 0, 25 * (i % 2)))
    wscr = C.box('rb_tv_frame', (1.2, 0.05, 0.7), (RX + 2.17, -0.2, 1.65), C.mat('rb_black', (0.01, 0.01, 0.012), 0.1), rot=(0, 0, 90))
    K.screen('rb_tv', 1.14, 0.64, (RX + 2.14, -0.2, 1.65), K.T('f3_cure404.png'), rot=(90, 0, 90), emit=1.4)
    tv_c = Vector((RX + 2.14, -0.2, 1.65))
    for i, col in enumerate(((0.9, 0.2, 0.3), (0.2, 0.5, 0.9), (0.95, 0.8, 0.2))):
        C.sphere(f'rb_balloon{i}', 0.16, (RX - 1.0 + i * 0.3, 1.2, 2.3 + 0.12 * i), C.mat(f'rbay_bal{i}', col, 0.2, coat=1.0))
        C.cyl(f'rb_string{i}', 0.002, 1.3, (RX - 1.0 + i * 0.3, 1.2, 1.5 + 0.12 * i), C.mat('rbay_str', (0.9, 0.9, 0.9), 0.5))
    C.area('rb_window', (RX - 1.5, 1.4, 2.0), (RX, -0.3, 1.0), 2.0, 300.0, (1.0, 0.95, 0.88))
    # phone on the mount: apps flying (the screen swaps every few frames between two states)
    dev = bpy.data.objects['permobil_device']
    ph = C.plane('rb_phone', 0.074, 0.15, (0, 0, 0), None)
    ph.parent = dev
    bpy.context.view_layer.update()
    dm = dev.matrix_world.copy()
    ny = (dm.to_3x3() @ Vector((0, 1, 0))).normalized()
    zeye = zach._world_head(z.rig, 'Bip01 LEye')
    toward = 1 if ny.dot(zeye - dm.translation) > 0 else -1
    ph.location = (0, 0.0062 * toward, 0)
    ph.rotation_euler = (math.radians(-90 * toward), math.pi, 0)   # spin about the normal: the screen read upside down
    m = bpy.data.materials.new('rb_phone_m')
    m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (0, 0, 0, 1)
    b.inputs['Emission Strength'].default_value = 1.5
    K.swap_image(m, [(1, K.T('f3_phone_apps.png')), (c['c7']['f0'] + 20, K.T('f3_laptop.png')),
                     (c['c8']['f0'] + 10, K.T('f3_phone_apps.png')), (c['c8']['f0'] + 28, K.T('f3_laptop.png'))])
    ph.data.materials.append(m)
    bpy.context.view_layer.update()
    # the firmware bar (c10): a frame graphic and a fill that grows, floating over his head
    hz = Vector((RX, -0.05, 1.56))
    fwp = C.plane('fw_frame', 0.8, 0.21, hz + Vector((0, -0.05, 0.0)), K.alpha_img('fw_m', K.T('f3_firmware.png'), emit=3.0),
                  rot=(90, 0, 0))
    fill = C.box('fw_fill', (1.0, 0.004, 0.064), (0, 0, 0), K.emis('fw_fillm', (0.4, 0.9, 1.0), 6.0))
    for v in fill.data.vertices:
        v.co.x += 0.5
    fill.location = hz + Vector((-0.36, -0.052, -0.037))
    fb = c['c10']['f0']
    K.keys(fill, 'scale', [(1, (0.001, 1, 1)), (fb + 6, (0.001, 1, 1)), (fb + 18, (0.22, 1, 1)), (fb + 26, (0.5, 1, 1)),
                           (fb + 34, (0.5, 1, 1)), (fb + 42, (0.72, 1, 1))])
    for o in (fwp, fill):
        o.visible_shadow = False
        o['cine_ignore'] = True
    C.key_vis(fwp, [(fb + 2, c['c10']['f1'])])
    K.keys(fill, 'scale', [(fb + 50, (1.0, 1, 1))])           # 100 %
    bpy.context.scene.frame_set(c['c7']['f0'] + 1)
    bpy.context.view_layer.update()
    pc = ph.matrix_world.translation.copy()
    pn = (ph.matrix_world.to_3x3() @ Vector((0, 0, 1))).normalized()
    actors = {'zach': z, 'tech': tech}
    C.PROPS['robot'] = ((0, RY - 0.85, 0), 180)
    specs = {
        'c1': dict(subject='zach', cam_at=(0.3, -5.2, 1.3), cam_at1=(0.25, 0.4, 1.2), look_at=(0, RY - 0.6, 1.9), lens=26,
                   frame=(0, 0), fstop=8, nolights=True, ease='in'),
        'c2': dict(subject='zach', cam_at=(-1.2, -6.2, 0.9), cam_at1=(-1.35, -5.9, 0.95), look_at=tuple(sign_c + Vector((0.2, -0.1, -0.7))),
                   lens=24, frame=(0, 0), fstop=5.6, mood='day', light=0.3, light_at=(-2.9, -4.4, 0), key_side=1),
        'c3': dict(subject='zach', cam_at=tuple(tally_c + Vector((0.35, -1.0, -0.15))), cam_at1=tuple(tally_c + Vector((0.3, -1.6, 0.25))),
                   look_at=tuple(tally_c + Vector((0, -0.4, 0.35))), lens=26, frame=(0, 0), fstop=4.0, nolights=True),
        'c4': dict(subject='tech', look_at=tuple(te + Vector((0, 0.05, -0.12))), look_at1=tuple(te + Vector((0, 0.1, -0.75))),
                   pan=(0.45, 1.0), cam_at=tuple(te + Vector((-0.2, 0.55, -0.08))), cam_at1=tuple(te + Vector((-0.8, 2.2, -0.35))),
                   lens=30, frame=(0, 0), fstop=4.0, mood='day', ease='inout',
                   light=0.25, light_at=(2.6, 1.75, 0), key_side=-1),
        'c5': dict(subject='zach', cam_at=(1.7, -2.6, 1.15), cam_at1=(1.45, -2.2, 1.15), look_at=(0, -0.9, 1.0), lens=24, frame=(0, 0),
                   fstop=5.6, mood='day', light=0.3, light_at=(0, -1, 0), key_side=-1, ignore=tuple(f'cr_laser{i}' for i in range(14))),
        'c6': dict(subject='zach', size='MLS', angle='worm', bearing=0, move='static', lens=28, frame=(0, 0.25), fstop=2.8,
                   mood='night', light=0.15, key_side=1, ignore=('cr_fog',)),
        'c7': dict(subject='zach', look_at=tuple(pc), cam_at=tuple(pc + Vector((-0.07, 0.42, 0.24))), cam_at1=tuple(pc + Vector((-0.05, 0.34, 0.19))),
                   lens=32, frame=(0, 0.1), fstop=2.8, focus=0.42, mood='day', light=0.3, light_at=(RX, 0, 0), key_side=-1),
        'c8': dict(subject='zach', look_at=tuple((Vector((RX, -0.42, 0.66)) + pc) / 2), cam_at=(RX + 0.6, -1.25, 0.8), cam_at1=(RX + 0.55, -1.15, 0.8),
                   lens=32, frame=(0, 0), fstop=2.8, focus=0.95, mood='day', light=0.25,
                   light_at=(RX, 0, 0), key_side=-1),
        'c9': dict(subject='zach', cam_at=(RX - 1.5, -1.9, 1.35), cam_at1=(RX - 1.35, -1.8, 1.35), look_at=tuple(tv_c * 0.35 + Vector((RX, 0, 1.25)) * 0.65),
                   lens=24, frame=(0, 0), fstop=5.6, mood='day', light=0.3, light_at=(RX, 0, 0), key_side=-1),
        'c10': dict(subject='zach', size='MS', angle=-4, bearing=0, move='push', amount=0.15, lens=24, frame=(0, -0.2), fstop=2.8,
                    mood='day', light=0.35, key_side=1, ignore=('fw_frame', 'fw_fill')),
    }
    C.build_cameras('clean', actors, specs, shake=0.25)
    C.shot_lights('clean', actors, specs, mood='day', power=0.35, key_side=-1)
