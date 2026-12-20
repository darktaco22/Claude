"""The call (film 3, agent look: black tee, black cap, shades): a desert at night, two black SUVs with their headlights
on a white pop-up tent: VOLUNTEERS. A line of hopefuls waits. Inside, a hologram table explains the procedure.
r1  "They need volunteers."  wide: the tent in the headlights, the line, agents by the SUVs.
r2  "A robot drills into your skull."  the hologram: a glowing drill spins up and moves in on a head.
r3  "And puts a computer in your brain."  the chip slides into the holo head.
r4  "Most people hear that and run screaming."  in the tent a drill robot spins up over a demo chair; the guy in it
    screams and bolts out past the lens, the line explodes in every direction, a folding chair goes over; the camera pans
    with him and lands on Zach, parked at the end of the now empty line in shades with a giant soda, chilling.
r5  "Fuck it. Drill me."  Zach rolls through the dust toward the drill chair, slow-mo, shades on.
r6  (beat) an agent's SUV door slams shut across the lens (-> black)."""
import math
import random

import bpy
from mathutils import Vector

import common as C
import f3kit as K


def suv(name, loc, heading, door=False):
    root = C.link(bpy.data.objects.new(name, None))
    paint = C.mat('suv_paint', (0.01, 0.01, 0.012), 0.15, metal=0.6, coat=1.0)
    glass = C.mat('suv_glass', (0.01, 0.012, 0.015), 0.05, metal=0.2)
    tire = C.mat('suv_tire', (0.02, 0.02, 0.02), 0.8)
    chrome = C.mat('suv_chrome', (0.7, 0.7, 0.72), 0.15, metal=1.0)
    parts = [C.box(f'{name}_body', (2.0, 4.9, 0.95), (0, 0, 0.85), paint, bevel=0.08),
             C.box(f'{name}_cabin', (1.9, 2.9, 0.75), (0, 0.35, 1.68), paint, bevel=0.08),
             C.box(f'{name}_glass', (1.92, 2.7, 0.55), (0, 0.35, 1.7), glass, bevel=0.06),
             C.box(f'{name}_grille', (1.4, 0.05, 0.4), (0, -2.46, 0.95), chrome, bevel=0.02)]
    for sx in (-0.95, 0.95):
        for sy in (-1.55, 1.6):
            parts.append(C.cyl(f'{name}_wheel{sx}{sy}', 0.42, 0.32, (sx, sy, 0.42), tire, rot=(0, 90, 0)))
    hl = K.emis('suv_head', (1.0, 0.95, 0.85), 30.0)
    for sx in (-0.7, 0.7):
        parts.append(C.box(f'{name}_hl{sx}', (0.36, 0.05, 0.14), (sx, -2.46, 1.12), hl))
        lt = C.area(f'{name}_beam{sx}', (sx, -2.6, 1.1), (sx * 1.3, -12, 0.2), 0.3, 550.0, (1.0, 0.95, 0.85))
        lt.data.spread = math.radians(40)
        parts.append(lt)
    for p in parts:
        p.parent = root
    hinge = None
    if door:                    # the driver's door, hinged at its front edge, standing open
        hinge = C.link(bpy.data.objects.new(f'{name}_hinge', None))
        hinge.parent = root
        hinge.location = (1.0, -0.55, 0.9)        # passenger side (faces the camp)
        dr = C.box(f'{name}_door', (0.06, 1.15, 1.35), (0, 0.575, 0.35), paint, bevel=0.03)
        dr.parent = hinge
        dw = C.box(f'{name}_dwin', (0.07, 0.9, 0.5), (0, 0.55, 0.75), glass, bevel=0.03)
        dw.parent = hinge
    root.location = (loc[0], loc[1], 0.0)
    root.rotation_euler = (0, 0, math.radians(180 - heading))
    return root, hinge


