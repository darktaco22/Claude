"""The candy shop (verse lines 1-6, one gag per line): a Houston custom paint and rim garage at night.
Glossy epoxy floor, corrugated walls, fluorescent tubes, the slab up on a two-post lift, a lit paint booth, a welding
robot drilling a chrome swanga with slow-motion sparks, a doctor with a clipboard, a wall TV with a cursor moving by
itself, an LED marquee (TELEPATHY TUESDAY), a wall clock snapping to 12:00, and the crew tiptoeing past while Zach
naps. Zach's mark is the origin facing -Y."""
import math
import os
import random
import sys

import bpy
from mathutils import Vector

import common as C
import edl
import lightrig
import rvkit as K
import slabcar
import slabchair
import zach

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'film3'))
import f3kit  # noqa: E402

lightrig.MOODS['shop'] = ((1.0, 0.93, 0.85), (1.0, 0.95, 0.9), (0.55, 0.4, 1.0), (1.0, 0.3, 0.75))
FONT = '/root/zach_work/fonts/Anton-Regular.ttf'
W, D, H = 16.0, 20.0, 6.0          # shop interior: x in [-8, 8], y in [-10, 10]


def S():
    return {s['id']: s for s in C.shots_for('shop')}


def shell():
    floor = C.mat('epoxy', (0.09, 0.085, 0.1), 0.08)
    b = floor.node_tree.nodes['Principled BSDF']
    b.inputs['Coat Weight'].default_value = 0.8
    b.inputs['Coat Roughness'].default_value = 0.02
    C.plane('shop_floor', W, D, (0, 0, 0), floor)
    stripe = C.mat('floor_stripe', (0.85, 0.6, 0.05), 0.3)
    for x in (-3.4, 3.4):
        C.box(f'bay{x}', (0.12, 12, 0.003), (x, 3, 0.0015), stripe)
    wall = C.mat('corrugated', (0.2, 0.21, 0.23), 0.45, metal=0.6)
    # corrugation: a wave bump in object space
    nt = wall.node_tree
    wv = nt.nodes.new('ShaderNodeTexWave')
    wv.inputs['Scale'].default_value = 9.0
    bmp = nt.nodes.new('ShaderNodeBump')
    bmp.inputs['Strength'].default_value = 0.35
    nt.links.new(wv.outputs['Fac'], bmp.inputs['Height'])
    nt.links.new(bmp.outputs['Normal'], nt.nodes['Principled BSDF'].inputs['Normal'])
    C.box('wall_back', (W, 0.2, H), (0, D / 2, H / 2), wall)
    C.box('wall_left', (0.2, D, H), (-W / 2, 0, H / 2), wall)
    C.box('wall_right', (0.2, D, H), (W / 2, 0, H / 2), wall)
    C.box('wall_front', (W, 0.2, H), (0, -D / 2, H / 2), wall)
    C.box('ceiling', (W, D, 0.2), (0, 0, H + 0.1), C.mat('ceil', (0.05, 0.05, 0.055), 0.8))
    truss = C.mat('truss', (0.1, 0.1, 0.11), 0.5, metal=0.6)
    tube = K.emis('fluoro', (0.92, 1.0, 0.95), 7.0)
    for y in (-6, -2, 2, 6):
        C.box(f'truss{y}', (W, 0.15, 0.3), (0, y, H - 0.4), truss)
        for x in (-5, 0, 5):
            C.box(f'fixt{x}_{y}', (1.3, 0.2, 0.06), (x, y + 0.6, H - 0.85), truss)
            C.box(f'tube{x}_{y}', (1.22, 0.05, 0.03), (x, y + 0.6, H - 0.89), tube)
            C.area(f'fluoroL{x}_{y}', (x, y + 0.6, H - 0.95), (x, y + 0.6, 0), 1.2, 180, (0.92, 1.0, 0.95))
    # roll-up door (closed) on the front wall, glints of street light under it
    C.box('rollup', (5.0, 0.06, 4.0), (0, -D / 2 + 0.15, 2.0), C.mat('rollup', (0.32, 0.33, 0.36), 0.4, metal=0.7))


