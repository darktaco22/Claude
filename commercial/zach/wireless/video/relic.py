"""RELIC: Zach as a cast-hydrostone bust in the Arsham "future relic" manner (see TREATMENT.md).

    import relic
    b = relic.build()          # bust standing in its plinth, crystals, shades, chain, chip
    relic.erode(b, frame, amount)   # key how far the erosion has spread (0..1)

The avatar stands upright inside a solid plinth whose top is the bust's cut line, so no mesh cutting is needed:
everything below the chest is hidden in the block. Crystals are hexagonal prisms with pointed tips, clustered in
eroded patches found by ray casts onto the posed body.
"""
import math
import os
import random
import sys

import bmesh
import bpy
from mathutils import Matrix, Quaternion, Vector
from mathutils.bvhtree import BVHTree

HERE = os.path.dirname(os.path.abspath(__file__))
ZACH = os.path.dirname(os.path.dirname(HERE))
for p in (HERE, ZACH, os.path.join(os.path.dirname(ZACH), 'tools')):
    if p not in sys.path:
        sys.path.insert(0, p)
import zach  # noqa: E402

CUT_Z = 1.30            # top of the plinth = the bust's cut line
STONE = (0.44, 0.45, 0.46)


# ----------------------------------------------------------------------------- materials
def _n(nt, kind, loc=(0, 0), **inputs):
    node = nt.nodes.new(kind)
    node.location = loc
    for k, v in inputs.items():
        node.inputs[k].default_value = v
    return node


