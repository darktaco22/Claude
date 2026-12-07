"""Sequence 6d, The Break (SCRIPT.md 6, 2:50-3:00). Builds W/sellwall_d.blend and edl_sellwall_d.json.

Continues from 6c: the green wall of bids pressed up to JeanWhale, the Sell Wall shaking behind him.
  * Giga shoves his leaning section back upright and past it; a pressure front runs through the Sell Wall (an
    invisible kinematic pusher sweeping it from the front, top first) and the whole wall collapses backward in a
    rigid-body simulation (Bullet, baked to keyframes). Every brick burns away into embers (a dissolve on the shared
    brick material, each brick at its own moment) while an ember storm rises behind it. Slow motion is the edit's.
  * A white SMOKE WHALE tears out of Jeanphil (a volume whale: a skin-modifier body under a noise-density Principled
    Volume) and swims once around the hall on a curve (Curve modifier: the body bends along the path), then up and out
    through the glass dome, which bursts (the top panes fly as shards).
  * Jeanphil drops to his knees (CMU 140_01's half-kneel, held), his shades black again. The green wall has done its
    work and goes up as green light. Anon walks over: "...Me?" (p60) - he offers a paw - "Just you." (a61).
No fighting: no review.py pass.
"""
import json
import math
import os
import random
import sys

import bmesh
import bpy
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, 'fights'))
sys.path.insert(0, os.path.join(HERE, '..', 'tools'))
import atmos  # noqa: E402
import choreo  # noqa: E402
import cine  # noqa: E402
import exchange3  # noqa: E402
import sellwall  # noqa: E402
import sets3  # noqa: E402
import shots_raid  # noqa: E402
import shrine3  # noqa: E402

W = os.environ.get('W', os.path.expanduser('~/mx_work'))
OUT = os.path.join(W, 'sellwall_d.blend')
EDL = os.path.join(HERE, 'edl_sellwall_d.json')
VO = json.load(open(os.path.join(HERE, 'pack', 'vo', 'vo.json')))
FPS = 30
SEED = 6
N_WOJ = 10

# where 6c leaves everyone
ANON_AT = Vector((0.02, 4.25, 0))
JW_END = (-0.06, 7.3)
SWORD_END = (-3.25, 8.21)
GIGA_END = sellwall.GIGA_AT
LEAN = math.radians(12.3)
Y_G1 = JW_END[1] - 0.6                                    # the green wall, pressed to his forearms

# the beats
T_SHOVE = 0.5                                             # Giga shoves his section back
T_COL = 0.9                                               # the pressure front: the wall goes
T_TEAR = 3.7                                              # the smoke whale tears out of Jeanphil
T_KNEEL = T_TEAR + 1.2
T_GREEN = T_TEAR + 1.5                                    # the green wall goes up as light
T_WALK = T_TEAR + 2.6                                     # Anon walks over to him
T_DOME = T_TEAR + 8.2                                     # the whale bursts out through the dome
T_P60 = T_DOME + 1.7
T_A61 = T_P60 + VO['p60']['dur'] + 0.9
T1 = T_A61 + VO['a61']['dur'] + 1.6

choreo.MOVES['kneel'] = ('140_01', 84, 94, None, None)   # down on the right knee (the half-kneel of a get-up)
choreo.MOVES['stand_idle'] = ('56_07', 22, 72, None, None)  # the steady middle: the clip's ends swing the hips 35-50 deg


def fr(t):
    return int(round(t * FPS)) + 1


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


def node(nt, kind, **inputs):
    n = nt.nodes.new(kind)
    for k, v in inputs.items():
        if k == 'operation':
            n.operation = v
        else:
            n.inputs[k].default_value = v
    return n


