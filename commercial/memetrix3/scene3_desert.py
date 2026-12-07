"""Sequence 7, The Duel and the Sunrise (SCRIPT.md 7, 3:00-3:18). Builds W/desert.blend and edl_desert.json.

    blender -b -P scene3_desert.py

The Crystal Desert at sunrise (desert3). Beats:
  * T_FALL..T_LAND: the smoke whale comes down out of the sky like a comet (a white volume streak) and crashes into
    the arena: a flash, a shock ring of sand, a pall of smoke.
  * T_SOLID: inside the smoke, THE WHALE himself (the whale rig, 5x: 8 m tall, pinstripes, top hat) builds up out of
    nothing (a reverse dissolve with a white edge) while the smoke thins.
  * T_ALAND: Anon drops in tucked and lands in a half-kneel (CMU 140_01) 15 m in front of him, the green candle in his
    left paw burned down to a stub; he stands.
  * h70 "One small cat." (the Whale looks down at him); a70 "Never alone."
  * T_CROWD: behind Anon, over the dune ridge: Michi, Giga, Swordcat, Wojak, the crew, the whole un-greyed crowd,
    walking up the back slope until they stand along the crest, more beyond them as far as the eye can see.
  * T_LAUGH: the Whale laughs (his emote clip) and dissolves into glittering green dust (a green-edged dissolve and a
    particle burst off his body blown away across the crystals); the crystals glow green; Anon runs up to Michi.
  * Wide: the crew on the ridge against the sunrise. w70 "Is it over?", g70 "No.", s70 "...Good.",
    m70 + a71 "Bought the dip." Cut to black.
"""
import json
import math
import os
import random
import sys

import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, '..', 'tools'))
sys.path.insert(0, os.path.join(HERE, 'fights'))
sys.path.insert(0, os.path.join(HERE, '..', 'memetrix'))
import atmos  # noqa: E402
import choreo  # noqa: E402
import cine  # noqa: E402
import desert3  # noqa: E402
import sellwall  # noqa: E402
import shots_raid  # noqa: E402

W = os.environ.get('W', os.path.expanduser('~/mx_work'))
OUT = os.path.join(W, 'desert.blend')
EDL = os.path.join(HERE, 'edl_desert.json')
VO = json.load(open(os.path.join(HERE, 'pack', 'vo', 'vo.json')))
FPS = 30
SEED = 7

WHALE_AT = Vector((0.0, 6.0, 0.0))
WHALE_S = 5.0
ANON_AT = Vector((0.0, -9.0, 0.0))
CREST = desert3.RIDGE_Y + 0.6                              # where the crowd stops: just over the crest

# the beats
T_FALL = 0.0
T_LAND = 1.6                                               # the comet hits
T_SOLID = T_LAND + 0.3                                     # the Whale builds up inside the smoke
T_ALAND = 3.3                                              # Anon lands
T_H70 = 5.0
T_A70 = T_H70 + VO['h70']['dur'] + 0.7
T_CROWD = T_A70 - 1.2                                      # the crowd starts up the back slope: they crest during the next shots
T_LAUGH = T_A70 + VO['a70']['dur'] + 2.4                    # after the long look
T_DUST = T_LAUGH + 1.6
T_GLOW = T_DUST + 0.6
T_RUN = T_DUST + 0.4
T_W70 = T_DUST + 3.4
T_G70 = T_W70 + VO['w70']['dur'] + 0.4
T_S70 = T_G70 + VO['g70']['dur'] + 0.5
T_M70 = T_S70 + VO['s70']['dur'] + 0.8
T1 = T_M70 + VO['m70']['dur'] + 1.4

choreo.MOVES['kneel'] = ('140_01', 84, 94, None, None)      # the half-kneel of a get-up: the landing
choreo.MOVES['stand_idle'] = ('56_07', 22, 72, None, None)  # the clip's steady middle (its ends swing the hips)


def fr(t):
    return int(round(t * FPS)) + 1


def face_to(a, b):
    return choreo.dir_yaw(Vector((b[0] - a[0], b[1] - a[1], 0)))