def stone_mat(name='relic_stone', colour=STONE, spots=(), fine=1.0):
    """Hydrostone: matte cast plaster with fine pitting and faint casting swirl. Around each spot empty the surface
    breaks up (darker, rougher, cracked) out to the spot's 'radius' x the material's erode value."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = _n(nt, 'ShaderNodeOutputMaterial', (900, 0))
    bsdf = _n(nt, 'ShaderNodeBsdfPrincipled', (600, 0))
    bsdf.inputs['Roughness'].default_value = 0.78
    bsdf.inputs['Specular IOR Level'].default_value = 0.35
    nt.links.new(bsdf.outputs[0], out.inputs[0])
    tc = _n(nt, 'ShaderNodeTexCoord', (-1400, 0))
    # pitting + casting swirl
    pit = _n(nt, 'ShaderNodeTexNoise', (-1100, 200), Scale=900.0 * fine, Detail=4.0, Roughness=0.65)
    nt.links.new(tc.outputs['Object'], pit.inputs['Vector'])
    swirl = _n(nt, 'ShaderNodeTexNoise', (-1100, 0), Scale=9.0, Detail=6.0, Roughness=0.55, Distortion=0.4)
    nt.links.new(tc.outputs['Object'], swirl.inputs['Vector'])
    tone = _n(nt, 'ShaderNodeMapRange', (-850, 0))
    tone.inputs['From Min'].default_value, tone.inputs['From Max'].default_value = 0.3, 0.7
    tone.inputs['To Min'].default_value, tone.inputs['To Max'].default_value = 0.93, 1.05
    nt.links.new(swirl.outputs['Fac'], tone.inputs['Value'])
    base = _n(nt, 'ShaderNodeMix', (-600, 0))
    base.data_type = 'RGBA'
    base.blend_type = 'MULTIPLY'
    base.inputs['Factor'].default_value = 1.0
    base.inputs['A'].default_value = (*colour, 1)
    nt.links.new(tone.outputs['Result'], base.inputs['B'])
    erode = _n(nt, 'ShaderNodeValue', (-1400, -400))
    erode.name = erode.label = 'erode'
    erode.outputs[0].default_value = 1.0
    # spot mask = max over spots of smooth falloff(distance / (radius * erode)) broken by noise
    mask = None
    for i, (emp, radius) in enumerate(spots):
        sc = _n(nt, 'ShaderNodeTexCoord', (-1400, -600 - 220 * i))
        sc.object = emp
        ln = _n(nt, 'ShaderNodeVectorMath', (-1200, -600 - 220 * i))
        ln.operation = 'LENGTH'
        nt.links.new(sc.outputs['Object'], ln.inputs[0])
        rr = _n(nt, 'ShaderNodeMath', (-1050, -600 - 220 * i))
        rr.operation = 'MULTIPLY'
        rr.inputs[1].default_value = radius
        nt.links.new(erode.outputs[0], rr.inputs[0])
        div = _n(nt, 'ShaderNodeMath', (-900, -600 - 220 * i))
        div.operation = 'DIVIDE'
        nt.links.new(ln.outputs['Value'], div.inputs[0])
        nt.links.new(rr.outputs[0], div.inputs[1])
        mask = div if mask is None else _min(nt, mask, div)
    crack_col = colour
    if mask is not None:
        brk = _n(nt, 'ShaderNodeTexNoise', (-900, -300), Scale=60.0, Detail=8.0, Roughness=0.7)
        nt.links.new(tc.outputs['Object'], brk.inputs['Vector'])
        wob = _n(nt, 'ShaderNodeMath', (-700, -300))
        wob.operation = 'MULTIPLY_ADD'
        wob.inputs[1].default_value = 0.7
        wob.inputs[2].default_value = -0.35
        nt.links.new(brk.outputs['Fac'], wob.inputs[0])
        d = _n(nt, 'ShaderNodeMath', (-550, -300))
        d.operation = 'ADD'
        nt.links.new(mask.outputs[0], d.inputs[0])
        nt.links.new(wob.outputs[0], d.inputs[1])
        ramp = _n(nt, 'ShaderNodeMapRange', (-400, -300))
        ramp.inputs['From Min'].default_value, ramp.inputs['From Max'].default_value = 1.15, 0.85
        nt.links.new(d.outputs[0], ramp.inputs['Value'])
        # cracks: Voronoi edges that fade out beyond the eroded patch
        vor = _n(nt, 'ShaderNodeTexVoronoi', (-900, -500), Scale=120.0, Randomness=1.0)
        vor.feature = 'DISTANCE_TO_EDGE'
        nt.links.new(tc.outputs['Object'], vor.inputs['Vector'])
        cr = _n(nt, 'ShaderNodeMapRange', (-700, -500))
        cr.inputs['From Min'].default_value, cr.inputs['From Max'].default_value = 0.0, 0.035
        cr.inputs['To Min'].default_value, cr.inputs['To Max'].default_value = 1.0, 0.0
        nt.links.new(vor.outputs['Distance'], cr.inputs['Value'])
        near = _n(nt, 'ShaderNodeMapRange', (-550, -600))
        near.inputs['From Min'].default_value, near.inputs['From Max'].default_value = 1.9, 1.0
        nt.links.new(d.outputs[0], near.inputs['Value'])
        crk = _n(nt, 'ShaderNodeMath', (-400, -550))
        crk.operation = 'MULTIPLY'
        nt.links.new(cr.outputs['Result'], crk.inputs[0])
        nt.links.new(near.outputs['Result'], crk.inputs[1])
        dmg = _max(nt, ramp, crk)
        dark = _n(nt, 'ShaderNodeMix', (-200, 0))
        dark.data_type = 'RGBA'
        nt.links.new(dmg.outputs[0], dark.inputs['Factor'])
        nt.links.new(base.outputs['Result'], dark.inputs['A'])
        dark.inputs['B'].default_value = (crack_col[0] * 0.42, crack_col[1] * 0.44, crack_col[2] * 0.47, 1)
        nt.links.new(dark.outputs['Result'], bsdf.inputs['Base Color'])
        bump = _n(nt, 'ShaderNodeBump', (300, -300), Strength=0.35, Distance=0.002)
        hmix = _n(nt, 'ShaderNodeMath', (100, -300))
        hmix.operation = 'MULTIPLY_ADD'
        hmix.inputs[1].default_value = -1.0
        nt.links.new(dmg.outputs[0], hmix.inputs[0])
        nt.links.new(pit.outputs['Fac'], hmix.inputs[2])
        nt.links.new(hmix.outputs[0], bump.inputs['Height'])
        nt.links.new(bump.outputs[0], bsdf.inputs['Normal'])
    else:
        nt.links.new(base.outputs['Result'], bsdf.inputs['Base Color'])
        bump = _n(nt, 'ShaderNodeBump', (300, -300), Strength=0.25, Distance=0.002)
        nt.links.new(pit.outputs['Fac'], bump.inputs['Height'])
        nt.links.new(bump.outputs[0], bsdf.inputs['Normal'])
    return m


def _min(nt, a, b):
    n = nt.nodes.new('ShaderNodeMath')
    n.operation = 'MINIMUM'
    nt.links.new(a.outputs[0], n.inputs[0])
    nt.links.new(b.outputs[0], n.inputs[1])
    return n


def _max(nt, a, b):
    n = nt.nodes.new('ShaderNodeMath')
    n.operation = 'MAXIMUM'
    nt.links.new(a.outputs[0], n.inputs[0])
    nt.links.new(b.outputs[0], n.inputs[1])
    return n


def crystal_mat(name='relic_crystal', tint=(0.93, 0.97, 1.0)):
    """Blue calcite / selenite: clear with a faint blue body, slightly frosted faces."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*tint, 1)
    b.inputs['Transmission Weight'].default_value = 1.0
    b.inputs['Roughness'].default_value = 0.22
    b.inputs['IOR'].default_value = 1.52
    b.inputs['Coat Weight'].default_value = 0.3
    b.inputs['Coat Roughness'].default_value = 0.02
    tl = nt.nodes.new('ShaderNodeBsdfTranslucent')
    tl.inputs['Color'].default_value = (0.82, 0.9, 1.0, 1)
    mx = nt.nodes.new('ShaderNodeMixShader')
    mx.inputs[0].default_value = 0.4
    nt.links.new(b.outputs[0], mx.inputs[1])
    nt.links.new(tl.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], nt.nodes['Material Output'].inputs['Surface'])
    return m


