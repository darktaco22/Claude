"""Shots, bars 32-92: chorus 2, the arena climb, the god candle, the white world, the bridge, the moon, the outro."""
import math
import random

import bpy
from mathutils import Vector

import kit as K
from kit import R, fbar
from reg import shot
from shots_a import (CHAINED, DEG, EARTH, LINE, MOON, basement_stairs, candle_circle, climb_light, crew, crt_scene, cu, diamond, flicker,  # noqa: F401
                     gem_mat, ice_mat, ins, march, shard, shout, small_room, stairway, title)


def solo(s, uid, clip='idle', chain=True, heading=180, pos=(0, 0, 0), scale=1.0, groove=0.8, dark=False, speed=1.0):
    a = K.Actor(uid, uid, pos, heading, scale)
    a.play(clip, s.f0, s.f1, speed=speed)
    bpy.context.scene.frame_set(s.f0)
    if chain and uid in CHAINED:
        d, r = CHAINED[uid]
        K.chain(a, drop=d, link_r=r, m=K.pave('pave_d', dark=True) if dark else K.pave())
    if groove:
        a.groove(s.f0, s.f1, groove, len(uid))
    return a


# ================================================================ chorus 2
@shot('h1', 32.1, 33.4, vig=0.12)
def h1(s):
    a, at = stairway(s, 8, moon_r=22, off=((-3.2, -11.5, 0.3), (-1.8, -9.6, -0.6)), lens=38)
    climb_light(at)
    return at['cam']


@shot('h2', 33.4, 34.1, ev=0.35)
def h2(s):
    shout(s, ['whale', 'slerf', 'troll', 'walter', 'goat', 'pepe', 'cate'])
    K.floor(K.wet())
    K.noir((0, 0.4, 1.2), (62, 38), (-155, 32), 2.6, 10, 8, cone=44)
    return cu('whale', 'MS', 0, 28, 4.0, 'center', -9, 'push', 0.12, nosolve=True)


@shot('h3', 34.1, 35.35, ev=0.35, mix='flat')
def h3(s):
    """Iced out: profiles in a row, a slow lateral move past five chains."""
    U = ['cate', 'baton', 'pepe', 'troll', 'thisisfine']
    A = K.cast([(u, u, (i * 0.95, 0.12 * (i % 2), 0), 180) for i, u in enumerate(U)])
    for i, a in enumerate(A):
        a.play('idle', s.f0, s.f1, at=i * 0.17)
    bpy.context.scene.frame_set(s.f0)
    for i, a in enumerate(A):
        d, r = CHAINED[a.uid]
        K.chain(a, drop=d, link_r=r)
        a.groove(s.f0, s.f1, 0.7, 0)
    K.spot('k', (-5, -2.6, 2.9), (1.9, 0, 1.1), 2400, 60)
    K.spot('r', (8, 4, 3), (1.9, 0, 1.1), 3800, 60)
    return ins((0.5, 0, 1.12), (0.2, -2.7, 1.12), (3.3, -2.7, 1.12), 50, 2.8, look1=(3.4, 0, 1.12), ease='linear')


@shot('h4', 35.35, 36.05, ev=0.25)
def h4(s):
    """From straight above: the ring of memes turns like a Busby Berkeley number."""
    U = ['pepe', 'giga', 'whale', 'goat', 'cate', 'baton', 'slerf', 'troll', 'toshi', 'walter']
    n = len(U)
    piv = K.empty('piv')
    S = [(u, u, (math.sin(2 * math.pi * i / n) * 2.1, math.cos(2 * math.pi * i / n) * 2.1, 0), 360 * i / n) for i, u in enumerate(U)]
    A = K.cast(S)
    for a in A:
        a.play('win', s.f0 - 10, s.f1, at=0.1)
        a.root.parent = piv
    K.keyv(piv, 'rotation_euler', [(s.f0, (0, 0, 0)), (s.f1, (0, 0, R(26)))], interp='LINEAR')
    K.floor(K.mat('disc', 0.22, 0.8))
    K.spot('s', (6.5, -3.5, 4.2), (0, 0, 0.5), 9000, 60, radius=0.02)
    e = K.emis('gc', 3.0)
    c = K.candlestick('gc', (0, 0, 0.0), (0.4, 0.4, 0.8), 0.4, e, e)
    return ins((0, 0.01, 0.5), (0, 0, 10.6), (0, 0, 9.8), 32, 8, shake_amt=0.05)


@shot('h5', 36.05, 37.3, ev=0.35)
def h5(s):
    """The whale again: the room has burst; the ceiling rests on his hat."""
    m = small_room(s, 4.0, 4.4, 2.1, 0.34)
    A = K.cast([('whale', 'whale', (0.1, 0.5, 0), 180, 1.30), ('ket', 'ket', (-1.5, -0.2, 0), 140, 0.72), ('popcat', 'popcat', (1.55, -0.1, 0), 225, 0.72)])
    for a in A:
        a.play('idle', s.f0, s.f1)
    bpy.context.scene.frame_set(s.f0)
    K.chain(A[0], drop=0.22, link_r=0.024)
    A[0].groove(s.f0, s.f1, 0.6)
    L = K.spot('win', (-2.6, -7.5, 2.6), (0.2, 0.6, 1.1), 9000, 40, radius=0.02)
    for q in bpy.data.objects:                       # light comes through the open front only
        pass
    K.blinds(L, (0.2, 0.6, 1.0), 12, 0.17, 3.2, 0.32, 0, 0.45)
    K.point('b', (1.2, -1.9, 1.7), 45, 0.03)
    return cu('whale', 'MS', 12, 35, 4.0, 'right', -9, 'push', 0.14, nosolve=True, height=2.1)


@shot('h6', 37.3, 38.1, ev=0.35, mix='red')
def h6(s):
    shout(s, ['cate', 'baton', 'thisisfine', 'giga', 'troll', 'toshi', 'pepe'])
    K.floor(K.wet())
    K.noir((0, 0.4, 1.2), (-75, 22), (130, 30), 2.8, 10, 8, cone=44)
    return cu('cate', 'MS', 8, 26, 4.0, 'center', -12, 'push', 0.14, nosolve=True, dutch=-6)


@shot('h7', 38.1, 39.75, ev=0.3)
def h7(s):
    """Hold it: the candle has grown to their height."""
    A = candle_circle(s, 1.35, 5.5, 8, 2.3, 1.45)
    for a in A:                                      # nobody stands between the lens and the flame
        if a.root.location.y < -1.0:
            a.root.location.x += 1.9 if a.root.location.x > 0.1 else -1.9
    return ins((0, 0, 1.0), (-1.2, -7.4, 0.5), (-0.7, -6.8, 0.6), 32, 5.6)


# ================================================================ verse 2: the climb
def bwall(y=2.2, g=0.09, name='vw'):
    return K.box('bw', (14, 0.2, 7), (0, y, 3.5), K.mat(name, g, 0.9, bump=0.35, bscale=4))


@shot('w1', 39.75, 40.75, ev=0.35, mix='green')
def w1(s):
    """Started in the basement, laptop hot."""
    a = solo(s, 'pepe', 'ready', heading=172, groove=0.4)
    K.box('desk', (1.7, 0.75, 0.06), (0, -0.72, 0.66), K.mat('wood', 0.22, 0.5), bevel=0.01)
    K.box('base', (0.46, 0.32, 0.02), (0, -0.66, 0.70), K.mat('alu', 0.3, 0.3, 1.0), bevel=0.006)
    scr = K.box('lid', (0.46, 0.02, 0.32), (0, -0.86, 0.86), K.mat('alu', 0.3, 0.3, 1.0), (-14, 0, 0), bevel=0.006)
    g = K.area('lap', (0, -0.78, 0.88), (0, 0, 1.15), 0.42, 30, 0.28)
    flicker(g, s.f0, s.f1, 30, 9, 0.65, 3)
    K.prop('basement', 'can_pyramid', (1.35, 0.7, 0), 10, height=1.5)
    K.prop('basement', 'pizza_stack', (-0.62, -0.7, 0.69), 20, height=0.42)
    K.prop('basement', 'box_stack', (-1.6, 1.0, 0), 10, height=1.9)
    bwall()
    L = K.spot('win', (4.5, -3.0, 4.6), (0, 1.2, 1.2), 1500, 34, radius=0.02)
    K.blinds(L, (0, 1.2, 1.2), 8, 0.18, 2.4, 0.4, 0, 0.55)
    smoke_e = K.emis('hot', 0.9)
    return ins((0, -0.2, 1.05), (-1.2, -4.2, 1.3), (-0.8, -3.5, 1.25), 40, 2.8)


