"""The stair fight at the Neon Shrine (sequence 3, film 1:36-1:46): a short brutal montage in rain and neon.

The plaza at the stair head is world z = 0 (flat: choreo's grounding and the review's floor checks hold); the stair
falls away towards -y from its top edge at y = -42 (rise 0.18, run 0.32: z = (y + 42) * 0.5625 below it). The bears
come up the stair and fan out across the plaza.

Beats (SCRIPT.md 3):
  - Giga (x1.6, 2.7 m) fights like a mountain: a haymaker meets the first bear at the stair head and sends it
    tumbling down forty steps (tumble(): a keyed head-over-heels fall, bouncing off the steps);
  - Moodeng (the baby hippo) charges a second bear and clamps onto its shin; it shakes, he won't let go, until Giga's
    cross shatters it and Moodeng drops off;
  - Michi and Anon back to back further along the plaza (in the edit: silhouettes against the giant hologram),
    alternating strikes; Anon's front kick fells the last one.

build() -> dict(fighters, t1, solve, post)
"""
import math
import os
import sys

import bpy
from mathutils import Euler, Vector

import choreo

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

TOP_Y = -42.0
GIGA_AT = (0.0, -40.3)
ANON_AT, MICHI_AT = (-6.3, -36.6), (-4.7, -36.6)      # back to back: Anon faces west (-x), Michi east (+x)
MOODENG_FROM = (-2.6, -35.0)
T_BITE, T_CROSS = 3.3, 5.6
BEATS = []                                             # (fighter, seg, limb, start, via, label)
SPECIAL = {}


def stair_z(y):
    return min(0.0, (y - TOP_Y) * 0.5625)


def on_stair(x, y):
    return (x, y, stair_z(y))


def face(frm, to):
    return choreo.dir_yaw(Vector((to[0] - frm[0], to[1] - frm[1], 0)))


def build():
    bpy.ops.wm.open_mainfile(filepath='/root/mx_work/chars.blend')
    sc = bpy.context.scene
    names = ('zcat_rig', 'michi_rig', 'giga_rig', 'moodeng_rig')
    keep = [bpy.data.objects[n] for n in names]
    for ob in list(sc.objects):
        if ob not in keep and ob.parent not in keep:
            bpy.data.objects.remove(ob)
    for a in keep:
        a.animation_data_clear()
    anon, michi, giga, moodeng = keep
    # Giga x1.6, applied into the rig and mesh data (choreo works in armature space: an object scale would also
    # scale his placement)
    giga.scale = giga.scale * 1.6
    for o in bpy.context.selected_objects:
        o.select_set(False)
    for o in [giga] + [c for c in giga.children_recursive if c.type in ('MESH', 'ARMATURE')]:
        o.select_set(True)
    bpy.context.view_layer.objects.active = giga
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    moodeng.scale = moodeng.scale * 0.3
    A = choreo.Fighter(anon, 'anon')
    M = choreo.Fighter(michi, 'michi')
    G = choreo.Fighter(giga, 'giga')
    BEATS.clear()
    SPECIAL.clear()
    west, east = face(ANON_AT, (-12.0, ANON_AT[1])), face(MICHI_AT, (0.0, MICHI_AT[1]))   # (by target: dir_yaw's
    # angle convention is easy to get backwards)
    # Giga: the haymaker at the stair head, then the cross into the bear Moodeng is chewing on
    G.play(0.0, 'guard', at=GIGA_AT, face=face(GIGA_AT, (0.0, -50.0)))
    s = G.play(0.6, 'haymaker', face=face(GIGA_AT, (0.0, -50.0)))
    SPECIAL['hay'] = s
    G.then('guard')
    s = G.play(T_CROSS, 'cross', face=face(GIGA_AT, (-1.6, -41.4)))
    SPECIAL['cross'] = s
    G.then('guard')
    # Anon (west) and Michi (east), alternating; the bears come up the stair's west half and fan out
    A.play(0.0, 'guard', at=ANON_AT, face=west)
    s = A.play(3.9, 'jab_cross', face=west)
    BEATS.append(('anon', s, 'RightHand', [on_stair(-2.5, -49.0), on_stair(-2.8, -42.4), (-7.5, -39.5, 0)], 'anon jab-cross'))
    s = A.play(5.3, 'hook', face=face(ANON_AT, (-9.0, -39.5)))       # (his roundhouse foot reaches 0.4 m: hands)
    BEATS.append(('anon', s, 'RightHand', [on_stair(-3.0, -48.0), on_stair(-3.1, -42.4), (-8.5, -41.5, 0)], 'anon hook'))
    s = A.play(7.9, 'haymaker', face=face(ANON_AT, (-9.0, -35.0)))      # (his kicks stay by his hips)
    BEATS.append(('anon', s, 'RightHand', [on_stair(-2.0, -50.0), on_stair(-2.6, -42.4), (-9.0, -40.0, 0), (-12.0, -36.0, 0)],
                  'anon kick (last)'))
    A.then('guard')
    M.play(0.0, 'guard', at=MICHI_AT, face=east)
    s = M.play(4.6, 'high_kick', face=face(MICHI_AT, (-1.5, -33.5)))
    BEATS.append(('michi', s, 'RightFoot', [on_stair(2.6, -49.0), on_stair(2.8, -42.4), (3.5, -36.5, 0)], 'michi high kick'))
    s = M.play(6.6, 'spin_kick', face=face(MICHI_AT, (-1.2, -37.8)))
    BEATS.append(('michi', s, 'LeftFoot', [on_stair(2.2, -50.0), on_stair(2.6, -42.4), (3.2, -38.6, 0)], 'michi spin kick'))
    M.then('guard')
    return dict(fighters=[A, M, G], t1=13.4, post=post,                # (the fight ends ~8.5 s; JeanWhale's broadcast after)
                solve=dict(radius={'anon': 0.3, 'michi': 0.28, 'giga': 0.55},
                           head_r={'anon': 0.24, 'michi': 0.22, 'giga': 0.3}))


