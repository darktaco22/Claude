"""Finish film 3 ("Agent 22"): frames (720x1280) -> 1080x1920, word-synced captions (1-3 words, bold white, black outline),
in-motion scene joins (whip, flash, zoom, smoke, black, match: edl.TRANSITIONS; no title or chapter cards), game HUDs
(g2: the kid's screen, d5: Zach's), the live-stream UI (b1), history stamps, narration + sound effects, H.264 mp4.
    python3 post3.py [--from N --to M] OUT.mp4      (env ZW=/root/zach_work; frames in $ZW/f3/frames, voice in $ZW/vo3)
Missing frames are filled with the nearest rendered frame (for previews of a partial render). The mix is unlistened:
levels are printed instead."""
import json
import math
import os
import subprocess
import sys
import wave

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import edl  # noqa: E402

ZW = os.environ.get('ZW', '/root/zach_work')
FR = os.environ.get('FRAMES_DIR', f'{ZW}/f3/frames')
W, H = 1080, 1920
FPS = edl.FPS
args = sys.argv[1:]
out = args[-1] if args else '/tmp/f3.mp4'
f_from = int(args[args.index('--from') + 1]) if '--from' in args else 1
f_to = int(args[args.index('--to') + 1]) if '--to' in args else edl.N_FRAMES
VO_DIR = os.environ.get('VO_DIR', f'{ZW}/vo3')     # clean cut: VO_DIR=$ZW/vo3_clean
VO = json.load(open(f'{VO_DIR}/vo.json'))
SHOT = {s['id']: s for s in edl.SHOTS}


def font(size, weight='Black'):
    f = ImageFont.truetype(f'{ZW}/fonts/Montserrat[wght].ttf', size)
    f.set_variation_by_name(weight)
    return f


def anton(size):
    return ImageFont.truetype(f'{ZW}/fonts/Anton-Regular.ttf', size)


SMALL = font(40, 'ExtraBold')
TINY = font(34, 'Bold')


# ---------------------------------------------------------------- captions: chunks of 1-3 words from the word timings
def chunks():
    out = []
    for line in VO['lines']:
        cur = []
        for w in line['words']:
            if cur and len(' '.join(x['w'] for x in cur + [w])) > 15:
                out.append(cur)
                cur = []
            cur.append(w)
            if len(cur) == 3 or w['w'][-1] in ',.?!-:':
                out.append(cur)
                cur = []
        if cur:
            out.append(cur)
    res = []
    for i, c in enumerate(out):
        s = c[0]['s']
        e = c[-1]['e'] + 0.18
        if i + 1 < len(out):
            e = min(e + 0.25, out[i + 1][0]['s']) if out[i + 1][0]['s'] - c[-1]['e'] < 0.5 else min(e, out[i + 1][0]['s'])
        text = ' '.join(x['w'] for x in c).rstrip(',.:').strip('"')
        res.append((s, e, text))
    return res


CHUNKS = chunks()


def caption_at(t):
    for s, e, txt in CHUNKS:
        if s <= t < e:
            return txt, t - s
    return None, 0


CAP_SIZE = 74                     # smaller than film 2's 92: the picture carries the joke
EMPH = {'fuck', 'fucking', 'holy', 'shit', 'cow', 'butt', 'forget', 'actual', 'history', 'cyborg', 'ass', '$80,000', '#22', 'yes', 'vacuum', 'thoughts',
        'firmware', 'robot', 'no'}


def _is_emph(w):
    return w.lower().strip('.,!?:"\'') in EMPH


def draw_caption(im, txt, age, y=0.80):
    """Word by word so key words punch: yellow and a size up. y is the band centre (0..1 of the height)."""
    d = ImageDraw.Draw(im)
    pop = 1.0 + 0.12 * max(0.0, 1 - age / 0.08)
    words = txt.split()
    sizes = [int(CAP_SIZE * pop * (1.22 if _is_emph(w) else 1.0)) for w in words]
    fonts = [font(sz) for sz in sizes]
    space = d.textlength(' ', font=fonts[0])
    widths = [d.textlength(w, font=f) for w, f in zip(words, fonts)]
    total = sum(widths) + space * (len(words) - 1) + 16
    k = min(1.0, (W - 90) / total)
    if k < 1.0:
        fonts = [font(int(sz * k)) for sz in sizes]
        widths = [d.textlength(w, font=f) for w, f in zip(words, fonts)]
        space *= k
        total = sum(widths) + space * (len(words) - 1)
    x = W / 2 - total / 2
    for w, f, wd in zip(words, fonts, widths):
        col = (255, 214, 40) if _is_emph(w) else (255, 255, 255)
        d.text((x, H * y), w, font=f, fill=col, anchor='lm', stroke_width=7, stroke_fill=(0, 0, 0))
        x += wd + space


