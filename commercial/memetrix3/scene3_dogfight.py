"""THE MEMETRIX III, sequence 5: The Dogfight (SCRIPT.md 5, film 2:04-2:24). Builds W/dogfight.blend and
edl_dogfight.json.

    blender -b -P scene3_dogfight.py

The Sky Docks at golden hour (docks3.build_sky_docks). The crew is aboard the airship. Toshi holds her key up and
turns it in the air; the pink station ring ahead lights up and the engines fire. The ship powers out through the
lit ring and down the lane between the floating islands while a swarm of triangle birds pours after it. Mensa
swings the deck gun and fires green laser tracers; birds burst into red shards. Birds strafe the deck: Swordcat
and Giga hang on to the rails and duck. Slerf at the wheel: "...Barrel... roll..." (s50) and the whole ship rolls
360 degrees, the camera rolling with it. They clear the last island: ahead, THE EXCHANGE glows red over the clouds.

Every shot has its own keyed camera (render3.py uses a shot's 'object' camera): several ride on the ship or on the
gun turret, which cine.place cannot do.
"""
import json
import math
import os
import random
import sys

import bpy
from mathutils import Matrix, Quaternion, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, '..', 'tools'))
import bots  # noqa: E402
import choreo  # noqa: E402
import shots_raid  # noqa: E402
import sets3  # noqa: E402

W = os.environ.get('W', os.path.expanduser('~/mx_work'))
OUT = os.path.join(W, 'dogfight.blend')
EDL = os.path.join(HERE, 'edl_dogfight.json')
VO = json.load(open(os.path.join(HERE, 'pack', 'vo', 'vo.json')))
FPS = 30
N_BIRDS = int(os.environ.get('N_BIRDS', 140))
SEED = 5

T_KEY = 0.35                                              # Toshi raises the key
T_TURN = 1.15                                             # ...and turns it in the air
T_RING = 1.75                                             # the pink ring lights up
T_ENG = 2.5                                               # the engines fire
T_GO = 2.9                                                # the ship casts off
T_SWARM = 4.3                                             # the birds pour out of the sky behind
T_FIRE = 7.5                                              # Mensa opens up
T_STRAFE = 10.0                                           # birds strafe the deck
T_FIRE_END = 12.6
T_S50 = 13.1                                              # "...Barrel... roll..."
T_ROLL = T_S50 + VO['s50']['dur'] + 0.1
D_ROLL = 2.5
T_CLEAR = T_ROLL + D_ROLL                                 # the last island; the Exchange ahead
T1 = T_CLEAR + 2.9
NF = int(T1 * FPS) + 31                                   # scene frames keyed (a little past the cut)
VMAX = 36.0                                               # cruising speed, m/s
RING_Y = 60.0                                             # the pink ring straddles the lane here


def fr(t):
    return int(round(t * FPS)) + 1


def tt(f):
    return (f - 1) / FPS