def idle_until(Fi, t, at, face, move='stand_idle', speed=0.7, blend=0.4):
    s = Fi.play(t, move, at=at, face=face, speed=speed, blend=blend)
    while s.t1 < T1 + 1.0:
        s = Fi.then(move, speed=speed)
    return s


def keyed_hide(o, pairs):
    for f, h in pairs:
        o.hide_render = h
        o.hide_viewport = h
        o.keyframe_insert('hide_render', frame=f)
        o.keyframe_insert('hide_viewport', frame=f)


def lift(rig, name):
    """Parent a rig to an empty that carries it up and down the dunes (choreo works on flat ground at z 0)."""
    e = bpy.data.objects.new(name + '_ground', None)
    c.objects.link(e)
    rig.parent = e
    return e


# ------------------------------------------------------------------------------------------------------ cast
bpy.ops.wm.open_mainfile(filepath=os.path.join(W, 'chars.blend'))
sc = bpy.context.scene
FRONT = ('michi', 'giga', 'swordcat', 'wojak')
CREW = ('slerf', 'toshi', 'moodeng')                       # (mensa's rig folds over in the walk/idle clips)
CROWD = ('pepe', 'popcat', 'pnut', 'chillguy', 'bonk', 'floki', 'pudgy', 'apu', 'goat', 'thisisfine', 'walter',
         'pippin', 'mitch', 'troll', 'lmao', 'dope')     # (cate: stray verts stretch 24 m when posed)
names = ['zcat_rig', 'whale_rig'] + [n + '_rig' for n in FRONT + CREW + CROWD]
keep = [bpy.data.objects[n] for n in names]
for ob in list(sc.objects):
    if ob not in keep and ob.parent not in keep:
        bpy.data.objects.remove(ob)
for a in keep:
    if a.name != 'whale_rig':
        a.animation_data_clear()
anon, whale = keep[0], keep[1]

f_end = fr(T1) + 30
sc.frame_start, sc.frame_end = 1, f_end
sc.render.fps = FPS
info = desert3.build_crystal_desert(seed=31, glow_at=(fr(T_GLOW), fr(T_GLOW + 2.2)))
c = info['coll']
ground = info['ground']
for a in keep:                                             # the cast into the set's collection
    for o in [a] + list(a.children):
        for u in list(o.users_collection):
            u.objects.unlink(o)
        c.objects.link(o)


def gz(x, y):
    return desert3.ground_z(ground, x, y)


rng = random.Random(SEED)

# ------------------------------------------------------------------------------------------------- the Whale
whale.location = WHALE_AT
whale.scale = (WHALE_S,) * 3
whale.rotation_euler = (0, 0, 0)                           # he faces -y: Anon
ad = whale.animation_data or whale.animation_data_create()
ad.action = None
tr = ad.nla_tracks.new()
tr.name = 'whale'


def strip(act, t0, t1=None, blend=0.3, scale=1.0):
    a = bpy.data.actions['whale:' + act]
    s = tr.strips.new(act + '_%d' % len(tr.strips), fr(t0), a)
    s.scale = scale
    if t1 is not None:
        n = a.frame_range[1] - a.frame_range[0]
        s.repeat = max(1.0, (fr(t1) - fr(t0)) / (n * scale))
    s.blend_in = s.blend_out = blend * FPS
    s.extrapolation = 'HOLD_FORWARD'
    return s


strip('idle', 0.0, T_LAUGH, blend=0.0)
strip('emote', T_LAUGH, None, blend=0.4, scale=1.1)          # the laugh
whale_mesh = next(o for o in whale.children if o.type == 'MESH')
for m in {s.material for s in whale_mesh.material_slots if s.material}:
    desert3.dissolve(m, T_SOLID, 1.6, (0.9, 0.95, 1.0, 1.0), strength=20.0, scale=2.0, reverse=True)
    desert3.dissolve(m, T_DUST, 2.0, (0.2, 1.0, 0.4, 1.0), strength=30.0, scale=2.5)
keyed_hide(whale_mesh, ((1, False), (fr(T_DUST + 2.2), True)))

