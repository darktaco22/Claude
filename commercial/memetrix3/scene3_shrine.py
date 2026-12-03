"""THE MEMETRIX III, sequence 3: the Neon Shrine - the legend (SCRIPT.md 3, up to the stair fight).
Builds W/shrine.blend and edl_shrine.json (same format as the other EDLs, with dialogue cues).

    blender -b -P scene3_shrine.py

Giga (scaled x1.6: 2.7 m) sits on a stone ledge by the pagoda door, Moodeng (x0.3) asleep on his knee. Anon and Michi
stand at the top of the neon stair (the plaza is z = 0, flat: the fight engine's grounding holds). Lines at their
cues: a30 Anon, g30 Giga, a31 Anon; Giga stands and walks past Anon to the stair head; the city below turns red block
by block; g31 "Never... alone." (with a held beat before it); the red glow of the bears starts up the stair.
"""
import json
import math
import os
import sys

import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, '..', 'tools'))
import choreo  # noqa: E402
import cine  # noqa: E402
import sets3  # noqa: E402
import shots_raid  # noqa: E402

W = os.environ.get('W', os.path.expanduser('~/mx_work'))
OUT = os.path.join(W, 'shrine.blend')
EDL = os.path.join(HERE, 'edl_shrine.json')
VO = json.load(open(os.path.join(HERE, 'pack', 'vo', 'vo.json')))
FPS = 30

T_A30 = 4.2
T_G30 = T_A30 + VO['a30']['dur'] + 0.9                  # he opens one eye, then answers
T_A31 = T_G30 + VO['g30']['dur'] + 0.5
T_STAND = T_A31 + VO['a31']['dur'] + 0.4
T_EDGE = T_STAND + 3.2                                   # at the stair head, looking down
T_RED = T_EDGE - 0.4                                     # the city starts turning red
T_G31 = T_EDGE + 1.6                                     # a long beat (the script's "(a long beat)")
T1 = T_G31 + VO['g31']['dur'] + 2.6                      # the red glow starts up the stair

bpy.ops.wm.open_mainfile(filepath='/root/mx_work/chars.blend')
sc = bpy.context.scene
names = ('zcat_rig', 'michi_rig', 'giga_rig', 'moodeng_rig')
keep = [bpy.data.objects[n] for n in names]
for ob in list(sc.objects):
    if ob not in keep and ob.parent not in keep:
        bpy.data.objects.remove(ob)
for a in keep:
    a.animation_data_clear()
anon, michi, giga, moodeng = keep
giga.scale = giga.scale * 1.6
# apply the scale into the rig and mesh data: the fight engine works in armature space, so an object-level scale
# would also scale his placement (x1.6 -> he stood 16 m down the stair)
for o in bpy.context.selected_objects:
    o.select_set(False)
for o in [giga] + [c for c in giga.children_recursive if c.type in ('MESH', 'ARMATURE')]:
    o.select_set(True)
bpy.context.view_layer.objects.active = giga
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
moodeng.scale = moodeng.scale * 0.3

import shrine3  # noqa: E402
info = shrine3.build_neon_shrine(f0=1, f1=int(T1 * FPS) + 30, red_at=int(T_RED * FPS) + 1)
lo, hi = info['precinct']
top = Vector(info['stair']['top'])
SEAT = Vector((0.0, top.y + 9.3, 0.0))                    # the ledge by the pagoda door
EDGE = Vector((0.0, top.y + 0.8, 0.0))                     # the stair head
ANON_AT, MICHI_AT = Vector((1.3, top.y + 5.2, 0)), Vector((-1.5, top.y + 4.4, 0))


def yaw_to(a, b):
    return choreo.dir_yaw(Vector((b[0] - a[0], b[1] - a[1], 0)))


A = choreo.Fighter(anon, 'anon')
M = choreo.Fighter(michi, 'michi')
G = choreo.Fighter(giga, 'giga')
A.play(0.0, 'stand_idle', at=(ANON_AT.x, ANON_AT.y), face=yaw_to(ANON_AT, SEAT))
A.then('stand_idle')
A.play(T_STAND + 1.0, 'stand_idle', face=yaw_to(ANON_AT, EDGE))        # turns to follow Giga
A.then('stand_idle')
M.play(0.0, 'guard', at=(MICHI_AT.x, MICHI_AT.y), face=yaw_to(MICHI_AT, SEAT))
for _ in range(5):
    M.then('bounce', speed=0.5)
G.play(0.0, 'sit_chin', at=(SEAT.x, SEAT.y), face=yaw_to(SEAT, ANON_AT), speed=0.5)   # 14 s, past T_STAND
G.play(T_STAND, 'walk', face=yaw_to(SEAT, EDGE), blend=0.9)            # he rises (a slow blend up off the ledge) and walks
for _ in range(6):
    if G.where(G.segs[-1].t1)[1].y < EDGE.y + 3.0:
        break
    G.then('walk', blend=0.25, face=yaw_to(SEAT, EDGE))
G.then('stand_idle', blend=0.5, face=yaw_to(SEAT, EDGE))
F = [A, M, G]
choreo.solve(F, 0.0, T1, report=False, radius={'anon': 0.3, 'michi': 0.28, 'giga': 0.55},
             head_r={'anon': 0.24, 'michi': 0.22, 'giga': 0.3})

