"""The episode's sets, in Blender. North (+Y) is always the Great Candle and the Whale. build(E, name, look, **k)."""
import math

import bpy
import numpy as np
import akit as A
K = A.K
from sets_data import GREAT, SIGN_LEN  # noqa: E402
T = lambda n: f'{A.W}/tex/{n}.png'


def mat(name, col='ffffff', idm=22, tex=None, grain=True, alpha=False):
    def f(nt):
        N = nt.nodes
        if tex:
            t = N.new('ShaderNodeTexImage')
            t.image = A.image(T(tex))
            o = t.outputs[0]
        else:
            t = N.new('ShaderNodeRGB')
            t.outputs[0].default_value = A.lin(col)
            o = t.outputs[0]
        if grain and idm in (20, 21, 22):                     # two flat steps of gouache
            g, no, r, mx = N.new('ShaderNodeNewGeometry'), N.new('ShaderNodeTexNoise'), N.new('ShaderNodeValToRGB'), N.new('ShaderNodeMix')
            no.inputs['Scale'].default_value = 1.1
            no.inputs['Detail'].default_value = 3
            nt.links.new(g.outputs['Position'], no.inputs['Vector'])
            nt.links.new(no.outputs[0], r.inputs[0])
            r.color_ramp.interpolation = 'CONSTANT'
            e = r.color_ramp.elements
            e[0].color, e[1].color = (.80, .80, .84, 1), (1, 1, 1, 1)
            e[1].position = .44
            e.new(.60).color = (1.16, 1.15, 1.12, 1)
            mx.data_type, mx.blend_type = 'RGBA', 'MULTIPLY'
            mx.inputs[0].default_value = 1
            nt.links.new(o, mx.inputs[6])
            nt.links.new(r.outputs[0], mx.inputs[7])
            o = mx.outputs[2]
        return o
    m = A.paint(name, col, idm, f)
    if alpha:                                                 # cut-out pictures
        nt = m.node_tree
        t = next(n for n in nt.nodes if n.type == 'TEX_IMAGE')
        out = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL')
        d = next(n for n in nt.nodes if n.type == 'BSDF_DIFFUSE')
        tr, mx = nt.nodes.new('ShaderNodeBsdfTransparent'), nt.nodes.new('ShaderNodeMixShader')
        nt.links.new(t.outputs[1], mx.inputs[0])
        nt.links.new(tr.outputs[0], mx.inputs[1])
        nt.links.new(d.outputs[0], mx.inputs[2])
        nt.links.new(mx.outputs[0], out.inputs[0])
    return m


def mesh(name, v, f, uv, m, shadow=True):
    me = bpy.data.meshes.new(name)
    me.from_pydata(v, [], f)
    me.uv_layers.new().data.foreach_set('uv', np.asarray(uv, np.float32).ravel())
    me.materials.append(m)
    o = K.link(bpy.data.objects.new(name, me))
    o.visible_shadow = shadow
    return o


def boxes(name, items, m, q=24.0, grid=0, shadow=True, fit=False):
    """items (cx, cy, wx, wy, z0, z1[, u offset, yaw degrees]). Sides carry metres / q as UV (fit: 0..1 a side); tops one texel."""
    v, f, uv = [], [], []
    for it in items:
        cx, cy, wx, wy, z0, z1 = it[:6]
        uo, yaw = (it[6] if len(it) > 6 else 0), math.radians(it[7] if len(it) > 7 else 0)
        b = len(v)
        cs = [(-wx / 2, -wy / 2), (wx / 2, -wy / 2), (wx / 2, wy / 2), (-wx / 2, wy / 2)]
        cs = [(cx + x * math.cos(yaw) - y * math.sin(yaw), cy + x * math.sin(yaw) + y * math.cos(yaw)) for x, y in cs]
        v += [(x, y, z0) for x, y in cs] + [(x, y, z1) for x, y in cs]
        for i in range(4):
            j = (i + 1) % 4
            L = wx if i % 2 == 0 else wy
            if grid:
                L = max(1, round(L / grid)) * grid
            f.append((b + i, b + j, b + 4 + j, b + 4 + i))
            uv += [(0, 0), (1, 0), (1, 1), (0, 1)] if fit else [(uo / q, z0 / q), ((uo + L) / q, z0 / q), ((uo + L) / q, z1 / q), (uo / q, z1 / q)]
        f += [(b + 4, b + 5, b + 6, b + 7), (b + 3, b + 2, b + 1, b)]
        uv += [(.004, .004)] * 8
    return mesh(name, v, f, uv, m, shadow)


