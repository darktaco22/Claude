"""The ride (hook 2): the slab cruising a Houston freeway at night with Zach's candy chair ratchet-strapped on the roof,
the trunk popped and the neon sign lit. A woman drives (only ever seen from behind or the side, never named); Zach
rides passenger. The car stays at the origin and a 640 m stretch of freeway scrolls past, so every camera
is a tracking shot for free; motion blur streaks the lamps.

Car at the origin, nose to -Y. Scenery travels +Y at SPEED."""
import math
import random

import bpy
from mathutils import Vector

import common as C
import edl
import lightrig
import look05
import polyhaven
import rvkit as K
import slabcar
import slabchair
import zach

lightrig.MOODS['sodium'] = ((1.0, 0.72, 0.42), (1.0, 0.78, 0.55), (0.35, 0.45, 0.9), (0.85, 0.35, 1.0))
SODIUM = (1.0, 0.5, 0.16)
SPEED = 20.0          # m/s (45 mph: slab speed)
TILE = 60.0           # scenery repeats every TILE metres


def S():
    return {s['id']: s for s in C.shots_for('ride')}


def cyclic(obj, path, index, v0, v1, f0, f1):
    """Key obj.path[index] from v0 at f0 to v1 at f1, linear, repeating forever (Cycles modifier, no offset:
    REPEAT_OFFSET drifted the freeway 1.8 km away by the ride shots)."""
    getattr(obj, path)[index] = v0
    obj.keyframe_insert(path, index=index, frame=f0)
    getattr(obj, path)[index] = v1
    obj.keyframe_insert(path, index=index, frame=f1)
    fc = obj.animation_data.action.fcurves.find(path, index=index)
    for k in fc.keyframe_points:
        k.interpolation = 'LINEAR'
    mod = fc.modifiers.new('CYCLES')
    mod.mode_before = mod.mode_after = 'REPEAT'          # the tile is periodic: a sawtooth is seamless