def dissolve(m, t0, spread, dur, edge_col, strength=30.0, scale=3.5):
    """Burn a material away: each object (Object Info random) starts at t0 + random * spread and is gone after dur;
    a noise threshold eats it, the burning edge glows edge_col."""
    nt = m.node_tree
    out = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL')
    surf = out.inputs['Surface'].links[0].from_socket
    tv = atmos._frame_value(nt)
    oi = nt.nodes.new('ShaderNodeObjectInfo')
    td = node(nt, 'ShaderNodeMath', operation='MULTIPLY_ADD')
    td.inputs[1].default_value = spread
    td.inputs[2].default_value = t0
    nt.links.new(oi.outputs['Random'], td.inputs[0])
    dt = node(nt, 'ShaderNodeMath', operation='SUBTRACT')
    nt.links.new(tv.outputs[0], dt.inputs[0])
    nt.links.new(td.outputs[0], dt.inputs[1])
    k = node(nt, 'ShaderNodeMath', operation='DIVIDE')
    k.use_clamp = True
    k.inputs[1].default_value = dur
    nt.links.new(dt.outputs[0], k.inputs[0])
    tc = nt.nodes.new('ShaderNodeTexCoord')
    nz = nt.nodes.new('ShaderNodeTexNoise')
    nz.inputs['Scale'].default_value = scale
    nz.inputs['Detail'].default_value = 4.0
    nt.links.new(tc.outputs['Object'], nz.inputs['Vector'])
    thr = node(nt, 'ShaderNodeMath', operation='MULTIPLY_ADD')
    thr.inputs[1].default_value = 1.25
    thr.inputs[2].default_value = -0.12
    nt.links.new(k.outputs[0], thr.inputs[0])
    vis = node(nt, 'ShaderNodeMath', operation='GREATER_THAN')
    nt.links.new(nz.outputs['Fac'], vis.inputs[0])
    nt.links.new(thr.outputs[0], vis.inputs[1])
    d = node(nt, 'ShaderNodeMath', operation='SUBTRACT')
    nt.links.new(nz.outputs['Fac'], d.inputs[0])
    nt.links.new(thr.outputs[0], d.inputs[1])
    ad = node(nt, 'ShaderNodeMath', operation='ABSOLUTE')
    nt.links.new(d.outputs[0], ad.inputs[0])
    edge = nt.nodes.new('ShaderNodeMapRange')
    edge.inputs['From Min'].default_value = 0.0
    edge.inputs['From Max'].default_value = 0.07
    edge.inputs['To Min'].default_value = 1.0
    edge.inputs['To Max'].default_value = 0.0
    nt.links.new(ad.outputs[0], edge.inputs['Value'])
    on = node(nt, 'ShaderNodeMath', operation='GREATER_THAN')
    on.inputs[1].default_value = 0.001
    nt.links.new(k.outputs[0], on.inputs[0])
    es = node(nt, 'ShaderNodeMath', operation='MULTIPLY')
    nt.links.new(edge.outputs['Result'], es.inputs[0])
    nt.links.new(on.outputs[0], es.inputs[1])
    es2 = node(nt, 'ShaderNodeMath', operation='MULTIPLY')
    es2.inputs[1].default_value = strength
    nt.links.new(es.outputs[0], es2.inputs[0])
    em = nt.nodes.new('ShaderNodeEmission')
    em.inputs['Color'].default_value = edge_col
    nt.links.new(es2.outputs[0], em.inputs['Strength'])
    add = nt.nodes.new('ShaderNodeAddShader')
    nt.links.new(surf, add.inputs[0])
    nt.links.new(em.outputs[0], add.inputs[1])
    tr = nt.nodes.new('ShaderNodeBsdfTransparent')
    mix = nt.nodes.new('ShaderNodeMixShader')
    nt.links.new(vis.outputs[0], mix.inputs['Fac'])
    nt.links.new(tr.outputs[0], mix.inputs[1])
    nt.links.new(add.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs['Surface'])
    return m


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
ROOF_Z = exchange3.ROOF_Z
cut = bpy.data.objects.get('sellbrick_03_04')
bricks = [b for b in info['bricks'] if b is not cut]
if cut:
    bpy.data.objects.remove(cut)
FACE_DOOR = choreo.dir_yaw(Vector((0, -1, 0)))
FACE_WALL = choreo.dir_yaw(Vector((0, 1, 0)))

# ----------------------------------------------------------------------------------------------- the people
A = choreo.Fighter(anon, 'anon')
S = choreo.Fighter(sword, 'swordcat')
G = choreo.Fighter(giga, 'giga')
J = choreo.Fighter(jean, 'jeanwhale')
# Anon: turns to watch the wall go, then walks over to Jeanphil
A.play(0.0, 'stand_idle', at=(ANON_AT.x, ANON_AT.y), face=FACE_DOOR, speed=0.8)
A.play(0.4, 'stand_idle', at=(ANON_AT.x, ANON_AT.y), face=FACE_WALL, speed=0.8, blend=0.6)
ANON_GOAL = Vector((JW_END[0] + 0.2, JW_END[1] - 1.5, 0))   # he is bowed forward: his head is 0.6 m out
t_arr = sellwall.run_to(A, T_WALK, (ANON_AT.x, ANON_AT.y), ANON_GOAL, move='walk', settle='stand_idle',
                        face_end=face_to(ANON_GOAL, JW_END))
