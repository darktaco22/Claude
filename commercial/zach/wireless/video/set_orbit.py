"""ORBIT: above the Earth in a purple nebula (the bridge "Take me where the stars live", verse 3 intercuts, the
final hook). Zach (costa) floats in the GT chair; the stone bust floats beside him for f1, f6-f8.

Earth is a 900 m sphere 55 m below Zach (horizon dip ~20 deg): procedural oceans, land, a cloud shell and a violet
limb glow. A hard sun from screen right-behind, a blue Earthlight from below, a star and nebula world.
"""
import math
import os

import bmesh
import bpy
from mathutils import Matrix, Vector

import wkit as K
import common as C
import edl
import relic
import set_relic

SET = 'orbit'
R_EARTH = 900.0
EARTH_C = Vector((0, 160, -R_EARTH - 55))
BUST_AT = Vector((-1.7, 0.5, -0.45))


EARTH_TEX = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'assets', 'earth_3840.jpg')  # NASA, public domain
EARTH_SPOT = (25.0, -77.0)      # lat, lon under the camera's view ahead: the Bahamas shallows, Florida to the north


def earth_rotation(lat, lon, ahead=Vector((0, 60, -55))):
    """Rotation that puts (lat, lon) of the equirect image at the ground point `ahead`, north pointing +Y."""
    from mathutils import Matrix
    p, l = math.radians(lat), math.radians(lon)
    up_l = Vector((math.cos(p) * math.cos(l), math.cos(p) * math.sin(l), math.sin(p)))   # matches earth_uv()
    n_l = (Vector((0, 0, 1)) - up_l * up_l.z).normalized()
    up_w = (ahead - EARTH_C).normalized()
    n_w = (Vector((0, 1, 0)) - up_w * up_w.y).normalized()
    Ml = Matrix((up_l, n_l, up_l.cross(n_l))).transposed()
    Mw = Matrix((up_w, n_w, up_w.cross(n_w))).transposed()
    return (Mw @ Ml.transposed()).to_euler()


def _n(nt, kind, **inputs):
    n = nt.nodes.new(kind)
    for k, v in inputs.items():
        n.inputs[k].default_value = v
    return n


def earth_uv(nt, vec):
    """Explicit equirect lookup: u = atan2(y, x) / 2pi + 0.5, v = asin(z) / pi + 0.5 (lon 0 at +X, north +Z)."""
    L = nt.links.new
    nv = nt.nodes.new('ShaderNodeVectorMath')
    nv.operation = 'NORMALIZE'
    L(vec, nv.inputs[0])
    sp = nt.nodes.new('ShaderNodeSeparateXYZ')
    L(nv.outputs['Vector'], sp.inputs['Vector'])
    at = _n(nt, 'ShaderNodeMath')
    at.operation = 'ARCTAN2'
    L(sp.outputs['Y'], at.inputs[0])
    L(sp.outputs['X'], at.inputs[1])
    u = _n(nt, 'ShaderNodeMath')
    u.operation = 'MULTIPLY_ADD'
    u.inputs[1].default_value = 1 / (2 * math.pi)
    u.inputs[2].default_value = 0.5
    L(at.outputs[0], u.inputs[0])
    asn = _n(nt, 'ShaderNodeMath')
    asn.operation = 'ARCSINE'
    L(sp.outputs['Z'], asn.inputs[0])
    v = _n(nt, 'ShaderNodeMath')
    v.operation = 'MULTIPLY_ADD'
    v.inputs[1].default_value = 1 / math.pi
    v.inputs[2].default_value = 0.5
    L(asn.outputs[0], v.inputs[0])
    cv = nt.nodes.new('ShaderNodeCombineXYZ')
    L(u.outputs[0], cv.inputs['X'])
    L(v.outputs[0], cv.inputs['Y'])
    return cv.outputs['Vector']


