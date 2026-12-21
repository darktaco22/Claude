"""The street (hook 1, verse 2nd half, outro): a wet four-lane Houston street under a freeway overpass at night.
Sodium cobra-head lamps, haze, a downtown skyline, storefront signs, the candy slab parked at the curb with the trunk
popped (neon sign), onlookers, a crew with 2005 Bluetooth earpieces, a cop with a flashlight and strobes, a green
ROME road sign. Zach swangs in place, rolls through some shots, and rolls away under the freeway at the end.

World layout (metres): the street runs along Y (x in [-6, 6]), Zach's home mark is the origin facing -Y (toward most
cameras); the freeway deck crosses overhead at y in [5, 17]; the slab is parked at (4.4, 3.4) nose to +Y."""
import math
import random

import bpy
from mathutils import Matrix, Vector

import common as C
import edl
import lightrig
import polyhaven
import rvkit as K
import slabcar
import zach

lightrig.MOODS['hype'] = ((1.0, 0.9, 0.8), (1.0, 0.88, 0.82), (0.85, 0.3, 0.8), (0.3, 0.55, 1.0))
lightrig.MOODS['sodium'] = ((1.0, 0.72, 0.42), (1.0, 0.78, 0.55), (0.35, 0.45, 0.9), (0.85, 0.35, 1.0))
SODIUM = (1.0, 0.5, 0.16)
CAR_AT, CAR_HEADING = Vector((4.4, 3.4, 0)), 180.0     # car local front is -Y; turned 180 its nose points +Y
FONT = '/root/zach_work/fonts/Anton-Regular.ttf'


def S():
    return {s['id']: s for s in C.shots_for('street')}