# ---------------------------------------------------------------------------------------- the comet and smoke
smoke_m = bpy.data.materials.new('whale_smoke')
smoke_m.use_nodes = True
nt = smoke_m.node_tree
nt.nodes.remove(nt.nodes['Principled BSDF'])
vol = nt.nodes.new('ShaderNodeVolumePrincipled')
vol.inputs['Color'].default_value = (0.92, 0.94, 1.0, 1.0)
nz = nt.nodes.new('ShaderNodeTexNoise')
nz.inputs['Scale'].default_value = 1.2
nz.inputs['Detail'].default_value = 6.0
tc = nt.nodes.new('ShaderNodeTexCoord')
nt.links.new(tc.outputs['Object'], nz.inputs['Vector'])
ramp = nt.nodes.new('ShaderNodeMapRange')
ramp.inputs['From Min'].default_value = 0.42
ramp.inputs['From Max'].default_value = 0.7
nt.links.new(nz.outputs['Fac'], ramp.inputs['Value'])
dk = nt.nodes.new('ShaderNodeValue')
dk.name = 'density'
mul = nt.nodes.new('ShaderNodeMath')
mul.operation = 'MULTIPLY'
nt.links.new(ramp.outputs['Result'], mul.inputs[0])
nt.links.new(dk.outputs[0], mul.inputs[1])
nt.links.new(mul.outputs[0], vol.inputs['Density'])
vol.inputs['Emission Color'].default_value = (0.95, 0.97, 1.0, 1.0)     # it glows a little: a bright streak, not a
em_k = nt.nodes.new('ShaderNodeMath')                                    # grey one (its shadowed side faces camera)
em_k.operation = 'MULTIPLY'
em_k.inputs[1].default_value = 1.6
nt.links.new(mul.outputs[0], em_k.inputs[0])
nt.links.new(em_k.outputs[0], vol.inputs['Emission Strength'])
nt.links.new(vol.outputs[0], nt.nodes['Material Output'].inputs['Volume'])
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=1.0)
comet = bpy.context.object
comet.name = 'whale_comet'
for u in list(comet.users_collection):
    u.objects.unlink(comet)
c.objects.link(comet)
comet.data.materials.append(smoke_m)
p_sky = WHALE_AT + Vector((-35.0, 70.0, 120.0))
d = (WHALE_AT - p_sky).normalized()
comet.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
for t in [T_FALL + k * 0.1 for k in range(int((T_LAND - T_FALL) / 0.1) + 1)] + [T_LAND]:
    u = (t - T_FALL) / (T_LAND - T_FALL)
    comet.location = p_sky.lerp(WHALE_AT + Vector((0, 0, 3.0)), u ** 1.6)
    comet.scale = (3.0, 3.0, 14.0)                         # a streak along its path
    comet.keyframe_insert('location', frame=fr(t))
    comet.keyframe_insert('scale', frame=fr(t))
for t, sx, sz in ((T_LAND + 0.1, 7.0, 9.0), (T_LAND + 1.2, 11.0, 10.0), (T_LAND + 3.5, 15.0, 12.0)):   # the pall
    comet.location = WHALE_AT + Vector((0, 0, sz * 0.45))
    comet.scale = (sx, sx, sz)
    comet.keyframe_insert('location', frame=fr(t))
    comet.keyframe_insert('scale', frame=fr(t))
for t, v in ((T_FALL, 0.6), (T_LAND, 0.9), (T_LAND + 0.6, 0.6), (T_SOLID + 1.4, 0.12), (T_LAND + 3.5, 0.0)):
    dk.outputs[0].default_value = v
    dk.outputs[0].keyframe_insert('default_value', frame=fr(t))
keyed_hide(comet, ((1, False), (fr(T_LAND + 3.6), True)))
# the impact: a flash, a ring of sand thrown out, a pit of churned sand
L = bpy.data.lights.new('impact_flash', 'POINT')
L.color, L.shadow_soft_size = (1.0, 0.95, 0.9), 2.0
lo = bpy.data.objects.new('impact_flash', L)
c.objects.link(lo)
lo.location = WHALE_AT + Vector((0, 0, 2.0))
for t, e in ((0.0, 0.0), (T_LAND - 0.03, 0.0), (T_LAND + 0.03, 4.0e5), (T_LAND + 0.7, 0.0)):
    L.energy = e
    L.keyframe_insert('energy', frame=fr(t))
