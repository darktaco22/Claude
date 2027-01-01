"""Blender side of the living comic: real Grease Pencil strokes (Line Art modifier) of the posed 3D scene, plus flat data layers for the paint.
rig() -> ink() -> shoot(path): path.exr (colour, normals, ids, depth, sun) and path.json (strokes in picture pixels: layer, points, depth, which character)."""
import json
import os
import sys

import bpy
import numpy as np
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
for p in (HERE, HERE + '/../memeroyale_ep1', HERE + '/../memeroyale_anime'):
    if p not in sys.path:
        sys.path.insert(0, p)
import ekit as E  # noqa: E402
import poses  # noqa: E402
A, K = E.A, E.K
LAYERS = dict(sil=dict(use_contour=True), crease=dict(use_crease=True, use_intersection=True, use_material=False))


def proxy(o, sub=1, smooth=4):
    """What the pen looks at: the same posed skin, seams welded, a little smoother, so that contours run as one long stroke."""
    import bmesh
    me = o.data.copy()
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.0006)
    bm.to_mesh(me)
    bm.free()
    for f in me.polygons:
        f.use_smooth = True
    q = o.copy()
    q.data = me
    q.name = 'ink_' + o.name
    PEN.objects.link(q)
    if smooth:
        m = q.modifiers.new('sm', 'SMOOTH')
        m.factor, m.iterations = .5, smooth
    if sub:
        m = q.modifiers.new('sub', 'SUBSURF')
        m.levels = m.render_levels = sub
    for a in ('camera', 'diffuse', 'glossy', 'transmission', 'shadow', 'volume_scatter'):
        setattr(q, 'visible_' + a, False)
    o.lineart.usage = 'EXCLUDE'
    return q


def scene(res):
    global PEN
    K.ACTORS.clear()
    sc = A.scene(res)
    PEN = bpy.data.collections.new('pen')
    sc.collection.children.link(PEN)
    PEN.hide_render = True                                         # the pen's copies never reach Cycles: a third less time a frame
    cam = K.link(bpy.data.objects.new('cam', bpy.data.cameras.new('cam')))
    cam.data.clip_start, cam.data.clip_end = .05, 6000
    sc.camera = cam
    return sc


def pencil(crease=100, sets=()):
    """The Grease Pencil object: a layer and a Line Art modifier for every kind of line."""
    for o in sets:
        PEN.objects.link(o)
    gp = bpy.data.grease_pencils.new('gp')
    g = K.link(bpy.data.objects.new('gp', gp))
    mt = bpy.data.materials.new('pen')
    bpy.data.materials.create_gpencil_data(mt)
    gp.materials.append(mt)
    for n, k in LAYERS.items():
        gp.layers.new(n).frames.new(0)
        m = g.grease_pencil_modifiers.new(n, 'GP_LINEART')
        m.source_type, m.source_collection, m.target_layer, m.target_material = 'COLLECTION', PEN, n, mt
        m.use_contour = m.use_crease = m.use_intersection = m.use_material = m.use_edge_mark = m.use_loose = False
        m.use_cache = False
        for a, b in k.items():
            setattr(m, a, b)
        m.crease_threshold = np.radians(crease)
        m.use_fuzzy_all = False
        m.chaining_image_threshold = .004
        m.use_overlap_edge_type_support = True
        m.thickness = 1
        m.show_viewport = m.show_render = False                   # the pen only looks when strokes() asks: posing stays fast
    g.hide_render = True
    return g


