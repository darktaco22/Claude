"""python3 card.py DIR : the summon card (front), 900 x 1260."""
import sys
import cv2
import numpy as np
import skia
import cel
import fxlib as X
D = sys.argv[1]
d = cel.load(D + '/cardart.exr')
s = np.array([.45, -.54, .71])
img, a = cel.paint(d, s / np.linalg.norm(s), dict(ink=5, rim=('fff0c0', 40, 9)))
img, a = cv2.resize(img, (900, 1000)), cv2.resize(a, (900, 1000))
S = skia.Surface(900, 1260)
c = S.getCanvas()
c.clear(0xff2a1a5e)
c.drawRect(skia.Rect.MakeXYWH(28, 28, 844, 1204), X.fill('f7c04a'))
c.drawRect(skia.Rect.MakeXYWH(48, 48, 804, 1164), X.fill('2a1a5e'))
c.save()
c.clipRect(skia.Rect.MakeXYWH(66, 150, 768, 790))
c.drawRect(skia.Rect.MakeXYWH(66, 150, 768, 790), X.fill('2fae6a'))
rng = np.random.default_rng(2)
for i in range(30):
    t0, w = i / 30 * 6.283, rng.uniform(.05, .11)
    p = skia.Path()
    p.moveTo(450, 560)
    p.lineTo(450 + 1200 * np.cos(t0), 560 + 1200 * np.sin(t0))
    p.lineTo(450 + 1200 * np.cos(t0 + w), 560 + 1200 * np.sin(t0 + w))
    c.drawPath(p, X.fill('8cf0a0'))
rgba = (np.dstack([img, a]) * 255).clip(0, 255).astype(np.uint8).copy()
c.drawImage(skia.Image.fromarray(rgba, colorType=skia.kRGBA_8888_ColorType), 0, 60)
c.restore()
c.drawRect(skia.Rect.MakeXYWH(66, 150, 768, 790), X.stroke('f7c04a', 8))
X.text(c, 'MOO DENG', 450, 126, 92, 'fff3cf', out='17131f', ow=14)
X.text(c, '召喚', 450, 1062, 104, 'f7c04a', out='17131f', ow=14, face='jp')
X.text(c, 'SUMMON', 450, 1170, 74, 'fff3cf', out='17131f', ow=10)
S.makeImageSnapshot().save(D + '/tex/card.png', skia.kPNG)

S = skia.Surface(900, 1260)                                # the back: a green candle in a star burst
c = S.getCanvas()
c.clear(0xff2a1a5e)
c.drawRect(skia.Rect.MakeXYWH(28, 28, 844, 1204), X.fill('f7c04a'))
c.drawRect(skia.Rect.MakeXYWH(48, 48, 804, 1164), X.fill('3b2c86'))
for k in range(12):
    c.drawCircle(450, 630, 540 - k * 45, X.stroke('5a48b8', 5))
c.drawRect(skia.Rect.MakeXYWH(425, 250, 50, 760), X.fill('58e080'))
c.drawRect(skia.Rect.MakeXYWH(330, 380, 240, 460), X.fill('58e080'))
c.drawRect(skia.Rect.MakeXYWH(330, 380, 240, 460), X.stroke('17131f', 12))
S.makeImageSnapshot().save(D + '/tex/card_back.png', skia.kPNG)
