"""THE MEMETRIX III, sequence 3b: the stair fight at the Neon Shrine and JeanWhale's broadcast (SCRIPT.md 3,
film 1:36-1:46 + "Look outside, Anon."). Builds W/stairfight.blend and edl_stairfight.json.

    blender -b -P scene3_stairfight.py

The fight is fights/stair.py (reviewed with review.py); the set is shrine3.build_neon_shrine with the city already
red. A giant hologram ad panel stands west of Anon and Michi (they fight back to back in front of it, silhouettes);
after the last bear falls it glitches out and JeanWhale switches on in its place, ten metres tall.
"""
import json
import os
import sys

import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, 'fights'))
sys.path.insert(0, os.path.join(HERE, '..', 'tools'))
import choreo  # noqa: E402
import cine  # noqa: E402
import shots_raid  # noqa: E402
import stair  # noqa: E402

W = os.environ.get('W', os.path.expanduser('~/mx_work'))
OUT = os.path.join(W, 'stairfight.blend')
EDL = os.path.join(HERE, 'edl_stairfight.json')
VO = json.load(open(os.path.join(HERE, 'pack', 'vo', 'vo.json')))
FPS = 30

# the knobs review.py settled on for this fight (fights/stair_review.json, copied from its 3-pass report)
T = json.load(open(os.path.join(HERE, 'fights', 'stair_review.json')))['tune']
for k, v in T.items():
    choreo.TUNE[k] = {tuple(a.split('/')): b for a, b in v.items()} if k == 'smooth' else v
D = stair.build()
F = D['fighters']
T1 = D['t1']
choreo.solve(F, 0.0, T1, report=False, **D['solve'])
import shrine3  # noqa: E402
f_end = int(T1 * FPS) + 30
info = shrine3.build_neon_shrine(f0=1, f1=f_end, red_at=-150)          # the city is red already
beats = stair.post(F, coll=None, report=True)
H = {lab: fr / FPS for lab, fr, *_ in beats}
T_LAST = max(H.values())
T_OFF = T_LAST + 0.7                                                      # the ad glitches out
T_ON = T_OFF + 0.35                                                       # JeanWhale switches on
T_J30 = T_ON + 0.8
T_END = min(T1, T_J30 + VO['j30']['dur'] + 1.4)
c = bpy.data.collections.get('SET_neon_shrine')
PANEL_AT = (-14.0, -36.6, 0.0)
panel = shrine3.holo_panel(c, PANEL_AT, yaw=-1.5708, f0=1, f1=f_end, off_at=int(T_OFF * FPS) + 1,
                           image=next((i for i in bpy.data.images if 'Ad0' in i.name), None))
jw, jw_mesh, shades = shrine3.jeanwhale_holo(c, (PANEL_AT[0] + 0.6, PANEL_AT[1], 0.0), height=10.0,
                                             yaw=choreo.dir_yaw(Vector((1, 0, 0))), on_at=int(T_ON * FPS) + 1,
                                             f0=1, f1=f_end)
print('STAIR beats', {k: round(v, 2) for k, v in H.items()}, 'last %.2f, JeanWhale on %.2f, j30 %.2f, end %.2f' % (
    T_LAST, T_ON, T_J30, T_END))

sc = bpy.context.scene
# memory: up to seven furred bears at once (16000 strands x 25 children each, with motion blur) ran a 16 GB machine
# out of memory at the BVH build. Here: 12 children, no deformation blur on the bears (their roots still blur), and
# camera culling for every bear part and shard (the bears down the stair and behind the camera are dropped).
for ps in {p.settings for o in bpy.data.objects for p in getattr(o, 'particle_systems', [])}:
    if ps.type == 'HAIR':
        ps.rendered_child_count = min(ps.rendered_child_count, 12)
        ps.render_step = min(ps.render_step, 3)
sc.cycles.use_camera_cull = True
sc.cycles.camera_cull_margin = 0.15
n_cull = 0
for o in bpy.data.objects:
    anc, is_bear = o, False
    while anc is not None:
        is_bear = is_bear or bool(anc.get('bear'))
        anc = anc.parent
    if is_bear or 'shard' in o.name.lower():
        o.cycles.use_camera_cull = True
        if o.type == 'MESH':
            o.cycles.use_deform_motion = False
        n_cull += 1
