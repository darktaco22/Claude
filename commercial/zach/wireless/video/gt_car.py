"""An unbadged pearl GT roadster (MONO chapter: the drive, macro passes, the car pulling away, the aerial road).

The body is lofted from cross sections (superellipses) along the car's length (local +X is the front): a hood
line, waist and hips, wheel wells pulled up into the lower sides, the cockpit cut open, then solidify + subsurf.
Shut lines, a slim LED headlight, a full-width tail bar, 20" twin-spoke wheels with big brakes, black leather
cockpit, roll hoops, windscreen. No badges or marks.

    car = build('gt', loc=(0, 0, 0), heading=0)  ->  dict(root, body, wheels=[...], drl, tail, glass)
"""
import math

import bmesh
import bpy
from mathutils import Matrix, Vector

import common as C

L_FRONT, L_REAR = 2.38, -2.36
AXLE_F, AXLE_R = 1.36, -1.36
WHEEL_R, WHEEL_W = 0.355, 0.27
TRACK = 0.80                 # wheel centre |y|
COCKPIT = (-0.95, 0.50)


def _lerp_tab(tab, x):
    if x <= tab[0][0]:
        return tab[0][1]
    for (x0, v0), (x1, v1) in zip(tab, tab[1:]):
        if x <= x1:
            u = (x - x0) / (x1 - x0)
            u = u * u * (3 - 2 * u)
            return v0 + (v1 - v0) * u
    return tab[-1][1]


TOP = [(-2.36, 0.66), (-2.30, 0.76), (-2.2, 0.83), (-1.9, 0.88), (-1.2, 0.905), (-0.95, 0.90), (0.5, 0.87), (0.9, 0.84),
       (1.6, 0.76), (2.1, 0.64), (2.3, 0.53), (2.38, 0.46)]
BOT = [(-2.36, 0.46), (-2.30, 0.34), (-2.1, 0.24), (-1.8, 0.16), (1.8, 0.15), (2.15, 0.21), (2.3, 0.31), (2.38, 0.40)]
WID = [(-2.36, 0.40), (-2.30, 0.72), (-2.15, 0.88), (-1.55, 0.975), (-1.1, 0.965), (-0.4, 0.925), (0.4, 0.925), (1.0, 0.95),
       (1.45, 0.955), (1.95, 0.88), (2.2, 0.76), (2.32, 0.58), (2.38, 0.30)]
EXP = [(-2.36, 2.4), (-1.5, 3.4), (1.5, 3.4), (2.38, 2.3)]


def _arch_z(x):
    """Height the lower side is pulled up to by a wheel well (0 if none)."""
    best = 0.0
    for xa in (AXLE_F, AXLE_R):
        R = WHEEL_R + 0.055
        dx = x - xa
        if abs(dx) < R + 0.08:
            k = max(0.0, R * R - min(R, abs(dx)) ** 2)
            z = WHEEL_R + math.sqrt(k) + 0.012
            if abs(dx) > R:
                z = WHEEL_R * (1 - (abs(dx) - R) / 0.08) + 0.012
            best = max(best, z)
    return best


def body_mesh(nx=70, na=56):
    bm = bmesh.new()
    rings = []
    xs = [L_REAR + (L_FRONT - L_REAR) * (0.5 - 0.5 * math.cos(math.pi * i / (nx - 1))) for i in range(nx)]
    for x in xs:
        zt, zb, w, n = _lerp_tab(TOP, x), _lerp_tab(BOT, x), _lerp_tab(WID, x), _lerp_tab(EXP, x)
        zc, h = (zt + zb) / 2, (zt - zb) / 2
        az = _arch_z(x)
        ring = []
        for j in range(na):
            t = 2 * math.pi * j / na
            c, s = math.cos(t), math.sin(t)
            y = w * math.copysign(abs(c) ** (2 / n), c)
            z = zc + h * math.copysign(abs(s) ** (2 / n), s)
            up = (z - zc) / h
            if up > 0:          # tumblehome above the waist; a crisp shoulder line at 60 %
                y *= 1 - 0.13 * up ** 1.6
            else:
                y *= 1 - 0.05 * (-up) ** 2
            if az and abs(y) > w - 0.30 and z < az:
                z = az
            ring.append(bm.verts.new((x, y, z)))
        rings.append(ring)
    for a, b in zip(rings, rings[1:]):
        for j in range(na):
            k = (j + 1) % na
            bm.faces.new((a[j], a[k], b[k], b[j]))
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    # cockpit opening
    dead = []
    for f in bm.faces:
        c = f.calc_center_median()
        if COCKPIT[0] < c.x < COCKPIT[1] and abs(c.y) < 0.70 and c.z > _lerp_tab(TOP, c.x) - 0.10 and f.normal.z > 0.3:
            dead.append(f)
    bmesh.ops.delete(bm, geom=dead, context='FACES')
    me = bpy.data.meshes.new('gt_body')
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    return me


