"""Bear-market enforcers: the Episode 3 enemies. Big bipedal bears in riot gear with a red SELL visor, built on a
Mixamo-named humanoid skeleton (Giga's, scaled up) so the whole fight engine works on them: mocap brawls, skin
contact, hit reactions, the 3-pass review.

    arm = bears.build_bear('bear1', chars_blend_rig='giga_rig', scale=1.3)

Body: a grizzly's masses (belly, chest, shoulder hump, thick neck, broad skull with cheeks, long muzzle, round ears,
heavy forearms, flat paws) as fused metaballs, converted to a mesh and skinned with automatic weights; particle fur
(Principled Hair, silver-tipped), glossy nose and eyes, claws. Armour: plates fitted to the body by ray casts
(breast/back plates, abdominal lames, belt, layered pauldrons, rerebraces, vambraces, tassets, knee cops, greaves,
a skull-cap helmet) each riding rigidly on its bone, gunmetal with worn edges and red-painted accents, a glowing
SELL eye-slit visor and a red crash-arrow emblem. The rig faces -Y like every Mixamo rig here.
"""
import math
import os

import bpy
from mathutils import Matrix, Vector

PRE = 'mixamorig:'
FUR_K = 0.02      # strand length per unit H (the emit velocity is the length)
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


def build_bear(name='bear', chars_rig='giga_rig', scale=1.3, loc=(0, 0, 0), coll=None, fur=True):
    """Copy a humanoid rig, scale it up, sculpt a grizzly around its bones (metaballs -> mesh), skin it, give it eyes,
    nose, claws, particle fur, and a suit of fitted armour plates. Returns the armature object."""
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
    sp1h, _ = P('Spine1')
    sp2h, sp2t = P('Spine2')
    neck, _ = P('Neck')
    head, head_t = P('Head')
    H = head.z - arm.location.z                                  # proportions unit (the head bone's height)
    hc = head + Vector((0, 0.01 * H, 0.075 * H))                 # skull centre
    # --- the body: a grizzly's masses as fused metaballs (rest pose, world space)
    mbd = bpy.data.metaballs.new(name + '_mb')
    mbd.resolution = mbd.render_resolution = 0.03 * scale
    mbd.threshold = 0.35
    mb = bpy.data.objects.new(name + '_mb', mbd)
    bpy.context.scene.collection.objects.link(mb)
    E = lambda c, r, sx, sy, sz: _ellipsoid(mbd, c, r, sx, sy, sz)
    E(hips.lerp(sp2h, 0.35) + Vector((0, -0.02 * H, 0)), 0.15 * H, 1.05, 0.95, 1.15)      # belly / pelvis
    E(sp2h.lerp(sp2t, 0.5), 0.14 * H, 1.3, 0.95, 1.0)                                      # chest
    E(sp2t + Vector((0, 0.07 * H, 0.01 * H)), 0.085 * H, 1.5, 0.9, 0.85)                  # the shoulder hump
    _capsule(mbd, neck + Vector((0, 0.01 * H, 0)), hc + Vector((0, 0.02 * H, -0.03 * H)), 0.07 * H)   # thick neck
    E(hc, 0.07 * H, 1.15, 1.0, 0.92)                                                       # broad skull
    for sd in (-1, 1):
        E(hc + Vector((sd * 0.045 * H, -0.035 * H, -0.025 * H)), 0.038 * H, 1.0, 1.0, 0.95)    # cheeks
        E(hc + Vector((sd * 0.078 * H, 0.01 * H, 0.062 * H)), 0.026 * H, 1.0, 0.55, 1.0)      # round ears (out past the helmet)
    m0, m1 = hc + Vector((0, -0.05 * H, -0.02 * H)), hc + Vector((0, -0.17 * H, -0.052 * H))
    _capsule(mbd, m0, m1, 0.038 * H)                                                       # the long muzzle
    E(m1 + Vector((0, 0.005 * H, -0.004 * H)), 0.03 * H, 1.1, 1.0, 0.95)
    E(hc + Vector((0, -0.04 * H, 0.025 * H)), 0.035 * H, 1.5, 0.8, 0.6)                   # brow
    for sd in ('Left', 'Right'):
        a0, _ = P(sd + 'Arm')
        a1, _ = P(sd + 'ForeArm')
        a2, a3 = P(sd + 'Hand')
        _capsule(mbd, a0, a1, 0.058 * H)
        _capsule(mbd, a1, a2, 0.055 * H)                                                   # heavy forearms
        E(a2.lerp(a3, 0.55), 0.048 * H, 1.15, 0.85, 1.05)                                  # paw
        l0, _ = P(sd + 'UpLeg')
        l1, _ = P(sd + 'Leg')
        l2, l3 = P(sd + 'Foot')
        _capsule(mbd, l0, l1, 0.075 * H)
        _capsule(mbd, l1, l2, 0.06 * H)
        E(l2.lerp(l3, 0.5) + Vector((0, 0, -0.012 * H)), 0.05 * H, 0.95, 1.6, 0.5)       # long flat hind paw
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(mb.evaluated_get(dg))
    bpy.data.objects.remove(mb)
    body = bpy.data.objects.new(name + '_body', me)
    (coll or bpy.context.scene.collection).objects.link(body)
    for p in me.polygons:
        p.use_smooth = True
    body.data.materials.append(skin_material())
    nose_tip = max((body.matrix_world @ v.co for v in me.vertices
                    if abs(v.co.x - m1.x) < 0.03 * H and abs((body.matrix_world @ v.co).z - m1.z) < 0.04 * H),
                   key=lambda p: -p.y, default=m1 + Vector((0, -0.03 * H, 0)))
    # fur density: everywhere but the nose pad and the lips (painted before the join, so armour gets none)
    fg = body.vertex_groups.new(name='fur')
    mzv = [0.0] * len(me.vertices)
    lg = body.vertex_groups.new(name='fur_len')
    for v in me.vertices:
        p = body.matrix_world @ v.co
        d = (p - nose_tip).length / (0.06 * H)
        fg.add([v.index], max(0.0, min(1.0, d - 0.3)), 'REPLACE')
        # short fur on the face (muzzle, eyes, ears), full length from the neck ruff down
        dh = (p - hc).length / (0.13 * H)
        lw = max(0.25, min(1.0, 0.25 + 0.75 * (dh - 0.8) / 0.6))
        dm = _seg_dist(p, m0, m1) / (0.06 * H)                     # the muzzle: velvet-short, tan
        lw = min(lw, max(0.08, min(1.0, (dm - 0.7) * 1.2)))
        lg.add([v.index], lw, 'REPLACE')
        mzv[v.index] = max(0.0, min(1.0, 1.4 - dm)) ** 1.3
    me.attributes.new('muzzle', 'FLOAT', 'POINT').data.foreach_set('value', mzv)   # (after the weights: they move it)
    for o in bpy.context.selected_objects:
        o.select_set(False)
    body.select_set(True)
    arm.select_set(True)
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.parent_set(type='ARMATURE_AUTO')
    from mathutils.bvhtree import BVHTree
    bpy.context.view_layer.update()
    bvh = BVHTree.FromPolygons([body.matrix_world @ v.co for v in me.vertices], [tuple(p.vertices) for p in me.polygons])
    _face(body, arm, name, H, hc, nose_tip, bvh, coll)
    _claws(body, arm, name, H, coll)
    _armour(body, arm, name, H, hc, bvh, coll)
    if fur:
        _thin_under_plates(body, arm, H)
        _fur(body, H)
    arm.data.pose_position = 'POSE'
    return arm


