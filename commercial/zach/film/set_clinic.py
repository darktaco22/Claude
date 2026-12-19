"""Clinic exam room: the doctor gives the diagnosis (opening and the loop back at the end)."""
import math

import bpy
from mathutils import Vector

import common as C
import zach

ZX, DX, Y = -0.45, 0.62, 0.4


def build():
    C.world_color((0.85, 0.9, 1.0), 0.12)
    wall = C.mat('clinic_wall', (0.70, 0.76, 0.80), 0.8)
    floor = C.mat('clinic_floor', (0.55, 0.56, 0.55), 0.35)
    ceil = C.mat('clinic_ceil', (0.9, 0.9, 0.9), 0.9)
    C.room('clinic', 6.0, 6.0, 2.9, wall, floor, ceil)
    stripe = C.mat('clinic_stripe', (0.15, 0.38, 0.55), 0.6)
    C.box('chair_rail', (6.0, 0.02, 0.08), (0, 2.985, 0.95), stripe)
    C.box('chair_rail_e', (0.02, 6.0, 0.08), (2.985, 0, 0.95), stripe)
    # window on the east wall: bright daylight panel behind blinds
    C.plane('window', 1.6, 1.2, (2.98, 1.4, 1.55), C.mat('window_glow', emit=(1.0, 0.98, 0.95), emit_strength=2.2),
            rot=(90, 0, -90))
    blind = C.mat('blind', (0.92, 0.92, 0.9), 0.5)
    for i in range(14):
        C.box(f'slat{i}', (0.012, 1.66, 0.045), (2.94, 1.4, 1.0 + i * 0.085), blind, rot=(0, 0, 0))
    sun = C.area('window_light', (2.8, 1.4, 1.6), (0, 0.5, 1.0), 1.6, 180.0, (1.0, 0.97, 0.92), size_y=1.2)
    for x in (-1.2, 1.2):
        C.area(f'panel{x}', (x, 0.5, 2.85), (x, 0.5, 0), 1.2, 60.0, (0.95, 0.97, 1.0), size_y=0.6)
        C.box(f'panel_frame{x}', (1.24, 0.64, 0.02), (x, 0.5, 2.89), C.mat('panel_lens', emit=(1, 1, 1), emit_strength=1.6))
    # back wall dressing (seen in the two-shot)
    exam = C.mat('exam_vinyl', (0.12, 0.28, 0.40), 0.45)
    paper = C.mat('exam_paper', (0.95, 0.95, 0.93), 0.9)
    metal = C.mat('steel', (0.7, 0.7, 0.72), 0.3, metal=1.0)
    C.box('exam_bed', (1.9, 0.7, 0.12), (-1.3, 2.45, 0.78), exam, bevel=0.03)
    C.box('exam_paper', (1.5, 0.5, 0.005), (-1.3, 2.45, 0.845), paper)
    C.box('exam_base', (1.6, 0.6, 0.72), (-1.3, 2.45, 0.36), C.mat('cabinet', (0.88, 0.88, 0.86), 0.5), bevel=0.02)
    C.box('counter', (1.6, 0.6, 0.9), (1.6, 2.65, 0.45), C.mat('cabinet', (0.88, 0.88, 0.86), 0.5), bevel=0.01)
    C.box('countertop', (1.64, 0.64, 0.04), (1.6, 2.65, 0.92), C.mat('counter_top', (0.25, 0.27, 0.3), 0.3))
    C.box('sink', (0.4, 0.3, 0.02), (1.9, 2.6, 0.945), metal)
    C.cyl('jar1', 0.05, 0.16, (1.2, 2.7, 1.02), C.mat('glass', (0.8, 0.9, 0.95), 0.05))
    C.cyl('jar2', 0.045, 0.14, (1.35, 2.75, 1.01), C.mat('glass', (0.8, 0.9, 0.95), 0.05))
    C.box('cupboard', (1.6, 0.35, 0.7), (1.6, 2.8, 1.95), C.mat('cabinet', (0.88, 0.88, 0.86), 0.5), bevel=0.01)
    # anatomy poster (brain) and a chart
    C.plane('poster', 0.6, 0.85, (-0.1, 2.985, 1.7), C.mat('poster', image=f'{C.TEX}/brain_poster.png', rough=0.6),
            rot=(90, 0, 180))
    try:
        C.ph('potted_plant_02', (-2.5, 2.4, 0), scale=1.0)
    except Exception as e:
        print('plant', e)
    # actors
    z = C.zach_actor('godspeed')
    z.place((ZX, Y), 90)
    doc = C.person('Medical_Male_01', 'doc', tint=None)
    doc.place((DX, Y), 270)
    C.stand(doc, 'clipboard')
    board = C.box('clipboard', (0.23, 0.012, 0.31), (0, 0, 0), C.mat('clipboard', (0.45, 0.3, 0.16), 0.6))
    sheet = C.plane('clip_sheet', 0.21, 0.27, (0, -0.0065, -0.01), C.mat('clip_paper', (0.96, 0.96, 0.94), 0.9),
                    rot=(90, 0, 0))
    sheet.parent = board
    p, d = C.hand_point(doc, 'L')
    board.location = p + Vector((0, 0, 0.06))
    board.rotation_euler = (math.radians(-35), 0, math.radians(55))      # tilted up toward his eyes, facing him
    C.attach(board, doc, 'Bip01 L Hand')
    bpy.context.view_layer.update()

    def doc_pose(f, head=(0, 0, 0), look_down=False):
        C.stand(doc, 'clipboard', head=(head[0], head[1] + (24 if look_down else 4), head[2]))
        C.key_pose(doc, f)

    def zach_pose(f, head=(0, 0, 0)):
        C.zach_pose(z, f, head=head, smile=0.55)

    sh = {s['id']: s for s in C.shots_for('clinic')}
    for sid in ('c1', 'c4'):
        f0, f1 = sh[sid]['f0'], sh[sid]['f1']
        doc_pose(f0, look_down=True)
        doc_pose(f0 + 14, look_down=True)
        doc_pose(f0 + 26, (0, -2, 0))
        doc_pose(f1, (1, 0, 0))
    doc_pose(sh['c2']['f0'], (2, 0, 0))
    doc_pose(sh['c3']['f1'], (-1, 0, 0))
    C.idle_keys(z, 1, C.edl.N_FRAMES, zach_pose, every=28, amp=1.6, seed=22)

    actors = {'zach': z, 'doc': doc}
    mid = Vector(((ZX + DX) / 2, Y, 0))
    look = (mid.x + 0.02, Y, 1.22)
    two = dict(subject='zach', look_at=look, cam_at=(mid.x + 0.25, Y - 2.55, 1.32), cam_at1=(mid.x + 0.22, Y - 2.3, 1.31),
               lens=30, frame=(0, 0.1), fstop=4.0, focus=2.5, light_at=tuple(mid))
    specs = {
        'c1': dict(two, **{'with': ('doc',)}),
        'c2': dict(subject='zach', size='CU', bearing=35, lens=60, frame='left', move='push', amount=0.06, fstop=2.2,
                   **{'with': ('doc',)}),
        'c3': dict(subject='zach', size=(0.085, 0.12), bearing=22, lens=85, frame=(-0.12, 0.22), move='push',
                   amount=0.18, fstop=2.0, ease='out'),
        'c4': dict(two, **{'with': ('doc',)}),
    }
    for k in specs:
        specs[k].pop('with_', None)
    C.build_cameras('clinic', actors, specs, shake=0.35)
    C.shot_lights('clinic', actors, specs, mood='day', power=0.12, key_side=1)
