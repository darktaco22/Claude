"""Zach, 2005 Houston edition, for the "Dead Man Rollin'" video.

    import look05
    z = look05.build()            # avatar + beard + cap, seated in the chair pose
    parts = look05.dress(z)       # XXL tee, baggy jeans, white sneakers, iced Cuban + DMR medallion, watch, studs, grill
    look05.grill_grin(z, 1.0)     # mouth open in a grin that shows the grill (0 = closed)

Everything is built on the seated pose (call after zach.pose_seated) and parented to the bone that carries it, so
the chair can move the whole rig and the head can nod. Clothes are shells: copies of the skinned body pushed out
along the normals with a per-vertex weight (more at the belly, sleeve cuffs and ankles = baggy), so they deform with
the rig. Mesh space is centimetres (the FBX rig is at 0.01 scale)."""
import math
import os
import sys

import bmesh
import bpy
from mathutils import Matrix, Quaternion, Vector
from mathutils.bvhtree import BVHTree

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import zach  # noqa: E402

GOLD = (1.0, 0.70, 0.28)


# ----------------------------------------------------------------------------- materials
def _nodes(m):
    m.use_nodes = True
    return m.node_tree.nodes, m.node_tree.links


def gold_mat(name='rv_gold', rough=0.12):
    m = bpy.data.materials.new(name)
    n, l = _nodes(m)
    b = n['Principled BSDF']
    b.inputs['Base Color'].default_value = (*GOLD, 1)
    b.inputs['Metallic'].default_value = 1.0
    b.inputs['Roughness'].default_value = rough
    return m


def iced_mat(name='rv_iced', base=GOLD, scale=900.0, stone=0.9, gold_rough=0.18):
    """Pave diamonds over gold: Voronoi cells are the stones (clear, IOR 2.42, sharp facets from the cell distance
    as a bump), the cell borders are the gold setting. Object-space so the stones stay put on moving jewelry."""
    m = bpy.data.materials.new(name)
    n, l = _nodes(m)
    out = n['Material Output']
    n.remove(n['Principled BSDF'])
    tc = n.new('ShaderNodeTexCoord')
    vor = n.new('ShaderNodeTexVoronoi')
    vor.feature = 'F1'
    vor.inputs['Scale'].default_value = scale
    l.new(tc.outputs['Object'], vor.inputs['Vector'])
    edge = n.new('ShaderNodeTexVoronoi')
    edge.feature = 'DISTANCE_TO_EDGE'
    edge.inputs['Scale'].default_value = scale
    l.new(tc.outputs['Object'], edge.inputs['Vector'])
    mask = n.new('ShaderNodeMapRange')               # 1 inside a stone, 0 on the setting
    mask.inputs['From Min'].default_value = 0.04
    mask.inputs['From Max'].default_value = 0.09
    l.new(edge.outputs['Distance'], mask.inputs['Value'])
    # facets: the stone's own cell distance as a bump, quantised a little for crisp facets
    bump = n.new('ShaderNodeBump')
    bump.inputs['Strength'].default_value = 0.6
    bump.inputs['Distance'].default_value = 0.002
    l.new(vor.outputs['Distance'], bump.inputs['Height'])
    gold = n.new('ShaderNodeBsdfPrincipled')
    gold.inputs['Base Color'].default_value = (*base, 1)
    gold.inputs['Metallic'].default_value = 1.0
    gold.inputs['Roughness'].default_value = gold_rough
    dia = n.new('ShaderNodeBsdfPrincipled')
    dia.inputs['Base Color'].default_value = (1, 1, 1, 1)
    dia.inputs['Transmission Weight'].default_value = 1.0
    dia.inputs['IOR'].default_value = 2.42
    dia.inputs['Roughness'].default_value = 0.0
    dia.inputs['Coat Weight'].default_value = 1.0
    dia.inputs['Thin Film Thickness'].default_value = 380.0     # a touch of colour fire on the facets
    l.new(bump.outputs['Normal'], dia.inputs['Normal'])
    l.new(bump.outputs['Normal'], dia.inputs['Coat Normal'])
    # under the stone: a bright white metal back so the stones read white, not dark glass
    back = n.new('ShaderNodeBsdfPrincipled')
    back.inputs['Base Color'].default_value = (0.95, 0.95, 0.97, 1)
    back.inputs['Metallic'].default_value = 1.0
    back.inputs['Roughness'].default_value = 0.05
    l.new(bump.outputs['Normal'], back.inputs['Normal'])
    stonemix = n.new('ShaderNodeMixShader')
    stonemix.inputs['Fac'].default_value = 0.55
    l.new(back.outputs[0], stonemix.inputs[1])
    l.new(dia.outputs[0], stonemix.inputs[2])
    mix = n.new('ShaderNodeMixShader')
    fac = n.new('ShaderNodeMath')
    fac.operation = 'MULTIPLY'
    fac.inputs[1].default_value = stone
    l.new(mask.outputs['Result'], fac.inputs[0])
    l.new(fac.outputs[0], mix.inputs['Fac'])
    l.new(gold.outputs[0], mix.inputs[1])
    l.new(stonemix.outputs[0], mix.inputs[2])
    l.new(mix.outputs[0], out.inputs['Surface'])
    return m


