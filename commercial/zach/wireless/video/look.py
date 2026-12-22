"""Finish the Wireless Drip frames: per-shot grade to the chapter targets measured on the references (TREATMENT.md),
halation/bloom, gate weave (GOLD HOUR), fine grain, vignette, 1080p, location supers and the title.

    python3 look.py SRC OUT [--ids r1,v3] [--frames 1-400] [--jobs 4]
SRC holds f_####.jpg (1280x720) from the workers; OUT gets g_####.jpg (1920x1080). Then encode:
    ffmpeg -framerate 24 -i OUT/g_%04d.jpg -i song.m4a -map 0:v -map 1:a -c:v libx264 -preset slow -crf 16 \\
        -pix_fmt yuv420p -c:a copy -shortest wireless_drip.mp4
Per-shot levels are measured once on three frames of the shot, so the grade never pumps within a shot.
"""
import json
import math
import os
import sys
from multiprocessing import Pool

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from scipy import ndimage

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import edl  # noqa: E402

FONTS = os.path.join(os.path.dirname(os.path.dirname(HERE)), 'film', 'assets', 'fonts')
W, H = 1920, 1080

# chapter looks: levels targets (display-referred luminance: p2, p50, p98), saturation, shadow/highlight tints,
# halation (strength, colour), grain, weave
LOOKS = {
    'RELIC': dict(black=0.04, mid=0.41, white=0.67, sat=0.12, lo=(0.94, 0.98, 1.06), hi=(1.0, 1.0, 1.0),
                  hal=0.10, hal_col=(1.0, 0.95, 0.9), grain=0.012, weave=0.0, curve=0.0),
    'GOLD': dict(black=0.066, mid=0.28, white=0.70, sat=0.80, lo=(0.98, 1.0, 1.03), hi=(1.07, 1.0, 0.88),
                 hal=0.30, hal_col=(1.0, 0.38, 0.14), grain=0.016, weave=0.35, curve=0.15),
    'NIGHT': dict(black=0.03, mid=0.16, white=0.62, sat=0.70, lo=(0.95, 0.98, 1.08), hi=(1.06, 0.98, 0.86),
                  hal=0.40, hal_col=(1.0, 0.40, 0.16), grain=0.02, weave=0.35, curve=0.1),
    'MONO': dict(black=0.016, mid=0.21, white=0.985, sat=0.0, lo=(1, 1, 1), hi=(1, 1, 1),
                 hal=0.22, hal_col=(1.0, 1.0, 1.0), grain=0.022, weave=0.0, curve=0.35),
    'PURPLE': dict(black=0.03, mid=0.26, white=0.95, sat=1.15, lo=(0.92, 0.85, 1.12), hi=(1.06, 0.88, 1.12),
                   hal=0.30, hal_col=(0.85, 0.45, 1.0), grain=0.018, weave=0.0, curve=0.2),
    'ORBIT': dict(black=0.012, mid=0.17, white=0.90, sat=1.05, lo=(0.92, 0.86, 1.14), hi=(1.03, 0.97, 1.05),
                  hal=0.25, hal_col=(0.8, 0.5, 1.0), grain=0.016, weave=0.0, curve=0.2),
}
NIGHT_IDS = {'x2', 'x3', 'x5', 'g13'}

SUPERS = {   # shot id: text (fictional places only), lower left
    'v1': 'VILLA SOLANA  19:42',
    'v19': 'CAMPO VERDE  HOLE 9',
    'm1': 'HILL HOUSE  13:22',
    'm25': 'RUTA 22',
    'o1': 'LOW EARTH ORBIT',
}
TITLE = ('WIRELESS DRIP', 'r1')


def look_of(s):
    if s['set'] == 'relic':
        return 'RELIC'
    if s['set'] in ('terrace', 'golf'):
        if 'night' in s['act'] or s['id'] in NIGHT_IDS:
            return 'NIGHT'
        return 'GOLD'
    if s['set'] == 'house':
        return 'PURPLE' if 'purple' in s['act'] else 'MONO'
    return 'ORBIT'


def lum(a):
    return a[..., 0] * 0.2126 + a[..., 1] * 0.7152 + a[..., 2] * 0.0722


def load(src, f):
    return np.asarray(Image.open(os.path.join(src, f'f_{f:04d}.jpg')).convert('RGB'), dtype=np.float32) / 255.0


