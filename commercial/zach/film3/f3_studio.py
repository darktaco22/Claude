"""Late-night TV (film 3): a talk-show set, a polished desk, a night-city backdrop, a TONIGHT sign. The host (an
invented one) watches Zach's live show on a monitor on his desk and slowly lowers his mug.
t1  "Late-night TV is concerned." """
import math
import os

import bpy
from mathutils import Vector

import common as C
import f3kit as K


def build():
    C.world_color((0.01, 0.01, 0.02), 0.0)
    sh = {s['id']: s for s in C.shots_for('studio')}
    t = sh['t1']
    C.plane('st_floor', 12, 10, (0, 0, 0), C.mat('st_floor', (0.06, 0.05, 0.05), 0.15))
    C.plane('st_backdrop', 9, 4, (0, 3.2, 2.0), C.image_mat('st_sky_m', K.T('f3_skyline.png'), 1.1), rot=(90, 0, 180))
    C.plane('st_tonight', 2.2, 0.47, (-2.0, 3.1, 3.2), C.image_mat('st_tonight_m', K.T('f3_tonight.png'), 1.6), rot=(90, 0, 0))   # faces the camera (180 read mirrored)
    wood = C.mat('st_desk', (0.28, 0.12, 0.05), 0.25, coat=0.8)
    C.box('st_desk', (2.0, 0.8, 0.75), (0.3, 0.6, 0.375), wood, bevel=0.03)
    C.box('st_desktop', (2.1, 0.9, 0.05), (0.3, 0.6, 0.775), C.mat('st_top', (0.08, 0.05, 0.04), 0.15, coat=1.0))
    C.box('st_couch', (2.2, 0.8, 0.45), (-2.4, 0.9, 0.225), C.mat('st_couch_m', (0.35, 0.08, 0.1), 0.8), bevel=0.08)
    C.box('st_couch_back', (2.2, 0.2, 0.5), (-2.4, 1.25, 0.6), C.mat('st_couch_m', (0.35, 0.08, 0.1), 0.8), bevel=0.08)
    C.box('st_chair', (0.6, 0.6, 0.5), (0.6, 1.45, 0.25), C.mat('st_chair_m', (0.05, 0.05, 0.06), 0.4), bevel=0.05)
    C.box('st_chair_back', (0.6, 0.12, 0.8), (0.6, 1.75, 0.75), C.mat('st_chair_m', (0.05, 0.05, 0.06), 0.4), bevel=0.05)
    # the monitor on the desk, angled to him and to us, showing Zach's stream
    feed = K.T('f3_bed_feed.png') if os.path.exists(K.T('f3_bed_feed.png')) else K.T('f3_phone_apps.png')
    mon = C.link(bpy.data.objects.new('st_monitor', None))
    C.box('st_mon_body', (0.26, 0.03, 0.42), (0, 0.016, 0), C.mat('st_black', (0.02, 0.02, 0.02), 0.3), bevel=0.01).parent = mon
    C.plane('st_mon_scr', 0.23, 0.4, (0, -0.001, 0), C.image_mat('st_feed_m', feed, 1.4), rot=(90, 0, 0)).parent = mon
    C.cyl('st_mon_stand', 0.012, 0.15, (0, 0.03, -0.27), C.mat('st_black', (0.02, 0.02, 0.02), 0.3)).parent = mon
    mon.location = (-0.35, 0.45, 1.13)
    mon.scale = (1.5, 1.5, 1.5)                          # big enough to read his stream on it
    mon.rotation_euler = (0, 0, math.radians(60))       # the screen faces between the host and the camera (front right)
    mug = C.cyl('st_mug', 0.045, 0.11, (0, 0, 0), C.mat('st_mug_m', (0.9, 0.9, 0.88), 0.3))
    host = C.person('Male_Adult_16', 'host')
    host.place((0.6, 1.25), 180 + 30)
    K.sit(host, 0.5, 'mug', lean=4, head=(-30, 8, 0))
    import zach
    bpy.context.view_layer.update()
    hp = zach._world_head(host.rig, 'Bip01 R Hand')
    mug.location = hp + Vector((0, -0.03, 0.02))
    C.attach(mug, host, 'Bip01 R Hand')
    C.key_pose(host, t['f0'])
    C.key_pose(host, t['f0'] + 14)
    K.sit(host, 0.5, 'lap', lean=10, head=(-34, 12, 0))
    C.key_pose(host, t['f0'] + 44)
    C.key_pose(host, t['f1'])
    C.area('st_key', (1.8, -1.2, 2.6), (0.6, 1.25, 1.2), 1.2, 260.0, (1.0, 0.85, 0.7))
    C.area('st_rim', (-0.5, 2.8, 2.6), (0.6, 1.25, 1.2), 1.0, 220.0, (0.5, 0.6, 1.0))
    actors = {'host': host}
    specs = {
        # front right: the monitor with his stream in the left foreground, the host behind it lowering his mug
        't1': dict(subject='host', cam_at=(1.6, -0.8, 1.3), cam_at1=(1.4, -0.55, 1.28), look_at=(0.12, 0.85, 1.12), lens=26,
                   frame=(0, 0), fstop=4.0, focus='host', mood='night', light=0.3, key_side=1),
    }
    C.build_cameras('studio', actors, specs, shake=0.15)
    C.shot_lights('studio', actors, specs, mood='night', power=0.3, key_side=1)
