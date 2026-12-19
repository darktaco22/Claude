"""Where the money goes (film 3, heist look: mustard tee, black cap), played as a heist movie.
m1  "The money isn't for a yacht."  a harbour at sunset: a white yacht sails off without him; he watches from the dock.
m2  "It's for medical bills."  the hallway at home: a stack of PAST DUE envelopes taller than the ceiling; tilt up.
m3  "And a bathroom door wide enough for his chair."  the chair nose-up to a narrow bathroom door; a tape measure
    stretched across it says no.
m4  "The plan: knock out a wall."  the crew round a blueprint; slow-mo sledgehammer into the wall, dust (-> SMOKE)."""
import math
import random

import bpy
from mathutils import Vector

import common as C
import f3kit as K

HX = 100.0          # the harbour is far off to the side


def water_mat():
    m = C.mat('hb_water', (0.03, 0.06, 0.08), 0.06)
    nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    tc = nt.nodes.new('ShaderNodeTexCoord')
    mp = nt.nodes.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (1.0, 3.0, 1.0)
    nz = nt.nodes.new('ShaderNodeTexNoise')
    nz.inputs['Scale'].default_value = 1.2
    nz.inputs['Detail'].default_value = 8.0
    bump = nt.nodes.new('ShaderNodeBump')
    bump.inputs['Strength'].default_value = 0.35
    nt.links.new(tc.outputs['Object'], mp.inputs['Vector'])
    nt.links.new(mp.outputs['Vector'], nz.inputs['Vector'])
    nt.links.new(nz.outputs['Fac'], bump.inputs['Height'])
    nt.links.new(bump.outputs['Normal'], b.inputs['Normal'])
    return m


