"""Zach for "Wireless Drip": two new outfits and a new chair (TREATMENT.md, nothing from the Rollin' video).

    import drip
    a = drip.zach_drip('costa')    # GOLD HOUR: sand knit cardigan with chocolate tipping, ivory tee, ivory wide-leg
                                   # trousers, chocolate suede loafers, ivory cap with a suede bill, shield shades,
                                   # platinum tennis chain + iced 22, iced bracelet
    a = drip.zach_drip('noir')     # MONO: black leather overshirt, black trousers, black cap, shades, heavy iced
                                   # Cuban in platinum
    a['root']   moves him and the chair together; a['rig'], a['mesh'], a['parts'], a['chair']

The clothes are shells of the skinned body (they deform with the rig), each with a 'trim' colour attribute that the
material reads for knit tipping and seams. Rest-pose weights: avatar standing at the origin facing -Y, metres.
"""
import math
import os
import sys

import bmesh
import bpy
from mathutils import Matrix, Quaternion, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
ZACH = os.path.dirname(os.path.dirname(HERE))
for p in (HERE, ZACH, os.path.join(ZACH, 'rollin'), os.path.join(os.path.dirname(ZACH), 'tools')):
    if p not in sys.path:
        sys.path.insert(0, p)
import zach  # noqa: E402
import relic  # noqa: E402
import look05 as L5  # noqa: E402  (generic helpers only: bvh, bone parenting, torus, pave material)

PLAT = (0.86, 0.87, 0.89)


def _sm(e0, e1, x):
    t = min(1.0, max(0.0, (x - e0) / (e1 - e0)))
    return t * t * (3 - 2 * t)


# ----------------------------------------------------------------------------- materials
def knit_mat(name, colour, trim_colour, rib=True):
    """Fine-gauge knit: vertical rib stitches (wave bands) with a soft sheen; 'trim' attribute mixes in the tipping."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    b.inputs['Roughness'].default_value = 0.92
    b.inputs['Sheen Weight'].default_value = 0.45
    b.inputs['Sheen Roughness'].default_value = 0.5
    b.inputs['Sheen Tint'].default_value = (1, 0.97, 0.92, 1)
    at = nt.nodes.new('ShaderNodeAttribute')
    at.attribute_name = 'trim'
    mix = nt.nodes.new('ShaderNodeMix')
    mix.data_type = 'RGBA'
    mix.inputs['A'].default_value = (*colour, 1)
    mix.inputs['B'].default_value = (*trim_colour, 1)
    thr = nt.nodes.new('ShaderNodeMapRange')
    thr.inputs['From Min'].default_value, thr.inputs['From Max'].default_value = 0.45, 0.55
    nt.links.new(at.outputs['Fac'], thr.inputs['Value'])
    nt.links.new(thr.outputs['Result'], mix.inputs['Factor'])
    tc = nt.nodes.new('ShaderNodeTexCoord')
    st = nt.nodes.new('ShaderNodeTexWave')
    st.wave_type = 'BANDS'
    st.bands_direction = 'X'
    st.inputs['Scale'].default_value = 3.2       # object space is cm: ~3 ribs per cm
    st.inputs['Distortion'].default_value = 0.6
    nt.links.new(tc.outputs['Generated'], st.inputs['Vector'])
    st.inputs['Scale'].default_value = 260.0
    fold = nt.nodes.new('ShaderNodeTexNoise')
    fold.inputs['Scale'].default_value = 6.0
    fold.inputs['Detail'].default_value = 3.0
    nt.links.new(tc.outputs['Generated'], fold.inputs['Vector'])
    h = nt.nodes.new('ShaderNodeMath')
    h.operation = 'MULTIPLY_ADD'
    h.inputs[1].default_value = 0.25
    nt.links.new(st.outputs['Fac'], h.inputs[0])
    nt.links.new(fold.outputs['Fac'], h.inputs[2])
    bu = nt.nodes.new('ShaderNodeBump')
    bu.inputs['Strength'].default_value = 0.35
    bu.inputs['Distance'].default_value = 0.4
    nt.links.new(h.outputs[0], bu.inputs['Height'])
    nt.links.new(bu.outputs['Normal'], b.inputs['Normal'])
    # stitch shading: grooves slightly darker
    sh = nt.nodes.new('ShaderNodeMix')
    sh.data_type = 'RGBA'
    sh.blend_type = 'MULTIPLY'
    sh.inputs['Factor'].default_value = 0.25
    nt.links.new(mix.outputs['Result'], sh.inputs['A'])
    nt.links.new(st.outputs['Color'], sh.inputs['B'])
    nt.links.new(sh.outputs['Result'], b.inputs['Base Color'])
    return m


def fabric_mat(name, colour, rough=0.8, sheen=0.5, leather=False, suede=False):
    """Woven trouser cloth (fine twill bump), leather (low roughness, grain, coat) or suede (nap, dark sheen)."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*colour, 1)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Sheen Weight'].default_value = sheen
    tc = nt.nodes.new('ShaderNodeTexCoord')
    nz = nt.nodes.new('ShaderNodeTexNoise')
    nz.inputs['Scale'].default_value = 900.0 if leather else (1400.0 if suede else 500.0)
    nz.inputs['Detail'].default_value = 2.0
    nt.links.new(tc.outputs['Generated'], nz.inputs['Vector'])
    fold = nt.nodes.new('ShaderNodeTexNoise')
    fold.inputs['Scale'].default_value = 5.0
    nt.links.new(tc.outputs['Generated'], fold.inputs['Vector'])
    h = nt.nodes.new('ShaderNodeMath')
    h.operation = 'MULTIPLY_ADD'
    h.inputs[1].default_value = 0.12
    nt.links.new(nz.outputs['Fac'], h.inputs[0])
    nt.links.new(fold.outputs['Fac'], h.inputs[2])
    bu = nt.nodes.new('ShaderNodeBump')
    bu.inputs['Strength'].default_value = 0.3
    bu.inputs['Distance'].default_value = 0.3
    nt.links.new(h.outputs[0], bu.inputs['Height'])
    nt.links.new(bu.outputs['Normal'], b.inputs['Normal'])
    if leather:
        b.inputs['Roughness'].default_value = 0.38
        b.inputs['Coat Weight'].default_value = 0.35
        b.inputs['Coat Roughness'].default_value = 0.25
        b.inputs['Sheen Weight'].default_value = 0.0
    if suede:
        b.inputs['Sheen Weight'].default_value = 1.0
        b.inputs['Sheen Roughness'].default_value = 0.6
        b.inputs['Sheen Tint'].default_value = (0.9, 0.75, 0.6, 1)
    return m


