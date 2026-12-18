"""2D textures for the Zach film, drawn with PIL.

    python3 textures.py <fonts_dir> <out_dir>

godspeed.png  the print on Zach's black sweatshirt (after his 30 Nov 2026 photo): "GODSPEED" arched in heavy
              orange-gold letters over a faded scene: a Formula 1 driver in his car holding a trophy up.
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
    # Formula 1 car from the front, driver in the cockpit holding a trophy up (as on his sweatshirt)
    tyre, body, org = (28, 26, 26, 255), (150, 30, 25, 255), (226, 120, 30, 255)
    for x0 in (170, 704):                                                               # front tyres
        d.rounded_rectangle((x0, 640, x0 + 150, 840), 40, fill=tyre)
        d.rectangle((x0 + 20, 700, x0 + 130, 712), fill=(70, 66, 64, 255))
    d.polygon([(150, 850), (874, 850), (860, 815), (164, 815)], fill=org)               # front wing
    d.polygon([(190, 815), (834, 815), (820, 800), (204, 800)], fill=body)
    d.polygon([(460, 815), (564, 815), (548, 640), (476, 640)], fill=body)              # nose cone
    d.polygon([(320, 700), (704, 700), (650, 600), (374, 600)], fill=body)              # sidepods / cockpit sides
    d.polygon([(560, 640), (640, 640), (628, 500), (600, 470), (572, 500)], fill=org)   # airbox
    d.rectangle((594, 430, 606, 475), fill=tyre)                                        # T-cam
    d.rectangle((566, 424, 634, 438), fill=tyre)
    d.ellipse((448, 548, 552, 648), fill=(238, 236, 230, 255))                          # helmet
    d.rectangle((456, 580, 544, 606), fill=(35, 35, 45, 255))                           # visor
    d.rectangle((448, 620, 552, 632), fill=(190, 45, 35, 255))                          # helmet stripe
    d.arc((420, 520, 580, 700), 200, 340, fill=tyre, width=12)                          # halo
    # red race-suit arm raised from the cockpit, glove, gold trophy
    red, glove, gold, gold_d = (196, 46, 36, 255), (40, 38, 38, 255), (232, 178, 52, 255), (150, 100, 25, 255)
    d.line([(440, 612), (395, 545), (360, 470)], fill=red, width=46, joint='curve')
    d.ellipse((330, 430, 392, 492), fill=glove)
    d.polygon([(334, 440), (390, 440), (380, 420), (344, 420)], fill=gold)              # trophy stem
    d.rectangle((326, 432, 398, 446), fill=gold_d)                                      # base plate
    d.pieslice((300, 300, 424, 430), 0, 180, fill=gold)                                 # cup
    d.rectangle((300, 338, 424, 366), fill=gold)
    d.arc((276, 330, 318, 392), 90, 270, fill=gold, width=9)                            # handles
    d.arc((406, 330, 448, 392), 270, 90, fill=gold, width=9)
    d.line([(318, 356), (330, 410)], fill=(255, 228, 140, 255), width=6)                # shine
    # GODSPEED, arched, heavy orange-gold with a dark brown outline
    font = ImageFont.truetype(os.path.join(fonts, 'Ultra-Regular.ttf'), 150)
    arched_text(img, 'GODSPEED', font, W / 2, 170, 700, (232, 150, 40, 255), (60, 30, 10, 255), 6, 58)
    img = distress(img, 1.0)
    img.save(os.path.join(out, 'godspeed.png'))


def main():
    fonts, out = sys.argv[1], sys.argv[2]
    os.makedirs(out, exist_ok=True)
    godspeed(fonts, out)
    print('textures written to', out)


if __name__ == '__main__':
    main()
