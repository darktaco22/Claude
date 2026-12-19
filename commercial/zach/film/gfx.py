"""Flat graphics for the Zach film's props and screens (PIL). Run: python3 gfx.py FONTS_DIR OUT_DIR [CLIP.png]
CLIP is a still of the living-room shot; it becomes the viral clip on the phones (a grey placeholder without it).
Nothing here copies a real brand: the fundraiser page and the booth are generic."""
import math
import os
import random
import sys

from PIL import Image, ImageDraw, ImageFilter, ImageFont

FD, OUT = sys.argv[1], sys.argv[2]
CLIP = sys.argv[3] if len(sys.argv) > 3 else None
os.makedirs(OUT, exist_ok=True)
DJ = '/usr/share/fonts/truetype/dejavu/'


def F(name, size):
    if name in ('sans', 'bold', 'mono'):
        f = {'sans': 'DejaVuSans.ttf', 'bold': 'DejaVuSans-Bold.ttf', 'mono': 'DejaVuSansMono.ttf'}[name]
        return ImageFont.truetype(DJ + f, size)
    return ImageFont.truetype(os.path.join(FD, name), size)


def ctext(d, xy, s, font, fill, anchor='mm', **kw):
    d.text(xy, s, font=font, fill=fill, anchor=anchor, **kw)


def rr(d, box, r, fill, outline=None, width=1):
    d.rounded_rectangle(box, r, fill=fill, outline=outline, width=width)


def clip_image(w, h):
    if CLIP and os.path.exists(CLIP):
        im = Image.open(CLIP).convert('RGB')
        s = max(w / im.width, h / im.height)
        im = im.resize((int(im.width * s) + 1, int(im.height * s) + 1), Image.LANCZOS)
        x, y = (im.width - w) // 2, (im.height - h) // 2
        return im.crop((x, y, x + w, y + h))
    im = Image.new('RGB', (w, h), (120, 130, 140))
    d = ImageDraw.Draw(im)
    d.ellipse((w * 0.3, h * 0.6, w * 0.7, h * 0.72), fill=(240, 240, 240))
    return im


# ---------------------------------------------------------------- clinic poster
def brain_poster():
    W, H = 600, 850
    im = Image.new('RGB', (W, H), (236, 240, 242))
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W, 110), fill=(22, 72, 110))
    ctext(d, (W / 2, 58), 'THE HUMAN BRAIN', F('Anton-Regular.ttf', 58), (255, 255, 255))
    cx, cy = W / 2, 420
    lobes = [((cx - 210, cy - 150, cx + 40, cy + 70), (236, 150, 150)), ((cx - 30, cy - 170, cx + 200, cy + 40), (240, 196, 120)),
             ((cx + 60, cy - 60, cx + 230, cy + 110), (150, 190, 230)), ((cx - 170, cy + 10, cx + 120, cy + 140), (170, 210, 160))]
    for box, col in lobes:
        d.ellipse(box, fill=col, outline=(120, 80, 80), width=3)
    rnd = random.Random(3)
    for _ in range(46):                       # gyri
        x, y = rnd.uniform(cx - 200, cx + 210), rnd.uniform(cy - 150, cy + 120)
        d.arc((x - 28, y - 16, x + 28, y + 16), rnd.uniform(0, 180), rnd.uniform(200, 340), fill=(140, 90, 90), width=3)
    d.ellipse((cx + 120, cy + 100, cx + 220, cy + 170), fill=(210, 160, 170), outline=(120, 80, 80), width=3)   # cerebellum
    d.polygon([(cx + 60, cy + 120), (cx + 100, cy + 120), (cx + 90, cy + 260), (cx + 70, cy + 260)], fill=(220, 170, 160))
    for i, (lab, y) in enumerate((('Frontal lobe', 220), ('Parietal lobe', 260), ('Occipital lobe', 560), ('Temporal lobe', 610),
                                  ('Motor cortex', 660))):
        d.text((40, 700 + i * 0 + (i - 2) * 0) if False else (40 if i % 2 == 0 else 330, 690 + (i // 2) * 44), lab,
               font=F('sans', 26), fill=(40, 50, 60))
    d.rectangle((0, H - 40, W, H), fill=(22, 72, 110))
    im.save(f'{OUT}/brain_poster.png')


# ---------------------------------------------------------------- screens (portrait phone 540x1170, laptop 1280x800)
def status_bar(d, W, dark=False):
    c = (255, 255, 255) if dark else (20, 20, 20)
    d.text((40, 22), '9:41', font=F('bold', 30), fill=c)
    for i in range(4):
        d.rectangle((W - 150 + i * 14, 44 - i * 7, W - 142 + i * 14, 50), fill=c)
    rr(d, (W - 80, 26, W - 32, 50), 6, None, outline=c, width=3)
    d.rectangle((W - 76, 30, W - 46, 46), fill=c)


def laptop_desktop():
    """The screen he moved his first cursor on: a plain test grid with targets."""
    W, H = 1280, 800
    im = Image.new('RGB', (W, H), (18, 24, 36))
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W, 44), fill=(34, 42, 58))
    d.text((24, 8), 'CURSOR CONTROL  -  SESSION 1', font=F('bold', 24), fill=(220, 230, 240))
    d.text((W - 250, 10), 'BCI  CONNECTED', font=F('bold', 22), fill=(90, 230, 140))
    d.ellipse((W - 280, 16, W - 264, 32), fill=(90, 230, 140))
    rnd = random.Random(5)
    for i in range(9):
        x, y = rnd.uniform(160, W - 160), rnd.uniform(140, H - 120)
        r = 34
        d.ellipse((x - r, y - r, x + r, y + r), outline=(60, 170, 255), width=5)
        d.ellipse((x - 9, y - 9, x + 9, y + 9), fill=(60, 170, 255))
    d.text((24, H - 40), 'targets hit: 0', font=F('mono', 22), fill=(140, 150, 170))
    im.save(f'{OUT}/laptop_cursor.png')


