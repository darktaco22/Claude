"""Build one set of the Wireless Drip video into a .blend holding that set's shots:
    blender -b --factory-startup -P build.py -- <set> OUT.blend [--samples N]"""
import importlib
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import wkit as K  # noqa: E402
import common as C  # noqa: E402
import bpy  # noqa: E402

argv = sys.argv[sys.argv.index('--') + 1:]
name, out = argv[0], argv[1]
samples = int(argv[argv.index('--samples') + 1]) if '--samples' in argv else int(os.environ.get('SAMPLES', 20))
sc = K.new_scene(samples)
sc['set_name'] = name
mod = importlib.import_module(f'set_{name}')
r = mod.build()
K.cameras(name, r['actors'], r['points'], r.get('shake', 0.2))
K.restore_heavy()
C.save(out)
