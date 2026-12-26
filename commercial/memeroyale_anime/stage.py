"""The set: a rooftop arena over a city of candlestick towers. Flat paint, no lights but the one sun.
textures(DIR) needs plain python (skia); build() runs in Blender."""
import math
import sys
import numpy as np
TILE = 24.0                       # the floor picture covers 24 x 24 m


def textures(out):
    import cv2
    import skia
    rng = np.random.default_rng(3)
    S = 4096
    k = S / TILE
    f = np.zeros((S, S, 3), np.float32)
    base = np.array([0xc4, 0x98, 0xa6], np.float32)
    n = cv2.resize(rng.random((40, 40)).astype(np.float32), (S, S), interpolation=cv2.INTER_CUBIC)
    n2 = cv2.resize(rng.random((220, 36)).astype(np.float32), (S, S), interpolation=cv2.INTER_CUBIC)
    f[:] = base
    t = 2.0 * k
    for i in range(12):
        for j in range(12):
            f[int(i * t):int((i + 1) * t), int(j * t):int((j + 1) * t)] *= rng.uniform(.93, 1.04)
    v = n * .6 + n2 * .4                                        # brushed patches, in flat steps
    f *= np.where(v > .60, 1.05, np.where(v < .36, .93, 1.0))[..., None]
    im = skia.Image.fromarray(np.dstack([np.clip(f, 0, 255), np.full((S, S), 255)]).astype(np.uint8).copy(), colorType=skia.kRGBA_8888_ColorType)
    s = skia.Surface(S, S)
    c = s.getCanvas()
    c.drawImage(im, 0, 0)

    def pen(col, w, a=255):
        return skia.Paint(AntiAlias=True, Color=skia.Color(*[int(col[i:i + 2], 16) for i in (0, 2, 4)], a), Style=skia.Paint.kStroke_Style, StrokeWidth=w * k)
    for i in range(13):
        c.drawLine(i * t, 0, i * t, S, pen('86607e', .035))
        c.drawLine(0, i * t, S, i * t, pen('86607e', .035))
    for r, w in ((5.6, .16), (5.2, .05)):
        c.drawCircle(S / 2, S / 2, r * k, pen('fff0d8', w, 235))
    for m, h, x, up in ((1.1, 3.0, -1.5, 1), (1.1, 4.4, 0, 1), (1.1, 2.4, 1.5, 0)):                # three candles in the ring
        col = '58c878' if up else 'e85a5a'
        p = skia.Paint(AntiAlias=True, Color=skia.Color(*[int(col[i:i + 2], 16) for i in (0, 2, 4)], 200))
        c.drawRect(skia.Rect.MakeXYWH(S / 2 + (x - .4) * k, S / 2 - h / 2 * k, .8 * k, h * k), p)
        c.drawRect(skia.Rect.MakeXYWH(S / 2 + (x - .05) * k, S / 2 - (h / 2 + .6) * k, .1 * k, (h + 1.2) * k), p)
    for _ in range(26):                                          # cracks
        x, y = rng.uniform(0, S, 2)
        p = skia.Path()
        p.moveTo(x, y)
        a = rng.uniform(0, 6.3)
        for _ in range(rng.integers(3, 8)):
            a += rng.normal(0, .7)
            x, y = x + math.cos(a) * k * .35, y + math.sin(a) * k * .35
            p.lineTo(x, y)
        c.drawPath(p, pen('7a5474', .022))
    s.makeImageSnapshot().save(f'{out}/floor.png', skia.kPNG)
    for nm, wall, dark, lit in (('up', '4fc88a', '2c8a78', 'fff2a8'), ('down', 'ee6a72', 'a83c68', 'ffe09a')):           # 48 x 48 m of facade
        s = skia.Surface(2048, 2048)
        c = s.getCanvas()
        q = 2048 / 48
        c.clear(int('ff' + wall, 16))
        for i in range(12):
            for j in range(16):
                on = rng.random()
                col = lit if on < .30 else dark
                c.drawRect(skia.Rect.MakeXYWH((i * 4 + .7) * q, (j * 3 + .6) * q, 2.6 * q, 1.7 * q), skia.Paint(Color=int('ff' + col, 16)))
        s.makeImageSnapshot().save(f'{out}/tower_{nm}.png', skia.kPNG)


