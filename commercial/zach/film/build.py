"""Build one set of the Zach film into a .blend holding that set's shots:
    blender -b --factory-startup -P film/build.py -- <set> OUT.blend [--samples N]
The .blend stores its frame list in scene['frames'] for the chunked renderer (render_set.sh)."""
import importlib
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C   # noqa: E402

argv = sys.argv[sys.argv.index('--') + 1:]
name, out = argv[0], argv[1]
samples = int(argv[argv.index('--samples') + 1]) if '--samples' in argv else int(os.environ.get('SAMPLES', 12))
C.new_scene(samples)
import bpy  # noqa: E402
bpy.context.scene['set_name'] = name
mod = importlib.import_module(f'set_{name}')
mod.build()
C.save(out)