def cloth_mat(name, colour, rough=0.85, sheen=0.6, bump_scale=0.6, twill=False):
    m = bpy.data.materials.new(name)
    n, l = _nodes(m)
    b = n['Principled BSDF']
    b.inputs['Base Color'].default_value = (*colour, 1)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Sheen Weight'].default_value = sheen
    b.inputs['Sheen Roughness'].default_value = 0.4
    tc = n.new('ShaderNodeTexCoord')
    # big soft folds + fine weave
    fold = n.new('ShaderNodeTexNoise')
    fold.inputs['Scale'].default_value = 0.09            # object space is cm
    fold.inputs['Detail'].default_value = 3
    fold.inputs['Distortion'].default_value = 0.8
    l.new(tc.outputs['Object'], fold.inputs['Vector'])
    weave = n.new('ShaderNodeTexWave' if twill else 'ShaderNodeTexNoise')
    if twill:
        weave.wave_type = 'BANDS'
        weave.bands_direction = 'DIAGONAL'
        weave.inputs['Scale'].default_value = 6.0
    else:
        weave.inputs['Scale'].default_value = 9.0
    l.new(tc.outputs['Object'], weave.inputs['Vector'])
    add = n.new('ShaderNodeMath')
    add.operation = 'MULTIPLY_ADD'
    add.inputs[1].default_value = 0.08
    l.new(weave.outputs['Fac'], add.inputs[0])
    l.new(fold.outputs['Fac'], add.inputs[2])
    bump = n.new('ShaderNodeBump')
    bump.inputs['Strength'].default_value = bump_scale
    bump.inputs['Distance'].default_value = 0.6
    l.new(add.outputs[0], bump.inputs['Height'])
    l.new(bump.outputs['Normal'], b.inputs['Normal'])
    if twill:   # denim: lighter fade where the noise is high (worn thighs and knees)
        ramp = n.new('ShaderNodeMix')
        ramp.data_type = 'RGBA'
        ramp.inputs[6].default_value = (*colour, 1)
        ramp.inputs[7].default_value = (colour[0] * 2.2, colour[1] * 2.0, colour[2] * 1.7, 1)
        fade = n.new('ShaderNodeTexNoise')
        fade.inputs['Scale'].default_value = 0.05
        l.new(tc.outputs['Object'], fade.inputs['Vector'])
        mr = n.new('ShaderNodeMapRange')
        mr.inputs['From Min'].default_value = 0.6
        mr.inputs['From Max'].default_value = 0.85
        l.new(fade.outputs['Fac'], mr.inputs['Value'])
        l.new(mr.outputs['Result'], ramp.inputs['Factor'])
        l.new(ramp.outputs['Result'], b.inputs['Base Color'])
    return m


# ----------------------------------------------------------------------------- build + seat
def build(name='zach'):
    zach.LOOKS['rollin'] = dict(shirt=(0.03, 0.03, 0.033), crown=(0.02, 0.02, 0.024), bill=(0.02, 0.02, 0.024),
                                logo=GOLD)
    z = zach.build(look='rollin', name=name)
    zach.pose_seated(z, hands='lap')
    return z


def _dominant(mesh):
    names = {g.index: g.name for g in mesh.vertex_groups}
    out = []
    for v in mesh.data.vertices:
        best, bw = '', 0.0
        for g in v.groups:
            if g.weight > bw:
                best, bw = names.get(g.group, ''), g.weight
        out.append(best)
    return out