sand_m = desert3.sand_mat()
grains = []
for k in range(220):
    a = rng.uniform(0, 6.28)
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=rng.uniform(0.05, 0.22))
    g = bpy.context.object
    for u in list(g.users_collection):
        u.objects.unlink(g)
    c.objects.link(g)
    g.data.materials.append(sand_m)
    v0 = Vector((math.cos(a), math.sin(a), 0)) * rng.uniform(6, 16) + Vector((0, 0, rng.uniform(4, 11)))
    p0 = WHALE_AT + Vector((math.cos(a), math.sin(a), 0)) * rng.uniform(2.0, 4.0) + Vector((0, 0, 0.3))
    t_ = 0.0
    while True:
        p = p0 + v0 * t_ + Vector((0, 0, -4.9 * t_ * t_))
        if p.z < 0.0 and t_ > 0:
            p.z = 0.0
        g.location = p
        g.keyframe_insert('location', frame=fr(T_LAND + t_))
        if p.z <= 0.0 and t_ > 0:
            break
        t_ += 1.0 / 15
    keyed_hide(g, ((1, True), (fr(T_LAND), False), (fr(T_LAND + t_ + 0.4), True)))
    grains.append(g)
ring = atmos._volume_box('shock_ring', tuple(WHALE_AT + Vector((0, 0, 1.0))), (2.0, 2.0, 2.0), c)
ring.data.materials.clear()
ring_m = smoke_m.copy()
ring_m.node_tree.animation_data_clear()
rk = ring_m.node_tree.nodes['density']
for t, v in ((0.0, 0.0), (T_LAND, 0.0), (T_LAND + 0.1, 0.8), (T_LAND + 1.6, 0.0)):
    rk.outputs[0].default_value = v
    rk.outputs[0].keyframe_insert('default_value', frame=fr(t))
next(n for n in ring_m.node_tree.nodes if n.type == 'PRINCIPLED_VOLUME').inputs['Color'].default_value = (0.85, 0.62, 0.48, 1.0)
ring.data.materials.append(ring_m)
for t, s, h in ((T_LAND, 1.0, 0.4), (T_LAND + 0.4, 12.0, 1.2), (T_LAND + 1.6, 24.0, 2.0)):
    ring.scale = (s, s, h)
    ring.keyframe_insert('scale', frame=fr(t))

# ---------------------------------------------------------------------------------------------------- Anon
A = choreo.Fighter(anon, 'anon')
a_e = lift(anon, 'anon')
FACE_WHALE = face_to(ANON_AT, WHALE_AT)
A.play(0.0, 'kneel', at=(ANON_AT.x, ANON_AT.y), face=FACE_WHALE, speed=0.05)   # tucked as he drops
A.play(T_ALAND + 1.1, 'stand_idle', at=(ANON_AT.x, ANON_AT.y), face=FACE_WHALE, speed=0.8, blend=0.9)
t_run_end = None
s = A.play(T_ALAND + 2.1, 'stand_idle', at=(ANON_AT.x, ANON_AT.y), face=FACE_WHALE, speed=0.8, blend=0.4)
while s.t1 < T_RUN:
    s = A.then('stand_idle', speed=0.8)
MICHI_AT = Vector((-0.7, CREST, 0))
ANON_END = Vector((0.15, CREST + 0.05, 0))
t_run_end = sellwall.run_to(A, T_RUN, (ANON_AT.x, ANON_AT.y), ANON_END, move='run', settle='stand_idle',
                           face_end=FACE_WHALE)
idle_until(A, t_run_end + 0.1, (ANON_END.x, ANON_END.y), face_to(ANON_END, WHALE_AT), speed=0.8)
anon.animation_data_create()
anon.animation_data.action = A.bake(0.0, T1 + 1.0)
# the drop: straight down, accelerating, onto the mark
for k in range(0, 31):
    t = T_ALAND - 1.0 + k / 30.0
    a_e.location = (0.0, 0.0, 4.9 * (T_ALAND - t) ** 2 * 3.0)
    a_e.keyframe_insert('location', frame=fr(t))
keyed_hide(anon, ((1, True), (fr(T_ALAND - 1.0), False)))
for ch in anon.children:
    keyed_hide(ch, ((1, True), (fr(T_ALAND - 1.0), False)))
