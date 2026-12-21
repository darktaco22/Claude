"""Animatic stills (Dead Man Rollin): blender -b SET.blend -P stills.py -- OUTDIR [samples] [percent] [which]
which: 'sme' (start/middle/end of every shot, default), 'm' (middles) or a comma list of frames."""
import os
import sys
import time

import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import edl  # noqa: E402

a = sys.argv[sys.argv.index('--') + 1:]
out = a[0]
samples = int(a[1]) if len(a) > 1 else 8
pct = int(a[2]) if len(a) > 2 else 50
which = a[3] if len(a) > 3 else 'sme'
sc = bpy.context.scene
sc.cycles.samples = samples
sc.render.resolution_percentage = pct
os.makedirs(out, exist_ok=True)
frames = []
if which in ('sme', 'm'):
    for s in edl.SHOTS:
        if s['set'] != sc.get('set_name'):
            continue
        fs = [(s['f0'] + s['f1']) // 2] if which == 'm' else [s['f0'] + 1, (s['f0'] + s['f1']) // 2, s['f1'] - 1]
        frames += [(s['id'], f) for f in fs]
else:
    for f in map(int, which.split(',')):
        sid = next(s['id'] for s in edl.SHOTS if s['f0'] <= f <= s['f1'])
        frames.append((sid, f))
for sid, f in frames:
    t = time.time()
    sc.frame_set(f)
    sc.render.filepath = f'{out}/{sid}_{f:04d}.png'
    bpy.ops.render.render(write_still=True)
    print('STILL', sid, f, f'{time.time() - t:.1f}s', flush=True)
