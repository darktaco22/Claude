"""Letters and game screens drawn over the painting, in the film's own hand: slanted boxes, offset colour, ink. draw(im, [dict(kind=..)], f); behind(...) goes under the figures."""
import cv2
import numpy as np
import skia
from ink import hexc
FONT = '/usr/share/fonts/opentype/inter/InterDisplay-Black.otf'
_tf = skia.Typeface.MakeFromFile(FONT)


def ss(x):
    x = min(1, max(0, x))
    return x * x * (3 - 2 * x)


class Pad:
    def __init__(s, im):
        s.H, s.W = im.shape[:2]
        s.im, s.buf = im, np.zeros((s.H, s.W, 4), np.uint8)
        s.sf = skia.Surface.MakeRasterDirect(skia.ImageInfo.Make(s.W, s.H, skia.kRGBA_8888_ColorType, skia.kPremul_AlphaType), s.buf)
        s.c = s.sf.getCanvas()
        s.k = s.H / 804

    def col(s, h, a=1.0, **k):
        return skia.Paint(AntiAlias=True, Color4f=skia.Color4f(*map(float, hexc(h)), a), **k)

    def poly(s, P, h, a=1.0):
        s.c.drawPath(skia.Path().addPoly([skia.Point(float(x) * s.k, float(y) * s.k) for x, y in P], True), s.col(h, a))

    def text(s, t, x, y, size, h, ink='120a30', skew=-.18, rot=0, stroke=.16, shade=None, mid=False, sx=1.0):
        f = skia.Font(_tf, size * s.k)
        f.setSkewX(skew)
        f.setScaleX(sx)
        w = f.measureText(t)
        s.c.save()
        s.c.translate(x * s.k, y * s.k)
        s.c.rotate(rot)
        o = -w / 2 if mid else 0
        if shade:
            s.c.drawString(t, o + size * .07 * s.k, size * .07 * s.k, f, s.col(shade))
            s.c.drawString(t, o + size * .07 * s.k, size * .07 * s.k, f, s.col(shade, Style=skia.Paint.kStroke_Style, StrokeWidth=size * stroke * s.k, StrokeJoin=skia.Paint.kMiter_Join))
        s.c.drawString(t, o, 0, f, s.col(ink, Style=skia.Paint.kStroke_Style, StrokeWidth=size * stroke * s.k, StrokeJoin=skia.Paint.kMiter_Join))
        s.c.drawString(t, o, 0, f, s.col(h))
        s.c.restore()
        return w / s.k

    def done(s):
        s.c = None
        s.sf = None
        a = s.buf[..., 3:].astype(np.float32) / 255
        return s.im * (1 - a) + s.buf[..., :3].astype(np.float32) / 255


