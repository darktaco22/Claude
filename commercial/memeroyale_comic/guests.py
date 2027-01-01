"""The Imagine games' own characters and props, all repainted by the same hand: flattened texture, smooth light normals, the same ids and ink as the memes.
Guest('arc/villager_redhood', h=1.7, clip='walk').place((x,y,z), heading); g.pose('walk', t) every frame (t in seconds)."""
import glob
import json
import math
import os
import subprocess

import bpy
import numpy as np
from mathutils import Euler, Matrix, Vector
import ekit as E
A, K = E.A, E.K
HERE = os.path.dirname(os.path.abspath(__file__))
CAST = os.environ.get('CAST', '/dev/shm/cast')
TMP = os.environ.get('GTEX', '/dev/shm/gp/gtex')
GUESTS = []
TX = dict(baton='baton.jpg', club='club.jpg')              # games that keep the picture beside the model
_lib = {}


def flat(im, key, k=1.18):
    """The game's texture with brush-sized areas of one colour, a touch more colour: the look all worlds share. (Blender has no OpenCV: flatten.py does it outside.)"""
    p = f'{TMP}/{key}.png'
    if not os.path.exists(p):
        os.makedirs(TMP, exist_ok=True)
        w, h = im.size
        a = np.empty(w * h * 4, np.float32)
        im.pixels.foreach_get(a)
        r = f'{p}.{os.getpid()}.npy'
        np.save(r, (np.clip(a.reshape(h, w, 4)[::-1], 0, 1) * 255).astype(np.uint8))
        env = {q: v for q, v in os.environ.items() if not q.startswith('PYTHON')}
        subprocess.run(['python3', HERE + '/flatten.py', r, p, str(k)], check=True, env=env)
    return A.image(p)


