"""Finish the Zach film: frames (720x1280) -> 1080x1920, word-synced captions (1-3 words, bold white, black outline),
a few graphic overlays, narration + light sound effects, H.264 mp4.
    python3 post.py [--from N --to M] OUT.mp4      (env ZW=/root/zach_work)
Missing frames are filled with the nearest rendered frame (for previews of a partial render)."""
import json
import math
import os
import random
import subprocess
import sys
import wave

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import edl  # noqa: E402

ZW = os.environ.get('ZW', '/root/zach_work')
FR = f'{ZW}/film/frames'
W, H = 1080, 1920
args = sys.argv[1:]
out = args[-1]
f_from = int(args[args.index('--from') + 1]) if '--from' in args else 1
f_to = int(args[args.index('--to') + 1]) if '--to' in args else edl.N_FRAMES
VO = json.load(open(f'{ZW}/vo/vo.json'))


def font(size, weight='Black'):
    f = ImageFont.truetype(f'{ZW}/fonts/Montserrat[wght].ttf', size)
    f.set_variation_by_name(weight)
    return f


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
            if len(cur) == 3 or w['w'][-1] in ',.?!-':
                out.append(cur)
                cur = []
        if cur:
            out.append(cur)
    res = []
    for i, c in enumerate(out):
        s = c[0]['s']
        e = c[-1]['e'] + 0.18
        if i + 1 < len(out):
            e = min(e + 0.25, out[i + 1][0]['s']) if out[i + 1][0]['s'] - c[-1]['e'] < 0.5 else e
        text = ' '.join(x['w'] for x in c).rstrip(',.')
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
    words = txt
    bbox = d.textbbox((0, 0), words, font=f, stroke_width=8)
    tw = bbox[2] - bbox[0]
    if tw > W - 80:                                     # too wide: shrink
        f = font(int(92 * (W - 80) / tw))
    d.text((W / 2, H * 0.64), words, font=f, fill=(255, 255, 255), anchor='mm', stroke_width=8, stroke_fill=(0, 0, 0))


# ---------------------------------------------------------------- overlays
SHOT = {s['id']: s for s in edl.SHOTS}
CHAT = [('dmr_holder', 'GM ZACH'), ('wifiwilly', 'how is he typing??'), ('cryptomom', 'love this guy'),
        ('neuro_nerd', 'the cursor is SO smooth'), ('rollin4life', 'DMR to the moon'), ('jt_22', 'commute = 0 ft lol'),
        ('kat', 'sending love to the fam'), ('bagholder99', 'every holder up??'), ('dan', 'legend')]


