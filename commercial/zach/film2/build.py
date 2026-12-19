"""Build one set of film 2 into a .blend holding that set's shots:
    blender -b --factory-startup -P film2/build.py -- <set> OUT.blend [--samples N]
Reuses film 1's building blocks (../film/common.py and its sets' helpers). Film 2's own edl.py is registered as the
module 'edl' before common is imported, so every shot and frame comes from film 2's edit."""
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
sys.path.insert(0, HERE)        # film 2's set modules (f2_<set>.py) first

argv = sys.argv[sys.argv.index('--') + 1:]
name, out = argv[0], argv[1]
samples = int(argv[argv.index('--samples') + 1]) if '--samples' in argv else int(os.environ.get('SAMPLES', 12))
C.new_scene(samples)
import bpy  # noqa: E402
bpy.context.scene['set_name'] = name
mod = importlib.import_module(f'f2_{name}')
mod.build()
import look  # noqa: E402  (film 2's own palette and light, see look.py)
look.apply(name)
C.save(out)
