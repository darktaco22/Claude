"""Performances instead of poses: real motion clips on any mixamo-named rig (Pepe, the Arcadia folk), blended every frame, with the feet locked where they stand,
hands solved onto what they hold, and head and chest dragging behind. A whole shot is solved once (bake), then shown frame by frame (show).

    R = Rig(P)                       # a film.Pepe or a guests.Guest
    a = Act(R, n, ground=hgt)
    a.path = lambda f: (x, y)        # where he is; a.air = lambda f: metres above the ground; a.to = lambda f: heading
    a.play(-12, a.gait('Sprint_Loop')); a.play(20, clip('NinjaJump_Land'), blend=3)
    a.reach.append(dict(side='Right', at=lambda f: point, w=lambda f: 0..1)); a.hang = dict(...same...)
    a.bake(); print(a.report()); a.show(f); a.hand('Right', f); a.steps -> [(frame, side, point)]
"""
import bpy
import math
import os
import numpy as np
from mathutils import Matrix, Quaternion, Vector
import guests as Gu

PRE = 'mixamorig:'
MAP = dict(pelvis='Hips', spine_01='Spine', spine_02='Spine1', spine_03='Spine2', neck_01='Neck', Head='Head')
for _a, _b in (('l', 'Left'), ('r', 'Right')):
    MAP.update({'clavicle_' + _a: _b + 'Shoulder', 'upperarm_' + _a: _b + 'Arm', 'lowerarm_' + _a: _b + 'ForeArm', 'hand_' + _a: _b + 'Hand', 'thigh_' + _a: _b + 'UpLeg', 'calf_' + _a: _b + 'Leg', 'foot_' + _a: _b + 'Foot', 'ball_' + _a: _b + 'ToeBase'})
BACK = {v: k for k, v in MAP.items()}
BIPED = dict(Hips='Hip', Spine='Waist', Spine1='Spine01', Spine2='Spine02', Neck='NeckTwist01', Head='Head')
for _a, _b in (('L_', 'Left'), ('R_', 'Right')):
    BIPED.update({_b + 'Shoulder': _a + 'Clavicle', _b + 'Arm': _a + 'Upperarm', _b + 'ForeArm': _a + 'Forearm', _b + 'Hand': _a + 'Hand', _b + 'UpLeg': _a + 'Thigh', _b + 'Leg': _a + 'Calf', _b + 'Foot': _a + 'Foot', _b + 'ToeBase': _a + 'ToeBase'})
KAY = dict(Hips='hips', Spine='spine', Spine2='chest', Head='head')                # the Embers knight
for _a, _b in (('l', 'Left'), ('r', 'Right')):
    KAY.update({_b + 'Arm': 'upperarm.' + _a, _b + 'ForeArm': 'lowerarm.' + _a, _b + 'Hand': 'hand.' + _a, _b + 'UpLeg': 'upperleg.' + _a, _b + 'Leg': 'lowerleg.' + _a, _b + 'Foot': 'foot.' + _a, _b + 'ToeBase': 'toes.' + _a})
FV = dict(Hips='hips', Spine='spine', Spine2='chest', Neck='neck', Head='head')    # the hooded ninjas (v_spearman)
for _a, _b in (('L_', 'Left'), ('R_', 'Right')):
    FV.update({_b + 'Shoulder': _a + 'shoulder', _b + 'Arm': _a + 'arm', _b + 'ForeArm': _a + 'elbow', _b + 'Hand': _a + 'wrist', _b + 'UpLeg': _a + 'leg', _b + 'Leg': _a + 'knee', _b + 'Foot': _a + 'anke', _b + 'ToeBase': _a + 'toes'})
ORDER = ['Hips', 'Spine', 'Spine1', 'Spine2', 'Neck', 'Head'] + [a + b for a in ('Left', 'Right') for b in ('Shoulder', 'Arm', 'ForeArm', 'Hand', 'UpLeg', 'Leg', 'Foot', 'ToeBase')]
UP = {'Hips': None, 'Spine': 'Hips', 'Spine1': 'Spine', 'Spine2': 'Spine1', 'Neck': 'Spine2', 'Head': 'Neck'}
for _b in ('Left', 'Right'):
    UP.update({_b + 'Shoulder': 'Spine2', _b + 'Arm': _b + 'Shoulder', _b + 'ForeArm': _b + 'Arm', _b + 'Hand': _b + 'ForeArm', _b + 'UpLeg': 'Hips', _b + 'Leg': _b + 'UpLeg', _b + 'Foot': _b + 'Leg', _b + 'ToeBase': _b + 'Foot'})
SIDES = ('Left', 'Right')
I_ = Quaternion()
ease = lambda x: (lambda t: t * t * (3 - 2 * t))(min(1, max(0, x)))
rad = math.radians


def euler(x, y, z):
    return Quaternion((0, 0, 1), rad(z)) @ Quaternion((0, 1, 0), rad(y)) @ Quaternion((1, 0, 0), rad(x))


def part(q, w):
    return I_.slerp(q, w)