def plat_mat(name='wd_plat', rough=0.1):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*PLAT, 1)
    b.inputs['Metallic'].default_value = 1.0
    b.inputs['Roughness'].default_value = rough
    return m


# ----------------------------------------------------------------------------- shells
def clean_edge(bm, teeth=3, relax=10, snap=None, lr=None, ln=None, unit=1.0):
    """Clean hems: strip the saw teeth a vertex cut leaves (vertices holding a single face), then relax the open
    border along itself so it runs as a smooth line instead of following the body's triangles."""
    for _ in range(teeth):
        lone = [v for v in bm.verts if len(v.link_faces) <= 1]
        if not lone:
            break
        bmesh.ops.delete(bm, geom=lone, context='VERTS')
    if snap:                              # put border vertices on the designed line (rest space x == bind space x)
        for v in bm.verts:
            if v.is_boundary:
                x = snap(Vector(v[lr]), Vector(v[ln]).normalized())
                if x is not None:
                    v.co.x = x * unit
    for _ in range(relax):
        new = {}
        for v in bm.verts:
            if not v.is_boundary:
                continue
            nb = [e.other_vert(v) for e in v.link_edges if e.is_boundary]
            if len(nb) == 2:
                new[v] = v.co * 0.5 + (nb[0].co + nb[1].co) * 0.25
        for v, co in new.items():
            v.co = co


def shell(z, name, weight_fn, strength_cm, material, trim_fn=None, solid=0.25, subsurf=1, smooth=4, cuts=2, snap=None):
    """Copy the skinned body, subdivide it (`cuts`, so hems and openings are clean rather than following the coarse
    body triangles), keep vertices with weight > 0 and push them out by weight * strength (cm) along the posed
    normals. Weights are evaluated per vertex on the standing rest pose (rest_pose); 'trim' attribute from trim_fn."""
    src, rig = z['mesh'], z['rig']
    c = src.copy()
    c.data = src.data.copy()
    c.name = name
    bpy.context.scene.collection.objects.link(c)
    for mod in list(c.modifiers):
        if mod.type == 'ARMATURE':
            mod.object = rig
        else:
            c.modifiers.remove(mod)
    if c.data.shape_keys:
        c.shape_key_clear()
    rest, nrm = rest_pose(z)
    names = {g.index: g.name for g in c.vertex_groups}
    bm = bmesh.new()
    bm.from_mesh(c.data)
    lr = bm.verts.layers.float_vector.new('rest')
    ln = bm.verts.layers.float_vector.new('rnrm')
    bm.verts.ensure_lookup_table()
    for i, v in enumerate(bm.verts):
        v[lr] = rest[i]
        v[ln] = nrm[i]
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=0.15)     # the body's split seam down the middle
    if cuts:
        bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=cuts, use_grid_fill=True)
    dl = bm.verts.layers.deform.active
    lt = bm.verts.layers.float.new('trim')
    pg = len(names)
    w = {}
    for v in bm.verts:
        dv = v[dl]
        bone = names.get(max(dv.keys(), key=lambda k: dv[k]), '') if len(dv) else ''
        p, n = Vector(v[lr]), Vector(v[ln]).normalized()
        w[v] = weight_fn(bone, p, n)
        v[lt] = trim_fn(bone, p, n) if trim_fn else 0.0
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if w[v] <= 0], context='VERTS')
    clean_edge(bm, relax=24, snap=snap, lr=lr, ln=ln, unit=1.0 / c.matrix_world.to_scale().x)
    for v in bm.verts:
        v[dl][pg] = w[v]
    bm.to_mesh(c.data)
    bm.free()
    c.vertex_groups.new(name='puff')
    if c.data.has_custom_normals:      # the body's custom split normals are stale after the edit: creases
        with bpy.context.temp_override(object=c, active_object=c, selected_objects=[c]):
            bpy.ops.mesh.customdata_custom_splitnormals_clear()
    for nm in ('rest', 'rnrm', 'sharp_edge', 'sharp_face', 'crease_edge'):
        if nm in c.data.attributes:
            c.data.attributes.remove(c.data.attributes[nm])
    c.data.materials.clear()
    c.data.materials.append(material)
    for p in c.data.polygons:
        p.material_index = 0
        p.use_smooth = True
    if subsurf:
        ss = c.modifiers.new('smooth', 'SUBSURF')
        ss.levels = ss.render_levels = subsurf
    dm = c.modifiers.new('puff', 'DISPLACE')
    dm.strength = strength_cm
    dm.mid_level = 0.0
    dm.vertex_group = 'puff'
    dm.direction = 'NORMAL'
    if smooth:
        sm = c.modifiers.new('relax', 'SMOOTH')
        sm.factor = 0.5
        sm.iterations = smooth
    so = c.modifiers.new('thick', 'SOLIDIFY')
    so.thickness = solid
    so.offset = -1.0
    return c


def rest_pose(z):
    """Vertex positions and normals of the body standing in the rest pose, feet on the floor at the origin (the
    rig's own origin is at the pelvis, so the raw matrices are not floor based)."""
    rig, src = z['rig'], z['mesh']
    keep = rig.data.pose_position
    rig.data.pose_position = 'REST'
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    ev = src.evaluated_get(dg)
    me = ev.to_mesh()
    R3 = ev.matrix_world.to_3x3()
    P = [ev.matrix_world @ v.co for v in me.vertices]
    N = [(R3 @ v.normal).normalized() for v in me.vertices]
    ev.to_mesh_clear()
    neck = rig.matrix_world @ rig.data.bones['Bip01 Neck'].head_local
    rig.data.pose_position = keep
    bpy.context.view_layer.update()
    floor = min(p.z for p in P)
    off = Vector((rig.matrix_world.translation.x, rig.matrix_world.translation.y, floor))
    NECK_Z[0] = (neck - off).z
    return [p - off for p in P], N


