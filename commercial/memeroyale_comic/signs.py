"""python3 signs.py : the neon signs and posters of Meme City (plain lettering, our own jokes) -> /dev/shm/gp/tex"""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
C = os.path.dirname(os.path.abspath(__file__)) + '/..'
F = dict(l=C + '/assets/lilita.ttf', a=C + '/memeroyale_song/video/fonts/Anton-Regular.ttf', c=C + '/party/assets/ComicNeue-Bold.ttf')
OUT = os.environ.get('TEX', '/dev/shm/gp/tex')
S = [('gm', 'GM', 'l', 'fff2a0', 'ff2f8e', 1), ('hodl', 'HODL', 'a', '18e0ff', '160a3c', 0), ('wagmi', 'WAGMI', 'l', 'ff4fa8', '1a0838', 1), ('moon', 'MOON?', 'l', 'ffe14a', '3a0f5c', 1), ('rug', 'RUGS', 'a', 'ffffff', 'd0203c', 1),
     ('dip', 'BUY THE DIP', 'a', '5cff9a', '08203a', 0), ('ramen', 'RAMEN 24H', 'l', 'ffb02e', '4a0a1e', 1), ('pump', 'PUMP', 'a', 'ff5a2e', '12082c', 0), ('ngmi', 'NGMI', 'a', '9a6bff', '0c0626', 0), ('bonk', 'BONK', 'l', '1a0838', 'ffb02e', 1)]


def main():
    os.makedirs(OUT, exist_ok=True)
    for n, t, f, fg, bg, hor in S:
        fo = ImageFont.truetype(F[f], 200)
        if hor:
            b = fo.getbbox(t)
            im = Image.new('RGB', (b[2] + 120, 300), '#' + bg)
            d = ImageDraw.Draw(im)
            d.text((60, 150), t, font=fo, fill='#' + fg, anchor='lm')
        else:
            w = t.replace(' ', '')
            im = Image.new('RGB', (280, 205 * len(w) + 70), '#' + bg)
            d = ImageDraw.Draw(im)
            for i, c in enumerate(w):
                d.text((140, 140 + 205 * i), c, font=fo, fill='#' + fg, anchor='mm')
        d.rounded_rectangle((14, 14, im.width - 15, im.height - 15), 26, outline='#' + fg, width=12)
        im.save(f'{OUT}/sg_{n}.png')
    for k, (c0, c1, c2) in enumerate((('2a2f66', '3c4488', 'ffd27a'), ('3d2a5e', '55397c', '8ff0ff'), ('5a2c4e', '7c3c60', 'ffc46a'), ('1f3f5c', '2c567a', 'ff9ad0'))):   # four facades: big plain shapes, window groups instead of a grid
        r = np.random.default_rng(k)
        im = Image.new('RGB', (768, 768), '#' + c0)
        d = ImageDraw.Draw(im)
        for y in range(8):
            d.rectangle((0, y * 96 + 84, 768, y * 96 + 96), fill='#' + c1)
            for x in range(8):
                u = r.random()
                col = c2 if u < .26 else ('ffffff' if u < .30 else '141238')
                if u < .86:
                    d.rectangle((x * 96 + 22, y * 96 + 20, x * 96 + 74, y * 96 + 76), fill='#' + col)
                    if u < .3:
                        d.rectangle((x * 96 + 22, y * 96 + 20, x * 96 + 74, y * 96 + 20 + int(r.integers(4, 30))), fill='#' + c1)
        im.filter(ImageFilter.GaussianBlur(.6)).save(f'{OUT}/blk_{k}.png')
    im = Image.new('RGB', (1400, 520), '#20104a')
    d = ImageDraw.Draw(im)
    d.text((700, 205), 'MEME ROYALE', font=ImageFont.truetype(F['l'], 210), fill='#7dff9a', anchor='mm')
    d.text((700, 400), 'LAST MEME STANDING', font=ImageFont.truetype(F['a'], 110), fill='#ffd23e', anchor='mm')
    im.save(f'{OUT}/sg_bill.png')


main()