def draw(im, L, f):
    p = Pad(im)
    W = p.W / p.k
    for q in L:
        k = q['kind']
        if k == 'cap':                                            # the name of a world in a comic caption: slides in, stays, is pulled out
            a, n = q['age'], q.get('n', 34)
            if not 0 <= a < n:
                continue
            u, o = ss(a / 5), ss((a - n + 5) / 5)
            x = -760 + 800 * u - 900 * o
            y = q.get('y', 96)
            if q.get('right'):
                x = W - 40 - q['w'] - (x - 40)
            sz = q.get('size', 62)
            w = skia.Font(_tf, sz).measureText(q['t']) * 1.0 + 70
            j = (f // 2 % 3 - 1) * 1.5
            p.poly([(x + 10, y - sz * .95 + 12), (x + w + 34, y - sz * 1.02 + 12), (x + w + 12, y + sz * .42 + 12), (x - 12, y + sz * .36 + 12)], '120a30')
            p.poly([(x, y - sz * .95 + j), (x + w + 24, y - sz * 1.02), (x + w, y + sz * .42 + j), (x - 22, y + sz * .36)], q.get('col', 'ffe27a'))
            p.text(q['t'], x + 26, y + sz * .06, sz, '120a30', stroke=.0, ink=q.get('col', 'ffe27a'))
        elif k == 'bars':                                          # a fighting game's top line
            for s, v, v1, name, c in ((0, q['a'], q['a1'], q['na'], '4aff6a'), (1, q['b'], q['b1'], q['nb'], 'ff2f8e')):
                X = (lambda x: x) if s == 0 else (lambda x: W - x)
                box = lambda x0, x1, y0, y1, h, sk=16: p.poly([(X(x0 + sk), y0), (X(x1 + sk), y0), (X(x1), y1), (X(x0), y1)], h)
                box(62, 838, 50, 96, '120a30')
                box(70, 830, 56, 90, '3a1a3a')
                box(830 - 760 * v1, 830, 56, 90, 'ffffff')
                box(830 - 760 * v, 830, 56, 90, c)
                box(830 - 760 * v, 830, 56, 66, 'ffffff' if 0 else {'4aff6a': 'b8ffb0', 'ff2f8e': 'ff9ac8'}[c], 12)
                if s == 0:
                    p.text(name, 74, 132, 34, 'ffffff', stroke=.22)
                else:
                    p.text(name, W - 74 - skia.Font(_tf, 34).measureText(name), 132, 34, 'ffffff', stroke=.22)
            p.text(str(q['time']), W / 2, 98, 62, 'ffe27a', mid=True, stroke=.2, skew=0)
        elif k == 'word':                                          # one word, slammed in
            a = q['age']
            if not 0 <= a < q.get('n', 20):
                continue
            z = 1 + 1.6 * max(0, 1 - a / 4) ** 2 + .01 * a
            o = max(0, a - q.get('n', 20) + 4) / 4
            p.text(q['t'], W / 2 + 900 * o ** 2, q.get('y', 440), q.get('size', 220) * z, q.get('col', 'ffe27a'), mid=True, rot=q.get('rot', -5), shade=q.get('shade', 'ff2f6e'), stroke=.12)
        elif k == 'names':                                          # under the two portraits
            u = ss((q['age'] - 2) / 6)
            p.text(q['na'], 90 - 700 * (1 - u), 720, 110, '4aff6a', stroke=.14, shade='120a30', rot=-3)
            w = skia.Font(_tf, 110).measureText(q['nb'])
            p.text(q['nb'], W - 110 - w + 700 * (1 - u), 740, 110, 'ff2f8e', stroke=.14, shade='120a30', rot=-3)
            a = q['age'] - 7
            if a >= 0:
                p.text('VS', W / 2, 480, 250 * (1 + 2.2 * max(0, 1 - a / 4) ** 2), 'ffffff', mid=True, rot=-6, shade='ffb02e', stroke=.12)
        elif k == 'title':
            a = q['age']
            u = ss(a / 10)
            p.text(q['t'], W / 2, q.get('y', 430), q.get('size', 190) * (1.25 - .25 * u + .0006 * a), q.get('col', 'ffffff'), mid=True, rot=-3, shade=q.get('shade', 'ff2f6e'), stroke=.10) if a >= 0 else None
    return p.done()


def split(im, a, q, f):
    """The VS screen: two slanted halves with racing lines behind the two portraits. a = matte of the figures."""
    H, W = im.shape[:2]
    p = Pad(np.zeros_like(im))
    w = W / p.k
    g = np.random.default_rng(f // 2)
    u = ss(q['age'] / 6)
    m0, m1 = w / 2 + 150, w / 2 - 150
    p.poly([(0, 0), (m0, 0), (m1, 804), (0, 804)], '123a8a')
    p.poly([(m0, 0), (w, 0), (w, 804), (m1, 804)], '5a0f4a')
    for i in range(56):
        y, h, l, x = g.uniform(0, 804), g.uniform(2, 14), g.uniform(200, 900), g.uniform(-300, w)
        left = i % 2
        c = ('2a78f0', '37e0ff', '1a2a6a')[i % 3] if left else ('c2206a', 'ff5a8a', '2a0a2a')[i % 3]
        t = y / 804
        mx = m0 + (m1 - m0) * t
        a0, a1 = (min(x, mx), min(x + l, mx)) if left else (max(x, mx), max(x + l, mx))
        p.poly([(a0, y), (a1, y + h * .3), (a1, y + h * .7), (a0, y + h)], c)
    p.poly([(m0 - 14, 0), (m0 + 16, 0), (m1 + 16, 804), (m1 - 14, 804)], 'ffffff')
    bg = p.done()
    m = cv2.GaussianBlur(a.astype(np.float32), (0, 0), 1.2 * H / 1006)[..., None]
    gl = cv2.GaussianBlur(cv2.dilate(a.astype(np.float32), np.ones((9, 9))), (0, 0), 3)[..., None]        # a white cut-out edge
    o = bg * (1 - gl) + gl
    return (o * (1 - m) + im * m) * u + im * (1 - u)


def splash(im, a, q, f):
    """A hero card: a burst of two colours behind the figure, dots, a white cut-out edge."""
    H, W = im.shape[:2]
    p = Pad(np.zeros_like(im))
    w = W / p.k
    c0, c1, c2 = q['cols']
    p.poly([(0, 0), (w, 0), (w, 804), (0, 804)], c1)
    g = np.random.default_rng(q['i'] * 9 + f // 2)
    cx, cy = w * (.5 + .1 * (-1) ** q['i']), 470
    n = 22
    r0 = f * .012
    for i in range(n):
        t0 = 2 * np.pi * i / n + r0 + g.uniform(-.03, .03)
        t1 = t0 + 2 * np.pi / n * g.uniform(.35, .6)
        p.poly([(cx, cy), (cx + 2200 * np.cos(t0), cy + 2200 * np.sin(t0)), (cx + 2200 * np.cos(t1), cy + 2200 * np.sin(t1))], c0)
    for y in range(0, 804, 26):                                    # dots that grow toward the lower corner
        for x in range(int(y / 26) % 2 * 13, int(w), 26):
            d = ((x / w if q['i'] % 2 else 1 - x / w) + y / 804 - .9) * 11
            if d > 1:
                p.c.drawCircle(x * p.k, y * p.k, min(d, 11) * p.k, p.col(c2, .9))
    bg = p.done()
    m = cv2.GaussianBlur(a.astype(np.float32), (0, 0), 1.2 * H / 1006)[..., None]
    gl = cv2.GaussianBlur(cv2.dilate(a.astype(np.float32), np.ones((15, 15))), (0, 0), 2)[..., None]
    o = bg * (1 - gl) + gl
    return o * (1 - m) + im * m
