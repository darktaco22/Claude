"""2D textures for the Zach film, drawn with PIL.

    python3 textures.py <fonts_dir> <out_dir>

godspeed.png  the print on Zach's black sweatshirt (after his 30 Nov 2026 photo): "GODSPEED" arched in heavy
              orange-gold letters over a faded drag-racing scene (driver in red with a raised fist, orange car).
"""
import math
import os
import random
import sys

from PIL import Image, ImageDraw, ImageFilter, ImageFont


def arched_text(img, text, font, cx, cy, radius, color, outline, ow, spread_deg):
    """Letters on an arc (centre cx, cy+radius), upright to the arc."""
    n = len(text)
    for i, ch in enumerate(text):
        a = math.radians(-spread_deg / 2 + spread_deg * i / (n - 1))
        x = cx + radius * math.sin(a)
        y = cy + radius * (1 - math.cos(a))
        w, h = font.getbbox(ch)[2:]
        tile = Image.new('RGBA', (w + 4 * ow, h + 4 * ow), (0, 0, 0, 0))
        d = ImageDraw.Draw(tile)
        d.text((2 * ow, 2 * ow), ch, font=font, fill=color, stroke_width=ow, stroke_fill=outline)
        tile = tile.rotate(-math.degrees(a), resample=Image.BICUBIC, expand=True)
        img.alpha_composite(tile, (int(x - tile.width / 2), int(y - tile.height / 2)))


def distress(img, amount, seed=3):
    """Cracked, washed-out screen print: punch random specks out of the alpha."""
    rnd = random.Random(seed)
    mask = Image.new('L', img.size, 255)
    d = ImageDraw.Draw(mask)
    for _ in range(int(amount * img.width * img.height / 900)):
        x, y = rnd.uniform(0, img.width), rnd.uniform(0, img.height)
        r = rnd.uniform(1, 5)
        d.ellipse((x - r, y - r * rnd.uniform(0.3, 1), x + r, y + r), fill=rnd.randint(0, 120))
    mask = mask.filter(ImageFilter.GaussianBlur(0.6))
    a = img.getchannel('A')
    img.putalpha(Image.composite(a, Image.new('L', img.size, 0), mask))
    return img


def godspeed(fonts, out):
    W, H = 1024, 1024
    img = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    # faded scene: pale grey cloud of tyre smoke in an oval
    scene = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(scene)
    rnd = random.Random(7)
    for _ in range(420):
        x = rnd.gauss(W * 0.5, W * 0.2)
        y = rnd.gauss(H * 0.6, H * 0.1)
        r = rnd.uniform(30, 90)
        g = rnd.randint(175, 225)
        sd.ellipse((x - r, y - r * 0.7, x + r, y + r * 0.7), fill=(g, g, g - 6, rnd.randint(110, 190)))
    oval = Image.new('L', (W, H), 0)
    ImageDraw.Draw(oval).ellipse((80, 360, W - 80, H - 150), fill=255)
    oval = oval.filter(ImageFilter.GaussianBlur(40))
    scene.putalpha(Image.composite(scene.getchannel('A'), Image.new('L', (W, H), 0), oval))
    img.alpha_composite(scene)
    # red speckle (dirt / sparks) like the print
    for _ in range(500):
        x, y = rnd.gauss(W * 0.5, W * 0.22), rnd.gauss(H * 0.66, H * 0.09)
        r = rnd.uniform(1, 4)
        d.ellipse((x - r, y - r, x + r, y + r), fill=(150, 30, 25, rnd.randint(90, 200)))
    # driver in a red suit, fist raised (left of centre)
    red, dark = (190, 45, 35, 255), (70, 15, 12, 255)
    d.polygon([(370, 820), (330, 560), (360, 500), (430, 520), (470, 640), (520, 700), (500, 820)], fill=red)
    d.polygon([(355, 520), (300, 360), (330, 345), (395, 505)], fill=red)          # raised arm
    d.ellipse((288, 300, 345, 360), fill=dark)                                          # fist
    d.ellipse((415, 560, 520, 650), fill=(235, 235, 230, 255))                          # white helmet
    d.rectangle((430, 590, 510, 615), fill=(40, 40, 50, 255))                           # visor
    # orange car to the right: wheelie-bar dragster nose and the parachute pole
    org = (226, 120, 30, 255)
    d.polygon([(560, 820), (600, 600), (640, 560), (690, 560), (720, 600), (740, 820)], fill=org)
    d.ellipse((610, 600, 700, 700), fill=(40, 30, 25, 255))                             # cockpit
    d.rectangle((640, 470, 655, 565), fill=(30, 25, 25, 255))
    d.rectangle((600, 462, 700, 480), fill=(30, 25, 25, 255))
    d.ellipse((520, 760, 600, 860), fill=(30, 28, 28, 255))
    d.ellipse((700, 760, 780, 860), fill=(30, 28, 28, 255))
    # GODSPEED, arched, heavy orange-gold with a dark brown outline
    font = ImageFont.truetype(os.path.join(fonts, 'Ultra-Regular.ttf'), 120)
    arched_text(img, 'GODSPEED', font, W / 2, 260, 1000, (232, 150, 40, 255), (60, 30, 10, 255), 5, 40)
    img = distress(img, 1.0)
    img.save(os.path.join(out, 'godspeed.png'))


def main():
    fonts, out = sys.argv[1], sys.argv[2]
    os.makedirs(out, exist_ok=True)
    godspeed(fonts, out)
    print('textures written to', out)


if __name__ == '__main__':
    main()