idle_until(A, t_arr + 0.1, (ANON_GOAL.x, ANON_GOAL.y), face_to(ANON_GOAL, JW_END), speed=0.8)
print('SW_D Anon at Jeanphil %.2f s' % t_arr)
idle_until(S, 0.0, SWORD_END, face_to(SWORD_END, (0, WC.y)), move='guard', speed=1.0)
# Giga: arms up under his section; the shove; then he stands and watches
G.play(0.0, 'block_high', at=GIGA_END, face=FACE_WALL)
G.block(0.15, hold=T_SHOVE + 0.35)
idle_until(G, T_COL + 0.4, GIGA_END, FACE_WALL, speed=0.8, blend=0.5)
# Jeanphil: braced; the whale tears out of him (he arches, stumbles); down on one knee, and stays there
J.play(0.0, 'guard', at=JW_END, face=FACE_DOOR)
J.block(0.0, hold=T_TEAR - 0.2)
J.play(T_TEAR - 0.05, 'stumble', face=FACE_DOOR, blend=0.15, travel=0.25)
kn = choreo.clip(jean, 'kneel')
J.play(T_KNEEL, 'kneel', face=FACE_DOOR, blend=0.6, speed=max(0.02, (kn.n - 1) / 30.0 / (T1 + 1.0 - T_KNEEL)),
       travel=0.0)

# the crowd (the 6c Wojaks, in colour now), watching the wall
woj_mesh = next(o for o in wojak.children if o.type == 'MESH')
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
    rig.name = 'wojak_%02d' % i
    Wf = choreo.Fighter(rig, rig.name)
    idle_until(Wf, 0.0, (p.x, p.y), face_to(p, (0.0, WC.y)), speed=0.6 + 0.1 * rng.random(), blend=0.0)
    crowd.append(Wf)

for Fi in [A, S, G, J] + crowd:
    Fi.arm.animation_data_create()
    Fi.arm.animation_data.action = Fi.bake(0.0, T1 + 1.0)
    Fi.arm['actor'] = Fi.name


def at_t(rig, bone, t, tail=False):
    sc.frame_set(fr(t))
    pb = rig.pose.bones[choreo.PRE + bone]
    return rig.matrix_world @ (pb.tail if tail else pb.head)


# Anon offers a paw: right-arm IK out toward Jeanphil
ap = at_t(anon, 'Hips', T_A61 - 0.4)
jh = at_t(jean, 'Head', T_A61 - 0.4)
to_j = Vector((jh.x - ap.x, jh.y - ap.y, 0)).normalized()
rt = Vector((to_j.y, -to_j.x, 0))
tgt = bpy.data.objects.new('anon_paw_target', None)
c.objects.link(tgt)
tgt.location = ap + to_j * 0.42 + rt * 0.06 + Vector((0, 0, 0.18))
pole = bpy.data.objects.new('anon_paw_elbow', None)
c.objects.link(pole)
pole.location = ap + rt * 0.5 + Vector((0, 0, -0.3))
ik = anon.pose.bones[choreo.PRE + 'RightForeArm'].constraints.new('IK')
ik.target = tgt
ik.pole_target = pole
ik.chain_count = 2
for t, v in ((0.0, 0.0), (T_A61 - 0.9, 0.0), (T_A61 - 0.3, 1.0), (T1 + 1.0, 1.0)):
    ik.influence = v
    ik.keyframe_insert('influence', frame=fr(t))

# his shades: the Whale's white glow until it leaves him, then black again
jean_mesh = next(o for o in jean.children if o.type == 'MESH')
shades = shrine3.jean_shades(jean, jean_mesh, c, glow_at=2, f0=1, glow=6.0)
gm = bpy.data.materials['jeanwhale_glasses']
gb = gm.node_tree.nodes['Principled BSDF']
for t, v in ((T_TEAR + 0.25, 6.0), (T_TEAR + 0.35, 0.0)):
    gb.inputs['Emission Strength'].default_value = v
    gb.inputs['Emission Strength'].keyframe_insert('default_value', frame=fr(t))
for fc in gm.node_tree.animation_data.action.fcurves:
    for kp in fc.keyframe_points:
        kp.interpolation = 'CONSTANT'

