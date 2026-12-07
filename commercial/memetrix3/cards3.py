#!/usr/bin/env python3
"""THE MEMETRIX III: the 2D parts. The title (SCRIPT.md 0, 0:07-0:14), the closing cards (3:18-3:30) and the
post-credits black. Writes ROOT/<name>/f#####.jpg (1286x723, like the 3D frames) and edl_<name>.json (frames, cues,
hits) so finish3 treats them like any other sequence.

    python3 cards3.py ROOT [title] [closing] [postcredits]

Everything sits inside the 2.39:1 band finish3 letterboxes to (y 92..631 of 723).
"""
import json
import math
import os
import random
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
W, H = 1286, 723
BAND0, BAND1 = 92, 631
FPS = 24
FONT_BLACK = '/usr/share/fonts/opentype/inter/InterDisplay-Black.otf'
FONT_BOLD = '/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf'
FONT_TEXT = '/usr/share/fonts/opentype/inter/Inter-SemiBold.otf'
if not os.path.exists(FONT_TEXT):
    FONT_TEXT = FONT_BOLD


def font(path, size):
    return ImageFont.truetype(path, size)


def ease_out(x):
    x = min(1.0, max(0.0, x))
    return 1 - (1 - x) ** 3


def ease_in(x):
    x = min(1.0, max(0.0, x))
    return x * x * x