FACE = ('Head', 'Jaw', 'Lip', 'Mouth', 'Eye', 'Brow', 'Cheek', 'Nose', 'Ear', 'Tongue')


def _vneck(p, n):
    """Open front of the cardigan: a V from the hem to the collarbones (front faces only)."""
    if n.y > -0.2:
        return False
    half = 0.028 + 0.075 * _sm(1.18, 1.48, p.z)
    return abs(p.x) < half


def tee_w(bone, p, n):
    """Ivory crew-neck tee under the cardigan: close to the body, short sleeves, a clean collar at the neck base."""
    if any(k in bone for k in FACE) or 'Neck' in bone or 'Hand' in bone or 'Finger' in bone or 'Forearm' in bone:
        return 0
    if any(k in bone for k in ('Spine', 'Clavicle')):
        return 0.5 if p.z < NECK_Z[0] - 0.012 else 0
    if 'Pelvis' in bone:
        return 0.6 if p.z > 0.86 else 0
    if 'UpperArm' in bone:
        return 0.55 if abs(p.x) < 0.33 else 0
    if 'Thigh' in bone:
        return 0.6 if p.z > 0.88 else 0
    return 0


NECK_Z = [1.50]


def button_band(z, card, name='wd_band', radius=0.0075, buttons=4):
    """The cardigan's front bands: a ribbed tube swept along each side of the open V (the posed, displaced edge,
    smoothed), with horn buttons down the left band. Bone-parented to the chest so it rides the breathing."""
    rig = z['rig']
    sol = [m for m in card.modifiers if m.type == 'SOLIDIFY']
    for m in sol:
        m.show_viewport = False
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    e = card.evaluated_get(dg)
    me = e.to_mesh()
    bm = bmesh.new()
    bm.from_mesh(me)
    e.to_mesh_clear()
    for m in sol:
        m.show_viewport = True
    M = card.matrix_world
    pts = [M @ v.co for v in bm.verts if v.is_boundary]
    bm.free()
    chest = rig.matrix_world @ rig.pose.bones['Bip01 Spine2'].head
    front = [p for p in pts if p.y < chest.y - 0.04 and abs(p.x - chest.x) < 0.14 and 0.66 < p.z < NECK_Z[0] - 0.02]
    mat = bpy.data.materials.get('wd_band_knit') or knit_mat('wd_band_knit', (0.075, 0.042, 0.022), (0.06, 0.032, 0.018))
    horn = bpy.data.materials.new('wd_horn')
    horn.use_nodes = True
    hb = horn.node_tree.nodes['Principled BSDF']
    hb.inputs['Base Color'].default_value = (0.05, 0.03, 0.018, 1)
    hb.inputs['Roughness'].default_value = 0.25
    hb.inputs['Coat Weight'].default_value = 0.6
    out = []
    for side in (1, -1):
        ps = sorted([p for p in front if (p.x - chest.x) * side > 0], key=lambda p: -p.z)
        if len(ps) < 6:
            continue
        # smooth: average neighbours in height bins of 1.5 cm, then a moving average
        bins = {}
        for p in ps:
            bins.setdefault(round(p.z / 0.015), []).append(p)
        line = [sum(v, Vector()) / len(v) for k, v in sorted(bins.items(), reverse=True)]
        for _ in range(4):
            line = [line[0]] + [(line[i - 1] + line[i] * 2 + line[i + 1]) / 4 for i in range(1, len(line) - 1)] + [line[-1]]
        cu = bpy.data.curves.new(f'{name}{side}', 'CURVE')
        cu.dimensions = '3D'
        cu.bevel_depth = radius
        cu.bevel_resolution = 3
        sp = cu.splines.new('POLY')
        sp.points.add(len(line) - 1)
        for i, p in enumerate(line):
            sp.points[i].co = (p.x - side * radius * 0.6, p.y - radius * 0.3, p.z, 1)
        cu.use_fill_caps = True
        o = bpy.data.objects.new(f'{name}{side}', cu)
        bpy.context.scene.collection.objects.link(o)
        cu.materials.append(mat)
        o.scale = (1.0, 1.0, 1.0)
        L5._bone_parent_keep(o, rig, 'Bip01 Spine2')
        out.append(o)
        if side == 1 and buttons:
            for k in range(buttons):
                u = 0.12 + 0.62 * k / max(1, buttons - 1)
                p = line[min(len(line) - 1, int(u * (len(line) - 1)))]
                b = bpy.data.objects.new(f'wd_button{k}', None)
                bpy.ops.mesh.primitive_cylinder_add(radius=0.0065, depth=0.003, vertices=24,
                                                    location=(p.x - side * radius * 0.6, p.y - radius * 1.25, p.z),
                                                    rotation=(math.radians(90), 0, 0))
                bt = bpy.context.object
                bt.name = f'wd_button{k}'
                bev = bt.modifiers.new('bev', 'BEVEL')
                bev.width, bev.segments = 0.0012, 2
                bt.data.materials.append(horn)
                L5._bone_parent_keep(bt, rig, 'Bip01 Spine2')
                out.append(bt)
    return out


def cardigan_snap(p, n):
    """The cardigan's open front edge: border vertices on the chest go exactly onto the V."""
    if n.y > -0.05 or not (0.86 < p.z < 1.52):
        return None
    half = 0.028 + 0.075 * _sm(1.18, 1.48, p.z)
    if abs(abs(p.x) - half) > 0.05:
        return None
    return math.copysign(half, p.x)


