"""THE MEMETRIX III, sequence 2 centrepiece: the fight on the maglev roof (film 0:56-1:16).
Builds W/roof.blend and edl_roof.json (same format as the raid).

    blender -b -P scene3_roof.py -- [--tune review.json]

The train stands still at the origin with its roof at z = 0; the city streams past (sets3.build_maglev_run).
Shots: establishing the train at speed, then the script's "one continuous orbiting camera" through the whole fight
(a 300-degree arc around the pair, low and close), ending as Anon's kick sends the last shark off the car.
"""
import json
import os
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, 'fights'))
sys.path.insert(0, os.path.join(HERE, '..', 'tools'))
import choreo  # noqa: E402
import cine  # noqa: E402
import roof  # noqa: E402
import sets3  # noqa: E402
import shots_raid  # noqa: E402

ARGS = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
W = os.environ.get('W', os.path.expanduser('~/mx_work'))
OUT = os.path.join(W, 'roof.blend')
EDL = os.path.join(HERE, 'edl_roof.json')
if '--tune' in ARGS:
    T = json.load(open(ARGS[ARGS.index('--tune') + 1]))['tune']
    for k, v in T.items():
        choreo.TUNE[k] = {tuple(a.split('/')): b for a, b in v.items()} if k == 'smooth' else v

D = roof.build()
F = D['fighters']
choreo.solve(F, 0.0, D['t1'], report=False, **D['solve'])
ROOF_H = 0.12 + 3.1                                       # build_train: gap + H
info = sets3.build_maglev_run(origin=(0, 0, -ROOF_H), f0=1, f1=int(D['t1'] * 30) + 30)
beats = roof.post(F)
print('SPARKS', sets3.rail_sparks(info, 1, int(D['t1'] * 30) + 1))
sc = bpy.context.scene
sc.frame_start, sc.frame_end = 1, int(D['t1'] * 30) + 1
sc.render.fps = 30
sc.render.engine = 'CYCLES'
sc.cycles.device = 'CPU'
sc.render.use_motion_blur = True
sc.render.motion_blur_shutter = 0.5
for rig, nm in ((F[0].arm, 'anon'), (F[1].arm, 'michi')):
    rig['actor'] = nm

tracks = {}
for fr in range(sc.frame_start, sc.frame_end + 1):
    sc.frame_set(fr)
    for Fi in F:
        hips = Fi.arm.matrix_world @ Fi.arm.pose.bones[choreo.PRE + 'Hips'].head
        tracks.setdefault(Fi.name, []).append([hips.x, hips.y, 0.0, 180.0 if Fi.name == 'anon' else 0.0])
tracks['pair'] = [[(a[0] + m[0]) / 2, (a[1] + m[1]) / 2, 0.0, 180.0] for a, m in zip(tracks['anon'], tracks['michi'])]
HIT = {label.split()[0]: fr / 30.0 for label, fr, tip, root, mesh, sh in beats}

S = shots_raid.S
t1 = D['t1']
SHOTS = [
    S('pair', 0.0, 1.0, cam_at=(7.5, 14.0, 1.5), cam_at1=(6.5, 11.0, 1.2), look_at=(0.0, 2.0, -0.6), lens=24,
      fstop=8.0),                                         # the train at speed, the city whipping past
    S('michi', 1.0, 1.9, cam_at=(-1.4, -7.5, 0.35), look_at=(-0.3, -3.6, 0.8), lens=32, fstop=2.8),   # low on the roof
    S('pair', 1.9, 2.6, cam_at=(1.5, 9.0, 3.2), look_at=(0.2, 1.5, 0.9), lens=30, fstop=4.0),       # a bird dives
    S('pair', 2.6, t1 - 0.2, angle=10, bearing=60, move='arc', amount=300, lens=26, distance=4.6, fstop=4.0,
      ease='linear', slow=[(HIT.get('sharkC', 7.0), 0.35, 0.25)], hold=[HIT.get('sharkC', 7.0)]),  # the orbit
]
cine.EYES.update({'anon': 1.24, 'michi': 1.30, 'pair': 1.1})
cine.FRAME_SCALE = 1.0
sc.render.resolution_x, sc.render.resolution_y = 1920, 1080
shots = [dict(s, cam=dict(s['cam'], subject=s['subject'])) for s in SHOTS]
frames = shots_raid.film_frames(shots)
json.dump(dict(fps=24, scene_fps=30, shots=shots, frames=frames, tracks=tracks, eyes=dict(cine.EYES), frame_scale=1.0,
               hits=HIT), open(EDL, 'w'))
print('EDL', EDL, 'film frames', len(frames), '(%.1f s)' % (len(frames) / 24))
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
print('SAVED', OUT)
