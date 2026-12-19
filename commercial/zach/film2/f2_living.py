"""Living room, four chapters on one set:
  intro (i1-i4)    hero shots; the vacuum passes the lens
  eye tracker (e*) a gaze keyboard on a stand; red "stare" beams; day turns to night while he types one letter
  home (d*)        laptop, phone, TV, console, all by thought; the untouched controller; the old tracker in a box
  vacuum (v*)      the hero entrance, it turns left, then goes forward. History. His wife films it (from behind)."""
import json
import math

import bpy
from mathutils import Vector

import common as C
import zach as ZM
from set_hotel import laptop
from set_living import image_switch, phone

ZXY = (0.55, 0.45)           # chapters i, e, v: facing -Y
DXY = (0.3, 0.4)             # chapter d: facing the TV (-X)
VC, VR = Vector((0.45, -0.75)), 0.85
MW, MH = 0.42, 0.2625        # gaze monitor screen (1280x800)


def S(sh, a, b=None):
    return (sh[a]['f0'], sh[b or a]['f1'])


def build():
    C.world_color((0.9, 0.94, 1.0), 0.12)
    wood = C.mat('wood_floor', (0.42, 0.28, 0.17), 0.45)
    wall = C.mat('living_wall', (0.80, 0.78, 0.72), 0.85)
    C.room('living', 6.5, 6.5, 2.8, wall, wood, C.mat('living_ceil', (0.92, 0.92, 0.9), 0.9))
    for i in range(26):
        C.box(f'board{i}', (0.004, 6.5, 0.002), (-3.25 + i * 0.25, 0, 0.0), C.mat('board_gap', (0.2, 0.13, 0.08), 0.6))
    C.box('rug', (2.6, 1.9, 0.012), (0.35, -0.55, 0.006), C.mat('rug', (0.62, 0.6, 0.55), 0.95), bevel=0.004)
    win_m = C.mat('l_win', emit=(1, 0.98, 0.95), emit_strength=2.4)
    C.plane('living_window', 2.4, 1.6, (3.24, 0.2, 1.45), win_m, rot=(90, 0, -90))
    sun = C.area('living_sun', (3.1, 0.2, 1.5), (0, 0, 0.8), 2.2, 320.0, (1, 0.96, 0.9), size_y=1.6)
    fill = C.area('living_fill', (0, -2.6, 2.7), (0, 0, 0.8), 3.0, 110.0, (0.85, 0.92, 1.0), size_y=2.0)
    for aid, loc, rz, scl in (('sofa_03', (-1.3, 2.4, 0), 180, 1.0), ('modern_coffee_table_01', (-1.2, 1.2, 0), 0, 1.0),
                              ('potted_plant_01', (2.7, 2.7, 0), 0, 1.4), ('potted_plant_02', (-2.8, -2.6, 0), 0, 1.0),
                              ('decorative_book_set_01', (-1.2, 1.2, 0.42), 20, 1.0),
                              ('carved_wooden_elephant', (-0.9, 1.25, 0.42), -30, 1.0),
                              ('throw_pillows_01', (-1.3, 2.4, 0.0), 180, 1.0)):
        try:
            C.ph(aid, loc, rot_z=rz, scale=scl)
        except Exception as e:
            print('ph', aid, e)
    C.box('tv_stand', (0.45, 1.6, 0.55), (-3.0, 0.4, 0.275), C.mat('tv_stand', (0.12, 0.1, 0.09), 0.5), bevel=0.01)
    C.plane('family_photo', 0.5, 0.4, (0.4, 3.24, 1.6), C.mat('frame_art', image=f'{C.TEX}/hotel_art.png', rough=0.5),
            rot=(90, 0, 0))
    sh = {s['id']: s for s in C.shots_for('living')}
    fE0, fE1 = S(sh, 'e1', 'e4')
    fD0, fD1 = S(sh, 'd1', 'd9')
    fV0, fV1 = S(sh, 'v1', 'v7')

    # ---------------------------------------------------------------- TV + console (chapter d)
    black = C.mat('tv_black', (0.02, 0.02, 0.022), 0.25)
    C.box('tv_body', (0.06, 1.45, 0.84), (-3.12, 0.4, 1.12), black, bevel=0.01)
    tv_m = image_switch('tv_scr_m', f'{C.TEX}/tv_play.png', f'{C.TEX}/tv_win.png',
                        [(1, 0.0), (sh['d6']['f0'] + 14, 1.0)], emit=1.6)
    em = tv_m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength']
    for f, v in ((1, 0.0), (sh['d3']['f0'] - 1, 0.0), (sh['d3']['f0'], 1.6)):
        em.default_value = v
        em.keyframe_insert('default_value', frame=f)
    C.hold_interp(tv_m.node_tree, 'CONSTANT')
    tv_scr = C.plane('tv_scr', 1.38, 0.776, (-3.088, 0.4, 1.12), tv_m, rot=(90, 0, 90))
    C.box('console', (0.3, 0.15, 0.3), (-2.95, -0.1, 0.7), C.mat('console', (0.03, 0.03, 0.035), 0.35), bevel=0.01)
    C.box('console_led', (0.005, 0.04, 0.012), (-2.799, -0.1, 0.78), C.mat('console_led', emit=(0.2, 1.0, 0.3), emit_strength=12))
    tv_glow = C.point('tv_glow', (-2.7, 0.4, 1.12), 0.0, (0.5, 0.7, 1.0), 0.4)
    for f, e in ((1, 0), (sh['d3']['f0'] - 1, 0), (sh['d3']['f0'], 18)):
        tv_glow.data.energy = e
        tv_glow.data.keyframe_insert('energy', frame=f)
    for k, f in enumerate(range(sh['d5']['f0'], sh['d7']['f1'], 4)):       # game light flicker on his face
        tv_glow.data.energy = 18 + 10 * ((k * 7) % 3)
        tv_glow.data.keyframe_insert('energy', frame=f)
    # over-chair table with the laptop, side table with the untouched controller, the old tracker in a box
    dmat = C.mat('side_wood', (0.5, 0.36, 0.22), 0.45)
    d_props = []
    d_props.append(C.box('over_table', (0.42, 0.62, 0.025), (-0.3, DXY[1], 0.72), dmat, bevel=0.004))
    d_props.append(C.cyl('over_post', 0.02, 0.7, (-0.45, DXY[1] - 0.25, 0.36), C.mat('steel', (0.7, 0.7, 0.72), 0.3, metal=1.0)))
    lroot, lscr = laptop((-0.3, DXY[1], 0.7325), rot_z=90, tex='laptop_cursor.png', name='dlap')
    d_props.append(lroot)
    st = Vector((0.3, DXY[1] + 0.62))
    d_props.append(C.cyl('side_table', 0.19, 0.03, (st.x, st.y, 0.6), dmat, verts=40))
    d_props.append(C.cyl('side_leg', 0.025, 0.6, (st.x, st.y, 0.3), dmat))
    pad = C.link(bpy.data.objects.new('pad_root', None))
    pm = C.mat('pad_black', (0.03, 0.03, 0.035), 0.4)
    C.box('pad_body', (0.15, 0.08, 0.03), (0, 0, 0.0), pm, bevel=0.012).parent = pad
    for sx in (-1, 1):
        C.cyl(f'pad_grip{sx}', 0.025, 0.07, (0.058 * sx, 0.035, -0.003), pm, rot=(90, 0, 0)).parent = pad
        C.cyl(f'pad_stick{sx}', 0.011, 0.02, (0.03 * sx, -0.012 * sx, 0.022), C.mat('pad_grey', (0.2, 0.2, 0.22), 0.5)).parent = pad
    C.sphere('pad_logo', 0.009, (0, -0.022, 0.012), C.mat('pad_led', emit=(1, 1, 1), emit_strength=3)).parent = pad
    pad.location = (st.x, st.y, 0.632)
    pad.rotation_euler = (0, 0, math.radians(200))
    d_props.append(pad)
    cbox = C.link(bpy.data.objects.new('cbox_root', None))
    card = C.mat('cardboard', (0.6, 0.45, 0.3), 0.9)
    for nm, sz, lc in (('cb_bottom', (0.6, 0.45, 0.01), (0, 0, 0.005)), ('cb_back', (0.6, 0.01, 0.4), (0, 0.22, 0.2)),
                       ('cb_l', (0.01, 0.45, 0.4), (-0.3, 0, 0.2)), ('cb_r', (0.01, 0.45, 0.4), (0.3, 0, 0.2)),
                       ('cb_front', (0.6, 0.01, 0.4), (0, -0.22, 0.2))):
        C.box(nm, sz, lc, card).parent = cbox
    C.plane('cb_label', 0.42, 0.28, (0, -0.227, 0.2), C.mat('box_label', image=f'{C.TEX}/box_label.png', rough=0.8),
            rot=(90, 0, 0)).parent = cbox
    old = C.box('cb_monitor', (0.46, 0.03, 0.3), (0.02, 0.02, 0.38), C.mat('old_mon', (0.06, 0.06, 0.07), 0.4), rot=(-18, 0, 8))
    old.parent = cbox
    cbox.location = (1.75, -2.75, 0)
    cbox.rotation_euler = (0, 0, math.radians(180 + 12))     # label faces into the room (+Y)
    d_props.append(cbox)
    for o in d_props:
        C.key_vis(o, [(fD0, fD1)])

    # ---------------------------------------------------------------- Zach (moves between chapters, held)
    z = C.zach_actor('godspeed')
    z.key_place(1, ZXY, 180)
    z.key_place(fD0, DXY, 270)
    z.key_place(fV0, ZXY, 180)
    C.hold_interp(z.root, 'CONSTANT')
    # phone screen on his chair's mount (chapter d)
    dev = bpy.data.objects['permobil_device']
    ph_scr = C.plane('dev_scr', 0.077, 0.152, (0, 0, 0), C.image_mat('dev_scr_m', f'{C.TEX}/phone_home.png', emit=1.4))
    ph_scr.parent = dev
    ph_scr.location = (0, 0.0056, 0)
    ph_scr.rotation_euler = (math.radians(-90), math.radians(180), 0)   # faces him (+Y of the device), upright

    def pose(f, h, smile=0.6, jaw=0.0):
        C.zach_pose(z, f, head=h, smile=smile, jaw=jaw)
    C.idle_keys(z, 1, sh['i4']['f1'], lambda f, h: pose(f, h, 0.55), every=30, amp=1.4, seed=21)
    C.idle_keys(z, fE0, fE1, lambda f, h: pose(f, (h[0] * 0.3, 10 + h[1] * 0.3, h[2] * 0.3), 0.2), every=28, amp=1.0, seed=5)
    C.idle_keys(z, fD0, sh['d8']['f1'], lambda f, h: pose(f, (h[0], h[1] + 2, h[2]), 0.75), every=26, amp=1.6, seed=17)
    pose(sh['d9']['f0'], (-4, -3, -6), 0.95)
    pose(sh['d9']['f0'] + 12, (-6, -5, -9), 1.2)
    pose(sh['d9']['f1'], (-6, -5, -9), 1.2)
    pose(fV0, (0, 3, 0), 0.4)
    pose(sh['v4']['f1'], (0, 3, 0), 0.4)                    # perfectly still while it cleans
    pose(sh['v5']['f0'] + 10, (-3, 0, -2), 1.0)
    C.idle_keys(z, sh['v6']['f0'], fV1, lambda f, h: pose(f, h, 0.95), every=22, amp=1.6, seed=9)
    # eyes: a faint glow on "All with his brain" and on "with his thoughts"
    gd, gv = sh['d5']['f0'] + 4, sh['v2']['f0'] + 20
    C.glow_eyes(z, [(1, 0), (gd, 0), (gd + 5, 0.8), (sh['d5']['f1'], 0.8), (sh['d5']['f1'] + 1, 0),
                    (gv, 0), (gv + 5, 0.8), (sh['v2']['f1'], 0.8), (sh['v2']['f1'] + 1, 0)])

    # ---------------------------------------------------------------- gaze monitor on a floor stand (chapter e)
    pose(fE0, (0, 10, 0), 0.2)
    bpy.context.scene.frame_set(fE0)
    bpy.context.view_layer.update()
    eyeL, eyeR = ZM._world_head(z.rig, 'Bip01 LEye'), ZM._world_head(z.rig, 'Bip01 REye')
    eye = (eyeL + eyeR) / 2
    mon_c = Vector((eye.x + 0.08, eye.y - 0.6, eye.z - 0.16))
    mon = C.link(bpy.data.objects.new('mon_root', None))
    C.box('mon_body', (0.46, 0.03, 0.3), (0, -0.018, 0), C.mat('mon_black', (0.03, 0.03, 0.035), 0.3), bevel=0.006).parent = mon
    mscr = C.plane('mon_scr', MW, MH, (0, 0.0, 0), C.image_mat('mon_scr_m', f'{C.TEX}/eyetrack.png', emit=1.5),
                   rot=(90, 0, 180))
    mscr.parent = mon
    C.cyl('mon_pole', 0.018, mon_c.z, (0, -0.04, -mon_c.z / 2), C.mat('steel', (0.7, 0.7, 0.72), 0.3, metal=1.0)).parent = mon
    C.cyl('mon_base', 0.22, 0.03, (0, -0.04, -mon_c.z + 0.015), C.mat('mon_black', (0.03, 0.03, 0.035), 0.3)).parent = mon
    mon.location = mon_c
    tilt = math.atan2(eye.z - mon_c.z, 0.6)
    mon.rotation_euler = (-tilt, 0, 0)
    keys = json.load(open(f'{C.TEX}/eyetrack_keys.json'))
    hl = C.plane('gaze_hl', 0.034, 0.042, (0, 0, 0), C.mat('gaze_hl', emit=(1.0, 0.85, 0.1), emit_strength=3.0))
    hl.parent = mscr
    def key_local(ch):
        px, py = keys[ch]
        return Vector(((px / 1280 - 0.5) * MW, (0.5 - py / 800) * MH, 0.0015))
    for f, ch in ((fE0, 'H'), (sh['e3']['f0'] + 10, 'H'), (sh['e3']['f1'] - 4, 'E'), (sh['e4']['f1'] - 10, 'E'),
                  (sh['e4']['f1'], 'L')):
        hl.location = key_local(ch)
        hl.keyframe_insert('location', frame=f)
    C.key_vis(mon, [(fE0, fE1)])
    bpy.context.view_layer.update()
    # the stare: two thin red beams from his eyes to the key (e2, e3)
    tgt = mscr.matrix_world @ key_local('H')
    beam_m = C.mat('stare_beam', emit=(1.0, 0.08, 0.05), emit_strength=22)
    for nm, p in (('beamL', eyeL), ('beamR', eyeR)):
        v = tgt - p
        b = C.cyl(nm, 0.0016, v.length - 0.03, p + v / 2, beam_m, verts=8)
        b.rotation_mode = 'QUATERNION'
        b.rotation_quaternion = v.to_track_quat('Z', 'Y')
        C.key_vis(b, [(sh['e2']['f0'] + 8, sh['e3']['f1'])])
    # time-lapse in e4: the day goes, the room goes blue, a lamp comes on
    e40, e41 = sh['e4']['f0'], sh['e4']['f1']
    wem = win_m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength']
    wcol = win_m.node_tree.nodes['Principled BSDF'].inputs['Emission Color']
    for f, s_e, w_e, wc, f_e in ((e40, 320, 2.4, (1, 0.98, 0.95), 110), (e40 + 40, 200, 1.6, (1, 0.6, 0.3), 70),
                                 (e41 - 20, 6, 0.12, (0.2, 0.3, 0.8), 12), (e41, 6, 0.12, (0.2, 0.3, 0.8), 12),
                                 (e41 + 1, 320, 2.4, (1, 0.98, 0.95), 110)):
        sun.data.energy = s_e
        sun.data.keyframe_insert('energy', frame=f)
        fill.data.energy = f_e
        fill.data.keyframe_insert('energy', frame=f)
        wem.default_value = w_e
        wem.keyframe_insert('default_value', frame=f)
        wcol.default_value = (*wc, 1)
        wcol.keyframe_insert('default_value', frame=f)
    lamp = C.point('night_lamp', (-1.9, 1.6, 1.5), 0.0, (1, 0.7, 0.4), 0.15)
    for f, e in ((e41 - 34, 0), (e41 - 30, 60), (e41, 60), (e41 + 1, 0)):
        lamp.data.energy = e
        lamp.data.keyframe_insert('energy', frame=f)

    # ---------------------------------------------------------------- the vacuum
    vac = C.link(bpy.data.objects.new('vac_root', None))
    C.cyl('vac_body', 0.17, 0.085, (0, 0, 0.05), C.mat('vac_white', (0.94, 0.94, 0.94), 0.22, coat=0.8), verts=48).parent = vac
    C.cyl('vac_bumper', 0.172, 0.03, (0, 0, 0.025), C.mat('vac_grey', (0.25, 0.25, 0.27), 0.5), verts=48).parent = vac
    C.cyl('vac_lidar', 0.045, 0.03, (0.0, 0.06, 0.105), C.mat('vac_dark', (0.03, 0.03, 0.04), 0.3)).parent = vac
    C.box('vac_led', (0.05, 0.01, 0.006), (0, -0.12, 0.093), C.mat('vac_led', emit=(0.2, 0.7, 1.0), emit_strength=15)).parent = vac
    C.cyl('vac_brush', 0.035, 0.012, (0.12, -0.11, 0.008), C.mat('vac_grey', (0.25, 0.25, 0.27), 0.5)).parent = vac
    vac['cine_ignore'] = True

    def vkey(f, p, d):
        vac.location = (p[0], p[1], 0.012)
        vac.rotation_euler = (0, 0, math.atan2(-d[0], d[1]) + math.pi)
        vac.keyframe_insert('location', frame=f)
        vac.keyframe_insert('rotation_euler', frame=f)
    # intro: circling the rug, past the low lens in i4
    fA = sh['i3']['f0']
    omega = 2 * math.pi / (5.2 * C.FPS)
    th0 = -math.pi * 0.62
    def circ(f):
        th = th0 + omega * (f - fA)
        return VC + Vector((math.cos(th), math.sin(th))) * VR, Vector((-math.sin(th), math.cos(th)))
    dock = ((2.55, 2.5), (0, -1))
    vkey(1, *circ(fA))
    for f in range(fA, sh['i4']['f1'] + 1, 2):
        vkey(f, *circ(f))
    vkey(sh['i4']['f1'] + 1, *dock)
    # chapter v: rolls in (+X), turns left (to +Y), goes forward toward his footplates
    p0, p1 = Vector((-0.95, -1.55)), Vector((0.55, -1.55))
    v3, v4 = sh['v3']['f0'], sh['v4']['f0']
    vkey(fV0 - 1, *dock)
    vkey(fV0, tuple(p0), (1, 0))
    vkey(v3 + 4, tuple(p1), (1, 0))
    for k in range(1, 7):                                   # the turn, in place
        a = k / 6 * math.pi / 2
        vkey(v3 + 4 + k * 3, tuple(p1), (math.cos(a), math.sin(a)))
    vkey(v4 + 2, tuple(p1), (0, 1))
    pf = Vector((0.55, -0.62))
    vkey(sh['v5']['f0'] + 6, tuple(pf), (0, 1))
    vkey(fV1, tuple(pf), (0, 1))
    C.hold_interp(vac, 'LINEAR')
    fc = vac.animation_data.action.fcurves
    for c in fc:                                           # holds between chapters
        for k in c.keyframe_points:
            if k.co.x in (sh['i4']['f1'] + 1, fV0 - 1) or k.co.x < fA:
                k.interpolation = 'CONSTANT'
    rim = C.area('vac_rim', (-2.6, -1.5, 0.3), (0, -1.55, 0.1), 0.8, 0.0, (0.8, 0.9, 1.0))
    for f, e in ((fV0 - 1, 0), (fV0, 260), (sh['v2']['f1'], 260), (sh['v2']['f1'] + 1, 0)):
        rim.data.energy = e
        rim.data.keyframe_insert('energy', frame=f)

    # ---------------------------------------------------------------- his wife (chapter v, back to camera)
    wife = C.person('Female_Adult_05', 'wife')
    wxy = Vector((1.45, -1.38))
    to_z = Vector(ZXY) - wxy
    wh = math.degrees(math.atan2(to_z.x, to_z.y)) % 360
    wife.place(tuple(wxy), wh)
    C.stand(wife, 'phone', head=(0, 8, 0))
    C.key_pose(wife, 1)
    scr = C.image_mat('wife_phone_scr', f'{C.TEX}/viral_3.png', emit=1.4)
    wph = phone('wphone', scr)
    lp, _ = C.hand_point(wife, 'L')
    rp, _ = C.hand_point(wife, 'R')
    wph.location = (lp + rp) / 2 + Vector((0, 0, 0.05))
    wph.rotation_euler = (math.radians(-8), 0, math.radians(-wh))
    C.attach(wph, wife, 'Bip01 R Hand')
    C.key_vis(wife.root, [(sh['v6']['f0'], fV1)])
    bpy.context.view_layer.update()
    sc_obj = bpy.data.objects['wphone_screen']
    sc_c = sc_obj.matrix_world.translation.copy()
    hr = math.radians(wh)
    fdir = Vector((math.sin(hr), math.cos(hr), 0))
    rdir = Vector((math.cos(hr), -math.sin(hr), 0))
    w_back = Vector((*wxy, 1.62)) - fdir * 0.75 + rdir * 0.32

    # ---------------------------------------------------------------- cameras
    bpy.context.scene.frame_set(fD0)
    bpy.context.view_layer.update()
    tvc = tv_scr.matrix_world.translation.copy()
    lsc = lscr.matrix_world.translation.copy()
    lsn = (lscr.matrix_world.to_3x3() @ Vector((0, 0, 1))).normalized()
    dsc = ph_scr.matrix_world.translation.copy()
    dsn = (ph_scr.matrix_world.to_3x3() @ Vector((0, 0, 1))).normalized()
    mc = mscr.matrix_world.translation.copy()
    pm_ = circ((sh['i4']['f0'] + sh['i4']['f1']) // 2)
    side = Vector((pm_[1].y, -pm_[1].x))
    if (Vector(ZXY) - pm_[0]).dot(side) > 0:
        side = -side
    cam_i4 = pm_[0] + side * 0.55
    zl = Vector((*ZXY, 0.95))
    zd = Vector((*DXY, 0.95))
    padc = Vector((st.x, st.y, 0.64))
    boxc = Vector((1.75, -2.75, 0.3))
    nolook = ('mon_body', 'mon_scr', 'mon_pole', 'beamL', 'beamR', 'over_table', 'dlap_lid', 'dlap_screen', 'dlap_base')
    actors = {'zach': z, 'wife': wife}
    specs = {
        'i1': dict(subject='zach', size='MS', angle=-24, bearing=22, move='push', amount=0.2, lens=24, frame=(0, 0.1), fstop=4.0),
        'i2': dict(subject='zach', size='CU', bearing=-32, angle=-4, lens=70, frame='left', move='push', amount=0.05, fstop=2.0),
        'i3': dict(subject='zach', size='WS', angle=8, bearing=-12, move='crane', amount=10, lens=24, frame=(0, -0.1),
                   fstop=5.6, scale=1.15),
        'i4': dict(subject='zach', look_at=tuple(zl), cam_at=(cam_i4.x, cam_i4.y, 0.2), cam_at1=(cam_i4.x, cam_i4.y, 0.24),
                   lens=20, frame=(0, 0.12), fstop=4.0, focus=1.4, light_at=tuple(zl)),
        'e1': dict(subject='zach', size='MS', bearing=62, angle=4, lens=32, frame='right', move='push', amount=0.08,
                   fstop=4.0, ignore=nolook),
        'e2': dict(subject='zach', size=(0.07, 0.11), bearing=30, angle=-14, lens=100, frame=(0, 0.1), move='push', amount=0.08,
                   fstop=2.8, ignore=nolook),
        'e3': dict(subject='zach', look_at=tuple(mc), cam_at=tuple(eye + Vector((-0.18, 0.12, 0.08))),
                   cam_at1=tuple(eye + Vector((-0.16, 0.02, 0.06))), lens=32, frame=(0, 0), fstop=4.0,
                   focus=(mc - eye).length + 0.15, light_at=tuple(mc), light_h=0.4, ignore=nolook),
        'e4': dict(subject='zach', size='WS', angle=10, bearing=40, lens=24, frame=(0, -0.05), fstop=5.6, scale=1.2,
                   locked=True, light=0.03, ignore=nolook),
        'd1': dict(subject='zach', look_at=tuple(lsc), cam_at=tuple(lsc + lsn * 0.48 + Vector((0, 0.1, 0.2))),
                   cam_at1=tuple(lsc + lsn * 0.4 + Vector((0, 0.08, 0.16))), lens=35, frame=(0, 0), fstop=4.0, focus=0.5,
                   light_at=tuple(lsc), light_h=0.4, ignore=nolook),
        'd2': dict(subject='zach', look_at=tuple(dsc), cam_at=tuple(dsc + dsn * 0.3 + Vector((0, 0, 0.05))),
                   cam_at1=tuple(dsc + dsn * 0.24 + Vector((0, 0, 0.04))), lens=40, frame=(0, 0), fstop=4.0, focus=0.27,
                   light_at=tuple(dsc), light_h=0.3, ignore=nolook),
        'd3': dict(subject='zach', look_at=tuple(tvc), cam_at=(DXY[0] + 0.5, DXY[1] - 0.62, 1.52),
                   cam_at1=(DXY[0] + 0.3, DXY[1] - 0.6, 1.5), lens=32, frame=(0, 0), fstop=5.6, focus=3.6,
                   light_at=tuple(zd), ignore=nolook),
        'd4': dict(subject='zach', look_at=(-2.95, -0.05, 0.85), cam_at=(-2.2, -0.75, 0.72), cam_at1=(-2.3, -0.68, 0.74),
                   lens=26, frame=(0, 0), fstop=4.0, focus=1.0, light_at=(-2.9, 0, 0), light_h=0.8),
        'd5': dict(subject='zach', size='MS', angle=-24, bearing=28, move='push', amount=0.16, lens=26, frame=(0, 0.1),
                   fstop=3.5, ignore=nolook),
        'd6': dict(subject='zach', look_at=tuple(tvc), cam_at=(DXY[0] + 0.85, DXY[1] + 0.45, 1.42),
                   cam_at1=(DXY[0] + 0.7, DXY[1] + 0.38, 1.4), lens=28, frame=(0, 0), fstop=5.6, focus=3.8,
                   light_at=tuple(zd), ignore=nolook),
        'd7': dict(subject='zach', look_at=tuple(padc), cam_at=tuple(padc + Vector((0.02, 0.5, 0.2))),
                   cam_at1=tuple(padc + Vector((0.02, 0.4, 0.16))), lens=45, frame=(0, -0.1), fstop=2.4, focus=0.46,
                   light_at=tuple(padc), light_h=0.6),
        'd8': dict(subject='zach', look_at=tuple(boxc), cam_at=tuple(boxc + Vector((-0.25, 1.3, 0.55))),
                   cam_at1=tuple(boxc + Vector((-0.2, 1.0, 0.45))), lens=35, frame=(0, 0), fstop=4.0, focus=1.2,
                   light_at=tuple(boxc), light_h=0.6),
        'd9': dict(subject='zach', size='CU', bearing=-24, angle=-6, lens=65, frame='right', move='push', amount=0.06,
                   fstop=2.2, ignore=nolook),
        'v1': dict(subject='zach', look_at=(-0.6, -1.55, 0.08), cam_at=(0.95, -1.6, 0.06), cam_at1=(0.9, -1.6, 0.06),
                   lens=45, frame=(0, 0), fstop=2.8, focus=1.55, light_at=(-0.6, -1.55, 0), light_h=0.5),
        'v2': dict(subject='zach', size='CU', bearing=18, angle=-8, lens=60, frame='left', move='push', amount=0.08, fstop=2.0),
        'v3': dict(subject='zach', look_at=tuple(p1) + (0.05,), cam_at=(p1.x + 0.02, p1.y - 0.04, 1.3),
                   cam_at1=(p1.x + 0.02, p1.y - 0.03, 1.05), lens=35, frame=(0, 0), fstop=5.6, focus=1.1,
                   light_at=tuple(p1) + (0,), light_h=0.5),
        'v4': dict(subject='zach', look_at=(p1.x, p1.y, 0.1), cam_at=(ZXY[0] + 0.05, ZXY[1] - 0.72, 0.12),
                   cam_at1=(ZXY[0] + 0.05, ZXY[1] - 0.7, 0.13), lens=26, frame=(0, 0), fstop=2.8, focus=0.6,
                   light_at=(p1.x, p1.y, 0), light_h=0.5),
        'v5': dict(subject='zach', size='WS', angle=80, bearing=-20, move='crane', amount=3, lens=20, frame=(0, 0.15),
                   fstop=8.0, scale=0.75, ignore=('living_ceil',)),
        'v6': dict(subject='zach', look_at=tuple(Vector((*ZXY, 1.05))), cam_at=tuple(w_back), cam_at1=tuple(w_back + fdir * 0.12),
                   lens=32, frame=(0.12, 0.05), fstop=2.8, focus=(Vector((*ZXY, 1.05)) - w_back).length,
                   light_at=ZXY + (0,), ignore=('wphone_body', 'wphone_screen')),
        'v7': dict(subject='zach', look_at=tuple(sc_c), cam_at=tuple(sc_c - fdir * 0.24 + Vector((0, 0, 0.04))),
                   cam_at1=tuple(sc_c - fdir * 0.2 + Vector((0, 0, 0.03))), lens=40, frame=(0, 0), fstop=4.0, focus=0.22,
                   light_at=tuple(sc_c), light_h=0.4, ignore=('wphone_body', 'wphone_screen')),
    }
    C.build_cameras('living', actors, specs, shake=0.4)
    C.shot_lights('living', actors, specs, mood='day', power=0.1, key_side=1)
