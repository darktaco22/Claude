"""Shots, bars 0-32: the dark world. Each function builds one shot's scene and returns its cine camera."""
import math
import random

import bpy
from mathutils import Vector

import kit as K
from kit import R, fbar
from reg import shot

DEG = math.degrees
MOON, EARTH = K.HERE + '/assets/moon_l.jpg', K.HERE + '/../../zach/wireless/video/assets/earth_3840.jpg'


def ins(at, cam, cam1=None, lens=65, fstop=2.8, frame='middle', look1=None, **kw):
    d = dict(subject='set', look_at=at, cam_at=cam, lens=lens, fstop=fstop, frame=frame)
    if cam1:
        d['cam_at1'] = cam1
    if look1:
        d['look_at1'] = look1
    d.update(kw)
    return d


def cu(sub, size='MCU', bearing=20, lens=65, fstop=2.0, frame='left', angle='eye', move='push', amount=0.08, **kw):
    return dict(subject=sub, size=size, bearing=bearing, lens=lens, fstop=fstop, frame=frame, angle=angle, move=move, amount=amount, **kw)


def flicker(light, f0, f1, base, seed=1, lo=0.45, step=2):
    rd = random.Random(seed)
    K.keyv(light.data, 'energy', [(f, base * (lo + (1 - lo) * rd.random())) for f in range(f0, f1 + step, step)], interp='CONSTANT')


def crt_scene(s, on=True):
    tv = K.prop('basement', 'crt_tv', (0, 0, 0), 0, height=1.5)
    K.index(tv, 0)
    K.floor(K.wet('concrete_wet', 0.03, 0.62, 0.6))
    return tv


def screen(s, tv, seed, strength=3.2, up=False):
    """The picture on the tube is the light: it flickers and spills on the floor. up: mirror the set, so its chart climbs."""
    rd = random.Random(seed)
    lv = [(f, 0.62 + 0.38 * rd.random()) for f in range(s.f0, s.f1 + 2, 2)]
    m = K.emis(f'tube{seed}', strength)
    for o in K.children(tv):
        if o.type == 'MESH' and o.name.startswith('fx_glow_screen'):
            o.data = o.data.copy()
            o.data.materials.clear()
            o.data.materials.append(m)
            for p in o.data.polygons:
                p.material_index = 0
    for n in m.node_tree.nodes:
        k = n.inputs.get('Emission Strength') or (n.inputs.get('Strength') if n.type == 'EMISSION' else None)
        if k:
            for f, v in lv:
                k.default_value = strength * v
                k.keyframe_insert('default_value', frame=f)
    if up:
        tv.scale.x *= -1
    x = 0.08 if up else -0.08
    g = K.area('tube', (x, -0.70, 0.95), (x, -3, 0.2), 0.62, 60, 0.46)
    g.visible_camera = False
    K.keyv(g.data, 'energy', [(f, 110 * v) for f, v in lv], interp='CONSTANT')
    return g


# ================================================================ intro: a screen in the dark
@shot('i1', 0, 1.6, ev=0.2, vig=0.3)
def i1(s):
    tv = crt_scene(s)
    K.world(0.0)
    # the tube glows: a card of light just in front of the glass, plus what it throws on the floor
    screen(s, tv, 3)
    K.spot('edge', (3.5, 3.5, 3.0), (0, 0, 0.9), 1500, 30)
    K.spot('edge2', (-4.5, 2.6, 2.2), (0, 0, 0.9), 900, 30)
    return ins((-0.05, 0, 0.85), (0.5, -3.9, 0.6), (0.22, -2.5, 0.85), 50, 2.8)


@shot('i2', 1.6, 3.5, ev=0.35, mix='green')
def i2(s):
    a = K.Actor('pepe', 'pepe')
    a.play('idle', s.f0, s.f1)
    g = K.area('tube', (0.25, -1.3, 0.55), (0, 0, 1.15), 0.5, 26, 0.4)
    flicker(g, s.f0, s.f1, 30, 5, 0.35)
    K.spot('rim', (2.2, 3.2, 2.6), (0, 0, 1.2), 420, 20, radius=0.02)
    return cu('pepe', 'ECU', 8, 85, 2.0, 'center', scale=2.5, amount=0.14, nosolve=True)


# ================================================================ first chorus, no drums
def basement_stairs(s, z_top=3.4, n=13):
    m = K.mat('stairs', 0.10, 0.75, bump=0.3)
    w = K.mat('bwall', 0.16, 0.9, bump=0.5, bscale=5)
    run, rise = 0.36, z_top / n
    for i in range(n):
        K.box('step', (1.7, run + 0.03, 0.06), (0, i * run, (i + 1) * rise - 0.03), m, bevel=0.008)
    top = n * run
    K.box('landing', (1.7, 3, 0.1), (0, top + 1.45, z_top - 0.05), m)
    for sx in (-1, 1):
        K.box('swall', (0.12, 14, 9), (sx * 0.95, 1.0, 3), w)
    K.box('hdr', (1.9, 0.12, 4), (0, top + 0.9, z_top + 2.35 + 2.0), w)
    for sx in (-1, 1):
        K.box('jamb', (0.42, 0.14, 2.4), (sx * 0.74, top + 0.9, z_top + 1.2), w)
    return top, rise, run


@shot('c1', 3.5, 5.25, ev=0.1, vig=0.3)
def c1(s):
    top, rise, run = basement_stairs(s)
    a = K.Actor('pepe', 'pepe')
    a.play('walk', s.f0, s.f1, beats=2)
    # climbs two steps a beat into the light
    for k in range(0, 9):
        f = fbar(s.b0) + k * K.BEAT * K.FPS
        i = 3 + k * 1.0
        a.key(f, (0, i * run, (i + 1) * rise), 0)
    K.floor(K.wet('concrete_wet', 0.03, 0.62, 0.6))
    K.box('white', (3, 0.05, 4), (0, top + 3.2, 5), K.emis('door_w', 2.2))
    K.area('door', (0, top + 2.6, 4.9), (0, 0, 0.6), 1.0, 900, 2.0)
    return ins((0, 3.0, 2.9), (0.0, -4.4, 0.75), (0.0, -3.3, 1.0), 35, 5.6)


def title(s, dark=False, scale=1.0, sweep=True):
    m = K.mat('letters', 0.02 if dark else 0.82, 0.45, spec=0.4)
    t1 = K.text('t1', 'MEME', (0, 0, 0.80), 2.05, m, extrude=0.22)
    t2 = K.text('t2', 'ROYALE', (0, 0, -0.80), 2.05, m, extrude=0.22)
    for t in (t1, t2):
        t.data.bevel_depth = 0.012
        t.pass_index = 0
    return t1, t2