# ----------------------------------------------------------------------------- the freeway (scrolls)
def freeway(scroll, sh):
    made = []
    L = 640.0
    road = C.plane('fw_road', 30, L, (0, 0, 0))
    mat = polyhaven.append_material(C.PH, 'asphalt_02', '2k')
    for l in road.data.uv_layers[0].data:
        l.uv = Vector((l.uv.x * 15, l.uv.y * L / 2))
    road.data.materials.append(mat)
    pb = [n for n in mat.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'][0]
    pb.inputs['Coat Weight'].default_value = 0.5
    # darker, cooler asphalt: lit by sodium and smeared by motion blur the stock albedo read as a wooden floor
    base = pb.inputs['Base Color']
    if base.links:
        mul = mat.node_tree.nodes.new('ShaderNodeMix')
        mul.data_type, mul.blend_type = 'RGBA', 'MULTIPLY'
        mul.inputs['Factor'].default_value = 1.0
        mul.inputs[7].default_value = (0.42, 0.44, 0.5, 1.0)
        mat.node_tree.links.new(base.links[0].from_socket, mul.inputs[6])
        mat.node_tree.links.new(mul.outputs[2], base)
    pb.inputs['Coat Roughness'].default_value = 0.05
    made.append(road)
    white = C.mat('fw_white', (0.75, 0.75, 0.72), 0.35)
    conc = C.mat('fw_barrier', (0.3, 0.3, 0.29), 0.7)
    grey = C.mat('fw_pole', (0.22, 0.22, 0.23), 0.45, metal=0.7)
    lens = K.emis('fw_lens', SODIUM, 9.0)
    y = -L / 2
    while y < L / 2:
        for x in (-5.55, -1.85, 1.85, 5.55):
            made.append(C.box(f'fw_dash{x}_{y:.0f}', (0.12, 3.0, 0.004), (x, y, 0.002), white))
        y += 12.0
    for sx in (-1, 1):
        made.append(C.box(f'fw_jersey{sx}', (0.6, L, 0.5), (sx * 7.6, 0, 0.25), conc))
        made.append(C.box(f'fw_jersey_top{sx}', (0.25, L, 0.35), (sx * 7.6, 0, 0.67), conc))
    lamps = []
    y = -L / 2
    i = 0
    while y < L / 2:
        for sx in (-1, 1):
            yy = y + (0 if sx < 0 else TILE / 4)
            x = sx * 7.6
            made.append(C.cyl(f'fw_pole{i}_{sx}', 0.1, 10.0, (x, yy, 5.85), grey, verts=12))
            made.append(C.box(f'fw_arm{i}_{sx}', (2.4, 0.08, 0.08), (x - sx * 1.2, yy, 10.7), grey))
            made.append(C.box(f'fw_head{i}_{sx}', (0.7, 0.3, 0.15), (x - sx * 2.5, yy, 10.75), grey))
            made.append(C.box(f'fw_lens{i}_{sx}', (0.56, 0.22, 0.02), (x - sx * 2.5, yy, 10.66), lens))
            if True:
                Ld = bpy.data.lights.new(f'fw_L{i}_{sx}', 'SPOT')
                Ld.energy, Ld.color, Ld.spot_size, Ld.spot_blend, Ld.shadow_soft_size = 3000, SODIUM, math.radians(120), 0.6, 0.3
                lo = C.link(bpy.data.objects.new(f'fw_L{i}_{sx}', Ld))
                lo.location = (x - sx * 2.5, yy, 10.55)
                made.append(lo)
        y += TILE / 2
        i += 1
    # an overpass crossing every tile (the camera rides under bridges)
    dark = C.mat('fw_under', (0.1, 0.1, 0.1), 0.8)
    y = -L / 2 + 20
    while y < L / 2:
        made.append(C.box(f'fw_bridge{y:.0f}', (40, 9, 1.0), (0, y, 7.2), dark))
        for x in (-9.5, 9.5):
            made.append(C.box(f'fw_bpier{y:.0f}_{x}', (1.0, 7, 6.7), (x, y, 3.35), conc))
        strip = K.emis('fw_strip', (0.75, 1.0, 0.85), 5.0)
        made.append(C.box(f'fw_bstrip{y:.0f}', (6, 0.1, 0.04), (0, y, 6.68), strip))
        y += TILE * 3                       # one bridge per 180 m: one every tile read as a parking-garage ceiling
    # traffic: tail lights in the next lanes, slowly being passed
    red = K.emis('tail_red', (1.0, 0.02, 0.01), 18.0)
    body = C.mat('traffic_body', (0.02, 0.02, 0.025), 0.3, metal=0.5)
    for j, (x, y0) in enumerate(((-3.7, -18.0), (3.7, -45.0), (-3.7, -80.0))):
        car = C.link(bpy.data.objects.new(f'traffic{j}', None))
        car.location = (x, y0, 0)
        for o in (C.box(f'traffic{j}_body', (1.8, 4.6, 0.8), (x, y0, 0.6), body, bevel=0.1),
                  C.box(f'traffic{j}_cab', (1.5, 2.2, 0.55), (x, y0 + 0.3, 1.25), body, bevel=0.12),
                  C.box(f'traffic{j}_tl', (0.3, 0.03, 0.1), (x - 0.65, y0 + 2.31, 0.75), red),
                  C.box(f'traffic{j}_tr', (0.3, 0.03, 0.1), (x + 0.65, y0 + 2.31, 0.75), red)):
            o.parent = car
            o.matrix_parent_inverse = car.matrix_world.inverted()
        car.keyframe_insert('location', index=1, frame=1)
        car.location.y = y0 + 3.0 * edl.N_FRAMES / K.FPS          # we pass them at 3 m/s
        car.keyframe_insert('location', index=1, frame=edl.N_FRAMES)
        for fc in car.animation_data.action.fcurves:
            for kp in fc.keyframe_points:
                kp.interpolation = 'LINEAR'
    for o in made:
        o.parent = scroll
    # one long stretch scrolled linearly through the ride (a wrapping sawtooth smears 60 m in the motion blur)
    f0, f1 = sh['r1']['f0'] - 24, sh['r8']['f1'] + 24
    y0 = -150.0
    for f, y in ((f0, y0), (f1, y0 + SPEED * (f1 - f0) / K.FPS)):
        scroll.location.y = y
        scroll.keyframe_insert('location', index=1, frame=f)
    fc = scroll.animation_data.action.fcurves.find('location', index=1)
    fc.extrapolation = 'LINEAR'
    for k in fc.keyframe_points:
        k.interpolation = 'LINEAR'


def skyline():
    fac = C.facade_mat('sky_facade', f'{C.TEX}/windows_hou.png', scale=(1 / 24, 1 / 24, 1 / 48), emit=1.4)   # 3 m bays, 3 m floors: real office towers
    rnd = random.Random(7)
    red = K.emis('beacon', (1.0, 0.05, 0.03), 30.0)
    for i in range(30):
        sx = rnd.choice((-1, 1))
        x = sx * rnd.uniform(60, 220)
        y = rnd.uniform(-250, 150)
        w = rnd.uniform(14, 34)
        h = rnd.uniform(30, 170)
        C.box(f'tower{i}', (w, w, h), (x, y, h / 2), fac)
        if h > 120:
            C.sphere(f'beacon{i}', 1.0, (x, y, h + 1.5), red, seg=8)


# ----------------------------------------------------------------------------- the car, Zach and the driver
def car_legs(z):
    """Legs for a car seat: the chair pose drops the calves straight down through the cushion's front edge, so
    the knees open and the feet go forward onto the floor under the dash."""
    slabchair.pose_legs(z)
    rig = z['rig']
    for s, sx in (('L', 1), ('R', -1)):
        zach.aim(rig, f'Bip01 {s} Calf', (0.05 * sx, -1.35, -1))       # soles land on the carpet (z 0.22)
        zach.aim(rig, f'Bip01 {s} Foot', (0.06 * sx, -1, -0.22))


def zach_passenger(seat):
    """Zach dressed, seated in the passenger seat; his chair built fitted to him, then lifted onto the roof."""
    z = look05.build('zach')
    slabchair.pose_legs(z)
    parts = look05.dress(z)
    bpy.context.view_layer.update()
    shells = [o for o in parts if o.type == 'MESH' and o.name in ('rv_tee', 'rv_jeans', 'rv_shoes')]
    chair = slabchair.build([z['mesh']] + shells)
    chair_root = bpy.data.objects['rv_chair']
    root = C._root('zach')
    swang = C.link(bpy.data.objects.new('zach_swang', None))      # stands in for the chair swing (never moves here)
    swang.parent = root
    z['rig'].parent = swang
    a = C.Actor('zach', z['rig'], root, eye=1.255, meshes=[z['mesh']] + shells)
    a.z, a.swang, a.parts, a.chair, a.shells = z, swang, parts, chair, shells
    a.legs = car_legs
    a.place((seat.x, seat.y), 180, z=seat.z - zach.SEAT_Z - 0.011)   # sits 0.7 cm into the cushion; 2.5 cm cap-to-roof
    bpy.context.view_layer.update()
    a.measure()
    return a, chair_root


def roof_chair(chair_root, car_root):
    deps = bpy.context.evaluated_depsgraph_get()
    hit, loc, *_ = bpy.context.scene.ray_cast(deps, Vector((0, 0.25, 4.0)), Vector((0, 0, -1)))
    roof = loc.z if hit else 1.42
    chair_root.location = (0, 0.25, roof + 0.012)
    chair_root.rotation_euler = (0, 0, 0)
    bpy.context.view_layer.update()
    base = bpy.data.objects['rv_base']
    bb = [base.matrix_world @ Vector(c) for c in base.bound_box]
    top = max(v.z for v in bb)
    y0, y1 = min(v.y for v in bb), max(v.y for v in bb)
    strap = C.mat('strap', (0.02, 0.02, 0.025), 0.7)
    buckle = slabchair.chrome_mat('buckle')
    for y in (y0 + 0.08, y1 - 0.08):
        C.box(f'strap_top{y:.2f}', (0.62, 0.045, 0.006), (0, y, top + 0.003), strap)
        for sx in (-1, 1):
            p0 = Vector((sx * 0.31, y, top))
            p1 = Vector((sx * 0.78, y, roof - 0.06))
            mid, d = (p0 + p1) / 2, p1 - p0
            o = C.box(f'strap{sx}_{y:.2f}', (d.length, 0.045, 0.006), mid, strap)
            o.rotation_euler = (0, -math.atan2(d.z, d.x), 0)
            C.box(f'buckle{sx}_{y:.2f}', (0.05, 0.06, 0.02), p0.lerp(p1, 0.35), buckle)
    print('RIDE roof', round(roof, 3), 'chair base top', round(top, 3))
    return roof


def driver(seat):
    d = C.person('Female_Adult_11', 'driver')
    d.place((seat.x, seat.y), 180)
    import f3kit
    f3kit.sit(d, seat_z=seat.z - 0.02, arms='controller', lean=2.0, head=(0, 0, 0))
    C.key_pose(d, 1)
    return d


def cabin_lights(sh, eye, watch):
    """Faces in the car: a soft magenta key off the dash for the in-car shots, the freeway lamps sweeping over the
    windshield every lamp pass, and a small cool key for the watch insert (all hidden from camera)."""
    def keyed(o, spans, e):
        ks = [(1, 0.0)]
        for f0, f1 in spans:
            ks += [(f0 - 1, 0.0), (f0, e), (f1, e), (f1 + 1, 0.0)]
        K.keys(o.data, 'energy', ks, 'CONSTANT')
    face = C.area('cab_face', tuple(eye + Vector((0.12, -0.36, -0.1))), tuple(eye), 0.15, 0.0, (1.0, 0.55, 0.8))   # close and low, like a dash screen: keyed to r3/r7 only
    face.visible_camera = False
    keyed(face, [(sh[k]['f0'], sh[k]['f1']) for k in ('r3', 'r7')], 5.0)
    w = C.area('cab_watch', tuple(watch + Vector((0.12, -0.25, 0.3))), tuple(watch), 0.15, 0.0, (0.85, 0.9, 1.0))
    w.visible_camera = False
    keyed(w, [(sh['r5']['f0'], sh['r5']['f1'])], 2.0)
    # a lamp passes overhead every TILE/2 metres: a short sodium sweep through the windshield
    lamp = C.area('cab_lamp', (-0.2, -1.6, 2.2), (-0.3, -0.3, 1.2), 0.6, 0.0, SODIUM)
    lamp.visible_camera = False
    period = (TILE / 2) / SPEED
    ks, t = [(1, 0.0)], sh['r1']['t0']
    while t < sh['r8']['t1']:
        ks += [(K.fr(t), 0.0), (K.fr(t + 0.18), 60.0), (K.fr(t + 0.42), 0.0)]
        t += period
    K.keys(lamp.data, 'energy', ks, 'LINEAR')
    # r2 (from the back seat): her dark hair and top vanished against the dark cabin, so two small spots rim the driver
    # (blue, from her door, ahead of her) and Zach (magenta, from his door), plus a dim warm fill from the back seat
    r2 = [(sh['r2']['f0'], sh['r2']['f1'])]
    for name, loc, at, e, col in (('cab_r2_drv', (0.75, -0.42, 1.3), (0.4, -0.05, 1.12), 20.0, (0.45, 0.6, 1.0)),
                                  ('cab_r2_zach', (-0.75, -0.45, 1.35), (-0.4, -0.15, 1.2), 10.0, (1.0, 0.45, 0.8))):
        Ls = bpy.data.lights.new(name, 'SPOT')
        Ls.color, Ls.spot_size, Ls.spot_blend, Ls.shadow_soft_size, Ls.energy = col, math.radians(40), 0.6, 0.05, 0.0
        o = C.link(bpy.data.objects.new(name, Ls))
        o.location = loc
        o.rotation_euler = (Vector(at) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
        o.visible_camera = o.visible_glossy = False
        keyed(o, r2, e)
    fill = C.area('cab_r2_fill', (0.0, 0.9, 1.05), (0.0, -0.2, 1.1), 0.6, 0.0, (1.0, 0.75, 0.55))
    fill.visible_camera = fill.visible_glossy = False
    keyed(fill, r2, 1.5)
    for o in (w, lamp):
        o.visible_glossy = False                     # hidden lights must not show up as rectangles in vinyl and glass
    # (the face light keeps its glossy: it is what makes the medallion read gold instead of a black disc)


def build():
    import os
    import sys
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'film3'))
    sc = bpy.context.scene
    sh = S()
    sc.render.use_motion_blur = True
    sc.render.motion_blur_shutter = 0.5
    C.world_hdri('qwantani_night_puresky', 0.12, rot_deg=0, tint=(0.55, 0.62, 1.0))      # a real night sky, not a black box
    scroll = C.link(bpy.data.objects.new('fw_scroll', None))
    freeway(scroll, sh)
    skyline()
    car = slabcar.build(trunk_open=True, interior=True)
    car_root = car['root']
    # wheels roll at road speed
    for w in car['wheels']:
        w.rotation_mode = 'XYZ'
        w.rotation_euler.x = 0.0
        w.keyframe_insert('rotation_euler', index=0, frame=1)
        w.rotation_euler.x = -SPEED / slabcar.TYRE_R * edl.N_FRAMES / K.FPS
        w.keyframe_insert('rotation_euler', index=0, frame=edl.N_FRAMES)
        for fc in w.animation_data.action.fcurves:
            for kp in fc.keyframe_points:
                kp.interpolation = 'LINEAR'
    bpy.context.view_layer.update()
    a, chair_root = zach_passenger(car['seats']['passenger'])
    roof = roof_chair(chair_root, car_root)
    drv = driver(car['seats']['driver'])
    # interior: blue dash glow under his face, a dim dome light
    # behind the dash lens: a tight spot on his face and chest. An area light there (even with a narrow spread) lit a
    # hard-edged patch on the headliner behind him that the rear camera (r2) saw
    Ld = bpy.data.lights.new('dash_glow', 'SPOT')
    Ld.energy, Ld.color, Ld.spot_size, Ld.spot_blend, Ld.shadow_soft_size = 20.0, (0.2, 0.45, 1.0), math.radians(28), 0.5, 0.08
    dg = C.link(bpy.data.objects.new('dash_glow', Ld))
    dg.location = (-0.4, -0.95, 1.12)
    dg.rotation_euler = (Vector((-0.4, -0.27, 1.12)) - dg.location).to_track_quat('-Z', 'Y').to_euler()
    dg.visible_camera = dg.visible_glossy = False
    C.point('dome', (0, 0.3, 1.05), 0.3, (1.0, 0.85, 0.7), 0.05)      # below the headrests: at 1.3 m it burned a hot spot in the headliner
    for name, loc, col, e in (('kick_mag', (-6, 3, 2.5), (1.0, 0.15, 0.75), 160), ('kick_blue', (6, -4, 3.0), (0.2, 0.45, 1.0), 200)):
        C.area(name, loc, (0, 0, 1.0), 1.5, e, col)
        bpy.data.objects[name].visible_camera = False

    # ---- animation (in a car seat: no swang, just the head and the face)
    still = dict(swang=0, sway=0, roll=0, hop=0)
    K.groove(a, sh['r1']['t0'], sh['r3']['t0'], nod=5, grin=0.4, **still)
    K.groove(a, sh['r3']['t0'], sh['r5']['t0'], nod=6, grin=1.0, head=(-12, 0, 0), **still)
    K.hold(a, sh['r5']['t0'], sh['r6']['t0'], head=(0, 4, 0), grin=0.0, every=1.0, amp=0.6)
    K.groove(a, sh['r6']['t0'], sh['r7']['t0'], nod=5, grin=0.6, **still)
    K.groove(a, sh['r7']['t0'], sh['r8']['t0'], nod=0, grin=1.0, shake=(sh['r7']['t0'], sh['r7']['t1']), **still)
    K.groove(a, sh['r8']['t0'], sh['r8']['t1'], nod=5, grin=0.6, **still)
    K.chip(a, [sh['r3']['t0'] + 0.3, sh['r3']['t0'] + 0.6])

    # ---- cameras (the car never moves: fixed positions are tracking shots)
    bpy.context.view_layer.update()
    sc.frame_set(sh['r5']['f0'])
    watch = bpy.data.objects['rv_watch_case'].matrix_world.translation.copy()
    eye = (zach._world_head(a.rig, 'Bip01 LEye') + zach._world_head(a.rig, 'Bip01 REye')) / 2
    chair_c = Vector((0, 0.25, roof + 0.75))
    print('RIDE eye', tuple(round(v, 2) for v in eye), 'watch', tuple(round(v, 2) for v in watch))
    Z = dict(subject='zach', mood='sodium', light=0.25, height=1.45)
    specs = {
        'r1': dict(Z, look_at=(0, 0.1, 1.2), cam_at=(-5.2, -4.6, 1.5), cam_at1=(-4.8, -3.2, 1.7), lens=22, fstop=5.6,
                   light_at=(0, 0, 0), light_h=1.6, light=0.6),
        # from the back seat, high under the roof and wide: both heads clear the headrests (the first version sat 0.45 m
        # behind them at 16 mm, cut both heads off at the frame edges and left the driver an invisible black shape)
        'r2': dict(Z, look_at=(0.0, -1.7, 0.75), cam_at=(0.0, 0.62, 1.39), cam_at1=(0.0, 0.56, 1.39), lens=12, fstop=4.0,
                   nolights=True),
        'r3': dict(Z, look_at=tuple(eye + Vector((0, 0, -0.08))), cam_at=tuple(eye + Vector((0.05, -0.55, -0.10))),
                   lens=12, nolights=True),
        'r4': dict(Z, look_at=(-0.45, -2.3, 0.5), cam_at=(-1.85, -4.3, 0.26), cam_at1=(-1.7, -4.0, 0.25), lens=16, fstop=5.6,
                   light_at=(0, -1.5, 0), light_h=1.2, light=0.5),
        'r5': dict(Z, frame='center', look_at=tuple(watch), cam_at=tuple(watch + Vector((0.16, -0.42, 0.2))),
                   cam_at1=tuple(watch + Vector((0.13, -0.35, 0.17))), lens=50, fstop=2.8, nolights=True),
        'r6': dict(Z, look_at=tuple(chair_c), cam_at=(-3.2, 4.0, 2.4), cam_at1=(-1.8, 2.2, 5.0), lens=22, fstop=5.6,
                   light_at=(0, 0.25, roof), light_h=1.0, light=0.5),
        'r7': dict(Z, look_at=tuple(eye + Vector((0, 0, -0.06))), cam_at=tuple(eye + Vector((0.22, -0.55, -0.05))),
                   lens=12, nolights=True),
        'r8': dict(Z, look_at=(0, 2.6, 1.0), cam_at=(0.6, 6.0, 1.3), cam_at1=(0.6, 11.0, 1.7), lens=28, fstop=5.6,
                   light_at=(0, 1.5, 0), light_h=1.4, light=0.5),
    }
    actors = {'zach': a, 'driver': drv}
    C.build_cameras('ride', actors, specs, shake=0.3)
    cabin_lights(sh, eye, watch)
    K.fisheye(['r3', 'r7'])
    C.shot_lights('ride', actors, specs, mood='sodium', power=0.4, key_side=-1, height=1.4)
    # clipping: Zach against the seat, dash, door and floor (car parts within a metre of him)
    def near_him(o):
        bb = [o.matrix_world @ Vector(c) for c in o.bound_box]
        lo = [min(v[i] for v in bb) for i in range(3)]
        hi = [max(v[i] for v in bb) for i in range(3)]
        box = ((-0.95, 0.1), (-1.25, 0.45), (0.25, 1.65))
        return all(lo[i] < box[i][1] and hi[i] > box[i][0] for i in range(3))
    near = [o for o in car['parts'] if o.type == 'MESH' and near_him(o) and not o.name.startswith('rv_car_w')
            and o.name not in ('rv_car_body', 'rv_car_greenhouse')]          # closed shells around the cabin
    print('RIDE clip solids', [o.name for o in near])
    K.clip_gate(a, near, every=12, label='ride')
    # headroom: the roof shell is closed (the inside test can't use it), so measure from the top of his cap up
    deps = bpy.context.evaluated_depsgraph_get()
    worst = 9.0
    for f in range(sh['r1']['f0'], sh['r8']['f1'], 12):
        sc.frame_set(f)
        top = max((o.matrix_world @ Vector(c)).z for o in bpy.data.objects if o.name.startswith('zach_cap') for c in o.bound_box)
        hd = zach._world_head(a.rig, 'Bip01 Head')
        hit, loc, *_ = sc.ray_cast(deps, Vector((hd.x, hd.y, top + 0.002)), Vector((0, 0, 1)))
        worst = min(worst, (loc.z - top) if hit else 9.0)
    print(f'HEADROOM ride: {worst * 100:.1f} cm between his cap and the roof' + ('' if worst > 0.02 else '  <-- TOO TIGHT'))