def _region_shell(z, name, weight_fn, strength_cm, material, solid=0.25, subsurf=1):
    """Copy the skinned mesh, keep only vertices with weight > 0, push them out by weight * strength (cm)."""
    src = z['mesh']
    rig = z['rig']
    c = src.copy()
    c.data = src.data.copy()
    c.name = name
    bpy.context.scene.collection.objects.link(c)
    c.parent = src.parent
    c.matrix_parent_inverse = src.matrix_parent_inverse.copy()
    for mod in list(c.modifiers):
        if mod.type == 'ARMATURE':
            mod.object = rig
        else:
            c.modifiers.remove(mod)
    if c.data.shape_keys:          # the face shape keys are not needed on clothes
        c.shape_key_clear()
    dom = _dominant(src)
    # rest-pose positions as if standing at the origin (the seated pose only lowers the rig)
    rest = [Matrix.Translation(-rig.location) @ src.matrix_world @ v.co for v in src.data.vertices]
    R3 = src.matrix_world.to_3x3()
    nrm = [(R3 @ v.normal).normalized() for v in src.data.vertices]
    w = [weight_fn(dom[i], rest[i], nrm[i]) for i in range(len(rest))]
    bm = bmesh.new()
    bm.from_mesh(c.data)
    bm.verts.ensure_lookup_table()
    drop = [bm.verts[i] for i in range(len(w)) if w[i] <= 0]
    bmesh.ops.delete(bm, geom=drop, context='VERTS')
    bm.to_mesh(c.data)
    bm.free()
    keep = [i for i in range(len(w)) if w[i] > 0]
    vg = c.vertex_groups.new(name='puff')
    for new_i, old_i in enumerate(keep):
        vg.add([new_i], w[old_i], 'REPLACE')
    c.data.materials.clear()
    c.data.materials.append(material)
    for p in c.data.polygons:
        p.material_index = 0
        p.use_smooth = True
    # order: armature (posed), then puff out along the posed normals, then thickness and smoothing
    if subsurf:
        ss = c.modifiers.new('smooth', 'SUBSURF')
        ss.levels = subsurf
        ss.render_levels = subsurf
    dm = c.modifiers.new('puff', 'DISPLACE')
    dm.strength = strength_cm
    dm.mid_level = 0.0
    dm.vertex_group = 'puff'
    dm.direction = 'NORMAL'
    sm = c.modifiers.new('relax', 'SMOOTH')
    sm.factor = 0.5
    sm.iterations = 4
    so = c.modifiers.new('thick', 'SOLIDIFY')
    so.thickness = solid
    so.offset = -1.0
    return c


def _sm(e0, e1, x):
    t = min(1.0, max(0.0, (x - e0) / (e1 - e0)))
    return t * t * (3 - 2 * t)


TORSO = ('Spine', 'Neck', 'Clavicle', 'Pelvis')
NECK_Z = [1.50]           # rest-pose height of the neck bone head, set by dress()


def tee_weight(bone, p, n):
    """XXL tee: torso, sleeves past the elbow, hem down over the hips. Rest pose (standing, avatar faces -Y)."""
    if 'Head' in bone or any(k in bone for k in ('Jaw', 'Lip', 'Mouth', 'Eye', 'Brow', 'Cheek', 'Nose', 'Ear', 'Tongue')):
        return 0
    if 'Neck' in bone:
        return 0                                  # crew neck: the collar ends at the neck base
    back = 0.3 if n.y > 0.35 else 1.0             # the back is pressed against the chair: keep it close
    if any(k in bone for k in ('Spine', 'Clavicle')):
        return back * (0.55 + 0.45 * _sm(1.30, 1.0, p.z)) * (0.6 + 0.4 * _sm(1.50, 1.40, p.z))  # snug collar, roomy belly
    if 'Pelvis' in bone:
        return back * 1.0
    if 'UpperArm' in bone:
        return 0.75 + 0.35 * _sm(0.15, 0.32, abs(p.x))   # sleeve widens toward the cuff
    if 'Forearm' in bone:
        return 1.05 if abs(p.x) < 0.40 else 0      # sleeve ends just past the elbow
    if 'Thigh' in bone:
        return 1.05 if p.z > 0.80 else 0           # long hem over the top of the thighs
    return 0


def jeans_weight(bone, p, n):
    if 'Pelvis' in bone:
        return 0.55 if p.z < 1.0 else 0
    if 'Thigh' in bone:
        return 0.65
    if 'Calf' in bone:
        return 0.75 + 0.45 * _sm(0.45, 0.12, p.z)  # wide legs, stacking at the ankle
    if 'Foot' in bone:
        return 1.2 if p.z > 0.085 else 0            # the stack falls over the shoe top
    return 0


def shoe_weight(bone, p, n):
    if 'Foot' in bone or 'Toe' in bone:
        return 1.0 if p.z < 0.12 else 0
    return 0


def dress(z):
    parts = []
    rig = z['rig']
    NECK_Z[0] = (rig.matrix_world @ rig.data.bones['Bip01 Neck'].head_local - rig.location).z
    tee = _region_shell(z, 'rv_tee', tee_weight, 3.0, cloth_mat('rv_tee_m', (0.82, 0.82, 0.83), 0.9, 0.5, 0.12),
                        solid=0.35)
    jeans = _region_shell(z, 'rv_jeans', jeans_weight, 2.4,
                          cloth_mat('rv_jeans_m', (0.035, 0.055, 0.11), 0.78, 0.3, 0.7, twill=True), solid=0.3)
    shoes = _region_shell(z, 'rv_shoes', shoe_weight, 0.7, cloth_mat('rv_shoe_m', (0.86, 0.86, 0.85), 0.45, 0.0, 0.15),
                          solid=0.2, subsurf=1)
    parts += [tee, jeans, shoes]
    bpy.context.view_layer.update()
    parts += chain_and_medallion(z, tee)
    parts.append(watch(z))
    parts += studs(z)
    parts += grill(z)
    for p in parts:
        p['rv_part'] = True
    return parts