def plane(name, x0, x1, y0, y1, z, m, q=20.0, ox=0, oy=0):
    return mesh(name, [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], [(0, 1, 2, 3)], [((x - ox) / q, (y - oy) / q) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))], m)


def card(name, c, w, h, m, face='-y', shadow=True):
    x, y, z = c
    dx, dy = {'-y': (1, 0), '+y': (-1, 0), '-x': (0, -1), '+x': (0, 1)}[face]
    p = [(x - dx * w / 2, y - dy * w / 2, z - h / 2), (x + dx * w / 2, y + dy * w / 2, z - h / 2), (x + dx * w / 2, y + dy * w / 2, z + h / 2), (x - dx * w / 2, y - dy * w / 2, z + h / 2)]
    return mesh(name, p, [(0, 1, 2, 3)], [(0, 0), (1, 0), (1, 1), (0, 1)], m, shadow)


def wire(name, pts, r, m):
    cu = bpy.data.curves.new(name, 'CURVE')
    cu.dimensions, cu.bevel_depth, cu.bevel_resolution = '3D', r, 0
    s = cu.splines.new('POLY')
    s.points.add(len(pts) - 1)
    for p, q in zip(s.points, pts):
        p.co = (*q, 1)
    o = bpy.data.objects.new(name, cu)
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    me.materials.clear()
    me.materials.append(m)
    o2 = K.link(bpy.data.objects.new(name, me))
    o2.visible_shadow = False
    return o2


def skyline(look, dz=0.0, great=True, near=70, seed=4, clear=11):
    """Candle towers on rings round the action. The Great Candle stands north."""
    rng = np.random.default_rng(seed)
    t, w = [], []
    for R0, R1, n, hi in ((near, near + 30, 12, 26), (near + 40, near + 95, 24, 52), (190, 270, 38, 84), (320, 460, 60, 120)):
        for i in range(n):
            a = 2 * math.pi * (i + rng.uniform(-.3, .3)) / n
            d, wd = rng.uniform(R0, R1), rng.choice([8, 12, 12, 16])
            wd *= 1 + d / 420
            if great and abs((math.degrees(a) + 180) % 360 - 180) < clear and d < 420:
                continue
            top = rng.uniform(.25, 1) * hi + dz
            x, y = d * math.sin(a), d * math.cos(a)
            t.append((x, y, wd, wd, -120 + dz, top, int(rng.integers(0, 11)) * 4))
            w.append((x, y, wd * .10, wd * .10, top, top + rng.uniform(6, 26), 0))
    boxes('towers', t, mat('towers', idm=24, tex=f'cand_{look}'), 48.0, 4, False)
    wc = dict(night='38d890', red='ff5a48', dead='5a5060', hope='7dffa0', dawn='9cf0c0')[look]
    boxes('wicks', w, mat('wicks', wc, 25), shadow=False)
    if great:
        great_candle(look, dz, wc)


