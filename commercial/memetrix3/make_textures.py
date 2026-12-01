#!/usr/bin/env python3
"""Generate the procedural textures the Episode 3 sets use (system Python + PIL; Blender's Python has no PIL).

    python3 make_textures.py            -> $W/tex3/*.png

Screens (candlestick charts, terminal logs, a red alert), warning signs, a whiteboard with hand-drawn charts,
pizza-box lids, energy-drink labels, an oil-stain decal and wall grime.
"""
import math
import os
import random

from PIL import Image, ImageDraw, ImageFilter, ImageFont

W = os.environ.get('W', os.path.expanduser('~/mx_work'))
OUT = os.path.join(W, 'tex3')
FONT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets', 'rubik.ttf')
os.makedirs(OUT, exist_ok=True)


def font(size):
    try:
        return ImageFont.truetype(FONT, size)
    except Exception:
        return ImageFont.load_default()


def chart(name, seed, trend, color_up=(40, 230, 110), color_dn=(240, 60, 50)):
    rng = random.Random(seed)
    im = Image.new('RGB', (1024, 640), (6, 10, 14))
    d = ImageDraw.Draw(im)
    for y in range(40, 640, 60):
        d.line([(0, y), (1024, y)], fill=(18, 28, 34))
    for x in range(0, 1024, 80):
        d.line([(x, 40), (x, 640)], fill=(18, 28, 34))
    p = 320.0
    for i in range(46):
        o = p
        p = max(60, min(600, p - trend * 6 + rng.gauss(0, 18)))
        hi, lo = min(o, p) - rng.uniform(4, 22), max(o, p) + rng.uniform(4, 22)
        x = 20 + i * 21
        up = p < o
        col = color_up if up else color_dn
        d.line([(x + 6, hi), (x + 6, lo)], fill=col, width=2)
        d.rectangle([x, min(o, p), x + 12, max(o, p) + 1], fill=col)
    d.rectangle([0, 0, 1024, 36], fill=(12, 18, 24))
    d.text((14, 6), '$MEME / USDT  1m', fill=(200, 220, 230), font=font(22))
    d.text((760, 6), ('+' if trend < 0 else '-') + '%.1f%%' % (abs(trend) * 7.3), fill=color_up if trend < 0 else color_dn,
           font=font(22))
    im.save(os.path.join(OUT, name))


def terminal(name, seed):
    rng = random.Random(seed)
    im = Image.new('RGB', (1024, 640), (2, 8, 4))
    d = ImageDraw.Draw(im)
    f = font(20)
    lines = ['> hashrate 412.8 MH/s   rigs 64/64 online', '> pool: memetrix-pool.local  shares accepted 99.2%',
             '> temp GPU07 81C  fan 92%', '> WARN: wallet drain detected 0x7f3a..e91c', '> sync block 18,402,117',
             '> liquidation engine: ARMED', '> trace route ... EXCHANGE', '> anon@farm:~$ _']
    y = 14
    for k in range(26):
        s = rng.choice(lines) if k < 25 else lines[-1]
        col = (60, 240, 120) if 'WARN' not in s and 'ARMED' not in s else (250, 80, 60)
        d.text((14, y), s, fill=col, font=f)
        y += 24
    im.save(os.path.join(OUT, name))


def alert(name):
    im = Image.new('RGB', (1024, 640), (40, 0, 0))
    d = ImageDraw.Draw(im)
    for k in range(0, 1024, 64):
        d.polygon([(k, 0), (k + 32, 0), (k - 160, 640), (k - 192, 640)], fill=(70, 0, 0))
    d.text((120, 230), 'LIQUIDATION', fill=(255, 60, 40), font=font(120))
    d.text((300, 380), 'MARGIN CALL  -  SELL ALL', fill=(255, 200, 190), font=font(40))
    im.save(os.path.join(OUT, name))


