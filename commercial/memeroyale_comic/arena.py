"""Meme Royale's battlefield, after the loading screen: a round castle full of people, purple banners, a stone road to the throne steps, rocks and fires. Road along y, throne in the north."""
import math
import os
import random

from mathutils import Vector
import bpy
import mall
Q = mall.Q
R0, NS = 30.0, 28                                                   # radius of the wall, sides of the ring


def turning(m, tex, u=0.0):
    """Give a painted material a second picture; weather(u) fades between them."""
    nt = m.node_tree
    a = next(n for n in nt.nodes if n.type == 'TEX_IMAGE')
    b = nt.nodes.new('ShaderNodeTexImage')
    b.image = Q.A.image(Q.T(tex))
    b.image.colorspace_settings.name, b.interpolation, b.extension = a.image.colorspace_settings.name, a.interpolation, a.extension
    for l in a.inputs['Vector'].links:
        nt.links.new(l.from_socket, b.inputs['Vector'])
    x = nt.nodes.new('ShaderNodeMix')
    x.name, x.data_type, x.inputs[0].default_value = 'turn', 'RGBA', u
    to = [l.to_socket for l in a.outputs['Color'].links]
    nt.links.new(a.outputs['Color'], x.inputs[6])
    nt.links.new(b.outputs['Color'], x.inputs[7])
    for s in to:
        nt.links.new(x.outputs[2], s)
    return m


def weather(u):
    bpy.data.materials['ar_sky'].node_tree.nodes['turn'].inputs[0].default_value = float(u)


