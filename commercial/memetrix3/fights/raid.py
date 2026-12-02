"""The raid (sequence 1, 0:28-0:44 of the film), Server Farm, ~9 s of action. Anon and Michi vs the Liquidators.

The humans' blows are choreographed with choreo (mocap moves, footwork, solve); then each bot is placed by
`bots.meet` so that its skin meets the fist or foot exactly on the strike frame, and it bursts into shards.
Beats (SCRIPT.md, FIGHT CHOREOGRAPHY / Raid): duck under a swipe, uppercut and hook; a front kick; Michi high-kicks a
swooping bird and jump-kicks another (slow motion in the edit); a spin kick into the crawling shark.

build() -> dict(fighters, t1, solve, post)   post(fighters) adds the bots after the fighters are baked.
Coordinates are the farm's (sets3.build_server_farm at the origin): the open floor between the rack ends (x -3.4)
and the camp corner, the bots come up the south aisle and round the rack ends.
"""
import math
import bpy
from mathutils import Vector
import choreo
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

ANON_AT, MICHI_AT = (-0.7, -1.3), (1.7, -0.1)
T0 = 3.0            # the shutter bursts at 0; the bots need ~3 s to run in from it
SHUTTER = (-11.3, -4.8)
HATCH = (6.0, -5.5)
ROUTES = {          # run-in paths from the burst shutter (bots appear there), by beat label prefix
    'bear1': [SHUTTER, (-9.2, -6.5), (-3.2, -6.6)],
    'bear2': [SHUTTER, (-9.2, -3.0), (-3.1, -3.0)],
    'bear3': [SHUTTER, (-9.2, -6.5), (1.5, -6.6)],
    'shark': [SHUTTER, (-9.2, 0.0), (-3.1, 0.0)],
    'bird1': [SHUTTER, (-7.0, -2.5), (-3.0, 2.0)],          # (bears now: they run in and pounce)
    'bird2': [SHUTTER, (-6.0, -5.5), (2.0, -4.0)],
}
BEATS = []
SIZE = {'003_Hexabear_Art': 1.25, '011_Rectashark_Art': 0.75, '026_Tribird_Art': 0.6}          # (fighter name, segment, limb, bot model, start, arc, label)


def face(frm, to):
    return choreo.dir_yaw(Vector((to[0] - frm[0], to[1] - frm[1], 0)))


def build():
    bpy.ops.wm.open_mainfile(filepath='/root/mx_work/chars.blend')
    sc = bpy.context.scene
    keep = [bpy.data.objects['zcat_rig'], bpy.data.objects['michi_rig']]
    for ob in list(sc.objects):
        if ob not in keep and ob.parent not in keep:
            bpy.data.objects.remove(ob)
    for a in keep:
        a.animation_data_clear()
    A = choreo.Fighter(keep[0], 'anon')
    M = choreo.Fighter(keep[1], 'michi')
    BEATS.clear()
    # --- Anon: bear 1 from the south aisle, bear 2 round the rack ends, bear 3 from the south, the shark from the north
    b1, b2, b3, sh = (-2.4, -6.6), (-2.8, -2.2), (3.0, -2.2), (-2.6, 1.6)
    A.play(T0 + 0.0, 'guard', at=ANON_AT, face=face(ANON_AT, b1))
    A.play(T0 + 0.55, 'duck_under', face=face(ANON_AT, b1))
    s = A.play(T0 + 1.35, 'uppercut', face=face(ANON_AT, b1))
    BEATS.append(('anon', s, 'RightHand', '003_Hexabear_Art', b1, 0.0, 'bear1 uppercut'))
    s = A.play(T0 + 2.35, 'hook', face=face(ANON_AT, b2))
    BEATS.append(('anon', s, 'RightHand', '003_Hexabear_Art', b2, 0.0, 'bear2 hook'))
    A.then('bounce')
    s = A.play(T0 + 3.7, 'front_kick', face=face(ANON_AT, b3))
    BEATS.append(('anon', s, 'RightFoot', 'CART', b3, 0.0, 'bear3 cart kick'))
    s = A.play(T0 + 5.4, 'spin_kick', face=face(ANON_AT, sh))
    BEATS.append(('anon', s, 'LeftFoot', '011_Rectashark_Art', sh, 0.0, 'shark spin kick'))
    A.then('guard')
    # --- Michi: wakes into a guard, a bird swoops from the north-west, high kick; side flip; a jump kick at the second
    bd1, bd2 = (-1.8, 3.2, 0.0), (4.6, 3.4, 0.0)       # pouncing bears (were diving birds)
    M.play(T0 + 0.0, 'guard', at=MICHI_AT, face=face(MICHI_AT, bd1))
    s = M.play(T0 + 1.8, 'high_kick', face=face(MICHI_AT, bd1))
    BEATS.append(('michi', s, 'RightFoot', '026_Tribird_Art', bd1, 0.8, 'bird1 high kick'))
    M.then('side_flip')
    s = M.play(T0 + 4.4, 'jump_kick', face=face(MICHI_AT, bd2))
    BEATS.append(('michi', s, 'LeftFoot', '026_Tribird_Art', bd2, 0.6, 'bird2 jump kick'))
    M.then('guard')
    # the racks go up: both run for the floor hatch (sets3: hatch at (6.0, -5.5)), toward the closing camera
    for F, t_run in ((A, T0 + 9.1), (M, T0 + 9.3)):
        here = F.where(t_run)[1]
        F.play(t_run, 'run', face=face((here.x, here.y), HATCH))
        for _ in range(4):
            F.then('run', blend=0.12)
    return dict(fighters=[A, M], t1=T0 + 14.0, post=post,
                solve=dict(radius={'anon': 0.3, 'michi': 0.28}, head_r={'anon': 0.24, 'michi': 0.22}))