# ----------------------------------------------------------------------------- surface helpers
def _bvh(obj):
    dg = bpy.context.evaluated_depsgraph_get()
    ev = obj.evaluated_get(dg)
    me = ev.to_mesh()
    mw = ev.matrix_world
    verts = [mw @ v.co for v in me.vertices]
    polys = [tuple(p.vertices) for p in me.polygons]
    ev.to_mesh_clear()
    return BVHTree.FromPolygons(verts, polys), verts


def _bone_head(rig, bone):
    return rig.matrix_world @ rig.pose.bones[bone].head


def _bone_parent_keep(obj, rig, bone):
    mw = obj.matrix_world.copy()
    obj.parent = rig
    obj.parent_type = 'BONE'
    obj.parent_bone = bone
    pb = rig.pose.bones[bone]
    obj.matrix_parent_inverse = (rig.matrix_world @ pb.matrix @ Matrix.Translation((0, rig.data.bones[bone].length, 0))).inverted()
    obj.matrix_world = mw


def _link(obj):
    bpy.context.scene.collection.objects.link(obj)
    return obj


def _frame(t, nrm):
    """Rotation matrix with x along t, z along nrm (orthonormalised)."""
    x = t.normalized()
    zv = (nrm - x * nrm.dot(x)).normalized()
    y = zv.cross(x)
    return Matrix((x, y, zv)).transposed()


# ----------------------------------------------------------------------------- jewelry
def chain_and_medallion(z, tee):
    """Iced Cuban link chain lying on the tee (links follow the cloth surface) and a big diamond DMR medallion."""
    rig = z['rig']
    bvh, _ = _bvh(tee)
    # the body as the chain must clear it with the mouth wide open (the grin and the lip sync drop the jaw)
    jaw = rig.pose.bones['Bip01 MJaw']
    keep = jaw.matrix_basis.copy()
    zach.rotate_world(rig, 'Bip01 MJaw', Quaternion((1, 0, 0), math.radians(12.0)))
    bpy.context.view_layer.update()
    body, _ = _bvh(z['mesh'])
    jaw.matrix_basis = keep
    bpy.context.view_layer.update()
    neck = _bone_head(rig, 'Bip01 Neck')
    head = _bone_head(rig, 'Bip01 Head')
    fwd = Vector((0, -1, 0))
    up = (head - neck).normalized()
    # path: a loop around the neck base whose front hangs down in a U to the medallion bail
    drop = 0.105
    pts = []
    n = 180
    for i in range(n):
        a = 2 * math.pi * i / n
        sag = max(0.0, -math.cos(a)) ** 1.6        # a = pi is the front, lowest
        rx = 0.064 + 0.006 * sag
        p = neck + Vector((math.sin(a) * rx, math.cos(a) * 0.068 + 0.01, 0)) - up * (0.03 + drop * sag)
        radial = Vector((math.sin(a), math.cos(a), 0))
        # front: the U hangs straight down, so cast from straight ahead at its x (tee or skin, first hit)
        fw = Vector((0, -1, 0))
        hits = [h for h in (bvh.ray_cast(p + fw * 0.35, -fw, 0.7), body.ray_cast(p + fw * 0.35, -fw, 0.7))
                if h[0] is not None]
        front = min(hits, key=lambda h: h[3]) if hits else None
        # back and sides: lie on the neck base, inside the wide XXL collar (skin radius measured at that height)
        base = neck + up * 0.015
        sk = body.ray_cast(base + radial * 0.3, -radial, 0.4)
        side_p = (sk[0] + radial * 0.007) if sk[0] is not None else base + radial * 0.08
        w = _sm(0.2, 0.55, sag)
        if front is None or w <= 0:
            loc, nrm = side_p, radial.copy()
        else:
            fn = front[1] if front[1].dot(fw) > 0 else -front[1]
            loc, nrm = side_p.lerp(front[0], w), radial.lerp(fn, w).normalized()
        co, sn, _, _ = body.find_nearest(loc)       # never inside the skin (the blend can cut a chord)
        if co is not None and (loc - co).dot(sn) < 0.007:
            loc = co + sn * 0.007
        pts.append((loc, nrm))
    # even spacing along the path
    L = [0.0]
    for i in range(1, len(pts)):
        L.append(L[-1] + (pts[i][0] - pts[i - 1][0]).length)
    total = L[-1] + (pts[0][0] - pts[-1][0]).length
    pitch = 0.0105
    gap_at = 0.5                     # the bail sits at the bottom of the front (a = pi)
    nlinks = int(total / pitch)
    bm = bmesh.new()
    link = bmesh.new()
    bmesh.ops.create_circle(link, cap_ends=False, segments=20, radius=1.0)
    # a torus: sweep a small circle around the oval
    link.free()
    j = 0
    bottom = None
    for k in range(nlinks):
        s = k * pitch
        while j < len(L) - 2 and L[j + 1] < s:
            j += 1
        t = (s - L[j]) / max(1e-6, L[j + 1] - L[j]) if j + 1 < len(L) else 0
        p = pts[j][0].lerp(pts[min(j + 1, len(pts) - 1)][0], t)
        nr = pts[j][1].lerp(pts[min(j + 1, len(pts) - 1)][1], t).normalized()
        tang = (pts[min(j + 1, len(pts) - 1)][0] - pts[j][0])
        if tang.length < 1e-6:
            continue
        if abs(s - gap_at * total) < 0.006:
            bottom = (p, nr)
            continue                  # leave room for the bail
        R = _frame(tang, nr) @ Matrix.Rotation(math.radians(22 if k % 2 else -22), 3, 'X')
        _torus(bm, p + nr * 0.0036, R, 0.0062, 0.0046, 0.0022)
    me = bpy.data.meshes.new('rv_chain')
    bm.to_mesh(me)
    bm.free()
    for poly in me.polygons:
        poly.use_smooth = True
    ch = _link(bpy.data.objects.new('rv_chain', me))
    ch.data.materials.append(iced_mat('rv_chain_ice', scale=1400.0, stone=0.75))
    _bone_parent_keep(ch, rig, 'Bip01 Spine2')
    out = [ch]
    if bottom:
        out += medallion(z, bottom[0], bottom[1], bvh)
    return out


