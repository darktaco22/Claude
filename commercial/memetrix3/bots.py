"""The Liquidators: procedural animation for the Polygonal Mind xyz creatures (CC0, rigged, no animations).

Bones are classified by name (legs, arms, wings, tentacles, fins, tails, spine, head), and each class gets its own
motion: legs alternate in a gait, wings flap, tentacles and tails wave with the phase running down the chain, spines
undulate, heads track. On top of that are actions: walk, run, fly, lunge (wind-up, strike, recover) and recoil.

    b = bots.Bot(arm_obj, kind='bear')
    b.cycle(t0, t1, gait='run', speed=1.6)     # locomotion cycle (place the root yourself)
    b.lunge(t_strike)                          # wind-up 0.35 s before, strike, recover
    b.bake(t0, t1)
"""
import math
import os
import re
from mathutils import Euler, Quaternion

CLASSES = [
    ('wing', re.compile(r'wing', re.I)),
    ('tentacle', re.compile(r'tentacle|tentac', re.I)),
    ('fin', re.compile(r'fin', re.I)),
    ('tail', re.compile(r'tail', re.I)),
    ('leg', re.compile(r'thigh|shin|leg|foot|toe|upperleg', re.I)),
    ('arm', re.compile(r'arm|hand|claw|shoulder', re.I)),
    ('head', re.compile(r'head|jaw|neck', re.I)),
    ('spine', re.compile(r'spine|hips|chest|body', re.I)),
]


def side(name):
    n = name.lower()
    if re.search(r'(\.|_|-)l(\.|$|_)|left', n):
        return -1
    if re.search(r'(\.|_|-)r(\.|$|_)|right', n):
        return 1
    return 0


def front(name):
    return 1 if re.search(r'front|fr', name, re.I) else (-1 if re.search(r'back|bk|rear', name, re.I) else 0)


def depth(b):
    d = 0
    while b.parent is not None and b.parent.name.split('.')[0].lower()[:4] == b.name.split('.')[0].lower()[:4]:
        d += 1
        b = b.parent
    return d


# The user's call (2026-12): the enemies are bear-market bears, not the geometric xyz creatures. Every Polygonal Mind
# model name now imports a procedural bear enforcer (bears.py) at a size per role; Bot() on a bear's rig returns a
# mocap-driven bears.BearBot with the same interface. USE_BEARS = False brings the old creatures back.
USE_BEARS = True
BEAR_H = {'003_Hexabear_Art': 1.95, '011_Rectashark_Art': 1.75, '026_Tribird_Art': 1.55}


