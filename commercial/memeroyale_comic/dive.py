"""Into the glass: the screen picture grows until it is pixels, the pixels until they are red, green and blue lamps, the lamps until we slip between them into the pipe.
dive.py OUT RIDEDIR [frames]   starts where the room push ends (camera .30 m from the glass, 35 mm) and lands in the first frames of the ride."""
import math
import os
import sys

import cv2
import numpy as np
import roomfx
W, H, N = 1920, 804, 84
SW, PX = .62, .62 / 2560                                            # screen width, one pixel (m)
IMG = cv2.imread(os.environ.get('SCREEN', '/dev/shm/img/mr0.png'), cv2.IMREAD_COLOR)[:, :, ::-1].astype(np.float32) / 255
LIN = IMG ** 2.2
Y, X = np.mgrid[0:H, 0:W].astype(np.float32)
T = (1232.667, 668.5)                                               # the pixel we fall into: the dark door at the end of the arena
CRAMP = .92


def ss(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def view(f):
    """Width of the picture in screen pixels."""
    w0 = .30 * 36 / 35 / PX
    u = f / (N - 1)
    return w0 * (1.15 / w0) ** (u * u * (1.9 - .9 * u) * 1.0)


def sample(x, y, w):
    """The picture at screen pixels (x, y): smooth from far, hard squares from near."""
    lv = w / W
    im = LIN
    if lv > 1.2:
        im = cv2.GaussianBlur(LIN, (0, 0), lv * .45)
    a = cv2.remap(im, x - .5, y - .5, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    b = LIN[np.clip(np.floor(y), 0, 1439).astype(int), np.clip(np.floor(x), 0, 2559).astype(int)]
    k = float(ss(260, 110, w))
    return np.clip(a * (1 - k) + b * k, 0, None)


def lamps(x, y, w, grow=1.0, soft=None):
    """Coverage of the red, green and blue lamp of each pixel, analytic soft edge."""
    fx, fy = x - np.floor(x), y - np.floor(y)
    e = max(1.1 * w / W, .004) if soft is None else soft
    vy = np.clip((.43 * grow - np.abs(fy - .5)) / e + .5, 0, 1)
    o = []
    for i in range(3):
        d = np.abs(fx - (i + .5) / 3)
        cor = np.clip((np.hypot(np.maximum(d - .07, 0), np.maximum(np.abs(fy - .5) - .36, 0)) - .055 * grow) / e, -.5, .5)
        o.append(np.clip((.125 * grow - d) / e + .5, 0, 1) * vy * (.5 - cor))
    return np.stack(o, -1)


def frame(f, ride):
    u = f / (N - 1)
    w = view(f)
    k = smoothshift(f)
    cx, cy = 1280 + (T[0] - 1280) * k, 720 + (T[1] - 720) * k
    rl = math.radians(-22 * u ** 2.5)
    dx, dy = (X - W / 2) / W * w, (Y - H / 2) / W * w
    x, y = cx + dx * math.cos(rl) - dy * math.sin(rl), cy + dx * math.sin(rl) + dy * math.cos(rl)
    im = sample(x, y, w)
    g = float(ss(900, 420, w))                                     # the lamps show themselves
    if g > 0:
        m = lamps(x, y, w)
        one = im * m * 4.2
        im = im * (1 - g) + one * g
        im = im * (1 + g * .6)
    near = float(ss(16, 2.2, w))
    if near > 0:                                                    # close up they are glass: a bright heart, a rim, light on the black between them
        fx, fy = x - np.floor(x), y - np.floor(y)
        h = np.stack([np.exp(-((fx - (i + .5) / 3) / .055) ** 2 - ((fy - .5) / .30) ** 2) for i in range(3)], -1)
        im = im * (1 - .35 * near) + sample(x, y, w) * h * 5 * near + near * np.array((.004, .006, .016))
    out = im
    b = cv2.resize(np.clip(im, 0, 4).astype(np.float32), (W // 4, H // 4), interpolation=cv2.INTER_AREA)
    gl = sum(cv2.GaussianBlur(b, (0, 0), s) * a for s, a in ((4, .18), (14, .16), (40, .14)))
    out = out + cv2.resize(gl, (W, H)) * (.35 + .25 * g)
    out = np.clip(out * .92, 0, None)
    out = (out / (1 + .16 * out * g)) ** (1 / 2.2)
    o = (np.clip(out, 0, 1) * 255).astype(np.uint8)[:, :, ::-1]
    o = roomfx.finish(o, 300 + f, haze=(1 - g) * (1 - u) ** 2)
    # the last black gap between two lamps opens: the pipe is behind it
    t = ss(N - 24, N - 3, f)
    if t > 0 and ride:
        r = cv2.imread(f'{ride}/{max(0, f - (N - 24)):04d}.jpg')
        if r is not None:
            r = r[:, :, ::-1].astype(np.float32) / 255
            m = lamps(x, y, w, soft=.03).sum(-1)
            gap = np.clip(1 - m, 0, 1)
            d = np.hypot((X / W - .5) * W / H, Y / H - .5)
            op = np.clip((t * 1.7 - d) / .25, 0, 1) * gap
            full = ss(.72, 1, t)
            a = np.clip(op * ss(.0, .35, t) + full, 0, 1)[..., None]
            o = o * (1 - a) + r * a + (np.clip(m, 0, 1)[..., None] * o * .5 * (1 - full) * t)
    if f > 20:                                                      # speed: smear out of the middle
        import post
        o = post.zoomblur(o, .17 * ss(20, N - 6, f) * (1 - ss(N - 8, N, f) * .6), n=9, keep=.05)
        o = post.chroma(o, .010 * ss(30, N, f))
    return np.clip(o, 0, 1)


def smoothshift(f):
    w, w0 = view(f), view(0)
    return float(np.clip((1 - w / w0) / (1 - view(N - 1) / w0), 0, 1)) ** .8


if __name__ == '__main__':
    out, ride = sys.argv[1], sys.argv[2]
    os.makedirs(out, exist_ok=True)
    i, n = (int(v) for v in sys.argv[3].split('/')) if len(sys.argv) > 3 and '/' in sys.argv[3] else (0, 1)
    F = [int(v) for v in sys.argv[3].split(',')] if len(sys.argv) > 3 and '/' not in sys.argv[3] else list(range(N))[i::n]
    for f in F:
        cv2.imwrite(f'{out}/{f:04d}.jpg', (frame(f, ride)[:, :, ::-1] * 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 96])