# the ledge: a stone block whose top meets Giga's seated hips
sc.frame_set(int(1.0 * FPS))
hips = giga.matrix_world @ giga.pose.bones[choreo.PRE + 'Hips'].head
seat_h = max(0.2, hips.z - 0.12)
stone = bpy.data.materials.get('shrine_stone')
sets3.box('giga_ledge', (1.6, 1.0, seat_h), (hips.x, hips.y, seat_h / 2), stone, sets3.coll('SET_neon_shrine'))
print('SHRINE ledge %.2f m under Giga (hips %.2f)' % (seat_h, hips.z))

# Moodeng asleep on his knee until he stands, then on the floor beside his foot, awake at the end
knee = giga.pose.bones[choreo.PRE + 'LeftLeg']
for f in range(1, int(T1 * FPS) + 2, 2):
    sc.frame_set(f)
    t = (f - 1) / FPS
    if t < T_STAND:
        k = giga.matrix_world @ knee.head
        moodeng.location = k + Vector((0, 0, 0.05))
    else:
        moodeng.location = Vector((SEAT.x + 0.9, SEAT.y - 0.4, 0.0))
    moodeng.keyframe_insert('location', frame=f)

sc.frame_start, sc.frame_end = 1, int(T1 * FPS) + 1
sc.render.fps = FPS
sc.render.engine = 'CYCLES'
sc.cycles.device = 'CPU'
sc.render.use_motion_blur = True
sc.render.motion_blur_shutter = 0.5
for rig, nm in ((anon, 'anon'), (michi, 'michi'), (giga, 'giga')):
    rig['actor'] = nm
tracks = {}
for f in range(sc.frame_start, sc.frame_end + 1):
    sc.frame_set(f)
    for Fi in F:
        h = Fi.arm.matrix_world @ Fi.arm.pose.bones[choreo.PRE + 'Hips'].head
        tracks.setdefault(Fi.name, []).append([h.x, h.y, 0.0, 0.0])

S = shots_raid.S
foot = Vector(info['stair']['foot'])
SHOTS = [
    S('anon', 0.0, T_A30 - 0.3, cam_at=(14.0, foot.y - 30.0, foot.z + 4.0), look_at=(0.0, top.y + 8.0, 10.0), lens=28,
      fstop=8.0),                                                                  # the shrine up its neon stair
    S('anon', T_A30 - 0.3, T_G30 - 0.2, cam_at=(ANON_AT.x + 2.3, ANON_AT.y - 1.9, 1.7),
      look_at=(SEAT.x, SEAT.y, 1.3), lens=45, fstop=2.8),                         # over Anon: Giga, still, meditating
    S('giga', T_G30 - 0.2, T_A31 - 0.15, cam_at=(SEAT.x - 1.2, SEAT.y - 3.4, 1.6), look_at=(SEAT.x, SEAT.y, 1.55),
      lens=50, fstop=2.0),                                                         # "Yes."
    S('anon', T_A31 - 0.15, T_STAND + 0.2, cam_at=(ANON_AT.x - 1.0, ANON_AT.y + 2.4, 1.4),
      look_at=(ANON_AT.x, ANON_AT.y, 1.25), lens=50, fstop=2.0),                  # "How?"
    S('giga', T_STAND + 0.2, T_EDGE + 0.4, cam_at=(5.5, top.y + 4.0, 1.2), look_at=(0.0, top.y + 6.0, 1.8), lens=24,
      fstop=4.0),                                                                  # he rises; he's enormous
    S('giga', T_EDGE + 0.4, T1 - 0.1, cam_at=(1.2, EDGE.y + 6.5, 3.3), look_at=(-2.0, EDGE.y - 160.0, 6.0), lens=26,
      fstop=8.0),                                                                  # behind him: the city going red
]
# the last shot looks out over the city: thin the city fog there (0.004 hid everything past the stair foot)
f_out = int((T_EDGE + 0.4) * FPS) + 1
for m in bpy.data.materials:
    if 'fog' not in m.name or not m.node_tree:
        continue
    for n in m.node_tree.nodes:
        if n.type == 'MATH' and n.operation == 'MULTIPLY' and abs(n.inputs[1].default_value - 0.004) < 1e-7:
            sk = n.inputs[1]
            sk.keyframe_insert('default_value', frame=f_out - 1)
            sk.default_value = 0.0014
            sk.keyframe_insert('default_value', frame=f_out)
            for fc in m.node_tree.animation_data.action.fcurves:
                for kp in fc.keyframe_points:
                    kp.interpolation = 'CONSTANT'
            print('SHRINE city fog thinned from frame', f_out, 'in', m.name)
cine.EYES.update({'anon': 1.24, 'michi': 1.30, 'giga': 2.5})
cine.FRAME_SCALE = 1.0
sc.render.resolution_x, sc.render.resolution_y = 1920, 1080
shots = [dict(s, cam=dict(s['cam'], subject=s['subject'])) for s in SHOTS]
frames = shots_raid.film_frames(shots)
cues = [dict(id='a30', t=T_A30), dict(id='g30', t=T_G30), dict(id='a31', t=T_A31), dict(id='g31', t=T_G31)]
json.dump(dict(fps=24, scene_fps=30, shots=shots, frames=frames, tracks=tracks, eyes=dict(cine.EYES), frame_scale=1.0,
               cues=cues, hits={'stand': T_STAND, 'red': T_RED}), open(EDL, 'w'))
print('EDL', EDL, 'film frames', len(frames), '(%.1f s)' % (len(frames) / 24))
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
print('SAVED', OUT)
