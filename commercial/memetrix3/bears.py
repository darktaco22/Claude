"""Bear-market enforcers: the Episode 3 enemies. Big bipedal bears in riot gear with a red SELL visor, built on a
Mixamo-named humanoid skeleton (Giga's, scaled up) so the whole fight engine works on them: mocap brawls, skin
contact, hit reactions, the 3-pass review.

    arm = bears.build_bear('bear1', chars_blend_rig='giga_rig', scale=1.3)

Body: metaball capsules and ellipsoids placed on the bones (belly, chest, thick limbs, paws, a snouted head, round
ears) fused into one smooth surface, converted to a mesh and skinned with automatic weights. Fur: a brown shader
with noise-driven colour variation and a fine bump. Gear (parented to bones, so it moves rigidly): a helmet with a
glowing red visor band reading SELL, a chest vest, shoulder pads. The rig faces -Y like every Mixamo rig here.
"""
import math
import os

import bpy
from mathutils import Matrix, Vector

PRE = 'mixamorig:'
RK = 1.7            # metaball radii describe the field, not the skin: inflate so the visible body is bulky
TEX3 = os.path.join(os.environ.get('W', os.path.expanduser('~/mx_work')), 'tex3')


def _mat(name, color, rough=0.6, metal=0.0, emit=None, strength=0.0):
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*color, 1)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    if emit:
        b.inputs['Emission Color'].default_value = (*emit, 1)
        b.inputs['Emission Strength'].default_value = strength
    return m


def fur_material(name='bear_fur', base=(0.075, 0.04, 0.022)):
    """Brown fur: noise-varied colour (darker in the creases, lighter tips), a fine streaky bump, a soft sheen."""
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    tc = nt.nodes.new('ShaderNodeTexCoord')
    nz = nt.nodes.new('ShaderNodeTexNoise')
    nz.inputs['Scale'].default_value = 9.0
    nz.inputs['Detail'].default_value = 8.0
    nt.links.new(tc.outputs['Object'], nz.inputs['Vector'])
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].color = (base[0] * 0.55, base[1] * 0.55, base[2] * 0.55, 1)
    ramp.color_ramp.elements[1].color = (base[0] * 1.6, base[1] * 1.5, base[2] * 1.4, 1)
    nt.links.new(nz.outputs['Fac'], ramp.inputs['Fac'])
    attr = nt.nodes.new('ShaderNodeAttribute')                   # 'muzzle': the lighter tan snout (build_bear)
    attr.attribute_name = 'muzzle'
    tan = nt.nodes.new('ShaderNodeMix')
    tan.data_type = 'RGBA'
    tan.inputs['B'].default_value = (0.32, 0.2, 0.11, 1)
    nt.links.new(attr.outputs['Fac'], tan.inputs['Factor'])
    nt.links.new(ramp.outputs['Color'], tan.inputs['A'])
    nt.links.new(tan.outputs['Result'], b.inputs['Base Color'])
    streak = nt.nodes.new('ShaderNodeTexWave')                  # fur strands: fine streaky bump
    streak.wave_type = 'BANDS'
    streak.bands_direction = 'Z'
    streak.inputs['Scale'].default_value = 60.0
    streak.inputs['Distortion'].default_value = 12.0
    nt.links.new(tc.outputs['Object'], streak.inputs['Vector'])
    bump = nt.nodes.new('ShaderNodeBump')
    bump.inputs['Strength'].default_value = 0.35
    nt.links.new(streak.outputs['Fac'], bump.inputs['Height'])
    nt.links.new(bump.outputs['Normal'], b.inputs['Normal'])
    b.inputs['Roughness'].default_value = 0.85
    b.inputs['Sheen Weight'].default_value = 0.6
    b.inputs['Sheen Tint'].default_value = (0.9, 0.75, 0.6, 1)
    return m


def _bone(arm, name):
    b = arm.data.bones[PRE + name]
    mw = arm.matrix_world
    return mw @ b.head_local, mw @ b.tail_local


