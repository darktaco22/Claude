"""Render a set's frames: blender -b set_X.blend -P render_frames.py   (env FRAMES=dir, DEADLINE=epoch seconds,
PART=k/n for the k-th of n equal chunks of the set's frames)
Skips frames whose PNG is newer than the .blend (so a rebuilt set re-renders its frames, a resumed job does not).
Stops cleanly with exit 3 before DEADLINE so a tracked 2-hour job can be relaunched (CLAUDE.md)."""
import os
import time

import bpy

sc = bpy.context.scene
out = os.environ['FRAMES']
deadline = float(os.environ.get('DEADLINE', '0') or 0)
blend_t = os.path.getmtime(bpy.data.filepath)
frames = [int(x) for x in sc['frames'].split()]
part = os.environ.get('PART', '')
if part:
    k, n = (int(v) for v in part.split('/'))
    frames = frames[(k - 1) * len(frames) // n: k * len(frames) // n]
todo = [f for f in frames if not (os.path.exists(f'{out}/f_{f:04d}.png') and os.path.getmtime(f'{out}/f_{f:04d}.png') > blend_t)]
print('TODO', sc['set_name'], len(todo), 'of', len(frames), flush=True)
last = 0.0
for f in todo:
    if deadline and time.time() + 1.5 * last > deadline:
        print('BUDGET-STOP', flush=True)
        os._exit(3)
    t = time.time()
    sc.frame_set(f)
    sc.render.filepath = f'{out}/f_{f:04d}.png'
    bpy.ops.render.render(write_still=True)
    last = time.time() - t
    print('DONE', f, f'{last:.1f}s', flush=True)