def sample(c, t, loop):
    """A library clip at t seconds: turns relative to the parent's turn, and the hips' travel in leg lengths."""
    L = Gu.library()
    R_, p = L.sample(c, t, loop)
    o = {}
    for b in ORDER:
        d = R_[BACK[b]]
        o[b] = (R_[BACK[UP[b]]].inverted() @ d) if UP[b] else d.copy()
    return o, Vector(p) / L.hip


def clip(c, sp=1.0, t0=0.0, loop=False, still=False):
    """Sampler: clip c from second t0 at speed sp, its clock starting when it is played."""
    return lambda f, s: sample(c, t0 + (0 if still else max(0, f - s) * sp / 24), loop)


def mix(a, b, w):
    w = ease(w)
    return {k: a[0][k].slerp(b[0][k], w) for k in a[0]}, a[1].lerp(b[1], w)


class Rig:
    def __init__(s, who):
        s.who, s.pepe = who, hasattr(who, 't')
        t = who.t if s.pepe else who
        s.arm, s.root = t.arm, t.root
        if s.arm.animation_data:
            s.arm.animation_data.action = None
        bpy.context.view_layer.update()
        keep = s.root.matrix_world.copy()
        if s.pepe:
            t.lean.rotation_euler = (0, 0, 0)
            s.root.location, s.root.rotation_euler, s.root.scale = (0, 0, 0), (0, 0, 0), (1, 1, 1)
        else:
            s.root.matrix_world = Matrix.Identity(4)
        bpy.context.view_layer.update()
        X = s.arm.matrix_world.copy()
        s.X, s.Xq, s.Xs = X, X.to_quaternion(), X.to_scale().x
        B = s.arm.data.bones
        mx = PRE + 'Hips' in B
        have = {b: (PRE + b if mx else BIPED[b] if 'Waist' in B else KAY.get(b, '-') if 'upperarm.l' in B else FV.get(b, '-') if 'L_anke' in B else BACK[b]) for b in ORDER}      # mixamo names, the biped's (cowboy), or the mannequin's own (baton, samurai, kagehira)
        s.nm = {b: n for b, n in have.items() if n in B}
        s.rest = {b: X @ B[s.nm[b]].head_local for b in ORDER if b in s.nm}
        for b in ORDER:                                              # a joint this rig does not have sits on its parent (toes: a little ahead of the foot)
            if b not in s.rest:
                s.rest[b] = s.rest[UP[b]] + (Vector((0, -.10, -.04)) if b.endswith('ToeBase') else (X @ B[s.nm[UP[b]]].tail_local - s.rest[UP[b]]) if mx and b.endswith(('Hand', 'Foot')) and UP[b] in s.nm else Vector())
        s.end = {b: (X @ B[s.nm[b]].tail_local if mx and b in s.nm else s.rest[b] + (s.rest[b] - s.rest[UP[b]] if UP[b] else Vector((0, 0, .1)))) for b in ORDER}
        s.r = {b.name: b.matrix_local.to_quaternion() for b in B}
        s.par = {b.name: b.parent.name if b.parent else None for b in B}
        s.leg = s.rest['Hips'].z - min(s.rest['LeftFoot'].z, s.rest['RightFoot'].z)
        s.hipz = s.rest['Hips'].z
        s.fix = {}
        L = Gu.library()                                            # arms hang as the clip says, whatever the rig's own T-pose is
        for k, x in (('Left', 1), ('Right', -1)):
            for b, c in (('Arm', 'ForeArm'), ('ForeArm', 'Hand')):
                d = s.rest[k + c] - s.rest[k + b]
                s.fix[k + b] = d.normalized().rotation_difference(Vector((x, 0, 0)))
            s.fix[k + 'Hand'] = s.fix[k + 'ForeArm']
        s.out = .34 if s.pepe else .30                               # how far an upper arm stays off a round belly
        s.ball = {k: s.rest[k + 'ToeBase'] - s.rest[k + 'Foot'] for k in SIDES}
        # a hand's grip: where the palm is, seen from the wrist
        s.palm = {k: (s.end[k + 'Hand'] - s.rest[k + 'Hand']).normalized() * (.10 if s.pepe else .07 * s.leg / .3) for k in SIDES}
        if 'L_anke' in B:
            s.palm = {k: v * .55 for k, v in s.palm.items()}
        s.stride = {}
        s.root.matrix_world = keep

    def fk(s, L, hip):
        """Turns in the character's own space and every joint's place. hip: shift of the hips in metres."""
        D, P = {}, {}
        for b in ORDER:
            u = UP[b]
            D[b] = (D[u] @ L[b]) if u else L[b].copy()
            P[b] = P[u] + D[u] @ (s.rest[b] - s.rest[u]) if u else s.rest[b] + hip
        return D, P

    def cycle(s, c):
        """Metres one turn of a walking or running clip covers on these legs: what the standing foot says."""
        if c not in s.stride:
            T = Gu.library().acts[c].frame_range[1]
            Y, Z = [], []
            for i in range(49):
                L, h = sample(c, i / 48 * T / 24, True)
                D, P = s.fk(s.arms(L), h * s.leg)
                q = {k: P[k + 'Foot'] + D[k + 'Foot'] @ s.ball[k] for k in SIDES}
                Y.append([q[k].y for k in SIDES])
                Z.append([q[k].z for k in SIDES])
            Y, Z = np.array(Y), np.array(Z)
            v = np.diff(Y, axis=0) * 48
            low = Z[:-1] < Z.min(0) + .18 * np.ptp(Z, axis=0)
            g = v[low & (v > 0)]
            s.stride[c] = float(np.median(g)) if len(g) else s.leg * 3
        return s.stride[c]

    def arms(s, L):
        """Clip turns -> turns for this rig: arm directions as in the clip, never through the belly."""
        L = dict(L)
        D = {}
        for b in ORDER[:4]:
            D[b] = D[UP[b]] @ L[b] if UP[b] else L[b]
        for k, x in (('Left', 1), ('Right', -1)):
            d, prev = D['Spine2'], I_
            for b in ('Shoulder', 'Arm', 'ForeArm', 'Hand'):
                d = d @ L[k + b]
                w = d.copy()
                if b == 'Shoulder':
                    D[k + b] = w
                    up = w
                    continue
                if b == 'Arm':                                       # off the belly, in the chest's own space
                    v = D['Spine2'].inverted() @ (w @ Vector((x, 0, 0)))
                    lat, need = v.x * x, s.out * max(0, -v.z)
                    if lat < need:
                        u = Vector((need * x, v.y, v.z)).normalized()
                        t = D['Spine2'] @ (v.rotation_difference(u)) @ D['Spine2'].inverted()
                        w = t @ w
                        d = w
                g = w @ s.fix[k + b]
                L[k + b] = up.inverted() @ g
                up = g
        return L