def post(fighters, coll=None, report=True):
    """After the fighters are solved and baked: one Liquidator per beat, meeting the blow, shattering on contact."""
    import bots
    by = {F.name: F for F in fighters}
    out = []
    obstacles = []
    order = sorted(enumerate(BEATS), key=lambda kb: kb[1][3] != 'CART')     # the cart first: an obstacle for all
    for k, (fn, seg, limb, model, start, arc, label) in order:
        F = by[fn]
        fr = int(round(choreo.strike_time(seg) * 30)) + 1      # baked actions are keyed at frame = t*30 + 1
        tip = choreo.tip_world(F.arm, limb, fr)
        start3 = Vector((start[0], start[1], start[2] if len(start) > 2 else 0.0))
        body = [o for o in F.arm.children_recursive if o.type == 'MESH' and not o.hide_render]
        if model == 'CART':
            hip = F.arm.matrix_world @ F.arm.pose.bones[choreo.PRE + 'Hips'].head
            cart, cmeshes, hit_fr, far, d = kick_cart(tip, hip, fr, coll)
            out.append(('tool cart kicked', fr, tip, cart, None, None))
            obstacles.extend(cmeshes)
            fr, tip, body, model, label = hit_fr, far, cmeshes, '003_Hexabear_Art', label + ' (cart hits bear)'
            start3 = Vector((far.x, far.y, 0)) + d * 4.0          # charging straight down the cart's line
            anywhere = True
        else:
            anywhere = False
        arm, mesh = bots.import_bot(model, tuple(start3), 0.0, height=SIZE[model], coll=coll)
        root = arm
        while root.parent is not None:
            root = root.parent
        b = bots.Bot(arm, model, seed=k)
        t_hit = fr / 30.0
        b.cycle(0.0, t_hit, 'fly' if arc else 'run', 1.3)
        b.lunge(t_hit - 0.05)
        b.bake(0.0, t_hit + 0.2)
        sh = bots.meet(root, mesh, tip, fr, start3, arc=arc, seed=k, power=3.5 if arc else 4.5, others=body + [o for o in obstacles if o not in body],
                       via=ROUTES.get(label.split()[0]), speed=6.0 if arc else 4.2)
        if report:
            print('BEAT %-18s frame %3d tip (%.2f %.2f %.2f) first contact %.3f m from the tip%s' % (
                label, fr, tip.x, tip.y, tip.z, bots.meet.last_gap,
                '' if (anywhere or bots.meet.last_gap < 0.15) else '   CHOREOGRAPHY ERROR: the body is touched first'))
        out.append((label, fr, tip, root, mesh, sh))
    return out


CRANE_RELEASE = T0 + 7.2            # Mensa pulls the pendant: the crane lets the pallet go (falls ~0.9 s)
CRANE_BOTS = [('003_Hexabear_Art', (-1.0, -0.15), 1.0), ('003_Hexabear_Art', (-1.75, 0.35), 1.0),
              ('003_Hexabear_Art', (-0.3, 0.45), 1.0)]
CRANE_ROUTE = [SHUTTER, (-9.2, 0.0), (-3.1, 0.0)]