def repaint(m, key, idm):
    """Game material -> our data material (flat paint, smooth normal, id)."""
    img, col, al = None, (.6, .6, .6, 1), False
    if key.split('_')[0] in TX:
        img = bpy.data.images.load(f'{CAST}/tx/{TX[key.split("_")[0]]}', check_existing=True)
    if m and m.use_nodes and not img:
        b = next((n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
        if b:
            s, col = b.inputs['Base Color'], tuple(b.inputs['Base Color'].default_value)
            todo = [l.from_node for l in s.links]
            while todo:
                n = todo.pop()
                if n.type == 'TEX_IMAGE' and n.image and n.image.size[0] > 0:
                    img = n.image
                    break
                todo += [l.from_node for i in n.inputs for l in i.links]
            al = bool(b.inputs['Alpha'].links)
        em = b and b.inputs['Emission Color']
        if em and not img and sum(em.default_value[:3]) > .3 and b.inputs['Emission Strength'].default_value > .3:
            col = tuple(em.default_value)
    q, nt, O = A.base_mat('g_' + key, idm)
    if img:
        t = nt.nodes.new('ShaderNodeTexImage')
        t.image = flat(img, key)
        nt.links.new(t.outputs['Color'], O['alb'].inputs['Color'])
        if al:
            out = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL')
            d = next(n for n in nt.nodes if n.type == 'BSDF_DIFFUSE')
            mx, tr, gt = nt.nodes.new('ShaderNodeMixShader'), nt.nodes.new('ShaderNodeBsdfTransparent'), nt.nodes.new('ShaderNodeMath')
            gt.operation = 'GREATER_THAN'
            nt.links.new(t.outputs['Alpha'], gt.inputs[0])
            nt.links.new(gt.outputs[0], mx.inputs[0])
            nt.links.new(tr.outputs[0], mx.inputs[1])
            nt.links.new(d.outputs[0], mx.inputs[2])
            nt.links.new(mx.outputs[0], out.inputs[0])
    else:
        O['alb'].inputs['Color'].default_value = col
    a = nt.nodes.new('ShaderNodeAttribute')
    a.attribute_name = 'sn'
    nt.links.new(A.vec01(nt, a.outputs['Vector']), O['sn'].inputs['Color'])
    return q


# models that were built looking somewhere else than at -y: measured, put right here once and for all (the user saw the hen run sideways)
YAW = {'o/chicken': -90.0, 'o/mr_cartoon': 90.0, 'o/mr_wooden': -90.0, 'o/mr_imagine': 55.5}


DROP = dict(ae_Knight=('Offhand', '2H_Sword', 'Badge_Shield', 'Rectangle_Shield', 'Spike_Shield'))      # the model carries every weapon it has at once: one sword, one shield


class Guest:
    def __init__(s, uid, h=1.7, idm=2, clip=None, smooth=8, yaw=0.0, drop=(), extra=()):
        yaw = yaw or YAW.get(uid, 0.0)
        drop = tuple(drop) + DROP.get(uid, ())
        s.uid, s.smooth, s.idm = uid, smooth, idm
        old, oa = set(bpy.data.objects), set(bpy.data.actions)
        p = f'{CAST}/{uid}.glb' if os.path.exists(f'{CAST}/{uid}.glb') else f'{CAST}/{uid}.fbx'
        (bpy.ops.import_scene.fbx if p.endswith('.fbx') else bpy.ops.import_scene.gltf)(filepath=p)
        new = [o for o in bpy.data.objects if o not in old]
        s.acts = {a.name.split('_Armature')[0]: a for a in bpy.data.actions if a not in oa}
        s.cur = {}
        s.arm = next((o for o in new if o.type == 'ARMATURE'), None)
        s.meshes = [o for o in new if o.type == 'MESH' and not o.name.startswith('Icosphere') and not any(d in o.name for d in drop)]
        for o in new:
            if o.type == 'MESH' and o not in s.meshes:
                o.hide_render = o.hide_viewport = True
        nv = sum(len(o.data.vertices) for o in s.meshes)
        if nv > 60000:                                             # armour built of 200 000 points: thin it once, the ink cannot tell
            for o in s.meshes:
                if len(o.data.vertices) > 300:
                    bpy.context.view_layer.objects.active = o
                    d = o.modifiers.new('thin', 'DECIMATE')
                    d.ratio = max(.08, 45000 / nv)
                    while o.modifiers[0] != d:
                        bpy.ops.object.modifier_move_up(modifier='thin')
                    bpy.ops.object.modifier_apply(modifier='thin')
        s.root = K.link(bpy.data.objects.new('G_' + uid, None))
        s.fit = K.link(bpy.data.objects.new('F_' + uid, None))
        s.fit.parent = s.root
        for o in new:
            if o.parent is None:
                o.parent = s.fit
        if s.arm and not s.arm.animation_data:
            s.arm.animation_data_create()
        if s.arm and s.arm.animation_data:
            for t in list(s.arm.animation_data.nla_tracks):
                s.arm.animation_data.nla_tracks.remove(t)
        s.meshes += [x(s) for x in extra]
        k = uid.replace('/', '_')
        mats = {}
        for o in s.meshes:
            o.name = f'guest_{k}_{o.name}'
            if not o.data.attributes.get('sn'):
                o.data.attributes.new('sn', 'FLOAT_VECTOR', 'POINT')
            if not o.data.materials:
                o.data.materials.append(None)
            for i, m in enumerate(o.data.materials):
                n = f'{k}_{m.name if m else "none"}'.replace('/', '_').replace(' ', '_')
                if n not in mats:
                    mats[n] = repaint(m, n, idm)
                o.data.materials[i] = mats[n]
        s.pose(clip, 0.0)
        s.size(h, yaw)
        GUESTS.append(s)

    def size(s, h, yaw=0.0):
        """Scale to h metres, feet at z 0, middle at the root."""
        s.fit.matrix_world = Matrix.Identity(4)
        bpy.context.view_layer.update()
        dg = bpy.context.evaluated_depsgraph_get()
        P = []
        for o in s.meshes:
            e = o.evaluated_get(dg)
            m = e.to_mesh()
            c = np.empty(len(m.vertices) * 3)
            m.vertices.foreach_get('co', c)
            M = np.array(e.matrix_world)
            P.append(c.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3])
            e.to_mesh_clear()
        P = np.concatenate(P)
        lo, hi = P.min(0), P.max(0)
        s.dim = hi - lo
        q = h / (hi[2] - lo[2])
        s.fit.matrix_world = Matrix.Rotation(math.radians(yaw), 4, 'Z') @ Matrix.Scale(q, 4) @ Matrix.Translation((-(lo[0] + hi[0]) / 2, -(lo[1] + hi[1]) / 2, -lo[2]))
        s.scale = q

    def curves(s, clip):
        """The clip's curves sorted per bone, read once."""
        if clip not in s.cur:
            a = s.acts.get(clip) or next((v for k, v in s.acts.items() if k.startswith(clip) or k.endswith(clip)), None)
            if a is None:
                print('NO CLIP', s.uid, clip, list(s.acts)[:40])
            d = {}
            for c in (a.fcurves if a else ()):
                if c.data_path.startswith('pose.bones["'):
                    q = c.data_path.split('"')
                    d.setdefault((q[1], q[2].split('.')[-1]), {})[c.array_index] = c
            s.cur[clip] = (d, a.frame_range if a else (0, 1))
        return s.cur[clip]

    def pose(s, clip, t=0.0, fps=24.0, loop=True):
        """Clip at t seconds. Bones are set by hand, so every guest lives in its own time."""
        if not (s.arm and clip):
            return s
        if clip.startswith('ual'):
            return s.borrow(clip[3:], t, loop)
        if s.arm.animation_data:
            s.arm.animation_data.action = None
        d, (a0, a1) = s.curves(clip)
        f = a0 + ((t * fps) % max(1, a1 - a0) if loop else min(t * fps, a1 - a0))
        for (bn, k), c in d.items():
            pb = s.arm.pose.bones.get(bn)
            if pb is None:
                continue
            if k == 'rotation_quaternion':
                pb.rotation_mode = 'QUATERNION'
            v = list(getattr(pb, k))
            for i, q in c.items():
                v[i] = q.evaluate(f)
            setattr(pb, k, v)
        return s

    def borrow(s, clip, t, loop=True):
        """Baton Factory's motion library on any rig with the same bone names: turn of every bone against its T-pose, in world space."""
        L = library()
        R, P = L.sample(clip, t, loop)
        s.arm.animation_data_clear()
        A_ = s.arm.matrix_world.to_quaternion()
        W_, done = {}, []
        for pb in s.arm.pose.bones:                               # parents come first
            r = pb.bone.matrix_local.to_quaternion()
            pr = pb.parent.bone.matrix_local.to_quaternion() if pb.parent else None
            if pb.name in R:
                w = R[pb.name] @ r
            else:
                w = (W_[pb.parent.name] @ pr.inverted() @ r) if pb.parent else r
            W_[pb.name] = w
            loc = (W_[pb.parent.name] @ pr.inverted() @ r) if pb.parent else r          # where it would be without its own turn
            pb.rotation_mode = 'QUATERNION'
            pb.rotation_quaternion = loc.inverted() @ w
            pb.location = (0, 0, 0)
        p = s.arm.pose.bones.get('pelvis')
        if p:
            h = p.bone.matrix_local.translation.z or 1
            o = Vector(P) * (abs(p.bone.head_local.length) / L.hip)
            p.location = (W_[p.parent.name] @ p.parent.bone.matrix_local.to_quaternion().inverted() @ p.bone.matrix_local.to_quaternion()).inverted() @ o if p.parent else p.bone.matrix_local.to_quaternion().inverted() @ o
        return s

    def gait(s, clip, feet=None):
        """Metres a second that keep the standing foot still for this clip (measured), at the guest's size."""
        c = f'{TMP}/gait.json'
        J = json.load(open(c)) if os.path.exists(c) else {}
        k_ = f'{s.uid}|{clip}|{s.scale:.4f}'
        if k_ in J:
            return J[k_]
        s.sleep(True)
        v = J[k_] = s._gait(clip)
        s.sleep(False)
        json.dump(J, open(c + f'.{os.getpid()}', 'w'))
        os.replace(c + f'.{os.getpid()}', c)
        return v

    def sleep(s, on):
        """Meshes out of the way while bones are being set: posing stays quick."""
        for o in s.meshes:
            o.hide_viewport = on

    def _gait(s, clip):
        B_ = {b.name.lower(): b.name for b in s.arm.pose.bones}
        ft = [B_[k] for k in B_ if k in ('foot_l', 'foot_r', 'leftfoot', 'rightfoot', 'mixamorig:leftfoot', 'mixamorig:rightfoot') or (('foot' in k) and not any(q in k for q in ('ik', 'pole', 'end')))][:2]
        if not ft:
            return 1.0
        L = []
        for i in range(25):
            s.pose(clip, i / 24)
            bpy.context.view_layer.update()
            M = s.root.matrix_world.inverted() @ s.arm.matrix_world
            L.append([list(M @ s.arm.pose.bones[b].head) for b in ft])
        L = np.array(L)
        v = np.diff(L[:, :, 1], axis=0) * 24
        low = L[:-1, :, 2] < L[:, :, 2].min(0) + .25 * np.ptp(L[:, :, 2], axis=0)
        return float(np.median(v[low & (v > 0)])) if (low & (v > 0)).any() else 1.0

    def freeze(s):
        """Bake the pose into plain meshes: needed when several guests hold different moments of time."""
        bpy.context.view_layer.update()
        dg = bpy.context.evaluated_depsgraph_get()
        for o in s.meshes:
            me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
            M = s.root.matrix_world.inverted() @ o.matrix_world
            o.modifiers.clear()
            o.parent = None
            o.data = me
            o.parent = s.root
            o.matrix_parent_inverse = Matrix.Identity(4)
            o.matrix_basis = M
        if s.arm:
            bpy.data.objects.remove(s.arm)
            s.arm = None
        return s

    def place(s, p, heading=180.0, pitch=0.0, roll=0.0):
        """heading 180 = looks at -y (toward a camera in front), like the memes."""
        s.root.matrix_world = Matrix.Translation(p) @ Matrix.Rotation(math.radians(180 - heading), 4, 'Z') @ Matrix.Rotation(math.radians(pitch), 4, 'X') @ Matrix.Rotation(math.radians(roll), 4, 'Y')
        return s

    def shade(s):
        dg = bpy.context.evaluated_depsgraph_get()
        for o in s.meshes:
            e = o.evaluated_get(dg)
            me = e.to_mesh()
            n = len(me.vertices)
            if n != len(o.data.vertices):
                e.to_mesh_clear()
                continue
            v, c = np.empty(n * 3), np.empty(n * 3, np.float32)
            me.vertices.foreach_get('normal', v)
            o.data.vertices.foreach_get('co', c)
            M = np.array(e.matrix_world)
            e.to_mesh_clear()
            _, inv = np.unique(np.round(c.reshape(-1, 3), 5), axis=0, return_inverse=True)       # weld the seams of the texture
            inv = inv.ravel()
            k = inv.max() + 1
            w = np.stack([np.bincount(inv, v.reshape(-1, 3)[:, j], k) for j in range(3)], 1) @ np.linalg.inv(M[:3, :3])
            w /= np.linalg.norm(w, axis=1, keepdims=True) + 1e-9
            ed = np.empty(len(o.data.edges) * 2, int)
            o.data.edges.foreach_get('vertices', ed)
            ed = inv[ed.reshape(-1, 2)]
            ed = ed[ed[:, 0] != ed[:, 1]]
            dg_ = np.maximum(np.bincount(ed.ravel(), minlength=k), 1)[:, None]
            for _ in range(s.smooth):
                w = w + np.stack([np.bincount(ed[:, 0], w[ed[:, 1], j], k) + np.bincount(ed[:, 1], w[ed[:, 0], j], k) for j in range(3)], 1) / dg_
                w /= np.linalg.norm(w, axis=1, keepdims=True) + 1e-9
            o.data.attributes['sn'].data.foreach_set('vector', w[inv].astype(np.float32).ravel())
            o.data.update()


def paintcol(h):
    """A plain colour as a game material."""
    m = bpy.data.materials.new('col_' + h)
    m.use_nodes = True
    m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = A.lin(h)
    return m


def gear(kind, bone, boxes, col, loc=(0, 0, 0), dome=None, rot=(0, 0, 0)):
    """Kit built on a bone: boxes [(centre, size)] in world axes of the T-pose, metres of the model."""
    def make(g):
        pb = g.arm.pose.bones[bone]
        v, f = [], []
        for c, s in boxes:
            b = len(v)
            v += [tuple(c[i] + s[i] * (q[i] - .5) for i in range(3)) for q in ((0, 0, 0), (1, 0, 0), (1, 1, 0), (0, 1, 0), (0, 0, 1), (1, 0, 1), (1, 1, 1), (0, 1, 1))]
            f += [tuple(b + i for i in q) for q in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7))]
        if dome:
            r, z, n = dome, 0, 20
            b = len(v)
            R_ = [(1.22, -.10), (1.0, 0), (1.0, .28), (.86, .62), (.55, .90), (.02, 1.0)]
            v += [(r * k * .92 * math.cos(2 * math.pi * i / n), r * k * 1.08 * math.sin(2 * math.pi * i / n), r * h) for k, h in R_ for i in range(n)]
            f += [(b + j * n + i, b + j * n + (i + 1) % n, b + (j + 1) * n + (i + 1) % n, b + (j + 1) * n + i) for j in range(len(R_) - 1) for i in range(n)]
        me = bpy.data.meshes.new(kind)
        me.from_pydata(v, [], f)
        for p in me.polygons:
            p.use_smooth = bool(dome)
        me.materials.append(paintcol(col))
        o = K.link(bpy.data.objects.new(kind, me))
        o.parent, o.parent_type, o.parent_bone = g.arm, 'BONE', bone
        bpy.context.view_layer.update()
        h = g.arm.matrix_world @ pb.bone.head_local
        o.matrix_world = Matrix.Translation(h + Vector(loc)) @ Euler([math.radians(a) for a in rot]).to_matrix().to_4x4()
        return o
    return make