def _seg_dist(p, a, b):
    ab = b - a
    t = max(0.0, min(1.0, (p - a).dot(ab) / max(1e-9, ab.dot(ab))))
    return (p - (a + ab * t)).length


def skin_material():
    """Under the fur: dark brown skin (shows at the roots and through gaps), the muzzle a little lighter."""
    m = bpy.data.materials.get('bear_skin')
    if m:
        return m
    m = fur_material('bear_skin', base=(0.03, 0.017, 0.01))
    return m


def hair_material():
    m = bpy.data.materials.get('bear_hair')
    if m:
        return m
    m = bpy.data.materials.new('bear_hair')
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        if n.type != 'OUTPUT_MATERIAL':
            nt.nodes.remove(n)
    h = nt.nodes.new('ShaderNodeBsdfHairPrincipled')
    h.parametrization = 'MELANIN'
    h.inputs['Melanin'].default_value = 0.82                 # grizzly brown
    h.inputs['Melanin Redness'].default_value = 0.55
    h.inputs['Roughness'].default_value = 0.42
    h.inputs['Radial Roughness'].default_value = 0.6
    h.inputs['Random Color'].default_value = 0.25
    h.inputs['Random Roughness'].default_value = 0.3
    info = nt.nodes.new('ShaderNodeHairInfo')                 # silver-tipped ("grizzled") ends
    ramp = nt.nodes.new('ShaderNodeMapRange')
    ramp.inputs['From Min'].default_value = 0.55
    ramp.inputs['To Min'].default_value = 0.86
    ramp.inputs['To Max'].default_value = 0.6
    nt.links.new(info.outputs['Intercept'], ramp.inputs['Value'])
    nt.links.new(ramp.outputs['Result'], h.inputs['Melanin'])
    nt.links.new(h.outputs['BSDF'], nt.nodes['Material Output'].inputs['Surface'])
    return m


