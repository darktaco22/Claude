"""THE MEMETRIX III, sequence 4: Capitulation (SCRIPT.md 4, film 1:46-2:04). Builds W/capitulation.blend and
edl_capitulation.json.

    blender -b -P scene3_capitulation.py

Capitulation Street at grey dawn (street3.build_street). Wojak sits on the bus bench, phone in his lap. Anon runs in
along the sidewalk and drops onto the bench beside him (w40). JeanWhale walks out of the manhole steam and lays a
hand on Wojak's shoulder (an IK reach onto his shoulder bone); Wojak's colour drains to grey from the hand outward
(a shader front spreading from the contact point); the phone's SELL button is pressed (j40). Doors open up and down
the street and twenty grey Wojaks walk toward THE EXCHANGE, floating red over the clouds at the end of the street;
Wojak gets up and goes with them. Toshi walks up beside Anon and holds up her key (t40).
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
import sets3  # noqa: E402
import shots_raid  # noqa: E402

W = os.environ.get('W', os.path.expanduser('~/mx_work'))
OUT = os.path.join(W, 'capitulation.blend')
EDL = os.path.join(HERE, 'edl_capitulation.json')
VO = json.load(open(os.path.join(HERE, 'pack', 'vo', 'vo.json')))
FPS = 30
N_GREY = int(os.environ.get('N_GREY', 20))

T_SIT = 2.6                                               # Anon drops onto the bench
T_W40 = 3.3                                               # Wojak, not looking up
T_JW = T_W40 + VO['w40']['dur'] - 2.4                     # JeanWhale starts out of the steam on "stop hurting"
T_HAND = T_W40 + VO['w40']['dur'] + 1.0                   # hand on the shoulder
T_DRAIN = T_HAND + 0.1                                    # grey spreads from the hand
T_SELL = T_DRAIN + 1.0                                    # the thumb presses SELL
T_J40 = T_SELL + 0.5
T_DOORS = T_J40 + 0.6                                     # doors open up and down the street
T_RISE = T_J40 + VO['j40']['dur'] + 0.2                   # Wojak gets up and goes with them
T_WIDE = T_J40 + VO['j40']['dur'] + 0.1
T_TOSHI = T_WIDE + 0.4                                    # Toshi walks up
T_T40 = T_WIDE + 3.3                                      # "I know a way up."
T_KEY = T_T40 - 0.5
T1 = T_T40 + VO['t40']['dur'] + 1.4

bpy.ops.wm.open_mainfile(filepath=os.path.join(W, 'chars.blend'))
sc = bpy.context.scene
names = ('zcat_rig', 'wojak_rig', 'jeanphil_rig', 'toshi_rig')
keep = [bpy.data.objects[n] for n in names]
for ob in list(sc.objects):
    if ob not in keep and ob.parent not in keep:
        bpy.data.objects.remove(ob)
for a in keep:
    a.animation_data_clear()
anon, wojak, jean, toshi = keep
for o in toshi.children:                                  # her katana stays home; she brings the key
    if o.name.startswith('prop_'):
        bpy.data.objects.remove(o)

import street3  # noqa: E402
# grey Wojaks come out of these doors (side, building, bay): picked after a dry run of the same seed; any listed
# door that is not a door is simply ignored
info = street3.build_street(mode='dawn', f0=1, f1=int(T1 * FPS) + 30)
c = info['c']
BENCH = info['bench']
SEAT_Z = BENCH.z + 0.45 * street3.BENCH_SQUASH
WOJ_AT = Vector((BENCH.x - 0.05, BENCH.y - 0.82, 0))     # at the south end: JeanWhale stands just past it
ANON_AT = Vector((BENCH.x - 0.05, BENCH.y + 0.45, 0))
FACE_ROAD = choreo.dir_yaw(Vector((-1, 0, 0)))
FACE_DOWN = choreo.dir_yaw(Vector((0, -1, 0)))           # down the street, to the Exchange
MH = info['manhole']
JW_STAND = Vector((BENCH.x - 0.02, WOJ_AT.y - 0.46, 0))     # beside the bench, south of Wojak, facing him
TOSHI_AT = Vector((BENCH.x - 0.8, ANON_AT.y + 1.3, 0))


def yaw_to(a, b):
    return choreo.dir_yaw(Vector((b[0] - a[0], b[1] - a[1], 0)))


def clip_travel(arm, move, speed=1.0):
    """How far one clip of `move` carries this rig (to scale `travel` so a walk or run ends where it should)."""
    tmp = choreo.Fighter(arm, 'probe')
    s = tmp.play(0.0, move, at=(0.0, 0.0), face=0.0, speed=speed)
    return max(0.3, (tmp.where(s.t1 - 1e-3)[1] - tmp.where(0.0)[1]).xy.length)


A = choreo.Fighter(anon, 'anon')
Wj = choreo.Fighter(wojak, 'wojak')
J = choreo.Fighter(jean, 'jeanwhale')
T = choreo.Fighter(toshi, 'toshi')
# Anon: runs in along the sidewalk from behind the camera, sits (a slow blend down from the run), gets up to watch
RUN_X = BENCH.x - 0.75
RUN_FROM = ANON_AT.y + 10.0
k_run = (RUN_FROM - ANON_AT.y - 0.6) / 2.0 / clip_travel(anon, 'run')
A.play(0.0, 'run', at=(RUN_X, RUN_FROM), face=FACE_DOWN, travel=k_run)
A.then('run', face=FACE_DOWN, travel=k_run)
A.play(T_SIT - 0.55, 'sit_chin', at=(ANON_AT.x, ANON_AT.y), face=FACE_ROAD, blend=0.7, speed=0.6)
A.play(T_RISE + 0.3, 'stand_idle', face=FACE_DOWN, blend=0.8)
A.then('stand_idle')
# Wojak: on the bench, chin in hand, the whole time; then up, and away down the street with the others
Wj.play(0.0, 'sit_chin', at=(WOJ_AT.x, WOJ_AT.y), face=FACE_ROAD, speed=0.55)
Wj.then('sit_chin', speed=0.55)
Wj.play(T_RISE, 'walk', face=yaw_to(WOJ_AT, (2.5, WOJ_AT.y - 6.0)), blend=0.9, speed=0.85)
Wj.then('walk', face=FACE_DOWN, blend=0.3, speed=0.85)
Wj.then('walk', face=FACE_DOWN, blend=0.3, speed=0.85)
# JeanWhale: still, inside the steam column, then two slow strides out to Wojak's side, and stands there
J.play(0.0, 'stand_idle', at=(MH.x, MH.y), face=yaw_to(MH, JW_STAND), speed=0.5)
sj = J.play(T_JW, 'walk', face=yaw_to(MH, JW_STAND), blend=0.5, speed=0.9,
            travel=(JW_STAND - Vector((MH.x, MH.y, 0))).length / clip_travel(jean, 'walk', 0.9))
for _ in range(4):                                         # re-measure: the walk must end on his mark
    p0, p1 = J.where(sj.t)[1], J.where(sj.t1 - 1e-3)[1]
    got, want = (p1 - p0).xy.length, (JW_STAND.xy - p0.xy).length
    sj.travel *= want / max(0.2, got)
print('CAPIT jeanwhale walk ends %s (mark %s)' % (tuple(round(v, 2) for v in J.where(sj.t1 - 1e-3)[1].xy),
                                                  tuple(JW_STAND.xy)))
J.play(sj.t1 - 0.5, 'stand_idle', at=(JW_STAND.x, JW_STAND.y), face=yaw_to(JW_STAND, WOJ_AT), blend=0.5, speed=0.5)
J.then('stand_idle', speed=0.5)
J.then('stand_idle', speed=0.5)
# Toshi: off frame up the sidewalk until the wide, then walks up beside Anon and holds up her key
T.play(0.0, 'stand_idle', at=(TOSHI_AT.x, TOSHI_AT.y + 5.0), face=FACE_DOWN, speed=0.5)
T.play(T_TOSHI, 'walk', face=FACE_DOWN, blend=0.4, travel=5.0 / clip_travel(toshi, 'walk'))
T.then('stand_idle', face=FACE_DOWN, blend=0.5)
T.then('stand_idle')
F = [A, Wj, J, T]
# JeanWhale is baked on his own: the solver's spacing pushed him 0.7 m off his mark beside Wojak (his hand then could
# not reach the shoulder); nobody fights here, so there is nothing for it to resolve for him
choreo.solve([A, Wj, T], 0.0, T1, report=False, radius={'anon': 0.25, 'wojak': 0.25, 'toshi': 0.25},
             head_r={'anon': 0.22, 'wojak': 0.2, 'toshi': 0.2})
jean.animation_data_create()
jean.animation_data.action = J.bake(0.0, T1)


def ground(rig, f0, f1, step=1):
    """Keep a walker on the street surface: object z = the sidewalk height (0.15) while the hips are over the
    sidewalk, 0 over the road, a short ramp at the curb. The fight engine stands everyone on z = 0."""
    hips = rig.pose.bones[choreo.PRE + 'Hips']
    for f in range(f0, f1 + 1, step):
        sc.frame_set(f)
        h = rig.matrix_world @ hips.head
        x = abs(h.x)
        z = 0.15 * min(1.0, max(0.0, (x - (street3.ROAD - 0.1)) / 0.35))
        rig.location.z = z
        rig.keyframe_insert('location', index=2, frame=f)


# sitting: the hips of the seated clip at the seat (Wojak; Anon on the same bench)
sc.frame_set(int(1.5 * FPS))
hz = (wojak.matrix_world @ wojak.pose.bones[choreo.PRE + 'Hips'].head).z
sc.frame_set(int((T_SIT + 1.5) * FPS))
ahz = (anon.matrix_world @ anon.pose.bones[choreo.PRE + 'Hips'].head).z
print('CAPIT seated hips: wojak %.2f, anon %.2f, seat %.2f' % (hz, ahz, SEAT_Z))
f_end = int(T1 * FPS) + 1
for rig in (anon, wojak, jean, toshi):
    ground(rig, 1, f_end, step=2)
# on the bench, the sitters' hips sit 0.1 above the seat top (the clip's stool was lower or higher than the bench)
for rig, h0, t_on, t_off in ((wojak, hz, 0.0, T_RISE + 0.4), (anon, ahz, T_SIT - 0.2, T_RISE + 0.6)):
    dz = SEAT_Z + 0.1 - (h0 + 0.15)                # (ground() already stood them on the sidewalk)
    fc = rig.animation_data.action.fcurves.find('location', index=2)
    for kp in fc.keyframe_points:
        t = (kp.co.x - 1) / FPS
        w = min(1.0, max(0.0, (t - t_on) / 0.35)) * min(1.0, max(0.0, (t_off - t) / 0.35))
        if t_on <= 0.0:
            w = min(1.0, max(0.0, (t_off - t) / 0.35))
        kp.co.y += dz * w
        kp.handle_left.y += dz * w
        kp.handle_right.y += dz * w

# ---------------------------------------------------------------------------------------------------- props
def _parent_bone(ob, rig, bone, world):
    ob.parent = rig
    ob.parent_type = 'BONE'
    ob.parent_bone = choreo.PRE + bone
    bpy.context.view_layer.update()
    ob.matrix_world = world


def text(body, size, m, name):
    cu = bpy.data.curves.new(name, 'FONT')
    cu.body = body
    cu.size = size
    cu.align_x = 'CENTER'
    cu.align_y = 'CENTER'
    cu.extrude = 0.0005
    o = bpy.data.objects.new(name, cu)
    c.objects.link(o)
    o.data.materials.append(m)
    return o


def keyed_hide(o, pairs):
    for f, h in pairs:
        o.hide_render = h
        o.keyframe_insert('hide_render', frame=f)


f_sell = int(T_SELL * FPS) + 1
# Wojak's phone: on his left thigh, screen up, the red SELL button (it flashes white when pressed, then SOLD in grey)
sc.frame_set(int(2.0 * FPS))
thigh = wojak.pose.bones[choreo.PRE + 'LeftUpLeg']
th0, th1 = wojak.matrix_world @ thigh.head, wojak.matrix_world @ thigh.tail
p_at = th0.lerp(th1, 0.62) + Vector((0, 0, 0.075))
blk = sets3.mat('phone_black', (0.01, 0.01, 0.012), rough=0.2, metal=0.3)
scr = sets3.mat('phone_screen', (0.0, 0.0, 0.0), emit=(0.05, 0.07, 0.12), strength=2.0)
btn = sets3.mat('phone_sell', (0.0, 0.0, 0.0), emit=(1.0, 0.04, 0.03), strength=6.0)
bn = btn.node_tree.nodes['Principled BSDF']
for f, col, s in ((1, (1.0, 0.04, 0.03), 6.0), (f_sell, (1.0, 0.04, 0.03), 6.0), (f_sell + 1, (1, 1, 1), 30.0),
                  (f_sell + 4, (0.3, 0.3, 0.3), 3.0)):
    bn.inputs['Emission Color'].default_value = (*col, 1)
    bn.inputs['Emission Strength'].default_value = s
    bn.inputs['Emission Color'].keyframe_insert('default_value', frame=f)
    bn.inputs['Emission Strength'].keyframe_insert('default_value', frame=f)
white = sets3.mat('phone_text', (0, 0, 0), emit=(1, 1, 1), strength=8.0)
phone = sets3.box('wojak_phone', (0.075, 0.155, 0.009), (0, 0, 0), blk, c)
screen = sets3.box('wojak_phone_screen', (0.068, 0.145, 0.001), (0, 0, 0.005), scr, c)
button = sets3.box('wojak_phone_button', (0.056, 0.03, 0.0012), (0, -0.035, 0.0058), btn, c)
sell = text('SELL', 0.016, white, 'phone_sell_text')
sell.location = (0, -0.035, 0.0068)
sold = text('SOLD', 0.016, white, 'phone_sold_text')
sold.location = (0, -0.035, 0.0068)
price = text('-87.4%', 0.012, btn, 'phone_price')
price.location = (0, 0.03, 0.0062)
keyed_hide(sell, ((1, False), (f_sell + 3, False), (f_sell + 4, True)))
keyed_hide(sold, ((1, True), (f_sell + 3, True), (f_sell + 4, False)))
for o in (screen, button, sell, sold, price):
    o.parent = phone
phone.rotation_euler = (0, 0, -math.pi / 2)              # the screen's top toward his knee (he reads it)
phone.location = p_at
bpy.context.view_layer.update()
_parent_bone(phone, wojak, 'LeftUpLeg', phone.matrix_world.copy())

# JeanWhale's shades: black, frosting white when his hand lands (the possession spreading)
import shrine3  # noqa: E402
jean_mesh = next(o for o in jean.children if o.type == 'MESH')
shades = shrine3.jean_shades(jean, jean_mesh, c, glow_at=int(T_HAND * FPS) + 1, f0=1, glow=6.0)

# the hand on the shoulder: IK on his right arm onto a target riding Wojak's left shoulder
tgt = bpy.data.objects.new('jw_hand_target', None)
c.objects.link(tgt)
sc.frame_set(int(T_HAND * FPS))
sh = wojak.matrix_world @ wojak.pose.bones[choreo.PRE + 'LeftArm'].head
sh_n = wojak.matrix_world @ wojak.pose.bones[choreo.PRE + 'Neck'].head
tgt_at = sh.lerp(sh_n, 0.25) + Vector((0, 0, 0.07))
_parent_bone(tgt, wojak, 'Spine2', Matrix.Translation(tgt_at))
pole = bpy.data.objects.new('jw_elbow_pole', None)
c.objects.link(pole)
pole.parent = jean
pole.location = (0.9, 0.3, 0.6)                            # elbow out and down, to his right
ik = jean.pose.bones[choreo.PRE + 'RightForeArm'].constraints.new('IK')
ik.target = tgt
ik.pole_target = pole
ik.pole_angle = 0.0
ik.chain_count = 2
ik.use_tail = True
for t, v in ((T_HAND - 0.8, 0.0), (T_HAND, 1.0), (T_RISE - 0.2, 1.0), (T_RISE + 0.4, 0.0)):
    ik.influence = v
    ik.keyframe_insert('influence', frame=int(t * FPS) + 1)

# Wojak greys out: a front spreading from the hand at 1.6 m/s; the colour goes to a dim grey of itself
def drain(m, at, t0, speed=1.6, name=None):
    nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    lk = b.inputs['Base Color'].links[0]
    geo = nt.nodes.new('ShaderNodeNewGeometry')
    d = nt.nodes.new('ShaderNodeVectorMath')
    d.operation = 'DISTANCE'
    d.inputs[1].default_value = tuple(at)
    nt.links.new(geo.outputs['Position'], d.inputs[0])
    tv = __import__('atmos')._frame_value(nt)
    r = nt.nodes.new('ShaderNodeMath')
    r.operation = 'MULTIPLY_ADD'                       # front radius = (t - t0) * speed
    r.inputs[1].default_value = speed
    r.inputs[2].default_value = -t0 * speed
    nt.links.new(tv.outputs[0], r.inputs[0])
    e = nt.nodes.new('ShaderNodeMath')
    e.operation = 'SUBTRACT'
    nt.links.new(r.outputs[0], e.inputs[0])
    nt.links.new(d.outputs['Value'], e.inputs[1])
    mr = nt.nodes.new('ShaderNodeMapRange')
    mr.interpolation_type = 'SMOOTHSTEP'
    mr.inputs['From Min'].default_value = 0.0
    mr.inputs['From Max'].default_value = 0.12
    nt.links.new(e.outputs[0], mr.inputs['Value'])
    bw = nt.nodes.new('ShaderNodeRGBToBW')
    nt.links.new(lk.from_socket, bw.inputs['Color'])
    dim = nt.nodes.new('ShaderNodeMath')
    dim.operation = 'MULTIPLY'
    dim.inputs[1].default_value = 0.75
    nt.links.new(bw.outputs['Val'], dim.inputs[0])
    mix = nt.nodes.new('ShaderNodeMix')
    mix.data_type = 'RGBA'
    nt.links.new(mr.outputs['Result'], mix.inputs['Factor'])
    nt.links.new(lk.from_socket, mix.inputs['A'])
    nt.links.new(dim.outputs[0], mix.inputs['B'])
    nt.links.new(mix.outputs['Result'], b.inputs['Base Color'])
    # the edge of the front glows faintly cold for a moment (the frost)
    edge = nt.nodes.new('ShaderNodeMapRange')
    edge.inputs['From Min'].default_value = -0.04
    edge.inputs['From Max'].default_value = 0.04
    edge.inputs['To Min'].default_value = 0.0
    edge.inputs['To Max'].default_value = 1.0
    nt.links.new(e.outputs[0], edge.inputs['Value'])
    bell = nt.nodes.new('ShaderNodeMath')               # 4 x(1 - x): 1 on the front, 0 either side
    bell.operation = 'PINGPONG'
    bell.inputs[1].default_value = 0.5
    nt.links.new(edge.outputs['Result'], bell.inputs[0])
    b.inputs['Emission Color'].default_value = (0.75, 0.85, 1.0, 1)
    k = nt.nodes.new('ShaderNodeMath')
    k.operation = 'MULTIPLY'
    k.inputs[1].default_value = 0.2
    nt.links.new(bell.outputs[0], k.inputs[0])
    nt.links.new(k.outputs[0], b.inputs['Emission Strength'])


woj_mesh = next(o for o in wojak.children if o.type == 'MESH')
woj_mat = woj_mesh.data.materials[0]
drain(woj_mat, tgt_at, T_DRAIN)

# ------------------------------------------------------------------------------------------- the grey crowd
grey_src = woj_mat.copy()
grey_src.name = 'wojak_grey'
drain(grey_src, Vector((0, 0, 0)), -100.0)                 # grey from the start
rng = random.Random(4)
k_walk = clip_travel(wojak, 'walk')
doors = [(k, p) for k, ps in info['doors'].items() for p in ps if -48.0 < p.y < 14.0 and abs(p.y - BENCH.y) > 5.0]
rng.shuffle(doors)
crowd = []
for i in range(N_GREY):
    (side, bi), door = doors[i % len(doors)]
    delay = (i // len(doors)) * 1.4 + rng.uniform(0.0, 1.2)
    rig = wojak.copy()
    rig.data = wojak.data
    rig.animation_data_clear()
    c.objects.link(rig)
    me = woj_mesh.copy()
    me.data = woj_mesh.data
    c.objects.link(me)
    me.parent = rig
    for md in me.modifiers:
        if md.type == 'ARMATURE':
            md.object = rig
    me.material_slots[0].link = 'OBJECT'
    me.material_slots[0].material = grey_src
    rig.name = 'grey_wojak_%02d' % i
    G = choreo.Fighter(rig, rig.name)
    t0 = T_DOORS + delay
    out = Vector((side * (street3.ROAD - 1.5 - rng.uniform(0, 2.5)), door.y - rng.uniform(2.0, 4.0), 0))
    G.play(0.0, 'stand_idle', at=(door.x + side * 0.9, door.y), face=yaw_to(door, out), speed=0.5)
    G.play(t0, 'walk', face=yaw_to(door, out), blend=0.4, speed=rng.uniform(0.85, 1.0),
           travel=min(1.4, (out - door).xy.length / k_walk))              # off the sidewalk, into the road
    for _ in range(4):
        G.then('walk', face=FACE_DOWN + rng.uniform(-0.06, 0.06), blend=0.3, speed=rng.uniform(0.85, 1.0))
    rig.animation_data_create()
    rig.animation_data.action = G.bake(0.0, T1)
    # hidden inside the building until its door opens
    keyed_hide(me, ((1, True), (int(t0 * FPS) - 2, True), (int(t0 * FPS) - 1, False)))
    gp = sets3.box('grey_phone_%02d' % i, (0.075, 0.155, 0.009), (0, 0, 0), blk, c)
    gs = sets3.box('grey_phone_scr_%02d' % i, (0.068, 0.145, 0.001), (0, 0, 0.005),
                   bpy.data.materials.get('phone_screen'), c)
    gs.parent = gp
    sc.frame_set(1)
    hand = rig.pose.bones[choreo.PRE + 'RightHand']
    _parent_bone(gp, rig, 'RightHand', Matrix.Translation(rig.matrix_world @ hand.tail))
    keyed_hide(gp, ((1, True), (int(t0 * FPS) - 2, True), (int(t0 * FPS) - 1, False)))
    crowd.append((rig, door, t0))
for rig, door, t0 in crowd:
    ground(rig, 1, f_end, step=2)
# the doors they come out of: the door leaf goes (it swings in, out of sight) a moment before they step out
opened = set()
for rig, door, t0 in crowd:
    key = (round(door.x, 1), round(door.y, 1))
    if key in opened:
        continue
    opened.add(key)
    for o in c.objects:
        if o.name.startswith('door_centered_large') and (o.matrix_world.translation.xy - door.xy).length < 2.2 and \
                abs(o.matrix_world.translation.x - door.x) < 1.0:
            keyed_hide(o, ((1, False), (int((t0 - 0.5) * FPS), False), (int((t0 - 0.5) * FPS) + 1, True)))

# Toshi's key: gold, on her right hand; raised by an IK reach up and forward, glowing as it goes up
gold = sets3.mat('toshi_key', (1.0, 0.75, 0.3), rough=0.25, metal=1.0, emit=(1.0, 0.7, 0.3), strength=0.0)
kb = gold.node_tree.nodes['Principled BSDF']
for t, s in ((0.0, 0.0), (T_KEY, 0.0), (T_KEY + 0.5, 12.0)):
    kb.inputs['Emission Strength'].default_value = s
    kb.inputs['Emission Strength'].keyframe_insert('default_value', frame=int(t * FPS) + 1)
key = sets3.cyl('toshi_key_shaft', 0.008, 0.11, (0, 0, 0.0), gold, c, rot=(0, 0, 0), verts=12)
bow = sets3.cyl('toshi_key_bow', 0.028, 0.008, (0, 0, 0.07), gold, c, rot=(math.pi / 2, 0, 0), verts=24)
bit = sets3.box('toshi_key_bit', (0.03, 0.006, 0.022), (0.016, 0, -0.04), gold, c)
for o in (bow, bit):
    o.parent = key
sc.frame_set(int(T_KEY * FPS))
th = toshi.pose.bones[choreo.PRE + 'RightHand']
_parent_bone(key, toshi, 'RightHand', Matrix.Translation(toshi.matrix_world @ th.tail + Vector((0, 0, 0.1))) @
             Matrix.Scale(2.6, 4))
kt = bpy.data.objects.new('toshi_key_target', None)
c.objects.link(kt)
sc.frame_set(int((T_KEY + 0.6) * FPS))
head = toshi.matrix_world @ toshi.pose.bones[choreo.PRE + 'Head'].head
fwd = Vector((0, -1, 0))
kt.location = head + fwd * 0.3 + Vector((0.15, 0, 0.5))
kpole = bpy.data.objects.new('toshi_elbow_pole', None)
c.objects.link(kpole)
kpole.parent = toshi
kpole.location = (0.8, 0.4, 0.8)
ik2 = toshi.pose.bones[choreo.PRE + 'RightForeArm'].constraints.new('IK')
ik2.target = kt
ik2.pole_target = kpole
ik2.chain_count = 2
for t, v in ((0.0, 0.0), (T_KEY, 0.0), (T_KEY + 0.45, 1.0)):
    ik2.influence = v
    ik2.keyframe_insert('influence', frame=int(t * FPS) + 1)
kl = bpy.data.lights.new('toshi_key_glow', 'POINT')
kl.color = (1.0, 0.72, 0.35)
kl.shadow_soft_size = 0.02
for t, e in ((0.0, 0.0), (T_KEY, 0.0), (T_KEY + 0.5, 25.0)):
    kl.energy = e
    kl.keyframe_insert('energy', frame=int(t * FPS) + 1)
klo = bpy.data.objects.new('toshi_key_glow', kl)
c.objects.link(klo)
klo.parent = key

# Toshi is not in the street until she walks up (she stood in the opening wide)
for o in [o for o in toshi.children_recursive if o.type == 'MESH'] + [key, bow, bit]:
    keyed_hide(o, ((1, True), (int((T_TOSHI - 0.1) * FPS), True), (int((T_TOSHI - 0.1) * FPS) + 1, False)))

# ------------------------------------------------------------------------------------------------- render
# the film camera, made here: the Exchange is 1.9 km away (a new camera clips at 100 m)
cam = bpy.data.objects.new('film_cam', bpy.data.cameras.new('film_cam'))
sc.collection.objects.link(cam)
cam.data.clip_start, cam.data.clip_end = 0.05, 6000.0
sc.camera = cam
sc.frame_start, sc.frame_end = 1, f_end
sc.render.fps = FPS
sc.render.engine = 'CYCLES'
sc.cycles.device = 'CPU'
sc.render.use_motion_blur = True
sc.render.motion_blur_shutter = 0.5
sc.cycles.use_camera_cull = True
sc.cycles.camera_cull_margin = 0.2
for o in c.objects:                                     # the street behind the camera drops out of the BVH
    if o.type == 'MESH' and not o.name.startswith(('road', 'sidewalk', 'curb', 'exchange', 'bldg_body')):
        o.cycles.use_camera_cull = True
for rig, nm in ((anon, 'anon'), (wojak, 'wojak'), (jean, 'jeanwhale'), (toshi, 'toshi')):
    rig['actor'] = nm
tracks = {}
for f in range(sc.frame_start, sc.frame_end + 1):
    sc.frame_set(f)
    for Fi in F:
        h = Fi.arm.matrix_world @ Fi.arm.pose.bones[choreo.PRE + 'Hips'].head
        tracks.setdefault(Fi.name, []).append([h.x, h.y, 0.0, 0.0])

# where things are, for the cameras
def at_t(rig, bone, t):
    sc.frame_set(int(t * FPS) + 1)
    return rig.matrix_world @ rig.pose.bones[choreo.PRE + bone].head


sc.frame_set(f_sell)
ph = phone.matrix_world.translation.copy()
jw_head = at_t(jean, 'Head', T_J40 + 1.0)
wj_head = at_t(wojak, 'Head', T_W40 + 1.0)
to_head = at_t(toshi, 'Head', T_T40)
S = shots_raid.S
SHOTS = [
    S('anon', 0.0, T_W40 - 0.2, cam_at=(1.2, BENCH.y + 15.5, 0.9), cam_at1=(1.4, BENCH.y + 14.0, 1.0),
      look_at=(0.0, -400.0, 40.0), lens=24, fstop=8.0),                     # grey dawn down the street; Anon runs in
    S('wojak', T_W40 - 0.2, T_JW + 0.9, cam_at=(BENCH.x - 3.0, BENCH.y - 0.9, 1.05),
      cam_at1=(BENCH.x - 2.7, BENCH.y - 0.8, 1.05), look_at=(wj_head.x, wj_head.y + 0.25, wj_head.z - 0.1), lens=40,
      fstop=2.8),                                                            # Wojak, not looking up; Anon beside
    S('jeanwhale', T_JW + 0.9, T_HAND - 0.45, cam_at=(BENCH.x - 0.6, BENCH.y + 2.2, 1.25),
      look_at=(MH.x, MH.y, 1.4), lens=32, fstop=4.0),                       # out of the steam
    S('wojak', T_HAND - 0.45, T_SELL - 0.25, cam_at=(BENCH.x - 1.35, BENCH.y - 1.75, 1.3),
      look_at=(tgt_at.x, tgt_at.y + 0.1, tgt_at.z - 0.15), lens=45, fstop=2.0),   # the hand; the grey spreads
    S('wojak', T_SELL - 0.25, T_J40 + 0.1, cam_at=(ph.x - 0.2, ph.y - 0.12, ph.z + 0.3), look_at=tuple(ph),
      lens=50, fstop=2.0),                                                   # SELL
    S('jeanwhale', T_J40 + 0.1, T_WIDE, cam_at=(jw_head.x - 2.2, jw_head.y + 2.3, 1.5),
      cam_at1=(jw_head.x - 2.0, jw_head.y + 2.0, 1.5), look_at=(jw_head.x, jw_head.y, jw_head.z - 0.25), lens=35,
      fstop=2.8),                                                            # "It doesn't hurt... at all."
    S('anon', T_WIDE, T_T40 - 0.35, cam_at=(0.6, BENCH.y + 6.0, 2.6), cam_at1=(0.6, BENCH.y + 4.5, 2.4),
      look_at=(0.0, -500.0, 60.0), lens=24, fstop=8.0),                     # the grey crowd walks to the Exchange
    S('toshi', T_T40 - 0.35, T1, cam_at=(BENCH.x - 3.4, to_head.y - 2.6, 1.35),
      look_at=(to_head.x, to_head.y, to_head.z + 0.1), lens=35, fstop=2.8),   # "I know a way up."
]
cine.EYES.update({'anon': 1.24, 'wojak': 1.45, 'jeanwhale': 1.55, 'toshi': 1.55})
cine.FRAME_SCALE = 1.0
sc.render.resolution_x, sc.render.resolution_y = 1920, 1080
shots = [dict(s, cam=dict(s['cam'], subject=s['subject'])) for s in SHOTS]
frames = shots_raid.film_frames(shots)
cues = [dict(id='w40', t=T_W40), dict(id='j40', t=T_J40), dict(id='t40', t=T_T40)]
hits = dict(sit=T_SIT, hand=T_HAND, sell=T_SELL, doors=T_DOORS, rise=T_RISE, key=T_KEY)
json.dump(dict(fps=24, scene_fps=30, shots=shots, frames=frames, tracks=tracks, eyes=dict(cine.EYES), frame_scale=1.0,
               cues=cues, hits=hits), open(EDL, 'w'))
print('CAPIT times', {k: round(v, 2) for k, v in dict(hits, w40=T_W40, j40=T_J40, t40=T_T40, end=T1).items()})
print('EDL', EDL, 'film frames', len(frames), '(%.1f s)' % (len(frames) / 24))
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
print('SAVED', OUT)
