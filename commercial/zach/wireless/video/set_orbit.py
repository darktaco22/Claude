"""ORBIT: above the Earth in a purple nebula (the bridge "Take me where the stars live", verse 3 intercuts, the
final hook). Zach (costa) floats in the GT chair; the stone bust floats beside him for f1, f6-f8.

Earth is a 900 m sphere 55 m below Zach (horizon dip ~20 deg): procedural oceans, land, a cloud shell and a violet
limb glow. A hard sun from screen right-behind, a blue Earthlight from below, a star and nebula world.
"""
import math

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


def world():
    sc = bpy.context.scene
    w = bpy.data.worlds.new('space')
    sc.world = w
    w.use_nodes = True
    nt = w.node_tree
    bg = nt.nodes['Background']
    tc = nt.nodes.new('ShaderNodeTexCoord')
    # stars: tiny voronoi cells, random brightness
    vo = nt.nodes.new('ShaderNodeTexVoronoi')
    vo.inputs['Scale'].default_value = 520.0
    vo.inputs['Randomness'].default_value = 1.0
    nt.links.new(tc.outputs['Generated'], vo.inputs['Vector'])
    th = nt.nodes.new('ShaderNodeMapRange')
    th.inputs['From Min'].default_value, th.inputs['From Max'].default_value = 0.045, 0.0
    nt.links.new(vo.outputs['Distance'], th.inputs['Value'])
    pw = nt.nodes.new('ShaderNodeMath')
    pw.operation = 'POWER'
    pw.inputs[1].default_value = 6.0
    nt.links.new(th.outputs['Result'], pw.inputs[0])
    sep = nt.nodes.new('ShaderNodeSeparateColor')
    nt.links.new(vo.outputs['Color'], sep.inputs['Color'])
    keep = nt.nodes.new('ShaderNodeMath')
    keep.operation = 'GREATER_THAN'
    keep.inputs[1].default_value = 0.72
    nt.links.new(sep.outputs['Red'], keep.inputs[0])
    st = nt.nodes.new('ShaderNodeMath')
    st.operation = 'MULTIPLY'
    nt.links.new(pw.outputs[0], st.inputs[0])
    nt.links.new(keep.outputs[0], st.inputs[1])
    stars = nt.nodes.new('ShaderNodeMath')
    stars.operation = 'MULTIPLY'
    stars.inputs[1].default_value = 3.0
    nt.links.new(st.outputs[0], stars.inputs[0])
    # nebula: two noise layers through a violet-magenta ramp, gathered in a band across the sky
    nz = nt.nodes.new('ShaderNodeTexNoise')
    nz.inputs['Scale'].default_value = 1.6
    nz.inputs['Detail'].default_value = 10.0
    nz.inputs['Roughness'].default_value = 0.62
    nz.inputs['Distortion'].default_value = 0.8
    nt.links.new(tc.outputs['Generated'], nz.inputs['Vector'])
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    e = ramp.color_ramp.elements
    e[0].position, e[0].color = 0.42, (0, 0, 0, 1)
    e[1].position, e[1].color = 0.78, (0.55, 0.16, 0.95, 1)
    mid = ramp.color_ramp.elements.new(0.62)
    mid.color = (0.10, 0.03, 0.28, 1)
    hot = ramp.color_ramp.elements.new(0.9)
    hot.color = (1.0, 0.45, 0.85, 1)
    nt.links.new(nz.outputs['Fac'], ramp.inputs['Fac'])
    sepz = nt.nodes.new('ShaderNodeSeparateXYZ')
    nt.links.new(tc.outputs['Generated'], sepz.inputs['Vector'])
    band = nt.nodes.new('ShaderNodeMapRange')       # strongest a little above the horizon
    band.inputs['From Min'].default_value, band.inputs['From Max'].default_value = -0.05, 0.55
    band.inputs['To Min'].default_value, band.inputs['To Max'].default_value = 1.0, 0.25
    nt.links.new(sepz.outputs['Z'], band.inputs['Value'])
    neb = nt.nodes.new('ShaderNodeMix')
    neb.data_type = 'RGBA'
    neb.blend_type = 'MULTIPLY'
    neb.inputs['Factor'].default_value = 1.0
    nt.links.new(ramp.outputs['Color'], neb.inputs['A'])
    nt.links.new(band.outputs['Result'], neb.inputs['B'])
    add = nt.nodes.new('ShaderNodeMix')
    add.data_type = 'RGBA'
    add.blend_type = 'ADD'
    add.inputs['Factor'].default_value = 1.0
    nt.links.new(neb.outputs['Result'], add.inputs['A'])
    nt.links.new(stars.outputs[0], add.inputs['B'])
    nt.links.new(add.outputs['Result'], bg.inputs['Color'])
    bg.inputs['Strength'].default_value = 0.6
    # what the world adds to lighting is small (space is black): camera rays see it in full
    lp = nt.nodes.new('ShaderNodeLightPath')
    mx = nt.nodes.new('ShaderNodeMath')
    mx.operation = 'MULTIPLY_ADD'
    mx.inputs[1].default_value = 0.55
    mx.inputs[2].default_value = 0.05
    nt.links.new(lp.outputs['Is Camera Ray'], mx.inputs[0])
    nt.links.new(mx.outputs[0], bg.inputs['Strength'])
    return w