RIFLE = [((0, 0, .02), (.05, .44, .09)), ((0, -.42, .04), (.028, .46, .028)), ((0, .05, -.10), (.035, .07, .17)), ((0, -.10, -.08), (.035, .06, .15)), ((0, .31, -.01), (.045, .22, .12)), ((0, -.02, .10), (.03, .16, .035))]


CLOTH = [('calf', .030, '4a3826'), ('foot', .016, '33271c'), ('ball', .016, '33271c'), ('thigh', .036, '6f7a3c'), ('pelvis', .030, '6f7a3c'), ('spine', .022, '76823f'), ('clavicle', .030, '76823f'), ('upperarm', .034, '76823f'), ('lowerarm', .026, '76823f'), ('hand', .006, '2c2a26'), ('head', 0, 'd9a07a'), ('neck', .004, 'd9a07a')]


def uniform(g):
    """A bare body dressed by its bones: cloth stands off the limb, trousers bloused over the boots, gloves, skin only at the face."""
    o = g.meshes[0]
    me = o.data
    nm = [v.name.lower() for v in o.vertex_groups]
    part = np.zeros(len(me.vertices), int)
    for v in me.vertices:
        if v.groups:
            n = nm[max(v.groups, key=lambda q: q.weight).group]
            part[v.index] = next((i for i, c in enumerate(CLOTH) if n.startswith(c[0])), 9 if any(t in n for t in ('thumb', 'index', 'middle', 'ring', 'pinky')) else 10)
    knee = np.array([g.arm.data.bones[b].head_local for b in ('calf_l', 'calf_r')])
    up = np.array([(g.arm.matrix_world.inverted() @ o.matrix_world @ v.co)[:] for v in me.vertices])
    ankle = g.arm.data.bones['foot_l'].head_local.z
    low = part == 0
    t = np.clip((up[:, 2] - ankle) / (knee[0][2] - ankle), 0, 1)                       # the upper half of the calf is trouser
    tro = low & (t > .52)
    off = np.array([c[1] for c in CLOTH])[part]
    off[low] = .018
    off[tro] = .050 - .03 * np.abs(t[tro] - .62)
    sc = 1 / max(1e-6, o.matrix_world.to_scale().x)
    co, no = np.array([v.co[:] for v in me.vertices]), np.array([v.normal[:] for v in me.vertices])
    me.vertices.foreach_set('co', (co + no * (off * sc)[:, None]).ravel())
    me.materials.clear()
    for c in CLOTH:
        me.materials.append(paintcol(c[2]))
    part[tro] = 3
    for p in me.polygons:
        p.material_index = int(np.bincount(part[list(p.vertices)]).argmax())
        p.use_smooth = True
    me.update()
    return gear('belt', 'pelvis', [((0, 0, .06), (.36, .27, .06)), ((-.19, 0, .0), (.07, .13, .15)), ((.19, 0, .0), (.07, .13, .15))], '3a3320')(g)