def strokes(g, res):
    sc, cam = bpy.context.scene, bpy.context.scene.camera
    for o in bpy.data.objects:                                     # what is hidden from the picture leaves no line either
        if o.type == 'MESH':
            if o.hide_render and o.lineart.usage != 'EXCLUDE':
                o['inkx'], o.lineart.usage = 1, 'EXCLUDE'
            elif not o.hide_render and o.get('inkx'):
                o['inkx'], o.lineart.usage = 0, 'INHERIT'
    PEN.hide_viewport = False
    for m in g.grease_pencil_modifiers:
        m.show_viewport = True
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    ev = g.evaluated_get(dg)
    V = np.array(cam.matrix_world.inverted())
    P = np.array(cam.calc_matrix_camera(dg, x=res[0], y=res[1]))
    M = np.array(ev.matrix_world)
    out = []
    for l in ev.data.layers:
        for f in l.frames:
            for s in f.strokes:
                n = len(s.points)
                if n < 2:
                    continue
                c = np.empty(n * 3, np.float32)
                s.points.foreach_get('co', c)
                w = np.c_[c.reshape(-1, 3), np.ones(n)] @ M.T @ V.T
                ok = -w[:, 2] > .06                                  # the parts behind the lens are cut off, the rest stays
                for r in np.split(np.arange(n), np.flatnonzero(np.diff(ok)) + 1):
                    if not ok[r[0]] or len(r) < 2:
                        continue
                    p = w[r] @ P.T
                    xy = (p[:, :2] / p[:, 3:] * (.5, -.5) + .5) * res
                    out.append(dict(l=l.info, p=np.round(xy, 2).tolist(), z=round(float(-w[r, 2].mean()), 3)))
    for m in g.grease_pencil_modifiers:
        m.show_viewport = False
    return out


def vec(az, el):
    a, e = np.radians(az), np.radians(el)
    return (float(np.sin(a) * np.cos(e)), float(np.cos(a) * np.cos(e)), float(np.sin(e)))


def lights(key, rim, fill):
    """Three hard suns in one clean picture: red = key, green = rim, blue = fill. Each is (compass, elevation). develop.py colours them later."""
    for o in [o for o in bpy.data.objects if o.type == 'LIGHT']:
        bpy.data.objects.remove(o)
    L = []
    for q, c in ((key, (1, 0, 0)), (rim, (0, 1, 0)), (fill, (0, 0, 1))):
        d = vec(*q)
        l = bpy.data.lights.new('sun', 'SUN')
        l.energy, l.angle, l.color = np.pi, 0.0, c
        o = K.link(bpy.data.objects.new('sun', l))
        o.rotation_euler = (-Vector(d)).to_track_quat('-Z', 'Y').to_euler()
        L.append(d)
    sc = bpy.context.scene
    sc['sun'], sc['lights'] = L[0], [v for d in L for v in d]
    return L


def rich(t, k=.5):
    """Bring some of the model's own painted cloth and skin detail back into the flat paint."""
    nt = t.o.data.materials[0].node_tree
    f = next(n for n in nt.nodes if n.type == 'TEX_IMAGE' and n.image and '_flat' in n.image.name)
    o = nt.nodes.new('ShaderNodeTexImage')
    o.image = A.image(f'{A.W}/tex/{t.uid}_{getattr(t, "main", 0)}.png')
    m = nt.nodes.new('ShaderNodeMix')
    m.data_type, m.inputs[0].default_value = 'RGBA', k
    to = [l.to_socket for l in f.outputs['Color'].links]
    nt.links.new(f.outputs['Color'], m.inputs[6])
    nt.links.new(o.outputs['Color'], m.inputs[7])
    for s in to:
        nt.links.new(m.outputs[2], s)


def look(loc, at, lens=50, roll=0.0):
    return A.camera(loc, at, lens, roll)


def shoot(path, g, res, extra=None):
    sc = bpy.context.scene
    PEN.hide_viewport = True
    bpy.context.view_layer.update()
    A.shade_all()
    if 'guests' in sys.modules:
        sys.modules['guests'].shade_all()
    bpy.context.view_layer.update()
    S = [] if os.environ.get('PREV') else strokes(g, res)           # PREV=1: motion previews without the pen
    json.dump(dict(mm=sc.camera.data.lens, res=res, strokes=S, sun=list(sc['sun']), lights=np.reshape(list(sc.get('lights', [])), (-1, 3)).tolist(), cam=list(sc.camera.matrix_world.translation), view=[list(r) for r in sc.camera.matrix_world.to_3x3().inverted()], **(extra or {})), open(path + '.json', 'w'))
    sc.render.filepath = path + '.exr'
    bpy.ops.render.render(write_still=True)
    return len(S)
