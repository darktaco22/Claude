"""Episode kit: akit (the anime renderer's Blender side) for the whole cast, plus sets, dupes, giants and the Paper Hands."""
import json
import os
import sys

import bpy
import numpy as np
from mathutils import Matrix, Vector  # noqa: F401
HERE = os.path.dirname(os.path.abspath(__file__))
for p in (HERE, HERE + '/../memeroyale_anime'):
    if p not in sys.path:
        sys.path.insert(0, p)
import akit as A  # noqa: E402
from akit import *  # noqa: E402,F401,F403
K = A.K
EP = os.environ.get('EP', '/root/ep1')
A.W = EP
A.DECAL['apu'], A.HEADZ['apu'] = (-.32, 1.55, .64), 1.02
SM = dict(whale=(24, 40), bonk=(14, 26), popcat=(14, 26), slerf=(16, 24), goat=(10, 20), lmao=(10, 20), wojak=(10, 20), troll=(8, 16))


class Toon(A.Toon):
    """Any cast member. shadow='ff2030' turns them into a Paper Hand: flat black-red with a coloured eye glow drawn in the comp."""

    def __init__(self, uid, pos=(0, 0, 0), heading=180.0, scale=1.0, face=None, idm=1, name=None, shadow=None):
        info = json.load(open(f'{EP}/mesh/{uid}.json'))
        A.SMOOTH.setdefault(uid, SM.get(uid, (10, 20)))
        name = name or uid
        self.main = next(i for i, m in enumerate(info) if m['img'])
        self._pick = True
        super().__init__(name, uid, pos, heading, scale, face, idm)
        for i, o in enumerate(self.meshes):
            if o is not self.o:
                c = np.clip(np.array(info[i]['col']) ** (1 / 2.2), 0, 1)
                m = A.paint(f'{name}_p{i}', '%02x%02x%02x' % tuple(int(x * 255) for x in (shadow_col(c) if shadow else c)), idm)
                o.data.materials.clear()
                o.data.materials.append(m)
        if shadow:
            m = A.paint(f'{name}_shadow', '2a0d1c', idm)
            self.shadow_mat = m
            nt = m.node_tree                                 # keep the smoothed normals
            at = nt.nodes.new('ShaderNodeAttribute')
            at.attribute_name = 'sn'
            sn = next(n for n in nt.nodes if n.type == 'OUTPUT_AOV' and n.aov_name == 'sn')
            nt.links.new(A.vec01(nt, at.outputs['Vector']), sn.inputs['Color'])
            self.o.data.materials.clear()
            self.o.data.materials.append(m)


def shadow_col(c):
    return (.35, .08, .14)


# where the eyes sit, in the rest pose (left, right mirrored)
EYEP = dict(pepe=(.093, -.20, 1.236), giga=(.031, -.10, 1.581), apu=(.110, -.24, 1.318), whale=(.31, -.19, 1.415), wojak=(.045, -.11, 1.575), troll=(.05, -.12, 1.60))
# the middle of the face, between the eyes, in the rest pose: what a close-up aims at (joints 'Eye': [point, a metre ahead of it])
EYEC = dict({k: (0, v[1], v[2]) for k, v in EYEP.items() if k != 'whale'}, bonk=(0, -.30, 1.37), popcat=(0, -.80, 1.42), cate=(0, -.35, 1.40), goat=(0, -.30, 1.47), walter=(0, -.30, 1.40), lmao=(0, -.25, 1.47), swordcat=(0, -.25, 1.38), pudgy=(0, -.30, 1.10),
            chillguy=(0, -.25, 1.38), thisisfine=(.045, -.25, 1.335), pnut=(0, -.20, 1.30), toshi=(0, -.25, 1.21), michi=(0, -.25, 1.27), pippin=(0, -.25, 1.27), floki=(0, -.25, 1.24), slerf=(0, -.25, 1.20), triplet=(0, -.20, 1.42), moodeng=(0, -1.25, 1.15))
SIT = [('LeftUpLeg', (.22, -.95, -.10)), ('RightUpLeg', (-.22, -.95, -.10)), ('LeftLeg', (.05, -.05, -1)), ('RightLeg', (-.05, -.05, -1))]
val = lambda v, n: v(n) if callable(v) else v