def _fur(body, H):
    """Particle hair: ~3-6 cm guard hair with clumps, longer on the hump and shoulders, skinned with the body (the
    particle modifier sits after the armature)."""
    body.data.materials.append(hair_material())
    ps = body.modifiers.new('fur', 'PARTICLE_SYSTEM').particle_system
    st = ps.settings
    st.type = 'HAIR'
    st.count = 16000
    st.use_advanced_hair = True
    st.material = len(body.data.materials)
    st.child_type = 'SIMPLE'                                  # children stay round their parent: no fur under plates
    st.child_radius = 0.012 * H
    st.child_roundness = 0.6
    st.child_percent = 6
    st.rendered_child_count = 25
    st.clump_factor = 0.45
    st.clump_shape = 0.2
    st.roughness_1 = 0.004 * H
    st.roughness_endpoint = 0.003 * H
    st.child_length = 1.0
    st.root_radius = 0.0016 * H
    st.tip_radius = 0.0
    st.radius_scale = 1.0
    st.display_step = 3
    st.render_step = 4
    st.use_hair_bspline = True
    st.factor_random = 0.3 * FUR_K * H
    # advanced hair: the strand length is the emit velocity (normal + align + random), ~5 cm on a 2 m bear
    st.normal_factor = FUR_K * H
    st.object_align_factor = (0.0, 0.0, -0.5 * FUR_K * H)    # lie down a little (gravity), not porcupine quills
    ps.vertex_group_density = 'fur'
    ps.vertex_group_length = 'fur_len'
    st.distribution = 'RAND'
    return ps


def _thin_under_plates(body, arm, H):
    """No fur poking through armour: where a plate sits over the skin (a ray along the normal meets it within the
    stand-off), the fur weight (density and length) drops to a stubble."""
    from mathutils.bvhtree import BVHTree
    vs, fs = [], []
    for ob in arm.children:
        if ob.type != 'MESH' or ob is body or ob.parent_type != 'BONE':
            continue
        n0 = len(vs)
        vs += [ob.matrix_world @ v.co for v in ob.data.vertices]
        fs += [tuple(n0 + i for i in p.vertices) for p in ob.data.polygons]
    if not fs:
        return
    bvh = BVHTree.FromPolygons(vs, fs)
    g = body.vertex_groups['fur']
    mw = body.matrix_world
    nm = mw.to_3x3().inverted().transposed()
    for v in body.data.vertices:
        p = mw @ v.co
        n = (nm @ v.normal).normalized()
        hit = bvh.ray_cast(p, n, 0.09 * H)
        if hit[0] is not None:
            g.add([v.index], 0.0, 'REPLACE')
            body.vertex_groups['fur_len'].add([v.index], 0.0, 'REPLACE')