@shot('w2', 40.75, 41.6, ev=-0.35)
def w2(s):
    """Mama yellin': only her shadow, spoon in the air, on the stairwell wall."""
    m = K.mat('bwall', 0.16, 0.9, bump=0.5, bscale=5)
    K.box('wall', (12, 0.2, 9), (0, 2.6, 3), K.mat('shw', 0.55, 0.9, bump=0.15, bscale=4))
    for i in range(9):
        K.box('st', (0.42, 1.6, 0.4 * (i + 1)), (1.0 + i * 0.42, 1.7, 0.2 * (i + 1)), K.mat('stairs', 0.10, 0.75), bevel=0.01)
    # a shadow puppet between the lamp and the wall: gown, bun, one hand on her hip, the ladle arm keeping time
    k, P = K.mat('blk', 0.01), []
    X, Y = -2.35, -5.6

    def rod(name, a, b, r):
        a, b = Vector(a), Vector(b)
        o = K.cyl(name, r, (b - a).length, (a + b) / 2, k)
        o.rotation_euler = (b - a).to_track_quat('Z', 'Y').to_euler()
        P.append(o)
        return o
    P.append(K.cyl('gown', 0.40, 0.85, (X, Y, 0.40), k, r2=0.15))
    for nm, r, dx, z, sc in (('chest', 0.19, 0, 0.90, (1.05, 0.8, 1.15)), ('head', 0.15, 0.02, 1.27, (0.95, 1, 1.1)), ('bun', 0.085, -0.13, 1.41, (1, 1, 1)),
                             ('nose', 0.032, 0.165, 1.25, (1.5, 1, 1)), ('bow', 0.07, -0.20, 0.76, (1.4, 1, 0.8))):
        o = K.ball(nm, r, (X + dx, Y, z), k)
        o.scale = sc
        P.append(o)
    rod('up', (X - 0.14, Y, 1.00), (X - 0.38, Y, 0.80), 0.045)
    rod('lo', (X - 0.38, Y, 0.80), (X - 0.13, Y, 0.66), 0.040)
    arm = K.empty('arm', (X + 0.14, Y, 1.00))
    n0 = len(P)
    rod('ua', (0, 0, 0), (0, 0, 0.30), 0.045)
    rod('fa', (0, 0, 0.30), (0.10, 0, 0.52), 0.038)
    rod('sp', (0.07, 0, 0.46), (0.22, 0, 0.88), 0.013)
    bl = K.ball('bl', 0.065, (0.235, 0, 0.92), k)
    bl.scale = (1.0, 1, 0.75)
    P.append(bl)
    for o in P[n0:]:
        o.parent = arm
    K.keyv(arm, 'rotation_euler', [(fbar(40.75 + i * 0.125), (0, R(58 if i % 2 else 30), 0)) for i in range(8)])
    for o in P:
        o.visible_camera = False
    K.spot('door', (-2.9, -11.5, 0.6), (-1.0, 2.6, 2.6), 24000, 40, 0.05, 0.02)
    b = solo(s, 'pepe', 'hit', False, 40, (2.1, 0.4, 0), 0.62, 0)
    return ins((0.1, 2.2, 2.0), (0.6, -5.0, 0.9), (0.5, -4.6, 1.0), 26, 5.6)


@shot('w3', 41.6, 42.07, ev=0.3)
def w3(s):
    """Backyard barbecue."""
    g = K.prop('backyard', 'grill', (0, 0.4, 0), -8, height=2.6)
    a = solo(s, 'walter', 'attack1', True, 165, (-1.15, -0.1, 0), 1.0, 0.5)
    K.prop('backyard', 'yard_tree', (3.0, 3.6, 0), 0, height=4.6)
    K.prop('backyard', 'flamingo', (2.0, -0.3, 0), -30, height=1.2)
    K.prop('backyard', 'tiki_torch', (-2.6, 1.6, 0), 0, height=2.2)
    for i in range(3):
        K.flame(f'g{i}', (-0.35 + 0.35 * i, 0.1, 1.05), 0.6, 0.95, s.f0, s.f1, i * 2.2, 7.0)
    p = K.point('fire', (0, -0.2, 1.4), 60, 0.1)
    flicker(p, s.f0, s.f1, 95, 2)
    K.floor(K.mat('lawn', 0.05, 0.95, bump=0.7, bscale=30))
    K.spot('moon', (6, 6, 8), (0, 0, 1), 9000, 45)
    return ins((-0.25, 0, 1.25), (0.5, -4.6, 0.8), (0.3, -4.2, 0.85), 32, 3.5)


@shot('w4', 42.07, 42.5, ev=0.3)
def w4(s):
    """Strip mall lot: one lamp, one car, the pawn sign."""
    K.prop('parking', 'pawn_sign', (3.0, 5.0, 0), -8, height=5.4)
    K.prop('parking', 'car_red', (-1.5, 1.4, 0), 35, height=1.5)
    K.prop('parking', 'lamp_post', (-3.4, 2.8, 0), 0, height=5.6)
    K.prop('parking', 'cart', (1.6, -0.6, 0), 40, height=1.05)
    tm = K.prop('parking', 'tube_man', (0.9, 3.4, 0), 0, height=3.6)
    K.keyv(tm, 'rotation_euler', [(s.f0 + i * 6, (R(4 * math.sin(i)), R(9 * (1 if i % 2 else -1)), 0)) for i in range(8)])
    K.floor(K.wet())
    K.spot('lamp', (-3.4, 2.4, 5.4), (-1.6, 0.8, 0), 3600, 95, 0.4, 0.06)
    K.spot('b', (6, 11, 6), (1, 2, 1), 12000, 50)
    K.spot('sg', (0, -3, 3.5), (3, 5, 4.0), 900, 34)
    return ins((0.2, 1.2, 1.5), (-0.6, -6.6, 0.55), (0.1, -6.2, 0.6), 26, 5.6)


@shot('w5', 42.5, 43.6, ev=0.3)
def w5(s):
    """Real beef: two lines in the headlights."""
    L = [('baton', (-1.5, 0, 0), 90), ('troll', (-2.4, 0.8, 0), 92), ('giga', (-2.6, -0.8, 0), 88), ('zcat', (1.5, 0, 0), 270), ('ket', (2.4, 0.8, 0), 268), ('farter', (2.5, -0.8, 0), 272)]
    A = K.cast([(u, u, p, h) for u, p, h in L])
    for i, a in enumerate(A):
        a.play('idle' if i not in (0, 3) else 'ready', s.f0, s.f1, at=i * 0.13)
    bpy.context.scene.frame_set(s.f0)
    for a in A[:4]:
        K.chain(a, drop=CHAINED[a.uid][0], link_r=CHAINED[a.uid][1])
    for i, a in enumerate(A):
        a.groove(s.f0, s.f1, 0.6, i)
        x = a.root.location.x
        a.key(s.f0, a.root.location.copy(), interp='LINEAR')
        a.key(s.f1, Vector((x * 0.80 if abs(x) < 2 else x * 0.92, a.root.location.y, 0)), interp='LINEAR')
    K.prop('parking', 'car_teal', (0.2, 7.2, 0), 0, height=1.5)
    K.floor(K.wet())
    for x in (-0.45, 0.85):
        K.ball('hl', 0.13, (x, 5.3, 0.72), K.emis('hl', 9))
        K.spot('hb', (x, 5.1, 0.72), (x * 1.3, -3, 0.8), 5200, 75, 0.4, 0.06)
    K.spot('t', (0, -4.5, 6.5), (0, 0, 0.8), 900, 50)
    return ins((0, 0.5, 1.1), (0, -6.6, 0.45), (0, -5.6, 0.5), 32, 4.0)


def night_plaza(s):
    K.prop('plaza', 'candle_billboard', (2.6, 6.0, 0), -6, height=6.4)
    K.prop('plaza', 'neon_hodl', (-3.2, 4.2, 0), 14, height=3.0)
    K.prop('plaza', 'ramen_cart', (-2.0, 1.6, 0), 24, height=2.4)
    K.prop('plaza', 'street_lamp', (1.5, 2.6, 0), 180, height=4.4)
    K.prop('plaza', 'vending', (3.4, 2.4, 0), -24, height=2.0)
    K.box('b1', (5, 3, 12), (-6.5, 8.5, 6), K.mat('blk2', 0.03, 0.8))
    K.box('b2', (5, 3, 14), (7.5, 9.5, 7), K.mat('blk2', 0.03, 0.8))
    K.floor(K.wet('wetst', 0.015, 0.50, 0.45))
    K.area('hodl', (-3.2, 3.6, 2.1), (-1.0, -2, 0.6), 2.0, 260, 0.8)
    K.area('bb', (2.6, 5.2, 4.4), (0.5, -2, 0.5), 3.0, 700, 2.0)
    K.spot('sl', (1.5, 2.0, 4.2), (1.3, 0.2, 0), 1500, 80, 0.4, 0.05)
    K.area('cart', (-2.0, 1.0, 1.9), (-1.2, -1, 0.7), 1.0, 60, 0.3)


