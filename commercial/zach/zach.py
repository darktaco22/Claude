"""Zach McManus for the film: Rocketbox Male_Adult_06 dressed and posed after his own photos
(RESEARCH.md: 30 Nov 2026 street photo, 17 Dec 2026 livestream).

    import zach
    z = zach.build(look='godspeed')      # or 'stream' (red tee, grey cap)
    zach.pose_seated(z, hands='lap')     # 'lap' | 'joystick'
    chair = zach.build_chair(z)

Looks:
  godspeed  black cap with an orange logo, black GODSPEED sweatshirt, gold chain, jeans, black sneakers
  stream    light grey cap with a dark brim, red tee (the avatar's own red), no print
Both: short full dark-brown beard and moustache, brown eyes, fuller cheeks.
"""
import math
import os

import bmesh
import bpy
from mathutils import Matrix, Quaternion, Vector

import people

AV = 'Male_Adult_06'
TEX = os.environ.get('ZACH_TEX', '/root/zach_work/tex')
SEAT_Z = 0.52          # top of the Permobil seat cushion


# ----------------------------------------------------------------------------- materials
def _shirt_tint(colour):
    """Body texture: turn the red shirt into `colour` (keeps the fabric's shading); skin and jeans untouched."""
    def tint(nt, sock, _ti):
        sep = nt.nodes.new('ShaderNodeSeparateColor')
        sep.mode = 'HSV'
        nt.links.new(sock, sep.inputs[0])
        def math_node(op, a, b):
            n = nt.nodes.new('ShaderNodeMath')
            n.operation = op
            for i, v in enumerate((a, b)):
                if isinstance(v, (int, float)):
                    n.inputs[i].default_value = v
                else:
                    nt.links.new(v, n.inputs[i])
            return n.outputs[0]
        red_h = math_node('MAXIMUM', math_node('LESS_THAN', sep.outputs[0], 0.035),
                          math_node('GREATER_THAN', sep.outputs[0], 0.94))
        mask = math_node('MULTIPLY', red_h, math_node('GREATER_THAN', sep.outputs[1], 0.42))
        val = math_node('MULTIPLY', sep.outputs[2], 1.0)
        dark = nt.nodes.new('ShaderNodeMix')
        dark.data_type = 'RGBA'
        dark.blend_type = 'MULTIPLY'
        dark.inputs['Factor'].default_value = 1.0
        nt.links.new(val, dark.inputs[6])
        dark.inputs[7].default_value = (*(colour or (1, 1, 1)), 1)
        mix = nt.nodes.new('ShaderNodeMix')
        mix.data_type = 'RGBA'
        if colour is None:
            mix.inputs['Factor'].default_value = 0.0        # keep the shirt (stream look: red tee)
        else:
            nt.links.new(mask, mix.inputs['Factor'])
        nt.links.new(sock, mix.inputs[6])
        nt.links.new(dark.outputs[2], mix.inputs[7])
        # jeans: his are mid-blue (the avatar's are dark grey-green). Legs = lower half of the rest-pose box.
        tc = nt.nodes.new('ShaderNodeTexCoord')
        gz = nt.nodes.new('ShaderNodeSeparateXYZ')
        nt.links.new(tc.outputs['Generated'], gz.inputs[0])
        legs = math_node('MULTIPLY', math_node('LESS_THAN', gz.outputs[2], 0.50),
                         math_node('GREATER_THAN', gz.outputs[2], 0.075))
        denim = nt.nodes.new('ShaderNodeMix')
        denim.data_type = 'RGBA'
        denim.blend_type = 'MULTIPLY'
        denim.inputs['Factor'].default_value = 1.0
        nt.links.new(math_node('MINIMUM', math_node('MULTIPLY', sep.outputs[2], 2.6), 1.0), denim.inputs[6])
        denim.inputs[7].default_value = (0.13, 0.22, 0.42, 1)
        jm = nt.nodes.new('ShaderNodeMix')
        jm.data_type = 'RGBA'
        nt.links.new(legs, jm.inputs['Factor'])
        nt.links.new(mix.outputs[2], jm.inputs[6])
        nt.links.new(denim.outputs[2], jm.inputs[7])
        return jm.outputs[2]
    return tint


def _head_tint(nt, sock, _ti):
    """Head texture: blue-grey irises -> dark brown; beard area painted dark with a stubble noise
    (mask = the beard mask image rasterised by _beard_weights)."""
    def node(kind, **kw):
        n = nt.nodes.new(kind)
        for k, v in kw.items():
            setattr(n, k, v)
        return n
    def math_node(op, a, b):
        n = node('ShaderNodeMath', operation=op)
        for i, v in enumerate((a, b)):
            if isinstance(v, (int, float)):
                n.inputs[i].default_value = v
            else:
                nt.links.new(v, n.inputs[i])
        return n.outputs[0]
    def mix(fac, a, b, blend='MIX'):
        n = node('ShaderNodeMix', data_type='RGBA', blend_type=blend)
        for sock_in, v in ((n.inputs['Factor'], fac), (n.inputs[6], a), (n.inputs[7], b)):
            if isinstance(v, (int, float)):
                sock_in.default_value = v
            elif isinstance(v, tuple):
                sock_in.default_value = v
            else:
                nt.links.new(v, sock_in)
        return n.outputs[2]
    sep = node('ShaderNodeSeparateColor', mode='HSV')
    nt.links.new(sock, sep.inputs[0])
    iris = math_node('MULTIPLY', math_node('MULTIPLY', math_node('GREATER_THAN', sep.outputs[0], 0.15),
                                                      math_node('LESS_THAN', sep.outputs[0], 0.78)),
                     math_node('MULTIPLY', math_node('GREATER_THAN', sep.outputs[1], 0.06),
                               math_node('LESS_THAN', sep.outputs[2], 0.72)))
    brown = mix(1.0, math_node('MULTIPLY', sep.outputs[2], 0.9), (0.30, 0.15, 0.07, 1), 'MULTIPLY')
    col = mix(iris, sock, brown)
    # beard: dark brown, broken by a fine noise so skin shows through like short hair
    attr = _mask_node(nt)
    tc = node('ShaderNodeTexCoord')
    mp = node('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (1.0, 1.0, 0.3)          # strands run down the face
    nt.links.new(tc.outputs['Object'], mp.inputs['Vector'])
    nz = node('ShaderNodeTexNoise')                             # object space is cm
    nz.inputs['Scale'].default_value = 60.0                     # strand streaks ~0.2 mm
    nz.inputs['Detail'].default_value = 2.0
    nt.links.new(mp.outputs['Vector'], nz.inputs['Vector'])
    cl = node('ShaderNodeTexNoise')
    cl.inputs['Scale'].default_value = 6.0                      # clumps, light and dark
    nt.links.new(tc.outputs['Object'], cl.inputs['Vector'])
    # crisp trimmed edge with a fine hairy fringe: (mask - 0.2 - 0.6*noise) * 8
    edge = math_node('MULTIPLY', math_node('SUBTRACT', math_node('SUBTRACT', attr.outputs['Color'], 0.2),
                                                           math_node('MULTIPLY', nz.outputs['Fac'], 0.6)), 8.0)
    hairy = math_node('MULTIPLY', math_node('MINIMUM', math_node('MAXIMUM', edge, 0.0), 1.0), 0.94)
    strand = mix(nz.outputs['Fac'], (0.010, 0.007, 0.005, 1), (0.065, 0.040, 0.024, 1))
    beard_col = mix(math_node('MULTIPLY', cl.outputs['Fac'], 0.5), strand, (0.03, 0.02, 0.013, 1))
    return mix(hairy, col, beard_col)


def _mat(name, colour, rough=0.7, metal=0.0, image=None, alpha_from_image=False):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*colour, 1)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    if image:
        ti = m.node_tree.nodes.new('ShaderNodeTexImage')
        ti.image = bpy.data.images.load(image, check_existing=True)
        m.node_tree.links.new(ti.outputs['Color'], b.inputs['Base Color'])
        if alpha_from_image:
            m.node_tree.links.new(ti.outputs['Alpha'], b.inputs['Alpha'])
            m.blend_method = 'HASHED'
    return m