# ----------------------------------------------------------------------------- set dressing
def wet_asphalt(w, h):
    g = C.plane('street_road', w, h, (0, 0, 0))
    mat = polyhaven.append_material(C.PH, 'asphalt_02', '2k')
    for l in g.data.uv_layers[0].data:
        l.uv = l.uv * (w / 2.0)
    g.data.materials.append(mat)
    pb = [n for n in mat.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'][0]
    rin = pb.inputs['Roughness']
    if rin.is_linked:
        mul = mat.node_tree.nodes.new('ShaderNodeMath')
        mul.operation = 'MULTIPLY'
        mul.inputs[1].default_value = 0.3
        mat.node_tree.links.new(rin.links[0].from_socket, mul.inputs[0])
        mat.node_tree.links.new(mul.outputs[0], rin)
    else:
        rin.default_value = 0.15
    pb.inputs['Coat Weight'].default_value = 0.6
    pb.inputs['Coat Roughness'].default_value = 0.03
    return g


def lane_lines():
    white = C.mat('lane_white', (0.75, 0.75, 0.72), 0.35)
    yellow = C.mat('lane_yellow', (0.85, 0.6, 0.08), 0.35)
    for x in (-0.09, 0.09):                                     # double yellow down the middle
        C.box(f'lane_y{x}', (0.1, 120, 0.004), (x, 0, 0.002), yellow)
    for x in (-2.9, 2.9):                                       # dashed whites between the lanes
        for y in range(-60, 60, 9):
            C.box(f'lane_w{x}_{y}', (0.12, 3.0, 0.004), (x, y, 0.002), white)


def sidewalks():
    conc = C.mat('sidewalk', (0.16, 0.16, 0.155), 0.55)
    curb = C.mat('curb', (0.3, 0.3, 0.29), 0.5)
    for sx in (-1, 1):
        C.box(f'walk{sx}', (5.0, 120, 0.15), (sx * 8.5, 0, 0.075), conc)
        C.box(f'curb{sx}', (0.2, 120, 0.16), (sx * 6.05, 0, 0.08), curb)


def cobra_lamp(name, x, y, side):
    """A tall Texas DOT style cobra-head: grey pole, long arm over the road, sodium lens underneath."""
    grey = C.mat('lamp_pole', (0.22, 0.22, 0.23), 0.45, metal=0.7)
    lens = K.emis('lamp_lens', SODIUM, 9.0)
    h, arm = 9.0, 2.6
    C.cyl(f'{name}_pole', 0.11, h, (x, y, h / 2), grey, verts=16)
    C.box(f'{name}_arm', (arm, 0.08, 0.08), (x - side * arm / 2, y, h - 0.1), grey, rot=(0, -side * 6, 0))
    hx = x - side * (arm + 0.2)
    C.box(f'{name}_head', (0.75, 0.32, 0.16), (hx, y, h + 0.05), grey, bevel=0.04)
    C.box(f'{name}_lens', (0.6, 0.24, 0.02), (hx, y, h - 0.04), lens)
    L = bpy.data.lights.new(f'{name}_L', 'SPOT')
    L.energy, L.color, L.spot_size, L.spot_blend, L.shadow_soft_size = 4500, SODIUM, math.radians(130), 0.6, 0.25
    o = C.link(bpy.data.objects.new(f'{name}_L', L))
    o.location = (hx, y, h - 0.12)


def overpass():
    """The freeway deck overhead: concrete box girder, parapets, round piers, fluorescent strips underneath."""
    conc = C.mat('freeway_conc', (0.26, 0.255, 0.24), 0.75)
    dark = C.mat('freeway_under', (0.12, 0.12, 0.115), 0.8)
    y0, y1, z = 27.0, 39.0, 8.6           # far enough up the street that wide shots see sky above it (at 11 m it read as a garage ceiling)
    C.box('deck', (140, y1 - y0, 1.1), (0, (y0 + y1) / 2, z + 0.55), dark)
    for yy in (y0, y1):
        C.box(f'parapet{yy}', (140, 0.35, 1.0), (0, yy, z + 1.6), conc)
        C.box(f'fascia{yy}', (140, 0.12, 1.3), (0, yy, z + 0.45), conc)
    for x in (-7.6, 7.6):
        for yy in (y0 + 2.5, y1 - 2.5):
            C.cyl(f'pier{x}_{yy}', 0.65, z, (x, yy, z / 2), conc, verts=32)
        C.box(f'bent{x}', (2.2, y1 - y0 - 1.0, 0.9), (x, (y0 + y1) / 2, z - 0.4), conc)
    strip = K.emis('freeway_strip', (0.75, 1.0, 0.85), 6.0)
    for x in (-4.5, 0.0, 4.5):
        C.box(f'strip{x}', (0.12, 1.4, 0.04), (x, (y0 + y1) / 2, z - 0.03), strip)
        p = C.point(f'strip{x}_L', (x, (y0 + y1) / 2, z - 0.25), 250, (0.75, 1.0, 0.85), 0.3)
    # a second, taller flyover far behind for depth (Houston interchange)
    C.box('flyover', (160, 9, 0.9), (0, 66, 14.0), dark)
    for x in range(-60, 61, 20):
        C.cyl(f'flypier{x}', 0.9, 14, (x, 66, 7), conc, verts=24)


def skyline():
    """Downtown towers behind the freeway, windows from a texture, a few rooftop beacons."""
    fac = C.facade_mat('sky_facade', f'{C.TEX}/windows_hou.png', scale=(1 / 24, 1 / 24, 1 / 48), emit=1.4)   # 3 m bays, 3 m floors: real office towers
    rnd = random.Random(22)
    red = K.emis('beacon', (1.0, 0.05, 0.03), 30.0)
    for i in range(26):
        x = rnd.uniform(-90, 90)
        y = rnd.uniform(110, 220)
        w = rnd.uniform(14, 34)
        h = rnd.uniform(40, 190) * (1.0 if abs(x) < 55 else 0.6)
        C.box(f'tower{i}', (w, w * rnd.uniform(0.6, 1.2), h), (x, y, h / 2), fac)
        if h > 120:
            C.sphere(f'beacon{i}', 0.9, (x, y, h + 1.5), red, seg=8)
    for i in range(14):                                         # low blocks the other way (behind the cameras)
        x = rnd.uniform(-70, 70)
        h = rnd.uniform(8, 35)
        C.box(f'south{i}', (18, 14, h), (x, rnd.uniform(-130, -80), h / 2), fac)


def storefronts():
    """Low brick storefronts behind both sidewalks with glowing signs (all made-up names)."""
    brick = C.mat('brick', (0.13, 0.06, 0.045), 0.8)
    glass = C.mat('shop_glass', (0.02, 0.025, 0.03), 0.08, metal=0.2)
    signs = [(-1, -10, 'RIMS & TIRES', (1.0, 0.1, 0.5)), (-1, -24, 'WINGS', (1.0, 0.55, 0.05)),
             (-1, -38, 'PAWN', (0.2, 0.8, 1.0)), (1, -14, 'CANDY PAINT', (0.8, 0.15, 1.0)),
             (1, -30, 'MIXTAPES', (0.15, 1.0, 0.4))]
    for sx in (-1, 1):
        C.box(f'shops{sx}', (6, 50, 6.5), (sx * 14.0, -22, 3.25), brick)
        for y in range(-44, 2, 7):
            C.box(f'win{sx}_{y}', (0.05, 4.6, 2.2), (sx * 10.98, y, 1.6), glass)
            C.point(f'shoplight{sx}_{y}', (sx * 11.6, y, 2.2), 40, (1.0, 0.75, 0.45), 0.4)
    for sx, y, txt, col in signs:
        m = K.emis(f'sign_{txt}', col, 9.0)
        C.text(f'sign_{txt}', txt, (sx * 10.9, y, 3.6), size=0.75, material=m, rot=(90, 0, -90 * sx), font=C.font(FONT),
               extrude=0.03)
        C.point(f'signL_{txt}', (sx * 10.2, y, 3.6), 60, col, 0.8)


def haze():
    hz = bpy.data.materials.new('street_haze')
    hz.use_nodes = True
    nt = hz.node_tree
    nt.nodes.remove(nt.nodes['Principled BSDF'])
    vol = nt.nodes.new('ShaderNodeVolumePrincipled')
    vol.inputs['Density'].default_value = 0.0035
    vol.inputs['Anisotropy'].default_value = 0.45
    vol.inputs['Color'].default_value = (0.9, 0.85, 0.8, 1)
    nt.links.new(vol.outputs[0], nt.nodes['Material Output'].inputs['Volume'])
    C.box('street_haze', (40, 70, 10), (0, -4, 5.0), hz)
    sc = bpy.context.scene
    sc.cycles.volume_step_rate = 5.0
    sc.cycles.volume_max_steps = 64


def rome_sign():
    green = C.mat('hwy_green', (0.0, 0.16, 0.06), 0.4)
    white = K.emis('hwy_white', (0.95, 0.95, 0.92), 0.6)
    grey = C.mat('hwy_post', (0.4, 0.4, 0.42), 0.4, metal=0.8)
    at = Vector((-7.6, -8.5, 0))
    C.box('rome_panel', (3.2, 0.06, 1.6), at + Vector((0, 0, 3.4)), green, bevel=0.04)
    C.box('rome_border', (3.06, 0.065, 1.46), at + Vector((0, -0.001, 3.4)), white)
    C.box('rome_inner', (2.98, 0.07, 1.38), at + Vector((0, -0.003, 3.4)), green)
    f = C.font(FONT)
    C.text('rome_t1', 'ROME', at + Vector((0, -0.04, 3.62)), size=0.62, material=white, rot=(90, 0, 0), font=f)
    C.text('rome_t2', '5,382 MI', at + Vector((0, -0.04, 2.95)), size=0.38, material=white, rot=(90, 0, 0), font=f)
    for dx in (-1.1, 1.1):
        C.cyl(f'rome_post{dx}', 0.06, 4.2, at + Vector((dx, 0.06, 2.1)), grey, verts=12)


# ----------------------------------------------------------------------------- props on Zach's chair
def chair_props(a, sh):
    sw = a.swang
    with K.posing(a):
        bpy.context.view_layer.update()
        sw_inv = sw.matrix_world.inverted()        # posing does not always put the swang at the origin
        base = bpy.data.objects['rv_base']
        bb = [base.matrix_world @ Vector(c) for c in base.bound_box]
        fy, top = min(v.y for v in bb), max(v.z for v in bb)
        pad = bpy.data.objects['rv_armpad1']
        pb = [pad.matrix_world @ Vector(c) for c in pad.bound_box]
        pad_top = max(v.z for v in pb)
        px, py = pad.matrix_world.translation.x, max(v.y for v in pb) - 0.07
        joy = bpy.data.objects['rv_joybox']
        jb = [joy.matrix_world @ Vector(c) for c in joy.bound_box]
        jx, jy0, jtop = joy.matrix_world.translation.x, min(v.y for v in jb), max(v.z for v in jb)
        made = []
        # amber blinkers on the front corners of the base (lane change on a thought)
        by = max(v.y for v in bb)
        amber = K.emis('rv_blinker', (1.0, 0.45, 0.02), 0.0)
        dim = C.mat('rv_blinker_off', (0.35, 0.12, 0.01), 0.3)
        for sx in (-1, 1):                          # his left is +X (he faces -Y): only the left side blinks
            m = amber if sx > 0 else dim
            made.append(C.box(f'rv_blink{sx}', (0.05, 0.02, 0.03), (sx * 0.24, fy - 0.006, top - 0.03), m))
            made.append(C.box(f'rv_blinkR{sx}', (0.05, 0.02, 0.03), (sx * 0.24, by + 0.006, top - 0.03), m))
        bl = C.point('rv_blink_L', (0.24, fy - 0.08, top - 0.03), 0.0, (1.0, 0.45, 0.02), 0.03)
        bl2 = C.point('rv_blink_L2', (0.24, by + 0.08, top - 0.03), 0.0, (1.0, 0.45, 0.02), 0.03)
        made += [bl, bl2]
        # the umbrella drink on his left armrest ("hands been on vacation")
        glass = bpy.data.materials.new('rv_drink_glass')
        glass.use_nodes = True
        g = glass.node_tree.nodes['Principled BSDF']
        g.inputs['Transmission Weight'].default_value = 1.0
        g.inputs['Roughness'].default_value = 0.02
        g.inputs['IOR'].default_value = 1.45
        juice = C.mat('rv_drink', (0.9, 0.25, 0.05), 0.15)
        d0 = Vector((px, py, pad_top))
        drink = [C.cyl('rv_drink_glass', 0.028, 0.09, d0 + Vector((0, 0, 0.045)), glass, verts=24),
                 C.cyl('rv_drink_juice', 0.025, 0.07, d0 + Vector((0, 0, 0.037)), juice, verts=24),
                 C.cyl('rv_drink_straw', 0.0035, 0.13, d0 + Vector((0.01, 0, 0.1)), C.mat('straw', (0.1, 0.8, 0.3), 0.4),
                       rot=(0, 12, 0), verts=8)]
        bpy.ops.mesh.primitive_cone_add(vertices=8, radius1=0.055, depth=0.025, location=d0 + Vector((-0.02, 0, 0.14)))
        umb = bpy.context.active_object
        umb.name = 'rv_drink_umbrella'
        umb.rotation_euler = (0, math.radians(-18), 0)
        umb.data.materials.append(C.mat('umbrella', (1.0, 0.2, 0.55), 0.5))
        stick = C.cyl('rv_drink_stick', 0.0015, 0.12, d0 + Vector((-0.012, 0, 0.09)), C.mat('stick', (0.8, 0.7, 0.5), 0.6),
                      rot=(0, -18, 0), verts=6)
        drink += [umb, stick]
        made += drink
        # battery screen on the joystick box (Battery on ninety)
        # one panel tilted 35 degrees toward the viewer, cells and "90%" on its face (centred text; the old text
        # stood behind the bezel, which faced away, and only the bottoms of the digits showed)
        tilt = math.radians(35)
        v_ax, n_ax = Vector((0, math.cos(tilt), math.sin(tilt))), Vector((0, -math.sin(tilt), math.cos(tilt)))
        c = Vector((jx, jy0 + 0.016, jtop + 0.008))
        scr = C.box('rv_batt_scr', (0.056, 0.026, 0.004), tuple(c), C.mat('rv_batt_bezel', (0.01, 0.01, 0.012), 0.2),
                    rot=(35, 0, 0))
        green = K.emis('rv_batt_green', (0.2, 1.0, 0.35), 4.0)
        face_c = c + n_ax * 0.0024
        txt = C.text('rv_batt_txt', '90%', tuple(face_c + Vector((0.012, 0, 0))), size=0.012, material=green,
                     rot=(35, 0, 0), font=C.font(FONT))
        cells = [C.box(f'rv_batt_cell{i}', (0.0035, 0.009, 0.001), tuple(face_c + Vector((-0.021 + i * 0.0048, 0, 0))),
                       green, rot=(35, 0, 0)) for i in range(4)]
        made += [scr, txt] + cells
    for o in made:
        mw = o.matrix_world.copy()
        o.parent = sw
        o.matrix_parent_inverse = sw_inv            # made in world space while posed: undo the swang's pose-time matrix
    bpy.context.view_layer.update()
    # blink during the lane change
    ks, lk = [(1, 0.0)], [(1, 0.0)]
    t = sh['v12a']['t0'] + 0.1
    while t < sh['v12b']['t1']:
        ks += [(K.fr(t), 12.0), (K.fr(t + 0.36), 0.0)]
        lk += [(K.fr(t), 1.5), (K.fr(t + 0.36), 0.0)]
        t += 0.72
    K.key_socket(K.strength_socket(amber), ks)
    K.keys(bl.data, 'energy', lk, 'CONSTANT')
    K.keys(bpy.data.objects['rv_blink_L2'].data, 'energy', lk, 'CONSTANT')
    for o in drink:
        C.key_vis(o, [(sh['v8a']['f0'], sh['v8b']['f1'])])
    return made


def spin_spinners(n_turns_per_s=0.9):
    """Spinners keep spinning when the chair stops: that is the whole point of spinners."""
    f_end = edl.N_FRAMES
    for o in bpy.data.objects:
        if o.name.startswith('rv_wheel') and o.name.endswith('_spin'):
            o.rotation_mode = 'XYZ'
            o.rotation_euler.x = 0
            o.keyframe_insert('rotation_euler', index=0, frame=1)
            o.rotation_euler.x = 2 * math.pi * n_turns_per_s * f_end / K.FPS
            o.keyframe_insert('rotation_euler', index=0, frame=f_end)
            for fc in o.animation_data.action.fcurves:
                for k in fc.keyframe_points:
                    k.interpolation = 'LINEAR'


# ----------------------------------------------------------------------------- the car
def slab():
    car = slabcar.build(trunk_open=True, interior=True)
    root = car['root']
    root.location = CAR_AT
    root.rotation_euler = (0, 0, math.radians(CAR_HEADING))
    bpy.context.view_layer.update()
    # a chrome side mirror on the street side (driver's side, world -X), found by ray-casting the door
    deps = bpy.context.evaluated_depsgraph_get()
    y = CAR_AT.y + 0.95
    hit, loc, nrm, *_ = bpy.context.scene.ray_cast(deps, Vector((CAR_AT.x - 3, y, 0.98)), Vector((1, 0, 0)))
    door = loc if hit else Vector((CAR_AT.x - 1.0, y, 0.98))
    chrome = bpy.data.materials.get('rv_car_chrome')
    mirror_glass = C.mat('rv_mirror_glass', (0.95, 0.95, 0.95), 0.0, metal=1.0)
    m_at = door + Vector((-0.17, 0, 0.12))
    C.cyl('rv_mirror_stalk', 0.012, 0.18, door + Vector((-0.08, 0, 0.06)), chrome, rot=(0, 60, 0), verts=10)
    house = C.cyl('rv_mirror_house', 0.108, 0.05, m_at, chrome, verts=40)      # a big bullet mirror
    face = C.cyl('rv_mirror_face', 0.098, 0.004, m_at, mirror_glass, verts=40)
    for p in face.data.polygons:
        p.use_smooth = False          # smooth shading bent the flat glass into a convex dome: his face was a speck
    return car, m_at, house, face


def aim_disc(obj, normal, at, back=0.0):
    obj.rotation_mode = 'QUATERNION'
    obj.rotation_quaternion = normal.to_track_quat('Z', 'Y')
    obj.location = at - normal * back


# ----------------------------------------------------------------------------- people
def onlookers(sh):
    on1 = C.person('Male_Adult_10', 'on1')
    on2 = C.person('Female_Adult_03', 'on2')
    on1.place((-6.9, -1.4), 75, z=0.15)
    on2.place((-6.6, -2.7), 62, z=0.15)
    for a, arms, head in ((on1, 'down', (0, 0, 0)), (on2, 'hips', (5, 0, 0))):
        C.stand(a, arms, head)
        C.key_pose(a, 1)
    # h6: on1 brings up a flip phone, thumb ready, waiting to catch him typing
    C.stand(on1, 'down')
    C.key_pose(on1, sh['h6']['f0'] - 1)
    C.stand(on1, 'phone', (0, 12, 0))
    C.key_pose(on1, sh['h6']['f0'] + 4)
    C.key_pose(on1, sh['h7']['f1'])
    with C.posing(on1):
        C._stand(on1, 'phone', (0, 12, 0))
        hp = (C.hand_point(on1, 'L')[0] + C.hand_point(on1, 'R')[0]) / 2
        phone = flip_phone('on1_phone', hp + Vector((0, -0.03, 0.04)))
        for o in phone:
            K.on_bone(o, on1.rig, 'Bip01 R Hand')
    for o in phone:
        C.key_vis(o, [(sh['h6']['f0'] + 2, sh['h7']['f1'])])
    for a in (on1, on2):
        C.key_vis(a.root, [(sh['h1']['f0'], sh['h10']['f1']), (sh['o1']['f0'], sh['o4']['f1'])])
    return on1, on2


def flip_phone(name, at):
    silver = C.mat('flip_silver', (0.55, 0.56, 0.6), 0.25, metal=0.9)
    scr = K.emis('flip_screen', (0.35, 0.65, 1.0), 2.5)
    lo = C.box(f'{name}_lo', (0.045, 0.012, 0.085), at, silver, rot=(15, 0, 0), bevel=0.006)
    hi = C.box(f'{name}_hi', (0.045, 0.012, 0.085), at + Vector((0, 0.03, 0.08)), silver, rot=(-35, 0, 0), bevel=0.006)
    s = C.box(f'{name}_scr', (0.034, 0.002, 0.045), at + Vector((0, 0.022, 0.085)), scr, rot=(-35, 0, 0))
    return [lo, hi, s]


def earpiece(a, i):
    """A 2005 Bluetooth earpiece on the right ear with a blinking blue LED."""
    grey = C.mat('bt_grey', (0.08, 0.08, 0.09), 0.3, metal=0.4)
    with C.posing(a):
        e = zach._world_head(a.rig, 'Bip01 REye')
        ear = e + Vector((-0.072, 0.075, -0.018))
        body = C.box(f'bt{i}', (0.014, 0.055, 0.018), ear + Vector((-0.006, -0.02, -0.004)), grey, rot=(0, 0, 0), bevel=0.006)
        led_m = K.emis(f'bt_led{i}', (0.15, 0.45, 1.0), 0.0)
        led = C.sphere(f'bt_led{i}', 0.0028, ear + Vector((-0.014, -0.045, -0.004)), led_m, seg=8)
        for o in (body, led):
            K.on_bone(o, a.rig, 'Bip01 Head')
    ks = [(1, 0.0)]
    f = 1 + i * 7
    while f < edl.N_FRAMES:
        ks += [(f, 25.0), (f + 3, 0.0)]
        f += 22
    K.key_socket(K.strength_socket(led_m), ks)


def crew(sh):
    out = []
    spots = [((-2.2, -4.0), 15, 'scratch', (-35, -4, 6)), ((-2.85, -4.5), 22, 'hips', (-40, -6, -5)),
             ((-1.55, -4.55), 8, 'hips', (-30, -8, 4))]
    for i, (av, (xy, hd, arms, head)) in enumerate(zip(('Male_Adult_02', 'Male_Adult_13', 'Male_Adult_20'), spots)):
        a = C.person(av, f'crew{i}')
        a.place(xy, hd)
        C.stand(a, arms, head)
        C.key_pose(a, 1)
        earpiece(a, i)
        C.key_vis(a.root, [(sh['v7a']['f0'], sh['v7b']['f1'])])
        out.append(a)
    return out


def cop(sh, zach_a):
    """The cop: walks up behind his flashlight (feet stay out of frame), finds the grill, then lowers the light."""
    c = C.person('Security_Male_01', 'cop')
    t0, t1 = sh['v9a']['t0'], sh['v10b']['t1']
    p0, p1 = Vector((0.55, -6.0)), Vector((0.55, -2.35))
    for t in (sh['v9a']['t0'] - 0.1, sh['v9a']['t1'] - 0.2):
        u = (t - sh['v9a']['t0']) / (sh['v9a']['t1'] - sh['v9a']['t0'])
        u = max(0.0, min(1.0, u))
        p = p0.lerp(p1, u)
        c.key_place(K.fr(t), (p.x, p.y), 0)
    for fc in c.root.animation_data.action.fcurves:
        for k in fc.keyframe_points:
            k.interpolation = 'LINEAR'
    C.stand(c, 'point', (0, 6, 0))
    C.key_pose(c, sh['v9a']['f0'])
    C.key_pose(c, sh['v10b']['f0'] + 10)
    C.stand(c, 'down', (0, 14, 0))
    C.key_pose(c, sh['v10b']['f0'] + 22)
    black = C.mat('flashlight', (0.02, 0.02, 0.02), 0.3, metal=0.5)
    with C.posing(c):
        C._stand(c, 'point', (0, 6, 0))
        hp = C.hand_point(c, 'R')[0]
        fl = C.cyl('cop_flashlight', 0.018, 0.24, hp + Vector((0, -0.06, 0)), black, rot=(90, 0, 0), verts=12)
        K.on_bone(fl, c.rig, 'Bip01 R Hand')
    L = bpy.data.lights.new('cop_beam', 'SPOT')
    L.energy, L.color, L.spot_size, L.spot_blend, L.shadow_soft_size = 0, (0.95, 0.97, 1.0), math.radians(14), 0.25, 0.01
    beam = C.link(bpy.data.objects.new('cop_beam', L))
    sc = bpy.context.scene
    for f in range(sh['v9a']['f0'] - 1, sh['v10b']['f1'] + 2):
        sc.frame_set(f)
        bpy.context.view_layer.update()
        tip = fl.matrix_world @ Vector((0, 0, -0.13))
        face = zach._world_head(zach_a.rig, 'Bip01 Head') + Vector((0, -0.05, 0.02))
        t = f / K.FPS
        if t < sh['v10a']['t0']:
            tgt = face + Vector((0.0, 0, -0.15 + 0.15 * min(1, (t - sh['v9a']['t0']) / 1.5)))
        elif t < sh['v10b']['t0'] + 0.6:
            tgt = face + Vector((0, 0, -0.07))                      # on the grill
        else:
            u = min(1.0, (t - sh['v10b']['t0'] - 0.6) / 0.5)
            tgt = face.lerp(Vector((face.x, face.y + 0.6, 0.0)), u)  # lowered to the road, defeated
        beam.location = tip
        beam.rotation_euler = (tgt - tip).to_track_quat('-Z', 'Y').to_euler()
        beam.data.energy = 60.0 if sh['v9a']['f0'] <= f <= sh['v10b']['f1'] else 0.0
        beam.keyframe_insert('location', frame=f)
        beam.keyframe_insert('rotation_euler', frame=f)
        beam.data.keyframe_insert('energy', frame=f)
    C.key_vis(c.root, [(sh['v9a']['f0'], sh['v10b']['f1'])])     # hide last: a zero-scale root can't be posed
    return c


def cop_car(sh):
    """Unmarked dark cruiser silhouette parked behind the cameras with a strobing red and blue light bar."""
    body = C.mat('cruiser', (0.01, 0.01, 0.012), 0.25, metal=0.4)
    at = Vector((2.6, -13.0, 0))
    C.box('cruiser_body', (1.9, 4.9, 0.75), at + Vector((0, 0, 0.62)), body, bevel=0.12)
    C.box('cruiser_cabin', (1.6, 2.4, 0.6), at + Vector((0, 0.3, 1.25)), body, bevel=0.15)
    red, blue = K.emis('bar_red', (1.0, 0.02, 0.02), 0.0), K.emis('bar_blue', (0.05, 0.2, 1.0), 0.0)
    C.box('bar_r', (0.6, 0.22, 0.1), at + Vector((0.35, 0.2, 1.62)), red)
    C.box('bar_b', (0.6, 0.22, 0.1), at + Vector((-0.35, 0.2, 1.62)), blue)
    lr = C.point('bar_r_L', Vector((1.6, -5.5, 1.8)), 0.0, (1.0, 0.03, 0.03), 0.3)       # strobe spill, between car and him
    lb = C.point('bar_b_L', Vector((-0.6, -5.5, 1.8)), 0.0, (0.05, 0.2, 1.0), 0.3)
    rk, bk, rl, blk = [(1, 0.0)], [(1, 0.0)], [(1, 0.0)], [(1, 0.0)]
    f, i = sh['v9a']['f0'], 0
    while f <= sh['v10b']['f1']:
        on_r = (i // 2) % 2 == 0
        rk.append((f, 40.0 if on_r else 0.0))
        bk.append((f, 0.0 if on_r else 45.0))
        rl.append((f, 900.0 if on_r else 0.0))
        blk.append((f, 0.0 if on_r else 1100.0))
        f += 2
        i += 1
    for sock, k in ((K.strength_socket(red), rk), (K.strength_socket(blue), bk)):
        k.append((f, 0.0))
        K.key_socket(sock, k)
    rl.append((f, 0.0))
    blk.append((f, 0.0))
    K.keys(lr.data, 'energy', rl, 'CONSTANT')
    K.keys(lb.data, 'energy', blk, 'CONSTANT')


# ----------------------------------------------------------------------------- Zach's path
def zach_path(a, sh, mirror_spot):
    """Home mark at the origin; rolling moves in a few shots (cuts are jumps, so each segment is keyed on its own)."""
    P0 = ((0.0, 0.0), 180.0)
    segs = []                       # (t0, t1, fn(u) -> ((x, y), heading))
    def static(p):
        return lambda u: p
    def line(p, q, h, ease=False):
        def f(u):
            if ease:
                u = u * u * (3 - 2 * u)
            return ((p[0] + (q[0] - p[0]) * u, p[1] + (q[1] - p[1]) * u), h)
        return f
    T0 = sh['h1']['t0']
    segs.append((T0, sh['h1']['t1'], line((0, 7), (0, 0), 180)))
    segs.append((sh['h1']['t1'], sh['v11a']['t0'], static(P0)))
    def rolling(u):
        t = sh['v11a']['t0'] + u * (sh['v12b']['t1'] - sh['v11a']['t0'])
        y = 9.0 - 18.0 * u
        w = min(1.0, max(0.0, (t - sh['v12a']['t0'] - 0.3) / 1.8))
        x = -3.9 * (w * w * (3 - 2 * w))
        return ((x, y), 180.0 + 9.0 * math.sin(w * math.pi))
    segs.append((sh['v11a']['t0'], sh['v12b']['t1'], rolling))
    segs.append((sh['v13a']['t0'], sh['v14b']['t0'], static(P0)))
    segs.append((sh['v14b']['t0'], sh['v14b']['t1'], line((-4.0, 1.5), (-4.0, -4.6), 180)))
    segs.append((sh['v15a']['t0'], sh['v16']['t0'], static(mirror_spot)))
    segs.append((sh['v16']['t0'], sh['o3']['t0'], static(P0)))
    segs.append((sh['o3']['t0'], sh['o3']['t1'], line((5.6, -1.5), (1.0, -1.5), 270)))
    segs.append((sh['o4']['t0'], sh['o4']['t1'], line((0, 0), (0, 24), 0, ease=True)))
    # o4 turns him around first: heading 180 -> 0 over the first second (a slow U-turn on the spot)
    r = a.root
    for t0, t1, fn in segs:
        f0, f1 = K.fr(t0), K.fr(t1)
        for f in range(f0, f1 + 1, 2):
            u = (f - f0) / max(1, f1 - f0)
            (x, y), h = fn(u)
            if t0 == sh['o4']['t0']:
                h = 180 + 180 * min(1.0, (f - f0) / (K.FPS * 1.2))
            a.place((x, y), h)
            r.keyframe_insert('location', frame=f)
            r.keyframe_insert('rotation_euler', frame=f)
    for fc in r.animation_data.action.fcurves:
        for k in fc.keyframe_points:
            k.interpolation = 'LINEAR'


# ----------------------------------------------------------------------------- build
def build():
    sc = bpy.context.scene
    sh = S()
    C.world_hdri('qwantani_night_puresky', 0.4, rot_deg=40, tint=(0.7, 0.78, 1.0))   # open night sky: the arcade HDRI read as a garage ceiling
    wet_asphalt(40, 160)
    lane_lines()
    sidewalks()
    overpass()
    skyline()
    storefronts()
    rome_sign()
    haze()
    for y in range(-48, 40, 16):
        cobra_lamp(f'lampL{y}', -6.6, y, -1)
        cobra_lamp(f'lampR{y}', 6.6, y + 8, 1)
    # magenta and blue kickers (the video look), off camera at street level
    for name, loc, col, e in (('kick_mag', (-9, 2, 2.5), (1.0, 0.15, 0.75), 260), ('kick_blue', (9, -3, 3.0), (0.2, 0.45, 1.0), 320)):
        C.area(name, loc, (0, 0, 1.0), 1.5, e, col)
        bpy.data.objects[name].visible_camera = False
    car, m_at, house, face = slab()

    a = K.zach_rv()
    # the mirror spot: his right temple faces the mirror so the chip shows in it
    to_m = Vector((-1.1, -1.3))
    spot = (m_at.x + to_m.x, m_at.y + to_m.y)
    right = (-to_m).normalized()
    fwd = Vector((-right.y, right.x))                      # facing = right turned 90 degrees CCW
    h_m = math.degrees(math.atan2(fwd.x, fwd.y)) % 360
    zach_path(a, sh, (spot, h_m))
    chair_props(a, sh)
    spin_spinners()
    on1, on2 = onlookers(sh)
    crew_ = crew(sh)
    cop_ = cop_car(sh)
    cop_a = None

    # ---- animation, hook 1
    B = edl.BEAT
    K.groove(a, sh['h1']['t0'], sh['h3']['t0'], swang=8, nod=6, grin=0.3)
    K.groove(a, sh['h3']['t0'], sh['h4']['t0'], swang=8, nod=6, grin=1.0)
    K.groove(a, sh['h4']['t0'], sh['h5']['t0'], swang=4, nod=4, grin=0.0, head=(-10, 0, 0))
    K.groove(a, sh['h5']['t0'], sh['h6']['t0'], swang=10, nod=7, grin=0.8)
    K.groove(a, sh['h6']['t0'], sh['h8']['t0'], swang=0, sway=0, roll=0, nod=3, grin=0.0)       # hands dead still
    K.groove(a, sh['h8']['t0'], sh['h9']['t0'], swang=6, nod=0, grin=0.9,
             shake=(sh['h8']['t0'] + 0.1, sh['h8']['t1']))
    K.groove(a, sh['h9']['t0'], sh['h10']['t0'], swang=9, hop=0.07, hop_on=(0, 1, 2, 3), nod=6, grin=0.8)
    K.groove(a, sh['h10']['t0'], sh['h10']['t1'], swang=6, nod=0, grin=1.0, shake=(sh['h10']['t0'], sh['h10']['t1']))
    K.chip(a, [sh['h4']['t0'] + 0.55, sh['h4']['t0'] + 0.85, sh['h4']['t0'] + 1.6,
               sh['v15a']['t0'] + 0.5, sh['v15a']['t0'] + 0.95, sh['v15a']['t0'] + 1.4,
               sh['v15b']['t0'] + 0.3, sh['v15b']['t0'] + 0.75, sh['v15b']['t0'] + 1.2])
    # ---- verse 2nd half
    K.groove(a, sh['v7a']['t0'], sh['v7b']['t0'], swang=5, nod=5, grin=0.0)
    K.hold(a, sh['v7b']['t0'], sh['v8a']['t0'], head=(8, -4, 0), grin=0.0, brow=-0.3)          # not impressed
    K.groove(a, sh['v8a']['t0'], sh['v9a']['t0'], swang=4, sway=0.01, nod=4, grin=0.5)
    K.hold(a, sh['v9a']['t0'], sh['v10a']['t0'], head=(0, -3, 0), grin=0.0, every=0.9, amp=0.6)
    K.hold(a, sh['v10a']['t0'], sh['v11a']['t0'], head=(0, -6, 0), grin=1.0, every=0.9, amp=0.8)
    K.groove(a, sh['v11a']['t0'], sh['v13a']['t0'], swang=2, sway=0.01, roll=0.8, nod=5, grin=0.6)
    K.groove(a, sh['v13a']['t0'], sh['v14a']['t0'], swang=9, hop=0.08, hop_on=(0, 2), nod=7, grin=0.9)
    K.groove(a, sh['v14a']['t0'], sh['v15a']['t0'], swang=4, nod=5, grin=0.4)
    K.hold(a, sh['v15a']['t0'], sh['v16']['t0'], head=(0, 0, 0), grin=0.0, every=1.1, amp=0.7)
    K.groove(a, sh['v16']['t0'], sh['v16']['t1'], swang=8, nod=6, grin=0.8)
    # chair dead still while the cop is there and at the mirror (groove above keyed the chair through them)
    quiet = [(sh['v7b']['t0'], sh['v8a']['t0']), (sh['v9a']['t0'], sh['v11a']['t0']), (sh['v14a']['t0'], sh['v14b']['t0']),
             (sh['v15a']['t0'], sh['v16']['t0'])]
    # ---- outro: slow and heavy
    K.groove(a, sh['o1']['t0'], sh['o4']['t1'], swang=11, sway=0.03, roll=2.0, nod=4, grin=lambda t: 0.9 if t < sh['o3']['t0'] else 0.5)
    _quiet(a, quiet)
    cop_a = cop(sh, a)

    # ---- cameras
    bpy.context.view_layer.update()
    sc.frame_set(sh['h7']['f0'])
    watch = bpy.data.objects['rv_watch_case'].matrix_world.translation.copy()
    sc.frame_set(sh['v8a']['f0'])
    drink = bpy.data.objects['rv_drink_glass'].matrix_world.translation.copy()
    lap = bpy.data.objects['rv_watch_case'].matrix_world.translation.copy()
    sc.frame_set(sh['v13a']['f0'])
    caps = [o for o in bpy.data.objects if o.name.startswith('rv_wheel') and o.name.endswith('_cap')]
    wheel = min(caps, key=lambda o: o.matrix_world.translation.x).matrix_world.translation.copy()
    sc.frame_set(sh['v14a']['f0'])
    batt = bpy.data.objects['rv_batt_scr'].matrix_world.translation.copy()
    sc.frame_set(sh['v15a']['f0'])
    temple = zach._world_head(a.rig, 'Bip01 REye') + Vector((0, 0, 0.02))
    # over his right shoulder into the mirror (the rear-view shot): from the street side his face was a speck in it
    head_c = zach._world_head(a.rig, 'Bip01 Head')
    r3m, f3m = Vector((right.x, right.y, 0)), Vector((fwd.x, fwd.y, 0))
    cam_m = head_c - f3m * 0.22 + r3m * 0.30 + Vector((0, 0, 0.05))   # clear of the headrest
    n = ((cam_m - m_at).normalized() + (temple - m_at).normalized()).normalized()
    aim_disc(house, n, m_at, back=0.027)
    aim_disc(face, n, m_at, back=0.0)
    # his face toward the mirror is in shadow: a soft key from the car side, on for the mirror shot only (the chip CU keeps its dark side for the LED),
    # hidden from camera and from reflections (the mirror must show him, not a light panel)
    mk_at = temple + (m_at - temple) * 0.45 + Vector((0, 0, 0.35))
    mk = C.area('mirror_key', tuple(mk_at), tuple(temple), 0.3, 0.0, (1.0, 0.8, 0.7))
    mk.visible_camera = mk.visible_glossy = False
    K.keys(mk.data, 'energy', [(1, 0.0), (sh['v15a']['f0'] - 1, 0.0), (sh['v15a']['f0'], 15.0), (sh['v15a']['f1'], 15.0),
                               (sh['v15a']['f1'] + 1, 0.0)], 'CONSTANT')
    sc.frame_set(sh['o3']['f0'])
    sign = bpy.data.objects['rv_car_sign2'].matrix_world.translation.copy()      # the car's trunk sign
    sc.frame_set(sh['v15b']['f0'])
    chip_p = bpy.data.objects['rv_chip'].matrix_world.translation.copy()
    r3 = Vector((right.x, right.y, 0))
    f3 = Vector((fwd.x, fwd.y, 0))
    lid = car['lid'].matrix_world.translation.copy()
    print('STREET watch', tuple(round(v, 2) for v in watch), 'wheel', tuple(round(v, 2) for v in wheel),
          'mirror', tuple(round(v, 2) for v in m_at), 'sign', tuple(round(v, 2) for v in sign))
    Z = dict(subject='zach', mood='sodium', light=0.3)
    specs = {
        'h1': dict(Z, size='EWS', angle=-6, cam_at=(1.2, -9.0, 4.2), cam_at1=(0.8, -8.0, 0.9), lens=24, fstop=5.6),
        'h2': dict(subject='on1', **{'with': ['on2']}, size='MS', angle='eye', bearing=-20, lens=40, fstop=2.8,
                   move='push', amount=0.1, mood='sodium', light=0.4, frame='center'),
        'h3': dict(Z, size='MS', angle='low', bearing=-30, lens=32, fstop=2.8, move='arc', amount=20, frame='center'),
        'h4': dict(Z, size='CU', angle=-4, bearing=78, lens=85, fstop=2.0, move='push', amount=0.2, frame='center',
                   look_offset=(-0.04, 0, 0.02)),
        'h5': dict(Z, size='MS', angle=-30, bearing=-15, lens=12, frame='center'),
        'h6': dict(subject='on1', size='MCU', angle='eye', bearing=35, lens=60, fstop=2.0, frame='right', mood='sodium',
                   light=0.4, move='push', amount=0.12),
        'h7': dict(Z, frame='center', look_at=tuple(watch + Vector((-0.07, -0.02, 0))), cam_at=tuple(watch + Vector((0.36, -0.40, 0.22))),
                   cam_at1=tuple(watch + Vector((0.30, -0.33, 0.18))), lens=50, fstop=4.0),
        'h8': dict(Z, size='CU', angle='eye', bearing=-12, lens=65, fstop=2.0, frame='center'),
        'h9': dict(Z, size='WS', angle=-10, bearing=-38, lens=24, fstop=4.0, move='arc', amount=25, frame='left'),
        'h10': dict(Z, size='MCU', angle=-20, bearing=8, lens=12, frame='center'),
        'v7a': dict(subject='crew0', **{'with': ['crew1', 'crew2']}, size='WS', angle='low', bearing=10, lens=24,
                    fstop=2.8, move='arc', amount=-25, mood='sodium', light=0.45, frame='center'),
        'v7b': dict(Z, size='CU', angle='eye', bearing=-25, lens=75, fstop=2.0, frame='right'),
        'v8a': dict(Z, look_at=tuple((lap + drink) / 2), cam_at=tuple((lap + drink) / 2 + Vector((0.25, -0.5, 0.25))),
                    cam_at1=tuple((lap + drink) / 2 + Vector((0.2, -0.42, 0.2))), lens=45, fstop=2.8),
        'v8b': dict(Z, size='WS', angle=-8, bearing=-45, lens=28, fstop=4.0, move='push', amount=0.1, frame='left'),
        'v9a': dict(subject='cop', size='MS', angle='low', bearing=12, lens=40, fstop=2.8, mood='sodium', light=0.15,
                    frame='center', height=1.75),                       # walking up into his own flashlight
        'v9b': dict(Z, size='CU', angle='eye', bearing=-10, lens=70, fstop=2.0, light=0.15, frame='center'),
        'v10a': dict(Z, size='MCU', angle='low', bearing=15, lens=50, fstop=2.0, move='push', amount=0.2, light=0.15,
                     frame='center'),
        'v10b': dict(subject='cop', size='MS', angle='low', bearing=-30, lens=40, fstop=2.8, mood='sodium', light=0.25,
                     frame='center'),
        'v11a': dict(Z, size='MS', angle='eye', bearing=-85, lens=35, fstop=2.8, move='track', frame='center'),
        'v11b': dict(Z, size='WS', angle='worm', bearing=4, lens=20, fstop=4.0, move='pull', amount=0.1, frame='center'),
        'v12a': dict(Z, size='MS', angle=14, bearing=150, lens=32, fstop=4.0, move='track', frame='center', look_offset=(0, 0, -0.25)),   # from behind: blinkers + lane line
        'v12b': dict(Z, size='WS', angle=62, bearing=-20, lens=24, fstop=5.6, frame='center'),
        'v13a': dict(Z, look_at=tuple(wheel), cam_at=tuple(wheel + Vector((-0.42, -0.22, -0.06))),
                     cam_at1=tuple(wheel + Vector((-0.36, -0.3, -0.05))), lens=20, fstop=8),
        'v13b': dict(Z, size='MS', angle='worm', bearing=-25, lens=24, fstop=4.0, frame='center'),
        'v14a': dict(Z, look_at=tuple(batt), cam_at=tuple(batt + Vector((0.0, -0.2, 0.2))),
                     cam_at1=tuple(batt + Vector((0.0, -0.16, 0.16))), lens=50, fstop=5.6),
        'v14b': dict(Z, look_at=(-5.6, -5.0, 1.9), cam_at=(-4.4, -14.0, 0.9), cam_at1=(-4.6, -13.4, 0.9), lens=22, fstop=8),
        'v15a': dict(Z, look_at=tuple(m_at), cam_at=tuple(cam_m), cam_at1=tuple(cam_m + (m_at - cam_m) * 0.04),
                     lens=110, fstop=4.0, focus=(cam_m - m_at).length * 0.98 + (temple - m_at).length,   # focus in the mirror
                     ignore=('zach',)),
        'v15b': dict(Z, look_at=tuple(chip_p + f3 * 0.02), cam_at=tuple(chip_p + r3 * 0.55 + f3 * 0.18 - Vector((0, 0, 0.04))),
                     cam_at1=tuple(chip_p + r3 * 0.40 + f3 * 0.13 - Vector((0, 0, 0.03))), lens=70, fstop=2.8),
        'v16': dict(Z, look_at=(0.6, 1.5, 2.6), cam_at=(-3.2, -13.0, 0.3), cam_at1=(-2.8, -11.5, 0.28), lens=18, fstop=8),
        'o1': dict(Z, size='EWS', angle=-10, bearing=12, lens=22, fstop=5.6, move='push', amount=0.15, frame='center'),
        'o2': dict(Z, size='MS', angle='low', bearing=-50, lens=28, fstop=2.8, move='arc', amount=35, frame='left'),
        'o3': dict(Z, look_at=tuple(sign), cam_at=tuple(Vector((CAR_AT.x + 0.1, -5.0, 1.0))),
                   cam_at1=tuple(Vector((CAR_AT.x - 0.1, -4.5, 1.05))), lens=40, fstop=2.8),
        'o4': dict(Z, size='WS', angle=-12, cam_at=(0.6, -6.0, 1.2), cam_at1=(0.2, -5.0, 6.5), lens=24, fstop=5.6),
    }
    for v in specs.values():
        if v.get('subject') == 'zach':
            v.setdefault('height', 1.45)
    actors = {'zach': a, 'on1': on1, 'on2': on2, 'cop': cop_a, **{f'crew{i}': c for i, c in enumerate(crew_)}}
    for k in ('h7', 'v8a', 'v13a', 'v14a', 'v15a'):
        specs[k]['locked'] = True              # no handheld shake on inserts: centimetres matter at 0.2-0.4 m
    C.build_cameras('street', actors, specs, shake=0.2)
    # re-aim the mirror from where the v15a camera really is mid-shot (a 4 cm camera drop sent the reflection over
    # his head into the sky)
    sc.frame_set((sh['v15a']['f0'] + sh['v15a']['f1']) // 2)
    cam_real = bpy.data.objects['cam_v15a'].matrix_world.translation.copy()
    temple_mid = zach._world_head(a.rig, 'Bip01 REye') + Vector((0, 0, 0.0))
    n = ((cam_real - m_at).normalized() + (temple_mid - m_at).normalized()).normalized()
    aim_disc(house, n, m_at, back=0.027)
    aim_disc(face, n, m_at, back=0.0)
    K.fisheye(['h5', 'h10'])
    C.shot_lights('street', actors, specs, mood='sodium', power=0.3, key_side=-1, height=1.3)
    solids = [o for o in a.chair if o.type == 'MESH' and not any(k in o.name for k in ('sign', 'neon', 'spk'))]
    K.clip_gate(a, solids, every=24, label='street')


def _quiet(a, spans):
    """Hold the chair still (no swang) over these cut-time spans."""
    fcs = a.swang.animation_data.action.fcurves
    for t0, t1 in spans:
        f0, f1 = K.fr(t0), K.fr(t1)
        for fc in fcs:
            for kp in [k for k in fc.keyframe_points if f0 - 1 <= k.co.x <= f1 + 1][::-1]:
                fc.keyframe_points.remove(kp)
        K.still_chair(a, t0, t1)