def _capsule(mb, a, b, r):
    """A metaball capsule from point a to point b, radius r."""
    el = mb.elements.new(type='CAPSULE')
    mid = (a + b) / 2
    d = b - a
    el.co = mid
    el.radius = r * RK
    el.size_x = max(0.001, d.length / 2)
    el.rotation = Vector((1, 0, 0)).rotation_difference(d.normalized()) if d.length > 1e-6 else el.rotation
    el.stiffness = 2.0
    return el


def _ellipsoid(mb, c, r, sx, sy, sz, stiff=2.0):
    el = mb.elements.new(type='ELLIPSOID')
    el.co = c
    el.radius = r * RK
    el.size_x, el.size_y, el.size_z = sx, sy, sz
    el.stiffness = stiff
    return el


def build_bear(name='bear', chars_rig='giga_rig', scale=1.3, loc=(0, 0, 0), coll=None):
    """Copy a humanoid rig, scale it up, fuse a bear body around its bones, skin it, add the riot gear.
    Returns the armature object."""
    src = bpy.data.objects[chars_rig]
    arm = src.copy()
    arm.data = src.data.copy()
    arm.animation_data_clear()
    arm.name = name + '_rig'
    (coll or bpy.context.scene.collection).objects.link(arm)
    arm.location = loc
    arm.scale = (src.scale[0] * scale,) * 3
    arm.data.pose_position = 'REST'                               # everything is built and parented at rest
    bpy.context.view_layer.update()
    P = lambda bn: _bone(arm, bn)
    hips, _ = P('Hips')
    sp2h, sp2t = P('Spine2')
    neck, _ = P('Neck')
    head, head_t = P('Head')
    H = head.z - arm.location.z                                  # the head bone's height (~1.9 m): proportions unit
    hc = head + Vector((0, 0, 0.085 * H))                        # centre of the skull (raised: a distinct head)
    # --- the body, as fused metaballs (built at the armature's rest pose, world space)
    mbd = bpy.data.metaballs.new(name + '_mb')
    mbd.resolution = mbd.render_resolution = 0.035 * scale
    mbd.threshold = 0.35                                          # low: neighbouring parts fuse into one body
    mb = bpy.data.objects.new(name + '_mb', mbd)
    bpy.context.scene.collection.objects.link(mb)
    belly = hips.lerp(sp2h, 0.45) + Vector((0, -0.06 * H, 0))
    _ellipsoid(mbd, belly, 0.17 * H, 1.0, 0.85, 1.15)            # the big belly
    _ellipsoid(mbd, sp2h.lerp(sp2t, 0.5), 0.15 * H, 1.35, 0.85, 1.0)   # chest and shoulder mass
    _capsule(mbd, neck, neck.lerp(hc, 0.6), 0.055 * H)           # neck (slimmer than the skull: a readable head)
    _ellipsoid(mbd, hc, 0.078 * H, 1.05, 1.0, 0.95)                # head
    _ellipsoid(mbd, hc + Vector((0, -0.15 * H, -0.045 * H)), 0.04 * H, 0.85, 1.7, 0.75)    # snout
    for sd in (-1, 1):
        _ellipsoid(mbd, hc + Vector((sd * 0.07 * H, 0.01 * H, 0.075 * H)), 0.03 * H, 1.0, 0.6, 1.0)   # ears
    for sd in ('Left', 'Right'):
        a0, _ = P(sd + 'Arm')
        a1, _ = P(sd + 'ForeArm')
        a2, a3 = P(sd + 'Hand')
        _capsule(mbd, a0, a1, 0.055 * H)
        _capsule(mbd, a1, a2, 0.047 * H)
        _ellipsoid(mbd, a2.lerp(a3, 0.6), 0.042 * H, 1.1, 0.9, 1.0)   # paw
        l0, _ = P(sd + 'UpLeg')
        l1, _ = P(sd + 'Leg')
        l2, l3 = P(sd + 'Foot')
        _capsule(mbd, l0, l1, 0.07 * H)
        _capsule(mbd, l1, l2, 0.055 * H)
        _ellipsoid(mbd, l2.lerp(l3, 0.5) + Vector((0, 0, -0.01 * H)), 0.045 * H, 0.9, 1.5, 0.6)   # big hind paw
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(mb.evaluated_get(dg))
    bpy.data.objects.remove(mb)
    body = bpy.data.objects.new(name + '_body', me)
    (coll or bpy.context.scene.collection).objects.link(body)
    for p in me.polygons:
        p.use_smooth = True
    body.data.materials.append(fur_material())
    snout = hc + Vector((0, -0.17 * H, -0.045 * H))
    mz = me.attributes.new('muzzle', 'FLOAT', 'POINT')
    for i, v in enumerate(me.vertices):
        d = ((v.co - snout) * Vector((1.0, 0.7, 1.0))).length / (0.075 * H)
        mz.data[i].value = max(0.0, min(1.0, 1.6 - 1.6 * d)) ** 1.5
    # dark nose and claws: a few extra pieces, rigid on their bones
    bpy.context.view_layer.objects.active = None
    for ob in bpy.context.selected_objects:
        ob.select_set(False)
    body.select_set(True)
    arm.select_set(True)
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.parent_set(type='ARMATURE_AUTO')               # automatic skin weights
    # the skull's real size on the skin (the field radius is not the surface): gear is fitted to it
    sk = [body.matrix_world @ v.co for v in me.vertices if (body.matrix_world @ v.co - hc).length < 0.2 * H]
    cran = [p for p in sk if p.y > hc.y - 0.06 * H and p.z > hc.z - 0.02 * H]     # the cranium, not the snout
    skull_r = max(((p - hc) * Vector((1, 1, 0))).length for p in cran) if cran else 0.1 * H
    nose_tip = min(sk, key=lambda p: p.y) if sk else hc + Vector((0, -0.15 * H, 0))
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.022 * H, location=nose_tip + Vector((0, 0.008 * H, 0.004 * H)))
    nose = bpy.context.object
    nose.name = name + '_nose'
    nose.scale = (1.3, 0.9, 0.8)
    nose.data.materials.append(_mat('bear_nose', (0.01, 0.01, 0.01), rough=0.15))
    for col in list(nose.users_collection):
        col.objects.unlink(nose)
    (coll or bpy.context.scene.collection).objects.link(nose)
    _on_bone(nose, arm, 'Head')
    _claws(body, arm, name, H, coll)
    _vest(body, arm, name, H, hips, neck, coll)
    _gear(arm, name, H, coll, hc=hc, skull_r=skull_r)
    arm.data.pose_position = 'POSE'
    return arm


