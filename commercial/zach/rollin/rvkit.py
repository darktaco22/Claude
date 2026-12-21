"""Shared kit for the Dead Man Rollin' sets: Zach in the slab chair as one actor, beat-synced moves, the chip LED,
the per-shot clipping gate. Imported by the rv_<set>.py builders (build.py registers rollin/edl.py as 'edl' first).

    a = K.zach_rv()                                     # Actor: a.root (still, cine reads it), a.swang (moves)
    K.pose(a, frame, head=(yaw, pitch, roll), grin=1)   # key one pose (grin 0 = closed smile)
    K.groove(a, t0, t1, swang=8, hop=0.05, nod=7)       # beat-synced swang / hop / head nod between two cut times
    K.chip(a, [t, ...])                                 # blue LED blinks at the right temple
"""
import math
import os
import random
import sys
from contextlib import contextmanager

import bpy
from mathutils import Quaternion, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import common as C  # noqa: E402  (film/common.py; build.py put it on the path)
import edl  # noqa: E402
import look05  # noqa: E402
import slabchair  # noqa: E402
import zach  # noqa: E402

FPS = edl.FPS


def fr(t):
    return edl.frame_of(t)


# ----------------------------------------------------------------------------- materials / keys
def emis(name, color, strength=3.0):
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    em = nt.nodes.new('ShaderNodeEmission')
    em.inputs['Color'].default_value = (*color[:3], 1)
    em.inputs['Strength'].default_value = strength
    nt.links.new(em.outputs[0], out.inputs['Surface'])
    return m


def strength_socket(m):
    return m.node_tree.nodes['Emission'].inputs['Strength']


def key_socket(sock, frames, interp='CONSTANT'):
    for f, v in frames:
        sock.default_value = v
        sock.keyframe_insert('default_value', frame=max(1, int(f)))
    nt = sock.id_data
    if interp and nt.animation_data and nt.animation_data.action:
        for fc in nt.animation_data.action.fcurves:
            for k in fc.keyframe_points:
                k.interpolation = interp


def keys(obj, path, frames, interp=None):
    for f, v in frames:
        setattr(obj, path, v)
        obj.keyframe_insert(path, frame=max(1, int(f)))
    if interp and obj.animation_data and obj.animation_data.action:
        for fc in obj.animation_data.action.fcurves:
            if fc.data_path == path:
                for k in fc.keyframe_points:
                    k.interpolation = interp


# ----------------------------------------------------------------------------- the actor
def zach_rv(name='zach'):
    """Zach (2005 look, dressed, grill) seated in the slab chair fitted to him. Root (still) -> swang (moves) -> chair
    and rig. Clipping of body and clothes against the chair is checked here once (the chair is fitted to this pose)."""
    z = look05.build(name)
    slabchair.pose_legs(z)
    parts = look05.dress(z)
    bpy.context.view_layer.update()
    shells = [o for o in parts if o.type == 'MESH' and o.name in ('rv_tee', 'rv_jeans', 'rv_shoes')]
    chair = slabchair.build([z['mesh']] + shells)
    swang = bpy.data.objects['rv_chair']
    root = C._root(name)
    swang.parent = root
    z['rig'].parent = swang
    bpy.context.view_layer.update()
    a = C.Actor(name, z['rig'], root, eye=1.255, meshes=[z['mesh']] + shells)
    a.z, a.swang, a.parts, a.chair, a.shells = z, swang, parts, chair, shells
    a.measure()
    return a


@contextmanager
def posing(a):
    """Pose helpers work on a character at the origin facing -Y: zero the root and the swang, then restore."""
    objs = (a.root, a.swang)
    saved = [(o.location.copy(), o.rotation_euler.copy()) for o in objs]
    for o in objs:
        o.location, o.rotation_euler = (0, 0, 0), (0, 0, 0)
    bpy.context.view_layer.update()
    try:
        yield
    finally:
        for o, (loc, rot) in zip(objs, saved):
            o.location, o.rotation_euler = loc, rot
        bpy.context.view_layer.update()


