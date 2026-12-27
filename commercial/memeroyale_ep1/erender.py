"""blender -b --factory-startup -P erender.py -- SHOT[,SHOT...]|all [f0 f1 step] : plates of the shots -> $EP/$LAY/<shot>/<drawing>_{c,m}.png + .json
One render a drawing (Shot.hold); the camera between drawings is done in the comp. Finished drawings are skipped. Stops cleanly at RENDER_BUDGET (exit 3).
PART=i/n takes every n-th shot, so two processes share the film."""
import json
import os
import subprocess
import sys
import time
import traceback
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import bpy
import numpy as np
from mathutils import Matrix, Vector
import core
import ekit as E
import sets
A, K, EP = E.A, E.K, E.EP
argv = sys.argv[sys.argv.index('--') + 1:]
T0, BUDGET = time.time(), float(os.environ.get('RENDER_BUDGET', 6600))
LAY = os.environ.get('LAY', 'lay')
RES = tuple(int(x) for x in os.environ.get('RES', '2560x1440').split('x'))
core.load()
names = [q for q in core.ORDER + core.EXTRA if getattr(core.SHOTS[q], 'plates', True)] if argv[0] == 'all' else argv[0].split(',')
if 'PART' in os.environ:                 # long shots first, dealt out evenly
    i, n = map(int, os.environ['PART'].split('/'))
    names.sort(key=lambda s: -len({core.SHOTS[s]().hold(q) for q in range(core.SHOTS[s].n)}))
    names = names[i::n]
env = dict(os.environ)
P = subprocess.Popen(['/usr/local/bin/python3', HERE + '/ecel.py'], stdin=subprocess.PIPE, text=True)
fail = 0


def done(rc):
    P.stdin.close()
    P.wait()
    sys.exit(rc)


for nm in names:
    S = core.make(nm)
    fr = (int(argv[1]), int(argv[2]), int(argv[3]) if len(argv) > 3 else 1) if len(argv) > 2 else (0, S.n, 1)
    out = f'{EP}/{LAY}/{nm}'
    os.makedirs(out, exist_ok=True)
    fs = sorted({S.hold(q) for q in range(fr[0], min(fr[1], S.n), fr[2])})
    if os.environ.get('STILL'):                               # animatic: that many drawings, spread over the shot
        fs = core.stills(nm, int(os.environ['STILL']))
    fs = [f for f in fs if os.environ.get('FRESH') or not os.path.exists(f'{out}/{f:04d}.json')]
    if not fs:
        continue
    try:
        t1 = time.time()
        K.ACTORS.clear()
        sc = A.scene(RES)
        lt = dict(S.lt, ink=S.ink)
        d = A.sun(*lt['sun'])
        sets.build(E, S.set, lt['look'], **S.setk)
        for o in bpy.data.objects:                            # house fronts never block the key light
            if not S.SETSHADOW or o.name.split('.')[0] in ('b0', 'b1', 'b2', 'b3', 'shops', 'roofs') or o.name.startswith('sky'):
                o.visible_shadow = False
        rigs = [E.Rig(p, i) for i, p in enumerate(S.cast())]
        S.rigs = {r.name: r for r in rigs}
        S.prep(E)
        cam = K.link(bpy.data.objects.new('cam', bpy.data.cameras.new('cam')))
        cam.data.clip_start, cam.data.clip_end = getattr(S, 'NEAR', .05), 6000
        sc.camera = cam
        lt = {k: v for k, v in lt.items() if k not in ('look', 'sky')}
        t2 = time.time()
        for n in fs:
            if time.time() - T0 > BUDGET:
                print('RELAUNCH')
                done(3)
            for r in rigs:
                r.pose(n)
            S.move(E, n)
            bpy.context.view_layer.update()
            J = dict(joints={r.name: r.joints() for r in rigs}, eyes={r.name: r.eyes() for r in rigs})
            mt = S.mount(n)
            c = S.cam(n) if mt is None else mt(S, n, n - S.seg(n)[1], J['joints'])
            if mt is not None:
                c = J['cam'] = {k: (float(v) if np.isscalar(v) else [float(q) for q in v]) for k, v in c.items()}
            M = Matrix(core.lookat(c['loc'], c['look'], c.get('roll', 0)).tolist()).to_4x4()
            M.translation = c['loc']
            cam.matrix_world = M
            cam.data.lens = c['lens'] / core.OVER
            bpy.context.view_layer.update()
            hid = {}                                            # eyes something stands in front of (a glow is drawn on top, it must know)
            dg = bpy.context.evaluated_depsgraph_get()
            o = Vector(c['loc'])
            for w, e in J['eyes'].items():
                if e and w[0] in 'wv' and w[1:].isdigit():
                    for i in (0, 1):
                        v = Vector(e[i]) - o
                        d_ = v.length
                        if d_ > .4:
                            hid.setdefault(w, []).append(int(sc.ray_cast(dg, o, v / d_, distance=d_ - .16)[0]))
                        else:
                            hid.setdefault(w, []).append(0)
            J['hid'] = hid
            A.shade_all()
            sc.render.filepath = f'{out}/{n:04d}.exr'
            bpy.ops.render.render(write_still=True)
            json.dump(J, open(f'{out}/{n:04d}.jtmp', 'w'))
            P.stdin.write(f'{out}/{n:04d}\t{json.dumps(dict(sun=list(d), k=lt))}\n')
            P.stdin.flush()
        print('SHOT', nm, len(fs), 'drawings', round(t2 - t1, 1), 's build', round((time.time() - t2) / len(fs), 2), 's each', flush=True)
    except Exception:
        fail = 1
        print('FAIL', nm)
        traceback.print_exc()
done(fail)