@shot('w6', 43.6, 44.65, ev=0.3)
def w6(s):
    """Plaza after dark, neon on my watch."""
    night_plaza(s)
    a = solo(s, 'pepe', 'walk', groove=0.7)
    march(s, [a])
    K.spot('k', (-4, -5.5, 3), (0, -1, 1.1), 900, 28)
    K.spot('r', (3.5, 4.5, 3.4), (0, -1, 1.2), 3200, 28)
    return cu('pepe', 'MLS', 14, 32, 2.2, 'left', -8, 'static', 0, nosolve=True)


def yacht(loc):
    """A toy-white motor yacht with weight plates on its ends, as a barbell."""
    import bmesh
    root = K.empty('yacht', loc)
    root.scale = (0.60,) * 3
    w, dk = K.mat('hull', 0.82, 0.25, coat=0.6), K.mat('glassb', 0.02, 0.08)
    bm = bmesh.new()
    n, rows = 24, []
    for i in range(n + 1):
        u = i / n
        x = -2.2 + 4.4 * u
        half = 0.50 * min(1, (1 - u) * 2.4) ** 0.6 * (0.9 + 0.1 * u) if u > 0.02 else 0.42
        sheer = 0.34 + 0.24 * u ** 2
        keel = -0.30 + 0.34 * max(0, u - 0.6) ** 1.5 * 2.2
        rows.append([bm.verts.new((x, -half, sheer)), bm.verts.new((x, -half * 0.72, (sheer + keel) * 0.35)), bm.verts.new((x, 0, keel)),
                     bm.verts.new((x, half * 0.72, (sheer + keel) * 0.35)), bm.verts.new((x, half, sheer))])
    for a, b in zip(rows, rows[1:]):
        for j in range(4):
            bm.faces.new((a[j], b[j], b[j + 1], a[j + 1]))
        bm.faces.new((a[4], b[4], b[0], a[0]))
    bm.faces.new(rows[0])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    parts = [K.mesh_obj('hull', bm, w)]
    parts.append(K.box('c1', (2.0, 0.66, 0.34), (-0.35, 0, 0.56), w, bevel=0.06))
    parts.append(K.box('g1', (2.02, 0.67, 0.13), (-0.33, 0, 0.60), dk, bevel=0.02))
    parts.append(K.box('c2', (1.1, 0.54, 0.26), (-0.55, 0, 0.86), w, bevel=0.06))
    parts.append(K.box('g2', (1.12, 0.55, 0.10), (-0.53, 0, 0.89), dk, bevel=0.02))
    parts.append(K.cyl('m', 0.02, 0.6, (-0.8, 0, 1.25), w))
    for o in parts:
        o.parent = root
    K.index(root)
    return root


@shot('w7', 44.65, 45.6, ev=0.3, mix='flat')
def w7(s):
    """Muscle Beach, doin' curls with a yacht."""
    a = K.Actor('giga', 'giga', scale=1.15)
    a.play('idle', s.f0, s.f1)
    bpy.context.scene.frame_set(s.f0)
    K.chain(a, drop=0.22, link_r=0.017)
    y = yacht((0, -0.50, 1.05))
    kv = []
    for i in range(6):
        f = fbar(44.5 + i * 0.25)
        kv.append((f, 0.74 if i % 2 else 1.06))
    K.keyv(y, 'location', [(f, (-0.42, -0.60 + 0.06 * (z > 1.0), z)) for f, z in kv])
    K.keyv(y, 'rotation_euler', [(f, (R(-12 if z > 1.0 else 6), R(2), 0)) for f, z in kv])
    for side in ('Left', 'Right'):
        pb = a.arm.pose.bones[f'mixamorig:{side}Hand']
        t = K.empty('ik' + side)
        t.parent = y
        sx = 1 if side == 'Left' else -1
        t.location = (sx * 0.42 + 0.70, 0.16, -0.16)
        c = a.arm.pose.bones[f'mixamorig:{side}ForeArm'].constraints.new('IK')
        c.target, c.chain_count = t, 2
    K.prop('beach', 'palm', (3.6, 4.2, 0), 0, height=5.6)
    K.prop('beach', 'palm', (-4.2, 5.4, 0), 120, height=6.6)
    K.prop('beach', 'bench_press', (-2.6, 1.6, 0), 30, height=1.4)
    K.prop('beach', 'dumbbells', (2.2, 1.0, 0), -10, height=0.7)
    K.floor(K.mat('sand', 0.30, 0.95, bump=0.5, bscale=14))
    K.globe('sunm', (1.5, 90, 16), 11, MOON, emit=2.2)
    K.spot('k', (-6, -4.5, 5.5), (0, 0, 1.3), 4200, 40)
    K.spot('r', (6, 6, 4.5), (0, 0, 1.4), 7000, 40)
    return ins((0, 0, 1.25), (0.7, -5.6, 1.55), (0.4, -5.0, 1.6), 32, 4.0)


@shot('w8', 45.6, 46.55, ev=0.3)
def w8(s):
    """Tradin' floor, yeah, I bought the top."""
    K.prop('exchange', 'ex_bull', (0.2, 2.6, 0), 24, height=3.0)
    for i, x in enumerate((-3.6, 3.7)):
        K.prop('exchange', 'ex_board', (x, 3.0, 0), 18 if x < 0 else -18, height=3.2)
    K.prop('exchange', 'ex_desk', (2.4, 0.4, 0), -30, height=1.4)
    a = K.Actor('wojak', 'wojak', (-0.7, 0, 0), 175)
    a.play('lose', s.f0 - 20, s.f1, speed=1.3)
    me = K.box('sheet', (0.21, 0.30, 0.002), (0, 0, -9), K.mat('paper', 0.8, 0.8)).data
    K.fall(80, me, ((-4, 4), (-2.0, 4), (0, 5)), s.f0, s.f1, 1.4, 4, 3.0)
    tile = K.mat('marble', 0.10, 0.08, coat=0.5)
    K.floor(tile)
    K.spot('top', (-0.7, -0.6, 7.5), (-0.7, 0, 0), 4200, 26, 0.1, 0.03)
    K.spot('bull', (5, 5.5, 5), (0.2, 2.6, 2.0), 7500, 45)
    K.spot('bk', (-6, -3, 3), (0.2, 2.6, 1.8), 1600, 40)
    return ins((-0.2, 0.6, 1.15), (0.6, -5.6, 0.7), (0.2, -5.0, 0.8), 30, 4.0)


@shot('w9', 46.55, 47.5, ev=0.25, mb=True)
def w9(s):
    """Hit the casino and I broke every slot."""
    rd = random.Random(8)
    me = K.coin_mesh(0.07)
    for i, x in enumerate((-2.5, -1.25, 0, 1.25, 2.5)):
        sl = K.prop('casino', 'ca_slot', (x, 1.6 + 0.12 * abs(x), 0), -x * 5, height=2.3)
        for k in range(46):
            o = K.link(bpy.data.objects.new('cn', me))
            o['cine_ignore'] = 1
            o.location = (x + rd.uniform(-0.2, 0.2), 1.0 + 0.12 * abs(x), 0.85)
            fh = s.f0 + rd.randint(-14, 30) + 3 * abs(i - 2)
            K.ballistic(o, fh, (rd.uniform(-1.0, 1.0), rd.uniform(-4.2, -1.4), rd.uniform(0.8, 4.2)), [rd.uniform(-9, 9) for _ in range(3)], s.f1, ground=0.02)
    a = solo(s, 'pepe', 'win', heading=180, groove=0.6)
    K.floor(K.wet('casino_f', 0.012, 0.7, 0.4))
    K.area('back', (0, 4.6, 3.6), (0, 0, 0.8), 7, 1500, 0.7)
    K.spot('k', (-4.0, -5.0, 3.6), (0, 0.2, 1.1), 5200, 42)
    K.area('front', (1.5, -5.5, 2.8), (0, 0, 0.6), 3.0, 420, 1.0)
    for x in (-2.5, 0, 2.5):
        K.spot('sl', (x, -1.8, 4.6), (x, 1.6, 1.2), 420, 26)
    return ins((0, 0.4, 1.15), (0.3, -5.2, 0.5), (0.1, -4.7, 0.55), 28, 4.0)