class Bot:
    def __new__(cls, arm, kind='bot', seed=0):
        if arm.get('bear'):
            import bears
            return bears.BearBot(arm, kind, seed)
        return super().__new__(cls)

    def __init__(self, arm, kind='bot', seed=0):
        self.arm, self.kind = arm, kind
        self.cls = {}
        for b in arm.data.bones:
            if re.search(r'IK|PT|_end$|End', b.name):
                continue
            for c, rx in CLASSES:
                if rx.search(b.name):
                    self.cls[b.name] = c
                    break
        self.cycles = []          # (t0, t1, gait, speed)
        self.events = []          # (t, kind, power)
        self.phase = seed * 0.37
        for pb in arm.pose.bones:
            pb.rotation_mode = 'QUATERNION'

    def cycle(self, t0, t1, gait='walk', speed=1.0):
        self.cycles.append((t0, t1, gait, speed))

    def lunge(self, t, power=1.0):
        self.events.append((t, 'lunge', power))

    def recoil(self, t, power=1.0):
        self.events.append((t, 'recoil', power))

    def _gait(self, t):
        for t0, t1, g, sp in self.cycles:
            if t0 <= t <= t1:
                fade = min(1.0, (t - t0) / 0.25, (t1 - t) / 0.25)
                return g, sp, max(0.0, fade)
        return 'idle', 1.0, 1.0

    def rot(self, bone, t):
        """Euler offset (radians, bone-local) for one bone at time t."""
        c = self.cls.get(bone.name)
        if c is None:
            return Euler()
        g, sp, fade = self._gait(t)
        hz = {'idle': 0.6, 'walk': 1.6, 'run': 2.8, 'fly': 3.2}[g] * sp
        amp = {'idle': 0.25, 'walk': 0.8, 'run': 1.0, 'fly': 1.0}[g] * fade + (0.25 * (1 - fade))
        w = 2 * math.pi * hz * t + self.phase
        s, fr, dp = side(bone.name), front(bone.name), depth(bone)
        e = Euler()
        if c == 'leg':
            ph = w + (math.pi if s > 0 else 0) + (math.pi if fr < 0 else 0)
            e.x = math.radians(32) * amp * math.sin(ph - dp * 0.6)
        elif c == 'arm':
            ph = w + (0 if s > 0 else math.pi)
            e.x = math.radians(22) * amp * math.sin(ph - dp * 0.5)
        elif c == 'wing':
            f = 2.2 if g == 'fly' else 0.5
            e.z = s * math.radians(45) * (0.4 + 0.6 * amp) * math.sin(w * f - dp * 0.7)
        elif c in ('tentacle', 'tail', 'fin'):
            e.x = math.radians(18 + 6 * dp) * (0.5 + amp) * math.sin(w * 0.8 - dp * 0.9)
            e.z = math.radians(10 + 4 * dp) * (0.5 + amp) * math.cos(w * 0.6 - dp * 0.9 + s)
        elif c == 'spine':
            e.z = math.radians(4) * amp * math.sin(w)
            e.x = math.radians(3) * amp * math.sin(2 * w)
        elif c == 'head':
            e.x = math.radians(6) * amp * math.sin(2 * w + 0.5)
        # actions
        for te, k, p in self.events:
            dt = t - te
            if k == 'lunge' and -0.4 < dt < 0.5:
                # wind-up back (negative), snap forward at the strike, settle
                if dt < 0:
                    v = -math.sin(min(1.0, (dt + 0.4) / 0.4) * math.pi / 2) * 0.6
                else:
                    v = math.exp(-dt * 6) * math.cos(dt * 10)
                if c in ('spine', 'head'):              # several spine bones add up: keep each one small
                    e.x += math.radians(7) * p * v
                if c in ('arm', 'tentacle'):
                    e.x += math.radians(35) * p * v
                if c == 'wing':
                    e.z += s * math.radians(35) * p * v
            if k == 'recoil' and 0 <= dt < 0.8:
                v = math.exp(-dt * 7) * math.cos(dt * 16)
                if c in ('spine', 'head'):
                    e.x -= math.radians(9) * p * v
        return e

    def bake(self, t0, t1, name=None):
        import bpy
        act = bpy.data.actions.new(name or (self.arm.name + ':bot'))
        fcs = {}
        for fr in range(int(t0 * 30), int(t1 * 30) + 1):
            t = fr / 30.0
            for pb in self.arm.pose.bones:
                if pb.name not in self.cls:
                    continue
                q = self.rot(pb.bone, t).to_quaternion()
                for i in range(4):
                    key = (pb.name, i)
                    if key not in fcs:
                        fcs[key] = act.fcurves.new('pose.bones["%s"].rotation_quaternion' % pb.name, index=i, action_group=pb.name)
                    fcs[key].keyframe_points.insert(fr + 1, q[i], options={'FAST'})
        for c in act.fcurves:
            c.update()
        self.arm.animation_data_create()
        self.arm.animation_data.action = act
        return act


import bpy                                                       # noqa: E402  (module also used outside Blender)
from mathutils import Vector                                     # noqa: E402



def import_bot(name, loc=(0, 0, 0), yaw=0.0, height=1.2, coll=None, eye=True):
    """Import a Polygonal Mind xyz creature as a Liquidator: drop the proxy sphere, scale it to `height`, stand it
    on the floor at loc facing `yaw`, and give it a glowing red sell-eye (the brightest front-facing faces of its
    texture: the eye whites in this art style). Returns (armature, mesh)."""
    if USE_BEARS:
        import bears
        return bears.import_bear(loc, yaw, height=BEAR_H.get(name, 1.85), coll=coll)
    import os as _os
    d = _os.path.join(_os.environ.get('W', _os.path.expanduser('~/mx_work')), 'ext3', 'pm', 'xyz')
    path = _os.path.join(d, name + '.glb')
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    new = [o for o in bpy.data.objects if o not in before]
    for o in list(new):
        if o.type == 'MESH' and o.name.startswith('Icosphere'):
            new.remove(o)
            bpy.data.objects.remove(o)
    arm = next((o for o in new if o.type == 'ARMATURE'), None)
    mesh = next((o for o in new if o.type == 'MESH'), None)
    root = next((o for o in new if o.parent is None), arm)
    # scale to height and stand on the floor
    bpy.context.view_layer.update()
    zs = [(mesh.matrix_world @ Vector(c)).z for c in mesh.bound_box]
    k = height / max(1e-6, max(zs) - min(zs))
    root.scale = root.scale * k
    bpy.context.view_layer.update()
    zs = [(mesh.matrix_world @ Vector(c)).z for c in mesh.bound_box]
    root.location = Vector(loc) - Vector((0, 0, min(zs) - root.location.z))
    if root.rotation_mode == 'QUATERNION':        # glTF imports in quaternion mode: euler yaw would be ignored
        e = root.rotation_quaternion.to_euler('XYZ')
        root.rotation_mode = 'XYZ'
        root.rotation_euler = e
    root['rz0'] = root.rotation_euler.z               # the import's own base turn (the model faces -Y with it)
    root.rotation_euler.z += yaw
    if coll is not None:
        for o in new:
            for u in list(o.users_collection):
                u.objects.unlink(o)
            coll.objects.link(o)
    if eye and mesh is not None:
        _paint_eye(mesh, arm, height)
    return arm, mesh


