"""THE MEMETRIX III, sequence 2: Swordcat holds the rear car alone (film ~1:08-1:14). W/sword.blend + edl_sword.json.

    blender -b -P scene3_sword.py

The same treadmill world as the roof fight (sets3.build_maglev_run, roof at z = 0). Shots: a wide from behind him
with the bots coming up the tail of the train, "Still. Here.", then the cuts - each one ramped into slow motion with
a hit-stop on the cut frame (the script's "slow-motion blade arcs"), alternating sides.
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
import sets3  # noqa: E402
import shots_raid  # noqa: E402
import swordcat  # noqa: E402

W = os.environ.get('W', os.path.expanduser('~/mx_work'))
OUT = os.path.join(W, 'sword.blend')
EDL = os.path.join(HERE, 'edl_sword.json')
VO = json.load(open(os.path.join(HERE, 'pack', 'vo', 'vo.json')))

D = swordcat.build()
F = D['fighters']
choreo.solve(F, 0.0, D['t1'], report=False, **D['solve'])
info = sets3.build_maglev_run(origin=(0, 0, -3.22), f0=1, f1=int(D['t1'] * 30) + 30)
cuts = swordcat.post(F)
sets3.rail_sparks(info, 1, int(D['t1'] * 30) + 1)
sc = bpy.context.scene
sc.frame_start, sc.frame_end = 1, int(D['t1'] * 30) + 1
sc.render.fps = 30
sc.render.engine = 'CYCLES'
sc.cycles.device = 'CPU'
sc.render.use_motion_blur = True
sc.render.motion_blur_shutter = 0.5
F[0].arm['actor'] = 'swordcat'
tracks = {'swordcat': []}
for fr in range(sc.frame_start, sc.frame_end + 1):
    sc.frame_set(fr)
    h = F[0].arm.matrix_world @ F[0].arm.pose.bones[choreo.PRE + 'Hips'].head
    tracks['swordcat'].append([h.x, h.y, 0.0, 0.0])

S = shots_raid.S
shots_raid._in_bear.meshes = [o for o in bpy.data.objects if o.type == 'MESH' and o.parent is not None
                              and o.parent.get('bear')]


def pick_cam(side, t0, t1, mid):
    """The cut camera: of a few spots round him (both sides), the one no bear comes within 0.9 m of and where the
    fewest frames have a bear between the lens and Swordcat (the bears charge down the car's axis, past the old
    fixed spot, and filled the frame with fur)."""
    from mathutils import Vector
    spots = [(2.4, -1.4, 1.1), (2.6, 0.6, 1.3), (2.0, 2.2, 1.6), (3.0, -0.4, 1.9), (1.6, -2.6, 2.2),
             (3.4, 1.6, 1.4), (3.2, -2.0, 1.6), (2.6, 3.2, 1.8)]
    best = None
    for sd in (side, -side):
        for dx, dy, z in spots:
            pos = Vector((sd * dx, AT[1] + dy, z))
            bad = near = 0
            n = 0
            for fr in range(int(t0 * 30) + 1, int(t1 * 30) + 2, 2):
                sc.frame_set(fr)
                n += 1
                if shots_raid._in_bear(sc, pos, margin=1.8):     # a 2 m bear nearer than ~1.8 m fills a 32-40 mm frame
                    near += 1
                dg = bpy.context.evaluated_depsgraph_get()
                pb = F[0].arm.pose.bones
                for tgt in (F[0].arm.matrix_world @ pb[choreo.PRE + 'Head'].head,
                            F[0].arm.matrix_world @ pb[choreo.PRE + 'Hips'].head, Vector(mid)):
                    d = tgt - pos
                    hit = sc.ray_cast(dg, pos, d.normalized(), distance=max(0.0, d.length - 0.3))
                    if hit[0] and hit[4].parent is not None and hit[4].parent.get('bear'):
                        bad += 1
            score = near * 10 + bad / max(1, 3 * n) + 0.02 * (pos.xy - Vector(AT)).length   # tie-break: closer to him
            if best is None or score < best[0]:
                best = (score, tuple(pos))
    print('CUTCAM', best)
    return best[1]


c0 = cuts[0][1] / 30.0
T_LINE = max(0.3, c0 - 0.4 - VO['w30']['dur'] - 0.3)
AT = swordcat.AT
shots = [S('swordcat', 0.0, T_LINE, cam_at=(1.3, AT[1] + 3.2, 1.6), look_at=(0.0, AT[1] - 6.0, 0.8), lens=26,
           fstop=5.6),                                                    # over his shoulder: they come up the tail
         S('swordcat', T_LINE, c0 - 0.4, cam_at=(-1.2, AT[1] - 2.2, 0.45), lens=40, fstop=2.0)]   # "Still. Here."
for k, (model, fr, mid, root, mesh, halves) in enumerate(cuts):
    t = fr / 30.0
    t_end = (cuts[k + 1][1] / 30.0 - 0.4) if k + 1 < len(cuts) else D['t1'] - 0.2
    side = 1 if k % 2 == 0 else -1
    big = k in (0, len(cuts) - 1)                     # deep slow motion on the first and last cut only
    t_end = min(t_end, t + (0.9 if big else 0.45))
    t0 = t - (0.4 if big else 0.25)
    shots.append(S('swordcat', t0, t_end, cam_at=pick_cam(side, t0, t_end, mid), look_at=tuple(mid), lens=38,
                   fstop=2.8, slow=[(t, 0.2 if big else 0.55, 0.35 if big else 0.15)], hold=[t]))
cine.EYES.update({'swordcat': 1.25})
sc.render.resolution_x, sc.render.resolution_y = 1920, 1080
shots = [dict(s, cam=dict(s['cam'], subject=s['subject'])) for s in shots]
frames = shots_raid.film_frames(shots)
json.dump(dict(fps=24, scene_fps=30, shots=shots, frames=frames, tracks=tracks, eyes=dict(cine.EYES), frame_scale=1.0,
               cues=[dict(id='w30', t=T_LINE + 0.2)],
               hits={'cut%d' % k: c[1] / 30.0 for k, c in enumerate(cuts)}), open(EDL, 'w'))
print('EDL', EDL, 'film frames', len(frames), '(%.1f s)' % (len(frames) / 24))
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
print('SAVED', OUT)
