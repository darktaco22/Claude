"""Operating room (film 2): the reasonable decision, the robot reveal, the drill, "On purpose." (sparks), then a macro
rig off to the side: gold threads sewing into a brain, one thread next to a giant human hair, 1,024 electrodes,
and finally a Bluetooth speaker with a beard."""
import math

import bpy
from mathutils import Vector

import common as C
from set_hall import bluetooth_icon


def build():
    C.world_color((0.6, 0.75, 0.8), 0.08)
    wall = C.mat('or_wall', (0.32, 0.52, 0.52), 0.7)
    floor = C.mat('or_floor', (0.38, 0.42, 0.42), 0.3)
    C.room('or', 7.0, 7.0, 3.2, wall, floor, C.mat('or_ceil', (0.75, 0.78, 0.78), 0.9))
    white = C.mat('robot_white', (0.86, 0.87, 0.88), 0.25, coat=0.6)
    dark = C.mat('robot_dark', (0.05, 0.05, 0.06), 0.4)
    steel = C.mat('steel', (0.7, 0.7, 0.72), 0.25, metal=1.0)
    blue = C.mat('robot_led', (0.2, 0.6, 1.0), emit=(0.25, 0.65, 1.0), emit_strength=12.0)
    # surgical lamps: two big dishes over him
    for k, (x, y) in enumerate(((-0.9, -0.4), (0.8, -1.0))):
        C.cyl(f'lamp_arm{k}', 0.03, 1.0, (x, y, 2.75), steel)
        d = C.cyl(f'lamp{k}', 0.32, 0.12, (x, y, 2.2), white, rot=(18 if k else -18, 0, 0))
        C.cyl(f'lamp_glass{k}', 0.27, 0.02, (x, y, 2.14), C.mat('lamp_glow', emit=(1, 0.98, 0.94), emit_strength=8.0),
              rot=(18 if k else -18, 0, 0))
        C.area(f'surg{k}', (x, y, 2.1), (0, 0, 1.2), 0.5, 160.0, (1, 0.98, 0.95), shape='DISK')
    C.area('or_fill', (0, -2.5, 2.9), (0, 0, 1.0), 3.0, 120.0, (0.8, 0.95, 1.0), size_y=2.0)
    # monitors on a cart
    C.box('cart', (0.6, 0.45, 0.9), (-1.9, 1.2, 0.45), white, bevel=0.03)
    for k in range(2):
        C.box(f'mon{k}', (0.55, 0.04, 0.36), (-1.9 + (k - 0.5) * 0.6, 1.3, 1.35), dark, bevel=0.01)
        C.plane(f'mon_scr{k}', 0.5, 0.31, (-1.9 + (k - 0.5) * 0.6, 1.278, 1.35),
                C.mat(f'scr{k}', emit=(0.1, 0.9, 0.5) if k else (0.2, 0.5, 1.0), emit_strength=2.0), rot=(90, 0, 0))
    C.box('tray', (0.6, 0.4, 0.03), (1.6, -0.7, 0.95), steel)
    C.cyl('tray_leg', 0.03, 0.95, (1.6, -0.7, 0.47), steel)

    z = C.zach_actor('godspeed')
    z.place((0, 0), 180)
    sh = {s['id']: s for s in C.shots_for('or')}
    # the robot: column behind-right, a boom over his head, a telescoping tool head with a drill
    base = (0.85, 0.75)
    C.cyl('rb_base', 0.35, 0.18, (*base, 0.09), white)
    C.cyl('rb_col', 0.16, 1.9, (*base, 1.1), white)
    C.cyl('rb_ring', 0.165, 0.04, (*base, 1.45), blue)
    top = Vector((*base, 2.08))
    head_xy = Vector((0.0, 0.035))
    boom_v = Vector((head_xy.x, head_xy.y, top.z)) - top
    boom = C.box('rb_boom', (0.16, boom_v.length + 0.2, 0.16), (top + boom_v / 2), white, bevel=0.03)
    boom.rotation_euler = (0, 0, math.atan2(-boom_v.x, boom_v.y))
    C.sphere('rb_shoulder', 0.17, top, white)
    C.sphere('rb_elbow', 0.12, (head_xy.x, head_xy.y, top.z), white)
    tool = bpy.data.objects.new('rb_tool', None)
    C.link(tool)
    C.cyl('rb_sleeve', 0.07, 0.5, (0, 0, 0.25), white).parent = tool
    C.cyl('rb_toolring', 0.072, 0.025, (0, 0, 0.06), blue).parent = tool
    C.cyl('rb_chuck', 0.035, 0.06, (0, 0, 0.0), steel).parent = tool
    bit = C.cyl('rb_bit', 0.006, 0.07, (0, 0, -0.05), steel)
    bit.parent = tool
    tip_z0, tip_z1 = 1.78, 1.505
    def tool_at(f, z_tip):
        tool.location = (head_xy.x, head_xy.y, z_tip + 0.085)
        tool.keyframe_insert('location', frame=f)
    tool_at(1, tip_z0)
    tool_at(sh['o2']['f1'], tip_z0)
    tool_at(sh['o3']['f0'] + 8, tip_z0 - 0.1)
    tool_at(sh['o3']['f1'], tip_z1)
    tool_at(sh['o4']['f1'], tip_z1 - 0.004)
    C.cyl('rb_drop', 0.09, top.z - 2.0 + 0.3, (head_xy.x, head_xy.y, (top.z + 2.0) / 2 - 0.1), white)
    for f in range(sh['o3']['f0'], sh['o4']['f1'] + 1, 2):
        bit.rotation_euler = (math.radians(1.2 * math.sin(f)), math.radians(1.2 * math.cos(f)), 0)
        bit.keyframe_insert('rotation_euler', frame=f)
    tip = Vector((head_xy.x, head_xy.y, tip_z1 - 0.06))
    C.sparks(tip, sh['o4']['f0'] - 2, sh['o4']['f1'], n=110, seed=22, speed=2.2)
    C.point('spark_light', tip + Vector((0, -0.1, 0.05)), 0.0, (1, 0.6, 0.25), 0.05)
    sl = bpy.data.objects['spark_light']
    for f, e in ((sh['o4']['f0'] - 3, 0), (sh['o4']['f0'], 40), (sh['o4']['f1'], 40), (sh['o4']['f1'] + 1, 0)):
        sl.data.energy = e
        sl.data.keyframe_insert('energy', frame=f)
    # the robot's eye: a red ring that lights up on its reveal
    red = C.mat('robot_red', emit=(1.0, 0.05, 0.03), emit_strength=0.0)
    C.cyl('rb_eye', 0.168, 0.05, (*base, 1.62), red)
    rs = red.node_tree.nodes['Principled BSDF'].inputs['Emission Strength']
    for f, v in ((1, 0), (sh['o2']['f0'] + 6, 0), (sh['o2']['f0'] + 9, 25), (sh['o3']['f1'], 25), (sh['o3']['f1'] + 1, 0)):
        rs.default_value = v
        rs.keyframe_insert('default_value', frame=f)
    rl = C.point('robot_red_light', (base[0] - 0.3, base[1] - 0.3, 1.62), 0.0, (1, 0.1, 0.05), 0.2)
    for f, e in ((1, 0), (sh['o2']['f0'] + 6, 0), (sh['o2']['f0'] + 9, 60), (sh['o3']['f1'], 60), (sh['o3']['f1'] + 1, 0)):
        rl.data.energy = e
        rl.data.keyframe_insert('energy', frame=f)

    def pose(f, h, smile=0.7):
        C.zach_pose(z, f, head=h, smile=smile)
    C.idle_keys(z, 1, sh['o4']['f1'], lambda f, h: pose(f, h), every=26, amp=1.4, seed=8)
    pose(sh['o7']['f0'], (14, 2, 0), 0.2)                      # eyes on the threat (side-eye at his own beard)
    pose(sh['o7']['f1'], (18, 6, 3), 0.15)
    C.idle_keys(z, sh['o9']['f0'], sh['o9']['f1'], lambda f, h: pose(f, h, 1.0), every=20, amp=2.0, seed=19)
    g0 = sh['o4']['f0'] + 16
    C.glow_eyes(z, [(1, 0), (g0, 0), (g0 + 6, 1.0), (sh['o4']['f1'], 1.0), (sh['o4']['f1'] + 1, 0)])
    # the beard's moment of fear: a red key light creeps in
    bl = C.area('beard_red', (0.6, -0.8, 1.3), (0, 0, 1.3), 0.4, 0.0, (1.0, 0.1, 0.05))
    for f, e in ((sh['o7']['f0'] - 1, 0), (sh['o7']['f0'] + 6, 0), (sh['o7']['f0'] + 30, 90), (sh['o7']['f1'], 120),
                 (sh['o7']['f1'] + 1, 0)):
        bl.data.energy = e
        bl.data.keyframe_insert('energy', frame=f)

    # ---------------------------------------------------------------- macro rig (o5, o6, o8), far from the OR
    MX = Vector((20.0, 0.0, 1.0))
    brain = C.mat('brain', (0.85, 0.48, 0.5), 0.45, coat=0.4)
    import bmesh
    me = bpy.data.meshes.new('cortex')
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=120, y_segments=120, size=0.6)
    bm.to_mesh(me)
    bm.free()
    cortex = C.link(bpy.data.objects.new('cortex', me))
    cortex.location = MX
    tex = bpy.data.textures.new('gyri', 'VORONOI')
    tex.noise_scale = 0.06
    dm = cortex.modifiers.new('gyri', 'DISPLACE')
    dm.texture = tex
    dm.strength = -0.03
    cortex.modifiers.new('smooth', 'SUBSURF').levels = 1
    for p in me.polygons:
        p.use_smooth = True
    cortex.data.materials.append(brain)
    gold = C.mat('thread_gold', (1.0, 0.75, 0.3), 0.2, metal=1.0, emit=(1.0, 0.7, 0.25), emit_strength=6)
    import random
    rnd = random.Random(4)

    def thread(name, x, y, z0, bevel=0.0012):
        cu = bpy.data.curves.new(name, 'CURVE')
        cu.dimensions = '3D'
        cu.bevel_depth = bevel
        sp = cu.splines.new('BEZIER')
        sp.bezier_points.add(2)
        for k, (px, py, pz) in enumerate(((x, y, z0 + 0.45), (x + 0.02, y, z0 + 0.18), (x, y - 0.01, z0 - 0.012))):
            bp = sp.bezier_points[k]
            bp.co = (px, py, pz)
            bp.handle_left_type = bp.handle_right_type = 'AUTO'
        o = C.link(bpy.data.objects.new(name, cu))
        o.location = MX
        o.data.materials.append(gold)
        return o, cu
    s5a, s5b = sh['o5']['f0'], sh['o5']['f1']
    for i in range(12):
        x, y = rnd.uniform(-0.12, 0.12), rnd.uniform(-0.08, 0.08)
        o, cu = thread(f'thread{i}', x, y, 0.0)
        on = s5a + int(i * (s5b - s5a - 14) / 12)
        for f, v in ((1, 0.0), (on, 0.0), (on + 10, 1.0)):
            cu.bevel_factor_end = v
            cu.keyframe_insert('bevel_factor_end', frame=f)
    needle = C.cyl('needle', 0.0015, 0.12, MX + Vector((0, 0, 0.2)), C.mat('steel', (0.7, 0.7, 0.72), 0.25, metal=1.0))
    for i in range(12):
        f = s5a + int(i * (s5b - s5a - 14) / 12)
        needle.location = MX + Vector((rnd.uniform(-0.1, 0.1), rnd.uniform(-0.06, 0.06), 0.06))
        needle.keyframe_insert('location', frame=f)
        needle.location.z = MX.z + 0.01
        needle.keyframe_insert('location', frame=f + 4)
    # o6: one thread beside one human hair (the hair is a brown log)
    HX = MX + Vector((1.5, 0, 0))
    C.cyl('human_hair', 0.045, 1.4, HX + Vector((-0.12, 0, 0.6)), C.mat('hair_brown', (0.18, 0.1, 0.05), 0.35, coat=0.5),
          rot=(0, 6, 0), verts=48)
    C.cyl('one_thread', 0.004, 1.4, HX + Vector((0.08, 0, 0.6)), gold, rot=(0, -3, 0))
    C.plane('hair_bg', 3, 3, HX + Vector((0, 0.8, 0.6)), C.mat('macro_bg', (0.05, 0.06, 0.08), 0.8), rot=(90, 0, 0))
    C.area('hair_key', tuple(HX + Vector((-0.6, -1.0, 1.2))), tuple(HX + Vector((0, 0, 0.6))), 0.8, 60.0, (1, 0.95, 0.9))
    # o8: 1,024 electrodes: a grid of tiny contacts that light up in a wave
    EX = MX + Vector((0, 0, 0))
    elec = []
    for i in range(32):
        for j in range(32):
            if (i * 32 + j) % 4:
                continue
            m = C.mat(f'el{i}_{j}', emit=(0.3, 0.9, 1.0), emit_strength=0.0)
            elec.append((i, j, m))
    o80, o81 = sh['o8']['f0'], sh['o8']['f1']
    for i, j, m in elec:
        o = C.box(f'elec{i}_{j}', (0.006, 0.006, 0.002), EX + Vector(((i - 15.5) * 0.012, (j - 15.5) * 0.012, 0.012)), m)
        b = m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength']
        on = o80 + int((math.hypot(i - 15.5, j - 15.5) / 22) * (o81 - o80 - 6))
        for f, v in ((1, 0.0), (on, 0.0), (on + 2, 30.0), (on + 6, 8.0)):
            b.default_value = v
            b.keyframe_insert('default_value', frame=f)
    C.area('macro_key', tuple(MX + Vector((-0.5, -0.8, 0.9))), tuple(MX), 0.6, 40.0, (1, 0.95, 0.92))
    C.area('macro_rim', tuple(MX + Vector((0.6, 0.7, 0.4))), tuple(MX), 0.5, 30.0, (0.5, 0.8, 1.0))

    # ---------------------------------------------------------------- o9: the Bluetooth speaker with a beard
    head = Vector((0, -0.05, 1.62))
    bt = bluetooth_icon(tuple(head + Vector((0, 0, 0.16))), size=0.2)
    bt.rotation_euler = (0, 0, 0)            # he faces -Y here: the rune already faces the lens
    b9 = sh['o9']['f0'] + 8
    for f, s in ((1, 0.0), (b9 - 1, 0.0), (b9 + 4, 1.25), (b9 + 7, 0.92), (b9 + 10, 1.0), (sh['o9']['f1'], 1.0)):
        bt.scale = (s, s, s)
        bt.keyframe_insert('scale', frame=f)
    ring = C.mat('sound_ring', emit=(0.3, 0.6, 1.0), emit_strength=6)
    for k in range(5):
        r = C.link(bpy.data.objects.new(f'wave{k}', None))
        bpy.ops.mesh.primitive_torus_add(major_radius=0.2, minor_radius=0.006, major_segments=64, minor_segments=8)
        t = bpy.context.active_object
        t.name = f'wave_t{k}'
        t.data.materials.append(ring)
        t.parent = r
        r.location = head + Vector((0, 0, -0.1))
        t['cine_ignore'] = True
        f0 = b9 + 6 + k * 14
        for f, s in ((1, 0.0), (f0 - 1, 0.0), (f0, 0.4), (f0 + 24, 3.4), (f0 + 25, 0.0)):
            r.scale = (s, s, s * 0.35)
            r.keyframe_insert('scale', frame=f)

    actors = {'zach': z}
    C.PROPS['macro'] = (tuple(MX), 180)
    C.PROPS['hair'] = (tuple(HX), 180)
    nolook = ('rb_drop', 'rb_sleeve', 'rb_boom', 'bt_badge', 'bt_rune')
    specs = {
        'o1': dict(subject='zach', size='MS', angle=-6, bearing=24, move='push', amount=0.12, lens=32, frame=(0, 0.1),
                   fstop=4.0, ignore=nolook),
        'o2': dict(subject='zach', look_at=(base[0] - 0.4, base[1] - 0.2, 1.75), cam_at=(-0.6, -1.7, 0.35),
                   cam_at1=(-0.5, -1.5, 0.4), lens=20, frame=(0, 0), fstop=5.6, focus=2.4, light_at=(0, 0, 0)),
        'o3': dict(subject='zach', eye=1.56, size='MCU', bearing=60, angle=4, lens=50, frame=(0, 0.1), move='push',
                   amount=0.1, fstop=2.8, ignore=nolook),
        'o4': dict(subject='zach', size='MS', bearing=18, angle=-6, lens=32, frame=(0, 0.15), move='pull', amount=0.12,
                   fstop=4.0, ignore=nolook),
        'o5': dict(subject='macro', look_at=tuple(MX + Vector((0, 0, 0.05))), cam_at=tuple(MX + Vector((0.12, -0.55, 0.28))),
                   cam_at1=tuple(MX + Vector((0.08, -0.42, 0.2))), lens=50, frame=(0, 0), fstop=4.0, focus=0.55,
                   nolights=True),
        'o6': dict(subject='hair', look_at=tuple(HX + Vector((-0.02, 0, 0.65))), cam_at=tuple(HX + Vector((0.0, -1.5, 0.7))),
                   cam_at1=tuple(HX + Vector((0.0, -1.2, 0.68))), lens=50, frame=(0, 0), fstop=5.6, focus=1.35,
                   nolights=True),
        'o7': dict(subject='zach', size=(0.09, 0.13), bearing=46, angle=-16, lens=85, frame=(0, -0.05), move='push',
                   amount=0.15, fstop=2.0, ease='in', ignore=nolook, eye=1.45),
        'o8': dict(subject='macro', look_at=tuple(MX + Vector((0, 0, 0.01))), cam_at=tuple(MX + Vector((0.0, -0.18, 0.62))),
                   cam_at1=tuple(MX + Vector((0.0, -0.12, 0.42))), lens=35, frame=(0, 0), fstop=5.6, focus=0.5,
                   nolights=True),
        'o9': dict(subject='zach', size='MS', bearing=-16, angle=-8, lens=28, frame=(0, -0.12), move='push', amount=0.1,
                   fstop=4.0, ignore=nolook + tuple(f'wave_t{k}' for k in range(5))),
    }
    C.build_cameras('or', actors, specs, shake=0.4)
    C.shot_lights('or', actors, specs, mood='day', power=0.08, key_side=-1)