TEX3 = os.path.join(os.environ.get('W', os.path.expanduser('~/mx_work')), 'tex3')


def _sell_eye_material():
    """Red glowing iris (sell_eye.png) with a white sell-price ticker scrolling through its middle band."""
    m = bpy.data.materials.get('sell_eye')
    if m:
        return m
    m = bpy.data.materials.new('sell_eye')
    m.use_nodes = True
    nt = m.node_tree
    bs = nt.nodes['Principled BSDF']
    bs.inputs['Base Color'].default_value = (0.05, 0.0, 0.0, 1)
    bs.inputs['Roughness'].default_value = 0.1
    bs.inputs['Coat Weight'].default_value = 1.0
    tc = nt.nodes.new('ShaderNodeTexCoord')
    iris = nt.nodes.new('ShaderNodeTexImage')
    iris.image = bpy.data.images.load(os.path.join(TEX3, 'sell_eye.png'), check_existing=True)
    nt.links.new(tc.outputs['UV'], iris.inputs['Vector'])
    # ticker: UV scaled so the 16:1 strip spans the eye's middle band, x offset driven by time
    mp = nt.nodes.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (0.25, 4.0, 1.0)
    mp.inputs['Location'].default_value = (0.0, -1.5, 0.0)
    drv = mp.inputs['Location'].driver_add('default_value', 0).driver
    drv.expression = 'frame * 0.004'
    nt.links.new(tc.outputs['UV'], mp.inputs['Vector'])
    tk = nt.nodes.new('ShaderNodeTexImage')
    tk.image = bpy.data.images.load(os.path.join(TEX3, 'sell_ticker.png'), check_existing=True)
    tk.extension = 'CLIP'
    nt.links.new(mp.outputs['Vector'], tk.inputs['Vector'])
    mix = nt.nodes.new('ShaderNodeMix')
    mix.data_type = 'RGBA'
    mix.blend_type = 'SCREEN'
    mix.inputs['Factor'].default_value = 0.9
    nt.links.new(iris.outputs['Color'], mix.inputs['A'])
    nt.links.new(tk.outputs['Color'], mix.inputs['B'])
    nt.links.new(mix.outputs['Result'], bs.inputs['Emission Color'])
    bs.inputs['Emission Strength'].default_value = 9.0
    return m


def _paint_eye(mesh, arm=None, height=1.2):
    """Put the sell-eye on the face: ray-cast from in front of the bot at several heights in its upper half, take
    the frontmost hit (the face), and place an emissive eye disc there along the surface normal, parented to the
    nearest bone so it follows the animation. Returns the eye object or None."""
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    mw = mesh.matrix_world
    inv = mw.inverted()
    co = [v.co for v in mesh.data.vertices]
    ymin = min(v.y for v in co)
    zmin, zmax = min(v.z for v in co), max(v.z for v in co)
    best = None
    for i in range(13):
        z = zmin + (zmax - zmin) * (0.45 + 0.04 * i)
        for x in (-0.04, 0.0, 0.04):
            o_l = Vector((x * (zmax - zmin), ymin - 2.0, z))
            ok, loc, nrm, fi = mesh.evaluated_get(dg).ray_cast(o_l, Vector((0, 1, 0)))
            if ok and (best is None or loc.y < best[0].y - 1e-4):
                best = (loc, nrm)
    if best is None:
        return None
    loc_l, n_l = best
    loc = mw @ loc_l
    nrm = (mw.to_3x3() @ n_l).normalized()
    r = 0.065 * height
    bpy.ops.mesh.primitive_circle_add(vertices=32, radius=r, fill_type='NGON', location=loc + nrm * 0.006,
                                      calc_uvs=True)
    eye = bpy.context.object
    eye.name = mesh.name + '_eye'
    eye.rotation_euler = nrm.to_track_quat('Z', 'Y').to_euler()
    eye.data.materials.append(_sell_eye_material())
    for c_ in list(eye.users_collection):
        c_.objects.unlink(eye)
    for c_ in mesh.users_collection:
        c_.objects.link(eye)
    if arm is not None and arm.data.bones:
        bpy.context.view_layer.update()
        bn = min(arm.data.bones, key=lambda b: ((arm.matrix_world @ b.head_local) - loc).length
                 + ((arm.matrix_world @ b.tail_local) - loc).length)
        mwe = eye.matrix_world.copy()
        eye.parent, eye.parent_type, eye.parent_bone = arm, 'BONE', bn.name
        bpy.context.view_layer.update()
        eye.matrix_world = mwe
    return eye

