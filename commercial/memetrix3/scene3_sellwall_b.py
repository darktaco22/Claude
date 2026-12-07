"""THE MEMETRIX III, sequence 6b: the battle at the Sell Wall (SCRIPT.md 6, film 2:30-2:42). Builds
W/sellwall_b.blend and edl_sellwall_b.json.

    blender -b -P scene3_sellwall_b.py

The fight is fights/sellwall.py (reviewed with review.py: fights/sellwall_review.json/.md); the set is
exchange3.build_exchange with the whole wall up. Added here:
  * Swordcat's stroke cuts the brick nearest his blade tip in two (bots.slice_bot: glowing cut faces, the halves
    slide apart and fall);
  * a section of the wall (x 2.4-4.2 m, every row) leans out from its foot and Giga catches it with both hands up:
    the lean is measured so the face meets his palms;
  * Moodeng (a four-legged game rig, its own NLA clips) runs in and bites JeanWhale's ankle;
  * JeanWhale's haymaker is a bass shockwave: a ring along the floor from his fist and a ripple through every brick
    of the wall, in distance order; Anon is thrown back and slides (slow motion in the edit);
  * j61 "You can't out-hold a whale." while Anon lies there; he starts to get up (6c carries a60).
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
import bots  # noqa: E402
import choreo  # noqa: E402
import cine  # noqa: E402
import exchange3  # noqa: E402
import sellwall  # noqa: E402
import sets3  # noqa: E402
import shots_raid  # noqa: E402
import swordcat  # noqa: E402

W = os.environ.get('W', os.path.expanduser('~/mx_work'))
OUT = os.path.join(W, 'sellwall_b.blend')
EDL = os.path.join(HERE, 'edl_sellwall_b.json')
VO = json.load(open(os.path.join(HERE, 'pack', 'vo', 'vo.json')))
FPS = 30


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


# --------------------------------------------------------------------------------------------- the fight
T = json.load(open(os.path.join(HERE, 'fights', 'sellwall_review.json')))['tune']
for k, v in T.items():
    choreo.TUNE[k] = {tuple(a.split('/')): b for a, b in v.items()} if k == 'smooth' else v
sellwall.EXTRA[:] = ['moodeng_rig']
D = sellwall.build()
F = D['fighters']
A, S, G, J = F
B = sellwall.BEATS
T1 = D['t1']
choreo.solve(F, 0.0, T1, report=False, **D['solve'])
sc = bpy.context.scene
for Fi in F:
    Fi.arm['actor'] = Fi.name
f_end = fr(T1) + 30
sc.frame_start, sc.frame_end = 1, f_end
sc.render.fps = FPS

info = exchange3.build_exchange(seed=6, f0=1, f1=f_end)
c = info['c']
moo = bpy.data.objects['moodeng_rig']
moo.animation_data_clear()
WC = info['wall_centre']
FRONT_Y = WC.y - exchange3.BRICK.y / 2
bricks = info['bricks']


def at_t(rig, bone, t, tail=False):
    sc.frame_set(fr(t))
    pb = rig.pose.bones[choreo.PRE + bone]
    return rig.matrix_world @ (pb.tail if tail else pb.head)


# ------------------------------------------------------------------------------------- Swordcat's brick
print('SW_B arrive', {k: round(v, 2) for k, v in B['arrive'].items()})
t_sw, sp_sw = B['sword_seg']
for t in (t_sw, t_sw + 1.0, t_sw + 2.0):
    hp = at_t(S.arm, 'Hips', t)
    hd = at_t(S.arm, 'Head', t)
    print('SW_B swordcat t %.2f hips (%.2f %.2f) head (%.2f %.2f) face %.2f' % (t, hp.x, hp.y, hd.x, hd.y,
          0.0))
for t in (B['hook'] - 0.5, B['hook']):
    hp = at_t(A.arm, 'Hips', t)
    print('SW_B anon t %.2f hips (%.2f %.2f)' % (t, hp.x, hp.y))
f_cut = swordcat.fastest(S, fr(t_sw + 55 / 30.0 / sp_sw))
mid, n, spd, tip, hand = swordcat.blade(S, f_cut)
brick = min(bricks, key=lambda o: (o.matrix_world.translation - tip).length)
gap = (brick.matrix_world.translation - tip).length
print('SW_B cut frame %d: tip (%.2f %.2f %.2f) blade %.1f m/s, brick %s %.2f m from the tip' % (
    f_cut, tip.x, tip.y, tip.z, spd, brick.name, gap))
halves = bots.slice_bot(brick, f_cut + 1, brick.matrix_world.translation.copy(), n, coll=c, seed=3,
                        floor=0.0)
bricks = [b for b in bricks if b is not brick]
T_CUT = (f_cut - 1) / FPS

# ------------------------------------------------------------------------------- the section Giga holds
t_hold = B['giga'] + 0.45
hands = [at_t(G.arm, s + 'Hand', t_hold) for s in ('Left', 'Right')]
hz = sum(h.z for h in hands) / 2
hy = min(h.y for h in hands) + 0.05                        # the palms, a little ahead of the wrist joints
lean = math.atan2(max(0.05, FRONT_Y - hy), hz)
print('SW_B Giga hands z %.2f, %.2f m off the wall face -> lean %.1f deg' % (hz, FRONT_Y - hy, math.degrees(lean)))
gx = sellwall.GIGA_AT[0]
section = [b for b in bricks if abs(b.location.x - gx) < 0.95]
pivot = bpy.data.objects.new('sw_section_pivot', None)
c.objects.link(pivot)
pivot.location = (gx, FRONT_Y, 0.0)
for b in section:
    w = b.matrix_world.copy()
    b.parent = pivot
    b.matrix_world = w
T_TIP = t_hold - 0.55                                      # it starts to go as he gets there
for t, a in ((0.0, 0.0), (T_TIP, 0.0), (T_TIP + 0.25, lean * 0.35), (t_hold, lean * 1.04), (t_hold + 0.12, lean),
             (T1 + 1.0, lean)):
    pivot.rotation_euler = (a, 0.0, 0.0)
    pivot.keyframe_insert('rotation_euler', index=0, frame=fr(t))
# a grinding crack as it leans: dust from the joint at the foot (small cubes, ballistic)
dust_m = sets3.mat('sw_dust', (0.12, 0.1, 0.1), rough=0.9)
rng = random.Random(6)
for i in range(26):
    d = sets3.box('sw_crack_%02d' % i, (0.04, 0.04, 0.04), (0, 0, 0), dust_m, c)
    p0 = Vector((gx + rng.uniform(-0.9, 0.9), FRONT_Y - 0.02, rng.uniform(0.0, 0.35)))
    v = Vector((rng.uniform(-0.5, 0.5), -rng.uniform(0.6, 1.6), rng.uniform(0.4, 1.4)))
    keyed_hide(d, ((1, True), (fr(T_TIP) - 1, True), (fr(T_TIP), False), (fr(T_TIP + 1.2), True)))
    for k in range(0, 13):
        tt = k * 0.1
        p = p0 + v * tt + Vector((0, 0, -4.9 * tt * tt))
        p.z = max(0.02, p.z)
        d.location = p
        d.keyframe_insert('location', frame=fr(T_TIP + tt))

# ------------------------------------------------------------------------------------- Moodeng's bite
ank = at_t(J.arm, 'LeftFoot', B['bite'])
moo.scale = (0.24,) * 3                                     # a baby hippo: knee high to the Whale (rig is 1.69 m)
moo.rotation_mode = 'XYZ'
bite_at = Vector((ank.x - 0.1, ank.y - 0.55, 0.0))
run_from = Vector((-2.2, bite_at.y - 6.5, 0.0))
yaw = math.atan2(bite_at.y - run_from.y, bite_at.x - run_from.x) - math.pi / 2 + math.pi   # game rigs face -y
moo.rotation_euler = (0, 0, yaw)
T_MOO0 = B['bite'] - 2.2
for t, p in ((0.0, run_from), (T_MOO0, run_from), (B['bite'] - 0.25, bite_at), (T1 + 1.0, bite_at)):
    moo.location = p
    moo.keyframe_insert('location', frame=fr(t))
moo.animation_data_create()
moo.animation_data.action = None


def strip(name, t0, t1):
    """One clip per track (upper tracks win), repeated to fill t0..t1, nothing outside it."""
    act = bpy.data.actions['moodeng:' + name]
    tk = moo.animation_data.nla_tracks.new()
    st = tk.strips.new(name + '_%d' % fr(t0), fr(t0), act)
    n_ = (act.frame_range[1] - act.frame_range[0])
    st.repeat = max(0.2, (t1 - t0) * FPS / max(1.0, n_))
    st.extrapolation = 'NOTHING' if t0 > 0 else 'HOLD_FORWARD'
    st.blend_in = st.blend_out = 3
    return st


strip('ready', 0.0, T_MOO0)
strip('run', T_MOO0, B['bite'] - 0.25)
strip('attack1', B['bite'] - 0.25, B['bite'] + 0.6)
strip('attack2', B['bite'] + 0.6, B['bite'] + 1.4)
strip('ready', B['bite'] + 1.4, T1 + 1.0)
moo['actor'] = 'moodeng'

# ------------------------------------------------------------------------- the Whale's blow: a shockwave
t_hay = B['hay']
fist = at_t(J.arm, 'RightHand', t_hay)
ring_m = sets3.mat('sw_wave', (0.0, 0.0, 0.0), emit=(0.9, 0.95, 1.0), strength=0.0)
rb = ring_m.node_tree.nodes['Principled BSDF']
bpy.ops.mesh.primitive_torus_add(major_radius=1.0, minor_radius=0.03, major_segments=96, minor_segments=8,
                                 location=(fist.x, fist.y, 0.04))
ring = bpy.context.active_object
ring.name = 'sw_shock_ring'
for col in ring.users_collection:
    col.objects.unlink(ring)
c.objects.link(ring)
ring.data.materials.append(ring_m)
for t, s, e in ((0.0, 0.05, 0.0), (t_hay - 0.01, 0.05, 0.0), (t_hay + 0.02, 0.3, 30.0), (t_hay + 0.7, 9.0, 0.0)):
    ring.scale = (s, s, 1.0 + s * 0.15)
    ring.keyframe_insert('scale', frame=fr(t))
    rb.inputs['Emission Strength'].default_value = e
    rb.inputs['Emission Strength'].keyframe_insert('default_value', frame=fr(t))
# the air pressure: a soft white flash at the fist
L = bpy.data.lights.new('sw_shock_flash', 'POINT')
L.color = (0.85, 0.9, 1.0)
L.shadow_soft_size = 0.5
lo = bpy.data.objects.new('sw_shock_flash', L)
c.objects.link(lo)
lo.location = fist
for t, e in ((0.0, 0.0), (t_hay - 0.01, 0.0), (t_hay + 0.02, 4000.0), (t_hay + 0.35, 0.0)):
    L.energy = e
    L.keyframe_insert('energy', frame=fr(t))
# the wall ripples: every brick (not the cut one, not Giga's section) bumps back and forth as the front passes
WAVE_V = 14.0                                              # m/s through the wall
for b in bricks:
    if b.parent is pivot:
        continue
    p = b.location.copy()
    d = (b.matrix_world.translation - fist).length
    t0 = t_hay + d / WAVE_V
    amp = 0.09 * math.exp(-d / 9.0)
    for dt, k in ((-0.02, 0.0), (0.0, 0.0), (0.05, 1.0), (0.11, -0.45), (0.18, 0.15), (0.26, 0.0)):
        b.location = p + Vector((0, amp * k, amp * 0.25 * k))
        b.keyframe_insert('location', frame=max(1, fr(t0 + dt)))
    b.location = p

# ------------------------------------------------------------------------------------------- render
cam = bpy.data.objects.new('film_cam', bpy.data.cameras.new('film_cam'))
sc.collection.objects.link(cam)
cam.data.clip_start, cam.data.clip_end = 0.05, 500.0
sc.camera = cam
sc.render.engine = 'CYCLES'
sc.cycles.device = 'CPU'
sc.render.use_motion_blur = True
sc.render.motion_blur_shutter = 0.5
tracks = {}
named = [(Fi.arm, Fi.name) for Fi in F] + [(moo, 'moodeng')]
for f in range(1, f_end + 1):
    sc.frame_set(f)
    for rig, nm in named:
        pb = rig.pose.bones.get(choreo.PRE + 'Hips')
        h = rig.matrix_world @ pb.head if pb else rig.matrix_world.translation
        tracks.setdefault(nm, []).append([h.x, h.y, 0.0, 0.0])

t_a = B['arrive']['anon']
T_J61 = t_hay + 1.6
jw_head = at_t(J.arm, 'Head', T_J61 + 0.5)
an_lie = at_t(A.arm, 'Hips', T_J61)
brick_at = halves[0].matrix_world.translation.copy() if halves else tip
gh = at_t(G.arm, 'Head', t_hold)
t_bite, t_hook = B['bite'], B['hook']
order = [('hold', t_hold), ('bite', t_bite), ('hook', t_hook), ('cut', T_CUT), ('hay', t_hay)]
assert [k for k, _ in order] == [k for k, _ in sorted(order, key=lambda kv: kv[1])], 'beats out of order: %s' % order
hk_mid = (at_t(A.arm, 'Hips', t_hook) + at_t(J.arm, 'Hips', t_hook)) / 2
c1, c2, c3, c4, c5 = t_hold - 0.7, t_bite - 0.35, t_hook - 0.25, T_CUT - 0.3, t_hay - 0.35
SHOTS = [
    shots_raid.S('anon', 0.0, c1, cam_at=(0.0, FRONT_Y - 12.5, 0.55), cam_at1=(0.0, FRONT_Y - 10.5, 0.6),
                 look_at=(0.0, FRONT_Y, 2.2), lens=24, fstop=5.6),           # the charge, from the floor
    shots_raid.S('giga', c1, c2, cam_at=(gx + 2.4, FRONT_Y - 2.8, 1.0), cam_at1=(gx + 2.2, FRONT_Y - 2.6, 0.9),
                 look_at=(gx, FRONT_Y - 0.3, 2.3), lens=22, fstop=4.0,
                 slow=[(t_hold, 0.4, 0.25)]),                                # the wall leans; he catches it
    shots_raid.S('moodeng', c2, c3, cam_at=(ank.x + 1.1, ank.y - 1.4, 0.35), look_at=(ank.x, ank.y - 0.25, 0.3),
                 lens=32, fstop=2.8, slow=[(t_bite, 0.5, 0.2)]),            # the bite, at floor level
    shots_raid.S('anon', c3, c4, cam_at=(2.8, hk_mid.y, 1.35), look_at=(0.0, hk_mid.y, 1.3), lens=35, fstop=2.8,
                 slow=[(t_hook, 0.35, 0.15)], hold=[t_hook]),               # the hook lands; he hardly moves
    shots_raid.S('swordcat', c4, c5, cam_at=(tip.x - 2.6, tip.y - 1.1, 1.75),
                 look_at=(tip.x + 0.35, tip.y, tip.z - 0.15), lens=28, fstop=4.0,
                 slow=[(T_CUT, 0.25, 0.25)], hold=[T_CUT]),                 # one stroke: the brick comes apart
    shots_raid.S('anon', c5, T_J61 - 0.2, cam_at=(3.4, hk_mid.y - 0.3, 1.3), cam_at1=(3.6, hk_mid.y - 1.2, 1.2),
                 look_at=(0.0, hk_mid.y - 0.9, 1.0), lens=24, fstop=4.0,
                 slow=[(t_hay + 0.3, 0.3, 0.6)], hold=[t_hay]),            # the haymaker; the shockwave; the slide
    shots_raid.S('jeanwhale', T_J61 - 0.2, T1 - 1.0, cam_at=(jw_head.x - 2.4, jw_head.y - 0.9, jw_head.z + 0.15),
                 look_at=(jw_head.x, jw_head.y, jw_head.z - 0.08), lens=40, fstop=2.8),   # "You can't out-hold..."
]
cine.EYES.update({'anon': 1.24, 'swordcat': 1.4, 'giga': 1.45, 'jeanwhale': 1.55, 'moodeng': 0.4})
cine.FRAME_SCALE = 1.0
sc.render.resolution_x, sc.render.resolution_y = 1920, 1080
shots = [dict(s, cam=dict(s['cam'], subject=s['subject'])) for s in SHOTS]
frames = shots_raid.film_frames(shots)
cues = [dict(id='j61', t=T_J61)]
hits = dict(cut=T_CUT, tip=T_TIP, hold=t_hold, bite=B['bite'], hook=B['hook'], hay=t_hay)
json.dump(dict(fps=24, scene_fps=30, shots=shots, frames=frames, tracks=tracks, eyes=dict(cine.EYES), frame_scale=1.0,
               cues=cues, hits=hits), open(EDL, 'w'))
print('SW_B times', {k: round(v, 2) for k, v in dict(hits, j61=T_J61, end=T1).items()})
for F_ in D['fighters']:                                   # where everyone stands at the end (6c starts here)
    sc.frame_set(fr(T1))
    hp_ = F_.arm.matrix_world @ F_.arm.pose.bones[choreo.PRE + 'Hips'].head
    print('SW_B end %s hips (%.2f %.2f %.2f)' % (F_.name, hp_.x, hp_.y, hp_.z))
print('EDL', EDL, 'film frames', len(frames), '(%.1f s)' % (len(frames) / 24))
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
print('SAVED', OUT)