# ----------------------------------------------------------------------------- helpers
def _rest_world(mesh):
    """Rest-pose world positions of the mesh vertices (rig is still in rest pose at build time)."""
    mw = mesh.matrix_world
    return [mw @ v.co for v in mesh.data.vertices]


def _smooth(e0, e1, x):
    t = min(1.0, max(0.0, (x - e0) / (e1 - e0)))
    return t * t * (3 - 2 * t)


def _bone_parent(obj, rig, bone):
    """Parent obj to a bone, keeping its current world transform."""
    mw = obj.matrix_world.copy()
    obj.parent = rig
    obj.parent_type = 'BONE'
    obj.parent_bone = bone
    bpy.context.view_layer.update()
    obj.matrix_world = mw


# ----------------------------------------------------------------------------- build
# Outfits. Film 3 shows time passing with a different outfit per period; the face, beard and chair never change.
# shirt: tint for the avatar's red tee (None keeps the red); cap colours (bill None = surgical cap, no bill);
# logo None = no logo; print/chain: the GODSPEED sweatshirt print and the gold chain; glasses: dark sunglasses.
LOOKS = {
    'godspeed': dict(shirt=(0.085, 0.085, 0.09), crown=(0.03, 0.03, 0.035), bill=(0.03, 0.03, 0.035),
                     logo=(0.9, 0.28, 0.02), print=True, chain=True),
    'stream':   dict(shirt=None, crown=(0.42, 0.42, 0.40), bill=(0.07, 0.07, 0.075), logo=(0.15, 0.15, 0.16)),
    'origin':   dict(shirt=(0.30, 0.33, 0.17), crown=(0.52, 0.42, 0.28), bill=(0.52, 0.42, 0.28), logo=(0.18, 0.12, 0.07)),
    'nook':     dict(shirt=(0.42, 0.42, 0.45), crown=(0.04, 0.06, 0.15), bill=(0.04, 0.06, 0.15), logo=(0.85, 0.85, 0.85)),
    'agent':    dict(shirt=(0.03, 0.03, 0.035), crown=(0.02, 0.02, 0.025), bill=(0.02, 0.02, 0.025), logo=(0.05, 0.05, 0.06),
                     glasses=True),
    'gown':     dict(shirt=(0.95, 1.15, 1.35), crown=(0.22, 0.42, 0.68), bill=None, logo=None),
    'den':      dict(shirt=(0.15, 0.018, 0.03), crown=(0.03, 0.03, 0.035), bill=(0.03, 0.03, 0.035), logo=(0.9, 0.28, 0.02)),
    'factory':  dict(shirt=(0.022, 0.035, 0.10), crown=(0.78, 0.78, 0.76), bill=(0.78, 0.78, 0.76), logo=(0.08, 0.18, 0.55)),
    'lounge':   dict(shirt=(0.08, 0.22, 0.13), crown=(0.30, 0.30, 0.31), bill=(0.30, 0.30, 0.31), logo=(0.9, 0.6, 0.1)),
    'heist':    dict(shirt=(0.62, 0.45, 0.08), crown=(0.03, 0.03, 0.035), bill=(0.03, 0.03, 0.035), logo=(0.85, 0.85, 0.85)),
}


def build(look='godspeed', name='zach'):
    L = LOOKS[look]
    tint = {'head': _head_tint}
    tint['body'] = _shirt_tint(L['shirt'])
    rig, meshes = people.load(AV, name=name, tint=tint)
    mesh = meshes[0]
    _drop_hair_cards(mesh)
    _fuller_face(mesh)
    _beard_weights(mesh)          # trimmed outline + painted roots under the hair
    _beard_hair(mesh)             # the beard itself: real strands
    cap = _cap(rig, look, mesh)
    parts = [cap]
    if L.get('print'):
        parts.append(_chest_print(mesh))
    if L.get('chain'):
        parts.append(_chain(rig, mesh))
    if L.get('glasses'):
        parts.append(_sunglasses(rig))
    rig['zach_look'] = look
    return {'rig': rig, 'mesh': mesh, 'parts': parts, 'look': look}


def _sunglasses(rig):
    """Dark sunglasses: two lenses and a bridge built at the rest-pose eyes (as the cap is, eyes at z 1.686),
    one object bone-parented to the head."""
    glass = _mat('zach_shades', (0.01, 0.01, 0.012), 0.08, metal=0.3)
    bm = bmesh.new()
    for sx in (-1, 1):
        g = bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=12, radius=1.0)
        for v in g['verts']:
            v.co = Vector((sx * 0.034 + v.co.x * 0.029, -0.119 + v.co.y * 0.007, 1.690 + v.co.z * 0.021))
    g = bmesh.ops.create_cube(bm, size=1.0)
    for v in g['verts']:
        v.co = Vector((v.co.x * 0.022, -0.124 + v.co.y * 0.004, 1.703 + v.co.z * 0.005))
    for sx in (-1, 1):                                            # temple arms back to the ears
        g = bmesh.ops.create_cube(bm, size=1.0)
        for v in g['verts']:
            v.co = Vector((sx * 0.06 + v.co.x * 0.004, -0.06 + v.co.y * 0.11, 1.697 + v.co.z * 0.005))
    me = bpy.data.meshes.new('zach_shades')
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new('zach_shades', me)
    bpy.context.scene.collection.objects.link(o)
    o.data.materials.append(glass)
    for p in me.polygons:
        p.use_smooth = True
    bpy.context.view_layer.update()
    _bone_parent(o, rig, 'Bip01 Head')
    return o


def _drop_hair_cards(mesh):
    """The avatar's long hair cards would poke through the cap: Zach's hair is short under it."""
    bm = bmesh.new()
    bm.from_mesh(mesh.data)
    idx = next(i for i, s in enumerate(mesh.material_slots) if s.material and s.material.name.split('.')[0].endswith('opacity'))
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.material_index == idx], context='FACES')
    bm.to_mesh(mesh.data)
    bm.free()


