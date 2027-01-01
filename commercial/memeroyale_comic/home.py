"""The last shot: out of the glass again, backwards through the dark room. He stands in the middle of his own game's menu. Then the title; then something pink wakes up in the picture.
home.py OUT i n [frames]   (reads the room keys and depths, /dev/shm/full/homepic with its mattes)"""
import os
import sys

import cv2
import numpy as np
N = 177
OUT, PART, PARTS = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
ONLY = [int(q) for q in sys.argv[4].split(',')] if len(sys.argv) > 4 else None
HP = os.environ.get('HOMEPIC', '/dev/shm/full/homepic')
sys.argv = ['roomwarp.py', '/dev/shm/room', '/dev/shm/roomd', OUT, '0', '1']
import roomwarp as R  # noqa: E402
import hud  # noqa: E402
BG = cv2.resize(R.PIC, (2560, 1440))
HAVE = sorted(int(p[:4]) for p in os.listdir(HP) if p.endswith('.m.png'))


def ss(x):
    x = min(1, max(0, x))
    return x * x * (3 - 2 * x)


def screen(f):
    """The menu with him on the path. He drops in with a hop during the first frames."""
    q = min(HAVE, key=lambda h: abs(h - min(f, 159) // 2 * 2))
    im, m = cv2.imread(f'{HP}/{q:04d}.jpg').astype(np.float32) / 255, cv2.imread(f'{HP}/{q:04d}.m.png', 0).astype(np.float32) / 255
    x0, x1 = 480, 1440
    im, m = im[:, x0:x1], m[:, x0:x1]
    k = .98
    y = 1246 - 340 * max(0, 1 - ss(f / 10)) + (0 if f < 10 else 10 * np.sin(min(1, (f - 10) / 6) * np.pi))
    T = np.float32([[k, 0, 1280 - 480 * k], [0, k, y - FOOT * k]])
    o = BG.copy()
    Y, X = np.ogrid[:1440, :2560]
    sh = np.exp(-(((X - 1290) / 190.) ** 2 + ((Y - 1236) / 26.) ** 2) * 1.4) * (.3 + .4 * ss(f / 10))
    o *= (1 - sh[..., None]).astype(np.float32)
    a = cv2.warpAffine(m, T, (2560, 1440), flags=cv2.INTER_LINEAR)
    edge = cv2.GaussianBlur(cv2.dilate(a, np.ones((11, 11))), (0, 0), 1.6)[..., None]                     # cut out of paper: a white rim, so the painted one reads on the picture
    c = cv2.warpAffine(im, T, (2560, 1440), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    a = a[..., None]
    o = o * (1 - edge) + edge
    o = o * (1 - a) + c * a
    g = f - 150
    if g >= 0:                                                       # it is not quite gone: rows slip, pink and cyan squares, more every second drawing
        r = np.random.default_rng(900 + g // 2)
        for _ in range(3 + g // 2):
            y0, h = r.integers(0, 1340), r.integers(20, 110)
            o[y0:y0 + h] = np.roll(o[y0:y0 + h], int(r.integers(-160, 160)), 1)
        for _ in range(3 + g):
            s = int(r.integers(50, 230))
            x, y0 = int(r.integers(0, 2560 - s)), int(r.integers(0, 1440 - s))
            o[y0:y0 + s, x:x + s] = ((.55, .18, 1), (1, .88, .22), (.12, .05, .08))[r.integers(0, 3)]
    return o


m0 = cv2.imread(f'{HP}/{HAVE[0]:04d}.m.png', 0)
FOOT = np.where(m0[:, 480:1440].max(1) > 128)[0].max()
os.makedirs(OUT, exist_ok=True)
for f in (ONLY or range(N))[PART::PARTS]:
    p = f'{OUT}/{f:04d}.jpg'
    if os.path.exists(p):
        continue
    R.PIC = screen(f)
    t = f / (N - 1)
    s = 216 * (1 - ss(t ** .62) * .80 - .05 * t)
    im = R.frame(round(s, 2) if s < 215.9 else 216, seed=f)
    im = im * (1 - .0 * t) + (1 - im) * max(0, 1 - f / 5) ** 1.5                     # out of the white
    if 84 <= f:                                                     # the title in the dark of the room, over nobody
        a = f - 84
        k = 1 - .30 * ss(a / 12)
        im = im * k
        im = hud.draw(im.astype(np.float32), [dict(kind='title', t='INTO IMAGINE', age=a, y=128, size=118, col='ffffff', shade='7a3cff'),
                                              dict(kind='title', t='MEME ROYALE  x  IMAGINE', age=a - 14, y=196, size=42, col='ffe27a', shade='ff2f6e')], f)
    cv2.imwrite(p, (np.clip(im, 0, 1)[:, :, ::-1] * 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 96])