def _shard_rim_material():
    m = bpy.data.materials.get('shard_rim')
    if m:
        return m
    m = bpy.data.materials.new('shard_rim')
    m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (0.3, 0.0, 0.0, 1)
    b.inputs['Emission Color'].default_value = (1.0, 0.08, 0.03, 1)
    b.inputs['Emission Strength'].default_value = 8.0
    return m


def shatter(mesh, frame, impact, direction, n=26, power=4.0, coll=None, seed=0, floor=0.0, life=1.4, fps=30,
            whole=True):
    """Burst a Liquidator into red-rimmed polygon shards at `frame`.

    The deformed mesh at that frame is split into `n` Voronoi clusters of faces; each becomes its own object
    (thin solidify, glowing red rim), keyframed ballistically: thrown along `direction` and away from `impact`,
    tumbling, bouncing on the floor with friction, shrinking away over the last 0.5 s. The bot (mesh and armature
    children) is hidden from `frame` on. Deterministic: no rigid-body cache. Returns the shard objects."""
    import random
    import bmesh
    from mathutils import Matrix
    rng = random.Random(seed)
    sc = bpy.context.scene
    sc.frame_set(frame)
    dg = bpy.context.evaluated_depsgraph_get()
    ev = mesh.evaluated_get(dg)
    me = ev.to_mesh()
    mw = ev.matrix_world.copy()
    wverts = [mw @ v.co for v in me.vertices]
    polys = [(list(p.vertices), p.material_index, [tuple(me.uv_layers.active.data[li].uv) for li in p.loop_indices]
              if me.uv_layers else None) for p in me.polygons]
    centers = [sum((wverts[i] for i in vs), Vector()) / len(vs) for vs, _, _ in polys]
    ev.to_mesh_clear()
    seeds = [centers[rng.randrange(len(centers))] for _ in range(n)]
    groups = {}
    for pi, cn in enumerate(centers):
        k = min(range(n), key=lambda j: (cn - seeds[j]).length_squared)
        groups.setdefault(k, []).append(pi)
    impact, direction = Vector(impact), Vector(direction).normalized()
    rim = _shard_rim_material()
    mats = list(mesh.data.materials)
    shards = []
    g = 9.81
    for k, pis in groups.items():
        cen = sum((centers[p] for p in pis), Vector()) / len(pis)
        bm = bmesh.new()
        vmap = {}
        uvl = bm.loops.layers.uv.new('UVMap')
        for p in pis:
            vs, mi, uvs = polys[p]
            bv = []
            for i in vs:
                if i not in vmap:
                    vmap[i] = bm.verts.new(wverts[i] - cen)
                bv.append(vmap[i])
            try:
                f = bm.faces.new(bv)
            except ValueError:
                continue
            f.material_index = mi
            f.smooth = False
            if uvs:
                for lp, uv in zip(f.loops, uvs):
                    lp[uvl].uv = uv
        sm = bpy.data.meshes.new('shard')
        bm.to_mesh(sm)
        bm.free()
        for m_ in mats:
            sm.materials.append(m_)
        sm.materials.append(rim)
        ob = bpy.data.objects.new('%s_shard%02d' % (mesh.name, k), sm)
        (coll or sc.collection).objects.link(ob)
        so = ob.modifiers.new('thick', 'SOLIDIFY')
        so.thickness = 0.025
        so.use_rim = True
        so.material_offset_rim = len(sm.materials) - 1
        # ballistic flight
        away = (cen - impact)
        away = away.normalized() if away.length > 1e-4 else direction
        v = direction * power * rng.uniform(0.5, 1.1) + away * rng.uniform(0.8, 2.4) + Vector((0, 0, rng.uniform(1.0, 3.0)))
        w = Vector((rng.uniform(-14, 14), rng.uniform(-14, 14), rng.uniform(-10, 10)))
        p, rot = cen.copy(), Vector((0, 0, 0))
        r = max((v_.co.length for v_ in sm.vertices), default=0.05) * 0.5
        dt = 1.0 / fps
        nfr = int(life * fps)
        ob.hide_render = ob.hide_viewport = True
        ob.keyframe_insert('hide_render', frame=frame - 1)
        ob.keyframe_insert('hide_viewport', frame=frame - 1)
        ob.hide_render = ob.hide_viewport = False
        ob.keyframe_insert('hide_render', frame=frame)
        ob.keyframe_insert('hide_viewport', frame=frame)
        for i in range(nfr + 1):
            fr = frame + i
            ob.location = p
            ob.rotation_euler = rot
            s = 1.0 if i < nfr - 15 else max(0.0, (nfr - i) / 15.0)
            ob.scale = (s, s, s)
            for path in ('location', 'rotation_euler', 'scale'):
                ob.keyframe_insert(path, frame=fr)
            v.z -= g * dt
            p = p + v * dt
            rot = rot + w * dt
            if p.z < floor + r:                       # bounce with friction
                p.z = floor + r
                if v.z < 0:
                    v.z = -v.z * 0.3
                v.x *= 0.6
                v.y *= 0.6
                w *= 0.5
        ob.hide_render = ob.hide_viewport = True
        ob.keyframe_insert('hide_render', frame=frame + nfr + 1)
        ob.keyframe_insert('hide_viewport', frame=frame + nfr + 1)
        shards.append(ob)
    # hide the bot itself from the burst on (whole=False: only this mesh - a part breaking off a body that stays)
    root = mesh
    while root.parent is not None:
        root = root.parent
    bot_objs = ([root] + list(root.children_recursive)) if whole else [mesh]
    for ob in bot_objs:
        for path in ('hide_render', 'hide_viewport'):
            setattr(ob, path, False)
            ob.keyframe_insert(path, frame=frame - 1)
            setattr(ob, path, True)
            ob.keyframe_insert(path, frame=frame)
        setattr(ob, 'hide_viewport', False)        # keep it selectable in the file; render visibility is keyed
    return shards


