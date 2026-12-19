"""The car factory (film 3, factory look: navy shirt, white cap). New design: a freight elevator opens onto a bright
assembly hall, an aisle lined with orange welding robots and primer-grey car bodies; at the far end, one folding
table with a single robot vacuum, a ROBO VAC sign and two staff in hi-vis.
a1  "He visits a car factory."  from inside the freight elevator: the doors split up and down on the line, sparks.
a2  "He skips a billion dollars of robots."  he rolls down the aisle; every robot turns its head to watch him go.
a3  "And goes straight to the vacuum booth."  wide: the giant hall, the tiny table.
a4  "One question."  standoff: slow push on Zach across the table.
a5  "Can I use my own Neuralink to control your robotic vacuum cleaner?"  over his shoulder onto the staff, frozen.
a6  "Nobody has ever asked them that."  they look at each other; she flips through the FAQ binder.
a7  "They say yes."  stiff double thumbs-up; push into the vacuum's black lid (-> ZOOM into history)."""
import math
import random

import bpy
from mathutils import Vector

import common as C
import f3kit as K

BX, BY = 2.6, 11.6         # the booth table, past the end of the robot rows


def car_body(name, loc, rot_z, mat):
    root = C.link(bpy.data.objects.new(name, None))
    C.box(f'{name}_lower', (1.8, 4.4, 0.7), (0, 0, 0.65), mat, bevel=0.12).parent = root
    C.box(f'{name}_cab', (1.6, 2.2, 0.6), (0, 0.3, 1.25), mat, bevel=0.15).parent = root
    root.location = loc
    root.rotation_euler = (0, 0, math.radians(rot_z))
    return root