def _torus(bm, c, R, a, b, r, seg=18, rseg=8):
    """Oval torus (half-axes a along x, b along y, tube radius r) flattened 30% along z, placed by R at c."""
    ring = []
    for i in range(seg):
        u = 2 * math.pi * i / seg
        cu, su = math.cos(u), math.sin(u)
        centre = Vector((a * cu, b * su, 0))
        outward = Vector((b * cu, a * su, 0)).normalized()
        row = []
        for k in range(rseg):
            v = 2 * math.pi * k / rseg
            q = centre + outward * (r * math.cos(v)) + Vector((0, 0, r * 0.7 * math.sin(v)))
            row.append(bm.verts.new(c + R @ q))
        ring.append(row)
    for i in range(seg):
        for k in range(rseg):
            a1, a2 = ring[i][k], ring[(i + 1) % seg][k]
            b1, b2 = ring[i][(k + 1) % rseg], ring[(i + 1) % seg][(k + 1) % rseg]
            bm.faces.new((a1, a2, b2, b1))


def medallion(z, bail_at, nrm, bvh=None):
    """Round 9 cm medallion, iced face, raised gold DMR letters, a ring of big stones, hanging from a bail.
    It rests on the tee: the face follows the cloth under it and every rim point keeps 2.5 mm clear of the cloth."""
    rig = z['rig']
    n = Vector((nrm.x, nrm.y, 0)).normalized() if Vector((nrm.x, nrm.y, 0)).length > 0.1 else Vector((0, -1, 0))
    r = 0.045
    centre = bail_at - Vector((0, 0, r + 0.010))
    if bvh is not None:
        hits = []
        for i in range(16):
            a = 2 * math.pi * i / 16
            for rr in (0.0, r * 0.6, r):
                q = centre + Vector((0, 0, math.sin(a) * rr)) + n.cross(Vector((0, 0, 1))).normalized() * math.cos(a) * rr
                loc, hn, _, _ = bvh.ray_cast(q + n * 0.3, -n, 0.6)
                if loc is not None:
                    hits.append((loc, hn if hn.dot(n) > 0 else -hn))
        if hits:
            avg = sum((h[1] for h in hits), Vector()).normalized()
            n = (avg * 0.6 + n * 0.4).normalized()          # mostly lies on the chest, a little hang
            depth = max((h[0] - centre).dot(n) for h in hits)
            centre = centre + n * (depth + 0.003 + 0.0025)
    # face facing n: build in local (z out of the face), place with a matrix
    M = Matrix.Translation(centre) @ _face_matrix(n)
    parts = []
    disc = _cyl('rv_med_disc', r, 0.006, 64, M)
    disc.data.materials.append(iced_mat('rv_med_ice', scale=700.0, stone=0.95))
    bev = disc.modifiers.new('bev', 'BEVEL')
    bev.width = 0.0018
    bev.segments = 3
    parts.append(disc)
    rim = _ring_obj('rv_med_rim', r, 0.0035, M @ Matrix.Translation((0, 0, 0.0012)))
    rim.data.materials.append(gold_mat('rv_med_gold', 0.08))
    parts.append(rim)
    # big stones round the rim
    stones = bmesh.new()
    for i in range(20):
        a = 2 * math.pi * i / 20
        _gem(stones, Vector((math.cos(a) * (r - 0.0065), math.sin(a) * (r - 0.0065), 0.0035)), 0.0040)
    me = bpy.data.meshes.new('rv_med_stones')
    stones.to_mesh(me)
    stones.free()
    st = _link(bpy.data.objects.new('rv_med_stones', me))
    st.matrix_world = M
    st.data.materials.append(diamond_mat())
    parts.append(st)
    # DMR in raised gold
    tc = bpy.data.curves.new('rv_med_txt', 'FONT')
    tc.body = 'DMR'
    tc.size = 0.046
    tc.extrude = 0.0018
    tc.bevel_depth = 0.0006
    tc.align_x = 'CENTER'
    tc.align_y = 'CENTER'
    font = '/root/zach_work/fonts/Anton-Regular.ttf'
    if os.path.exists(font):
        tc.font = bpy.data.fonts.load(font, check_existing=True)
    tx = _link(bpy.data.objects.new('rv_med_txt', tc))
    tx.matrix_world = M @ Matrix.Translation((0, 0, 0.0045))
    tx.data.materials.append(gold_mat('rv_med_txtgold', 0.06))
    parts.append(tx)
    # bail: a small ring joining the chain
    # bail: an elongated loop from the chain (through the links' centre line) down into the top of the disc
    top = centre + _face_matrix(n).to_3x3() @ Vector((0, r - 0.004, 0))
    link_c = bail_at + nrm * 0.0036
    d = top - link_c
    side = n.cross(Vector((0, 0, 1))).normalized()
    bm = bmesh.new()
    _torus(bm, (top + link_c) / 2, _frame(d, side), d.length / 2 + 0.004, 0.0048, 0.0021, seg=28, rseg=10)
    me = bpy.data.meshes.new('rv_med_bail')
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    bail = _link(bpy.data.objects.new('rv_med_bail', me))
    bail.data.materials.append(gold_mat('rv_bail_gold', 0.1))
    parts.append(bail)
    for p in parts:
        _bone_parent_keep(p, rig, 'Bip01 Spine2')
    return parts