def stream_ui(im, f, s):
    d = ImageDraw.Draw(im, 'RGBA')
    d.rounded_rectangle((40, 90, 170, 146), 10, fill=(235, 30, 60, 255))
    d.text((105, 118), 'LIVE', font=SMALL, fill=(255, 255, 255), anchor='mm')
    d.rounded_rectangle((185, 90, 370, 146), 10, fill=(0, 0, 0, 140))
    d.text((277, 118), f'\u25cf {1180 + (f - s["f0"]) * 3:,}', font=TINY, fill=(255, 255, 255), anchor='mm')
    n = min(len(CHAT), 3 + (f - s['f0']) // 10)
    y = H * 0.80
    for user, msg in CHAT[max(0, n - 4):n]:
        d.rounded_rectangle((40, y - 34, 40 + 30 + 18 * len(user + msg) * 0.95, y + 30), 16, fill=(0, 0, 0, 120))
        d.text((60, y), user, font=TINY, fill=(140, 220, 255), anchor='lm')
        d.text((60 + 20 * len(user) * 0.95, y), msg, font=TINY, fill=(255, 255, 255), anchor='lm')
        y += 74


def label(im, text, col=(255, 255, 255), bg=(0, 0, 0, 170), y=170, size=58):
    d = ImageDraw.Draw(im, 'RGBA')
    f = font(size)
    b = d.textbbox((0, 0), text, font=f)
    w = b[2] - b[0]
    d.rounded_rectangle((W / 2 - w / 2 - 28, y - 46, W / 2 + w / 2 + 28, y + 46), 18, fill=bg)
    d.text((W / 2, y), text, font=f, fill=col, anchor='mm')


_EDIT = None


def phone_insert(im, f, s):
    """Her first edit: the phone screen, full frame, over the blurred room (a 2D insert, as in the reels)."""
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
    # a thumb tapping EXPORT near the end
    if f > s['f1'] - 9:
        cx, cy = x0 + int(pw * 0.82), y0 + int(ph * 0.09)
        d.ellipse((cx - 34, cy - 34, cx + 34, cy + 34), outline=(255, 255, 255), width=6)


def overlays(im, f):
    s = next(x for x in edl.SHOTS if x['f0'] <= f <= x['f1'])
    sid = s['id']
    if sid == 'l5':
        phone_insert(im, f, s)
    if sid == 'r1':
        stream_ui(im, f, s)
    if sid in ('r2', 'r3') and f >= SHOT['r2']['f0'] + 10:
        label(im, 'COMMUTE: 0 FT', y=200)
    if sid == 'h1' and f < s['f0'] + 30:
        label(im, '28 HOURS LATER', y=200)
    if sid == 'n3':
        k = min(400, int(400 * min(1.0, (f - s['f0']) / 30)))
        label(im, f'{k} HOLDERS', col=(120, 255, 170), y=200)
    if sid == 'n4':
        k = min(1.0, (f - s['f0']) / 34)
        label(im, f'+{int(100 * k)}%', col=(120, 255, 170), y=200, size=72)


# ---------------------------------------------------------------- frames
_HAVE = None


def frame_image(f):
    """Frame f from FR: local renders are PNG, worker frames are JPG (frames_jpg/<version>/ copied in). A missing frame
    falls back to the nearest one rendered (reported by check_frames)."""
    global _HAVE
    if _HAVE is None:
        _HAVE = {}
        for x in os.listdir(FR):
            if x.startswith('f_') and x[-4:] in ('.png', '.jpg'):
                n = int(x[2:6])
                if n not in _HAVE or x.endswith('.png'):
                    _HAVE[n] = f'{FR}/{x}'
    if not _HAVE:
        return Image.new('RGB', (W, H))
    p = _HAVE.get(f) or _HAVE[min(_HAVE, key=lambda g: abs(g - f))]
    return Image.open(p).convert('RGB').resize((W, H), Image.LANCZOS).filter(ImageFilter.UnsharpMask(1.2, 40, 2))


# ---------------------------------------------------------------- sound: narration + a few effects, unlistened
def audio(path):
    with wave.open(f'{ZW}/vo/vo.wav') as w:
        sr = w.getframerate()
        vo = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768
        if w.getnchannels() == 2:
            vo = vo.reshape(-1, 2).mean(1)
    n = int(edl.DURATION * sr) + sr
    mix = np.zeros(n, np.float32)
    mix[:len(vo)] += vo
    fx = np.zeros(n, np.float32)
    rnd = np.random.default_rng(22)
    def at(t):
        return int(t * sr)
    def add(t, sig, g):
        i = at(t)
        sig = sig[:n - i]
        fx[i:i + len(sig)] += sig * g
    tt = lambda d: np.arange(int(d * sr)) / sr
    # drill whine o2..o4
    d0, d1 = SHOT['o2']['t0'], SHOT['o4']['t1']
    t = tt(d1 - d0)
    whine = np.sin(2 * np.pi * (900 + 60 * np.sin(t * 7)) * t) * 0.5 + np.sin(2 * np.pi * 1800 * t) * 0.2
    env = np.minimum(1, t / 0.3) * np.minimum(1, (t[-1] - t) / 0.2)
    add(d0, whine * env, 0.05)
    # spark crackle in o4
    c = np.zeros(int((SHOT['o4']['t1'] - SHOT['o4']['t0']) * sr), np.float32)
    for _ in range(140):
        i = rnd.integers(0, len(c) - 400)
        c[i:i + 300] += rnd.normal(0, 1, 300) * np.exp(-np.arange(300) / 60)
    add(SHOT['o4']['t0'], c, 0.08)
    # Bluetooth chime
    b0 = SHOT['x5']['t0'] + 14 / 24
    t = tt(0.6)
    chime = (np.sin(2 * np.pi * 1318 * t) + np.sin(2 * np.pi * 1760 * t) * (t > 0.12)) * np.exp(-t * 6)
    add(b0, chime, 0.12)
    # PAID stamp thuds
    for i in range(4):
        ts = SHOT['k1']['t0'] + (8 + i * 11) / 24
        t = tt(0.25)
        thud = (np.sin(2 * np.pi * 90 * t) * 0.8 + rnd.normal(0, 0.4, len(t))) * np.exp(-t * 30)
        add(ts, thud, 0.25)
    # coin whoosh
    t = tt(1.2)
    wh = rnd.normal(0, 1, len(t))
    wh = np.convolve(wh, np.ones(40) / 40, 'same') * np.sin(np.pi * t / 1.2) ** 2
    add(SHOT['n2']['t0'], wh, 0.25)
    mix += fx
    peak = np.abs(mix).max()
    mix = mix / max(1.0, peak / 0.89)
    def db(x):
        return 20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-9)
    print(f'levels: narration {db(vo):.1f} dBFS rms, effects {db(fx[np.abs(fx) > 1e-4]) if np.any(np.abs(fx) > 1e-4) else -99:.1f} dBFS rms (where present), peak {20 * np.log10(np.abs(mix).max()):.1f} dBFS')
    with wave.open(path, 'w') as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes((mix[:int(edl.DURATION * sr)] * 32767).astype(np.int16).tobytes())


if __name__ == '__main__':
    wav = out + '.wav'
    audio(wav)
    t0 = (f_from - 1) / edl.FPS
    cmd = ['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(edl.FPS), '-i', '-',
           '-ss', f'{t0:.3f}', '-i', wav, '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'slow', '-crf', '16',
           '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', out]
    frame_image(f_from)
    miss = [f for f in range(f_from, f_to + 1) if f not in _HAVE]
    print('MISSING frames:', len(miss), miss[:20], flush=True)
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for f in range(f_from, f_to + 1):
        im = frame_image(f)
        overlays(im, f)
        txt, age = caption_at((f - 1) / edl.FPS)
        if txt:
            draw_caption(im, txt, age)
        p.stdin.write(im.tobytes())
    p.stdin.close()
    p.wait()
    os.remove(wav)
    print('wrote', out)