def crane_drop(info, fighters, coll=None, report=True):
    """Three bears regroup under the hanging pallet; the crane drops it on them (needs the set: sets3 info)."""
    import bots
    import sets3
    release = int(round(CRANE_RELEASE * 30)) + 1
    impact = sets3.drop_pallet(info, release)
    target = fighters[0].arm.matrix_world @ fighters[0].arm.pose.bones[choreo.PRE + 'Hips'].head
    out = []
    for k, (model, pos, h) in enumerate(CRANE_BOTS):
        arm, mesh = bots.import_bot(model, (pos[0], pos[1], 0.0), 0.0, height=h, coll=coll)
        root = arm
        while root.parent is not None:
            root = root.parent
        b = bots.Bot(arm, model, seed=20 + k)
        arrive = impact - 10 - 8 * k
        b.cycle(0.0, arrive / 30.0, 'run', 1.3)
        b.cycle(arrive / 30.0, impact / 30.0 + 0.3, 'idle', 1.0)
        b.lunge(impact / 30.0 - 0.15)
        b.bake(0.0, impact / 30.0 + 0.4)
        lane = (k - 1) * 0.6                      # separate lanes down the 2 m aisle
        route = [CRANE_ROUTE[0], (CRANE_ROUTE[1][0], CRANE_ROUTE[1][1] + lane), (CRANE_ROUTE[2][0], CRANE_ROUTE[2][1] + lane)]
        bots.run_to(root, mesh, route, pos, arrive, impact, face_to=(target.x, target.y))
        away = Vector((pos[0], pos[1], 0)) - Vector((info['pallet'].x, info['pallet'].y, 0))
        away = away.normalized() if away.length > 0.05 else Vector((0, 1, 0))
        sh = bots.shatter(mesh, impact, Vector((pos[0], pos[1], 0.9)), away + Vector((0, 0, 0.6)), power=3.0,
                          seed=30 + k)
        out.append(('crane bot %d' % k, impact, root, mesh, sh))
        if report:
            print('CRANE bot %d arrives %d, crushed at %d, shards %d' % (k, arrive, impact, len(sh)))
    return impact, out


def kick_cart(tip, hip, fr, coll=None, v0=4.2, decel=3.0, hit_after=12, fps=30):
    """The Poly Haven tool cart, standing so its near side is exactly at the kicking foot on frame fr; the kick
    sends it rolling along the kick direction (decelerating, a little yaw wobble) into the bear `hit_after`
    frames later, where it bounces back and stops. Returns (root, meshes, impact frame, far-side contact point)."""
    import sets3
    d = Vector((tip.x - hip.x, tip.y - hip.y, 0)).normalized()
    yaw = math.atan2(d.y, d.x)
    root = sets3.import_ph('tool_cart', (0, 0, 0), rot=(0, 0, yaw), c=coll)
    meshes = [o for o in root.children_recursive if o.type == 'MESH']
    bpy.context.view_layer.update()
    pts = [o.matrix_world @ Vector(c) for o in meshes for c in o.bound_box]
    near = min(p.dot(d) for p in pts)
    far = max(p.dot(d) for p in pts)
    zmin = min(p.z for p in pts)
    side = Vector((-d.y, d.x, 0))
    mid = sum((p.dot(side) for p in pts)) / len(pts)
    p0 = Vector((0, 0, 0)) + d * (tip.dot(d) - near) + side * (tip.dot(side) - mid) - Vector((0, 0, zmin))
    depth = far - near
    x, v = 0.0, v0
    for f in range(0, fr + 1):
        root.location = p0
        root.keyframe_insert('location', frame=f)
    f = fr
    hit_x = None
    while f < fr + 60:
        f += 1
        if f == fr + hit_after + 1:
            v = -0.3 * v                      # the frame after contact: the bear stops it dead, knocks it back
        v = v - math.copysign(decel / fps, v) if abs(v) > decel / fps else 0.0
        x += v / fps
        if f == fr + hit_after:
            hit_x = x
        root.location = p0 + d * x
        root.rotation_euler.z = yaw + 0.08 * math.sin((f - fr) * 0.5) * math.exp(-(f - fr) / 15)
        root.keyframe_insert('location', frame=f)
        root.keyframe_insert('rotation_euler', frame=f)
    hit_fr = fr + hit_after
    bpy.context.scene.frame_set(hit_fr)
    farp = Vector((tip.x, tip.y, 0.5)) + d * (hit_x + depth)
    return root, meshes, hit_fr, farp, d
