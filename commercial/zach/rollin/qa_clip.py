"""Clipping check: does any vertex of a person (skin, clothes) sit inside a solid prop (chair, car seat)?

    import qa_clip
    rows = qa_clip.check(person_objs, solid_objs, tol=0.004)   # at the current frame
    qa_clip.report(rows)

For each solid, the evaluated mesh goes into a BVH; a person vertex counts as inside when its nearest point on the
solid has the outward normal pointing away from it (dot < 0) and it is deeper than tol. Fine for the closed,
mostly convex parts we build (bevelled boxes, cylinders, cushions). Sitting contact (a few mm into a cushion) is
allowed by tol."""
import bpy
from mathutils.bvhtree import BVHTree


def _world_mesh(obj, dg):
    ev = obj.evaluated_get(dg)
    me = ev.to_mesh()
    mw = ev.matrix_world
    verts = [mw @ v.co for v in me.vertices]
    polys = [tuple(p.vertices) for p in me.polygons]
    ev.to_mesh_clear()
    return verts, polys


def check(person, solids, tol=0.004, region=None):
    dg = bpy.context.evaluated_depsgraph_get()
    pv = []
    for o in person:
        v, _ = _world_mesh(o, dg)
        pv += [(o.name, x) for x in v]
    rows = []
    for s in solids:
        sv, sp = _world_mesh(s, dg)
        if not sp:
            continue
        bvh = BVHTree.FromPolygons(sv, sp)
        lo = [min(c[i] for c in sv) - 0.05 for i in range(3)]
        hi = [max(c[i] for c in sv) + 0.05 for i in range(3)]
        hits = {}
        for name, x in pv:
            if not all(lo[i] <= x[i] <= hi[i] for i in range(3)):
                continue
            loc, n, _, d = bvh.find_nearest(x)
            if loc is None:
                continue
            if (x - loc).dot(n) < 0 and d > tol:
                h = hits.setdefault(name, [0, 0.0, None])
                h[0] += 1
                if d > h[1]:
                    h[1], h[2] = d, x.copy()
        for name, (cnt, depth, at) in hits.items():
            rows.append({'solid': s.name, 'person': name, 'verts': cnt, 'depth_cm': round(depth * 100, 1),
                         'at': tuple(round(c, 3) for c in at)})
    return sorted(rows, key=lambda r: -r['depth_cm'])


def report(rows, label=''):
    if not rows:
        print(f'CLIP {label}: clean')
        return
    for r in rows:
        print(f"CLIP {label}: {r['person']} inside {r['solid']}: {r['verts']} verts, {r['depth_cm']} cm deep at {r['at']}")