def _claws(body, arm, name, H, coll):
    """Three dark claws on the front of each paw (along the hand) and each hind paw (forward, -Y)."""
    mat = _mat('bear_claw', (0.02, 0.018, 0.015), rough=0.3)
    vs = [body.matrix_world @ v.co for v in body.data.vertices]
    for sd in ('Left', 'Right'):
        for bone, fwd_of in (('Hand', lambda a, b: (b - a).normalized()), ('Foot', lambda a, b: Vector((0, -1, 0)))):
            a, b = _bone(arm, sd + bone)
            d = fwd_of(a, b)
            near = [p for p in vs if (p - a).length < 0.12 * H]
            if not near:
                continue
            tip = max(near, key=lambda p: (p - a).dot(d))
            side = d.cross(Vector((0, 0, 1)) if abs(d.z) < 0.9 else Vector((0, 1, 0))).normalized()
            for k in (-1, 0, 1):
                base = tip + side * (k * 0.018 * H) - d * 0.006 * H
                if bone == 'Foot':
                    base.z = max(base.z, 0.012 * H)
                bpy.ops.mesh.primitive_cone_add(radius1=0.008 * H, radius2=0.0, depth=0.035 * H, vertices=8,
                                                location=base + d * 0.0175 * H)
                c = bpy.context.object
                c.name = '%s_claw%s%s%d' % (name, sd, bone, k + 1)
                c.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
                c.data.materials.append(mat)
                for col in list(c.users_collection):
                    col.objects.unlink(c)
                (coll or bpy.context.scene.collection).objects.link(c)
                _on_bone(c, arm, sd + bone)