def world():
    """Deep black space: fine stars of varied size and colour, and one restrained nebula band (Milky Way style) with
    dark dust lanes, instead of purple smoke over the whole sky."""
    sc = bpy.context.scene
    w = bpy.data.worlds.new('space')
    sc.world = w
    w.use_nodes = True
    nt = w.node_tree
    L = nt.links.new
    bg = nt.nodes['Background']
    tc = nt.nodes.new('ShaderNodeTexCoord')
    nrm = nt.nodes.new('ShaderNodeVectorMath')
    nrm.operation = 'NORMALIZE'
    L(tc.outputs['Generated'], nrm.inputs[0])
    D = nrm.outputs['Vector']

    def star_layer(scale, size, keep, gain):
        vo = _n(nt, 'ShaderNodeTexVoronoi', Scale=scale, Randomness=1.0)
        L(D, vo.inputs['Vector'])
        th = _n(nt, 'ShaderNodeMapRange')
        th.inputs['From Min'].default_value, th.inputs['From Max'].default_value = size, 0.0
        L(vo.outputs['Distance'], th.inputs['Value'])
        pw = _n(nt, 'ShaderNodeMath')
        pw.operation = 'POWER'
        pw.inputs[1].default_value = 4.0
        L(th.outputs['Result'], pw.inputs[0])
        sep = nt.nodes.new('ShaderNodeSeparateColor')
        L(vo.outputs['Color'], sep.inputs['Color'])
        k = _n(nt, 'ShaderNodeMath')
        k.operation = 'GREATER_THAN'
        k.inputs[1].default_value = keep
        L(sep.outputs['Red'], k.inputs[0])
        br = _n(nt, 'ShaderNodeMath')               # brightness varies star to star
        br.operation = 'MULTIPLY_ADD'
        br.inputs[1].default_value = gain
        br.inputs[2].default_value = gain * 0.15
        L(sep.outputs['Green'], br.inputs[0])
        m1 = _n(nt, 'ShaderNodeMath')
        m1.operation = 'MULTIPLY'
        L(pw.outputs[0], m1.inputs[0])
        L(k.outputs[0], m1.inputs[1])
        m2 = _n(nt, 'ShaderNodeMath')
        m2.operation = 'MULTIPLY'
        L(m1.outputs[0], m2.inputs[0])
        L(br.outputs[0], m2.inputs[1])
        tint = nt.nodes.new('ShaderNodeValToRGB')     # blue-white to warm white
        tint.color_ramp.elements[0].color = (0.75, 0.85, 1.0, 1)
        tint.color_ramp.elements[1].color = (1.0, 0.88, 0.72, 1)
        L(sep.outputs['Blue'], tint.inputs['Fac'])
        c = nt.nodes.new('ShaderNodeMix')
        c.data_type, c.blend_type = 'RGBA', 'MULTIPLY'
        c.inputs['Factor'].default_value = 1.0
        L(tint.outputs['Color'], c.inputs['A'])
        L(m2.outputs[0], c.inputs['B'])
        return c.outputs['Result']

    s1 = star_layer(900.0, 0.03, 0.55, 2.5)          # many faint
    s2 = star_layer(260.0, 0.022, 0.93, 14.0)        # a few bright

    # the band: strongest near a tilted great circle
    ax = _n(nt, 'ShaderNodeVectorMath')
    ax.operation = 'DOT_PRODUCT'
    ax.inputs[1].default_value = Vector((0.35, -0.42, 0.84)).normalized()
    L(D, ax.inputs[0])
    ab = _n(nt, 'ShaderNodeMath')
    ab.operation = 'ABSOLUTE'
    L(ax.outputs['Value'], ab.inputs[0])
    wob = _n(nt, 'ShaderNodeTexNoise', Scale=2.5, Detail=4.0)
    L(D, wob.inputs['Vector'])
    off = _n(nt, 'ShaderNodeMath')
    off.operation = 'MULTIPLY_ADD'
    off.inputs[1].default_value = 0.18
    off.inputs[2].default_value = -0.09
    L(wob.outputs['Fac'], off.inputs[0])
    ab2 = _n(nt, 'ShaderNodeMath')
    ab2.operation = 'ADD'
    L(ab.outputs[0], ab2.inputs[0])
    L(off.outputs[0], ab2.inputs[1])
    band = _n(nt, 'ShaderNodeMapRange')
    band.interpolation_type = 'SMOOTHSTEP'
    band.inputs['From Min'].default_value, band.inputs['From Max'].default_value = 0.30, 0.0
    L(ab2.outputs[0], band.inputs['Value'])
    gas = _n(nt, 'ShaderNodeTexNoise', Scale=8.5, Detail=15.0, Roughness=0.66, Distortion=0.25)
    L(D, gas.inputs['Vector'])
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    e = ramp.color_ramp.elements
    e[0].position, e[0].color = 0.40, (0, 0, 0, 1)
    e[1].position, e[1].color = 0.80, (0.85, 0.55, 1.0, 1)
    m = ramp.color_ramp.elements.new(0.58)
    m.color = (0.16, 0.05, 0.34, 1)
    m2 = ramp.color_ramp.elements.new(0.70)
    m2.color = (0.55, 0.16, 0.62, 1)
    L(gas.outputs['Fac'], ramp.inputs['Fac'])
    dust = _n(nt, 'ShaderNodeTexNoise', Scale=14.0, Detail=12.0, Roughness=0.6)
    L(D, dust.inputs['Vector'])
    dm = _n(nt, 'ShaderNodeMapRange')
    dm.inputs['From Min'].default_value, dm.inputs['From Max'].default_value = 0.45, 0.62
    dm.inputs['To Min'].default_value, dm.inputs['To Max'].default_value = 1.0, 0.15
    L(dust.outputs['Fac'], dm.inputs['Value'])
    g1 = _n(nt, 'ShaderNodeMath')
    g1.operation = 'MULTIPLY'
    L(band.outputs['Result'], g1.inputs[0])
    L(dm.outputs['Result'], g1.inputs[1])
    g2 = _n(nt, 'ShaderNodeMath')
    g2.operation = 'MULTIPLY'
    g2.inputs[1].default_value = 0.26
    L(g1.outputs[0], g2.inputs[0])
    neb = nt.nodes.new('ShaderNodeMix')
    neb.data_type, neb.blend_type = 'RGBA', 'MULTIPLY'
    neb.inputs['Factor'].default_value = 1.0
    L(ramp.outputs['Color'], neb.inputs['A'])
    L(g2.outputs[0], neb.inputs['B'])
    # the stars are also denser inside the band
    sb = _n(nt, 'ShaderNodeMath')
    sb.operation = 'MULTIPLY_ADD'
    sb.inputs[1].default_value = 2.0
    sb.inputs[2].default_value = 0.6
    L(band.outputs['Result'], sb.inputs[0])
    s1b = nt.nodes.new('ShaderNodeMix')
    s1b.data_type, s1b.blend_type = 'RGBA', 'MULTIPLY'
    s1b.inputs['Factor'].default_value = 1.0
    L(s1, s1b.inputs['A'])
    L(sb.outputs[0], s1b.inputs['B'])
    add = nt.nodes.new('ShaderNodeMix')
    add.data_type, add.blend_type = 'RGBA', 'ADD'
    add.inputs['Factor'].default_value = 1.0
    L(neb.outputs['Result'], add.inputs['A'])
    L(s1b.outputs['Result'], add.inputs['B'])
    add2 = nt.nodes.new('ShaderNodeMix')
    add2.data_type, add2.blend_type = 'RGBA', 'ADD'
    add2.inputs['Factor'].default_value = 1.0
    L(add.outputs['Result'], add2.inputs['A'])
    L(s2, add2.inputs['B'])
    L(add2.outputs['Result'], bg.inputs['Color'])
    lp = nt.nodes.new('ShaderNodeLightPath')
    mx = _n(nt, 'ShaderNodeMath')
    mx.operation = 'MULTIPLY_ADD'
    mx.inputs[1].default_value = 0.95
    mx.inputs[2].default_value = 0.05
    L(lp.outputs['Is Camera Ray'], mx.inputs[0])
    L(mx.outputs[0], bg.inputs['Strength'])
    return w