@shot('w10', 47.5, 48.65, ev=0.25, mix='ortho')
def w10(s):
    """Cold storage: Pepe between walls of crystal, snow falling."""
    rd = random.Random(14)
    for i in range(34):
        y = rd.uniform(-2.0, 7)
        sx = rd.choice((-1, 1))
        x = sx * (1.5 + 0.12 * y + rd.uniform(0, 1.5))
        h = rd.uniform(1.4, 4.4)
        shard('sh', (x, y, h * 0.36), rd.uniform(0.14, 0.36), h, (rd.uniform(-10, 10), sx * rd.uniform(-4, 20), rd.uniform(0, 90)))
    a = solo(s, 'pepe', 'walk', groove=0.6)
    march(s, [a], 1.1)
    e = K.mat('snow', 0.9, 0.9)
    K.fall(260, K.ball('sn', 0.013, (0, 0, -9), e, 8).data, ((-3, 3), (-5.5, 5), (0, 4)), s.f0, s.f1, 0.8, 3, 1)
    K.floor(K.wet('icefloor', 0.05, 0.75, 0.4))
    K.area('back', (0, 10, 3.2), (0, 0, 1.0), 3.2, 2600, 3.0)
    K.spot('k', (-3.5, -7, 3.2), (0, -0.8, 1.1), 1300, 28)
    for x in (-1, 1):
        K.spot('sd', (x * 6, 3, 5), (x * 2.2, 1, 1.4), 2600, 50)
    return cu('pepe', 'WS', 0, 38, 2.8, 'center', -5, 'push', 0.08, nosolve=True)


@shot('w11', 48.65, 49.55, ev=0.25, mix='green')
def w11(s):
    """That's my neck: the chain itself smokes with cold."""
    a = solo(s, 'pepe', groove=0.4)
    K.noir((0, -0.1, 0.9), (-70, 28), (125, 30), 1.1, 8, 5, cone=22)
    return ins((0.02, -0.28, 0.84), (-0.9, -1.75, 0.98), (0.35, -1.6, 0.86), 70, 2.8, look1=(0.0, -0.3, 0.72))


@shot('w12', 49.55, 50.5, ev=0.3)
def w12(s):
    """Penthouse pool and a whale on the dock."""
    tub = K.prop('penthouse', 'pe_hottub', (0, 0, 0), 0, height=1.0)
    tub.scale = [v * 1.35 for v in tub.scale]
    a = K.Actor('whale', 'whale', (0, 0.25, 0.42), 172, 1.0)
    a.play('idle', s.f0, s.f1, speed=0.7)
    bpy.context.scene.frame_set(s.f0)
    K.chain(a, drop=0.22, link_r=0.024)
    a.groove(s.f0, s.f1, 0.4)
    K.prop('penthouse', 'pe_palm', (-3.2, 2.6, 0), 0, height=4.4)
    K.prop('penthouse', 'pe_champagne', (1.75, -0.7, 0), 0, height=1.1)
    K.prop('penthouse', 'pe_lounger', (3.0, 1.2, 0), -40, height=0.9)
    rd = random.Random(5)
    w = K.emis('win', 1.1)
    dk = K.mat('tower', 0.012, 0.5)
    for i in range(16):
        x, y, h = -15 + i * 2 + rd.uniform(-0.6, 0.6), rd.uniform(17, 26), rd.uniform(5, 15)
        K.box('tw', (1.7, 1.7, h), (x, y, h / 2 - 6), dk)
        for k in range(int(h * 2.2)):
            if rd.random() < 0.6:
                K.box('wn', (0.16, 0.02, 0.2), (x + rd.uniform(-0.7, 0.7), y - 0.87, rd.uniform(-1, h - 6.4)), w)
    K.floor(K.wet('deck', 0.05, 0.6, 0.6), 14)
    K.area('water', (0, 0.2, 1.02), (0, 0.4, 2.2), 1.6, 5, 1.6)
    K.spot('k', (-5, -4.0, 4.4), (0, 0.2, 1.1), 2200, 32)
    K.spot('r', (4.5, 5, 3.2), (0, 0.2, 1.2), 3200, 32)
    return ins((0.1, 0.1, 1.45), (1.0, -5.4, 1.9), (0.6, -4.7, 1.8), 34, 3.5)


@shot('w13', 50.5, 51.5, ev=0.2, vig=0.15)
def w13(s):
    """Now I own the block: Pepe on the ledge above the city he used to borrow wi-fi in."""
    rd = random.Random(9)
    dk, w = K.mat('tower', 0.03, 0.5), K.emis('win', 1.3)
    me = K.box('wn0', (0.36, 0.36, 0.5), (0, 0, -90), w).data
    for i in range(-7, 8):
        for j in range(0, 9):
            if rd.random() < 0.12:
                continue
            x, y, h = i * 6 + rd.uniform(-0.8, 0.8), 10 + j * 6, rd.uniform(6, 22)
            K.box('tw', (4, 4, h), (x, y, -21 + h / 2), dk)
            for k in range(26):
                o = K.link(bpy.data.objects.new('wn', me))
                o.location = (x + rd.uniform(-1.7, 1.7), y - 1.85, -21 + rd.uniform(0.5, h - 0.8))
    K.box('ledge', (2.4, 3, 40), (0, 0.6, -20), K.mat('ledge', 0.12, 0.7, bump=0.2), bevel=0.04)
    a = K.Actor('pepe', 'pepe', (0.0, 1.5, 0), 8)
    a.play('idle', s.f0, s.f1)
    a.groove(s.f0, s.f1, 0.8)
    K.globe('moon', (22, 160, 6), 17, MOON, emit=1.6)
    K.stars(0.6)
    K.spot('r', (5, 8, 5), (0, 1.5, 1.2), 9000, 30)
    K.spot('l', (-6, -2, 4), (0, 1.5, 1.0), 2600, 30)
    return ins((0.6, 1.5, 1.0), (-1.3, -4.4, 2.0), (-0.9, -5.2, 2.6), 28, 5.6)


@shot('w14', 51.5, 52.6, ev=0.25)
def w14(s):
    """Three-minute match and I'm watching the clock."""
    f = K.mat('face', 0.62, 0.5)
    K.cyl('fc', 3.0, 0.2, (0, 0.2, 0), f, (90, 0, 0), 96)
    K.torus('rm', 3.05, 0.16, (0, 0.05, 0), K.mat('rimm', 0.5, 0.2, 1.0), (90, 0, 0), 96)
    dk = K.mat('hand', 0.01, 0.4)
    for i in range(60):
        a = 2 * math.pi * i / 60
        big = i % 20 == 0
        L = 0.62 if big else 0.34 if i % 5 == 0 else 0.13
        K.box('tk', (0.15 if big else 0.07 if i % 5 == 0 else 0.03, 0.05, L), (math.sin(a) * (2.78 - L / 2), 0.08, math.cos(a) * (2.78 - L / 2)), dk, (0, DEG(a), 0))
    for t, a in (('3', 0), ('1', 120), ('2', 240)):
        K.text('n', t, (math.sin(R(a)) * 1.72, 0.07, math.cos(R(a)) * 1.72), 0.8, dk)
    h = K.empty('h', (0, -0.05, 0))
    b = K.box('sh', (0.05, 0.04, 2.9), (0, 0, 0.95), dk)
    k = K.cyl('hb', 0.16, 0.1, (0, 0, 0), dk, (90, 0, 0))
    b.parent = k.parent = h
    kv = []
    for i in range(7):                              # it snaps on the beat
        fr = fbar(51.5 + i * 0.25)
        kv += [(fr - 3, (0, R(-52 + i * 9), 0)), (fr, (0, R(-52 + (i + 1) * 9), 0))]
    K.keyv(h, 'rotation_euler', kv, interp='LINEAR')
    a = K.Actor('pepe', 'pepe', (-1.35, -2.4, -2.6), 20, 1.0)
    a.play('idle', s.f0, s.f1)
    a.groove(s.f0, s.f1, 1.0)
    K.spot('rk', (-7, -2.4, 3.4), (0, 0, 0), 6800, 55, radius=0.02)
    K.spot('r2', (5, -0.6, -3), (0, 0, 0), 900, 55)
    return ins((0, 0, -0.35), (0.7, -8.8, -1.0), (0.4, -7.8, -0.8), 34, 5.6)


CARDS = ['pepe', 'giga', 'whale', 'moodeng', 'slerf', 'thisisfine', 'troll', 'baton', 'cate', 'goat', 'airdrop', 'coldwallet', 'diamondhands', 'bonk', 'triplet', 'lmao', 'chillhouse']


@shot('w15', 52.6, 53.55, ev=0.3, mb=True)
def w15(s):
    """Copium full, let the whole deck drop: the game's own cards."""
    rd = random.Random(21)
    can = K.prop('basement', 'giant_can', (0, 1.4, 0), 0, height=3.0)
    K.index(can)
    i = 0
    for uid in CARDS + CARDS:
        me = bpy.data.meshes.get('card_' + uid) or K.card_mesh(uid, 0.72)
        o = K.link(bpy.data.objects.new('cd', me))
        o.pass_index = 1
        o['cine_ignore'] = 1
        a = rd.uniform(0, 6.28)
        x, y = rd.uniform(-3.2, 3.2), rd.uniform(-2.4, 1.0)
        t0 = rd.uniform(-0.6, 0.9)
        r0 = [R(rd.uniform(35, 125)), rd.uniform(-0.6, 0.6), rd.uniform(-0.9, 0.9)]
        w = [rd.uniform(-1.6, 1.6) for _ in range(3)]
        K.curves(o, {'location': [(f, (x + 0.15 * math.sin((f - s.f0) / 5 + i), y, 4.6 - 3.6 * ((f - s.f0) / 24 - t0))) for f in range(s.f0 - 1, s.f1 + 3, 2)],
                     'rotation_euler': [(f, tuple(r0[j] + w[j] * (f - s.f0) / 24 for j in range(3))) for f in range(s.f0 - 1, s.f1 + 3, 2)]})
        i += 1
    K.floor(K.wet())
    K.spot('k', (-5, -5.5, 5.5), (0, 0, 1.6), 5200, 48)
    K.spot('r', (5.5, 5, 4.5), (0, 0, 1.8), 6000, 48)
    return ins((0, 0, 1.65), (0.4, -6.4, 0.7), (0.2, -6.0, 0.8), 32, 4.0)


