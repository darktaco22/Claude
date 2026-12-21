"""Post for Dead Man Rollin': grade every rendered frame with the 2005 'hype' filter (glints from the jewelry masks),
cut joins (flash, whip, TV static that clears), ghost trails on the slowed outro, fade out, then mux the song.

    python3 post_rv.py FRAMES_DIR OUT.mp4 [--audio song_cut.wav] [--jobs 4] [--from F --to F]

FRAMES_DIR holds f_####.jpg|png beauty frames and m_####.png jewelry masks (render_frames.py / collect.sh)."""
import argparse
import importlib.util
import os
import subprocess
import sys
from multiprocessing import Pool

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import grade  # noqa: E402

spec = importlib.util.spec_from_file_location('edl', os.path.join(HERE, 'edl.py'))
edl = importlib.util.module_from_spec(spec)
spec.loader.exec_module(edl)
W, H, FPS = 720, 1280, edl.FPS
SHOT_AT = {}
for s in edl.SHOTS:
    for f in range(s['f0'], s['f1'] + 1):
        SHOT_AT[f] = s
OUTRO_F0 = edl.shot('o1')['f0']


def load(src, f):
    for ext in ('jpg', 'png'):
        p = os.path.join(src, f'f_{f:04d}.{ext}')
        if os.path.exists(p):
            im = Image.open(p).convert('RGB')
            if im.size != (W, H):
                im = im.resize((W, H), Image.LANCZOS)
            m = os.path.join(src, f'm_{f:04d}.png')
            mk = np.asarray(Image.open(m).convert('L').resize((W, H))) / 255.0 if os.path.exists(m) else None
            return np.asarray(im), mk
    return None, None


def graded(args):
    src, f = args
    img, mk = load(src, f)
    if img is None:
        return f, None
    return f, grade.apply(img, 'hype', f, mk)


# ---------------------------------------------------------------- joins
def _shift(a, dx):
    r = np.roll(a, dx, axis=1)
    if dx > 0:
        r[:, :dx] = a[:, :1]
    elif dx < 0:
        r[:, dx:] = a[:, -1:]
    return r


def whip(a, w, direction):
    a = a.astype(np.float32)
    L, taps = int(320 * w), 10
    acc = np.zeros_like(a)
    base = int(direction * 260 * w)
    for k in range(taps):
        acc += _shift(a, base + int(direction * L * k / (taps - 1)))
    return acc / taps


def static(a, amount, f):
    """Analog TV static: grey snow, rolling bars and line jitter, mixed in by `amount`."""
    rng = np.random.default_rng(1000 + f)
    snow = rng.random((H // 2, W // 2)).astype(np.float32)
    snow = np.asarray(Image.fromarray((snow * 255).astype(np.uint8)).resize((W, H), Image.NEAREST), np.float32)
    bars = 0.85 + 0.15 * np.sin((np.arange(H) / H * 6 + f * 0.37) * 2 * np.pi)[:, None]
    snow = (snow * bars)[..., None].repeat(3, axis=2)
    out = a.astype(np.float32)
    jit = rng.integers(-int(30 * amount) - 1, int(30 * amount) + 1, H)
    for y in range(0, H, 4):
        out[y:y + 4] = np.roll(out[y:y + 4], int(jit[y]), axis=1)
    return out * (1 - amount) + snow * amount


def join(a, f):
    for sid, kind in edl.TRANSITIONS.items():
        s = edl.shot(sid)
        d = f - s['f0']
        if not -6 <= d <= 14:
            continue
        a = a.astype(np.float32)
        if kind == 'whip' and -3 <= d <= 3:
            w = 1 - (abs(d + 0.5) - 0.5) / 3.5
            a = whip(a, max(0.0, w), -1 if d < 0 else 1)
        elif kind == 'flash':
            amt = (d + 4) / 4 if -3 <= d < 0 else (1 - d / 7 if 0 <= d <= 6 else 0.0)
            a = a * (1 - amt) + 255 * amt
        elif kind == 'static':
            amt = (d + 4) / 4 * 0.8 if -3 <= d < 0 else (max(0.0, 1 - d / 14) if d >= 0 else 0.0)
            if amt > 0:
                a = static(a, amt, f)
    return a


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('src')
    ap.add_argument('out')
    ap.add_argument('--audio', default='/root/zach_work/rv/song_cut.wav')
    ap.add_argument('--jobs', type=int, default=os.cpu_count())
    ap.add_argument('--from', dest='f0', type=int, default=1)
    ap.add_argument('--to', dest='f1', type=int, default=edl.N_FRAMES)
    a = ap.parse_args()
    cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS),
           '-i', '-']
    if a.audio and os.path.exists(a.audio):
        cmd += ['-ss', f'{(a.f0 - 1) / FPS:.4f}', '-i', a.audio, '-c:a', 'aac', '-b:a', '256k', '-shortest']
    cmd += ['-c:v', 'libx264', '-crf', '17', '-preset', 'slow', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', a.out]
    ff = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    missing, ghost = [], None
    end_f = edl.N_FRAMES
    with Pool(a.jobs) as pool:
        for f, g in pool.imap(graded, [(a.src, f) for f in range(a.f0, a.f1 + 1)], chunksize=4):
            if g is None:
                missing.append(f)
                g = np.zeros((H, W, 3), np.uint8)
            x = join(g, f).astype(np.float32)
            if f >= OUTRO_F0:                         # slowed outro: ghost trails (the screwed-video echo)
                k = min(1.0, (f - OUTRO_F0) / 24) * 0.55
                ghost = x if ghost is None else x * (1 - k) + ghost * k
                x = ghost
            fade = min(1.0, (end_f - f) / (1.6 * FPS))  # fade to black over the last 1.6 s
            x = x * max(0.0, fade)
            ff.stdin.write(np.clip(x, 0, 255).astype(np.uint8).tobytes())
            if f % 240 == 0:
                print('post', f, flush=True)
    ff.stdin.close()
    ff.wait()
    print(f'POST-DONE {a.out}: frames {a.f0}-{a.f1}, missing {len(missing)}'
          + (f' (first {missing[:10]})' if missing else ''))


if __name__ == '__main__':
    main()
