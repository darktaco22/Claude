"""It goes around the world (film 2): a night-side Earth in space, the clip lighting up city after city. Glowing pins
pop up across the globe and arcs leap between them while the camera pulls back from the first pin to the whole planet.
(Film 1 used a wall of phones here.)"""
import math
import random

import bpy
from mathutils import Vector

import common as C

R = 2.0


def earth_night():
    m = bpy.data.materials.new('earth_night')
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    nz = nt.nodes.new('ShaderNodeTexNoise')
    nz.inputs['Scale'].default_value = 1.8
    nz.inputs['Detail'].default_value = 8.0
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].position = 0.5
    ramp.color_ramp.elements[0].color = (0.005, 0.02, 0.06, 1)          # ocean
    ramp.color_ramp.elements[1].position = 0.54
    ramp.color_ramp.elements[1].color = (0.03, 0.05, 0.03, 1)          # land at night
    nt.links.new(nz.outputs['Fac'], ramp.inputs['Fac'])
    nt.links.new(ramp.outputs['Color'], b.inputs['Base Color'])
    # city lights: fine voronoi specks, only on land
    vor = nt.nodes.new('ShaderNodeTexVoronoi')
    vor.inputs['Scale'].default_value = 45.0
    city = nt.nodes.new('ShaderNodeValToRGB')
    city.color_ramp.elements[0].position = 0.0
    city.color_ramp.elements[0].color = (1.0, 0.7, 0.35, 1)
    city.color_ramp.elements[1].position = 0.16
    city.color_ramp.elements[1].color = (0, 0, 0, 1)
    nt.links.new(vor.outputs['Distance'], city.inputs['Fac'])
    land = nt.nodes.new('ShaderNodeMath')
    land.operation = 'GREATER_THAN'
    land.inputs[1].default_value = 0.53
    nt.links.new(nz.outputs['Fac'], land.inputs[0])
    mul = nt.nodes.new('ShaderNodeMix')
    mul.data_type = 'RGBA'
    nt.links.new(land.outputs[0], mul.inputs['Factor'])
    mul.inputs[6].default_value = (0, 0, 0, 1)
    nt.links.new(city.outputs['Color'], mul.inputs[7])
    nt.links.new(mul.outputs[2], b.inputs['Emission Color'])
    b.inputs['Emission Strength'].default_value = 7.0
    b.inputs['Roughness'].default_value = 0.5
    return m


def atmosphere():
    m = bpy.data.materials.new('atmo')
    m.use_nodes = True
    nt = m.node_tree
    out = nt.nodes['Material Output']
    nt.nodes.remove(nt.nodes['Principled BSDF'])
    lw = nt.nodes.new('ShaderNodeLayerWeight')
    lw.inputs['Blend'].default_value = 0.25
    em = nt.nodes.new('ShaderNodeEmission')
    em.inputs['Color'].default_value = (0.2, 0.5, 1.0, 1)
    tr = nt.nodes.new('ShaderNodeBsdfTransparent')
    mix = nt.nodes.new('ShaderNodeMixShader')
    pw = nt.nodes.new('ShaderNodeMath')
    pw.operation = 'POWER'
    pw.inputs[1].default_value = 3.0
    nt.links.new(lw.outputs['Facing'], pw.inputs[0])
    nt.links.new(pw.outputs[0], em.inputs['Strength'])
    nt.links.new(lw.outputs['Facing'], mix.inputs['Fac'])
    nt.links.new(tr.outputs['BSDF'], mix.inputs[1])
    nt.links.new(em.outputs['Emission'], mix.inputs[2])
    nt.links.new(mix.outputs['Shader'], out.inputs['Surface'])
    m.blend_method = 'BLEND'
    return m


def on_sphere(lat, lon, r=R):
    la, lo = math.radians(lat), math.radians(lon)
    return Vector((r * math.cos(la) * math.sin(lo), -r * math.cos(la) * math.cos(lo), r * math.sin(la)))


