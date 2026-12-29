"""The game is always the real one (the user's rule): *.mp4 entries of a frame are footage from GAME laid into a paper screen; the film opens on COLD, full picture.
python3 comp.py LAYERDIR OUT.mp4 WAV   |   comp.py LAYERDIR stills OUTDIR : lays the cut-outs on the rooms (in linear light, as Blender would)."""
import json
import subprocess
import sys
import numpy as np
from PIL import Image
D, OUT, ARG = sys.argv[1:4]
v = np.arange(256) / 255
TO = np.where(v <= .04045, v / 12.92, ((v + .055) / 1.055) ** 2.4).astype(np.float32)
u = np.arange(4096) / 4095
BACK = np.round(255 * np.where(u <= .0031308, u * 12.92, 1.055 * np.maximum(u, 1e-9) ** (1 / 2.4) - .055)).astype(np.uint8)
C, VID = {}, {}
GAME = '/root/bray/game'
COLD = ('o1.mov', 'o2.mov')


def footage(f, W, H):
    if (f, W, H) not in VID:
        b = subprocess.run(['ffmpeg', '-v', 'error', '-i', f'{GAME}/{f}', '-vf', f'scale={W}:{H}:flags=area', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True, check=True).stdout
        VID[f, W, H] = np.frombuffer(b, np.uint8).reshape(-1, H, W, 3)
    return VID[f, W, H]


def screen(o, f, x0, y1, x1, y0, n):
    """Footage in a rectangle that may hang out of the picture; the frame of the screen throws a small shadow on it."""
    H, W = o.shape[:2]
    v = footage(f, x1 - x0, y1 - y0)
    c = TO[v[n % len(v)]] * 1.15
    k = max(3, (x1 - x0) // 60)
    for i in range(k):
        q = .35 + .65 * i / k
        c[i] *= q
        c[:, i] *= q
    a, b, d, e = max(0, y0), min(H, y1), max(0, x0), min(W, x1)
    if b > a and e > d:
        o[a:b, d:e] = c[a - y0:b - y0, d - x0:e - x0]


def layer(n):
    if n not in C:
        a = np.asarray(Image.open(f'{D}/{n}.png').convert('RGBA'))
        al = a[..., 3]
        ys, xs = np.where(al.any(1))[0], np.where(al.any(0))[0]
        if not len(ys):
            C[n] = None
        else:
            b = (ys[0], ys[-1] + 1, xs[0], xs[-1] + 1)
            q = a[b[0]:b[1], b[2]:b[3]]
            m = q[..., 3:].astype(np.float32) / 255
            C[n] = b, TO[q[..., :3]] * m, 1 - m
        if len(C) > 260:
            C.pop(next(iter(C)))
    return C[n]


def frame(fr, shake, H, W):
    o = np.zeros((H, W, 3), np.float32)
    for n, dx, dy, *more in fr:
        if more:
            screen(o, n, dx, dy, *more)
            continue
        L = layer(n)
        if L is None:
            continue
        (y0, y1, x0, x1), c, k = L
        if abs(dy) > 1:                                          # coming in from above
            s = max(0, -(y0 + dy))
            y0, y1, c, k = y0 + dy + s, y1 + dy, c[s:], k[s:]
            if y1 <= y0:
                continue
        elif x0 > 0 and x1 < W and y0 > 0 and y1 < H:
            y0, y1, x0, x1 = y0 + dy, y1 + dy, x0 + dx, x1 + dx
        o[y0:y1, x0:x1] = o[y0:y1, x0:x1] * k + c
    o = BACK[(np.clip(o, 0, 1) * 4095 + .5).astype(np.int16)]
    if shake:
        o = np.pad(o, ((abs(shake),) * 2, (0, 0), (0, 0)), 'edge')[abs(shake) + shake:][:H]
    return o


F = json.load(open(f'{D}/{"stills" if OUT == "stills" else "frames"}.json'))
W, H = Image.open(f'{D}/{F[0][2][0][0]}.png').size
if OUT == 'stills':
    for t, s, fr in F:
        Image.fromarray(frame(fr, s, H, W)).save(f'{ARG}/c_{t:06.2f}.png')
    sys.exit()
p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '24', '-i', '-', '-i', ARG, '-map', '0:v', '-map', '1:a', '-vf', 'scale=out_color_matrix=bt709:out_range=tv', '-c:v', 'libx264', '-preset', 'medium', '-crf', '16', '-pix_fmt', 'yuv420p',
                      '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', '-shortest', OUT], stdin=subprocess.PIPE)
for f in COLD:
    p.stdin.write(footage(f, W, H).tobytes())
last = None
for t, s, fr in F:
    if last is None or last[0] != (s, fr):
        last = (s, fr), frame(fr, s, H, W).tobytes()
    p.stdin.write(last[1])
p.stdin.close()
print('EXIT', p.wait(), len(F), 'frames')
