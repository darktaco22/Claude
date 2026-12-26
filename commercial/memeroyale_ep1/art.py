"""python3 art.py TEXDIR : every painted surface of the sets (facades by mood, candles, shop fronts, signs, noren, road, roof, ramen)."""
import math
import sys

import cv2
import numpy as np
import skia
OUT = sys.argv[1] if len(sys.argv) > 1 else '/root/ep1/tex'
JP = skia.FontMgr().matchFamilyStyle('Noto Sans CJK JP', skia.FontStyle(900, 5, skia.FontStyle.kUpright_Slant))
SERIF = skia.FontMgr().matchFamilyStyle('Noto Serif CJK JP', skia.FontStyle(900, 5, skia.FontStyle.kUpright_Slant))
F = lambda h, a=255: skia.Paint(AntiAlias=True, Color=(a << 24) | int(h, 16))
S = lambda h, w, a=255: skia.Paint(AntiAlias=True, Color=(a << 24) | int(h, 16), Style=skia.Paint.kStroke_Style, StrokeWidth=w)
R = skia.Rect.MakeXYWH
#           walls                                   window dark, lit colours, share lit, trim
LOOK = dict(night=(['2c4a86', '27407a', '35528e', '2f4378'], '1a2c5c', ['ffe08a', 'ffc870', '9fe8c0', 'ffd890'], .42, '3f66a4'),
            red=(['6e2440', '5c1c3a', '7c2c44', '521a38'], '35102a', ['ff7a50', 'ff9a60', 'e84a48'], .20, '8c3848'),
            dead=(['3a3448', '342e42', '423a4e', '2e2a3c'], '221e2e', ['4e4656'], .15, '4c4458'),
            hope=(['1f5868', '1a4c60', '28646e', '184458'], '10303e', ['b8ffa0', 'e8ffb8', '7df0a0'], .55, '348078'),
            dawn=(['f4c8b8', 'e8b4b4', 'f8dcc4', 'd8b0c4'], '9a84b8', ['fff8e0', 'ffe8b8'], .35, 'fff0dc'))
CAND = dict(night=('27b47c', '0f6a5c', 'c8ffb0', '38d890'), red=('d8303c', '8a1838', 'ffc080', 'ff5a48'), dead=('4c4452', '322c3c', '5c5260', '5a5060'),
            hope=('38d880', '147a60', 'f0ffc8', '7dffa0'), dawn=('5cd0a0', '3a9c94', 'fffbe0', '9cf0c0'))


def surf(w, h, bg):
    s = skia.Surface(w, h)
    c = s.getCanvas()
    c.clear(0xff000000 | int(bg, 16))
    return s, c


def save(s, n):
    s.makeImageSnapshot().save(f'{OUT}/{n}.png', skia.kPNG)


def txt(c, s, x, y, size, h, face=JP, vert=False, a=255):
    f = skia.Font(face, size)
    if vert:
        for i, ch in enumerate(s):
            c.drawString(ch, x - f.measureText(ch) / 2, y + i * size * 1.06, f, F(h, a))
    else:
        c.drawString(s, x - f.measureText(s) / 2, y, f, F(h, a))


def brush(c, w, h, rng, col, n, a=26):
    """Loose gouache strokes so no wall is one flat colour."""
    for _ in range(n):
        x, y, L, t = rng.uniform(0, w), rng.uniform(0, h), rng.uniform(.1, .5) * w, rng.uniform(.01, .05) * h
        c.drawRect(R(x - L / 2, y, L, t), F(col, a))