# -------------------------------------------------------------------------------------- the collapse (Bullet)
gx = GIGA_END[0]
section = [b for b in bricks if abs(b.location.x - gx) < 0.95]
piv = Matrix.Translation((gx, FRONT_Y, 0.0))
rest = {b.name: b.matrix_world.copy() for b in section}
for b in section:                                         # leaning on Giga's hands; shoved back past upright
    for t, a in ((0.0, LEAN), (T_SHOVE, LEAN), (T_COL, -0.06)):
        b.matrix_world = piv @ Matrix.Rotation(a, 4, 'X') @ piv.inverted() @ rest[b.name]
        b.keyframe_insert('location', frame=fr(t))
        b.keyframe_insert('rotation_euler', frame=fr(t))
floor = sets3.box('rb_floor', (60.0, 60.0, 0.2), (0, 0, -0.1), sets3.mat('rb_none'), c)
floor.hide_render = True
pusher = sets3.box('rb_pusher', (exchange3.WALL_COLS * exchange3.BRICK.x + 2.0, 0.4, 6.0), (0, 0, 0),
                   sets3.mat('rb_none'), c)
pusher.hide_render = True
for t, y, tilt in ((0.0, FRONT_Y - 0.6, 0.0), (T_COL, FRONT_Y - 0.6, 0.0), (T_COL + 0.4, FRONT_Y + 0.9, -0.22),
                   (T_COL + 0.7, FRONT_Y + 1.4, -0.3), (T_COL + 0.75, FRONT_Y + 1.4, -0.3)):
    pusher.location = (0.0, y, 3.6)
    pusher.rotation_euler = (tilt, 0, 0)                   # the top leads: the wall goes over backward
    pusher.keyframe_insert('location', frame=fr(t))
    pusher.keyframe_insert('rotation_euler', frame=fr(t))
pusher.location = (0.0, FRONT_Y + 1.4, 30.0)             # then out of the way
pusher.keyframe_insert('location', frame=fr(T_COL + 0.8))
bpy.ops.rigidbody.world_add()
rw = sc.rigidbody_world
rw.point_cache.frame_start = 1
rw.point_cache.frame_end = f_end
rw.substeps_per_frame = 8
rw.solver_iterations = 20
for o, kind in [(floor, 'PASSIVE'), (pusher, 'PASSIVE')] + [(b, 'ACTIVE') for b in bricks]:
    rw.collection = rw.collection or bpy.data.collections.new('rb_world')
    if o.name not in rw.collection.objects:
        rw.collection.objects.link(o)
for o in [floor, pusher] + bricks:
    rb = o.rigid_body
    rb.type = 'PASSIVE' if o in (floor, pusher) else 'ACTIVE'
    rb.collision_shape = 'BOX'
    rb.friction = 0.7
    rb.restitution = 0.05
    rb.collision_margin = 0.005
    if o in (floor, pusher):
        rb.kinematic = True
        continue
    rb.mass = 15.0
    rb.linear_damping = 0.08
    rb.angular_damping = 0.15
    rb.kinematic = True                                   # held (and keyed) until the front reaches it
    o.keyframe_insert('rigid_body.kinematic', frame=1)
    o.keyframe_insert('rigid_body.kinematic', frame=fr(T_COL) - 1)
    rb.kinematic = False
    o.keyframe_insert('rigid_body.kinematic', frame=fr(T_COL))
sc.frame_set(1)
f_sim = fr(T_COL + 5.5)
rec = {b.name: [] for b in bricks}                       # step the sim frame by frame and record (the bake
for f in range(1, f_sim + 1):                             # operator needs a UI context)
    sc.frame_set(f)
    for b in bricks:
        rec[b.name].append(b.matrix_world.copy())
bpy.ops.rigidbody.world_remove()
for b in bricks:
    b.animation_data_clear()
    for f, M in enumerate(rec[b.name], start=1):
        if f > 1 and f < fr(T_COL) - 2 and b not in section:
            continue
        b.matrix_world = M
        b.keyframe_insert('location', frame=f)
        b.keyframe_insert('rotation_euler', frame=f)
for o in (floor, pusher):
    bpy.data.objects.remove(o)
sc.frame_set(f_sim)
print('SW_D collapse: %d bricks, %d below 1 m at %.1f s, furthest y %.1f' % (
    len(bricks), sum(1 for b in bricks if b.matrix_world.translation.z < 1.0), T_COL + 5.5,
    max(b.matrix_world.translation.y for b in bricks)))
# they burn away into embers, each at its own moment
dissolve(exchange3.brick_mat(), T_COL + 0.9, 3.2, 1.4, (1.0, 0.35, 0.05, 1.0), strength=40.0)
for o in [o for o in bpy.data.objects if o.name.startswith('sellbrick') and o.type == 'MESH']:
    keyed_hide(o, ((1, False), (fr(T_COL + 0.9 + 3.2 + 1.4 + 0.3), True)))
