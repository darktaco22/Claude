"""Sequence 6c, Buy Together (SCRIPT.md 6, 2:42-2:50). Builds W/sellwall_c.blend and edl_sellwall_c.json.

Continues from 6b: JeanWhale in front of the Sell Wall, Giga still holding the leaning section, Swordcat by the cut,
Anon up again. Anon turns his back on the Whale and walks a few steps to the grey crowd (the Wojaks of 6a, gathered
in the nave) and says a60. He holds his phone up to them: SELL and HOLD, swiped away; under them, green, BUY. He
presses it and one green brick forms out of light behind him. The first Wojak looks at his own phone, thumb shaking,
presses BUY: his colour comes back from his thumb outward (colour3.restore) and a second brick forms. Then the crowd
in a wave, grey to colour, brick after brick, until a green wall of bids stands across the nave ("We're buying",
e60*). It pushes forward into the red side; JeanWhale braces against it, and the Sell Wall trembles behind him.
No fighting: no review.py pass (nobody touches anybody).
"""
import json
import math
import os
import random
import sys

import bpy
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, 'fights'))
sys.path.insert(0, os.path.join(HERE, '..', 'tools'))
import choreo  # noqa: E402
import cine  # noqa: E402
import colour3  # noqa: E402
import exchange3  # noqa: E402
import sellwall  # noqa: E402
import sets3  # noqa: E402
import shots_raid  # noqa: E402

W = os.environ.get('W', os.path.expanduser('~/mx_work'))
OUT = os.path.join(W, 'sellwall_c.blend')
EDL = os.path.join(HERE, 'edl_sellwall_c.json')
VO = json.load(open(os.path.join(HERE, 'pack', 'vo', 'vo.json')))
FPS = 30
SEED = 6
N_WOJ = 10

# where 6b leaves everyone (sellwall_b.blend at its last frame)
ANON_END = (0.02, 5.75)
JW_END = (-0.06, 7.3)
SWORD_END = (-3.25, 8.21)
GIGA_END = sellwall.GIGA_AT
LEAN = math.radians(12.3)                                 # the section Giga holds (6b measures it)

# the beats
T_A60 = 1.2
T_PH = T_A60 + VO['a60']['dur'] + 0.2                     # phone up after the speech
T_SWIPE = T_PH + 0.75
T_BUY = T_SWIPE + 0.7                                     # Anon presses BUY
T_B1 = T_BUY + 0.25                                       # the first green brick
T_W_UP = T_B1 + 0.6                                       # Wojak looks at his phone
T_W = T_W_UP + 1.9                                        # ... and presses
T_WAVE = T_W + 1.3                                        # the crowd
WAVE_DT = 0.32
T_E60 = T_WAVE + WAVE_DT * (N_WOJ - 1) + 1.0              # "We're buying."
T_PUSH = T_E60 + 1.0
T_PUSH1 = T_PUSH + 2.2
T1 = T_PUSH1 + 1.6


def fr(t):
    return int(round(t * FPS)) + 1


