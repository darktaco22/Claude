"""Tablet screen images for the terrace set (plain python3 + PIL; Blender has no PIL): python3 tab_screens.py"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def screens():
    """Tablet screen images (made with PIL, saved in assets/): home, live count, texts, call."""
    from PIL import Image, ImageDraw, ImageFont
    d = os.path.join(HERE, 'assets')
    os.makedirs(d, exist_ok=True)
    fpath = os.path.join(os.environ.get('ZW', '/root/zach_work'), 'fonts', 'Montserrat[wght].ttf')

    def font(s):
        try:
            f = ImageFont.truetype(fpath, s)
            try:
                f.set_variation_by_axes([600])
            except Exception:
                pass
            return f
        except Exception:
            return ImageFont.load_default()
    W, H = 1024, 710
    def base():
        im = Image.new('RGB', (W, H), (14, 14, 18))
        return im, ImageDraw.Draw(im)
    im, dr = base()
    dr.text((60, 60), '9:41', font=font(44), fill=(230, 230, 235))
    dr.text((60, 300), 'Wireless', font=font(96), fill=(240, 236, 228))
    im.save(os.path.join(d, 'tab_home.png'))
    im, dr = base()
    dr.rounded_rectangle((50, 50, 230, 120), 16, fill=(225, 30, 40))
    dr.text((78, 62), 'LIVE', font=font(46), fill=(255, 255, 255))
    dr.text((270, 62), '22.2K watching', font=font(46), fill=(235, 235, 240))
    for k, (who, msg) in enumerate((('kay', 'out of this world fr'), ('mike', 'patient 22 up'), ('jules', 'the chain tho'),
                                    ('dre', 'wireless!!'), ('nina', 'how is he typing with his mind'))):
        y = 230 + k * 88
        dr.text((60, y), who, font=font(36), fill=(140, 180, 255))
        dr.text((230, y), msg, font=font(36), fill=(235, 235, 240))
    im.save(os.path.join(d, 'tab_live.png'))
    im, dr = base()
    dr.text((60, 50), 'the gang', font=font(48), fill=(235, 235, 240))
    for k, (me, msg) in enumerate(((0, 'yall outside?'), (1, 'pull up to the villa'), (0, 'on the way'), (1, 'sent from my brain'))):
        y = 160 + k * 130
        x0, x1 = (60, 600) if not me else (420, 964)
        dr.rounded_rectangle((x0, y, x1, y + 96), 40, fill=(52, 52, 60) if not me else (40, 110, 255))
        dr.text((x0 + 34, y + 24), msg, font=font(40), fill=(255, 255, 255))
    im.save(os.path.join(d, 'tab_texts.png'))
    im, dr = base()
    dr.text((300, 200), 'the gang', font=font(80), fill=(240, 240, 245))
    dr.text((380, 330), 'connected  0:07', font=font(40), fill=(150, 220, 160))
    dr.ellipse((460, 470, 560, 570), fill=(225, 40, 50))
    im.save(os.path.join(d, 'tab_call.png'))



if __name__ == '__main__':
    screens()


def mono():
    """House screens (the MONO chapter is graded black and white, so they are drawn for luminance): the desk
    monitor's desktop, and 12 stream tiles for the screen wall."""
    import math
    import random
    from PIL import Image, ImageDraw, ImageFont
    d = os.path.join(HERE, 'assets')
    fpath = os.path.join(os.environ.get('ZW', '/root/zach_work'), 'fonts', 'Montserrat[wght].ttf')

    def font(s, w=500):
        f = ImageFont.truetype(fpath, s)
        try:
            f.set_variation_by_axes([w])
        except Exception:
            pass
        return f
    W, H = 1920, 820
    im = Image.new('RGB', (W, H), (10, 10, 12))
    dr = ImageDraw.Draw(im)
    for k, (x, y, w, h, title) in enumerate(((80, 90, 820, 520, 'streams'), (960, 90, 880, 300, 'messages'),
                                              (960, 430, 880, 300, 'wallet'))):
        dr.rounded_rectangle((x, y, x + w, y + h), 18, fill=(28, 28, 32), outline=(70, 70, 78), width=2)
        dr.text((x + 30, y + 22), title, font=font(34, 600), fill=(220, 220, 225))
    rnd = random.Random(2)
    pts = []
    v = 0.25
    for i in range(80):
        v = min(0.95, max(0.05, v + rnd.uniform(-0.03, 0.05)))
        pts.append((110 + i * 9.6, 580 - v * 400))
    dr.line(pts, fill=(240, 240, 240), width=5)
    dr.text((990, 500), 'DMR', font=font(64, 700), fill=(240, 240, 240))
    dr.text((1180, 512), '+22.2%', font=font(48, 500), fill=(200, 200, 200))
    dr.text((990, 170), 'gang: you up?', font=font(36), fill=(200, 200, 205))
    dr.text((990, 230), 'me: always', font=font(36), fill=(200, 200, 205))
    dr.rectangle((0, H - 60, W, H), fill=(20, 20, 24))
    dr.text((40, H - 50), '22:22', font=font(34, 600), fill=(220, 220, 225))
    im.save(os.path.join(d, 'mon_desktop.png'))
    for k in range(12):
        rnd = random.Random(10 + k)
        im = Image.new('RGB', (640, 360), (8, 8, 10))
        dr = ImageDraw.Draw(im)
        kind = k % 4
        if kind == 0:     # waveform
            for x in range(0, 640, 6):
                h = abs(math.sin(x * 0.05 + k)) * 120 * rnd.uniform(0.4, 1.0) + 6
                dr.rectangle((x, 180 - h, x + 3, 180 + h), fill=(230, 230, 230))
        elif kind == 1:   # rising chart
            v, pts = 0.2, []
            for i in range(64):
                v = min(0.92, max(0.05, v + rnd.uniform(-0.03, 0.045)))
                pts.append((20 + i * 9.5, 330 - v * 300))
            dr.line(pts, fill=(240, 240, 240), width=4)
        elif kind == 2:   # big count
            dr.text((40, 110), f'{rnd.randint(100, 999)}.{rnd.randint(1, 9)}K', font=font(120, 700), fill=(235, 235, 235))
            dr.text((44, 260), 'live now', font=font(36), fill=(150, 150, 155))
        else:             # bars
            for i in range(10):
                h = rnd.uniform(40, 300)
                dr.rectangle((30 + i * 60, 340 - h, 70 + i * 60, 340), fill=(210, 210, 210))
        im.save(os.path.join(d, f'stream_{k:02d}.png'))


if __name__ == '__main__' and len(sys.argv) > 1 and sys.argv[1] == 'mono':
    mono()
