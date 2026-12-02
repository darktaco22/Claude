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
    nt.links.new(ramp.outputs['Color'], b.inputs['Base Color'])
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
    _ellipsoid(mbd, hc, 0.095 * H, 1.05, 1.0, 0.95)                # head
    _ellipsoid(mbd, hc + Vector((0, -0.115 * H, -0.035 * H)), 0.045 * H, 0.8, 1.6, 0.72)    # snout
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
    skull_r = max(((p - hc) * Vector((1, 1, 0))).length for p in sk) if sk else 0.1 * H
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
    _vest(body, arm, name, H, hips, neck, coll)
    _gear(arm, name, H, coll, hc=hc, skull_r=skull_r)
    return arm


def _vest(body, arm, name, H, hips, neck, coll):
    """A tactical vest cut from the bear's own skin (torso band, arms and legs removed), pushed out and thickened: it
    hugs the body and deforms with it, unlike a rigid box."""
    z0, z1 = hips.z + 0.06 * H, neck.z - 0.035 * H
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