def _face(body, arm, name, H, hc, nose_tip, bvh, coll):
    """Glossy black nose pad, small dark eyes set into the skin under the brow."""
    c = coll or bpy.context.scene.collection
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.024 * H, location=nose_tip + Vector((0, 0.01 * H, 0.004 * H)),
                                         segments=24, ring_count=12)
    nose = bpy.context.object
    nose.name = name + '_nose'
    nose.scale = (1.35, 0.85, 0.85)
    nose.data.materials.append(_mat('bear_nose', (0.008, 0.007, 0.007), rough=0.18))
    for p in nose.data.polygons:
        p.use_smooth = True
    _move(nose, c)
    _on_bone(nose, arm, 'Head')
    eye_m = _mat('bear_eye', (0.01, 0.006, 0.004), rough=0.05)
    for sd in (-1, 1):
        o = hc + Vector((sd * 0.03 * H, -0.02 * H, 0.008 * H))
        d = Vector((sd * 0.35, -1.0, 0.05)).normalized()
        hit = bvh.ray_cast(o, d, 0.3 * H)
        at = hit[0] if hit[0] is not None else o + d * 0.07 * H
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.011 * H, location=at - d * 0.004 * H, segments=16, ring_count=8)
        e = bpy.context.object
        e.name = '%s_eye%d' % (name, sd)
        e.data.materials.append(eye_m)
        for p in e.data.polygons:
            p.use_smooth = True
        _move(e, c)
        _on_bone(e, arm, 'Head')


def _move(ob, coll):
    for col in list(ob.users_collection):
        col.objects.unlink(ob)
    coll.objects.link(ob)


# ---------------------------------------------------------------------------------------------------------------
# Armour: plates fitted to the body. Each plate is a grid around a bone axis whose radius at every point comes from a
# ray cast out of the axis onto the skin (plus a stand-off over the fur), smoothed, given thickness and rolled
# edges; it rides rigidly on one bone, and the gaps between neighbouring plates are what make it read as armour.

def armour_material(name='bear_armour', paint=(0.045, 0.05, 0.055), metal=0.75):
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    geo = nt.nodes.new('ShaderNodeNewGeometry')
    tc = nt.nodes.new('ShaderNodeTexCoord')
    # edge wear: bare steel where the plate is convex (pointiness), broken up by noise
    wear_n = nt.nodes.new('ShaderNodeTexNoise')
    wear_n.inputs['Scale'].default_value = 40.0
    wear_n.inputs['Detail'].default_value = 6.0
    nt.links.new(tc.outputs['Object'], wear_n.inputs['Vector'])
    add = nt.nodes.new('ShaderNodeMath')
    add.operation = 'MULTIPLY_ADD'
    nt.links.new(wear_n.outputs['Fac'], add.inputs[0])          # pointiness + a little noise: only rims wear
    add.inputs[1].default_value = 0.08
    nt.links.new(geo.outputs['Pointiness'], add.inputs[2])
    wear = nt.nodes.new('ShaderNodeMapRange')
    wear.inputs['From Min'].default_value = 0.58
    wear.inputs['From Max'].default_value = 0.66
    nt.links.new(add.outputs[0], wear.inputs['Value'])
    col = nt.nodes.new('ShaderNodeMix')
    col.data_type = 'RGBA'
    col.inputs['A'].default_value = (*paint, 1)
    col.inputs['B'].default_value = (0.55, 0.55, 0.56, 1)
    nt.links.new(wear.outputs['Result'], col.inputs['Factor'])
    nt.links.new(col.outputs['Result'], b.inputs['Base Color'])
    rough = nt.nodes.new('ShaderNodeMapRange')               # paint is satin, scuffs rougher, bare edges bright
    rough.inputs['To Min'].default_value = 0.38
    rough.inputs['To Max'].default_value = 0.22
    nt.links.new(wear.outputs['Result'], rough.inputs['Value'])
    scuff = nt.nodes.new('ShaderNodeTexNoise')
    scuff.inputs['Scale'].default_value = 180.0
    nt.links.new(tc.outputs['Object'], scuff.inputs['Vector'])
    radd = nt.nodes.new('ShaderNodeMath')
    radd.operation = 'MULTIPLY_ADD'
    nt.links.new(scuff.outputs['Fac'], radd.inputs[0])
    radd.inputs[1].default_value = 0.25
    nt.links.new(rough.outputs['Result'], radd.inputs[2])
    nt.links.new(radd.outputs[0], b.inputs['Roughness'])
    b.inputs['Metallic'].default_value = metal
    bump = nt.nodes.new('ShaderNodeBump')
    bump.inputs['Strength'].default_value = 0.08
    nt.links.new(scuff.outputs['Fac'], bump.inputs['Height'])
    nt.links.new(bump.outputs['Normal'], b.inputs['Normal'])
    b.inputs['Coat Weight'].default_value = 0.3
    return m


