"""Operating room: one of Elon's robots lowers a drill onto the cap. Sparks. Zach unbothered; eyes light up."""
import math

import bpy
from mathutils import Vector

import common as C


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
    tool_at(sh['o1']['f0'], tip_z0)
    tool_at(sh['o2']['f0'] + 6, tip_z0 - 0.12)
    tool_at(sh['o2']['f1'], tip_z1)
    tool_at(sh['o4']['f1'], tip_z1 - 0.004)
    # the column the sleeve slides in (fixed, from the boom down)
    C.cyl('rb_drop', 0.09, top.z - 2.0 + 0.3, (head_xy.x, head_xy.y, (top.z + 2.0) / 2 - 0.1), white)
    for f in range(sh['o2']['f0'], sh['o4']['f1'] + 1, 2):           # the bit spins: wobble the chuck a touch
        bit.rotation_euler = (math.radians(1.2 * math.sin(f)), math.radians(1.2 * math.cos(f)), 0)
        bit.keyframe_insert('rotation_euler', frame=f)
    tip = Vector((head_xy.x, head_xy.y, tip_z1 - 0.06))
    C.sparks(tip, sh['o4']['f0'] - 2, sh['o4']['f1'], n=90, seed=22, speed=2.0)
    C.point('spark_light', tip + Vector((0, -0.1, 0.05)), 0.0, (1, 0.6, 0.25), 0.05)
    sl = bpy.data.objects['spark_light']
    for f, e in ((sh['o4']['f0'] - 3, 0), (sh['o4']['f0'], 40), (sh['o4']['f1'], 40), (sh['o4']['f1'] + 1, 0)):
        sl.data.energy = e
        sl.data.keyframe_insert('energy', frame=f)

    def pose(f, h):
        C.zach_pose(z, f, head=h, smile=0.7)
    C.idle_keys(z, sh['o1']['f0'], sh['o4']['f1'], pose, every=26, amp=1.4, seed=8)
    g0 = sh['o4']['f0'] + 16
    C.glow_eyes(z, [(1, 0), (g0, 0), (g0 + 6, 1.0), (sh['o4']['f1'], 1.0), (sh['o4']['f1'] + 1, 0)])

    actors = {'zach': z}
    specs = {
        'o1': dict(subject='zach', size='WS', angle=-12, bearing=38, move='push', amount=0.12, lens=24, frame=(0, -0.05),
                   fstop=5.6, ignore=('rb_boom', 'rb_drop', 'rb_sleeve')),
        'o2': dict(subject='zach', eye=1.56, size='MCU', bearing=60, angle=4, lens=50, frame=(0, 0.1), move='push',
                   amount=0.1, fstop=2.8, ignore=('rb_drop', 'rb_sleeve', 'rb_boom')),
        'o3': dict(subject='zach', size='MCU', bearing=-22, angle=2, lens=55, frame='right', move='push', amount=0.08,
                   fstop=2.4, ignore=('rb_drop', 'rb_sleeve')),
        'o4': dict(subject='zach', size='MS', bearing=18, angle=-6, lens=32, frame=(0, 0.15), move='pull', amount=0.12,
                   fstop=4.0, ignore=('rb_drop', 'rb_sleeve', 'rb_boom')),
    }
    C.build_cameras('or', actors, specs, shake=0.4)
    C.shot_lights('or', actors, specs, mood='day', power=0.08, key_side=-1)