print('STAIR memory: hair children <= 12, camera cull on %d bear/shard objects' % n_cull)
sc.frame_start, sc.frame_end = 1, int(T_END * FPS) + 1
sc.render.fps = FPS
sc.render.engine = 'CYCLES'
sc.cycles.device = 'CPU'
sc.render.use_motion_blur = True
sc.render.motion_blur_shutter = 0.5
for Fi in F:
    Fi.arm['actor'] = Fi.name
tracks = {}
for f in range(sc.frame_start, sc.frame_end + 1):
    sc.frame_set(f)
    for Fi in F:
        h = Fi.arm.matrix_world @ Fi.arm.pose.bones[choreo.PRE + 'Hips'].head
        tracks.setdefault(Fi.name, []).append([h.x, h.y, 0.0, 0.0])

S = shots_raid.S
A, M = Vector(stair.ANON_AT), Vector(stair.MICHI_AT)
mid = (A + M) / 2
h_hay, h_cross = H['giga haymaker'], H['giga cross']
# cameras checked with probe/stair_cams.py: no bear within ~1 m of the lens, nothing between it and the subject
SHOTS = [
    S('giga', 0.0, h_hay - 0.55, cam_at=(1.6, -40.9, 2.9), cam_at1=(1.4, -41.1, 2.7), look_at=(0.0, -50.0, -3.5),
      lens=28, fstop=5.6),                                                       # the red horde climbing the stair
    S('giga', h_hay - 0.55, h_hay + 2.2, cam_at=(4.3, -47.5, -0.4), look_at=(0.0, -43.5, 0.4), lens=22, fstop=8.0,
      slow=[(h_hay, 0.35, 0.18)], hold=[h_hay]),                                 # the haymaker; forty steps down
    S('giga', h_hay + 2.2, stair.T_BITE + 1.0, cam_at=(-3.4, -38.6, 0.45), look_at=(-1.4, -41.2, 0.55), lens=32,
      fstop=2.8),                                                                # Moodeng clamps on
    S('anon', stair.T_BITE + 1.0, h_cross - 0.45, cam_at=(mid.x + 7.5, mid.y - 1.2, 0.9),
      look_at=(mid.x, mid.y, 1.4), lens=32, fstop=4.0),                          # back to back against the ad
    S('giga', h_cross - 0.45, h_cross + 0.7, cam_at=(-4.3, -37.6, 4.2), look_at=(-0.9, -40.9, 1.6), lens=28, fstop=4.0,
      slow=[(h_cross, 0.4, 0.15)], hold=[h_cross]),                              # the cross: it shatters
    S('michi', h_cross + 0.7, H['anon kick (last)'] - 0.6, cam_at=(mid.x, mid.y + 5.6, 1.2),
      look_at=(mid.x, mid.y, 1.2), lens=28, fstop=4.0),                    # the pair, the spin kick
    S('anon', H['anon kick (last)'] - 0.6, T_OFF - 0.1, cam_at=(A.x + 1.6, A.y - 2.6, 1.1),
      look_at=(A.x - 1.6, A.y, 1.2), lens=35, fstop=2.8,
      slow=[(H['anon kick (last)'], 0.4, 0.15)]),                          # the last bear falls
    S('anon', T_OFF - 0.1, T_END, cam_at=(mid.x + 8.5, mid.y + 0.6, 0.6), cam_at1=(mid.x + 7.8, mid.y + 0.5, 0.8),
      look_at=(PANEL_AT[0], PANEL_AT[1], 6.2), lens=18, fstop=8.0),             # the broadcast: JeanWhale
]
cine.EYES.update({'anon': 1.24, 'michi': 1.30, 'giga': 2.5})
cine.FRAME_SCALE = 1.0
sc.render.resolution_x, sc.render.resolution_y = 1920, 1080
shots = [dict(s, cam=dict(s['cam'], subject=s['subject'])) for s in SHOTS]
frames = shots_raid.film_frames(shots)
cues = [dict(id='j30', t=T_J30)]
json.dump(dict(fps=24, scene_fps=30, shots=shots, frames=frames, tracks=tracks, eyes=dict(cine.EYES), frame_scale=1.0,
               cues=cues, hits=dict(H, holo_off=T_OFF, holo_on=T_ON, bite=stair.T_BITE)), open(EDL, 'w'))
print('EDL', EDL, 'film frames', len(frames), '(%.1f s)' % (len(frames) / 24))
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
print('SAVED', OUT)
