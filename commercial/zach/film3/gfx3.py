"""Flat graphics for film 3's screens, signs and props (PIL).   python3 gfx3.py FONTS_DIR OUT_DIR
All generic: the game is an original cartoon battle-royale (no real game's art or names), the apps and chat handles are
made up. Zach's own handle (@DeadManRolln) is public and his."""
import math
import os
import random
import sys

from PIL import Image, ImageDraw, ImageFilter, ImageFont

FD, OUT = sys.argv[1], sys.argv[2]
os.makedirs(OUT, exist_ok=True)
DJ = '/usr/share/fonts/truetype/dejavu/'


def F(name, size):
    if name in ('sans', 'bold', 'mono'):
        f = {'sans': 'DejaVuSans.ttf', 'bold': 'DejaVuSans-Bold.ttf', 'mono': 'DejaVuSansMono-Bold.ttf'}[name]
        return ImageFont.truetype(DJ + f, size)
    return ImageFont.truetype(os.path.join(FD, name), size)


def ct(d, xy, s, font, fill, anchor='mm', **kw):
    d.text(xy, s, font=font, fill=fill, anchor=anchor, **kw)


def save(im, name):
    im.save(os.path.join(OUT, name))
    print('wrote', name)


# ---------------------------------------------------------------- nook: eye-tracker keyboard, one key lit (1280x800)
def tracker(lit=None, typed='', name='trk'):
    W, H = 1280, 800
    im = Image.new('RGB', (W, H), (236, 240, 244))
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W, 150), fill=(255, 255, 255))
    d.text((60, 46), typed + '|', font=F('mono', 62), fill=(25, 30, 40))
    rows = ['QWERTYUIOP', 'ASDFGHJKL', 'ZXCVBNM']
    kw, kh = 116, 170
    for r, row in enumerate(rows):
        x0 = (W - len(row) * kw) / 2
        for c, ch in enumerate(row):
            x, y = x0 + c * kw, 180 + r * (kh + 22)
            on = ch == lit
            d.rounded_rectangle((x + 7, y, x + kw - 7, y + kh), 18, fill=(255, 196, 40) if on else (60, 70, 88))
            ct(d, (x + kw / 2, y + kh / 2), ch, F('bold', 70), (30, 30, 30) if on else (232, 236, 242))
    save(im, f'{name}.png')


