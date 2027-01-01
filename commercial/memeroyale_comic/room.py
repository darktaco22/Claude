"""The real world: an empty, cluttered desk at night, Meme Royale left open on the monitor. Photoreal Cycles, metres, y = away from the camera.
blender -b --factory-startup -P room.py -- OUT i n step [res%] [samples] [frames]   key pictures, PNG
blender -b --factory-startup -P room.py -- OUT i n depth                            depth of every frame (EXR) + cam.json; roomwarp.py builds the film frames from both"""
import glob
import json
import math
import os
import random
import sys

import bpy
import numpy as np
from mathutils import Euler, Matrix, Vector
HERE = os.path.dirname(os.path.abspath(__file__))
PH, COM = os.environ.get('PH', '/dev/shm/ph'), HERE + '/..'
SCREEN = os.environ.get('SCREEN', '/dev/shm/img/mr0.png')
N = 217                                                         # 9 s, both ends on the step of 3
rng = random.Random(7)
D = .745                                                        # desk top


def link(o):
    bpy.context.scene.collection.objects.link(o)
    return o


def nodes(name, base=(.5, .5, .5), rough=.5, metal=0.0, spec=.5, bump=None, emit=None, es=1.0, coat=0.0, var=.0, vs=40):
    """A physical material with a little life: colour and roughness vary, optional bump noise (scale, strength)."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    b = n['Principled BSDF']
    b.inputs['Base Color'].default_value = (*base, 1)
    b.inputs['Roughness'].default_value, b.inputs['Metallic'].default_value = rough, metal
    b.inputs['Specular IOR Level'].default_value, b.inputs['Coat Weight'].default_value = spec, coat
    co = n.new('ShaderNodeTexCoord')
    if var or rough:
        t = n.new('ShaderNodeTexNoise')
        t.inputs['Scale'].default_value, t.inputs['Detail'].default_value = vs * .25, 8
        l.new(co.outputs['Object'], t.inputs[0])
        r = n.new('ShaderNodeMapRange')
        r.inputs[3].default_value, r.inputs[4].default_value = max(.03, rough - .14), min(1, rough + .18)
        l.new(t.outputs[0], r.inputs[0])
        l.new(r.outputs[0], b.inputs['Roughness'])
    if bump:
        t = n.new('ShaderNodeTexNoise')
        t.inputs['Scale'].default_value, t.inputs['Detail'].default_value = bump[0], 6
        l.new(co.outputs['Object'], t.inputs[0])
        q = n.new('ShaderNodeBump')
        q.inputs['Strength'].default_value, q.inputs['Distance'].default_value = bump[1], .002
        l.new(t.outputs[0], q.inputs['Height'])
        l.new(q.outputs[0], b.inputs['Normal'])
    if emit:
        b.inputs['Emission Color'].default_value, b.inputs['Emission Strength'].default_value = (*emit, 1), es
    return m


def tex(aid, scale):
    """Poly Haven surface as a box-projected material in metres."""
    d = f'{PH}/{aid}'
    f = {k: next(iter(glob.glob(f'{d}/**/*{k}*', recursive=True)), None) for k in ('diff', 'col', 'rough', 'nor_gl', 'arm')}
    m = bpy.data.materials.new(aid)
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    b = n['Principled BSDF']
    c, mp = n.new('ShaderNodeTexCoord'), n.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (1 / scale,) * 3
    l.new(c.outputs['Object'], mp.inputs[0])

    def im(p, non=True):
        t = n.new('ShaderNodeTexImage')
        t.image = bpy.data.images.load(p, check_existing=True)
        t.projection, t.projection_blend = 'BOX', .2
        if non:
            t.image.colorspace_settings.name = 'Non-Color'
        l.new(mp.outputs[0], t.inputs[0])
        return t.outputs[0]
    p = f['diff'] or f['col']
    if p:
        l.new(im(p, False), b.inputs['Base Color'])
    if f['rough']:
        l.new(im(f['rough']), b.inputs['Roughness'])
    if f['nor_gl']:
        q = n.new('ShaderNodeNormalMap')
        l.new(im(f['nor_gl']), q.inputs['Color'])
        l.new(q.outputs[0], b.inputs['Normal'])
    return m


def box(n, c, s, m, bev=.003, rot=0, seg=2):
    bpy.ops.mesh.primitive_cube_add(size=1)
    o = bpy.context.object
    o.name, o.location, o.rotation_euler = n, c, (0, 0, math.radians(rot)) if not isinstance(rot, tuple) else tuple(map(math.radians, rot))
    o.data.transform(Matrix.Diagonal((*s, 1)))
    o.data.materials.append(m)
    if bev:
        b = o.modifiers.new('b', 'BEVEL')
        b.width, b.segments = bev, seg
        for p in o.data.polygons:
            p.use_smooth = True
        b.harden_normals = True
    return o


def lathe(n, prof, c, m, seg=48, rot=(0, 0, 0)):
    """Turned object from (radius, z) points: mugs, cans, bottles."""
    v, f = [], []
    for r, z in prof:
        v += [(r * math.cos(2 * math.pi * i / seg), r * math.sin(2 * math.pi * i / seg), z) for i in range(seg)]
    for j in range(len(prof) - 1):
        f += [(j * seg + i, j * seg + (i + 1) % seg, (j + 1) * seg + (i + 1) % seg, (j + 1) * seg + i) for i in range(seg)]
    me = bpy.data.meshes.new(n)
    me.from_pydata(v, [], f)
    for p in me.polygons:
        p.use_smooth = True
    me.materials.append(m)
    o = link(bpy.data.objects.new(n, me))
    o.location, o.rotation_euler = c, tuple(map(math.radians, rot))
    return o


def tube(n, pts, r, m):
    cu = bpy.data.curves.new(n, 'CURVE')
    cu.dimensions, cu.bevel_depth, cu.bevel_resolution = '3D', r, 4
    s = cu.splines.new('BEZIER')
    s.bezier_points.add(len(pts) - 1)
    for p, q in zip(s.bezier_points, pts):
        p.co = q
        p.handle_left_type = p.handle_right_type = 'AUTO'
    cu.materials.append(m)
    return link(bpy.data.objects.new(n, cu))


def prop(aid, c, rot=0, s=1.0, only=None, skip=('wdg', 'Sphere', 'Plane', 'Empty'), tilt=(0, 0), origin=True):
    """A scanned prop, its foot at c. only: name parts to keep."""
    b, g = f'{PH}/{aid}/{aid}_1k.blend', f'{PH}/{aid}/g/{aid}.gltf'
    if os.path.exists(g):
        old = set(bpy.data.objects)
        bpy.ops.import_scene.gltf(filepath=g)
        L = [o for o in bpy.data.objects if o not in old]
    else:
        with bpy.data.libraries.load(b) as (a, q):
            q.objects = a.objects
        L = [o for o in q.objects if o]
        for o in L:
            link(o)
    K = [o for o in L if o.type == 'MESH' and not o.name.startswith(skip) and (not only or any(k in o.name for k in only))]
    for o in L:
        if o not in K and o.type != 'ARMATURE':
            o.hide_render = True
    bpy.context.view_layer.update()
    if not K:
        raise ValueError('nothing kept: ' + ' '.join(o.name for o in L)[:200])
    P = np.array([o.matrix_world @ Vector(v) for o in K for v in o.bound_box])
    lo, hi = P.min(0), P.max(0)
    e = link(bpy.data.objects.new('P_' + aid, None))
    M = Matrix.Translation(-Vector(((lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, lo[2])))
    for o in L:
        if o.parent is None:
            o.matrix_world = M @ o.matrix_world
            o.parent = e
    e.location, e.scale = c, (s,) * 3
    e.rotation_euler = (math.radians(tilt[0]), math.radians(tilt[1]), math.radians(rot))
    print('PROP', aid, len(K), [round(float(x) * s, 2) for x in hi - lo])
    return e


def cushion(n, w, h, d, c, rot, m, ribs=0, wr=1.0, seed=0):
    """A stuffed leather pad: fat edges, sewn valleys, creases where somebody sits every day."""
    nx, ny = 90, 90
    r = np.random.default_rng(seed)
    X, Y = np.meshgrid(np.linspace(-1, 1, nx), np.linspace(-1, 1, ny))
    e = (1 - np.abs(X) ** 5) * (1 - np.abs(Y) ** 5)
    t = np.sign(e) * np.abs(e) ** .42
    if ribs:
        t = t * (1 - .30 * np.exp(-((((Y + 1) / 2 * ribs) % 1 - .5) / .07) ** 2) * (np.abs(X) < .74)) * (1 - .22 * np.exp(-((np.abs(X) - .74) / .045) ** 2))
    cr = np.zeros_like(X)
    for _ in range(26):
        a, px, py, L = r.uniform(-.7, .7), r.uniform(-.8, .8), r.uniform(-.8, .8), r.uniform(.1, .45)
        u, v = (X - px) * math.cos(a) + (Y - py) * math.sin(a), -(X - px) * math.sin(a) + (Y - py) * math.cos(a)
        cr += np.exp(-(u / L) ** 2 - (v / .018) ** 2)
    t = t - .05 * wr * np.clip(cr, 0, 1.5)
    V = np.concatenate([np.stack([X * w / 2, Y * h / 2, t * d * .62], -1).reshape(-1, 3), np.stack([X * w / 2, Y * h / 2, -t * d * .38], -1).reshape(-1, 3)])
    q = [(j * nx + i, j * nx + i + 1, (j + 1) * nx + i + 1, (j + 1) * nx + i) for j in range(ny - 1) for i in range(nx - 1)]
    k = nx * ny
    me = bpy.data.meshes.new(n)
    me.from_pydata(V.tolist(), [], q + [(a + k, b + k, c_ + k, d_ + k) for d_, c_, b, a in q])
    for p in me.polygons:
        p.use_smooth = True
    me.materials.append(m)
    o = link(bpy.data.objects.new(n, me))
    o.location, o.rotation_euler = c, tuple(map(math.radians, rot))
    return o


def chair(c, yaw):
    e = link(bpy.data.objects.new('chair', None))
    L = nodes('leather', (.012, .011, .012), .34, spec=.6, bump=(420, .35))
    K = nodes('plastic', (.012, .012, .013), .42, bump=(900, .15))
    S = nodes('steel', (.35, .35, .36), .28, 1.0)
    o = [cushion('seat', .54, .52, .17, (0, 0, .50), (0, 0, 0), L, 0, 1.4, 1), cushion('back', .52, .70, .17, (0, -.27, .93), (80, 0, 180), L, 4, 1, 2), cushion('head', .38, .22, .13, (0, -.37, 1.33), (82, 0, 180), L, 0, 1, 3)]
    for s in (-1, 1):
        o.append(cushion('arm', .085, .30, .06, (s * .315, .0, .71), (0, 0, 0), L, 0, .5, 4))
        o.append(tube('armp', [(s * .315, .11, .69), (s * .335, .13, .58), (s * .29, .05, .44), (s * .2, 0, .42)], .016, K))
        o.append(tube('armq', [(s * .315, -.11, .69), (s * .335, -.15, .58), (s * .29, -.07, .44), (s * .2, 0, .42)], .016, K))
    o += [lathe('post', [(0, .1), (.03, .1), (.03, .26), (.022, .26), (.022, .44), (0, .44)], (0, 0, 0), S), box('plate', (0, 0, .425), (.26, .24, .03), K)]
    for i in range(5):
        a = math.radians(72 * i + 15)
        o.append(tube('leg', [(0, 0, .13), (math.cos(a) * .15, math.sin(a) * .15, .125), (math.cos(a) * .31, math.sin(a) * .31, .085)], .021, K))
        for s in (-1, 1):
            o.append(lathe('wheel', [(0, -.012), (.028, -.012), (.03, 0), (.028, .012), (0, .012)], (math.cos(a) * .31 - math.sin(a) * .018 * s, math.sin(a) * .31 + math.cos(a) * .018 * s, .03), K, 24, (90, 0, 72 * i + 15)))
    for q in o:
        q.parent = e
    e.location, e.rotation_euler = c, (0, 0, math.radians(yaw))
    return e


def screenmat(path, strength):
    m = bpy.data.materials.new('screen')
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    b = n['Principled BSDF']
    b.inputs['Base Color'].default_value, b.inputs['Roughness'].default_value = (.01, .01, .012, 1), .22
    t = n.new('ShaderNodeTexImage')
    t.image = bpy.data.images.load(path)
    l.new(t.outputs[0], b.inputs['Emission Color'])
    p, q = n.new('ShaderNodeLightPath'), n.new('ShaderNodeMapRange')      # the room gets the full light, the lens sees a picture that is not burnt out
    q.inputs[3].default_value, q.inputs[4].default_value = strength, .50
    l.new(p.outputs['Is Camera Ray'], q.inputs[0])
    l.new(q.outputs[0], b.inputs['Emission Strength'])
    return m


def monitor(c, yaw, w=.60, img=None, strength=3.0):
    h = w * 9 / 16
    e = link(bpy.data.objects.new('monitor', None))
    K = nodes('bezel', (.010, .010, .011), .38, bump=(1200, .1))
    o = [box('body', (0, .016, 0), (w + .018, .026, h + .024), K, .004), box('back', (0, .045, -.01), (w * .6, .05, h * .6), K, .02), box('chin', (0, .002, -h / 2 - .010), (w + .018, .006, .014), K, .002)]
    me = bpy.data.meshes.new('scr')
    me.from_pydata([(-w / 2, 0, -h / 2), (w / 2, 0, -h / 2), (w / 2, 0, h / 2), (-w / 2, 0, h / 2)], [], [(0, 1, 2, 3)])
    me.uv_layers.new().data.foreach_set('uv', [0, 0, 1, 0, 1, 1, 0, 1])
    me.materials.append(screenmat(img, strength) if img else nodes('off', (.006, .006, .008), .16, spec=.6))
    s = link(bpy.data.objects.new('scr', me))
    o += [s, box('neck', (0, .07, -h / 2 - .06), (.06, .025, .22), K, .006), box('foot', (0, .05, -h / 2 - .155), (.25, .19, .012), K, .006), box('led', (w / 2 - .03, -.002, -h / 2 - .010), (.006, .002, .002), nodes('led', emit=(.6, .8, 1), es=6), 0)]
    for q in o:
        q.parent = e
    e.location, e.rotation_euler = c, (0, 0, math.radians(yaw))
    return e


def keyboard(c, yaw):
    e = link(bpy.data.objects.new('kb', None))
    K = nodes('kcase', (.014, .014, .015), .5, bump=(900, .15))
    C = nodes('caps', (.022, .022, .024), .45, bump=(1500, .1))
    A = nodes('capa', (.16, .05, .30), .45)
    o = [box('case', (0, 0, .012), (.45, .145, .022), K, .005)]
    u = .0190
    for r, row in enumerate(([1.25, 1.25, 1.25, 6.25, 1.25, 1.25, 1.25, 1.25], [2.25] + [1] * 10 + [2.75], [1.75] + [1] * 11 + [2.25], [1.5] + [1] * 12 + [1.5], [1] * 13 + [2], [1] + [1] * 14)):
        x = -.215
        for i, k in enumerate(row):
            q = box('cap', (x + u * k / 2, -.056 + r * .0205, .030 + r * .0012), (u * k - .0022, .0165, .0085), A if (r, i) in ((5, 0), (2, len(row) - 1)) else C, .0022, (2.5, 0, 0))
            o.append(q)
            x += u * k
        for i in range(3):
            o.append(box('cap', (.1 + .0 + x * 0 + .08 + u * i, -.056 + r * .0205, .030 + r * .0012), (u - .0022, .0165, .0085), C, .0022, (2.5, 0, 0)))
    for q in o:
        q.parent = e
    e.location, e.rotation_euler = c, (0, 0, math.radians(yaw))


def paper(c, rot, s=(.21, .297), img=None, curl=.006, seed=0):
    r = np.random.default_rng(seed)
    n = 14
    U, V = np.meshgrid(np.linspace(-.5, .5, n), np.linspace(-.5, .5, n))
    Z = curl * ((U * 2) ** 4 * r.uniform(0, 1.6) + (V * 2) ** 4 * r.uniform(0, 1.6)) + .0006 * r.normal(size=U.shape)
    me = bpy.data.meshes.new('paper')
    me.from_pydata(np.stack([U * s[0], V * s[1], Z], -1).reshape(-1, 3).tolist(), [], [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(n - 1) for i in range(n - 1)])
    for p in me.polygons:
        p.use_smooth = True
    me.materials.append(PAPER if img is None else img)
    o = link(bpy.data.objects.new('paper', me))
    o.location, o.rotation_euler = c, (0, 0, math.radians(rot))
    return o


SPOT = [(-1.12, 1.10), (-.98, 1.24), (-.78, 1.09), (1.33, .40), (1.50, .44), (1.38, .78), (.84, 1.10), (1.02, 1.18), (.95, 1.30), (-.55, 1.08), (1.45, 1.12), (1.2, 1.1), (-1.28, 1.2), (.62, 1.22), (1.5, .8), (-.45, 1.14)]   # every sheet lies on the board


def build():
    global PAPER
    PAPER = nodes('paper', (.72, .70, .64), .8, bump=(300, .2))
    wall, floor = tex('plastered_wall', 2.0), tex('wood_floor_worn', 2.0)
    wood = tex('laminate_floor_02', 1.1)
    frame, dark = nodes('frame', (.34, .33, .30), .5, bump=(200, .15)), nodes('dark', (.015, .015, .016), .5)
    box('floor', (0, 0, -.05), (6, 6, .1), floor, 0)
    # the back wall with a wide window over the desk
    y = 1.78
    for c, s in (((0, y + .06, .48), (5.4, .12, .96)), ((0, y + .06, 2.52), (5.4, .12, .36)), ((-2.12, y + .06, 1.65), (1.16, .12, 1.4)), ((2.20, y + .06, 1.65), (1.0, .12, 1.4)), ((-2.7, 0, 1.35), (.12, 5, 2.7)), ((2.7, 0, 1.35), (.12, 5, 2.7)), ((0, -2.6, 1.35), (5.4, .12, 2.7)), ((0, 0, 2.75), (5.4, 5.4, .1))):
        box('wall', c, s, wall, 0)
    for x in (-1.54, -.0, .0, 1.70):
        box('post', (x + .01, y, 1.65), (.05, .09, 1.4), frame)
    for z in (.965, 2.34):
        box('rail', (.08, y, z), (3.3, .10, .05), frame)
    box('sill', (.08, y - .09, .955), (3.34, .22, .03), frame)
    SL = nodes('slat', (.46, .45, .42), .45, bump=(60, .1))
    import mathutils
    for x0, x1, zb in ((-1.5, -.03, 1.20), (.05, 1.67, 1.02)):       # two blinds, one not quite down, slats a little crooked
        z = 2.30
        while z > zb:
            box('slat', ((x0 + x1) / 2, y - .075, z), (x1 - x0, .026, .0012), SL, 0, (38 + rng.uniform(-2, 2), rng.uniform(-.25, .25), 0))
            z -= .0215
        box('brail', ((x0 + x1) / 2, y - .075, zb - .01), (x1 - x0, .028, .014), SL)
        for q in (.15, .85):
            tube('cord', [(x0 + (x1 - x0) * q, y - .09, 2.32), (x0 + (x1 - x0) * q, y - .09, zb)], .0011, SL)
    tube('pull', [(-.10, y - .11, 2.3), (-.11, y - .11, 1.7), (-.10, y - .11, 1.32)], .0016, SL)
    # night outside: soft lit windows far away, all out of focus
    im = np.zeros((256, 512, 4), np.float32)
    r = np.random.default_rng(3)
    im[..., :3] = (.006, .012, .022)
    im[..., 3] = 1
    for _ in range(150):
        a, b = r.integers(6, 500), r.integers(0, 190)
        col = np.array([(1, .62, .26), (.35, .8, 1), (1, .3, .5), (.9, .9, .8)][r.integers(0, 4)]) * r.uniform(.2, 1.6)
        im[b:b + r.integers(2, 6), a:a + r.integers(2, 5), :3] = col
    g = bpy.data.images.new('city', 512, 256, float_buffer=True)
    g.pixels.foreach_set(im.ravel())
    me = bpy.data.meshes.new('out')
    me.from_pydata([(-9, 9, -2), (9, 9, -2), (9, 9, 7), (-9, 9, 7)], [], [(0, 1, 2, 3)])
    me.uv_layers.new().data.foreach_set('uv', [0, 0, 1, 0, 1, 1, 0, 1])
    m = bpy.data.materials.new('out')
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    em, t = n.new('ShaderNodeEmission'), n.new('ShaderNodeTexImage')
    t.image = g
    em.inputs[1].default_value = 1.2
    l.new(t.outputs[0], em.inputs[0])
    l.new(em.outputs[0], n['Material Output'].inputs[0])
    me.materials.append(m)
    link(bpy.data.objects.new('out', me))
    # desk: an L of worn board on drawers
    box('top', (.05, 1.28, D - .016), (3.1, .76, .032), wood, .003)
    box('top2', (1.42, .55, D - .016), (.70, .75, .032), wood, .003)
    box('edge', (.05, .897, D - .016), (3.1, .004, .032), frame, .001)
    for x in (-1.46, 1.05):
        box('leg', (x, 1.28, .36), (.04, .66, .71), frame)
    for i in range(3):
        box('drw', (1.42, .20, .13 + .22 * i), (.62, .03, .205), frame, .004)
        box('han', (1.42, .175, .16 + .22 * i), (.14, .012, .012), dark, .004)
    box('ped', (1.42, .55, .36), (.66, .66, .70), frame)
    # the star: his monitor, still on. A dead second one next to it.
    monitor((.10, 1.33, D + .345), -4, .62, SCREEN, 9.0)
    monitor((-.64, 1.30, D + .33), 20, .56)
    keyboard((.02, 1.02, D), 3)
    M = nodes('mouse', (.012, .012, .013), .35, bump=(1500, .1))
    o = cushion('mouse', .062, .112, .052, (.36, 1.01, D + .012), (0, 0, -8), M, 0, 0, 9)
    box('pad', (.37, 1.02, D + .0015), (.25, .21, .003), nodes('pad', (.02, .02, .03), .9, bump=(2500, .3)), .001, -3)
    tube('mc', [(.37, 1.07, D + .02), (.42, 1.2, D + .008), (.30, 1.36, D + .006), (.35, 1.6, D + .01)], .0017, dark)
    tube('kc', [(-.03, 1.1, D + .02), (-.06, 1.22, D + .006), (-.2, 1.4, D + .006), (-.1, 1.62, D + .01)], .002, dark)
    W = nodes('cer', (.62, .58, .50), .22, coat=.4)                  # mug with a cold rest of coffee
    lathe('mug', [(0, 0), (.036, 0), (.04, .004), (.041, .09), (.0405, .094), (.038, .094), (.0375, .09), (.036, .012), (0, .01)], (.545, 1.05, D), W)
    tube('mugh', [(.584, 1.05, D + .075), (.612, 1.05, D + .07), (.615, 1.05, D + .035), (.583, 1.05, D + .022)], .0055, W)
    lathe('coffee', [(0, .055), (.0365, .055)], (.545, 1.05, D), nodes('cof', (.02, .009, .004), .05))
    for i, (x, y_, c, t_) in enumerate(((-.33, 1.24, (.02, .30, .10), 0), (-.40, 1.33, (.35, .02, .03), 0), (.68, 1.20, (.05, .06, .30), 0), (-.27, 1.02, (.02, .30, .10), 90))):   # energy drinks
        al = nodes(f'can{i}', c, .26, .85)
        r0 = .0265 if i != 1 else .033
        lathe('can', [(0, 0), (r0 * .8, 0), (r0, .006), (r0, .128), (r0 * .84, .14), (r0 * .84, .143), (r0 * .78, .139), (0, .139)], (x, y_, D + (r0 if t_ else 0)), al, 40, (t_, 0, 24 * i))
    for i in range(16):                                            # papers everywhere
        paper((*SPOT[i], D + .002 + .0014 * i), rng.uniform(-40, 40) if SPOT[i][1] > 1.1 else rng.uniform(-9, 9), seed=i, curl=rng.choice([.003, .008, .016]))
    for i in range(5):
        paper((rng.uniform(-1.5, .6), rng.uniform(-.3, .7), .003 + i * .001), rng.uniform(0, 180), seed=40 + i, curl=.01)
    for i, c in enumerate(((.95, .78, .16), (.95, .45, .60), (.45, .85, .55))):   # notes stuck on the bezel
        paper((-.17 + .16 * i, 1.316 - .004 * i, D + .345 + .187), 0, (.05, .05), nodes(f'note{i}', c, .8), .003, 60 + i).rotation_euler = (math.radians(90), math.radians(rng.uniform(-7, 7)), math.radians(-4))
    # headphones over the dead screen's corner, tower PC with a faint light inside
    tube('hp', [(.80, 1.34, D + .03), (.79, 1.36, D + .15), (.88, 1.40, D + .215), (.97, 1.44, D + .15), (.96, 1.44, D + .03)], .009, dark)
    for x, yy in ((.80, 1.34), (.965, 1.44)):
        cushion('ear', .08, .09, .05, (x, yy, D + .05), (90, 0, 65), nodes('foam', (.015, .015, .016), .7, bump=(600, .3)), 0, .6, 12)
    box('tower', (1.25, 1.42, D + .23), (.21, .42, .46), nodes('tow', (.008, .008, .009), .3), .004, 6)
    box('tled', (1.235, 1.208, D + .40), (.004, .002, .05), nodes('tled', emit=(.15, 1, .45), es=5), 0, 6)
    chair((-.54, .36, 0), 128)
    # lamp: bent over the papers on the left, warm and low
    prop('desk_lamp_arm_01', (-1.16, 1.42, D), 200, 1.0, skip=('wdg', 'Sphere', 'Plane', 'Empty'))
    P = [('book_encyclopedia_set_01', (-1.30, 1.50, D), 0, .9), ('gamepad', (.66, .99, D), 25, .42), ('gaming_console', (-.86, 1.50, D), 8, 1), ('cardboard_box_01', (-1.95, 1.05, 0), 12, 1.0), ('cardboard_box_01', (-1.93, 1.07, .34), -9, .85),
         ('potted_plant_04', (.52, 1.66, .97), 0, .8), ('potted_plant_02', (2.1, 1.35, 0), 30, 1.0), ('rubber_duck_toy', (.82, 1.64, .97), 200, .30), ('alarm_clock_01', (-.35, 1.66, .97), 175, .8), ('boombox', (1.62, 1.50, D), -14, .62),
         ('steel_frame_shelves_01', (-2.30, .15, 0), 90, 1), ('classic_laptop', (1.40, .62, D + .012), -62, .62), ('office_notepads', (.93, 1.06, D + .012), 18, .33), ('stationery_supplies', (.40, 1.62, .97), 0, .8), ('binder_notebook', (-1.02, 1.03, D), 14, 1),
         ('long_life_food', (1.50, 1.18, D), -20, .8), ('metal_trash_can', (.72, .55, 0), 0, .6), ('plastic_crate_02', (-1.55, .25, 0), 14, .9), ('vintage_suitcase', (2.25, .2, 0), 80, 1), ('garden_gnome', (1.27, 1.42, D + .46), 190, .34),
         ('hanging_picture_frame_01', (-2.62, 1.1, 1.5), 90, .8), ('clipboard', (-.62, 1.02, D), -24, 1), ('croissant', (.73, 1.03, D + .002), 40, .62), ('digital_wrist_watch', (.28, 1.13, D), 30, 1), ('screwdrivers_02', (-.18, 1.20, D), 70, .7), ('spray_paint_bottles', (.98, 1.52, D), 10, .8), ('tea_set_01', (1.66, 1.02, D), 30, .5),
         ('decorative_book_set_01', (-1.1, 1.66, .97), 0, .42), ('book_encyclopedia_set_01', (1.1, 1.66, .97), 0, .8), ('cardboard_box_01', (2.0, .95, 0), 20, 1.0), ('cardboard_box_01', (2.02, .96, .34), -14, .8), ('plastic_container', (-1.96, 1.07, .64), 6, .7), ('plastic_crate_02', (-2.05, .45, 0), 84, 1),
         ('wall_clock', (-2.2, 1.70, 1.95), 0, 1), ('Camera_01', (-1.10, 1.14, D + .01), 200, 1), ('portable_cassette_player', (.20, 1.62, .97), 10, 1), ('trashbag', (-1.5, -.55, 0), 0, .8), ('football', (-.95, .1, 0), 0, 1), ('wooden_bookshelf_worn', (2.35, -.9, 0), -90, .95)]
    for a, c, r_, s in P:
        try:
            prop(a, c, r_, s, only={'metal_trash_can': ['metal_trash_can_rust'], 'football': ['inflated'], 'vintage_suitcase': ['01']}.get(a))
        except Exception as ex:
            print('PROP FAIL', a, repr(ex)[:120])
    for bx, by, bz, k, sd in ((-1.62, 1.55, 0, 13, 1), (-1.28, .72, 0, 9, 2), (1.02, .98, 0, 11, 3), (1.52, 1.40, D, 6, 4)):      # leaning piles of books and magazines
        r, z = random.Random(sd), bz
        for i in range(k):
            h, w, d = r.uniform(.012, .038), r.uniform(.15, .19), r.uniform(.21, .26)
            col = r.choice([(.30, .03, .03), (.03, .08, .22), (.45, .36, .10), (.05, .18, .10), (.5, .48, .44), (.03, .03, .035), (.28, .10, .03)])
            a, dx, dy = r.uniform(-14, 14), r.uniform(-.015, .015), r.uniform(-.015, .015)
            box('bcov', (bx + dx, by + dy, z + h / 2), (w, d, h), nodes(f'bk{sd}{i}', col, .45, bump=(300, .15)), .0015, a)
            box('bpag', (bx + dx, by + dy, z + h / 2), (w - .004, d + .0016, h - .005), PAPER, 0, a)
            z += h
    for i, (q, a) in enumerate((((-.64, 1.44), 0), ((.1, 1.47), 1), ((1.1, 1.58), 2), ((.9, 1.5), 3))):                            # cables nobody ever tidied
        tube('cable', [(q[0], q[1], D + .05), (q[0] + .08, q[1] + .1, D + .006), (q[0] - .1, q[1] + .06, D + .006), (q[0] + .15, q[1] + .14, D + .006), (q[0] + .2, 1.68, D - .05)], .003, dark)
    try:                                                         # a little Pepe figure watches over the screen
        old = set(bpy.data.objects)
        bpy.ops.import_scene.gltf(filepath=COM + '/comeback/models/pepe.glb')
        L = [o for o in bpy.data.objects if o not in old]
        e = link(bpy.data.objects.new('fig', None))
        for o in L:
            if o.parent is None:
                o.parent = e
        e.location, e.scale, e.rotation_euler = (.63, 1.40, D), (.105,) * 3, (0, 0, math.radians(-22))
    except Exception as ex:
        print('FIG', ex)


def lights():
    def area(n, loc, at, size, col, w, sy=None):
        l = bpy.data.lights.new(n, 'AREA')
        l.size, l.color, l.energy = size, col, w
        if sy:
            l.shape, l.size_y = 'RECTANGLE', sy
        o = link(bpy.data.objects.new(n, l))
        o.location = loc
        o.rotation_euler = (Vector(at) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
        return o
    area('moon', (1.4, 4.2, 3.6), (-.2, .6, .6), 1.4, (.35, .62, 1), 190)          # street light through the blinds
    area('teal', (-2.2, 3.6, 2.4), (-.6, 1.0, .8), .8, (.20, .9, .85), 45)
    l = bpy.data.lights.new('bulb', 'SPOT')                                       # desk lamp, turned low
    l.energy, l.color, l.spot_size, l.spot_blend, l.shadow_soft_size = 36, (1, .58, .24), math.radians(105), .6, .03
    o = link(bpy.data.objects.new('bulb', l))
    o.location = (-1.0, 1.22, D + .47)
    o.rotation_euler = (Vector((-.95, 1.14, D)) - o.location).to_track_quat('-Z', 'Y').to_euler()
    area('door', (-1.2, -2.3, 1.9), (0, .6, .8), 1.0, (.45, .42, .6), 5)        # a breath of hall light from behind us
    w = bpy.data.worlds.new('w')
    bpy.context.scene.world = w
    w.use_nodes = True
    w.node_tree.nodes['Background'].inputs[0].default_value = (.01, .014, .022, 1)
    w.node_tree.nodes['Background'].inputs[1].default_value = .5


SCR = Vector((.10, 1.33, D + .345))


def cam_at(f):
    """A hand-held breath and one slow push, from the room over the chair to the glass."""
    u = f / (N - 1)
    e = u * u * (3 - 2 * u)
    e = e * .75 + .25 * u ** 2.2
    a = math.radians(-4)
    nrm = Vector((math.sin(a) * 1, -math.cos(a), 0))                # out of the screen
    p0, p1 = Vector((.62, -1.72, 1.58)), SCR + nrm * .30
    mid = Vector((.30, .05, 1.36))
    p = p0 * (1 - e) ** 2 + mid * 2 * e * (1 - e) + p1 * e * e
    look = Vector((.02, 1.25, .96)).lerp(SCR, min(1, e * 1.25))
    k = 1 - .8 * e
    t = f / 24
    sw = Vector((math.sin(t * 1.1) * .9 + math.sin(t * 2.7 + 1) * .35, 0, math.sin(t * 1.4 + 2) * .8 + math.sin(t * 3.3) * .25)) * .012 * k
    lens = 26 + 9 * e
    return p + sw, look + sw * .6, lens, (math.sin(t * .8) * .5 + math.sin(t * 2.1) * .2) * k


# render in the background: step 3 at 75 %, the rest is interpolated
def main():
    av = sys.argv[sys.argv.index('--') + 1:]
    deep = av[3] == 'depth'
    out, part, parts, step = av[0], int(av[1]), int(av[2]), 4 if deep else int(av[3])          # roomwarp.between() works out the depths in between
    pc, spp = int(av[4]) if len(av) > 4 else 100, int(av[5]) if len(av) > 5 else 64
    only = [int(x) for x in av[6].split(',')] if len(av) > 6 else None
    bpy.ops.wm.read_factory_settings(use_empty=True)
    random.seed(7)
    build()
    lights()
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    c = sc.cycles
    c.samples, c.use_adaptive_sampling, c.adaptive_threshold, c.use_denoising, c.denoiser = spp, True, .05, True, 'OPENIMAGEDENOISE'
    c.max_bounces, c.diffuse_bounces, c.glossy_bounces, c.transmission_bounces, c.transparent_max_bounces = 5, 3, 3, 3, 6
    c.sample_clamp_indirect, c.caustics_reflective, c.caustics_refractive, c.use_light_tree = 2.0, False, False, True
    sc.render.use_persistent_data = False
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1920, 804, pc
    sc.render.use_simplify, c.texture_limit_render = True, '128' if deep else '2048'      # memory: 4k scans are never seen at 4k
    sc.view_settings.view_transform = 'AgX'
    sc.view_settings.look = 'AgX - Medium High Contrast'
    sc.view_settings.exposure = float(os.environ.get('EXPO', .95))
    vl = sc.view_layers[0]
    vl.use_pass_mist = True
    sc.render.image_settings.file_format = 'PNG'
    cam = link(bpy.data.objects.new('cam', bpy.data.cameras.new('cam')))
    sc.camera = cam
    cam.data.clip_start = .01
    os.makedirs(out, exist_ok=True)
    if deep:                                                     # one clean sample of distance, no light
        c.samples, c.use_adaptive_sampling, c.use_denoising, c.max_bounces, c.pixel_filter_type, c.filter_width = 1, False, False, 0, 'BLACKMAN_HARRIS', .01
        vl.use_pass_z = True
        sc.render.image_settings.file_format, sc.render.image_settings.color_depth = 'OPEN_EXR_MULTILAYER', '32'
        vl.use_pass_combined = vl.use_pass_mist = False
        sc.render.use_persistent_data = True                       # nothing moves but the camera: build once
        for o in bpy.data.objects:
            if o.type == 'LIGHT':
                o.hide_render = True
    if deep:                                                     # where the camera is, for every frame
        for f in range(N):
            loc, look, lens, roll = cam_at(f)
            m = (look - loc).to_track_quat('-Z', 'Y').to_matrix() @ Matrix.Rotation(math.radians(roll), 3, 'Z')
            json.dump(dict(m=[list(r) for r in Matrix.Translation(loc) @ m.to_4x4()], lens=lens, focus=(SCR - loc).length), open(f'{out}/{f:04d}.json', 'w'))
    F = only or sorted(set(range(0, N, step)) | {N - 1})[part::parts]
    for f in F:
        p = f'{out}/{f:04d}.' + ('exr' if deep else 'png')
        if os.path.exists(p):
            continue
        loc, look, lens, roll = cam_at(f)
        cam.location = loc
        cam.rotation_euler = ((look - loc).to_track_quat('-Z', 'Y').to_matrix() @ Matrix.Rotation(math.radians(roll), 3, 'Z')).to_euler()
        cam.data.lens = lens
        bpy.context.view_layer.update()
        json.dump(dict(m=[list(r) for r in cam.matrix_world], lens=lens, focus=(SCR - loc).length), open(p[:-4] + '.json', 'w'))
        sc.render.filepath = p[:-4] + '_t'
        bpy.ops.render.render(write_still=True)
        os.replace(p[:-4] + '_t' + p[-4:], p)
        print('FRAME', f, flush=True)


main()