def _frame(axis, ref):
    a = axis.normalized()
    f = ref - a * ref.dot(a)
    if f.length < 1e-4:
        f = Vector((0, 0, 1)) - a * a.z
    f.normalize()
    return a, f, a.cross(f)                                     # axis, 'front' (angle 0), side (angle +90)


def _shell(name, bvh, a, b, t0, t1, ang0, ang1, off, ref, thick, coll, nu=28, nv=10, smooth=4, cap=None,
           rmax=None):
    """A plate around the axis a->b between t0..t1 (fraction of the axis) and angles ang0..ang1 (degrees from `ref`),
    standing `off` off the skin. cap=(centre) makes the rays fan from one point (helmets)."""
    ax, fr, sd = _frame(b - a, ref)
    L = (b - a).length
    R = []
    for j in range(nv):
        t = t0 + (t1 - t0) * j / (nv - 1)
        row = []
        for i in range(nu):
            th = math.radians(ang0 + (ang1 - ang0) * i / (nu - 1))
            d = fr * math.cos(th) + sd * math.sin(th)
            o = a + ax * (t * L)
            hit = bvh.ray_cast(o, d, 2.0)
            r = (hit[3] if hit[0] is not None else (row[-1] if row else 0.1))
            if rmax is not None:
                r = min(r, rmax)
            row.append([o, d, r])
        R.append(row)
    for _ in range(smooth):                                      # smooth the radii: plates are stiff, skin isn't
        new = [[c[2] for c in row] for row in R]
        for j in range(nv):
            for i in range(nu):
                nb = [R[j][i][2]]
                for dj, di in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    if 0 <= j + dj < nv and 0 <= i + di < nu:
                        nb.append(R[j + dj][i + di][2])
                new[j][i] = max(R[j][i][2], sum(nb) / len(nb))  # never sink into the skin
        for j in range(nv):
            for i in range(nu):
                R[j][i][2] = new[j][i]
    verts = [tuple(c[0] + c[1] * (c[2] + off)) for row in R for c in row]
    faces = [(j * nu + i, j * nu + i + 1, (j + 1) * nu + i + 1, (j + 1) * nu + i)
             for j in range(nv - 1) for i in range(nu - 1)]
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.update()
    ob = bpy.data.objects.new(name, me)
    coll.objects.link(ob)
    for p in me.polygons:
        p.use_smooth = True
    so = ob.modifiers.new('thick', 'SOLIDIFY')
    so.thickness, so.offset, so.use_even_offset = thick, 1.0, True
    bv = ob.modifiers.new('edge', 'BEVEL')
    bv.width, bv.segments, bv.limit_method = thick * 0.45, 3, 'ANGLE'
    ss = ob.modifiers.new('ss', 'SUBSURF')
    ss.levels = ss.render_levels = 1
    _apply_all(ob)
    return ob