def cardigan_w(bone, p, n):
    if any(k in bone for k in FACE) or 'Neck' in bone or 'Hand' in bone or 'Finger' in bone:
        return 0
    if _vneck(p, n):
        return 0
    back = 0.45 if n.y > 0.35 else 1.0
    if n.y < -0.2 and 0.86 < p.z < 1.5:          # the front edge rolls up thicker (sits well above the tee)
        half = 0.028 + 0.075 * _sm(1.18, 1.48, p.z)
        if abs(p.x) < half + 0.035:
            return 1.55
    if any(k in bone for k in ('Spine', 'Clavicle')):
        return back * (0.75 + 0.5 * _sm(1.25, 0.98, p.z))
    if 'Pelvis' in bone:
        return back * 1.1 if p.z > 0.86 else 0
    if 'UpperArm' in bone:
        return 0.75
    if 'Forearm' in bone:
        return 0.75 + 0.4 * _sm(0.45, 0.62, abs(p.x))         # sleeves full to the wrist, a soft blouse at the cuff
    if 'Thigh' in bone:
        return 1.1 if p.z > 0.88 else 0
    return 0


def cardigan_trim(bone, p, n):
    """Chocolate tipping: the V edge, the hem band and the cuffs."""
    if 'Forearm' in bone and abs(p.x) > 0.625:
        return 1.0
    if p.z < 0.915 and ('Pelvis' in bone or 'Thigh' in bone or 'Spine' in bone):
        return 1.0
    return 0.0


def trousers_w(bone, p, n):
    if 'Pelvis' in bone:
        return 0.7 if p.z < 1.0 else 0
    if 'Spine' in bone:
        return 0.6 if p.z < 1.02 else 0
    if 'Thigh' in bone:
        return 0.95
    if 'Calf' in bone:
        return 1.1 + 1.1 * _sm(0.5, 0.12, p.z)                 # wide leg, full at the hem
    if 'Foot' in bone:
        return 1.8 if p.z > 0.075 else 0                        # the hem falls over the loafer
    return 0


def trousers_trim(bone, p, n):
    """Pressed front crease: a thin line down the front of each leg."""
    if ('Thigh' in bone or 'Calf' in bone) and n.y < -0.5:
        cx = 0.095 if p.x > 0 else -0.095
        return 1.0 if abs(p.x - cx) < 0.004 else 0.0
    return 0.0


def loafer_w(bone, p, n):
    if 'Foot' in bone or 'Toe' in bone:
        return 0.55 if p.z < 0.085 else 0
    return 0


def overshirt_w(bone, p, n):
    """MONO: boxy leather overshirt, buttoned, collar up at the neck base."""
    if any(k in bone for k in FACE) or 'Hand' in bone or 'Finger' in bone:
        return 0
    if 'Neck' in bone:
        return 0.9 if p.z < 1.52 else 0
    if any(k in bone for k in ('Spine', 'Clavicle')):
        return 1.2
    if 'Pelvis' in bone:
        return 1.3 if p.z > 0.84 else 0
    if 'UpperArm' in bone:
        return 1.0
    if 'Forearm' in bone:
        return 1.0 if abs(p.x) < 0.58 else 0
    if 'Thigh' in bone:
        return 1.3 if p.z > 0.86 else 0
    return 0


def overshirt_trim(bone, p, n):
    """Placket seam and yoke seam (the material darkens these lines)."""
    if n.y < -0.3 and abs(p.x) < 0.005 and p.z < 1.45:
        return 1.0
    if n.y > 0.3 and abs(p.z - 1.36) < 0.004:
        return 1.0
    return 0.0


def seam_mat(name, colour, seam_colour, leather=False):
    m = fabric_mat(name, colour, rough=0.8, leather=leather)
    nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    at = nt.nodes.new('ShaderNodeAttribute')
    at.attribute_name = 'trim'
    mix = nt.nodes.new('ShaderNodeMix')
    mix.data_type = 'RGBA'
    mix.inputs['A'].default_value = (*colour, 1)
    mix.inputs['B'].default_value = (*seam_colour, 1)
    nt.links.new(at.outputs['Fac'], mix.inputs['Factor'])
    nt.links.new(mix.outputs['Result'], b.inputs['Base Color'])
    return m


# ----------------------------------------------------------------------------- jewelry
def _neck_path(z, over, drop=0.10, n=200, lift=0.006):
    """Points round the neck base lying on `over` (the shirt or cardigan) and the skin, front hanging in a U."""
    rig = z['rig']
    surf, _ = L5._bvh(over) if over else (None, None)
    body, _ = L5._bvh(z['mesh'])
    neck = L5._bone_head(rig, 'Bip01 Neck')
    head = L5._bone_head(rig, 'Bip01 Head')
    up = (head - neck).normalized()
    pts = []
    for i in range(n):
        a = 2 * math.pi * i / n
        sag = max(0.0, -math.cos(a)) ** 1.6
        radial = Vector((math.sin(a), math.cos(a), 0))
        p = neck + Vector((math.sin(a) * (0.062 + 0.008 * sag), math.cos(a) * 0.066 + 0.01, 0)) - up * (0.03 + drop * sag)
        fw = Vector((0, -1, 0))
        hits = [h for h in ((surf.ray_cast(p + fw * 0.35, -fw, 0.7) if surf else (None,) * 4),
                            body.ray_cast(p + fw * 0.35, -fw, 0.7)) if h[0] is not None]
        front = min(hits, key=lambda h: h[3]) if hits else None
        base = neck + up * 0.012
        sk = body.ray_cast(base + radial * 0.3, -radial, 0.4)
        side_p = (sk[0] + radial * lift) if sk[0] is not None else base + radial * 0.08
        w = _sm(0.2, 0.55, sag)
        if front is None or w <= 0:
            loc, nr = side_p, radial.copy()
        else:
            fn = front[1] if front[1].dot(fw) > 0 else -front[1]
            loc, nr = side_p.lerp(front[0] + fn * lift, w), radial.lerp(fn, w).normalized()
        co, sn, _, _ = body.find_nearest(loc)
        if co is not None and (loc - co).dot(sn) < lift:
            loc = co + sn * lift
        pts.append((loc, nr))
    return pts


