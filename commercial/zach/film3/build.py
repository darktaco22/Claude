"""Build one set of film 3 into a .blend holding that set's shots:
    blender -b --factory-startup -P film3/build.py -- <set> OUT.blend [--samples N]
Film 3's sets (f3_<set>.py) are all new; only film 1's generic helpers (../film/common.py: scene setup, actors,
posing, cine cameras, light rigs) are reused. The one exception is the history beat the user kept from film 2
(f3_history.py wraps ../film2/f2_history.py). film3/edl.py is registered as 'edl' before common is imported."""
import importlib
import importlib.util
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
FILM = os.path.join(os.path.dirname(HERE), 'film')
spec = importlib.util.spec_from_file_location('edl', os.path.join(HERE, 'edl.py'))
edl = importlib.util.module_from_spec(spec)
sys.modules['edl'] = edl
spec.loader.exec_module(edl)
sys.path.insert(0, FILM)
import common as C   # noqa: E402
sys.path.insert(0, HERE)        # film 3's set modules first

argv = sys.argv[sys.argv.index('--') + 1:]
name, out = argv[0], argv[1]
samples = int(argv[argv.index('--samples') + 1]) if '--samples' in argv else int(os.environ.get('SAMPLES', 12))
C.new_scene(samples)
import bpy  # noqa: E402
bpy.context.scene['set_name'] = name
mod = importlib.import_module(f'f3_{name}')
mod.build()
C.save(out)
