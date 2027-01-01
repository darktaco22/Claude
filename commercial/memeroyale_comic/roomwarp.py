"""Film frames of the room: key pictures (every 12th frame, clean and sharp) carried to every frame by true depth, then lens blur, the real screen picture, and the film finish.
roomwarp.py KEYS DEPTH OUT i n [step]"""
import glob
import json
import math
import os
import sys

import cv2
import numpy as np
import OpenEXR
import roomfx
W, H = 1920, 804
SCREEN = os.environ.get('SCREEN', '/dev/shm/img/mr0.png')
keys, deep, out, part, parts = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]), int(sys.argv[5])
step = int(sys.argv[6]) if len(sys.argv) > 6 else 1
S = .62
Y, X = np.mgrid[0:H, 0:W].astype(np.float32)


def cam(f):
    if f != int(f):                                                            # between two frames (home.py runs the move backwards at its own speed)
        a, b, u = cam(int(f)), cam(int(f) + 1), f - int(f)
        m = a[0] * (1 - u) + b[0] * u
        m[:3, :3] = np.linalg.qr(m[:3, :3])[0] * np.sign(np.diag(np.linalg.qr(m[:3, :3])[1]))
        return m, a[1] * (1 - u) + b[1] * u, a[2] * (1 - u) + b[2] * u
    f = int(f)
    j = json.load(open(f'{deep}/{f:04d}.json'))
    return np.array(j['m']), j['lens'] / 36 * W, j['focus']


def blind(z, f):
    """The slits of the blind count as blind: what shines through them rides along with the slats instead of being thrown out as 'far behind'."""
    o = cv2.morphologyEx(z, cv2.MORPH_OPEN, np.ones((7 + 2 * int(5 * f / 217), 1)))
    return np.where(z - o > 3, o, z)


def depth(f, pretend=False):
    if f != int(f):
        return between(f)
    f = int(f)
    p = f'{deep}/{f:04d}.exr'
    if not pretend and os.path.exists(p):
        F = OpenEXR.File(p, separate_channels=True)
        C = {n: c.pixels for q in F.parts for n, c in q.channels.items()}
        return blind(np.minimum(next(v for k, v in C.items() if k.endswith('Depth.Z')).astype(np.float32), 60), f)
    return between(f)


def between(f):
    """Distance picture of a frame that was not rendered: looked up in its neighbours along every ray (the room stands still, the camera crawls)."""
    have = [int(os.path.basename(q)[:4]) for q in glob.glob(deep + '/????.exr')]
    have = [q for q in have if q != f]
    M, k, _ = cam(f)
    ray = np.stack([(X + .5 - W / 2) / k, -(Y + .5 - H / 2) / k, -np.ones_like(X)], -1) @ M[:3, :3].T
    L = []
    for q in (max([h for h in have if h < f] or [min(have)]), min([h for h in have if h > f] or [max(have)])):
        zq = depth(q)
        Mq, kq, _ = cam(q)
        for z in (zq.copy(), cv2.erode(zq, np.ones((9, 9)))):                 # two starts: from the surface behind and from the one in front
            for _ in range(7):
                x, y, zz = project(Mq, kq, ray * z[..., None] + M[:3, 3])
                d = cv2.remap(zq, x.astype(np.float32), y.astype(np.float32), cv2.INTER_NEAREST, borderMode=cv2.BORDER_REPLICATE)
                z = (z * np.clip(d / np.maximum(zz, .05), .25, 4)).astype(np.float32)
            e = np.abs(d / np.maximum(zz, .05) - 1) + 1e3 * ((x < 0) | (y < 0) | (x > W - 1) | (y > H - 1)) * .001
            L.append((z, e))
    Z, E = np.stack([z for z, e in L]), np.stack([e for z, e in L])
    good = E < .01
    z = np.where(good, Z, 1e6).min(0)                                          # of the surfaces that agree, the nearest
    return np.where(good.any(0), z, np.take_along_axis(Z, E.argmin(0)[None], 0)[0]).astype(np.float32)


def project(M, k, P):
    q = (P - M[:3, 3]) @ M[:3, :3]
    z = -q[..., 2]
    return q[..., 0] / z * k + W / 2 - .5, -q[..., 1] / z * k + H / 2 - .5, z


def quad():
    a = math.radians(-4)
    u, c, h = np.array((math.cos(a), math.sin(a), 0)), np.array((.10, 1.33, .745 + .345)), S * 9 / 16
    return [c + u * x * S / 2 + np.array((0, 0, z * h / 2)) for x, z in ((-1, 1), (1, 1), (1, -1), (-1, -1))]


KEYS = sorted(int(os.path.basename(p)[:4]) for p in glob.glob(keys + '/????.png'))
_k = {}


def key(f):
    if f not in _k:
        im = cv2.resize(cv2.imread(f'{keys}/{f:04d}.png', cv2.IMREAD_COLOR), (W, H), interpolation=cv2.INTER_CUBIC).astype(np.float32) / 255
        _k[f] = (im ** 2.2, depth(f), cam(f))
    return _k[f]