def _vest(body, arm, name, H, hips, neck, coll):
    """A tactical vest cut from the bear's own skin (torso band, arms and legs removed), pushed out and thickened: it
    hugs the body and deforms with it, unlike a rigid box."""
    z0, z1 = hips.z + 0.06 * H, neck.z - 0.1 * H          # collar well below the snout
    vest = body.copy()
    vest.data = body.data.copy()
    vest.name = name + '_vest'
    (coll or bpy.context.scene.collection).objects.link(vest)
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(vest.data)
    # clean cuts: planes below the neck, above the legs, and inside each shoulder (the arms stay bare)
    inv = vest.matrix_world.inverted()
    la, _ = _bone(arm, 'LeftArm')
    ra, _ = _bone(arm, 'RightArm')
    cx, xs = (la.x + ra.x) / 2, abs(la.x - ra.x) / 2 * 0.95
    for co, no in (((0, 0, z1), (0, 0, 1)), ((0, 0, z0), (0, 0, -1)), ((cx + xs, 0, 0), (1, 0, 0)),
                   ((cx - xs, 0, 0), (-1, 0, 0))):
        pc = inv @ Vector(co)
        pn = (inv.to_3x3() @ Vector(no)).normalized()
        bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=pc, plane_no=pn,
                               clear_outer=True)
    bm.to_mesh(vest.data)
    bm.free()
    vest.data.materials.clear()
    vest.data.materials.append(_mat('riot_pad', (0.06, 0.065, 0.07), rough=0.55, metal=0.2))
    # the copy keeps the armature modifier and weights; offset off the fur, then give it thickness and soft edges
    d = vest.modifiers.new('off', 'DISPLACE')
    d.strength, d.mid_level = 0.03 * H, 0.0
    so = vest.modifiers.new('thick', 'SOLIDIFY')
    so.thickness, so.offset = 0.025 * H, 1.0
    bv = vest.modifiers.new('round', 'BEVEL')
    bv.width, bv.segments, bv.limit_method = 0.006 * H, 2, 'ANGLE'
    return vest


def _on_bone(ob, arm, bone):
    bpy.context.view_layer.update()                       # the object's scale must be in matrix_world first
    mw = ob.matrix_world.copy()
    ob.parent, ob.parent_type, ob.parent_bone = arm, 'BONE', PRE + bone
    bpy.context.view_layer.update()
    ob.matrix_world = mw
    return ob


def _sell_visor():
    m = bpy.data.materials.get('sell_visor')
    if m:
        return m
    m = bpy.data.materials.new('sell_visor')
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (0.05, 0.0, 0.0, 1)
    b.inputs['Roughness'].default_value = 0.08
    b.inputs['Coat Weight'].default_value = 1.0
    tx = nt.nodes.new('ShaderNodeTexImage')
    path = os.path.join(TEX3, 'sell_ticker.png')
    if os.path.exists(path):
        tx.image = bpy.data.images.load(path, check_existing=True)
        mp = nt.nodes.new('ShaderNodeMapping')
        mp.inputs['Scale'].default_value = (0.5, 3.0, 1.0)
        mp.inputs['Location'].default_value = (0.0, -1.0, 0.0)
        drv = mp.inputs['Location'].driver_add('default_value', 0).driver
        drv.expression = 'frame * 0.006'
        nt.links.new(nt.nodes.new('ShaderNodeTexCoord').outputs['UV'], mp.inputs['Vector'])
        nt.links.new(mp.outputs['Vector'], tx.inputs['Vector'])
        mix = nt.nodes.new('ShaderNodeMix')
        mix.data_type = 'RGBA'
        mix.blend_type = 'ADD'
        mix.inputs['Factor'].default_value = 1.0
        mix.inputs['A'].default_value = (1.0, 0.04, 0.02, 1)
        nt.links.new(tx.outputs['Color'], mix.inputs['B'])
        nt.links.new(mix.outputs['Result'], b.inputs['Emission Color'])
    else:
        b.inputs['Emission Color'].default_value = (1.0, 0.04, 0.02, 1)
    b.inputs['Emission Strength'].default_value = 3.5
    return m


