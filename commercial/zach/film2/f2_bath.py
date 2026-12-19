"""The bathroom (film 2): "And a wheelchair-accessible bathroom." The door opens on it like the gates of heaven: a roll-in
shower with no curb, a fold-down seat, chrome grab bars everywhere, a sink he can roll under, a shaft of golden light,
slow sparkles (w1, over Zach's shoulder from the hall). w2: "To pay for a bathroom." A grab bar insert with a glint."""
import math
import random

import bpy
from mathutils import Vector

import common as C

W, D, H = 3.4, 3.0, 2.6


def shaft_mat():
    m = bpy.data.materials.new('god_shaft')
    m.use_nodes = True
    nt = m.node_tree
    out = nt.nodes['Material Output']
    nt.nodes.remove(nt.nodes['Principled BSDF'])
    tr = nt.nodes.new('ShaderNodeBsdfTransparent')
    em = nt.nodes.new('ShaderNodeEmission')
    em.inputs['Color'].default_value = (1.0, 0.86, 0.55, 1)
    em.inputs['Strength'].default_value = 0.7
    # fade toward the edges of the cone (facing ratio) so it reads as a soft beam, not a solid
    lw = nt.nodes.new('ShaderNodeLayerWeight')
    lw.inputs['Blend'].default_value = 0.35
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].color = (0.82, 0.82, 0.82, 1)
    ramp.color_ramp.elements[1].color = (1, 1, 1, 1)
    nt.links.new(lw.outputs['Facing'], ramp.inputs['Fac'])
    mix = nt.nodes.new('ShaderNodeMixShader')
    nt.links.new(ramp.outputs['Color'], mix.inputs['Fac'])
    nt.links.new(em.outputs['Emission'], mix.inputs[1])
    nt.links.new(tr.outputs['BSDF'], mix.inputs[2])
    nt.links.new(mix.outputs['Shader'], out.inputs['Surface'])
    m.blend_method = 'BLEND'
    return m