def phone_edit():
    """Her first video edit: a simple editor with the clip, a timeline and a caption being typed."""
    W, H = 540, 1170
    im = Image.new('RGB', (W, H), (16, 16, 18))
    d = ImageDraw.Draw(im)
    status_bar(d, W, True)
    d.text((30, 80), '<', font=F('bold', 40), fill=(255, 255, 255))
    rr(d, (W - 170, 80, W - 30, 130), 25, (255, 64, 90))
    ctext(d, (W - 100, 105), 'EXPORT', F('bold', 26), (255, 255, 255))
    clip = clip_image(W - 60, 640)
    im.paste(clip, (30, 160))
    rr(d, (60, 690, W - 60, 760), 12, (0, 0, 0))
    ctext(d, (W / 2, 725), 'he cleaned the house with his MIND', F('bold', 24), (255, 255, 255))
    y = 830
    for row, col in ((0, (70, 120, 220)), (1, (230, 170, 60)), (2, (90, 200, 140))):
        for k in range(5):
            rr(d, (30 + k * 98, y + row * 70, 120 + k * 98, y + row * 70 + 54), 8, col)
    d.rectangle((W // 2 - 2, 815, W // 2 + 2, 1050), fill=(255, 255, 255))
    for i, s in enumerate(('Cut', 'Text', 'Music', 'Speed')):
        ctext(d, (68 + i * 135, 1110), s, F('sans', 24), (200, 200, 200))
    im.save(f'{OUT}/phone_edit.png')


def viral(i):
    """One phone in the wall of phones: the clip as a post, with big counts. Different counts and languages."""
    W, H = 540, 1170
    im = clip_image(W, H)
    d = ImageDraw.Draw(im)
    status_bar(d, W, True)
    g = Image.new('RGBA', (W, 420), (0, 0, 0, 0))
    gd = ImageDraw.Draw(g)
    for y in range(420):
        gd.line((0, y, W, y), fill=(0, 0, 0, int(200 * y / 420)))
    im.paste(g, (0, H - 420), g)
    rnd = random.Random(i)
    likes = rnd.choice(['2.4M', '880K', '5.1M', '1.2M', '640K', '3.3M', '9.7M'])
    caps = ['he cleans with his MIND', 'il pulit avec son cerveau', 'limpia con la MENTE', 'Gedankensteuerung!!',
            'NO WAY this is real', 'Neuralink patient #22', 'mind controlled vacuum']
    for k, (icon, n) in enumerate((('\u2665', likes), ('\u2709', f'{rnd.randint(9, 90)}K'), ('\u27a6', f'{rnd.randint(20, 400)}K'))):
        y = 620 + k * 130
        d.ellipse((W - 104, y, W - 24, y + 80), fill=(255, 255, 255, 40) if False else (60, 60, 60))
        ctext(d, (W - 64, y + 40), icon, F('sans', 44), (255, 70, 100) if k == 0 else (255, 255, 255))
        ctext(d, (W - 64, y + 100), n, F('bold', 24), (255, 255, 255))
    d.text((30, H - 190), '@deadmanrolln', font=F('bold', 30), fill=(255, 255, 255))
    d.text((30, H - 140), caps[i % len(caps)], font=F('sans', 28), fill=(255, 255, 255))
    d.rectangle((0, H - 8, W * rnd.uniform(0.2, 0.9), H), fill=(255, 255, 255))
    im.save(f'{OUT}/viral_{i}.png')


def lab_screen():
    """The scientists' monitor: a chart that only goes up, an anomaly flag and question marks."""
    W, H = 1600, 900
    im = Image.new('RGB', (W, H), (12, 16, 24))
    d = ImageDraw.Draw(im)
    d.text((40, 30), 'ANOMALY  #22', font=F('Anton-Regular.ttf', 64), fill=(255, 210, 60))
    d.text((40, 120), 'meme coin: holders in profit', font=F('sans', 34), fill=(170, 180, 200))
    for k in range(6):
        y = 220 + k * 110
        d.line((80, y, W - 60, y), fill=(40, 50, 70), width=2)
    pts = []
    rnd = random.Random(9)
    for k in range(40):
        x = 80 + k * (W - 140) / 39
        y = 820 - (k / 39) ** 2.2 * 600 - rnd.uniform(-12, 12)
        pts.append((x, y))
    d.line(pts, fill=(40, 230, 120), width=10, joint='curve')
    ctext(d, (W - 220, 330), '100%', F('Anton-Regular.ttf', 120), (40, 230, 120))
    for x, y, s in ((520, 420, 140), (900, 300, 180), (1250, 620, 120), (300, 650, 100)):
        ctext(d, (x, y), '?', F('Anton-Regular.ttf', s), (255, 90, 90))
    im.save(f'{OUT}/lab_screen.png')


def fundraiser():
    """A generic fundraiser page in a browser (no real site's logo); the progress bar is a separate animated object."""
    W, H = 1280, 800
    im = Image.new('RGB', (W, H), (246, 247, 249))
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W, 60), fill=(226, 229, 234))
    rr(d, (160, 12, W - 160, 48), 18, (255, 255, 255))
    d.text((190, 18), 'fundraiser  /  help-zach-and-family', font=F('sans', 22), fill=(90, 95, 105))
    for i, c in enumerate(((240, 90, 90), (240, 190, 60), (90, 200, 110))):
        d.ellipse((24 + i * 30, 22, 42 + i * 30, 40), fill=c)
    ph = clip_image(560, 380)
    im.paste(ph, (60, 100))
    d.text((660, 110), 'Help Zach and', font=F('bold', 46), fill=(30, 34, 40))
    d.text((660, 166), 'his family', font=F('bold', 46), fill=(30, 34, 40))
    d.text((660, 240), 'ALS care, equipment and', font=F('sans', 28), fill=(80, 86, 96))
    d.text((660, 278), 'medical bills', font=F('sans', 28), fill=(80, 86, 96))
    rr(d, (660, 380, 1220, 410), 15, (222, 226, 232))          # the empty bar; the fill is animated in 3D
    rr(d, (660, 600, 1220, 680), 16, (40, 170, 90))
    ctext(d, (940, 640), 'DONATE', F('bold', 38), (255, 255, 255))
    d.text((60, 520), 'Organizer: family', font=F('sans', 26), fill=(90, 95, 105))
    d.text((60, 560), 'Thank you to every DMR holder.', font=F('sans', 26), fill=(90, 95, 105))
    im.save(f'{OUT}/fundraiser.png')