# caption placement: per shot, the quietest of a few bands (top or bottom, never across the middle where faces and
# gags live), measured on the rendered frames; overrides where a HUD, a bubble or the action owns a band
BANDS = (0.13, 0.20, 0.76, 0.83, 0.89)
CAP_FIX = {'g2': 0.78, 'd5': 0.74, 'b1': 0.13, 'x4': 0.86, 'y1': 0.20, 'y3': 0.20, 'y4': 0.20, 'l6': 0.13,
           'a5': 0.13, 'c10': 0.86}
_CAP_Y = {}


def caption_y(sid):
    if sid in CAP_FIX:
        return CAP_FIX[sid]
    if sid in _CAP_Y:
        return _CAP_Y[sid]
    sh = SHOT[sid]
    best, score = 0.83, None
    samples = [frame_image(f) for f in (sh['f0'] + 2, (sh['f0'] + sh['f1']) // 2, sh['f1'] - 2)] if _HAVE else []
    if samples:
        busy = []
        for im in samples:
            g = np.asarray(im.convert('L').resize((W // 4, H // 4)), np.float32)
            gy, gx = np.abs(np.diff(g, axis=0))[:, :-1], np.abs(np.diff(g, axis=1))[:-1, :]
            busy.append(gx + gy)
        busy = np.mean(busy, 0)
        for b in BANDS:
            r0, r1 = int((b - 0.045) * busy.shape[0]), int((b + 0.045) * busy.shape[0])
            sc = busy[r0:r1, busy.shape[1] // 8: -busy.shape[1] // 8].mean() * (1.12 if b < 0.5 else 1.0)  # prefer low
            if score is None or sc < score:
                best, score = b, sc
    _CAP_Y[sid] = best
    return best


# ---------------------------------------------------------------- scene joins
def _shift(a, dx):
    if dx == 0:
        return a
    r = np.roll(a, dx, axis=1)
    if dx > 0:
        r[:, :dx] = a[:, :1]
    else:
        r[:, dx:] = a[:, -1:]
    return r


def whip(im, w, direction):
    """Horizontal whip-pan: directional blur and a slide, w in 0..1."""
    a = np.asarray(im).astype(np.float32)
    L = int(320 * w)
    taps = 10
    acc = np.zeros_like(a)
    base = int(direction * 260 * w)
    for k in range(taps):
        acc += _shift(a, base + int(direction * L * k / (taps - 1)))
    im.paste(Image.fromarray((acc / taps).clip(0, 255).astype(np.uint8)))


def zoom(im, s, blur):
    """Scale about the centre by s (>1 = in), with a radial smear of `blur` (0..1)."""
    out = None
    n = 5 if blur > 0.05 else 1
    for k in range(n):
        sk = s * (1 + blur * 0.12 * k / max(1, n - 1))
        cw, ch = int(W / sk), int(H / sk)
        x0, y0 = (W - cw) // 2, (H - ch) // 2
        c = im.crop((x0, y0, x0 + cw, y0 + ch)).resize((W, H), Image.BILINEAR)
        out = c if out is None else Image.blend(out, c, 1 / (k + 1))
    im.paste(out)


_SMOKE = None


def smoke(im, a, t):
    global _SMOKE
    if _SMOKE is None:
        rng = np.random.default_rng(5)
        layers = []
        for sc in (8, 16, 32, 64):
            n = rng.random((H // sc + 2, W // sc + 2)).astype(np.float32)
            layers.append(np.asarray(Image.fromarray((n * 255).astype(np.uint8)).resize((W + 2 * sc, H + 2 * sc), Image.BICUBIC),
                                     np.float32) / 255 / sc)
        _SMOKE = layers
    acc = np.zeros((H, W), np.float32)
    tot = 0
    for i, l in enumerate(_SMOKE):
        sc = 8 * 2 ** i
        dy = int((t * 40 * (i + 1)) % sc)
        acc += l[dy:dy + H, :W] * sc
        tot += 1
    acc = acc / tot
    acc = (acc - acc.min()) / (acc.max() - acc.min() + 1e-6)
    m = np.clip((acc - (1 - a)) * 3.0 + a * 0.6, 0, 1)[..., None]
    arr = np.asarray(im).astype(np.float32)
    col = np.array([150, 146, 140], np.float32)
    im.paste(Image.fromarray((arr * (1 - m) + col * m).clip(0, 255).astype(np.uint8)))


def flash(im, amount):
    if amount > 0:
        im.paste(Image.blend(im, Image.new('RGB', im.size, (255, 255, 255)), min(1.0, amount)))


def darken(im, amount):
    if amount > 0:
        im.paste(Image.blend(im, Image.new('RGB', im.size, (0, 0, 0)), min(1.0, amount)))


def join(im, f):
    for s in edl.SHOTS:
        kind = s['join']
        if kind == 'cut':
            continue
        d = f - s['f0']                       # < 0: the end of the shot before; >= 0: the new shot
        if not -6 <= d <= 8:
            continue
        if kind == 'whip':
            if -3 <= d <= 3:
                w = 1 - (abs(d + 0.5) - 0.5) / 3.5
                whip(im, max(0.0, w), -1 if d < 0 else 1)
        elif kind == 'flash':
            if -3 <= d < 0:
                flash(im, (d + 4) / 4)
            elif 0 <= d <= 6:
                flash(im, 1 - d / 7)
        elif kind == 'zoom':
            if -4 <= d < 0:
                u = (d + 5) / 4
                zoom(im, 1 + 0.9 * u * u, u)
            elif 0 <= d <= 4:
                u = 1 - d / 5
                zoom(im, 1 + 0.5 * u * u, u)
        elif kind == 'smoke':
            if -6 <= d < 0:
                smoke(im, (d + 7) / 7, f / FPS)
            elif 0 <= d <= 8:
                smoke(im, 1 - d / 9, f / FPS)
        elif kind == 'black':
            if -2 <= d < 0:
                darken(im, (d + 3) / 3)
            elif 0 <= d <= 2:
                darken(im, 1.0)
            elif d <= 6:
                darken(im, 1 - (d - 2) / 5)
        elif kind == 'match' and 0 <= d <= 5:
            prev = frame_image(s['f0'] - 1)
            im.paste(Image.blend(prev, im, (d + 1) / 7))


# ---------------------------------------------------------------- overlays
def outline_text(d, xy, text, f, fill, stroke=6, anchor='mm'):
    d.text(xy, text, font=f, fill=fill, anchor=anchor, stroke_width=stroke, stroke_fill=(0, 0, 0))


def hud_kid(im, f, s):
    """The kid's screen (g2): his health drains when he's flattened, then the elimination banner and the feed."""
    d = ImageDraw.Draw(im, 'RGBA')
    a = f - s['f0']
    hit = 9
    hp = 100 if a < hit else max(0, 100 - (a - hit) * 50)
    d.rounded_rectangle((60, H - 210, 520, H - 170), 10, fill=(0, 0, 0, 150))
    d.rounded_rectangle((66, H - 204, 66 + int(448 * hp / 100), H - 176), 8, fill=(90, 230, 90, 255))
    outline_text(d, (80, H - 236), f'{hp}', font(40), (255, 255, 255), 4, 'lm')
    d.ellipse((W - 250, 70, W - 60, 260), fill=(30, 90, 40, 170), outline=(255, 255, 255, 200), width=4)   # minimap
    d.polygon([(W - 155, 150), (W - 165, 175), (W - 145, 175)], fill=(255, 255, 255))
    outline_text(d, (W - 155, 290), 'PLAYERS 2', TINY, (255, 255, 255), 3)
    if a >= hit:
        u = min(1.0, (a - hit) / 3)
        k = 1.4 - 0.4 * u
        outline_text(d, (W / 2, H * 0.30), 'ELIMINATED', font(int(120 * k)), (255, 60, 50), 9)
        outline_text(d, (W / 2, H * 0.30 + 105), 'BY  DeadManRolln', font(54, 'ExtraBold'), (255, 255, 255), 6)
        feed = 'DeadManRolln  >>  N0SC0PE_KID'
        tw = d.textlength(feed, font=TINY)
        d.rounded_rectangle((60, 330, 60 + tw + 40, 390), 12, fill=(0, 0, 0, 150))
        d.text((80, 360), feed, font=TINY, fill=(255, 220, 80), anchor='lm')


def hud_zach(im, f, s):
    """Zach's screen (d5): #1, full health, and the input readout: none."""
    d = ImageDraw.Draw(im, 'RGBA')
    a = f - s['f0']
    u = min(1.0, a / 4)
    k = 1.5 - 0.5 * u
    outline_text(d, (W / 2, H * 0.22), '#1', anton(int(170 * k)), (255, 205, 40), 10)
    outline_text(d, (W / 2, H * 0.22 + 130), 'LAST ONE ROLLING', font(58, 'ExtraBold'), (255, 255, 255), 6)
    d.rounded_rectangle((60, H - 210, 520, H - 170), 10, fill=(0, 0, 0, 150))
    d.rounded_rectangle((66, H - 204, 514, H - 176), 8, fill=(90, 230, 90, 255))
    outline_text(d, (80, H - 236), '100', font(40), (255, 255, 255), 4, 'lm')
    outline_text(d, (W - 60, 110), 'ELIMS 22', font(48), (255, 255, 255), 5, 'rm')
    if a >= 8:
        txt = 'CONTROLLER INPUT: NONE'
        tw = d.textlength(txt, font=SMALL)
        d.rounded_rectangle((W / 2 - tw / 2 - 26, H - 330, W / 2 + tw / 2 + 26, H - 266), 14, fill=(0, 0, 0, 170))
        d.text((W / 2, H - 298), txt, font=SMALL, fill=(120, 220, 255), anchor='mm')


CHAT = [('dmr_holder', 'gm zach'), ('wifiwilly', 'how is he doing this'), ('cryptomom', 'love this guy'),
        ('neuro_nerd', 'eyes or brain??'), ('rollin4life', 'DMR fam'), ('jt_22', 'the beard is CLEAN'),
        ('kat', 'sending love to the fam'), ('bagholder99', 'legend'), ('dan', 'rollin rollin rollin')]


def stream_ui(im, f, s):
    d = ImageDraw.Draw(im, 'RGBA')
    d.rounded_rectangle((40, 90, 170, 146), 10, fill=(235, 30, 60, 255))
    d.text((105, 118), 'LIVE', font=SMALL, fill=(255, 255, 255), anchor='mm')
    d.rounded_rectangle((185, 90, 370, 146), 10, fill=(0, 0, 0, 140))
    d.ellipse((203, 109, 221, 127), fill=(235, 30, 60, 255))
    d.text((295, 118), f'{640 + (f - s["f0"]) * 4:,}', font=TINY, fill=(255, 255, 255), anchor='mm')
    n = min(len(CHAT), 3 + (f - s['f0']) // 9)
    y = H * 0.76
    for user, msg in CHAT[max(0, n - 4):n]:
        uw = d.textlength(user + '  ', font=TINY)
        mw = d.textlength(msg, font=TINY)
        d.rounded_rectangle((40, y - 34, 60 + uw + mw + 22, y + 30), 16, fill=(0, 0, 0, 120))
        d.text((60, y), user, font=TINY, fill=(140, 220, 255), anchor='lm')
        d.text((60 + uw, y), msg, font=TINY, fill=(255, 255, 255), anchor='lm')
        y += 74


def stamp(im, text, sub=None):
    d = ImageDraw.Draw(im, 'RGBA')
    f = anton(64)
    d.text((60, H * 0.84), text, font=f, fill=(255, 255, 255, 235), anchor='lm', stroke_width=4, stroke_fill=(0, 0, 0, 200))
    if sub:
        d.text((62, H * 0.84 + 62), sub, font=TINY, fill=(255, 255, 255, 220), anchor='lm', stroke_width=3,
               stroke_fill=(0, 0, 0, 200))


def overlays(im, f):
    s = next(x for x in edl.SHOTS if x['f0'] <= f <= x['f1'])
    sid = s['id']
    if sid == 'g2':
        hud_kid(im, f, s)
    if sid == 'd5':
        hud_zach(im, f, s)
    if sid == 'b1':
        stream_ui(im, f, s)
    if sid == 'y1':
        stamp(im, '300,000 YEARS AGO')
    if sid == 'y3':
        stamp(im, '3500 BC')
    if sid == 'y4':
        stamp(im, '1969')
    return sid


# ---------------------------------------------------------------- frames
_HAVE = None
_CACHE = {}


def frame_image(f):
    """Frame f from FR (PNG local renders or JPG worker frames). A missing frame falls back to the nearest rendered."""
    global _HAVE
    if f in _CACHE:
        return _CACHE[f].copy()
    if _HAVE is None:
        _HAVE = {}
        for x in os.listdir(FR) if os.path.isdir(FR) else []:
            if x.startswith('f_') and x[-4:] in ('.png', '.jpg'):
                n = int(x[2:6])
                if n not in _HAVE or x.endswith('.png'):
                    _HAVE[n] = f'{FR}/{x}'
    if not _HAVE:
        return Image.new('RGB', (W, H))
    p = _HAVE.get(f) or _HAVE[min(_HAVE, key=lambda g: abs(g - f))]
    im = Image.open(p).convert('RGB').resize((W, H), Image.LANCZOS).filter(ImageFilter.UnsharpMask(1.2, 40, 2))
    if len(_CACHE) > 8:
        _CACHE.pop(next(iter(_CACHE)))
    _CACHE[f] = im
    return im.copy()


# ---------------------------------------------------------------- sound: narration + effects, unlistened
def audio(path):
    with wave.open(f'{VO_DIR}/vo.wav') as w:
        sr = w.getframerate()
        vo = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768
        if w.getnchannels() == 2:
            vo = vo.reshape(-1, 2).mean(1)
    n = int(edl.DURATION * sr) + sr
    mix = np.zeros(n, np.float32)
    mix[:len(vo)] += vo[:n]
    fx = np.zeros(n, np.float32)
    rnd = np.random.default_rng(22)

    def add(t, sig, g):
        i = int(t * sr)
        if i >= n or i < 0:
            return
        sig = sig[:n - i]
        fx[i:i + len(sig)] += sig * g

    def tt(d):
        return np.arange(int(d * sr)) / sr

    def lowpass(x, k):
        return np.convolve(x, np.ones(k) / k, 'same')

    def ft(sid, frames=0):
        return SHOT[sid]['t0'] + frames / FPS

    def dur(sid):
        return SHOT[sid]['t1'] - SHOT[sid]['t0']

    def noise(d):
        return rnd.normal(0, 1, int(d * sr))

    def boom(d=0.9, f0=80, f1=34):
        t = tt(d)
        fr = f1 + (f0 - f1) * np.exp(-t * 6)
        ph = 2 * np.pi * np.cumsum(fr) / sr
        return (np.sin(ph) + lowpass(rnd.normal(0, 0.6, len(t)), 30)) * np.exp(-t * 4.5) * np.minimum(1, t / 0.004)

    def thunder(d=2.2):
        t = tt(d)
        x = lowpass(noise(d), 60) * 3
        crack = noise(d) * np.exp(-t * 18) * 0.6
        return (x + crack) * np.exp(-t * 1.6) * (1 + 0.5 * np.sin(t * 9) ** 2)

    def braam(d=2.6):
        t = tt(d)
        s = sum(((2 * ((f * t) % 1) - 1) for f in (55.0, 82.4, 110.3)))
        return lowpass(s, 40) * np.minimum(1, t / 0.08) * np.exp(-t * 1.1)

    def whoosh(d=0.6):
        t = tt(d)
        return lowpass(noise(d), 40) * np.sin(np.pi * t / d) ** 2 * 2.5

    def wind(d):
        t = tt(d)
        return lowpass(noise(d), 300) * 6 * (0.6 + 0.4 * np.sin(2 * np.pi * 0.3 * t)) * np.minimum(1, t / 0.5) * np.minimum(1, (d - t) / 0.5)

    def rain(d):
        t = tt(d)
        return (noise(d) - lowpass(noise(d), 6)) * 0.5 * np.minimum(1, t / 0.2) * np.minimum(1, (d - t) / 0.2)

    def chime(f1=1318, f2=1760):
        t = tt(0.7)
        return (np.sin(2 * np.pi * f1 * t) + np.sin(2 * np.pi * f2 * t) * (t > 0.12)) * np.exp(-t * 6)

    def beep(f=2200, d=0.08):
        t = tt(d)
        return np.sin(2 * np.pi * f * t) * np.minimum(1, (d - t) / 0.01)

    def click():
        t = tt(0.05)
        return noise(0.05) * np.exp(-t * 120)

    def clunk():
        t = tt(0.35)
        return (np.sin(2 * np.pi * 70 * t) + noise(0.35) * 0.5) * np.exp(-t * 20)

    def thud():
        t = tt(0.3)
        return (np.sin(2 * np.pi * 90 * t) * 0.8 + rnd.normal(0, 0.4, len(t))) * np.exp(-t * 28)

    def buzz(d=0.9):
        t = tt(d)
        on = (np.sin(2 * np.pi * 2.5 * t) > 0).astype(float)
        return np.sign(np.sin(2 * np.pi * 150 * t)) * 0.4 * on

    def crash(d=0.8):
        t = tt(d)
        return (noise(d) * np.exp(-t * 7) + lowpass(noise(d), 20) * 2 * np.exp(-t * 4)) * np.minimum(1, t / 0.003)

    def crackle(d, k=140):
        c = np.zeros(int(d * sr), np.float32)
        for _ in range(k):
            i = rnd.integers(0, max(1, len(c) - 400))
            c[i:i + 300] += rnd.normal(0, 1, 300) * np.exp(-np.arange(300) / 60)
        return c

    def cheer(d):
        t = tt(d)
        x = lowpass(noise(d), 8) - lowpass(noise(d), 40)
        am = 0.7 + 0.3 * np.sin(2 * np.pi * 3.1 * t) * np.sin(2 * np.pi * 0.7 * t)
        return x * am * np.minimum(1, t / 0.25) * np.minimum(1, (d - t) / 0.4) * 2.5

    def choir(d):
        t = tt(d)
        v = 1 + 0.004 * np.sin(2 * np.pi * 5.2 * t)
        x = sum(np.sin(2 * np.pi * f * v * t) * g for f, g in ((220, 1), (277.2, 0.8), (329.6, 0.8), (440, 0.5), (554.4, 0.3)))
        return x * np.minimum(1, t / 0.5) * np.minimum(1, (d - t) / 0.6) * 0.35

    def hum(d, f=120):
        t = tt(d)
        return (np.sin(2 * np.pi * f * t) * 0.6 + np.sin(2 * np.pi * f * 2 * t) * 0.3) * np.minimum(1, t / 0.2) * np.minimum(1, (d - t) / 0.2)

    def whistle(d=0.9, f0=600, f1=2400):
        t = tt(d)
        fr = f0 + (f1 - f0) * t / d
        return np.sin(2 * np.pi * np.cumsum(fr) / sr) * np.minimum(1, t / 0.05) * np.minimum(1, (d - t) / 0.1)

    def boing(d=0.5):
        t = tt(d)
        fr = 180 + 220 * np.exp(-t * 6) * np.cos(2 * np.pi * 14 * t)
        return np.sin(2 * np.pi * np.cumsum(fr) / sr) * np.exp(-t * 5)

    def arp(notes, step=0.09, d=0.9):
        t = tt(d)
        return sum(np.sign(np.sin(2 * np.pi * f * t)) * 0.3 * (t > k * step) for k, f in enumerate(notes)) * np.exp(-t * 2.5)

    def tick():
        t = tt(0.03)
        return np.sin(2 * np.pi * 3000 * t) * np.exp(-t * 200)

    def screech(d=0.9):
        t = tt(d)
        fr = 1400 - 300 * t / d
        return (np.sin(2 * np.pi * np.cumsum(fr) / sr) * 0.5 + (noise(d) - lowpass(noise(d), 4)) * 0.4) * np.exp(-t * 2)

    # void: two status beeps on the LED blinks
    add(ft('v2', 14), beep(), 0.06)
    add(ft('v2', 20), beep(), 0.06)
    # pier: wind under the storm, thunder on the lightning, rain on the cloud
    add(ft('p1'), wind(SHOT['p4']['t1'] - SHOT['p1']['t0']), 0.06)
    add(ft('p3', 4), thunder(2.6), 0.24)
    add(ft('p4'), rain(dur('p4')), 0.10)
    # nook: one click per stare, a western whistle under the showdown, the buzz
    for k in range(4):
        add(ft('n2', 6 + k * 8), click(), 0.12)
    add(ft('n3'), whistle(1.4, 900, 700), 0.04)
    add(ft('n4', 6), wind(dur('n4')), 0.05)
    add(ft('n6'), buzz(dur('n6')), 0.05)
    # recruit: desert wind, holo hums, the scatter, slow-mo braam, door slam
    add(ft('r1'), wind(SHOT['r6']['t1'] - SHOT['r1']['t0']), 0.04)
    add(ft('r2'), hum(dur('r2') + dur('r3'), 220), 0.03)
    add(ft('r2', 8), whistle(0.8, 400, 1800) * 0.5, 0.05)
    # r4: the demo drill spins up, the guy screams and bolts, the line scatters, a chair goes over
    d = 1.4
    t = tt(d)
    fr = 300 + 1500 * np.minimum(1, t / 0.45)
    add(ft('r4', 2), (np.sin(2 * np.pi * np.cumsum(fr) / sr) * 0.5 + np.sin(4 * np.pi * np.cumsum(fr) / sr) * 0.3) *
        np.minimum(1, t / 0.05) * np.minimum(1, (d - t) / 0.3), 0.07)
    add(ft('r4', 8), crackle(0.9, 80), 0.06)

    def scream(d=1.3, f0=420):
        t = tt(d)
        f = f0 * (1 + 0.35 * np.minimum(1, t / 0.15)) * (1 + 0.03 * np.sin(2 * np.pi * 6.5 * t))
        saw = 2 * ((np.cumsum(f) / sr) % 1) - 1
        x = saw + 0.25 * rnd.normal(0, 1, len(t))
        x = np.convolve(x, np.ones(3) / 3, 'same') - np.convolve(x, np.ones(25) / 25, 'same')     # nasal band
        return x * np.minimum(1, t / 0.04) * np.minimum(1, (d - t) / 0.35)
    add(ft('r4', 12), scream(1.5), 0.10)
    add(ft('r4', 20), scream(0.9, 520), 0.05)
    add(ft('r4', 24), scream(0.8, 360), 0.04)
    add(ft('r4', 18), whoosh(0.8), 0.18)
    add(ft('r4', 30), thud(), 0.22)
    # r4 pan lands on Zach: a slurp
    t = tt(0.5)
    add(ft('r4', 50), (rnd.normal(0, 1, len(t)) - np.convolve(rnd.normal(0, 1, len(t)), np.ones(8) / 8, 'same')) *
        (0.6 + 0.4 * np.sin(2 * np.pi * 18 * t)) * np.sin(np.pi * t / 0.5), 0.05)
    add(ft('r5'), braam(dur('r5') + 0.6), 0.18)
    add(SHOT['r6']['t1'] - 7 / FPS, boom(0.6, 110, 40), 0.35)
    # clean room: banks clunk on, the deli ding, the twirl, laser hum, the cyborg braam, update chime
    for row in range(3):
        add(ft('c1', 14 + row * 6), clunk(), 0.25)
    add(ft('c2', 16), chime(), 0.14)
    add(ft('c3', 10), whoosh(0.5), 0.18)
    add(ft('c5'), hum(dur('c5'), 90), 0.05)
    add(ft('c6'), braam(dur('c6')), 0.20)
    add(ft('c6'), whoosh(1.0), 0.15)
    add(ft('c10', 40), chime(1568, 2093), 0.14)
    # den: wake sounds
    add(ft('d1'), chime(880, 1320), 0.08)
    add(ft('d2'), boom(0.4, 200, 120), 0.10)
    add(ft('d3'), beep(1500, 0.12), 0.06)
    # gamer: the arena squash, elimination sting, the kettle scream, the victory, the controller spike
    add(ft('g2', 9), boing(), 0.18)
    add(ft('g2', 10), arp((784, 622, 523, 392), 0.08, 0.8), 0.10)
    add(ft('g3', 3), whistle(dur('g3') + 0.3, 1200, 2600), 0.05)
    add(ft('d5'), arp((523, 659, 784, 1046), 0.1, 1.0), 0.10)
    for k in range(4):
        add(ft('d5', 6 + k * 6), boom(0.4, 160, 70), 0.08)
    add(ft('g4', 4), whoosh(0.7), 0.2)
    add(SHOT['g4']['t1'] - 0.08, crash(0.7), 0.30)
    # factory: elevator clank, servo whirs, the zoom whoosh
    add(ft('a1', 6), clunk(), 0.3)
    add(ft('a2'), hum(dur('a2'), 340) * 0.5, 0.04)
    for k in range(5):
        add(ft('a2', 4 + k * 9), whistle(0.35, 600, 900) * 0.4, 0.04)
    add(ft('a6', 10), crackle(0.4, 12), 0.06)
    add(ft('a7', 20), whoosh(0.9), 0.2)
    # history (kept from film 2): fire, stone, radio beep
    add(ft('y2'), crackle(dur('y2'), 60), 0.07)
    add(ft('y3'), lowpass(noise(dur('y3')), 200) * 5, 0.08)
    add(ft('y4', 4), beep(2500, 0.2), 0.05)
    # lounge: the vacuum hums, a choir for History, the phone fizzes
    add(ft('l1'), choir(dur('l1')), 0.06)
    add(ft('l1'), hum(SHOT['l4']['t1'] - SHOT['l1']['t0'], 180) * 0.4, 0.03)
    add(ft('l4'), choir(dur('l4') + 0.4), 0.12)
    add(ft('l4', 6), boom(0.7, 60, 40), 0.15)
    add(ft('l6', 24), crackle(dur('l6') - 1.0, 120), 0.07)
    # launch: ignition roar, cheer and money, the holy-shit hit
    add(ft('x2', 14), lowpass(noise(dur('x2') + dur('x3')), 25) * 6 * np.minimum(1, tt(dur('x2') + dur('x3')) / 0.4), 0.10)
    add(ft('x2', 14), boom(1.5, 60, 25), 0.35)
    add(ft('x3'), cheer(dur('x3')), 0.06)
    for k in range(10):
        add(ft('x3', 10 + k * 9), tick(), 0.10)
    add(ft('x4', 6), boom(1.0, 90, 30), 0.35)
    # bed: chat pops
    for k in range(12):
        add(ft('b2', 4 + k * 3), beep(900 + 60 * (k % 5), 0.05), 0.04)
    # studio: the mug set down
    add(ft('t1', 44), thud(), 0.12)
    # money: gulls and lapping water, the bill avalanche, a tape-measure snap, the sledgehammer
    add(ft('m1'), lowpass(noise(dur('m1')), 50) * 3, 0.04)
    add(ft('m2', 8), whoosh(dur('m2') - 0.4), 0.10)
    add(ft('m3', 26), click(), 0.2)
    add(ft('m4', 34), crash(1.2), 0.32)
    add(ft('m4', 34), boom(0.9, 70, 30), 0.3)
    # kitchen: one tick a second at 3 a.m., the clock spinning, the goggles whine and the radio
    for k in range(int(dur('w1'))):
        add(ft('w1') + k, tick(), 0.06)
    for k in range(int(dur('w2') * 12)):
        add(ft('w2', 4) + k / 12, tick(), 0.05)
    add(ft('w3', 16), whistle(0.6, 3000, 5200) * 0.3, 0.05)
    add(ft('w3', 30), noise(0.25) * 0.3, 0.04)
    # road: a peel-out screech, the hero braam, the final hit and a held chord
    add(ft('e1', 34), screech(1.0), 0.14)
    add(ft('e2'), braam(dur('e2') + 1.0), 0.22)
    add(ft('e3', 14), boom(1.4, 70, 28), 0.32)
    add(ft('e3', 14), choir(min(4.0, dur('e3'))), 0.08)
    # joins: a whoosh on every whip, a hit on flash and black
    for s in edl.SHOTS:
        if s['join'] == 'whip':
            add(s['t0'] - 0.15, whoosh(0.4), 0.22)
        elif s['join'] in ('flash', 'black'):
            add(s['t0'], boom(0.5, 120, 45), 0.18)
        elif s['join'] == 'smoke':
            add(s['t0'] - 0.25, whoosh(0.8), 0.12)
    # duck the effects under the narration so the voice sits ~6 dB above them
    k = max(1, int(0.08 * sr))
    vfull = np.zeros(n, np.float32)
    vfull[:len(vo)] = vo[:n]
    env = np.convolve(np.abs(vfull), np.ones(k) / k, mode='same')
    speaking = np.convolve((env > 0.01).astype(float), np.ones(k) / k, mode='same')
    fx *= 0.71 * (1.0 - 0.5 * speaking)
    mix += fx
    peak = np.abs(mix).max()
    mix = mix / max(1.0, peak / 0.89)

    def db(x):
        return 20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-9)
    act = np.abs(fx) > 1e-4
    va = np.abs(vfull) > 1e-3
    print(f'levels: narration {db(vfull[va]):.1f} dBFS rms (while speaking), effects {db(fx[act]):.1f} dBFS rms (where present), '
          f'{db(fx[act & va]):.1f} under speech, peak {20 * np.log10(np.abs(mix).max()):.1f} dBFS  (unlistened)')
    with wave.open(path, 'w') as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes((mix[:int(edl.DURATION * sr)] * 32767).astype(np.int16).tobytes())


if __name__ == '__main__':
    wav = out + '.wav'
    audio(wav)
    t0 = (f_from - 1) / FPS
    cmd = ['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
           '-ss', f'{t0:.3f}', '-i', wav, '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'slow', '-crf', '16',
           '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', out]
    frame_image(f_from)
    miss = [f for f in range(f_from, f_to + 1) if f not in _HAVE]
    print('MISSING frames:', len(miss), miss[:20], flush=True)
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for f in range(f_from, f_to + 1):
        im = frame_image(f)
        sid = overlays(im, f)
        join(im, f)
        t = (f - 1) / FPS
        txt, age = caption_at(t)
        if txt:
            draw_caption(im, txt, age, caption_y(sid))
        p.stdin.write(im.tobytes())
    p.stdin.close()
    p.wait()
    os.remove(wav)
    print('wrote', out)
