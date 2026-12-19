"""Lab (film 2): scientists proud of decades of work (a1); later three economists faint at the chart (a2), and one is
still on the floor (a3)."""
import bpy

import common as C
import f2motion as M
from set_living import image_switch


def build():
    C.world_color((0.9, 0.95, 1.0), 0.12)
    C.room('lab', 8, 7, 3.0, C.mat('lab_wall', (0.86, 0.88, 0.9), 0.7), C.mat('lab_floor', (0.5, 0.52, 0.55), 0.3),
           C.mat('lab_ceil', (0.92, 0.92, 0.92), 0.9))
    LABSCR = C.plane('lab_screen', 3.2, 1.8, (0, 3.45, 1.75), C.mat('lab_scr_tmp'), rot=(90, 0, 0))
    C.box('screen_bezel', (3.3, 0.06, 1.9), (0, 3.49, 1.75), C.mat('bezel', (0.03, 0.03, 0.035), 0.4))
    for x in (-2.0, 2.0):
        C.area(f'lab_panel{x}', (x, 0.5, 2.95), (x, 0.5, 0), 1.4, 120.0, (0.95, 0.98, 1.0), size_y=0.6)
    C.area('lab_fill', (0, -3, 2.5), (0, 1, 1.2), 3.0, 120.0, (0.9, 0.95, 1.0))
    bench = C.mat('bench', (0.9, 0.9, 0.9), 0.35)
    C.box('bench', (2.6, 0.75, 0.9), (-2.5, 1.8, 0.45), bench, bevel=0.01)
    C.box('bench_top', (2.64, 0.8, 0.04), (-2.5, 1.8, 0.92), C.mat('bench_top', (0.1, 0.1, 0.11), 0.3))
    for aid, loc, rz in (('industrial_microscope', (-2.9, 1.8, 0.94), 200), ('metal_office_desk', (2.6, 1.6, 0), 180),
                         ('potted_plant_02', (3.4, -2.8, 0), 0)):
        try:
            C.ph(aid, loc, rot_z=rz)
        except Exception as e:
            print('ph', aid, e)
    glass = C.mat('beaker', (0.85, 0.95, 1.0), 0.05)
    for k in range(5):
        C.cyl(f'beaker{k}', 0.04, 0.12 + 0.03 * (k % 2), (-1.7 - k * 0.18, 1.7, 1.0), glass)
    sci1 = C.person('Medical_Male_01', 'sci1')
    sci1.place((-0.7, 1.4), 8)
    C.stand(sci1, 'clipboard', head=(0, -6, 0))
    sci2 = C.person('Medical_Female_01', 'sci2')
    sci2.place((0.35, 1.15), 352)
    sci3 = C.person('Business_Male_01', 'sci3')
    sci3.place((1.25, 1.6), 335)
    sh = {s['id']: s for s in C.shots_for('lab')}
    LABSCR.data.materials[0] = image_switch('lab_scr', f'{C.TEX}/brain_poster.png', f'{C.TEX}/lab_screen.png',
                                            [(1, 0.0), (sh['a2']['f0'], 1.0)], emit=1.8)
    a10, a11 = sh['a1']['f0'], sh['a1']['f1']
    # a1: proud. Nods, hands on hips, clipboard raised.
    for k, f in enumerate(range(a10, a11 + 1, 12)):
        C.stand(sci1, 'clipboard', head=(0, -8 + 3 * (k % 2), 0))
        C.key_pose(sci1, f)
        C.stand(sci2, 'hips', head=(4, -6 - 3 * (k % 2), 0))
        C.key_pose(sci2, f)
        C.stand(sci3, 'hips', head=(-6, -9, 2))
        C.key_pose(sci3, f)
    # a2: they stare at the chart, then go down like planks, one after another
    a20, a21 = sh['a2']['f0'], sh['a2']['f1']
    for p, arms in ((sci1, 'clipboard'), (sci2, 'scratch'), (sci3, 'down')):
        C.stand(p, arms, head=(0, -12, 0))
        C.key_pose(p, a20)
    for i, p in enumerate((sci3, sci1, sci2)):
        M.faint(p, a20 + 6 + i * 7, dur=12, back=True)
    # a3: two get back up; sci1 stays down
    a30 = sh['a3']['f0']
    for p in (sci3, sci2):
        M.tilt(p, [(a30 - 1, -90), (a30, 0)])
    actors = {'sci1': sci1, 'sci2': sci2, 'sci3': sci3}
    specs = {
        'a1': dict(subject='sci2', size='WS', angle=-10, bearing=160, move='push', amount=0.12, lens=22, frame=(0, -0.1),
                   fstop=5.6, scale=1.25, light_h=1.7, **{'with': ('sci1', 'sci3')}),
        'a2': dict(subject='sci2', size='WS', angle=6, bearing=118, lens=20, frame=(0, -0.1), fstop=5.6, scale=1.4,
                   light_h=1.2, locked=True, **{'with': ('sci1', 'sci3')}),
        # straight down on the one still on the floor (feet at (-0.7, 1.4), he fell back toward -Y)
        'a3': dict(subject='sci1', look_at=(-0.72, 0.62, 0.1), cam_at=(-0.62, 0.5, 2.75), cam_at1=(-0.64, 0.52, 2.35),
                   lens=24, fstop=5.6, focus=2.5, light_at=(-0.72, 0.62, 0), light_h=0.3),
    }
    C.build_cameras('lab', actors, specs, shake=0.35)
    C.shot_lights('lab', actors, specs, mood='day', power=0.12, key_side=-1)