def neon_signs():
    f = C.font(FONT)
    for name, txt, loc, rot, size, col in (
            ('neon_shop', 'CANDY SHOP', (0, D / 2 - 0.15, 4.4), (90, 0, 180), 0.8, (1.0, 0.08, 0.6)),
            ('neon_rims', 'SWANGAS • ELBOWS • 84s', (W / 2 - 0.15, 1.0, 4.4), (90, 0, 90), 0.42, (0.1, 0.7, 1.0)),
            ('neon_paint', 'CANDY • FLAKE • PEARL', (-W / 2 + 0.15, 5.0, 4.6), (90, 0, -90), 0.42, (1.0, 0.55, 0.05))):
        m = K.emis(name, col, 14.0)
        C.text(name, txt, loc, size=size, material=m, rot=rot, font=f, extrude=0.02)
        n = Vector(loc) * 0.9
        C.point(f'{name}_L', (n.x, n.y, loc[2] - 0.3), 300, col, 0.6)


def tool_chests():
    red = C.mat('chest_red', (0.55, 0.02, 0.02), 0.25, coat=0.6)
    chrome = slabchair.chrome_mat('shop_chrome')
    for i, (x, y) in enumerate(((7.2, -3.0), (7.2, -1.2), (-7.2, -4.5))):
        C.box(f'chest{i}', (0.7, 1.6, 1.1), (x, y, 0.55), red, bevel=0.02)
        for k in range(5):
            C.box(f'chest{i}_h{k}', (0.03, 1.2, 0.02), (x - math.copysign(0.36, x), y, 0.2 + k * 0.19), chrome)
    # candy test panels on the right wall (the colour menu)
    for i, col in enumerate(((0.35, 0.02, 0.5), (0.02, 0.1, 0.6), (0.6, 0.02, 0.05), (0.03, 0.4, 0.1), (0.7, 0.35, 0.02))):
        C.box(f'swatch{i}', (0.04, 0.6, 0.45), (W / 2 - 0.12, -6.5 + i * 0.75, 2.2), slabchair.candy_mat(f'swatch{i}', col))


def lift_and_slab():
    """The slab up on a two-post lift at the back of the shop, broadside to the front cameras."""
    car = slabcar.build(trunk_open=False, interior=True)
    root = car['root']
    root.location = (0, 6.6, 1.45)
    root.rotation_euler = (0, 0, math.radians(90))
    yellow = C.mat('lift_yellow', (0.9, 0.65, 0.02), 0.35)
    dark = C.mat('lift_dark', (0.05, 0.05, 0.05), 0.5)
    for y in (5.2, 8.0):
        C.box(f'lift_post{y}', (0.35, 0.35, 4.2), (0, y, 2.1), yellow)
        C.box(f'lift_carriage{y}', (0.42, 0.42, 0.5), (0, y, 1.0), dark)
        for x in (-1.3, 1.3):
            C.box(f'lift_arm{y}_{x}', (1.4, 0.12, 0.08), (x / 2, y + (0.5 if y < 6 else -0.5), 1.02), yellow)
    C.box('lift_top', (0.3, 3.1, 0.25), (0, 6.6, 4.15), yellow)
    return car


