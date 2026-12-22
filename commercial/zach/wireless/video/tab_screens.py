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