def _root(arm):
    r = arm
    while r.parent is not None:
        r = r.parent
    return r


def tumble(root, frame, h=0.9, dur=2.6, y_end=-55.6, seed=0, fps=30):
    """Key `root` from `frame`: thrown back off the stair head, then head over heels down the steps (bounces
    shrinking, the spin slowing), coming to rest on its back near the stair foot of the flight (`y_end`). The spin
    is about the body's centre (h m up), not the feet."""
    sc = bpy.context.scene
    sc.frame_set(frame)
    p0 = root.location.copy()
    yaw = root.rotation_euler.z
    rx0 = root.rotation_euler.x
    c0 = p0 + Vector((0, 0, h))
    n = int(dur * fps)
    spin = -4.6 * math.pi                                # backwards somersaults (bear faces +y: rolls about x)
    for i in range(1, n + 1):
        s = i / n
        ease = 1 - (1 - s) ** 1.7
        y = c0.y + (y_end - c0.y) * ease
        if s < 0.14:                                     # thrown up and out over the first steps
            w = s / 0.14
            z = (1 - w) * c0.z + w * (stair_z(y) + 0.45) + 1.2 * math.sin(math.pi * w)
        else:                                            # bouncing down the flight, the bounces shrinking
            z = stair_z(y) + 0.45 + abs(math.sin(math.pi * 7 * (s - 0.14) / 0.86)) * 0.75 * (1 - s) ** 1.2
        rx = rx0 + spin * (1 - (1 - s) ** 2.2)
        R = Euler((rx, 0.0, yaw), 'XYZ').to_matrix()
        c = Vector((c0.x + 0.15 * math.sin(s * 9 + seed), y, z))
        root.location = c - R @ Vector((0, 0, h))
        root.rotation_euler = (rx, 0.0, yaw)
        root.keyframe_insert('location', frame=frame + i)
        root.keyframe_insert('rotation_euler', frame=frame + i)