def surface_offset(mesh, frame, toward, z=None):
    """World vector from the bot's root to the point of its (deformed) skin nearest the direction `toward`
    (a world direction pointing from the bot to whatever will touch it), measured at `frame`."""
    sc = bpy.context.scene
    sc.frame_set(frame)
    dg = bpy.context.evaluated_depsgraph_get()
    ev = mesh.evaluated_get(dg)
    me = ev.to_mesh()
    mw = ev.matrix_world
    pts = [mw @ v.co for v in me.vertices]
    ev.to_mesh_clear()
    root = mesh
    while root.parent is not None:
        root = root.parent
    base = root.matrix_world.translation
    d = Vector(toward).normalized()
    cen = sum(pts, Vector()) / len(pts)
    # the skin point furthest along d, near the line through the centroid (within a 12 cm tube)
    if z is not None:                       # walker: the skin at the blow's height (clamped into the body's span)
        zlo, zhi = min(p.z for p in pts), max(p.z for p in pts)
        zc = min(max(z, zlo + 0.05), zhi - 0.03)
        band = [p for p in pts if abs(p.z - zc) < 0.08]
    else:
        band = [p for p in pts if ((p - cen) - d * (p - cen).dot(d)).length < 0.12]
    best = max(band or pts, key=lambda p: p.dot(d))
    return best - base


def nearest_skin(mesh, frame, p):
    from mathutils.bvhtree import BVHTree
    bpy.context.scene.frame_set(frame)
    dg = bpy.context.evaluated_depsgraph_get()
    ev = mesh.evaluated_get(dg)
    me = ev.to_mesh()
    mw = ev.matrix_world
    bvh = BVHTree.FromPolygons([mw @ v.co for v in me.vertices], [q.vertices for q in me.polygons])
    ev.to_mesh_clear()
    return bvh.find_nearest(p)[0]


def _world_mesh(ob, dg):
    ev = ob.evaluated_get(dg)
    me = ev.to_mesh()
    mw = ev.matrix_world
    v = [mw @ x.co for x in me.vertices]
    f = [tuple(q.vertices) for q in me.polygons]
    ev.to_mesh_clear()
    return v, f