# the ember storm behind the wall
em_mat = sets3.mat('ember', (0.0, 0.0, 0.0), emit=(1.0, 0.38, 0.08), strength=60.0)
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=0.025, location=(0, 0, -50))
ember = bpy.context.object
ember.name = 'ember_bead'
ember.data.materials.append(em_mat)
for u in list(ember.users_collection):
    u.objects.unlink(ember)
c.objects.link(ember)
emitter = sets3.box('ember_emitter', (exchange3.WALL_COLS * exchange3.BRICK.x + 2, 5.0, 0.05),
                    (0.0, WC.y + 2.2, 0.4), em_mat, c)
emitter.hide_render = True
ps = emitter.modifiers.new('embers', 'PARTICLE_SYSTEM').particle_system.settings
ps.count = 2500
ps.frame_start, ps.frame_end = fr(T_COL + 1.0), fr(T_COL + 6.0)
ps.lifetime, ps.lifetime_random = 90, 0.5
ps.normal_factor = 1.6
ps.factor_random = 1.2
ps.brownian_factor = 0.6
ps.effector_weights.gravity = -0.08
ps.render_type = 'OBJECT'
ps.instance_object = ember
ps.particle_size = 1.0
ps.size_random = 0.7
ps.use_rotations = False
emitter.show_instancer_for_render = False

# ------------------------------------------------------------------------------------------ the green wall
BR = exchange3.BRICK
g_mat = sets3.mat('bid_brick', (0.02, 0.22, 0.06), rough=0.3, emit=(0.12, 1.0, 0.3), strength=2.2)
k = 0
for r in range(4):
    for kk in range(7):
        x = (kk - 3) * BR.x + (BR.x / 2 if r % 2 else 0.0)
        if abs(x) > 3 * BR.x + 0.01:
            continue
        sets3.box('bid_%02d' % k, (BR.x * 0.97, BR.y * 0.97, BR.z * 0.95), (x, Y_G1, BR.z / 2 + r * BR.z), g_mat, c,
                  bevel=0.03)
        k += 1
dissolve(g_mat, T_GREEN, 1.4, 0.9, (0.4, 1.0, 0.5, 1.0), strength=25.0, scale=5.0)
for o in [o for o in bpy.data.objects if o.name.startswith('bid_') and o.type == 'MESH']:
    keyed_hide(o, ((1, False), (fr(T_GREEN + 1.4 + 0.9 + 0.3), True)))   # gone: the burnt-out shells rendered black
GL = bpy.data.lights.new('bid_glow', 'AREA')
GL.shape = 'RECTANGLE'
GL.size, GL.size_y = 7 * BR.x, 4 * BR.z
GL.color = (0.25, 1.0, 0.4)
glo = bpy.data.objects.new('bid_glow', GL)
c.objects.link(glo)
glo.location = (0.0, Y_G1 - 0.35, 2 * BR.z)
glo.rotation_euler = (math.pi / 2, 0, 0)
for t, e in ((0.0, 900.0), (T_GREEN, 900.0), (T_GREEN + 2.5, 0.0)):
    GL.energy = e
    GL.keyframe_insert('energy', frame=fr(t))
# the red light over the nave dies with the wall; the dome's cold light takes the hall
for o in [o for o in c.objects if o.type == 'LIGHT' and o.name.startswith(('ex_wall_glow', 'ex_red'))]:
    e0 = o.data.energy
    k0 = 0.06 if o.name.startswith('ex_wall_glow') else 0.3
    for t, kk in ((0.0, k0), (T_COL + 0.5, k0), (T_COL + 4.0, 0.02)):
        o.data.energy = e0 * kk
        o.data.keyframe_insert('energy', frame=fr(t))

# ---------------------------------------------------------------------------------------- the smoke whale
# path: from inside the wall straight out through Jeanphil, up over the crowd, once round the hall, up and out
pts = [(0.0, 15.0, 1.3), (0.0, 11.0, 1.3), (JW_END[0], JW_END[1], 1.3), (0.3, 3.4, 3.4), (-3.0, -3.5, 6.5)]
for i in range(10):
    th = math.radians(205 + 38 * i)
    pts.append((10.5 * math.cos(th), 1.0 + 10.5 * math.sin(th), 8.0 + 0.45 * i))