def ease(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def keyed_hide(o, pairs):
    for f, h in pairs:
        o.hide_render = h
        o.hide_viewport = h
        o.keyframe_insert('hide_render', frame=f)
        o.keyframe_insert('hide_viewport', frame=f)


def face_to(a, b):
    return choreo.dir_yaw(Vector((b[0] - a[0], b[1] - a[1], 0)))


def idle_until(Fi, t, at, face, move='stand_idle', speed=0.7, blend=0.4):
    s = Fi.play(t, move, at=at, face=face, speed=speed, blend=blend)
    while s.t1 < T1 + 1.0:
        s = Fi.then(move, speed=speed)
    return s


# ------------------------------------------------------------------------------------------------------ cast
bpy.ops.wm.open_mainfile(filepath=os.path.join(W, 'chars.blend'))
sc = bpy.context.scene
names = ('zcat_rig', 'swordcat_rig', 'giga_rig', 'jeanphil_rig', 'wojak_rig')
keep = [bpy.data.objects[n] for n in names]
for ob in list(sc.objects):
    if ob not in keep and ob.parent not in keep:
        bpy.data.objects.remove(ob)
for a in keep:
    a.animation_data_clear()
anon, sword, giga, jean, wojak = keep

f_end = fr(T1) + 30
sc.frame_start, sc.frame_end = 1, f_end
sc.render.fps = FPS
info = exchange3.build_exchange(seed=SEED, f0=1, f1=f_end)
c = info['c']
WC = info['wall_centre']
FRONT_Y = WC.y - exchange3.BRICK.y / 2
bricks = info['bricks']
FACE_DOOR = choreo.dir_yaw(Vector((0, -1, 0)))
FACE_WALL = choreo.dir_yaw(Vector((0, 1, 0)))

# 6b's damage: the cut brick is gone (its halves lie at the foot), Giga's section leans onto his hands
cut = bpy.data.objects.get('sellbrick_03_04')
if cut:
    bricks = [b for b in bricks if b is not cut]
    bpy.data.objects.remove(cut)
gx = GIGA_END[0]
pivot = bpy.data.objects.new('sw_section_pivot', None)
c.objects.link(pivot)
pivot.location = (gx, FRONT_Y, 0.0)
for b in [b for b in bricks if abs(b.location.x - gx) < 0.95]:
    w = b.matrix_world.copy()
    b.parent = pivot
    b.matrix_world = w
pivot.rotation_euler = (LEAN, 0.0, 0.0)

# ----------------------------------------------------------------------------------------------- the crew
A = choreo.Fighter(anon, 'anon')
S = choreo.Fighter(sword, 'swordcat')
G = choreo.Fighter(giga, 'giga')
J = choreo.Fighter(jean, 'jeanwhale')
# Anon: up, turns from the Whale and walks to the crowd
ANON_AT = Vector((ANON_END[0], ANON_END[1] - 1.5, 0))
A.play(0.0, 'guard', at=ANON_END, face=FACE_WALL)
t_walk = sellwall.run_to(A, 0.25, ANON_END, ANON_AT, move='walk', speed=1.0, settle='stand_idle',
                         face_end=FACE_DOOR)
idle_until(A, t_walk + 0.1, (ANON_AT.x, ANON_AT.y), FACE_DOOR, speed=0.8)
print('SW_C anon walks to the crowd, there at %.2f s' % t_walk)
idle_until(S, 0.0, SWORD_END, face_to(SWORD_END, ANON_AT), move='guard', speed=1.0)
G.play(0.0, 'block_high', at=GIGA_END, face=FACE_WALL)
G.block(0.15, hold=T1 + 1.0)
J.play(0.0, 'guard', at=JW_END, face=FACE_DOOR)
J.block(T_PUSH - 0.2, hold=T1 + 1.0 - T_PUSH)             # braced against the green wall

# ------------------------------------------------------------------------------------------- the grey crowd
woj_mesh = next(o for o in wojak.children if o.type == 'MESH')
base_mat = woj_mesh.data.materials[0]
rigs = [wojak]
for i in range(1, N_WOJ):
    r = wojak.copy()
    r.data = wojak.data
    r.animation_data_clear()
    c.objects.link(r)
    m = woj_mesh.copy()
    m.data = woj_mesh.data
    c.objects.link(m)
    m.parent = r
    for md in m.modifiers:
        if md.type == 'ARMATURE':
            md.object = r
    rigs.append(r)
rng = random.Random(SEED)
spots = []
for k, (rad, ang) in enumerate([(3.3, a) for a in (-8, 10, -27, 28, -45, 45)] +
                               [(4.7, a) for a in (-18, 18, -37, 37)]):
    a = math.radians(ang + rng.uniform(-3, 3))
    spots.append(Vector((ANON_AT.x + rad * math.sin(a), ANON_AT.y - rad * math.cos(a), 0)))
crowd = []
for i, (rig, p) in enumerate(zip(rigs, spots)):
    rig.name = 'grey_wojak_%02d' % i
    Wf = choreo.Fighter(rig, rig.name)
    idle_until(Wf, 0.0, (p.x, p.y), face_to(p, ANON_AT), speed=0.6 + 0.1 * rng.random(), blend=0.0)
    crowd.append(Wf)
# the wave runs outward from the first buyer (the front man, nearest the middle)
order = [0] + sorted(range(1, N_WOJ), key=lambda i: (spots[i] - spots[0]).length)
T_PRESS = {0: T_W}
for k, i in enumerate(order[1:]):
    T_PRESS[i] = T_WAVE + WAVE_DT * k + rng.uniform(-0.06, 0.06)

for Fi in [A, S, G, J] + crowd:
    Fi.arm.animation_data_create()
    Fi.arm.animation_data.action = Fi.bake(0.0, T1 + 1.0)
    Fi.arm['actor'] = Fi.name


def at_t(rig, bone, t, tail=False):
    sc.frame_set(fr(t))
    pb = rig.pose.bones[choreo.PRE + bone]
    return rig.matrix_world @ (pb.tail if tail else pb.head)


# ---------------------------------------------------------------------------------------------- the phones
blk = sets3.mat('phone_black', (0.02, 0.02, 0.022), rough=0.3, metal=0.6)
m_sell = sets3.mat('phone_scr_sell', (0.3, 0.02, 0.02), emit=(1.0, 0.08, 0.05), strength=3.0)
m_hold = sets3.mat('phone_scr_hold', (0.15, 0.15, 0.16), emit=(0.6, 0.62, 0.66), strength=1.5)
m_buy = sets3.mat('phone_scr_buy', (0.02, 0.3, 0.06), emit=(0.15, 1.0, 0.3), strength=3.0)
m_txt = sets3.mat('phone_txt', (0.9, 0.9, 0.9), emit=(1.0, 1.0, 1.0), strength=6.0)


def label(name, body, size, loc, parent):
    cu = bpy.data.curves.new(name, 'FONT')
    cu.body = body
    cu.size = size
    cu.align_x, cu.align_y = 'CENTER', 'CENTER'
    cu.extrude = 0.0006
    ob = bpy.data.objects.new(name, cu)
    c.objects.link(ob)
    ob.data.materials.append(m_txt)
    ob.parent = parent
    ob.location = loc
    ob.rotation_euler = (math.pi / 2, 0, 0)                  # the text faces the screen's -y
    return ob


def phone(rig, size, normal, sell_hold, t_hold, tilt):
    """A phone in the right hand (parented to the bone), its screen (local -y) turned to `normal` (and tilted up by
    `tilt` degrees) while the hand is up at t_hold. Returns (phone, sell/hold face, buy)."""
    w, h = size
    ph = sets3.box(rig.name + '_phone', (w, 0.012 * w / 0.1, h), (0, 0, 0), blk, c, bevel=0.004)
    d = 0.006 * w / 0.1
    buy = sets3.box(rig.name + '_scr_buy', (w * 0.9, 0.001, h * 0.92), (0, -d - 0.0006, 0), m_buy, c)
    buy.parent = ph
    label(rig.name + '_txt_buy', 'BUY', w * 0.42, (0, -d - 0.0016, 0), ph)
    face = None
    if sell_hold:
        face = bpy.data.objects.new(rig.name + '_scr_face', None)
        c.objects.link(face)
        face.parent = ph
        for nm, m_, z in (('sell', m_sell, h * 0.23), ('hold', m_hold, -h * 0.23)):
            p = sets3.box(rig.name + '_scr_' + nm, (w * 0.9, 0.001, h * 0.45), (0, -d - 0.0026, z), m_, c)
            p.parent = face
            label(rig.name + '_txt_' + nm, nm.upper(), w * 0.3, (0, -d - 0.0036, z), face)
    sc.frame_set(fr(t_hold))
    hand = rig.pose.bones.get(choreo.PRE + 'RightHand')
    if hand:
        at = rig.matrix_world @ (hand.head + (hand.tail - hand.head) * 0.6)
    else:                                                  # Anon's paw is the end of his forearm
        hand = rig.pose.bones[choreo.PRE + 'RightForeArm']
        ax = (hand.tail - hand.head).normalized()
        at = rig.matrix_world @ (hand.tail + ax * 0.1) + normal.normalized() * 0.07   # held out past the paw
    ph.parent = rig
    ph.parent_type = 'BONE'
    ph.parent_bone = hand.name
    bpy.context.view_layer.update()
    rot = Matrix.Rotation(math.atan2(normal.x, -normal.y), 4, 'Z') @ Matrix.Rotation(math.radians(-tilt), 4, 'X')
    ph.matrix_world = Matrix.Translation(at) @ rot
    return ph, face, buy


def reach(rig, t_up, t_down, tgt_at, side_out, shake=None):
    """Right-arm IK onto a target in front of the chest (an empty), blended in at t_up and out at t_down."""
    tgt = bpy.data.objects.new(rig.name + '_reach', None)
    c.objects.link(tgt)
    tgt.location = tgt_at
    tgt.keyframe_insert('location', frame=1)
    if shake:                                              # the thumb shakes: a small tremor on the hand
        t0, t1 = shake
        r_ = random.Random(rig.name)
        t = t0
        while t < t1:
            tgt.location = tgt_at + Vector((r_.uniform(-1, 1), 0, r_.uniform(-1, 1))) * 0.012
            tgt.keyframe_insert('location', frame=fr(t))
            t += 1 / 12.0
        tgt.location = tgt_at
        tgt.keyframe_insert('location', frame=fr(t1 + 0.1))
    pole = bpy.data.objects.new(rig.name + '_elbow', None)
    c.objects.link(pole)
    pole.location = side_out
    ik = rig.pose.bones[choreo.PRE + 'RightForeArm'].constraints.new('IK')
    ik.target = tgt
    ik.pole_target = pole
    ik.chain_count = 2
    for t, v in ((0.0, 0.0), (t_up - 0.45, 0.0), (t_up, 1.0), (t_down, 1.0), (t_down + 0.5, 0.0)):
        ik.influence = v
        ik.keyframe_insert('influence', frame=max(1, fr(t)))


# Anon: the phone up to the crowd, screen toward them
a_hp, a_hd = at_t(anon, 'Hips', T_PH), at_t(anon, 'Head', T_PH)
fwd_a = Vector((0, -1, 0))
right_a = Vector((fwd_a.y, -fwd_a.x, 0))
a_tgt = a_hp + fwd_a * 0.3 + right_a * 0.08 + Vector((0, 0, (a_hd.z - a_hp.z) * 0.95))
reach(anon, T_PH, T_BUY + 1.4, a_tgt, a_hp + right_a * 0.5 + Vector((0, 0, -0.2)))
ph_a, face_a, buy_a = phone(anon, (0.1, 0.2), fwd_a, True, T_PH + 0.2, 10)
# the swipe: SELL and HOLD slide off sideways and are gone; BUY was under them
for t, x, s in ((0.0, 0.0, 1.0), (T_SWIPE, 0.0, 1.0), (T_SWIPE + 0.12, 0.05, 1.0), (T_SWIPE + 0.25, 0.16, 0.0)):
    face_a.location = (x, 0, 0)
    face_a.scale = (s, s, s)
    face_a.keyframe_insert('location', frame=fr(t))
    face_a.keyframe_insert('scale', frame=fr(t))
# the press: BUY flares
bb = m_buy.node_tree.nodes['Principled BSDF']
for t, e in ((0.0, 3.0), (T_BUY - 0.02, 3.0), (T_BUY + 0.04, 12.0), (T_BUY + 0.5, 3.0)):
    bb.inputs['Emission Strength'].default_value = e
    bb.inputs['Emission Strength'].keyframe_insert('default_value', frame=fr(t))

# the Wojaks: each looks at his own phone (screen to his face), presses BUY, and his colour comes back from the thumb
for i, (rig, Wf) in enumerate(zip(rigs, crowd)):
    t_p = T_PRESS[i]
    t_up = T_W_UP if i == 0 else t_p - 0.7
    hp, hd = at_t(rig, 'Hips', t_up), at_t(rig, 'Head', t_up)
    f = Vector((ANON_AT.x - hp.x, ANON_AT.y - hp.y, 0)).normalized()
    rt = Vector((f.y, -f.x, 0))
    tgt = hp + f * 0.32 + rt * 0.05 + Vector((0, 0, (hd.z - hp.z) * 0.55))
    reach(rig, t_up, t_p + 1.6, tgt, hp + rt * 0.55 + Vector((0, 0, -0.25)),
          shake=(t_up + 0.2, t_p - 0.05) if i == 0 else None)
    ph, _, _ = phone(rig, (0.075, 0.155), -f, False, t_up + 0.2, 35)   # screen up toward his eyes
    sc.frame_set(fr(t_p))
    thumb = ph.matrix_world.translation.copy()
    me = next(o for o in rig.children if o.type == 'MESH')
    me.material_slots[0].link = 'OBJECT'
    m = colour3.restore(base_mat.copy(), thumb, t_p, speed=1.3)
    m.name = 'wojak_colour_%02d' % i
    me.material_slots[0].material = m
print('SW_C presses', {rigs[i].name: round(t, 2) for i, t in sorted(T_PRESS.items(), key=lambda kv: kv[1])})

# ----------------------------------------------------------------------------------------- the green wall
BR = exchange3.BRICK
COLS, ROWS = 7, 4
Y_G0 = ANON_AT.y + 1.25                                   # behind Anon, between him and the Whale
Y_G1 = JW_END[1] - 0.6                                    # pushed up to JeanWhale's forearms
bid = bpy.data.objects.new('bid_wall', None)
c.objects.link(bid)
bid.location = (0.0, Y_G0, 0.0)
g_mat = sets3.mat('bid_brick', (0.02, 0.22, 0.06), rough=0.3, emit=(0.12, 1.0, 0.3), strength=2.2)
slots = []
for r in range(ROWS):
    for k in range(COLS):
        x = (k - (COLS - 1) / 2) * BR.x + (BR.x / 2 if r % 2 else 0.0)
        if abs(x) > (COLS - 1) / 2 * BR.x + 0.01:
            continue
        slots.append(Vector((x, 0.0, BR.z / 2 + r * BR.z)))
# who fills which: Anon the bottom middle, the first Wojak next to it, then outward and upward
slots.sort(key=lambda p: (p.z, abs(p.x), p.x))
fills = [T_B1, T_W + 0.2] + [T_PRESS[i] + 0.2 for i in order[1:]]
n_rest = len(slots) - len(fills)
t_r0 = fills[-1] + 0.25                                   # then everyone else, BUY BUY BUY: the rest stack up fast
fills += [t_r0 + 0.11 * k for k in range(n_rest)]
G_FLASH = []
for k, (p, t) in enumerate(zip(slots, fills)):
    b = sets3.box('bid_%02d' % k, (BR.x * 0.97, BR.y * 0.97, BR.z * 0.95), (0, 0, 0), g_mat, c, bevel=0.03)
    b.parent = bid
    b.location = p
    keyed_hide(b, ((1, True), (fr(t) - 1, True), (fr(t), False)))
    for dt, s in ((0.0, 0.05), (0.14, 1.12), (0.26, 0.97), (0.34, 1.0)):
        b.scale = (s, s, s)
        b.keyframe_insert('scale', frame=fr(t + dt))
    if k < len(fills) - n_rest + 4:                       # a green flash for the ones we watch form
        L = bpy.data.lights.new(b.name + '_flash', 'POINT')
        L.color = (0.2, 1.0, 0.35)
        L.shadow_soft_size = 0.3
        lo = bpy.data.objects.new(b.name + '_flash', L)
        c.objects.link(lo)
        lo.parent = bid
        lo.location = p + Vector((0, -0.5, 0.1))
        for t_, e in ((0.0, 0.0), (t - 0.02, 0.0), (t + 0.04, 700.0 if k == 0 else 350.0), (t + 0.6, 0.0)):
            L.energy = e
            L.keyframe_insert('energy', frame=max(1, fr(t_)))
        G_FLASH.append(t)
# the wall's own glow on the crowd, rising with the bricks
GL = bpy.data.lights.new('bid_glow', 'AREA')
GL.shape = 'RECTANGLE'
GL.size, GL.size_y = COLS * BR.x, ROWS * BR.z
GL.color = (0.25, 1.0, 0.4)
glo = bpy.data.objects.new('bid_glow', GL)
c.objects.link(glo)
glo.parent = bid
glo.location = (0.0, -0.35, ROWS * BR.z / 2)
glo.rotation_euler = (math.pi / 2, 0, 0)                  # facing -y, toward the crowd
for t, e in ((0.0, 0.0), (T_B1, 0.0), (T_B1 + 0.3, 40.0), (fills[-1] + 0.3, 900.0), (T1 + 1.0, 900.0)):
    GL.energy = e
    GL.keyframe_insert('energy', frame=fr(t))
# the red light over the nave gives way to the green as the wall of bids stands
for o in [o for o in c.objects if o.type == 'LIGHT' and o.name.startswith(('ex_wall_glow', 'ex_red'))]:
    e0 = o.data.energy
    k0 = 0.2 if o.name.startswith('ex_wall_glow') else 1.0     # the glow over the nave would paint the grey crowd pink
    for t, k in ((0.0, k0), (T_WAVE, k0), (fills[-1] + 0.5, 0.3 * k0), (T1 + 1.0, 0.3 * k0)):
        o.data.energy = e0 * k
        o.data.keyframe_insert('energy', frame=fr(t))
# the push: the green wall moves up the nave into the red side
for t, y in ((0.0, Y_G0), (T_PUSH, Y_G0), (T_PUSH + 0.4, Y_G0 + 0.1), (T_PUSH1, Y_G1), (T1 + 1.0, Y_G1)):
    bid.location = (0.0, y, 0.0)
    bid.keyframe_insert('location', frame=fr(t))
for fc in bid.animation_data.action.fcurves:
    for kp in fc.keyframe_points:
        kp.interpolation = 'BEZIER'
# the Sell Wall feels it: its bricks tremble, harder as the green wall closes in
rr = random.Random(SEED + 1)
for b in bricks:
    if b.parent is pivot:
        continue
    p = b.location.copy()
    t = T_PUSH + 0.6
    while t < T1 + 0.5:
        k = ease((t - T_PUSH) / (T_PUSH1 - T_PUSH + 0.6))
        b.location = p + Vector((rr.uniform(-1, 1) * 0.006, rr.uniform(-1, 1) * 0.02, rr.uniform(0, 1) * 0.008)) * k
        b.keyframe_insert('location', frame=fr(t))
        t += 0.1 + rr.uniform(0, 0.05)
    b.location = p

# --------------------------------------------------------------------------------------------------- render
cam = bpy.data.objects.new('film_cam', bpy.data.cameras.new('film_cam'))
sc.collection.objects.link(cam)
cam.data.clip_start, cam.data.clip_end = 0.05, 500.0
sc.camera = cam
sc.render.engine = 'CYCLES'
sc.cycles.device = 'CPU'
sc.render.use_motion_blur = True
sc.render.motion_blur_shutter = 0.5
tracks = {}
named = [(Fi.arm, Fi.name) for Fi in [A, S, G, J] + crowd]
for f in range(1, f_end + 1):
    sc.frame_set(f)
    for rig, nm in named:
        h = rig.matrix_world @ rig.pose.bones[choreo.PRE + 'Hips'].head
        tracks.setdefault(nm, []).append([h.x, h.y, 0.0, 0.0])

a_head = at_t(anon, 'Head', T_A60 + 2.0)
ph_at = (sc.frame_set(fr(T_BUY)), ph_a.matrix_world.translation.copy())[1]
print('SW_C phone at', tuple(round(v, 2) for v in ph_at))
w0 = rigs[0]
w0_head = at_t(w0, 'Head', T_W)
print('SW_C wojak 0 head', tuple(round(v, 2) for v in w0_head))
w0_ph = (sc.frame_set(fr(T_W)), bpy.data.objects[w0.name + '_phone'].matrix_world.translation.copy())[1]
to_anon = Vector((ANON_AT.x - w0_head.x, ANON_AT.y - w0_head.y, 0)).normalized()
b1 = bid.location + slots[0]
jw_head = at_t(jean, 'Head', T_PUSH1)
y_mid = (Y_G1 + JW_END[1]) / 2
c1, c2, c3 = T_A60 + 2.4, T_A60 + 5.2, T_PH - 0.1
SHOTS = [
    shots_raid.S('anon', 0.0, c1, cam_at=(ANON_AT.x + 0.4, ANON_AT.y - 8.0, 2.4),
                 cam_at1=(ANON_AT.x + 0.3, ANON_AT.y - 7.2, 2.2), look_at=(ANON_AT.x, ANON_AT.y, 0.9),
                 lens=35, fstop=4.0),                       # over the crowd: he walks to them, the Whale behind him
    shots_raid.S('anon', c1, c2, cam_at=(a_head.x + 0.5, a_head.y - 2.2, a_head.z - 0.15),
                 cam_at1=(a_head.x + 0.4, a_head.y - 1.9, a_head.z - 0.15),
                 look_at=(a_head.x, a_head.y, a_head.z - 0.1), lens=40, fstop=2.8),   # "Nobody holds forever."
    shots_raid.S('grey_wojak_00', c2, c3, cam_at=(ANON_AT.x + 0.45, ANON_AT.y + 0.9, 1.0),
                 look_at=(w0_head.x, w0_head.y, w0_head.z - 0.15), lens=32, fstop=4.0),   # the grey faces
    shots_raid.S('anon', c3, T_B1 - 0.1, cam_at=(ph_at.x + 0.12, ph_at.y - 0.9, ph_at.z + 0.05),
                 look_at=(ph_at.x, ph_at.y, ph_at.z), lens=85, fstop=2.8,
                 slow=[(T_SWIPE + 0.12, 0.5, 0.2)]),        # SELL, HOLD, swiped away: BUY
    shots_raid.S('anon', T_B1 - 0.1, T_W_UP + 0.3, cam_at=(b1.x + 1.9, b1.y - 0.7, 0.45),
                 look_at=(b1.x, b1.y, b1.z + 0.1), lens=32, fstop=2.8,
                 slow=[(T_B1 + 0.15, 0.5, 0.2)]),           # one green brick, out of light
    shots_raid.S('grey_wojak_00', T_W_UP + 0.3, T_WAVE - 0.2,
                 cam_at=(w0_head.x + to_anon.x * 1.5 + 0.35, w0_head.y + to_anon.y * 1.5, w0_head.z + 0.05),
                 look_at=(w0_head.x, w0_head.y, w0_head.z - 0.05), lens=28, fstop=2.8,
                 slow=[(T_W + 0.3, 0.6, 0.4)]),             # his thumb shakes; BUY; the colour comes back
    shots_raid.S('grey_wojak_00', T_WAVE - 0.2, T_E60, cam_at=(ANON_AT.x + 7.0, ANON_AT.y - 3.6, 3.3),
                 cam_at1=(ANON_AT.x + 6.4, ANON_AT.y - 3.0, 3.0), look_at=(ANON_AT.x, ANON_AT.y - 1.6, 0.9),
                 lens=24, fstop=5.6),                       # the wave, grey to colour; the bricks stack
    shots_raid.S('anon', T_E60, T_PUSH, cam_at=(ANON_AT.x - 0.3, ANON_AT.y - 8.6, 0.9),
                 look_at=(0.0, Y_G0, 1.3), lens=28, fstop=5.6),   # "We're buying.": over the crowd at the wall
    shots_raid.S('jeanwhale', T_PUSH, T1, cam_at=(-3.6, y_mid + 0.4, 2.6), cam_at1=(-3.3, y_mid + 0.2, 2.4),
                 look_at=(0.2, y_mid, 1.0), lens=28, fstop=4.0),   # the push: he braces; the red wall shakes
]
cine.EYES.update({'anon': 1.24, 'swordcat': 1.4, 'giga': 1.45, 'jeanwhale': 1.55})
cine.EYES.update({r.name: 1.65 for r in rigs})
cine.FRAME_SCALE = 1.0
sc.render.resolution_x, sc.render.resolution_y = 1920, 1080
shots = [dict(s, cam=dict(s['cam'], subject=s['subject'])) for s in SHOTS]
assert all(a['s1'] <= b['s0'] + 1e-6 for a, b in zip(shots, shots[1:])), 'shots out of order'
frames = shots_raid.film_frames(shots)
cues = [dict(id='a60', t=T_A60)] + [dict(id=k, t=T_E60 + 0.05 * n) for n, k in
                                    enumerate(('e60a', 'e60w', 'e60g', 'e60s', 'e60t', 'e60m', 'e60n'))]
hits = dict(phone=T_PH, swipe=T_SWIPE, buy=T_BUY, brick1=T_B1, wojak=T_W, wave=T_WAVE, e60=T_E60, push=T_PUSH,
            push1=T_PUSH1)
json.dump(dict(fps=24, scene_fps=30, shots=shots, frames=frames, tracks=tracks, eyes=dict(cine.EYES), frame_scale=1.0,
               cues=cues, hits=hits, bids=fills, presses=sorted(T_PRESS.values())), open(EDL, 'w'))
print('SW_C times', {k: round(v, 2) for k, v in dict(hits, a60=T_A60, end=T1).items()})
print('EDL', EDL, 'film frames', len(frames), '(%.1f s)' % (len(frames) / 24))
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
print('SAVED', OUT)