def soldier(**k):
    """The army shooter's trooper: the library's own body in uniform, helmet, pack and a rifle across the chest."""
    g = Guest('ual1', extra=(uniform, gear('helmet', 'Head', [], '55642c', (0, .0, .115), dome=.145), gear('pack', 'spine_03', [((0, .22, .02), (.34, .18, .42)), ((0, .22, .28), (.40, .13, .13))], '7a6a3a'),
                             gear('vest', 'spine_03', [((0, -.02, -.04), (.37, .31, .33)), ((-.1, -.19, -.12), (.10, .06, .13)), ((.02, -.19, -.12), (.10, .06, .13)), ((.13, -.19, -.12), (.10, .06, .13))], '414a24'), gear('rifle', 'spine_03', RIFLE, '24252e', (.02, -.265, .0), rot=(-32, 0, 90))), **k)
    return g


class Library:
    """UAL1 + UAL2, the motion set Baton Factory plays with."""

    def __init__(s):
        s.acts, s.cache = {}, {}
        for n in ('ual1', 'ual2'):
            old, oa = set(bpy.data.objects), set(bpy.data.actions)
            bpy.ops.import_scene.gltf(filepath=f'{CAST}/{n}.glb')
            new = [o for o in bpy.data.objects if o not in old]
            arm = next(o for o in new if o.type == 'ARMATURE')
            for a in bpy.data.actions:
                if a not in oa:
                    s.acts[a.name.split('_Armature')[0]] = a
            if n == 'ual1':
                s.arm = arm
            for o in new:
                if o is not s.arm:
                    bpy.data.objects.remove(o)
        s.arm.animation_data_clear()
        s.arm.hide_render = True
        s.arm.location.z = -500
        bpy.context.view_layer.update()
        s.hip = s.arm.pose.bones['pelvis'].bone.head_local.length
        s.T, s.p0 = s.raw('A_TPose', 0)

    def raw(s, clip, f):
        a = s.acts[clip]
        for pb in s.arm.pose.bones:
            pb.matrix_basis = Matrix.Identity(4)
            pb.rotation_mode = 'QUATERNION'
        for c in a.fcurves:
            if c.data_path.startswith('pose.bones["'):
                q = c.data_path.split('"')
                pb = s.arm.pose.bones.get(q[1])
                if pb:
                    v = getattr(pb, q[2].split('.')[-1])
                    v[c.array_index] = c.evaluate(f)
        bpy.context.view_layer.update()
        return {b.name: b.matrix.to_quaternion() for b in s.arm.pose.bones}, s.arm.pose.bones['pelvis'].head.copy()

    def sample(s, clip, t, loop=True):
        a0, a1 = s.acts[clip].frame_range
        f = a0 + ((t * 24) % max(1, a1 - a0) if loop else min(t * 24, a1 - a0))
        k = (clip, round(f, 2))
        if k not in s.cache:
            R, p = s.raw(clip, f)
            s.cache[k] = ({n: q @ s.T[n].inverted() for n, q in R.items()}, p - s.p0)
        return s.cache[k]


def library():
    if 'ual' not in _lib:
        _lib['ual'] = Library()
    return _lib['ual']


def shade_all():
    bpy.context.view_layer.update()
    for g in GUESTS:
        g.shade()