def _cap(name, bvh, o, up, pol0, pol1, off, thick, coll, nu=36, nv=6, az=None):
    """A domed band (polar pol0..pol1 degrees from `up`) fitted around point o: rays fan out from o onto the skin."""
    fr = (Vector((0, -1, 0)) - up * up.dot(Vector((0, -1, 0)))).normalized()
    sd = up.cross(fr)
    full = az is None
    a0, a1 = (-180.0, 180.0) if full else az
    rows = []
    for j in range(nv):
        pol = math.radians(pol0 + (pol1 - pol0) * j / (nv - 1))
        row = []
        n = nu if full else nu
        for i in range(n):
            t = math.radians(a0 + (a1 - a0) * i / (n if full else n - 1))
            d = up * math.cos(pol) + (fr * math.cos(t) + sd * math.sin(t)) * math.sin(pol)
            hit = bvh.ray_cast(o, d, 0.6)
            row.append((d, hit[3] if hit[0] is not None else None))
        rows.append(row)
    rad = [r for row in rows for d, r in row if r is not None]
    rmed = sorted(rad)[len(rad) // 2] if rad else 0.1
    verts = []
    for row in rows:
        for d, r in row:
            r = min(r if r is not None else rmed, rmed * 1.25)
            verts.append(tuple(o + d * (r + off)))
    faces = []
    for j in range(nv - 1):
        for i in range(nu if full else nu - 1):
            i2 = (i + 1) % nu
            faces.append((j * nu + i, j * nu + i2, (j + 1) * nu + i2, (j + 1) * nu + i))
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.update()
    ob = bpy.data.objects.new(name, me)
    coll.objects.link(ob)
    for p in me.polygons:
        p.use_smooth = True
    so = ob.modifiers.new('thick', 'SOLIDIFY')
    so.thickness, so.offset, so.use_even_offset = thick, 1.0, True
    bv = ob.modifiers.new('edge', 'BEVEL')
    bv.width, bv.segments, bv.limit_method = thick * 0.45, 3, 'ANGLE'
    ss = ob.modifiers.new('ss', 'SUBSURF')
    ss.levels = ss.render_levels = 1
    _apply_all(ob)
    return ob


def _apply_all(ob):
    vl = bpy.context.view_layer
    for o in bpy.context.selected_objects:
        o.select_set(False)
    ob.select_set(True)
    vl.objects.active = ob
    for m in list(ob.modifiers):
        bpy.ops.object.modifier_apply(modifier=m.name)


def _armour(body, arm, name, H, hc, bvh, coll):
    c = coll or bpy.context.scene.collection
    steel = armour_material()
    red = armour_material('bear_armour_red', paint=(0.32, 0.012, 0.01), metal=0.35)
    P = lambda bn: _bone(arm, bn)
    hips, _ = P('Hips')
    sp1, _ = P('Spine1')
    sp2h, sp2t = P('Spine2')
    neck, _ = P('Neck')
    off = 0.03 * H                                               # stand-off over the fur
    th = 0.012 * H
    FRONT, BACK, UP = Vector((0, -1, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))
    plates = []

    def add(ob, bone, mat):
        ob.data.materials.append(mat)
        _on_bone(ob, arm, bone)
        plates.append(ob)
    # cuirass: breastplate and backplate (gaps at the flanks), on the chest bone
    torso_a, torso_b = hips, neck
    add(_shell(name + '_breast', bvh, torso_a, torso_b, 0.5, 0.8, -78, 78, off, FRONT, th, c), 'Spine2', steel)
    add(_shell(name + '_back', bvh, torso_a, torso_b, 0.5, 0.9, 102, 258, off, FRONT, th, c), 'Spine2', steel)
    # three abdominal lames (overlapping bands that let the belly bend), the middle one painted red
    for k, (t0, t1, bone) in enumerate(((0.36, 0.49, 'Spine1'), (0.24, 0.37, 'Spine'), (0.12, 0.25, 'Spine'))):
        add(_shell('%s_lame%d' % (name, k), bvh, torso_a, torso_b, t0, t1, -70, 70, off + 0.006 * H * k, FRONT, th,
                   c, nv=5), bone, red if k == 1 else steel)
    # belt ring
    add(_shell(name + '_belt', bvh, torso_a, torso_b, 0.05, 0.12, -178, 178, off + 0.012 * H, FRONT, th * 1.2, c,
               nu=40, nv=4), 'Hips', steel)
    for sd, s in (('Left', 1), ('Right', -1)):
        a0, a1 = P(sd + 'Arm')
        f0, f1 = P(sd + 'ForeArm')
        u0, u1 = P(sd + 'UpLeg')
        l0, l1 = P(sd + 'Leg')
        sh_ax0 = a0 - (a1 - a0) * 0.25                          # pauldrons start over the shoulder joint
        # pauldron: three overlapping domed lames over the shoulder joint, the crown one red
        up = (Vector((0, 0, 1)) + (a1 - a0).normalized() * 0.35).normalized()
        for k, (p0, p1) in enumerate(((0, 32), (27, 50), (45, 68))):     # (past ~70 deg the band flares into a brim)
            add(_cap('%s_pauldron%s%d' % (name, sd, k), bvh, a0 + (a1 - a0) * 0.12, up, p0, p1,
                     off + 0.012 * H * (2 - k), th, c), sd + 'Arm', red if k == 0 else steel)
        # rerebrace on the upper arm (outer side), vambrace round the forearm
        add(_shell('%s_rere%s' % (name, sd), bvh, a0, a1, 0.55, 0.9, -80, 80, off, Vector((s, 0, 0)), th, c, nv=6),
            sd + 'Arm', steel)
        add(_shell('%s_vamb%s' % (name, sd), bvh, f0, f1, 0.2, 0.85, -150, 150, off, Vector((s, 0, 0)), th, c,
                   nv=8), sd + 'ForeArm', steel)
        # tasset over the thigh front, knee cop, greave down the shin
        add(_shell('%s_tasset%s' % (name, sd), bvh, u0, u1, 0.08, 0.55, -75, 75, off, FRONT, th, c, nv=7),
            sd + 'UpLeg', steel)
        add(_shell('%s_knee%s' % (name, sd), bvh, l0, l1, -0.04, 0.13, -60, 60, off + 0.008 * H, FRONT, th * 1.3, c,
                   nv=5), sd + 'Leg', red)                      # on the shin's own axis: it rides the shin
        add(_shell('%s_greave%s' % (name, sd), bvh, l0, l1, 0.18, 0.82, -95, 95, off, FRONT, th, c, nv=8),
            sd + 'Leg', steel)
    _helmet(arm, name, H, hc, bvh, c, steel, red)
    _emblem(arm, name, H, bvh, torso_a, torso_b, c)
    return plates


def _helmet(arm, name, H, hc, bvh, c, steel, red):
    """A skull cap with a brow ridge fitted to the cranium (the ears stay out: the fit radius is capped at the
    skull's), and a glowing red eye-slit visor reading SELL across the eyes; the muzzle stays bare."""
    # spherical fit: polar rows from the crown down to the brow, all the way round except the face
    o = hc + Vector((0, 0.01 * H, -0.01 * H))
    rows, nu = 9, 40
    rs = []
    for j in range(rows):
        pol = math.radians(5 + 95 * j / (rows - 1))
        for i in range(nu):
            az = math.radians(-180 + 360 * i / nu)
            d = Vector((math.sin(pol) * math.sin(az), -math.sin(pol) * math.cos(az), math.cos(pol)))
            hit = bvh.ray_cast(o, d, 0.4 * H)
            rs.append(hit[3] if hit[0] is not None else 0.08 * H)
    rs_sorted = sorted(rs)
    rcap = rs_sorted[len(rs_sorted) // 2] * 1.08                  # the cranium; ears and muzzle stick out past it
    verts, faces = [], []
    grid = []
    for j in range(rows):
        pol = math.radians(5 + 95 * j / (rows - 1))
        row = []
        for i in range(nu):
            az = math.radians(-180 + 360 * i / nu)
            front = abs(az) < math.radians(62)
            if front and pol > math.radians(68):                # face opening below the brow
                row.append(None)
                continue
            d = Vector((math.sin(pol) * math.sin(az), -math.sin(pol) * math.cos(az), math.cos(pol)))
            hit = bvh.ray_cast(o, d, 0.4 * H)
            r = min(hit[3] if hit[0] is not None else rcap, rcap) + 0.022 * H
            row.append(len(verts))
            verts.append(tuple(o + d * r))
        grid.append(row)
    top = len(verts)
    r0 = [(Vector(verts[k]) - o).length for k in grid[0] if k is not None]
    verts.append(tuple(o + Vector((0, 0, sum(r0) / len(r0)))))       # the crown at the first ring's radius: no spike
    for i in range(nu):
        if grid[0][i] is not None and grid[0][(i + 1) % nu] is not None:
            faces.append((top, grid[0][i], grid[0][(i + 1) % nu]))
    for j in range(rows - 1):
        for i in range(nu):
            q = (grid[j][i], grid[j][(i + 1) % nu], grid[j + 1][(i + 1) % nu], grid[j + 1][i])
            if None not in q:
                faces.append(q)
    me = bpy.data.meshes.new(name + '_helmet')
    me.from_pydata(verts, [], faces)
    me.update()
    helm = bpy.data.objects.new(name + '_helmet', me)
    c.objects.link(helm)
    for p in me.polygons:
        p.use_smooth = True
    so = helm.modifiers.new('thick', 'SOLIDIFY')
    so.thickness, so.offset = 0.014 * H, 1.0
    bv = helm.modifiers.new('edge', 'BEVEL')
    bv.width, bv.segments, bv.limit_method = 0.006 * H, 3, 'ANGLE'
    ss = helm.modifiers.new('ss', 'SUBSURF')
    ss.levels = ss.render_levels = 2
    _apply_all(helm)
    helm.data.materials.append(steel)
    _on_bone(helm, arm, 'Head')
    # the visor: a curved glowing strip across the eyes, standing just in front of the brow line
    nu2, pol0, pol1 = 24, math.radians(70), math.radians(84)
    verts, faces = [], []
    for j, pol in enumerate((pol0, pol1)):
        for i in range(nu2):
            az = math.radians(-60 + 120 * i / (nu2 - 1))
            d = Vector((math.sin(pol) * math.sin(az), -math.sin(pol) * math.cos(az), math.cos(pol)))
            hit = bvh.ray_cast(o, d, 0.4 * H)
            r = (hit[3] if hit[0] is not None else rcap) + 0.016 * H
            verts.append(tuple(o + d * r))
    for i in range(nu2 - 1):
        faces.append((i, i + 1, nu2 + i + 1, nu2 + i))
    me = bpy.data.meshes.new(name + '_visor')
    me.from_pydata(verts, [], faces)
    me.update()
    uv = me.uv_layers.new(name='UVMap')
    for p in me.polygons:
        p.use_smooth = True
        for li in p.loop_indices:
            vi = me.loops[li].vertex_index
            uv.data[li].uv = (1.0 - (vi % nu2) / (nu2 - 1), vi // nu2)      # reads left to right from the front
    vis = bpy.data.objects.new(name + '_visor', me)
    c.objects.link(vis)
    so = vis.modifiers.new('thick', 'SOLIDIFY')
    so.thickness = 0.006 * H
    _apply_all(vis)
    vis.data.materials.append(_sell_visor())
    _on_bone(vis, arm, 'Head')


def _emblem(arm, name, H, bvh, a, b, c):
    """A glowing red down-arrow (the market crashing) on the breastplate."""
    ax, fr, sd = _frame(b - a, Vector((0, -1, 0)))
    L = (b - a).length
    o = a + ax * (0.78 * L)
    hit = bvh.ray_cast(o, fr, 2.0)
    r = (hit[3] if hit[0] is not None else 0.2 * H) + 0.03 * H + 0.013 * H
    p0 = o + fr * r
    w, h = 0.05 * H, 0.08 * H
    shape = [(-0.35, 0.5), (0.35, 0.5), (0.35, 0.0), (0.75, 0.0), (0.0, -0.5), (-0.75, 0.0), (-0.35, 0.0)]
    verts = [tuple(p0 + sd * (x * w) + ax * (y * h)) for x, y in shape]
    me = bpy.data.meshes.new(name + '_emblem')
    me.from_pydata(verts, [], [tuple(range(len(shape)))])
    me.update()
    em = bpy.data.objects.new(name + '_emblem', me)
    c.objects.link(em)
    so = em.modifiers.new('thick', 'SOLIDIFY')
    so.thickness = 0.004 * H
    _apply_all(em)
    em.data.materials.append(_mat('sell_red_glow', (0.3, 0.0, 0.0), rough=0.3, emit=(1.0, 0.03, 0.02), strength=6.0))
    _on_bone(em, arm, 'Spine2')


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