@shot('t1', 5.25, 6.1, ev=0.2)
def t1(s):
    title(s)
    k = K.spot('rake', (-9, -1.6, 0.6), (0, -0.2, 0.2), 5200, 45)
    K.keyv(k, 'location', [(s.f0, (-9, -0.7, 0.5)), (s.f1, (-6.5, -4.5, 2.5))], interp='LINEAR')
    c = k.constraints.new('TRACK_TO')
    c.target, c.track_axis, c.up_axis = K.empty('tt'), 'TRACK_NEGATIVE_Z', 'UP_Y'
    k.rotation_euler = (0, 0, 0)
    k.data.spot_size = R(62)
    K.spot('rim', (7, 4, 3.5), (0, 0, 0.2), 2600, 45)
    return ins((0, 0, 0), (0, -9.0, -0.15), (0, -8.3, -0.15), 50, 8)


@shot('c2', 6.1, 7.15, ev=0.1, grain=0.02)
def c2(s):
    """Iced: a chain pulled across black."""
    bust = K.ball('bust', 0.42, (0, 0, 0), K.mat('velvet', 0.006, 0.9), 64)
    bust.scale = (1.25, 0.8, 1.0)
    m = K.pave('pave', 1.0, 210)
    import bmesh  # noqa
    n = 34
    for i in range(n):
        u = i / (n - 1) * 2 - 1
        x = u * 0.52
        z = 0.30 - 0.42 * (1 - abs(u) ** 2.2)
        hit = 0.8 * 0.42 * math.sqrt(max(0.02, 1 - (x / 0.525) ** 2 - (z / 0.42) ** 2)) if (x / 0.525) ** 2 + (z / 0.42) ** 2 < 0.98 else 0.05
        t = K.torus('lk', 0.034, 0.013, (x, -hit - 0.012, z), m, (90, 30 if i % 2 else -30, DEG(math.atan2(0, 1))), 40, 14)
        t.rotation_euler = (R(90 + 22 * (1 if i % 2 else -1)), R(-55 * u * abs(u)), 0)
        t.scale = (1.25, 1, 1)
    p = K.coin('pend', 0.13, (0, -0.352, -0.27), m, (90, 0, 0))
    p.rotation_euler = (R(90), R(0), R(0))
    K.keyv(p, 'rotation_euler', [(s.f0, (R(90), R(-14), R(-16))), (s.f1, (R(90), R(10), R(14)))])
    K.spot('k', (-2.4, -2.2, 1.6), (0, 0, 0), 160, 30)
    K.spot('r', (2.6, 0.5, 1.2), (0, 0, 0), 160, 30)
    return ins((-0.16, -0.3, -0.04), (-0.35, -1.5, 0.12), (0.22, -1.38, 0.0), 85, 3.2, look1=(0.03, -0.3, -0.2))


LINE = [('pepe', 0, 0), ('giga', -1.15, 0.55), ('whale', 1.25, 0.6), ('troll', -2.1, 1.15), ('baton', 2.35, 1.2), ('cate', -3.1, 1.8),
        ('slerf', 3.5, 1.9), ('thisisfine', -0.6, 1.75), ('goat', 0.75, 1.9), ('lmao', -1.75, 2.5), ('toshi', 1.95, 2.6), ('walter', -4.0, 2.7),
        ('triplet', 4.5, 2.8)]
CHAINED = {'pepe': (0.24, 0.022), 'giga': (0.22, 0.017), 'whale': (0.22, 0.024), 'troll': (0.2, 0.014), 'baton': (0.2, 0.015),
           'cate': (0.2, 0.017), 'thisisfine': (0.18, 0.015), 'goat': (0.2, 0.018), 'lmao': (0.2, 0.014), 'walter': (0.18, 0.015),
           'toshi': (0.2, 0.015), 'zcat': (0.2, 0.017), 'bonk': (0.2, 0.014), 'ket': (0.2, 0.016), 'chillguy': (0.2, 0.017),
           'apu': (0.2, 0.017), 'swordcat': (0.2, 0.015), 'triplet': (0.2, 0.015), 'pudgy': (0.2, 0.02), 'slerf': (0.22, 0.02)}


def crew(s, line, clip='walk', beats=2, chains=5, spread=1.0, amp=0.7, dark=False, origin=(0, 0, 0), stagger=False):
    A = K.cast([(f'{u}{i}' if i and u == line[0][0] else u, u, (x * spread + origin[0], y * spread + origin[1], origin[2])) for i, (u, x, y) in enumerate(line)])
    for i, a in enumerate(A):
        a.play(clip, s.f0, s.f1, beats=beats, at=0.5 * (i % 2) if stagger else 0)
    bpy.context.scene.frame_set(s.f0)
    m = K.pave('pave_d', dark=True) if dark else K.pave()
    for a in A[:chains]:
        if a.uid in CHAINED:
            d, r = CHAINED[a.uid]
            K.chain(a, drop=d, link_r=r, m=m)
    for i, a in enumerate(A):
        a.groove(s.f0, s.f1, amp, i)
    return A


def march(s, A, speed=1.3):
    """Walk forward (-Y) in step: 1.3 m/s matches the clip's stride at two beats a cycle."""
    for a in A:
        p = Vector(a.root.location)
        d = speed * (s.f1 - s.f0 + 2) / K.FPS
        a.key(s.f0 - 1, p, interp='LINEAR')
        a.key(s.f1 + 1, p + Vector((0, -d, 0)), interp='LINEAR')


@shot('c3', 7.15, 8.0, ev=0.0)
def c3(s):
    """The platoon as outlines only, waiting for the drums."""
    crew(s, LINE[:11], 'idle', None, 0, 1.0, 0)
    K.floor(K.wet())
    b = K.area('back', (0, 11, 4.6), (0, 0, 1.2), 9, 5200, 0.8)
    K.keyv(b.data, 'energy', [(s.f0, 0), (s.f1 - 6, 5600)])
    for x in (-1, 1):
        q = K.spot('kick', (x * 9, 5, 3.4), (0, 1, 1.2), 0, 60)
        K.keyv(q.data, 'energy', [(s.f0, 0), (s.f1 - 6, 7000)])
    return cu('pepe', 'WS', 0, 35, 5.6, 'center', -5, 'push', 0.1, nosolve=True)