def black_resin_mat(name='relic_resin'):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (0.012, 0.012, 0.014, 1)
    b.inputs['Roughness'].default_value = 0.06
    b.inputs['Coat Weight'].default_value = 1.0
    b.inputs['Coat Roughness'].default_value = 0.02
    return m


# ----------------------------------------------------------------------------- crystals
def _crystal(bm, base, axis, r, length, twist):
    """One hexagonal prism with a 6-sided pyramid tip, base at `base`, growing along `axis`."""
    axis = axis.normalized()
    q = Vector((0, 0, 1)).rotation_difference(axis) @ Quaternion((0, 0, 1), twist)
    tip_h = r * random.uniform(1.2, 2.0)
    ring0, ring1 = [], []
    for k in range(6):
        a = k * math.pi / 3
        rr = r * random.uniform(0.85, 1.1)
        p = Vector((math.cos(a) * rr, math.sin(a) * rr, 0))
        ring0.append(bm.verts.new(base + q @ (p - Vector((0, 0, r * 0.5)))))
        ring1.append(bm.verts.new(base + q @ (p + Vector((0, 0, length)))))
    tip = bm.verts.new(base + q @ Vector((random.uniform(-0.2, 0.2) * r, random.uniform(-0.2, 0.2) * r, length + tip_h)))
    for k in range(6):
        j = (k + 1) % 6
        bm.faces.new((ring0[k], ring0[j], ring1[j], ring1[k]))
        bm.faces.new((ring1[k], ring1[j], tip))
    bm.faces.new(list(reversed(ring0)))


