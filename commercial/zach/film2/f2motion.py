"""Body motion for film 2's gags: walk and run cycles, a stiff backward faint, a sideways dive.
Built on film 1's pose helpers (common.posing: pose an actor facing -Y at the origin, then place the root)."""
import math

import bpy
from mathutils import Quaternion, Vector

import common as C
import zach


def _len(rig, bone):
    b = rig.data.bones[bone]
    return (b.tail_local - b.head_local).length * rig.matrix_world.to_scale().x


def _gait_pose(a, p, run, lean=None):
    """One frame of a gait at cycle phase p (radians). Returns how far the hips drop (m)."""
    rig = a.rig
    C.reset_pose(rig)
    A = zach.aim
    sw = 40 if run else 24
    lean = (11 if run else 3) if lean is None else lean
    zach.rotate_world(rig, 'Bip01 Spine', Quaternion((1, 0, 0), math.radians(lean)))
    lt, lc = _len(rig, 'Bip01 L Thigh'), _len(rig, 'Bip01 L Calf')
    reach = []
    for s, ph in (('L', 0.0), ('R', math.pi)):
        q = p + ph
        th = math.radians(sw * math.sin(q))                       # + = leg forward
        bend = math.radians(18 + 72 * max(0.0, math.sin(q - 1.4))) if run else math.radians(4 + 40 * max(0.0, math.sin(q - 1.5)))
        ca = th - bend
        A(rig, f'Bip01 {s} Thigh', (0, -math.sin(th), -math.cos(th)))
        A(rig, f'Bip01 {s} Calf', (0, -math.sin(ca), -math.cos(ca)))
        reach.append(lt * math.cos(th) + lc * math.cos(ca))
        sx = 1 if s == 'L' else -1
        aa = math.radians(-(34 if run else 18) * math.sin(q))     # arms swing against the legs
        fa = aa + math.radians(88 if run else 22)
        A(rig, f'Bip01 {s} UpperArm', (0.16 * sx, -math.sin(aa), -math.cos(aa)))
        A(rig, f'Bip01 {s} Forearm', (0.08 * sx, -math.sin(fa), -math.cos(fa)))
        A(rig, f'Bip01 {s} Hand', (0.08 * sx, -math.sin(fa), -math.cos(fa)))
    zach.curl_fingers(rig, 'L', 55 if run else 20)
    zach.curl_fingers(rig, 'R', 55 if run else 20)
    bob = 0.035 * abs(math.sin(2 * p)) if run else 0.0
    return (lt + lc) - max(reach) - bob


def gait(a, f0, f1, start, heading, speed, run=False, phase=0.0, step=2, head=(0, 0, 0), lean=None):
    """Walk or run in a straight line from start (x, y) at `speed` m/s along `heading` (degrees, cine convention),
    keyed every `step` frames. The stride matches the speed, so feet don't skate much."""
    hr = math.radians(heading)
    d = Vector((math.sin(hr), math.cos(hr)))
    stride = (1.1 + 0.55 * speed) if run else (0.75 + 0.45 * speed)        # metres per full cycle (two steps)
    for f in list(range(f0, f1 + 1, step)) + ([f1] if (f1 - f0) % step else []):
        dist = speed * (f - f0) / C.FPS
        p = phase + 2 * math.pi * dist / stride
        with C.posing(a):
            drop = _gait_pose(a, p, run, lean)
            if any(head):
                C.turn_head(a, *head)
        C.key_pose(a, f)
        xy = Vector(start) + d * dist
        a.key_place(f, (xy.x, xy.y), heading, z=-drop)
    C.hold_interp(a.root, 'LINEAR')


def tilt(a, frames, axis='x'):
    """Key the root's tilt (degrees) about its own X (+ = falls forward, - = backward) or Y (sideways).
    frames: [(frame, degrees), ...]. Keeps the heading the root already has."""
    r = a.root
    i = 0 if axis == 'x' else 1
    for f, deg in frames:
        bpy.context.scene.frame_set(f)
        e = r.rotation_euler.copy()
        e[i] = math.radians(deg)
        r.rotation_euler = e
        r.keyframe_insert('rotation_euler', index=i, frame=f)


def faint(a, f0, dur=14, back=True):
    """Stiff as a plank: tips over backward (or forward) from the feet, a small bounce on the floor."""
    s = -1 if back else 1
    tilt(a, [(f0, 0), (f0 + int(dur * 0.55), s * 30), (f0 + dur, s * 90), (f0 + dur + 3, s * 84), (f0 + dur + 6, s * 90)])
    fc = a.root.animation_data.action.fcurves.find('rotation_euler', index=0)
    for k in fc.keyframe_points:
        if k.co.x <= f0 + dur:
            k.interpolation = 'QUAD'
            k.easing = 'EASE_IN'