pts += [(3.0, -4.5, 13.5), (1.2, -0.8, 18.0), (0.0, 0.0, 23.0), (0.0, 0.0, 31.0), (0.0, 0.0, 45.0)]
cu = bpy.data.curves.new('whale_path', 'CURVE')
cu.dimensions = '3D'
cu.twist_mode = 'MINIMUM'
sp = cu.splines.new('BEZIER')
sp.bezier_points.add(len(pts) - 1)
for bp, p in zip(sp.bezier_points, pts):
    bp.co = p
    bp.handle_left_type = bp.handle_right_type = 'AUTO'
path = bpy.data.objects.new('whale_path', cu)
c.objects.link(path)
dg = bpy.context.evaluated_depsgraph_get()
pm = path.evaluated_get(dg).to_mesh()
pv = [v.co.copy() for v in pm.vertices]
path.evaluated_get(dg).to_mesh_clear()
acc = [0.0]
for a, b in zip(pv, pv[1:]):
    acc.append(acc[-1] + (b - a).length)


def s_at(p):
    i = min(range(len(pv)), key=lambda j: (pv[j] - Vector(p)).length)
    return acc[i]


S_JW = s_at((JW_END[0], JW_END[1], 1.3))
S_ROOF = next(acc[i] for i in range(len(pv)) if pv[i].z > ROOF_Z + 4.0 and acc[i] > S_JW + 20)
print('SW_D whale path %.1f m, Jeanphil at %.1f, dome at %.1f' % (acc[-1], S_JW, S_ROOF))
# the body: a skin-modifier spine, nose at +x
LEN = 7.2
prof = [(3.6, 0.35), (3.3, 0.7), (2.6, 0.95), (1.6, 1.05), (0.4, 1.0), (-0.8, 0.8), (-1.9, 0.52), (-2.8, 0.3),
        (-3.4, 0.17)]
bm = bmesh.new()
vs = [bm.verts.new((x, 0, 0)) for x, _ in prof]
for a, b in zip(vs, vs[1:]):
    bm.edges.new((a, b))
fins = []
for tip in ((-4.1, 1.25, 0.05), (-4.1, -1.25, 0.05)):       # flukes
    fins.append((bm.verts.new(tip), vs[-1], 0.05))
for tip in ((1.0, 1.6, -0.55), (1.0, -1.6, -0.55)):          # pectoral fins
    fins.append((bm.verts.new(tip), vs[3], 0.06))
for tv_, base, _ in fins:
    bm.edges.new((base, tv_))
wm = bpy.data.meshes.new('smoke_whale')
bm.to_mesh(wm)
bm.free()
whale = bpy.data.objects.new('smoke_whale', wm)
c.objects.link(whale)
sk = whale.modifiers.new('skin', 'SKIN')
for v, (x, r) in zip(wm.skin_vertices[0].data, prof + [(0, 0.06)] * 4):
    v.radius = (r, r * 0.85)
for j in range(len(prof), len(prof) + 4):
    wm.skin_vertices[0].data[j].radius = (0.3 if j < len(prof) + 2 else 0.35, 0.05)
wm.skin_vertices[0].data[0].use_root = True
whale.modifiers.new('sub', 'SUBSURF').levels = 2
dg = bpy.context.evaluated_depsgraph_get()
baked = bpy.data.meshes.new_from_object(whale.evaluated_get(dg))
whale.modifiers.clear()
whale.data = baked
cm = whale.modifiers.new('swim', 'CURVE')
cm.object = path
cm.deform_axis = 'POS_X'
for t, s in ((0.0, S_JW - 3.0), (T_TEAR - 0.2, S_JW - 3.0), (T_TEAR + 1.0, S_JW + 1.0),
             (T_TEAR + 2.0, S_JW + 7.5), (T_DOME, S_ROOF), (T_DOME + 2.0, S_ROOF + 22.0)):
    whale.location = (s - 3.6, 0.0, 0.0)                  # the nose (x 3.6) at path distance s
    whale.keyframe_insert('location', frame=fr(t))