def cluster(name, centre, normal, radius, count, size=(0.003, 0.011), spread=0.45, seed=1, mat=None):
    """A cluster of crystals growing out of a patch of `radius` around `centre` along `normal`."""
    random.seed(seed)
    bm = bmesh.new()
    n = normal.normalized()
    t = n.orthogonal().normalized()
    b = n.cross(t)
    for i in range(count):
        a = random.uniform(0, 2 * math.pi)
        d = radius * math.sqrt(random.random())
        p = centre + (t * math.cos(a) + b * math.sin(a)) * d
        falloff = 1.0 - 0.6 * (d / radius)
        r = random.uniform(*size) * falloff
        ax = (n + (t * random.uniform(-1, 1) + b * random.uniform(-1, 1)) * spread).normalized()
        _crystal(bm, p - n * 0.0015, ax, r, r * random.uniform(1.2, 3.2), random.uniform(0, math.pi))
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    if mat:
        o.data.materials.append(mat)
    return o


# ----------------------------------------------------------------------------- shades + chain
def shades(rig):
    """Wide one-piece shield shades with a flat top bar, wrapped to the face (rest-pose coordinates: eyes at
    z 1.686, cornea plane y about -0.119). Built before posing, bone-parented to the head."""
    bm = bmesh.new()
    nx, nz = 40, 6
    W, Hh, T = 0.076, 0.0175, 0.004
    grid = {}
    for i in range(nx + 1):
        x = -W + 2 * W * i / nx
        wrap = -0.126 + 4.2 * x * x
        for j in range(nz + 1):
            z = 1.687 - Hh + 2 * Hh * j / nz
            # lower edge curves up toward the temples, a slight dip over the nose
            lower = 1.687 - Hh + 0.010 * (abs(x) / W) ** 2.2 + (0.005 if abs(x) < 0.012 else 0)
            zz = max(z, lower) if j == 0 else z
            for s, dy in ((0, 0.0), (1, T)):
                grid[i, j, s] = bm.verts.new((x, wrap + dy, zz if j else lower))
    for i in range(nx):
        for j in range(nz):
            bm.faces.new((grid[i, j, 0], grid[i + 1, j, 0], grid[i + 1, j + 1, 0], grid[i, j + 1, 0]))
            bm.faces.new((grid[i, j + 1, 1], grid[i + 1, j + 1, 1], grid[i + 1, j, 1], grid[i, j, 1]))
    for i in range(nx):
        for j, s0 in ((0, 0), (nz, 0)):
            a, b_ = grid[i, j, 0], grid[i + 1, j, 0]
            c, d = grid[i + 1, j, 1], grid[i, j, 1]
            bm.faces.new((a, b_, c, d) if j == 0 else (d, c, b_, a))
    for i in (0, nx):
        for j in range(nz):
            q = (grid[i, j, 0], grid[i, j + 1, 0], grid[i, j + 1, 1], grid[i, j, 1])
            bm.faces.new(q if i == 0 else tuple(reversed(q)))
    # temple arms
    for sx in (-1, 1):
        g = bmesh.ops.create_cube(bm, size=1.0)
        for v in g['verts']:
            v.co = Vector((sx * 0.074 + v.co.x * 0.004, -0.035 + v.co.y * 0.11, 1.697 + v.co.z * 0.005))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new('relic_shades')
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new('relic_shades', me)
    bpy.context.scene.collection.objects.link(o)
    for p in me.polygons:
        p.use_smooth = True
    o.modifiers.new('bev', 'BEVEL').width = 0.0012
    bpy.context.view_layer.update()
    zach._bone_parent(o, rig, 'Bip01 Head')
    return o


def _bvh_of(objs):
    dg = bpy.context.evaluated_depsgraph_get()
    verts, polys = [], []
    for o in objs:
        e = o.evaluated_get(dg)
        me = e.to_mesh()
        off = len(verts)
        verts += [o.matrix_world @ v.co for v in me.vertices]
        polys += [[off + i for i in p.vertices] for p in me.polygons]
        e.to_mesh_clear()
    return BVHTree.FromPolygons(verts, polys)


