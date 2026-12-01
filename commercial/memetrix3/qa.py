"""Animation QA for THE MEMETRIX III fights: measures what will actually render, frame by frame.

Run after the fighters' actions are baked and assigned (the scene is evaluated with frame_set, so this sees exactly
the final bone transforms and skinned meshes):

    import qa
    report = qa.check(fighters, f0, f1)           # list of (frame, fighter, problem, value)
    qa.summary(report)

Checks
  facing    the chest points more than 70 deg away from the opponent while not attacking / reacting
  pop       a bone turns more than 35 deg, or the hips move more than 0.25 m, in one frame
  floor     a skinned vertex is more than 3 cm below the floor
  float     both feet more than 12 cm above the floor for > 0.4 s outside jumps, flips and falls
  knee      a knee or elbow bends the wrong way (hyperextended by more than 12 deg)
  overlap   skinned vertices of one fighter more than 2.5 cm inside the other's body (mesh test, closed bodies)
  slide     a planted foot slides more than 4 cm in one frame
"""
import math
from mathutils import Vector

PRE = 'mixamorig:'
AIR_MOVES = ('jump_kick', 'flying_kick', 'spin_kick', 'jump_spin_kick', 'kickflip', 'side_flip', 'backflip',
             'cartwheel_flip', 'dive_roll', 'fall_back', 'fall_face', 'flip_fall', 'twist_fall', 'getup_back',
             'getup_face', 'duck', 'duck_under')


def _coords(me, mw):
    import numpy as np
    n = len(me.vertices)
    a = np.empty(n * 3, dtype=np.float64)
    me.vertices.foreach_get('co', a)
    a = a.reshape(n, 3)
    M = np.array(mw)
    return a @ M[:3, :3].T + M[:3, 3]


def _seg_move(F, t):
    live = [s for s in F.segs if s.t <= t]
    return live[-1] if live else None


def _world(F):
    arm = F.arm
    mw = arm.matrix_world
    out = {}
    for pb in arm.pose.bones:
        out[pb.name] = (mw @ pb.head, mw @ pb.tail, (mw.to_3x3() @ pb.matrix.to_3x3()))
    return out


def _chest_dir(F, w):
    """Horizontal forward of the chest: perpendicular to the shoulder line (left->right x up)."""
    l, r = w.get(PRE + 'LeftArm'), w.get(PRE + 'RightArm')
    if not l or not r:
        return None
    side = r[0] - l[0]
    f = Vector((0, 0, 1)).cross(side)          # right-handed: up x (left->right) = forward? sign checked below
    f = Vector((f.x, f.y, 0))
    if f.length < 1e-5:
        return None
    f.normalize()
    # characters face -Y at rest with their left at +X: left->right = -X, up x -X = -Y. Good: forward.
    return f


def _bend(a, b, c, fwd):
    """Signed bend at b (deg): positive = bends the natural way for a knee (shin goes back)."""
    u, v = (b - a), (c - b)
    if u.length < 1e-6 or v.length < 1e-6:
        return 0.0
    ang = math.degrees(u.angle(v))
    side = u.cross(v)
    return ang, side


def mesh_inside_count(A, B, dg, max_depth=0.25, thresh=0.025, every=4):
    """How many of A's skinned vertices are more than `thresh` inside B (B treated as closed: a vertex is
    inside when rays up and down along +-Z both hit B an odd number of times)."""
    from mathutils.bvhtree import BVHTree
    verts, polys = [], []
    for ob in B.arm.children_recursive:
        if ob.type != 'MESH' or ob.hide_render:
            continue
        ev = ob.evaluated_get(dg)
        me = ev.to_mesh()
        base = len(verts)
        verts.extend([ob.matrix_world @ v.co for v in me.vertices])
        polys.extend([[base + i for i in p.vertices] for p in me.polygons])
        ev.to_mesh_clear()
    if not verts:
        return 0, 0.0
    bvh = BVHTree.FromPolygons(verts, polys)
    lo = Vector((min(v.x for v in verts), min(v.y for v in verts), min(v.z for v in verts)))
    hi = Vector((max(v.x for v in verts), max(v.y for v in verts), max(v.z for v in verts)))
    n, deepest = 0, 0.0
    for ob in A.arm.children_recursive:
        if ob.type != 'MESH' or ob.hide_render:
            continue
        ev = ob.evaluated_get(dg)
        me = ev.to_mesh()
        mw = ob.matrix_world
        for row in _coords(me, mw)[::every]:
            p = Vector(row)
            if not (lo.x <= p.x <= hi.x and lo.y <= p.y <= hi.y and lo.z <= p.z <= hi.z):
                continue
            near = bvh.find_nearest(p, max_depth)
            if near[0] is None or near[3] < thresh:
                continue
            # parity along +X and -X
            inside = True
            for d in (Vector((1, 0, 0)), Vector((-1, 0, 0))):
                k, q = 0, p.copy()
                while True:
                    hit = bvh.ray_cast(q + d * 1e-4, d, 3.0)
                    if hit[0] is None:
                        break
                    k += 1
                    q = hit[0]
                    if k > 20:
                        break
                if k % 2 == 0:
                    inside = False
                    break
            if inside:
                n += 1
                deepest = max(deepest, near[3])
        ev.to_mesh_clear()
    return n, deepest