vm = bpy.data.materials.new('smoke_whale')
vm.use_nodes = True
nt = vm.node_tree
nt.nodes.clear()
out = nt.nodes.new('ShaderNodeOutputMaterial')
vol = nt.nodes.new('ShaderNodeVolumePrincipled')
vol.inputs['Color'].default_value = (0.95, 0.97, 1.0, 1)
vol.inputs['Emission Color'].default_value = (0.85, 0.92, 1.0, 1)
vol.inputs['Emission Strength'].default_value = 0.25
tc = nt.nodes.new('ShaderNodeTexCoord')
nz = nt.nodes.new('ShaderNodeTexNoise')
nz.inputs['Scale'].default_value = 1.4
nz.inputs['Detail'].default_value = 8.0
nt.links.new(tc.outputs['Object'], nz.inputs['Vector'])
mr = nt.nodes.new('ShaderNodeMapRange')
mr.inputs['From Min'].default_value = 0.3
mr.inputs['From Max'].default_value = 0.65
nt.links.new(nz.outputs['Fac'], mr.inputs['Value'])
dens = nt.nodes.new('ShaderNodeValue')
dens.name = 'density'
mul = node(nt, 'ShaderNodeMath', operation='MULTIPLY')
nt.links.new(mr.outputs['Result'], mul.inputs[0])
nt.links.new(dens.outputs[0], mul.inputs[1])
nt.links.new(mul.outputs[0], vol.inputs['Density'])
nt.links.new(vol.outputs[0], out.inputs['Volume'])
for t, d in ((0.0, 0.0), (T_TEAR - 0.1, 0.0), (T_TEAR + 0.6, 7.0), (T_DOME + 1.0, 7.0), (T_DOME + 2.0, 0.0)):
    dens.outputs[0].default_value = d
    dens.outputs[0].keyframe_insert('default_value', frame=fr(t))
whale.data.materials.append(vm)
# the tear: a cold flash at his chest
L = bpy.data.lights.new('tear_flash', 'POINT')
L.color = (0.85, 0.92, 1.0)
L.shadow_soft_size = 0.6
lo = bpy.data.objects.new('tear_flash', L)
c.objects.link(lo)
lo.location = (JW_END[0], JW_END[1] - 0.4, 1.3)
for t, e in ((0.0, 0.0), (T_TEAR - 0.05, 0.0), (T_TEAR + 0.1, 3000.0), (T_TEAR + 1.2, 0.0)):
    L.energy = e
    L.keyframe_insert('energy', frame=fr(t))

# --------------------------------------------------------------------------------------------- the dome
dome = bpy.data.objects['ex_dome']
DR = exchange3.DOME_R
top = [p.index for p in dome.data.polygons if p.center.z > DR * 0.72]
holed = dome.copy()
holed.data = dome.data.copy()
holed.name = 'ex_dome_holed'
c.objects.link(holed)
bm = bmesh.new()
bm.from_mesh(holed.data)
bm.faces.ensure_lookup_table()
bmesh.ops.delete(bm, geom=[bm.faces[i] for i in top], context='FACES')
bm.to_mesh(holed.data)
bm.free()
keyed_hide(dome, ((1, False), (fr(T_DOME) - 1, False), (fr(T_DOME), True)))
keyed_hide(holed, ((1, True), (fr(T_DOME) - 1, True), (fr(T_DOME), False)))
ribs = bpy.data.objects.get('ex_dome_ribs')
if ribs:
    rh = ribs.copy()
    rh.data = holed.data
    rh.name = 'ex_dome_ribs_holed'
    c.objects.link(rh)
    keyed_hide(ribs, ((1, False), (fr(T_DOME) - 1, False), (fr(T_DOME), True)))
    keyed_hide(rh, ((1, True), (fr(T_DOME) - 1, True), (fr(T_DOME), False)))
glass = dome.data.materials[0]
rs = random.Random(SEED + 3)
crown = Vector((0, 0, ROOF_Z + DR * 0.55))
mw = dome.matrix_world.copy()
for n, i in enumerate(top):
    p = dome.data.polygons[i]
    vw = [mw @ dome.data.vertices[v].co for v in p.vertices]
    cen = sum(vw, Vector()) / len(vw)
    sm = bpy.data.meshes.new('shard_%03d' % n)
    sb = bmesh.new()
    sv = [sb.verts.new(v - cen) for v in vw]
    sb.faces.new(sv)
    bmesh.ops.solidify(sb, geom=sb.faces[:], thickness=0.04)
    sb.to_mesh(sm)
    sb.free()
    sm.materials.append(glass)
    so = bpy.data.objects.new('dome_shard_%03d' % n, sm)
    c.objects.link(so)
    keyed_hide(so, ((1, True), (fr(T_DOME) - 1, True), (fr(T_DOME), False)))
    v0 = (cen - crown).normalized() * rs.uniform(5, 11) + Vector((0, 0, rs.uniform(6, 12)))
    w0 = Vector((rs.uniform(-8, 8) for _ in range(3)))
    t_ = 0.0
    while t_ < 3.0:
        so.location = cen + v0 * t_ + Vector((0, 0, -4.9 * t_ * t_))
        so.rotation_euler = w0 * t_
        so.keyframe_insert('location', frame=fr(T_DOME + t_))
        so.keyframe_insert('rotation_euler', frame=fr(T_DOME + t_))
        t_ += 1.0 / 15