def _resample(pts, pitch):
    L = [0.0]
    for i in range(1, len(pts)):
        L.append(L[-1] + (pts[i][0] - pts[i - 1][0]).length)
    total = L[-1] + (pts[0][0] - pts[-1][0]).length
    out, j = [], 0
    for k in range(int(total / pitch)):
        s = k * pitch
        while j < len(L) - 2 and L[j + 1] < s:
            j += 1
        jn = min(j + 1, len(pts) - 1)
        t = (s - L[j]) / max(1e-6, L[jn] - L[j])
        out.append((pts[j][0].lerp(pts[jn][0], t), pts[j][1].lerp(pts[jn][1], t).normalized(),
                    (pts[jn][0] - pts[j][0]).normalized(), s / total))
    return out


def tennis_chain(z, over, name='wd_tennis'):
    """A tennis chain: one row of round stones in platinum cups, about 4 mm, with an iced '22' pendant."""
    pts = _resample(_neck_path(z, over, drop=0.085, lift=0.004), 0.0046)
    bm_c, bm_g = bmesh.new(), bmesh.new()
    bottom = None
    for p, nr, t, u in pts:
        if abs(u - 0.5) < 0.012:
            bottom = bottom or (p, nr)
            continue
        R = L5._frame(t, nr)
        L5._torus(bm_c, p, R, 0.0022, 0.0022, 0.0007, seg=10, rseg=6)
        L5._gem(bm_g, Vector((0, 0, 0)), 0.0019, facets=8)
        for v in bm_g.verts[-17:]:
            v.co = p + nr * 0.0008 + R @ v.co
    objs = []
    for bm, nm, mat in ((bm_c, name + '_cups', plat_mat()), (bm_g, name + '_stones', L5.diamond_mat('wd_diamond'))):
        me = bpy.data.meshes.new(nm)
        bm.to_mesh(me)
        bm.free()
        for poly in me.polygons:
            poly.use_smooth = nm.endswith('cups')
        o = L5._link(bpy.data.objects.new(nm, me))
        o.data.materials.append(mat)
        L5._bone_parent_keep(o, z['rig'], 'Bip01 Spine2')
        objs.append(o)
    if bottom:
        objs += pendant22(z, bottom[0], bottom[1])
    return objs


def pendant22(z, at, nr):
    """Iced '22' in platinum, about 4.5 cm, hanging from a small bail."""
    ice = L5.iced_mat('wd_22_ice', base=PLAT, scale=1800.0, stone=0.95, gold_rough=0.08)
    bpy.ops.object.text_add()
    t = bpy.context.object
    t.name = 'wd_22'
    t.data.body = '22'
    t.data.align_x = 'CENTER'
    t.data.align_y = 'TOP'
    t.data.size = 0.06
    t.data.extrude = 0.0025
    t.data.bevel_depth = 0.0008
    t.data.space_character = 0.9
    font = os.path.join(os.environ.get('ZW', '/root/zach_work'), 'fonts', 'Anton-Regular.ttf')
    if os.path.exists(font):
        t.data.font = bpy.data.fonts.load(font)
    fwd = nr.normalized() if nr.y < -0.3 else Vector((0, -1, 0))      # the plate follows the shirt's slope
    upv = (Vector((0, 0, 1)) - fwd * fwd.z).normalized()
    xa = upv.cross(fwd).normalized()                                  # viewer's left to right
    M = Matrix((xa, upv, fwd)).transposed().to_4x4()
    t.matrix_world = Matrix.Translation(at + fwd * 0.0045 - upv * 0.006) @ M
    t.data.materials.append(ice)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.0045, minor_radius=0.0012, location=at + fwd * 0.004,
                                     rotation=(0, math.pi / 2, math.atan2(fwd.y, fwd.x) + math.pi / 2))
    bail = bpy.context.object
    bail.name = 'wd_22_bail'
    bail.data.materials.append(plat_mat('wd_bail'))
    for o in (t, bail):
        L5._bone_parent_keep(o, z['rig'], 'Bip01 Spine2')
    return [t, bail]


def cuban(z, over, name='wd_cuban'):
    """MONO: a heavy 14 mm Cuban in iced platinum lying on the overshirt collar."""
    pts = _resample(_neck_path(z, over, drop=0.06, lift=0.006), 0.0105)
    bm = bmesh.new()
    for k, (p, nr, t, u) in enumerate(pts):
        R = L5._frame(t, nr) @ Matrix.Rotation(math.radians(24 if k % 2 else -24), 3, 'X')
        L5._torus(bm, p + nr * 0.0035, R, 0.0068, 0.0052, 0.0025)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for poly in me.polygons:
        poly.use_smooth = True
    o = L5._link(bpy.data.objects.new(name, me))
    o.data.materials.append(L5.iced_mat('wd_cuban_ice', base=PLAT, scale=1500.0, stone=0.8, gold_rough=0.1))
    L5._bone_parent_keep(o, z['rig'], 'Bip01 Spine2')
    return [o]


def bracelet(z, side='L'):
    """A slim iced bangle round the wrist."""
    rig = z['rig']
    hand = L5._bone_head(rig, f'Bip01 {side} Hand')
    fore = L5._bone_head(rig, f'Bip01 {side} Forearm')
    axis = (hand - fore).normalized()
    c = hand - axis * 0.03
    _, verts = L5._bvh(z['mesh'])
    near = [v for v in verts if (v - c).length < 0.06 and abs((v - c).dot(axis)) < 0.008]
    rad = sum(((v - c) - axis * (v - c).dot(axis)).length for v in near) / max(1, len(near)) if near else 0.03
    o = L5._tube('wd_bangle', rad + 0.003, rad + 0.0065, 0.007, Matrix.Translation(c) @ L5._face_matrix(axis))
    o.data.materials.append(L5.iced_mat('wd_bangle_ice', base=PLAT, scale=2400.0, stone=1.0, gold_rough=0.08))
    L5._bone_parent_keep(o, rig, f'Bip01 {side} Forearm')
    return o