def first_contact(mesh, end0, u, frame, others, tip, arc=False, back=None, patch=0.10, pivot=None):
    """Where the bot must stop so that the FIRST thing it touches, travelling along u, is the strike tip.

    With the bot posed at `frame` and its root at end0, try approach lines shifted sideways (and vertically for
    fliers); for each, start `back` m behind, advance along u until any skin touches any skin of `others`
    (rays from the bot's vertices forward and from the others' vertices backward). Pick the line whose first
    contact point is nearest the tip. Returns (end, contact_point, miss) with miss = distance from the tip."""
    from mathutils.bvhtree import BVHTree
    from mathutils import Matrix
    sc = bpy.context.scene
    sc.frame_set(frame)
    dg = bpy.context.evaluated_depsgraph_get()
    bv0, bf = _world_mesh(mesh, dg)
    pivot = Vector(pivot) if pivot is not None else sum(bv0, Vector()) / len(bv0)
    ov, of = [], []
    for ob in others:
        v, f = _world_mesh(ob, dg)
        n = len(ov)
        ov += v
        of += [tuple(i + n for i in q) for q in f]
    oth_bvh = BVHTree.FromPolygons(ov, of)
    if back is None:                     # far enough back to clear both objects whatever the first guess
        ext = lambda pts: max(p.dot(u) for p in pts) - min(p.dot(u) for p in pts)
        back = 0.3 + ext(bv0) + ext(ov)
    side = Vector((-u.y, u.x, 0)).normalized()
    up = u.cross(side).normalized()
    offs = [side * a for a in (0, 0.035, -0.035, 0.07, -0.07, 0.105, -0.105, 0.14, -0.14, 0.21, -0.21, 0.28, -0.28,
                               0.36, -0.36)]
    if arc:
        offs += [side * a + up * b for a in (0, 0.1, -0.1, 0.2, -0.2) for b in (0.08, -0.08, 0.16, -0.16, 0.25, -0.25)]
    best = None
    for dyaw in (0.0, 0.12, -0.12, 0.24, -0.24):         # a slight turn changes which face meets the blow
        R = Matrix.Rotation(dyaw, 3, 'Z')
        bv = [pivot + R @ (v - pivot) for v in bv0]
        bot_bvh = BVHTree.FromPolygons(bv, bf)
        best = _scan(bv, bot_bvh, ov, oth_bvh, offs, u, back, tip, end0, best, dyaw, pivot)
    if best is None:
        return end0, tip, 1e9, 0.0
    return best[1], best[2], best[3], best[4]


def _scan(bv, bot_bvh, ov, oth_bvh, offs, u, back, tip, end0, best, dyaw, pivot):
    for o in offs:
        sh = o - u * back
        t, cp = 1e9, None
        for v in bv:                                     # bot skin forward into the others
            h = oth_bvh.ray_cast(v + sh, u, back + 0.6)
            if h[0] is not None and h[3] < t:
                t, cp = h[3], h[0]
        for v in ov:                                     # others' skin backward into the bot
            h = bot_bvh.ray_cast(v - sh, -u, back + 0.6)
            if h[0] is not None and h[3] < t:
                t, cp = h[3], v
        if cp is None:
            continue
        miss = (cp - tip).length
        score = miss + 0.15 * o.length + 0.05 * abs(dyaw)
        if best is None or score < best[0]:
            best = (score, end0 + sh + u * t, cp, miss, dyaw)
    return best


