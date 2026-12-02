"""THE MEMETRIX III, sequence 1 opening (film 0:14-0:28): the crew in the Server Farm before the alarm.
Builds W/opening.blend and edl_opening.json (same format as edl_raid.json, plus dialogue cues).

    blender -b -P scene3_opening.py -- [--out W/opening.blend]

Beats (SCRIPT.md, 1. THE RAID): establishing wide of the sleeping farm; Anon sits up on the camp bed; Michi:
"You were out for nine hours."; Mensa, not turning, at the sliding chart: "It's a dead-cat bounce..."; Slerf in the
hammock: "...Capitu... what?" - then the alarm (the raid's frame 0 continues from here).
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
import cine  # noqa: E402
import opening  # noqa: E402
import sets3  # noqa: E402
import shots_raid  # noqa: E402  (film_frames, room fit)

ARGS = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
W = os.environ.get('W', os.path.expanduser('~/mx_work'))
OUT = ARGS[ARGS.index('--out') + 1] if '--out' in ARGS else os.path.join(W, 'opening.blend')
EDL = os.path.join(HERE, 'edl_opening.json')
VO = json.load(open(os.path.join(HERE, 'pack', 'vo', 'vo.json')))

# ---------------------------------------------------------------- timeline (scene seconds)
T_WAKE = 2.5                                  # Anon starts to stir
T_M30 = 4.6                                   # Michi's line as he sits up
T_N30 = T_M30 + VO['m30']['dur'] + 0.35
T_S30 = T_N30 + VO['n30']['dur'] + 0.4
T_END = T_S30 + VO['s30']['dur'] + 0.6        # the alarm: cut to the raid

# ---------------------------------------------------------------- build
F = opening.build()
info = sets3.build_server_farm()
sets3.dress_server_farm(info)
sets3.light_server_farm(info)
opening.place(F, info)
fighters = [v for k, v in F.items() if not k.startswith('_')]
choreo.solve(fighters, 0.0, T_END + 0.5, report=False)
opening.fit_seat(F, info)
opening.settle_hammock(F, info)
mensa, slerf = F['_staged']
sc = bpy.context.scene
sc.frame_start, sc.frame_end = 1, int((T_END + 0.5) * 30) + 1
sc.render.fps = 30
sc.render.engine = 'CYCLES'
sc.cycles.device = 'CPU'
for rig, nm in ((F['anon'].arm, 'anon'), (F['michi'].arm, 'michi'), (mensa.arm, 'mensa'), (slerf.arm, 'slerf')):
    rig['actor'] = nm

# ---------------------------------------------------------------- tracks
tracks = {}
for fr in range(sc.frame_start, sc.frame_end + 1):
    sc.frame_set(fr)
    for nm, rig in (('anon', F['anon'].arm), ('michi', F['michi'].arm), ('mensa', mensa.arm), ('slerf', slerf.arm)):
        hips = rig.matrix_world @ rig.pose.bones[choreo.PRE + 'Hips'].head
        pb = rig.pose.bones
        if choreo.PRE + 'LeftArm' in pb and choreo.PRE + 'RightArm' in pb:
            lr = rig.matrix_world.to_3x3() @ (pb[choreo.PRE + 'LeftArm'].head - pb[choreo.PRE + 'RightArm'].head)
            fwd = lr.cross(Vector((0, 0, 1)))
        else:                                     # four-legged / staged rigs: the object's facing (-Y)
            fwd = rig.matrix_world.to_3x3() @ Vector((0, -1, 0))
        fwd.z = 0
        h = math.degrees(math.atan2(fwd.x, fwd.y)) if fwd.length > 1e-4 else 0.0
        floor = 0.0 if nm in ('michi', 'mensa') else (hips.z - 0.3)
        tracks.setdefault(nm, []).append([hips.x, hips.y, floor, h])

# ---------------------------------------------------------------- shots
S = shots_raid.S
bed, chair, desk, hm = info['bed'], info['chair'], info['desk'], info['hammock']
SHOTS = [
    S('anon', 0.0, T_WAKE, cam_at=(9.0, -6.6, 2.6), cam_at1=(8.3, -6.0, 2.4), look_at=(0.0, 1.0, 1.2), lens=22,
      fstop=8.0),                                                         # the farm at dawn: shafts, blue LEDs
    S('anon', T_WAKE, T_M30, cam_at=(2.5, 3.3, 1.1), look_at=(bed.x, bed.y, 0.85), lens=40, fstop=2.2),   # he stirs
    S('anon', T_M30 - 0.15, T_N30 - 0.2, cam_at=(2.3, -1.5, 1.0), look_at=(1.5, 1.1, 0.85), lens=32,
      fstop=2.8),                       # side two-shot: Michi's line as he sits up facing her (the old over-the-
                                        # shoulder camera stood 1.3 m behind her: her head filled half the frame)
    S('mensa', T_N30 - 0.2, T_S30 - 0.25, cam_at=(desk.x + 1.3, desk.y - 0.9, 1.05), look_at=(desk.x - 0.3, desk.y - 1.55, 0.85),
      lens=45, fstop=2.8),            # three-quarter front across the desk: his face in the monitor glow, the desk
                                      # and screens hide his four-legged body (from behind it read as a head on a table)
    S('slerf', T_S30 - 0.25, T_END, cam_at=(hm.x + 3.1, hm.y, 2.7), look_at=(hm.x, hm.y, hm.z + 0.55), lens=32,
      fstop=2.8),                                                         # "...Capitu... what?"
]
cine.EYES.update({'anon': 1.24, 'michi': 1.30, 'mensa': 1.42, 'slerf': 1.30})
cine.FRAME_SCALE = 1.0
sc.render.resolution_x, sc.render.resolution_y = 1920, 1080
shots = [dict(s, cam=dict(s['cam'], subject=s['subject'])) for s in SHOTS]
frames = shots_raid.film_frames(shots)
cues = [dict(id=i, t=t) for i, t in (('m30', T_M30), ('n30', T_N30), ('s30', T_S30))]
json.dump(dict(fps=24, scene_fps=30, shots=shots, frames=frames, tracks=tracks, eyes=dict(cine.EYES),
               frame_scale=1.0, cues=cues, t_end=T_END), open(EDL, 'w'))
print('EDL', EDL, 'film frames', len(frames), '(%.1f s)' % (len(frames) / 24), 'alarm at', round(T_END, 2))
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
print('SAVED', OUT)