def build(seed=5, storm=False):
    rng = random.Random(seed)
    M = dict(wall=Q.mat('ar_wall', idm=22, tex='ml_wallstone'), cap=Q.mat('ar_cap', '8b86b4', 22), dark=Q.mat('ar_dark', '3f3866', 22), grass=Q.mat('ar_grass', '86b94a', 20), tuft=Q.mat('ar_tuft', 'a7d65a', 22, grain=False), road=Q.mat('ar_road', idm=20, tex='ml_road'), ban=Q.mat('ar_ban', idm=22, tex='ml_banner', alpha=True),
             gold=Q.mat('ar_gold', 'f2b632', 22, grain=False), purple=Q.mat('ar_purple', '7a2fd0', 22, grain=False), rock=Q.mat('ar_rock', '7d7a9a', 22), fire=Q.mat('ar_fire', 'ff9a2e', 27), fire2=Q.mat('ar_fire2', 'ffe27a', 27), sky=turning(Q.mat('ar_sky', idm=27, tex='ml_warsky'), 'ml_storm', float(storm)), hole=Q.mat('ar_hole', '1a1236', 22, grain=False))
    for i, c in enumerate(('ff5a8a', 'ffd24a', '4ac8ff', '7ae05a', 'ff8a3c', 'b06aff', 'f2f2ff', '2f6ae0')):
        M[f'c{i}'] = Q.mat(f'ar_c{i}', c, 24, grain=False)
    M['skin'] = Q.mat('ar_skin', 'ffc9a0', 24, grain=False)
    q = mall.Quads()
    Z = Vector((0, 0, 1))
    q.quad('grass', (0, 0, 0), (1, 0, 0), (0, 1, 0), 70, 70, (0, 0, 9, 9))
    for i in range(-5, 5):
        q.quad('road', (.25 * math.sin(i), i * 5 + 2.5, .02), (1, 0, 0), (0, 1, 0), 5.4, 5.02, (0, 0, .85, 1.55))
    st = 2 * R0 * math.tan(math.pi / NS)
    for i in range(NS):
        a = 2 * math.pi * (i + .5) / NS
        n = Vector((math.sin(a), math.cos(a), 0))
        u = n.cross(Z)
        gate = abs(math.degrees(a) - 0) < 10 or abs(math.degrees(a) - 360) < 10
        q.box('wall', n * (R0 + .8), n, st * 1.03, 1.6, 6.0, 7)
        q.box('cap', n * (R0 + .7) + Z * 6.0, n, st * 1.04, 2.0, .35)
        for k in range(4):
            q.box('wall', n * (R0 + .25) + u * st * (k - 1.5) / 4 + Z * 6.35, n, st / 7, .7, .9, 3)
        for r in range(7):                                         # stands, full
            d, z = R0 + 2.4 + r * 1.35, 5.6 + r * .85
            q.box('dark', n * d + Z * (z - .9), n, st * (1 + r * .045) * 1.06, 1.4, .9)
            for k in range(9):
                if rng.random() < .1:
                    continue
                c = n * (d - .1) + u * st * (1 + r * .045) * ((k + .5) / 9 - .5 + rng.uniform(-.02, .02)) + Z * z
                h = rng.uniform(.55, .85)
                q.box(f'c{rng.randrange(8)}', c, n, .42, .3, h)
                q.box(rng.choice(['skin', 'skin', 'skin', 'c3', 'c1']), c + Z * h, n, .32, .3, .34)
        d = R0 + 12.3
        q.box('wall', n * (d + .8), n, 2 * (d) * math.tan(math.pi / NS) * 1.04, 1.6, 14.5, 7)
        for k in range(5):
            q.box('wall', n * d + u * st * 1.35 * (k - 2) / 5 + Z * 14.5, n, st / 6, .8, 1.3, 3)
        if i % 2 == 0:
            q.quad('ban', n * (R0 - .06) + Z * 3.4, u * -1, Z, 2.3, 4.2)
        if i % 4 == 1:                                            # towers with flags
            c = n * (R0 + 1.2)
            q.box('wall', c, n, 4.2, 4.2, 12.5, 7)
            q.box('cap', c + Z * 12.5, n, 4.9, 4.9, .7)
            for k in range(3):
                q.box('wall', c - n * 2.1 + u * (k - 1) * 1.7 + Z * 13.2, n, .95, .8, 1.2, 3)
            q.quad('ban', c - n * 2.14 + Z * 8.6, u * -1, Z, 2.9, 5.2)
            q.box('dark', c + Z * 13.2, n, .16, .16, 5.2)
            q.quad('purple', c + u * 1.3 + Z * 17.5, u, Z, 2.5, 1.4)
    for k in range(7):                                             # throne steps under the north wall
        w, y = 11 - k * 1.15, R0 - 7.6 + k * 1.0
        q.box('wall', (0, y + .9 + (7 - k) * .5, k * .55), (0, 1, 0), w, 1.9 + (7 - k), .55, 5)
        q.box('purple', (0, y - .62 + .55, k * .55 + .02), (0, 1, 0), 3.2, 1.1, .56)
    for x in (-3.1, 3.1):
        q.box('cap', (x, R0 - 2.6, 3.8), (0, 1, 0), 1.0, 1.4, 4.4)
        q.box('gold', (x, R0 - 2.6, 8.2), (0, 1, 0), 1.3, 1.7, .45)
    q.box('gold', (0, R0 - 2.4, 8.3), (0, 1, 0), 7.4, 1.6, .8)
    q.quad('hole', (0, R0 - 2.0, 5.8), (1, 0, 0), Z, 5.2, 4.8)
    for x, y in ((-5.2, 15), (5.2, 15), (-5.0, 4), (5.0, 4), (-5.4, -8), (5.4, -8)):      # fire bowls along the road
        q.box('cap', (x, y, 0), (0, 1, 0), 1.0, 1.0, 1.5)
        q.box('gold', (x, y, 1.5), (0, 1, 0), 1.35, 1.35, .28)
        for k in range(9):
            z = rng.uniform(.16, .42)
            a = rng.uniform(0, 6.28)
            q.box(rng.choice(['fire', 'fire', 'fire2']), (x + .4 * math.cos(a) * (1 - k / 11), y + .4 * math.sin(a) * (1 - k / 11), 1.78 + k * .13), (math.cos(a), math.sin(a), 0), z, z, z * 1.5)
    for _ in range(46):                                            # rocks lie off the road
        a, r = rng.uniform(0, 6.28), rng.uniform(8, R0 - 2)
        x, y = math.cos(a) * r, math.sin(a) * r
        if abs(x) < 5.5:
            continue
        s = rng.uniform(.4, 1.7)
        b = rng.uniform(0, 3)
        if 4.5 < y < 14.8 and abs(x) < 18:                         # the armies run here
            continue
        q.box('rock', (x, y, -.1), (math.cos(b), math.sin(b), 0), s, s * .8, s * rng.uniform(.5, .95))
    for _ in range(360):
        a, r = rng.uniform(0, 6.28), rng.uniform(3, R0 - 1)
        x, y = math.cos(a) * r, math.sin(a) * r
        if abs(x) < 3:
            continue
        b = rng.uniform(0, 3)
        q.box('tuft', (x, y, 0), (math.cos(b), math.sin(b), 0), .07, .07, rng.uniform(.12, .32))
    for i in range(16):
        a = 2 * math.pi * i / 16
        n = Vector((math.sin(a), math.cos(a), 0))
        q.quad('sky', n * 150 + Z * 42, n.cross(Z) * -1, Z, 60.5, 130, (i / 8 % 1, 0, i / 8 % 1 + .125, 1))
    return q.done(M), M