# the green candle, burned down to a stub, in his left paw
import mxsets  # noqa: E402
cand = mxsets.candle('green_candle', 'green', c, size=1.6, glow=4.0)
cand.parent, cand.parent_type, cand.parent_bone = anon, 'BONE', choreo.PRE + 'LeftForeArm'
cand.location = (0, 0, 0)
cand.scale = (1.0, 1.0, 0.35)                                 # its last centimetre
gl = bpy.data.lights.new('candle_glow', 'POINT')
gl.color, gl.energy, gl.shadow_soft_size = (0.2, 1.0, 0.35), 60.0, 0.2
glo = bpy.data.objects.new('candle_glow', gl)
c.objects.link(glo)
glo.parent = cand
for t, e in ((0.0, 60.0), (T_DUST, 60.0), (T_DUST + 1.5, 0.0)):   # it goes out as the Whale goes
    gl.energy = e
    gl.keyframe_insert('energy', frame=fr(t))

# ------------------------------------------------------------------------------------------------ the crowd
fighters = {}
spots = {}
xs_front = {'michi': -0.75, 'giga': 1.3, 'swordcat': -2.2, 'wojak': 2.7}
xs_crew = {'slerf': -3.8, 'toshi': -5.3, 'moodeng': 0.55}
pool = list(CROWD)
rng.shuffle(pool)
xs = dict(xs_front, **xs_crew)
for k, n in enumerate(pool):                                   # the rest along the crest, both sides
    side = -1 if k % 2 else 1
    xs[n] = side * (6.6 + 1.35 * (k // 2)) + rng.uniform(-0.3, 0.3)
for n, x in xs.items():
    rig = bpy.data.objects[n + '_rig']
    y_end = CREST + (0.0 if abs(x) < 6 else rng.uniform(-0.6, 0.3))
    goal = Vector((x, y_end, 0))
    start = Vector((x + rng.uniform(-0.4, 0.4), y_end - 7.5, 0))
    F = choreo.Fighter(rig, n)
    e = lift(rig, n)
    t0 = T_CROWD + (0.0 if n in xs_front else 0.3) + abs(x) * 0.05 + rng.uniform(0, 0.4)
    F.play(0.0, 'stand_idle', at=(start.x, start.y), face=face_to(start, goal), speed=0.7)
    t_end = sellwall.run_to(F, t0, (start.x, start.y), goal, move='walk', settle='stand_idle',
                            face_end=face_to(goal, WHALE_AT))
    idle_until(F, t_end + 0.1, (goal.x, goal.y), face_to(goal, WHALE_AT), speed=0.6 + 0.2 * rng.random())
    rig.animation_data_create()
    rig.animation_data.action = F.bake(0.0, T1 + 1.0)
    fighters[n] = F
    spots[n] = goal
print('DESERT crowd', len(fighters))
# the dunes under everyone's feet: each rig's carrier follows the ground under its hips
for n, F in list(fighters.items()) + [('anon', A)]:
    e = bpy.data.objects[n + '_ground']
    last = None
    for f in range(1, fr(T1 + 1.0) + 1, 3):
        p = F.where((f - 1) / FPS)[1]
        z = gz(p.x, p.y)
        if n == 'anon' and f <= fr(T_ALAND):
            continue
        if last is None or abs(z - last) > 0.002 or f % 30 == 1:
            e.location.z = z if n != 'anon' else z
            e.keyframe_insert('location', index=2, frame=f)
            last = z
# as far as the eye can see: copies of the crowd further along the crest and on the dunes behind it
rigs_src = [bpy.data.objects[n + '_rig'] for n in list(xs_crew) + pool]
far = []
for k in range(70):
    src = rigs_src[k % len(rigs_src)]
    r = src.copy()
    r.data = src.data
    c.objects.link(r)
    r.animation_data_clear()
    for ch in src.children:
        m = ch.copy()
        c.objects.link(m)
        m.parent = r
        for md in m.modifiers:
            if md.type == 'ARMATURE':
                md.object = r
    side = -1 if k % 2 else 1
    if k < 40:
        x = side * (19.0 + 1.4 * (k // 2)) + rng.uniform(-0.4, 0.4)
        y = CREST + rng.uniform(-1.5, 0.5)
    else:
        x = rng.uniform(-30, 30)
        y = CREST - rng.uniform(4.0, 9.0)
    src_act = src.animation_data.action
    stand = bpy.data.actions.new('far_%02d' % k)               # stand where the source stood (its last pose)
    r.animation_data_create()
    tr_ = r.animation_data.nla_tracks.new()
    st = tr_.strips.new('stand', fr(T1 - 3.0), src_act)
    st.action_frame_start, st.action_frame_end = fr(T1 - 3.0), fr(T1 + 1.0)
    st.extrapolation = 'HOLD'
    bpy.data.actions.remove(stand)
    sp = spots[src.name[:-4]]
    r.parent = None
    r.location = (x - sp.x, y - sp.y, gz(x, y))
    r.rotation_euler.z = 0.0
    far.append(r)

# ------------------------------------------------------------------------------- the dust: he blows away
dust_m = bpy.data.materials.new('green_dust')
dust_m.use_nodes = True
db = dust_m.node_tree.nodes['Principled BSDF']
db.inputs['Base Color'].default_value = (0.2, 1.0, 0.4, 1)
db.inputs['Emission Color'].default_value = (0.2, 1.0, 0.4, 1)
db.inputs['Emission Strength'].default_value = 12.0
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=1.0)
mote = bpy.context.object
mote.name = 'dust_mote'
for u in list(mote.users_collection):
    u.objects.unlink(mote)
c.objects.link(mote)
mote.data.materials.append(dust_m)
mote.hide_render = True
mote.location = (0, 0, -50)
ps_mod = whale_mesh.modifiers.new('green_dust', 'PARTICLE_SYSTEM')
ps = ps_mod.particle_system.settings
ps.count = 9000
ps.frame_start, ps.frame_end = fr(T_DUST), fr(T_DUST + 2.0)
ps.lifetime, ps.lifetime_random = 3.5 * FPS, 0.4
ps.emit_from = 'FACE'
ps.normal_factor = 0.4
ps.factor_random = 0.6
ps.effector_weights.gravity = -0.03
ps.render_type = 'OBJECT'
ps.instance_object = mote
ps.particle_size = 0.035 / WHALE_S
ps.size_random = 0.6
bpy.ops.object.effector_add(type='WIND', location=tuple(WHALE_AT + Vector((-12, 0, 4))))
wind = bpy.context.object
for u in list(wind.users_collection):
    u.objects.unlink(wind)
c.objects.link(wind)
wind.rotation_euler = (0, math.radians(80), 0)                 # blowing along +x, a little up
wind.field.strength = 3.0
wind.field.noise = 2.0
bpy.ops.object.effector_add(type='TURBULENCE', location=tuple(WHALE_AT))
turb = bpy.context.object
for u in list(turb.users_collection):
    u.objects.unlink(turb)
c.objects.link(turb)
turb.field.strength, turb.field.size = 4.0, 3.0
sc.frame_set(1)

# --------------------------------------------------------------------------------------------------- render
cam = bpy.data.objects.new('film_cam', bpy.data.cameras.new('film_cam'))
sc.collection.objects.link(cam)
cam.data.clip_start, cam.data.clip_end = 0.05, 2000.0
sc.camera = cam
sc.render.engine = 'CYCLES'
sc.cycles.device = 'CPU'
sc.render.use_motion_blur = True
sc.render.motion_blur_shutter = 0.5
tracks = {}
named = [(anon, 'anon')] + [(bpy.data.objects[n + '_rig'], n) for n in fighters]
for f in range(1, f_end + 1):
    sc.frame_set(f)
    for rig, nm in named:
        h = rig.matrix_world @ rig.pose.bones[choreo.PRE + 'Hips'].head
        tracks.setdefault(nm, []).append([h.x, h.y, h.z, 0.0])
    tracks.setdefault('whale', []).append([WHALE_AT.x, WHALE_AT.y, 0.0, 0.0])


def at_t(rig, bone, t):
    sc.frame_set(fr(t))
    return rig.matrix_world @ rig.pose.bones[choreo.PRE + bone].head


wh_head = at_t(whale, 'Head', T_H70 + 1.0)
an_head = at_t(anon, 'Head', T_A70 + 0.5)
mi_head = at_t(bpy.data.objects['michi_rig'], 'Head', T_M70)
print('DESERT whale head', tuple(round(v, 2) for v in wh_head), 'anon head', tuple(round(v, 2) for v in an_head))
R = Vector((0, CREST, gz(0, CREST)))
SHOTS = [
    shots_raid.S('whale', 0.0, T_ALAND - 0.6, cam_at=(9.0, -5.0, 1.4), cam_at1=(8.6, -4.6, 1.5),
                 look_at=(-2.0, 10.0, 9.0), lens=16, fstop=8.0, slow=[(T_LAND, 0.5, 0.4)]),   # the comet comes down
    shots_raid.S('anon', T_ALAND - 0.6, T_H70 - 0.2, cam_at=(1.8, ANON_AT.y + 3.0, 0.35),
                 look_at=(ANON_AT.x, ANON_AT.y, 0.75), lens=22, fstop=4.0,
                 slow=[(T_ALAND, 0.5, 0.25)]),                              # he lands, the Whale behind him
    shots_raid.S('anon', T_H70 - 0.2, T_A70 - 0.2, cam_at=(1.3, ANON_AT.y - 1.9, 0.7),
                 look_at=(wh_head.x, wh_head.y, wh_head.z - 2.0), lens=20, fstop=5.6),   # "One small cat."
    shots_raid.S('anon', T_A70 - 0.2, T_A70 + VO['a70']['dur'] + 0.5,
                 cam_at=(an_head.x + 0.4, an_head.y + 1.6, an_head.z + 0.15),
                 look_at=(an_head.x, an_head.y, an_head.z + 0.22), lens=35, fstop=2.8),    # "Never alone."
    shots_raid.S('anon', T_A70 + VO['a70']['dur'] + 0.5, T_LAUGH - 0.3, cam_at=(2.6, ANON_AT.y + 5.5, 1.4),
                 cam_at1=(2.4, ANON_AT.y + 5.0, 1.5), look_at=(0.0, CREST, R.z + 1.2), lens=24, fstop=5.6),  # the crowd
    shots_raid.S('whale', T_LAUGH - 0.3, T_DUST + 2.6, cam_at=(6.0, ANON_AT.y + 1.0, 2.0),
                 look_at=(0.0, WHALE_AT.y, 6.0), lens=20, fstop=8.0),        # he laughs; he blows away
    shots_raid.S('michi', T_DUST + 2.6, T1, cam_at=(2.0, -5.0, 0.8), cam_at1=(1.6, -6.4, 0.9),
                 look_at=(0.5, CREST, R.z + 2.3), lens=26, fstop=8.0),       # the ridge against the sunrise
]
cine.EYES.update({'anon': 1.24, 'whale': 7.0})
cine.FRAME_SCALE = 1.0
sc.render.resolution_x, sc.render.resolution_y = 1920, 1080
shots = [dict(s, cam=dict(s['cam'], subject=s['subject'])) for s in SHOTS]
assert all(a['s1'] <= b['s0'] + 1e-6 for a, b in zip(shots, shots[1:])), 'shots out of order'
frames = shots_raid.film_frames(shots)
cues = [dict(id='h70', t=T_H70), dict(id='a70', t=T_A70), dict(id='w70', t=T_W70), dict(id='g70', t=T_G70),
        dict(id='s70', t=T_S70), dict(id='m70', t=T_M70), dict(id='a71', t=T_M70 + 0.03)]
hits = dict(land=T_LAND, aland=T_ALAND, solid=T_SOLID, crowd=T_CROWD, laugh=T_LAUGH, dust=T_DUST, glow=T_GLOW,
            run=T_RUN)
json.dump(dict(fps=24, scene_fps=30, shots=shots, frames=frames, tracks=tracks, eyes=dict(cine.EYES), frame_scale=1.0,
               cues=cues, hits=hits), open(EDL, 'w'))
print('DESERT times', {k: round(v, 2) for k, v in dict(hits, h70=T_H70, a70=T_A70, w70=T_W70, m70=T_M70,
                                                        end=T1).items()})
print('EDL', EDL, 'film frames', len(frames), '(%.1f s)' % (len(frames) / 24))
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
print('SAVED', OUT)