def _face_matrix(n):
    """4x4 rotation taking local +Z to n, local +Y to world up (as far as possible)."""
    zv = n.normalized()
    up = Vector((0, 0, 1))
    xv = up.cross(zv)
    if xv.length < 1e-4:
        xv = Vector((1, 0, 0))
    xv.normalize()
    yv = zv.cross(xv)
    return Matrix((xv, yv, zv)).transposed().to_4x4()


def _cyl(name, r, depth, seg, M):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r, depth=depth)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    o = _link(bpy.data.objects.new(name, me))
    o.matrix_world = M
    return o


def _tube(name, r0, r1, length, M, seg=48):
    """A short thick-walled tube (bracelet) along local z."""
    bm = bmesh.new()
    rings = []
    for zz in (-length / 2, length / 2):
        for r in (r0, r1):
            rings.append([bm.verts.new((math.cos(2 * math.pi * i / seg) * r, math.sin(2 * math.pi * i / seg) * r, zz))
                          for i in range(seg)])
    in0, out0, in1, out1 = rings
    for i in range(seg):
        j = (i + 1) % seg
        bm.faces.new((out0[i], out0[j], out1[j], out1[i]))
        bm.faces.new((in0[j], in0[i], in1[i], in1[j]))
        bm.faces.new((in0[i], in0[j], out0[j], out0[i]))
        bm.faces.new((out1[i], out1[j], in1[j], in1[i]))
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    o = _link(bpy.data.objects.new(name, me))
    o.matrix_world = M
    bv = o.modifiers.new('bev', 'BEVEL')
    bv.width = 0.0012
    bv.segments = 2
    return o


def _ring_obj(name, R, r, M):
    bm = bmesh.new()
    _torus(bm, Vector((0, 0, 0)), Matrix.Identity(3), R, R, r, seg=48, rseg=12)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    o = _link(bpy.data.objects.new(name, me))
    o.matrix_world = M
    return o


def _gem(bm, c, r, facets=8):
    """Round brilliant, simplified: table, crown facets, pointed pavilion."""
    top = [bm.verts.new(c + Vector((math.cos(2 * math.pi * i / facets) * r * 0.55,
                                    math.sin(2 * math.pi * i / facets) * r * 0.55, r * 0.35))) for i in range(facets)]
    gird = [bm.verts.new(c + Vector((math.cos(2 * math.pi * (i + 0.5) / facets) * r,
                                     math.sin(2 * math.pi * (i + 0.5) / facets) * r, 0))) for i in range(facets)]
    tip = bm.verts.new(c + Vector((0, 0, -r * 0.8)))
    bm.faces.new(top)
    for i in range(facets):
        j = (i + 1) % facets
        bm.faces.new((top[i], gird[i], top[j]))
        bm.faces.new((gird[i], gird[j], top[j]))
        bm.faces.new((gird[i], tip, gird[j]))


