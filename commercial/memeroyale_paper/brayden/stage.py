"""Lays the parts on the table, frame by frame. python3 stage.py LAYERDIR OUT.mp4 WAV  |  WAV '-' = no sound  |  stage.py LAYERDIR stills OUTDIR.   SC=scene.   RES=1920x1080, JOBS=4
Parts are kept in linear light with smaller copies (for wide shots) and moved with sub-pixel accuracy. The game on the screens is always the real one; the film opens on COLD."""
import json
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from functools import lru_cache
import cv2
import numpy as np
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
D, OUT, ARG = sys.argv[1:4]
W, H = map(int, os.environ.get('RES', '1920x1080').split('x'))
STILL = OUT == 'stills'
SC = os.environ.get('SC', '1')
F = json.load(open(f'{D}/{"stills" if STILL else "frames"}{SC}.json'))
INFO = {p['name']: p for p in json.load(open(f'{D}/{"stillparts" if STILL else "parts"}{SC}.json'))}
GAME, COLD = '/root/bray/game', ('o1.mov', 'o2.mov') if SC == '1' else ()
v = np.arange(256) / 255
TO = (np.where(v <= .04045, v / 12.92, ((v + .055) / 1.055) ** 2.4) * 65535 + .5).astype(np.uint16)
u = np.arange(65536) / 65535
BACK = np.round(255 * np.where(u <= .0031308, u * 12.92, 1.055 * np.maximum(u, 1e-9) ** (1 / 2.4) - .055)).astype(np.uint8)
cv2.setNumThreads(1)