def cuban_chain(body, name='relic_chain', mat=None, links=96):
    """A heavy Cuban link laid round the neck base (posed world space): back and sides on the skin, front hanging in
    a U. Each link is an oval ring lying almost flat on the body (ring axis close to the skin normal), long along
    the chain; alternate links tilt +-35 degrees about the chain direction, which gives the Cuban interlock."""
    bvh = _bvh_of([body])
    raw = []
    for k in range(400):
        a = 2 * math.pi * k / 400
        front = max(0.0, -math.cos(a))
        x, y, z = 0.074 * math.sin(a), 0.07 * -math.cos(a), 1.49 - 0.125 * front ** 1.5
        o = Vector((x * 0.2, 0.02 if front < 0.3 else 0.3 * -1, z + 0.02))
        d = (Vector((x, y, z)) - o).normalized()
        hit = bvh.ray_cast(o + d * 0.4 if front >= 0.3 else o, -d if front >= 0.3 else d)
        p = Vector((x, y, z)) if hit[0] is None else hit[0]
        nn = bvh.find_nearest(p)
        raw.append((p, nn[1] if nn[0] is not None else d))
    # even spacing along the path
    L = [0.0]
    for k in range(1, 401):
        L.append(L[-1] + (raw[k % 400][0] - raw[k - 1][0]).length)
    total = L[-1]
    bm = bmesh.new()
    R, r = total / links * 1.05, 0.0030
    pts = []
    for k in range(links):
        s_ = total * k / links
        i = next(j for j in range(400) if L[j + 1] >= s_)
        p, n = raw[i]
        t = (raw[(i + 3) % 400][0] - raw[i - 3][0]).normalized()
        n = (n - t * n.dot(t)).normalized()
        p = p + n * (r * 1.6)
        pts.append(p)
        b_ = n.cross(t)
        tilt = math.radians(52 if k % 2 else -52)
        nz = n * math.cos(tilt) + b_ * math.sin(tilt)
        ny = nz.cross(t)
        M = Matrix((t, ny, nz)).transposed()
        ring = []
        for ii in range(16):
            a = 2 * math.pi * ii / 16
            c = Vector((math.cos(a) * R * 1.0, math.sin(a) * R * 0.55, 0))
            radial = Vector((math.cos(a), math.sin(a), 0))
            row = []
            for j in range(6):
                bb = 2 * math.pi * j / 6
                dd = radial * math.cos(bb) * r + Vector((0, 0, math.sin(bb) * r * 0.65))
                row.append(bm.verts.new(p + M @ (c + dd)))
            ring.append(row)
        for ii in range(16):
            for j in range(6):
                bm.faces.new((ring[ii][j], ring[(ii + 1) % 16][j], ring[(ii + 1) % 16][(j + 1) % 6], ring[ii][(j + 1) % 6]))
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    for p in me.polygons:
        p.use_smooth = True
    if mat:
        o.data.materials.append(mat)
    return o, pts


def stone_beard(body, mat, thick=0.0045):
    """The beard as carved stone: the body's beard-group faces lifted off the skin into a shell with a chiselled
    curl texture (the strand beard is hidden for the bust)."""
    dg = bpy.context.evaluated_depsgraph_get()
    e = body.evaluated_get(dg)
    me = bpy.data.meshes.new_from_object(e)
    g = body.vertex_groups['beard'].index
    w = {}
    for v in body.data.vertices:
        for ge in v.groups:
            if ge.group == g:
                w[v.index] = ge.weight
    bm = bmesh.new()
    bm.from_mesh(me)
    bm.verts.ensure_lookup_table()
    kill = [f for f in bm.faces if min(w.get(v.index, 0.0) for v in f.verts) < 0.35]
    bmesh.ops.delete(bm, geom=kill, context='FACES')
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
    bm.normal_update()
    for v in bm.verts:
        v.co = body.matrix_world @ v.co
    bm.normal_update()
    for v in bm.verts:
        ww = min(1.0, (w.get(v.index, 0.0) - 0.35) / 0.4)
        v.co += v.normal * thick * max(0.15, ww) ** 0.7
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new('relic_beard', me)
    bpy.context.scene.collection.objects.link(o)
    o.data.materials.clear()
    o.data.materials.append(mat)
    for p in me.polygons:
        p.use_smooth = True
    sol = o.modifiers.new('sol', 'SOLIDIFY')
    sol.thickness = thick
    sol.offset = -1
    o.modifiers.new('sub', 'SUBSURF').levels = 1
    return o