def phone_call():
    W, H = 600, 1200
    im = Image.new('RGB', (W, H), (8, 10, 16))
    d = ImageDraw.Draw(im)
    for y in range(H):
        g = int(20 + 30 * y / H)
        d.line((0, y, W, y), fill=(g // 3, g // 2, g))
    ct(d, (W / 2, 230), 'incoming call', F('sans', 40), (190, 200, 220))
    ct(d, (W / 2, 330), 'NEURALINK', F('Anton-Regular.ttf', 110), (255, 255, 255))
    d.ellipse((W / 2 - 110, 470, W / 2 + 110, 690), outline=(255, 255, 255), width=8)
    ct(d, (W / 2, 580), '?', F('Anton-Regular.ttf', 150), (255, 255, 255))
    d.ellipse((90, 950, 230, 1090), fill=(225, 50, 50))
    d.ellipse((370, 950, 510, 1090), fill=(40, 200, 90))
    save(im, 'f3_phone_call.png')


# ---------------------------------------------------------------- recruit: holo screens (blue line art on black)
def holo(kind):
    W, H = 900, 900
    im = Image.new('RGB', (W, H), (0, 0, 0))
    d = ImageDraw.Draw(im)
    c = (80, 200, 255)
    # a head in profile with the brain
    d.ellipse((260, 180, 640, 560), outline=c, width=6)
    d.polygon([(300, 470), (330, 690), (520, 690), (560, 560)], outline=c)
    for i in range(7):
        d.arc((330 + i * 8, 230 + i * 6, 570 - i * 8, 430 - i * 4), 190, 350, fill=(60, 140, 220), width=3)
    if kind == 'chip':
        d.rectangle((420, 240, 480, 280), outline=(255, 220, 80), width=6)
        ct(d, (450, 120), 'N1 IMPLANT', F('bold', 52), (255, 220, 80))
    else:
        ct(d, (450, 120), 'STEP 1: DRILL', F('bold', 52), c)
    ct(d, (450, 800), 'VOLUNTEERS WANTED', F('Anton-Regular.ttf', 70), c)
    save(im.filter(ImageFilter.GaussianBlur(0.8)), f'f3_holo_{kind}.png')


def tent_sign():
    W, H = 1200, 400
    im = Image.new('RGB', (W, H), (240, 240, 235))
    d = ImageDraw.Draw(im)
    d.rectangle((10, 10, W - 10, H - 10), outline=(20, 20, 20), width=10)
    ct(d, (W / 2, 140), 'VOLUNTEERS', F('Anton-Regular.ttf', 150), (20, 20, 20))
    ct(d, (W / 2, 300), 'brain computer interface study  ·  free snacks', F('bold', 44), (160, 30, 30))
    save(im, 'f3_tent_sign.png')


# ---------------------------------------------------------------- clean room
def deli(n):
    W, H = 800, 400
    im = Image.new('RGB', (W, H), (12, 12, 12))
    d = ImageDraw.Draw(im)
    ct(d, (W / 2, 70), 'NOW SERVING', F('bold', 58), (255, 255, 255))
    ct(d, (W / 2, 250), f'{n:02d}', F('mono', 230), (255, 40, 30))
    save(im, f'f3_deli_{n}.png')


def cure404():
    W, H = 1280, 720
    im = Image.new('RGB', (W, H), (12, 18, 30))
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W, 70), fill=(30, 40, 60))
    d.text((30, 18), 'medical.search  /  ALS  /  cure', font=F('mono', 32), fill=(160, 180, 210))
    ct(d, (W / 2, 300), '404', F('Anton-Regular.ttf', 300), (255, 70, 60))
    ct(d, (W / 2, 520), 'CURE NOT FOUND', F('Anton-Regular.ttf', 110), (240, 240, 240))
    ct(d, (W / 2, 640), 'try again later', F('sans', 40), (140, 150, 170))
    save(im, 'f3_cure404.png')


