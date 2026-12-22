"""Animatic stills: the first, middle and last frame of every shot of a built set, small and fast.
    blender -b SET.blend -P stills.py -- OUTDIR [scale%] [samples] [ids]"""
import os
import sys
import bpy
argv = sys.argv[sys.argv.index('--') + 1:]
out = argv[0]
pct = int(argv[1]) if len(argv) > 1 else 50
spp = int(argv[2]) if len(argv) > 2 else 8
only = argv[3].split(',') if len(argv) > 3 else None
os.makedirs(out, exist_ok=True)
sc = bpy.context.scene
sc.render.resolution_percentage = pct
sc.cycles.samples = spp
mk = sorted(sc.timeline_markers, key=lambda m: m.frame)
frames = [int(x) for x in sc['frames'].split()]
for i, m in enumerate(mk):
    if only and m.name not in only:
        continue
    nxt = mk[i + 1].frame if i + 1 < len(mk) else 10 ** 9
    fr = [f for f in frames if m.frame <= f < nxt]
    end = m.frame
    for f in fr:
        if f - end > 1:
            break
        end = f
    for tag, f in (('a', m.frame), ('b', (m.frame + end) // 2), ('c', end)):
        if tag != 'b' and os.environ.get('MIDONLY'):
            continue
        sc.frame_set(f)
        sc.render.filepath = os.path.join(out, f'{m.name}_{tag}_{f:04d}.jpg')
        sc.render.image_settings.file_format = 'JPEG'
        bpy.ops.render.render(write_still=True)
        print('STILL', m.name, tag, f, flush=True)
