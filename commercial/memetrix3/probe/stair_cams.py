import bpy, json, sys
from mathutils import Vector
E = json.load(open('/home/user/dep/commercial/memetrix3/edl_stairfight.json'))
sc = bpy.context.scene
dg = bpy.context.evaluated_depsgraph_get
bears = [o for o in bpy.data.objects if o.type == 'MESH' and o.parent is not None and o.parent.get('bear')]
print('CP bears', len(bears))
posts = sorted({(round(o.matrix_world.translation.x,1), round(o.matrix_world.translation.y,1)) for o in bpy.data.objects if 'ElectricPost' in o.name and o.parent is None or o.name.startswith('ElectricPost') and o.name.endswith('_root')})
print('CP posts', posts[:20])
C = {
 4: [((-4.3,-37.6,4.2),(-0.9,-40.9,1.6)), ((-4.8,-38.6,3.6),(-0.9,-40.9,1.6))],
 5: [((-0.5,-34.0,0.7),(-5.9,-36.6,1.3)), ((-5.5,-31.0,1.2),(-5.5,-36.6,1.2)), ((-5.5,-33.0,3.2),(-5.5,-36.6,1.0)), ((-1.8,-33.2,2.6),(-5.5,-36.6,1.1))],
 3: [((2.0,-37.8,0.9),(-5.5,-36.6,1.4)), ((-5.5,-31.0,1.2),(-5.5,-36.6,1.2)), ((-5.5,-33.0,3.2),(-5.5,-36.6,1.0))],
}
def target_vis(cam, tgt):
    d = (Vector(tgt) - Vector(cam)); L = d.length
    hit, loc, n, i, ob, m = sc.ray_cast(dg(), Vector(cam), d.normalized(), distance=L - 0.4)
    return None if not hit else ob.name
for si, cands in C.items():
    s = E['shots'][si]
    frs = [int(t*30)+1 for (k, u, t) in [tuple(x) for x in E['frames']] if k == si][::3]
    for cam, tgt in cands:
        mind, blocked = 99.0, {}
        for f in frs:
            sc.frame_set(f)
            for b in bears:
                if b.hide_render: continue
                bb = [b.matrix_world @ Vector(c) for c in b.bound_box]
                lo = Vector([min(v[i] for v in bb) for i in range(3)]); hi = Vector([max(v[i] for v in bb) for i in range(3)])
                q = Vector([min(max(cam[i], lo[i]), hi[i]) for i in range(3)])
                mind = min(mind, (q - Vector(cam)).length)
            nm = target_vis(cam, tgt)
            if nm: blocked[nm] = blocked.get(nm, 0) + 1
        print('CP shot', si, cam, '-> min bear bbox dist %.2f' % mind, 'blocked', dict(sorted(blocked.items(), key=lambda x: -x[1])[:4]), 'of', len(frs))
