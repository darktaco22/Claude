"""Living room: Zach sits perfectly still while the robot vacuum he drives with his mind cleans around him.
His wife films it (seen only from behind); her first edit on the phone."""
import math

import bpy
from mathutils import Matrix, Vector

import common as C

ZXY = (0.55, 0.45)
VC, VR = Vector((0.45, -0.75)), 0.85          # vacuum circle centre and radius


def image_switch(name, a, b, keys, emit=1.4):
    """Screen material that cuts from image a to image b: keys [(frame, 0 or 1)]."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes['Principled BSDF']
    ta, tb = nt.nodes.new('ShaderNodeTexImage'), nt.nodes.new('ShaderNodeTexImage')
    ta.image = bpy.data.images.load(a, check_existing=True)
    tb.image = bpy.data.images.load(b, check_existing=True)
    mix = nt.nodes.new('ShaderNodeMix')
    mix.data_type = 'RGBA'
    nt.links.new(ta.outputs['Color'], mix.inputs[6])
    nt.links.new(tb.outputs['Color'], mix.inputs[7])
    nt.links.new(mix.outputs[2], bsdf.inputs['Emission Color'])
    bsdf.inputs['Base Color'].default_value = (0, 0, 0, 1)
    bsdf.inputs['Emission Strength'].default_value = emit
    bsdf.inputs['Roughness'].default_value = 0.15
    for f, v in keys:
        mix.inputs['Factor'].default_value = v
        mix.inputs['Factor'].keyframe_insert('default_value', frame=f)
    for fc in nt.animation_data.action.fcurves:
        for k in fc.keyframe_points:
            k.interpolation = 'CONSTANT'
    return m


def phone(name, screen_mat):
    root = C.link(bpy.data.objects.new(f'{name}_root', None))
    C.box(f'{name}_body', (0.074, 0.008, 0.154), (0, 0, 0), C.mat('phone_black', (0.02, 0.02, 0.025), 0.25),
          bevel=0.006).parent = root
    C.plane(f'{name}_screen', 0.067, 0.146, (0, -0.0042, 0), screen_mat, rot=(90, 0, 0)).parent = root
    C.cyl(f'{name}_lens', 0.006, 0.003, (0.022, 0.0045, 0.06), C.mat('lens_glass', (0.01, 0.01, 0.02), 0.05),
          rot=(90, 0, 0)).parent = root
    return root


def build():
    C.world_color((0.9, 0.94, 1.0), 0.12)
    wood = C.mat('wood_floor', (0.42, 0.28, 0.17), 0.45)
    wall = C.mat('living_wall', (0.80, 0.78, 0.72), 0.85)
    C.room('living', 6.5, 6.5, 2.8, wall, wood, C.mat('living_ceil', (0.92, 0.92, 0.9), 0.9))
    for i in range(26):
        C.box(f'board{i}', (0.004, 6.5, 0.002), (-3.25 + i * 0.25, 0, 0.0), C.mat('board_gap', (0.2, 0.13, 0.08), 0.6))
    C.box('rug', (2.6, 1.9, 0.012), (0.35, -0.55, 0.006), C.mat('rug', (0.62, 0.6, 0.55), 0.95), bevel=0.004)
    C.plane('living_window', 2.4, 1.6, (3.24, 0.2, 1.45), C.mat('l_win', emit=(1, 0.98, 0.95), emit_strength=2.4), rot=(90, 0, -90))
    C.area('living_sun', (3.1, 0.2, 1.5), (0, 0, 0.8), 2.2, 320.0, (1, 0.96, 0.9), size_y=1.6)
    C.area('living_fill', (0, -2.6, 2.7), (0, 0, 0.8), 3.0, 110.0, (0.85, 0.92, 1.0), size_y=2.0)
    for aid, loc, rz, sc in (('sofa_03', (-1.3, 2.4, 0), 180, 1.0), ('modern_coffee_table_01', (-1.2, 1.2, 0), 0, 1.0),
                             ('potted_plant_01', (2.7, 2.7, 0), 0, 1.4), ('potted_plant_02', (-2.8, -2.6, 0), 0, 1.0),
                             ('television_02', (-3.0, 0.4, 0.55), 90, 1.0), ('decorative_book_set_01', (-1.2, 1.2, 0.42), 20, 1.0),
                             ('carved_wooden_elephant', (-0.9, 1.25, 0.42), -30, 1.0), ('throw_pillows_01', (-1.3, 2.4, 0.0), 180, 1.0)):
        try:
            C.ph(aid, loc, rot_z=rz, scale=sc)
        except Exception as e:
            print('ph', aid, e)
    C.box('tv_stand', (0.45, 1.6, 0.55), (-3.0, 0.4, 0.275), C.mat('tv_stand', (0.12, 0.1, 0.09), 0.5), bevel=0.01)
    C.plane('family_photo', 0.5, 0.4, (0.4, 3.24, 1.6), C.mat('frame_art', image=f'{C.TEX}/hotel_art.png', rough=0.5),
            rot=(90, 0, 0))

    z = C.zach_actor('godspeed')
    z.place(ZXY, 180)
    sh = {s['id']: s for s in C.shots_for('living')}
    # the robot vacuum
    vac = C.link(bpy.data.objects.new('vac_root', None))
    C.cyl('vac_body', 0.17, 0.085, (0, 0, 0.05), C.mat('vac_white', (0.94, 0.94, 0.94), 0.22, coat=0.8), verts=48).parent = vac
    C.cyl('vac_bumper', 0.172, 0.03, (0, 0, 0.025), C.mat('vac_grey', (0.25, 0.25, 0.27), 0.5), verts=48).parent = vac
    C.cyl('vac_lidar', 0.045, 0.03, (0.0, 0.06, 0.105), C.mat('vac_dark', (0.03, 0.03, 0.04), 0.3)).parent = vac
    C.box('vac_led', (0.05, 0.01, 0.006), (0, -0.12, 0.093), C.mat('vac_led', emit=(0.2, 0.7, 1.0), emit_strength=15)).parent = vac
    C.cyl('vac_brush', 0.035, 0.012, (0.12, -0.11, 0.008), C.mat('vac_grey', (0.25, 0.25, 0.27), 0.5)).parent = vac
    fA, fB = sh['l1']['f0'], sh['l3']['f1']
    omega = 2 * math.pi / (5.2 * C.FPS)
    th0 = -math.pi * 0.62
    def vac_at(f):
        th = th0 + omega * (f - fA)
        p = VC + Vector((math.cos(th), math.sin(th))) * VR
        tangent = Vector((-math.sin(th), math.cos(th)))
        return p, tangent
    for f in range(fA - 2, fB + 3, 2):
        p, t = vac_at(f)
        vac.location = (p.x, p.y, 0.012)
        vac.rotation_euler = (0, 0, math.atan2(-t.x, t.y) + math.pi)     # its front (-Y) leads along the path
        vac.keyframe_insert('location', frame=f)
        vac.keyframe_insert('rotation_euler', frame=f)
    C.hold_interp(vac, 'LINEAR')
    vac['cine_ignore'] = True

    # perfectly still: no head drift while it cleans; a small proud smile after
    C.zach_pose(z, 1, head=(0, 2, 0), smile=0.5)
    C.zach_pose(z, sh['l3']['f0'] + 4, head=(0, 2, 0), smile=0.5)
    C.zach_pose(z, sh['l3']['f0'] + 30, head=(-3, 0, -2), smile=0.95)
    C.idle_keys(z, sh['l4']['f0'], sh['l5']['f1'], lambda f, h: C.zach_pose(z, f, head=h, smile=0.9), every=22, amp=2, seed=9)

    # his wife, filming from across the rug (back to camera in every shot)
    wife = C.person('Female_Adult_05', 'wife')
    wxy = Vector((1.45, -1.38))
    to_z = Vector(ZXY) - wxy
    wh = math.degrees(math.atan2(to_z.x, to_z.y)) % 360
    wife.place(tuple(wxy), wh)
    C.stand(wife, 'phone', head=(0, 8, 0))
    C.key_pose(wife, 1)
    scr = image_switch('wife_phone_scr', f'{C.TEX}/viral_3.png', f'{C.TEX}/phone_edit.png',
                       [(1, 0.0), (sh['l5']['f0'], 1.0)])
    ph = phone('wphone', scr)
    lp, _ = C.hand_point(wife, 'L')
    rp, _ = C.hand_point(wife, 'R')
    hmid = (lp + rp) / 2 + Vector((0, 0, 0.05))
    ph.location = hmid
    ph.rotation_euler = (math.radians(-8), 0, math.radians(-wh))
    C.attach(ph, wife, 'Bip01 R Hand')
    bpy.context.view_layer.update()
    sc_obj = bpy.data.objects['wphone_screen']
    sc_c = sc_obj.matrix_world.translation.copy()
    sc_n = (sc_obj.matrix_world.to_3x3() @ Vector((0, 0, 1))).normalized()
    # put the vacuum's pass right across the low lens at mid l1
    pm, tm = vac_at((sh['l1']['f0'] + sh['l1']['f1']) // 2)
    side = Vector((tm.y, -tm.x))
    if (Vector(ZXY) - pm).dot(side) > 0:
        side = -side
    cam_l1 = pm + side * 0.55
    zl = Vector((*ZXY, 0.95))
    hr = math.radians(wh)
    fdir = Vector((math.sin(hr), math.cos(hr), 0))
    rdir = Vector((math.cos(hr), -math.sin(hr), 0))
    w_back = Vector((*wxy, 1.62)) - fdir * 0.75 + rdir * 0.32
    actors = {'zach': z, 'wife': wife}
    specs = {
        'l1': dict(subject='zach', look_at=tuple(zl), cam_at=(cam_l1.x, cam_l1.y, 0.2), cam_at1=(cam_l1.x, cam_l1.y, 0.24),
                   lens=20, frame=(0, 0.12), fstop=4.0, focus=1.4, light_at=tuple(zl)),
        'l2': dict(subject='zach', size='WS', angle=14, bearing=-30, move='arc', amount=14, lens=26, frame=(0, 0.2), fstop=5.6,
                   scale=1.1, **{'with': ('wife',)}),
        'l3': dict(subject='zach', size='CU', bearing=-24, angle=1, lens=65, frame='left', move='push', amount=0.06, fstop=2.2),
        'l4': dict(subject='zach', look_at=tuple(Vector((*ZXY, 1.05))), cam_at=tuple(w_back), cam_at1=tuple(w_back + fdir * 0.12),
                   lens=32, frame=(0.12, 0.05), fstop=2.8, focus=(Vector((*ZXY, 1.05)) - w_back).length,
                   light_at=ZXY + (0,), ignore=('wphone_body', 'wphone_screen')),
        'l5': dict(subject='zach', look_at=tuple(sc_c), cam_at=tuple(sc_c - fdir * 0.24 + Vector((0, 0, 0.04))),
                   cam_at1=tuple(sc_c - fdir * 0.2 + Vector((0, 0, 0.03))), lens=40, frame=(0, 0), fstop=4.0, focus=0.22,
                   light_at=tuple(sc_c), light_h=0.4, ignore=('wphone_body', 'wphone_screen')),
    }
    C.build_cameras('living', actors, specs, shake=0.4)
    C.shot_lights('living', actors, specs, mood='day', power=0.1, key_side=1)