def _fuller_face(mesh):
    """Zach's face is rounder: push cheeks and jaw outward a few millimetres (shape key, always on)."""
    if not mesh.data.shape_keys:
        mesh.shape_key_add(name='Basis')
    sk = mesh.shape_key_add(name='zach_round')
    inv = mesh.matrix_world.inverted().to_3x3()
    head = Vector((0, -0.03, 1.64))
    for i, p in enumerate(_rest_world(mesh)):
        if not (1.53 < p.z < 1.70) or p.y > 0.03:
            continue
        w = _smooth(1.70, 1.655, p.z) * _smooth(1.53, 1.58, p.z) * _smooth(0.02, 0.045, abs(p.x))
        if w <= 0:
            continue
        d = Vector((p.x, (p.y - head.y) * 0.35, 0)).normalized() * 0.013 * w
        sk.data[i].co = sk.data[i].co + inv @ d
    sk.value = 1.0


def _lerp_table(tab, x):
    """Piecewise-linear lookup in [(x, y), ...] (sorted by x, clamped at the ends)."""
    if x <= tab[0][0]:
        return tab[0][1]
    for (x0, y0), (x1, y1) in zip(tab, tab[1:]):
        if x <= x1:
            return y0 + (y1 - y0) * (x - x0) / (x1 - x0)
    return tab[-1][1]


# Groomed short beard, as on his livestream (17 Dec) and the 30 Nov photo. Measured on this avatar (rest pose):
# mouth corners (+-0.028, 1.611), lips 1.600-1.624, nose base ~1.636, cheekbones 1.656, chin underside ~1.55,
# jaw edge rising to ~1.62 under the ear (x 0.08).
_CHEEK_LINE = [(0.0, 1.6315), (0.013, 1.631), (0.024, 1.629), (0.036, 1.6255), (0.046, 1.6265),
               (0.058, 1.634), (0.068, 1.648), (0.075, 1.672), (0.081, 1.712)]   # nose base -> moustache -> cheek -> sideburn
_NECK_LINE = [(0.0, 1.546), (0.03, 1.553), (0.05, 1.566), (0.065, 1.582), (0.08, 1.612)]
_EDGE = 0.0015          # m: crisp, trimmed edges
# The jaw edge (mandible underside) seen from the side, measured on this avatar: depth y -> height z. Behind and
# below it, under the ears, is neck: the beard stops at it (2-3 mm under the edge, like a trimmed neckline).
_JAW_LINE = [(-0.12, 1.548), (-0.10, 1.556), (-0.08, 1.565), (-0.06, 1.577), (-0.045, 1.588), (-0.03, 1.603),
             (-0.02, 1.618), (-0.01, 1.636), (0.0, 1.655)]


def _jaw_z(y):
    import numpy as np
    return np.interp(y, *zip(*_JAW_LINE)) - 0.0025


MASK_RES = 2048
MASK_NAME = 'zach_beard_mask'


def _beard_w(P, grow=0.0):
    """Beard weight (0..1) for rest-pose world points P (N x 3 numpy). Clean cheek line from the sideburn to the
    mouth corner, full moustache joined at the corners, chin and soul patch, a sharp neckline just under the jaw
    and nothing on the neck. `grow` (m) widens the area (used to pick the faces that carry shells)."""
    import numpy as np
    x, y, z = P[:, 0], P[:, 1], P[:, 2]
    ax = np.abs(x)
    e = _EDGE
    def sm(e0, e1, v):
        t = np.clip((v - e0) / (e1 - e0), 0.0, 1.0)
        return t * t * (3 - 2 * t)
    top = np.interp(ax, *zip(*_CHEEK_LINE)) + grow
    side_up = sm(0.064, 0.072, ax) * sm(-0.080, -0.064, y)              # sideburns rise to the hairline, smoothly
    top = top + (np.maximum(top, 1.716 + grow) - top) * side_up
    neck = np.interp(ax, *zip(*_NECK_LINE)) - grow
    side_w = sm(0.02, 0.05, ax)
    neck = _jaw_z(y) - 0.006 * (1 - side_w) - grow                        # one neckline: under the chin, up the jaw
    below_neck = sm(neck - e, neck + e, z)
    w = sm(top + e, top - e, z) * below_neck
    lip_h = np.where(z > 1.6115, 0.0045, 0.0115) - grow                     # moustache hangs over the upper lip
    lip_r = (ax / (0.0275 - grow)) ** 2 + ((z - 1.6115) / lip_h) ** 2       # lips: a half-ellipse pair
    w = np.where((y < -0.108) & (lip_r < 1.25), w * sm(0.85, 1.15, lip_r), w)
    # Ears: never. Measured on this avatar, the ear's front edge (tragus) is at y ~ -0.035 from z 1.62 to 1.70, and
    # the ear lobe hangs to z ~1.62, so the sideburn ends ~4 mm in front of it and the jaw beard passes under the lobe.
    ear_front = np.interp(z, [1.585, 1.605, 1.625, 1.645, 1.66], [-0.004, -0.012, -0.026, -0.037, -0.040])   # smooth back edge
    w = np.where(ax > 0.062, w * sm(ear_front + 0.003 + grow, ear_front - 0.002 + grow, y), w)
    w = np.where(ax > 0.084 + grow, 0.0, w)
    w = np.where((ax < 0.024) & (y < -0.1335 - grow) & (z > 1.627), 0.0, w)   # nose underside / nostrils
    w = np.where((y > -0.02 - grow) & (ax < 0.06), 0.0, w)               # under the chin toward the throat
    w = np.where((z < 1.52) | (z > 1.74) | (y > 0.008 + grow), 0.0, w)
    return w