def earth():
    """The real Earth (NASA land and oceans mosaic) on a sphere: sun glint on the oceans only, a little relief on the
    land, a moving cloud shell, and a thin blue limb."""
    img = bpy.data.images.load(EARTH_TEX, check_existing=True)
    m = bpy.data.materials.new('earth')
    m.use_nodes = True
    nt = m.node_tree
    L = nt.links.new
    b = nt.nodes['Principled BSDF']
    tc = nt.nodes.new('ShaderNodeTexCoord')
    tx = nt.nodes.new('ShaderNodeTexImage')
    tx.image = img
    tx.interpolation = 'Cubic'
    tx.extension = 'EXTEND'
    L(earth_uv(nt, tc.outputs['Object']), tx.inputs['Vector'])
    hsv = nt.nodes.new('ShaderNodeHueSaturation')
    hsv.inputs['Saturation'].default_value = 1.15
    hsv.inputs['Value'].default_value = 0.9
    L(tx.outputs['Color'], hsv.inputs['Color'])
    L(hsv.outputs['Color'], b.inputs['Base Color'])
    sep = nt.nodes.new('ShaderNodeSeparateColor')
    L(tx.outputs['Color'], sep.inputs['Color'])
    df = _n(nt, 'ShaderNodeMath')                   # ocean: blue clearly above red
    df.operation = 'SUBTRACT'
    L(sep.outputs['Blue'], df.inputs[0])
    L(sep.outputs['Red'], df.inputs[1])
    oc = _n(nt, 'ShaderNodeMapRange')
    oc.inputs['From Min'].default_value, oc.inputs['From Max'].default_value = 0.02, 0.10
    L(df.outputs[0], oc.inputs['Value'])
    rough = _n(nt, 'ShaderNodeMapRange')
    rough.inputs['To Min'].default_value, rough.inputs['To Max'].default_value = 0.92, 0.22
    L(oc.outputs['Result'], rough.inputs['Value'])
    L(rough.outputs['Result'], b.inputs['Roughness'])
    spec = _n(nt, 'ShaderNodeMapRange')
    spec.inputs['To Min'].default_value, spec.inputs['To Max'].default_value = 0.15, 0.6
    L(oc.outputs['Result'], spec.inputs['Value'])
    L(spec.outputs['Result'], b.inputs['Specular IOR Level'])
    bw = nt.nodes.new('ShaderNodeRGBToBW')
    L(tx.outputs['Color'], bw.inputs['Color'])
    bump = _n(nt, 'ShaderNodeBump', Strength=0.25, Distance=0.6)
    L(bw.outputs['Val'], bump.inputs['Height'])
    L(bump.outputs['Normal'], b.inputs['Normal'])
    e = C.sphere('earth', R_EARTH, EARTH_C, m, seg=384)
    e.rotation_euler = earth_rotation(*EARTH_SPOT)
    for p in e.data.polygons:
        p.use_smooth = True
    # clouds: a slow-turning shell, wispy, casting soft shadows on the ground
    cm = bpy.data.materials.new('clouds')
    cm.use_nodes = True
    nt = cm.node_tree
    L = nt.links.new
    out = nt.nodes['Material Output']
    cb = nt.nodes['Principled BSDF']
    cb.inputs['Base Color'].default_value = (0.92, 0.93, 0.95, 1)
    cb.inputs['Roughness'].default_value = 1.0
    tc = nt.nodes.new('ShaderNodeTexCoord')
    mp = _n(nt, 'ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (1 / R_EARTH, 1 / R_EARTH, 1.15 / R_EARTH)
    L(tc.outputs['Object'], mp.inputs['Vector'])
    warp = _n(nt, 'ShaderNodeTexNoise', Scale=3.0, Detail=3.0)
    L(mp.outputs['Vector'], warp.inputs['Vector'])
    wv = _n(nt, 'ShaderNodeVectorMath')
    wv.operation = 'MULTIPLY_ADD'
    wv.inputs[1].default_value = (0.35, 0.35, 0.35)
    L(warp.outputs['Color'], wv.inputs[0])
    L(mp.outputs['Vector'], wv.inputs[2])
    cn = _n(nt, 'ShaderNodeTexNoise', Scale=26.0, Detail=15.0, Roughness=0.72, Distortion=0.2)
    L(wv.outputs['Vector'], cn.inputs['Vector'])
    big = _n(nt, 'ShaderNodeTexNoise', Scale=2.2, Detail=2.0)
    L(mp.outputs['Vector'], big.inputs['Vector'])
    mul = _n(nt, 'ShaderNodeMath')
    mul.operation = 'MULTIPLY_ADD'
    mul.inputs[1].default_value = 0.45
    L(big.outputs['Fac'], mul.inputs[0])
    L(cn.outputs['Fac'], mul.inputs[2])
    cmask = _n(nt, 'ShaderNodeMapRange')
    cmask.interpolation_type = 'SMOOTHSTEP'
    cmask.inputs['From Min'].default_value, cmask.inputs['From Max'].default_value = 0.77, 0.96
    L(mul.outputs[0], cmask.inputs['Value'])
    tr = nt.nodes.new('ShaderNodeBsdfTransparent')
    mx = nt.nodes.new('ShaderNodeMixShader')
    L(cmask.outputs['Result'], mx.inputs[0])
    L(tr.outputs[0], mx.inputs[1])
    L(cb.outputs[0], mx.inputs[2])
    L(mx.outputs[0], out.inputs['Surface'])
    cl = C.sphere('clouds', R_EARTH + 1.0, EARTH_C, cm, seg=384)
    for p in cl.data.polygons:
        p.use_smooth = True
    for f, z in ((1, 0.0), (edl.N_FRAMES, math.radians(0.6))):   # drift
        cl.rotation_euler = (0, 0, z)
        cl.keyframe_insert('rotation_euler', index=2, frame=f)
    # limb: thin blue scattering shell, transparent face-on
    am = bpy.data.materials.new('atmos')
    am.use_nodes = True
    nt = am.node_tree
    L = nt.links.new
    out = nt.nodes['Material Output']
    nt.nodes.remove(nt.nodes['Principled BSDF'])
    lw = _n(nt, 'ShaderNodeLayerWeight', Blend=0.1)
    pw = _n(nt, 'ShaderNodeMath')
    pw.operation = 'POWER'
    pw.inputs[1].default_value = 4.0
    L(lw.outputs['Facing'], pw.inputs[0])
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].color = (0.30, 0.55, 1.0, 1)
    ramp.color_ramp.elements[1].color = (0.55, 0.75, 1.0, 1)
    L(lw.outputs['Facing'], ramp.inputs['Fac'])
    em = _n(nt, 'ShaderNodeEmission', Strength=4.0)
    L(ramp.outputs['Color'], em.inputs['Color'])
    tr = nt.nodes.new('ShaderNodeBsdfTransparent')
    mx = nt.nodes.new('ShaderNodeMixShader')
    L(pw.outputs[0], mx.inputs[0])
    L(tr.outputs[0], mx.inputs[1])
    L(em.outputs[0], mx.inputs[2])
    L(mx.outputs[0], out.inputs['Surface'])
    am.blend_method = 'BLEND'
    at = C.sphere('atmos', R_EARTH + 9, EARTH_C, am, seg=384)
    for p in at.data.polygons:
        p.use_smooth = True
    at.visible_shadow = False
    for o in (cl, at):
        o.visible_diffuse = False
    return e