def paint_booth():
    """Glass booth on the left with white light panels and a candy hood on a stand being sprayed."""
    glass = bpy.data.materials.new('booth_glass')
    glass.use_nodes = True
    g = glass.node_tree.nodes['Principled BSDF']
    g.inputs['Transmission Weight'].default_value = 1.0
    g.inputs['Roughness'].default_value = 0.05
    g.inputs['IOR'].default_value = 1.0
    frame = C.mat('booth_frame', (0.8, 0.8, 0.82), 0.4, metal=0.3)
    x0, y0 = -5.3, 3.5
    C.box('booth_glass_front', (3.6, 0.03, 3.4), (x0, y0 - 2.0, 1.7), glass)
    C.box('booth_glass_side', (0.03, 4.0, 3.4), (x0 + 1.8, y0, 1.7), glass)
    for dx in (-1.8, 0, 1.8):
        C.box(f'booth_mull{dx}', (0.08, 0.08, 3.4), (x0 + dx, y0 - 2.0, 1.7), frame)
    C.box('booth_roof', (3.7, 4.1, 0.15), (x0, y0, 3.45), frame)
    panel = K.emis('booth_panel', (1.0, 0.98, 0.95), 9.0)
    for y in (y0 - 1.0, y0 + 1.0):
        C.box(f'booth_panel{y}', (2.6, 0.8, 0.02), (x0, y, 3.36), panel)
    C.area('booth_L', (x0, y0, 3.2), (x0, y0, 0), 3.0, 900, (1.0, 0.98, 0.95))
    hood = C.box('booth_hood', (1.4, 1.1, 0.06), (x0, y0, 1.15), slabchair.candy_mat('hood_candy', (0.6, 0.02, 0.05)),
                 rot=(55, 0, 0), bevel=0.05)
    C.box('booth_stand', (0.08, 0.08, 1.0), (x0, y0 + 0.25, 0.5), frame)
    # a painter in a white suit with the spray gun (back to camera)
    p = C.person('Construction_Male_01', 'painter')
    p.place((x0 + 0.3, y0 - 0.9), 0)
    C.stand(p, 'point', (0, 10, 0))
    C.key_pose(p, 1)
    return hood


def robot_and_rim(sh):
    """The welding robot drilling a chrome swanga on a stand behind Zach's left shoulder; sparks in slow motion."""
    tur, tip = f3kit.robot_arm('robot', (2.9, 2.6, 0), 200, color=(0.95, 0.4, 0.03))
    bpy.context.view_layer.update()
    tp = tip.matrix_world.translation.copy()
    # the rim faces the torch: put its spinner cap where the torch tip is
    k = slabchair.Kit(C.link(bpy.data.objects.new('shop_rim_root', None)))
    mats = (slabchair.plain('rim_tyre', (0.012, 0.012, 0.013), 0.75), slabchair.plain('rim_ww', (0.92, 0.92, 0.9), 0.45),
            slabchair.chrome_mat('rim_chrome'))
    ctr = tp + Vector((-0.36, 0, 0))
    slabchair.swanga(k, 'shop_rim', tuple(ctr), 1, r_tyre=0.33, width=0.2, poke=0.16, mats=mats)
    stand = C.mat('rim_stand', (0.08, 0.08, 0.09), 0.5, metal=0.6)
    C.box('rim_stand_post', (0.08, 0.08, ctr.z), (ctr.x - 0.15, ctr.y, ctr.z / 2), stand)
    C.box('rim_stand_foot', (0.5, 0.5, 0.04), (ctr.x - 0.15, ctr.y, 0.02), stand)
    # the arm works: small turret sweeps, elbow chatter while drilling
    el = bpy.data.objects['robot_elbow']
    for f in range(1, edl.N_FRAMES, 6):
        t = f / K.FPS
        tur.rotation_euler.z = math.radians(1.2 * math.sin(t * 1.3))
        el.rotation_euler.x = math.radians(-95 + 0.6 * math.sin(t * 23.0))
        tur.keyframe_insert('rotation_euler', index=2, frame=f)
        el.keyframe_insert('rotation_euler', index=0, frame=f)
    bpy.context.view_layer.update()
    tp = tip.matrix_world.translation.copy()
    sparks = slow_sparks(tp, sh['v1b']['f0'], sh['v2b']['f1'], n=180, slow=0.3)
    flash = C.point('torch_flash', tp + Vector((0.05, -0.1, 0.05)), 0.0, (0.75, 0.85, 1.0), 0.02)
    ks = [(1, 0.0)]
    rnd = random.Random(5)
    for f in range(sh['v1b']['f0'], sh['v2b']['f1'] + 1):
        ks.append((f, rnd.uniform(25, 90)))
    ks.append((sh['v2b']['f1'] + 1, 0.0))
    K.keys(flash.data, 'energy', ks, 'LINEAR')
    return tp