def build():
    C.world_color((0.0, 0.0, 0.0), 0.0)
    sh = {s['id']: s for s in C.shots_for('factory')}
    a = sh
    conc = C.mat('fac_floor', (0.25, 0.26, 0.27), 0.22)
    C.plane('fac_floor', 40, 50, (0, 10, 0), conc)
    C.plane('fac_ceil', 40, 50, (0, 10, 9.0), C.mat('fac_ceil', (0.18, 0.19, 0.2), 0.7), rot=(180, 0, 0))
    wallm = C.mat('fac_wall', (0.62, 0.64, 0.66), 0.6)
    C.plane('fac_wall_l', 50, 9, (-12, 10, 4.5), wallm, rot=(90, 0, 90))
    C.plane('fac_wall_r', 50, 9, (12, 10, 4.5), wallm, rot=(90, 0, -90))
    C.plane('fac_wall_far', 24, 9, (0, 30, 4.5), wallm, rot=(90, 0, 180))
    C.plane('fac_sign', 7.0, 1.5, (0, 29.9, 6.5), C.image_mat('fac_sign_m', K.T('f3_line_sign.png'), 0.6), rot=(90, 0, 180))
    yel = C.mat('fac_yellow', (0.9, 0.7, 0.02), 0.5)
    for sx in (-1.2, 1.2):
        C.box(f'fac_line{sx}', (0.1, 34, 0.004), (sx, 12, 0.002), yel)
    # high-bay lights in rows (cool), the hall reads bright and huge
    for row in range(6):
        for sx in (-6, 0, 6):
            y = -1 + row * 5.5
            C.box(f'fac_bay{row}{sx}', (2.4, 0.5, 0.08), (sx, y, 8.6), K.emis('fac_baym', (0.95, 0.97, 1.0), 5.0))
        C.area(f'fac_bayl{row}', (0, -1 + row * 5.5, 8.4), (0, -1 + row * 5.5, 0), 10.0, 1000.0, (0.95, 0.97, 1.0), size_y=3.0)  # bay light
    # the freight elevator: a cage at the near end with split doors (top goes up, bottom goes down)
    steel = C.mat('fac_steel', (0.35, 0.36, 0.38), 0.35, metal=0.9)
    C.plane('elev_floor', 3.0, 3.0, (0, -6.0, 0.01), C.mat('elev_tread', (0.3, 0.3, 0.32), 0.4, metal=0.8))
    for sx in (-1.5, 1.5):
        C.box(f'elev_wall{sx}', (0.08, 3.0, 3.2), (sx, -6.0, 1.6), steel)
    C.box('elev_back', (3.0, 0.08, 3.2), (0, -7.5, 1.6), steel)
    C.box('elev_top', (3.0, 3.0, 0.08), (0, -6.0, 3.2), steel)
    C.point('elev_bulb', (0, -6.0, 3.0), 40.0, (1.0, 0.75, 0.45), 0.1)
    hazard = C.mat('fac_hazard', (0.9, 0.7, 0.02), 0.5)
    up = C.box('elev_door_up', (2.9, 0.1, 1.6), (0, -4.5, 2.4), steel)
    dn = C.box('elev_door_dn', (2.9, 0.1, 1.6), (0, -4.5, 0.8), steel)
    C.box('elev_door_stripe', (2.9, 0.11, 0.12), (0, 0, -0.74), hazard).parent = up
    C.box('elev_door_stripe2', (2.9, 0.11, 0.12), (0, 0, 0.74), hazard).parent = dn
    op = a['a1']['f0'] + 6
    K.keys(up, 'location', [(1, (0, -4.5, 2.4)), (op, (0, -4.5, 2.4)), (op + 18, (0, -4.5, 4.05))])
    K.keys(dn, 'location', [(1, (0, -4.5, 0.8)), (op, (0, -4.5, 0.8)), (op + 18, (0, -4.5, -0.82))])
    C.box('elev_frame_top', (3.2, 0.3, 0.6), (0, -4.5, 3.5), hazard)
    # the aisle: robots both sides, car bodies beyond, sparks here and there
    rnd = random.Random(7)
    primer = C.mat('fac_primer', (0.42, 0.43, 0.45), 0.5)
    turrets = []
    for i in range(6):
        y = -1.5 + i * 1.6
        for side in (-1, 1):
            tur, tip = K.robot_arm(f'robot{i}{side}', (side * 2.3, y, 0), 90 if side < 0 else 270)
            turrets.append((tur, Vector((side * 2.3, y, 0)), tip))
            car_body(f'car{i}{side}', (side * 4.4, y + 0.6, 0), 0, primer)
    for k, (tur, p, tip) in enumerate(turrets[::3]):
        bpy.context.view_layer.update()
        f = a['a1']['f0'] + 10 + k * 5
        C.sparks(tip.matrix_world.translation.copy(), f, a['a1']['f1'], n=40, seed=40 + k, speed=2.0, name=f'fsp{k}')
    # the booth: a folding table, one vacuum, the sign; the staff
    C.box('booth_top', (1.6, 0.7, 0.04), (BX, BY, 0.74), C.mat('booth_white', (0.9, 0.9, 0.88), 0.5))
    for dx in (-0.7, 0.7):
        C.box(f'booth_leg{dx}', (0.03, 0.6, 0.72), (BX + dx, BY, 0.36), steel)
    C.plane('booth_sign', 1.2, 0.4, (BX, BY + 0.6, 1.9), C.image_mat('booth_sign_m', K.T('f3_vac_sign.png'), 0.6), rot=(90, 0, 180))
    C.cyl('booth_pole', 0.02, 1.9, (BX - 0.55, BY + 0.62, 0.95), steel)
    C.cyl('booth_pole2', 0.02, 1.9, (BX + 0.55, BY + 0.62, 0.95), steel)
    vac = C.cyl('vac_body', 0.17, 0.08, (BX, BY - 0.1, 0.8), C.mat('vac_white', (0.92, 0.92, 0.92), 0.3))
    lid = C.cyl('vac_lid', 0.12, 0.012, (BX, BY - 0.1, 0.846), C.mat('vac_black', (0.01, 0.01, 0.012), 0.08, coat=1.0))
    K.glow_ring('vac_ring', (BX, BY - 0.1, 0.852), 0.1, (0.2, 0.7, 1.0), 6.0, 0.003, rot=(0, 0, 0))
    lid_c = Vector((BX, BY - 0.1, 0.85))
    s1 = C.person('Construction_Female_01', 'staff1')
    s2 = C.person('Construction_Male_02', 'staff2')
    s1.place((BX - 0.35, BY + 0.35), 180)
    s2.place((BX + 0.4, BY + 0.35), 180)
    for st in (s1, s2):
        C.stand(st, 'down')
        C.key_pose(st, 1)
        C.key_pose(st, a['a5']['f1'])
    # a6: they look at each other; she opens the FAQ binder
    K.stand_pose(s1, 'binder', head=(-35, 14, 0))
    C.key_pose(s1, a['a6']['f0'] + 6)
    K.stand_pose(s1, 'binder', head=(0, 30, 0))
    C.key_pose(s1, a['a6']['f0'] + 18)
    C.key_pose(s1, a['a6']['f1'])
    C.stand(s2, 'down', head=(38, 4, 0))
    C.key_pose(s2, a['a6']['f0'] + 4)
    K.stand_pose(s2, 'cross', head=(30, 14, 0))
    C.key_pose(s2, a['a6']['f1'])
    # a7: stiff double thumbs-up, both, dead-eyed
    for st in (s1, s2):
        K.stand_pose(st, 'thumbs')
        C.key_pose(st, a['a7']['f0'] + 4)
        C.key_pose(st, a['a7']['f1'])
    bpy.context.view_layer.update()
    binder = C.box('faq_binder', (0.32, 0.02, 0.26), (0, 0, 0), C.mat('binder_m', (0.1, 0.25, 0.6), 0.5))
    page = C.plane('faq_page', 0.28, 0.36, (0, -0.012, 0.02), C.image_mat('faq_m', K.T('f3_faq.png'), 0.4), rot=(90, 0, 0))
    page.parent = binder
    K.stand_pose(s1, 'binder')
    bpy.context.view_layer.update()
    import zach
    hp = (zach._world_head(s1.rig, 'Bip01 L Hand') + zach._world_head(s1.rig, 'Bip01 R Hand')) / 2
    binder.location = hp + Vector((0, -0.08, 0.06))
    binder.rotation_euler = (math.radians(-35), 0, 0)
    C.key_vis(binder, [(a['a6']['f0'] + 6, a['a6']['f1'])], scale=(1, 1, 1))
    # Zach: elevator -> aisle -> booth
    z = C.zach_actor('factory')
    path = [(1, (0, -6.3), 0), (op + 10, (0, -6.3), 0), (a['a1']['f1'], (0, -4.6), 0), (a['a2']['f0'], (0, -3.6), 0),
            (a['a2']['f1'], (0, 4.6), 0), (a['a3']['f0'], (0.4, 5.0), 40), (a['a3']['f0'] + 40, (BX - 1.25, BY - 0.15), 90),
            (a['a7']['f1'], (BX - 1.25, BY - 0.15), 90)]
    for f, p, h in path:
        z.key_place(f, p, h)
    K.zpose(z, 1, head=(0, 0, 0), smile=0.3, hands='joystick')
    K.zpose(z, a['a2']['f1'], head=(0, 0, 0), smile=0.3, hands='joystick')
    K.zpose(z, a['a4']['f0'], head=(0, 2, 0), smile=0.05, hands='joystick', squint=0.25)
    K.zpose(z, a['a5']['f1'], head=(0, 2, 0), smile=0.2, hands='joystick')
    K.zpose(z, a['a7']['f0'] + 6, head=(0, 4, 0), smile=1.0, hands='joystick')
    # every robot's turret turns to follow him down the aisle
    for tur, p, _ in turrets:
        for f in range(a['a2']['f0'], a['a2']['f1'] + 1, 6):
            (zx, zy, _), _h = z.where(f / C.FPS)
            dx, dy = zx - p.x, zy - p.y
            world_h = math.atan2(dx, dy)
            base_h = math.radians(90 if p.x < 0 else 270)
            tur.rotation_euler = (0, 0, -(world_h - base_h))
            tur.keyframe_insert('rotation_euler', frame=f)
        for fc in tur.animation_data.action.fcurves:
            for k in fc.keyframe_points:
                k.interpolation = 'LINEAR'
    actors = {'zach': z, 'staff1': s1, 'staff2': s2}
    specs = {
        'a1': dict(subject='zach', cam_at=(0.35, -7.2, 1.55), cam_at1=(0.3, -6.8, 1.5), look_at=(0, 2.0, 1.4), lens=24, frame=(0, 0),
                   fstop=5.6, mood='day', light=0.3, light_at=(0, -6.0, 0), key_side=1),
        'a2': dict(subject='zach', size='MS', angle=-10, bearing=40, move='track', lens=24, frame='left', fstop=4.0, mood='day',
                   light=0.35, key_side=1),
        'a3': dict(subject='zach', cam_at=(-2.6, 4.5, 5.0), cam_at1=(-2.2, 5.2, 4.7), look_at=(BX - 0.4, BY, 0.8), lens=20,
                   frame=(0, 0), fstop=8, mood='day', light=0.3, light_at=(BX - 0.6, BY, 0), key_side=1),
        'a4': dict(subject='zach', size='MCU', angle=-6, bearing=-20, move='push', amount=0.25, lens=50, frame='left', fstop=2.4,
                   mood='day', light=0.35, key_side=1),
        'a5': dict(subject='staff1', size='MS', over='zach', angle=0, lens=50, frame='right', fstop=2.4,
                   mood='day', light=0.35, key_side=-1, look_offset=(0.37, 0, -0.1)),
        'a6': dict(subject='staff1', size='MS', angle=-4, bearing=-10, lens=35, frame=(0.18, 0.3), fstop=2.8, move='push',
                   amount=0.12, mood='day', light=0.35, key_side=-1, look_offset=(0.37, 0, -0.1)),
        'a7': dict(subject='staff1', look_at=tuple(lid_c), cam_at=(BX - 0.6, BY - 2.6, 1.6), cam_at1=tuple(lid_c + Vector((0, -0.05, 0.22))),
                   lens=28, frame=(0, 0), fstop=4.0, focus=1.2, mood='day', light=0.35,
                   light_at=(BX, BY, 0), key_side=-1, ease='in'),
    }
    C.build_cameras('factory', actors, specs, shake=0.25)
    C.shot_lights('factory', actors, specs, mood='day', power=0.35, key_side=1)