# ================================================================ chorus: the hook images
def stairway(s, step0, moon_r=17.0, moon_y=70.0, white=False, climbs=6, moon_x=None, moon_z=None, tread=0.95, rise=0.42, n=30, moon_e=1.7, off=None, lens=40):
    """Pepe climbs candlesticks to the moon. step0 = the step he starts on (higher in every chorus)."""
    rd = random.Random(8)
    lit = K.mat('cs_dark', 0.02, 0.4) if white else K.mat('cs', 0.62, 0.4)
    for i in range(n):
        top = (i + 1) * rise
        w = 0.5 + 0.0 * i
        up = rd.uniform(0.25, 0.55) if abs(i) else 0.4
        b = K.box('cs', (0.70, 0.9, 7.0), (i * tread, 0, top - 3.5), lit, bevel=0.02)
        k = K.box('cw', (0.07, 0.07, 1.1 + up), (i * tread, 0.62, top - 0.2 + (1.1 + up) / 2), lit)
        for o in (b, k):
            o['cine_ignore'] = 1
    a = K.Actor('pepe', 'pepe', heading=90)
    a.play('walk', s.f0, s.f1, beats=2)
    f0b = round((s.b0 * 4)) / 4
    for k in range(-1, climbs + 3):
        f = fbar(f0b) + k * K.BEAT * K.FPS
        i = step0 + k
        a.key(f, (i * tread, 0, (i + 1) * rise), 90)
        a.key(f + K.BEAT * K.FPS * 0.45, ((i + 0.55) * tread, 0, (i + 1) * rise + rise * 1.12), 90)
    at = Vector(((step0 + 2.2) * tread, 0, (step0 + 3) * rise))
    mx = at.x + 1.6 if moon_x is None else at.x + moon_x
    mz = at.z + 4.0 if moon_z is None else at.z + moon_z
    if off:                                          # track beside him, with the moon hung on the line lens -> Pepe
        nb = (s.b1 - s.b0) * 4
        p0 = Vector((step0 * tread, 0, (step0 + 1) * rise + 0.9))
        p1 = p0 + Vector((nb * tread, 0, nb * rise))
        o0, o1 = Vector(off[0]), Vector(off[1])
        c0, c1 = p0 + o0, p1 + o1
        cm, pm = (c0 + c1) / 2, (p0 + p1) / 2
        q = cm + (pm - cm) * ((moon_y - cm.y) / (pm.y - cm.y))
        mx, mz = q.x, q.z + 1.0
        at = dict(p0=p0, p1=p1, mid=pm, cam=ins(tuple(p0), tuple(c0), tuple(c1), lens, 5.6, look1=tuple(p1), ease='linear'))
    K.globe('moon', (mx, moon_y, mz), moon_r, MOON, emit=None if white else moon_e, spin=0)
    return a, at


@shot('d1', 8.0, 9.4, ev=0.0, vig=0.12)
def d1(s):
    a, at = stairway(s, 1, off=((0.6, -13, -1.6), (0.2, -11.5, -1.1)))
    climb_light(at)
    return at['cam']


def climb_light(at):
    m = at['mid']
    K.stars(0.8)
    K.spot('edge', m + Vector((-8, 14, 7)), m, 9000, 70, 0.8)
    K.spot('edge2', m + Vector((9, 12, 6)), m, 7000, 70, 0.8)
    K.sun((0.5, 0.75, -0.35), 0.10)


def shout(s, uids, side=1, key=-60, white=False, clip='idle', lens=28, angle=-10, dark=False, bearing=0, amount=0.1):
    """The crew answers the hook: a tight wedge, low lens, bouncing on the beat."""
    P = [(0, 0), (-0.95, 0.55), (0.95, 0.55), (-1.75, 1.2), (1.75, 1.2), (-0.35, 1.5), (0.6, 1.7)]
    A = crew(s, [(u, p[0], p[1]) for u, p in zip(uids, P)], clip, None, 3, 1.0, 1.9, dark)
    return A


@shot('d2', 9.4, 10.1, ev=0.35, mix='pan')
def d2(s):
    shout(s, ['pepe', 'giga', 'whale', 'cate', 'baton', 'troll', 'goat'])
    K.floor(K.wet())
    K.noir((0, 0.4, 1.2), (-62, 38), (155, 32), 2.6, 10, 8, cone=40)
    return cu('pepe', 'MS', 0, 28, 4.0, 'center', -9, 'push', 0.12, nosolve=True)


@shot('d3', 10.1, 11.45, ev=0.0, mb=True)
def d3(s):
    A = crew(s, LINE, 'walk', 2, 6, 1.05, 0.6)
    march(s, A)
    K.floor(K.wet())
    K.area('back', (0, 15, 5), (0, 2, 0.6), 7, 5200, 1.0)
    K.spot('k', (-9, -6, 6), (0, 0, 1), 7000, 45, radius=0.04)
    return cu('pepe', 'WS', 0, 32, 5.6, 'center', -5, 'pull', 0.06, nosolve=True)


@shot('d3b', 11.45, 12.05, ev=0.35, mix='red')
def d3b(s):
    A = crew(s, [('giga', 0, 0), ('troll', -0.95, 0.75), ('baton', 1.0, 0.8)], 'walk', 2, 3, 1.0, 0.7)
    march(s, A)
    K.spot('k', (-5, -4.6, 3.4), (0, -0.5, 1.4), 2600, 30)
    K.spot('r', (4, 5, 3), (0, -0.3, 1.4), 2600, 30)
    return cu('giga', 'MCU', 18, 50, 2.8, 'center', -8, 'static', 0, nosolve=True)


def small_room(s, w=4.2, d=4.6, h=2.35, g=0.34):
    """A plain room far too small for its guest."""
    m, f = K.mat('plaster', g, 0.9, bump=0.12, bscale=3), K.mat('boards', g * 0.35, 0.35)
    K.box('fl', (w, d, 0.1), (0, 0, -0.05), f)
    K.box('ce', (w, d, 0.1), (0, 0, h + 0.05), m)
    K.box('bk', (w, 0.1, h), (0, d / 2, h / 2), m)
    for sx in (-1, 1):
        K.box('sd', (0.1, d, h), (sx * w / 2, 0, h / 2), m)
        K.box('sk', (0.03, d, 0.12), (sx * (w / 2 - 0.06), 0, 0.06), f)
    K.box('skb', (w, 0.03, 0.12), (0, d / 2 - 0.06, 0.06), f)
    return m