def tower_fall(s, x=0, hit='left', courses=20):
    B = K.brick_tower('br', (0, 0, 0), 1.0, courses, 14)
    rd = random.Random(int(s.b0 * 10))
    fh = s.f0 + 3
    sx = 1 if hit == 'left' else -1
    for o in B:
        p = o.location
        u = p.z / (courses * 0.22)
        ex = math.exp(-((u - 0.72) / 0.25) ** 2)
        K.ballistic(o, fh + int(abs(u - 0.72) * 9 + rd.uniform(0, 2)), (sx * (1.0 + 6.5 * ex * rd.uniform(0.5, 1.3)) + p.x * 1.5, p.y * (1 + 3 * ex), rd.uniform(-0.5, 1.0) + 4.0 * ex * rd.random()),
                    [rd.uniform(-8, 8) for _ in range(3)], s.f1, ground=0.1, slow=0.95)
    f = K.point('flash', (-sx * 1.3, -0.8, 3.0), 0, 0.2)
    K.keyv(f.data, 'energy', [(fh - 1, 0), (fh, 2600), (fh + 5, 0)], interp='LINEAR')
    K.floor(K.wet())
    K.spot('k', (-sx * 8, -5, 7), (0, 0, 2.2), 9000, 42)
    K.spot('r', (sx * 7, 7, 5), (0, 0, 2.4), 15000, 45)


@shot('w16', 53.55, 54.05, ev=0.2, mb=True, mix='flat')
def w16(s):
    tower_fall(s)
    return ins((0.8, 0, 2.3), (-1.2, -9.6, 0.6), (-1.0, -9.3, 0.6), 30, 5.6)


@shot('w17', 54.05, 54.65, ev=0.2, mb=True, mix='flat')
def w17(s):
    tower_fall(s, hit='right')
    return ins((-0.6, 0, 2.6), (1.6, -6.4, 0.35), (1.4, -6.2, 0.35), 24, 5.6, dutch=7)


@shot('w18', 54.65, 55.95, ev=0.25, mix='pan')
def w18(s):
    """King go down, and the whole song stops: the bricks hang in the air."""
    a = K.Actor('goat', 'goat', (0, -1.0, 0), 178, 1.15)
    a.play('die', s.f0 + 2, s.f1, speed=0.5)
    B = K.brick_tower('br', (0, 3.4, 0), 1.6, 16, 18)
    rd = random.Random(77)
    stop = fbar(55.35)
    for o in B:
        p = o.location.copy()
        v = Vector((p.x * 1.6, (p.y - 3.4) * 1.0 + 0.4, rd.uniform(2.0, 7.0)))
        w = [rd.uniform(-5, 5) for _ in range(3)]
        L, Q = [], []
        r0 = o.rotation_euler.copy()
        for f in range(s.f0 - 1, s.f1 + 3, 2):
            t = (f - s.f0) / 24
            T = (stop - s.f0) / 24
            if t > T * 0.6:                          # time runs down to nothing on "stop"
                q = min(1, (t - T * 0.6) / (T * 0.6))
                t = T * 0.6 + T * 0.6 * (q - q * q / 2)
            z = p.z + v.z * t - 4.9 * t * t
            L.append((f, (p.x + v.x * t, p.y + v.y * t, max(0.1, z))))
            Q.append((f, tuple(r0[k] + w[k] * t for k in range(3))))
        K.curves(o, {'location': L, 'rotation_euler': Q})
    K.floor(K.wet())
    K.area('back', (0, 11, 4), (0, 0, 1.4), 8, 5200, 1.2)
    k = K.spot('k', (-5, -7.0, 4.0), (0, -0.6, 0.8), 9000, 45)
    for l in [o for o in bpy.data.objects if o.type == 'LIGHT']:     # and the lights go out with it
        e = l.data.energy
        K.keyv(l.data, 'energy', [(s.f0, e), (fbar(55.5), e), (s.f1, 0)], interp='LINEAR')
    return ins((0, 0.6, 1.5), (0.6, -6.4, 0.5), (0.3, -5.9, 0.6), 28, 5.6)


# ================================================================ the silence
@shot('b1', 55.95, 57.45, ev=0.3, mix='green', vig=0.3)
def b1(s):
    """God: black, then one slit of light across his eyes."""
    a = K.Actor('pepe', 'pepe')
    a.play('idle', s.f0, s.f1, speed=0.6)
    l = K.spot('slit', (0.6, -5, 1.6), (0, 0, 1.18), 0, 16, 0.05, 0.004)
    K.box('up', (3, 0.01, 1), (0.36, -3.0, 1.944), K.mat('flag', 0, 1, spec=0)).visible_camera = False
    K.box('dn', (3, 0.01, 1), (0.36, -3.0, 0.894), K.mat('flag', 0, 1, spec=0)).visible_camera = False
    K.keyv(l.data, 'energy', [(s.f0, 0), (s.f0 + 8, 0), (s.f0 + 26, 900), (s.f1, 1100)], interp='LINEAR')
    return cu('pepe', 'ECU', 0, 85, 2.8, 'center', 0, 'push', 0.08, scale=2.1, nosolve=True)


def colossus(s, y, w, z0, h, strength):
    e = K.emis('god', strength)
    c = K.candlestick('god', (0, y, z0), (w, w, h), h * 0.42, e, e)
    for o in K.children(c):
        o.visible_shadow = False
    return c


@shot('b2', 57.45, 58.75, white=1.0, ev=0.0, hal=0.5, vig=0.1)
def b2(s):
    """Candle: a white line draws itself up out of black water. The first true white in the film."""
    c = colossus(s, 60, 3.4, 0, 14, 5.0)
    K.keyv(c, 'scale', [(s.f0, (0.12, 0.12, 0.001)), (s.f0 + 20, (0.12, 0.12, 0.9)), (s.f1, (1, 1, 1.15))], interp='BEZIER')
    m = K.mat('water', 0.002, 0.03, bump=0.05, bscale=1.6)
    K.floor(m, 400)
    return ins((0, 60, 7), (0, -4, 0.9), (0, 0, 0.9), 35, 11, shake_amt=0.06)


@shot('b3', 58.75, 60, white=1.0, ev=0.0, hal=0.6, vig=0.05)
def b3(s):
    """The crew, tiny, in front of it; it grows until there is nothing but white."""
    c = colossus(s, 34, 5.0, -1, 17, 5.0)
    K.keyv(c, 'scale', [(s.f0, (0.8, 0.8, 0.8)), (fbar(59.45), (2.4, 1.5, 1.5)), (s.f1, (9.5, 1.5, 4))], interp='BEZIER')
    S = [(u, u, (x * 1.0, y * 0.35 + 3, 0), 0) for u, x, y in LINE[:11]]
    A = K.cast(S)
    for i, a in enumerate(A):
        a.play('idle', s.f0, s.f1, at=i * 0.09)
    m = K.mat('water2', 0.01, 0.12, bump=0.05, bscale=1.6)
    K.floor(m, 400)
    K.area('glow', (0, 30, 9), (0, 0, 0.8), 10, 26000, 16)
    return ins((0, 5, 2.6), (0, -9.5, 0.7), (0, -8.2, 0.7), 28, 8)


# ================================================================ chorus 3: the white world
W = dict(white=1.0, vig=0.04, hal=0.08, lift=-0.25)


def white_stage(v=0.92, light=(0.35, -0.55, -0.6), e=3.4, floor=True):
    """Seamless white: floor and sky at the same value, one hard sun, no other light."""
    K.world(v)
    sc = bpy.context.scene
    if floor:
        f = K.floor(K.mat('cyc', 0.80, 0.9, spec=0.0), 300)
    return K.sun(light, e)


def blacken(A, g=0.012, rough=0.35):
    """Black figures for the white world: same sculpts, black lacquer."""
    m = K.mat('lacquer', g, rough, coat=0.25)
    for a in A:
        for o in a.meshes:
            o.data = o.data.copy()
            o.data.materials.clear()
            o.data.materials.append(m)
            for p in o.data.polygons:
                p.material_index = 0


