"""Pictures for the Imagine mall (before Blender): shop windows from the games' own covers, one shared sign system, code glyphs, floor, the panda. Writes ml_*.png to TEX."""
import glob
import os
import sys

import cv2
import numpy as np
import skia
TEX, IMG = os.environ.get('TEX', '/dev/shm/gp/tex'), os.environ.get('IMG', '/dev/shm/img')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mallart_names import GAMES  # noqa: E402


def col(h, a=1.0):
    return skia.Color4f(*(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)), a)


def surf(w, h, back=None):
    s = skia.Surface(w, h)
    if back:
        s.getCanvas().clear(col(back))
    return s, s.getCanvas()


def save(s, n):
    s.makeImageSnapshot().save(f'{TEX}/{n}.png', skia.kPNG)


def font(size):
    return skia.Font(skia.Typeface.MakeFromFile('/usr/share/fonts/opentype/inter/InterDisplay-Black.otf'), size)


def panda(c, x, y, s, line='14102c', fill='ffffff'):
    """Imagine's cube bear: three faces of a cube, two round ears, its face on the left side."""
    P = lambda pts: skia.Path().addPoly([skia.Point(x + a * s, y + b * s) for a, b in pts], True)
    f, k = skia.Paint(AntiAlias=True, Color4f=col(fill)), skia.Paint(AntiAlias=True, Color4f=col(line), Style=skia.Paint.kStroke_Style, StrokeWidth=s * .045, StrokeJoin=skia.Paint.kRound_Join)
    for a, b in ((-.60, -.62), (.66, -.44)):
        c.drawCircle(x + a * s, y + b * s, s * .27, f)
        c.drawCircle(x + a * s, y + b * s, s * .27, k)
    T, L, R = P([(-.9, -.42), (.02, -.86), (.9, -.48), (.10, .02)]), P([(-.9, -.42), (.10, .02), (.10, .95), (-.86, .48)]), P([(.10, .02), (.9, -.48), (.9, .46), (.10, .95)])
    for q in (T, L, R):
        c.drawPath(q, f)
        c.drawPath(q, k)
    d = skia.Paint(AntiAlias=True, Color4f=col(line))
    for a, b in ((-.62, .02), (-.16, .24)):
        c.drawOval(skia.Rect.MakeXYWH(x + (a - .13) * s, y + (b - .17) * s, .26 * s, .34 * s), d)
        c.drawCircle(x + (a + .04) * s, y + (b - .06) * s, s * .045, f)
    c.drawOval(skia.Rect.MakeXYWH(x - .47 * s, y + .30 * s, .15 * s, .10 * s), d)


