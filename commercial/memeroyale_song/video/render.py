"""Build shots in memory and render them.
    blender -b --factory-startup -P render.py -- OUTDIR IDS [--stills] [--pct 100] [--samples N] [--part k/n]
IDS: comma list or 'all'. --stills: first / middle / last frame only. Writes f_####.exr (colour + subject mask); frames
that exist are skipped. DEADLINE (epoch s) in the environment: stop cleanly with exit 3 before it."""
import os
import sys
import time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit as K
import reg
import bpy

av = sys.argv[sys.argv.index('--') + 1:]
out, ids = av[0], av[1]
opt = lambda k, d=None: av[av.index(k) + 1] if k in av else d
stills, pct, spp = '--stills' in av, int(opt('--pct', 100)), int(opt('--samples', 0))
dl = float(os.environ.get('DEADLINE', 0) or 0)
os.makedirs(out, exist_ok=True)
todo = [s for s in reg.all_shots() if ids == 'all' or s.id in ids.split(',')]
last = 0
for s in todo:
    fr = [s.f0 + 2, (s.f0 + s.f1) // 2, s.f1 - 1] if stills else list(range(s.f0, s.f1 + 1))
    if '--mid' in av:
        fr = [(s.f0 + s.f1) // 2]
    if '--ends' in av:
        fr = [s.f0 + 1, s.f1 - 1]
    if '--step' in av:
        fr = list(range(s.f0, s.f1 + 1))[::int(opt('--step'))]
    if '--part' in av:
        k, n = map(int, opt('--part').split('/'))
        fr = fr[(k - 1) * len(fr) // n: k * len(fr) // n]
    if '--frames' in av:                              # e.g. --frames 1-300,900-960
        want = [tuple(map(int, q.split('-'))) for q in opt('--frames').split(',')]
        fr = [f for f in fr if any(a <= f <= b for a, b in want)]
    fr = [f for f in fr if not os.path.exists(f'{out}/f_{f:04d}.exr') and not (os.environ.get('PACKED') and os.path.exists(f"{os.environ['PACKED']}/f_{f:04d}.jpg"))]
    if not fr:
        continue
    t = time.time()
    try:
        sc = K.scene(spp or s.samples, (1600, 900))
        sc.render.use_persistent_data = not s.mb      # Embree segfaults when blurred geometry is kept between frames (w15)
        sc.render.resolution_percentage = pct
        sc.frame_start, sc.frame_end = s.f0 - 200, s.f1 + 200
        cam = s.fn(s)
        cam['id'] = s.id
        K.camera(cam, s.f0, s.f1, s.shake)
    except Exception:
        import traceback
        traceback.print_exc()
        print('BUILD-FAIL', s.id, flush=True)
        if not stills:
            os._exit(9)
        continue
    print('BUILT', s.id, f'{time.time() - t:.1f}s', len(fr), 'frames', flush=True)
    for f in fr:
        if dl and time.time() + 1.6 * last > dl:
            print('BUDGET-STOP', flush=True)
            os._exit(3)
        t = time.time()
        sc.render.use_motion_blur = s.mb and f > s.f0          # never across a cut
        sc.frame_set(f)
        tmp = f'{out}/tmp_{f:04d}.exr'
        sc.render.filepath = tmp
        bpy.ops.render.render(write_still=True)
        os.replace(tmp, f'{out}/f_{f:04d}.exr')
        last = time.time() - t
        print('DONE', s.id, f, f'{last:.1f}s', flush=True)
print('RENDER-OK', flush=True)