@shot('d4', 12.05, 13.3, ev=0.35)
def d4(s):
    """Ain't no elephant: the whale fills the room; everybody else is flat against the walls."""
    small_room(s)
    bpy.context.scene.frame_set(s.f0)
    A = K.cast([('whale', 'whale', (0, 0.9, 0), 180, 1.36), ('bonk', 'bonk', (-1.62, 0.35, 0), 150, 0.8), ('zcat', 'zcat', (1.62, 0.4, 0), 210, 0.8),
                ('pnut', 'pnut', (1.45, -0.5, 0), 215, 0.6)])
    for a in A:
        a.play('idle', s.f0, s.f1)
    bpy.context.scene.frame_set(s.f0)
    K.chain(A[0], drop=0.22, link_r=0.024)
    A[0].groove(s.f0, s.f1, 0.5)
    bulb = K.ball('bulb', 0.05, (0.35, -0.75, 2.05), K.emis('bulb', 14))
    K.cyl('cord', 0.006, 0.3, (0.35, -0.75, 2.22), K.mat('blk', 0.01))
    bulb.visible_shadow = False
    b = K.point('bl', (0.35, -0.75, 2.0), 150, 0.03)
    for o in (bulb, b):
        K.keyv(o, 'location', [(s.f0 + i * 8, (0.35 + 0.22 * math.sin(i * 1.1), -0.75, 2.04)) for i in range(8)])
    return ins((0, 0.6, 1.12), (0, -4.6, 1.05), (0, -4.1, 1.05), 28, 6.3)


@shot('d5', 13.3, 14.05, ev=0.45)
def d5(s):
    a = K.Actor('whale', 'whale')
    a.play('idle', s.f0, s.f1)
    bpy.context.scene.frame_set(s.f0)
    K.chain(a, drop=0.22, link_r=0.024)
    a.groove(s.f0, s.f1, 0.8)
    K.noir((0, 0, 1.3), (-70, 30), (140, 25), 1.5, 8)
    return cu('whale', 'MCU', 22, 65, 2.4, 'left', -8, 'push', 0.12)


def candle_circle(s, h=0.45, strength=5.0, n=8, r=1.65, grow=1.25):
    """The crew in a ring around a small burning candlestick on the floor, lit only by it."""
    U = ['pepe', 'giga', 'slerf', 'cate', 'whale', 'thisisfine', 'troll', 'goat']
    S = []
    for i in range(n):
        a = 2 * math.pi * i / n
        S.append((U[i], U[i], (math.sin(a) * r, math.cos(a) * r, 0), DEG(a) + 180))
    A = K.cast(S)
    for a in A:
        a.play('idle', s.f0, s.f1)
        for f in (s.f0,):
            a.lean.rotation_euler = (R(9), 0, 0)
    e = K.emis('gc', strength)
    c = K.candlestick('gc', (0, 0, 0.12), (0.16, 0.16, h), h * 0.35, e, e, 0.1)
    K.keyv(c, 'scale', [(s.f0, (1, 1, 1)), (s.f1, (1, 1, grow))])
    p = K.area('gl', (0, 0, h * 0.7), (0, 0, 3), 0.2, 0.01)
    p.data.energy = 0.01
    L = K.point('gp', (0, 0, h * 0.75 + 0.12), 230 * strength / 5, 0.09)
    c.visible_shadow = False
    for o in K.children(c):
        o.visible_shadow = False
    K.floor(K.wet('stagefloor', 0.05, 0.55, 0.5))
    return A


@shot('d6', 14.05, 15.2, ev=0.3)
def d6(s):
    candle_circle(s)
    return ins((0, 0, 0.55), (2.3, -4.3, 4.6), (1.5, -3.9, 4.1), 32, 5.6)


@shot('d7', 15.2, 16.05, ev=0.55, mix='green')
def d7(s):
    a = K.Actor('pepe', 'pepe')
    a.play('idle', s.f0, s.f1)
    bpy.context.scene.frame_set(s.f0)
    K.chain(a)
    k = K.area('under', (0.0, -0.75, 0.25), (0, 0, 1.2), 0.18, 12, 0.3)
    K.keyv(k.data, 'energy', [(s.f0, 8), (s.f1, 30)])
    K.spot('rim', (-2.5, 3.2, 2.6), (0, 0, 1.2), 300, 20)
    return cu('pepe', 'CU', -12, 75, 2.0, 'center', -6, 'push', 0.12, scale=1.5)


# ================================================================ verse 1: the cards
def ice_mat():
    m = bpy.data.materials.get('ice')
    if m:
        return m
    m = K.mat('ice', 0.95, 0.06, trans=1.0, ior=1.05, bump=0.10, bscale=2.2, coat=1.0)
    return m


def shard(name, loc, r, h, tilt=(0, 0, 0), m=None):
    o = K.cyl(name, r, h, loc, m or ice_mat(), tilt, 6, r2=r * 0.78)
    t = K.cyl(name + 't', r * 0.78, r * 1.7, (0, 0, h / 2 + r * 0.85), m or ice_mat(), (0, 0, 0), 6, r2=0.004)
    t.parent = o
    for q in (o, t):
        for p in q.data.polygons:
            p.use_smooth = False
    return o


@shot('v1', 16.05, 17.2, ev=0.25, mix='ortho')
def v1(s):
    """Cold wallet: the frozen ledger from the Cold Storage arena, side-lit in crystal."""
    w = K.prop('cold', 'co_wallet', (0, 0, 0), -12, height=2.6)
    K.index(w)
    rd = random.Random(4)
    for i in range(16):
        a = rd.uniform(0, 6.28)
        d = rd.uniform(0.95, 1.9)
        shard('sh', (math.cos(a) * d, math.sin(a) * d + 0.3, 0.3), rd.uniform(0.07, 0.17), rd.uniform(0.6, 1.8),
              (rd.uniform(-18, 18), rd.uniform(-18, 18), rd.uniform(0, 90)))
    K.floor(K.wet())
    K.spot('k', (-4.5, -1.2, 3.8), (0, 0, 1.3), 2200, 40)
    K.spot('r', (4.2, 4.0, 2.2), (0, 0, 1.3), 4200, 40)
    for x in (-2.2, 2.2):
        K.area('b', (x, 3.4, 1.4), (0, 0, 1.0), 0.5, 420, 2.6)
    return ins((0, 0, 1.32), (-1.9, -5.6, 0.8), (1.0, -5.5, 1.15), 42, 4)