def phone_apps():
    W, H = 600, 1200
    im = Image.new('RGB', (W, H), (20, 26, 44))
    d = ImageDraw.Draw(im)
    rnd = random.Random(3)
    cols = [(240, 80, 80), (80, 180, 250), (90, 210, 120), (250, 190, 60), (180, 110, 240), (250, 130, 200)]
    for i in range(20):
        x, y = 60 + (i % 4) * 125, 160 + (i // 4) * 160
        d.rounded_rectangle((x, y, x + 100, y + 100), 24, fill=rnd.choice(cols))
    d.rounded_rectangle((40, 980, 560, 1120), 40, fill=(255, 255, 255))
    ct(d, (300, 1050), 'texting with my brain lol', F('bold', 34), (20, 20, 20))
    save(im, 'f3_phone_apps.png')


def firmware():
    W, H = 1000, 260
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    ct(d, (W / 2, 60), 'FIRMWARE UPDATE  v22.0', F('bold', 56), (120, 230, 255, 255))
    d.rounded_rectangle((40, 130, W - 40, 220), 20, outline=(120, 230, 255, 255), width=8)
    save(im, 'f3_firmware.png')


# ---------------------------------------------------------------- den / gamer / arena
def laptop_wake():
    W, H = 1280, 800
    im = Image.new('RGB', (W, H))
    d = ImageDraw.Draw(im)
    for y in range(H):
        d.line((0, y, W, y), fill=(int(40 + 60 * y / H), int(20 + 40 * y / H), int(90 + 80 * y / H)))
    ct(d, (W / 2, 330), '10:47', F('sans', 200), (255, 255, 255))
    ct(d, (W / 2, 470), 'welcome back', F('sans', 50), (230, 230, 255))
    save(im, 'f3_laptop.png')


def game_hud(kind):
    """The kid's and Zach's game screens as flat frames for the TVs (the full-screen game shots are 3D)."""
    W, H = 1280, 720
    im = Image.new('RGB', (W, H))
    d = ImageDraw.Draw(im)
    for y in range(H):
        t = y / H
        d.line((0, y, W, y), fill=(int(90 + 80 * t), int(170 + 40 * t), 255) if t < 0.55 else (70, 190, 90))
    d.polygon([(0, 400), (300, 250), (620, 400)], fill=(120, 110, 140))
    d.polygon([(500, 400), (900, 210), (1280, 400)], fill=(100, 95, 125))
    if kind in ('zach', 'zplay'):
        d.rounded_rectangle((540, 360, 740, 520), 30, fill=(20, 20, 24))
        d.ellipse((560, 470, 640, 550), fill=(255, 160, 30))
        d.ellipse((640, 470, 720, 550), fill=(255, 160, 30))
        if kind == 'zach':
            ct(d, (W / 2, 120), '#1  LAST ONE ROLLING', F('Anton-Regular.ttf', 96), (255, 215, 40), stroke_width=6,
               stroke_fill=(40, 20, 0))
    elif kind == 'play':
        d.rectangle((560, 380, 720, 560), fill=(255, 120, 40))
        d.ellipse((600, 300, 680, 380), fill=(255, 210, 170))
        d.line((W / 2 - 30, H / 2, W / 2 + 30, H / 2), fill=(255, 255, 255), width=4)
        d.line((W / 2, H / 2 - 30, W / 2, H / 2 + 30), fill=(255, 255, 255), width=4)
    else:
        d.rectangle((560, 380, 720, 560), fill=(255, 120, 40))
        ct(d, (W / 2, 160), 'ELIMINATED', F('Anton-Regular.ttf', 130), (255, 50, 50), stroke_width=6, stroke_fill=(30, 0, 0))
        ct(d, (W / 2, 260), 'by DeadManRolln', F('bold', 54), (255, 255, 255), stroke_width=4, stroke_fill=(0, 0, 0))
    d.text((30, 30), 'PLAYERS LEFT  2' if kind != 'zach' else 'PLAYERS LEFT  1', font=F('bold', 36), fill=(255, 255, 255),
           stroke_width=3, stroke_fill=(0, 0, 0))
    save(im, f'f3_game_{kind}.png')


def kid_poster():
    W, H = 600, 900
    im = Image.new('RGB', (W, H), (20, 10, 40))
    d = ImageDraw.Draw(im)
    for i in range(12):
        d.line((0, i * 90, W, i * 90 + 300), fill=(200, 40, 255), width=6)
    ct(d, (W / 2, 420), 'GG', F('Anton-Regular.ttf', 330), (0, 255, 200), stroke_width=10, stroke_fill=(10, 0, 30))
    ct(d, (W / 2, 720), 'NO SCOPE', F('Anton-Regular.ttf', 110), (255, 230, 0))
    save(im, 'f3_kid_poster.png')


# ---------------------------------------------------------------- factory
def factory_signs():
    W, H = 1400, 300
    im = Image.new('RGB', (W, H), (250, 200, 20))
    d = ImageDraw.Draw(im)
    for i in range(-2, 30):
        d.polygon([(i * 60, 0), (i * 60 + 30, 0), (i * 60 - 70, H), (i * 60 - 100, H)], fill=(20, 20, 20))
    d.rectangle((120, 50, W - 120, H - 50), fill=(250, 200, 20))
    ct(d, (W / 2, H / 2), 'ASSEMBLY LINE 3', F('Anton-Regular.ttf', 140), (20, 20, 20))
    save(im, 'f3_line_sign.png')
    W, H = 900, 300
    im = Image.new('RGB', (W, H), (255, 255, 255))
    d = ImageDraw.Draw(im)
    ct(d, (W / 2, 110), 'ROBO VAC', F('Anton-Regular.ttf', 130), (30, 90, 200))
    ct(d, (W / 2, 235), 'demo booth', F('sans', 60), (60, 60, 60))
    save(im, 'f3_vac_sign.png')
    W, H = 700, 900
    im = Image.new('RGB', (W, H), (245, 245, 240))
    d = ImageDraw.Draw(im)
    ct(d, (W / 2, 90), 'FAQ', F('Anton-Regular.ttf', 120), (20, 20, 20))
    for i, q in enumerate(['Does it do stairs?  No.', 'Is it a dog?  No.', 'Can it fetch beer?  No.',
                           'Brain control?  ............', '???']):
        d.text((50, 230 + i * 120), q, font=F('bold', 40), fill=(40, 40, 40))
    save(im, 'f3_faq.png')


# ---------------------------------------------------------------- lounge / launch / bed / studio
def views(n, name):
    W, H = 600, 1200
    im = Image.new('RGB', (W, H), (10, 10, 14))
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W, 760), fill=(60, 56, 50))
    d.ellipse((200, 520, 400, 600), fill=(30, 30, 30))
    ct(d, (W / 2, 840), f'{n}', F('Anton-Regular.ttf', 120), (255, 255, 255))
    ct(d, (W / 2, 940), 'views', F('sans', 50), (200, 200, 200))
    ct(d, (W / 2, 1060), '♥ ' + ('99K' if n != '12' else '1'), F('bold', 60), (255, 60, 90))
    save(im, name)