L = bpy.data.lights.new('dome_burst', 'POINT')
L.color = (0.9, 0.95, 1.0)
L.shadow_soft_size = 3.0
lo = bpy.data.objects.new('dome_burst', L)
c.objects.link(lo)
lo.location = crown + Vector((0, 0, -2.0))
for t, e in ((0.0, 0.0), (T_DOME - 0.05, 0.0), (T_DOME + 0.05, 3.0e5), (T_DOME + 0.8, 0.0)):
    L.energy = e
    L.keyframe_insert('energy', frame=fr(t))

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
    w = whale.matrix_world.translation
    tracks.setdefault('whale', []).append([0.0, 0.0, 0.0, 0.0])

jw_head = at_t(jean, 'Head', T_P60)
an_head = at_t(anon, 'Head', T_A61)
mid = (jw_head + an_head) / 2
SHOTS = [
    shots_raid.S('giga', 0.0, T_COL + 2.4, cam_at=(2.4, ANON_AT.y - 1.6, 1.6), cam_at1=(2.2, ANON_AT.y - 2.0, 1.7),
                 look_at=(0.3, WC.y, 3.2), lens=22, fstop=5.6,
                 slow=[(T_COL + 0.8, 0.35, 1.0)]),          # the shove; the wall goes over and burns
    shots_raid.S('jeanwhale', T_COL + 2.4, T_TEAR + 1.6,
                 cam_at=(JW_END[0] + 4.2, JW_END[1] - 0.05, 1.7), look_at=(JW_END[0], JW_END[1] - 0.4, 1.3),
                 lens=24, fstop=4.0, slow=[(T_TEAR + 0.3, 0.4, 0.5)]),   # the whale tears out of him
    shots_raid.S('anon', T_TEAR + 1.6, T_DOME - 1.4, cam_at=(1.5, -1.0, 0.6), cam_at1=(1.0, -1.6, 0.6),
                 look_at=(0.0, 1.0, 9.0), lens=14, fstop=8.0),     # under it, as it circles the hall
    shots_raid.S('anon', T_DOME - 1.4, T_DOME + 1.6, cam_at=(-4.0, -7.0, 1.4), look_at=(0.0, 0.0, ROOF_Z + 3.0),
                 lens=18, fstop=8.0, slow=[(T_DOME, 0.4, 0.4)]),  # out through the dome
    shots_raid.S('jeanwhale', T_DOME + 1.6, T_A61 - 0.6,
                 cam_at=(jw_head.x - 1.45, jw_head.y + 0.05, jw_head.z + 0.05),
                 look_at=(jw_head.x, jw_head.y, jw_head.z - 0.1), lens=40, fstop=2.8),   # "...Me?"
    shots_raid.S('anon', T_A61 - 0.6, T1, cam_at=(mid.x + 2.9, mid.y + 0.6, 1.1), look_at=(mid.x, mid.y, 0.78),
                 lens=20, fstop=2.8),   # 3/4 front, a paw held out: "Just you."
]
cine.EYES.update({'anon': 1.24, 'swordcat': 1.4, 'giga': 1.45, 'jeanwhale': 1.55})
cine.EYES.update({r.name: 1.65 for r in rigs})
cine.FRAME_SCALE = 1.0
sc.render.resolution_x, sc.render.resolution_y = 1920, 1080
shots = [dict(s, cam=dict(s['cam'], subject=s['subject'])) for s in SHOTS]
assert all(a['s1'] <= b['s0'] + 1e-6 for a, b in zip(shots, shots[1:])), 'shots out of order'
frames = shots_raid.film_frames(shots)
cues = [dict(id='p60', t=T_P60), dict(id='a61', t=T_A61)]
hits = dict(shove=T_SHOVE, collapse=T_COL, tear=T_TEAR, kneel=T_KNEEL, green=T_GREEN, dome=T_DOME, p60=T_P60,
            a61=T_A61)
json.dump(dict(fps=24, scene_fps=30, shots=shots, frames=frames, tracks=tracks, eyes=dict(cine.EYES), frame_scale=1.0,
               cues=cues, hits=hits), open(EDL, 'w'))
print('SW_D times', {k: round(v, 2) for k, v in dict(hits, end=T1).items()})
print('EDL', EDL, 'film frames', len(frames), '(%.1f s)' % (len(frames) / 24))
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
print('SAVED', OUT)