def build():
    C.world_hdri('qwantani_night_puresky', 0.35, rot_deg=40)
    C.sun(0.25, (40, 0, 140), (0.6, 0.7, 1.0), 2.0)
    sh = {s['id']: s for s in C.shots_for('recruit')}
    r = sh
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=120, y_subdivisions=120, size=140, location=(0, 0, 0))
    g = bpy.context.active_object
    g.name = 'desert'
    g.data.materials.append(C.mat('sand', (0.42, 0.33, 0.24), 0.95))
    tx = bpy.data.textures.new('dunes', 'CLOUDS')
    tx.noise_scale = 14
    m = g.modifiers.new('dunes', 'DISPLACE')
    m.texture = tx
    m.strength = 1.4
    m.mid_level = 0.75
    m.texture_coords = 'GLOBAL'
    g['cine_ignore'] = True
    # keep the camp flat
    C.cyl('camp_pad', 12.0, 0.2, (0, 0, -0.1), C.mat('sand2', (0.4, 0.31, 0.22), 0.95), verts=48)
    rnd = random.Random(3)
    # the tent: a white pop-up canopy with the sign on its front valance
    white = C.mat('tent_white', (0.9, 0.9, 0.88), 0.7)
    for sx in (-1.5, 1.5):
        for sy in (1.0, 4.0):
            C.cyl(f'tent_leg{sx}{sy}', 0.03, 2.3, (sx, sy, 1.15), C.mat('tent_metal', (0.6, 0.6, 0.62), 0.3, metal=1), verts=8)
    bpy.ops.mesh.primitive_cone_add(vertices=4, radius1=2.2, depth=0.7, location=(0, 2.5, 2.65), rotation=(0, 0, math.radians(45)))
    top = bpy.context.active_object
    top.name = 'tent_top'
    top.data.materials.append(white)
    C.plane('tent_sign', 3.0, 0.42, (0, 0.98, 2.1), C.image_mat('tent_sign_m', K.T('f3_tent_sign.png'), 0.8))
    C.point('tent_bulb', (0, 2.5, 2.2), 45.0, (1.0, 0.85, 0.6), 0.1)
    # the hologram table inside
    C.cyl('holo_table', 0.45, 0.85, (0, 3.0, 0.425), C.mat('holo_tbl', (0.05, 0.05, 0.06), 0.3, metal=0.5))
    C.cyl('holo_emitter', 0.42, 0.02, (0, 3.0, 0.86), K.emis('holo_disc', (0.2, 0.7, 1.0), 1.2))
    holo = K.screen_seq('holo_head', 0.9, 0.9, (0, 3.0, 1.38), [(1, K.T('f3_holo_drill.png')), (r['r3']['f0'], K.T('f3_holo_chip.png'))],
                        emit=2.5)
    hm = bpy.data.materials['holo_head_m']
    hm.blend_method = 'BLEND'
    # black reads as see-through on the hologram: add the emission on top of a transparent base
    nt = hm.node_tree
    b = nt.nodes['Principled BSDF']
    b.inputs['Alpha'].default_value = 0.0
    out = nt.nodes['Material Output']
    em = nt.nodes.new('ShaderNodeEmission')
    tr = nt.nodes.new('ShaderNodeBsdfTransparent')
    add = nt.nodes.new('ShaderNodeAddShader')
    nt.links.new(b.inputs['Emission Color'].links[0].from_socket, em.inputs['Color'])
    em.inputs['Strength'].default_value = 2.5
    nt.links.new(tr.outputs[0], add.inputs[0])
    nt.links.new(em.outputs[0], add.inputs[1])
    nt.links.new(add.outputs[0], out.inputs['Surface'])
    holo.visible_shadow = False
    holo_c = Vector((0, 3.0, 1.38))
    # a holo drill spins up and moves in on the head (r2)
    hb = K.emis('holo_blue', (0.3, 0.8, 1.0), 1.6)
    drill = C.link(bpy.data.objects.new('holo_drill', None))
    body = C.cyl('holo_drill_body', 0.05, 0.22, (0, 0, 0), hb, rot=(0, 90, 0))
    bpy.ops.mesh.primitive_cone_add(vertices=12, radius1=0.035, depth=0.16, location=(-0.19, 0, 0), rotation=(0, math.radians(-90), 0))
    bit = bpy.context.active_object
    bit.name = 'holo_drill_bit'
    bit.data.materials.append(hb)
    for o in (body, bit):
        o.parent = drill
        o.visible_shadow = False
    K.keys(drill, 'location', [(r['r2']['f0'], holo_c + Vector((0.7, -0.05, 0.25))), (r['r2']['f0'] + 24, holo_c + Vector((0.42, -0.05, 0.18))),
                               (r['r2']['f1'], holo_c + Vector((0.18, -0.05, 0.12)))])
    K.keys(drill, 'rotation_euler', [(r['r2']['f0'], (0, 0, 0)), (r['r2']['f1'], (math.radians(40 * 360), 0, 0))])
    C.key_vis(drill, [(r['r2']['f0'], r['r2']['f1'])], scale=(1, 1, 1))
    chip = C.box('holo_chip', (0.06, 0.01, 0.04), (0, 0, 0), K.emis('holo_gold', (1.0, 0.8, 0.2), 6.0))
    K.keys(chip, 'location', [(r['r3']['f0'], holo_c + Vector((0.0, -0.05, 0.75))), (r['r3']['f0'] + 20, holo_c + Vector((0.0, -0.05, 0.12))),
                              (r['r3']['f1'], holo_c + Vector((0.0, -0.05, 0.12)))])
    C.key_vis(chip, [(r['r3']['f0'], r['r3']['f1'])], scale=(1, 1, 1))
    # folding chairs by the line, one goes over in r4
    chair_m = C.mat('fold_chair', (0.25, 0.25, 0.27), 0.4, metal=0.6)
    fc = C.link(bpy.data.objects.new('fold_chair', None))
    for part in (C.box('fc_seat', (0.42, 0.42, 0.03), (0, 0, 0.45), chair_m), C.box('fc_back', (0.42, 0.03, 0.4), (0, 0.2, 0.75), chair_m),
                 C.box('fc_l1', (0.03, 0.03, 0.45), (-0.19, -0.19, 0.22), chair_m), C.box('fc_l2', (0.03, 0.03, 0.45), (0.19, -0.19, 0.22), chair_m),
                 C.box('fc_l3', (0.03, 0.03, 0.9), (-0.19, 0.19, 0.45), chair_m), C.box('fc_l4', (0.03, 0.03, 0.9), (0.19, 0.19, 0.45), chair_m)):
        part.parent = fc
    fc.location = (2.4, 0.2, 0)
    SC = r['r4']['f0'] + 18          # the line scatters once the demo guy screams
    tip = SC + 12
    K.keys(fc, 'rotation_euler', [(tip, (0, 0, 0.3)), (tip + 6, (math.radians(-85), 0, 0.3)), (tip + 8, (math.radians(-80), 0, 0.3)),
                                  (tip + 10, (math.radians(-90), 0, 0.3))])
    # SUVs: one left nose-in on the camp, one right with its driver's door open (r6)
    suv('suv_a', (-5.0, -2.5), 35)
    suvb, hinge = suv('suv_b', (4.5, -4.0), -20, door=True)
    # r6 is shot from inside suv_b: its shell is hidden from the camera, the door is not
    for o in suvb.children:
        if o.type == 'MESH':
            o.visible_camera = False
    bpy.context.view_layer.update()
    door_cam = suvb.matrix_world @ Vector((0.35, 0.05, 1.4))
    slam = r['r6']['f1'] - 7
    K.keys(hinge, 'rotation_euler', [(1, (0, 0, math.radians(-110))), (slam, (0, 0, math.radians(-110))), (slam + 5, (0, 0, 0)),
                                     (slam + 7, (0, 0, math.radians(-3))), (slam + 9, (0, 0, 0))])
    # the volunteers in line, the agents by the SUVs
    vols = []
    cast = ['Male_Adult_03', 'Female_Adult_07', 'Male_Adult_07', 'Female_Adult_11', 'Male_Adult_10']
    for i, av in enumerate(cast):
        v = C.person(av, f'vol{i}')
        x = -1.6 + i * 0.85
        v.key_place(1, (x, 0.0), 0)
        C.stand(v, 'down', head=(rnd.uniform(-15, 15), 0, 0))
        C.key_pose(v, 1)
        C.key_pose(v, SC - 2)
        # r4: arms up, run for it
        C.stand(v, 'cheer', head=(0, -15, 0))
        C.key_pose(v, SC + 2)
        v.key_place(SC, (x, 0.0), 0)
        away = Vector([(-1, 0.35, 0), (-0.6, -1, 0), (0.15, -1, 0), (0.35, -1, 0), (0.25, -1, 0)][i]).normalized()
        hd = math.degrees(math.atan2(away.x, away.y))
        for k in range(1, 16):
            f = SC + k * 4
            p = Vector((x, 0.0, 0)) + away * (k * (0.55 if i == 2 else 0.4))
            v.key_place(f, (p.x, p.y), hd, z=0.06 if k % 2 else 0.0)
        vols.append(v)
    agents = []
    for i, (av, p, h) in enumerate((('Security_Male_01', (-3.6, -1.2), 20), ('Security_Female_01', (2.0, -3.5), -30))):
        a = C.person(av, f'agent{i}', tint=None)
        C.stand(a, 'hips' if i == 0 else 'down')
        a.place(p, h)
        agents.append(a)
    # the lost sneaker, spinning in front of the r4 lens
    shoe = C.link(bpy.data.objects.new('shoe', None))
    for part in (C.box('shoe_sole', (0.1, 0.27, 0.035), (0, 0, 0.018), C.mat('shoe_sole', (0.9, 0.9, 0.9), 0.6), bevel=0.015),
                 C.box('shoe_up', (0.09, 0.2, 0.08), (0, 0.03, 0.07), C.mat('shoe_red', (0.7, 0.05, 0.05), 0.6), bevel=0.03)):
        part.parent = shoe
    shoe.location = (0.3, -6.3, 0.0)
    K.keys(shoe, 'rotation_euler', [(r['r4']['f0'], (0, 0, 0)), (r['r4']['f1'], (0, 0, math.radians(1400)))], 'LINEAR')
    # Zach rolls in through the dust (r5), right into the space the line left
    z = C.zach_actor('agent')
    ZL = (2.75, -0.1)                         # the end of the line: he has been here the whole time
    ZR = (1.25, 1.65)                         # in front of the demo chair
    path = [(1, ZL, 0), (r['r5']['f0'] + 2, ZL, 0), (r['r5']['f1'], ZR, -40), (r['r6']['f1'], ZR, -40)]
    for f, p, h in path:
        z.key_place(f, p, h)
    C.hold_interp(z.root)
    K.zpose(z, 1, head=(-6, 4, 6), smile=0.2, hands='joystick')                  # relaxed: head tipped, a half smile
    K.zpose(z, r['r4']['f0'] + 30, head=(-6, 4, 6), smile=0.2, hands='joystick')
    K.zpose(z, r['r4']['f1'] - 6, head=(-12, 0, 0), smile=0.35, hands='joystick')  # watches the guy run past
    K.zpose(z, r['r5']['f0'], head=(0, -4, 0), smile=0.15, hands='joystick')
    K.zpose(z, r['r5']['f1'], head=(4, -6, 0), smile=0.35, hands='joystick')
    # a giant soda in his cup holder, straw and all
    cup = C.link(bpy.data.objects.new('soda', None))
    cup.parent = z.root
    cup.location = (0.36, -0.22, 0.62)
    for part in (C.cyl('soda_cup', 0.055, 0.22, (0, 0, 0.11), C.mat('soda_red', (0.75, 0.05, 0.05), 0.4), verts=20),
                 C.cyl('soda_lid', 0.058, 0.015, (0, 0, 0.225), C.mat('soda_lid', (0.9, 0.9, 0.9), 0.3), verts=20),
                 C.cyl('soda_straw', 0.006, 0.2, (0.01, 0.0, 0.3), C.mat('soda_straw', (0.95, 0.85, 0.1), 0.3), rot=(0, 10, 0), verts=8)):
        part.parent = cup
    for k in range(3):
        K.puffs(f'r5_dust{k}', (2.4 - k * 0.5, 0.2 + k * 0.5, 0.1), r['r5']['f0'] + k * 8, r['r5']['f1'] - 18, n=8,
                color=(0.33, 0.26, 0.19), spread=0.8, rise=0.5, size=(0.1, 0.35), seed=30 + k, alpha=0.5)
    # the demo: a drill robot over a dentist chair in the tent; the guy in the chair screams and bolts (r4)
    D = Vector((0.75, 2.55, 0))
    C.box('demo_base', (0.5, 0.6, 0.35), D + Vector((0, 0, 0.17)), C.mat('demo_white', (0.45, 0.46, 0.48), 0.3))
    C.box('demo_seat', (0.55, 0.6, 0.12), D + Vector((0, 0, 0.5)), C.mat('demo_vinyl', (0.1, 0.35, 0.6), 0.4), bevel=0.04)
    C.box('demo_back', (0.55, 0.12, 0.75), D + Vector((0, 0.38, 0.85)), C.mat('demo_vinyl', (0.1, 0.35, 0.6), 0.4), rot=(-25, 0, 0), bevel=0.04)
    tur, dtip = K.robot_arm('demo_robot', (D.x + 1.15, D.y + 0.35, 0.0), 250, color=(0.5, 0.5, 0.53))   # white blew out in the headlights
    sh_ = bpy.data.objects['demo_robot_shoulder']
    a0 = r['r4']['f0']
    K.keys(sh_, 'rotation_euler', [(1, (math.radians(-25), 0, 0)), (a0, (math.radians(-25), 0, 0)), (a0 + 14, (math.radians(-38), 0, 0))])
    spin = C.link(bpy.data.objects.new('demo_spin', None))
    spin.parent = dtip
    bit_m = C.mat('demo_bit', (0.75, 0.75, 0.78), 0.15, metal=1.0)
    bpy.ops.mesh.primitive_cone_add(vertices=16, radius1=0.09, depth=0.55, location=(0, 0, 0.27))
    bit = bpy.context.active_object
    bit.name = 'demo_bit'
    bit.data.materials.append(bit_m)
    bit.parent = spin
    for k in range(4):                                   # flutes, so the spin reads
        fl = C.box(f'demo_flute{k}', (0.012, 0.11, 0.42), (0, 0, 0.22), C.mat('demo_flute', (0.2, 0.2, 0.22), 0.3, metal=1.0),
                   rot=(8, 0, k * 45))
        fl.parent = spin
    C.cyl('demo_motor', 0.11, 0.18, (0, 0, -0.05), C.mat('demo_yel', (0.95, 0.7, 0.05), 0.4), verts=20).parent = spin
    K.keys(spin, 'rotation_euler', [(1, (0, 0, 0)), (a0 + 2, (0, 0, 0)), (a0 + 10, (0, 0, math.radians(360 * 3))),
                                    (r['r6']['f1'], (0, 0, math.radians(360 * 3 + 60 * (r['r6']['f1'] - a0 - 10))))])
    for o in [spin] + list(spin.children):
        o['cine_ignore'] = True
    bpy.context.scene.frame_set(a0 + 14)
    bpy.context.view_layer.update()
    C.sparks(dtip.matrix_world.translation.copy(), a0 + 8, a0 + 30, n=70, seed=77, speed=2.6, name='demo_spark')
    bpy.context.scene.frame_set(1)
    demo = C.person('Male_Adult_08', 'demo')
    demo.key_place(1, (D.x, D.y), 180)
    K.sit(demo, seat_z=0.56, arms='lap', lean=-18)
    C.key_pose(demo, 1)
    C.key_pose(demo, a0 + 9)
    K.sit(demo, seat_z=0.56, arms='lap', lean=-18, head=(0, 18, 0))   # eyes up at the bit
    K.mouth(demo, 30)
    C.key_pose(demo, a0 + 12)
    C.stand(demo, 'cheer', head=(0, 10, 0))                           # out of the chair, arms up, screaming
    K.mouth(demo, 32)
    C.key_pose(demo, a0 + 15)
    C.key_pose(demo, r['r6']['f1'])
    run = [(a0 + 14, (D.x, D.y), 180, 0.0), (a0 + 19, (1.0, 1.9), 160, 0.45), (a0 + 25, (1.35, 1.0), 160, 0.05),
           (a0 + 31, (1.7, 0.2), 162, 0.25), (a0 + 37, (2.0, -0.5), 165, 0.0), (a0 + 43, (2.25, -1.3), 168, 0.2),
           (a0 + 50, (2.5, -2.4), 170, 0.0), (a0 + 58, (2.9, -4.0), 172, 0.2), (a0 + 70, (3.5, -7.0), 172, 0.0)]
    for f, p, h, zz in run:
        demo.key_place(f, p, h, z=zz)
    K.puffs('demo_dust', (1.8, -0.6, 0.05), a0 + 22, a0 + 32, n=10, color=(0.38, 0.3, 0.22), spread=0.6, rise=0.4,
            size=(0.08, 0.26), seed=41, alpha=0.6)     # ends early: a late puff sat by Zach as a white ball
    # the front-right tent leg stood right on the runner's line in the r4 pan: it is not there for that shot
    C.key_vis(bpy.data.objects['tent_leg1.51.0'], [(1, r['r4']['f0'] - 1), (r['r4']['f1'] + 1, 99999)])
    holo_cam = holo_c + Vector((0.3, -1.4, 0.12))
    actors = {'zach': z, 'vol2': vols[2], 'agent0': agents[0], 'demo': demo}
    specs = {
        'r1': dict(subject='vol2', cam_at=(-2.2, -7.5, 3.4), cam_at1=(-1.8, -7.0, 3.1), look_at=(0.4, 1.0, 1.0), lens=24,
                   frame=(0, 0), fstop=8, mood='night', light=0.3, light_at=(0, 0.5, 0), key_side=1),
        'r2': dict(subject='vol2', cam_at=tuple(holo_cam), cam_at1=tuple(holo_cam + Vector((-0.1, 0.25, 0))), look_at=tuple(holo_c),
                   lens=32, frame=(0, 0), fstop=2.8, focus=1.0, nolights=True),
        'r3': dict(subject='vol2', cam_at=tuple(holo_c + Vector((-0.2, -0.75, 0.1))), cam_at1=tuple(holo_c + Vector((-0.12, -0.55, 0.08))),
                   look_at=tuple(holo_c + Vector((0, 0, 0.1))), lens=35, frame=(0, 0), fstop=2.8, focus=0.65, nolights=True),
        'r4': dict(subject='demo', cam_at=(-0.35, 0.55, 1.35), cam_at1=(-0.2, 0.35, 1.3), look_at=(0.85, 2.6, 1.05),
                   look_at1=(2.75, -0.1, 1.05), pan=(0.16, 0.6), lens=22, frame=(0, 0), fstop=4.0, focus=2.4, mood='night',
                   light=0.15, light_at=(1.2, 1.4, 0), key_side=1, ignore=('demo_spark',)),
        'r5': dict(subject='zach', size='MLS', angle='worm', bearing=8, move='push', amount=0.25, lens=24, frame=(0, 0.25),
                   fstop=2.8, mood='night', light=0.45, key_side=1, ignore=tuple(f'r5_dust{k}{i}' for k in range(3) for i in range(8))),
        'r6': dict(subject='zach', cam_at=tuple(door_cam), look_at=(1.25, 1.65, 1.0), lens=38, frame=(0, 0), fstop=4.0,
                   mood='night', light=0.15, light_at=(0.3, -3.9, 0), key_side=1, ignore=('suv_b_door', 'suv_b_dwin')),
    }
    C.build_cameras('recruit', actors, specs, shake=0.3)
    C.shot_lights('recruit', actors, specs, mood='night', power=0.35, key_side=1)