def meet(root, mesh, contact, frame, start, arc=0.0, fps=30, t_travel=None, shatter_on_hit=True, others=None,
         via=None, speed=4.0, **kw):
    """Key `root` to travel from `start` so that the bot's skin touches `contact` (a world point: the fist or foot
    of a strike) exactly on `frame`; optional upward `arc` (m) for swooping birds. Then shatter it there.
    The fighter's blow is fixed first (choreo solve + bake); the bot is placed to meet it, so contact is exact."""
    contact, start = Vector(contact), Vector(start)
    run = contact - start
    flat = Vector((run.x, run.y, 0))
    yaw = root.get('rz0', 0.0) + math.atan2(flat.y, flat.x) + math.pi / 2   # turn the model's front onto the travel
    root.rotation_euler.z = yaw
    root.location = start
    eye = bpy.data.objects.get(mesh.name + '_eye')
    if eye is not None:                         # make sure the face (the eye) leads: flip if it trails
        bpy.context.view_layer.update()
        if (eye.matrix_world.translation - root.matrix_world.translation).dot(flat) < 0:
            yaw += math.pi
            root.rotation_euler.z = yaw
    if arc:
        off = surface_offset(mesh, frame, -run.normalized())
    else:                                                       # walkers stay on the floor
        off = surface_offset(mesh, frame, -flat.normalized(), z=contact.z)
    end = contact - off
    if not arc:
        end.z = start.z
    dist = (end - start).length
    if t_travel is None:
        t_travel = max(0.4, dist / 5.0)
    f0 = frame - int(round(t_travel * fps))

    def key(end):
        for fr in range(f0, frame + 1):
            u = (fr - f0) / max(1, frame - f0)
            e = u * u * (3 - 2 * u) * 0.35 + u * 0.65             # mostly linear, eased: a committed charge
            root.location = start.lerp(end, e) + Vector((0, 0, arc * 4 * u * (1 - u)))
            root.rotation_euler.z = yaw
            root.keyframe_insert('location', frame=fr)
            root.keyframe_insert('rotation_euler', frame=fr)

    gap = None
    if others:
        key(end)
        u = (end - start).normalized()
        bpy.context.view_layer.update()
        end, cp, gap, dyaw = first_contact(mesh, end, u, frame, others, contact, arc=bool(arc),
                                           pivot=root.matrix_world.translation.copy())
        if not arc:
            end.z = start.z
        yaw += dyaw
        key(end)
    else:
        for _ in range(5):                # no bodies given: close the skin gap onto the contact point
            key(end)
            g = contact - nearest_skin(mesh, frame, contact)
            if not arc:
                g.z = 0.0
            gap = g.length
            if gap < 0.004:
                break
            end = end + g
    meet.last_gap = gap
    # the run-in before the charge: along `via` (first point = where it appears, e.g. the burst shutter) to start,
    # keyed backwards from f0 at `speed`, each leg facing its direction of travel
    if via:
        pts = [Vector((p[0], p[1], p[2] if len(p) > 2 else start.z)) for p in via] + [start]
        f = f0
        prev = yaw
        for a_, b_ in reversed(list(zip(pts[:-1], pts[1:]))):
            n = max(1, int(round((b_ - a_).length / speed * fps)))
            dv = b_ - a_
            yl = root.get('rz0', 0.0) + math.atan2(dv.y, dv.x) + math.pi / 2 + (yaw - (root.get('rz0', 0.0) + math.atan2(flat.y, flat.x) + math.pi / 2))
            yl += 2 * math.pi * round((prev - yl) / (2 * math.pi))      # unwrap: never spin the long way
            prev = yl
            for i in range(n, -1, -1):
                root.location = a_.lerp(b_, i / n)
                root.rotation_euler.z = yl
                root.keyframe_insert('location', frame=f - (n - i))
                root.keyframe_insert('rotation_euler', frame=f - (n - i))
            f -= n
        f0 = f
    # hidden until it enters
    objs = [root] + list(root.children_recursive)
    for ob in objs:
        ob.hide_render = True
        ob.keyframe_insert('hide_render', frame=0)
        ob.keyframe_insert('hide_render', frame=max(0, f0 - 1))
        ob.hide_render = False
        ob.keyframe_insert('hide_render', frame=f0)
    if shatter_on_hit:
        back = -run.normalized()                                    # the blow throws it back the way it came
        back.z += 0.2
        return shatter(mesh, frame + 1, contact, back, **kw)
    return None


def run_to(root, mesh, via, end, frame_arrive, hold_until, speed=4.2, face_to=None, fps=30):
    """Key a bot running along `via` (first point = where it appears) to `end`, arriving on frame_arrive, then
    standing there (facing `face_to`, if given) until hold_until. Hidden before it appears."""
    pts = [Vector((p[0], p[1], 0.0)) for p in via] + [Vector((end[0], end[1], 0.0))]
    rz0 = root.get('rz0', 0.0)

    def yaw_of(d):
        return rz0 + math.atan2(d.y, d.x) + math.pi / 2

    eye = bpy.data.objects.get(mesh.name + '_eye')
    flip = 0.0
    if eye is not None:                         # make sure the face (the eye) leads, as in meet()
        d = pts[-1] - pts[-2]
        root.rotation_euler.z = yaw_of(d)
        bpy.context.view_layer.update()
        if (eye.matrix_world.translation - root.matrix_world.translation).dot(d) < 0:
            flip = math.pi
    keys = []                                    # (frame, location, yaw), built backwards from the arrival
    f = frame_arrive
    prev = None
    for a_, b_ in reversed(list(zip(pts[:-1], pts[1:]))):
        n = max(1, int(round((b_ - a_).length / speed * fps)))
        y = yaw_of(b_ - a_) + flip
        if prev is not None:
            y += 2 * math.pi * round((prev - y) / (2 * math.pi))
        prev = y
        for i in range(n, -1, -1):
            keys.append((f - (n - i), a_.lerp(b_, i / n), y))
        f -= n
    f0 = f
    for fr, loc, y in sorted(keys, key=lambda k: k[0]):
        root.location = loc
        root.rotation_euler.z = y
        root.keyframe_insert('location', frame=fr)
        root.keyframe_insert('rotation_euler', frame=fr)
    if face_to is not None:                      # turn to face the target over 6 frames, then hold
        d = Vector((face_to[0], face_to[1], 0)) - pts[-1]
        y = yaw_of(d) + flip
        y += 2 * math.pi * round((prev - y) / (2 * math.pi))
        root.rotation_euler.z = y
        root.keyframe_insert('rotation_euler', frame=frame_arrive + 6)
    root.location = pts[-1]
    root.keyframe_insert('location', frame=hold_until)
    for ob in [root] + list(root.children_recursive):
        ob.hide_render = True
        ob.keyframe_insert('hide_render', frame=0)
        ob.keyframe_insert('hide_render', frame=max(0, f0 - 1))
        ob.hide_render = False
        ob.keyframe_insert('hide_render', frame=f0)
    return f0