def _beard_weights(mesh):
    """Vertex group 'beard' (generous: picks and lifts the shell faces) and the per-pixel beard mask image in the
    head's UV layout. Per-vertex colour was too coarse: this mesh's triangles are ~1 cm around the jaw, so the
    lines zigzagged and the beard bled down the neck. The mask is rasterised per texel from rest positions."""
    import numpy as np
    me = mesh.data
    mw = mesh.matrix_world
    P = np.array([tuple(mw @ v.co) for v in me.vertices])
    g = mesh.vertex_groups.new(name='beard')
    wv = _beard_w(P, grow=0.012)
    for i in np.nonzero(wv > 0.02)[0]:
        g.add([int(i)], float(wv[i]), 'REPLACE')
    # rasterise the mask
    head = next(i for i, s in enumerate(mesh.material_slots) if s.material and s.material.name.split('.')[0].endswith('head'))
    me.calc_loop_triangles()
    uvl = me.uv_layers.active.data
    R = MASK_RES
    mask = np.zeros((R, R), dtype=np.float32)
    for t in me.loop_triangles:
        if t.material_index != head:
            continue
        vi = list(t.vertices)
        if wv[vi].max() <= 0.0:
            continue
        uv = np.array([tuple(uvl[l].uv) for l in t.loops]) * R
        x0, y0 = np.floor(uv.min(0)).astype(int)
        x1, y1 = np.ceil(uv.max(0)).astype(int)
        x0, y0, x1, y1 = max(x0, 0), max(y0, 0), min(x1, R - 1), min(y1, R - 1)
        if x1 < x0 or y1 < y0:
            continue
        gx, gy = np.meshgrid(np.arange(x0, x1 + 1) + 0.5, np.arange(y0, y1 + 1) + 0.5)
        a, b_, c = uv
        den = (b_[1] - c[1]) * (a[0] - c[0]) + (c[0] - b_[0]) * (a[1] - c[1])
        if abs(den) < 1e-12:
            continue
        l1 = ((b_[1] - c[1]) * (gx - c[0]) + (c[0] - b_[0]) * (gy - c[1])) / den
        l2 = ((c[1] - a[1]) * (gx - c[0]) + (a[0] - c[0]) * (gy - c[1])) / den
        l3 = 1 - l1 - l2
        ins = (l1 >= -0.003) & (l2 >= -0.003) & (l3 >= -0.003)   # wider bleeds into neighbouring UV islands
        if not ins.any():
            continue
        pts = l1[ins, None] * P[vi[0]] + l2[ins, None] * P[vi[1]] + l3[ins, None] * P[vi[2]]
        ys, xs = (gy[ins] - 0.5).astype(int), (gx[ins] - 0.5).astype(int)
        mask[ys, xs] = np.maximum(mask[ys, xs], _beard_w(pts))
    img = bpy.data.images.get(MASK_NAME) or bpy.data.images.new(MASK_NAME, R, R, float_buffer=False)
    if tuple(img.size) != (R, R):
        img.scale(R, R)
    img.colorspace_settings.name = 'Non-Color'
    rgba = np.repeat(mask.reshape(-1, 1), 4, axis=1)
    rgba[:, 3] = 1.0
    img.pixels.foreach_set(rgba.ravel())
    img.update()
    img.pack()
    return g


def _mask_node(nt):
    """Image node reading the beard mask (UV), for the head and the shells. Created before the mask is filled."""
    img = bpy.data.images.get(MASK_NAME) or bpy.data.images.new(MASK_NAME, MASK_RES, MASK_RES, float_buffer=False)
    img.colorspace_settings.name = 'Non-Color'
    n = nt.nodes.new('ShaderNodeTexImage')
    n.image = img
    n.interpolation = 'Linear'
    return n


def _beard_hair(mesh, density=3.2e6, seed=22):
    """The beard as real hair: ~50k short strands rooted inside the trimmed outline (_beard_w), laid down the face
    the way a groomed beard grows (moustache out and down, cheeks down toward the jaw, chin down with a little
    volume, short at the cheek line, sideburns and neckline). Built in the rest pose as an edge mesh skinned with the
    face's own bone weights (so it follows the jaw, smile and head), then turned into render curves by a geometry
    node modifier and shaded with the Principled Hair BSDF. Particle hair renders as rays on this scaled FBX rig,
    and shells looked like felt."""
    import numpy as np
    rng = np.random.default_rng(seed)
    me = mesh.data
    mw = np.array(mesh.matrix_world)
    R3 = mw[:3, :3]
    def to_world(L):
        return L @ R3.T + mw[:3, 3]
    basis = np.array([tuple(v.co) for v in me.vertices])
    kb = me.shape_keys.key_blocks.get('zach_round') if me.shape_keys else None
    shaped = np.array([tuple(d.co) for d in kb.data]) if kb else basis
    nrm = np.array([tuple(v.normal) for v in me.vertices]) @ R3.T
    nrm /= np.linalg.norm(nrm, axis=1, keepdims=True)
    Wb, Ws = to_world(basis), to_world(shaped)
    head = next(i for i, sl in enumerate(mesh.material_slots) if sl.material and sl.material.name.split('.')[0].endswith('head'))
    me.calc_loop_triangles()
    tris = np.array([tuple(t.vertices) for t in me.loop_triangles if t.material_index == head])
    near = _beard_w(Wb, grow=0.006) > 0
    tris = tris[near[tris].any(1)]
    a, b, c = Ws[tris[:, 0]], Ws[tris[:, 1]], Ws[tris[:, 2]]
    area = 0.5 * np.linalg.norm(np.cross(b - a, c - a), axis=1)
    n_per = rng.poisson(area * density)
    ti = np.repeat(np.arange(len(tris)), n_per)
    r1, r2 = rng.random(len(ti)), rng.random(len(ti))
    s1 = np.sqrt(r1)
    bary = np.stack([1 - s1, s1 * (1 - r2), s1 * r2], 1)
    T = tris[ti]
    def interp(A):
        return (A[T] * bary[:, :, None]).sum(1)
    pb, root, n = interp(Wb), interp(Ws), interp(nrm)
    n /= np.linalg.norm(n, axis=1, keepdims=True)
    w = _beard_w(pb)
    keep = rng.random(len(w)) < w
    pb, root, n, T, bary = pb[keep], root[keep], n[keep], T[keep], bary[keep]
    N = len(root)
    x, y, z = pb[:, 0], pb[:, 1], pb[:, 2]
    ax = np.abs(x)
    sgn = np.sign(x + 1e-9)
    def sm(e0, e1, v):
        t = np.clip((v - e0) / (e1 - e0), 0.0, 1.0)
        return t * t * (3 - 2 * t)
    top = np.interp(ax, *zip(*_CHEEK_LINE))
    neck = np.interp(ax, *zip(*_NECK_LINE))
    side_w = sm(0.02, 0.05, ax)
    neck = _jaw_z(y) - 0.006 * (1 - side_w)
    near_jaw = sm(neck + 0.012, neck + 0.002, z) * sm(0.036, 0.05, ax)  # last ~1 cm above the jaw edge, on the sides
    mous = (z > 1.612) & (ax < 0.042) & (y < -0.10)
    chin = (ax < 0.045) & (z < 1.600)
    side = ax > 0.062
    # grow direction: comb vector projected on the skin, lifted off it a little
    fwd = np.interp(ax, [0.03, 0.078], [-0.22, 0.30])                   # chin combs forward, cheeks back to the jaw
    fwd = fwd + near_jaw * 0.9                                           # along the jaw, not hanging onto the neck
    g = np.stack([np.zeros(N), fwd, -np.ones(N) * (1 - 0.5 * near_jaw)], 1)
    g[mous] = np.stack([sgn[mous] * 0.75, np.full(mous.sum(), -0.15), np.full(mous.sum(), -1.0)], 1)
    tg = g - n * (g * n).sum(1, keepdims=True)
    tn = np.linalg.norm(tg, axis=1, keepdims=True)
    tg = np.where(tn > 1e-3, tg / np.maximum(tn, 1e-9), n)
    lift_deg = np.interp(ax, [0.02, 0.045, 0.075], [34, 24, 15])
    lift = np.radians(np.where(mous, 26, lift_deg)) + rng.normal(0, 0.12, N)
    d = tg * np.cos(lift)[:, None] + n * np.sin(lift)[:, None]
    jit = rng.normal(0, 0.18, (N, 3))
    d = d + jit - n * (jit * n).sum(1, keepdims=True) * 0.5
    d /= np.linalg.norm(d, axis=1, keepdims=True)
    # length (m): fuller on the chin, trimmed at the edges
    L = np.where(mous, 0.0068, np.interp(ax, [0.02, 0.045, 0.065, 0.08], [0.0115, 0.0085, 0.0065, 0.0042]))
    L = L * (0.45 + 0.55 * sm(top + 0.0005, top - 0.008, z))              # short at the cheek line
    L = L * (0.45 + 0.55 * sm(neck, neck + 0.010, z))                     # crisp neckline
    L = L * rng.uniform(0.7, 1.25, N)
    # 4 points: root just under the skin, curving back toward it like real hair
    def unit(v):
        return v / np.linalg.norm(v, axis=1, keepdims=True)
    d2 = unit(d - n * 0.28 + rng.normal(0, 0.08, (N, 3)))
    d3 = unit(d2 - n * 0.30 + rng.normal(0, 0.10, (N, 3)))
    p0 = root - n * 0.0002
    p1 = p0 + d * (L * 0.38)[:, None]
    p2 = p1 + d2 * (L * 0.34)[:, None]
    p3 = p2 + d3 * (L * 0.28)[:, None]
    P = np.stack([p0, p1, p2, p3], 1).reshape(-1, 3)
    inv = np.linalg.inv(mw)
    Pl = P @ inv[:3, :3].T + inv[:3, 3]
    hm = bpy.data.meshes.new('zach_beard_hair')
    edges = np.stack([np.arange(N) * 4 + k for k in range(3)], 1)
    edges = np.concatenate([np.stack([edges[:, k], edges[:, k] + 1], 1) for k in range(3)])
    hm.vertices.add(len(Pl))
    hm.vertices.foreach_set('co', Pl.astype(np.float32).ravel())
    hm.edges.add(len(edges))
    hm.edges.foreach_set('vertices', edges.astype(np.int32).ravel())
    hm.update()
    ho = bpy.data.objects.new('zach_beard_hair', hm)
    for col in mesh.users_collection:
        col.objects.link(ho)
    ho.parent = mesh.parent
    ho.parent_type = mesh.parent_type
    ho.matrix_parent_inverse = mesh.matrix_parent_inverse.copy()
    ho.matrix_basis = mesh.matrix_basis.copy()
    # skin weights: barycentric blend of the root triangle's bone weights, same for every point of a strand
    vg_name = {gr.index: gr.name for gr in mesh.vertex_groups}
    vw = [{ge.group: ge.weight for ge in v.groups if ge.group in vg_name and vg_name[ge.group].startswith('Bip01')}
          for v in me.vertices]
    groups = {}
    for si in range(N):
        acc = {}
        for k in range(3):
            for gi, gw in vw[T[si, k]].items():
                acc[gi] = acc.get(gi, 0.0) + gw * bary[si, k]
        tot = sum(acc.values()) or 1.0
        idx = [si * 4 + k for k in range(4)]
        for gi, gw in acc.items():
            if gw / tot > 0.002:
                vgo = groups.get(gi) or groups.setdefault(gi, ho.vertex_groups.new(name=vg_name[gi]))
                vgo.add(idx, gw / tot, 'REPLACE')
    arm = next(m for m in mesh.modifiers if m.type == 'ARMATURE')
    am = ho.modifiers.new('rig', 'ARMATURE')
    am.object = arm.object
    am.use_vertex_groups = True
    # Render object: a hair Curves object whose geometry nodes read the skinned strand mesh. (Curves made by nodes
    # on a mesh object come out as legacy Curve data, which Cycles does not draw; an edge-only mesh renders nothing.)
    cd = bpy.data.hair_curves.new('zach_beard_curves')
    co = bpy.data.objects.new('zach_beard_curves', cd)
    for col in mesh.users_collection:
        col.objects.link(co)
    gn = co.modifiers.new('strands', 'NODES')
    gn.node_group = _hair_nodes()
    sock = next(it for it in gn.node_group.interface.items_tree
                if getattr(it, 'in_out', '') == 'INPUT' and it.socket_type == 'NodeSocketObject')
    gn[sock.identifier] = ho
    co['cine_solid'] = False
    ho['cine_solid'] = False
    print(f'beard: {N} strands')
    return co