def sign(name, text, sub, bg, fg, border=(20, 20, 20), w=800, h=560):
    im = Image.new('RGB', (w, h), bg)
    d = ImageDraw.Draw(im)
    d.rectangle([12, 12, w - 12, h - 12], outline=border, width=14)
    d.rectangle([12, 12, w - 12, 150], fill=border)
    d.text((40, 32), text, fill=bg, font=font(86))
    yy = 200
    for line in sub:
        d.text((40, yy), line, fill=fg, font=font(54))
        yy += 76
    im = im.filter(ImageFilter.GaussianBlur(0.6))
    im.save(os.path.join(OUT, name))


def whiteboard(name):
    rng = random.Random(3)
    im = Image.new('RGB', (1200, 800), (236, 238, 236))
    d = ImageDraw.Draw(im)
    d.line([(80, 700), (1120, 700)], fill=(30, 30, 40), width=5)
    d.line([(80, 700), (80, 80)], fill=(30, 30, 40), width=5)
    pts, y = [], 600
    for x in range(90, 1110, 30):
        y += rng.gauss(-6 if x < 700 else 9, 14)
        pts.append((x, max(100, min(690, y))))
    d.line(pts, fill=(20, 140, 60), width=6)
    d.line([(700, 90), (700, 700)], fill=(200, 30, 30), width=4)
    d.text((712, 100), 'RUG?', fill=(200, 30, 30), font=font(64))
    d.text((120, 110), 'HODL', fill=(20, 60, 160), font=font(80))
    d.text((860, 560), 'EXIT LIQ.', fill=(30, 30, 40), font=font(46))
    d.ellipse([840, 520, 1160, 640], outline=(200, 30, 30), width=5)
    for k in range(40):                                   # ghosting of old wiped writing
        x, y = rng.randint(60, 1140), rng.randint(60, 760)
        d.line([(x, y), (x + rng.randint(20, 120), y + rng.randint(-8, 8))], fill=(214, 216, 214), width=3)
    im.save(os.path.join(OUT, name))


def pizza(name):
    im = Image.new('RGB', (512, 512), (196, 160, 112))
    d = ImageDraw.Draw(im)
    d.ellipse([90, 90, 422, 422], outline=(170, 30, 30), width=10)
    d.text((140, 210), 'PIZZA', fill=(170, 30, 30), font=font(70))
    d.text((150, 300), 'HOT & FRESH', fill=(120, 40, 30), font=font(30))
    for k in range(6):                                    # grease spots
        x, y, r = random.randint(40, 470), random.randint(40, 470), random.randint(10, 40)
        d.ellipse([x - r, y - r, x + r, y + r], fill=(176, 138, 92))
    im.save(os.path.join(OUT, name))


def can(name, color, text):
    im = Image.new('RGB', (512, 256), color)
    d = ImageDraw.Draw(im)
    d.rectangle([0, 90, 512, 170], fill=(15, 15, 15))
    d.text((40, 96), text, fill=(240, 240, 240), font=font(56))
    im.save(os.path.join(OUT, name))


def sell_eye(name):
    """The Liquidators' eye: a glowing red iris with a dark slit; the scrolling sell-price band is a separate
    ticker texture (sell_ticker.png) that the eye material scrolls across it."""
    im = Image.new('RGB', (512, 512), (0, 0, 0))
    d = ImageDraw.Draw(im)
    for r in range(256, 0, -4):
        k = r / 256
        d.ellipse([256 - r, 256 - r, 256 + r, 256 + r], fill=(int(255 * (1 - 0.6 * k) ** 0.6), int(40 * (1 - k)), int(20 * (1 - k))))
    d.ellipse([20, 20, 492, 492], outline=(40, 0, 0), width=22)
    im.save(os.path.join(OUT, name))


def ticker(name):
    im = Image.new('RGB', (2048, 128), (0, 0, 0))
    d = ImageDraw.Draw(im)
    rng = random.Random(9)
    x = 10
    while x < 2000:
        s = 'SELL %.4f' % rng.uniform(0.0001, 0.09)
        d.text((x, 22), s, fill=(255, 235, 220), font=font(80))
        x += 520
    im.save(os.path.join(OUT, name))