def main():
    os.makedirs(TEX, exist_ok=True)
    for i, (slug, name, c) in enumerate(GAMES):
        im = cv2.imread(f'{IMG}/covers/{slug}.jpg')
        im = cv2.resize(im, (768, 960), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
        g = im.mean(-1, keepdims=True)
        im = np.clip(g + (im - g) * 1.25, 0, 1) ** .82                       # a shop window is lit
        cv2.imwrite(f'{TEX}/ml_w{i}.png', (im * 255).astype(np.uint8))
        s, k = surf(1024, 160, '120a30')
        f = font(112)
        w = f.measureText(name)
        f.setSize(112 * min(1, 900 / w))
        w = f.measureText(name)
        y = 80 + f.getSize() * .36
        k.drawString(name, 512 - w / 2, y, f, skia.Paint(AntiAlias=True, Color4f=col(c), Style=skia.Paint.kStroke_Style, StrokeWidth=14, MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 9)))
        k.drawString(name, 512 - w / 2, y, f, skia.Paint(AntiAlias=True, Color4f=col('ffffff')))
        save(s, f'ml_s{i}')
    rng = np.random.default_rng(4)                                        # the code every world is made of: one alphabet of little cubes
    G = [(rng.random((5, 3)) < .55) for _ in range(40)]
    for n, a, b in (('ml_code', '0b0628', ('49e6ff', 'ff4fb0', '9a6bff')), ('ml_code2', '0b0628', ('3dff9a', '49e6ff', 'ffffff'))):
        s, k = surf(512, 2048)
        for cx in range(8):
            c = b[cx % 3]
            for cy in range(26):
                if rng.random() < .22:
                    continue
                A = .25 + .75 * rng.random()
                for (r, q) in np.argwhere(G[rng.integers(0, 40)]):
                    k.drawRect(skia.Rect.MakeXYWH(cx * 64 + 8 + q * 16, cy * 78 + 6 + r * 13, 13, 11), skia.Paint(Color4f=skia.Color4f(*(v * (.45 + .55 * A) for v in list(col(c))[:3]), 1)))
        save(s, n)
    s, k = surf(1024, 1024, '241a52')                                      # floor: big plates, glowing seams, a few glyph plates
    for i in range(4):
        for j in range(4):
            k.drawRect(skia.Rect.MakeXYWH(i * 256 + 5, j * 256 + 5, 246, 246), skia.Paint(Color4f=col(('2c2062', '35277a', '291c5a', '3a2c86')[int(rng.integers(0, 4))])))
            if rng.random() < .3:
                for (r, q) in np.argwhere(G[rng.integers(0, 40)]):
                    k.drawRect(skia.Rect.MakeXYWH(i * 256 + 74 + q * 38, j * 256 + 40 + r * 36, 32, 30), skia.Paint(Color4f=col('6d5cff', .55)))
    for i in range(5):
        for a in ((i * 256 - 2, 0, 4, 1024), (0, i * 256 - 2, 1024, 4)):
            k.drawRect(skia.Rect.MakeXYWH(*a), skia.Paint(Color4f=col('49e6ff', .8)))
    save(s, 'ml_floor')
    s, k = surf(512, 1024, '1a1244')                                       # wall between the shops
    for i in range(16):
        k.drawRect(skia.Rect.MakeXYWH(8, i * 64 + 4, 496, 56), skia.Paint(Color4f=col(('2a1e62', '32266f', '251a58')[i % 3])))
        if i % 5 == 2:
            k.drawRect(skia.Rect.MakeXYWH(40, i * 64 + 26, 432, 8), skia.Paint(Color4f=col('49e6ff')))
    save(s, 'ml_wall')
    s, k = surf(512, 512, 'ffffff')                                        # the 3D bear's face
    d, f = skia.Paint(AntiAlias=True, Color4f=col('14102c')), skia.Paint(AntiAlias=True, Color4f=col('ffffff'))
    for x in (140, 372):
        k.drawOval(skia.Rect.MakeXYWH(x - 50, 170, 100, 134), d)
        k.drawCircle(x + 16, 208, 18, f)
    k.drawOval(skia.Rect.MakeXYWH(226, 322, 60, 38), d)
    m = skia.Paint(AntiAlias=True, Color4f=col('14102c'), Style=skia.Paint.kStroke_Style, StrokeWidth=11, StrokeCap=skia.Paint.kRound_Cap)
    k.drawLine(256, 356, 256, 384, m)
    k.drawLine(256, 384, 226, 408, m)
    k.drawLine(256, 384, 286, 408, m)
    save(s, 'ml_face')
    s, k = surf(1400, 320)
    f = font(300)
    w = f.measureText('IMAGINE')
    f.setSize(300 * 1340 / w)
    k.drawString('IMAGINE', 30, 270, f, skia.Paint(AntiAlias=True, Color4f=col('ffffff')))
    save(s, 'ml_word')
    s, k = surf(1024, 1400)
    panda(k, 512, 520, 440)
    f = font(230)
    w = f.measureText('IMAGINE')
    f.setSize(230 * 980 / w)
    w = f.measureText('IMAGINE')
    k.drawString('IMAGINE', 512 - w / 2, 1290, f, skia.Paint(AntiAlias=True, Color4f=col('14102c'), Style=skia.Paint.kStroke_Style, StrokeWidth=26))
    k.drawString('IMAGINE', 512 - w / 2, 1290, f, skia.Paint(AntiAlias=True, Color4f=col('ffffff')))
    save(s, 'ml_logo')
    s, k = surf(2048, 640)                                                  # Arcadia's sky: clear blue to honey, big flat clouds
    k.drawPaint(skia.Paint(Shader=skia.GradientShader.MakeLinear([skia.Point(0, 0), skia.Point(0, 640)], [col(c).toColor() for c in ('4aa8f0', '8fd4ff', 'ffe9b8', 'ffd08a')], [0, .5, .86, 1])))
    for _ in range(16):
        x, y, w = rng.uniform(0, 2048), rng.uniform(150, 470), rng.uniform(90, 260)
        for d, c in ((10, 'f0b8a0'), (0, 'fff6e6')):
            for j in range(7):
                k.drawCircle(x + (j - 3) * w * .2, y + d - w * .10 * (3 - abs(j - 3)) * (1 if j % 2 else .7), w * (.10 + .05 * (3 - abs(j - 3))), skia.Paint(AntiAlias=True, Color4f=col(c)))
    save(s, 'ml_arcsky')


main()