def _gear(arm, name, H, coll, hc=None, skull_r=None):
    """Riot helmet with the glowing SELL visor band, a chest vest, shoulder pads: rigid, on their bones."""
    c = coll or bpy.context.scene.collection
    shell = _mat('riot_black', (0.025, 0.027, 0.03), rough=0.35, metal=0.4)
    pad = _mat('riot_pad', (0.06, 0.065, 0.07), rough=0.55, metal=0.2)
    head, head_t = _bone(arm, 'Head')
    # helmet: a dome over the top of the head, ear holes left open by keeping it compact
    hc = hc if hc is not None else head + Vector((0, 0, 0.085 * H))
    R = (skull_r or 0.1 * H) + 0.02                               # just outside the fur
    bpy.ops.mesh.primitive_uv_sphere_add(radius=R, location=hc + Vector((0, 0.01 * H, 0.02 * H)),
                                         segments=32, ring_count=16)
    helm = bpy.context.object
    helm.name = name + '_helmet'
    helm.scale = (1.0, 1.05, 0.78)
    bm = helm.modifiers.new('cut', 'BOOLEAN')
    bpy.ops.mesh.primitive_cube_add(size=1, location=hc + Vector((0, 0, -R * 0.75)))
    cutter = bpy.context.object
    cutter.scale = (3 * R, 3 * R, 1.6 * R)
    bm.object = cutter
    bpy.context.view_layer.objects.active = helm
    bpy.ops.object.modifier_apply(modifier='cut')
    bpy.data.objects.remove(cutter)
    helm.data.materials.append(shell)
    for p in helm.data.polygons:
        p.use_smooth = True
    for col in list(helm.users_collection):
        col.objects.unlink(helm)
    c.objects.link(helm)
    _on_bone(helm, arm, 'Head')
    # visor band across the eyes: a curved strip in front of the face
    bpy.ops.mesh.primitive_cylinder_add(radius=R + 0.004, depth=0.035 * H, vertices=48,
                                        location=hc + Vector((0, 0.0, 0.015 * H)))
    vis = bpy.context.object
    vis.name = name + '_visor'
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='DESELECT')
    bpy.ops.object.mode_set(mode='OBJECT')
    for v in vis.data.vertices:                                   # keep only the front half (faces -Y)
        v.select = v.co.y > 0.01 * H
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.delete(type='VERT')
    bpy.ops.object.mode_set(mode='OBJECT')
    vis.data.uv_layers.new(name='UVMap') if not vis.data.uv_layers else None
    vis.data.materials.append(_sell_visor())
    for col in list(vis.users_collection):
        col.objects.unlink(vis)
    c.objects.link(vis)
    _on_bone(vis, arm, 'Head')
    # shoulder pads
    for sd in ('Left', 'Right'):
        a0, a1 = _bone(arm, sd + 'Arm')
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.065 * H, location=a0 + (a1 - a0) * 0.15 + Vector((0, 0, 0.03 * H)))
        sp = bpy.context.object
        sp.name = name + '_pad' + sd
        sp.scale = (1.0, 1.0, 0.55)
        sp.data.materials.append(shell)
        for p in sp.data.polygons:
            p.use_smooth = True
        for col in list(sp.users_collection):
            col.objects.unlink(sp)
        c.objects.link(sp)
        _on_bone(sp, arm, sd + 'Arm')


# ---------------------------------------------------------------------------------------------------------------
# Drop-in replacement for the glTF bots: import_bear() returns (armature, one skinned mesh) like bots.import_bot, and
# BearBot has Bot's interface (cycle / lunge / recoil / bake) but drives the humanoid rig with mocap, in place: the
# armature object is the root that bots.meet / bots.run_to move, so the clips' own travel is dropped.

def _ensure_rig(rig='giga_rig'):
    if rig in bpy.data.objects:
        return bpy.data.objects[rig]
    import shutil
    lib = os.path.join(os.environ.get('W', os.path.expanduser('~/mx_work')), 'bear_src.blend')
    if not os.path.exists(lib):                       # loading from the open file itself crashes Blender: use a copy
        shutil.copy(os.path.join(os.path.dirname(lib), 'chars.blend'), lib)
    with bpy.data.libraries.load(lib, link=False) as (src, dst):
        dst.objects = [rig]
    ob = dst.objects[0]
    ob.animation_data_clear()
    return ob                                             # not linked to the scene: only copied from