def slow_sparks(origin, f0, f1, n=120, seed=9, speed=2.4, slow=0.3, life=(20, 46), size=0.006):
    """C.sparks with a time scale (slow-mo): the same ballistic streaks, played at `slow` speed."""
    rnd = random.Random(seed)
    m = C.mat('spark_hot', (1, 0.5, 0.1), emit=(1.0, 0.55, 0.12), emit_strength=22.0)
    out = []
    for i in range(n):
        birth = rnd.randint(f0, max(f0, f1 - 6))
        span = rnd.randint(*life)
        v = Vector((rnd.uniform(-1.2, 0.3), rnd.uniform(-1, 1), rnd.uniform(0.1, 1.0))).normalized() * speed * rnd.uniform(0.5, 1.3)
        o = C.sphere(f'spark{i}', 1.0, origin, m, seg=6)
        o.visible_shadow = False
        o.scale = (0, 0, 0)
        o.keyframe_insert('scale', frame=birth - 1)
        o.rotation_mode = 'QUATERNION'
        for k in range(0, span + 1, 2):
            t = k / K.FPS * slow
            o.location = Vector(origin) + v * t + Vector((0, 0, -4.9 * t * t))
            vel = v + Vector((0, 0, -9.8 * t))
            o.rotation_quaternion = vel.to_track_quat('Z', 'Y')
            s = size * (1 - k / (span + 1)) + size * 0.35
            o.scale = (s, s, s * (4 + 8 * slow))
            for p in ('location', 'rotation_quaternion', 'scale'):
                o.keyframe_insert(p, frame=birth + k)
        o.scale = (0, 0, 0)
        o.keyframe_insert('scale', frame=birth + span + 1)
        o['cine_ignore'] = True
        out.append(o)
    return out


def tv(sh):
    """A wall TV (left wall) showing a plain blue desktop; the cursor glides around by itself."""
    at = Vector((-W / 2 + 0.2, -0.6, 2.4))
    black = C.mat('tv_black', (0.01, 0.01, 0.012), 0.3)
    C.box('tv_body', (0.08, 1.3, 0.78), at, black, bevel=0.02)
    C.box('tv_mount', (0.15, 0.2, 0.2), at + Vector((-0.1, 0, 0)), black)
    desk = K.emis('tv_desk', (0.05, 0.25, 0.7), 2.2)
    scr = C.box('tv_screen', (0.004, 1.2, 0.68), at + Vector((0.042, 0, 0)), desk)
    icon = K.emis('tv_icon', (0.9, 0.9, 0.85), 2.5)
    for i in range(4):
        C.box(f'tv_icon{i}', (0.004, 0.07, 0.06), at + Vector((0.045, 0.5, 0.25 - i * 0.12)), icon)
    C.box('tv_taskbar', (0.004, 1.2, 0.05), at + Vector((0.045, 0, -0.315)), K.emis('tv_bar', (0.1, 0.15, 0.25), 2.0))
    # the cursor: a white arrow (triangle + tail) gliding in smooth curves, clicks an icon at the end
    me = bpy.data.meshes.new('tv_cursor')
    s = 0.05
    me.from_pydata([(0, 0, 0), (0, s * 0.45, -s * 0.85), (0, s * 0.18, -s * 0.72), (0, s * 0.42, -s * 1.15),
                    (0, s * 0.32, -s * 1.2), (0, s * 0.08, -s * 0.77), (0, -s * 0.12, -s * 0.95)], [],
                   [(0, 6, 5, 2, 1), (2, 5, 4, 3)])
    cur = C.link(bpy.data.objects.new('tv_cursor', me))
    cur.data.materials.append(K.emis('tv_cursor_white', (1, 1, 1), 4.0))
    base = at + Vector((0.048, 0, 0))
    t0, t1 = sh['v4a']['t0'], sh['v4b']['t1']
    pts = [(-0.35, -0.2), (-0.1, 0.15), (0.25, 0.05), (0.15, -0.18), (0.48, 0.25), (0.5, 0.25)]
    for i, (yy, zz) in enumerate(pts):
        f = K.fr(t0 + (t1 - t0) * 0.5 * i / (len(pts) - 1))
        cur.location = base + Vector((0, -yy, zz))
        cur.keyframe_insert('location', frame=f)
    return at


