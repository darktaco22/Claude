"""The slab: an unbadged early-80s boxy luxury sedan done up Houston style, for Dead Man Rollin'.

    import slabcar
    car = slabcar.build(trunk_open=True, interior=True)
    car['root']        # empty 'rv_car' at the ground centre; move/animate it (swang = yaw + roll, hop = z)
    car['seats']       # {'driver': Vector, 'passenger': Vector, 'rear_l': ..., 'rear_r': ...} hip points, world
    car['wheels']      # wheel root empties (spin them about local X)
    car['lid']         # trunk lid object (rotate about its hinge empty car['lid_hinge'])

Candy grape paint over silver flake with a deep clear coat, cream vinyl roof, chrome everywhere, waterfall grille,
quad headlamps, vertical tail lamps, bumper guards; swangas (wire wheels whose spokes poke out in a cone ~26 cm past
the tyre) on vogue whitewalls with gold and red pinstripes; popped trunk with a neon DEAD MAN ROLLIN' sign and two
subwoofers; tufted white leather interior, headrest TVs, a gold chain steering wheel. No brand names or logos.

Axes: the car faces -Y (like the avatars), +X is the driver's side (US left-hand drive), Z up, ground at z = 0.
Body = a loft of cross-sections along Y (lower body) plus a greenhouse loft (glass, pillars, roof); wheel arches are
exact booleans. The interior variant opens the lower body's top over the cabin so cameras can sit inside."""
import math
import os
import sys

import bmesh
import bpy
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(HERE))
import look05  # noqa: E402
import slabchair as sc  # noqa: E402

GRAPE = (0.22, 0.015, 0.42)
FONT = '/root/zach_work/fonts/Anton-Regular.ttf'

# lower body stations: y, z_bottom, z_top (hood / beltline / deck), half width
LOWER = [(-2.81, 0.36, 0.80, 0.925), (-2.77, 0.30, 0.86, 0.955), (-2.60, 0.27, 0.885, 0.972), (-2.20, 0.26, 0.90, 0.975),
         (-1.70, 0.25, 0.925, 0.975), (-1.12, 0.24, 0.965, 0.975), (0.00, 0.24, 0.975, 0.975), (1.30, 0.24, 0.985, 0.975),
         (2.10, 0.25, 0.98, 0.975), (2.55, 0.27, 0.975, 0.972), (2.77, 0.32, 0.955, 0.955), (2.81, 0.38, 0.90, 0.925)]
FRONT_AXLE, REAR_AXLE = -1.56, 1.51
TYRE_R, TYRE_W, TRACK_X = 0.335, 0.215, 0.80
POKE = 0.26
ARCH_R = 0.415
CABIN = (-1.05, 1.28)          # windshield base to rear window base


def _interp(y, col):
    for a, b in zip(LOWER, LOWER[1:]):
        if a[0] <= y <= b[0]:
            t = (y - a[0]) / (b[0] - a[0])
            return a[col] + (b[col] - a[col]) * t
    return LOWER[0][col] if y < LOWER[0][0] else LOWER[-1][col]


def station(y):
    return _interp(y, 1), _interp(y, 2), _interp(y, 3)


def profile(y):
    """Right-side (+X) cross-section of the lower body, bottom centre to top centre: tucked rocker, flat side with
    a slight crease bulge, rounded shoulder, flat deck with a small crown."""
    zb, zt, hw = station(y)
    crease = min(0.66, zt - 0.14)
    return [(0.0, zb), (hw - 0.09, zb), (hw - 0.012, zb + 0.07), (hw, zb + 0.17), (hw + 0.008, crease),
            (hw + 0.002, crease + 0.03), (hw - 0.004, zt - 0.06), (hw - 0.035, zt - 0.012), (hw - 0.11, zt),
            (0.0, zt + 0.012)]


def side_x(y, z):
    """Body surface x (right side) at height z, by interpolating the profile (for trim and seams)."""
    pts = profile(y)[1:-1]
    for (x0, z0), (x1, z1) in zip(pts, pts[1:]):
        if z0 <= z <= z1 or z1 <= z <= z0:
            t = 0 if z1 == z0 else (z - z0) / (z1 - z0)
            return x0 + (x1 - x0) * t
    return pts[0][0] if z < pts[0][1] else pts[-1][0]


def _ring(prof):
    right = prof
    left = [(-x, z) for x, z in reversed(prof[1:-1])]
    return right + left          # bottom centre, right side up, top centre, left side down