def build():
    C.world_color((0.9, 0.9, 0.95), 0.2)
    tile = C.mat('bath_tile', (0.62, 0.74, 0.76), 0.18, coat=0.3)
    floor = C.mat('bath_floor', (0.82, 0.83, 0.85), 0.3)
    C.room('bath', W, D, H, tile, floor, C.mat('bath_ceil', (0.98, 0.98, 0.98), 0.8), open_sides=('-y',))
    # front wall with a wide doorway (no threshold), and a dim hall outside
    wall = C.mat('hall_wall2', (0.55, 0.52, 0.48), 0.8)
    for side in (-1, 1):
        C.box(f'front_wall{side}', ((W - 1.1) / 2, 0.12, H), (side * (1.1 / 2 + (W - 1.1) / 4), -D / 2, H / 2), wall)
    C.box('front_lintel', (1.1, 0.12, 0.45), (0, -D / 2, H - 0.225), wall)
    C.plane('hall_floor2', 4, 3, (0, -D / 2 - 1.5, 0), C.mat('hall_floor2', (0.32, 0.25, 0.18), 0.6))
    C.plane('hall_back', 4, H, (0, -D / 2 - 3.0, H / 2), wall, rot=(90, 0, 180))
    door = C.box('door', (1.0, 0.04, 2.05), (0, 0, 1.025), C.mat('door_wood', (0.6, 0.45, 0.3), 0.5))
    hinge = C.link(bpy.data.objects.new('door_hinge', None))
    hinge.location = (-0.55, -D / 2 - 0.02, 0)
    door.parent = hinge
    door.location = (0.5, 0, 1.025)
    sh = {s['id']: s for s in C.shots_for('bath')}
    f1 = sh['w1']['f0']
    for f, a in ((1, 0), (f1 + 2, 0), (f1 + 20, -100)):          # swings into the hall, toward the left
        hinge.rotation_euler = (0, 0, math.radians(a))
        hinge.keyframe_insert('rotation_euler', frame=f)
    chrome = C.mat('chrome', (0.95, 0.95, 0.97), 0.05, metal=1.0)
    # roll-in shower (back right): flush floor, linear drain, glass panel, rail head, fold-down seat
    C.box('shower_floor', (1.3, 1.3, 0.004), (W / 2 - 0.65, D / 2 - 0.65, 0.002), C.mat('shower_tile', (0.7, 0.74, 0.78), 0.2))
    C.box('drain', (1.1, 0.06, 0.006), (W / 2 - 0.65, D / 2 - 1.24, 0.003), chrome)
    glass = C.mat('glass', (0.9, 0.95, 1.0), 0.02)
    glass.node_tree.nodes['Principled BSDF'].inputs['Transmission Weight'].default_value = 1.0
    C.box('glass_panel', (0.01, 0.75, 2.0), (W / 2 - 1.32, D / 2 - 0.38, 1.0), glass)
    C.cyl('shower_rail', 0.015, 1.1, (W / 2 - 0.04, D / 2 - 0.65, 1.35), chrome, verts=12)
    C.cyl('shower_head', 0.11, 0.03, (W / 2 - 0.25, D / 2 - 0.65, 2.15), chrome, rot=(0, 0, 0), verts=24)
    C.cyl('shower_arm', 0.012, 0.25, (W / 2 - 0.12, D / 2 - 0.65, 2.18), chrome, rot=(0, 90, 0), verts=8)
    C.box('fold_seat', (0.45, 0.4, 0.04), (W / 2 - 0.25, D / 2 - 1.05, 0.48), C.mat('seat_white', (0.95, 0.95, 0.95), 0.4))
    # grab bars: lots of them, the stars of the show
    bars = [('gb_shower', (W / 2 - 0.03, D / 2 - 0.6, 0.9), 0.9, (90, 0, 0)), ('gb_shower2', (W / 2 - 0.65, D / 2 - 0.03, 0.9), 0.9, (0, 90, 0)),
            ('gb_toilet', (-W / 2 + 0.03, 0.55, 0.78), 0.75, (90, 0, 0)), ('gb_toilet2', (-W / 2 + 0.55, D / 2 - 0.03, 0.85), 0.7, (0, 90, 0)),
            ('gb_sink', (-W / 2 + 0.03, -0.6, 0.95), 0.6, (90, 0, 0))]
    for name, loc, ln, rot in bars:
        C.cyl(name, 0.019, ln, loc, chrome, rot=rot, verts=16)
        for s in (-1, 1):
            off = Vector((0, s * ln / 2, 0)) if rot[0] else Vector((s * ln / 2, 0, 0))
            C.cyl(f'{name}_flange{s}', 0.035, 0.05, tuple(Vector(loc) + off), chrome,
                  rot=(0, 90, 0) if rot[0] else (90, 0, 0), verts=16)
    # toilet (back left) and a wall sink with knee space under it (left wall)
    porcelain = C.mat('porcelain', (0.97, 0.97, 0.97), 0.08, coat=0.8)
    C.box('toilet_base', (0.38, 0.55, 0.42), (-W / 2 + 0.55, D / 2 - 0.45, 0.21), porcelain, bevel=0.08)
    C.box('toilet_tank', (0.42, 0.18, 0.4), (-W / 2 + 0.55, D / 2 - 0.1, 0.62), porcelain, bevel=0.04)
    C.box('toilet_seat', (0.4, 0.5, 0.04), (-W / 2 + 0.55, D / 2 - 0.5, 0.44), porcelain, bevel=0.02)
    C.box('sink', (0.5, 0.42, 0.14), (-W / 2 + 0.25, -0.6, 0.82), porcelain, bevel=0.05)
    C.cyl('tap', 0.015, 0.14, (-W / 2 + 0.08, -0.6, 0.93), chrome, verts=12)
    C.plane('mirror', 0.6, 0.8, (-W / 2 + 0.005, -0.6, 1.5), C.mat('mirror', (0.9, 0.9, 0.9), 0.02, metal=1.0), rot=(90, 0, 90))
    # heaven: a golden key from above, a soft beam cone, a warm glow behind the shower glass, slow sparkles
    C.area('heaven_top', (0.2, 0.5, H - 0.05), (0.2, 0.5, 0), 1.8, 240.0, (1, 0.88, 0.65))
    C.area('heaven_back', (W / 2 - 0.65, D / 2 - 0.1, 1.4), (0, -1, 1.0), 1.2, 45.0, (1, 0.85, 0.6))
    C.area('hall_dim', (0, -D / 2 - 2.5, 2.2), (0, -D / 2, 1.0), 1.0, 25.0, (0.8, 0.85, 1.0))
    bpy.ops.mesh.primitive_cone_add(vertices=48, radius1=1.05, radius2=0.22, depth=H, location=(0.3, 0.6, H / 2))
    cone = bpy.context.active_object
    cone.name = 'god_shaft'
    cone.data.materials.append(shaft_mat())
    cone.visible_shadow = False
    cone['cine_ignore'] = True
    C.key_vis(cone, [(1, sh['w1']['f1'])])          # only in the reveal (the w2 camera sits inside it)
    for k in range(4):
        C.sparks((0.3 + (k - 1.5) * 0.3, 0.5, 1.9), f1 + 6 + k * 6, sh['w1']['f1'], n=40, seed=80 + k, speed=0.35,
                 color=(1, 0.88, 0.55), life=(30, 60), name=f'sparkle{k}', size=0.006)
    # w2: a glint travelling along the shower grab bar
    gb = Vector((W / 2 - 0.03, D / 2 - 0.6, 0.9))
    glint = C.sphere('glint', 0.012, tuple(gb), C.mat('glint', emit=(1, 1, 1), emit_strength=60.0), seg=12)
    star = C.link(bpy.data.objects.new('glint_star', None))
    for k, rot in enumerate(((0, 0, 0), (0, 0, 90), (0, 0, 45), (0, 0, -45))):
        ray = C.box(f'glint_ray{k}', (0.004, 0.0012, 0.12 if k < 2 else 0.06), (0, 0, 0), C.mat('glint'), rot=(rot[2], 0, 0))
        ray.rotation_euler = (math.radians(rot[2]), 0, 0)
        ray.parent = star
    star.parent = glint
    star.rotation_euler = (0, 0, math.radians(90))
    f2, e2 = sh['w2']['f0'], sh['w2']['f1']
    for f, dy, s in ((1, -0.45, 0.0), (f2 + 4, -0.45, 0.0), (f2 + 8, -0.3, 1.0), (f2 + 22, 0.25, 1.4), (f2 + 28, 0.4, 0.0)):
        glint.location = gb + Vector((-0.016, dy, 0.014))
        glint.scale = (s, s, s)
        glint.keyframe_insert('location', frame=f)
        glint.keyframe_insert('scale', frame=f)
    glint['cine_ignore'] = True
    # Zach in the doorway for w1 (from behind, the light on him)
    z = C.zach_actor('godspeed', hands='joystick')
    z.key_place(f1, (0.0, -D / 2 - 1.0), 0)
    z.key_place(f1 + 10, (0.0, -D / 2 - 1.0), 0)
    z.key_place(sh['w1']['f1'], (0.0, -D / 2 - 0.55), 0)
    C.idle_keys(z, f1, sh['w1']['f1'], lambda f, h: C.zach_pose(z, f, head=(h[0], h[1] - 6, h[2]), smile=1.0, hands='joystick'),
                every=24, amp=1.0, seed=51)
    C.glow_eyes(z, [(1, 0), (f1 + 18, 0), (f1 + 24, 0.8), (sh['w1']['f1'], 0.8), (sh['w1']['f1'] + 1, 0)],
                color=(1.0, 0.9, 0.6))
    C.PROPS['bar'] = ((gb.x, gb.y, 0), 90)
    actors = {'zach': z}
    specs = {
        'w1': dict(subject='zach', look_at=(0.15, 0.6, 1.15), cam_at=(0.5, -D / 2 - 2.3, 1.78), cam_at1=(0.45, -D / 2 - 1.75, 1.7),
                   lens=24, fstop=5.6, light_at=(0.0, -D / 2 - 0.8, 0.0), light_h=1.2, light=0.05, mood='dawn'),
        # a 3/4 product shot along the bar, the shower and seat behind it (square-on at 0.4 m it was a white wall)
        'w2': dict(subject='bar', look_at=tuple(gb + Vector((0, 0.15, 0.02))), cam_at=tuple(gb + Vector((-0.62, -0.72, 0.14))),
                   cam_at1=tuple(gb + Vector((-0.5, -0.58, 0.1))), lens=35, fstop=2.8, focus=0.85, nolights=True),
    }
    # w2 is a close-up on bright tile: the heaven lights drop to a third so the wall is not blown out
    for n in ('heaven_top', 'heaven_back'):
        ld = bpy.data.objects[n].data
        e = ld.energy
        for f, k in ((f2 - 1, 1.0), (f2, 0.33)):
            ld.energy = e * k
            ld.keyframe_insert('energy', frame=f)
        for p in ld.animation_data.action.fcurves[0].keyframe_points:
            p.interpolation = 'CONSTANT'
    C.build_cameras('bath', actors, specs, shake=0.3)
    C.shot_lights('bath', actors, specs, mood='dawn', power=0.05, key_side=-1)