LEVELS = {   # pass 1 is the normal bar, later passes are stricter
    1: dict(facing=70, pop=25, hips=0.25, floor=-0.03, slide=0.04, overlap_n=3, overlap_t=0.025),
    2: dict(facing=60, pop=22, hips=0.2, floor=-0.025, slide=0.035, overlap_n=2, overlap_t=0.02),
    3: dict(facing=55, pop=20, hips=0.18, floor=-0.02, slide=0.03, overlap_n=1, overlap_t=0.015),
}


def check(fighters, f0, f1, mesh=True, mesh_every=2, level=1):
    L = LEVELS[min(3, max(1, level))]
    import bpy
    sc = bpy.context.scene
    rep = []
    prev = {}
    feet_prev = {}
    air_run = {F.name: 0 for F in fighters}
    speed_hist = {}
    for fr in range(f0, f1 + 1):
        sc.frame_set(fr)
        t = (fr - 1) / 30.0
        W = {F.name: _world(F) for F in fighters}
        for F in fighters:
            w = W[F.name]
            seg = _seg_move(F, t)
            mv = seg.c.move if seg else ''
            attacking = seg is not None and getattr(seg, 'is_attack', False)
            reacting = (mv in AIR_MOVES and not mv.startswith('duck')) or any(0 <= t - h['t'] < 0.6 for h in F.hits)
            # facing
            op = getattr(F, 'opponent', None)
            if op is not None and not attacking and not reacting:
                f = _chest_dir(F, w)
                me, them = w[PRE + 'Hips'][0], W[op.name][PRE + 'Hips'][0]
                to = Vector((them.x - me.x, them.y - me.y, 0))
                if f is not None and to.length > 0.2:
                    ang = math.degrees(f.angle(to.normalized()))
                    if ang > L['facing']:
                        rep.append((fr, F.name, 'facing', round(ang), mv))
            # pops: a bone's turn this frame far above the average of its neighbours' (a spike, not a fast punch)
            if F.name in prev:
                pw = prev[F.name]
                hj = (w[PRE + 'Hips'][0] - pw[PRE + 'Hips'][0]).length
                if hj > L['hips']:
                    rep.append((fr, F.name, 'pop-hips', round(hj, 2), mv))
                spd = {}
                for bn, (h, tl, m) in w.items():
                    if bn in pw:
                        q = m.to_quaternion().rotation_difference(pw[bn][2].to_quaternion())
                        spd[bn] = math.degrees(min(q.angle, 2 * math.pi - q.angle))
                hist = speed_hist.setdefault(F.name, [])
                hist.append((fr, spd, mv))
                if len(hist) >= 3:
                    (fa, sa, _), (fb, sb, mvb), (fc, sc_, _) = hist[-3:]
                    worst = (0.0, '')
                    for bn, v in sb.items():
                        spike = v - 0.5 * (sa.get(bn, v) + sc_.get(bn, v))
                        if spike > worst[0]:
                            worst = (spike, bn[len(PRE):])
                    if worst[0] > L['pop']:
                        rep.append((fb, F.name, 'pop-' + worst[1], round(worst[0]), mvb))
            prev[F.name] = w
            # knees / elbows bending the wrong way
            fwd = _chest_dir(F, w)
            # the test compares the knee with the chest's forward direction: meaningless with the body sideways or
            # inverted (flips, cartwheels, falls), so only upright (same criterion as choreo's foot contact)
            ax = (w[PRE + 'Spine2'][0] - w[PRE + 'Hips'][0]) if PRE + 'Spine2' in w and PRE + 'Hips' in w else None
            upright = ax is None or ax.length < 1e-6 or ax.normalized().z > 0.64
            for sd in ('Left', 'Right'):
                a, b, c = (w.get(PRE + sd + n) for n in ('UpLeg', 'Leg', 'Foot'))
                if a and b and c and fwd is not None and upright:
                    thigh, shin = b[0] - a[0], c[0] - b[0]
                    # knee bends the natural way when the shin swings back relative to the thigh
                    bend = math.degrees(thigh.angle(shin)) if thigh.length > 1e-5 and shin.length > 1e-5 else 0
                    hip_fwd = w[PRE + 'Hips'][2] @ Vector((0, 0, 1))
                    sgn = thigh.cross(shin).dot(Vector((0, 0, 1)).cross(fwd))
                    if bend > 12 and sgn < 0 and shin.length > 0.1:   # stubby legs (the cat) have no clear knee          # thigh x shin points to the character's left when natural
                        rep.append((fr, F.name, 'knee-' + sd, round(bend), mv))
            # feet: floating
            feet = [w.get(PRE + sd + 'ToeBase') or w.get(PRE + sd + 'Foot') for sd in ('Left', 'Right')]
            if all(feet):
                low = min(min(fp[0].z, fp[1].z) for fp in feet)
                if low > 0.12 and mv not in AIR_MOVES and not reacting:
                    air_run[F.name] += 1
                    if air_run[F.name] == 12:
                        rep.append((fr, F.name, 'float', round(low, 2)))
                else:
                    air_run[F.name] = 0
                # sliding planted feet
                for sd, fp in zip(('L', 'R'), feet):
                    key = (F.name, sd)
                    fb = F.arm.data.bones.get(PRE + ('Left' if sd == 'L' else 'Right') + 'ToeBase') or \
                        F.arm.data.bones.get(PRE + ('Left' if sd == 'L' else 'Right') + 'Foot')
                    zr = fb.head_local.z + 0.02          # planted: within 2 cm of this rig's own standing height
                    if key in feet_prev and fp[0].z < zr and feet_prev[key].z < zr:
                        d = (fp[0].to_2d() - feet_prev[key].to_2d()).length
                        if d > L['slide'] and not reacting:
                            rep.append((fr, F.name, 'slide-' + sd, round(d, 3), mv))
                    feet_prev[key] = fp[0].copy()
        if mesh and (fr - f0) % mesh_every == 0:
            dg = bpy.context.evaluated_depsgraph_get()
            for F in fighters:
                # the feet (sole vertices of shoes / paws) must not sink; tails and hems may brush the floor
                import choreo as _ch
                mats = {pb.name: pb.matrix for pb in F.arm.pose.bones}
                sole = _ch.sole_samples(F.arm)
                mw = F.arm.matrix_world
                lowest = min(((mw @ (mats[bn] @ q)).z for bn, q in sole if bn in mats), default=9.0)
                seg_ = _seg_move(F, (fr - 1) / 30.0)
                if lowest < L['floor'] and not (seg_ and seg_.c.move in AIR_MOVES):
                    rep.append((fr, F.name, 'floor', round(lowest, 3)))
            for i, A in enumerate(fighters):
                for B in fighters[i + 1:]:
                    if (W[A.name][PRE + 'Hips'][0] - W[B.name][PRE + 'Hips'][0]).length > 2.2:
                        continue
                    n1, d1 = mesh_inside_count(A, B, dg, thresh=L['overlap_t'])
                    n2, d2 = mesh_inside_count(B, A, dg, thresh=L['overlap_t'])
                    if n1 + n2 > L['overlap_n']:
                        rep.append((fr, A.name + '/' + B.name, 'overlap', (n1 + n2, round(max(d1, d2), 3))))
    return rep


def summary(rep, show=40):
    from collections import Counter
    c = Counter((r[1], r[2].split('-')[0]) for r in rep)
    print('QA SUMMARY', dict(c))
    for r in rep[:show]:
        print('QA', r)
    return c