def great_candle(look, dz=0.0, wc='7dffa0'):
    x, y = GREAT
    v = [(x + sx * 21, y + sy * 21, z) for z in (-60 + dz, 170 + dz) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    fs = [(i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i) for i in range(4)] + [(4, 5, 6, 7)]
    mesh('great', v, fs, [(0, 0), (1, 0), (1, 2.6), (0, 2.6)] * 4 + [(.01, .01)] * 4, mat('great', idm=25, tex=f'great_{look}'), False)
    boxes('greatw', [(x, y, 4.2, 4.2, 170 + dz, 235 + dz)], mat('greatw', wc, 25), shadow=False)


def car(i, x, y, yaw, col, look):
    b, g = mat(f'car{i}', col, 22), mat(f'carg{i}', 'bfe4f0' if look != 'dead' else '5a6478', 22, grain=False)
    k, l = mat(f'cark{i}', '2a2438', 22, grain=False), mat(f'carl{i}', 'fff0b0', 23)
    c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    at = lambda px, py: (x + px * c - py * s, y + px * s + py * c)
    P = lambda px, py, wx, wy, z0, z1: (*at(px, py), wx, wy, z0, z1, 0, yaw)
    boxes(f'cb{i}', [P(0, 0, 1.75, 4.1, .30, .86)], b)
    boxes(f'cc{i}', [P(0, .25, 1.5, 2.1, .86, 1.40)], g)
    boxes(f'ct{i}', [P(0, .25, 1.54, 1.9, 1.38, 1.46)], b)
    boxes(f'cw{i}', [P(sx * .8, sy, .24, .62, 0, .62) for sx in (-1, 1) for sy in (-1.3, 1.3)], k)
    boxes(f'cl{i}', [P(sx * .6, -2.06, .34, .06, .56, .74) for sx in (-1, 1)], l)


def street(E, look, great=True, rubble=0, cars=True, signs=True, poles=True, road=True):
    """A shopping street running north, 14 m of road, crossing at the origin, wires overhead."""
    lit = 23 if look in ('night', 'hope', 'red') else 22
    if road:                                                  # off for aerial views: slivers of it between the roofs turn into ink dashes
        plane('road', -7, 7, -100, 230, 0, mat('road', idm=20, tex='road'), 20, -10, 0)
        plane('zebra', -7, 7, -2.2, 2.2, .012, mat('zebra', idm=20, tex='zebra'), 20, -10, 0)
        walk = mat('walk', 'b0a8b8', 22)
        boxes('walk', [(-9, 65, 4, 330, 0, .16), (9, 65, 4, 330, 0, .16)], walk)
    rng = np.random.default_rng(11)
    fac = [mat(f'fac{v}', idm=24, tex=f'fac_{look}_{v}') for v in range(4)]
    B, SH, RF = [[] for _ in range(4)], [], []
    sg = [mat(f'sign{i}', idm=lit, tex=f'sign_{i}') for i in range(10)]
    for sd in (-1, 1):
        y = -96.0
        k = 0
        while y < 215:
            w = float(rng.choice([9.6, 12, 14.4]))
            h = float(rng.choice([12, 15, 18, 24, 30])) + (6 if y > 90 else 0)
            v = int(rng.integers(4))
            B[v].append((sd * 18, y + w / 2, 14, w - .25, 4, h, int(rng.integers(8)) * 2.4))
            SH.append((sd * 18, y + w / 2, 14.3, w - .25, 0, 4, int(rng.integers(6)) * 4))
            RF.append((sd * 18, y + w / 2, 14.4, w - .05, h, h + .5))
            if signs and -40 < y < 110 and rng.random() < .85:
                i = int(rng.integers(10))
                n = SIGN_LEN[i]
                H = .9 * n + .3
                z = 5 + rng.uniform(0, 3)
                yy = y + rng.uniform(1, w - 1)
                x = sd * 10.35
                for q, f in ((-.13, '-y'), (.13, '+y')):
                    card(f'sg{sd}{k}{f}', (x, yy + q, z + H / 2), 1.15, H, sg[i], f)
                boxes(f'sb{sd}{k}', [(x, yy, 1.2, .22, z - .04, z + H + .04)], mat(f'sb{sd}{k}', '2a2040', 22, grain=False))
            y += w
            k += 1
    for v in range(4):
        if B[v]:
            boxes(f'b{v}', B[v], fac[v], 24, 2.4)
    boxes('shops', SH, mat('shops', idm=24, tex=f'shop_{look}'), 24, 4)
    boxes('roofs', RF, mat('roofs', dict(night='24386c', red='4a1830', dead='2c2838', hope='184a58', dawn='c89cb0')[look], 24))
    dk = mat('pole', dict(dawn='6a5a80').get(look, '2a2448'), 22, grain=False)
    if poles:                                                 # off for aerial views: their ink breaks up between the roofs
        boxes('poles', [(sd * 7.6, y, .22, .22, 0, 8.6) for sd in (-1, 1) for y in range(-66, 200, 22)] +
              [(sd * 7.6, y, 1.9, .10, 7.6 + dz, 7.7 + dz) for sd in (-1, 1) for y in range(-66, 200, 22) for dz in (0, .55)], dk)
        for sd in (-1, 1):
            for ox in (-.85, 0, .85):
                pts = [(sd * 7.6 + ox, y + u * 22, 8.2 - .55 * 4 * u * (1 - u)) for y in range(-66, 150, 22) for u in (0, .25, .5, .75)]
                wire(f'w{sd}{ox}', pts, .022, dk)
        for y in (-22, 22, 66):
            wire(f'x{y}', [(-7.6 + 15.2 * u, y + 3 * u, 8.3 - .7 * 4 * u * (1 - u)) for u in np.linspace(0, 1, 9)], .022, dk)
    if cars:
        for i, (x, y, r, c) in enumerate(((-5.6, 14, 4, 'd8584a'), (5.7, 24, 183, '4a8ac8'), (-5.5, -19, -3, 'e8c04a'), (5.6, 46, 176, 'e8e0dc'), (-5.7, 58, 2, '6ab87a'))):
            if rubble and i % 2 == 0:
                r += 38
            car(i, x, y, r, c, look)
    if rubble:
        g = np.random.default_rng(8)
        R = []
        for _ in range(int(60 * rubble)):
            s = g.uniform(.12, .9) ** 1.5
            x = g.choice([-1, 1]) * g.uniform(2.6, 9)
            R.append((x, g.uniform(-20, 70), s, s * g.uniform(.6, 1.4), 0, s * g.uniform(.3, .9), 0, g.uniform(0, 90)))
        boxes('rubble', R, mat('rubble', 'a898a4', 22))
    skyline(look, 0, great, 90)


def roof(E, look, sign=True, broken=False):
    """Troll's rooftop: 18 x 18 m, sixty metres up, a giant neon sign along the north edge."""
    h = 9.0
    plane('floor', -h, h, -h, h, 0, mat('floor', idm=20, tex='roof'), 20, -10, -10)
    w, c, mt, dk = mat('wall', 'a87a98', 22), mat('cap', 'e6bfb4', 22), mat('metal', '8a86b4', 22), mat('dark', '3a2c58', 22, grain=False)
    boxes('below', [(0, 0, 18.5, 18.5, -110, -.02, 0)], mat('below', idm=24, tex=f'fac_{look}_0'), 24, 2.4)
    boxes('curb', [(0, h, 18.6, .4, 0, .35), (-h, 0, .4, 18, 0, .35), (h, 0, .4, 18, 0, .35), (0, -h, 18.6, .4, 0, .35)], w)
    rail = [(sx * h, y, .07, .07, .35, 1.25) for sx in (-1, 1) for y in np.arange(-9, 9.1, 1.5)] + [(x, -h, .07, .07, .35, 1.25) for x in np.arange(-9, 9.1, 1.5)]
    rail += [(sx * h, 0, .07, 18, z, z + .06) for sx in (-1, 1) for z in (.78, 1.22)] + [(0, -h, 18, .07, z, z + .06) for z in (.78, 1.22)]
    boxes('rail', rail, dk)
    boxes('ac', [(-7.0, 5.6, 1.8, 1.2, 0, 1.2), (-7.0, 3.6, 1.8, 1.2, 0, 1.2), (7.0, -5.8, 1.6, 1.6, 0, 1.3)], mt)
    boxes('acf', [(-6.09, 5.6, .03, .9, .2, 1.0), (-6.09, 3.6, .03, .9, .2, 1.0), (6.19, -5.8, .03, 1.2, .25, 1.05)], dk)
    boxes('hut', [(6.6, 5.2, 3.4, 4.2, 0, 2.7)], w)
    boxes('hutc', [(6.6, 5.2, 3.7, 4.5, 2.7, 2.9)], c)
    boxes('tank', [(6.6, 5.2, 2.0, 2.0, 3.6, 5.6)], mt)
    boxes('tankl', [(6.6 + sx * .85, 5.2 + sy * .85, .12, .12, 2.9, 3.6) for sx in (-1, 1) for sy in (-1, 1)], dk)
    if sign:
        fr = [(x, 8.3, .16, .16, 0, 6.6) for x in np.arange(-7.2, 3.3, 2.6)] + [(-1.9, 8.3, 10.8, .12, z, z + .12) for z in (2.0, 6.4)]
        boxes('frame', fr, dk)
        m = mat('neon', dict(dead='5a5468').get(look, 'ff5a9a'), 23 if look != 'dead' else 22, tex='meme' if False else None)
        import skia_letters as L
        for i in range(4):
            if broken and i == 2:
                continue
            L.letter(f'let{i}', 'MEME'[i], (-5.95 + 2.7 * i, 8.15, 2.35), 3.9, .22, m, link=K.link)
    skyline(look, -62, True, 44)


def stall(E, look, sway=0.0):
    """The ramen stall. Guests sit on the south side facing north; the counter is y 0..0.6; the cook stands at y 1.3."""
    lit = 23
    plane('paving', -30, 30, -40, 40, 0, mat('paving', idm=20, tex='paving'), 8)
    wood, dw, red = mat('wood', 'c88a4c', 22), mat('dwood', '8a5630', 22), mat('red', 'c8323a', 22)
    boxes('counter', [(0, .30, 4.6, .62, .98, 1.06)], wood)
    boxes('front', [(0, .12, 4.4, .08, 0, .98)], dw)
    boxes('bench', [(0, 1.9, 4.4, .5, 0, .92)], dw)
    boxes('stools', [(x, -.62, .34, .34, .44, .52) for x in (-1.5, -.5, .5, 1.5)], red)
    boxes('stooll', [(x, -.62, .08, .08, 0, .44) for x in (-1.5, -.5, .5, 1.5)], dw)
    card('menu', (0, 2.32, 1.75), 4.6, 1.5, mat('menu', idm=22, tex='menu', grain=False))
    boxes('backw', [(0, 2.36, 4.7, .05, 0, 2.6)], dw, shadow=False)
    boxes('posts', [(sx * 2.3, y, .11, .11, 0, 2.62) for sx in (-1, 1) for y in (-1.25, 2.3)], dw, shadow=False)
    v = [(-2.75, -1.75, 2.45), (2.75, -1.75, 2.45), (2.75, 2.7, 2.95), (-2.75, 2.7, 2.95)]
    v += [(x, y, z + .10) for x, y, z in v]
    mesh('roofs', v, [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], [(0, 0)] * 24, mat('roofc', '3a6a9a', 22), False)
    m = mat('noren', idm=23 if look == 'night' else 22, tex='noren', grain=False)
    N = 40                                                     # the curtain hangs in soft folds
    vs, fs, uv = [], [], []
    for i in range(N + 1):
        u = i / N
        x = -2.25 + 4.5 * u
        for j, z in enumerate((2.46, 1.92)):
            vs.append((x, -1.62 + (.05 * math.sin(u * 31) * j), z))
        if i:
            b = 2 * i
            fs.append((b - 1, b + 1, b, b - 2))
            uv += [((i - 1) / N, 0), (u, 0), (u, 1), ((i - 1) / N, 1)]
    o = mesh('noren', vs, fs, uv, m, False)
    # lanterns, lamp, bowls, pots
    ln = mat('lantern', 'ff6a3c', lit)
    cap = mat('lcap', '2a1c2c', 22, grain=False)
    for x in (-2.55, 2.55):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=12, radius=.24, location=(x, -1.8, 1.98))
        s = bpy.context.object
        s.scale = (1, 1, 1.35)
        s.name = f'lan{x}'
        s.data.materials.append(ln)
        boxes(f'lc{x}', [(x, -1.8, .24, .24, 2.28, 2.36), (x, -1.8, .24, .24, 1.60, 1.67)], cap, shadow=False)
    boxes('bulbs', [(x, .2, .10, .10, 2.22, 2.36) for x in (-1.2, 0, 1.2)], mat('bulb', 'fff2c0', lit), shadow=False)
    boxes('cords', [(x, .2, .015, .015, 2.36, 2.7) for x in (-1.2, 0, 1.2)], cap, shadow=False)
    for i, (x, y) in enumerate(((-.5, .22), (.5, .22))):
        bowl(f'bowl{i}', (x, y, 1.06))
    pot = mat('pot', 'a8b4c8', 22)
    for x, r in ((-1.45, .30), (-.75, .24)):
        bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=r, depth=.42, location=(x, 1.88, 1.13))
        bpy.context.object.data.materials.append(pot)
    boxes('cups', [(1.75 + .16 * i, .30, .10, .10, 1.06, 1.20) for i in range(3)], mat('cup', '6ab0c8', 22))
    # the alley round it
    fac = [mat(f'fac{q}', idm=24, tex=f'fac_{look}_{q}') for q in range(4)]
    boxes('al', [(-11, 4, 9, 22, 0, 21, 2.4), (-11.5, -18, 9, 20, 0, 15)], fac[1], 24, 2.4)
    boxes('ar', [(11, 6, 9, 24, 0, 18, 4.8), (11.5, -18, 9, 22, 0, 24)], fac[2], 24, 2.4)
    boxes('back', [(-7, -44, 15, 10, 0, 18), (9, -46, 14, 10, 0, 13)], fac[3], 24, 2.4)
    dk = mat('pole', '2a2448', 22, grain=False)
    boxes('pole', [(-4.6, 6.0, .22, .22, 0, 8.4), (-4.6, 6.0, 1.9, .1, 7.5, 7.6), (4.9, -7, .22, .22, 0, 8.4), (4.9, -7, 1.9, .1, 7.5, 7.6)], dk)
    for o_ in (-.8, 0, .8):
        wire(f'aw{o_}', [(-4.6 + 9.5 * u + o_, 6 - 13 * u, 7.65 - 2.4 * u * (1 - u)) for u in np.linspace(0, 1, 13)], .02, dk)
    boxes('crates', [(-3.4, .6, .7, .5, 0, .42), (-3.45, .62, .66, .46, .42, .84), (3.5, 1.4, .6, .6, 0, .9)], mat('crate', 'd8b04a', 22))
    skyline(look, 0, True, 60, clear=13)