def measure(src, s):
    fs = [s['f0'], (s['f0'] + s['f1']) // 2, s['f1']]
    ps = []
    for f in fs:
        p = os.path.join(src, f'f_{f:04d}.jpg')
        if os.path.exists(p):
            y = lum(load(src, f))[::4, ::4]
            ps.append(np.percentile(y, (2, 50, 98)))
    return np.mean(ps, axis=0).tolist() if ps else None


def tone(y, src3, tgt3, amount=0.75, curve=0.0):
    """Monotone curve through (src p2, p50, p98) -> (target), blended by amount; an S-curve on top."""
    s = np.array(src3, dtype=np.float64)
    t = np.array(tgt3, dtype=np.float64)
    t = s + (t - s) * amount
    s = np.maximum.accumulate(np.clip(s, 1e-4, 1.0) + np.array([0, 1e-3, 2e-3]))
    xs = np.concatenate(([0.0], s, [1.0]))
    ys = np.concatenate(([0.0], t, [min(1.0, t[2] + (1 - s[2]) * 1.1)]))
    ys = np.maximum.accumulate(ys)
    # limit the slope (a flat backdrop stretched hard shows 8-bit banding)
    for i in range(1, len(xs)):
        ys[i] = min(ys[i], ys[i - 1] + 2.2 * (xs[i] - xs[i - 1]))
    out = np.interp(y, xs, ys)
    if curve:
        m = t[1]
        k = (out - m)
        out = out + curve * k * (1 - np.abs(k) * 2).clip(0, 1) * 0.6
    return out.clip(0, 1)


def grade(a, L, stats, mix_to=None, mix=0.0):
    y = lum(a)
    yt = tone(y, stats, (L['black'], L['mid'], L['white']), curve=L['curve'])
    ratio = (yt / np.maximum(y, 1e-4))[..., None]
    c = (a * ratio).clip(0, 1.5)
    yc = yt[..., None]
    c = yc + L['sat'] * (c - yc)
    lo = np.array(L['lo'])[None, None, :]
    hi = np.array(L['hi'])[None, None, :]
    wlo = ((1 - yc) ** 2)
    whi = yc ** 2
    c = c * (1 + (lo - 1) * wlo) * (1 + (hi - 1) * whi)
    if mix_to is not None and mix > 0:
        c2 = grade(a, mix_to, stats)
        c = c * (1 - mix) + c2 * mix
    return c.clip(0, 1)


def halation(c, strength, col, scale=1.0):
    if strength <= 0:
        return c
    y = lum(c)
    hl = np.clip((y - 0.72) / 0.28, 0, 1) ** 1.5
    b1 = ndimage.gaussian_filter(hl, 6 * scale)
    b2 = ndimage.gaussian_filter(hl, 22 * scale)
    g = (0.55 * b1 + 0.45 * b2)[..., None] * np.array(col)[None, None, :]
    return (c + strength * g * (1 - c * 0.5)).clip(0, 1)


def grain(c, amt, seed):
    if amt <= 0:
        return c
    rng = np.random.default_rng(seed)
    n = rng.standard_normal(c.shape[:2]).astype(np.float32)
    n = ndimage.gaussian_filter(n, 0.65) * 1.6
    y = lum(c)
    w = (4 * y * (1 - y)).clip(0.25, 1.0)
    return (c + (amt * n * w)[..., None]).clip(0, 1)


def vignette(c, k=0.16):
    h, w = c.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    r2 = ((xx - w / 2) / (w / 2)) ** 2 * 0.7 + ((yy - h / 2) / (h / 2)) ** 2 * 0.5
    return c * (1 - k * r2)[..., None]


_FONT_CACHE = {}


def font(name, size):
    key = (name, size)
    if key not in _FONT_CACHE:
        _FONT_CACHE[key] = ImageFont.truetype(os.path.join(FONTS, name), size)
    return _FONT_CACHE[key]


def spaced(draw, xy, text, fnt, fill, track):
    x, y = xy
    for ch in text:
        draw.text((x, y), ch, font=fnt, fill=fill)
        x += draw.textlength(ch, font=fnt) + track
    return x


def overlays(img, s, f):
    """Location super (lower left, 6-frame fades) and the title over the opening light."""
    u_in = (f - s['f0']) / 6.0
    u_out = (s['f1'] - f) / 6.0
    a = max(0.0, min(1.0, u_in, u_out))
    txt = SUPERS.get(s['id'])
    if txt and a > 0:
        lay = Image.new('RGBA', img.size, (0, 0, 0, 0))
        d = ImageDraw.Draw(lay)
        spaced(d, (86, H - 104), txt, font('IBMPlexMono-Medium.ttf', 27), (245, 245, 240, int(225 * a)), 3.0)
        img = Image.alpha_composite(img.convert('RGBA'), lay).convert('RGB')
    if s['id'] == TITLE[1]:
        u = (f - s['f0']) / max(1, s['f1'] - s['f0'])
        ta = max(0.0, min(1.0, (u - 0.35) / 0.2, (1.0 - u) / 0.12))
        if ta > 0:
            lay = Image.new('RGBA', img.size, (0, 0, 0, 0))
            d = ImageDraw.Draw(lay)
            fnt = font('IBMPlexMono-Regular.ttf', 60)
            text = TITLE[0]
            wdt = sum(d.textlength(ch, font=fnt) + 22 for ch in text) - 22
            spaced(d, ((W - wdt) / 2, H * 0.80), text, fnt, (250, 250, 248, int(235 * ta)), 22)
            img = Image.alpha_composite(img.convert('RGBA'), lay).convert('RGB')
    return img


def shot_at(f):
    for s in edl.SHOTS:
        if s['f0'] <= f <= s['f1']:
            return s


def process(args):
    src, out, f, stats = args
    s = shot_at(f)
    L = LOOKS[look_of(s)]
    a = load(src, f)
    # weave before the upscale (sub-pixel, 24 fps hand-cranked feel; GOLD only)
    if L['weave']:
        dx = L['weave'] * (math.sin(f * 0.71) + 0.5 * math.sin(f * 1.93 + 1.0))
        dy = L['weave'] * 0.6 * (math.sin(f * 0.53 + 2.0) + 0.5 * math.sin(f * 2.31))
        a = ndimage.shift(a, (dy, dx, 0), order=1, mode='nearest')
    mix_to, mix = None, 0.0
    if s['id'] == 'm29':                      # black and white bleeds into purple across "Purple in the clouds"
        L = LOOKS['MONO']
        mix_to, mix = LOOKS['PURPLE'], max(0.0, min(1.0, (f - s['f0']) / max(1, s['f1'] - s['f0']) * 1.4 - 0.2))
    c = grade(a, L, stats, mix_to, mix)
    img = Image.fromarray((c * 255).astype(np.uint8)).resize((W, H), Image.LANCZOS)
    img = img.filter(ImageFilter.UnsharpMask(radius=1.4, percent=55, threshold=2))
    c = np.asarray(img, dtype=np.float32) / 255.0
    c = halation(c, L['hal'], L['hal_col'])
    c = vignette(c)
    c = grain(c, L['grain'], f)
    if 'fade' in s['act']:                    # the last shot fades to black over its last second
        k = max(0.0, min(1.0, (s['f1'] - f) / 24.0))
        c = c * k
    img = Image.fromarray((c.clip(0, 1) * 255).astype(np.uint8))
    img = overlays(img, s, f)
    img.save(os.path.join(out, f'g_{f:04d}.jpg'), quality=94, subsampling=0)
    return f


def main():
    src, out = sys.argv[1], sys.argv[2]
    os.makedirs(out, exist_ok=True)
    argv = sys.argv[3:]
    ids = set(argv[argv.index('--ids') + 1].split(',')) if '--ids' in argv else None
    rng = None
    if '--frames' in argv:
        a, b = argv[argv.index('--frames') + 1].split('-')
        rng = (int(a), int(b))
    jobs = int(argv[argv.index('--jobs') + 1]) if '--jobs' in argv else 4
    mid_only = '--mid' in argv
    cache = os.path.join(out, 'stats.json')
    stats = json.load(open(cache)) if os.path.exists(cache) else {}
    work = []
    for s in edl.SHOTS:
        if ids and s['id'] not in ids:
            continue
        if s['id'] not in stats:
            m = measure(src, s)
            if m is None:
                continue
            stats[s['id']] = m
        fs = [(s['f0'] + s['f1']) // 2] if mid_only else range(s['f0'], s['f1'] + 1)
        for f in fs:
            if rng and not (rng[0] <= f <= rng[1]):
                continue
            if os.path.exists(os.path.join(src, f'f_{f:04d}.jpg')):
                work.append((src, out, f, stats[s['id']]))
    json.dump(stats, open(cache, 'w'))
    with Pool(jobs) as p:
        for i, f in enumerate(p.imap_unordered(process, work, chunksize=4)):
            if i % 200 == 0:
                print('graded', i, 'of', len(work), flush=True)
    print('LOOK-DONE', len(work))


if __name__ == '__main__':
    main()
