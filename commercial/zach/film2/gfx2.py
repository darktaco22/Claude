"""Flat graphics for film 2's props and screens (PIL).   python3 gfx2.py FONTS_DIR OUT_DIR
Generic on purpose: no real brand, game or app is copied. Gamer tags and chat handles are made up."""
import os
import random
import sys

from PIL import Image, ImageDraw, ImageFont

FD, OUT = sys.argv[1], sys.argv[2]
os.makedirs(OUT, exist_ok=True)
DJ = '/usr/share/fonts/truetype/dejavu/'


def F(name, size):
    if name in ('sans', 'bold', 'mono'):
        f = {'sans': 'DejaVuSans.ttf', 'bold': 'DejaVuSans-Bold.ttf', 'mono': 'DejaVuSansMono.ttf'}[name]
        return ImageFont.truetype(DJ + f, size)
    return ImageFont.truetype(os.path.join(FD, name), size)


def ctext(d, xy, s, font, fill, anchor='mm', **kw):
    d.text(xy, s, font=font, fill=fill, anchor=anchor, **kw)


# ---------------------------------------------------------------- eye-tracking keyboard (1280x800)
def eyetrack():
    W, H = 1280, 800
    im = Image.new('RGB', (W, H), (18, 22, 30))
    d = ImageDraw.Draw(im)
    d.rectangle((40, 30, W - 40, 150), fill=(240, 240, 236))
    d.text((70, 62), 'h', font=F('mono', 60), fill=(20, 20, 20))
    d.rectangle((112, 60, 118, 128), fill=(20, 20, 20))                 # text cursor after "h"
    rows = ['QWERTYUIOP', 'ASDFGHJKL', 'ZXCVBNM']
    kw, kh = 112, 150
    for r, row in enumerate(rows):
        x0 = (W - len(row) * kw) / 2
        for c, ch in enumerate(row):
            x, y = x0 + c * kw, 190 + r * (kh + 14)
            d.rounded_rectangle((x + 6, y, x + kw - 6, y + kh), 14, fill=(48, 56, 70))
            ctext(d, (x + kw / 2, y + kh / 2), ch, F('bold', 64), (230, 235, 240))
    d.text((60, H - 60), 'gaze to select  |  dwell 1.0 s', font=F('sans', 26), fill=(120, 130, 150))
    im.save(f'{OUT}/eyetrack.png')
    # key centres (px) for the gaze highlight: E then L
    return {ch: ((W - len(row) * kw) / 2 + row.index(ch) * kw + kw / 2, 190 + r * (kh + 14) + kh / 2)
            for r, row in enumerate(rows) for ch in row}