def bend(H, K, A, T, a, b, pole):
    """Two bones from H to T: the middle joint stays on its own side. Returns the new middle and end."""
    d = T - H
    l = min(max(d.length, abs(a - b) + 1e-4, .18 * (a + b)), (a + b) * .9995)
    u = d.normalized()
    n = (K - H) - u * (K - H).dot(u)
    m = pole - u * pole.dot(u)
    n = (n.normalized() * .75 if n.length > 1e-3 else Vector()) + (m.normalized() * .25 if m.length > 1e-3 else Vector())
    n = (n - u * n.dot(u)).normalized()
    c = (a * a + l * l - b * b) / (2 * a * l)
    c = max(-1, min(1, c))
    return H + u * (a * c) + n * (a * math.sqrt(1 - c * c)), H + u * l


BELLY = (.20, .17)                                                   # half width and depth of Pepe's body inside the robe, for legs of .33
HEAD = ((0, -.085, .175), (.215, .215, .20))                         # his head: middle seen from the head joint, half sizes


def solid(D, P, u, p, fat=0.0):
    """How deep a point is inside Pepe: 0 at the skin, 1 in the middle, below 0 outside. fat: everything that much bigger (metres)."""
    a, b = P['Hips'], P['Neck']
    t = (p - a).dot(b - a) / (b - a).length_squared
    m = -9.0
    if t < 1.05:
        v = D['Spine2'].inverted() @ (p - a.lerp(b, max(0, t)))
        m = 1 - math.sqrt((v.x / (BELLY[0] * u + fat)) ** 2 + (v.y / (BELLY[1] * u + fat)) ** 2 + (v.z / (.2 * u) if t < 0 else 0) ** 2)
    v = D['Head'].inverted() @ (p - P['Head']) - Vector(HEAD[0]) * u
    return max(m, 1 - math.sqrt(sum((v[i] / (HEAD[1][i] * u + fat)) ** 2 for i in range(3))))