@shot('v2', 17.2, 18.2, ev=0.3, mix='ortho')
def v2(s):
    """Three seconds, the whole arena stiff: fighters frozen mid-swing in blocks of ice."""
    S = [('swordcat', 'swordcat', (0, 0, 0), 205), ('floki', 'floki', (2.3, 1.1, 0), 160), ('toshi', 'toshi', (-2.3, 1.2, 0), 200), ('walter', 'walter', (4.6, 2.4, 0), 170)]
    A = K.cast(S)
    for a, (c, u) in zip(A, (('attack2', 0.45), ('attack1', 0.5), ('attack3', 0.4), ('run', 0.3))):
        a.play(c, s.f0, s.f1, at=u, hold=True)
        p = a.root.location
        b = K.box('blk', (1.75, 1.5, 2.15), (p.x, p.y, 1.075), ice_mat(), (0, 0, random.Random(p.x).uniform(-9, 9)), bevel=0.05)
        b['cine_ignore'] = 1
        b.pass_index = 1
        b.visible_shadow = False                     # no caustics here: let the light through to the fighter
    K.floor(K.wet())
    K.area('bk', (0.5, 7, 3.6), (0.5, 0, 0.8), 9, 700, 0.5)
    K.spot('k', (-6, -5, 4), (0, 0.5, 1), 7500, 50)
    K.spot('r', (6, 5, 4), (0, 0.5, 1), 6500, 50)
    return ins((-0.3, 0.3, 1.05), (-1.6, -4.4, 1.2), (0.7, -4.2, 1.1), 35, 4.0, look1=(0.9, 0.3, 1.05))


@shot('v3', 18.2, 19.2, ev=0.25)
def v3(s):
    """Diamond hands: the mine's stone fist and its diamond."""
    p = K.prop('mine', 'mi_fist', (0, 0, 0), 20, height=3.2)
    K.index(p)
    K.keyv(p, 'rotation_euler', [(s.f0, (0, 0, R(5))), (s.f1, (0, 0, R(48)))], interp='LINEAR')
    K.floor(K.wet())
    K.spot('k', (-4, -3.2, 5.2), (0, 0, 2.1), 3200, 35)
    K.spot('r', (4.5, 3.0, 2.8), (0, 0, 2.0), 5200, 35)
    K.area('strip', (2.6, -3.6, 3.4), (0, 0, 2.4), 0.25, 90, 2.4)
    return ins((0, 0, 2.05), (-0.4, -5.6, 0.7), (-0.2, -4.6, 1.0), 45, 3.5)


def diamond(name, loc, r, m=None):
    """A brilliant-cut stone, table up."""
    import bmesh
    bm = bmesh.new()
    n = 16
    rings = [(0.56, 0.36), (0.86, 0.17), (1.0, 0.02), (1.0, -0.02), (0.52, -0.42)]
    vs = [[bm.verts.new((math.cos(2 * math.pi * (i + 0.5 * (k % 2)) / n) * q * r, math.sin(2 * math.pi * (i + 0.5 * (k % 2)) / n) * q * r, z * r))
           for i in range(n)] for k, (q, z) in enumerate(rings)]
    bm.faces.new(vs[0])
    for a, b in zip(vs, vs[1:]):
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new((a[i], b[i], b[j], a[j]))
    tip = bm.verts.new((0, 0, -0.86 * r))
    for i in range(n):
        bm.faces.new((vs[-1][i], tip, vs[-1][(i + 1) % n]))
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    o = K.mesh_obj(name, bm, m)
    o.location = loc
    return o


def gem_mat():
    m = K.pave('gem', 0.8, 0.001)                 # one facet = one stone face: reflections come from the cut itself
    m.node_tree.nodes['gain'].inputs[1].default_value = 1.25
    return m


@shot('v4', 19.2, 20.2, ev=0.3)
def v4(s):
    """Holdin' since the dip: Bonk under a diamond twice his size, a single hard top light."""
    a = K.Actor('bonk', 'bonk')
    a.play('win', s.f0, s.f1, at=0.12, hold=True)
    d = diamond('dia', (0, 0.02, 2.42), 1.05, gem_mat())
    d.pass_index = 1
    K.keyv(d, 'rotation_euler', [(s.f0, (R(3), 0, 0)), (s.f1, (R(-2), R(3), R(26)))])
    a.groove(s.f0, s.f1, 0.35)
    K.floor(K.wet())
    K.spot('t', (-2.6, -2.8, 5.2), (0, 0, 1.2), 2400, 30)
    K.spot('r', (3.0, 3.6, 2.4), (0, 0, 1.4), 3000, 40)
    return ins((0, 0, 1.55), (0.9, -5.2, 0.45), (0.6, -4.5, 0.55), 35, 4.0)


@shot('v5', 20.2, 21.2, ev=0.45, mix='green', mb=True)
def v5(s):
    """The magic in the mix: Pepe casts, lit by the orb."""
    a = K.Actor('pepe', 'pepe')
    a.play('attack3', s.f0 + 2, s.f1, speed=0.75)
    bpy.context.scene.frame_set(s.f0)
    K.chain(a)
    o = K.ball('orb', 0.13, (0.0, -0.85, 1.05), K.emis('orb', 6))
    o['cine_ignore'] = 1
    p = K.point('op', (0, -0.85, 1.05), 60, 0.08)
    o.visible_shadow = False
    for q, z in ((o, 1), (p, 1)):
        K.keyv(q, 'location', [(s.f0, (0.25, -0.75, 0.75)), (s.f0 + 16, (0.0, -0.8, 1.25)), (s.f1, (-0.1, -1.25, 1.3))])
    K.keyv(o, 'scale', [(s.f0, (0.2,) * 3), (s.f0 + 18, (0.8,) * 3), (s.f1, (1.5,) * 3)])
    K.keyv(p.data, 'energy', [(s.f0, 6), (s.f0 + 18, 45), (s.f1, 110)])
    K.spot('r', (-2.6, 3.4, 2.8), (0, 0, 1.2), 700, 25)
    rd = random.Random(2)
    e = K.emis('dust', 2.2)
    for i in range(46):
        t = K.ball('d', rd.uniform(0.006, 0.016), (0, 0, 0), e, 8)
        t['cine_ignore'] = 1
        r0, a0, z0, w = rd.uniform(0.35, 1.0), rd.uniform(0, 6.28), rd.uniform(0.3, 2.0), rd.uniform(1.5, 3.5)
        K.curves(t, {'location': [(f, (math.sin(a0 + w * (f - s.f0) / 24) * r0, -0.8 + math.cos(a0 + w * (f - s.f0) / 24) * r0 * 0.7, z0 + 0.25 * (f - s.f0) / 24))
                                  for f in range(s.f0 - 2, s.f1 + 4, 2)]})
    return cu('pepe', 'MS', 26, 45, 2.8, 'left', -7, 'push', 0.1)