def facades():
    for look, (walls, dark, lit, share, trim) in LOOK.items():
        for v, wall in enumerate(walls):
            rng = np.random.default_rng(v + 10)
            s, c = surf(1024, 1024, wall)                       # 24 x 24 m
            m = 1024 / 24
            brush(c, 1024, 1024, rng, trim, 40)
            brush(c, 1024, 1024, rng, dark, 40)
            fh, bw = (3, 2.4) if v % 2 == 0 else (3, 3.0)
            for j in range(8):
                c.drawRect(R(0, (j * fh + 2.72) * m, 1024, .16 * m), F(trim))
                for i in range(int(24 / bw)):
                    x, y = (i * bw + bw * .18) * m, (j * fh + .7) * m
                    w, h = bw * .64 * m, 1.55 * m
                    on = rng.random() < share
                    c.drawRect(R(x - 3, y - 3, w + 6, h + 6), F(dark))
                    c.drawRect(R(x, y, w, h), F(lit[int(rng.integers(len(lit)))] if on else dark, 255 if on else 255))
                    if on and rng.random() < .5:                # curtain, somebody home
                        c.drawRect(R(x, y, w * rng.uniform(.2, .5), h), F(wall, 120))
                    if not on:
                        c.drawPath(skia.Path().moveTo(x, y + h).lineTo(x + w * .5, y).lineTo(x + w * .75, y).lineTo(x + w * .25, y + h).close(), F(trim, 60))
                    c.drawLine(x + w / 2, y, x + w / 2, y + h, S(dark, 3))
                    if v % 2 and rng.random() < .35:            # air conditioner on the wall
                        c.drawRect(R(x + w * .2, y + h + 6, w * .5, .55 * m), F(trim))
                        c.drawCircle(x + w * .45, y + h + 6 + .27 * m, .19 * m, F(dark))
            save(s, f'fac_{look}_{v}')
    for look, (wall, dk, lit, edge) in CAND.items():            # candle towers: a body of light with floors
        rng = np.random.default_rng(3)
        s, c = surf(1024, 1024, wall)                           # 48 x 48 m
        m = 1024 / 48
        for j in range(16):
            for i in range(12):
                on = rng.random() < .34
                c.drawRect(R((i * 4 + .7) * m, (j * 3 + .6) * m, 2.6 * m, 1.7 * m), F(lit if on else dk, 255 if on else 190))
        save(s, f'cand_{look}')
        s, c = surf(512, 1024, wall)                            # the Great Candle: glowing bands
        for j in range(26):
            c.drawRect(R(0, j * 40, 512, 5), F(edge, 150))
        for i in range(9):
            c.drawRect(R(i * 60 + 10, 0, 16, 1024), F(edge, 90))
        for _ in range(170):
            i, j = rng.integers(9), rng.integers(26)
            c.drawRect(R(i * 60 + 32, j * 40 + 12, 24, 20), F(lit, 235))
        save(s, f'great_{look}')


SIGNS = [('酒場', 'ff5a6a', '2a0c20'), ('ミーム', '5ae0ff', '0c2040'), ('カラオケ', 'ffd24a', '40180c'), ('ホドル', '7dff8a', '0c3024'), ('薬', '8affc0', '0a3a30'), ('月へ', 'ffe27a', '2a1450'),
         ('ゲーム', 'ff7ae0', '300c40'), ('食堂', 'ffb05a', '3a140c'), ('買', '7dff8a', '0c3024'), ('ホテル', 'c8a0ff', '1c1040')]


def signs():
    for i, (t, h, bg) in enumerate(SIGNS):
        n = len(t)
        s, c = surf(256, 200 * n + 60, bg)
        c.drawRect(R(12, 12, 232, 200 * n + 36), S(h, 10))
        txt(c, t, 128, 190, 188, h, vert=True)
        save(s, f'sign_{i}')
    for look in LOOK:
        wall, dark, lit, share, trim = LOOK[look]
        rng = np.random.default_rng(5)
        s, c = surf(2048, 512, wall[1])                         # shop strip 24 x 6 m... drawn 4 m high
        m = 2048 / 24
        names = ['らーめん', '質屋', '本', '花', 'パン', '時計']
        for i in range(6):
            x = i * 4 * m
            on = look in ('night', 'hope', 'dawn') and i != 1
            c.drawRect(R(x + .15 * m, .1 * m, 3.7 * m, .95 * m), F(['c8404a', '3a7ab8', '4a9a6a', 'e08a3a', '8a5ab8', 'd8a83a'][i] if look not in ('dead', 'red') else (trim if i % 2 else dark)))
            txt(c, names[i], x + 2 * m, .88 * m, .74 * m, 'fff4dc' if look != 'dead' else dark)
            if on:
                c.drawRect(R(x + .3 * m, 1.4 * m, 3.4 * m, 3.2 * m), F(lit[0]))
                for k in range(5):
                    c.drawRect(R(x + (.45 + k * .66) * m, (2.4 + .3 * rng.random()) * m, .5 * m, 2 * m), F(dark, 120))
                c.drawLine(x + 2 * m, 1.4 * m, x + 2 * m, 4.6 * m, S(dark, 8))
            else:                                               # shutters down
                c.drawRect(R(x + .3 * m, 1.4 * m, 3.4 * m, 4.6 * m), F(trim))
                for k in range(22):
                    c.drawRect(R(x + .3 * m, (1.4 + k * .2) * m, 3.4 * m, .05 * m), F(dark, 150))
        save(s, f'shop_{look}')