class Act:
    ALL = []

    def __init__(s, rig, n, ground=None, pre=14, seed=0):
        Act.ALL.append(s)
        s.R, s.n, s.pre = rig, n, pre
        s.ground = ground or (lambda x, y: 0.0)
        s.path, s.to, s.air = (lambda f: (0, 0)), (lambda f: 180.0), (lambda f: 0.0)
        s.tilt = lambda f: (0, 0, 0)                                # whole body about the hips: pitch ahead, roll, yaw
        s.dip = lambda f: 0.0                                       # hips lower, in leg lengths
        s.sq = lambda f: 1.0                                        # squash < 1 < stretch
        s.seq, s.mods, s.reach, s.hang, s.look = [], [], [], None, None
        s.drag, s.feet, s.thr = .5, (lambda f: 1.0), .05
        s.lock = lambda f: 1.0                                       # 0: feet still stay above the floor but are not held (turning on the spot)
        s.home = False
        s.solid = False
        s.curl = None                                                # {'Right': degrees a finger joint}
        s.free = False                                               # True: hands and elbows are kept out of the chest (Pepe's measures)
        s.carry = None                                               # lambda f: Matrix of what he stands on (a truck, a hen): path, looks and reaches are then told in ITS space
        s.force = []                                                 # [(from, to)]: both feet stand here whatever the clip says (landings)

    def play(s, t, smp, blend=6):
        s.seq.append((t, smp, blend))
        return s

    def gait(s, c, mirror=0.0, k=1.0):
        """A walk or run whose legs are driven by the ground really covered."""
        cyc, T = s.R.cycle(c) * k, Gu.library().acts[c].frame_range[1] / 24
        return lambda f, t0: sample(c, ((s.run[f] / cyc + mirror) % 1) * T, True)

    def world(s, f):
        x, y = s.path(f)[:2]
        return Matrix.Translation((x, y, s.ground(x, y) + s.air(f))) @ Matrix.Rotation(rad(180 - s.to(f)), 4, 'Z')

    def bake(s):
        R_, F = s.R, range(-s.pre, s.n + 1)
        s.F = list(F)
        s.run, d, q = {}, 0.0, None                                 # ground covered since the start
        for f in F:
            p = Vector(s.path(f)[:2])
            d += (p - q).length if q is not None else 0
            s.run[f], q = d, p
        s.seq.sort(key=lambda x: x[0])
        S = {}
        # 1. clips, one melting into the next
        for f in F:
            on = [x for x in s.seq if x[0] <= f] or s.seq[:1]
            cur = on[0][1](f, on[0][0])
            for t, smp, bl in on[1:]:
                cur = mix(cur, smp(f, t), (f - t + 1) / (bl + 1))
            L, h = R_.arms(cur[0]), cur[1] * R_.leg
            p, r, y = s.tilt(f)
            L['Hips'] = euler(p, r, y) @ L['Hips']
            for b, fn in s.mods:
                v = fn(f)
                if any(v):
                    L[b] = euler(*v) @ L[b]
            h = h + Vector((0, 0, -s.dip(f) * R_.leg))
            S[f] = [L, h, s.world(f)]
        # 2. eyes: the head turns to what he looks at
        if s.look:
            for f in F:
                w = s.look['w'](f) if 'w' in s.look else 1
                if w > 0:
                    L, h, M = S[f]
                    D, P = R_.fk(L, h)
                    t = M.inverted() @ Vector(s.look['at'](f)) - (P['Head'] + Vector((0, 0, .25 * R_.leg / .35)))
                    yaw = max(-62, min(62, math.degrees(math.atan2(t.x, -t.y))))
                    pit = max(-30, min(s.look.get('up', 28), math.degrees(math.atan2(t.z, math.hypot(t.x, t.y)))))
                    g = euler(-pit, 0, 0)
                    g = Quaternion((0, 0, 1), rad(yaw)) @ g
                    for b, k in (('Spine2', .28), ('Head', 1.0)):
                        D, P = R_.fk(L, h)
                        u = UP[b]
                        L[b] = D[u].inverted() @ D[b].slerp(D[b].slerp(g, k) if b == 'Spine2' else g, w)
        # 3. weight: chest and head come after the hips
        for b, fr, z, k, lim in (('Spine1', 3.4, .55, .5, 12), ('Head', 2.9, .42, .75, 20), ('LeftHand', 4, .4, .6, 30), ('RightHand', 4, .4, .6, 30)):
            k *= s.drag / .5
            st = v = lp = lv = None
            ax = Vector((0, 0, 1)) if b in ('Spine1', 'Head') else Vector((1 if b[0] == 'L' else -1, 0, 0))
            for f in F:
                L, h, M = S[f]
                D, P = R_.fk(L, h)
                Mq = M.to_quaternion()
                u = (Mq @ D[b] @ ax).normalized()
                wp = M @ P[b]
                if st is None:
                    st, v, lp, lv = u.copy(), Vector(), wp, Vector()
                nv = wp - lp
                acc, lp, lv = (nv - lv), wp, nv
                if f == -s.pre + 1:
                    acc = Vector()
                for _ in range(4):                                   # four small steps a frame
                    dt, w0 = 1 / 96, 2 * math.pi * fr
                    v += ((u - st) * w0 * w0 - v * 2 * z * w0) * dt - acc * 6
                    st += v * dt
                q = u.rotation_difference(st.normalized())
                a = math.degrees(q.angle)
                q = part(q, k * min(1, lim / max(a * k, 1e-3)))
                q = Mq.inverted() @ q @ Mq
                L[b] = D[UP[b]].inverted() @ q @ D[b]
        # 4. hanging from something: the whole body goes where the grip is
        if s.hang:
            g = s.hang
            s.gap = {}
            for f in F:
                w = g['w'](f)
                if w > 0:
                    L, h, M = S[f]
                    k = g['side']
                    D, P = R_.fk(L, h)
                    v = Vector(g['arm'])                             # the arm he hangs from, seen from his chest: up, past the brim of the hat
                    v = D['Hips'] @ Vector((v.x if k == 'Left' else -v.x, v.y, v.z)).normalized()
                    l = (R_.rest[k + 'ForeArm'] - R_.rest[k + 'Arm']).length + (R_.rest[k + 'Hand'] - R_.rest[k + 'ForeArm']).length + R_.palm[k].length
                    s._arm(L, h, M, k, M @ (P[k + 'Arm'] + v * l * .955), ease(w), g.get('dir'))
                    D, P = R_.fk(L, h)
                    d = Vector(g['at'](f)) - M @ (P[k + 'Hand'] + D[k + 'Hand'] @ R_.palm[k])
                    s.gap[f] = d.length
                    S[f][2] = Matrix.Translation(d * w) @ M
        # 5. feet
        s.steps, s.slid = [], 0.0
        s._feet(S, F)
        # 6. hands onto what they hold
        for g in s.reach:
            for f in F:
                w = g['w'](f) if 'w' in g else 1
                if w > 0:
                    L, h, M = S[f]
                    if g.get('body'):                                # at(f, J): the place hangs on his own joints as they are in this pose (a rifle at the shoulder)
                        D, P = R_.fk(L, h)
                        g['body'](f, lambda b: M @ P[b])
                    s._arm(L, h, M, g['side'], (M @ Vector(g['at'](f))) if g.get('local') else Vector(g['at'](f)), ease(w), g.get('dir'))
        if s.free:
            s._free(S, F)
        s.S = S
        s.J = {}
        for f in F:
            L, h, M = S[f]
            D, P = R_.fk(L, h)
            s.J[f] = (D, P, M)
        if os.environ.get('STEPS') and s.R.pepe:
            print('ARMS', s.arms(), flush=True)
        if os.environ.get('STEPS'):                                  # steps.sh: every footfall, for the sounds (frame, metres across, metres along, leg length)
            print('STEPS', 'pepe' if s.R.pepe else getattr(s.R.who, 'uid', '?'), round(s.R.leg, 2), ' '.join(f'{f}:{c.x:.1f}:{c.y:.1f}' for f, k, c in s.steps if 0 <= f <= s.n), flush=True)
        return s

    def _free(s, S, F):
        """Arms that would go through the body: the hand is brought out in front of the chest and back to its own side, then the elbow is swung round the line shoulder - hand until the forearm is clear. Both corrections are smoothed over the frames."""
        R_ = s.R
        u = R_.leg / .33

        def soft(o, r):
            g = [math.exp(-.5 * (i / (r * .6)) ** 2) for i in range(-r, r + 1)]
            return {f: sum(o[min(F[-1], max(F[0], f + i))] * g[i + r] for i in range(-r, r + 1)) / sum(g) for f in F}

        def deep(D, P, K, E, W):
            return max([solid(D, P, u, K.lerp(E, .75), -.02)] + [solid(D, P, u, E.lerp(W, i / 6), .03) for i in range(7)])
        for k, x in (('Left', 1), ('Right', -1)):
            X, Y = {}, {}
            for f in F:
                L, h, M = S[f]
                D, P = R_.fk(L, h)
                C = D['Spine2']
                p = P[k + 'Hand'] + D[k + 'Hand'] @ R_.palm[k]
                v = C.inverted() @ (p - P['Spine2'])
                X[f] = max(0.0, .05 * u - v.x * x) * ease((.16 * u - v.y) / (.12 * u)) * ease((.66 * u - v.z) / (.12 * u))
                p, y = p + C @ Vector((X[f] * x, 0, 0)), 0.0
                while v.y < .14 * u and y < .5 and solid(D, P, u, p + C @ Vector((0, -y, 0)), .07) > 0:
                    y += .02
                Y[f] = y
            X, Y = soft(X, 5), soft(Y, 5)
            for f in F:
                if X[f] + Y[f] > .004:
                    L, h, M = S[f]
                    D, P = R_.fk(L, h)
                    c = P[k + 'Hand'] + D[k + 'Hand'] @ R_.palm[k] + D['Spine2'] @ Vector((X[f] * x, -Y[f], 0))
                    s._arm(L, h, M, k, M @ c, 1.0, M.to_3x3() @ (D[k + 'Hand'] @ R_.palm[k]))
            A, C_ = {}, {}
            T = list(range(-150, 151, 10))
            for f in F:                                              # what every elbow angle costs; then the smoothest cheap way through all frames
                L, h, M = S[f]
                D, P = R_.fk(L, h)
                H, K, W = P[k + 'Arm'], P[k + 'ForeArm'], P[k + 'Hand']
                n = (W - H).normalized()
                C_[f] = [6 * max(0, deep(D, P, H, H + Quaternion(n, math.radians(g)) @ (K - H), W)) + abs(g) / 300 for g in T]
            B, back = C_[F[0]], {}
            for f in F[1:]:
                N, q = [], []
                for i in range(len(T)):
                    j = min(range(max(0, i - 4), min(len(T), i + 5)), key=lambda j: B[j] + .06 * (i - j) ** 2)
                    N.append(B[j] + .06 * (i - j) ** 2 + C_[f][i])
                    q.append(j)
                B, back[f] = N, q
            i = min(range(len(T)), key=lambda i: B[i])
            for f in reversed(F):
                A[f] = float(T[i])
                i = back[f][i] if f in back else i
            A = soft(A, 3)
            for f in F:
                if abs(A[f]) > .5:
                    L, h, M = S[f]
                    D, P = R_.fk(L, h)
                    q = Quaternion((P[k + 'Hand'] - P[k + 'Arm']).normalized(), math.radians(A[f]))
                    L[k + 'Arm'] = D[k + 'Shoulder'].inverted() @ q @ D[k + 'Arm']
                    L[k + 'Hand'] = (q @ D[k + 'ForeArm']).inverted() @ D[k + 'Hand']

    def _arm(s, L, h, M, k, at, w, dir_=None, soft=False):
        """Solved for a full grip, then mixed in by weight: no jump when a reach begins."""
        G_ = dict(L)
        s._arm1(G_, h, M, k, at, 1.0, dir_)
        for b in ('Shoulder', 'Arm', 'ForeArm', 'Hand'):
            L[k + b] = L[k + b].slerp(G_[k + b], w)

    def _arm1(s, L, h, M, k, at, w, dir_=None):
        R_ = s.R
        D, P = R_.fk(L, h)
        T = M.inverted() @ at
        H, K, A = P[k + 'Arm'], P[k + 'ForeArm'], P[k + 'Hand']
        a, b = (R_.rest[k + 'ForeArm'] - R_.rest[k + 'Arm']).length, (R_.rest[k + 'Hand'] - R_.rest[k + 'ForeArm']).length
        hand = D[k + 'Hand']
        if dir_:                                                   # which way the fingers point (world)
            v = M.to_quaternion().inverted() @ Vector(dir_)
        else:
            v = (T - H)
        cur = hand @ R_.palm[k]
        hand = hand.slerp(cur.rotation_difference(v) @ hand, w)
        wr = T - hand @ R_.palm[k]
        wr = A.lerp(wr, w)
        pull = ease(((wr - H).length / (a + b) - .86) / .16)
        if pull > 0:                                               # the shoulder goes along, more and more, before the arm is pulled straight
            sh = D[k + 'Shoulder']
            x = (P[k + 'Arm'] - P[k + 'Shoulder'])
            q = part(x.rotation_difference(wr - P[k + 'Shoulder']), .35 * w * pull)
            L[k + 'Shoulder'] = D['Spine2'].inverted() @ q @ sh
            D, P = R_.fk(L, h)
            H, K, A = P[k + 'Arm'], P[k + 'ForeArm'], P[k + 'Hand']
        k2, e = bend(H, K, A, wr, a, b, Vector(((.5 if k == 'Left' else -.5), .5, -.8)))
        up = (K - H).rotation_difference(k2 - H) @ D[k + 'Arm']
        A2 = k2 + (up @ D[k + 'Arm'].inverted()) @ (A - K)
        fo = (A2 - k2).rotation_difference(e - k2) @ (up @ D[k + 'Arm'].inverted()) @ D[k + 'ForeArm']
        L[k + 'Arm'] = D[k + 'Shoulder'].inverted() @ up
        L[k + 'ForeArm'] = up.inverted() @ fo
        L[k + 'Hand'] = fo.inverted() @ hand

    def _feet(s, S, F):
        R_ = s.R
        floor = {k: R_.rest[k + 'ToeBase'].z for k in SIDES}
        W, Q = {k: {} for k in SIDES}, {}
        for f in F:
            L, h, M = S[f]
            D, P = R_.fk(L, h)
            Q[f] = (D, P)
            for k in SIDES:
                W[k][f] = M @ (P[k + 'Foot'] + D[k + 'Foot'] @ R_.ball[k])
        G_ = {k: {f: s.ground(W[k][f].x, W[k][f].y) + floor[k] for f in F} for k in SIDES}
        goal = {k: {} for k in SIDES}
        thr = s.thr * R_.leg / .33
        for k in SIDES:
            on = [f for f in F if s.feet(f) * s.lock(f) > .5 and W[k][f].z - G_[k][f] < thr and (f + 1 not in W[k] or (W[k][f + 1] - W[k][f]).to_2d().length < .34 * max(.12, abs(s.run.get(f + 1, s.run[f]) - s.run[f]) + .03)) ]
            ff = {f for a_, b_ in s.force for f in range(a_, b_ + 1)}
            on = sorted(set(on) | ff)
            runs, r = [], []
            for f in on:
                if r and f != r[-1] + 1:
                    runs.append(r)
                    r = []
                r.append(f)
            if r:
                runs.append(r)
            for r in runs:
                if len(r) < 2:
                    continue
                c = sum((W[k][f] for f in r), Vector()) / len(r) if r[0] not in ff else W[k][r[len(r) * 2 // 3]].copy()
                c.z = s.ground(c.x, c.y) + floor[k]
                s.steps.append((r[0], k, c.copy()))
                for f in range(r[0] - 3, r[-1] + 5):
                    if f in W[k]:
                        w = 1 if r[0] <= f <= r[-1] else ease(1 - (r[0] - f) / 4) if f < r[0] else ease(1 - (f - r[-1]) / 5)
                        if w > goal[k].get(f, (0,))[0]:
                            goal[k][f] = (w, c)
        drop = {}
        LEG = {k: ((R_.rest[k + 'Leg'] - R_.rest[k + 'UpLeg']).length, (R_.rest[k + 'Foot'] - R_.rest[k + 'Leg']).length) for k in SIDES}
        T = {k: {} for k in SIDES}
        for f in F:
            D, P = Q[f]
            M = S[f][2]
            x = 0.0
            for k in SIDES:
                b = W[k][f].copy()
                if f in goal[k]:
                    w, c = goal[k][f]
                    b = b.lerp(c, w)
                sf = 1.0 if s.solid else s.feet(f)                   # solid: free feet (a hop on the spot) still never go under the floor
                if sf > 0 and b.z < G_[k][f]:
                    b.z += (G_[k][f] - b.z) * sf
                t = M.inverted() @ b - D[k + 'Foot'] @ R_.ball[k]
                T[k][f] = t
                if f in goal[k]:                                     # hips come down until the standing leg reaches
                    H, l = P[k + 'UpLeg'], sum(LEG[k]) * .985
                    hz = math.hypot(t.x - H.x, t.y - H.y)
                    need = H.z - (t.z + math.sqrt(max(0, l * l - hz * hz)))
                    x = max(x, need * goal[k][f][0])
            drop[f] = min(x, .45 * R_.leg)
        for f in F:
            g = [(drop.get(f + i, 0), math.exp(-(i / 1.6) ** 2)) for i in range(-4, 5)]
            S[f][1] = S[f][1] - Vector((0, 0, sum(a * b for a, b in g) / sum(b for a, b in g)))
            L, h, M = S[f]
            D, P = R_.fk(L, h)
            for k in SIDES:
                H, K, A = P[k + 'UpLeg'], P[k + 'Leg'], P[k + 'Foot']
                t = T[k][f]
                if (t - A).length < 1e-4:
                    continue
                k2, e = bend(H, K, A, t, *LEG[k], Vector(((.35 if k == 'Left' else -.35), -1, .1)))
                th = (K - H).rotation_difference(k2 - H)
                up = th @ D[k + 'UpLeg']
                A2 = k2 + th @ (A - K)
                lo = (A2 - k2).rotation_difference(e - k2) @ th @ D[k + 'Leg']
                L[k + 'UpLeg'] = D['Hips'].inverted() @ up
                L[k + 'Leg'] = up.inverted() @ lo
                L[k + 'Foot'] = lo.inverted() @ D[k + 'Foot']
        s.steps.sort(key=lambda x: x[0])
        s.goal = goal

    # ------------------------------------------------------------------------------------------------ on the set
    def _set(s, f):
        f = min(max(int(round(f)), s.F[0]), s.F[-1])
        L, h, M = s.S[f]
        R_, A_ = s.R, s.R.arm
        D = {R_.nm[b]: R_.Xq.inverted() @ q @ R_.Xq for b, q in s.J[f][0].items() if b in R_.nm}
        for pb in A_.pose.bones:
            u = R_.par[pb.name]
            dp = D.get(u, I_) if u else I_
            r = R_.r[pb.name]
            pb.rotation_mode = 'QUATERNION'
            d = D.get(pb.name)
            if d is None and s.curl and pb.name[:-1].endswith(('_01_', '_02_', '_03_')) and not pb.name.startswith('thumb'):      # mannequin fingers: closed round a hilt
                q_ = s.curl.get('Left' if pb.name.endswith('l') else 'Right', 0)
                d = D[pb.name] = dp @ Quaternion((0, 1, 0), rad(q_ if pb.name.endswith('l') else -q_))
            if d is None and s.curl and 'L_anke' in A_.pose.bones and pb.name[:1] in 'LR' and pb.name[2:-1] in ('point', 'middle', 'ring', 'pink', 'thumb'):      # the hooded ones' fingers
                k_ = 'Left' if pb.name[0] == 'L' else 'Right'
                u_ = (R_.rest[k_ + 'Hand'] - R_.rest[k_ + 'ForeArm']).normalized()
                ax_ = u_.cross(Vector((-1 if k_ == 'Left' else 1, 0, 0))).normalized()
                d = D[pb.name] = dp @ Quaternion(ax_, rad(s.curl.get(k_, 0) * (.35 if 'thumb' in pb.name else .9)))
            if d is None:
                d = D[pb.name] = dp
            pb.rotation_quaternion = (dp @ r).inverted() @ (d @ r)
            pb.location, pb.scale = (0, 0, 0), (1, 1, 1)
            if pb.name == R_.nm['Hips']:
                pb.location = (dp @ r).inverted() @ (R_.Xq.inverted() @ h / R_.Xs)
        g = s.sq(f)
        Z = Matrix.Diagonal((1 / math.sqrt(g), 1 / math.sqrt(g), g, 1))
        if R_.pepe:
            R_.who.t.lean.rotation_euler = (0, 0, 0)
        R_.root.matrix_world = (s.carry(f) @ M if s.carry else M) @ Z

    def show(s, f, face=None):
        for g in Gu.GUESTS:
            g.sleep(True)
        s._set(f)
        if face and s.R.pepe:
            s.R.who.t.face(face)
        for g in Gu.GUESTS:
            g.sleep(False)

    def _c(s, f):
        return s.carry(f) if s.carry and not s.home else Matrix.Identity(4)

    def joint(s, b, f):
        f = min(max(int(round(f)), s.F[0]), s.F[-1])
        D, P, M = s.J[f]
        return s._c(f) @ M @ P[b]

    def hand(s, k, f):
        f = min(max(int(round(f)), s.F[0]), s.F[-1])
        D, P, M = s.J[f]
        return s._c(f) @ M @ (P[k + 'Hand'] + D[k + 'Hand'] @ s.R.palm[k])

    def ball(s, k, f):
        D, P, M = s.J[min(max(int(round(f)), s.F[0]), s.F[-1])]
        return s._c(f) @ M @ (P[k + 'Foot'] + D[k + 'Foot'] @ s.R.ball[k])

    def arms(s):
        """Arms that go through the body or the head (Pepe) -> {side: 'worst depth @ frame (frames)'}."""
        R_, o = s.R, {}
        u = R_.leg / .33
        for k in SIDES:
            bad = []
            for f in [f for f in s.F if 0 <= f < s.n]:
                D, P, M = s.J[f]
                e, w = P[k + 'ForeArm'], P[k + 'Hand'] + D[k + 'Hand'] @ R_.palm[k]
                d = max(solid(D, P, u, e.lerp(w, i / 6)) for i in range(7))
                if d > .12:
                    bad.append((d, f))
            if bad:
                o[k] = 'in %.2f@%d (%d)' % (*max(bad), len(bad))
        return o

    def report(s, name=''):
        """What the eye would catch: sliding feet, jumps in the motion, feet under the floor, hands off their target."""
        s.home = True                                                # judged in the space he moves in
        out, F = [], [f for f in s.F if f >= 0]
        sl = [((s.ball(k, f + 1) - s.ball(k, f)).length, f, k) for k in SIDES for f in F[:-1] if s.goal[k].get(f, (0,))[0] >= 1 and s.goal[k].get(f + 1, (0,))[0] >= 1]
        out.append('slide %.3f at %s' % max(sl)[:2] if sl else 'no steps')
        und = min((s.ball(k, f).z - s.ground(*s.ball(k, f)[:2]) - s.R.rest[k + 'ToeBase'].z, f) for k in SIDES for f in F)
        out.append('lowest foot %.3f at %d' % und)
        jk = []
        for b in ('Hips', 'Head', 'LeftHand', 'RightHand', 'LeftFoot', 'RightFoot', 'LeftForeArm', 'RightForeArm'):
            P = np.array([s.joint(b, f) - (s.joint('Hips', f) if b != 'Hips' else Vector()) for f in s.F])       # limbs against the hips: a landing is no fault
            a = np.linalg.norm(np.diff(P, 3, axis=0), axis=1)        # third difference: a pop, not a fast move
            i = [j for j in range(len(a)) if s.F[j] >= -1]
            j = max(i, key=lambda j: a[j])
            jk.append((round(float(a[j]), 3), b, s.F[j] + 2))
        out.append('jolts ' + ' '.join(f'{b}:{v}@{f}' for v, b, f in sorted(jk, reverse=True)[:4]))
        for g in s.reach + ([s.hang] if s.hang else []):
            d = [((s.hand(g['side'], f) - ((s.J[f][2] @ Vector(g['at'](f))) if g.get('local') else Vector(g['at'](f)))).length, f) for f in F if g['w'](f) >= 1]
            if d:
                out.append(f'{g["side"]} hand off %.3f at %d' % max(d))
        out.append('steps ' + ' '.join(f'{f}{k[0]}' for f, k, c in s.steps if f >= 0))
        s.home = False
        return f'ACT {name}: ' + '; '.join(out)


# ------------------------------------------------------------------------------------------------ small helpers for shots
def fistkey(P):
    """Closed hands as a shape key, before the pen's copy is made, so hands can open and close in a shot. P.grip(side, 0..1)."""
    import hands
    o = P.t.o
    me = o.data
    n = len(me.vertices)
    co = np.empty(n * 3)
    me.vertices.foreach_get('co', co)
    if not me.shape_keys:
        o.shape_key_add(name='Basis')
    for k, x in (('Left', 1), ('Right', -1)):
        sk = o.shape_key_add(name='fist' + k)
        sk.data.foreach_set('co', hands.curl(co.reshape(-1, 3), 'pepe', x, 1.0).ravel())


def grip(P, side, v):
    for o in bpy.data.objects:
        if o.type == 'MESH' and o.data.shape_keys and 'fist' + side in o.data.shape_keys.key_blocks:
            o.data.shape_keys.key_blocks['fist' + side].value = v


def arc(t0, t1, h):
    """Height of a jump between two frames: a true thrown curve."""
    return lambda f: 4 * h * (f - t0) * (t1 - f) / (t1 - t0) ** 2 if t0 < f < t1 else 0.0


def keys(*K):
    """Eased curve through (frame, value) keys: monotone cubic, no overshoot, no corners."""
    T, V = np.array([k[0] for k in K], float), np.array([k[1] for k in K], float)
    h, d = np.diff(T), np.diff(V) / np.diff(T)
    m = np.zeros(len(T))
    for i in range(1, len(T) - 1):
        m[i] = 0 if d[i - 1] * d[i] <= 0 else 2 * d[i - 1] * d[i] / (d[i - 1] + d[i])
    m[0], m[-1] = d[0], d[-1]

    def g(f):
        if f <= T[0]:
            return float(V[0] + m[0] * (f - T[0]) if abs(m[0]) > 1e-9 and g.on else V[0])
        if f >= T[-1]:
            return float(V[-1] + m[-1] * (f - T[-1]) if g.on else V[-1])
        i = int(np.searchsorted(T, f) - 1)
        x = (f - T[i]) / h[i]
        return float((2 * x ** 3 - 3 * x * x + 1) * V[i] + (x ** 3 - 2 * x * x + x) * h[i] * m[i] + (3 * x * x - 2 * x ** 3) * V[i + 1] + (x ** 3 - x * x) * h[i] * m[i + 1])
    g.on = False
    return g


def onward(*K):
    """Like keys, but keeps going at the first and last speed outside the keys (for paths)."""
    g = keys(*K)
    g.on = True
    return g