def _join_skinned(arm, name):
    """Everything on the bear (skin, vest, rigid gear on bones) as ONE mesh skinned to `arm`, so shatter/slice and
    first-contact tests see the whole silhouette."""
    vl = bpy.context.view_layer
    parts = [c for c in arm.children if c.type == 'MESH']
    body = next(c for c in parts if c.name.endswith('_body'))
    for ob in parts:
        if ob.parent_type == 'BONE':                         # rigid gear: weight every vertex to its bone
            bone = ob.parent_bone
            mw = ob.matrix_world.copy()
            ob.parent, ob.parent_type = None, 'OBJECT'
            ob.matrix_world = mw
            g = ob.vertex_groups.new(name=bone)
            g.add(range(len(ob.data.vertices)), 1.0, 'REPLACE')
        else:                                                # the vest: bake its offset / thickness / bevel at rest
            for m in list(ob.modifiers):
                if m.type == 'ARMATURE':
                    m.show_viewport = False
            vl.update()
            dg = bpy.context.evaluated_depsgraph_get()
            me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
            if ob is not body:
                old = ob.data
                ob.modifiers.clear()
                ob.data = me
                bpy.data.meshes.remove(old)
            for m in ob.modifiers:
                m.show_viewport = True
    for o in bpy.context.selected_objects:
        o.select_set(False)
    for ob in parts:
        if not ob.visible_get():
            ob.hide_set(False)
        ob.select_set(True)
    vl.objects.active = body
    bpy.ops.object.join()
    body.name = name + '_mesh'
    if body.parent is not arm:
        body.parent = arm
    if not any(m.type == 'ARMATURE' for m in body.modifiers):
        body.modifiers.new('rig', 'ARMATURE').object = arm
    return body


def import_bear(loc=(0, 0, 0), yaw=0.0, height=2.0, coll=None, name=None, seed=0):
    """A bear-market enforcer standing at loc facing yaw (0 = -Y like the bots). Returns (armature, mesh)."""
    import_bear.n = getattr(import_bear, 'n', 0) + 1
    name = name or 'bear%d' % import_bear.n
    src = _ensure_rig('giga_rig')
    linked = src.name in bpy.context.scene.objects
    if not linked:
        bpy.context.scene.collection.objects.link(src)
    rest = src.data.pose_position
    src.data.pose_position = 'REST'
    arm = build_bear(name, src.name, 1.3, (0, 0, 0), coll=None)
    src.data.pose_position = rest
    if not linked:
        bpy.context.scene.collection.objects.unlink(src)
    arm.data.pose_position = 'REST'
    mesh = _join_skinned(arm, name)
    bpy.context.view_layer.update()
    zs = [(mesh.matrix_world @ v.co).z for v in mesh.data.vertices]
    k = height / max(1e-6, max(zs) - min(zs))
    arm.scale = arm.scale * k
    arm.location = Vector(loc) - Vector((0, 0, min(zs) * k))
    arm.rotation_mode = 'XYZ'
    arm['rz0'] = arm.rotation_euler.z
    arm.rotation_euler.z += yaw
    arm.data.pose_position = 'POSE'
    for pb in arm.pose.bones:
        pb.rotation_mode = 'QUATERNION'
    if coll is not None:
        for o in [arm, mesh]:
            for u in list(o.users_collection):
                u.objects.unlink(o)
            coll.objects.link(o)
    arm['bear'] = True
    return arm, mesh


