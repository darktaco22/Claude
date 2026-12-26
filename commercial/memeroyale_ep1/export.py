"""blender -b --factory-startup -P export.py : mesh (rest pose, metres, uv) and texture of every cast member -> $EP/mesh, $EP/tex."""
import json
import os
import sys
import bpy
import numpy as np
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))] + [os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', d) for d in ('memeroyale_song/video', 'tools', 'memeroyale_anime')]
import kit as K
from cast import CAST
EP = os.environ.get('EP', '/root/ep1')
for uid in CAST:
    K.scene(1, (64, 64))
    a = K.Actor(uid, uid)
    bpy.context.view_layer.update()
    co, tri, uv, base, tid = [], [], [], 0, []
    for mi, o in enumerate(a.meshes):
        me = o.data
        n = len(me.vertices)
        c = np.empty(n * 3)
        me.vertices.foreach_get('co', c)
        M = np.array(a.lean.matrix_world.inverted() @ o.matrix_world)
        c = c.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]
        me.calc_loop_triangles()
        t = np.empty(len(me.loop_triangles) * 3, int)
        l = np.empty(len(me.loop_triangles) * 3, int)
        me.loop_triangles.foreach_get('vertices', t)
        me.loop_triangles.foreach_get('loops', l)
        u = np.empty(len(me.loops) * 2)
        if me.uv_layers:
            me.uv_layers[0].data.foreach_get('uv', u)
        co.append(c)
        tri.append(t.reshape(-1, 3) + base)
        uv.append(u.reshape(-1, 2)[l].reshape(-1, 3, 2))
        tid.append(np.full(len(t) // 3, mi))
        base += n
    info = []
    for i, o in enumerate(a.meshes):                         # one entry a mesh: its colour picture, or a flat colour
        m = o.data.materials[0] if o.data.materials else None
        bs = next((n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None) if m and m.use_nodes else None
        img, col = None, (.6, .6, .6)
        if bs:
            col = tuple(bs.inputs['Base Color'].default_value)[:3]
            for nm in ('Base Color', 'Emission Color'):
                k = bs.inputs[nm].links
                q = [k[0].from_node] if k else []
                while q:
                    n = q.pop()
                    if n.type == 'TEX_IMAGE' and n.image:
                        img = img or n.image
                    q += [l.from_node for x in n.inputs for l in x.links]
        if img:
            img.filepath_raw = f'{EP}/tex/{uid}_{i}.png'
            img.file_format = 'PNG'
            img.save()
        info.append(dict(name=o.name, img=bool(img), col=col, n=len(o.data.vertices)))
    json.dump(info, open(f'{EP}/mesh/{uid}.json', 'w'))
    np.savez_compressed(f'{EP}/mesh/{uid}.npz', co=np.concatenate(co), tri=np.concatenate(tri), tuv=np.concatenate(uv), tid=np.concatenate(tid))
    print('EXPORT', uid, info, 'x', np.abs(C[:, 0]).max().round(2) if (C := np.concatenate(co)) is not None else 0, 'z', C[:, 2].max().round(2), flush=True)