def marquee(sh):
    """A hanging LED marquee over Zach's mark: red dot-matrix text scrolling through a window."""
    at = Vector((0, 1.0, 3.6))
    black = C.mat('marq_black', (0.008, 0.008, 0.009), 0.4)
    L, Hh = 3.6, 0.5
    for dx, w in ((-(L / 2 + 1.5), 3.0), (L / 2 + 1.5, 3.0)):         # the frame hides the text outside the window
        C.box(f'marq_side{dx}', (w, 0.08, Hh + 0.3), at + Vector((dx, -0.03, 0)), black)
    C.box('marq_top', (L + 6.0, 0.08, 0.15), at + Vector((0, -0.03, Hh / 2 + 0.075)), black)
    C.box('marq_bot', (L + 6.0, 0.08, 0.15), at + Vector((0, -0.03, -Hh / 2 - 0.075)), black)
    C.box('marq_back', (L + 6.0, 0.05, Hh + 0.3), at + Vector((0, 0.08, 0)), black)
    for dx in (-1.6, 1.6):
        C.cyl(f'marq_chain{dx}', 0.01, H - at.z, (dx, at.y, (H + at.z) / 2 + 0.2), C.mat('chainm', (0.5, 0.5, 0.5), 0.3, metal=1))
    led = bpy.data.materials.new('marq_led')
    led.use_nodes = True
    nt = led.node_tree
    nt.nodes.remove(nt.nodes['Principled BSDF'])
    em = nt.nodes.new('ShaderNodeEmission')
    em.inputs['Color'].default_value = (1.0, 0.06, 0.02, 1)
    tc = nt.nodes.new('ShaderNodeTexCoord')
    vo = nt.nodes.new('ShaderNodeTexVoronoi')
    vo.inputs['Scale'].default_value = 160.0
    vo.inputs['Randomness'].default_value = 0.0
    nt.links.new(tc.outputs['Object'], vo.inputs['Vector'])
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].position, ramp.color_ramp.elements[1].position = 0.3, 0.4
    ramp.color_ramp.elements[0].color, ramp.color_ramp.elements[1].color = (1, 1, 1, 1), (0, 0, 0, 1)
    nt.links.new(vo.outputs['Distance'], ramp.inputs['Fac'])
    mul = nt.nodes.new('ShaderNodeMath')
    mul.operation = 'MULTIPLY'
    mul.inputs[1].default_value = 30.0
    nt.links.new(ramp.outputs['Color'], mul.inputs[0])
    nt.links.new(mul.outputs[0], em.inputs['Strength'])
    nt.links.new(em.outputs[0], nt.nodes['Material Output'].inputs['Surface'])
    txt = C.text('marq_text', "TELEPATHY TUESDAY  ★  NO HANDS NEEDED  ★  DEAD MAN ROLLIN'", at + Vector((0, 0.01, -0.17)),
                 size=0.36, material=led, rot=(90, 0, 0), font=C.font(FONT), align='LEFT')
    bpy.context.view_layer.update()
    width = txt.dimensions.x
    f0, f1 = sh['v5a']['f0'] - 30, sh['v5b']['f1']
    x_mid = -(width * 0.33)                                      # roughly where "TUESDAY" sits under the window centre
    speed = 1.1                                                  # m/s
    fm = (sh['v5a']['f0'] + sh['v5a']['f1']) // 2
    for f in (f0, f1):
        txt.location.x = x_mid - speed * (f - fm) / K.FPS
        txt.keyframe_insert('location', index=0, frame=f)
    for fc in txt.animation_data.action.fcurves:
        for kp in fc.keyframe_points:
            kp.interpolation = 'LINEAR'
    C.point('marq_glow', at + Vector((0, -0.6, -0.1)), 60, (1.0, 0.06, 0.02), 0.8)
    return at


