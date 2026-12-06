"""THE MEMETRIX III, sequence 6a: The Sell Wall (SCRIPT.md 6, film 2:24-2:30). Builds W/sellwall.blend and
edl_sellwall.json.

    blender -b -P scene3_sellwall.py

Inside THE EXCHANGE (exchange3.build_exchange). The Sell Wall stands thirteen rows high; the top row is only its
middle five bricks, where JEANWHALE stands. Ten grey Wojaks come up the nave in single file, each peeling off to his
own place along the wall. He raises his phone and presses it to the wall (an IK reach onto the wall face); the
brick above him in the top row slides in from behind with a clunk and a red flash. JeanWhale, on top: "Every cycle
ends the same way. Not with a crash. With a shrug." (j60).

The battle (6b), the BUY wave (6c) and the break (6d) are separate scenes on the same set.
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
sys.path.insert(0, os.path.join(HERE, '..', 'tools'))
import choreo  # noqa: E402
import cine  # noqa: E402
import colour3  # noqa: E402
import exchange3  # noqa: E402
import sets3  # noqa: E402
import shots_raid  # noqa: E402

W = os.environ.get('W', os.path.expanduser('~/mx_work'))
OUT = os.path.join(W, 'sellwall.blend')
EDL = os.path.join(HERE, 'edl_sellwall.json')
VO = json.load(open(os.path.join(HERE, 'pack', 'vo', 'vo.json')))
FPS = 30
N_WOJ = 10
SEED = 6

T_J60 = 4.3                                               # JeanWhale speaks once the first bricks are in
T1 = T_J60 + VO['j60']['dur'] + 1.0


def fr(t):
    return int(round(t * FPS)) + 1


def ease(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def yaw_to(a, b):
    return choreo.dir_yaw(Vector((b[0] - a[0], b[1] - a[1], 0)))


def keyed_hide(o, pairs):
    for f, h in pairs:
        o.hide_render = h
        o.hide_viewport = h
        o.keyframe_insert('hide_render', frame=f)
        o.keyframe_insert('hide_viewport', frame=f)


def clip_travel(arm, move, speed=1.0):
    tmp = choreo.Fighter(arm, 'probe')
    s = tmp.play(0.0, move, at=(0.0, 0.0), face=0.0, speed=speed)
    return max(0.3, (tmp.where(s.t1 - 1e-3)[1] - tmp.where(0.0)[1]).xy.length)


def parent_bone(ob, rig, bone, world):
    ob.parent = rig
    ob.parent_type = 'BONE'
    ob.parent_bone = choreo.PRE + bone
    bpy.context.view_layer.update()
    ob.matrix_world = world


# ------------------------------------------------------------------------------------------------------ cast
bpy.ops.wm.open_mainfile(filepath=os.path.join(W, 'chars.blend'))
sc = bpy.context.scene
names = ('wojak_rig', 'jeanphil_rig')
keep = [bpy.data.objects[n] for n in names]
for ob in list(sc.objects):
    if ob not in keep and ob.parent not in keep:
        bpy.data.objects.remove(ob)
for a in keep:
    a.animation_data_clear()
wojak, jean = keep

f_end = fr(T1) + 30
info = exchange3.build_exchange(seed=SEED, f0=1, f1=f_end)
c = info['c']
WC = info['wall_centre']
FRONT_Y = WC.y - exchange3.BRICK.y / 2                    # the wall's face, toward the door
TOP = info['wall_top']
rows = {}
for b in info['bricks']:
    rows.setdefault(b['row'], []).append(b)
top_row = max(rows)
top = sorted(rows[top_row], key=lambda o: o.location.x)
under_jw = [o for o in top if abs(o.location.x) < 2.0]                # his five, there from the start
to_add = sorted([o for o in top if abs(o.location.x) >= 2.0], key=lambda o: (-abs(o.location.x), o.location.x))
print('SELLWALL top row %d: %d bricks, %d to add' % (top_row, len(top), len(to_add)))

# ------------------------------------------------------------------------------------------- JeanWhale on top
stand = bpy.data.objects.new('jw_stand', None)
c.objects.link(stand)
stand.location = (0.0, WC.y, TOP)
J = choreo.Fighter(jean, 'jeanwhale')
FACE_DOOR = choreo.dir_yaw(Vector((0, -1, 0)))
FACE_WALL = choreo.dir_yaw(Vector((0, 1, 0)))
s = J.play(0.0, 'stand_idle', at=(0.0, 0.0), face=FACE_DOOR, speed=0.6)
while s.t1 < T1 + 1.0:
    s = J.then('stand_idle', speed=0.6)
jean.animation_data_create()
jean.animation_data.action = J.bake(0.0, T1 + 1.0)
jean.parent = stand
jean.matrix_parent_inverse = Matrix.Identity(4)
jean['actor'] = 'jeanwhale'

# -------------------------------------------------------------------------------------------- the grey line
woj_mesh = next(o for o in wojak.children if o.type == 'MESH')
grey_mat = colour3.grey(woj_mesh.data.materials[0].copy())
grey_mat.name = 'wojak_grey'
blk = sets3.mat('phone_black', (0.02, 0.02, 0.022), rough=0.3, metal=0.6)
scr = sets3.mat('phone_sell', (0.3, 0.02, 0.02), emit=(1.0, 0.08, 0.05), strength=3.0)
rng = random.Random(SEED)
spots = []
for b in to_add:                                     # outer pairs first: nobody passes a man already at the wall
    spots.append(b)
woj = []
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
press = []
APEX = Vector((0.0, FRONT_Y - 12.0, 0))                   # the line comes up the nave and fans out to the wall
probe = choreo.Fighter(wojak, 'probe')
_s = probe.play(0.0, 'walk', at=(0.0, 0.0), face=0.0, speed=1.0)
DUR = _s.t1 - _s.t - 0.25                                 # one walk clip, with the 0.25 s blend into the next
K = clip_travel(wojak, 'walk', 1.0)
print('SELLWALL walk clip %.2f s, %.2f m' % (DUR, K))
placed = []
for i, rig in enumerate(rigs):
    rig.name = 'grey_wojak_%02d' % i
    me = next(o for o in rig.children if o.type == 'MESH')
    me.material_slots[0].link = 'OBJECT'
    me.material_slots[0].material = grey_mat
    brick = spots[i]
    goal = Vector((brick.location.x + 0.12, FRONT_Y - 0.62, 0))
    t_arr = 2.75 + 0.92 * i + rng.uniform(-0.1, 0.1)
    n = max(1, int((t_arr - 0.6) // DUR))
    apex = Vector((math.copysign(0.9, goal.x), APEX.y, 0))   # two files, one per side of the wall
    ray = (apex - goal).normalized()
    start = goal + ray * (n * K)
    t0 = t_arr - n * DUR - 0.25
    G = choreo.Fighter(rig, rig.name)
    face = yaw_to(start, goal)
    G.play(0.0, 'stand_idle', at=(start.x, start.y), face=face, speed=0.6)
    walks = [G.play(t0, 'walk', at=(start.x, start.y), face=face, blend=0.3, travel=1.0)]
    for _ in range(n - 1):
        walks.append(G.then('walk', face=face, blend=0.25, travel=1.0))
    sw = walks[-1]
    for _ in range(5):                                     # re-measure: the walk must end on the mark
        p0, p1 = G.where(walks[0].t)[1], G.where(sw.t1 - 1e-3)[1]
        got, want = (p1 - p0).xy.length, (goal - p0).xy.length
        if abs(got - want) < 0.03:
            break
        for w in walks:
            w.travel *= want / max(0.3, got)
    p1 = G.where(sw.t1 - 1e-3)[1]
    t_arr = sw.t1
    s = G.play(t_arr - 0.35, 'stand_idle', at=(goal.x, goal.y), face=FACE_WALL, blend=0.5, speed=0.7)
    while s.t1 < T1 + 1.0:
        s = G.then('stand_idle', speed=0.7)
    rig.animation_data_create()
    rig.animation_data.action = G.bake(0.0, T1 + 1.0)
    rig['actor'] = rig.name
    t_press = t_arr + 0.35
    press.append((rig, brick, t_press, goal))
    placed.append(G)
    print('SELLWALL %s from %s: %d clips from %.2f s, ends %s (mark %s) at %.2f s, presses %.2f s' % (
        rig.name, tuple(round(v, 1) for v in start.xy), n, t0, tuple(round(v, 2) for v in p1.xy),
        tuple(round(v, 2) for v in goal.xy), t_arr, t_press))
# nobody walks through anybody: closest pair of hips over the scene
worst = (9.0, None)
for t in [k / 10 for k in range(int(T1 * 10))]:
    ps = [(G.name, G.where(t)[1]) for G in placed]
    for a in range(len(ps)):
        for b in range(a + 1, len(ps)):
            d = (ps[a][1] - ps[b][1]).xy.length
            if d < worst[0]:
                worst = (d, (ps[a][0], ps[b][0], t))
print('SELLWALL closest walkers %.2f m %s' % worst)

# phones, and the reach that presses them to the wall
for rig, brick, t_press, goal in press:
    sc.frame_set(1)
    hand = rig.pose.bones[choreo.PRE + 'RightHand']
    ph = sets3.box(rig.name + '_phone', (0.075, 0.155, 0.009), (0, 0, 0), blk, c)
    ps = sets3.box(rig.name + '_phone_scr', (0.068, 0.145, 0.001), (0, 0, 0.005), scr, c)
    ps.parent = ph
    parent_bone(ph, rig, 'RightHand', Matrix.Translation(rig.matrix_world @ hand.tail))
    tgt = bpy.data.objects.new(rig.name + '_reach', None)
    c.objects.link(tgt)
    tgt.location = (goal.x - 0.05, FRONT_Y - 0.12, 1.32)
    pole = bpy.data.objects.new(rig.name + '_elbow', None)
    c.objects.link(pole)
    pole.parent = rig
    pole.location = (0.6, -0.4, 0.9)
    ik = rig.pose.bones[choreo.PRE + 'RightForeArm'].constraints.new('IK')
    ik.target = tgt
    ik.pole_target = pole
    ik.chain_count = 2
    for t, v in ((0.0, 0.0), (t_press - 0.4, 0.0), (t_press, 1.0), (t_press + 0.9, 1.0), (t_press + 1.4, 0.0)):
        ik.influence = v
        ik.keyframe_insert('influence', frame=fr(t))

# the bricks: each slides in from behind and above into its slot, a red flash and a light pulse as it lands
FLASH = []
for rig, brick, t_press, goal in press:
    slot = brick.location.copy()
    t_in = t_press + 0.15
    t_land = t_in + 0.32
    keyed_hide(brick, ((1, True), (fr(t_in) - 1, True), (fr(t_in), False)))
    for t, off in ((t_in, Vector((0, 0.9, 0.55))), (t_in + 0.2, Vector((0, 0.15, 0.06))), (t_land, Vector()),
                   (t_land + 0.05, Vector((0, 0, -0.012))), (t_land + 0.12, Vector())):
        brick.location = slot + off
        brick.keyframe_insert('location', frame=fr(t))
    brick.location = slot
    L = bpy.data.lights.new(brick.name + '_flash', 'POINT')
    L.color = (1.0, 0.12, 0.05)
    L.shadow_soft_size = 0.4
    o = bpy.data.objects.new(brick.name + '_flash', L)
    c.objects.link(o)
    o.location = slot + Vector((0, -0.6, 0.1))
    for t, e in ((0.0, 0.0), (t_land - 0.02, 0.0), (t_land + 0.03, 900.0), (t_land + 0.5, 0.0)):
        L.energy = e
        L.keyframe_insert('energy', frame=fr(t))
    FLASH.append(t_land)

# -------------------------------------------------------------------------------------------------- render
cam = bpy.data.objects.new('film_cam', bpy.data.cameras.new('film_cam'))
sc.collection.objects.link(cam)
cam.data.clip_start, cam.data.clip_end = 0.05, 500.0
sc.camera = cam
sc.frame_start, sc.frame_end = 1, f_end
sc.render.fps = FPS
sc.render.engine = 'CYCLES'
sc.cycles.device = 'CPU'
sc.render.use_motion_blur = True
sc.render.motion_blur_shutter = 0.5
jean['actor'] = 'jeanwhale'

tracks = {}
fighters = [(jean, 'jeanwhale')] + [(r, r.name) for r in rigs]
for f in range(sc.frame_start, sc.frame_end + 1):
    sc.frame_set(f)
    for rig, nm in fighters:
        h = rig.matrix_world @ rig.pose.bones[choreo.PRE + 'Hips'].head
        tracks.setdefault(nm, []).append([h.x, h.y, 0.0, 0.0])


def at_t(rig, bone, t):
    sc.frame_set(fr(t))
    return rig.matrix_world @ rig.pose.bones[choreo.PRE + bone].head


jw_head = at_t(jean, 'Head', T_J60 + 1.0)
p0 = press[0]
p3 = press[6]                                              # presses inside shot 4
w0_head = at_t(p0[0], 'Head', p0[2])
w3_head = at_t(p3[0], 'Head', p3[2])
print('SELLWALL jeanwhale head', tuple(round(v, 2) for v in jw_head))
S = shots_raid.S
t_a = press[1][2] + 0.6
t_b = T_J60 + 3.6
t_c = T_J60 + 5.2
SHOTS = [
    S('jeanwhale', 0.0, 2.6, cam_at=(0.0, -15.0, 1.8), cam_at1=(0.0, -13.0, 2.1),
      look_at=(0.0, WC.y, 3.4), lens=24, fstop=8.0),                         # the hall; the wall; the line going up
    S(p0[0].name, 2.6, t_a, cam_at=(w0_head.x - 3.2, FRONT_Y - 6.2, 1.6), cam_at1=(w0_head.x - 2.8, FRONT_Y - 5.6, 1.9),
      look_at=(w0_head.x + 0.3, FRONT_Y, 3.3), lens=30, fstop=4.0),         # the phone to the wall; the brick lands
    S('jeanwhale', t_a, t_b, cam_at=(1.4, FRONT_Y - 10.5, 1.3), cam_at1=(1.2, FRONT_Y - 9.8, 1.35),
      look_at=(jw_head.x, jw_head.y, jw_head.z - 0.45), lens=85, fstop=4.0),  # up at him on his wall: "Every cycle..."
    S(p3[0].name, t_b, t_c, cam_at=(w3_head.x + 3.2, FRONT_Y - 6.0, 2.0), cam_at1=(w3_head.x + 2.8, FRONT_Y - 5.4, 2.4),
      look_at=(w3_head.x - 0.3, FRONT_Y, 3.4), lens=30, fstop=4.0),         # another grey press; another brick
    S('jeanwhale', t_c, T1, cam_at=(jw_head.x + 0.9, jw_head.y - 3.4, jw_head.z + 0.1),
      cam_at1=(jw_head.x + 0.7, jw_head.y - 3.0, jw_head.z + 0.05), look_at=(jw_head.x, jw_head.y, jw_head.z - 0.4),
      lens=40, fstop=2.8),                                                   # "With a shrug."
]
cine.EYES.update({'jeanwhale': 1.55})
cine.EYES.update({r.name: 1.45 for r in rigs})
cine.FRAME_SCALE = 1.0
sc.render.resolution_x, sc.render.resolution_y = 1920, 1080
shots = [dict(s, cam=dict(s['cam'], subject=s['subject'])) for s in SHOTS]
frames = shots_raid.film_frames(shots)
cues = [dict(id='j60', t=T_J60)]
hits = dict(bricks=FLASH)
json.dump(dict(fps=24, scene_fps=30, shots=shots, frames=frames, tracks=tracks, eyes=dict(cine.EYES), frame_scale=1.0,
               cues=cues, hits=hits), open(EDL, 'w'))
print('SELLWALL bricks land at', [round(t, 2) for t in FLASH])
print('EDL', EDL, 'film frames', len(frames), '(%.1f s)' % (len(frames) / 24))
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
print('SAVED', OUT)