@shot('x1', 60, 61.3, **W)
def x1(s):
    """The world flips: black figures, long black shadows running at the camera."""
    white_stage(0.95, (0.10, -0.86, -0.50), 3.0)
    A = crew(s, LINE[:11], 'idle', None, 0, 1.0, 1.4)
    blacken(A)
    return ins((0, 0.4, 0.55), (0, -7.6, 2.0), (0, -6.4, 1.5), 28, 8)


@shot('x2', 61.3, 62.1, **W)
def x2(s):
    white_stage(0.95, (-0.55, 0.6, -0.55), 2.6, False)
    title(s, True)
    K.box('wall', (60, 0.2, 40), (0, 0.55, 0), K.mat('cyc', 0.80, 0.9, spec=0.0))
    return ins((0, 0, 0), (0, -10.6, 0.1), (0, -9.8, 0.1), 50, 8)


@shot('x3', 62.1, 63.4, mb=True, **W)
def x3(s):
    """Iced memes, whole platoon: marching on nothing."""
    white_stage(0.95, (0.65, -0.35, -0.62), 3.0)
    A = crew(s, LINE[:12], 'walk', 2, 0, 1.0, 0.6)
    blacken(A[1:])
    m = K.pave()
    march(s, A)
    return cu('pepe', 'WS', 0, 35, 8, 'center', -3, 'pull', 0.08, nosolve=True)


@shot('x4', 63.4, 64.05, **W)
def x4(s):
    """Black diamonds on a white bust."""
    white_stage(0.95, (0.6, 0.55, -0.5), 2.4, False)
    a = K.Actor('cate', 'cate')
    a.play('idle', s.f0, s.f1)
    bpy.context.scene.frame_set(s.f0)
    m = K.mat('chalk', 0.80, 0.9)
    for o in a.meshes:
        o.data.materials.clear()
        o.data.materials.append(m)
    K.chain(a, drop=0.24, link_r=0.022, m=K.pave('pave_d', dark=True))
    a.groove(s.f0, s.f1, 0.8)
    return cu('cate', 'MCU', -18, 60, 3.5, 'center', 0, 'push', 0.12, nosolve=True)


@shot('x5', 64.05, 65.35, **W)
def x5(s):
    """The whale fills the white: everyone else comes up to his watch chain."""
    white_stage(0.95, (0.55, -0.45, -0.60), 3.0)
    A = K.cast([('whale', 'whale', (0.6, 2.2, 0), 180, 3.0), ('pepe', 'pepe', (-1.7, 0.0, 0), 165), ('bonk', 'bonk', (-2.7, 0.5, 0), 160), ('zcat', 'zcat', (2.4, -0.2, 0), 195), ('troll', 'troll', (3.4, 0.4, 0), 200)])
    for a in A:
        a.play('idle', s.f0, s.f1)
        a.groove(s.f0, s.f1, 0.9 if a.uid != 'whale' else 0.5)
    blacken(A)
    return ins((0.3, 1, 2.3), (0.3, -10.2, 0.7), (0.3, -9.3, 0.7), 28, 8)


@shot('x6', 65.35, 66.1, white=1.0, vig=0.08, hal=0.1, lift=0.0, contrast=1.15)
def x6(s):
    """The crew answers, high-key: their own greys against white."""
    white_stage(0.95, (0.75, 0.30, -0.55), 3.4)
    shout(s, ['pepe', 'troll', 'cate', 'giga', 'whale', 'baton', 'goat'])
    return cu('pepe', 'MS', 0, 28, 5.6, 'center', -9, 'push', 0.14, nosolve=True)


@shot('x7', 66.1, 67.8, **W)
def x7(s):
    """Up to the moon again, reversed: black stairs, black moon, white sky."""
    K.world(0.95)
    a, at = stairway(s, 15, moon_r=20, white=True, climbs=8, n=30, off=((-0.6, -14, -2.6), (0.6, -12, -1.8)), lens=36)
    blacken([a])
    mo = bpy.data.objects['moon']
    mo.data.materials.clear()
    mo.data.materials.append(K.mat('bmoon', 0.16, 1.0, spec=0))
    K.sun((0.6, 0.7, -0.3), 1.6)
    return at['cam']


# ================================================================ bridge: one candle
@shot('y1', 67.8, 69.65, ev=0.2, vig=0.2, contrast=0.92, white=1.0)
def y1(s):
    """Mama, look up: one lit window, one light in a black sky."""
    m = K.mat('house', 0.07, 0.8)
    K.box('hs', (2.6, 2.4, 1.7), (-2.6, 6, 0.85), m)
    import bmesh
    bm = bmesh.new()
    v = [bm.verts.new(q) for q in ((-1.5, -1.4, 0), (1.5, -1.4, 0), (0, -1.4, 1.1), (-1.5, 1.4, 0), (1.5, 1.4, 0), (0, 1.4, 1.1))]
    for f in ((0, 1, 2), (5, 4, 3), (0, 2, 5, 3), (1, 4, 5, 2), (0, 3, 4, 1)):
        bm.faces.new([v[i] for i in f])
    r = K.mesh_obj('rf', bm, m)
    r.location = (-2.6, 6, 1.7)
    K.box('ch', (0.3, 0.3, 0.9), (-3.4, 6.2, 2.6), m)
    K.box('w', (0.55, 0.02, 0.6), (-2.2, 4.79, 0.95), K.emis('winl', 2.6))
    for d in ((0.03, 0.02, 0.6), (0.55, 0.02, 0.03)):
        K.box('mu', d, (-2.2, 4.77, 0.95), m)
    K.point('wl', (-2.2, 4.2, 0.9), 14, 0.2)
    K.prop('cemetery', 'ce_tree', (-5.2, 7.2, 0), 40, height=4.2)
    K.floor(K.mat('field', 0.05, 0.95, bump=0.9, bscale=5))
    e = K.emis('gstar', 9)
    c = K.candlestick('star', (4.2, 40, 13.5), (0.75, 0.75, 2.1), 1.3, e, e, 0.6)
    K.keyv(c, 'location', [(s.f0, (4.2, 40, 12.6)), (s.f1, (4.2, 40, 14.4))], interp='LINEAR')
    K.stars(0.35)
    K.spot('ms', (9, 15, 11), (-2.6, 6, 1.2), 42000, 34, 0.6)
    K.spot('mf', (-14, -4, 6), (-2.6, 6, 1.4), 9000, 30, 0.6)
    return ins((-0.4, 6, 3.0), (-0.8, -8.5, 1.2), (-0.8, -9.3, 1.0), 26, 8, shake_amt=0.08)


@shot('y2', 69.65, 71.5, ev=0.0, vig=0.12, white=1.0, hal=0.35, contrast=0.92)
def y2(s):
    """One green candle, burning all night: stars wheel behind it."""
    K.crater_ground(70, 200, 70, 5)
    e = K.emis('god', 3.2)
    c = K.candlestick('god', (0, 9, -0.3), (1.0, 1.0, 3.2), 1.5, e, e)
    for o in K.children(c):
        o.visible_shadow = False
    K.point('gl', (0, 7.6, 2.0), 2600, 0.5)
    piv = K.empty('sky', (0, 60, 10))
    se = K.emis('trail', 1.0)
    rd = random.Random(3)
    for i in range(150):                             # star trails: arcs about the pole
        r, a0, L = 3 + 42 * rd.random() ** 0.7, rd.uniform(0, 6.28), rd.uniform(0.10, 0.28)
        cu_ = bpy.data.curves.new('tr', 'CURVE')
        cu_.dimensions, cu_.bevel_depth, cu_.bevel_resolution = '3D', rd.uniform(0.012, 0.045), 1
        sp = cu_.splines.new('POLY')
        sp.points.add(11)
        for k in range(12):
            t = a0 + L * k / 11
            sp.points[k].co = (r * math.cos(t), 0, r * math.sin(t), 1)
        o = K.link(bpy.data.objects.new('tr', cu_))
        cu_.materials.append(se)
        o.parent = piv
    K.keyv(piv, 'rotation_euler', [(s.f0, (0, 0, 0)), (s.f1, (0, R(-24), 0))], interp='LINEAR')
    return ins((0, 9, 2.5), (-1.6, -6.5, 1.1), (1.2, -6.0, 1.3), 30, 8, shake_amt=0.06)