def _hair_nodes():
    """Edge chains -> hair curves, tapered, with the beard hair material."""
    ng = bpy.data.node_groups.get('zach_hair_strands')
    if ng:
        return ng
    ng = bpy.data.node_groups.new('zach_hair_strands', 'GeometryNodeTree')
    ng.interface.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry')
    ng.interface.new_socket('Strands', in_out='INPUT', socket_type='NodeSocketObject')
    ng.interface.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry')
    N = ng.nodes
    gi, go = N.new('NodeGroupInput'), N.new('NodeGroupOutput')
    oi = N.new('GeometryNodeObjectInfo')
    oi.transform_space = 'RELATIVE'
    m2c = N.new('GeometryNodeMeshToCurve')
    rad = N.new('GeometryNodeSetCurveRadius')
    par = N.new('GeometryNodeSplineParameter')
    mr = N.new('ShaderNodeMapRange')
    # radius in world metres (the curves object sits at identity): ~0.15 mm hair at the root
    mr.inputs['To Min'].default_value = 0.000075
    mr.inputs['To Max'].default_value = 0.00002
    sm = N.new('GeometryNodeSetMaterial')
    sm.inputs['Material'].default_value = _beard_hair_material()
    L = ng.links
    L.new(gi.outputs[1], oi.inputs['Object'])
    L.new(oi.outputs['Geometry'], m2c.inputs['Mesh'])
    L.new(m2c.outputs['Curve'], rad.inputs['Curve'])
    L.new(par.outputs['Factor'], mr.inputs['Value'])
    L.new(mr.outputs['Result'], rad.inputs['Radius'])
    L.new(rad.outputs['Curve'], sm.inputs['Geometry'])
    L.new(sm.outputs['Geometry'], go.inputs[0])
    return ng


def _beard_hair_material():
    m = bpy.data.materials.get('zach_beard_hair') or bpy.data.materials.new('zach_beard_hair')
    m.use_nodes = True
    nt = m.node_tree
    for nd in list(nt.nodes):
        nt.nodes.remove(nd)
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    h = nt.nodes.new('ShaderNodeBsdfHairPrincipled')
    h.parametrization = 'MELANIN'
    h.inputs['Melanin'].default_value = 0.975          # very dark brown, as in his photos
    h.inputs['Melanin Redness'].default_value = 0.32
    h.inputs['Roughness'].default_value = 0.38
    h.inputs['Radial Roughness'].default_value = 0.45
    h.inputs['Coat'].default_value = 0.05
    h.inputs['Random Color'].default_value = 0.12
    h.inputs['Random Roughness'].default_value = 0.2
    nt.links.new(h.outputs[0], out.inputs['Surface'])
    return m