def _loft(name, ys, ring_fn, mat_fn=None, cap=True):
    bm = bmesh.new()
    rings = []
    for y in ys:
        rings.append([bm.verts.new((x, y, z)) for x, z in ring_fn(y)])
    n = len(rings[0])
    for i in range(len(rings) - 1):
        for k in range(n):
            a, b = rings[i][k], rings[i][(k + 1) % n]
            c, d = rings[i + 1][(k + 1) % n], rings[i + 1][k]
            try:
                f = bm.faces.new((a, b, c, d))
            except ValueError:
                continue
            if mat_fn:
                f.material_index = mat_fn(i, k, ys[i], ys[i + 1], n)
    if cap:
        bm.faces.new(rings[0])
        bm.faces.new(list(reversed(rings[-1])))
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    return me


# ----------------------------------------------------------------------------- materials
def body_mat(colour=GRAPE):
    """Candy paint outside; seen from inside (backfaces) the same shell reads as cream door trim."""
    m = sc.candy_mat('rv_car_candy', colour)
    n, l = m.node_tree.nodes, m.node_tree.links
    out = n['Material Output']
    paint = n['Principled BSDF']
    trim = n.new('ShaderNodeBsdfPrincipled')
    trim.inputs['Base Color'].default_value = (0.78, 0.74, 0.66, 1)
    trim.inputs['Roughness'].default_value = 0.6
    geo = n.new('ShaderNodeNewGeometry')
    mix = n.new('ShaderNodeMixShader')
    l.new(geo.outputs['Backfacing'], mix.inputs['Fac'])
    l.new(paint.outputs[0], mix.inputs[1])
    l.new(trim.outputs[0], mix.inputs[2])
    l.new(mix.outputs[0], out.inputs['Surface'])
    return m


def glass_mat():
    m = bpy.data.materials.new('rv_car_glass')
    m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (0.32, 0.30, 0.36, 1)    # limo-ish tint
    b.inputs['Transmission Weight'].default_value = 1.0
    b.inputs['IOR'].default_value = 1.0                              # thin pane: no refraction offset
    b.inputs['Roughness'].default_value = 0.0
    b.inputs['Coat Weight'].default_value = 1.0                      # the reflections come from the coat
    b.inputs['Coat IOR'].default_value = 1.52
    b.inputs['Coat Roughness'].default_value = 0.0
    return m


def vinyl_mat():
    m = bpy.data.materials.new('rv_car_vinyl')
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    b = n['Principled BSDF']
    b.inputs['Base Color'].default_value = (0.80, 0.76, 0.66, 1)
    b.inputs['Roughness'].default_value = 0.5
    b.inputs['Coat Weight'].default_value = 0.25
    nz = n.new('ShaderNodeTexNoise')
    nz.inputs['Scale'].default_value = 900.0
    bump = n.new('ShaderNodeBump')
    bump.inputs['Strength'].default_value = 0.25
    bump.inputs['Distance'].default_value = 0.0006
    l.new(nz.outputs['Fac'], bump.inputs['Height'])
    l.new(bump.outputs['Normal'], b.inputs['Normal'])
    return m


def lamp_mat(name, colour, strength, lens=(1, 1, 1)):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*lens, 1)
    b.inputs['Roughness'].default_value = 0.05
    b.inputs['Coat Weight'].default_value = 1.0
    b.inputs['Emission Color'].default_value = (*colour, 1)
    b.inputs['Emission Strength'].default_value = strength
    return m


# ----------------------------------------------------------------------------- parts
def _rod_obj(k, name, pts, r, mat, seg=10):
    bm = bmesh.new()
    for a, b in zip(pts, pts[1:]):
        sc._rod(bm, Vector(a), Vector(b), r, seg)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    return k.obj(name, me, mat=mat)


def _ribbon(k, name, pts, normals, width, mat, lift=0.0015):
    """Flat strip along points (for door seams and painted pinstripes), lifted off the surface by `lift`."""
    bm = bmesh.new()
    prev = None
    for i, (p, nrm) in enumerate(zip(pts, normals)):
        t = (Vector(pts[min(i + 1, len(pts) - 1)]) - Vector(pts[max(i - 1, 0)])).normalized()
        s = t.cross(nrm).normalized() * width / 2
        c = Vector(p) + nrm * lift
        row = (bm.verts.new(c - s), bm.verts.new(c + s))
        if prev:
            bm.faces.new((prev[0], prev[1], row[1], row[0]))
        prev = row
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    return k.obj(name, me, mat=mat, smooth=False)


def _annulus(k, name, r0, r1, thick, centre, side, mat):
    o = look05._tube(name, r0, r1, thick, Matrix.Translation(centre) @ Matrix.Rotation(math.radians(90), 4, 'Y'))
    o.data.materials.append(mat)
    o.parent = k.root
    k.parts.append(o)
    return o