# ----------------------------------------------------------------------------- the chair
def _mat(name, colour, rough, metal=0.0, coat=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*colour, 1)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    b.inputs['Coat Weight'].default_value = coat
    b.inputs['Coat Roughness'].default_value = 0.03
    return m


def carbon_mat():
    """Satin carbon weave under a clear coat."""
    m = _mat('gt_carbon', (0.012, 0.012, 0.014), 0.35, coat=1.0)
    nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    tc = nt.nodes.new('ShaderNodeTexCoord')
    ch = nt.nodes.new('ShaderNodeTexChecker')
    ch.inputs['Scale'].default_value = 180.0
    ch.inputs['Color1'].default_value = (0.008, 0.008, 0.01, 1)
    ch.inputs['Color2'].default_value = (0.03, 0.03, 0.034, 1)
    mp = nt.nodes.new('ShaderNodeMapping')
    mp.inputs['Rotation'].default_value = (0, 0, math.radians(45))
    nt.links.new(tc.outputs['Object'], mp.inputs['Vector'])
    nt.links.new(mp.outputs['Vector'], ch.inputs['Vector'])
    nt.links.new(ch.outputs['Color'], b.inputs['Base Color'])
    return m


def quilted_mat(colour=(0.62, 0.55, 0.45)):
    """Cream nappa, diamond quilted (rotated brick texture as the stitch grid, cushion bump between)."""
    m = _mat('gt_quilt', colour, 0.48, coat=0.1)
    nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    b.inputs['Sheen Weight'].default_value = 0.3
    tc = nt.nodes.new('ShaderNodeTexCoord')
    mp = nt.nodes.new('ShaderNodeMapping')
    mp.inputs['Rotation'].default_value = (0, math.radians(45), 0)
    mp.inputs['Scale'].default_value = (18, 18, 18)
    nt.links.new(tc.outputs['Object'], mp.inputs['Vector'])
    vo = nt.nodes.new('ShaderNodeTexVoronoi')
    vo.feature = 'DISTANCE_TO_EDGE'
    vo.inputs['Randomness'].default_value = 0.0
    nt.links.new(mp.outputs['Vector'], vo.inputs['Vector'])
    mr = nt.nodes.new('ShaderNodeMapRange')
    mr.inputs['From Min'].default_value, mr.inputs['From Max'].default_value = 0.0, 0.25
    nt.links.new(vo.outputs['Distance'], mr.inputs['Value'])
    bu = nt.nodes.new('ShaderNodeBump')
    bu.inputs['Strength'].default_value = 0.6
    bu.inputs['Distance'].default_value = 0.004
    nt.links.new(mr.outputs['Result'], bu.inputs['Height'])
    nt.links.new(bu.outputs['Normal'], b.inputs['Normal'])
    dk = nt.nodes.new('ShaderNodeMix')
    dk.data_type = 'RGBA'
    dk.inputs['A'].default_value = (colour[0] * 0.55, colour[1] * 0.52, colour[2] * 0.5, 1)
    dk.inputs['B'].default_value = (*colour, 1)
    sq = nt.nodes.new('ShaderNodeMapRange')
    sq.inputs['From Min'].default_value, sq.inputs['From Max'].default_value = 0.0, 0.06
    nt.links.new(vo.outputs['Distance'], sq.inputs['Value'])
    nt.links.new(sq.outputs['Result'], dk.inputs['Factor'])
    nt.links.new(dk.outputs['Result'], b.inputs['Base Color'])
    return m


def _rounded_box(name, size, loc, mat, bevel, col, rot=(0, 0, 0), seg=4):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co = Vector((v.co.x * size[0], v.co.y * size[1], v.co.z * size[2]))
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(name, me)
    col.objects.link(o)
    o.location, o.rotation_euler = loc, rot
    b = o.modifiers.new('bev', 'BEVEL')
    b.width, b.segments = bevel, seg
    o.modifiers.new('ws', 'WEIGHTED_NORMAL').keep_sharp = False
    for p in me.polygons:
        p.use_smooth = True
    me.materials.append(mat)
    return o