def paint():
    m = bpy.data.materials.new('gt_pearl')
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (0.80, 0.80, 0.78, 1)
    b.inputs['Metallic'].default_value = 0.25
    b.inputs['Roughness'].default_value = 0.32
    b.inputs['Coat Weight'].default_value = 1.0
    b.inputs['Coat Roughness'].default_value = 0.02
    if 'Thin Film Thickness' in b.inputs:
        b.inputs['Thin Film Thickness'].default_value = 380.0
        b.inputs['Thin Film IOR'].default_value = 1.45
    # shut lines: thin dark grooves at the door and bonnet (object space)
    tc = nt.nodes.new('ShaderNodeTexCoord')
    sep = nt.nodes.new('ShaderNodeSeparateXYZ')
    nt.links.new(tc.outputs['Object'], sep.inputs['Vector'])
    lines = None
    for x0, axis, sidecut in ((0.48, 'X', 0.80), (-0.98, 'X', 0.80), (1.95, 'X', 0.0), (-1.95, 'X', 0.0)):
        d = nt.nodes.new('ShaderNodeMath')
        d.operation = 'SUBTRACT'
        d.inputs[1].default_value = x0
        nt.links.new(sep.outputs[axis], d.inputs[0])
        a = nt.nodes.new('ShaderNodeMath')
        a.operation = 'ABSOLUTE'
        nt.links.new(d.outputs[0], a.inputs[0])
        lt = nt.nodes.new('ShaderNodeMath')
        lt.operation = 'LESS_THAN'
        lt.inputs[1].default_value = 0.0035
        nt.links.new(a.outputs[0], lt.inputs[0])
        if sidecut:
            ay = nt.nodes.new('ShaderNodeMath')
            ay.operation = 'ABSOLUTE'
            nt.links.new(sep.outputs['Y'], ay.inputs[0])
            gy = nt.nodes.new('ShaderNodeMath')
            gy.operation = 'GREATER_THAN'
            gy.inputs[1].default_value = sidecut
            nt.links.new(ay.outputs[0], gy.inputs[0])
            mm = nt.nodes.new('ShaderNodeMath')
            mm.operation = 'MULTIPLY'
            nt.links.new(lt.outputs[0], mm.inputs[0])
            nt.links.new(gy.outputs[0], mm.inputs[1])
            lt = mm
        if lines is None:
            lines = lt
        else:
            mx = nt.nodes.new('ShaderNodeMath')
            mx.operation = 'MAXIMUM'
            nt.links.new(lines.outputs[0], mx.inputs[0])
            nt.links.new(lt.outputs[0], mx.inputs[1])
            lines = mx
    mix = nt.nodes.new('ShaderNodeMix')
    mix.data_type = 'RGBA'
    mix.inputs['A'].default_value = (0.80, 0.80, 0.78, 1)
    mix.inputs['B'].default_value = (0.02, 0.02, 0.02, 1)
    nt.links.new(lines.outputs[0], mix.inputs['Factor'])
    nt.links.new(mix.outputs['Result'], b.inputs['Base Color'])
    return m


def _lathe(name, prof, seg, mat, axis_y=True):
    bm = bmesh.new()
    rings = []
    for r, y in prof:
        rings.append([bm.verts.new((math.cos(2 * math.pi * i / seg) * r, y, math.sin(2 * math.pi * i / seg) * r))
                      for i in range(seg)])
    for a, b in zip(rings, rings[1:]):
        for i in range(seg):
            j = (i + 1) % seg
            bm.faces.new((a[i], a[j], b[j], b[i]))
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    o = C.link(bpy.data.objects.new(name, me))
    me.materials.append(mat)
    return o