def build():
    C.world_hdri('small_harbour_sunset', 1.0, rot_deg=100)
    sh = {s['id']: s for s in C.shots_for('heist')}
    m = sh
    rnd = random.Random(9)
    # ---- the harbour
    sea = C.plane('hb_sea', 600, 600, (HX, 150, -0.45), water_mat())
    sea['cine_ignore'] = True
    deck = C.mat('hb_deck', (0.3, 0.22, 0.15), 0.8)
    C.box('hb_dock', (3.0, 8.0, 0.2), (HX, -2.0, -0.1), deck)
    for i in range(5):
        for sx in (-1.4, 1.4):
            C.cyl(f'hb_post{i}{sx}', 0.12, 2.0, (HX + sx, -5.5 + i * 2, -0.6), C.mat('hb_post', (0.15, 0.1, 0.07), 0.9), verts=10)
    C.cyl('hb_bollard', 0.12, 0.4, (HX + 1.1, 1.6, 0.2), C.mat('hb_iron', (0.1, 0.1, 0.1), 0.5, metal=0.8))
    yacht = C.link(bpy.data.objects.new('yacht', None))
    hull = C.mat('yacht_white', (0.92, 0.92, 0.9), 0.2, coat=1.0)
    # the hull: a flat-sided boat shape with a sharp raked bow (+Y) and a flat stern
    hv = []
    for z, half, bow in ((-0.2, 1.2, 5.2), (1.4, 1.75, 6.8)):
        hv += [(-half, -6.0, z), (half, -6.0, z), (half, bow - 2.2, z), (0.0, bow, z), (-half, bow - 2.2, z)]
    hf = [(0, 1, 2, 3, 4), (9, 8, 7, 6, 5)] + [(i, (i + 1) % 5, (i + 1) % 5 + 5, i + 5) for i in range(5)]
    hme = bpy.data.meshes.new('yacht_hull')
    hme.from_pydata(hv, [], hf)
    hme.materials.append(hull)
    ho = C.link(bpy.data.objects.new('yacht_hull', hme))
    ho.parent = yacht
    C.box('yacht_cabin', (2.6, 5.0, 1.2), (0, -0.8, 1.9), hull, bevel=0.3).parent = yacht
    C.box('yacht_glass', (2.62, 4.2, 0.5), (0, -0.8, 2.0), C.mat('yacht_glass', (0.02, 0.03, 0.05), 0.05, metal=0.3)).parent = yacht
    C.box('yacht_upper', (2.0, 3.0, 0.8), (0, -0.4, 2.9), hull, bevel=0.25).parent = yacht
    C.cyl('yacht_mast', 0.06, 3.0, (0, 0.2, 4.6), C.mat('yacht_steel', (0.7, 0.7, 0.72), 0.2, metal=1)).parent = yacht
    C.box('yacht_stripe', (3.52, 8.0, 0.14), (0, -1.6, 1.15), C.mat('yacht_navy', (0.02, 0.05, 0.15), 0.4)).parent = yacht
    K.keys(yacht, 'location', [(1, (HX + 3.0, 10.0, 0.0)), (m['m1']['f0'], (HX + 3.0, 10.0, 0.0)), (m['m1']['f1'], (HX + 7.0, 24.0, 0.0))])
    K.keys(yacht, 'rotation_euler', [(m['m1']['f0'], (0, 0, math.radians(-10))), (m['m1']['f1'], (0, 0, math.radians(-16)))])
    yacht.scale = (1.4, 1.4, 1.4)
    # ---- the house: a hallway with the bathroom door and a side room for the crew
    W0 = Vector((0, 0, 0))
    wall = C.mat('hs_wall', (0.75, 0.72, 0.66), 0.85)
    C.plane('hs_floor', 8, 20, (0, -3.0, 0.0), C.mat('hs_floor', (0.45, 0.33, 0.22), 0.4))
    C.plane('hs_ceil', 8, 20, (0, -3.0, 2.5), C.mat('hs_ceil', (0.92, 0.92, 0.9), 0.9), rot=(180, 0, 0))
    C.plane('hs_wall_w', 20, 2.5, (-1.6, -3.0, 1.25), wall, rot=(90, 0, 90))
    # the bathroom wall (x = 1.2) with a narrow door opening (0.6 m) at y = 1.0
    C.box('hs_bathwall_a', (0.12, 3.76, 2.5), (1.2, -2.88, 1.25), wall)
    C.box('hs_bathwall_b', (0.12, 4.06, 2.5), (1.2, 3.27, 1.25), wall)
    C.box('hs_bathwall_top', (0.12, 0.48, 0.45), (1.2, 1.0, 2.275), wall)
    trim = C.mat('hs_trim', (0.95, 0.95, 0.93), 0.4)
    for dy in (-0.27, 0.27):
        C.box(f'hs_jamb{dy}', (0.16, 0.06, 2.05), (1.2, 1.0 + dy, 1.025), trim)
    C.box('hs_head', (0.16, 0.6, 0.06), (1.2, 1.0, 2.08), trim)
    C.plane('hs_bath_tile', 3, 2.5, (3.4, 1.0, 1.25), C.mat('hs_tile', (0.85, 0.9, 0.92), 0.2), rot=(90, 0, -90))
    C.box('hs_bath_sink', (0.5, 0.4, 0.15), (2.4, 0.6, 0.85), C.mat('hs_porc', (0.95, 0.95, 0.95), 0.15))
    C.area('hs_bath_light', (2.0, 1.0, 2.4), (2.0, 1.0, 0), 0.8, 90.0, (1.0, 0.97, 0.92))
    C.area('hs_hall_light', (0.0, -0.5, 2.45), (0, -0.5, 0), 1.0, 160.0, (1.0, 0.9, 0.75))
    # the tape measure stretched across the door opening (m3): it extends, then reads short
    tape_box = C.box('tape_box', (0.08, 0.08, 0.08), (1.12, 0.73, 1.0), C.mat('tape_yel', (0.95, 0.75, 0.05), 0.4), bevel=0.012)
    blade = C.box('tape_blade', (1.0, 0.004, 0.025), (0, 0, 0), C.mat('tape_blade', (0.9, 0.8, 0.2), 0.3, metal=0.5))
    for v in blade.data.vertices:
        v.co.x += 0.5
    blade.location = (1.12, 0.75, 1.0)
    blade.rotation_euler = (0, 0, math.radians(90))
    K.keys(blade, 'scale', [(1, (0.001, 1, 1)), (m['m3']['f0'] + 10, (0.001, 1, 1)), (m['m3']['f0'] + 26, (0.48, 1, 1)),
                            (m['m3']['f1'], (0.48, 1, 1))])
    C.key_vis(tape_box, [(m['m3']['f0'], m['m3']['f1'])])
    # the stack of bills (m2): envelopes piled through the ceiling at the end of the hall
    bill_m = C.mat('bill_env', image=K.T('f3_bill.png'), rough=0.8)
    plain = C.mat('env_white', (0.92, 0.9, 0.86), 0.8)
    for col, cx in enumerate((-0.95, -0.4, 0.15)):
        for i in range(88):
            z0 = 0.02 + i * 0.03
            C.box(f'env{col}_{i}', (0.46 + rnd.uniform(-0.04, 0.04), 0.32, 0.028), (cx + rnd.uniform(-0.04, 0.04), -3.6 + rnd.uniform(-0.04, 0.04),
                  z0), plain, rot=(0, 0, rnd.uniform(-9, 9)))
    # the avalanche: PAST DUE envelopes sliding off the top and raining down on him
    av = K.falling('env_rain', 'bill', (-0.4, -2.9, 1.6), (1.6, 1.4, 3.0), 60, m['m2']['f0'], m['m2']['f1'], fall=2.2, seed=8,
                   material=bill_m, piece=(0.11, 0.07))
    C.key_vis(av, [(m['m2']['f0'] + 8, m['m2']['f1'])], scale=(1, 1, 1))
    av['cine_ignore'] = True
    # ---- the crew room: the blueprint table and the wall they are about to knock out (y = -6 .. -9)
    C.box('crew_wall', (4.0, 0.15, 2.5), (0.0, -8.0, 1.25), wall)
    C.box('crew_table', (1.4, 0.9, 0.05), (-0.2, -6.6, 0.85), C.mat('crew_wood', (0.4, 0.28, 0.16), 0.5))
    for dx in (-0.6, 0.6):
        for dy in (-0.38, 0.38):
            C.box(f'crew_tleg{dx}{dy}', (0.05, 0.05, 0.83), (-0.2 + dx, -6.6 + dy, 0.415), C.mat('crew_wood', (0.4, 0.28, 0.16), 0.5))
    C.plane('blueprint', 1.2, 0.85, (-0.2, -6.6, 0.876), C.mat('blueprint_m', image=K.T('f3_blueprint.png'), rough=0.8))
    crew = []
    for i, (av, p, h) in enumerate((('Construction_Male_01', (0.75, -7.3), 210), ('Construction_Male_04', (-0.95, -7.05), 60))):
        a = C.person(av, f'crew{i}')
        a.place(p, h)
        crew.append(a)
    # crew0 swings the sledgehammer in slow motion; crew1 points at the blueprint
    sw = crew[0]
    C.stand(crew[1], 'point', head=(0, 25, 0))
    hit = m['m4']['f0'] + 34
    C.stand(sw, 'cheer', head=(0, -10, 0))
    C.key_pose(sw, 1)
    C.key_pose(sw, hit - 22)
    import zach
    bpy.context.view_layer.update()
    hp = (zach._world_head(sw.rig, 'Bip01 L Hand') + zach._world_head(sw.rig, 'Bip01 R Hand')) / 2
    ham = C.link(bpy.data.objects.new('sledge', None))
    C.cyl('sledge_handle', 0.024, 0.95, (0, 0, 0.47), C.mat('sledge_wood', (0.6, 0.45, 0.25), 0.6)).parent = ham
    C.box('sledge_head', (0.13, 0.13, 0.3), (0, 0, 0.97), C.mat('sledge_iron', (0.15, 0.15, 0.16), 0.4, metal=0.8), rot=(0, 90, 0)).parent = ham
    ham.location = hp
    C.attach(ham, sw, 'Bip01 R Hand')
    with C.posing(sw):
        C._stand(sw, 'down', (0, 20, 0))
        A = zach.aim
        for s, sx in (('L', 1), ('R', -1)):
            A(sw.rig, f'Bip01 {s} UpperArm', (0.1 * sx, -0.9, -0.3))
            A(sw.rig, f'Bip01 {s} Forearm', (-0.1 * sx, -0.95, -0.2))
            A(sw.rig, f'Bip01 {s} Hand', (-0.1 * sx, -0.9, -0.3))
        bpy.context.view_layer.update()
    C.key_pose(sw, hit)
    C.key_pose(sw, m['m4']['f1'])
    # chunks and dust where the hammer lands
    bpy.context.view_layer.update()
    wall_hit = Vector((0.4, -7.9, 1.2))
    chunk = C.mat('crew_chunk', (0.7, 0.67, 0.6), 0.9)
    for i in range(14):
        cb = C.box(f'wchunk{i}', (rnd.uniform(0.04, 0.1),) * 3, wall_hit, chunk)
        d = Vector((rnd.uniform(-1, 1), rnd.uniform(0.3, 1.2), rnd.uniform(-0.2, 1.0)))
        K.keys(cb, 'location', [(hit, wall_hit), (hit + 18, wall_hit + d * 0.9 + Vector((0, 0, -0.5)))])
        K.keys(cb, 'rotation_euler', [(hit, (0, 0, 0)), (hit + 18, (rnd.uniform(0, 6), rnd.uniform(0, 6), 0))])
        C.key_vis(cb, [(hit, m['m4']['f1'] + 2)], scale=(1, 1, 1))
        cb['cine_ignore'] = True
    K.puffs('wall_dust', wall_hit + Vector((0, 0.2, 0)), hit, m['m4']['f1'] + 4, n=45, color=(0.78, 0.74, 0.66), spread=1.0, rise=0.6,
            size=(0.05, 0.22), seed=17, dirn=(0, 1, 0.3), alpha=0.6)
    # Zach: dock (m1), hall (m2, m3), crew room (m4)
    z = C.zach_actor('heist')
    z.key_place(1, (HX, -3.2), 0)
    z.key_place(m['m1']['f1'], (HX, -3.2), 0)
    z.key_place(m['m2']['f0'], (-0.4, -1.7), 180)
    z.key_place(m['m2']['f1'], (-0.4, -1.7), 180)
    z.key_place(m['m3']['f0'], (0.55, 1.0), 90)
    for k, f in enumerate(range(m['m3']['f0'] + 30, m['m3']['f1'], 10)):          # bump, back off, bump
        z.key_place(f, (0.62 if k % 2 == 0 else 0.5, 1.0), 90)
    z.key_place(m['m4']['f0'], (-1.0, -5.6), 200)
    z.key_place(m['m4']['f1'], (-1.0, -5.6), 200)
    for fc in z.root.animation_data.action.fcurves:
        for k in fc.keyframe_points:
            if int(k.co.x) in (m['m2']['f0'], m['m3']['f0'], m['m4']['f0']):
                k.interpolation = 'CONSTANT'
    for fc in z.root.animation_data.action.fcurves:
        prev = None
        for k in fc.keyframe_points:
            if prev is not None and int(k.co.x) in (m['m2']['f0'], m['m3']['f0'], m['m4']['f0']):
                prev.interpolation = 'CONSTANT'
            prev = k
    K.zpose(z, 1, head=(0, -2, 0), smile=0.1, hands='joystick')
    K.zpose(z, m['m1']['f1'], head=(0, -2, 0), smile=0.0, hands='joystick')
    K.zpose(z, m['m2']['f0'], head=(0, -24, 0), smile=0.0, brows=0.6, hands='joystick')
    K.zpose(z, m['m2']['f1'], head=(0, -30, 0), smile=0.0, brows=0.8, hands='joystick')
    K.zpose(z, m['m3']['f0'], head=(0, 4, 0), smile=0.0, squint=0.3, hands='joystick')
    K.zpose(z, m['m3']['f1'], head=(-10, 2, 0), smile=0.2, brows=-0.3, hands='joystick')
    K.zpose(z, m['m4']['f0'], head=(30, 6, 0), smile=0.6, hands='joystick')
    K.zpose(z, m['m4']['f1'], head=(34, 4, 0), smile=1.0, hands='joystick')
    actors = {'zach': z, 'crew0': sw, 'crew1': crew[1]}
    yv = Vector((HX + 5.0, 17.0, 1.5))
    specs = {
        'm1': dict(subject='zach', cam_at=(HX - 0.95, -5.5, 1.3), cam_at1=(HX - 0.9, -5.2, 1.3), look_at=tuple(yv), lens=28, frame=(0, -0.1),
                   fstop=4.0, focus=3.0, mood='dawn', light=0.3, light_at=(HX, -3.2, 0), key_side=1),
        'm2': dict(subject='zach', cam_at=(0.55, 0.5, 0.45), cam_at1=(0.5, 0.35, 0.4), look_at=(-0.4, -3.6, 1.9), lens=20, frame=(0, 0),
                   fstop=4.0, mood='day', light=0.3, light_at=(-0.4, -1.7, 0), key_side=1, dutch=-6),
        'm3': dict(subject='zach', cam_at=(-0.55, 1.15, 2.15), cam_at1=(-0.45, 1.1, 2.05), look_at=(1.15, 1.0, 0.85), lens=24, frame=(0, 0),
                   fstop=4.0, mood='day', light=0.3, light_at=(0.5, 1.0, 0), key_side=-1),
        'm4': dict(subject='crew0', cam_at=(2.7, -5.1, 1.45), cam_at1=(2.5, -5.4, 1.4), look_at=(0.4, -7.6, 1.45), lens=20, frame=(0, 0),
                   fstop=4.0, mood='day', light=0.35, light_at=(0, -7.0, 0), key_side=1),
    }
    C.build_cameras('heist', actors, specs, shake=0.3)
    C.shot_lights('heist', actors, specs, mood='day', power=0.35, key_side=1)