@shot('v6', 21.2, 22.2, ev=0.35, mix='red')
def v6(s):
    """Whole team moving slow: one runner, nine exposures, after Marey's motion studies."""
    n = 9
    A = K.cast([(f't{i}', 'triplet', (-3.6 + i * 0.86, 0, 0), 90) for i in range(n)])
    for i, a in enumerate(A):
        u = i / n * 1.4
        act = a.clips['run']
        # each exposure creeps through the stride at a tenth of its speed
        tr = a.arm.animation_data.nla_tracks.new()
        st = tr.strips.new('slow', s.f0 - 60, act)
        L = act.frame_range[1] - act.frame_range[0]
        st.scale, st.repeat = 9.0, 4
        st.frame_start = s.f0 - 60 - (u % 1.0) * L * 9.0
        st.repeat = 6
        st.use_auto_blend = False
        x = a.root.location.x
        a.key(s.f0, (x, 0, 0), interp='LINEAR')
        a.key(s.f1, (x + 0.45, 0, 0), interp='LINEAR')
        K.spot(f'k{i}', (x - 0.6, -5.5, 3.2), (x + 0.3, 0, 0.95), 150 + 1500 * (i / (n - 1)) ** 1.7, 13, 0.6)
        K.spot(f'r{i}', (x + 1.2, 5.0, 3.0), (x + 0.3, 0, 0.95), 200 + 900 * (i / (n - 1)) ** 1.6, 13, 0.6)
    K.floor(K.mat('blackglass', 0.004, 0.12))
    return ins((0.1, 0, 0.9), (0.0, -10.4, 0.9), (0.35, -10.0, 0.9), 45, 5.6)


def doorway(s, w=1.5, h=2.55, y=1.2):
    m = K.mat('nwall', 0.10, 0.85, bump=0.2, bscale=4)
    K.box('wl', (8, 0.3, 6), (-4 - w / 2, y, 3), m)
    K.box('wr', (8, 0.3, 6), (4 + w / 2, y, 3), m)
    K.box('wt', (w, 0.3, 4), (0, y, h + 2), m)
    for sx in (-1, 1):
        K.box('fr', (0.1, 0.4, h), (sx * (w / 2 + 0.03), y, h / 2), K.mat('trim', 0.25, 0.4))
    K.box('frt', (w + 0.16, 0.4, 0.1), (0, y, h + 0.03), K.mat('trim', 0.25, 0.4))


@shot('v7', 22.2, 23.2, ev=0.35, mix='flat')
def v7(s):
    """Giga at the door: he is the door."""
    doorway(s)
    a = K.Actor('giga', 'giga', (0, 0.55, 0), 180, 1.28)
    a.play('idle', s.f0, s.f1)
    bpy.context.scene.frame_set(s.f0)
    K.chain(a, drop=0.22, link_r=0.017)
    K.floor(K.wet())
    K.area('back', (0.3, 6, 3.2), (0, 0, 1.0), 1.6, 2600, 1.6)
    K.spot('k', (-6, -4.4, 6), (0, 0.4, 1.7), 5200, 60, 0.5)
    return cu('giga', 'MLS', -14, 32, 4.0, 'center', -11, 'push', 0.12, nosolve=True, height=1.7 * 1.28)


@shot('v7b', 23.2, 23.62, ev=0.4, mix='flat')
def v7b(s):
    """Jaw like a cliff."""
    a = K.Actor('giga', 'giga')
    a.play('idle', s.f0, s.f1)
    bpy.context.scene.frame_set(s.f0)
    K.chain(a, drop=0.22, link_r=0.017)
    K.spot('k', (4.5, 1.3, 2.3), (0, 0, 1.5), 1500, 14, radius=0.015)
    K.spot('u', (-2.0, 3.6, 1.0), (0, 0, 1.5), 700, 14)
    return cu('giga', 'CU', -82, 85, 2.8, 'center', -14, 'push', 0.06, nosolve=True, scale=1.15)


@shot('v8', 23.62, 24.2, ev=0.35, mb=True)
def v8(s):
    """Push him: three of them do, he looks ahead."""
    G = K.cast([('giga', 'giga', (0.25, 0, 0), 180, 1.2), ('bonk', 'bonk', (-0.72, -0.1, 0), 90, 0.95), ('zcat', 'zcat', (-1.65, 0.1, 0), 90, 0.95),
                ('cate', 'cate', (-2.6, 0.0, 0), 90, 0.95)])
    G[0].play('idle', s.f0, s.f1)
    for a in G[1:]:
        a.play('run', s.f0, s.f1, beats=1)
        a.lean.rotation_euler = (R(10), 0, 0)
    bpy.context.scene.frame_set(s.f0)
    K.chain(G[0], drop=0.22, link_r=0.017)
    K.floor(K.wet())
    K.spot('k', (5, -4.5, 4.2), (-0.4, 0, 1.0), 2800, 35)
    K.spot('r', (-5, 5, 3.2), (-0.4, 0, 1.0), 4200, 35)
    return ins((-0.75, 0, 1.08), (-0.9, -5.6, 0.75), (-0.7, -5.2, 0.75), 38, 4.0)


@shot('v9', 24.2, 25.15, ev=0.35, mb=True)
def v9(s):
    """Baby hippo takes a run."""
    a = K.Actor('moodeng', 'moodeng')
    a.play('run', s.f0, s.f1, beats=1)
    d = 5.2 * (s.f1 - s.f0) / 24
    a.key(s.f0, (0, 0, 0), 180, 'LINEAR')
    a.key(s.f1, (0, -d, 0), 180, 'LINEAR')
    K.floor(K.wet('dirt', 0.03, 0.75, 0.8))
    K.area('back', (0, 8, 3.2), (0, -3, 0.8), 5, 2600, 0.8)
    K.spot('k', (-6, -9, 3.0), (0, -d / 2, 0.8), 5200, 45)
    rd = random.Random(6)
    e = K.mat('clod', 0.4, 1.0)
    for i in range(70):
        q = K.ball('c', rd.uniform(0.012, 0.045), (rd.uniform(-0.7, 0.7), -d * rd.random(), 0.05), e, 6)
        q['cine_ignore'] = 1
        fh = s.f0 + int((s.f1 - s.f0) * (-q.location.y / d))
        q.scale = (0.001,) * 3
        q.keyframe_insert('scale', frame=fh - 1)
        q.scale = (1,) * 3
        q.keyframe_insert('scale', frame=fh)
        sc_ = q.animation_data.action
        K.ballistic(q, fh, (rd.uniform(-1.4, 1.4), rd.uniform(-1.0, 1.5), rd.uniform(1.2, 3.6)), (3, 4, 5), s.f1, ground=0.02)
        fc = [q.animation_data.action.fcurves.new('scale', index=k) for k in range(3)]
        for c in fc:
            c.keyframe_points.insert(fh - 1, 0.0).interpolation = 'CONSTANT'
            c.keyframe_points.insert(fh, 1.0)
    return cu('moodeng', 'MS', 9, 30, 2.8, 'center', -10, 'pull', -0.22, nosolve=True, scale=2.3)


