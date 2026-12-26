"""blender -b -P render.py -- SHOT [f0 f1 [step]] : film frames of one shot -> $ANI/lay/<shot>/<frame>_{c,m}.png + .json (camera, joints).
One render per drawing (Shot.hold): characters and camera change together on twos, threes or longer holds, as anime does. Finished frames are skipped, so a stopped run just starts again."""
import json
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import bpy
import akit as A
import kit as K
import shots
import stage
argv = sys.argv[sys.argv.index('--') + 1:]
nm = argv[0]
T0, BUDGET = time.time(), float(os.environ.get('RENDER_BUDGET', 6600))
S = shots.make(nm)
f0, f1, step = (int(argv[1]), int(argv[2]), int(argv[3]) if len(argv) > 3 else 1) if len(argv) > 2 else (0, S.n, 1)
out = f'{A.W}/{os.environ.get("LAY", "lay")}/{nm}'
os.makedirs(out, exist_ok=True)
sc = A.scene(tuple(int(x) for x in os.environ['RES'].split('x')) if 'RES' in os.environ else A.RES)
A.sun(150, 38)
if S.set_:
    stage.build()
S.setup(A)
import cine
P = subprocess.Popen(['/usr/local/bin/python3', HERE + '/cel.py', out, json.dumps(list(sc['sun'])), json.dumps({str(k): v for k, v in S.lookd.items()})], stdin=subprocess.PIPE, text=True)
notes = set()
for n in sorted({S.hold(q) for q in range(f0, min(f1, S.n), step)}):
    if os.path.exists(f'{out}/{n:04d}.json'):
        continue
    if time.time() - T0 > BUDGET:
        P.stdin.close(); P.wait()
        print('RELAUNCH'); sys.exit(3)
    S.pose(n)
    bpy.context.view_layer.update()
    c = S.cam(n)
    cam = A.camera(c['loc'], c['look'], c['lens'], c.get('roll', 0))
    bpy.context.view_layer.update()
    A.shade_all()
    J = dict(M=[list(r) for r in cam.matrix_world.to_3x3()], loc=list(cam.location), lens=cam.data.lens, joints={})
    for k, a in K.ACTORS.items():
        J['joints'][k] = {b.name.split(':')[1]: [list(a.arm.matrix_world @ b.head), list(a.arm.matrix_world @ b.tail)] for b in a.arm.pose.bones}
    if n % 6 == 0:                                                    # the camera must never look at its subject through something
        from mathutils import Vector
        h = cine.blocker(sc, cam.location.copy(), Vector(c['look']), skip=tuple(K.ACTORS))
        if h is not None:
            notes.add(f'{nm}: {h.name} stands between camera and look point')
    sc.render.filepath = f'{out}/{n:04d}.exr'
    bpy.ops.render.render(write_still=True)
    json.dump(J, open(f'{out}/{n:04d}.jtmp', 'w'))
    P.stdin.write(f'{n:04d}\n')
    P.stdin.flush()
P.stdin.close()
rc = P.wait()
for x in notes:
    print('NOTE', x)
print('DONE', nm, 'painter', rc, round(time.time() - T0, 1), 's')
sys.exit(1 if rc else 0)