def ground():
    rng = np.random.default_rng(3)
    N = 2048
    m = N / 20
    s, c = surf(N, N, '7a7c94')                                 # road, 20 x 20 m, x across, y along
    brush(c, N, N, rng, '8c8ea4', 90, 40)
    brush(c, N, N, rng, '686a84', 90, 40)
    for x in (3.0, 17.0):
        c.drawRect(R(x * m - 8, 0, 16, N), F('f0ece0'))
    for y in range(0, 20, 5):
        c.drawRect(R(10 * m - 8, y * m, 16, 2.6 * m), F('f0ece0'))
    for _ in range(16):
        x, y = rng.uniform(0, N, 2)
        p = skia.Path()
        p.moveTo(x, y)
        a = rng.uniform(0, 6.3)
        for _ in range(6):
            a += rng.normal(0, .6)
            x, y = x + math.cos(a) * m * .5, y + math.sin(a) * m * .5
            p.lineTo(x, y)
        c.drawPath(p, S('50526c', 5))
    save(s, 'road')
    c.clear(0xff7a7c94)
    for i in range(10):
        c.drawRect(R((3.2 + i * 1.4) * m, 0, .8 * m, N), F('f0ece0'))
    save(s, 'zebra')
    s, c = surf(N, N, 'a08c98')                                 # roof slabs, 20 x 20 m
    for i in range(10):
        for j in range(10):
            c.drawRect(R(i * 2 * m, j * 2 * m, 2 * m, 2 * m), F('000000' if rng.random() < .5 else 'ffffff', int(rng.uniform(0, 20))))
    brush(c, N, N, rng, 'b8a4aa', 60, 30)
    brush(c, N, N, rng, '887484', 60, 34)
    for i in range(11):
        c.drawLine(i * 2 * m, 0, i * 2 * m, N, S('6c5870', 7))
        c.drawLine(0, i * 2 * m, N, i * 2 * m, S('6c5870', 7))
    c.drawCircle(N / 2, N / 2, 5.2 * m, S('f0e4d0', 22))
    save(s, 'roof')
    s, c = surf(1024, 1024, '6a6c88')                           # alley paving 8 x 8 m
    for j in range(16):
        for i in range(9):
            x = i * 128 - (64 if j % 2 else 0)
            c.drawRect(R(x + 3, j * 64 + 3, 122, 58), F('787a98' if rng.random() < .5 else '7e80a0'))
    save(s, 'paving')


def stall():
    s, c = surf(2048, 512, 'c8323a')                            # noren 4.4 x 1.1 m, five cloths, transparent slits drawn as gaps
    for i, ch in enumerate('ラーメン'):
        txt(c, ch, 256 + 512 * i, 372, 330, 'fff4dc')
    for i in range(5):
        c.drawRect(R(i * 512 - 5, 40, 10, 480), F('5c1020'))
    c.drawRect(R(0, 0, 2048, 34), F('8a1c2a'))
    save(s, 'noren')
    s, c = surf(1024, 512, 'a8703c')                            # wooden back wall with menu strips
    for i in range(16):
        c.drawRect(R(i * 64, 0, 3, 512), F('7a4c28'))
    for i, t in enumerate(['醤油', '味噌', '塩', '餃子', '煮卵', '麦茶', '月見', '特盛']):
        c.drawRect(R(70 + i * 116, 60, 76, 250), F('fff0d0'))
        txt(c, t, 108 + i * 116, 140, 70, '3a2030', vert=True)
        c.drawRect(R(70 + i * 116, 290, 76, 20), F('d8404a'))
    save(s, 'menu')
    s, c = surf(1024, 1024, 'e8a04a')                           # a bowl from above
    c.clear(0)
    c.drawCircle(512, 512, 506, F('d83a3a'))
    c.drawCircle(512, 512, 470, F('fff0dc'))
    c.drawCircle(512, 512, 440, F('e09038'))
    c.save()
    c.clipPath(skia.Path().addCircle(512, 512, 440), skia.ClipOp.kIntersect, True)
    rng = np.random.default_rng(2)
    for i in range(34):                                         # noodles
        p = skia.Path()
        y = 380 + i * 12
        p.moveTo(130, y)
        p.cubicTo(300, y + rng.uniform(-90, 90), 640, y + rng.uniform(-90, 90), 900, y + rng.uniform(-40, 40))
        c.drawPath(p, S('b86a20', 13))
        c.drawPath(p, S('ffe08a', 8))
    for _ in range(26):
        x, y = rng.uniform(140, 880, 2)
        c.drawCircle(x, y, rng.uniform(6, 26), F('f4c060', 130))
    c.restore()
    c.drawRect(R(640, 90, 240, 300), F('1c3a34'))               # nori
    c.drawOval(R(160, 200, 280, 220), F('fffaf0'))              # egg
    c.drawOval(R(214, 246, 170, 130), F('ffa830'))
    c.drawOval(R(430, 130, 220, 200), F('fff8f4'))              # naruto
    p = skia.Path()
    for i in range(60):
        a, r = i * .22, 8 + i * 1.15
        q = (540 + math.cos(a) * r, 230 + math.sin(a) * r * .9)
        p.moveTo(*q) if i == 0 else p.lineTo(*q)
    c.drawPath(p, S('ff6a9a', 15))
    for _ in range(40):
        x, y = rng.uniform(220, 800), rng.uniform(560, 860)
        c.drawCircle(x, y, 13, F('5cb84a'))
        c.drawCircle(x, y, 6, F('c8f0a0'))
    save(s, 'bowl')
    s, c = surf(1024, 256, '000000')
    c.clear(0)
    for i, ch in enumerate('MEME'):
        txt(c, ch, 128 + 256 * i, 236, 290, 'ffffff')
    save(s, 'meme')


if __name__ == '__main__':
    facades()
    signs()
    ground()
    stall()