def beard_stone_mat(colour=STONE):
    """Stone with a chiselled curl: stretched Voronoi cells for carved tufts, strong bump."""
    m = stone_mat('relic_beard_stone', colour=tuple(c * 0.93 for c in colour))
    nt = m.node_tree
    bsdf = nt.nodes['Principled BSDF']
    tc = nt.nodes.new('ShaderNodeTexCoord')
    mp = nt.nodes.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (1.0, 1.0, 0.35)
    nt.links.new(tc.outputs['Object'], mp.inputs['Vector'])
    wv = nt.nodes.new('ShaderNodeTexWave')
    wv.wave_type = 'BANDS'
    wv.bands_direction = 'X'
    wv.inputs['Scale'].default_value = 150.0
    wv.inputs['Distortion'].default_value = 9.0
    wv.inputs['Detail'].default_value = 3.0
    wv.inputs['Detail Scale'].default_value = 1.5
    nt.links.new(mp.outputs['Vector'], wv.inputs['Vector'])
    bu = nt.nodes.new('ShaderNodeBump')
    bu.inputs['Strength'].default_value = 0.45
    bu.inputs['Distance'].default_value = 0.001
    nt.links.new(wv.outputs['Fac'], bu.inputs['Height'])
    nt.links.new(bu.outputs['Normal'], bsdf.inputs['Normal'])
    return m


def pendant_22(centre, mat_frame, mat_crystal, name='relic_22'):
    """A '22' pendant facing -Y: a rounded stone plate with the numerals standing out of it in crystal."""
    bpy.ops.mesh.primitive_cube_add(size=1, location=centre)
    pl = bpy.context.object
    pl.name = name + '_plate'
    pl.scale = (0.046, 0.007, 0.036)
    bv = pl.modifiers.new('bev', 'BEVEL')
    bv.width, bv.segments = 0.006, 4
    pl.data.materials.append(mat_frame)
    bpy.ops.object.text_add(location=(0, 0, 0))
    t = bpy.context.object
    t.name = name
    t.data.body = '22'
    t.data.align_x = 'CENTER'
    t.data.align_y = 'CENTER'
    t.data.size = 0.034
    t.data.extrude = 0.0025
    t.data.bevel_depth = 0.0006
    font = os.path.join(os.environ.get('ZW', '/root/zach_work'), 'fonts', 'Anton-Regular.ttf')
    if os.path.exists(font):
        t.data.font = bpy.data.fonts.load(font)
    M = Matrix(((1, 0, 0), (0, 0, -1), (0, 1, 0))).to_4x4()   # text X -> +X, text up -> +Z, extrude -> -Y
    t.matrix_world = Matrix.Translation(centre + Vector((0, -0.006, 0))) @ M
    t.data.materials.append(mat_crystal)
    # a ring joining the plate to the chain
    bpy.ops.mesh.primitive_torus_add(major_radius=0.006, minor_radius=0.0018, location=centre + Vector((0, 0, 0.040)),
                                     rotation=(0, math.pi / 2, 0))
    bail = bpy.context.object
    bail.name = name + '_bail'
    bail.data.materials.append(mat_frame)
    return t


# ----------------------------------------------------------------------------- build
def _pose_upright(z):
    rig = z['rig']
    for pb in rig.pose.bones:
        pb.matrix_basis = Matrix()
    bpy.context.view_layer.update()
    for s, sx in (('L', 1), ('R', -1)):
        zach.aim(rig, f'Bip01 {s} UpperArm', (0.16 * sx, 0.02, -1))
        zach.aim(rig, f'Bip01 {s} Forearm', (0.05 * sx, -0.1, -1))
    zach.rotate_world(rig, 'Bip01 Neck', Quaternion((1, 0, 0), math.radians(-4)))   # chin up, proud
    bpy.context.view_layer.update()