def post(fighters, coll=None, report=True):
    """The bears meet the blows (first contact on the strike frame): the haymaker's bear tumbles down the stair,
    Moodeng's bear is held for the bite then shattered by the cross, the pair's bears shatter."""
    import bots
    by = {F.name: F for F in fighters}
    G = by['giga']
    sc = bpy.context.scene
    out = []
    gbody = [o for o in G.arm.children_recursive if o.type == 'MESH' and not o.hide_render]
    # 1. the haymaker: met at the stair head, then down the stair
    fr = int(round(choreo.strike_time(SPECIAL['hay']) * 30)) + 1
    tip = choreo.tip_world(G.arm, 'RightHand', fr)
    arm, mesh = bots.import_bot('003_Hexabear_Art', (0.0, -44.0, 0.0), 0.0, coll=coll)
    root = _root(arm)
    b = bots.Bot(arm, 'bear', seed=11)
    b.cycle(0.0, fr / 30.0, 'run', 1.3)
    b.lunge(fr / 30.0 - 0.1)
    b.recoil(fr / 30.0, 1.5)
    b.bake(0.0, fr / 30.0 + 0.4)
    # Giga's fist is at 2.2-2.4 m, over a 1.95 m bear's head: it leaps up into the punch
    bots.meet(root, mesh, tip, fr, Vector((0.0, -42.05, 0.0)), arc=0.6, shatter_on_hit=False, others=gbody,
              via=[on_stair(0.3, -52.0), on_stair(0.1, -45.0)], speed=4.5)
    gap = bots.meet.last_gap
    tumble(root, fr, seed=1)
    if report:
        print('BEAT %-24s frame %3d tip (%.2f %.2f %.2f) first contact %.3f m%s' % (
            'giga haymaker (tumble)', fr, tip.x, tip.y, tip.z, gap, '' if gap < 0.15 else '   CHOREOGRAPHY ERROR'))
    out.append(('giga haymaker', fr, tip, root, mesh, None))
    # 2. Moodeng's bear: up the stair, stops by Giga, Moodeng clamps on its shin, Giga's cross shatters it
    fr = int(round(choreo.strike_time(SPECIAL['cross']) * 30)) + 1
    tip = choreo.tip_world(G.arm, 'RightHand', fr)
    hips = G.arm.matrix_world @ G.arm.pose.bones[choreo.PRE + 'Hips'].head
    out_dir = Vector((tip.x - hips.x, tip.y - hips.y, 0)).normalized()
    hold = Vector((tip.x, tip.y, 0.0)) + out_dir * 0.9
    arm, mesh = bots.import_bot('011_Rectashark_Art', tuple(hold), 0.0, coll=coll)
    root = _root(arm)
    b = bots.Bot(arm, 'bear', seed=12)
    f_arrive = int(2.6 * 30)
    b.cycle(0.0, 2.6, 'run', 1.2)
    b.cycle(2.6, fr / 30.0, 'idle', 1.0)
    for k in range(7):                                    # it shakes and stamps under the bite
        b.recoil(T_BITE + 0.15 + k * 0.3, 0.5)
    b.lunge(fr / 30.0 - 0.25)
    b.bake(0.0, fr / 30.0 + 0.3)
    f_lunge = fr - 8
    f_run = bots.run_to(root, mesh, [on_stair(-1.0, -51.0), on_stair(-1.2, -43.0)], hold, f_arrive, f_lunge,
                        speed=4.0, face_to=(hips.x, hips.y))
    sh = bots.meet(root, mesh, tip, fr, hold, arc=0.5, t_travel=8 / 30.0, others=gbody, power=5.0, seed=5, coll=coll)
    gap = bots.meet.last_gap
    for ob in [root] + list(root.children_recursive):     # meet() hides it before its lunge: it has been here since
        ob.hide_render = False
        ob.keyframe_insert('hide_render', frame=f_lunge - 1)
        ob.hide_render = True
        ob.keyframe_insert('hide_render', frame=max(0, f_run - 1))
        ob.hide_render = False
        ob.keyframe_insert('hide_render', frame=f_run)
    _moodeng_bite(arm, root, fr, report)
    if report:
        print('BEAT %-24s frame %3d tip (%.2f %.2f %.2f) first contact %.3f m%s' % (
            'giga cross (bite bear)', fr, tip.x, tip.y, tip.z, gap, '' if gap < 0.15 else '   CHOREOGRAPHY ERROR'))
    out.append(('giga cross', fr, tip, root, mesh, sh))
    # 3. the pair's bears
    for k, (fn, seg, limb, path, label) in enumerate(BEATS):
        F = by[fn]
        fr = int(round(choreo.strike_time(seg) * 30)) + 1
        tip = choreo.tip_world(F.arm, limb, fr)
        body = [o for o in F.arm.children_recursive if o.type == 'MESH' and not o.hide_render]
        start = Vector(path[-1])
        if fn == 'anon':                                  # Anon's reach is short (a big head on a small body): his
            hp = F.arm.matrix_world @ F.arm.pose.bones[choreo.PRE + 'Hips'].head      # bears charge straight down
            od = Vector((tip.x - hp.x, tip.y - hp.y, 0))                               # the line of the blow, or
            if od.length > 1e-3:                                                       # they brush him first
                start = Vector((tip.x, tip.y, 0.0)) + od.normalized() * 4.5
        arm, mesh = bots.import_bot(('003_Hexabear_Art', '011_Rectashark_Art', '026_Tribird_Art')[k % 3],
                                    tuple(start), 0.0, coll=coll)
        root = _root(arm)
        b = bots.Bot(arm, 'bear', seed=20 + k)
        b.cycle(0.0, fr / 30.0, 'run', 1.3)
        b.lunge(fr / 30.0 - 0.05)
        b.bake(0.0, fr / 30.0 + 0.2)
        arc = 0.45 if tip.z > 1.6 else 0.0
        sh = bots.meet(root, mesh, tip, fr, start, arc=arc, seed=k, power=5.0, others=body, via=path[:-1],
                       speed=4.5, coll=coll)
        if report:
            print('BEAT %-24s frame %3d tip (%.2f %.2f %.2f) first contact %.3f m%s' % (
                label, fr, tip.x, tip.y, tip.z, bots.meet.last_gap,
                '' if bots.meet.last_gap < 0.15 else '   CHOREOGRAPHY ERROR'))
        out.append((label, fr, tip, root, mesh, sh))
    return out