def wheel(k, tag, centre, side, m):
    """Swanga on a vogue whitewall. Built at the origin under its own empty so it can spin about X."""
    e = bpy.data.objects.new(f'rv_car_w{tag}', None)
    bpy.context.scene.collection.objects.link(e)
    e.parent = k.root
    e.location = centre
    root, k.root = k.root, e
    ry = (0, math.radians(90), 0)
    face = side * TYRE_W / 2
    k.cyl(f'rv_car_w{tag}_tyre', TYRE_R, TYRE_W, (0, 0, 0), m['tyre'], ry, seg=72, bevel=0.05)
    f = Vector((face + side * 0.0005, 0, 0))
    _annulus(k, f'rv_car_w{tag}_ww', 0.218, 0.278, 0.004, f, side, m['white'])
    _annulus(k, f'rv_car_w{tag}_gold', 0.283, 0.290, 0.005, f, side, m['gold'])
    _annulus(k, f'rv_car_w{tag}_red', 0.210, 0.2155, 0.005, f, side, m['red'])
    lip_r = 0.205
    k.torus(f'rv_car_w{tag}_lip', lip_r, 0.013, Vector((face + side * 0.006, 0, 0)), m['chrome'], ry)
    k.cyl(f'rv_car_w{tag}_dish', lip_r, 0.012, Vector((face - side * 0.004, 0, 0)), m['chrome'], ry, seg=64)
    k.cyl(f'rv_car_w{tag}_hub', 0.07, 0.03, Vector((face + side * 0.01, 0, 0)), m['chrome'], ry, seg=32)
    apex = Vector((face + side * POKE, 0, 0))
    bm = bmesh.new()
    nsp = 40
    for i in range(nsp):
        a = 2 * math.pi * i / nsp
        tw = 0.35 if i % 2 else -0.35                      # crossed lacing, like real wire wheels
        p0 = Vector((face + side * 0.008, math.cos(a) * lip_r * 0.93, math.sin(a) * lip_r * 0.93))
        p1 = apex + Vector((-side * 0.035, math.cos(a + tw) * 0.045, math.sin(a + tw) * 0.045))
        sc._rod(bm, p0, p1, 0.0042, 6)
    me = bpy.data.meshes.new(f'rv_car_w{tag}_spokes')
    bm.to_mesh(me)
    bm.free()
    k.obj(f'rv_car_w{tag}_spokes', me, mat=m['chrome'])
    k.cyl(f'rv_car_w{tag}_cap', 0.062, 0.07, apex - Vector((side * 0.03, 0, 0)), m['chrome'],
          (0, math.radians(90 * side), 0), r2=0.032)
    for j in range(3):                                     # three-bar knock-off spinner, gold
        a = math.radians(90 + 120 * j)
        k.box(f'rv_car_w{tag}_spin{j}', (0.014, 0.085, 0.024),
              apex + Vector((side * 0.012, math.cos(a) * 0.045, math.sin(a) * 0.045)), m['gold'], bevel=0.005,
              rot=(a - math.radians(90), 0, 0))
    k.root = root
    return e


def _seat(k, name, x, y0, y1, z_seat, back_top, w, m, tilt=12):
    """Tufted bucket/bench: cushion from y0 (front) to y1, back leaning rearward by tilt degrees."""
    k.box(f'{name}_cush', (w, y1 - y0, 0.14), (x, (y0 + y1) / 2, z_seat - 0.07), m['tuft'], bevel=0.04)
    h = back_top - z_seat
    t = math.radians(tilt)
    c = Vector((x, y1 + 0.06 + math.sin(t) * h / 2, z_seat + h / 2))
    return k.box(f'{name}_back', (w, 0.13, h), c, m['tuft'], bevel=0.045, rot=(-t, 0, 0))


