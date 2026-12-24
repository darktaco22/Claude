"""python3 finish.py FRAMES_DIR AUDIO OUT.mp4 [A-B] : grade the packed frames, add grain, encode with the song, and check.
Checks: every frame present; white never over the house limit before the god candle; luminance flashes per second."""
import json, math, os, subprocess, sys
from multiprocessing import Pool
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import grade as G
from reg import BAR, FPS, N_FRAMES, T0
src, audio, out = sys.argv[1:4]
A, B = map(int, sys.argv[4].split('-')) if len(sys.argv) > 4 else (1, N_FRAMES)
E = json.load(open(HERE + '/edl.json'))
# exposure trims chosen from rendered frames (stops, added to the shot's ev); here so the render version stays the same
TRIM = dict(v11=0.5, w6=0.5, w13=0.4, y1=0.4, z1=0.6, z2=0.5, z3=0.3, z4=0.4, o1=0.6, o3=1.2)
for _s in E:
    _s['grade']['ev'] = _s['grade'].get('ev', 0) + TRIM.get(_s['id'], 0)
PUNCH = {'d2', 'h2', 'h6', 'x6', 'z5', 'r1', 'r2', 'r3', 'r4', 'r5', 'r6'}
W, H = 1920, 1080


def deflicker(ids=('i2',), keep=0.2):
    """Per-frame exposure (stops) that evens out a stepping TV light: the slow change stays, `keep` of the flicker stays."""
    ev = {}
    for m in E:
        if m['id'] not in ids or m['f1'] < A or m['f0'] > B:
            continue
        fs = [f for f in range(m['f0'], m['f1'] + 1) if os.path.exists(f'{src}/f_{f:04d}.jpg')]
        v = np.array([math.log2(max(1e-6, float(G.unpack(np.asarray(Image.open(f'{src}/f_{f:04d}.jpg').convert('L').resize((400, 225)))).mean()))) for f in fs])
        k = np.hanning(27)[1:-1]
        sm = np.convolve(np.pad(v, 12, mode='edge'), k / k.sum(), 'valid')
        ev.update({f: float(d) for f, d in zip(fs, (sm - v) * (1 - keep))})
    return ev


DEFLICKER = deflicker()


def one(f):
    m = next(s for s in E if s['f0'] <= f <= s['f1'])
    L = G.unpack(np.asarray(Image.open(f'{src}/f_{f:04d}.jpg').convert('L')))
    idx = np.asarray(Image.open(f'{src}/m_{f:04d}.png').convert('L').resize((L.shape[1], L.shape[0]), Image.BILINEAR), np.float32) / 255
    g = dict(m['grade'])
    g['ev'] = g.get('ev', 0) + DEFLICKER.get(f, 0)
    fade, amt = g.pop('fade', 0), g.pop('grain', 0.026)
    y = G.finish(L, idx, f, size=(W, H), **g)
    if m['id'] in PUNCH:                              # a small push on every kick and clap, gone in a tenth of a second
        beat = ((f - 1) / FPS - T0) / (BAR / 2)
        dt = (beat - math.floor(beat + 0.02)) * BAR / 2
        z = 1 + 0.028 * math.exp(-max(dt, 0) / 0.09)
        if z > 1.001:
            w, h = W / z, H / z
            y = np.asarray(Image.fromarray(y).transform((W, H), Image.EXTENT, ((W - w) / 2, (H - h) / 2, (W + w) / 2, (H + h) / 2), Image.BICUBIC))
    if fade:
        y = y * min(1, max(0, (m['f1'] - f) / (fade * FPS)))
    o = (G.add_grain(np.clip(y, 0, 1), f, amt) * 255 + np.random.default_rng(f + 7).random((H, W))).clip(0, 255).astype(np.uint8)
    return f, o.tobytes(), float(y.mean()), float(np.percentile(y, 99.9)), float((y < 0.02).mean())


if __name__ == '__main__':
    miss = [f for f in range(A, B + 1) if not os.path.exists(f'{src}/f_{f:04d}.jpg') or not os.path.exists(f'{src}/m_{f:04d}.png')]
    if miss:
        sys.exit(f'MISSING {len(miss)} frames, e.g. {miss[:12]}')
    p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'gray', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-ss', f'{(A - 1) / FPS:.4f}', '-i', audio,
                          '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-maxrate', '30M', '-bufsize', '60M', '-pix_fmt', 'yuv420p',
                          '-color_range', 'tv', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-vf', 'scale=out_range=tv',
                          '-c:a', 'aac', '-b:a', '320k', '-af', 'apad', '-shortest', '-movflags', '+faststart', out], stdin=subprocess.PIPE)
    st = []
    with Pool(4) as pool:
        for f, b, mean, hi, blk in pool.imap(one, range(A, B + 1), chunksize=4):
            p.stdin.write(b)
            st.append((f, mean, hi, blk))
    p.stdin.close()
    assert p.wait() == 0
    st = np.array(st)
    god = next(s for s in E if s['id'] == 'b2')['f0']
    early = st[st[:, 0] < god]
    if len(early):
        print('max 99.9 %% white before the candle: %.3f (limit 0.93) at frame %d' % (early[:, 2].max(), early[early[:, 2].argmax(), 0]))
    # flashes as in WCAG 2.3.1: opposing changes of 10 % relative luminance, pairs per second
    lum = st[:, 1] ** 2.2
    ext, last, d = [], lum[0], 0
    for i, v in enumerate(lum):
        if d >= 0 and v < last - 0.10:
            ext.append(i); d, last = -1, v
        elif d <= 0 and v > last + 0.10:
            ext.append(i); d, last = 1, v
        elif (d > 0 and v > last) or (d < 0 and v < last):
            last = v
    ext = np.array(ext)
    worst = max([((ext >= i) & (ext < i + FPS)).sum() / 2 for i in ext], default=0)
    print('flashes per second, worst: %.1f (limit 3)' % worst)
    print('mean black area %.0f %%' % (st[:, 3].mean() * 100))
    print('FINISH-OK', out)