def build():
    C.world_color((0.0, 0.0, 0.004), 1.0)
    rnd = random.Random(8)
    star = C.mat('star', emit=(1, 1, 1), emit_strength=6.0)
    for i in range(260):
        d = Vector((rnd.gauss(0, 1), rnd.gauss(0, 1), rnd.gauss(0, 1))).normalized() * 60
        s = C.sphere(f'star{i}', rnd.uniform(0.03, 0.09), tuple(d), star, seg=6)
        s['cine_ignore'] = True
    root = C.link(bpy.data.objects.new('globe_root', None))
    earth = C.sphere('earth', R, (0, 0, 0), earth_night(), seg=96)
    for p in earth.data.polygons:
        p.use_smooth = True
    earth.parent = root
    atmo = C.sphere('atmo', R * 1.04, (0, 0, 0), atmosphere(), seg=64)
    atmo.visible_shadow = False
    atmo['cine_ignore'] = True
    for p in atmo.data.polygons:
        p.use_smooth = True
    C.area('rim_sun', (-7, 9, 4), (0, 0, 0), 4.0, 500.0, (0.6, 0.75, 1.0))
    sh = C.shots_for('phones')[0]
    f0, f1 = sh['f0'], sh['f1']
    for f, a in ((f0, -20), (f1, 8)):                 # the planet turns under the camera
        root.rotation_euler = (0, 0, math.radians(a))
        root.keyframe_insert('rotation_euler', frame=f)
    C.hold_interp(root, 'LINEAR')
    # pins: the first one (Texas) right in front of the lens, then the rest spread out in waves
    pin_m = C.mat('pin', emit=(1.0, 0.85, 0.3), emit_strength=25.0)
    beam_m = C.mat('beam', emit=(1.0, 0.7, 0.25), emit_strength=8.0)
    first = (29.4, -98.5)
    spots = [first] + [(rnd.uniform(-35, 62), first[1] + rnd.uniform(-75, 75)) for _ in range(46)]
    pts = []
    for i, (la, lo) in enumerate(spots):
        p = on_sphere(la, lo)
        n = p.normalized()
        pin = C.sphere(f'pin{i}', 0.016, tuple(p + n * 0.01), pin_m, seg=8)
        beam = C.cyl(f'beam{i}', 0.003, 0.2, tuple(p + n * 0.1), beam_m, verts=8)
        beam.rotation_mode = 'QUATERNION'
        beam.rotation_quaternion = n.to_track_quat('Z', 'Y')
        on = f0 + (0 if i == 0 else 4 + int((i / len(spots)) * (f1 - f0 - 14)))
        for o in (pin, beam):
            o.parent = root
            o['cine_ignore'] = True
            for f, s in ((1, 0.0), (on - 1, 0.0), (on + 2, 1.5), (on + 4, 1.0)):
                o.scale = (s, s, s)
                o.keyframe_insert('scale', frame=f)
        pts.append((p, on))
    # arcs leaping from city to city as the clip is shared
    arc_m = C.mat('arc', emit=(1.0, 0.8, 0.35), emit_strength=6.0)
    for k in range(18):
        a, b = pts[rnd.randrange(0, min(len(pts), 3 + k * 2))], pts[1 + rnd.randrange(len(pts) - 1)]
        pa, pb = a[0], b[0]
        mid = (pa + pb) / 2
        mid = mid.normalized() * (R + 0.25 + 0.35 * (pa - pb).length / (2 * R))
        cu = bpy.data.curves.new(f'arc{k}', 'CURVE')
        cu.dimensions = '3D'
        cu.bevel_depth = 0.004
        sp = cu.splines.new('BEZIER')
        sp.bezier_points.add(1)
        q0, q1 = sp.bezier_points
        q0.co, q1.co = pa, pb
        q0.handle_left = q0.handle_right = pa + (mid - pa) * 0.9
        q1.handle_left = q1.handle_right = pb + (mid - pb) * 0.9
        o = C.link(bpy.data.objects.new(f'arc{k}', cu))
        o.data.materials.append(arc_m)
        o.parent = root
        o['cine_ignore'] = True
        st = max(a[1], f0 + 6 + k * 2)
        for f, v in ((1, 0.0), (st, 0.0), (st + 10, 1.0)):
            cu.bevel_factor_end = v
            cu.keyframe_insert('bevel_factor_end', frame=f)
    # camera: starts on the first pin (as it turns into view), pulls back to the whole planet
    bpy.context.view_layer.update()
    C.PROPS['globe'] = ((0, 0, 0), 180)
    root.rotation_euler = (0, 0, math.radians(-20))
    bpy.context.view_layer.update()
    p_first = root.matrix_world @ pts[0][0]
    n = p_first.normalized()
    specs = {'p1': dict(subject='globe', look_at=(0, 0, 0.15), cam_at=tuple(p_first + n * 1.1 + Vector((0, 0, 0.08))),
                        cam_at1=tuple(n * 8.6 + Vector((0, 0, 0.8))), lens=35, fstop=8.0, nolights=True, ease='in')}
    C.build_cameras('phones', {}, specs, shake=0.2)
    cam = bpy.data.objects['cam_p1']
    for f in range(f0, f1 + 1):               # keep the first pin centred early, the globe centred late
        bpy.context.scene.frame_set(f)
        cam.data.dof.focus_distance = max(0.3, (cam.matrix_world.translation.length - R))
        cam.data.dof.keyframe_insert('focus_distance', frame=f)