class BearBot:
    """Bot's interface on mocap: cycle(t0, t1, gait) loops 'run' (or 'guard' for idle), lunge(t) plays a swipe whose
    strike frame lands on t, recoil(t) a short stagger. Bone rotations only (plus hips height)."""
    GAIT = {'run': 'run', 'walk': 'run', 'fly': 'run', 'idle': 'guard'}
    STRIKES = ('haymaker', 'hook', 'jab_cross', 'uppercut')

    def __init__(self, arm, kind='bear', seed=0):
        import choreo
        self.arm, self.kind, self.seed = arm, kind, seed
        self.cycles, self.events = [], []
        self.choreo = choreo

    def cycle(self, t0, t1, gait='walk', speed=1.0):
        self.cycles.append((t0, t1, gait, speed))

    def lunge(self, t, power=1.0):
        self.events.append((t, 'lunge', power))

    def recoil(self, t, power=1.0):
        self.events.append((t, 'recoil', power))

    def _clip(self, move):
        return self.choreo.clip(self.arm, move)

    def _layers(self, t):
        """[(fade, clip, index)] active at t: each later layer is blended over the ones before it by its fade."""
        out = []
        base = None
        for t0, t1, g, sp in self.cycles:
            if t0 - 0.2 <= t <= t1 + 0.2:
                base = (self._clip(self.GAIT.get(g, 'run')), (t - t0) * sp, t0, t1)
        if base is None:
            base = (self._clip('guard'), t, None, None)
        c, u, _, _ = base
        n = c.n - 1
        idx = int(round(u * 30 + self.seed * 7)) % max(1, n)       # loop (the clips are cyclic enough at 30 fps)
        out.append([1.0, c, idx])
        for te, k, p in self.events:
            mv = self.STRIKES[self.seed % len(self.STRIKES)] if k == 'lunge' else 'guard'
            c2 = self._clip(mv)
            s = c2.strike if (k == 'lunge' and c2.strike is not None) else 0
            i2 = s + int(round((t - te) * 30))
            if k == 'lunge':
                w = min(1.0, max(0.0, (i2 + 1) / 6.0)) if i2 < s else 1.0
                if i2 < 0 or i2 >= c2.n + 6:
                    continue
            else:
                continue
            out.append([w, c2, min(i2, c2.n - 1)])        # w: how far this layer covers the ones before
        return out

    def pose(self, t):
        from mathutils import Quaternion
        hb = self.arm.data.bones[PRE + 'Hips']
        acc_r, acc_z, acc_l = None, 0.0, {}
        for w, c, i in self._layers(t):
            hr, hp, loc = c.at(i)
            q = (hb.matrix_local.to_3x3().inverted() @ hr).to_quaternion()
            if acc_r is None:
                acc_r, acc_z, acc_l = q, hp.z, {k: v.copy() for k, v in loc.items()}
                continue
            acc_r = acc_r.slerp(q if acc_r.dot(q) >= 0 else -q, w)
            acc_z += (hp.z - acc_z) * w
            for bn, lq in loc.items():
                a = acc_l.get(bn)
                acc_l[bn] = lq.copy() if a is None else a.slerp(lq if a.dot(lq) >= 0 else -lq, w)
        hz = Vector((hb.head_local.x, hb.head_local.y, acc_z))
        lw = hb.matrix_local.to_3x3().inverted() @ (hz - hb.head_local)
        return acc_r or Quaternion(), lw, acc_l

    def bake(self, t0, t1, name=None):
        act = bpy.data.actions.new(name or (self.arm.name + ':bear'))
        fcs = {}
        prev = {}
        hb = PRE + 'Hips'

        def put(path, i, grp, f, v):
            key = (path, i)
            if key not in fcs:
                fcs[key] = act.fcurves.new(path, index=i, action_group=grp)
            fcs[key].keyframe_points.insert(f, v, options={'FAST'})
        for fr in range(int(t0 * 30), int(t1 * 30) + 1):
            hq, lw, loc = self.pose(fr / 30.0)
            vals = dict(loc)
            vals[hb] = hq
            for k, v in vals.items():
                if k not in self.arm.pose.bones:
                    continue
                if k in prev and prev[k].dot(v) < 0:
                    v = -v
                prev[k] = v
                for i in range(4):
                    put('pose.bones["%s"].rotation_quaternion' % k, i, k, fr + 1, v[i])
            for i in range(3):
                put('pose.bones["%s"].location' % hb, i, hb, fr + 1, lw[i])
        for c in act.fcurves:
            c.update()
        self.arm.animation_data_create()
        self.arm.animation_data.action = act
        return act
