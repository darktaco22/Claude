import os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit as K
import bpy
which, out = sys.argv[sys.argv.index('--') + 1:][:2]
sc = K.scene(12, (1600, 900))
f = 700
if which == 'pepe':
    a = K.cast([('pepe', 'pepe', (0, 0, 0))])[0]; a.play('idle', f, f + 40); sc.frame_set(f)
    K.chain(a); K.floor(K.wet()); e = (0, 0, 1.1)
    K.noir(e, key=(-70, 20), rim=(140, 30))
    K.camera(dict(subject='pepe', size='MCU', bearing=15, lens=65, fstop=2.0, frame='left'), f, f, 0)
elif which == 'giga':
    a = K.cast([('giga', 'giga', (0, 0, 0))])[0]; a.play('idle', f, f + 40); sc.frame_set(f)
    K.chain(a, drop=0.22, link_r=0.016); K.floor(K.wet())
    K.noir((0, 0, 1.4), key=(-80, 30), rim=(125, 20))
    K.camera(dict(subject='giga', size='MS', bearing=-20, lens=50, fstop=2.8, frame='right', angle='low'), f, f, 0)
elif which == 'crew':
    S = [('pepe', 'pepe', (0, 0, 0)), ('giga', 'giga', (-1.3, 0.9, 0)), ('whale', 'whale', (1.4, 0.9, 0)), ('troll', 'troll', (-2.6, 1.8, 0)), ('baton', 'baton', (2.7, 1.8, 0)),
         ('cate', 'cate', (-0.6, 2.2, 0)), ('thisisfine', 'thisisfine', (0.8, 2.3, 0)), ('goat', 'goat', (-3.9, 2.8, 0)), ('slerf', 'slerf', (4.0, 2.9, 0))]
    A = K.cast(S)
    for a in A: a.play('walk', f, f + 40, beats=2)
    sc.frame_set(f); [K.chain(q, link_r=0.018, drop=0.2) for q in A[:5]]; K.floor(K.wet())
    K.area('back', (0, 14, 5), (0, 0, 0.5), 6, 9000, 1.5)
    K.spot('k', (-7, -4, 5), (0, 1.2, 1), 5000, 45)
    K.camera(dict(subject='pepe', size='WS', bearing=0, lens=35, fstop=4, frame='center', angle=-6), f, f, 0)
sc.frame_set(f); sc.render.filepath = out; t = time.time(); bpy.ops.render.render(write_still=True); print('RT', which, time.time() - t)