def bowl(name, c, s=1.0, idm=22):
    x, y, z = c
    n = 72
    r0, r1, h = .075 * s, .15 * s, .10 * s
    v = [(x + math.cos(i / n * 6.2832) * r, y + math.sin(i / n * 6.2832) * r, z + q) for r, q in ((r0, 0), (r1, h), (r1 * .9, h * .86)) for i in range(n)]
    f = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    mesh(name, v, f, [(0, 0)] * (4 * n), mat(name, 'e8484a', idm, grain=False))
    f = [tuple(range(2 * n, 3 * n))]
    mesh(name + 's', v, f, [(.5 + .5 * math.cos(i / n * 6.2832), .5 + .5 * math.sin(i / n * 6.2832)) for i in range(n)], mat(name + 's', idm=idm, tex='bowl', grain=False))
    mesh(name + 'r', v, [(n + i, n + (i + 1) % n, 2 * n + (i + 1) % n, 2 * n + i) for i in range(n)], [(0, 0)] * (4 * n), mat(name + 'r', 'fff0dc', idm, grain=False))


def moon(E, look):
    rng = np.random.default_rng(2)
    n = 90
    xs = np.linspace(-60, 60, n)
    X, Y = np.meshgrid(xs, xs)
    Z = .25 * np.sin(X * .17 + 1) * np.cos(Y * .13)
    for _ in range(60):
        a, b, r = rng.uniform(-55, 55), rng.uniform(-55, 55), rng.uniform(1.5, 7)
        d = np.hypot(X - a, Y - b) / r
        Z += np.where(d < 1, -.16 * r * (1 - d ** 2), .05 * r * np.exp(-((d - 1) / .22) ** 2))
    keep = np.exp(-((X ** 2 + Y ** 2) / 60))
    Z = Z * (1 - keep)
    v = [(float(a), float(b), float(c)) for a, b, c in zip(X.ravel(), Y.ravel(), Z.ravel())]
    f = [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(n - 1) for i in range(n - 1)]
    mesh('moon', v, f, [(0, 0)] * (4 * len(f)), mat('moon', 'c8ccd8', 21))


def air(E, look, dz=-150, great=True):
    """High over the city: only the skyline, far below."""
    skyline(look, dz, great, near=60, clear=11 if great else 0)


SLOPE = .55                                                   # the fallen tower: metres up a metre along


def tower(E, look, dz=-60):
    """A tower that fell against its neighbour: its window side is the road up."""
    skyline(look, dz)
    v = [(x, y, y * SLOPE + z) for y in (-70, 34) for x, z in ((-6, 0), (6, 0), (6, -13), (-6, -13))]
    f = [(0, 1, 5, 4), (1, 2, 6, 5), (3, 0, 4, 7), (4, 5, 6, 7)]
    L = 104 * math.hypot(1, SLOPE) / 24
    uv = [(0, 0), (.5, 0), (.5, L), (0, L)] + [(0, 0), (.5, 0), (.5, L), (0, L)] * 2 + [(.004, .004)] * 4
    mesh('fallen', v, f, uv, mat('fallen', idm=24, tex=f'fac_{look}_1'))
    boxes('fallrim', [(sx * 6, 0, .1, .1, 0, .1) for sx in (-1, 1)], mat('fallrim', '2a2440', 22, grain=False))


def build(E, name, look, **k):
    if name:
        globals()[name](E, look, **k)
