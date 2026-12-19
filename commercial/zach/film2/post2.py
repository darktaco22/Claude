"""Finish film 2: frames (720x1280) -> 1080x1920, word-synced captions (1-3 words, bold white, black outline), chapter
cards, graphic overlays (live UI, counters, year stamps, the phone insert), narration + sound effects, H.264 mp4.
    python3 post2.py [--from N --to M] OUT.mp4      (env ZW=/root/zach_work; frames in $ZW/f2/frames, voice in $ZW/vo2)
Missing frames are filled with the nearest rendered frame (for previews of a partial render). The mix is unlistened:
levels are printed instead."""
import json
import math
import os
import subprocess
import sys
import wave

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import edl  # noqa: E402
from script import CHAPTERS  # noqa: E402

ZW = os.environ.get('ZW', '/root/zach_work')
FR = os.environ.get('FRAMES_DIR', f'{ZW}/f2/frames')
W, H = 1080, 1920
FPS = edl.FPS
args = sys.argv[1:]
out = args[-1]
f_from = int(args[args.index('--from') + 1]) if '--from' in args else 1
f_to = int(args[args.index('--to') + 1]) if '--to' in args else edl.N_FRAMES
VO = json.load(open(f'{ZW}/vo2/vo.json'))
LINE_T = {l['id']: l['start'] for l in VO['lines']}
SHOT = {s['id']: s for s in edl.SHOTS}


def font(size, weight='Black'):
    f = ImageFont.truetype(f'{ZW}/fonts/Montserrat[wght].ttf', size)
    f.set_variation_by_name(weight)
    return f


def anton(size):
    return ImageFont.truetype(f'{ZW}/fonts/Anton-Regular.ttf', size)


CAP = font(92)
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
        text = ' '.join(x['w'] for x in c).rstrip(',.:')
        res.append((s, e, text))
    return res


CHUNKS = chunks()


def caption_at(t):
    for s, e, txt in CHUNKS:
        if s <= t < e:
            return txt, t - s
    return None, 0


def draw_caption(im, txt, age):
    d = ImageDraw.Draw(im)
    pop = 1.0 + 0.12 * max(0.0, 1 - age / 0.08)            # tiny pop-in like the reels
    f = font(int(92 * pop)) if pop > 1.001 else CAP
    bbox = d.textbbox((0, 0), txt, font=f, stroke_width=8)
    tw = bbox[2] - bbox[0]
    if tw > W - 80:                                     # too wide: shrink
        f = font(int(92 * pop * (W - 80) / tw))
    d.text((W / 2, H * 0.64), txt, font=f, fill=(255, 255, 255), anchor='mm', stroke_width=8, stroke_fill=(0, 0, 0))


# ---------------------------------------------------------------- chapter cards (not spoken: a slam-in title, a boom)
CARD_LEN = 1.15
CARDS = sorted((LINE_T[k], n, title) for k, (n, title) in CHAPTERS.items())


def chapter_card(im, t):
    for t0, n, title in CARDS:
        a = t - t0
        if 0 <= a < CARD_LEN:
            break
    else:
        return
    u = min(1.0, a / (4 / FPS))
    scale = 1.45 - 0.45 * (1 - (1 - u) ** 3)
    fade = min(1.0, (CARD_LEN - a) / (4 / FPS))
    band = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(band)
    cy = int(H * 0.30)
    d.rectangle((0, cy - 150, W, cy + 120), fill=(0, 0, 0, int(150 * fade)))
    d.rectangle((0, cy - 150, W, cy - 142), fill=(255, 196, 0, int(255 * fade)))
    d.rectangle((0, cy + 112, W, cy + 120), fill=(255, 196, 0, int(255 * fade)))
    small = anton(int(56 * scale))
    d.text((W / 2, cy - 88), f'CHAPTER {n}', font=small, fill=(255, 196, 0, int(255 * fade)), anchor='mm')
    big = font(int(118 * scale))
    bb = d.textbbox((0, 0), title, font=big, stroke_width=8)
    if bb[2] - bb[0] > W - 70:
        big = font(int(118 * scale * (W - 70) / (bb[2] - bb[0])))
    jx = int(10 * (1 - u) * math.sin(a * 90))           # a hit of shake as it lands
    d.text((W / 2 + jx, cy + 22), title, font=big, fill=(255, 255, 255, int(255 * fade)), anchor='mm', stroke_width=8,
           stroke_fill=(0, 0, 0, int(255 * fade)))
    im.paste(Image.alpha_composite(im.convert('RGBA'), band).convert('RGB'))