def build(trunk_open=True, interior=True, colour=GRAPE, name='rv_car'):
    root = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(root)
    k = sc.Kit(root)
    m = dict(paint=body_mat(colour), chrome=sc.chrome_mat('rv_car_chrome'), glass=glass_mat(), vinyl=vinyl_mat(),
             tyre=sc.plain('rv_car_tyre', (0.012, 0.012, 0.013), 0.75), white=sc.plain('rv_car_ww', (0.92, 0.92, 0.9), 0.45),
             gold=sc.plain('rv_car_gold', (1.0, 0.70, 0.28), 0.1, metal=1.0),
             red=sc.plain('rv_car_red', (0.7, 0.02, 0.02), 0.35),
             black=sc.plain('rv_car_black', (0.012, 0.012, 0.014), 0.5),
             liner=sc.plain('rv_car_liner', (0.006, 0.006, 0.007), 0.9),
             rubber=sc.plain('rv_car_rubber', (0.02, 0.02, 0.022), 0.6),
             tuft=sc.tufted_mat('rv_car_tuft', (0.90, 0.88, 0.84)),
             carpet=sc.plain('rv_car_carpet', (0.05, 0.03, 0.07), 0.95),
             wood=sc.plain('rv_car_wood', (0.16, 0.06, 0.025), 0.25),
             head=lamp_mat('rv_car_headlamp', (1.0, 0.95, 0.85), 6.0),
             amber=lamp_mat('rv_car_amber', (1.0, 0.45, 0.05), 3.0, (1.0, 0.55, 0.15)),
             tail=lamp_mat('rv_car_tail', (1.0, 0.0, 0.0), 1.2, (0.35, 0.0, 0.0)),
             pink=sc.plain('rv_car_neon_pink', (1, 0.3, 0.7), 0.3, emit=(1.0, 0.12, 0.55), strength=7.0),
             blue=sc.plain('rv_car_neon_blue', (0.1, 0.5, 1.0), 0.3, emit=(0.1, 0.45, 1.0), strength=7.0),
             screen=sc.plain('rv_car_screen', (0.05, 0.1, 0.2), 0.15, emit=(0.4, 0.65, 1.0), strength=2.0),
             plate=sc.plain('rv_car_plate', (0.9, 0.9, 0.86), 0.4))

    # --- lower body: loft, then wheel arches by exact boolean, then (interior) open the cabin top
    ys = [LOWER[0][0]] + [y / 100 for y in range(-277, 278, 6)] + [LOWER[-1][0]]
    ys = sorted(set(round(y, 4) for y in ys))
    me = _loft('rv_car_body_raw', ys, lambda y: _ring(profile(y)))
    body = k.obj('rv_car_body', me, mat=m['paint'])
    body.data.materials.append(m['liner'])
    cutters = []
    for ay in (FRONT_AXLE, REAR_AXLE):
        cb = bmesh.new()
        bmesh.ops.create_cone(cb, cap_ends=True, segments=72, radius1=ARCH_R, radius2=ARCH_R, depth=2.4)
        cm = bpy.data.meshes.new('rv_arch_cut')
        cb.to_mesh(cm)
        cb.free()
        co = bpy.data.objects.new('rv_arch_cut', cm)
        bpy.context.scene.collection.objects.link(co)
        co.location = (0, ay, TYRE_R + 0.01)
        co.rotation_euler = (0, math.radians(90), 0)
        co.data.materials.append(m['liner'])
        cutters.append(co)
    for co in cutters:
        bo = body.modifiers.new('arch', 'BOOLEAN')
        bo.operation = 'DIFFERENCE'
        bo.solver = 'EXACT'
        bo.material_mode = 'TRANSFER'
        bo.object = co
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    new = bpy.data.meshes.new_from_object(body.evaluated_get(dg))
    body.modifiers.clear()
    body.data = new
    for co in cutters:
        bpy.data.objects.remove(co)
    if interior:
        bm = bmesh.new()
        bm.from_mesh(body.data)
        drop = [f for f in bm.faces if CABIN[0] + 0.02 < f.calc_center_median().y < CABIN[1] - 0.02
                and f.normal.z > 0.6 and f.calc_center_median().z > 0.9 and abs(f.calc_center_median().x) < 0.85]
        bmesh.ops.delete(bm, geom=drop, context='FACES')
        bm.to_mesh(body.data)
        bm.free()
    if trunk_open:      # cut the trunk well
        cb = bmesh.new()
        bmesh.ops.create_cube(cb, size=1.0)
        cm = bpy.data.meshes.new('rv_trunk_cut')
        cb.to_mesh(cm)
        cb.free()
        co = bpy.data.objects.new('rv_trunk_cut', cm)
        bpy.context.scene.collection.objects.link(co)
        co.location = (0, 2.02, 1.0)
        co.scale = (1.66, 1.22, 0.76)
        co.data.materials.append(m['carpet'])
        bo = body.modifiers.new('trunk', 'BOOLEAN')
        bo.operation = 'DIFFERENCE'
        bo.solver = 'EXACT'
        bo.material_mode = 'TRANSFER'
        bo.object = co
        bpy.context.view_layer.update()
        dg = bpy.context.evaluated_depsgraph_get()
        new = bpy.data.meshes.new_from_object(body.evaluated_get(dg))
        body.modifiers.clear()
        body.data = new
        bpy.data.objects.remove(co)
    for p in body.data.polygons:
        p.use_smooth = True
    es = body.modifiers.new('crisp', 'EDGE_SPLIT')
    es.split_angle = math.radians(40)

    # --- greenhouse: glass, pillars, vinyl roof
    def roof_z(y):
        if y < -0.30:
            t = (y - CABIN[0]) / (-0.30 - CABIN[0])
            return station(y)[1] + (1.415 - station(y)[1]) * (math.sin(t * math.pi / 2) ** 0.8)
        if y <= 0.74:
            return 1.415 + 0.012 * math.sin((y + 0.30) / 1.04 * math.pi)
        t = (y - 0.74) / (CABIN[1] - 0.74)
        return 1.415 + (station(y)[1] - 1.415) * (t ** 1.25)

    def gh_ring(y):
        zb = station(y)[1] + 0.004
        zt = max(zb + 0.0005, roof_z(y))
        h = (zt - zb) / 0.43
        hb = 0.885
        ht = hb + (0.735 - hb) * min(1.0, h)
        prof = [(0.0, zb - 0.02), (hb, zb), (ht, zt - 0.035 * min(1, h)), (ht - 0.05 * min(1, h), zt), (0.0, zt + 0.014 * min(1, h))]
        return _ring(prof)

    GLASS, PAINT, VINYL, CHROME = 0, 1, 2, 3

    def gh_mat(i, kk, y0, y1, n):
        ym = (y0 + y1) / 2
        half = n // 2
        seg = kk if kk < half else n - 1 - kk           # mirror: 0 bottom, 1 side glass, 2 roof edge, 3 roof
        if seg == 0:
            return PAINT
        if seg == 1:          # side: door glass, B pillar, C pillar (vinyl, formal roof)
            if -0.98 < ym < -0.20 or -0.10 < ym < 0.60:
                return GLASS
            return VINYL if ym >= 0.60 else PAINT
        if ym < -0.31:
            return GLASS      # windshield
        if ym > 0.82:
            return GLASS      # rear window
        return VINYL

    gys = [CABIN[0] + (CABIN[1] - CABIN[0]) * i / 60 for i in range(61)]
    gme = _loft('rv_car_greenhouse', gys, gh_ring, gh_mat, cap=False)
    gh = k.obj('rv_car_greenhouse', gme)
    for mm in (m['glass'], m['paint'], m['vinyl'], m['chrome']):
        gh.data.materials.append(mm)
    # remove the bottom faces (belt level), so the cabin is open to the interior
    bm = bmesh.new()
    bm.from_mesh(gh.data)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if abs(f.normal.z) > 0.9 and f.calc_center_median().z < 1.05],
                     context='FACES')
    bm.to_mesh(gh.data)
    bm.free()
    for p in gh.data.polygons:
        p.use_smooth = True
    es = gh.modifiers.new('crisp', 'EDGE_SPLIT')
    es.split_angle = math.radians(35)
    # chrome window surrounds: along the belt, the windshield and rear window edges, the door frames
    for sx in (1, -1):
        belt = [(sx * 0.887, y, station(y)[1] + 0.006) for y in gys[2:-2]]
        _rod_obj(k, f'rv_car_beltchrome{sx}', belt, 0.007, m['chrome'])
        edge = []
        for y in gys:
            r = gh_ring(y)
            edge.append((sx * r[2][0], y, r[2][1]))
        _rod_obj(k, f'rv_car_drip{sx}', edge, 0.0065, m['chrome'])
        for yb in (-0.15,):
            r = gh_ring(yb)
            _rod_obj(k, f'rv_car_bpillar{sx}', [(sx * 0.888, yb, r[1][1]), (sx * r[2][0], yb, r[2][1])], 0.03, m['black'])

    # --- chrome bumpers, guards, grille, lamps
    for end, yb in (('f', LOWER[0][0] - 0.07), ('r', LOWER[-1][0] + 0.07)):
        sgn = -1 if end == 'f' else 1
        k.box(f'rv_car_bumper_{end}', (1.98, 0.17, 0.19), (0, yb, 0.40), m['chrome'], bevel=0.035)
        k.box(f'rv_car_bumpstrip_{end}', (1.9, 0.02, 0.035), (0, yb + sgn * 0.085, 0.40), m['rubber'], bevel=0.008)
        for gx in (-0.42, 0.42):
            k.box(f'rv_car_guard_{end}{gx}', (0.07, 0.11, 0.26), (gx, yb + sgn * 0.08, 0.41), m['chrome'], bevel=0.03)
            k.box(f'rv_car_guardpad_{end}{gx}', (0.05, 0.02, 0.16), (gx, yb + sgn * 0.135, 0.41), m['rubber'], bevel=0.008)
        for sx in (1, -1):    # bumper wraps round the corners
            k.box(f'rv_car_bumpwrap_{end}{sx}', (0.16, 0.34, 0.18), (sx * 0.92, yb - sgn * 0.12, 0.40), m['chrome'],
                  bevel=0.04)
    yf = LOWER[0][0]
    k.box('rv_car_grille_back', (0.84, 0.03, 0.30), (0, yf - 0.005, 0.63), m['black'], bevel=0.004)
    k.box('rv_car_grille_frame', (0.90, 0.05, 0.36), (0, yf - 0.02, 0.63), m['chrome'], bevel=0.012)
    k.box('rv_car_grille_inner', (0.84, 0.06, 0.30), (0, yf - 0.022, 0.63), m['black'], bevel=0.002)
    for i in range(19):       # waterfall bars
        x = -0.40 + 0.8 * i / 18
        k.box(f'rv_car_gbar{i}', (0.012, 0.035, 0.29), (x, yf - 0.035, 0.63), m['chrome'], bevel=0.004)
    k.box('rv_car_grille_crown', (0.92, 0.07, 0.03), (0, yf - 0.025, 0.82), m['chrome'], bevel=0.01)
    for sx in (1, -1):
        for j, x in enumerate((0.55, 0.75)):
            k.box(f'rv_car_hl_bezel{sx}{j}', (0.19, 0.03, 0.12), (sx * x, yf + 0.03, 0.66), m['chrome'], bevel=0.01)
            k.box(f'rv_car_hl{sx}{j}', (0.165, 0.02, 0.095), (sx * x, yf + 0.012, 0.66), m['head'], bevel=0.006)
        k.box(f'rv_car_amber{sx}', (0.05, 0.16, 0.12), (sx * 0.955, yf + 0.13, 0.66), m['amber'], bevel=0.01)
        k.box(f'rv_car_park{sx}', (0.2, 0.02, 0.05), (sx * 0.62, yf - 0.03, 0.50), m['amber'], bevel=0.008)
        # tall vertical tail lamps in the rear fender ends, with chrome bezels
        yr = LOWER[-1][0]
        k.box(f'rv_car_tail{sx}', (0.10, 0.04, 0.42), (sx * 0.875, yr + 0.005, 0.70), m['tail'], bevel=0.01)
        k.box(f'rv_car_tailbez{sx}', (0.125, 0.03, 0.45), (sx * 0.875, yr - 0.005, 0.70), m['chrome'], bevel=0.01)
        k.box(f'rv_car_tailband{sx}', (0.55, 0.03, 0.09), (sx * 0.47, yr - 0.004, 0.72), m['tail'], bevel=0.008)
        # mirrors and door handles
        mz = station(-0.95)[1] + 0.06
        k.box(f'rv_car_mirror{sx}', (0.11, 0.05, 0.08), (sx * 1.03, -0.92, mz), m['chrome'], bevel=0.02)
        k.box(f'rv_car_mirrorarm{sx}', (0.1, 0.03, 0.03), (sx * 0.97, -0.92, mz - 0.04), m['chrome'], bevel=0.008)
        for yh in (-0.32, 0.50):
            z = station(yh)[1] - 0.09
            k.box(f'rv_car_handle{sx}{yh}', (0.012, 0.15, 0.03), (sx * (side_x(yh, z) + 0.006), yh, z), m['chrome'],
                  bevel=0.006)
    # licence plates (made up): front on the bumper, rear on the tail panel
    for end, y, rx in (('f', LOWER[0][0] - 0.165, math.radians(90)), ('r', LOWER[-1][0] + 0.16, math.radians(90))):
        rot = (rx, 0, 0 if end == 'f' else math.radians(180))
        pz = 0.40 if end == 'f' else 0.58
        k.box(f'rv_car_plate_{end}', (0.30, 0.15, 0.006), (0, y, pz), m['plate'], bevel=0.003, rot=rot)
        k.text(f'rv_car_platetxt_{end}', 'DMR 22', 0.07, (0, y + (-0.005 if end == 'f' else 0.005), pz), rot, m['black'],
               FONT, 0.001)

    # --- side trim: body-side molding along the crease (skips the arches), rocker chrome, door seams
    for sx in (1, -1):
        for y0, y1 in ((-2.6, FRONT_AXLE - ARCH_R - 0.03), (FRONT_AXLE + ARCH_R + 0.03, REAR_AXLE - ARCH_R - 0.03),
                       (REAR_AXLE + ARCH_R + 0.03, 2.6)):
            pts = []
            for i in range(13):
                y = y0 + (y1 - y0) * i / 12
                zb, zt, hw = station(y)
                cz = min(0.66, zt - 0.14)
                pts.append((sx * (hw + 0.012), y, cz + 0.012))
            _rod_obj(k, f'rv_car_moldchrome{sx}{y0:.1f}', pts, 0.008, m['chrome'])
        rk = [(sx * (station(y)[2] - 0.005), y, station(y)[0] + 0.075)
              for y in [FRONT_AXLE + ARCH_R + 0.03 + i * (REAR_AXLE - FRONT_AXLE - 2 * ARCH_R - 0.06) / 12 for i in range(13)]]
        _rod_obj(k, f'rv_car_rocker{sx}', rk, 0.012, m['chrome'])
        for ys_ in (-1.02, -0.15, 0.66):
            zb, zt, hw = station(ys_)
            zs = [zb + 0.08 + (zt - 0.05 - zb - 0.08) * i / 14 for i in range(15)]
            pts = [(sx * side_x(ys_, z), ys_, z) for z in zs]
            _ribbon(k, f'rv_car_seam{sx}{ys_}', pts, [Vector((sx, 0, 0))] * len(pts), 0.004, m['liner'], lift=0.0012)
        # gold pinstripe along the shoulder: the custom-paint touch
        ps = [(sx * side_x(y, station(y)[1] - 0.075), y, station(y)[1] - 0.075) for y in [-2.5 + i * 5.0 / 60 for i in range(61)]]
        _ribbon(k, f'rv_car_pin{sx}', ps, [Vector((sx, 0, 0))] * len(ps), 0.006, m['gold'], lift=0.0015)

    # --- wheels
    wheels = []
    for tag, ay in (('f', FRONT_AXLE), ('r', REAR_AXLE)):
        for sx in (1, -1):
            wheels.append(wheel(k, f'{tag}{sx}', (sx * TRACK_X, ay, TYRE_R), sx, m))

    # --- interior
    seats = {}
    if interior:
        k.box('rv_car_floor', (1.80, CABIN[1] - CABIN[0] + 0.2, 0.04), (0, (CABIN[0] + CABIN[1]) / 2, 0.20), m['carpet'],
              bevel=0)
        k.box('rv_car_dash', (1.78, 0.34, 0.20), (0, CABIN[0] + 0.12, 0.88), m['wood'], bevel=0.05)
        k.box('rv_car_dashpad', (1.78, 0.30, 0.06), (0, CABIN[0] + 0.10, 0.99), m['black'], bevel=0.03)
        k.box('rv_car_cluster', (0.42, 0.02, 0.11), (0.40, CABIN[0] + 0.30, 0.90), m['screen'], bevel=0.008)
        for sx, role in ((1, 'driver'), (-1, 'passenger')):
            # seat height from a real sedan (hip ~0.47 m, eyes ~1.23 m): the first build sat him 20 cm higher and his
            # cap went through the roof (1.44 m)
            _seat(k, f'rv_car_front{sx}', sx * 0.40, -0.52, -0.02, 0.34, 0.98, 0.62, m, tilt=14)
            seats[role] = Vector((sx * 0.40, -0.12, 0.38))
            hr = k.box(f'rv_car_hr{sx}', (0.30, 0.10, 0.17), (sx * 0.40, 0.11, 1.07), m['tuft'], bevel=0.04)
            k.box(f'rv_car_hrtv{sx}', (0.24, 0.02, 0.15), (sx * 0.40, 0.17, 1.07), m['black'], bevel=0.008)
            k.box(f'rv_car_hrscr{sx}', (0.205, 0.004, 0.12), (sx * 0.40, 0.181, 1.07), m['screen'], bevel=0)
        _seat(k, 'rv_car_rear', 0, 0.42, 0.92, 0.55, 1.10, 1.62, m, tilt=18)
        seats['rear_l'] = Vector((0.40, 0.78, 0.58))
        seats['rear_r'] = Vector((-0.40, 0.78, 0.58))
        # gold chain steering wheel on a chrome column
        col_top = Vector((0.40, CABIN[0] + 0.42, 0.93))
        _rod_obj(k, 'rv_car_column', [(0.40, CABIN[0] + 0.18, 0.80), tuple(col_top)], 0.03, m['chrome'])
        bm = bmesh.new()
        R = 0.19
        tilt = Matrix.Rotation(math.radians(-62), 3, 'X')
        nlink = 46
        for i in range(nlink):
            a = 2 * math.pi * i / nlink
            p = Vector((math.cos(a) * R, math.sin(a) * R, 0))
            t = Vector((-math.sin(a), math.cos(a), 0))
            Rl = look05._frame(t, Vector((math.cos(a), math.sin(a), 0))) @ Matrix.Rotation(math.radians(90 if i % 2 else 0), 3, 'X')
            look05._torus(bm, col_top + tilt @ p, tilt @ Rl, 0.016, 0.010, 0.0042, seg=14, rseg=6)
        for j in range(3):
            a = math.radians(-90 + 120 * j)
            sc._rod(bm, col_top, col_top + tilt @ Vector((math.cos(a) * R, math.sin(a) * R, 0)), 0.008, 8)
        me = bpy.data.meshes.new('rv_car_chainwheel')
        bm.to_mesh(me)
        bm.free()
        k.obj('rv_car_chainwheel', me, mat=m['gold'])

    # --- trunk: open lid with the neon sign, subwoofers in the well
    lid = hinge = None
    if trunk_open:
        y0, y1, zt = 1.42, 2.66, station(2.0)[1]
        hinge = bpy.data.objects.new('rv_car_lid_hinge', None)
        bpy.context.scene.collection.objects.link(hinge)
        hinge.parent = root
        hinge.location = (0, y0, zt + 0.01)
        root_, k.root = k.root, hinge
        L = y1 - y0
        lid = k.box('rv_car_lid', (1.66, L, 0.04), (0, L / 2, 0.0), m['paint'], bevel=0.015)
        k.box('rv_car_lid_in', (1.56, L - 0.08, 0.006), (0, L / 2, -0.024),
              sc.plain('rv_car_lidpanel', (0.004, 0.004, 0.006), 0.4), bevel=0)      # glossy black: neon pops
        # underside faces -Z in the lid frame; when the lid is up it faces the camera behind the car
        trot = (0, math.radians(180), 0)          # face -Z, read toward -X, up along the lid (+Y)
        k.text('rv_car_sign1', 'DEAD MAN', 0.34, (0, L * 0.70, -0.03), trot, m['pink'], FONT, 0.008)
        k.text('rv_car_sign2', "ROLLIN'", 0.42, (0, L * 0.33, -0.03), trot, m['blue'], FONT, 0.008)
        border = [(-0.74, 0.06, -0.03), (0.74, 0.06, -0.03), (0.74, L - 0.06, -0.03), (-0.74, L - 0.06, -0.03),
                  (-0.74, 0.06, -0.03)]
        _rod_obj(k, 'rv_car_neonframe', border, 0.008, m['pink'])
        hinge.rotation_euler = (math.radians(72), 0, 0)
        k.root = root_
        # sub box facing back and up, with two 15" woofers and a chrome trim ring each
        k.box('rv_car_subbox', (1.4, 0.36, 0.40), (0, 2.25, 0.78), m['carpet'], bevel=0.02, rot=(math.radians(-25), 0, 0))
        n_ = Vector((0, math.cos(math.radians(25)), math.sin(math.radians(25))))
        for sx in (1, -1):
            c = Vector((sx * 0.34, 2.25, 0.78)) + n_ * 0.185
            rot = n_.to_track_quat('Z', 'Y').to_euler()
            k.cyl(f'rv_car_woofer{sx}', 0.17, 0.02, c, m['chrome'], tuple(rot), r2=0.16)
            k.cyl(f'rv_car_cone{sx}', 0.15, 0.05, c - n_ * 0.012, m['black'], tuple(rot), r2=0.05)
            k.cyl(f'rv_car_dust{sx}', 0.04, 0.03, c + n_ * 0.006, m['chrome'], tuple(rot))
        k.box('rv_car_trunkneon', (1.5, 0.015, 0.015), (0, 1.48, 0.98), m['blue'], bevel=0.005)
        # a spot aimed back into the trunk and up at the lid: as a point light it shone forward through the rear
        # window and printed a bright parallelogram on the headliner
        Lt = bpy.data.lights.new('rv_car_trunkglow', 'SPOT')
        Lt.energy, Lt.color, Lt.shadow_soft_size = 18, (1.0, 0.4, 0.85), 0.2
        Lt.spot_size, Lt.spot_blend = math.radians(130), 0.5
        lo = k.obj('rv_car_trunkglow', Lt, (0, 2.5, 1.02), smooth=False)
        lo.rotation_mode = 'XYZ'
        lo.rotation_euler = Vector((0, 1, 0.6)).to_track_quat('-Z', 'Y').to_euler()
        lo.visible_camera = False
    return dict(root=root, parts=k.parts, seats=seats, wheels=wheels, lid=lid, lid_hinge=hinge, mats=m)