def bill(i):
    W, H = 850, 1100
    im = Image.new('RGB', (W, H), (250, 250, 246))
    d = ImageDraw.Draw(im)
    d.text((60, 60), ['GENERAL HOSPITAL', 'NEUROLOGY ASSOCIATES', 'MEDICAL EQUIPMENT CO.', 'HOME CARE SERVICES'][i % 4],
           font=F('bold', 40), fill=(30, 40, 70))
    d.text((60, 120), 'STATEMENT OF ACCOUNT', font=F('sans', 28), fill=(90, 90, 90))
    d.line((60, 180, W - 60, 180), fill=(30, 40, 70), width=4)
    rnd = random.Random(i + 11)
    for k in range(9):
        y = 220 + k * 56
        d.text((60, y), rnd.choice(['Office visit', 'Respiratory therapy', 'Power wheelchair', 'Lab work', 'Imaging',
                                    'Medication', 'Feeding supplies', 'Nursing', 'Equipment rental']), font=F('sans', 26),
               fill=(60, 60, 60))
        d.text((W - 260, y), f'${rnd.randint(80, 9800):,}.{rnd.randint(0, 99):02d}', font=F('mono', 26), fill=(60, 60, 60))
    d.line((60, 760, W - 60, 760), fill=(30, 40, 70), width=3)
    d.text((60, 790), 'AMOUNT DUE', font=F('bold', 40), fill=(160, 20, 20))
    d.text((W - 380, 790), f'${rnd.randint(9000, 64000):,}.00', font=F('bold', 40), fill=(160, 20, 20))
    d.text((60, 900), 'Please remit by the due date.', font=F('sans', 24), fill=(120, 120, 120))
    im.save(f'{OUT}/bill_{i}.png')