def lens(im, z, focus, k):
    """Gathered lens blur from depth: near and far fall off, the screen stays sharp."""
    coc = np.clip(np.abs(1 / z - 1 / focus) * k, 0, 15)
    o, L = im.copy(), [(0, im)]
    for r in (2, 4, 7, 11, 15):
        n = np.zeros((2 * r + 1, 2 * r + 1), np.float32)
        cv2.circle(n, (r, r), r, 1, -1)
        n /= n.sum()
        w = (coc > r * .35).astype(np.float32) + 1e-3                         # sharp things do not bleed into the blur
        L.append((r, cv2.filter2D(im * w[..., None], -1, n) / cv2.filter2D(w, -1, n)[..., None]))
    c = cv2.GaussianBlur(cv2.dilate(coc, np.ones((3, 3))), (0, 0), 1.5)
    for (a, p), (b, q) in zip(L, L[1:]):
        t = np.clip((c - a) / (b - a), 0, 1)[..., None]
        o = np.where((c >= a)[..., None], p * (1 - t) + q * t, o)
    return o


def frame(f, seed=None):
    M, k, foc = cam(f)
    z = depth(f)
    ray = np.stack([(X + .5 - W / 2) / k, -(Y + .5 - H / 2) / k, -np.ones_like(X)], -1)
    P = (ray * z[..., None]) @ M[:3, :3].T + M[:3, 3]
    a = max([q for q in KEYS if q <= f] or KEYS[:1])
    b = min([q for q in KEYS if q >= f] or KEYS[-1:])
    num, den = 0, 0
    far = 0
    for q, w in ((a, 1 - (f - a) / max(1, b - a)), (b, (f - a) / max(1, b - a)))[:1 if a == b else 2]:
        im, zk, (Mk, kk, _) = key(q)
        x, y, zz = project(Mk, kk, P)
        x, y = x.astype(np.float32), y.astype(np.float32)
        s = cv2.remap(im, x, y, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
        d = cv2.remap(cv2.erode(zk, np.ones((3, 3))), x, y, cv2.INTER_LINEAR, borderValue=0)
        ins = (x > 0) & (x < W - 1) & (y > 0) & (y < H - 1)
        see = np.clip(1 - (zz - d * 1.0 - .03 * zz) / (.03 * zz), 0, 1) * ins
        v = (w + 1e-3) * (see + 1e-4)
        num, den = num + s * v[..., None], den + v
        far = far + see
    im = np.clip(num / den[..., None], 0, None)
    hole = (far < .2).astype(np.uint8)
    if hole.any():
        g = cv2.inpaint((np.clip(im, 0, 1) ** (1 / 2.2) * 255).astype(np.uint8), cv2.dilate(hole, np.ones((3, 3))), 4, cv2.INPAINT_TELEA).astype(np.float32) / 255
        im = np.where(cv2.dilate(hole, np.ones((3, 3)))[..., None] > 0, g ** 2.2, im)
    # the true picture on his monitor, sharp at any distance, where nothing stands in front
    Q = np.array(quad())
    qx, qy, qz = project(M, k, Q)
    pic = PIC
    hh, ww = pic.shape[:2]
    lv = max(1, ww / max(8, math.hypot(qx[1] - qx[0], qy[1] - qy[0])))
    if lv > 1.3:
        pic = cv2.resize(pic, (int(ww / lv), int(hh / lv)), interpolation=cv2.INTER_AREA)
    hh, ww = pic.shape[:2]
    T = cv2.getPerspectiveTransform(np.float32([[0, 0], [ww, 0], [ww, hh], [0, hh]]), np.float32(np.stack([qx, qy], 1)))
    s = cv2.warpPerspective(pic, T, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    m = cv2.warpPerspective(np.ones((hh, ww), np.float32), T, (W, H), flags=cv2.INTER_LINEAR)
    n = np.cross(Q[1] - Q[0], Q[3] - Q[0])
    n /= np.linalg.norm(n)
    m = m * (np.abs((P - Q[0]) @ n) < .004 + .002 * z)
    m = cv2.GaussianBlur(m.astype(np.float32), (0, 0), .6)[..., None]
    im = im * (1 - m) + np.clip(s, 0, 1) ** 2.2 * .92 * m
    im = lens(im, z, foc, 11 * k / 1400)
    return roomfx.finish((np.clip(im, 0, 1) ** (1 / 2.2) * 255).astype(np.uint8), f if seed is None else seed)


PIC = cv2.imread(SCREEN, cv2.IMREAD_COLOR).astype(np.float32) / 255
if __name__ == '__main__':
    os.makedirs(out, exist_ok=True)
    FR = [int(q) for q in os.environ['FR'].split(',')] if os.environ.get('FR') else list(range(0, 217, step))
    for f in FR[part::parts]:
        p = f'{out}/{f:04d}.jpg'
        if os.path.exists(p):
            continue
        cv2.imwrite(p, (frame(f)[:, :, ::-1] * 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 96])