def stripes(name):
    """Hammock canvas: faded multicolour stripes with a woven grain."""
    rng = random.Random(4)
    im = Image.new('RGB', (512, 512), (220, 210, 190))
    d = ImageDraw.Draw(im)
    cols = [(196, 60, 40), (230, 170, 50), (40, 120, 150), (230, 220, 200), (60, 140, 80)]
    x = 0
    while x < 512:
        w = rng.choice((18, 30, 44, 10))
        d.rectangle([x, 0, x + w, 512], fill=rng.choice(cols))
        x += w
    for y in range(0, 512, 3):
        d.line([(0, y), (512, y)], fill=(0, 0, 0), width=1)
    im = Image.blend(im, Image.new('RGB', im.size, (200, 190, 170)), 0.35).filter(ImageFilter.GaussianBlur(0.7))
    im.save(os.path.join(OUT, name))


def facade(name, seed, lit=0.35, tint=(255, 214, 150)):
    """A tower facade at dusk: a grid of windows on dark cladding, some lit warm, some cold, mullions and floor
    bands; tiles vertically and horizontally."""
    rng = random.Random(seed)
    im = Image.new('RGB', (512, 1024), (24, 26, 32))
    d = ImageDraw.Draw(im)
    cols, rows = 8, 24
    cw, rh = 512 // cols, 1024 // rows
    for r in range(rows):
        d.rectangle([0, r * rh, 512, r * rh + 5], fill=(40, 42, 50))           # floor bands
        for c in range(cols):
            x0, y0 = c * cw + 6, r * rh + 10
            on = rng.random() < lit
            col = tuple(int(v * rng.uniform(0.7, 1.0)) for v in (tint if rng.random() < 0.8 else (150, 200, 255))) \
                if on else (rng.randint(10, 22), rng.randint(14, 26), rng.randint(22, 36))
            d.rectangle([x0, y0, x0 + cw - 12, y0 + rh - 16], fill=col)
    im.save(os.path.join(OUT, name))


def stain(name, seed):
    rng = random.Random(seed)
    im = Image.new('RGBA', (512, 512), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for k in range(60):
        x, y = 256 + rng.gauss(0, 60), 256 + rng.gauss(0, 60)
        r = rng.uniform(10, 70)
        d.ellipse([x - r, y - r, x + r, y + r], fill=(10, 8, 6, int(rng.uniform(20, 70))))
    im = im.filter(ImageFilter.GaussianBlur(10))
    im.save(os.path.join(OUT, name))


if __name__ == '__main__':
    for k, tr in enumerate((1.4, -0.8, 2.2, 0.6, -1.2, 1.8)):
        chart('screen_chart%d.png' % k, k + 11, tr)
    for k in range(3):
        terminal('screen_term%d.png' % k, k + 5)
    alert('screen_alert.png')
    sign('sign_voltage.png', 'DANGER', ['HIGH VOLTAGE', 'KEEP OUT'], (240, 200, 20), (20, 20, 20))
    sign('sign_auth.png', 'NOTICE', ['AUTHORIZED', 'PERSONNEL ONLY'], (235, 235, 235), (20, 40, 120), border=(20, 40, 120))
    sign('sign_nosmoke.png', 'WARNING', ['NO SMOKING', 'NO OPEN FLAME'], (235, 235, 235), (180, 20, 20), border=(180, 20, 20))
    sign('sign_hearing.png', 'CAUTION', ['HEARING', 'PROTECTION'], (240, 200, 20), (20, 20, 20))
    whiteboard('whiteboard.png')
    pizza('pizza_lid.png')
    can('can_green.png', (30, 160, 60), 'MOON FUEL')
    can('can_blue.png', (30, 80, 200), 'DEGEN+')
    can('can_red.png', (190, 30, 30), 'PUMP!')
    sell_eye('sell_eye.png')
    stripes('hammock_stripes.png')
    for k in range(4):
        facade('facade%d.png' % k, 40 + k, lit=0.25 + 0.1 * k)
    ticker('sell_ticker.png')
    for k in range(3):
        stain('stain%d.png' % k, k)
    print('textures ->', OUT)