def stream_ui():
    """The phone's live view in the bed scene: the chat column over a camera feed (handles made up)."""
    W, H = 600, 1200
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((20, 30, 130, 80), 12, fill=(230, 30, 50, 255))
    ct(d, (75, 55), 'LIVE', F('bold', 34), (255, 255, 255))
    d.rounded_rectangle((145, 30, 300, 80), 12, fill=(0, 0, 0, 160))
    ct(d, (222, 55), '👁 412', F('bold', 30), (255, 255, 255))
    save(im, 'f3_stream_ui.png')
    rnd = random.Random(5)
    msgs = ['GM ZACH', 'cyborg king', 'LFG', 'how is this real', 'brain > hands', 'W', 'legend', 'he is typing with his MIND',
            'gm gm', 'sending love', 'ROLLIN', 'goated', 'hi from ohio', 'teach me', 'the vacuum guy!!']
    for i in range(12):
        m = msgs[i % len(msgs)]
        f = F('bold', 44)
        w = int(d.textlength(m, font=f)) + 60
        b = Image.new('RGBA', (w, 90), (0, 0, 0, 0))
        bd = ImageDraw.Draw(b)
        col = rnd.choice([(255, 255, 255), (120, 220, 255), (255, 230, 90), (160, 255, 160)])
        bd.rounded_rectangle((0, 0, w - 1, 89), 40, fill=(*col, 255))
        bd.text((30, 45), m, font=f, fill=(20, 20, 30), anchor='lm')
        b.save(os.path.join(OUT, f'f3_chat_{i}.png'))
    print('wrote chats')


def counter(n):
    W, H = 1200, 300
    im = Image.new('RGB', (W, H), (4, 20, 8))
    d = ImageDraw.Draw(im)
    ct(d, (W / 2, H / 2), f'${n:,}', F('mono', 220), (60, 255, 110))
    return im


def counters():
    for i, n in enumerate([0, 412, 3_118, 9_420, 21_870, 38_005, 52_660, 67_310, 74_900, 80_000]):
        save(counter(n), f'f3_count_{i}.png')


def bubble(text='HOLY SHIT', fname='f3_bubble.png'):
    """Comic speech bubble for the Holy shit beat (white, black outline, tail at bottom left).
    The clean cut (no cursing) uses 'HOLY COW' in f3_bubble_clean.png."""
    W, H = 1000, 640
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse((30, 30, W - 30, 470), fill=(0, 0, 0, 255))
    d.polygon([(220, 380), (120, 620), (400, 420)], fill=(0, 0, 0, 255))
    d.ellipse((46, 46, W - 46, 454), fill=(255, 255, 255, 255))
    d.polygon([(236, 400), (146, 578), (380, 420)], fill=(255, 255, 255, 255))
    ct(d, (W / 2, 245), text, F('Anton-Regular.ttf', 170), (15, 15, 15))
    save(im, fname)


def coin_face():
    W = 800
    im = Image.new('RGB', (W, W), (220, 160, 30))
    d = ImageDraw.Draw(im)
    d.ellipse((30, 30, W - 30, W - 30), fill=(250, 200, 50), outline=(150, 100, 10), width=24)
    ct(d, (W / 2, W / 2), 'DMR', F('Anton-Regular.ttf', 300), (140, 90, 10))
    save(im, 'f3_coin.png')