@lru_cache(int(os.environ.get('CACHE', 170)))     # pictures kept in memory: 300 of them took 8 GB and got scene 5 killed
def pic(n):
    """[(premultiplied linear 16 bit BGRA or BGR, pixels per unit x, y, left, top)] full size, half, quarter ... ; empty borders cut off."""
    p = INFO[n]
    x0, y0, x1, y1 = p['win']
    a = np.asarray(Image.open(f'{D}/{n}.png'))
    a = np.concatenate([a, np.full((*a.shape[:2], 1), 255, np.uint8)], 2) if a.shape[2] == 3 else a
    a = a[..., [2, 1, 0, 3]] if a.shape[2] == 4 else a[..., ::-1]
    h, w = a.shape[:2]
    sx, sy = w / (x1 - x0), h / (y1 - y0)
    if a.shape[2] == 4 and a[..., 3].min() == 255:
        a = a[..., :3]
    ox = oy = 0
    if a.shape[2] == 4:
        al = a[..., 3]
        ys, xs = np.where(al.any(1))[0], np.where(al.any(0))[0]
        if not len(ys):
            return []
        oy, ox = max(0, ys[0] - 2), max(0, xs[0] - 2)
        a = a[oy:ys[-1] + 3, ox:xs[-1] + 3]
        m = a[..., 3:].astype(np.uint32) * 257
        q = np.concatenate([(TO[a[..., :3]].astype(np.uint32) * m // 65535).astype(np.uint16), m.astype(np.uint16)], 2)
    else:
        q = TO[a]
    o = []
    while True:
        o.append((q, sx, sy, x0 + ox / (w / (x1 - x0)), y1 - oy / (h / (y1 - y0))))
        if min(q.shape[:2]) < 24 or len(o) > 4:
            return o
        nh, nw = q.shape[0] // 2, q.shape[1] // 2
        sx, sy = sx * nw / q.shape[1], sy * nh / q.shape[0]
        q = cv2.resize(q, (nw, nh), interpolation=cv2.INTER_AREA)


def warp(o, n, M, cam):
    """Part n through matrix M (its own units -> world) into picture o seen by cam."""
    P = pic(n)
    if not P:
        return
    h, w = o.shape[:2]
    z = w / cam[2]
    s = np.hypot(M[0][0], M[1][0]) * z
    i = max(0, min(len(P) - 1, int(np.floor(np.log2(P[0][1] / s) + .35))))
    q, sx, sy, l, t = P[i]
    # pixel (px, py) of the part -> unit (l + px / sx, t - py / sy) -> world -> picture; pixel centres on both sides
    T = np.array([[1 / sx, 0, l + .5 / sx], [0, -1 / sy, t - .5 / sy], [0, 0, 1]])
    V = np.array([[z, 0, w / 2 - z * cam[0] - .5], [0, -z, h / 2 + z * cam[1] - .5], [0, 0, 1]])
    G = V @ np.vstack([np.array(M), [0, 0, 1]]) @ T
    c = G[:2] @ np.array([[0, q.shape[1], 0, q.shape[1]], [0, 0, q.shape[0], q.shape[0]], [1, 1, 1, 1]])
    x0, x1 = max(0, int(c[0].min()) - 2), min(w, int(c[0].max()) + 3)
    y0, y1 = max(0, int(c[1].min()) - 2), min(h, int(c[1].max()) + 3)
    if x1 <= x0 or y1 <= y0:
        return
    G = G[:2].copy()
    G[:, 2] -= (x0, y0)
    r = cv2.warpAffine(q, G, (x1 - x0, y1 - y0), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT if q.shape[2] == 4 else cv2.BORDER_REPLICATE).astype(np.float32)
    d = o[y0:y1, x0:x1]
    if q.shape[2] == 4:
        d *= 1 - r[..., 3:] / 65535
        d += r[..., :3]
    else:
        d[:] = r


@lru_cache(8)
def film(f):
    b = subprocess.run(['ffmpeg', '-v', 'error', '-i', f'{GAME}/{f}', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], capture_output=True, check=True).stdout
    w, h = map(int, subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v', '-show_entries', 'stream=width,height', '-of', 'csv=p=0', f'{GAME}/{f}'], capture_output=True, text=True).stdout.strip().strip(',').split(','))
    return np.frombuffer(b, np.uint8).reshape(-1, h, w, 3)


def glass(o, img, rect, cam, gain=1.0):
    """A picture (linear float) in a rectangle of the world; the frame of the screen throws a small shadow on it."""
    h, w = o.shape[:2]
    z = w / cam[2]
    x0, x1 = (round(w / 2 + (q - cam[0]) * z) for q in (rect[0], rect[2]))
    y0, y1 = (round(h / 2 - (q - cam[1]) * z) for q in (rect[3], rect[1]))
    a, b, c, d = max(0, y0), min(h, y1), max(0, x0), min(w, x1)
    if b <= a or d <= c:
        return
    q = cv2.resize(img, (x1 - x0, y1 - y0), interpolation=cv2.INTER_AREA if img.shape[1] > x1 - x0 else cv2.INTER_CUBIC).astype(np.float32) * gain
    k = max(2, (x1 - x0) // 60)
    r = .35 + .65 * np.arange(k) / k
    q[:k] *= r[:, None, None]
    q[:, :k] *= r[:, None]
    o[a:b, c:d] = q[a - y0:b - y0, c - x0:d - x0]


def draw(o, cam, items):
    h, w = o.shape[:2]
    ID = [[1, 0, 0], [0, 1, 0]]
    for q in items:
        if q[0] == 'plate':
            warp(o, q[1], ID, cam)
        elif q[0] == 'part':
            warp(o, q[1], q[3], cam)
        elif q[0] == 'fixed':
            warp(o, q[1], ID, (0, 0, q[2]))
        elif q[0] == 'film':
            f = film(q[1])
            glass(o, TO[f[q[3] % len(f)]].astype(np.float32), q[2], cam, 1.15)
        elif q[0] == 'tv':
            t = np.zeros((h, w, 3), np.float32)
            draw(t, q[2], q[3])
            z = w / cam[2]
            glass(o, t, q[1], cam, 1.05)
        elif q[0] == 'inside':
            z = w / cam[2]
            m = np.zeros((h, w), np.uint8)
            cv2.fillPoly(m, [np.round(np.array([((x - cam[0]) * z + w / 2, h / 2 - (y - cam[1]) * z) for x, y in q[1]]) * 16).astype(np.int32)], 255, cv2.LINE_AA, 4)
            t = o.copy()
            draw(t, cam, q[2])
            m = m[..., None].astype(np.float32) / 255
            o += (t - o) * m


_y, _x = np.mgrid[0:H, 0:W].astype(np.float32)
LIGHT = (1.03 - .20 * np.clip(np.hypot((_x / W - .5) * 1.7, (_y / H - .46) * 1.45) - .25, 0, 1) ** 1.5)[..., None]         # the lamp over the table: the corners a little darker


def frame(fr):
    t, cam, items = fr
    o = np.zeros((H, W, 3), np.float32)
    draw(o, cam, items)
    o *= LIGHT
    return BACK[np.clip(o + .5, 0, 65535).astype(np.uint16)]


if STILL:
    for fr in F:
        cv2.imwrite(f'{ARG}/s{SC}_{fr[0]:07.3f}.jpg', frame(fr))
    sys.exit()
p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', '24', '-i', '-', *(['-i', ARG, '-map', '1:a', '-c:a', 'aac', '-b:a', '256k', '-shortest'] if ARG != '-' else []), '-map', '0:v', '-vf', 'scale=out_color_matrix=bt709:out_range=tv', '-c:v', 'libx264', '-preset', 'medium', '-crf', '16', '-pix_fmt', 'yuv420p',
                      '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
for f in COLD:
    for q in film(f):
        p.stdin.write((q if q.shape[:2] == (H, W) else cv2.resize(q, (W, H), interpolation=cv2.INTER_AREA)).tobytes())
with ThreadPoolExecutor(int(os.environ.get('JOBS', 4))) as ex:
    for a in range(0, len(F), 48):
        for q in ex.map(frame, F[a:a + 48]):
            p.stdin.write(q.tobytes())
p.stdin.close()
print('EXIT', p.wait(), len(F), 'frames')