def pose(a, frame, head=(0, 0, 0), grin=0.0, smile=0.6, brow=0.0, eyes_closed=False, eyes=None):
    """Key Zach's pose: head (yaw +left, pitch +down, roll), grin (grill showing) or a closed smile, brow raise."""
    z = a.z
    with posing(a):
        zach.pose_seated(z, 'lap')
        getattr(a, 'legs', slabchair.pose_legs)(z)          # sets can swap the leg pose (the car seat)
        if any(head):
            C.turn_head(a, *head)
        if grin > 0:
            look05.grill_grin(z, grin)
        else:
            zach.smile(z, smile)
        if brow:
            for s in ('L', 'R'):
                for b in (f'Bip01 {s}Brow', f'Bip01 {s}BrowInner', f'Bip01 {s}BrowOuter'):
                    if b in a.rig.pose.bones:
                        zach._nudge(a.rig, b, Vector((0, 0, 0.006 * brow)))
        if eyes_closed:
            for s in ('L', 'R'):
                for b, d in ((f'Bip01 {s}EyeBlinkTop', -0.0085), (f'Bip01 {s}EyeBlinkBottom', 0.002)):
                    if b in a.rig.pose.bones:
                        zach._nudge(a.rig, b, Vector((0, 0, d)))
        if eyes:                                    # eyes only: (yaw +left, pitch +down) in degrees
            q = Quaternion((0, 0, 1), math.radians(eyes[0])) @ Quaternion((1, 0, 0), math.radians(-eyes[1]))
            for s in ('L', 'R'):
                zach.rotate_world(a.rig, f'Bip01 {s}Eye', q)
    C.key_pose(a, frame)


def groove(a, t0, t1, swang=7.0, sway=0.02, roll=1.5, hop=0.0, nod=6.0, grin=None, head=(0, 0, 0), hop_on=(0, 1.5),
           shake=None, eyes_closed=False, brow=0.0):
    """Beat-synced moves from cut time t0 to t1.
    swang: chair yaw (deg) swinging left on odd beats, right on even (a car swangin'), with sway (m) and roll (deg);
    hop: height (m) of a hop on the kick (beat positions in the bar, hop_on); nod: head pitch on every beat (deg);
    grin: None (closed smile), a number, or a function t -> amount; head: base (yaw, pitch, roll);
    shake: (t_start, t_end) for a slow "nah" head shake."""
    B = edl.BEAT
    f0, f1 = fr(t0), fr(t1)
    sw = a.swang
    # --- chair: extremes on each beat, bezier between = a smooth swing
    for t in edl.beats_between(t0 - B, t1 + B, every=1.0):
        k = round(t / B)
        side = 1 if k % 2 else -1
        f = fr(t)
        sw.location = (side * sway, 0, 0)
        sw.rotation_euler = (0, math.radians(side * roll), math.radians(side * swang))
        sw.keyframe_insert('location', frame=f)
        sw.keyframe_insert('rotation_euler', frame=f)
    if hop:
        bars = [k * edl.BAR for k in range(math.floor(t0 / edl.BAR), math.ceil(t1 / edl.BAR) + 1)]
        for tb in bars:
            for hb in hop_on:
                t = tb + hb * B
                if not (t0 <= t < t1):
                    continue
                for dt, dz in ((-0.06, 0.0), (0.10, hop), (0.22, hop * 0.6), (0.34, 0.0)):
                    f = fr(t + dt)
                    sw.location.z = dz
                    sw.keyframe_insert('location', index=2, frame=f)
    # --- head: down on the beat, up on the off-beat
    for t in edl.beats_between(t0, t1 + B, every=0.5):
        on = abs((t / B) - round(t / B)) < 1e-3
        yaw = head[0]
        if shake and shake[0] <= t <= shake[1]:
            u = (t - shake[0]) / max(1e-3, shake[1] - shake[0])
            yaw += 28 * math.sin(u * 2 * math.pi * 1.5)
        g = grin(t) if callable(grin) else (grin or 0.0)
        pose(a, fr(t), head=(yaw, head[1] + (nod if on else -nod * 0.35), head[2]), grin=g, brow=brow,
             eyes_closed=eyes_closed)


def hold(a, t0, t1, head=(0, 0, 0), grin=0.0, every=1.2, amp=1.2, seed=3, eyes_closed=False, brow=0.0):
    """No groove: tiny head drift so a held pose never looks frozen. Chair keys stay where they are."""
    rnd = random.Random(seed)
    t = t0
    while t <= t1 + every:
        pose(a, fr(t), head=(head[0] + rnd.uniform(-amp, amp), head[1] + rnd.uniform(-amp, amp) * 0.6, head[2]), grin=grin,
             eyes_closed=eyes_closed, brow=brow)
        t += every


def still_chair(a, t0, t1):
    for t in (t0, t1):
        a.swang.location = (0, 0, 0)
        a.swang.rotation_euler = (0, 0, 0)
        a.swang.keyframe_insert('location', frame=fr(t))
        a.swang.keyframe_insert('rotation_euler', frame=fr(t))


def on_bone(o, rig, bone):
    """Parent a freshly made prop to a bone where it stands. matrix_world of a new object is stale (identity) until
    the view layer updates: capturing it right away put the chip at the world origin."""
    bpy.context.view_layer.update()
    return C.bone_parent(o, rig, bone, o.matrix_world.copy())