def late_night():
    W, H = 1600, 500
    im = Image.new('RGB', (W, H), (10, 14, 40))
    d = ImageDraw.Draw(im)
    rnd = random.Random(9)
    for _ in range(400):
        x, y = rnd.randrange(W), rnd.randrange(int(H * 0.75))
        c = rnd.choice([(255, 230, 150), (200, 220, 255), (255, 200, 120)])
        d.rectangle((x, y, x + 6, y + 10), fill=c)
    for i in range(14):
        x = i * 120 + rnd.randrange(30)
        h = rnd.randrange(160, 420)
        d.rectangle((x, H - h, x + 90, H), fill=(18, 22, 50))
        for k in range(30):
            if rnd.random() < 0.5:
                d.rectangle((x + 8 + (k % 4) * 20, H - h + 10 + (k // 4) * 30, x + 18 + (k % 4) * 20, H - h + 26 + (k // 4) * 30),
                            fill=(255, 220, 140))
    save(im, 'f3_skyline.png')
    W, H = 1400, 300
    im = Image.new('RGB', (W, H), (20, 20, 30))
    d = ImageDraw.Draw(im)
    ct(d, (W / 2, H / 2), 'TONIGHT', F('Ultra-Regular.ttf', 180), (255, 200, 80))
    save(im, 'f3_tonight.png')


# ---------------------------------------------------------------- heist / kitchen
def blueprint():
    W, H = 1400, 1000
    im = Image.new('RGB', (W, H), (16, 60, 140))
    d = ImageDraw.Draw(im)
    for x in range(0, W, 50):
        d.line((x, 0, x, H), fill=(40, 90, 170), width=2)
    for y in range(0, H, 50):
        d.line((0, y, W, y), fill=(40, 90, 170), width=2)
    w = (235, 245, 255)
    d.rectangle((200, 200, 1200, 800), outline=w, width=10)
    d.line((700, 200, 700, 800), fill=w, width=10)
    d.rectangle((690, 430, 710, 520), fill=(16, 60, 140))
    d.line((640, 380, 760, 580), fill=(255, 60, 60), width=18)
    d.line((760, 380, 640, 580), fill=(255, 60, 60), width=18)
    ct(d, (450, 300), 'BEDROOM', F('bold', 50), w)
    ct(d, (950, 300), 'BATHROOM', F('bold', 50), w)
    ct(d, (700, 900), 'OPERATION: BIG DOOR', F('Anton-Regular.ttf', 90), (255, 230, 90))
    save(im, 'f3_blueprint.png')
    W, H = 600, 800
    im = Image.new('RGB', (W, H), (250, 248, 240))
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W, 120), fill=(200, 30, 30))
    ct(d, (W / 2, 60), 'PAST DUE', F('Anton-Regular.ttf', 90), (255, 255, 255))
    for i in range(10):
        d.rectangle((50, 180 + i * 50, 50 + random.Random(i).randrange(200, 500), 200 + i * 50), fill=(170, 170, 170))
    ct(d, (W / 2, 720), '$ 14,208.00', F('mono', 70), (20, 20, 20))
    save(im, 'f3_bill.png')


def clock():
    W = 600
    im = Image.new('RGB', (W, W), (250, 250, 246))
    d = ImageDraw.Draw(im)
    d.ellipse((10, 10, W - 10, W - 10), outline=(30, 30, 30), width=24)
    for i in range(12):
        a = math.radians(i * 30)
        r0, r1 = 230, 270 if i % 3 else 250
        d.line((W / 2 + r0 * math.sin(a), W / 2 - r0 * math.cos(a), W / 2 + r1 * math.sin(a), W / 2 - r1 * math.cos(a)),
               fill=(30, 30, 30), width=14 if i % 3 == 0 else 8)
    save(im, 'f3_clock.png')
    W, H = 1000, 300
    im = Image.new('RGB', (W, H), (240, 240, 235))
    d = ImageDraw.Draw(im)
    for i, day in enumerate('SMTWTFS'):
        x = 20 + i * 138
        d.rounded_rectangle((x, 20, x + 128, H - 20), 18, fill=(rnd_col(i)))
        ct(d, (x + 64, 70), day, F('bold', 60), (255, 255, 255))
    save(im, 'f3_pills.png')


def rnd_col(i):
    return [(220, 60, 60), (240, 140, 40), (230, 200, 40), (80, 180, 80), (60, 140, 220), (110, 80, 200), (200, 80, 180)][i]