def wheel(name, side, mats):
    """A wheel assembly centred at its own origin, axle along Y; side = +1 (left) or -1 (right): outer face +side."""
    root = C.link(bpy.data.objects.new(name, None))
    tyre, rim, disc, cal = mats
    W, R = WHEEL_W, WHEEL_R
    rr = 0.254        # 20" rim
    s = side
    prof = [(rr - 0.01, -W / 2 * s), (rr + 0.03, -W / 2 * s), (R - 0.03, -W * 0.48 * s), (R - 0.004, -W * 0.40 * s),
            (R, -W * 0.25 * s), (R, W * 0.25 * s), (R - 0.004, W * 0.40 * s), (R - 0.03, W * 0.48 * s),
            (rr + 0.03, W / 2 * s), (rr - 0.01, W / 2 * s)]
    t = _lathe(name + '_tyre', prof, 64, tyre)
    t.parent = root
    # tread grooves via a bump wave around the circumference
    lip = _lathe(name + '_lip', [(rr - 0.012, W / 2 * s), (rr + 0.004, W / 2 * s * 0.98), (rr + 0.004, W * 0.36 * s),
                                  (rr - 0.02, W * 0.30 * s), (rr - 0.02, -W * 0.40 * s)], 64, rim)
    lip.parent = root
    hub = _lathe(name + '_hub', [(0.0, W * 0.42 * s), (0.045, W * 0.42 * s), (0.06, W * 0.38 * s), (0.06, W * 0.25 * s)], 32, rim)
    hub.parent = root
    for k in range(10):          # 10 twin spokes, concave toward the hub
        a = 2 * math.pi * k / 10
        for off in (-0.045, 0.045):
            sp = C.box(name + '_spoke', (0.022, 0.03, rr - 0.06), (0, 0, 0), rim, bevel=0.006)
            sp.parent = root
            M = Matrix.Rotation(a + off * 1.2, 4, 'Y') @ Matrix.Translation((off * 0.4, W * 0.36 * s, (rr + 0.04) / 2)) @ \
                Matrix.Rotation(math.radians(-14) * s, 4, 'X')
            sp.matrix_basis = M
    d = C.cyl(name + '_disc', 0.19, 0.03, (0, -W * 0.05 * s, 0), disc, rot=(90, 0, 0), verts=48)
    d.parent = root
    cp = C.box(name + '_caliper', (0.16, 0.06, 0.09), (0, W * 0.08 * s, 0.17), cal, rot=(0, -20, 0), bevel=0.012)
    cp.parent = None            # calipers do not spin: parented to the car later
    return root, cp