def diamond_mat(name='rv_diamond'):
    m = bpy.data.materials.new(name)
    n, l = _nodes(m)
    b = n['Principled BSDF']
    b.inputs['Base Color'].default_value = (1, 1, 1, 1)
    b.inputs['Transmission Weight'].default_value = 1.0
    b.inputs['IOR'].default_value = 2.42
    b.inputs['Roughness'].default_value = 0.0
    b.inputs['Thin Film Thickness'].default_value = 420.0
    return m


def watch(z, side='L'):
    """Iced gold watch on the wrist: case with a diamond bezel and a gold bracelet ring, on the side facing up."""
    rig = z['rig']
    hand = _bone_head(rig, f'Bip01 {side} Hand')
    fore = _bone_head(rig, f'Bip01 {side} Forearm')
    axis = (hand - fore).normalized()
    c = hand - axis * 0.028
    # wrist radius from the skin around that point
    bvh, verts = _bvh(z['mesh'])
    near = [v for v in verts if (v - c).length < 0.06 and abs((v - c).dot(axis)) < 0.008]
    rad = sum(((v - c) - axis * (v - c).dot(axis)).length for v in near) / max(1, len(near)) if near else 0.03
    up = Vector((0, 0, 1))
    dorsal = (up - axis * up.dot(axis)).normalized()
    parts = []
    # bracelet: a flattened ring round the wrist
    band = _tube('rv_watch_band', rad + 0.0015, rad + 0.0055, 0.019, Matrix.Translation(c) @ _face_matrix(axis))
    band.data.materials.append(gold_mat('rv_watch_gold', 0.1))
    parts.append(band)
    face_c = c + dorsal * (rad + 0.007)
    M = Matrix.Translation(face_c) @ _face_matrix(dorsal)
    case = _cyl('rv_watch_case', 0.021, 0.011, 48, M)
    case.data.materials.append(gold_mat('rv_watch_case_gold', 0.08))
    parts.append(case)
    bezel = _ring_obj('rv_watch_bezel', 0.0195, 0.0032, M @ Matrix.Translation((0, 0, 0.0055)))
    bezel.data.materials.append(iced_mat('rv_bezel_ice', scale=2600.0, stone=1.0))
    parts.append(bezel)
    dial = _cyl('rv_watch_dial', 0.0165, 0.001, 48, M @ Matrix.Translation((0, 0, 0.0056)))
    dm = bpy.data.materials.new('rv_dial_black')
    db = dm.node_tree.nodes['Principled BSDF'] if dm.use_nodes else None
    dm.use_nodes = True
    db = dm.node_tree.nodes['Principled BSDF']
    db.inputs['Base Color'].default_value = (0.008, 0.008, 0.01, 1)
    db.inputs['Roughness'].default_value = 0.25
    db.inputs['Coat Weight'].default_value = 1.0
    db.inputs['Coat Roughness'].default_value = 0.02
    dial.data.materials.append(dm)
    parts.append(dial)
    bm = bmesh.new()                                 # gold hour batons, a stone at 12, two gold hands
    for h in range(12):
        a = 2 * math.pi * h / 12
        L, W = (0.0042, 0.0016) if h % 3 else (0.0055, 0.0022)
        T = Matrix.Rotation(-a, 4, 'Z') @ Matrix.Translation((0, 0.0128 - L / 2, 0))
        _tooth(bm, T, W, L, 0.0008)
    for a, L in ((math.radians(-60), 0.008), (math.radians(110), 0.012)):
        T = Matrix.Rotation(a, 4, 'Z') @ Matrix.Translation((0, L / 2, 0.0006))
        _tooth(bm, T, 0.0011, L, 0.0005)
    me = bpy.data.meshes.new('rv_watch_marks')
    bm.to_mesh(me)
    bm.free()
    mk = _link(bpy.data.objects.new('rv_watch_marks', me))
    mk.matrix_world = M @ Matrix.Translation((0, 0, 0.0064))
    mk.data.materials.append(gold_mat('rv_watch_marks_gold', 0.08))
    parts.append(mk)
    for p in parts:
        _bone_parent_keep(p, rig, f'Bip01 {side} Forearm')
    return parts[0] if len(parts) == 1 else _join(parts, 'rv_watch')


def _join(objs, name):
    """Keep separate objects (each has its own material) under one empty for bookkeeping."""
    e = _link(bpy.data.objects.new(name, None))
    e['rv_group'] = [o.name for o in objs]
    return e