def _moodeng_bite(bear_arm, bear_root, f_shatter, report=True):
    """Moodeng trots in and clamps onto the bear's left shin at T_BITE; shaken about with it (his body swinging on
    his jaw) until the bear shatters, then he drops to the floor, lands on his feet and shakes himself."""
    sc = bpy.context.scene
    md = bpy.data.objects['moodeng_rig']
    md.animation_data_clear()
    shin = bear_arm.pose.bones.get(choreo.PRE + 'LeftLeg')
    f_bite = int(T_BITE * 30) + 1
    f_go = f_bite - 18
    sc.frame_set(f_bite)
    bite_at = bear_arm.matrix_world @ ((shin.head + shin.tail) / 2)
    p_from = Vector((MOODENG_FROM[0], MOODENG_FROM[1], 0.0))
    d = Vector((bite_at.x - p_from.x, bite_at.y - p_from.y, 0))
    yaw = math.atan2(d.y, d.x) + math.pi / 2 + math.pi        # the hippo model faces -y: turn its snout onto d
    md.rotation_mode = 'XYZ'
    for f in range(1, f_go + 1, 6):                           # waiting by the ledge (awake, angry)
        md.location = p_from
        md.rotation_euler = (0, 0, yaw)
        md.keyframe_insert('location', frame=f)
        md.keyframe_insert('rotation_euler', frame=f)
    for f in range(f_go, f_bite + 1):                        # the charge and the leap
        u = (f - f_go) / (f_bite - f_go)
        p = p_from.lerp(Vector((bite_at.x, bite_at.y, 0.0)) - d.normalized() * 0.25, u)
        p.z = max(0.0, (bite_at.z - 0.15) * u ** 3) + 0.08 * abs(math.sin(u * math.pi * 4)) * (1 - u)
        md.location = p
        md.rotation_euler = (0, 0, yaw)
        md.keyframe_insert('location', frame=f)
        md.keyframe_insert('rotation_euler', frame=f)
    for f in range(f_bite, f_shatter + 1):                   # hanging on: follow the shin, swinging
        sc.frame_set(f)
        bm = bear_arm.matrix_world @ ((shin.head + shin.tail) / 2)
        t = (f - f_bite) / 30.0
        sw = 0.35 * math.sin(t * 13.0) + 0.15 * math.sin(t * 29.0)
        md.location = bm - d.normalized() * 0.22 + Vector((0, 0, -0.18))
        md.rotation_euler = (0.25 * math.sin(t * 17.0), sw, yaw + 0.4 * math.sin(t * 9.0))
        md.keyframe_insert('location', frame=f)
        md.keyframe_insert('rotation_euler', frame=f)
    sc.frame_set(f_shatter)
    p = md.location.copy()
    for i in range(1, 13):                                   # drops off, lands, a shake of the head
        u = i / 12
        md.location = Vector((p.x, p.y + 0.05 * u, max(0.0, p.z * (1 - u * u))))
        md.rotation_euler = (0, 0, yaw + 0.3 * math.sin(i * 1.7) * (1 - u))
        md.keyframe_insert('location', frame=f_shatter + i)
        md.keyframe_insert('rotation_euler', frame=f_shatter + i)
    if report:
        print('BITE moodeng clamps on frame %d at (%.2f %.2f %.2f), lets go at %d' % (
            f_bite, bite_at.x, bite_at.y, bite_at.z, f_shatter))