def chip(a, times, strength=4.0, dur=0.14, side='R'):
    """The Neuralink chip: a tiny blue LED under the skin of his right temple, blinking at the given cut times."""
    bpy.context.view_layer.update()
    led = emis('rv_chip_led', (0.03, 0.3, 1.0), 0.0)
    # off = skin (invisible until it blinks): mix a skin-tone diffuse under the emission
    nt = led.node_tree
    skin = nt.nodes.new('ShaderNodeBsdfPrincipled')
    skin.inputs['Base Color'].default_value = (0.42, 0.27, 0.21, 1)
    skin.inputs['Roughness'].default_value = 0.55
    add = nt.nodes.new('ShaderNodeAddShader')
    em = nt.nodes['Emission']
    out = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL')
    nt.links.new(skin.outputs[0], add.inputs[0])
    nt.links.new(em.outputs[0], add.inputs[1])
    nt.links.new(add.outputs[0], out.inputs['Surface'])
    sock = strength_socket(led)
    ks = [(1, 0.0)]
    for t in times:
        f = fr(t)
        n = max(2, int(dur * FPS))
        ks += [(f - 1, 0.0), (f, strength), (f + n, strength), (f + n + 1, 0.0)]
    key_socket(sock, sorted(ks))
    sx = -1 if side == 'R' else 1
    with posing(a):
        zach.pose_seated(a.z, 'lap')
        e = zach._world_head(a.rig, f'Bip01 {side}Eye')
        p = e + Vector((0.064 * sx, 0.012, -0.024))         # bare temple in front of the sideburn, under the brim
        # snap onto the skin: cast from outside the head toward the midline (the offset alone can land inside)
        deps = bpy.context.evaluated_depsgraph_get()
        org = p + Vector((0.15 * sx, 0, 0))
        for _ in range(6):                                   # skip the cap, glasses etc.: land on the skin mesh
            hit, loc, nrm, _, ob, _ = bpy.context.scene.ray_cast(deps, org, Vector((-sx, 0, 0)))
            if not hit or ob.name == a.z['mesh'].name:
                break
            org = loc + Vector((-sx * 0.0005, 0, 0))
        print('CHIP surface', hit, ob.name if hit else None, tuple(round(v, 3) for v in (loc if hit else p)))
        if hit:
            p = loc + nrm * 0.0022
        o = C.sphere('rv_chip', 0.004, p, led, seg=12)
        o.visible_shadow = False
        lt = C.point('rv_chip_light', p + Vector((0.012 * sx, -0.006, 0)), 0.0, (0.12, 0.45, 1.0), 0.002)
        on_bone(o, a.rig, 'Bip01 Head')
        on_bone(lt, a.rig, 'Bip01 Head')
    lk = [(1, 0.0)]
    for t in times:
        f = fr(t)
        n = max(2, int(dur * FPS))
        lk += [(f - 1, 0.0), (f, 0.05), (f + n, 0.05), (f + n + 1, 0.0)]
    keys(lt.data, 'energy', sorted(lk), 'CONSTANT')
    return o


# ----------------------------------------------------------------------------- cameras
def fisheye(shot_ids, fov=170):
    """Turn the cine cameras of these shots into 170-degree equisolid fisheyes (the Hype Williams lens)."""
    for sid in shot_ids:
        cam = bpy.data.objects.get(f'cam_{sid}')
        if not cam:
            continue
        d = cam.data
        d.type = 'PANO'
        d.panorama_type = 'FISHEYE_EQUISOLID'
        d.fisheye_lens = 7.0
        d.fisheye_fov = math.radians(fov)
        d.sensor_width = 18
        d.dof.use_dof = False


# ----------------------------------------------------------------------------- QA
def clip_gate(a, solids, every=6, label=''):
    """Clipping check on this set's frames (sampled): Zach's body and clothes against the given solids."""
    import qa_clip
    sc = bpy.context.scene
    frames = [f for s in edl.SHOTS if s['set'] == sc.get('set_name') for f in range(s['f0'], s['f1'] + 1, every)]
    worst = []
    for f in frames:
        sc.frame_set(f)
        rows = qa_clip.check(a.meshes, solids)
        if rows:
            worst.append((f, rows[0]))
    if not worst:
        print(f'CLIPGATE {label}: clean over {len(frames)} frames')
    for f, r in sorted(worst, key=lambda x: -x[1]['depth_cm'])[:12]:
        print(f"CLIPGATE {label}: f{f} {r['person']} inside {r['solid']}: {r['verts']} verts, {r['depth_cm']} cm at {r['at']}")
    return worst