def smooth(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


# --------------------------------------------------------------------------------------------- chrome lettering
def chrome_text(text, size, fnt=FONT_BLACK, glint=None, track=0):
    """RGBA image of `text` in chrome: sky-blue top, white band, a hard dark horizon, warm brown below, a bright
    rim, a dark outline. glint: 0..1 position of a diagonal specular sweep (None = none)."""
    f = font(fnt, size)
    widths = [f.getbbox(ch)[2] for ch in text]
    tw = sum(widths) + track * (len(text) - 1)
    asc, desc = f.getmetrics()
    pad = int(size * 0.12)
    w, h = tw + 2 * pad, asc + desc + 2 * pad
    mask = Image.new('L', (w, h), 0)
    d = ImageDraw.Draw(mask)
    x = pad
    for ch, cw in zip(text, widths):
        d.text((x, pad), ch, font=f, fill=255)
        x += cw + track
    bb = mask.getbbox()
    y0, y1 = bb[1], bb[3]
    yy = (np.arange(h)[:, None] - y0) / max(1, (y1 - y0))
    yy = np.repeat(yy, w, axis=1)
    top = np.array([0.35, 0.55, 0.85]) * 255
    white = np.array([0.97, 0.98, 1.0]) * 255
    dark = np.array([0.10, 0.10, 0.16]) * 255
    brown = np.array([0.62, 0.45, 0.30]) * 255
    low = np.array([0.95, 0.85, 0.70]) * 255
    col = np.zeros((h, w, 3))
    for a0, a1, c0, c1 in ((-1, 0.0, top, top), (0.0, 0.48, top, white), (0.48, 0.52, white, dark),
                           (0.52, 0.56, dark, brown), (0.56, 1.0, brown, low), (1.0, 3.0, low, low)):
        m = (yy >= a0) & (yy < a1)
        k = ((yy - a0) / max(1e-6, a1 - a0))[m][:, None]
        col[m] = c0 * (1 - k) + c1 * k
    if glint is not None:
        xx = np.arange(w)[None, :] / w
        g = np.exp(-((xx - yy * 0.25 - (glint * 1.6 - 0.3)) / 0.04) ** 2)
        col += g[:, :, None] * 255 * 0.9
    col = np.clip(col, 0, 255)
    m = np.asarray(mask).astype(np.float32) / 255
    inner = np.asarray(mask.filter(ImageFilter.MinFilter(3))).astype(np.float32) / 255
    rim = np.clip(m - inner, 0, 1)                                   # bright edge
    col = col * (1 - rim[:, :, None] * 0.6) + 255 * rim[:, :, None] * 0.6
    out = np.zeros((h, w, 4), np.uint8)
    outline = np.asarray(mask.filter(ImageFilter.MaxFilter(max(3, size // 18 * 2 + 1)))).astype(np.float32) / 255
    out[:, :, :3] = (col * m[:, :, None]).astype(np.uint8)
    out[:, :, 3] = (np.maximum(m, outline) * 255).astype(np.uint8)
    return Image.fromarray(out, 'RGBA')


def glow(img, radius, strength):
    """Add a soft glow of an RGB(A) image to itself."""
    g = img.filter(ImageFilter.GaussianBlur(radius))
    a = np.asarray(img).astype(np.float32)
    b = np.asarray(g).astype(np.float32)
    return Image.fromarray(np.clip(a + b * strength, 0, 255).astype(np.uint8), img.mode)


def background(t, seed=3, base=(10, 11, 16)):
    """Near-black blue-grey with a faint drifting haze and a vignette."""
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    r = np.hypot((xx - W / 2) / W, (yy - H / 2) / H)
    v = np.clip(1.15 - r * 1.1, 0.25, 1.0)
    haze = 0.5 + 0.5 * np.sin(xx / 180.0 + t * 0.4) * np.sin(yy / 140.0 - t * 0.25)
    img = np.stack([base[i] * v + 6 * haze * v for i in range(3)], -1)
    return img


class Ash:
    """Ash-grey flakes that fall upward (rise), swaying."""

    def __init__(self, n=220, seed=5):
        rng = random.Random(seed)
        self.p = [dict(x=rng.uniform(0, W), y=rng.uniform(0, H), v=rng.uniform(18, 55), s=rng.uniform(1.4, 4.2),
                       ph=rng.uniform(0, 6.3), sw=rng.uniform(6, 22), a=rng.uniform(0.25, 0.8)) for _ in range(n)]

    def draw(self, img, t, alpha=1.0):
        d = ImageDraw.Draw(img, 'RGBA')
        for q in self.p:
            y = (q['y'] - q['v'] * t) % (H + 40) - 20
            x = q['x'] + q['sw'] * math.sin(q['ph'] + t * 1.3 + y / 90.0)
            g = int(150 + 60 * q['a'])
            a = int(255 * q['a'] * alpha)
            s = q['s']
            d.ellipse([x - s, y - s * 0.6, x + s, y + s * 0.6], fill=(g, g, g - 6, a))


def save(img, path):
    if img.mode != 'RGB':
        img = img.convert('RGB')
    img.save(path, quality=93)


def write_edl(name, n, cues=(), hits=None):
    frames = [[0, k / max(1, n - 1), k / FPS] for k in range(n)]
    json.dump(dict(fps=FPS, scene_fps=FPS, frames=frames, cues=list(cues), hits=hits or {}, shots=[], tracks={},
                   eyes={}, frame_scale=1.0), open(os.path.join(HERE, 'edl_%s.json' % name), 'w'))


# ----------------------------------------------------------------------------------------------------- title
T_DRAW0, T_DRAW1 = 0.25, 2.5          # the chart draws itself
T_SINK0, T_SINK1 = 2.5, 3.4           # and sinks below the frame
T_TITLE = 3.2                         # THE MEMETRIX III
T_LET0, DT_LET = 3.9, 0.16            # CAPITULATION, letter by letter
T_TITLE_END = 7.0


def chart_curve(n=400, seed=9):
    """A pump, a double top, then a roll over and a crash (0..1 in y, up = 1)."""
    rng = np.random.default_rng(seed)
    x = np.linspace(0, 1, n)
    base = 0.25 + 0.55 * np.exp(-((x - 0.58) / 0.22) ** 2) + 0.06 * np.exp(-((x - 0.42) / 0.05) ** 2)
    base -= 0.55 * smooth_arr((x - 0.7) / 0.3)
    walk = np.cumsum(rng.standard_normal(n)) * 0.012
    walk -= np.linspace(walk[0], walk[-1], n)
    return x, np.clip(base + walk + 0.03 * rng.standard_normal(n), -0.2, 1.0)


def smooth_arr(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)


def title(root):
    out = os.path.join(root, 'title')
    os.makedirs(out, exist_ok=True)
    n = int(T_TITLE_END * FPS)
    cx, cy = chart_curve()
    peak = int(np.argmax(cy))
    ash = Ash()
    big = chrome_text('THE MEMETRIX III', 92, track=6)
    word = 'CAPITULATION'
    f_let = 74
    letters = [chrome_text(ch, f_let, fnt=FONT_BLACK) for ch in word]
    fl = font(FONT_BLACK, f_let)
    adv = [fl.getbbox(ch)[2] + 14 for ch in word]
    lx0 = (W - sum(adv) + 14) // 2
    lands = [T_LET0 + k * DT_LET + 0.22 for k in range(len(word))]
    X0, X1, Y0, Y1 = 120, W - 120, BAND1 - 70, BAND0 + 60
    for k in range(n):
        t = k / FPS
        bg = background(t)
        img = Image.fromarray(bg.astype(np.uint8), 'RGB')
        d = ImageDraw.Draw(img, 'RGBA')
        # grid
        sink = (ease_in((t - T_SINK0) / (T_SINK1 - T_SINK0)) * (H + 200)) if t > T_SINK0 else 0.0
        ga = int(40 * (1 - smooth((t - T_SINK0) / 0.6)))
        if ga > 0:
            for gx in range(X0, X1 + 1, 96):
                d.line([(gx, BAND0 + 20 + sink), (gx, BAND1 - 20 + sink)], fill=(90, 110, 140, ga), width=1)
            for gy in range(BAND0 + 30, BAND1 - 10, 64):
                d.line([(X0, gy + sink), (X1, gy + sink)], fill=(90, 110, 140, ga), width=1)
        # the chart
        prog = smooth((t - T_DRAW0) / (T_DRAW1 - T_DRAW0))
        m = int(prog * (len(cx) - 1))
        if m > 1 and sink < H + 150:
            layer = Image.new('RGBA', (W, H), (0, 0, 0, 0))
            dl = ImageDraw.Draw(layer)
            pts = [(X0 + (X1 - X0) * cx[i], Y0 + (Y1 - Y0) * cy[i] + sink) for i in range(m + 1)]
            up = pts[:min(len(pts), peak + 1)]
            dn = pts[peak:] if len(pts) > peak else []
            if len(up) > 1:
                dl.line(up, fill=(70, 255, 140, 255), width=4, joint='curve')
            if len(dn) > 1:
                dl.line(dn, fill=(255, 60, 60, 255), width=4, joint='curve')
            hx, hy = pts[-1]
            col = (70, 255, 140, 255) if m <= peak else (255, 60, 60, 255)
            dl.ellipse([hx - 7, hy - 7, hx + 7, hy + 7], fill=col)
            layer = glow(layer, 8, 1.4)
            img.paste(layer, (0, 0), layer)
            if m > peak and t < T_SINK0 + 0.3:                       # the price tag rolls with the head
                pf = font(FONT_BOLD, 26)
                price = 69420 * (0.2 + cy[m]) / (0.2 + cy[peak])
                d = ImageDraw.Draw(img, 'RGBA')
                d.text((hx + 14, hy - 16), '$%s' % format(int(price), ','), font=pf, fill=(255, 90, 90, 230))
        # ash, rising (fades in as the chart goes)
        ash.draw(img, t, alpha=0.25 + 0.75 * smooth((t - 2.2) / 1.5))
        # THE MEMETRIX III
        if t >= T_TITLE:
            a = smooth((t - T_TITLE) / 0.5)
            s = 1.0 + 0.06 * (1 - ease_out((t - T_TITLE) / 1.2))
            gl = (t - T_TITLE - 0.4) / 1.3
            b = chrome_text('THE MEMETRIX III', 92, track=6, glint=gl if 0 <= gl <= 1 else None) if 0 <= gl <= 1 else big
            b = b.resize((int(b.width * s), int(b.height * s)), Image.LANCZOS)
            if a < 1:
                al = np.asarray(b).copy()
                al[:, :, 3] = (al[:, :, 3] * a).astype(np.uint8)
                b = Image.fromarray(al, 'RGBA')
            img.paste(b, ((W - b.width) // 2, 228 - b.height // 2), b)
        # CAPITULATION, sinking into place letter by letter (each lands with a jolt)
        shake = 0.0
        x = lx0
        for i, (L, ch) in enumerate(zip(letters, word)):
            t0 = T_LET0 + i * DT_LET
            if t >= t0:
                u = (t - t0) / 0.22
                sc_ = 1.0
                if u < 1:                                            # slams down: big and high -> its place
                    dy = -(1 - ease_in(u)) * 38
                    sc_ = 1.0 + 0.9 * (1 - ease_in(u))
                    al = smooth(u * 2.5)
                else:
                    dy = 5 * math.exp(-(u - 1) * 3) * math.sin((u - 1) * 9)   # a small settle
                    al = 1.0
                Li = L
                if sc_ != 1.0:
                    Li = L.resize((int(L.width * sc_), int(L.height * sc_)), Image.LANCZOS)
                if al < 1:
                    arr = np.asarray(Li).copy()
                    arr[:, :, 3] = (arr[:, :, 3] * al).astype(np.uint8)
                    Li = Image.fromarray(arr, 'RGBA')
                ox, oy = (Li.width - L.width) / 2, (Li.height - L.height) * 0.75
                img.paste(Li, (int(x - ox), int(352 + dy - oy)), Li)
                if 0 <= t - lands[i] < 0.12:
                    shake = max(shake, 5 * (1 - (t - lands[i]) / 0.12))
                    dd = ImageDraw.Draw(img, 'RGBA')                 # a dust puff at its feet
                    r = 10 + 160 * (t - lands[i])
                    dd.ellipse([x + adv[i] / 2 - r * 1.6, 352 + 92 - r * 0.25, x + adv[i] / 2 + r * 1.6,
                                352 + 92 + r * 0.25], fill=(160, 160, 165, int(110 * (1 - (t - lands[i]) / 0.12))))
            x += adv[i]
        if shake > 0:
            rng = random.Random(k)
            img = img.transform(img.size, Image.AFFINE, (1, 0, rng.uniform(-shake, shake), 0, 1,
                                                         rng.uniform(-shake, shake)), resample=Image.BILINEAR)
        fade = min(1.0, (T_TITLE_END - t) / 0.35)                    # out to the raid
        if fade < 1:
            img = Image.fromarray((np.asarray(img).astype(np.float32) * fade).astype(np.uint8))
        save(img, os.path.join(out, 'f%05d.jpg' % k))
    hits = dict(draw0=T_DRAW0, draw1=T_DRAW1, peak=T_DRAW0 + (T_DRAW1 - T_DRAW0) * peak / len(cx),
                sink0=T_SINK0, sink1=T_SINK1, title=T_TITLE, lands=lands, end=T_TITLE_END)
    write_edl('title', n, hits=hits)
    print('title', n, 'frames')


# --------------------------------------------------------------------------------------------------- closing
RETURNING = [('ANON', 'zcat'), ('MICHI', 'michi'), ('SLERF', 'slerf'), ('MENSA', 'mensa'),
             ('JEANPHIL / JEANWHALE', 'jeanphil'), ('SWORDCAT', 'swordcat'), ('TOSHI', 'toshi'),
             ('THE WHALE', 'whale'), ('MOM', 'voice')]
NEW = [('WOJAK', 'An ordinary holder at the end of his rope.', 'First to break, first to buy back.'),
       ('GIGA', 'Held through every cycle.', 'One word at a time.'),
       ('MOODENG', "Giga's tiny, furious sidekick.", 'Bites things.'),
       ('THE LIQUIDATORS', "The Whale's army.", 'Grizzlies in riot armour. Red SELL visors.')]
CREDITS = [('SETS', ['Polygonal Mind (CC0): tomb-chaser-2, transit, aero-system, crystal-crossroads',
                     'Quaternius: Modular Sci-Fi pack (CC0)',
                     'Poly Haven: models and HDRIs (CC0)']),
           ('SOUND', ['"Oculus Audio Pack 01" by Oculus VR, LLC (Meta Open Sound),',
                      'licensed under CC BY 4.0']),
           ('MOTION', ['CMU Graphics Lab Motion Capture Database (cgspeed BVH conversion)'])]
C_RET0, C_NEW0, DT_NEW = 0.0, 2.7, 0.95
C_TAG = C_NEW0 + DT_NEW * len(NEW) + 0.1
C_CRED = C_TAG + 2.7
C_END = 12.0


def card_alpha(t, t0, t1, fin=0.25, fout=0.25):
    return smooth((t - t0) / fin) * smooth((t1 - t) / fout)


def blit_text(img, xy, text, fnt, size, fill, alpha, anchor='mm', glow_r=0):
    if alpha <= 0:
        return
    layer = Image.new('RGBA', img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.text(xy, text, font=font(fnt, size), fill=fill[:3] + (int(255 * alpha),), anchor=anchor)
    if glow_r:
        layer = glow(layer, glow_r, 0.9)
    img.paste(layer, (0, 0), layer)


def closing(root):
    out = os.path.join(root, 'closing')
    os.makedirs(out, exist_ok=True)
    n = int(C_END * FPS)
    ash = Ash(n=120, seed=8)
    chrome = {nm: chrome_text(nm, 64) for nm, _, _ in NEW}
    tag = chrome_text('NOBODY HOLDS ALONE.', 70, track=4)
    for k in range(n):
        t = k / FPS
        img = Image.fromarray(background(t, base=(8, 9, 13)).astype(np.uint8), 'RGB')
        ash.draw(img, t, alpha=0.5)
        # the returning cast, two columns
        a = card_alpha(t, C_RET0, C_NEW0)
        if a > 0:
            blit_text(img, (W // 2, 150), 'STARRING', FONT_BOLD, 22, (150, 170, 200), a)
            for i, (nm, model) in enumerate(RETURNING):
                col, row = (0, i) if i < 5 else (1, i - 5)
                x = W // 2 - 250 + col * 500
                y = 215 + row * 72 + (36 if col else 0)
                dy = 10 * (1 - smooth((t - C_RET0 - 0.05 * i) / 0.5))
                blit_text(img, (x, y + dy), nm, FONT_BLACK, 34, (235, 238, 245), a)
        # the new cards, one each
        for i, (nm, l1, l2) in enumerate(NEW):
            t0 = C_NEW0 + i * DT_NEW
            a = card_alpha(t, t0, t0 + DT_NEW, 0.15, 0.15)
            if a <= 0:
                continue
            u = (t - t0) / DT_NEW
            c = chrome[nm]
            s = 1.0 + 0.05 * u
            ci = c.resize((int(c.width * s), int(c.height * s)), Image.LANCZOS)
            arr = np.asarray(ci).copy()
            arr[:, :, 3] = (arr[:, :, 3] * a).astype(np.uint8)
            ci = Image.fromarray(arr, 'RGBA')
            img.paste(ci, ((W - ci.width) // 2, 300 - ci.height // 2), ci)
            blit_text(img, (W // 2, 205), 'NEW', FONT_BLACK, 24, (255, 70, 70), a, glow_r=6)
            blit_text(img, (W // 2, 385), l1, FONT_TEXT, 26, (210, 215, 225), a)
            blit_text(img, (W // 2, 422), l2, FONT_TEXT, 26, (150, 160, 180), a)
        # the tagline
        a = card_alpha(t, C_TAG, C_CRED, 0.5, 0.4)
        if a > 0:
            s = 1.0 + 0.03 * (t - C_TAG)
            ti = tag.resize((int(tag.width * s), int(tag.height * s)), Image.LANCZOS)
            arr = np.asarray(ti).copy()
            arr[:, :, 3] = (arr[:, :, 3] * a).astype(np.uint8)
            ti = Image.fromarray(arr, 'RGBA')
            img.paste(ti, ((W - ti.width) // 2, H // 2 - ti.height // 2), ti)
        # the asset credits
        a = card_alpha(t, C_CRED, C_END + 1, 0.4)
        if a > 0:
            y = 170
            for head, lines in CREDITS:
                blit_text(img, (W // 2, y), head, FONT_BOLD, 20, (150, 170, 200), a)
                y += 34
                for ln in lines:
                    blit_text(img, (W // 2, y), ln, FONT_TEXT, 22, (225, 228, 235), a)
                    y += 32
                y += 26
            blit_text(img, (W // 2, y + 10), 'Thank you.', FONT_TEXT, 20, (140, 150, 170), a)
        fade = min(1.0, (C_END - t) / 0.5)
        if fade < 1:
            img = Image.fromarray((np.asarray(img).astype(np.float32) * fade).astype(np.uint8))
        save(img, os.path.join(out, 'f%05d.jpg' % k))
    write_edl('closing', n, hits=dict(new=[C_NEW0 + i * DT_NEW for i in range(len(NEW))], tag=C_TAG, cred=C_CRED,
                                      end=C_END))
    print('closing', n, 'frames')


# ----------------------------------------------------------------------------------------------- post-credits
def postcredits(root):
    out = os.path.join(root, 'postcredits')
    os.makedirs(out, exist_ok=True)
    vo = json.load(open(os.path.join(HERE, 'pack', 'vo', 'vo.json')))
    t_o70 = 1.2
    n = int((t_o70 + vo['o70']['dur'] + 1.3) * FPS)
    black = Image.new('RGB', (W, H), (0, 0, 0))
    for k in range(n):
        save(black, os.path.join(out, 'f%05d.jpg' % k))
    write_edl('postcredits', n, cues=[dict(id='o70', t=t_o70, far=True)], hits=dict(o70=t_o70))
    print('postcredits', n, 'frames')


if __name__ == '__main__':
    root = sys.argv[1]
    which = sys.argv[2:] or ['title', 'closing', 'postcredits']
    for w in which:
        globals()[w](root)