# ---------------------------------------------------------------- overlays
CHAT = [('dmr_holder', 'GM ZACH'), ('wifiwilly', 'how is he typing??'), ('cryptomom', 'love this guy'),
        ('neuro_nerd', 'the cursor is SO smooth'), ('rollin4life', 'DMR fam'), ('jt_22', 'commute = 0 ft lol'),
        ('kat', 'sending love to the fam'), ('bagholder99', 'legend'), ('dan', 'blanket gang')]


def stream_ui(im, f, s):
    d = ImageDraw.Draw(im, 'RGBA')
    d.rounded_rectangle((40, 90, 170, 146), 10, fill=(235, 30, 60, 255))
    d.text((105, 118), 'LIVE', font=SMALL, fill=(255, 255, 255), anchor='mm')
    d.rounded_rectangle((185, 90, 370, 146), 10, fill=(0, 0, 0, 140))
    d.ellipse((203, 109, 221, 127), fill=(235, 30, 60, 255))                # viewer dot (no such glyph in the font)
    d.text((295, 118), f'{1180 + (f - s["f0"]) * 3:,}', font=TINY, fill=(255, 255, 255), anchor='mm')
    n = min(len(CHAT), 3 + (f - s['f0']) // 10)
    y = H * 0.80
    for user, msg in CHAT[max(0, n - 4):n]:
        uw = d.textlength(user + '  ', font=TINY)
        mw = d.textlength(msg, font=TINY)
        d.rounded_rectangle((40, y - 34, 60 + uw + mw + 22, y + 30), 16, fill=(0, 0, 0, 120))
        d.text((60, y), user, font=TINY, fill=(140, 220, 255), anchor='lm')
        d.text((60 + uw, y), msg, font=TINY, fill=(255, 255, 255), anchor='lm')
        y += 74


def label(im, text, col=(255, 255, 255), bg=(0, 0, 0, 170), y=200, size=58, x=None):
    d = ImageDraw.Draw(im, 'RGBA')
    f = font(size)
    b = d.textbbox((0, 0), text, font=f)
    w = b[2] - b[0]
    cx = W / 2 if x is None else x
    d.rounded_rectangle((cx - w / 2 - 28, y - size * 0.8, cx + w / 2 + 28, y + size * 0.8), 18, fill=bg)
    d.text((cx, y), text, font=f, fill=col, anchor='mm')


def stamp(im, text, sub=None):
    """Documentary year stamp, lower left, typewriter-ish."""
    d = ImageDraw.Draw(im, 'RGBA')
    f = anton(64)
    d.text((60, H * 0.84), text, font=f, fill=(255, 255, 255, 235), anchor='lm', stroke_width=4, stroke_fill=(0, 0, 0, 200))
    if sub:
        d.text((62, H * 0.84 + 62), sub, font=TINY, fill=(255, 255, 255, 220), anchor='lm', stroke_width=3,
               stroke_fill=(0, 0, 0, 200))


def count(f, s, n0, n1, frames, curve=1.0):
    u = min(1.0, max(0.0, (f - s['f0']) / frames))
    return n0 + (n1 - n0) * u ** curve


_EDIT = None


def phone_insert(im, f, s):
    """Their first edit: the phone screen, full frame, over the blurred room (a 2D insert, as in the reels)."""
    global _EDIT
    if _EDIT is None:
        _EDIT = Image.open(f'{ZW}/tex/phone_edit.png').convert('RGB')
    bg = im.filter(ImageFilter.GaussianBlur(18)).point(lambda v: int(v * 0.55))
    im.paste(bg)
    u = min(1.0, (f - s['f0']) / 10)
    k = 0.9 + 0.08 * (1 - (1 - u) ** 3) + 0.0015 * (f - s['f0'])
    pw, ph = int(560 * k), int(1213 * k)
    d = ImageDraw.Draw(im)
    x0, y0 = (W - pw) // 2, (H - ph) // 2 - 40
    d.rounded_rectangle((x0 - 18, y0 - 18, x0 + pw + 18, y0 + ph + 18), 64, fill=(12, 12, 14))
    scr = _EDIT.resize((pw, ph), Image.LANCZOS)
    mask = Image.new('L', (pw, ph), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, pw, ph), 48, fill=255)
    im.paste(scr, (x0, y0), mask)
    if f > s['f1'] - 9:
        cx, cy = x0 + int(pw * 0.82), y0 + int(ph * 0.09)
        d.ellipse((cx - 34, cy - 34, cx + 34, cy + 34), outline=(255, 255, 255), width=6)


