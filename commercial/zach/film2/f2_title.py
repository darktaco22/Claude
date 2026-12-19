"""Title card, twice: DEAD MAN ROLLIN' in heavy gold slams out of the dark, sparks burst, the camera rocks.
t1 after the cold open, t2 at the very end (with a slow push and the sparks still falling)."""
import math

import bpy
from mathutils import Vector

import common as C


def build():
    C.world_color((0.0, 0.0, 0.0), 0.0)
    gold = C.mat('title_gold', (1.0, 0.66, 0.2), 0.22, metal=1.0)
    hot = C.mat('title_hot', (1.0, 0.7, 0.3), 0.3, metal=0.6, emit=(1.0, 0.55, 0.15), emit_strength=0.6)
    C.plane('title_floor', 30, 30, (0, 4, -1.75), C.mat('title_floor', (0.006, 0.006, 0.006), 0.3), rot=(0, 0, 0))
    sh = {s['id']: s for s in C.shots_for('title')}
    words = []
    for k, (body, z, size) in enumerate((('DEAD', 1.25, 0.95), ('MAN', 0.3, 0.95), ("ROLLIN'", -0.75, 0.78))):
        t = C.text(f'title{k}', body, (0, 0, z), size=size, material=gold if k < 2 else hot,
                   font=C.font('Ultra-Regular.ttf'), extrude=0.12)
        t.data.bevel_depth = 0.02
        t.data.bevel_resolution = 2
        words.append(t)
    sub = C.text('title_sub', 'THE ZACH McMANUS STORY', (0, -0.12, -1.42), size=0.22,
                 material=C.mat('title_white', emit=(1, 1, 1), emit_strength=2.0), font=C.font('Anton-Regular.ttf'),
                 extrude=0.01)
    # the slams: line 1, line 2 a beat later, subtitle last (both cards)
    for t, d in ((words[0], 0), (words[1], 4), (words[2], 9), (sub, 18)):
        fcs = []
        for sid in ('t1', 't2'):
            fcs.append(sh[sid]['f0'] + 2 + d)
        o = t
        o.scale = (0, 0, 0)
        o.keyframe_insert('scale', frame=1)
        for f in fcs:
            for ff, s in ((f - 1, 0.0), (f, 3.0), (f + 3, 0.92), (f + 6, 1.04), (f + 9, 1.0)):
                o.scale = (s, s, s)
                o.keyframe_insert('scale', frame=ff)
        # hide between the two cards
        # (hold full size to the last frame of t1 first: without it the bezier shrank the words through the whole shot)
        for ff, s in ((sh['t1']['f1'], 1.0), (sh['t1']['f1'] + 1, 0.0), (fcs[1] - 1, 0.0)):
            o.scale = (s, s, s)
            o.keyframe_insert('scale', frame=ff)
    # light: hard rims from behind, a warm key, a cool kicker; sparks on each slam
    C.area('title_key', (-2.5, -4, 1.2), (0, 0, 0.3), 3.0, 700.0, (1.0, 0.85, 0.65))
    C.area('title_rimL', (-4, 2.5, 1.5), (0, 0, 0), 1.0, 1400.0, (1.0, 0.5, 0.2))
    C.area('title_rimR', (4, 2.5, 1.0), (0, 0, 0), 1.0, 1400.0, (0.3, 0.6, 1.0))
    C.area('title_top', (0, -1, 4), (0, 0, 0.6), 2.0, 70.0, (1, 1, 1))
    for sid in ('t1', 't2'):
        f0 = sh[sid]['f0'] + 2
        for k, x in enumerate((-2.2, -0.8, 0.8, 2.2)):
            C.sparks(Vector((x, 0.05, 0.1 * (k % 2))), f0, f0 + 20, n=40, seed=30 + k + (10 if sid == 't2' else 0),
                     speed=3.4, name=f'tsp_{sid}{k}', size=0.012)
        fl = C.point(f'title_flash_{sid}', (0, -1.2, 0.3), 0.0, (1, 0.7, 0.35), 0.6)
        for f, e in ((f0 - 1, 0), (f0, 4000), (f0 + 5, 300), (f0 + 14, 0)):
            fl.data.energy = e
            fl.data.keyframe_insert('energy', frame=f)
    C.PROPS['title'] = ((0, 0, 0), 180)
    specs = {
        't1': dict(subject='title', look_at=(0, 0, 0.3), cam_at=(0.0, -7.4, 0.45), cam_at1=(0.0, -6.8, 0.4), lens=30,
                   frame=(0, 0), fstop=8.0, focus=6.8, nolights=True, shake='HANDYCAM_RUN', shake_amt=1.2),
        't2': dict(subject='title', look_at=(0, 0, 0.3), cam_at=(0.35, -7.8, 0.0), cam_at1=(0.0, -6.6, 0.35), lens=30,
                   frame=(0, 0), fstop=8.0, focus=6.8, nolights=True, ease='out'),
    }
    C.build_cameras('title', {}, specs, shake=0.5)
