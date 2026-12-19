"""Clinic, Corpus Christi, March 2024, in a thunderstorm (it was not; this film is unnecessarily dramatic).
The doctor walks in; "ALS." gets a triple dramatic zoom with lightning; Zach's deadpan; the lying-down joke."""
import math
import random

import bpy
from mathutils import Vector

import common as C
import f2motion as M

ZX, DX, Y = -0.45, 0.62, 0.4


def build():
    C.world_color((0.55, 0.62, 0.75), 0.08)
    wall = C.mat('clinic_wall', (0.70, 0.76, 0.80), 0.8)
    floor = C.mat('clinic_floor', (0.55, 0.56, 0.55), 0.35)
    C.room('clinic', 6.0, 6.0, 2.9, wall, floor, C.mat('clinic_ceil', (0.9, 0.9, 0.9), 0.9))
    stripe = C.mat('clinic_stripe', (0.15, 0.38, 0.55), 0.6)
    C.box('chair_rail', (6.0, 0.02, 0.08), (0, 2.985, 0.95), stripe)
    C.box('chair_rail_e', (0.02, 6.0, 0.08), (2.985, 0, 0.95), stripe)
    sh = {s['id']: s for s in C.shots_for('clinic')}
    # storm window: dark blue-grey, lightning flashes on the zooms
    win = C.mat('window_storm', emit=(0.35, 0.42, 0.55), emit_strength=0.5)
    C.plane('window', 1.6, 1.2, (2.98, 1.4, 1.55), win, rot=(90, 0, -90))
    blind = C.mat('blind', (0.92, 0.92, 0.9), 0.5)
    for i in range(14):
        C.box(f'slat{i}', (0.012, 1.66, 0.045), (2.94, 1.4, 1.0 + i * 0.085), blind)
    bolt = C.area('lightning', (2.7, 1.4, 1.6), (0, 0.5, 1.0), 1.6, 0.0, (0.75, 0.85, 1.0), size_y=1.2)
    flashes = [sh['c1']['f0'] + 20, sh['c1']['f0'] + 25, sh['c3']['f0'], sh['c4']['f0'], sh['c5']['f0'], sh['c6']['f0'] + 3]
    ws = win.node_tree.nodes['Principled BSDF'].inputs['Emission Strength']
    for f in [1] + flashes:
        pairs = ((f - 1, 0.5, 0), (f, 14, 2400), (f + 1, 3, 500), (f + 2, 10, 1800), (f + 4, 0.5, 0)) if f > 1 else ((1, 0.5, 0),)
        for ff, w, e in pairs:
            ws.default_value = w
            ws.keyframe_insert('default_value', frame=ff)
            bolt.data.energy = e
            bolt.data.keyframe_insert('energy', frame=ff)
    # rain streaks running down the glass
    rnd = random.Random(3)
    rain = C.mat('rain', (0.8, 0.85, 0.9), 0.05, emit=(0.6, 0.7, 0.85), emit_strength=0.6)
    for i in range(36):
        y, z0 = 1.4 + rnd.uniform(-0.75, 0.75), rnd.uniform(1.0, 2.1)
        o = C.box(f'rain{i}', (0.004, 0.006, rnd.uniform(0.05, 0.14)), (2.965, y, z0), rain)
        sp = rnd.uniform(0.012, 0.026)                    # metres per frame
        per = int(1.1 / sp)
        fo = rnd.randint(0, per)
        o.location.z = 2.1
        o.keyframe_insert('location', index=2, frame=fo)
        o.location.z = 1.0
        o.keyframe_insert('location', index=2, frame=fo + per)
        fc = o.animation_data.action.fcurves.find('location', index=2)
        for k in fc.keyframe_points:
            k.interpolation = 'LINEAR'
        fc.modifiers.new('CYCLES')
    for x in (-1.2, 1.2):
        C.area(f'panel{x}', (x, 0.5, 2.85), (x, 0.5, 0), 1.2, 28.0, (0.95, 0.97, 1.0), size_y=0.6)
        C.box(f'panel_frame{x}', (1.24, 0.64, 0.02), (x, 0.5, 2.89), C.mat('panel_lens', emit=(1, 1, 1), emit_strength=1.4))
    exam = C.mat('exam_vinyl', (0.12, 0.28, 0.40), 0.45)
    C.box('exam_bed', (1.9, 0.7, 0.12), (-1.3, 2.45, 0.78), exam, bevel=0.03)
    C.box('exam_paper', (1.5, 0.5, 0.005), (-1.3, 2.45, 0.845), C.mat('exam_paper', (0.95, 0.95, 0.93), 0.9))
    cab = C.mat('cabinet', (0.88, 0.88, 0.86), 0.5)
    C.box('exam_base', (1.6, 0.6, 0.72), (-1.3, 2.45, 0.36), cab, bevel=0.02)
    C.box('counter', (1.6, 0.6, 0.9), (1.6, 2.65, 0.45), cab, bevel=0.01)
    C.box('countertop', (1.64, 0.64, 0.04), (1.6, 2.65, 0.92), C.mat('counter_top', (0.25, 0.27, 0.3), 0.3))
    C.box('cupboard', (1.6, 0.35, 0.7), (1.6, 2.8, 1.95), cab, bevel=0.01)
    C.plane('poster', 0.6, 0.85, (-0.1, 2.985, 1.7), C.mat('poster', image=f'{C.TEX}/brain_poster.png', rough=0.6),
            rot=(90, 0, 0))
    C.box('door', (1.0, 0.06, 2.1), (DX, -2.99, 1.05), C.mat('door', (0.55, 0.42, 0.3), 0.6), bevel=0.01)
    try:
        C.ph('potted_plant_02', (-2.5, 2.4, 0), scale=1.0)
    except Exception as e:
        print('plant', e)

    z = C.zach_actor('godspeed')
    z.place((ZX, Y), 90)
    doc = C.person('Medical_Male_01', 'doc')
    C.stand(doc, 'clipboard')
    board = C.box('clipboard', (0.23, 0.012, 0.31), (0, 0, 0), C.mat('clipboard', (0.45, 0.3, 0.16), 0.6))
    sheet = C.plane('clip_sheet', 0.21, 0.27, (0, -0.0065, -0.01), C.mat('clip_paper', (0.96, 0.96, 0.94), 0.9), rot=(90, 0, 0))
    sheet.parent = board
    doc.place((0, 0), 180)
    p, d = C.hand_point(doc, 'L')
    board.location = p + Vector((0, 0, 0.06))
    board.rotation_euler = (math.radians(-35), 0, math.radians(-35))
    C.attach(board, doc, 'Bip01 L Hand')
    # he walks in through the door (c2), stops, turns to Zach
    f20, f21 = sh['c2']['f0'], sh['c2']['f1']
    doc.key_place(1, (DX, -2.7), 0)
    M.gait(doc, f20, f21 - 6, (DX, -2.7), 0, 1.75, run=False, head=(0, 6, 0))
    fs = f21 - 2
    with C.posing(doc):
        C._stand(doc, 'clipboard', (0, 4, 0))
    C.key_pose(doc, fs)
    doc.key_place(fs, (DX, Y), 270)
    C.hold_interp(doc.root, 'LINEAR')
    def doc_pose(f, head):
        C.stand(doc, 'clipboard', head=head)
        C.key_pose(doc, f)
    doc_pose(sh['c3']['f0'], (0, 2, 0))
    doc_pose(sh['c5']['f1'], (0, 4, -3))                    # grave head tilt on the big zoom
    doc_pose(sh['c7']['f0'], (2, 0, 0))
    doc_pose(sh['c8']['f1'], (-1, 0, 0))

    def zp(f, h, smile=0.55):
        C.zach_pose(z, f, head=h, smile=smile)
    C.idle_keys(z, 1, sh['c5']['f1'], lambda f, h: zp(f, h, 0.45), every=28, amp=1.4, seed=22)
    zp(sh['c6']['f0'], (0, 0, 0), 0.1)                       # deadpan
    zp(sh['c6']['f1'], (0, 1, 0), 0.1)
    zp(sh['c7']['f0'], (1, 0, 0), 0.5)
    zp(sh['c8']['f0'] + 8, (-3, -2, -4), 0.9)                # the smirk
    zp(sh['c8']['f1'], (-4, -2, -5), 1.0)

    actors = {'zach': z, 'doc': doc}
    mid = Vector(((ZX + DX) / 2, Y, 0))
    two = dict(subject='zach', look_at=(mid.x + 0.02, Y, 1.22), cam_at=(mid.x + 0.25, Y - 2.55, 1.32),
               cam_at1=(mid.x + 0.22, Y - 2.3, 1.31), lens=30, frame=(0, 0.1), fstop=4.0, focus=2.5, light_at=tuple(mid))
    specs = {
        'c1': dict(subject='zach', look_at=(0.6, 0.9, 1.3), cam_at=(-2.6, -2.5, 2.3), cam_at1=(-2.35, -2.25, 2.2), lens=20,
                   frame=(0, 0), fstop=8.0, focus=4.0, light_at=tuple(mid), light=0.06),
        'c2': dict(subject='doc', look_at=(DX, -0.6, 1.5), cam_at=(ZX + 0.1, Y + 0.3, 1.2), cam_at1=(ZX + 0.1, Y + 0.3, 1.25),
                   lens=26, frame=(0, 0), fstop=4.0, focus=2.4, light_at=(DX, -0.6, 0), light_h=1.6),
        'c3': dict(subject='doc', size='MS', bearing=-20, angle=-6, lens=32, frame=(0, 0.1), fstop=4.0, light_h=1.6, locked=True),
        'c4': dict(subject='doc', size='MCU', bearing=-20, angle=-6, lens=50, frame=(0, 0.1), fstop=2.8, light_h=1.6, locked=True),
        'c5': dict(subject='doc', size=(0.1, 0.14), bearing=-20, angle=-6, lens=85, frame=(0, 0.15), fstop=2.0, light_h=1.6,
                   locked=True),
        'c6': dict(subject='zach', size='CU', bearing=0, angle=-12, lens=70, frame='center', fstop=2.0, locked=True),
        'c7': dict(two, **{'with': ('doc',)}),
        'c8': dict(subject='zach', size='CU', bearing=30, angle=-12, lens=60, frame='left', move='push', amount=0.08, fstop=2.0),
    }
    C.build_cameras('clinic', actors, specs, shake=0.35)
    C.shot_lights('clinic', actors, specs, mood='day', power=0.1, key_side=1)