def build(erode_amount=1.0, seed=22):
    zach.LOOKS['relic'] = dict(shirt=(0.5, 0.5, 0.5), crown=(0.5, 0.5, 0.5), bill=(0.5, 0.5, 0.5), logo=(0.5, 0.5, 0.5))
    z = zach.build(look='relic', name='relic')
    rig, body = z['rig'], z['mesh']
    sh = shades(rig)
    _pose_upright(z)
    bpy.context.view_layer.update()
    bvh = _bvh_of([body])
    cmat = crystal_mat()

    def surf(p, d):
        d = Vector(d).normalized()
        hit = bvh.ray_cast(Vector(p) - d * 0.4, d)
        return (hit[0], hit[1]) if hit[0] is not None else (Vector(p), -d)

    # eroded patches: (aim point, ray direction, radius, crystal count)
    patches = [('cheek', (0.055, -0.08, 1.625), (-0.55, 0.83, 0), 0.034, 70),
               ('collar', (-0.12, -0.06, 1.40), (0.25, 0.97, -0.1), 0.05, 90),
               ('shoulder', (0.19, 0.0, 1.43), (-0.6, 0.2, -0.78), 0.045, 60),
               ('crown', (-0.085, -0.03, 1.76), (0.9, 0.3, -0.2), 0.03, 45)]
    empties, crystals = [], []
    for i, (nm, p, d, rad, cnt) in enumerate(patches):
        hp, hn = surf(p, d)
        e = bpy.data.objects.new(f'relic_spot_{nm}', None)
        bpy.context.scene.collection.objects.link(e)
        e.location = hp
        empties.append((e, rad))
        crystals.append(cluster(f'relic_cr_{nm}', hp, hn, rad * 0.8, cnt, seed=seed + i, mat=cmat))
    # the Neuralink chip: one clear crystal at the right temple, flush in a small socket
    tp, tn = surf((-0.072, -0.06, 1.700), (0.9, 0.42, 0))
    random.seed(7)
    bm = bmesh.new()
    _crystal(bm, tp - tn * 0.004, tn, 0.0075, 0.006, 0.4)
    me = bpy.data.meshes.new('relic_chip')
    bm.to_mesh(me)
    bm.free()
    chip = bpy.data.objects.new('relic_chip', me)
    bpy.context.scene.collection.objects.link(chip)
    chip.data.materials.append(cmat)
    e = bpy.data.objects.new('relic_spot_chip', None)
    bpy.context.scene.collection.objects.link(e)
    e.location = tp
    empties.append((e, 0.016))

    stone = stone_mat(spots=empties)
    for o in bpy.data.objects:
        if o.type in ('MESH', 'CURVES') and (o.name.startswith('zach') or o.name.startswith('relic.') or o == body):
            o.data.materials.clear()
            o.data.materials.append(stone)
    for o in bpy.data.objects:
        if o.type == 'CURVES':            # strands off: the bust's beard is carved
            o.hide_render = o.hide_viewport = True
    beard = stone_beard(body, beard_stone_mat())
    resin = black_resin_mat()
    sh.data.materials.append(resin)
    chain_stone = stone_mat('relic_chain_stone', colour=(0.6, 0.61, 0.62), fine=2.0)
    chain, pts = cuban_chain(body, mat=chain_stone)
    front = min(pts, key=lambda p: p.z)
    hn = surf((front.x, front.y, front.z - 0.05), (0, 1, 0))
    pend = pendant_22(Vector((front.x, min(hn[0].y, front.y) - 0.009, front.z - 0.046)), chain_stone, cmat)
    crystals.append(cluster('relic_cr_chain', front + Vector((0.03, -0.004, 0.005)), Vector((0.3, -1, 0.3)), 0.018, 30,
                            size=(0.002, 0.007), seed=seed + 9, mat=cmat))
    # plinth: solid block whose top is the cut line
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0.0, CUT_Z / 2))
    pl = bpy.context.object
    pl.name = 'relic_plinth'
    pl.scale = (0.64, 0.44, CUT_Z)
    bev = pl.modifiers.new('bev', 'BEVEL')
    bev.width, bev.segments = 0.004, 3
    pl.data.materials.append(stone_mat('relic_plinth_stone', colour=(0.6, 0.605, 0.61), fine=0.6))
    stone.node_tree.nodes['erode'].outputs[0].default_value = erode_amount
    return dict(z=z, rig=rig, body=body, shades=sh, chain=chain, pendant=pend, crystals=crystals, chip=chip,
                plinth=pl, stone=stone, spots=empties, beard=beard)