def build(seed=4):
    import bpy
    import akit as A
    import kit as K
    W = A.W + '/tex/'

    def img(path, uvname=None):
        def f(nt):
            t = nt.nodes.new('ShaderNodeTexImage')
            t.image = A.image(path)
            return t.outputs[0]
        return f

    def mesh(name, v, faces, uv, mat):
        me = bpy.data.meshes.new(name)
        me.from_pydata(v, [], faces)
        l = me.uv_layers.new()
        l.data.foreach_set('uv', np.asarray(uv, np.float32).ravel())
        me.materials.append(mat)
        return K.link(bpy.data.objects.new(name, me))

    def boxes(name, items, mat, q=48.0):
        """items: (cx, cy, wx, wy, z0, z1, u offset). Side faces carry metres/q as UV; the roof one wall-coloured texel."""
        v, f, uv = [], [], []
        for cx, cy, wx, wy, z0, z1, uo in items:
            b = len(v)
            cs = [(cx - wx / 2, cy - wy / 2), (cx + wx / 2, cy - wy / 2), (cx + wx / 2, cy + wy / 2), (cx - wx / 2, cy + wy / 2)]
            v += [(x, y, z0) for x, y in cs] + [(x, y, z1) for x, y in cs]
            p = uo
            for i in range(4):
                j = (i + 1) % 4
                L = (wx if i % 2 == 0 else wy)
                n = max(1, round(L / 4)) * 4
                f.append((b + i, b + j, b + 4 + j, b + 4 + i))
                uv += [(p / q, z0 / q), ((p + n) / q, z0 / q), ((p + n) / q, z1 / q), (p / q, z1 / q)]
            f.append((b + 4, b + 5, b + 6, b + 7))
            uv += [(.004, .004)] * 4
        return mesh(name, v, f, uv, mat)
    floor = A.paint('floor', '', 20, img(W + 'floor.png'))
    h = 9.0
    mesh('floor', [(-h, -h, 0), (h, -h, 0), (h, h, 0), (-h, h, 0)], [(0, 1, 2, 3)],
         [((x / TILE) + .5, (y / TILE) + .5) for x, y in ((-h, -h), (h, -h), (h, h), (-h, h))], floor)
    wall, cap, metal, dark = A.paint('wall', 'a87a98', 22), A.paint('cap', 'e6bfb4', 22), A.paint('metal', '8a86b4', 22), A.paint('dark', '4a3a6a', 22)
    boxes('parapet', [(0, h, 2 * h + .6, .5, 0, .62, 0), (-h, 0, .5, 2 * h, 0, .62, 0), (h, 0, .5, 2 * h, 0, .62, 0), (0, -h, 2 * h + .6, .5, 0, .62, 0)], wall)
    boxes('cap', [(0, h, 2 * h + .8, .7, .62, .76, 0), (-h, 0, .7, 2 * h, .62, .76, 0), (h, 0, .7, 2 * h, .62, .76, 0), (0, -h, 2 * h + .8, .7, .62, .76, 0)], cap)
    boxes('below', [(0, 0, 2 * h + .5, 2 * h + .5, -90, -.02, 0)], wall)
    # roof furniture, kept to the corners
    boxes('ac', [(-6.9, 7.3, 1.8, 1.2, 0, 1.15, 0), (-4.7, 7.5, 1.4, 1.0, 0, .95, 0), (7.2, 7.0, 1.6, 1.6, 0, 1.3, 0)], metal)
    boxes('acd', [(-6.9, 6.69, 1.3, .03, .2, .95, 0), (-4.7, 6.99, 1.0, .03, .2, .8, 0), (7.2, 6.19, 1.2, .03, .25, 1.05, 0)], dark)
    boxes('mast', [(5.2, 7.9, .10, .10, 0, 6.5, 0), (5.2, 7.9, 1.6, .06, 5.0, 5.08, 0), (5.2, 7.9, 1.1, .06, 5.7, 5.78, 0), (5.2, 7.9, .6, .06, 6.3, 6.38, 0),
                   (-7.7, 5.2, .08, .08, 0, 4.4, 0), (-7.7, 5.2, .06, 1.2, 3.9, 3.97, 0)], dark)
    # the city: candlestick towers on rings, tall ones kept off the sun's bearing
    rng = np.random.default_rng(seed)
    up, down, wu, wd = [], [], [], []
    for R0, R1, n, hi in ((48, 64, 12, -2), (85, 125, 24, 12), (160, 230, 40, 34), (280, 420, 66, 74)):
        for i in range(n):
            a = 2 * math.pi * (i + rng.uniform(-.3, .3)) / n
            d = rng.uniform(R0, R1)
            w = rng.choice([8, 12, 12, 16]) * (1 + d / 400)
            sunny = abs((math.degrees(a) - 25 + 180) % 360 - 180) < 17
            top = rng.uniform(-16, hi) * (.35 if sunny else 1)
            b0 = top - rng.uniform(45, 95)
            x, y = d * math.sin(a), d * math.cos(a)
            green = rng.random() < .62
            (up if green else down).append((x, y, w, w, b0, top, int(rng.integers(0, 11)) * 4))
            (wu if green else wd).append((x, y, w * .11, w * .11, b0 - 60, top + rng.uniform(4, 20), 0))
    boxes('tup', up, A.paint('tup', '', 24, img(W + 'tower_up.png')))
    boxes('tdn', down, A.paint('tdn', '', 24, img(W + 'tower_down.png')))
    boxes('wup', wu, A.paint('wup', '3aa87c', 24))
    boxes('wdn', wd, A.paint('wdn', 'd04c66', 24))


if __name__ == '__main__' and 'bpy' not in sys.modules:
    textures(sys.argv[1])