def coin():
    """The DMR coin face: gold, the ticker and the name around the rim."""
    S = 1024
    im = Image.new('RGB', (S, S), (0, 0, 0))
    d = ImageDraw.Draw(im)
    for r in range(S // 2, 0, -2):
        t = r / (S / 2)
        c = (int(255 * (0.75 + 0.25 * (1 - t))), int(190 * (0.7 + 0.3 * (1 - t))), int(40 + 40 * (1 - t)))
        d.ellipse((S / 2 - r, S / 2 - r, S / 2 + r, S / 2 + r), fill=c)
    d.ellipse((60, 60, S - 60, S - 60), outline=(150, 100, 10), width=14)
    d.ellipse((150, 150, S - 150, S - 150), outline=(150, 100, 10), width=8)
    ctext(d, (S / 2, S / 2 + 10), '$DMR', F('Ultra-Regular.ttf', 210), (120, 70, 5))
    f = F('Anton-Regular.ttf', 64)
    txt = "DEAD MAN ROLLIN'  *  DEAD MAN ROLLIN'  *  "
    n = len(txt)
    for k, ch in enumerate(txt):
        a = -math.pi / 2 + 2 * math.pi * k / n
        x, y = S / 2 + 405 * math.cos(a), S / 2 + 405 * math.sin(a)
        g = Image.new('RGBA', (90, 90), (0, 0, 0, 0))
        ImageDraw.Draw(g).text((45, 45), ch, font=f, fill=(120, 70, 5), anchor='mm')
        g = g.rotate(-math.degrees(a) - 90, resample=Image.BICUBIC)
        im.paste(g, (int(x - 45), int(y - 45)), g)
    im.save(f'{OUT}/coin.png')


def banner():
    W, H = 2400, 600
    im = Image.new('RGB', (W, H), (10, 10, 12))
    d = ImageDraw.Draw(im)
    ctext(d, (W / 2, H / 2 - 20), 'X  TAKEOVER', F('Anton-Regular.ttf', 360), (255, 255, 255))
    d.rectangle((0, H - 40, W, H), fill=(255, 255, 255))
    im.save(f'{OUT}/banner.png')


def booth():
    W, H = 1600, 500
    im = Image.new('RGB', (W, H), (245, 245, 245))
    d = ImageDraw.Draw(im)
    ctext(d, (W / 2, H / 2 - 30), 'HOME ROBOTICS', F('Anton-Regular.ttf', 220), (30, 30, 34))
    ctext(d, (W / 2, H - 60), 'the vacuum that maps your home', F('sans', 50), (110, 110, 115))
    im.save(f'{OUT}/booth.png')


def windows():
    """Neon-city facade: a grid of windows, some lit cyan/magenta/warm. Used as emission."""
    W, H = 512, 1024
    im = Image.new('RGB', (W, H), (4, 5, 10))
    d = ImageDraw.Draw(im)
    rnd = random.Random(21)
    for y in range(0, H, 32):
        for x in range(0, W, 32):
            if rnd.random() < 0.38:
                c = rnd.choice([(80, 230, 255), (255, 70, 200), (255, 200, 120), (140, 120, 255)])
                k = rnd.uniform(0.35, 1.0)
                d.rectangle((x + 6, y + 8, x + 26, y + 26), fill=tuple(int(v * k) for v in c))
    im.save(f'{OUT}/windows.png')


def hotel_art():
    W, H = 800, 600
    im = Image.new('RGB', (W, H), (230, 220, 200))
    d = ImageDraw.Draw(im)
    for k in range(7):
        y = 120 + k * 60
        d.line([(0, y + 30 * math.sin(x / 90 + k)) for x in range(0, W, 8)] and
               [(x, y + 30 * math.sin(x / 90 + k)) for x in range(0, W, 8)], fill=(90 + k * 18, 120 + k * 10, 150), width=18)
    im.save(f'{OUT}/hotel_art.png')


if __name__ == '__main__':
    brain_poster()
    laptop_desktop()
    phone_edit()
    for i in range(12):
        viral(i)
    lab_screen()
    fundraiser()
    for i in range(4):
        bill(i)
    coin()
    banner()
    booth()
    windows()
    hotel_art()
    print('ok', sorted(os.listdir(OUT)))