@shot('v10', 25.15, 26.2, ev=0.25, mb=True, mix='flat')
def v10(s):
    """...and splits the whole tower like a truck full of bricks."""
    B = K.brick_tower('br', (0, 0, 0), 1.05, 19, 14)
    a = K.Actor('moodeng', 'moodeng', heading=90)
    a.play('run', s.f0, s.f1, beats=1)
    v = 7.5
    fh = s.f0 + 9
    a.key(s.f0, (-1.1 - v * 9 / 24 - 0.9, 0, 0), 90, 'LINEAR')
    a.key(s.f1, (-2.0 + v * 0.75 * (s.f1 - fh) / 24, 0, 0), 90, 'LINEAR')
    rd = random.Random(3)
    for o in B:
        p = o.location
        near = math.exp(-((p.z - 0.8) / 1.0) ** 2)
        d = int(max(0, (p.z - 1.0) * 2.6 + (p.x + 1.0) * 2.2 + rd.uniform(0, 1.6)))
        vx = 6.2 * near * rd.uniform(0.6, 1.25) + 0.6 + p.z * 0.2
        K.ballistic(o, fh + d, (vx, p.y * 2.2 * (0.4 + near) + rd.uniform(-0.7, 0.7), rd.uniform(0.2, 2.6) * (0.3 + near)),
                    [rd.uniform(-7, 7) for _ in range(3)], s.f1, ground=0.1, slow=0.8)
    K.floor(K.wet())
    K.spot('k', (-8, -5, 7), (0.6, 0, 1.6), 9000, 40)
    K.spot('r', (7, 7, 4), (0.6, 0, 1.8), 14000, 45)
    return ins((0.5, 0, 1.95), (0.9, -9.4, 0.8), (1.5, -8.9, 0.9), 32, 5.6)


@shot('v11', 26.2, 27.2, ev=0.1, mb=True)
def v11(s):
    """Airdrop: it rains gold on the crew, backlit."""
    A = crew(s, [('pepe', 0, 0), ('whale', 1.3, 0.8), ('cate', -1.25, 0.8), ('goat', -2.6, 1.7), ('slerf', 2.8, 1.8)], 'emote', None, 3, 1.0, 1.0)
    me = K.coin_mesh(0.10)
    K.fall(230, me, ((-5, 5), (-2.6, 4.5), (0, 6)), s.f0, s.f1, 4.6)
    K.floor(K.wet())
    K.area('back', (0, 9, 6), (0, 0, 1.4), 7, 4200, 1.6)
    K.spot('k', (-6, -6, 6), (0, 0.5, 1.2), 3600, 45)
    return cu('pepe', 'MLS', 0, 35, 2.8, 'center', -10, 'push', 0.1, nosolve=True)


@shot('v12', 27.2, 28.2, ev=0.3)
def v12(s):
    """The only time you hate getting rich: Wojak up to his neck in it."""
    me = K.coin_mesh(0.10)
    a = K.Actor('wojak', 'wojak', (0, 0, -0.30))
    a.play('idle', s.f0, s.f1, speed=0.6)
    K.pile(me, (0, 0.12), 2.3, 1.02, 900)
    K.fall(34, me, ((-0.9, 0.9), (-0.6, 0.6), (0.9, 5)), s.f0, s.f1, 5.0, 7)
    K.floor(K.wet())
    K.spot('t', (-1.6, -2.4, 5.6), (0, 0, 1.0), 2600, 34)
    K.spot('r', (3.5, 3.5, 2.6), (0, 0, 1.0), 2200, 34)
    return ins((0, 0, 0.98), (0.5, -3.9, 1.25), (0.35, -3.2, 1.2), 45, 2.8)


def fire_room(s, tight=False):
    m, f = K.mat('fwall', 0.05, 0.9, bump=0.15), K.mat('fboards', 0.03, 0.4)
    K.box('fl', (6, 5, 0.1), (0, 0.5, -0.05), f)
    K.box('bk', (6, 0.1, 3.4), (0, 2.4, 1.7), m)
    for sx in (-1, 1):
        K.box('sd', (0.1, 5, 3.4), (sx * 3, 0.5, 1.7), m)
    # table, chair, mug
    w = K.mat('wood', 0.22, 0.5)
    K.box('tt', (1.25, 0.75, 0.05), (0.72, -0.42, 0.80), w, bevel=0.01)
    for x in (0.2, 1.25):
        for y in (-0.7, -0.12):
            K.box('tl', (0.05, 0.05, 0.78), (x, y, 0.39), w)
    K.box('cs', (0.55, 0.5, 0.05), (0, 0.12, 0.50), w)
    K.box('cb', (0.55, 0.05, 1.0), (0, 0.40, 0.75), w)
    cup = K.cyl('mug', 0.075, 0.15, (0.52, -0.5, 0.90), K.mat('mug', 0.8, 0.3))
    a = K.Actor('thisisfine', 'thisisfine', (0, 0, 0.0), 178)
    a.play('idle', s.f0, s.f1, speed=0.8)
    a.groove(s.f0, s.f1, 0.45)
    rd = random.Random(5)
    n = 0
    for x in [-2.7, -2.1, -1.5, -0.9, 0.9, 1.5, 2.1, 2.7, -0.2, 0.4]:
        K.flame(f'fl{n}', (x, 2.2 - 0.25 * (n % 2), 0), rd.uniform(1.0, 1.5), rd.uniform(1.5, 3.0), s.f0, s.f1, rd.uniform(0, 9), 7.0)
        n += 1
    for sx in (-1, 1):
        for y in (0.0, 0.8, 1.5):
            K.flame(f'fs{n}', (sx * 2.85, y, 0), 1.2, rd.uniform(1.3, 2.5), s.f0, s.f1, rd.uniform(0, 9), 6.0, 90)
            n += 1
    for i, (x, y) in enumerate(((-2.2, 1.7), (2.2, 1.7), (0.1, 1.9))):
        p = K.point(f'fp{i}', (x, y, 0.9), 200, 0.12)
        flicker(p, s.f0, s.f1, 120, i, 0.55)
    return a