class Rig:
    """An actor from a core.P spec: built once, posed for any frame."""

    def __init__(s, p, i):
        s.p, s.name = p, p['name']
        g = p['scale']
        s.t = Toon(p['uid'], (0, 0, 0), 180, val(g, 0), face=val(p['face'], 0) or ('calm' if p['uid'] == 'pepe' else None), idm=p['id'] or (i + 1 if i < 9 else 10 + i % 9), name=p['name'], shadow=p['shadow'])
        s.cache = {}
        if p['fist'] and p['uid'] in ('pepe', 'giga'):
            A.fists(s.t, 0 if p['fist'] is True else p['fist'])
        s.arm = s.t.arm

    def spec(s, q):
        """One key pose, cached: dict(clip, ph, aims, turn, hips)."""
        k = repr(q)
        if k not in s.cache:
            d = A.key(s.t, q.get('clip', s.p['clip']), q.get('ph', s.p['ph']), q.get('aims', ()), q.get('hips', (0, 0, 0)), q.get('turn'))
            for b, g in (q.get('big') or {}).items():
                if A.PRE + b not in d:
                    continue
                l, r = d[A.PRE + b][:2]
                d[A.PRE + b] = (l, r, g if isinstance(g, tuple) else (g, g, g))
            s.cache[k] = d
        return s.cache[k]

    def pose(s, n):
        import core
        p, t = s.p, s.t
        if p['keys']:
            K_ = p['keys']
            a = b = K_[0]
            for k in K_:
                if k[0] <= n:
                    a = b = k
                else:
                    b = k
                    break
            if a is b:
                q = s.spec(a[1])
            else:
                w = core.EASE[b[2] if len(b) > 2 else 'io']((n - a[0]) / (b[0] - a[0]))
                qa, qb = s.spec(a[1]), s.spec(b[1])
                q = A.blend(qa, qb, w)
                for k in q:                                   # stretched limbs stretch and settle too
                    ga, gb = (v[2] if len(v) > 2 else (1, 1, 1) for v in (qa.get(k, ()), qb.get(k, ())))
                    if ga != gb:
                        q[k] = (q[k][0], q[k][1], tuple(x + (y - x) * min(1, max(0, w)) for x, y in zip(ga, gb)))
        else:
            act = t.clips[p['clip']]
            a0, a1 = act.frame_range
            f = val(p['ph'], n) + (0 if callable(p['ph']) else n * p['sp'])
            f = min(f, a1) if p['clip'] in K.ONE_SHOT else a0 + (f % max(1, a1 - a0))
            q = A.key(t, p['clip'], f, val(p['aims'], n), val(p['hips'], n), val(p['turn'], n))
        A.put(t, q)
        g = val(p['scale'], n)
        t.root.scale = (g, g, g)
        pos = val(p['pos'], n)
        h = val(p['hide'], n)
        A.place(t, (0, 0, -500) if h else pos, val(p['h'], n), val(p['pitch'], n), val(p['roll'], n))
        if t.decal is not None and p['face']:
            t.face(val(p['face'], n))

    def joints(s):
        M = s.arm.matrix_world
        J = {b.name.split(':')[-1]: [list(M @ b.head), list(M @ b.tail)] for b in s.arm.pose.bones}
        for q in ('Left', 'Right'):                           # rigs without hand bones: the end of the forearm
            if q + 'Hand' not in J and q + 'ForeArm' in J:
                a, b = J[q + 'ForeArm']
                J[q + 'Hand'] = [[u + (v - u) * .80 for u, v in zip(a, b)], b]
        for b in ('Head', 'Spine2', 'LeftHand', 'RightHand'):   # which way they are turned (columns: the bone's x, y along it, z)
            pb = s.arm.pose.bones.get(A.PRE + b)
            if pb:
                J[b + ':R'] = [list(r) for r in (M @ pb.matrix).to_3x3().normalized()]
        e = EYEC.get(s.p['uid'])
        if e and 'Head' in J:
            T = s.face_matrix()
            J['Eye'] = [list(T @ Vector(e)), list(T @ Vector(e) + (T.to_3x3() @ Vector((0, -1, 0))).normalized())]
        o = next((o for q in ('prop_blade', 'prop_bat', 'prop_haft') for o in s.t.meshes if o.name.startswith(q)), None)
        if o:                                                 # the weapon: [grip, tip]
            if not hasattr(s, 'ends'):
                v = np.array([list(p.co) for p in o.data.vertices])
                c = v.mean(0)
                ax = np.linalg.svd(v - c, full_matrices=False)[2][0]
                t = (v - c) @ ax
                s.ends = [Vector(c + ax * t.min()), Vector(c + ax * t.max())]
            e = [np.array(o.matrix_world @ q) for q in s.ends]
            h = np.array(J['RightHand'][0]) if 'RightHand' in J else e[0]
            e.sort(key=lambda q: np.linalg.norm(q - h))
            J['prop'] = [e[0].tolist(), e[1].tolist()]
        return J

    def face_matrix(s):
        """Rest pose -> world, as the head carries it."""
        pb = s.arm.pose.bones[A.PRE + 'Head']
        M = s.arm.matrix_world @ pb.matrix @ pb.bone.matrix_local.inverted()
        return M @ (s.t.lean.matrix_world.inverted() @ s.arm.matrix_world).inverted()

    def eyes(s):
        """World eye points and the way the face looks."""
        e = EYEP.get(s.p['uid'])
        if e is None:
            return None
        pb = s.arm.pose.bones[A.PRE + 'Head']
        M = s.arm.matrix_world @ pb.matrix @ pb.bone.matrix_local.inverted()
        L = s.t.lean.matrix_world.inverted() @ s.arm.matrix_world
        B = M @ L.inverted()
        o = [list(B @ Vector((sx * e[0], e[1], e[2]))) for sx in (1, -1)]
        k = 1.7 if s.p['uid'] == 'whale' else 0                # a whale's eyes look out sideways
        return o + [list((B.to_3x3() @ Vector((sx * k, -1, 0))).normalized()) for sx in (1, -1)]