def clock(sh):
    """Wall clock on the left wall: the minute hand snaps from 11:59 to 12:00 ("nap by noon")."""
    at = Vector((-W / 2 + 0.15, -4.2, 3.2))
    face = C.mat('clock_face', (0.92, 0.9, 0.85), 0.4)
    blk = C.mat('clock_black', (0.01, 0.01, 0.01), 0.4)
    C.cyl('clock_rim', 0.33, 0.07, at, C.mat('clock_rimc', (0.6, 0.02, 0.03), 0.3), rot=(0, 90, 0), verts=64)
    C.cyl('clock_face', 0.3, 0.075, at + Vector((0.001, 0, 0)), face, rot=(0, 90, 0), verts=64)
    for i in range(12):
        a = 2 * math.pi * i / 12
        r = 0.255
        C.box(f'clock_tick{i}', (0.005, 0.012 if i % 3 else 0.022, 0.045 if i % 3 else 0.06),
              at + Vector((0.04, -math.sin(a) * r, math.cos(a) * r)), blk, rot=(math.degrees(-a), 0, 0))
    hands = {}
    for name, ln, w in (('hour', 0.15, 0.018), ('minute', 0.23, 0.012), ('second', 0.25, 0.004)):
        piv = C.link(bpy.data.objects.new(f'clock_{name}', None))
        piv.location = at + Vector((0.045 + 0.003 * len(hands), 0, 0))
        hand = C.box(f'clock_{name}_hand', (0.004, w, ln), (0, 0, ln / 2 - 0.03),
                     C.mat('clock_red', (0.7, 0.02, 0.02), 0.4) if name == 'second' else blk)
        hand.parent = piv
        piv.rotation_mode = 'XYZ'
        hands[name] = piv
    t0 = sh['v6a']['t0']
    snap = t0 + 0.9
    def ang(minutes):                      # minutes after 12:00, clockwise seen from +X (the room side)
        return math.radians(-6 * minutes)
    m, h, s_ = hands['minute'], hands['hour'], hands['second']
    for f, mins in ((1, -1.0), (K.fr(snap) - 1, -1.0), (K.fr(snap), 0.6), (K.fr(snap) + 2, 0.0)):
        m.rotation_euler.x = -ang(mins)
        m.keyframe_insert('rotation_euler', index=0, frame=f)
    h.rotation_euler.x = -ang(-1.0 / 12)
    h.keyframe_insert('rotation_euler', index=0, frame=1)
    for f in range(K.fr(t0) - 30, K.fr(sh['v6b']['t1']) + 2, 24):
        sec = (f - K.fr(snap)) / K.FPS
        s_.rotation_euler.x = -math.radians(6 * sec)
        s_.keyframe_insert('rotation_euler', index=0, frame=f)
    for o in (m, s_):
        for fc in o.animation_data.action.fcurves:
            for kp in fc.keyframe_points:
                kp.interpolation = 'CONSTANT'
    return at


def doctor(sh):
    d = C.person('Medical_Male_01', 'doc')
    d.place((-1.5, -1.3), 55)
    C.stand(d, 'clipboard', (0, 18, 0))
    C.key_pose(d, sh['v3a']['f0'])
    C.stand(d, 'clipboard', (-20, 4, 0))
    C.key_pose(d, sh['v3a']['f0'] + 20)
    C.key_pose(d, sh['v3b']['f1'])
    with C.posing(d):
        C._stand(d, 'clipboard', (0, 18, 0))
        hp = C.hand_point(d, 'L')[0]
        cb = C.box('doc_clipboard', (0.23, 0.012, 0.31), hp + Vector((0.06, -0.04, 0.06)), C.mat('board', (0.45, 0.3, 0.15), 0.6),
                   rot=(-55, 0, 0))
        pg = C.box('doc_page', (0.2, 0.003, 0.26), hp + Vector((0.06, -0.047, 0.055)), C.mat('page', (0.92, 0.92, 0.9), 0.7),
                   rot=(-55, 0, 0))
        for o in (cb, pg):
            K.on_bone(o, d.rig, 'Bip01 L Hand')
    C.key_vis(d.root, [(sh['v3a']['f0'], sh['v3b']['f1'])])
    return d


