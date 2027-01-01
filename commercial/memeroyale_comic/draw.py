"""blender -b -P draw.py -- OUTDIR i n [name ...] : every drawing of board.DRAW that this part (i of n) has to make. Skips what is there."""
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import board as B  # noqa: E402
import gink as G  # noqa: E402
from gink import A, E, bpy, poses  # noqa: E402

av = sys.argv[sys.argv.index('--') + 1:]
out, part, parts, want = av[0], int(av[1]), int(av[2]), av[3:]
os.makedirs(out, exist_ok=True)
S = float(os.environ.get('SCALE', 1))
J = [(k, d) for k, d in B.DRAW.items() if (not want or any(k.startswith(w) for w in want))]
J = [j for j in J[part::parts] if not os.path.exists(f'{out}/{j[0]}.json')]
groups = {}
for k, d in J:
    groups.setdefault((d.get('set'), d.get('who')), []).append((k, d))
for (st, who), L in groups.items():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    res0 = [int(v * S) // 2 * 2 for v in L[0][1]['res']]
    sc = G.scene(res0)
    sets = []
    if st:
        import sets as SETS
        SETS.build(E, *st)
        sets = [o for o in bpy.data.objects if o.type == 'MESH' and not o.name.startswith(('sky', 'road')) and len(o.data.polygons) < 60000]
    t = None
    if who:
        t = E.Toon(who, (0, 0, 0), 180, L[0][1].get('scale', 1.0), face=L[0][1].get('face'), idm=1)
        for o in t.meshes:
            G.proxy(o, **B.PROXY.get(who, {}))
        open_ = A.clip_pose
    fl = None
    if who and not st:                                         # catches the shadow under the feet, nothing else
        import mathutils  # noqa: F401
        me = bpy.data.meshes.new('floor')
        me.from_pydata([(-40, -40, 0), (40, -40, 0), (40, 40, 0), (-40, 40, 0)], [], [(0, 1, 2, 3)])
        fl = E.K.link(bpy.data.objects.new('floor', me))
        me.materials.append(A.paint('floor', '808080', 20))
    g = G.pencil(crease=120 if st else 100, sets=sets)
    for k, d in L:
        t0 = time.time()
        res = [int(v * S) // 2 * 2 for v in d['res']]
        sc.render.resolution_x, sc.render.resolution_y = res
        A.sun(*d['sun'])
        if t:
            q = d['pose']
            q = dict(poses.POSES[who][q]) if isinstance(q, str) else dict(q)
            if d.get('face'):
                t.face(d['face'])
            p = A.key(t, q['clip'][0], q['clip'][1], q.get('aims', ()), q.get('hips', (0, 0, 0)), q.get('turn'))
            for b, v in {**(q.get('big') or {}), **d.get('big', {})}.items():
                if A.PRE + b in p:
                    l, r = p[A.PRE + b][:2]
                    p[A.PRE + b] = (l, r, v if isinstance(v, tuple) else (v,) * 3)
            A.put(t, p)
            A.place(t, d.get('pos', (0, 0, 0)), d.get('h', 180), d.get('pitch', 0), d.get('roll', 0))
            if fl:
                fl.hide_render = not d.get('floor')
        c = d['cam']
        G.look(c[0], c[1], c[2], c[3] if len(c) > 3 else 0)
        n = G.shoot(f'{out}/{k}', g, res, dict(rect=d.get('rect')))
        print('DREW', k, n, round(time.time() - t0, 1), flush=True)