def studs(z):
    """Diamond studs on both earlobes."""
    rig = z['rig']
    _, verts = _bvh(z['mesh'])
    head = _bone_head(rig, 'Bip01 Head')
    out = []
    for sx in (1, -1):
        side = [v for v in verts if (v.x - head.x) * sx > 0.062 and abs(v.y - head.y) < 0.05 and head.z - 0.12 < v.z < head.z + 0.06]
        if not side:
            continue
        lobe = min(side, key=lambda v: v.z + 0.0 * v.y)
        bm = bmesh.new()
        _gem(bm, Vector((0, 0, 0)), 0.0042)
        me = bpy.data.meshes.new(f'rv_stud{sx}')
        bm.to_mesh(me)
        bm.free()
        o = _link(bpy.data.objects.new(f'rv_stud{sx}', me))
        o.matrix_world = Matrix.Translation(lobe + Vector((0.004 * sx, -0.002, 0.004))) @ _face_matrix(Vector((sx, -0.25, 0)))
        o.data.materials.append(diamond_mat('rv_stud_dia'))
        _bone_parent_keep(o, rig, 'Bip01 Head')
        out.append(o)
    return out


def grill(z):
    """Gold grill with iced fronts: six upper teeth (head bone) and six lower (jaw bone), set just behind the lips."""
    rig = z['rig']
    up = _bone_head(rig, 'Bip01 MUpperLip')
    lo = _bone_head(rig, 'Bip01 MBottomLip')
    cl = _bone_head(rig, 'Bip01 LMouthCorner')
    cr = _bone_head(rig, 'Bip01 RMouthCorner')
    mid = (cl + cr) / 2
    half = (cl - cr).length / 2
    ice = iced_mat('rv_grill_ice', scale=1100.0, stone=0.32, gold_rough=0.05)
    out = []
    for row, bone, top_z, h, back in (('up', 'Bip01 Head', mid.z + 0.009, 0.0105, 0.0105),
                                      ('lo', 'Bip01 MJaw', mid.z - 0.0005, 0.0085, 0.0125)):
        bm = bmesh.new()
        widths = (0.0072, 0.0068, 0.0082, 0.0082, 0.0068, 0.0072)
        total = sum(widths)
        span = min(half * 1.55, 0.034)
        x = -span / 2
        front_y = min(up.y, lo.y) + back
        for i, w in enumerate(widths):
            w = w * span / total
            cx = x + w / 2
            x += w
            u = cx / (span / 2)
            y = front_y + 0.010 * u * u              # dental arch curves back toward the corners
            yaw = math.atan2(0.020 * u / (span / 2), 1.0)
            T = Matrix.Translation(Vector((mid.x + cx, y, top_z - h / 2))) @ Matrix.Rotation(yaw, 4, 'Z')
            _tooth(bm, T, w * 0.94, 0.0042, h)
        me = bpy.data.meshes.new(f'rv_grill_{row}')
        bm.to_mesh(me)
        bm.free()
        for p in me.polygons:
            p.use_smooth = True
        o = _link(bpy.data.objects.new(f'rv_grill_{row}', me))
        bv = o.modifiers.new('bev', 'BEVEL')
        bv.width = 0.0009
        bv.segments = 2
        o.data.materials.append(ice)
        _bone_parent_keep(o, rig, bone)
        out.append(o)
    return out


def _tooth(bm, T, w, d, h):
    vs = []
    for sz in (-1, 1):
        for sy in (-1, 1):
            for sx in (-1, 1):
                taper = 0.82 if sz < 0 else 1.0          # narrower at the biting edge
                vs.append(bm.verts.new(T @ Vector((sx * w / 2 * taper, sy * d / 2, sz * h / 2))))
    idx = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    for f in idx:
        bm.faces.new([vs[i] for i in f])


# ----------------------------------------------------------------------------- expression
def grill_grin(z, amount=1.0):
    """A confident open grin that shows the grill: lips part, corners out and up, jaw down a little."""
    rig = z['rig']
    zach.smile(z, 0.8 * amount)
    zach._nudge(rig, 'Bip01 MUpperLip', Vector((0, 0.0, 0.0045)) * amount)
    for s in ('L', 'R'):
        zach._nudge(rig, f'Bip01 {s}Upperlip', Vector((0, 0.0, 0.004)) * amount)
        zach._nudge(rig, f'Bip01 {s}MouthBottom', Vector((0, 0.0005, -0.002)) * amount)
    zach._nudge(rig, 'Bip01 MBottomLip', Vector((0, 0.001, -0.003)) * amount)
    zach.rotate_world(rig, 'Bip01 MJaw', Quaternion((1, 0, 0), math.radians(7.0 * amount)))
    bpy.context.view_layer.update()