def forest_blind():
    W, H = 800, 1000
    im = Image.new('RGB', (W, H))
    d = ImageDraw.Draw(im)
    for y in range(H):
        t = y / H
        g = int(225 - 40 * t)
        d.line((0, y, W, y), fill=(g, g + 3, g + 6))
    rnd = random.Random(2)
    for layer, (shade, n, base) in enumerate(((190, 18, 0.55), (150, 14, 0.7), (95, 10, 0.85))):
        for _ in range(n):
            x = rnd.uniform(-40, W + 40)
            h = rnd.uniform(0.35, 0.6) * H
            yb = base * H + rnd.uniform(-30, 30)
            w = h * 0.22
            for k in range(7):
                yy = yb - h * k / 7
                ww = w * (1 - k / 7)
                d.polygon([(x - ww, yy), (x + ww, yy), (x, yy - h / 5)], fill=(shade - 10, shade - 4, shade))
        d.rectangle((0, int(base * H) + 20, W, H), fill=(shade - 10, shade - 4, shade))
    save(im.filter(ImageFilter.GaussianBlur(2.5)), 'f3_blind.png')


def spines():
    """A shelf row of generic hardback spines (no real titles)."""
    W, H = 1600, 300
    im = Image.new('RGB', (W, H), (30, 22, 16))
    d = ImageDraw.Draw(im)
    rnd = random.Random(6)
    x = 0
    while x < W:
        w = rnd.randrange(28, 60)
        h = rnd.randrange(210, 295)
        c = rnd.choice([(20, 20, 22), (120, 20, 18), (230, 225, 210), (30, 40, 70), (150, 120, 40), (60, 60, 64)])
        d.rectangle((x, H - h, x + w - 2, H), fill=c)
        tc = (240, 230, 200) if sum(c) < 300 else (30, 20, 20)
        d.rectangle((x + w // 2 - 6, H - h + 20, x + w // 2 + 4, H - h + 20 + rnd.randrange(60, 120)), fill=tc)
        x += w
    save(im, 'f3_spines.png')


def connect_panel():
    """The holo prompt every machine in the factory pops up as he rolls by (RGBA, cyan glass)."""
    W, H = 900, 520
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((6, 6, W - 6, H - 6), 36, fill=(20, 140, 200, 120), outline=(140, 240, 255, 255), width=8)
    for y in range(20, H - 20, 8):
        d.line((30, y, W - 30, y), fill=(160, 240, 255, 18), width=2)
    ct(d, (W / 2, 80), 'NEURAL LINK DETECTED', F('bold', 44), (190, 245, 255, 255))
    ct(d, (W / 2, 215), 'CONNECT?', F('Anton-Regular.ttf', 150), (255, 255, 255, 255))
    for x, label, col in ((W * 0.29, 'YES', (60, 230, 140, 255)), (W * 0.71, 'YES', (60, 230, 140, 255))):
        d.rounded_rectangle((x - 150, 330, x + 150, 450), 26, fill=col[:3] + (200,), outline=(255, 255, 255, 255), width=5)
        ct(d, (x, 390), label, F('bold', 64), (255, 255, 255, 255))
    save(im, 'f3_connect.png')


if __name__ == '__main__':
    connect_panel()
    tracker(None, '', 'f3_trk_0')
    tracker('H', 'h', 'f3_trk_h')
    tracker('I', 'hi', 'f3_trk_i')
    phone_call()
    holo('drill')
    holo('chip')
    tent_sign()
    for n in (20, 21, 22):
        deli(n)
    cure404()
    phone_apps()
    firmware()
    from PIL import Image as _I
    _I.new('RGB', (64, 36), (2, 2, 3)).save(os.path.join(OUT, 'f3_black.png'))
    laptop_wake()
    game_hud('kid')
    game_hud('zach')
    game_hud('play')
    game_hud('zplay')
    kid_poster()
    factory_signs()
    views('12', 'f3_views_0.png')
    views('4.8M', 'f3_views_1.png')
    stream_ui()
    counters()
    bubble()
    bubble('HOLY COW', 'f3_bubble_clean.png')
    coin_face()
    late_night()
    blueprint()
    clock()
    forest_blind()
    spines()