def erode(b, frame, amount):
    """Key the erosion spread and the crystals' growth (scale) at `frame`."""
    v = b['stone'].node_tree.nodes['erode'].outputs[0]
    v.default_value = amount
    v.keyframe_insert('default_value', frame=frame)


def studio(cyc_colour=(0.16, 0.165, 0.175)):
    """Grey cyclorama with big soft overhead and side sources: the flat, even light of the reference visualizer."""
    bm = bmesh.new()
    prof = []
    for i in range(25):
        a = i / 24 * math.pi / 2
        prof.append((0, 2.5 - 1.2 * math.cos(a) + 1.2, 1.2 - 1.2 * math.sin(a)) if False else
                    (2.6 + 1.2 * math.sin(a), 1.2 - 1.2 * math.cos(a)))
    pts = [(-3.0, 1.0)] + [(y, zz) for y, zz in prof] + [(3.8, 4.5)]
    rows = []
    for x in (-5.0, 5.0):
        rows.append([bm.verts.new((x, y - 2.0, zz)) for y, zz in pts])
    for k in range(len(pts) - 1):
        bm.faces.new((rows[0][k], rows[1][k], rows[1][k + 1], rows[0][k + 1]))
    me = bpy.data.meshes.new('cyc')
    bm.to_mesh(me)
    bm.free()
    cyc = bpy.data.objects.new('relic_cyc', me)
    bpy.context.scene.collection.objects.link(cyc)
    for p in me.polygons:
        p.use_smooth = True
    m = bpy.data.materials.new('cyc')
    m.use_nodes = True
    m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (*cyc_colour, 1)
    m.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = 0.9
    me.materials.append(m)
    lights = []
    for nm, loc, rot, size, power, col in (
            ('relic_top', (0.3, -1.2, 3.2), (math.radians(28), 0, math.radians(8)), 2.0, 110, (1.0, 0.99, 0.97)),
            ('relic_side', (-2.4, -0.8, 1.9), (math.radians(80), 0, math.radians(-62)), 1.4, 28, (0.92, 0.96, 1.0)),
            ('relic_back', (1.0, 0.9, 2.2), (math.radians(-50), 0, math.radians(150)), 0.8, 45, (1.0, 1.0, 1.0)),
            ('relic_fill', (0.0, -3.0, 1.2), (math.radians(90), 0, 0), 3.0, 8, (1.0, 1.0, 1.0))):
        ld = bpy.data.lights.new(nm, 'AREA')
        ld.size = size
        ld.energy = power
        ld.color = col
        lo = bpy.data.objects.new(nm, ld)
        bpy.context.scene.collection.objects.link(lo)
        lo.location = loc
        lo.rotation_euler = rot
        lo.visible_camera = False
        lights.append(lo)
    w = bpy.context.scene.world or bpy.data.worlds.new('w')
    bpy.context.scene.world = w
    w.use_nodes = True
    w.node_tree.nodes['Background'].inputs['Color'].default_value = (0.35, 0.36, 0.38, 1)
    w.node_tree.nodes['Background'].inputs['Strength'].default_value = 0.15
    return cyc, lights
