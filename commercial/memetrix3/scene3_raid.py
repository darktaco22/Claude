"""THE MEMETRIX III, sequence 1 action (THE RAID, film 0:28-0:44): builds W/raid.blend and edl_raid.json.

    blender -b -P scene3_raid.py -- [--tune review.json] [--out W/raid.blend]

Scene time runs at 30 fps (choreo bakes frame = t*30 + 1). The film runs at 24 fps; the EDL lists every film frame as
(shot, progress in the shot, scene time), so slow motion and hit-stops are just denser or repeated scene times.

Order: fighters (fights/raid.py, with the knobs review.py settled on) -> solve -> the Server Farm around them ->
Liquidators meeting the blows -> red alarm at t=0, shutter burst at t=1 s -> subject tracks for the cameras.
Camera language per the playbook: establishing on the burst, reactions, low tracking on charges, slow-motion ramps
and 2-frame hit-stops on impacts, one orbit on the biggest blow, a high pull-back to close.
"""
import json
import math
import os
import sys

import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, 'fights'))
sys.path.insert(0, os.path.join(HERE, '..', 'tools'))
import choreo  # noqa: E402
import raid  # noqa: E402
import sets3  # noqa: E402

ARGS = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []


def arg(key, default=None):
    return ARGS[ARGS.index(key) + 1] if key in ARGS else default


W = os.environ.get('W', os.path.expanduser('~/mx_work'))
OUT = arg('--out', os.path.join(W, 'raid.blend'))
EDL = arg('--edl', os.path.join(HERE, 'edl_raid.json'))
TUNE = arg('--tune')
FILM_FPS = 24
T_ALARM, T_BURST = 0.0, 1.0


def load_tune(path):
    if not path or not os.path.exists(path):
        return
    T = json.load(open(path))['tune']
    for k, v in T.items():
        if k == 'smooth':
            choreo.TUNE['smooth'] = {tuple(key.split('/')): val for key, val in v.items()}
        else:
            choreo.TUNE[k] = v


# ---------------------------------------------------------------- build
load_tune(TUNE)
D = raid.build()
F = D['fighters']
choreo.solve(F, 0.0, D['t1'], report=False, **D['solve'])
info = sets3.build_server_farm()
sets3.dress_server_farm(info)
sets3.light_server_farm(info)
beats = raid.post(F)
crane_impact, crane_bots = raid.crane_drop(info, F)
T_BLAST = crane_impact / 30.0 + 0.55                     # then the racks go up, down row 2 toward the crew
row2 = sorted([r for r in info['racks'] if r.name.startswith('rack_2_')], key=lambda r: r.name)
sets3.explode_racks(info, row2, int(T_BLAST * 30) + 1, interval=5)
sets3.open_hatch(info, int((T_BLAST + 0.6) * 30) + 1)          # Mensa pushes it open from below
bpy.context.scene.frame_start, bpy.context.scene.frame_end = 1, int(D['t1'] * 30) + 1
sets3.alarm(info, int(T_ALARM * 30) + 1)
sets3.burst_shutter(info, int(T_BURST * 30) + 1)
sc = bpy.context.scene
sc.render.fps = 30
sc.render.engine = 'CYCLES'
sc.cycles.device = 'CPU'

# ---------------------------------------------------------------- subject tracks (feet + heading, per scene frame)
NAMES = {}
for label, fr, tip, root, mesh, sh in beats:
    NAMES[label.split()[0] if not label.startswith('tool cart') else 'cart'] = root
tracks = {}
for fr in range(sc.frame_start, sc.frame_end + 1):
    sc.frame_set(fr)
    for Fi in F:
        hips = Fi.arm.matrix_world @ Fi.arm.pose.bones[choreo.PRE + 'Hips'].head
        pb = Fi.arm.pose.bones
        lr = Fi.arm.matrix_world.to_3x3() @ (pb[choreo.PRE + 'LeftArm'].head - pb[choreo.PRE + 'RightArm'].head)
        fwd = lr.cross(Vector((0, 0, 1)))                 # shoulders x up = chest forward (-Y at rest)
        fwd.z = 0
        h = math.degrees(math.atan2(fwd.x, fwd.y)) if fwd.length > 1e-4 else 0.0
        tracks.setdefault(Fi.name, []).append([hips.x, hips.y, 0.0, h])
    for nm, root in NAMES.items():
        p = root.matrix_world.translation
        # bots face their travel: -Y of the model, turned by its yaw; use the eye where there is one
        eye = [c for c in root.children_recursive if c.name.endswith('_eye')]
        d = (eye[0].matrix_world.translation - p) if eye else Vector((0, 1, 0))
        tracks.setdefault(nm, []).append([p.x, p.y, p.z, math.degrees(math.atan2(d.x, d.y))])
tracks['pallet'] = [[info['pallet'].x, info['pallet'].y, 0.0, 180.0]] * len(tracks['anon'])
tracks['shutter'] = [[-11.6, -4.8, 0.0, 90.0]] * len(tracks['anon'])

# ---------------------------------------------------------------- shots (scene-time ranges, film-time mapping)
HIT = {label.split()[0]: fr / 30.0 for label, fr, tip, root, mesh, sh in beats}
HIT['crane'] = crane_impact / 30.0
HIT['blast'] = T_BLAST
# the first runner reaching the hatch ends the sequence (the drop is on the cut)
_hx, _hy = raid.HATCH
HIT['hatch'] = min(next((i / 30.0 for i, (x, y, z, h) in enumerate(tracks[n]) if i / 30.0 > T_BLAST and
                         (x - _hx) ** 2 + (y - _hy) ** 2 < 0.9 ** 2), D['t1']) for n in ('anon', 'michi'))
HIT['cartkick'] = [b for b in beats if b[0].startswith('tool cart')][0][1] / 30.0
import shots_raid  # noqa: E402

shots_raid.make(sc, tracks, HIT, D['t1'], EDL)
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
print('SAVED', OUT)