def slice_bot(mesh, frame, point, normal, coll=None, life=1.6, fps=30, seed=0, floor=0.0):
    """Swordcat's clean cut: the posed bot at `frame` is split by the plane (point, normal) into two halves with
    glowing red caps on the cut faces; the halves slide apart along the cut (the upper one slipping off), tumble and
    fall, then shrink away. The bot itself is hidden from `frame`. Returns the two half objects."""
    import bmesh
    import random
    rng = random.Random(seed)
    sc = bpy.context.scene
    sc.frame_set(frame)
    dg = bpy.context.evaluated_depsgraph_get()
    ev = mesh.evaluated_get(dg)
    src = ev.to_mesh()
    mw = ev.matrix_world.copy()
    point, normal = Vector(point), Vector(normal).normalized()
    rim = _shard_rim_material()
    halves = []
    for side in (1, -1):
        bm = bmesh.new()
        bm.from_mesh(src)
        bm.transform(mw)
        geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
        res = bmesh.ops.bisect_plane(bm, geom=geom, plane_co=point, plane_no=normal * side,
                                     clear_outer=True, clear_inner=False)
        cut_edges = [e for e in res['geom_cut'] if isinstance(e, bmesh.types.BMEdge)]
        caps = bmesh.ops.holes_fill(bm, edges=cut_edges, sides=0)
        cen = sum((v.co for v in bm.verts), Vector()) / max(1, len(bm.verts))
        for v in bm.verts:
            v.co -= cen
        me = bpy.data.meshes.new('%s_half%d' % (mesh.name, side))
        bm.to_mesh(me)
        ncap = len(caps['faces'])
        for m_ in mesh.data.materials:
            me.materials.append(m_)
        me.materials.append(rim)
        bm.free()
        # the cap faces are the last ones created: give them the glowing rim material
        for p_ in me.polygons[len(me.polygons) - ncap:]:
            p_.material_index = len(me.materials) - 1
        ob = bpy.data.objects.new(me.name, me)
        (coll or sc.collection).objects.link(ob)
        so = ob.modifiers.new('cut_glow', 'SOLIDIFY')        # open shells: the cut edges get a glowing red rim
        so.thickness, so.use_rim = 0.025, True
        so.material_offset_rim = len(me.materials) - 1
        # flight: slide apart along the cut plane (the upper half slips off), then gravity and tumble
        slip = (normal.cross(Vector((0, 0, 1)))).normalized() if abs(normal.z) < 0.95 else Vector((1, 0, 0))
        v = normal * side * rng.uniform(0.9, 1.5) + slip * side * rng.uniform(0.6, 1.2) + Vector((0, 0, 0.8 if side > 0 else 0.2))
        w = Vector((rng.uniform(-2, 2), rng.uniform(-2, 2), rng.uniform(-1.5, 1.5))) * (1.5 if side > 0 else 0.8)
        p, rot = cen.copy(), Vector()
        nfr = int(life * fps)
        ob.hide_render = True
        ob.keyframe_insert('hide_render', frame=frame - 1)
        ob.hide_render = False
        ob.keyframe_insert('hide_render', frame=frame)
        for i in range(nfr + 1):
            ob.location, ob.rotation_euler = p, rot
            s = 1.0 if i < nfr - 12 else max(0.0, (nfr - i) / 12.0)
            ob.scale = (s, s, s)
            for path in ('location', 'rotation_euler', 'scale'):
                ob.keyframe_insert(path, frame=frame + i)
            if i > 3:                                       # a beat of stillness: the cut lands before it falls
                v.z -= 9.81 / fps
                p = p + v / fps
                rot = rot + w / fps
            if p.z < floor + 0.15:
                p.z = floor + 0.15
                v = Vector((v.x * 0.5, v.y * 0.5, -v.z * 0.25))
                w *= 0.5
        halves.append(ob)
    ev.to_mesh_clear()
    root = mesh
    while root.parent is not None:
        root = root.parent
    for ob in [root] + list(root.children_recursive):
        for path in ('hide_render', 'hide_viewport'):
            setattr(ob, path, False)
            ob.keyframe_insert(path, frame=frame - 1)
            setattr(ob, path, True)
            ob.keyframe_insert(path, frame=frame)
        ob.hide_viewport = False
    return halves