def _cap(rig, look, mesh):
    """Baseball cap: a tight ellipsoid pushed out onto the avatar's skull (shrinkwrap OUTSIDE), bone-parented to the head."""
    L = LOOKS[look]
    crown_col, bill_col, logo_col = L['crown'], L['bill'], L['logo']
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=72, v_segments=72, radius=1.0)   # fine rings: the rim is cut from them
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < -0.12 - 0.11 * v.co.y], context='VERTS')   # rim: brow in front, low at the back
    for v in bm.verts:
        v.co = Vector((v.co.x * 0.092, v.co.y * (0.1 if v.co.y < 0 else 0.105), v.co.z * 0.105))  # a bit inside the skull
    crown = bpy.data.meshes.new('zach_cap_crown')
    bm.to_mesh(crown)
    bm.free()
    co = bpy.data.objects.new('zach_cap', crown)
    bpy.context.scene.collection.objects.link(co)
    co.location = (0, -0.014, 1.716)   # front rim just above the brows (~1.724); eyes are at 1.686
    co.rotation_euler = (0, 0, 0)
    sw = co.modifiers.new('fit', 'SHRINKWRAP')
    sw.target = mesh
    sw.wrap_method = 'NEAREST_SURFACEPOINT'
    sw.wrap_mode = 'OUTSIDE'
    sw.offset = 0.004
    sm = co.modifiers.new('relax', 'SMOOTH')
    sm.factor = 0.6
    sm.iterations = 8
    sol = co.modifiers.new('thick', 'SOLIDIFY')
    sol.thickness = 0.003
    sol.offset = 1.0
    for p in crown.polygons:
        p.use_smooth = True
    co.data.materials.append(_mat('zach_cap_cloth', crown_col, 0.85))
    if bill_col is not None:
        # bill: a curved half-disc in front of the crown
        bm = bmesh.new()
        rows, cols = 6, 24
        vs = []
        for r in range(rows + 1):
            row = []
            for c in range(cols + 1):
                a = math.radians(12) + math.radians(156) * c / cols      # front arc of the crown rim
                t = r / rows
                sa = math.sin(a)
                x = math.cos(a) * (0.097 - 0.02 * t)                    # bill tapers toward the tip
                y = -0.104 * sa - 0.075 * t * sa ** 0.8
                z = -0.028 * (abs(math.cos(a)) ** 1.6) * (0.4 + t) - 0.016 * t   # sides bend down; ~12 deg pitch
                row.append(bm.verts.new((x, y, z)))
            vs.append(row)
        for r in range(rows):
            for c in range(cols):
                bm.faces.new((vs[r][c], vs[r][c + 1], vs[r + 1][c + 1], vs[r + 1][c]))
        bill = bpy.data.meshes.new('zach_cap_bill')
        bm.to_mesh(bill)
        bm.free()
        bo = bpy.data.objects.new('zach_cap_bill', bill)
        bpy.context.scene.collection.objects.link(bo)
        bo.parent = co
        bo.location = (0, 0, 0.0075)        # on the rim (pitch is in the verts: rotating here would pivot on the crown centre)
        bo.rotation_euler = (0, 0, 0)
        s = bo.modifiers.new('thick', 'SOLIDIFY')
        s.thickness = 0.005
        bo.data.materials.append(_mat('zach_cap_bill', bill_col, 0.8))
    if logo_col is not None:
        # front logo patch
        lm = bpy.data.meshes.new('zach_cap_logo')
        bm = bmesh.new()
        bmesh.ops.create_circle(bm, cap_ends=True, segments=16, radius=0.0085)
        bm.to_mesh(lm)
        bm.free()
        lo = bpy.data.objects.new('zach_cap_logo', lm)
        bpy.context.scene.collection.objects.link(lo)
        lo.parent = co
        lo.location = (0, -0.1035, 0.048)
        lo.rotation_euler = (math.radians(64), 0, 0)
        lo.data.materials.append(_mat('zach_cap_logo', logo_col, 0.6))
        lw = lo.modifiers.new('oncap', 'SHRINKWRAP')      # the crown is pushed out by its own shrinkwrap: follow it
        lw.target = co
        lw.wrap_method = 'NEAREST_SURFACEPOINT'
        lw.wrap_mode = 'OUTSIDE_SURFACE'
        lw.offset = 0.0012
    bpy.context.view_layer.update()
    _bone_parent(co, rig, 'Bip01 Head')
    return co


def _chest_print(mesh):
    """GODSPEED print: a copy of the chest faces 2.5 mm proud of the shirt, skinned like the body."""
    pr = mesh.copy()
    pr.data = mesh.data.copy()
    pr.name = 'zach_print'
    for c in mesh.users_collection:
        c.objects.link(pr)
    for m in list(pr.modifiers):
        if m.type != 'ARMATURE':
            pr.modifiers.remove(m)
    pr.particle_systems  # (removed with the modifier)
    mw = pr.matrix_world
    bm = bmesh.new()
    bm.from_mesh(pr.data)
    body = next(i for i, s in enumerate(pr.material_slots) if s.material and s.material.name.split('.')[0].endswith('body'))
    keep = []
    for f in bm.faces:
        c = mw @ f.calc_center_median()
        n = (mw.to_3x3() @ f.normal).normalized()
        if f.material_index == body and abs(c.x) < 0.26 and 1.00 < c.z < 1.50 and c.y < -0.02 and n.y < -0.05:
            keep.append(f)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f not in set(keep)], context='FACES')
    uv = bm.loops.layers.uv.active or bm.loops.layers.uv.new()
    for f in bm.faces:
        for l in f.loops:
            p = mw @ l.vert.co
            l[uv].uv = ((p.x + 0.245) / 0.49, (p.z - 1.005) / 0.47)   # print covers the chest, as on his
    bm.to_mesh(pr.data)
    bm.free()
    if pr.data.shape_keys:
        pr.shape_key_clear()
    pr.data.materials.clear()
    pr.data.materials.append(_mat('zach_godspeed', (1, 1, 1), 0.85, image=os.path.join(TEX, 'godspeed.png'),
                                  alpha_from_image=True))
    d = pr.modifiers.new('proud', 'DISPLACE')
    d.direction = 'NORMAL'
    d.mid_level = 0.0
    d.strength = 0.25            # cm: mesh space of the avatar
    return pr


def _chain(rig, mesh):
    """Thin gold chain lying on the sweatshirt: an edge loop shrink-wrapped to the body, skinned."""
    pts = []
    n = 48
    for i in range(n):
        a = 2 * math.pi * i / n
        sag = max(0.0, -math.cos(a)) ** 2.2            # front (a = pi) hangs lowest
        x = math.sin(a) * (0.068 + 0.012 * sag)
        y = math.cos(a) * 0.062 - 0.012
        z = 1.468 - 0.085 * sag
        pts.append((x, y, z))
    me = bpy.data.meshes.new('zach_chain')
    me.from_pydata(pts, [(i, (i + 1) % n) for i in range(n)], [])
    ch = bpy.data.objects.new('zach_chain', me)
    bpy.context.scene.collection.objects.link(ch)
    sw = ch.modifiers.new('onshirt', 'SHRINKWRAP')
    sw.target = mesh
    sw.wrap_method = 'NEAREST_SURFACEPOINT'
    sw.offset = 0.004
    sk = ch.modifiers.new('wire', 'SKIN')
    for v in me.skin_vertices[0].data:
        v.radius = (0.0011, 0.0011)
    ch.data.materials.append(_mat('zach_gold', (1.0, 0.72, 0.32), 0.25, metal=1.0))
    _bone_parent(ch, rig, 'Bip01 Spine2')
    return ch


