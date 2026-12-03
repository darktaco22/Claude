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
 4: [((1.9,-38.2,1.5),(-1.3,-41.2,1.4)), ((1.9,-38.2,3.1),(-1.3,-41.2,1.2)), ((-0.6,-36.2,3.0),(-1.3,-41.2,1.3)), ((-3.3,-38.6,3.0),(-1.2,-41.0,1.3)), ((-3.6,-42.6,0.9),(-0.9,-40.7,1.6))],
 7: [((3.0,-36.0,1.0),(-14,-36.6,5)), ((6.0,-38.5,1.2),(-14,-36.6,6.0))],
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
