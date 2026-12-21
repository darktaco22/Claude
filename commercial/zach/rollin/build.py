"""Build one set of Dead Man Rollin' into a .blend holding that set's shots:
    blender -b --factory-startup -P rollin/build.py -- <set> OUT.blend [--samples N]
Sets are rv_<set>.py here; film/common.py (scene setup, actors, cine cameras, light rigs) is reused with rollin/edl.py
registered as 'edl'. Every frame also writes the jewelry mask m_####.png (blingmask) next to f_####.png."""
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
sys.path.insert(0, HERE)

argv = sys.argv[sys.argv.index('--') + 1:]
name, out = argv[0], argv[1]
samples = int(argv[argv.index('--samples') + 1]) if '--samples' in argv else int(os.environ.get('SAMPLES', 16))
C.new_scene(samples)
import bpy  # noqa: E402
sc = bpy.context.scene
sc['set_name'] = name
sc.view_settings.look = 'AgX - Punchy'
mod = importlib.import_module(f'rv_{name}')
mod.build()
import blingmask  # noqa: E402
blingmask.add(sc, '//', 'm_')
C.save(out)
