"""Swordcat holds the rear car alone against six bots (sequence 2): "Still. Here." Slow-motion blade arcs; each bot
falls apart along a clean cut line. The roof is world z = 0 like the roof fight; the rear car's centre is at
y = -2 * (15 + 0.9).

Swordcat plays two swordplay clips (CMU 02_08 / 02_09: sword_b, sword_c); the cut frames are the blade's speed peaks.
On each, the blade (the prop_blade mesh on his right hand) is measured: its middle is where the bot's body is, its
swing plane is the cut plane (blade direction x swing direction). post() runs each bot in from the tail end of the car
to arrive there on the cut frame and slices it (bots.slice_bot).

build() -> dict(fighters, t1, solve, post)
"""
import math
import os
import sys

import bpy
from mathutils import Vector

import choreo

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

CAR_Y = -2 * (15.0 + 0.9)
AT = (0.0, CAR_Y + 3.0)
LEAD = 2.0                                                # the wide and his line before the first cut
CUTS = [('sword_b', LEAD, (55, 95, 130, 167)), ('sword_c', LEAD + 180 / 30.0 - 0.6, (62, 127))]
MODELS = ['003_Hexabear_Art', '011_Rectashark_Art', '003_Hexabear_Art', '026_Tribird_Art', '011_Rectashark_Art',
          '003_Hexabear_Art']
SIZE = {'003_Hexabear_Art': 0.75, '011_Rectashark_Art': 0.65, '026_Tribird_Art': 0.6}   # short blade reach
SEGS = []


def build():
    bpy.ops.wm.open_mainfile(filepath='/root/mx_work/chars.blend')
    sc = bpy.context.scene
    keep = [bpy.data.objects['swordcat_rig']]
    for ob in list(sc.objects):
        if ob not in keep and ob.parent not in keep:
            bpy.data.objects.remove(ob)
    keep[0].animation_data_clear()
    S = choreo.Fighter(keep[0], 'swordcat')
    SEGS.clear()
    S.play(0.0, 'guard', at=AT, face=0.0)                     # facing the tail of the train (-y)
    for mv, t, frames in CUTS:
        SEGS.append((S.play(t, mv, face=0.0), frames))
    S.then('guard')
    t1 = CUTS[-1][1] + 180 / 30.0 + 0.5
    return dict(fighters=[S], t1=t1, post=post, solve=dict(radius={'swordcat': 0.3}, head_r={'swordcat': 0.22}))


def blade(F, frame):
    """(middle, cut-plane normal) of the blade at `frame`, from the posed prop_blade mesh."""
    sc = bpy.context.scene
    bl = next(o for o in F.arm.children_recursive if o.name.startswith('prop_blade'))
    hand = F.arm.pose.bones[choreo.PRE + 'RightHand']

    def tip_mid(f):
        sc.frame_set(f)
        mw = bl.matrix_world
        h = F.arm.matrix_world @ hand.head
        pts = [mw @ v.co for v in bl.data.vertices]
        tip = max(pts, key=lambda p: (p - h).length)
        return h, tip
    h0, t0 = tip_mid(frame - 1)
    h1, t1 = tip_mid(frame + 1)
    h, tip = tip_mid(frame)
    d = (tip - h).normalized()
    swing = (t1 - t0)
    n = d.cross(swing.normalized()) if swing.length > 1e-4 else Vector((1, 0, 0))
    return h + (tip - h) * 0.6, n.normalized(), swing.length * 15.0, tip, h


def fastest(F, f, win=6):
    """The frame near f where the blade tip moves fastest (the hand is a poor proxy for the blade)."""
    best = (-1.0, f)
    for g in range(f - win, f + win + 1):
        spd = blade(F, g)[2]
        if spd > best[0]:
            best = (spd, g)
    return best[1]


def post(fighters, coll=None, report=True):
    import bots
    S = fighters[0]
    out = []
    k = 0
    for seg, frames in SEGS:
        for fi in frames:
            fr = fastest(S, int(round((seg.t + fi / 30.0 / seg.speed) * 30)) + 1)
            mid, n, spd, tip, hand = blade(S, fr)
            hips = S.arm.matrix_world @ S.arm.pose.bones[choreo.PRE + 'Hips'].head
            out_dir = Vector((tip.x - hips.x, tip.y - hips.y, 0))
            out_dir = out_dir.normalized() if out_dir.length > 1e-3 else Vector((0, -1, 0))
            # the bot's body just beyond the tip (only the outer blade passes through it), never inside Swordcat
            body_at = Vector((tip.x, tip.y, 0)) + out_dir * 0.3
            gap = (body_at - Vector((hips.x, hips.y, 0))).dot(out_dir)
            if gap < 0.95:
                body_at += out_dir * (0.95 - gap)
            model = MODELS[k % len(MODELS)]
            arm, mesh = bots.import_bot(model, (mid.x, mid.y - 6.0, 0.0), 0.0, height=SIZE[model], coll=coll)
            root = arm
            while root.parent is not None:
                root = root.parent
            b = bots.Bot(arm, model, seed=40 + k)
            b.cycle(0.0, fr / 30.0, 'run', 1.3)
            b.lunge(fr / 30.0 - 0.1)
            b.bake(0.0, fr / 30.0 + 0.3)
            # charge in along the blade's outward line and stop at FIRST CONTACT with the blade tip (his body and
            # blade are the obstacle: the bot can never end up inside him), then it is cut on the next frame
            body = [o for o in S.arm.children_recursive if o.type == 'MESH']
            # the fencing clips hold the blade at 1.0-1.7 m: walking bots pass under it into his legs, so every bot
            # pounces (bears and sharks leap, birds dive) and meets the blade tip in the air
            bird = 'Tribird' in model and not bots.USE_BEARS     # bears all pounce from the roof
            start = Vector((tip.x, tip.y, tip.z + (1.2 if bird else -0.4))) + out_dir * 6.5 + \
                Vector((0.25 * ((-1) ** k), 0, 0))
            start.z = max(0.0, start.z)
            # bears (1.5-1.95 m) stand as tall as the blade is held: they charge on foot into it (a pounce left them
            # hanging over him through the slow motion)
            arc = (0.45 if tip.z > 1.6 else 0.0) if bots.USE_BEARS else (0.5 if bird else 1.1)   # overhead: a short rear-up hop
            if bots.USE_BEARS:
                start.z = 0.0
            bots.meet(root, mesh, tip, fr, start, arc=arc, shatter_on_hit=False, others=body,
                      speed=6.0 if bird else 5.0)
            body_at = Vector((root.location.x, root.location.y, 0))
            cut_at = Vector((tip.x, tip.y, (tip.z + mid.z) / 2)) + out_dir * 0.25
            halves = bots.slice_bot(mesh, fr + 1, cut_at, n, coll=coll, seed=k)
            if report:
                print('CUT %d %-18s frame %3d tip (%.2f %.2f %.2f) blade speed %.1f m/s, first contact %.3f m from the tip%s' % (
                    k, model, fr, tip.x, tip.y, tip.z, spd, bots.meet.last_gap, '' if bots.meet.last_gap < 0.15 else '   BODY TOUCHED FIRST'))
            out.append((model, fr, mid, root, mesh, halves))
            k += 1
    return out