# ----------------------------------------------------------------------------- posing
LIMB = {'Bip01 L Thigh': 'Bip01 L Calf', 'Bip01 R Thigh': 'Bip01 R Calf',
        'Bip01 L Calf': 'Bip01 L Foot', 'Bip01 R Calf': 'Bip01 R Foot',
        'Bip01 L Foot': 'Bip01 L Toe0', 'Bip01 R Foot': 'Bip01 R Toe0',
        'Bip01 L UpperArm': 'Bip01 L Forearm', 'Bip01 R UpperArm': 'Bip01 R Forearm',
        'Bip01 L Forearm': 'Bip01 L Hand', 'Bip01 R Forearm': 'Bip01 R Hand',
        'Bip01 L Hand': 'Bip01 L Finger2', 'Bip01 R Hand': 'Bip01 R Finger2',
        'Bip01 Spine': 'Bip01 Spine2', 'Bip01 Neck': 'Bip01 Head'}


def _world_head(rig, bone):
    return rig.matrix_world @ rig.pose.bones[bone].head


def aim(rig, bone, direction, twist=0.0):
    """Rotate `bone` (about its head) so its limb (head -> child's head) points along `direction` (world)."""
    bpy.context.view_layer.update()
    h = _world_head(rig, bone)
    cur = (_world_head(rig, LIMB[bone]) - h).normalized()
    q = cur.rotation_difference(Vector(direction).normalized())
    if twist:
        q = Quaternion(Vector(direction).normalized(), math.radians(twist)) @ q
    rotate_world(rig, bone, q, h)


def rotate_world(rig, bone, q, pivot=None):
    bpy.context.view_layer.update()
    pb = rig.pose.bones[bone]
    pivot = pivot if pivot is not None else _world_head(rig, bone)
    R = Matrix.Translation(pivot) @ q.to_matrix().to_4x4() @ Matrix.Translation(-pivot)
    pb.matrix = rig.matrix_world.inverted() @ (R @ (rig.matrix_world @ pb.matrix))
    bpy.context.view_layer.update()


def curl_fingers(rig, side, amount_deg):
    """Relaxed curl: each finger joint bends about the hand's side axis."""
    bpy.context.view_layer.update()
    hand = rig.pose.bones[f'Bip01 {side} Hand']
    for i in range(1, 5):
        for suf in ('', '1', '2'):
            bn = f'Bip01 {side} Finger{i}{suf}'
            pb = rig.pose.bones[bn]
            fwd = (_world_head(rig, LIMB.get(bn, bn)) - _world_head(rig, bn)) if bn in LIMB else None
            axis = (rig.matrix_world.to_3x3() @ (hand.matrix.to_3x3() @ Vector((0, 0, 1)))).normalized()
            rotate_world(rig, bn, Quaternion(axis, math.radians(amount_deg * (0.6 if suf == '' else 1.0))))


def pose_seated(z, hands='lap'):
    """Seated upright in the power chair, as in his photos. Hip joints end at SEAT_Z + 0.09."""
    rig = z['rig']
    for pb in rig.pose.bones:
        pb.matrix_basis = Matrix()
    bpy.context.view_layer.update()
    # spine first: the thighs are children of Bip01 Spine in this rig
    rotate_world(rig, 'Bip01 Spine', Quaternion((1, 0, 0), math.radians(5)))   # + = lean forward
    rotate_world(rig, 'Bip01 Neck', Quaternion((1, 0, 0), math.radians(-3)))   # head back toward the headrest, chin up as in his photos
    for s, sx in (('L', 1), ('R', -1)):
        aim(rig, f'Bip01 {s} Thigh', (0.07 * sx, -1, -0.02))
        aim(rig, f'Bip01 {s} Calf', (0.02 * sx, -0.22, -1))
        aim(rig, f'Bip01 {s} Foot', (0.05 * sx, -1, -0.12))
    if hands == 'lap':
        aim(rig, 'Bip01 L UpperArm', (0.12, -0.12, -1))
        aim(rig, 'Bip01 L Forearm', (-0.42, -0.70, -0.58))
        aim(rig, 'Bip01 L Hand', (-0.35, -0.70, -0.62))
        aim(rig, 'Bip01 R UpperArm', (-0.12, -0.12, -1))
        aim(rig, 'Bip01 R Forearm', (0.40, -0.72, -0.56))
        aim(rig, 'Bip01 R Hand', (0.32, -0.72, -0.62))
    else:   # right hand on the joystick at the front of the right armrest
        aim(rig, 'Bip01 L UpperArm', (0.17, -0.22, -0.96))
        aim(rig, 'Bip01 L Forearm', (-0.55, -0.82, -0.12))
        aim(rig, 'Bip01 L Hand', (-0.45, -0.85, -0.25))
        aim(rig, 'Bip01 R UpperArm', (-0.12, -0.15, -0.98))
        aim(rig, 'Bip01 R Forearm', (-0.04, -1, -0.04))
        aim(rig, 'Bip01 R Hand', (0.0, -0.9, -0.42))
    curl_fingers(rig, 'L', 22)
    curl_fingers(rig, 'R', 22)
    bpy.context.view_layer.update()
    hip = _world_head(rig, 'Bip01 L Thigh')
    rig.location.z += (SEAT_Z + 0.09) - hip.z
    bpy.context.view_layer.update()


def smile(z, amount=1.0):
    """Zach's big smile (facial bones): mouth corners out and up, cheeks lifted, jaw a touch open."""
    rig = z['rig']
    up = Vector((0, 0, 1))
    for s, sx in (('L', 1), ('R', -1)):
        pb = rig.pose.bones[f'Bip01 {s}MouthCorner']
        pb.location = pb.location  # keep
    bpy.context.view_layer.update()
    for s, sx in (('L', 1), ('R', -1)):
        for bone, d in ((f'Bip01 {s}MouthCorner', (0.005 * sx, 0.006, 0.008)), (f'Bip01 {s}Cheek', (0.002 * sx, 0.0, 0.005)),
                        (f'Bip01 {s}Upperlip', (0.001 * sx, 0.0, 0.002)), (f'Bip01 {s}MouthBottom', (0.002 * sx, 0, -0.001))):
            _nudge(rig, bone, Vector(d) * amount)
        _nudge(rig, f'Bip01 {s}EyeBlinkBottom', Vector((0, 0, 0.0025)) * amount)   # smiling eyes
    rotate_world(rig, 'Bip01 MJaw', Quaternion((1, 0, 0), math.radians(0.3 * amount)))   # closed-mouth grin, not a gape


def _nudge(rig, bone, d_world):
    bpy.context.view_layer.update()
    pb = rig.pose.bones[bone]
    M = rig.matrix_world @ pb.matrix
    M = Matrix.Translation(d_world) @ M
    pb.matrix = rig.matrix_world.inverted() @ M
    bpy.context.view_layer.update()