@shot('v13', 28.2, 29.15, ev=0.1, mix='red')
def v13(s):
    fire_room(s)
    K.spot('k', (-2.4, -4.5, 3.2), (0, 0, 1.0), 900, 22)
    return ins((0.15, 0, 1.15), (0.25, -5.6, 1.15), (0.2, -4.8, 1.15), 32, 5.6)


@shot('v14', 29.15, 30.2, ev=0.25, mix='red')
def v14(s):
    a = fire_room(s)
    bpy.context.scene.frame_set(s.f0)
    K.chain(a, drop=0.18, link_r=0.015)
    for i in range(5):                           # the flames climb in front of him, up the 'fit
        q = K.flame(f'ff{i}', (-1.0 + 0.5 * i, -0.75 - 0.05 * (i % 2), -0.9), 0.9, 1.5, s.f0, s.f1, i * 3.1, 5.0)
        K.keyv(q, 'location', [(s.f0, (-1.0 + 0.5 * i, -0.75, -0.75)), (s.f1, (-1.0 + 0.5 * i, -0.75, 0.05))])
    p = K.point('low', (0.1, -1.1, 0.4), 24, 0.1)
    flicker(p, s.f0, s.f1, 34, 11, 0.5)
    return cu('thisisfine', 'MCU', -10, 60, 2.2, 'center', -4, 'push', 0.14, nosolve=True)


@shot('v15', 30.2, 31.25, ev=0.4)
def v15(s):
    """Slerf asleep in the back of the whip; street lamps sweep over him."""
    leather = K.mat('leather', 0.035, 0.32, bump=0.1, bscale=40)
    for i in range(7):
        K.box('bb', (0.36, 0.34, 1.05), (-1.14 + 0.38 * i, 0.62, 0.95), leather, (-10, 0, 0), bevel=0.06)
        K.box('bs', (0.36, 0.95, 0.24), (-1.14 + 0.38 * i, 0.05, 0.36), leather, bevel=0.06)
    dk = K.mat('trimdk', 0.015, 0.5)
    K.box('roof', (3.2, 3.2, 0.08), (0, -0.2, 2.02), dk)
    for sx in (-1, 1):
        K.box('door', (0.12, 3.0, 1.15), (sx * 1.45, -0.2, 0.55), dk, bevel=0.03)
        K.box('pil', (0.14, 0.22, 1.1), (sx * 1.42, 0.75, 1.6), dk)
    K.box('shelf', (3, 0.7, 0.05), (0, 1.15, 1.45), dk)
    a = K.Actor('slerf', 'slerf', (0.15, 0.22, 0.02), 176, 0.92)
    a.play('idle', s.f0, s.f1, speed=0.5)
    a.lean.rotation_euler = (R(-9), R(-7), 0)
    bpy.context.scene.frame_set(s.f0)
    K.chain(a, drop=0.22, link_r=0.02)
    for i in range(4):
        l = K.spot(f'lamp{i}', (5, 0, 3.6), (0, 0, 1.1), 0, 40, radius=0.05)
        c = s.f0 + 6 + i * 12
        K.keyv(l, 'location', [(c - 9, (4.8, -4.2, 3.0)), (c + 9, (3.2, 4.6, 3.0))], interp='LINEAR')
        K.keyv(l.data, 'energy', [(c - 9, 0), (c - 5, 2200), (c + 4, 2200), (c + 9, 0)])
        q = l.constraints.new('TRACK_TO')
        q.target = a.root
        q.track_axis, q.up_axis = 'TRACK_NEGATIVE_Z', 'UP_Y'
        l.rotation_euler = (0, 0, 0)
    a.root.location.z = 0.02
    K.spot('dash', (-1.9, -3.4, 1.3), (0, 0, 1.1), 90, 40)
    return cu('slerf', 'MCU', -8, 40, 2.4, 'center', 2, 'push', 0.08, nosolve=True, scale=1.55)


@shot('v16', 31.25, 32.1, ev=0.25, mb=True)
def v16(s):
    """Wake him up and the whole block flips."""
    a = K.Actor('slerf', 'slerf', (0, 0, 0), 180, 1.35)
    fh = s.f0 + 11
    a.play('attack1', s.f0 - 6, s.f1, speed=1.2)
    a.key(s.f0, (0, 0, 1.5), 180)
    a.key(fh, (0, 0, 0), 180, 'CONSTANT')
    a.root.animation_data.action.fcurves[2].keyframe_points[0].interpolation = 'QUAD'
    rd = random.Random(12)
    P = [('parking', 'car_red', (-3.4, 1.4), 1.5), ('parking', 'car_teal', (3.5, 1.9), 1.5), ('parking', 'hydrant', (-1.7, 0.2), 0.9), ('parking', 'cones', (1.8, 0.0), 0.7),
         ('parking', 'lamp_post', (-5.4, 3.4), 4.6), ('plaza', 'vending', (5.2, 3.6), 2.1), ('backyard', 'gnome', (2.6, -0.5), 1.0), ('parking', 'cart', (-2.6, -0.5), 1.0),
         ('parking', 'parking_sign', (0.9, 2.8), 2.4), ('plaza', 'atm', (-1.3, 3.0), 2.2)]
    for ar, n, (x, y), h in P:
        o = K.prop(ar, n, (x, y, 0), rd.uniform(0, 360), height=h)
        dist = math.hypot(x, y)
        K.ballistic(o, fh + int(dist * 0.9), (x * 0.45, y * 0.3, 9.6 - dist * 0.5), [rd.uniform(-2.6, 2.6) for _ in range(3)], s.f1, slow=0.62)
    chunk = K.mat('chunk', 0.32, 0.9, bump=0.4)
    for i in range(90):
        r, t = 0.6 + 3.8 * rd.random(), rd.uniform(0, 6.28)
        o = K.box('ck', (rd.uniform(0.08, 0.4), rd.uniform(0.08, 0.35), 0.1), (math.cos(t) * r, math.sin(t) * r, -0.06), chunk, (0, 0, DEG(t)))
        K.ballistic(o, fh + int(r * 1.2), (math.cos(t) * 1.6, math.sin(t) * 1.6, rd.uniform(2.0, 6.0)), [rd.uniform(-6, 6) for _ in range(3)], s.f1, slow=0.7, ground=0.04)
    K.floor(K.wet())
    K.area('back', (0, 11, 4.5), (0, 0, 1.6), 9, 6500, 1.6)
    K.spot('k', (-7, -7, 6), (0, 0, 1.4), 7500, 50)
    return ins((0, 0, 1.75), (0.5, -8.6, 0.55), (0.4, -8.0, 0.7), 26, 5.6)
