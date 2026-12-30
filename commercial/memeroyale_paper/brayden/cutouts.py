"""blender ... -P cutouts.py -- LAYERDIR parts.json : draws every loose part and every room once, on nothing (transparent). LISTPART=i/n, SPP."""
import json
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import look as K
import people as E
import places as Z
import puppets as U
import rooms as X
from look import N, bpy, joint_, setup
D, LIST = sys.argv[sys.argv.index('--') + 1:][:2]
i, n = map(int, os.environ.get('LISTPART', '0/1').split('/'))
BIG = lambda p: p['kind'] not in ('legs', 'body', 'arm', 'head', 'prop')
todo = [p for p in sorted(json.load(open(LIST)), key=lambda p: (BIG(p), p['kind'], p['name']), reverse=True)[i::n] if not os.path.exists(f'{D}/{p["name"]}.png')]              # shares by place in the full list: the same after a restart
print('PARTS todo', len(todo), flush=True)
LOW = float(os.environ.get('LOW', 1))                            # LOW=.25: a quick look at the staging
sc, cam = setup()
r = sc.render
sc.cycles.use_auto_tile = False                                 # no tile files on the small disk
r.film_transparent, r.image_settings.color_mode = True, 'RGBA'


def kin(o, h):
    while o:
        if o == h:
            return True
        o = o.parent
    return False


for p in todo:
    if os.path.exists(f'{D}/{p["name"]}.png'):                    # somebody else was quicker
        continue
    N[0] = 0
    for o in [o for o in bpy.data.objects if o.type != 'CAMERA']:
        bpy.data.objects.remove(o)
    for c in list(bpy.data.curves):
        bpy.data.curves.remove(c)
    k, a = p['kind'], p['args']
    if k == 'arm':
        (E if a['who'] in E.WHO else U).piece(**a)
    elif k in ('legs', 'body', 'head'):
        a = dict(a)
        if 'look' in a:
            a['look'] = tuple(a['look'])
        w = a.pop('who')
        (E.person if w in E.WHO else U.puppet)(w, 0, 0, only=k, **a)
    elif k.startswith('diane'):
        h, _ = K.adult(joint_(None, (0, 0, 0)), 0, 0, 'eec4a0', 'e8c24a', 'c23a6a', style='long', collar='f6f4f0', arms=(14, 14), **a)
        if k == 'diane_head':
            h.parent = None
            h.location = (0, 0, 3)
        for o in bpy.data.objects:
            if o.type != 'CAMERA':
                o.hide_render = kin(o, h) != (k == 'diane_head')
    elif k in ('newsback', 'newsdesk'):
        X.news()
        bpy.context.view_layer.update()
        for o in bpy.data.objects:
            if o.type != 'CAMERA' and (o.matrix_world.translation.z > 3) != (k == 'newsdesk'):
                o.hide_render = True
    elif k == 'office':
        X.office(a['count'], a['door'], 1 if a['tv'] else None)
    else:
        getattr(X if hasattr(X, k) and k not in Z.__dict__.get('__all__', ()) and getattr(X, k).__module__ == 'rooms' else Z, k)(**a)
    x0, y0, x1, y1 = p['win']
    w, h = x1 - x0, y1 - y0
    r.resolution_x, r.resolution_y = round(w * p['ppu'] * LOW), round(h * p['ppu'] * LOW)
    cam.location, cam.data.ortho_scale = ((x0 + x1) / 2, (y0 + y1) / 2, 60), max(w, h)
    r.filepath = f'{D}/{p["name"]}.part.png'
    bpy.ops.render.render(write_still=True)
    os.replace(f'{D}/{p["name"]}.part.png', f'{D}/{p["name"]}.png')
print('DONE part', i, flush=True)