@shot('y3', 71.5, 72.55, ev=0.25, mix='green', contrast=0.95)
def y3(s):
    """They laughed at the frog: small under a lamp, their shadows on the wall."""
    K.box('wall', (16, 0.2, 9), (0, 3.4, 3), K.mat('shw', 0.55, 0.9, bump=0.12, bscale=4))
    a = solo(s, 'pepe', 'lose', False, 180, (0, 0.9, 0), 0.8, 0)
    A = K.cast([('lmao', 'lmao', (-1.35, -4.6, 0), 180), ('troll', 'troll', (1.25, -4.9, 0), 180)])
    for i, b in enumerate(A):
        b.play('emote', s.f0 - 6 * i, s.f1)
        b.groove(s.f0, s.f1, 1.6, i, 1)
        for o in b.meshes:
            o.visible_camera = False
    K.spot('proj', (0, -11.5, 0.5), (0, 3.4, 2.6), 21000, 46, 0.1, 0.02)
    K.spot('lamp', (0, 0.0, 6), (0, 0.9, 0), 5200, 20, 0.2, 0.03)
    K.floor(K.wet())
    return ins((0, 2.4, 1.9), (0, -5.6, 0.8), (0, -4.8, 0.85), 26, 5.6, nosolve=True)


@shot('y4', 72.55, 73.75, ev=0.35, mix='green', white=1.0, contrast=0.95)
def y4(s):
    """Now the frog gettin' fly: he leaves the ground."""
    a = K.Actor('pepe', 'pepe')
    a.play('emote', s.f0, s.f1, speed=0.7)
    bpy.context.scene.frame_set(s.f0)
    K.chain(a)
    a.key(s.f0, (0, 0, 0.05), 200)
    a.key(s.f1, (0, 0, 1.55), 150)
    rd = random.Random(6)
    e = K.emis('dust', 2.0)
    for i in range(80):
        r, t, z = rd.uniform(0.3, 2.0), rd.uniform(0, 6.28), rd.uniform(-0.2, 3)
        q = K.ball('d', rd.uniform(0.006, 0.018), (0, 0, 0), e, 8)
        q['cine_ignore'] = 1
        K.curves(q, {'location': [(f, (math.cos(t + 0.02 * (f - s.f0)) * r, math.sin(t + 0.02 * (f - s.f0)) * r, z + 0.035 * (f - s.f0))) for f in (s.f0 - 1, s.f1 + 1)]})
    K.floor(K.wet())
    K.area('up', (0, 0.6, 0.1), (0, 0, 2.0), 1.4, 200, 1.4)
    K.spot('b', (0, 6.5, 4.5), (0, 0, 1.8), 9000, 40)
    K.spot('k', (-4, -4, 4), (0, 0, 1.9), 8000, 40)
    return ins((0, 0, 0.95), (0.6, -4.4, 0.3), (0.4, -4.0, 0.4), 30, 3.5, look1=(0, 0, 2.3))