# ---------------------------------------------------------------- TV game screens (1280x720)
def tv_game(win):
    W, H = 1280, 720
    rnd = random.Random(7 if win else 8)
    im = Image.new('RGB', (W, H), (70, 110, 150))
    d = ImageDraw.Draw(im)
    for y in range(H):                                                   # sky to sand
        t = y / H
        col = (int(80 + 110 * t), int(120 + 70 * t), int(170 - 60 * t)) if t < 0.55 else (150, 125, 85)
        d.line((0, y, W, y), fill=col)
    for k in range(14):                                                  # blocky arena
        x, w, h = rnd.randint(0, W), rnd.randint(60, 220), rnd.randint(80, 300)
        d.rectangle((x, int(H * 0.55) - h, x + w, int(H * 0.55)), fill=(rnd.randint(60, 110),) * 3)
    d.rectangle((W // 2 - 3, H // 2 - 22, W // 2 + 3, H // 2 + 22), fill=(255, 255, 255))
    d.rectangle((W // 2 - 22, H // 2 - 3, W // 2 + 22, H // 2 + 3), fill=(255, 255, 255))
    feed = ['DeadManRolln  >  xX_n00bslayer_Xx', 'DeadManRolln  >  TryHard_Tyler', 'DeadManRolln  >  sweatlord99']
    for i, s in enumerate(feed):
        d.rectangle((W - 560, 30 + i * 46, W - 20, 66 + i * 46), fill=(0, 0, 0))
        d.text((W - 548, 36 + i * 46), s, font=F('bold', 24), fill=(255, 230, 120))
    if win:
        d.rectangle((0, 250, W, 470), fill=(0, 0, 0))
        ctext(d, (W / 2, 335), 'VICTORY', F('Anton-Regular.ttf', 150), (255, 210, 60))
        ctext(d, (W / 2, 432), 'no controller detected', F('bold', 34), (220, 220, 220))
    im.save(f'{OUT}/tv_{"win" if win else "play"}.png')


# ---------------------------------------------------------------- 5K banner and start arch (2400x500)
def race_banner():
    W, H = 2400, 500
    im = Image.new('RGB', (W, H), (190, 20, 40))
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W, 40), fill=(250, 250, 250))
    d.rectangle((0, H - 40, W, H), fill=(250, 250, 250))
    ctext(d, (W / 2, H / 2 - 30), '#ENDALS  5K', F('Anton-Regular.ttf', 260), (255, 255, 255))
    ctext(d, (W / 2, H / 2 + 165), 'HELP US FIGHT THE GOOD FIGHT', F('bold', 62), (255, 240, 200))
    im.save(f'{OUT}/race_banner.png')
    im = Image.new('RGB', (1600, 300), (20, 30, 60))
    d = ImageDraw.Draw(im)
    ctext(d, (800, 150), 'FINISH', F('Anton-Regular.ttf', 230), (255, 255, 255))
    im.save(f'{OUT}/race_finish.png')


# ---------------------------------------------------------------- the flag (1900x1000, 13 stripes, 50 stars)
def flag():
    W, H = 1900, 1000
    im = Image.new('RGB', (W, H), (255, 255, 255))
    d = ImageDraw.Draw(im)
    sh = H / 13
    for i in range(13):
        if i % 2 == 0:
            d.rectangle((0, int(i * sh), W, int((i + 1) * sh)), fill=(178, 34, 52))
    cw, ch = int(W * 0.4), int(sh * 7)
    d.rectangle((0, 0, cw, ch), fill=(60, 59, 110))
    f = F('bold', 44)
    for r in range(9):
        n = 6 if r % 2 == 0 else 5
        for c in range(n):
            x = (c + (0.5 if r % 2 == 0 else 1.0)) * cw / 6
            y = (r + 0.5) * ch / 9
            ctext(d, (x, y), '\u2605', f, (255, 255, 255))
    im.save(f'{OUT}/flag.png')


# ---------------------------------------------------------------- crossing signal faces (256x256)
def signals():
    for name, col, glyph in (('sig_stop', (255, 90, 30), '\u270b'), ('sig_walk', (240, 240, 240), 'WALK')):
        im = Image.new('RGB', (256, 256), (8, 8, 8))
        d = ImageDraw.Draw(im)
        if glyph == 'WALK':
            ctext(d, (128, 128), 'WALK', F('Anton-Regular.ttf', 90), col)
        else:
            d.rounded_rectangle((70, 60, 186, 200), 30, fill=col)       # a plain raised-hand block
            for k in range(4):
                d.rounded_rectangle((70 + k * 29, 22, 92 + k * 29, 90), 10, fill=col)
        im.save(f'{OUT}/{name}.png')


# ---------------------------------------------------------------- old eye tracker box label (600x400)
def box_label():
    im = Image.new('RGB', (600, 400), (176, 136, 90))
    d = ImageDraw.Draw(im)
    ctext(d, (300, 150), 'NOT EVEN IN', F('Anton-Regular.ttf', 80), (40, 25, 15))
    ctext(d, (300, 250), 'THE SAME LEAGUE', F('Anton-Regular.ttf', 80), (40, 25, 15))
    im.save(f'{OUT}/box_label.png')


# ---------------------------------------------------------------- phone home screen (600x1300), generic icons
def phone_home():
    W, H = 600, 1300
    im = Image.new('RGB', (W, H), (20, 24, 40))
    d = ImageDraw.Draw(im)
    for y in range(H):
        t = y / H
        d.line((0, y, W, y), fill=(int(40 + 90 * t), int(30 + 40 * t), int(90 + 60 * t)))
    ctext(d, (W / 2, 170), '9:41', F('bold', 120), (255, 255, 255))
    rnd = random.Random(3)
    for r in range(5):
        for c in range(4):
            x, y = 60 + c * 130, 380 + r * 160
            col = tuple(rnd.randint(60, 255) for _ in range(3))
            d.rounded_rectangle((x, y, x + 96, y + 96), 24, fill=col)
    d.rounded_rectangle((40, H - 190, W - 40, H - 60), 40, fill=(255, 255, 255, 60))
    im.save(f'{OUT}/phone_home.png')


if __name__ == '__main__':
    keys = eyetrack()
    import json
    json.dump(keys, open(f'{OUT}/eyetrack_keys.json', 'w'))
    tv_game(False)
    tv_game(True)
    race_banner()
    flag()
    signals()
    box_label()
    phone_home()
    print('wrote', sorted(os.listdir(OUT)))