def build(name='gt', loc=(0, 0, 0), heading=0.0):
    root = C.link(bpy.data.objects.new(name, None))
    pearl = paint()
    black = C.mat(name + '_trim', (0.012, 0.012, 0.014), 0.35)
    leather = C.mat(name + '_leather', (0.02, 0.018, 0.017), 0.55)
    glass = bpy.data.materials.new(name + '_glass')
    glass.use_nodes = True
    gb = glass.node_tree.nodes['Principled BSDF']
    gb.inputs['Base Color'].default_value = (0.6, 0.62, 0.64, 1)
    gb.inputs['Transmission Weight'].default_value = 1.0
    gb.inputs['Roughness'].default_value = 0.0
    tyre = C.mat(name + '_tyre', (0.025, 0.025, 0.027), 0.75)
    rim = C.mat(name + '_rim', (0.55, 0.56, 0.58), 0.22, metal=1.0)
    disc = C.mat(name + '_disc', (0.35, 0.35, 0.36), 0.35, metal=1.0)
    cal = C.mat(name + '_cal', (0.03, 0.03, 0.03), 0.3)
    body = C.link(bpy.data.objects.new(name + '_body', body_mesh()))
    body.data.materials.append(pearl)
    so = body.modifiers.new('sol', 'SOLIDIFY')
    so.thickness, so.offset = 0.03, -1
    sub = body.modifiers.new('sub', 'SUBSURF')
    sub.levels = sub.render_levels = 2
    body.parent = root
    # undertray, well liners
    C.box(name + '_floor', (4.2, 1.7, 0.02), (0, 0, 0.16), black).parent = root
    for xa in (AXLE_F, AXLE_R):
        for s in (1, -1):
            lw = C.cyl(name + '_liner', WHEEL_R + 0.05, 0.30, (xa, s * (TRACK - 0.05), WHEEL_R), black, rot=(90, 0, 0), verts=40)
            lw.parent = root
    # cockpit: tub, seats, dash, wheel, hoops
    C.box(name + '_tub', (1.45, 1.40, 0.55), (-0.22, 0, 0.45), leather).parent = root
    for s in (1, -1):
        st = C.box(name + '_seat', (0.50, 0.50, 0.12), (-0.38, s * 0.33, 0.48), leather, bevel=0.04)
        st.parent = root
        bk = C.box(name + '_seatback', (0.12, 0.50, 0.62), (-0.68, s * 0.33, 0.78), leather, rot=(0, -14, 0), bevel=0.04)
        bk.parent = root
        hoop = C.sphere(name + '_hoop', 0.20, (-1.05, s * 0.33, 0.90), pearl, seg=24)
        hoop.scale = (1.3, 0.85, 0.55)
        hoop.parent = root
    dash = C.box(name + '_dash', (0.30, 1.38, 0.18), (0.38, 0, 0.78), leather, bevel=0.05)
    dash.parent = root
    sw = bpy.data.meshes.new(name + '_steer')
    bm = bmesh.new()
    bmesh.ops.create_circle(bm, segments=40, radius=0.18)
    bm.to_mesh(sw)
    bm.free()
    swo = C.link(bpy.data.objects.new(name + '_steer', sw))
    swo.location = (0.12, 0.33, 0.86)
    swo.rotation_euler = (0, math.radians(70), 0)
    sk = bpy.data.curves.new(name + '_steer_c', 'CURVE')
    swo.parent = root
    swc = C.cyl(name + '_steer_rim', 0.18, 0.03, (0.12, 0.33, 0.86), black, rot=(0, 70, 0), verts=40)
    swc.modifiers.new('sol', 'SOLIDIFY').thickness = 0.02
    swc.parent = root
    # windscreen: a curved, raked pane in a black frame
    bm = bmesh.new()
    g = {}
    nu, nv = 16, 4
    for i in range(nu + 1):
        for j in range(nv + 1):
            yy = -0.70 + 1.40 * i / nu
            v = j / nv
            x = 0.52 - 0.40 * v - 0.06 * (yy / 0.7) ** 2
            z = 0.86 + 0.30 * v
            g[i, j] = bm.verts.new((x, yy, z))
    for i in range(nu):
        for j in range(nv):
            bm.faces.new((g[i, j], g[i + 1, j], g[i + 1, j + 1], g[i, j + 1]))
    me = bpy.data.meshes.new(name + '_screen')
    bm.to_mesh(me)
    bm.free()
    scr = C.link(bpy.data.objects.new(name + '_screen', me))
    me.materials.append(glass)
    scr.modifiers.new('sol', 'SOLIDIFY').thickness = 0.006
    scr.parent = root
    fr = scr.copy()
    fr.data = me.copy()
    fr.data.materials[0] = black
    C.link(fr)
    fr.modifiers['sol'].thickness = 0.03
    wf = fr.modifiers.new('wire', 'WIREFRAME')
    wf.thickness = 0.03
    fr.modifiers.remove(fr.modifiers['sol'])
    # keep only the outline of the frame: delete interior edges by masking with a smaller grid
    bmf = bmesh.new()
    bmf.from_mesh(fr.data)
    inner = [e for e in bmf.edges if not e.is_boundary]
    bmesh.ops.delete(bmf, geom=inner, context='EDGES')
    bmf.to_mesh(fr.data)
    bmf.free()
    fr.parent = root
    # mirrors
    for s in (1, -1):
        mr = C.sphere(name + '_mirror', 0.08, (0.42, s * 0.98, 0.95), pearl, seg=16)
        mr.scale = (0.6, 1.0, 0.55)
        mr.parent = root
        ms = C.box(name + '_mstalk', (0.05, 0.12, 0.02), (0.44, s * 0.90, 0.92), black)
        ms.parent = root
    # lights: slim headlight lenses, DRL blades, full-width tail bar
    drl = C.mat(name + '_drl', (1.0, 1.0, 1.0), emit=(0.95, 0.97, 1.0), emit_strength=0.0)
    tail = C.mat(name + '_tailbar', (0.6, 0.02, 0.02), emit=(1.0, 0.05, 0.03), emit_strength=0.0)
    lens = C.mat(name + '_lens', (0.02, 0.02, 0.025), 0.05, coat=1.0)
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    be = body.evaluated_get(dg)
    def hit(o, d):
        inv = be.matrix_world.inverted()
        ok, p, nrm, _ = be.ray_cast(inv @ Vector(o), inv.to_3x3() @ Vector(d))
        return (be.matrix_world @ p, (be.matrix_world.to_3x3() @ nrm).normalized()) if ok else (None, None)
    lights = []
    chrome_dark = C.mat(name + '_reflector', (0.35, 0.35, 0.37), 0.08, metal=1.0)
    for s in (1, -1):
        p, n = hit((3.2, s * 0.50, 0.535), (-1, 0, 0))
        if p is None:
            continue
        q = n.to_track_quat('X', 'Z')
        def lensy(nm, m, sc, out):
            o = C.sphere(name + nm, 1.0, p + n * out, m, seg=24)
            o.rotation_mode = 'QUATERNION'
            o.rotation_quaternion = q @ Vector((0, 0, 1)).rotation_difference(Vector((0, 0, 1)))
            o.rotation_quaternion = q
            o.rotation_mode = 'XYZ'
            o.rotation_euler.z += math.radians(-16 * s)
            o.scale = sc
            o.parent = root
            for pg in o.data.polygons:
                pg.use_smooth = True
            return o
        lensy('_lamp_back', black, (0.030, 0.165, 0.032), -0.024)
        lensy('_lamp_refl', chrome_dark, (0.026, 0.150, 0.028), -0.024)
        lights.append(lensy('_drlblade', drl, (0.005, 0.135, 0.0045), 0.008))
        lensy('_lamp_glass', glass, (0.020, 0.170, 0.036), -0.002)
    # a low, wide intake in the nose
    p, n = hit((3.2, 0.0, 0.33), (-1, 0, 0))
    if p is not None:
        grille = C.mat(name + '_grille', (0.008, 0.008, 0.009), 0.6)
        g = C.sphere(name + '_intake', 1.0, p - n * 0.035, grille, seg=32)
        g.scale = (0.08, 0.50, 0.075)
        g.parent = root
    p, n = hit((-3.0, 0.0, 0.70), (1, 0, 0))
    if p is not None:
        tb = C.box(name + '_tail', (0.012, 1.10, 0.020), p + n * 0.002, tail)
        tb.rotation_euler = n.to_track_quat('-X', 'Z').to_euler()
        tb.parent = root
    for s in (1, -1):
        ex = C.cyl(name + '_exhaust', 0.045, 0.12, (-2.27, s * 0.42, 0.30), C.mat(name + '_chrome', (0.8, 0.8, 0.82), 0.1, metal=1.0),
                   rot=(0, 90, 0), verts=24)
        ex.parent = root
    # wheels
    wheels, calipers = [], []
    for i, xa in enumerate((AXLE_F, AXLE_R)):
        for s in (1, -1):
            w, cp = wheel(f'{name}_wheel{i}{"L" if s > 0 else "R"}', s, (tyre, rim, disc, cal))
            w.location = (xa, s * TRACK, WHEEL_R)
            w.parent = root
            cp.location = (xa + 0.05, s * (TRACK - 0.04), WHEEL_R)
            cp.parent = root
            wheels.append(w)
    root.location = loc
    root.rotation_euler = (0, 0, math.radians(heading))
    return dict(root=root, body=body, wheels=wheels, drl=drl, tail=tail, glass=glass, paint=pearl, lights=lights)


def drive(car, path, f0, f1, ease_in=True):
    """Key the car along [(x, y)] points between frames f0..f1 (heading follows the path), wheels rolling."""
    pts = [Vector((p[0], p[1], 0)) for p in path]
    seg = [(b - a).length for a, b in zip(pts, pts[1:])]
    total = sum(seg)
    root = car['root']
    z0 = root.location.z
    for f in range(f0, f1 + 1):
        u = (f - f0) / max(1, f1 - f0)
        s = (u * u if ease_in else u) * total
        acc = 0.0
        for i, l in enumerate(seg):
            if acc + l >= s or i == len(seg) - 1:
                k = (s - acc) / max(1e-6, l)
                p = pts[i].lerp(pts[i + 1], min(1, k))
                d = pts[i + 1] - pts[i]
                break
            acc += l
        root.location = (p.x, p.y, z0)
        root.rotation_euler = (0, 0, math.atan2(d.y, d.x))
        root.keyframe_insert('location', frame=f)
        root.keyframe_insert('rotation_euler', frame=f)
        for w in car['wheels']:
            w.rotation_euler = (0, s / WHEEL_R, 0)
            w.keyframe_insert('rotation_euler', frame=f)