def bust():
    """The relic bust, moved into orbit under one root (built before Zach: relic.build re-materials 'zach*')."""
    before = set(bpy.data.objects)
    b = relic.build(erode_amount=set_relic.ERODE1)
    for o in b['crystals']:
        set_relic.centre_origin(o)
        o.scale = (set_relic.GROW1,) * 3
    root = C.link(bpy.data.objects.new('bust_root', None))
    for o in set(bpy.data.objects) - before:
        if o.parent is None and o is not root:
            mw = o.matrix_world.copy()
            o.parent = root
            o.matrix_parent_inverse = Matrix()
            o.matrix_basis = mw
    root.location = BUST_AT
    root.rotation_euler = (math.radians(4), math.radians(-3), math.radians(8))
    import cine
    C.PROPS['bust'] = (tuple(BUST_AT), 180 - 8)       # cine subject for the bust shots (facing -Y like the relic set)
    cine.EYES['bust'] = 1.69
    return b, root


def build():
    sc = bpy.context.scene
    world()
    earth()
    b, broot = bust()
    glow = set_relic.crystal_glow(bpy.data.materials['relic_crystal'])
    sun = C.sun(energy=4.2, rot=(0, 0, 0), color=(1.0, 0.96, 0.9), angle=0.53)
    travel = Vector((0.55, 0.62, -0.56)).normalized()      # from front-left and above (Zach faces -Y)
    sun.rotation_euler = travel.to_track_quat('-Z', 'Y').to_euler()
    el = bpy.data.lights.new('earthlight', 'AREA')
    el.size, el.energy, el.color = 40.0, 9000.0, (0.35, 0.5, 1.0)
    elo = C.link(bpy.data.objects.new('earthlight', el))
    elo.location = (0, 10, -22)
    rim = bpy.data.lights.new('violet_rim', 'AREA')
    rim.size, rim.energy, rim.color = 3.0, 380.0, (0.62, 0.32, 1.0)
    ro = C.link(bpy.data.objects.new('violet_rim', rim))
    ro.location = (-2.5, 4.0, 2.2)
    ro.rotation_euler = (Vector((0, 0, 1.2)) - ro.location).to_track_quat('-Z', 'Y').to_euler()
    a = K.zach_actor('costa')
    shots = edl.shots_of(SET)
    for s in shots:
        f0, f1, act = s['f0'], s['f1'], s['act']
        a.key_place(f0, (0, 0), 180)
        K.idle(a, f0, f1, smile=0.75 if 'smile' in act else 0.2, seed=f0,
               head=(0, -8, 0) if s['id'] in ('o1', 'x7') else (0, 0, 0))
        glow.default_value = 0.0
        glow.keyframe_insert('default_value', frame=f0)
        if 'flare' in act:
            fb = edl.frame_of(edl.B(s['beat'] + 1))
            for f, v in ((fb - 1, 0.0), (fb, 8.0), (fb + 12, 1.0), (f1, 0.3)):
                glow.default_value = v
                glow.keyframe_insert('default_value', frame=f)
        elif 'bust' in act:
            glow.default_value = 0.35
            glow.keyframe_insert('default_value', frame=f0)
    # floating: the chair bobs and sways through the whole set; o4 turns slowly
    r = a.root
    fcz = None
    for f in range(1, edl.N_FRAMES + 1, 6):
        t = f / 24
        r.location.z = 0.06 * math.sin(t * 2 * math.pi / 4.4)
        r.keyframe_insert('location', index=2, frame=f)
    for fc in r.animation_data.action.fcurves:
        if fc.data_path == 'location' and fc.array_index == 2:
            for k in fc.keyframe_points:
                k.interpolation = 'BEZIER'
        else:
            for k in fc.keyframe_points:
                k.interpolation = 'CONSTANT'
    for f in range(1, edl.N_FRAMES + 1, 8):
        t = f / 24
        broot.location = BUST_AT + Vector((0, 0, 0.05 * math.sin(t * 2 * math.pi / 5.3 + 1)))
        broot.rotation_euler = (math.radians(4 + 1.5 * math.sin(t * 0.4)), math.radians(-3), math.radians(8 + 0.25 * t))
        broot.keyframe_insert('location', frame=f)
        broot.keyframe_insert('rotation_euler', frame=f)
    ad = bpy.data.materials['relic_crystal'].node_tree.animation_data
    for fc in ad.action.fcurves:
        for k in fc.keyframe_points:
            k.interpolation = 'LINEAR'

    def points(s):
        sc.frame_set(s['f0'])
        bpy.context.view_layer.update()
        P = {}
        hd = K.bone_point(a, 'Bip01 Head', (0, 0, 0.05))
        P['zach_head'] = hd
        P['orb_ews0'] = hd + Vector((5.5, -13.5, 3.2))
        P['orb_ews1'] = hd + Vector((4.2, -10.5, 2.4))
        P['earth'] = Vector((-35, 140, -48))
        P['earth_cam'] = hd + Vector((1.6, -2.6, 1.6))
        M = broot.matrix_world
        bf = M @ Vector((0, -0.09, 1.66))
        P['bust_face'] = bf
        P['bust_chip'] = set_relic.centroid(b['chip'])
        P['orb_bust0'] = bf + Vector((0.5, -1.6, 0.15))
        P['orb_bust1'] = bf + Vector((0.3, -1.25, 0.08))
        P['orb_bust2'] = bf + Vector((0.95, -1.05, 0.2))
        P['orb_bust3'] = bf + Vector((-0.9, -1.1, 0.25))
        P['orb_chip'] = P['bust_chip'] + Vector((-0.27, -0.2, 0.03))
        return P
    sc.frame_set(1)
    return dict(actors={'zach': a}, points=points, shake=0.06)