def tiptoe_crew(sh):
    """v6b: two of the crew tiptoe past behind the napping Zach (slow, exaggerated, soft focus)."""
    out = []
    f0, f1 = sh['v6b']['f0'], sh['v6b']['f1']
    for i, (av, y, x0, x1) in enumerate((('Construction_Male_02', 2.3, -4.0, 1.2), ('Male_Adult_13', 3.0, -5.2, 0.0))):
        a = C.person(av, f'tip{i}')
        C.stand(a, 'hips', (0, 15, 0))
        C.key_pose(a, 1)
        for f in range(f0 - 2, f1 + 3, 3):
            u = (f - f0) / max(1, f1 - f0)
            a.place((x0 + (x1 - x0) * u, y), 90, z=0.035 * abs(math.sin(u * math.pi * 5)))
            a.root.keyframe_insert('location', frame=f)
            a.root.keyframe_insert('rotation_euler', frame=f)
        C.key_vis(a.root, [(f0, f1)])
        out.append(a)
    return out


def build():
    sc = bpy.context.scene
    sh = S()
    C.world_color((0.0, 0.0, 0.0), 0.0)
    shell()
    neon_signs()
    tool_chests()
    lift_and_slab()
    paint_booth()
    tv_at = tv(sh)
    marq_at = marquee(sh)
    clock_at = clock(sh)
    rim_tip = robot_and_rim(sh)
    doc = doctor(sh)
    tips = tiptoe_crew(sh)
    haze = bpy.data.materials.new('shop_haze')
    haze.use_nodes = True
    nt = haze.node_tree
    nt.nodes.remove(nt.nodes['Principled BSDF'])
    vol = nt.nodes.new('ShaderNodeVolumePrincipled')
    vol.inputs['Density'].default_value = 0.012
    vol.inputs['Anisotropy'].default_value = 0.4
    nt.links.new(vol.outputs[0], nt.nodes['Material Output'].inputs['Volume'])
    C.box('shop_haze', (W - 0.5, D - 0.5, H - 0.3), (0, 0, H / 2 - 0.1), haze)
    sc.cycles.volume_step_rate = 4.0
    sc.cycles.volume_max_steps = 64

    a = K.zach_rv()
    a.place((0, 0), 180)
    # ---- animation, one gag per line; B = his reaction
    K.groove(a, sh['v1a']['t0'], sh['v2a']['t0'], swang=5, nod=6, grin=0.5)
    K.groove(a, sh['v2a']['t0'], sh['v3a']['t0'], swang=6, nod=6, grin=lambda t: 1.0 if t > sh['v2b']['t0'] else 0.4)
    K.hold(a, sh['v3a']['t0'], sh['v3b']['t0'], head=(-25, 2, 0), grin=0.0)                      # listening to the doc
    K.hold(a, sh['v3b']['t0'], sh['v4a']['t0'], head=(-10, -4, 0), grin=1.0, brow=1.0, every=0.6)  # cool, what's next?
    K.hold(a, sh['v4a']['t0'], sh['v4b']['t0'], head=(30, 0, 0), grin=0.0, every=0.9)             # looking at the TV
    # v4b: dead still, only the eyes go left, right, back (he don't even flex)
    f0, f1 = sh['v4b']['f0'], sh['v4b']['f1']
    for f, ey in ((f0, (0, 0)), (f0 + 8, (18, 0)), (f0 + 18, (18, 0)), (f0 + 24, (-18, 0)), (f0 + 34, (-18, 0)),
                  (f0 + 40, (0, 0)), (f1, (0, 0))):
        K.pose(a, f, head=(0, 0, 0), smile=0.2, eyes=ey)
    K.groove(a, sh['v5a']['t0'], sh['v6a']['t0'], swang=4, nod=5, grin=0.3, head=(0, -6, 0))
    K.hold(a, sh['v6a']['t0'], sh['v6b']['t0'], head=(0, 8, 0), grin=0.0, every=0.9)
    K.hold(a, sh['v6b']['t0'], sh['v6b']['t1'], head=(12, 22, 8), grin=0.0, eyes_closed=True, every=1.5, amp=0.5)
    _still(a, [(sh['v3a']['t0'], sh['v5a']['t0']), (sh['v6a']['t0'], sh['v6b']['t1'])])
    K.chip(a, [sh['v1a']['t0'] + d for d in (0.2, 0.5, 0.8, 1.1, 1.4)] + [sh['v4a']['t0'] + 0.4, sh['v4a']['t0'] + 1.0])

    # ---- cameras
    bpy.context.view_layer.update()
    clock_look = clock_at + Vector((0.05, 0, 0))
    specs = {
        'v1a': dict(subject='zach', size='CU', angle=-4, bearing=70, move='arc', amount=40, lens=65, fstop=2.0,
                    look_offset=(-0.04, 0, 0.02), frame='center'),
        'v1b': dict(subject='zach', size='EWS', angle=-8, bearing=-18, lens=18, fstop=5.6, move='push', amount=0.12,
                    frame='center'),
        'v2a': dict(subject='zach', look_at=tuple(rim_tip + Vector((-0.2, 0, -0.03))), cam_at=tuple(rim_tip + Vector((0.55, -1.05, 0.12))),
                    cam_at1=tuple(rim_tip + Vector((0.45, -0.85, 0.1))), lens=40, fstop=2.8, frame='center', nolights=True),
        'v2b': dict(subject='zach', size='MS', angle='low', bearing=-28, lens=35, fstop=2.0, frame='left'),
        'v3a': dict(subject='doc', over='zach', size='MCU', angle='eye', lens=60, fstop=2.0, height=1.7),
        'v3b': dict(subject='zach', size='CU', angle='eye', bearing=-30, lens=70, fstop=2.0, move='push', amount=0.15,
                    frame='center'),
        'v4a': dict(subject='zach', look_at=tuple(tv_at), cam_at=tuple(tv_at + Vector((2.6, -0.9, -0.25))),
                    cam_at1=tuple(tv_at + Vector((2.1, -0.7, -0.2))), lens=35, fstop=2.8, nolights=True),
        'v4b': dict(subject='zach', size='MCU', angle='eye', bearing=0, lens=65, fstop=2.0, frame='center'),
        'v5a': dict(subject='zach', look_at=tuple(marq_at), cam_at=tuple(marq_at + Vector((1.5, -3.2, -1.15))),   # off-centre (the lift post split the car), high enough that his cap stays out of the corner
                    cam_at1=tuple(marq_at + Vector((1.2, -2.8, -1.05))), lens=32, fstop=4.0, frame='center', nolights=True),
        'v5b': dict(subject='zach', size='WS', angle='low', bearing=8, lens=18, fstop=4.0, frame='center',
                    look_offset=(0, 0, 1.0)),
        'v6a': dict(subject='zach', look_at=tuple(clock_look), cam_at=tuple(clock_at + Vector((1.5, 0.2, -0.25))),
                    cam_at1=tuple(clock_at + Vector((1.2, 0.15, -0.2))), lens=50, fstop=2.8, nolights=True),
        'v6b': dict(subject='zach', size='MS', angle='low', bearing=-12, lens=40, fstop=2.0, frame='center'),
    }
    for sid, v in specs.items():
        v.setdefault('mood', 'shop')
        v.setdefault('light', 0.3)
        if v.get('subject') == 'zach':
            v.setdefault('height', 1.45)
    actors = {'zach': a, 'doc': doc}
    C.build_cameras('shop', actors, specs, shake=0.15)
    C.shot_lights('shop', actors, specs, mood='shop', power=0.3, key_side=-1, height=1.3)
    solids = [o for o in a.chair if o.type == 'MESH' and not any(k in o.name for k in ('sign', 'neon', 'spk'))]
    K.clip_gate(a, solids, every=12, label='shop')


def _still(a, spans):
    fcs = a.swang.animation_data.action.fcurves
    for t0, t1 in spans:
        f0, f1 = K.fr(t0), K.fr(t1)
        for fc in fcs:
            for kp in [k for k in fc.keyframe_points if f0 - 1 <= k.co.x <= f1 + 1][::-1]:
                fc.keyframe_points.remove(kp)
        K.still_chair(a, t0, t1)