def flash(im, amount):
    if amount > 0:
        im.paste(Image.blend(im, Image.new('RGB', im.size, (255, 255, 255)), min(1.0, amount)))


def bloom(im, amount):
    glow = im.filter(ImageFilter.GaussianBlur(40)).point(lambda v: int(v * amount))
    im.paste(ImageChops.screen(im, glow))


def overlays(im, f):
    s = next(x for x in edl.SHOTS if x['f0'] <= f <= x['f1'])
    sid = s['id']
    a = f - s['f0']
    if sid in ('c3', 'c4', 'c5'):                         # the triple zoom on ALS: a lightning hit on every cut
        flash(im, 0.85 - 0.3 * a)
    if sid in ('b1', 'b2'):
        stream_ui(im, f, s)
    if sid == 'b4' and a >= 8:
        label(im, 'COMMUTE: 0 FT')
    if sid == 'b5' and a >= 6:
        label(im, 'DRESS CODE: BLANKET')
    if sid == 'e4':
        secs = int(count(f, s, 0, 3 * 3600 + 47 * 60 + 12, s['f1'] - s['f0'], curve=2.2))
        label(im, f'TYPING... {secs // 3600}:{secs // 60 % 60:02d}:{secs % 60:02d}', y=200)
    if sid == 'o6':
        label(im, 'HUMAN HAIR  vs  ONE THREAD', y=200, size=50)
    if sid == 'o8':
        label(im, f'{int(count(f, s, 0, 1024, 26)):,} ELECTRODES', col=(255, 214, 120), y=200)
    if sid == 'y1':
        stamp(im, '300,000 YEARS AGO')
    if sid == 'y3':
        stamp(im, '3500 BC')
    if sid == 'y4':
        stamp(im, '1969')
    if sid == 'v5':
        stamp(im, 'NOW', 'a man, a vacuum, his thoughts')
    if sid == 'v7':
        phone_insert(im, f, s)
    if sid == 'k3':
        label(im, f'{int(count(f, s, 0, 413, 34))} FOLLOWERS', col=(120, 220, 255), y=200)
    if sid in ('k4', 'k5'):
        s4 = SHOT['k4']
        span = SHOT['k5']['f1'] - s4['f0']
        u = min(1.0, (f - s4['f0']) / (span * 0.62))
        x = 382 ** u                                       # exponential: 1x .. 382x
        label(im, f'{x:,.0f}x' if x >= 10 else f'{x:.1f}x', col=(120, 255, 170), y=230, size=110)
    if sid == 'w1':
        bloom(im, 0.55 * min(1.0, a / 14))
    if sid == 'w2':
        bloom(im, 0.35)


# ---------------------------------------------------------------- frames
_HAVE = None


def frame_image(f):
    """Frame f from FR: local renders are PNG, worker frames are JPG (frames_jpg/<version>/ copied in). A missing frame
    falls back to the nearest one rendered (reported at the start)."""
    global _HAVE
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
    return Image.open(p).convert('RGB').resize((W, H), Image.LANCZOS).filter(ImageFilter.UnsharpMask(1.2, 40, 2))


