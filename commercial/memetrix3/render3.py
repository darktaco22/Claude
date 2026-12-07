"""Render the film frames of an Episode 3 sequence:  blender -b W/raid.blend -P render3.py -- edl_raid.json OUTDIR

Each film frame = (shot, progress, scene time): the scene is set to that time (subframes for slow motion), the camera is
placed by tools/cine.py from the recorded subject tracks. Resumable (frames already on disk are skipped) and
budgeted: after RENDER_BUDGET seconds (default 6600) it exits 3 = run the same command again.
Env: SCALE (percent, default 100), SAMPLES (default 64), EVERY (render every Nth film frame: animatics),
K0/K1 (only film frames K0..K1: render workers).
"""
import json
import os
import sys
import time

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'tools'))
import cine  # noqa: E402

T0 = time.time()
BUDGET = float(os.environ.get('RENDER_BUDGET', '6600'))
args = sys.argv[sys.argv.index('--') + 1:]
E = json.load(open(args[0]))
OUT = args[1]
os.makedirs(OUT, exist_ok=True)
cine.EYES.update(E['eyes'])
cine.FRAME_SCALE = E['frame_scale']
sc = bpy.context.scene
sc.render.engine = 'CYCLES'                     # chars.blend comes with EEVEE, which has no GPU/EGL here
sc.cycles.device = 'CPU'
sc.cycles.max_bounces = 6
sc.cycles.volume_step_rate = 4.0
sc.view_settings.view_transform = 'AgX'
sc.view_settings.look = 'AgX - Punchy'
sc.render.resolution_x, sc.render.resolution_y = 1920, 1080
sc.render.resolution_percentage = int(os.environ.get('SCALE', '100'))
sc.cycles.samples = int(os.environ.get('SAMPLES', '64'))
sc.cycles.use_denoising = True
sc.render.image_settings.file_format = 'JPEG'
sc.render.image_settings.quality = 92
every = int(os.environ.get('EVERY', '1'))
if os.environ.get('PRE'):                        # a patch to the packed scene, run before rendering (e.g. a material fix)
    exec(compile(open(os.environ['PRE']).read(), os.environ['PRE'], 'exec'))
tracks = E['tracks']


def where(name, t):
    tr = tracks[name]
    i = max(0, min(len(tr) - 1, int(round(t * E['scene_fps']))))
    x, y, z, h = tr[i]
    return (x, y, z), h


cam = bpy.data.objects.get('film_cam') or bpy.data.objects.new('film_cam', bpy.data.cameras.new('film_cam'))
if cam.name not in sc.collection.objects:
    sc.collection.objects.link(cam)
sc.camera = cam
n = 0
K0, K1 = int(os.environ.get('K0', '0')), int(os.environ.get('K1', str(len(E['frames']) - 1)))   # worker range
for k, (si, u, t) in enumerate(E['frames']):
    if k % every or not (K0 <= k <= K1):
        continue
    path = os.path.join(OUT, 'f%05d.jpg' % k)
    if os.path.exists(path):
        continue
    if time.time() - T0 > BUDGET:
        print('RELAUNCH: budget reached after %d frames' % n)
        sys.exit(3)
    f = t * E['scene_fps'] + 1
    sc.frame_set(int(f), subframe=f - int(f))
    cs = E['shots'][si]['cam']
    if cs.get('object'):                        # a camera keyed in the scene (parented to a moving ship, rolling)
        sc.camera = bpy.data.objects[cs['object']]
    else:
        sc.camera = cam
        cine.place(cam, cs, u, t, where, sc)
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)
    n += 1
    print('FRAME', k, 'shot', si, 't %.3f' % t, flush=True)
print('DONE', n)