# ----------------------------------------------------------------------------- the chair
def build_chair(z=None, name='permobil'):
    """Black Permobil-style power chair: mid-wheel drive base, seat, tall back + headrest, armrests,
    joystick on the right, a device mount on the left, footplates. Seat front faces -Y like the avatar."""
    col = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(col)
    black = _mat('chair_black', (0.02, 0.02, 0.022), 0.45)
    cushion = _mat('chair_cushion', (0.025, 0.025, 0.028), 0.9)
    metal = _mat('chair_metal', (0.35, 0.36, 0.38), 0.35, metal=1.0)
    tyre = _mat('chair_tyre', (0.015, 0.015, 0.015), 0.8)
    parts = []

    def box(nm, size, loc, mat, bevel=0.02, rot=(0, 0, 0)):
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0)
        for v in bm.verts:
            v.co = Vector((v.co.x * size[0], v.co.y * size[1], v.co.z * size[2]))
        me = bpy.data.meshes.new(nm)
        bm.to_mesh(me)
        bm.free()
        o = bpy.data.objects.new(f'{name}_{nm}', me)
        col.objects.link(o)
        o.location = loc
        o.rotation_euler = rot
        if bevel:
            b = o.modifiers.new('bev', 'BEVEL')
            b.width = bevel
            b.segments = 3
        o.data.materials.append(mat)
        for p in me.polygons:
            p.use_smooth = True
        parts.append(o)
        return o

    def wheel(nm, r, w, loc):
        bm = bmesh.new()
        bmesh.ops.create_cone(bm, cap_ends=True, segments=32, radius1=r, radius2=r, depth=w)
        me = bpy.data.meshes.new(nm)
        bm.to_mesh(me)
        bm.free()
        o = bpy.data.objects.new(f'{name}_{nm}', me)
        col.objects.link(o)
        o.location = loc
        o.rotation_euler = (0, math.radians(90), 0)
        b = o.modifiers.new('bev', 'BEVEL')
        b.width = min(0.02, r * 0.25)
        b.segments = 3
        o.data.materials.append(tyre)
        hub = bpy.data.objects.new(f'{name}_{nm}_hub', bpy.data.meshes.new(nm + 'hub'))
        bm = bmesh.new()
        bmesh.ops.create_cone(bm, cap_ends=True, segments=24, radius1=r * 0.55, radius2=r * 0.55, depth=w * 1.04)
        bm.to_mesh(hub.data)
        bm.free()
        col.objects.link(hub)
        hub.location = loc
        hub.rotation_euler = o.rotation_euler
        hub.data.materials.append(metal)
        parts.extend([o, hub])
        return o

    # base and drive train
    box('base', (0.50, 0.78, 0.22), (0, -0.04, 0.24), black, 0.05)
    box('shroud', (0.56, 0.36, 0.14), (0, -0.06, 0.34), black, 0.05)
    for sx in (1, -1):
        wheel(f'drive{sx}', 0.17, 0.08, (0.30 * sx, -0.04, 0.17))
        wheel(f'casterF{sx}', 0.075, 0.05, (0.22 * sx, -0.42, 0.075))
        wheel(f'casterB{sx}', 0.075, 0.05, (0.22 * sx, 0.33, 0.075))
    # seat
    box('seatpan', (0.46, 0.50, 0.05), (0, -0.18, SEAT_Z - 0.09), metal, 0.01)
    box('cushion', (0.48, 0.52, 0.08), (0, -0.19, SEAT_Z - 0.04), cushion, 0.03)
    box('seatpost', (0.12, 0.12, 0.10), (0, -0.12, SEAT_Z - 0.16), metal, 0.01)
    # back and headrest
    box('back', (0.46, 0.08, 0.66), (0, 0.05, SEAT_Z + 0.36), cushion, 0.035, rot=(math.radians(-7), 0, 0))
    box('backshell', (0.44, 0.03, 0.62), (0, 0.10, SEAT_Z + 0.36), black, 0.01, rot=(math.radians(-7), 0, 0))
    box('headpost', (0.035, 0.035, 0.20), (0, 0.11, SEAT_Z + 0.72), metal, 0.005, rot=(math.radians(-7), 0, 0))
    box('headrest', (0.26, 0.07, 0.14), (0, 0.09, SEAT_Z + 0.82), cushion, 0.03, rot=(math.radians(-7), 0, 0))
    # armrests
    for sx in (1, -1):
        box(f'armpost{sx}', (0.03, 0.03, 0.20), (0.27 * sx, -0.05, SEAT_Z + 0.08), metal, 0.004)
        box(f'armpad{sx}', (0.08, 0.38, 0.05), (0.27 * sx, -0.17, SEAT_Z + 0.20), cushion, 0.02)
    # joystick (right = -X for an avatar facing -Y)
    box('joybox', (0.07, 0.10, 0.05), (-0.27, -0.38, SEAT_Z + 0.22), black, 0.012)
    stick = box('joystick', (0.012, 0.012, 0.05), (-0.27, -0.39, SEAT_Z + 0.27), metal, 0.003)
    knob = bpy.data.objects.new(f'{name}_knob', bpy.data.meshes.new('knob'))
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=16, v_segments=10, radius=0.017)
    bm.to_mesh(knob.data)
    bm.free()
    col.objects.link(knob)
    knob.location = (-0.27, -0.39, SEAT_Z + 0.305)
    knob.data.materials.append(black)
    parts.append(knob)
    box('joyled', (0.04, 0.005, 0.012), (-0.27, -0.431, SEAT_Z + 0.225), _mat('chair_led', (0.1, 0.4, 1.0), 0.3))
    # device mount on the left: arm + phone/tablet
    box('mountarm', (0.018, 0.018, 0.22), (0.29, -0.33, SEAT_Z + 0.30), metal, 0.004, rot=(math.radians(-20), 0, 0))
    box('device', (0.085, 0.01, 0.165), (0.27, -0.39, SEAT_Z + 0.47), black, 0.006, rot=(math.radians(-15), 0, math.radians(25)))
    # footplates and hangers
    for sx in (1, -1):
        box(f'hanger{sx}', (0.03, 0.03, 0.40), (0.12 * sx, -0.47, SEAT_Z - 0.28), metal, 0.004, rot=(math.radians(18), 0, 0))
        box(f'footplate{sx}', (0.17, 0.20, 0.02), (0.11 * sx, -0.60, 0.10), black, 0.006, rot=(math.radians(-8), 0, 0))
    # 'permobil' badge on the seat base front
    tc = bpy.data.curves.new('badge', 'FONT')
    tc.body = 'permobil'
    tc.size = 0.035
    tc.align_x = 'CENTER'
    tb = bpy.data.objects.new(f'{name}_badge', tc)
    col.objects.link(tb)
    tb.location = (0, -0.335, 0.37)
    tb.rotation_euler = (math.radians(90), 0, 0)
    tb.data.materials.append(_mat('chair_badge', (0.75, 0.75, 0.75), 0.4))
    parts.append(tb)
    # one root to move the whole chair (Zach's rig can be parented to it too)
    root = bpy.data.objects.new(f'{name}_root', None)
    col.objects.link(root)
    for o in parts:
        if o.parent is None:
            o.parent = root
    for o in col.objects:
        o['cine_solid'] = True
    return root