# ---------------------------------------------------------------- sound: narration + effects, unlistened
def audio(path):
    with wave.open(f'{ZW}/vo2/vo.wav') as w:
        sr = w.getframerate()
        vo = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768
        if w.getnchannels() == 2:
            vo = vo.reshape(-1, 2).mean(1)
    n = int(edl.DURATION * sr) + sr
    mix = np.zeros(n, np.float32)
    mix[:len(vo)] += vo
    fx = np.zeros(n, np.float32)
    rnd = np.random.default_rng(22)

    def add(t, sig, g):
        i = int(t * sr)
        if i >= n:
            return
        sig = sig[:n - i]
        fx[i:i + len(sig)] += sig * g

    def tt(d):
        return np.arange(int(d * sr)) / sr

    def lowpass(x, k):
        return np.convolve(x, np.ones(k) / k, 'same')

    def ft(sid, frames=0):
        return SHOT[sid]['t0'] + frames / FPS

    def boom(dur=0.9, f0=80, f1=34):
        t = tt(dur)
        fr = f1 + (f0 - f1) * np.exp(-t * 6)
        ph = 2 * np.pi * np.cumsum(fr) / sr
        return (np.sin(ph) + lowpass(rnd.normal(0, 0.6, len(t)), 30)) * np.exp(-t * 4.5) * np.minimum(1, t / 0.004)

    def thunder(dur=2.2):
        t = tt(dur)
        x = lowpass(rnd.normal(0, 1, len(t)), 60) * 3
        crack = rnd.normal(0, 1, len(t)) * np.exp(-t * 18) * 0.6
        env = np.exp(-t * 1.6) * (1 + 0.5 * np.sin(t * 9) ** 2)
        return (x + crack) * env

    def braam(dur=2.6):
        t = tt(dur)
        s = sum(((2 * ((f * t) % 1) - 1) for f in (55.0, 82.4, 110.3)))
        s = lowpass(s, 40)
        return s * np.minimum(1, t / 0.08) * np.exp(-t * 1.1)

    def whoosh(dur=1.0):
        t = tt(dur)
        return lowpass(rnd.normal(0, 1, len(t)), 40) * np.sin(np.pi * t / dur) ** 2 * 2.5

    def crackle(dur, k=140):
        c = np.zeros(int(dur * sr), np.float32)
        for _ in range(k):
            i = rnd.integers(0, max(1, len(c) - 400))
            c[i:i + 300] += rnd.normal(0, 1, 300) * np.exp(-np.arange(300) / 60)
        return c

    def chime():
        t = tt(0.7)
        return (np.sin(2 * np.pi * 1318 * t) + np.sin(2 * np.pi * 1760 * t) * (t > 0.12)) * np.exp(-t * 6)

    def thud():
        t = tt(0.3)
        return (np.sin(2 * np.pi * 90 * t) * 0.8 + rnd.normal(0, 0.4, len(t))) * np.exp(-t * 28)

    def cheer(dur):
        t = tt(dur)
        x = lowpass(rnd.normal(0, 1, len(t)), 8) - lowpass(rnd.normal(0, 1, len(t)), 40)
        am = 0.7 + 0.3 * np.sin(2 * np.pi * 3.1 * t) * np.sin(2 * np.pi * 0.7 * t)
        return x * am * np.minimum(1, t / 0.25) * np.minimum(1, (dur - t) / 0.4) * 2.5

    def choir(dur):
        t = tt(dur)
        v = 1 + 0.004 * np.sin(2 * np.pi * 5.2 * t)
        x = sum(np.sin(2 * np.pi * f * v * t) * g for f, g in ((220, 1), (277.2, 0.8), (329.6, 0.8), (440, 0.5), (554.4, 0.3)))
        return x * np.minimum(1, t / 0.5) * np.minimum(1, (dur - t) / 0.6) * 0.35

    # title braams and chapter booms
    for sid in ('t1', 't2'):
        add(ft(sid), braam(), 0.22)
    for t0, _, _ in CARDS:
        add(t0, boom(), 0.32)
    # storm: thunder on the lightning keys (c1 +20, c3, c4, c5)
    add(ft('c1', 20), thunder(2.6), 0.20)
    for sid in ('c3', 'c4', 'c5'):
        add(ft(sid), boom(0.5, 120, 40), 0.30)
    add(ft('c6', 3), thunder(1.8), 0.16)
    # race: crowd at the start and the finish, a starting horn
    add(ft('r1'), cheer(SHOT['r2']['t1'] - SHOT['r1']['t0']), 0.05)
    t = tt(0.7)
    add(ft('r3'), np.sign(np.sin(2 * np.pi * 330 * t)) * np.minimum(1, (0.7 - t) / 0.1), 0.06)
    add(ft('r6'), cheer(SHOT['r6']['t1'] - SHOT['r6']['t0']), 0.07)
    # drill whine o2..o4, sparks o4, Bluetooth chimes (o9 +8, x8 +12)
    d0, d1 = SHOT['o2']['t0'], SHOT['o4']['t1']
    t = tt(d1 - d0)
    whine = np.sin(2 * np.pi * (900 + 60 * np.sin(t * 7)) * t) * 0.5 + np.sin(2 * np.pi * 1800 * t) * 0.2
    add(d0, whine * np.minimum(1, t / 0.3) * np.minimum(1, (t[-1] - t) / 0.2), 0.05)
    add(ft('o4'), crackle(SHOT['o4']['t1'] - SHOT['o4']['t0']), 0.08)
    add(ft('o9', 8), chime(), 0.12)
    add(ft('x8', 12), chime(), 0.12)
    # the laugh shakes the room (h4): a low rumble
    add(ft('h4'), lowpass(rnd.normal(0, 1, int((SHOT['h4']['t1'] - SHOT['h4']['t0']) * sr)), 120) * 4, 0.10)
    # devices: a click on each (d1..d4), a victory sting on the TV (d6 +14)
    for sid in ('d1', 'd2', 'd3', 'd4'):
        t = tt(0.06)
        add(ft(sid), rnd.normal(0, 1, len(t)) * np.exp(-t * 90), 0.10)
    t = tt(0.9)
    add(ft('d6', 14), sum(np.sin(2 * np.pi * f * t) * (t > k * 0.12) for k, f in enumerate((523, 659, 784, 1046))) *
        np.exp(-t * 2.5), 0.06)
    # history: fire crackle (y2), a stone rumble (y3), a radio beep (y4)
    add(ft('y2'), crackle(SHOT['y2']['t1'] - SHOT['y2']['t0'], 60), 0.07)
    add(ft('y3'), lowpass(rnd.normal(0, 1, int((SHOT['y3']['t1'] - SHOT['y3']['t0']) * sr)), 200) * 5, 0.08)
    t = tt(0.25)
    add(ft('y4', 4), np.sin(2 * np.pi * 2500 * t) * (t < 0.2), 0.05)
    # the economists hit the floor (a2): three thuds
    for i in range(3):
        add(ft('a2', 6 + i * 7 + 12), thud(), 0.22)
    # coin: whoosh as it rises (k2, k8), the moon impact (k5 +26), the cheer (k6)
    add(ft('k2'), whoosh(1.2), 0.25)
    add(ft('k8', 4), whoosh(1.0), 0.2)
    add(ft('k5', 26), boom(1.2, 100, 30), 0.4)
    add(ft('k6'), cheer(SHOT['k6']['t1'] - SHOT['k6']['t0']), 0.08)
    # PAID stamps (m2 +3, every 5 frames)
    for i in range(4):
        add(ft('m2', 3 + i * 5), thud(), 0.25)
    # the bathroom: a choir "aah" (w1), a sparkle (w2)
    add(ft('w1'), choir(SHOT['w1']['t1'] - SHOT['w1']['t0'] + 0.4), 0.10)
    t = tt(0.5)
    add(ft('w2', 8), np.sin(2 * np.pi * (2600 + 1400 * t) * t) * np.exp(-t * 7), 0.05)
    # America: fireworks (n7)
    s7 = SHOT['n7']
    for k in range(9):
        at = s7['f0'] - 6 + int(k * (s7['f1'] - s7['f0'] + 6) / 9)
        add(at / FPS, boom(0.6, 140, 50), 0.16)
        add(at / FPS + 0.08, crackle(0.6, 40), 0.05)
    # duck the effects under the narration (6 dB while speaking, 3 dB trim overall) so the voice sits ~6 dB above them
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
    print(f'levels: narration {db(vfull[va]) if np.any(va) else -99:.1f} dBFS rms (while speaking), effects {db(fx[act]) if np.any(act) else -99:.1f} dBFS rms '
          f'(where present), {db(fx[act & va]) if np.any(act & va) else -99:.1f} under speech, peak {20 * np.log10(np.abs(mix).max()):.1f} dBFS  (unlistened)')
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
        overlays(im, f)
        t = (f - 1) / FPS
        chapter_card(im, t)
        txt, age = caption_at(t)
        if txt:
            draw_caption(im, txt, age)
        p.stdin.write(im.tobytes())
    p.stdin.close()
    p.wait()
    os.remove(wav)
    print('wrote', out)