@shot('y5', 73.75, 75.85, ev=0.15, contrast=0.9, white=1.0)
def y5(s):
    """Save me a plate, I'll be down when it's light: dawn crosses the kitchen table."""
    w = K.mat('wood2', 0.16, 0.45, bump=0.1, bscale=12)
    K.box('tb', (2.6, 1.5, 0.06), (0, 0, 0.75), w, bevel=0.015)
    ch = K.mat('china', 0.78, 0.18, coat=0.6)
    import bmesh
    prof = [(0, 0.012), (0.13, 0.012), (0.155, 0.022), (0.215, 0.034), (0.222, 0.030), (0.16, 0.012), (0.13, 0.0), (0, 0.0)]
    bm = bmesh.new()
    n = 72
    rings = [[bm.verts.new((r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n), z)) for i in range(n)] for r, z in prof[1:-1]]
    bm.faces.new(rings[0])
    bm.faces.new(rings[-1][::-1])
    for a, b in zip(rings, rings[1:]):
        for i in range(n):
            bm.faces.new((a[i], b[i], b[(i + 1) % n], a[(i + 1) % n]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    pl = K.mesh_obj('plate', bm, ch, True)
    pl.location = (0, -0.1, 0.78)
    food = K.mat('food', 0.25, 0.6, bump=0.5, bscale=30)
    rd = random.Random(2)
    for i in range(4):                               # the plate she saved: burgers off the backyard grill
        pass
    for k, (z, r, h, m) in enumerate(((0.030, 0.088, 0.032, K.mat('bun', 0.22, 0.7)), (0.055, 0.092, 0.022, K.mat('patty', 0.06, 0.8, bump=0.6, bscale=60)),
                                      (0.072, 0.098, 0.010, K.mat('leafy', 0.30, 0.6)), (0.098, 0.090, 0.05, K.mat('bun', 0.22, 0.7)))):
        o = K.ball('bg', r, (0, -0.1, 0.78 + z), m)
        o.scale = (1, 1, h / r)
    for i in range(46):                              # sesame, and a ruffled leaf: it must read as food at a glance
        t, q = rd.uniform(0, 6.28), 0.78 * rd.random() ** 0.5
        sd = K.ball('sd', 0.0042, (math.cos(t) * q * 0.090, -0.1 + math.sin(t) * q * 0.090, 0.878 + 0.05 * math.sqrt(1 - q * q)), K.mat('sesame', 0.85, 0.5), 8)
        sd.scale = (1.5, 0.9, 0.6)
    for i in range(40):
        t = 6.283 * i / 40
        K.ball('lf', 0.0135, (math.cos(t) * 0.099, -0.1 + math.sin(t) * 0.099, 0.851 + 0.006 * math.sin(i * 2.4)), K.mat('leafy', 0.45, 0.5), 10)
    for i in range(18):
        K.box('fry', (0.013, 0.013, 0.09), (0.145 + rd.uniform(-0.035, 0.035), -0.1 + rd.uniform(-0.09, 0.09), 0.81 + rd.uniform(0, 0.02)), K.mat('fry', 0.6, 0.6), (rd.uniform(60, 90), 0, rd.uniform(0, 180)))
    fk = K.mat('silver', 0.7, 0.12, 1.0)
    K.box('fk', (0.016, 0.20, 0.006), (-0.30, -0.1, 0.786), fk, bevel=0.002)
    for i in range(4):
        K.box('ft', (0.0045, 0.07, 0.004), (-0.3 + (i - 1.5) * 0.009, 0.03, 0.788), fk)
    K.box('kn', (0.018, 0.26, 0.005), (0.32, -0.08, 0.786), fk, bevel=0.002)
    K.cyl('gls', 0.036, 0.13, (0.36, 0.20, 0.846), K.mat('glass', 0.98, 0.02, trans=1.0, ior=1.3))
    note = K.box('note', (0.17, 0.12, 0.002), (-0.52, 0.14, 0.783), K.mat('paper', 0.8, 0.8), (0, 0, 14))
    K.text('nt', 'eat when\nyou land', (-0.52, 0.14, 0.7855), 0.028, K.mat('ink', 0.01), (0, 0, 14), 'IBMPlexMono-Medium.ttf', 0.0002)
    # the window: a mullioned cookie, and a sun that swings round
    fl = K.mat('flag', 0, 1, spec=0)
    root = K.empty('win', (0, 0, 0))
    L = K.spot('dawn', (-7, 3.0, 2.4), (0, 0, 0.78), 0, 24, 0.02, 0.012)
    K.keyv(L, 'location', [(s.f0, (-6.5, 4.6, 1.7)), (s.f1, (-6.2, 1.6, 4.2))], interp='LINEAR')
    c = L.constraints.new('TRACK_TO')
    t = K.empty('tg', (0, -0.02, 0.78))
    c.target, c.track_axis, c.up_axis = t, 'TRACK_NEGATIVE_Z', 'UP_Y'
    L.rotation_euler = (0, 0, 0)
    K.keyv(L.data, 'energy', [(s.f0, 700), (s.f0 + 18, 3500), (s.f1, 12000)], interp='LINEAR')
    for sz, lo in (((0.02, 3.2, 0.14), (-2.4, 1.0, 2.02)), ((0.02, 0.09, 3.0), (-2.4, 0.62, 1.6)), ((0.02, 0.09, 3.0), (-2.4, 1.75, 1.6)), ((0.02, 0.09, 3.0), (-2.4, -0.2, 1.6))):
        b = K.box('ml', sz, lo, fl)
        b.visible_camera = b.visible_glossy = False
    K.area('amb', (3, -2, 2.6), (0, 0, 0.8), 1.5, 40)
    return ins((0.0, 0.0, 0.80), (0.55, -1.25, 1.42), (0.30, -0.98, 1.30), 42, 3.2, shake_amt=0.08)


# ================================================================ last chorus: the moon
def lunar(s, earth=(7, 60, 13), er=6.5, sun=(0.72, 0.60, -0.36), e=7.5, seed=3, size=60):
    g = K.crater_ground(size, 230, 100, seed, K.mat('regolith', 0.085, 0.95, bump=0.25, bscale=9))
    K.sun(sun, e, 0.4)
    K.stars(0.45)
    if earth:
        K.globe('earth', earth, er, EARTH, spin=-60)
    return g


M4 = dict(white=1.0, vig=0.12)


@shot('z1', 75.85, 77.3, ev=-0.4, **M4)
def z1(s):
    """He made it: Pepe on the moon with the flag, Earth behind."""
    lunar(s, (0.5, 60, 21), 6.5)
    a = solo(s, 'pepe', 'win', pos=(-0.55, 0, 0.05), groove=0.8)
    f = K.prop('moon', 'mo_flag', (0.75, 0.25, 0), 0, height=2.5)
    K.index(f)
    K.prop('moon', 'mo_lander', (-5.2, 6.5, 0), 20, height=3.6)
    return ins((0.3, 0, 1.35), (0.6, -6.6, 0.35), (0.2, -5.6, 0.5), 30, 8)


@shot('z2', 77.3, 78.95, ev=-0.4, mb=True, **M4)
def z2(s):
    """The whole platoon across the Sea of Tranquility."""
    lunar(s, (-9, 60, 15), 6.0, (0.72, 0.55, -0.36), 7.5, 9)
    A = crew(s, LINE, 'walk', 2, 6, 1.05, 0.9)
    march(s, A)
    K.prop('moon', 'mo_rocket', (6.5, 13, 0), 0, height=9)
    return cu('pepe', 'WS', 0, 30, 8, 'center', -4, 'pull', 0.08, nosolve=True)


@shot('z3', 78.95, 79.7, ev=-0.3, mix='green', **M4)
def z3(s):
    lunar(s, (-6.0, 40, 5.0), 8.0, (0.75, 0.60, -0.32), 7.5, 4)
    a = solo(s, 'pepe', groove=1.5)
    return cu('pepe', 'MCU', -14, 45, 5.6, 'right', -7, 'push', 0.12, nosolve=True)


@shot('z4', 79.7, 80.95, ev=-0.3, **M4)
def z4(s):
    """The whale has all the room he needs."""
    lunar(s, (3.5, 60, 14), 11, (0.70, 0.65, -0.20), 8, 6)
    a = solo(s, 'whale', 'emote', pos=(0, 0, 1.0), groove=0)
    a.key(s.f0, (-0.7, 0, 1.6), 200, 'LINEAR')
    a.key(s.f1, (0.8, 0, 2.3), 150, 'LINEAR')
    a.lean.keyframe_insert('rotation_euler', frame=s.f0)
    a.lean.rotation_euler = (R(-14), R(22), 0)
    a.lean.keyframe_insert('rotation_euler', frame=s.f1)
    return ins((0, 0, 2.6), (0.4, -6.2, 0.9), (0.0, -5.4, 1.0), 32, 5.6)


@shot('z5', 80.95, 81.85, ev=-0.3, **M4)
def z5(s):
    lunar(s, (0, 60, 20), 9, (0.70, 0.60, -0.35), 8, 2)
    shout(s, ['giga', 'whale', 'pepe', 'cate', 'slerf', 'troll', 'baton'])
    return cu('giga', 'MS', 0, 26, 5.6, 'center', -10, 'push', 0.14, nosolve=True)


@shot('z6', 81.85, 83.2, ev=-0.4, hal=0.5, **M4)
def z6(s):
    """Hold it: the god candle rises over the horizon like a sun."""
    lunar(s, None, sun=(0.2, -0.95, -0.22), e=4, seed=8, size=80)
    c = colossus(s, 70, 9.0, -26, 22, 5.0)
    K.keyv(c, 'location', [(s.f0, (0, 70, -21)), (s.f1, (0, 70, -3))], interp='BEZIER')
    A = K.cast([(u, u, (x * 0.8, y * 0.3 + 1.5, 0), 0) for u, x, y in LINE[:9]])
    for i, a in enumerate(A):
        a.play('idle', s.f0, s.f1, at=i * 0.1)
        a.groove(s.f0, s.f1, 1.0, i)
    return ins((0, 5, 2.2), (0, -8.2, 0.9), (0, -7.4, 0.9), 30, 8)


@shot('z7', 83.2, 83.85, ev=-0.2, **M4)
def z7(s):
    title(s)
    K.globe('mo', (0, 26, 0), 13, MOON, emit=0.75)
    K.spot('rake', (-9, -3.6, 2.5), (0, 0, 0), 7800, 45)
    K.spot('rim', (7, 4, 3.5), (0, 0, 0.2), 4600, 45)
    return ins((0, 0, 0), (0, -9.0, 0), (0, -8.2, 0), 50, 8)


@shot('z8', 83.85, 85.35, ev=-0.2, hal=0.4, **M4)
def z8(s):
    """On top of it: Pepe on the wick, the Earth under him, and the camera falls away."""
    K.stars(0.6)
    K.globe('earth', (10, 70, -34), 34, EARTH, spin=-60)
    K.sun((0.75, 0.5, -0.35), 4.0)
    e = K.mat('gcw', 0.9, 0.4, emit=0.35)
    K.box('body', (3.4, 3.4, 30), (0, 0, -16.6), e, bevel=0.08)
    a = solo(s, 'pepe', 'win', pos=(0, 0, -1.6), groove=0.9)
    return ins((0, 0, -0.2), (0.8, -4.8, -0.6), (3.6, -17.0, 3.2), 30, 8, look1=(0, 0, -2.2), ease='in')


# ================================================================ the run-out: a portrait every two beats, black and white by turns
FACES = [('giga', 'flat', -30, 1.0), ('moodeng', 'pan', 12, 1.9), ('slerf', 'red', -16, 1.5), ('troll', 'flat', 24, 1.0), ('thisisfine', 'red', -20, 1.15), ('pepe', 'green', 0, 1.25)]


def face(s, uid, bearing, scale, white):
    a = solo(s, uid, groove=1.6, chain=uid != 'moodeng')
    if white:
        K.world(0.95)
        K.sun((0.8 if bearing < 0 else -0.8, 0.35, -0.42), 3.6)
    else:
        sg = -1 if bearing > 0 else 1
        K.noir((0, 0, 1.3), (sg * 72, 26), (-sg * 130, 28), 2.0, 8)
    return cu(uid, 'CU' if uid != 'moodeng' else 'MCU', bearing, 60, 2.8, 'center', -6, 'push', 0.1, nosolve=True, scale=scale * 1.35)


for i, (uid, mix, br, sc_) in enumerate(FACES):
    b0 = 85.35 if i == 0 else 85.5 + 0.42 * i
    b1 = 85.5 + 0.42 * (i + 1) if i < 5 else 88.0
    w = i % 2 == 1
    shot(f'r{i + 1}', b0, b1, ev=0.3 if not w else 0.0, mix=mix, white=1.0, lift=0.25 if not w else 0.0, vig=0.2 if not w else 0.06, contrast=1.0 if not w else 1.15)(
        lambda s, uid=uid, br=br, sc_=sc_, w=w: face(s, uid, br, sc_, w))


# ================================================================ outro
@shot('o1', 88.0, 89.6, ev=-0.3, white=1.0, vig=0.2)
def o1(s):
    """Alone at the edge of the moon, looking home."""
    lunar(s, (8.5, 60, 12.5), 8.5, (0.85, 0.2, -0.30), 4.6, 11)
    a = K.Actor('pepe', 'pepe', (-0.9, 1.0, 0.03), 12)
    a.play('idle', s.f0, s.f1)
    K.spot('rm', (4, 7, 3.5), (-0.9, 1, 1.0), 3000, 30)
    return ins((0.4, 1, 1.7), (-0.5, -5.2, 1.0), (-0.5, -6.6, 1.1), 30, 8, shake_amt=0.08)


@shot('o2', 89.6, 91.0, ev=0.2, vig=0.3, white=1.0)
def o2(s):
    """The basement, empty chair; the set still glows."""
    crt_scene(s)
    ch = K.prop('basement', 'gaming_chair', (-1.45, -1.2, 0), 150, height=1.45)
    K.box('white', (0.9, 0.05, 1.9), (2.6, 3.0, 2.2), K.emis('door_w', 2.0))
    g = K.area('tube', (-0.08, -0.62, 0.95), (-0.5, -3, 0.4), 0.55, 60, 0.42)
    flicker(g, s.f0, s.f1, 60, 13, 0.35)
    K.spot('dr', (2.6, 2.8, 2.6), (-0.8, -1.4, 0.3), 1500, 40, 0.1, 0.05)
    K.spot('glass', (-0.5, -3.6, 2.6), (-0.05, 0, 0.8), 220, 34, 1.0)
    return ins((-0.1, 0, 0.95), (0.8, -4.4, 1.0), (0.9, -5.0, 1.05), 34, 4.0, shake_amt=0.08)


@shot('o3', 91.0, 99, ev=0.0, white=0.9, fade=1.0)
def o3(s):
    """End card."""
    title(s)
    k = K.spot('rake', (-9, -1.6, 0.6), (0, -0.2, 0.2), 5200, 45)
    K.keyv(k.data, 'energy', [(s.f0, 3200), (s.f0 + 14, 3200), (s.f1 - 4, 0)], interp='LINEAR')
    return ins((0, 0, 0), (0, -15, 0), (0, -15.6, 0), 50, 8, shake_amt=0)