def earth():
    m = bpy.data.materials.new('earth')
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    tc = nt.nodes.new('ShaderNodeTexCoord')
    mp = nt.nodes.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (1 / R_EARTH,) * 3
    nt.links.new(tc.outputs['Object'], mp.inputs['Vector'])
    land = nt.nodes.new('ShaderNodeTexNoise')
    land.inputs['Scale'].default_value = 3.2
    land.inputs['Detail'].default_value = 12.0
    land.inputs['Roughness'].default_value = 0.6
    nt.links.new(mp.outputs['Vector'], land.inputs['Vector'])
    mask = nt.nodes.new('ShaderNodeMapRange')
    mask.inputs['From Min'].default_value, mask.inputs['From Max'].default_value = 0.52, 0.535
    nt.links.new(land.outputs['Fac'], mask.inputs['Value'])
    lcol = nt.nodes.new('ShaderNodeValToRGB')
    lcol.color_ramp.elements[0].color = (0.10, 0.12, 0.05, 1)
    lcol.color_ramp.elements[1].color = (0.32, 0.24, 0.14, 1)
    det = nt.nodes.new('ShaderNodeTexNoise')
    det.inputs['Scale'].default_value = 40.0
    det.inputs['Detail'].default_value = 8.0
    nt.links.new(mp.outputs['Vector'], det.inputs['Vector'])
    nt.links.new(det.outputs['Fac'], lcol.inputs['Fac'])
    col = nt.nodes.new('ShaderNodeMix')
    col.data_type = 'RGBA'
    col.inputs['A'].default_value = (0.005, 0.02, 0.07, 1)
    nt.links.new(mask.outputs['Result'], col.inputs['Factor'])
    nt.links.new(lcol.outputs['Color'], col.inputs['B'])
    nt.links.new(col.outputs['Result'], b.inputs['Base Color'])
    rough = nt.nodes.new('ShaderNodeMapRange')
    rough.inputs['To Min'].default_value, rough.inputs['To Max'].default_value = 0.25, 0.9
    nt.links.new(mask.outputs['Result'], rough.inputs['Value'])
    nt.links.new(rough.outputs['Result'], b.inputs['Roughness'])
    e = C.sphere('earth', R_EARTH, EARTH_C, m, seg=256)
    # clouds
    cm = bpy.data.materials.new('clouds')
    cm.use_nodes = True
    nt = cm.node_tree
    out = nt.nodes['Material Output']
    cb = nt.nodes['Principled BSDF']
    cb.inputs['Base Color'].default_value = (0.95, 0.95, 0.97, 1)
    cb.inputs['Roughness'].default_value = 1.0
    tc = nt.nodes.new('ShaderNodeTexCoord')
    mp = nt.nodes.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (1 / R_EARTH, 1 / R_EARTH, 2.2 / R_EARTH)
    nt.links.new(tc.outputs['Object'], mp.inputs['Vector'])
    cn = nt.nodes.new('ShaderNodeTexNoise')
    cn.inputs['Scale'].default_value = 9.0
    cn.inputs['Detail'].default_value = 14.0
    cn.inputs['Roughness'].default_value = 0.66
    cn.inputs['Distortion'].default_value = 0.6
    nt.links.new(mp.outputs['Vector'], cn.inputs['Vector'])
    cmask = nt.nodes.new('ShaderNodeMapRange')
    cmask.inputs['From Min'].default_value, cmask.inputs['From Max'].default_value = 0.5, 0.68
    nt.links.new(cn.outputs['Fac'], cmask.inputs['Value'])
    tr = nt.nodes.new('ShaderNodeBsdfTransparent')
    mx = nt.nodes.new('ShaderNodeMixShader')
    nt.links.new(cmask.outputs['Result'], mx.inputs[0])
    nt.links.new(tr.outputs[0], mx.inputs[1])
    nt.links.new(cb.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs['Surface'])
    cl = C.sphere('clouds', R_EARTH + 1.2, EARTH_C, cm, seg=256)
    cl.visible_shadow = False
    # limb glow: an emissive fresnel shell, transparent face-on
    am = bpy.data.materials.new('atmos')
    am.use_nodes = True
    nt = am.node_tree
    out = nt.nodes['Material Output']
    nt.nodes.remove(nt.nodes['Principled BSDF'])
    lw = nt.nodes.new('ShaderNodeLayerWeight')
    lw.inputs['Blend'].default_value = 0.12
    pw = nt.nodes.new('ShaderNodeMath')
    pw.operation = 'POWER'
    pw.inputs[1].default_value = 3.0
    nt.links.new(lw.outputs['Facing'], pw.inputs[0])
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].color = (0.25, 0.45, 1.0, 1)
    ramp.color_ramp.elements[1].color = (0.62, 0.25, 1.0, 1)
    nt.links.new(lw.outputs['Facing'], ramp.inputs['Fac'])
    em = nt.nodes.new('ShaderNodeEmission')
    em.inputs['Strength'].default_value = 3.0
    nt.links.new(ramp.outputs['Color'], em.inputs['Color'])
    tr = nt.nodes.new('ShaderNodeBsdfTransparent')
    mx = nt.nodes.new('ShaderNodeMixShader')
    nt.links.new(pw.outputs[0], mx.inputs[0])
    nt.links.new(tr.outputs[0], mx.inputs[1])
    nt.links.new(em.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs['Surface'])
    am.blend_method = 'BLEND'
    at = C.sphere('atmos', R_EARTH + 14, EARTH_C, am, seg=256)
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
    sun = C.sun(energy=5.0, rot=(68, 0, 115), color=(1.0, 0.97, 0.94), angle=0.6)
    el = bpy.data.lights.new('earthlight', 'AREA')
    el.size, el.energy, el.color = 40.0, 9000.0, (0.35, 0.5, 1.0)
    elo = C.link(bpy.data.objects.new('earthlight', el))
    elo.location = (0, 10, -22)
    rim = bpy.data.lights.new('violet_rim', 'AREA')
    rim.size, rim.energy, rim.color = 4.0, 260.0, (0.7, 0.35, 1.0)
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
        P['bust_chip'] = b['chip'].matrix_world.translation.copy()
        P['orb_bust0'] = bf + Vector((0.5, -1.6, 0.15))
        P['orb_bust1'] = bf + Vector((0.3, -1.25, 0.08))
        P['orb_bust2'] = bf + Vector((0.95, -1.05, 0.2))
        P['orb_bust3'] = bf + Vector((-0.9, -1.1, 0.25))
        P['orb_chip'] = P['bust_chip'] + Vector((-0.27, -0.2, 0.03))
        return P
    sc.frame_set(1)
    return dict(actors={'zach': a}, points=points, shake=0.06)