def _pod(name, col, mat):
    """The drive base: a long low lens-shaped pod (plan: rounded rectangle, profile tapering to the nose)."""
    bm = bmesh.new()
    nu, nv = 48, 16
    rows = []
    for i in range(nu + 1):
        y = -0.46 + 0.86 * i / nu                     # nose at -Y
        t = (y + 0.46) / 0.86
        half_w = 0.25 * (1 - (1 - min(1.0, t * 3.0)) ** 2 * 0.35)
        top = 0.33 - 0.10 * (1 - min(1.0, t * 2.2)) ** 2
        bot = 0.10 + 0.03 * (1 - min(1.0, t * 3.0))
        row = []
        for j in range(nv):
            a = 2 * math.pi * j / nv
            cx, cz = math.cos(a), math.sin(a)
            sx = math.copysign(abs(cx) ** 0.45, cx)
            sz = math.copysign(abs(cz) ** 0.45, cz)
            zc, hz = (top + bot) / 2, (top - bot) / 2
            row.append(bm.verts.new((sx * half_w, y, zc + sz * hz)))
        rows.append(row)
    for i in range(nu):
        for j in range(nv):
            bm.faces.new((rows[i][j], rows[i][(j + 1) % nv], rows[i + 1][(j + 1) % nv], rows[i + 1][j]))
    bm.faces.new(list(reversed(rows[0])))
    bm.faces.new(rows[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(name, me)
    col.objects.link(o)
    o.modifiers.new('sub', 'SUBSURF').levels = 2
    for p in me.polygons:
        p.use_smooth = True
    me.materials.append(mat)
    return o


def _spoked_wheel(name, col, r, w, loc, tyre, rim, glow):
    """Low-profile tyre, thin titanium rim with 12 twisted spokes, a soft light ring on the inner rim face."""
    parts = []
    bm = bmesh.new()
    L5._torus(bm, Vector((0, 0, 0)), Matrix.Identity(3), r - 0.018, r - 0.018, 0.02, seg=64, rseg=12)
    me = bpy.data.meshes.new(name + '_tyre')
    bm.to_mesh(me)
    bm.free()
    t = bpy.data.objects.new(name + '_tyre', me)
    me.materials.append(tyre)
    parts.append(t)
    bm = bmesh.new()
    L5._torus(bm, Vector((0, 0, 0)), Matrix.Identity(3), r - 0.04, r - 0.04, 0.007, seg=64, rseg=8)
    for k in range(12):
        a = 2 * math.pi * k / 12
        a2 = a + 0.25
        p0 = Vector((math.cos(a) * 0.03, math.sin(a) * 0.03, 0.012 * (1 if k % 2 else -1)))
        p1 = Vector((math.cos(a2) * (r - 0.045), math.sin(a2) * (r - 0.045), 0))
        d = p1 - p0
        R = L5._frame(d, Vector((0, 0, 1)))
        g = bmesh.ops.create_cone(bm, cap_ends=True, segments=8, radius1=0.0035, radius2=0.0025, depth=d.length)
        for v in g['verts']:
            v.co = p0 + d / 2 + R @ Matrix.Rotation(math.pi / 2, 3, 'Y') @ v.co
    g = bmesh.ops.create_cone(bm, cap_ends=True, segments=32, radius1=0.035, radius2=0.035, depth=0.04)
    me = bpy.data.meshes.new(name + '_rim')
    bm.to_mesh(me)
    bm.free()
    rm = bpy.data.objects.new(name + '_rim', me)
    me.materials.append(rim)
    for p in me.polygons:
        p.use_smooth = True
    parts.append(rm)
    bm = bmesh.new()
    L5._torus(bm, Vector((0, 0, -w * 0.3)), Matrix.Identity(3), r - 0.052, r - 0.052, 0.0025, seg=64, rseg=6)
    me = bpy.data.meshes.new(name + '_glow')
    bm.to_mesh(me)
    bm.free()
    gl = bpy.data.objects.new(name + '_glow', me)
    me.materials.append(glow)
    parts.append(gl)
    hub = bpy.data.objects.new(name, None)
    col.objects.link(hub)
    hub.location = loc
    hub.rotation_euler = (0, math.radians(90), 0)
    for o in parts:
        col.objects.link(o)
        o.parent = hub
        for p in o.data.polygons:
            p.use_smooth = True
    return hub


def _taper(o, k):
    """Narrow toward the top (local +Z) by factor k (negative = narrower)."""
    m = o.modifiers.new('taper', 'SIMPLE_DEFORM')
    m.deform_method = 'TAPER'
    m.deform_axis = 'Z'
    m.factor = k
    m.lock_y = True


def _wrap(o, deg):
    """Bend the shell round the sitter (about local Z)."""
    m = o.modifiers.new('wrap', 'SIMPLE_DEFORM')
    m.deform_method = 'BEND'
    m.deform_axis = 'Z'
    m.angle = math.radians(deg)


def build_chair(name='gt'):
    """The GT chair: low carbon pod on thin spoked wheels, titanium frame rails, cream quilted bucket seat with an
    integrated headrest, blade armrests, a knurled titanium joystick. Seat front faces -Y, cushion top at SEAT_Z."""
    S = zach.SEAT_Z
    col = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(col)
    carbon = carbon_mat()
    quilt = quilted_mat()
    nappa = _mat('gt_nappa', (0.60, 0.53, 0.43), 0.5)
    ti = _mat('gt_titanium', (0.62, 0.62, 0.64), 0.22, metal=1.0)
    tyre = _mat('gt_tyre', (0.012, 0.012, 0.013), 0.65)
    glow = bpy.data.materials.new('gt_glow')
    glow.use_nodes = True
    gb = glow.node_tree.nodes['Principled BSDF']
    gb.inputs['Base Color'].default_value = (1, 1, 1, 1)
    gb.inputs['Emission Color'].default_value = (1.0, 0.96, 0.9, 1)
    gb.inputs['Emission Strength'].default_value = 6.0
    objs = []
    objs.append(_pod(f'{name}_pod', col, carbon))
    # light seam along the pod's flank (a thin emissive strip)
    for sx in (1, -1):
        objs.append(_rounded_box(f'{name}_seam{sx}', (0.004, 0.62, 0.006), (0.252 * sx, -0.02, 0.2), glow, 0.002, col))
    for sx in (1, -1):
        objs.append(_spoked_wheel(f'{name}_drive{sx}', col, 0.175, 0.07, (0.305 * sx, -0.02, 0.175), tyre, ti, glow))
        objs.append(_spoked_wheel(f'{name}_casterF{sx}', col, 0.065, 0.04, (0.2 * sx, -0.40, 0.065), tyre, ti, glow))
        objs.append(_spoked_wheel(f'{name}_casterB{sx}', col, 0.065, 0.04, (0.2 * sx, 0.36, 0.065), tyre, ti, glow))
    # seat bucket: cushion, side bolsters, back with wings, integrated headrest
    objs.append(_rounded_box(f'{name}_cushion', (0.44, 0.50, 0.075), (0, -0.19, S - 0.04), quilt, 0.03, col))
    for sx in (1, -1):
        objs.append(_rounded_box(f'{name}_bolster{sx}', (0.05, 0.48, 0.10), (0.235 * sx, -0.19, S - 0.025), nappa, 0.024, col))
    tilt = math.radians(-8)
    back = _rounded_box(f'{name}_back', (0.44, 0.075, 0.86), (0, 0.06, S + 0.44), quilt, 0.034, col, rot=(tilt, 0, 0))
    _taper(back, -0.38)
    objs.append(back)
    shell_ = _rounded_box(f'{name}_shell', (0.50, 0.05, 0.90), (0, 0.115, S + 0.44), carbon, 0.02, col, rot=(tilt, 0, 0))
    _taper(shell_, -0.38)
    _wrap(shell_, 40)
    objs.append(shell_)
    objs.append(_rounded_box(f'{name}_seatshell', (0.50, 0.54, 0.035), (0, -0.19, S - 0.095), carbon, 0.012, col))
    # titanium frame rails: from the pod up the back of the shell
    for sx in (1, -1):
        objs.append(_rounded_box(f'{name}_rail{sx}', (0.016, 0.016, 0.42), (0.20 * sx, 0.06, S - 0.06), ti, 0.006, col,
                                 rot=(math.radians(20), 0, 0)))
    # blade armrests on thin posts
    for sx in (1, -1):
        objs.append(_rounded_box(f'{name}_armpost{sx}', (0.018, 0.018, 0.2), (0.275 * sx, -0.03, S + 0.08), ti, 0.006, col))
        objs.append(_rounded_box(f'{name}_armblade{sx}', (0.012, 0.40, 0.03), (0.275 * sx, -0.17, S + 0.18), ti, 0.005, col))
        objs.append(_rounded_box(f'{name}_armpad{sx}', (0.075, 0.36, 0.035), (0.275 * sx, -0.16, S + 0.21), nappa, 0.016, col))
    # joystick on the right (-X): a low carbon pod with a knurled titanium knob
    objs.append(_rounded_box(f'{name}_joypod', (0.065, 0.10, 0.04), (-0.275, -0.38, S + 0.225), carbon, 0.015, col))
    bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.016, depth=0.035, location=(-0.275, -0.39, S + 0.262))
    kn = bpy.context.object
    kn.name = f'{name}_knob'
    for c in kn.users_collection:
        c.objects.unlink(kn)
    col.objects.link(kn)
    kn.data.materials.append(ti)
    kn.modifiers.new('bev', 'BEVEL').width = 0.004
    objs.append(kn)
    objs.append(_rounded_box(f'{name}_joyled', (0.03, 0.004, 0.006), (-0.275, -0.431, S + 0.23), glow, 0.001, col))
    # one carbon footplate with a titanium hanger
    objs.append(_rounded_box(f'{name}_hanger', (0.05, 0.03, 0.40), (0, -0.47, S - 0.28), ti, 0.008, col,
                             rot=(math.radians(18), 0, 0)))
    objs.append(_rounded_box(f'{name}_foot', (0.40, 0.22, 0.022), (0, -0.60, 0.10), carbon, 0.01, col,
                             rot=(math.radians(-8), 0, 0)))
    root = bpy.data.objects.new(f'{name}_root', None)
    col.objects.link(root)
    for o in col.objects:
        if o.parent is None and o is not root:
            o.parent = root
        o['cine_solid'] = True
    return root


# ----------------------------------------------------------------------------- assemble
LOOK = {
    'costa': dict(shirt=(0.80, 0.76, 0.68), crown=(0.10, 0.058, 0.034), bill=(0.10, 0.058, 0.034), logo=(0.10, 0.058, 0.034)),
    'noir':  dict(shirt=(0.02, 0.02, 0.022), crown=(0.015, 0.015, 0.017), bill=(0.015, 0.015, 0.017),
                  logo=(0.015, 0.015, 0.017)),
}


def zach_drip(look='costa', name='zach'):
    zach.LOOKS['wd_' + look] = LOOK[look]
    z = zach.build(look='wd_' + look, name=name)
    rig = z['rig']
    sh = relic.shades(rig)                     # built at the rest pose, bone-parented to the head
    sh.data.materials.append(relic.black_resin_mat('wd_shades'))
    zach.pose_seated(z, hands='lap')
    bpy.context.view_layer.update()
    parts = [sh]
    rest_pose(z)
    if look == 'costa':
        tee = shell(z, 'wd_tee', tee_w, 1.0, fabric_mat('wd_cotton', (0.80, 0.77, 0.70), 0.9, 0.4), solid=0.2, smooth=14)
        parts.append(tee)
        card = shell(z, 'wd_cardigan', cardigan_w, 1.6,
                     knit_mat('wd_knit', (0.36, 0.215, 0.085), (0.06, 0.032, 0.018)), trim_fn=cardigan_trim, solid=0.4,
                     snap=None)
        trou = shell(z, 'wd_trousers', trousers_w, 2.2,
                     seam_mat('wd_trouser_m', (0.74, 0.70, 0.62), (0.62, 0.58, 0.51)), trim_fn=trousers_trim, solid=0.3)
        shoe = shell(z, 'wd_loafers', loafer_w, 0.6, fabric_mat('wd_suede', (0.14, 0.08, 0.045), 0.9, suede=True),
                     solid=0.2)
        parts += [card, trou, shoe]
        bpy.context.view_layer.update()
        parts += button_band(z, card)
        parts += tennis_chain(z, tee)
        parts.append(bracelet(z, 'L'))
    else:
        top = shell(z, 'wd_overshirt', overshirt_w, 1.8,
                    seam_mat('wd_leather', (0.018, 0.018, 0.02), (0.004, 0.004, 0.005), leather=True),
                    trim_fn=overshirt_trim, solid=0.35)
        trou = shell(z, 'wd_trousers', trousers_w, 1.8, fabric_mat('wd_black_wool', (0.018, 0.018, 0.02), 0.8),
                     solid=0.3)
        shoe = shell(z, 'wd_boots', loafer_w, 0.7, fabric_mat('wd_boot', (0.01, 0.01, 0.011), 0.3, leather=True),
                     solid=0.2)
        parts += [top, trou, shoe]
        bpy.context.view_layer.update()
        parts += cuban(z, top)
        parts.append(bracelet(z, 'L'))
    chair = build_chair(name + '_gt')
    root = bpy.data.objects.new(name + '_root', None)
    bpy.context.scene.collection.objects.link(root)
    chair.parent = root
    rig.parent = root
    bpy.context.view_layer.update()
    return dict(z=z, rig=rig, mesh=z['mesh'], parts=parts, chair=chair, root=root, look=look)