def ease(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def keys(ob, path, index, frames, vals, interp=1):
    """Fast keyframes: one fcurve, all points at once (linear)."""
    ad = ob.animation_data or ob.animation_data_create()
    if ad.action is None:
        ad.action = bpy.data.actions.new(ob.name + '_anim')
    fc = ad.action.fcurves.find(path, index=index) or ad.action.fcurves.new(path, index=index)
    n0 = len(fc.keyframe_points)
    fc.keyframe_points.add(len(frames))
    co = [0.0] * (2 * len(frames))
    co[0::2] = [float(f) for f in frames]
    co[1::2] = [float(v) for v in vals]
    pts = fc.keyframe_points
    for k in range(len(frames)):
        pts[n0 + k].co = (co[2 * k], co[2 * k + 1])
        pts[n0 + k].interpolation = 'LINEAR' if interp == 1 else 'CONSTANT'
    fc.update()


def key_matrix_track(ob, frames, mats):
    """Key location + quaternion rotation of an object from a list of (local) matrices."""
    ob.rotation_mode = 'QUATERNION'
    locs = [m.to_translation() for m in mats]
    qs = []
    prev = None
    for m in mats:
        q = m.to_quaternion()
        if prev is not None and prev.dot(q) < 0:
            q.negate()
        qs.append(q)
        prev = q
    for i in range(3):
        keys(ob, 'location', i, frames, [p[i] for p in locs])
    for i in range(4):
        keys(ob, 'rotation_quaternion', i, frames, [q[i] for q in qs])


def keyed_hide(o, pairs):
    for f, h in pairs:
        o.hide_render = h
        o.keyframe_insert('hide_render', frame=f)


def look(pos, target, roll=0.0):
    q = (Vector(target) - Vector(pos)).to_track_quat('-Z', 'Y')
    if roll:
        q = q @ Quaternion((0, 0, 1), roll)
    return Matrix.Translation(pos) @ q.to_matrix().to_4x4()


# ------------------------------------------------------------------------------------------------- the cast
bpy.ops.wm.open_mainfile(filepath=os.path.join(W, 'chars.blend'))
sc = bpy.context.scene
names = ('toshi_rig', 'mensa_rig', 'slerf_rig', 'swordcat_rig', 'giga_rig')
keep = [bpy.data.objects[n] for n in names]
for ob in list(sc.objects):
    if ob not in keep and ob.parent not in keep:
        bpy.data.objects.remove(ob)
for a in keep:
    a.animation_data_clear()
toshi, mensa, slerf, swordcat, giga = keep
for rig in keep:                                          # no weapons on deck: hands are on the rails, gun, wheel
    for o in list(rig.children):
        if o.name.startswith('prop_') and 'collar' not in o.name:
            bpy.data.objects.remove(o)

import docks3  # noqa: E402
import street3  # noqa: E402

world = docks3.build_sky_docks(seed=21, course=750.0, f0=1, f1=NF)
c = world['c']
ship = docks3.build_airship('airship', c)
root = ship['root']
moored = docks3.build_airship('mooredship', c)              # a second airship stays at the docks
moored['root'].location = (17.0, 6.0, -1.2)
moored['root'].rotation_euler.z = 0.22
for ex in moored['exhaust']:
    ex.hide_render = True
EXCHANGE = Vector((0.0, 2300.0, 40.0))
street3.exchange(c, at=EXCHANGE)
for nm, k in (('exchange_red', 4.0), ('exchange_windows', 3.0)):    # red enough to read through 2 km of haze
    b = bpy.data.materials[nm].node_tree.nodes['Principled BSDF']
    b.inputs['Emission Strength'].default_value *= k
bpy.context.view_layer.update()

# ------------------------------------------------------------------------------------------- the flight path
def path_xy_z(y):
    x = 5.0 * math.sin((y - RING_Y) / 80.0) * ease((y - 10.0) / 50.0)
    z = 6.0 * ease(y / 150.0)
    return x, z


ys = []
y = 0.0
for f in range(1, NF + 1):
    t = tt(f)
    if t > T_GO:
        v = VMAX * (1.0 - math.exp(-(t - T_GO) / 2.2))
        y += v / FPS
    ys.append(y)


def ship_frame(f, with_roll=True):
    """World matrix of the ship at scene frame f (roll included or not)."""
    i = max(0, min(NF - 1, f - 1))
    y = ys[i]
    x, z = path_xy_z(y)
    y2 = ys[min(NF - 1, i + 1)] + 0.05
    x2, z2 = path_xy_z(y2)
    yaw = -math.atan2(x2 - x, y2 - y)
    t = tt(f)
    u = ease((t - T_ROLL) / D_ROLL)
    roll = -2 * math.pi * u if with_roll else 0.0
    # a barrel roll is a corkscrew: the ship swings out and up around the line of flight
    x += 4.0 * math.sin(2 * math.pi * u)
    z += 2.0 * (1 - math.cos(2 * math.pi * u))
    q = Quaternion((0, 0, 1), yaw) @ Quaternion((0, 1, 0), roll)
    return Matrix.Translation((x, y, z)) @ q.to_matrix().to_4x4()


RING = world['rings'][0][0]
rx, rz = path_xy_z(RING_Y)
RING.location = (rx, RING_Y, rz + 4.2)                     # centred on the hull-to-envelope middle as it passes

# --------------------------------------------------------------------------------------- crew on the deck
deck = ship['deck']
bpy.context.view_layer.update()


def deck_z(x, y):
    dg = bpy.context.evaluated_depsgraph_get()
    hit, loc, _, _ = deck.evaluated_get(dg).ray_cast(Vector((x, y, 5.0)), Vector((0, 0, -1)))
    return loc.z if hit else 0.1


def hull_edge(y):
    u = (y + docks3.L / 2) / docks3.L
    w = docks3.BEAM / 2 * (0.78 + 0.22 * math.sin(math.pi * u)) if u <= 0.5 else \
        docks3.BEAM / 2 * max(0.02, 1 - ((u - 0.5) / 0.5) ** 2.2)
    sheer = 0.35 * ((u - 0.45) * 2) ** 2
    return w * 0.97, sheer + 1.0                               # rail x, cap rail z


GUN = docks3.GUN_AT
WHEEL = docks3.WHEEL_AT
TOSHI_AT = Vector((-1.6, 1.0))
SLERF_AT = Vector((0.0, WHEEL.y - 0.5))
SWORD_AT = Vector((-1.95, -3.2))
GIGA_AT = Vector((1.95, 0.3))
MENSA_AT = Vector((0.0, -1.55))                             # gun-local: behind the turret, turning with it
FACE_FWD = choreo.dir_yaw(Vector((0, 1, 0)))
FACE_RING = choreo.dir_yaw(Vector((rx - TOSHI_AT.x, RING_Y - TOSHI_AT.y, 0)))


def idle(F, at, face, t0=0.0, upto=T1 + 0.5, speed=1.0):
    s = F.play(t0, 'stand_idle', at=at, face=face, speed=speed)
    while s.t1 < upto:
        s = F.play(s.t1 - 0.15, 'stand_idle', at=at, face=face, speed=speed)
    return s


crew = {}
for rig, nm, at, face in ((toshi, 'toshi', TOSHI_AT, FACE_RING),
                          (slerf, 'slerf', SLERF_AT, FACE_FWD), (swordcat, 'swordcat', SWORD_AT,
                                                                 choreo.dir_yaw(Vector((-1, 0, 0)))),
                          (giga, 'giga', GIGA_AT, choreo.dir_yaw(Vector((1, 0, 0))))):
    F = choreo.Fighter(rig, nm)
    if nm in ('swordcat', 'giga'):                           # hang on; duck as the birds come over the deck
        t_duck = T_STRAFE - 0.15 + (0.25 if nm == 'giga' else 0.0)
        s = F.play(0.0, 'stand_idle', at=at, face=face)
        while s.t1 < t_duck:
            s = F.play(s.t1 - 0.15, 'stand_idle', at=at, face=face)
        s = F.play(t_duck, 'duck', at=at, face=face, speed=0.7)
        idle(F, at, face, t0=s.t1 - 0.2)
    else:
        idle(F, at, face, speed=0.8 if nm == 'slerf' else 1.0)
    rig.animation_data_create()
    rig.animation_data.action = F.bake(0.0, tt(NF))
    rig['actor'] = nm
    crew[nm] = F

gun = ship['gun']
for rig, at in ((toshi, TOSHI_AT), (slerf, SLERF_AT), (swordcat, SWORD_AT), (giga, GIGA_AT)):
    rig.parent = root
    rig.matrix_parent_inverse = Matrix.Identity(4)
    rig.location = (0, 0, deck_z(at.x, at.y))
# Mensa is four-legged (human mocap does not fit): the rig's own game 'ready' stance, looped through the NLA, on
# the turret's mount so it swings round with the gun
act = bpy.data.actions['mensa:ready']
mensa.animation_data_create()
mensa.animation_data.action = None
st = mensa.animation_data.nla_tracks.new().strips.new('mensa:ready', 1, act)
st.repeat = NF / (act.frame_range[1] - act.frame_range[0]) + 1
st.extrapolation = 'HOLD'
mensa.parent = gun
mensa.matrix_parent_inverse = Matrix.Identity(4)
mensa.rotation_mode = 'XYZ'
mensa.rotation_euler = (0, 0, math.pi)                       # the game rigs face -y
mensa.location = (MENSA_AT.x, MENSA_AT.y, deck_z(GUN.x, GUN.y + MENSA_AT.y) - gun.location.z)
mensa['actor'] = 'mensa'
bpy.context.view_layer.update()


def empty(name, parent, loc):
    e = bpy.data.objects.new(name, None)
    c.objects.link(e)
    e.parent = parent
    e.matrix_parent_inverse = Matrix.Identity(4)
    e.location = loc
    return e


def hand_ik(rig, side, target, pole_loc):
    """Hand on a rail/grip/wheel: an IK on the forearm (2 bones) to `target`, the elbow toward `pole_loc`
    (rig-local)."""
    pole = empty('%s_%s_pole' % (rig.name, side), rig, pole_loc)
    ik = rig.pose.bones[choreo.PRE + side + 'ForeArm'].constraints.new('IK')
    ik.target = target
    ik.pole_target = pole
    ik.pole_angle = -math.pi / 2
    ik.chain_count = 2
    return ik


# Slerf: hands on the wheel rim, low on both sides (they turn with the wheel)
wheel = ship['wheel']
for side, sx in (('Right', 1), ('Left', -1)):
    a = math.radians(62)
    tgt = empty('slerf_%s_rim' % side, wheel, (sx * 0.48 * math.sin(a), -0.04, 0.48 * math.cos(a) - 0.12))
    hand_ik(slerf, side, tgt, (sx * 0.75, SLERF_AT.y - 0.3, 0.5 - slerf.location.z))
# Swordcat (port, facing out: her right is aft->fore +y) and Giga (starboard, right is -y): hands on the cap rail
for rig, at, sx in ((swordcat, SWORD_AT, -1), (giga, GIGA_AT, 1)):
    for side in ('Right', 'Left'):
        dy = 0.28 * (1 if (side == 'Right') == (sx < 0) else -1)
        ex, ez = hull_edge(at.y + dy)
        tgt = empty('%s_%s_rail' % (rig.name, side), root, (sx * (ex - 0.04), at.y + dy, ez + 0.04))
        hand_ik(rig, side, tgt, (sx * 1.5, at.y + dy * 3.0, 0.5 - rig.location.z))

# ----------------------------------------------------------------------------------------------- Toshi's key
gold = sets3.mat('toshi_key', (1.0, 0.75, 0.3), rough=0.25, metal=1.0, emit=(1.0, 0.7, 0.3), strength=0.0)
kb = gold.node_tree.nodes['Principled BSDF']
for t, s in ((0.0, 0.0), (T_KEY, 0.0), (T_KEY + 0.5, 6.0), (T_TURN, 6.0), (T_TURN + 0.2, 30.0), (T_RING + 0.4, 12.0)):
    kb.inputs['Emission Strength'].default_value = s
    kb.inputs['Emission Strength'].keyframe_insert('default_value', frame=fr(t))
key = sets3.cyl('toshi_key_shaft', 0.008, 0.11, (0, 0, 0.0), gold, c, rot=(0, 0, 0), verts=12)
bow = sets3.cyl('toshi_key_bow', 0.028, 0.008, (0, 0, 0.07), gold, c, rot=(math.pi / 2, 0, 0), verts=24)
bit = sets3.box('toshi_key_bit', (0.03, 0.006, 0.022), (0.016, 0, -0.04), gold, c)
for o in (bow, bit):
    o.parent = key
sc.frame_set(fr(T_KEY))
th = toshi.pose.bones[choreo.PRE + 'RightHand']
key.parent = toshi
key.parent_type = 'BONE'
key.parent_bone = choreo.PRE + 'RightHand'
bpy.context.view_layer.update()
key.matrix_world = Matrix.Translation(toshi.matrix_world @ th.tail + Vector((0, 0, 0.1))) @ Matrix.Scale(2.6, 4)
key.rotation_mode = 'QUATERNION'
mb = key.matrix_basis.copy()
for t, a in ((0.0, 0.0), (T_TURN, 0.0), (T_TURN + 0.3, math.pi / 2)):   # the turn, a quarter, in the air
    key.matrix_basis = mb @ Matrix.Rotation(a, 4, 'Z')
    key.keyframe_insert('rotation_quaternion', frame=fr(t))
sc.frame_set(fr(T_KEY + 0.6))
head = toshi.matrix_world @ toshi.pose.bones[choreo.PRE + 'Head'].head
fwd = (Vector((rx, RING_Y, rz + 4.2)) - head).normalized()
kt = empty('toshi_key_target', root, head + fwd * 0.32 + Vector((0.12, 0, 0.42)))
ik2 = hand_ik(toshi, 'Right', kt, (0.8 + TOSHI_AT.x, TOSHI_AT.y - 0.4, 0.8))
for t, v in ((0.0, 0.0), (T_KEY, 0.0), (T_KEY + 0.45, 1.0), (T_ENG + 0.6, 1.0), (T_ENG + 1.3, 0.0)):
    ik2.influence = v
    ik2.keyframe_insert('influence', frame=fr(t))
kl = bpy.data.lights.new('toshi_key_glow', 'POINT')
kl.color = (1.0, 0.72, 0.35)
kl.shadow_soft_size = 0.02
for t, e in ((0.0, 0.0), (T_KEY, 0.0), (T_KEY + 0.5, 15.0), (T_TURN + 0.2, 60.0), (T_RING + 0.4, 20.0)):
    kl.energy = e
    kl.keyframe_insert('energy', frame=fr(t))
klo = bpy.data.objects.new('toshi_key_glow', kl)
c.objects.link(klo)
klo.parent = key

# ------------------------------------------------------------------------------------- the ring lights up
pink = (1.0, 0.22, 0.62)
seen = {}
for o in world['rings'][0][1]:
    for i, m in enumerate(o.data.materials):
        if not (m and m.use_nodes):
            continue
        if m.name not in seen:
            m2 = m.copy()
            b = next((n for n in m2.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
            if b is not None and ('Glow' in m.name or 'Holographic' in m.name or 'Glass' in m.name):
                if not b.inputs['Emission Color'].links:
                    b.inputs['Emission Color'].default_value = pink + (1.0,)
                peak = 4.0 if 'Glass' in m.name else 14.0
                for t, s in ((0.0, 0.03), (T_RING, 0.03), (T_RING + 0.12, peak * 2.0), (T_RING + 0.6, peak)):
                    b.inputs['Emission Strength'].default_value = s
                    b.inputs['Emission Strength'].keyframe_insert('default_value', frame=fr(t))
            seen[m.name] = m2
        o.data.materials[i] = seen[m.name]
rl = bpy.data.lights.new('ring_glow', 'POINT')
rl.color = pink
rl.shadow_soft_size = 8.0
for t, e in ((0.0, 0.0), (T_RING, 0.0), (T_RING + 0.12, 3e5), (T_RING + 0.6, 5e4)):
    rl.energy = e
    rl.keyframe_insert('energy', frame=fr(t))
rlo = bpy.data.objects.new('ring_glow', rl)
c.objects.link(rlo)
rlo.location = RING.location

# -------------------------------------------------------------------------------------- the ship flies
FR = list(range(1, NF + 1))
key_matrix_track(root, FR, [ship_frame(f) for f in FR])
docks3.engines(ship, fr(T_ENG), f0=1, f1=NF)
wl = WHEEL
wheel.rotation_mode = 'XYZ'
for t, a in ((0.0, 0.0), (T_ROLL - 0.7, 0.0), (T_ROLL - 0.1, -1.6), (T_CLEAR + 0.4, -1.6), (T_CLEAR + 1.4, 0.0)):
    wheel.rotation_euler.y = a                                # Slerf hauls the wheel over for the roll
    wheel.keyframe_insert('rotation_euler', index=1, frame=fr(t))

# ----------------------------------------------------------------------------------------- the swarm
rng = random.Random(SEED)
before = set(bpy.data.objects)
bpy.ops.import_scene.gltf(filepath=os.path.join(W, 'ext3', 'pm', 'xyz', '026_Tribird_Art.glb'))
new = [o for o in bpy.data.objects if o not in before]
src = next(o for o in new if o.type == 'MESH' and 'Tribird' in o.name)
dg = bpy.context.evaluated_depsgraph_get()
bme = bpy.data.meshes.new_from_object(src.evaluated_get(dg))
bme.name = 'tribird'
s_b = 1.3 / max(src.dimensions)
bme.transform(Matrix.Scale(s_b, 4))
for o in new:
    bpy.data.objects.remove(o)

ROLLFREE = [ship_frame(f, with_roll=False) for f in FR]       # the swarm chases the line of flight, not the roll


def strafe_w(t, ts):
    if t < ts - 0.35 or t > ts + 1.15:
        return 0.0
    if t < ts:
        return ease((t - (ts - 0.35)) / 0.35)
    if t > ts + 0.8:
        return 1.0 - ease((t - ts - 0.8) / 0.35)
    return 1.0


birds, BP = [], []
N_STRAFE = 14
for i in range(N_BIRDS):
    sp = Vector((-95 + rng.uniform(-18, 18), -125 + rng.uniform(-25, 25), 38 + rng.uniform(-12, 12)))
    ts = T_SWARM + rng.uniform(0.0, 2.2) * (i / N_BIRDS) ** 0.5 * 1.6
    side = -1 if rng.random() < 0.5 else 1
    ox = side * rng.uniform(6.5, 26.0)
    oy0, oy1 = rng.uniform(-50, -14), rng.uniform(-18, 26)
    oz = rng.uniform(-4, 9)
    w = [rng.uniform(0.7, 1.7) for _ in range(3)]
    ph = [rng.uniform(0, 6.28) for _ in range(3)]
    strafe = None
    if i < N_STRAFE:
        x0 = rng.uniform(-1.3, 1.3)
        strafe = (T_STRAFE - 0.2 + rng.uniform(0.0, 0.9), Vector((x0, -26.0, 5.5)), Vector((x0 * 0.6, 26.0, 2.5)))
    pts = []
    for f in FR:
        t = tt(f)
        a = ease((t - T_FIRE + 2.5) / 4.0)                      # the swarm catches up alongside as the guns open
        o = Vector((ox, oy0 * (1 - a) + oy1 * a, oz))
        if t > T_ROLL:                                          # the roll shakes them off: they fall away behind
            o.y -= 26.0 * (t - T_ROLL) ** 1.4
            o.z -= 3.0 * (t - T_ROLL)
        o += Vector((3.0 * math.sin(w[0] * t + ph[0]), 4.0 * math.sin(w[1] * t + ph[1]),
                     2.5 * math.sin(w[2] * t + ph[2])))
        if strafe:
            sw = strafe_w(t, strafe[0])
            if sw > 0:
                u = min(1.0, max(0.0, (t - strafe[0]) / 0.8))
                ps = strafe[1].lerp(strafe[2], u)
                o = o.lerp(ps, sw)
        M = ROLLFREE[f - 1]
        chase = M @ o
        b = ease((t - ts) / 2.4)
        pts.append(sp.lerp(chase, b))
    BP.append(pts)
    ob = bpy.data.objects.new('tribird_%03d' % i, bme)
    c.objects.link(ob)
    mats = []
    for k, f in enumerate(FR):
        p = pts[k]
        v = pts[min(len(pts) - 1, k + 1)] - pts[max(0, k - 1)]
        if v.length < 1e-4:
            v = Vector((0, 1, 0))
        q = v.to_track_quat('-Y', 'Z') @ Quaternion((0, 1, 0), 0.35 * math.sin(11.0 * tt(f) + ph[0]))
        mats.append(Matrix.Translation(p) @ q.to_matrix().to_4x4())
    key_matrix_track(ob, FR, mats)
    keyed_hide(ob, ((1, True), (fr(ts) - 1, True), (fr(ts), False)))
    birds.append(dict(ob=ob, ts=ts, strafe=strafe, dead=None))

# ------------------------------------------------------------------------------------ the gun and the kills
def ship_inv(f):
    return ship_frame(f).inverted()


PIVOT = Vector((GUN.x, GUN.y, gun.location.z + 0.75))


def aim_for(f, p):
    d = (ship_inv(f) @ p) - PIVOT
    return math.atan2(-d.x, d.y), max(math.radians(-12), min(math.radians(35), math.atan2(d.z, d.xy.length)))


kills = []
t = T_FIRE
cur = 0.0
while t < T_FIRE_END:
    f = fr(t)
    best = None
    for j, b in enumerate(birds):
        if b['dead'] or t < b['ts'] + 2.4:
            continue
        if b['strafe'] and b['strafe'][0] - 0.8 < t < b['strafe'][0] + 1.6:
            continue
        p = BP[j][f - 1]
        d = (ship_inv(f) @ p) - PIVOT
        if not (14.0 < d.length < 95.0):
            continue
        yaw, _ = aim_for(f, p)
        cost = abs((yaw - cur + math.pi) % (2 * math.pi) - math.pi) + d.length / 200.0
        if best is None or cost < best[0]:
            best = (cost, j, yaw)
    if best:
        _, j, yaw = best
        birds[j]['dead'] = t
        kills.append((t, j))
        cur = yaw
    t += rng.uniform(0.17, 0.3)
print('DOGFIGHT kills', len(kills))

# gun aim: slews toward the next kill's bird (where it is at each frame), smoothed
yaw_k, pitch_k = [], []
gy, gp = 0.0, 0.0
ki = 0
for f in FR:
    t = tt(f)
    while ki < len(kills) and kills[ki][0] < t - 0.02:
        ki += 1
    if T_FIRE - 0.6 < t < T_FIRE_END + 0.3 and ki < len(kills):
        ty, tp = aim_for(f, BP[kills[ki][1]][f - 1])
    else:
        ty, tp = 0.0, 0.0
    dy = (ty - gy + math.pi) % (2 * math.pi) - math.pi
    gy += dy * 0.45
    gp += (tp - gp) * 0.45
    yaw_k.append(gy)
    pitch_k.append(gp)
gun.rotation_mode = 'XYZ'
keys(gun, 'rotation_euler', 2, FR, yaw_k)
piv = ship['gun_pitch']
piv.rotation_mode = 'XYZ'
keys(piv, 'rotation_euler', 0, FR, pitch_k)


def muzzle_world(f, k):
    M = ship_frame(f)
    g = Matrix.Translation((GUN.x, GUN.y, gun.location.z)) @ Matrix.Rotation(yaw_k[f - 1], 4, 'Z')
    p = Matrix.Translation((0, 0.2, 0.75)) @ Matrix.Rotation(pitch_k[f - 1], 4, 'X')
    return M @ g @ p @ Vector(((-0.22, 0.22)[k], 1.9, 0.0))


# green bolts: every 3 frames from alternate barrels while firing; the kill shots hit their bird
bolt_m = sets3.mat('laser_bolt', (0.2, 1.0, 0.3), emit=(0.25, 1.0, 0.35), strength=60.0)
bolt_me = bpy.data.meshes.new('bolt')
import bmesh  # noqa: E402
bm = bmesh.new()
bmesh.ops.create_cone(bm, cap_ends=True, segments=8, radius1=0.06, radius2=0.06, depth=3.2)
bm.to_mesh(bolt_me)
bm.free()
bolt_me.materials.append(bolt_m)
shots = []
kill_at = {fr(t): j for t, j in kills}
f = fr(T_FIRE)
k = 0
while f < fr(T_FIRE_END):
    j = kill_at.get(f)
    if j is None:
        for df in (1, 2):
            j = kill_at.get(f + df)
            if j is not None:
                break
    shots.append((f, k % 2, j))
    k += 1
    f += 3 if j is None else 2
bolts = []
muzzle_flash = []
for n, (f0, barrel, j) in enumerate(shots):
    a = muzzle_world(f0, barrel)
    if j is not None:
        fh = f0 + 2
        b_end = BP[j][fh - 1]
    else:
        fh = f0 + 4
        d = (ship_frame(f0).to_3x3() @ (Matrix.Rotation(yaw_k[f0 - 1], 3, 'Z') @
                                         Matrix.Rotation(pitch_k[f0 - 1], 3, 'X') @ Vector((0, 1, 0))))
        b_end = a + d.normalized() * 260.0
    ob = bpy.data.objects.new('bolt_%03d' % n, bolt_me)
    c.objects.link(ob)
    q = (b_end - a).to_track_quat('Z', 'Y')
    ms = [Matrix.Translation(a.lerp(b_end, (ff - f0) / (fh - f0))) @ q.to_matrix().to_4x4()
          for ff in range(f0, fh + 1)]
    key_matrix_track(ob, list(range(f0, fh + 1)), ms)
    keyed_hide(ob, ((1, True), (f0 - 1, True), (f0, False), (fh + 1, True)))
    muzzle_flash.append(f0)
    if j is not None:
        b = birds[j]
        d = (b_end - a).normalized()
        sc.frame_set(fh)
        bots.shatter(b['ob'], fh, b_end - d * 0.4, d, n=9, power=9.0, coll=c, seed=n, floor=-2000.0, life=1.3)
# muzzles and a green light flash with every shot
gm = ship['green'].node_tree.nodes['Principled BSDF']
gl = bpy.data.lights.new('gun_flash', 'POINT')
gl.color = (0.3, 1.0, 0.4)
gl.shadow_soft_size = 0.2
glo = empty('gun_flash', ship['gun_pitch'], (0, 2.1, 0.2))
glo_light = bpy.data.objects.new('gun_flash_light', gl)
c.objects.link(glo_light)
glo_light.parent = glo
fl = set(muzzle_flash)
vals_m, vals_l = [], []
for f in FR:
    on = f in fl
    vals_m.append(40.0 if on else (8.0 if (f - 1) in fl else 0.0))
    vals_l.append(900.0 if on else (250.0 if (f - 1) in fl else 0.0))
gm.inputs['Emission Strength'].default_value = 0.0
for f, v in zip(FR, vals_m):
    if f == 1 or v != vals_m[f - 2]:
        gm.inputs['Emission Strength'].default_value = v
        gm.inputs['Emission Strength'].keyframe_insert('default_value', frame=f)
for f, v in zip(FR, vals_l):
    if f == 1 or v != vals_l[f - 2]:
        gl.energy = v
        gl.keyframe_insert('energy', frame=f)

# ------------------------------------------------------------------------------------------------ cameras
def camera(name, lens, fstop=8.0, focus=10.0, parent=None):
    cam = bpy.data.objects.new(name, bpy.data.cameras.new(name))
    c.objects.link(cam)
    cam.data.lens = lens
    cam.data.clip_start, cam.data.clip_end = 0.05, 6000.0
    cam.data.sensor_fit = 'AUTO'
    cam.data.sensor_width = 36.0
    cam.data.dof.use_dof = fstop < 16
    cam.data.dof.aperture_fstop = fstop
    cam.data.dof.focus_distance = focus
    if parent is not None:
        cam.parent = parent
        cam.matrix_parent_inverse = Matrix.Identity(4)
    return cam


def local_cam(name, parent, at0, at1, look0, look1, t0, t1, lens, fstop=8.0, focus=10.0, roll=0.0):
    cam = camera(name, lens, fstop, focus, parent)
    fs = list(range(fr(t0) - 2, fr(t1) + 3))
    ms = []
    for f in fs:
        u = ease((tt(f) - t0) / max(1e-3, t1 - t0))
        ms.append(look(Vector(at0).lerp(Vector(at1), u), Vector(look0).lerp(Vector(look1), u), roll))
    key_matrix_track(cam, fs, ms)
    return cam


def world_cam(name, t0, t1, lens, pos_fn, look_fn, fstop=8.0, focus=30.0):
    cam = camera(name, lens, fstop, focus)
    fs = list(range(fr(t0) - 2, fr(t1) + 3))
    key_matrix_track(cam, fs, [look(pos_fn(f), look_fn(f)) for f in fs])
    return cam


def ship_pos(f):
    return ROLLFREE[max(0, min(NF - 1, f - 1))].to_translation()


dz_t = toshi.location.z
th_head = head.copy()                                     # Toshi's head as the key goes up (ship at rest)
t_cam = th_head + fwd.normalized() * 2.3 + Vector((0.35, 0, -0.2))
dz_s = slerf.location.z
SH = [
    # 1. Toshi raises her key (from in front of her, low)
    ('toshi', 0.0, 1.5, local_cam('cam_toshi', root, t_cam, t_cam - fwd.normalized() * 0.25,
                                  th_head + Vector((0, 0, 0.05)), th_head + Vector((0, 0, 0.15)), 0.0, 1.5, 35, 2.8,
                                  2.2)),
    # 2. over her shoulder: the key turns; the ring ahead lights up pink; the engines fire
    ('toshi', 1.5, 3.0, local_cam('cam_toshi_ots', root, (-2.15, -0.6, 1.95), (-2.1, -0.4, 2.0),
                                  (rx, RING_Y, rz + 4.2), (rx, RING_Y, rz + 4.2), 1.5, 3.0, 32, 8.0, 3.0)),
    # 3. from the docks: the ship casts off, engines blazing, toward the lit ring
    ('ship', 3.0, 5.0, world_cam('cam_dock', 3.0, 5.0, 30, lambda f: Vector((-13.0, -21.0, 3.5)),
                                 lambda f: ship_pos(f) + Vector((0, 4.0, 3.5)), 11.0, 30.0)),
    # 4. the chase: through the ring, the swarm pours in past the lens
    ('ship', 5.0, 7.5, world_cam('cam_chase', 5.0, 7.5, 28, lambda f: ship_pos(f) + Vector((4.0, -30.0, 4.5)),
                                 lambda f: ship_pos(f) + Vector((0, 10.0, 4.0)), 11.0, 35.0)),
    # 5. on the gun with Mensa: the turret swings, the tracers go out, the birds burst
    ('mensa', 7.5, 10.0, local_cam('cam_gun', gun, (1.5, -3.3, 2.7), (1.4, -3.1, 2.75), (0, 10.0, 1.2),
                                   (0, 10.0, 1.3), 7.5, 10.0, 26, 8.0, 2.5)),
    # 6. the deck: Swordcat and Giga on the rails; birds come over the deck; they duck
    ('swordcat', 10.0, 11.5, local_cam('cam_rail', root, (0.4, -4.55, 1.45), (0.4, -4.45, 1.5), (0.0, 2.0, 1.7),
                                       (0.0, 2.0, 1.8), 10.0, 11.5, 20, 8.0, 3.0)),
    # 7. high and wide: the tracers, the red shards against the clouds
    ('ship', 11.5, 13.1, world_cam('cam_high', 11.5, 13.1, 28, lambda f: ship_pos(f) + Vector((-15.0, -12.0, 17.0)),
                                   lambda f: ship_pos(f) + Vector((0, 10.0, 0.0)), 11.0, 25.0)),
    # 8. Slerf at the wheel: "...Barrel... roll..."
    ('slerf', 13.1, T_ROLL - 0.3, local_cam('cam_slerf', root, (0.9, -3.5, dz_s + 1.75), (0.8, -3.7, dz_s + 1.75),
                                             (0, SLERF_AT.y, dz_s + 1.45), (0, SLERF_AT.y, dz_s + 1.45), 13.1,
                                             T_ROLL - 0.3, 32, 2.8, 2.7)),
    # 9. the roll: the camera rides the ship, the world turns over
    ('ship', T_ROLL - 0.3, T_CLEAR + 0.2, local_cam('cam_roll', root, (0.0, -24.0, 7.0), (0.0, -22.0, 6.5),
                                                    (0, 6.0, 4.0), (0, 6.0, 4.0), T_ROLL - 0.3, T_CLEAR + 0.2, 26,
                                                    11.0, 28.0)),
    # 10. clear of the islands: over the bow, THE EXCHANGE red through the clouds ahead
    ('ship', T_CLEAR + 0.2, T1, local_cam('cam_exchange', root, (0.0, 2.4, 3.0), (0.0, 3.6, 3.1), (0, 300.0, 22.0),
                                          (0, 300.0, 24.0), T_CLEAR + 0.2, T1, 28, 11.0, 40.0)),
]

# ------------------------------------------------------------------------------------------------- render
sc.camera = SH[0][3]
sc.frame_start, sc.frame_end = 1, NF
sc.render.fps = FPS
sc.render.engine = 'CYCLES'
sc.cycles.device = 'CPU'
sc.render.use_motion_blur = True
sc.render.motion_blur_shutter = 0.5
sc.render.resolution_x, sc.render.resolution_y = 1920, 1080
tracks = {}
eyes = {'toshi': 1.55, 'mensa': 1.45, 'slerf': 1.5, 'swordcat': 1.45, 'giga': 1.55, 'ship': 4.0}
for f in FR:
    sc.frame_set(f)
    for nm, arm in list((k, F.arm) for k, F in crew.items()) + [('mensa', mensa)]:
        h = arm.matrix_world @ arm.pose.bones[choreo.PRE + 'Hips'].head
        tracks.setdefault(nm, []).append([h.x, h.y, h.z, 0.0])
    p = root.matrix_world.translation
    tracks.setdefault('ship', []).append([p.x, p.y, p.z, 0.0])
S = shots_raid.S
shots_e = [S(subj, t0, t1, object=cam.name, lens=cam.data.lens, fstop=cam.data.dof.aperture_fstop)
           for subj, t0, t1, cam in SH]
shots_e[6]['slow'] = [(kills[-3][0] + 0.07, 0.35, 0.25)] if len(kills) > 3 and 11.5 < kills[-3][0] < 13.0 else []
shots_e = [dict(s, cam=dict(s['cam'], subject=s['subject'])) for s in shots_e]
frames = shots_raid.film_frames(shots_e)
cues = [dict(id='s50', t=T_S50)]
hits = dict(key=T_KEY, turn=T_TURN, ring=T_RING, engines=T_ENG, go=T_GO, swarm=T_SWARM, fire=T_FIRE,
            strafe=T_STRAFE, roll=T_ROLL, clear=T_CLEAR)
json.dump(dict(fps=24, scene_fps=30, shots=shots_e, frames=frames, tracks=tracks, eyes=eyes, frame_scale=1.0,
               cues=cues, hits=hits, shots_fired=[tt(f) for f, _, _ in shots], kills=[t for t, _ in kills]),
          open(EDL, 'w'))
print('DOGFIGHT times', {k: round(v, 2) for k, v in dict(hits, s50=T_S50, end=T1).items()})
print('EDL', EDL, 'film frames', len(frames), '(%.1f s)' % (len(frames) / 24))
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
