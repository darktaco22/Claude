"""python3 esky.py OUTDIR [name ...] : the painted skies of the episode (equirectangular 4096x2048, float16). az 0 = +Y (the Great Candle), 90 = +X."""
import math
import os
import sys

import cv2
import numpy as np
W, H = 4096, 2048
hexc = lambda h: np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], np.float32) / 255
CL = [(75, 20, 9), (150, 26, 13), (215, 22, 9), (268, 30, 15), (330, 18, 8)]
CM = [(62, 20, 11), (112, 15, 8), (178, 24, 15), (240, 16, 9), (292, 20, 12), (350, 14, 7), (20, 16, 8)]
CN = [(a * 24 + (a % 3) * 5, 17, 2.6 + (a * 7 % 5) * .8) for a in range(15)]
#        gradient stops (elevation, colour); disc (az, el, radius, colour, glow colour); stars; cloud layers (base el, puff size, clouds, lit, mid, low, seed)
SKY = dict(
    night=dict(g=[(-90, '16264e'), (-3, '2b4a86'), (2, '4a78b0'), (9, '2f5c9c'), (22, '1f3f80'), (42, '14285e'), (90, '0a1238')], disc=(312, 24, 5.0, 'fff6da', '7fb4e8'), stars=1500,
               c=[(14, 2.2, CL, '6f9ad0', '365f9c', '1f3f78', 9), (5, 1.6, CM, '86b0dc', '3f6aa8', '264a86', 5), (.4, 1.0, CN, '8ec0e0', '4a7ab4', '2f5a94', 1)]),
    red=dict(g=[(-90, '3a0c1c'), (-3, 'a82c34'), (2, 'f0603c'), (8, 'c8323a'), (20, '8a1c36'), (42, '4a1030'), (90, '1c0820')], disc=None, stars=0, swirl=1,
             c=[(24, 3.2, [(a * 33 + 9, 34, 12) for a in range(11)], 'b03a48', '5c1834', '300c24', 9), (9, 2.2, [(a * 28, 24, 10) for a in range(13)], 'f0705a', '8c2438', '4c1230', 5), (.4, 1.2, CN, 'ffa070', 'c0403c', '7a2038', 1)]),
    ash=dict(g=[(-90, '241c2c'), (-3, '54404e'), (3, '7a5058'), (12, '4c3a4c'), (30, '2e2638'), (90, '15121e')], disc=None, stars=0,
             c=[(20, 3.4, [(a * 33 + 9, 36, 12) for a in range(11)], '5c4a58', '3a3040', '241e2e', 9), (4, 2.0, [(a * 28, 26, 9) for a in range(13)], '7a5a60', '4a3a48', '30283a', 5)]),
    hope=dict(g=[(-90, '0e2c34'), (-3, '1f7a68'), (2, '56d48c'), (9, '2a9a78'), (20, '176070'), (42, '10324e'), (90, '0a1430')], disc=None, stars=900,
              c=[(16, 2.6, [(a * 33 + 9, 28, 11) for a in range(11)], '8cf0a8', '246c70', '143e50', 9), (4, 1.7, CM + CL, 'c8ffb8', '2f8a78', '1a5460', 5)]),
    dawn=dict(g=[(-90, 'f0b8a0'), (-3, 'ffd6b0'), (2, 'fff0c4'), (8, 'ffd8b4'), (18, 'f8b8b8'), (34, 'a8c4e8'), (60, '78a8e4'), (90, '5488d4')], disc=(62, 10, 6.5, 'fffbe8', 'fff0b0'), stars=0,
              c=[(15, 2.3, CL, 'fff4ec', 'f0b8c4', 'b094cc', 9), (6, 1.7, CM, 'fffaf0', 'ffc8b8', 'cc9cc0', 5), (.4, 1.0, CN, 'fff6d8', 'ffc4a4', 'e0a0b0', 1)]),
    space=dict(g=[(-90, '04050c'), (0, '070a18'), (90, '05060f')], disc=None, stars=5200, earth=(20, 16, 11), c=[]),
)


def noise(w, h, cell, rng, octaves=4, fall=.55):
    out, a = np.zeros((h, w), np.float32), 1.0
    for o in range(octaves):
        c = cell / 2 ** o
        g = rng.random((int(h / c) + 3, int(w / c) + 1)).astype(np.float32)
        g = np.concatenate([g, g[:, :1]], 1)
        out += a * cv2.resize(g, (w, h), interpolation=cv2.INTER_CUBIC)
        a *= fall
    return (out - out.min()) / (out.max() - out.min())


def make(name):
    q = SKY[name]
    rng = np.random.default_rng(7)
    el = (0.5 - (np.arange(H) + .5) / H) * 180
    az = (np.arange(W) + .5) / W * 360
    xs, cs = [s[0] for s in q['g']], np.stack([hexc(s[1]) for s in q['g']])
    base = np.stack([np.interp(el, xs, cs[:, i]) for i in range(3)], -1)[:, None].repeat(W, 1).astype(np.float32)
    n = noise(W, H, 600, rng)
    T = np.linspace(0, 1, 460, dtype=np.float32)[None]
    n[:, -460:] = n[:, -460:] * (1 - T) + n[:, 459::-1] * T
    img = base[np.clip(np.arange(H)[:, None] + (n - .5) * 130, 0, H - 1).astype(np.int32), 0]
    if q.get('swirl'):                                          # a storm eye over the Great Candle (az 0, el 34), arms winding out
        dx = (az[None] + 180) % 360 - 180
        ex, ey = dx * np.cos(np.radians(el))[:, None], (el - 34)[:, None]
        r = np.hypot(ex, ey * 1.5)
        a = np.arctan2(ey * 1.5, ex)
        s = .5 + .5 * np.sin(a * 3 + np.log(r + 3) * 5.2 + n * 3.2)
        k = np.clip((s - .52) * 7, 0, 1) * np.clip(1.25 - r / 78, 0, 1)
        k2 = np.clip((s - .78) * 9, 0, 1) * np.clip(1.25 - r / 78, 0, 1)
        img = img * (1 - k[..., None] * .75) + hexc('2a0a20') * k[..., None] * .75
        img = img * (1 - k2[..., None] * .55) + hexc('e04a40') * k2[..., None] * .55
        eye = np.clip((9 - r) / 3, 0, 1)[..., None]
        img = img * (1 - eye) + hexc('ffb070') * eye
    dist = lambda a0, e0: np.hypot(((az[None] - a0 + 180) % 360 - 180) * np.cos(np.radians(el))[:, None], (el - e0)[:, None])
    for _ in range(q['stars']):
        x, y = rng.integers(0, W), int((0.5 - math.degrees(math.asin(rng.uniform(.12, 1) if name != 'space' else rng.uniform(-1, 1))) / 180) * H)
        cv2.circle(img, (int(x), y), int(rng.choice([1, 1, 1, 2, 3], p=[.4, .3, .2, .08, .02])), tuple(float(v) for v in hexc(rng.choice(['ffffff', 'cfe4ff', 'fff0d0']))), -1, cv2.LINE_AA)
    rs = None
    if q['disc']:
        a0, e0, rad, c, g = q['disc']
        rs = dist(a0, e0)
        for wd, am in ((rad * 1.7, .75), (rad * 5, .35)):
            img = img + (hexc(g) - img) * (am * np.exp(-(rs / wd) ** 2))[..., None].astype(np.float32)
        m = np.clip((rad - rs) * 14, 0, 1)[..., None].astype(np.float32)
        img = img * (1 - m) + hexc(c) * m
        if name == 'night':                                     # moon marks
            for ox, oy, r_ in ((-1.6, 1.2, 1.1), (.9, -.8, 1.5), (1.9, 1.9, .7), (-.6, -2.4, .8)):
                m = (np.clip((r_ - dist(a0 + ox / math.cos(math.radians(e0)), e0 + oy)) * 12, 0, 1) * .5)[..., None].astype(np.float32)
                img = img * (1 - m) + hexc('e2d2b0') * m
    if q.get('earth'):
        a0, e0, rad = q['earth']
        r = dist(a0, e0)
        dx, dy = ((az[None] - a0 + 180) % 360 - 180) * math.cos(math.radians(e0)), (el - e0)[:, None]
        halo = np.exp(-np.maximum(r - rad, 0) / 1.6)[..., None] * .8
        img = img + (hexc('5ab4ff') - img) * halo.astype(np.float32)
        m = np.clip((rad - r) * 14, 0, 1)[..., None]
        land = noise(W, H, 90, np.random.default_rng(12))
        cl = noise(W, H, 60, np.random.default_rng(4))
        c = np.where((land > .56)[..., None], hexc('4fae6a'), hexc('2a6ed0'))
        c = np.where((land > .66)[..., None], hexc('c8b070'), c)
        c = np.where((cl > .60)[..., None], hexc('f4fbff'), c)
        dark = np.clip((dx * .8 + dy * .5 + rad * .15) * 4 + .5, 0, 1)[..., None]
        c = c * (.18 + .82 * dark)
        img = (img * (1 - m) + c * m).astype(np.float32)
    for e0, size, clouds, lit, mid, low, seed in q['c']:
        rg = np.random.default_rng(seed)
        A, L, D = (np.zeros((H, W), np.float32) for _ in range(3))
        saz = q['disc'][0] if q['disc'] else 0
        for a0, wid, tall in clouds:
            sd = 1 if ((saz - a0 + 180) % 360 - 180) > 0 else -1
            puffs = []
            for b in range(int(wid * tall / size ** 2 * 3.0) + 20):
                u = rg.uniform(-1, 1)
                lump = .62 + .38 * math.cos(u * 7 + a0)
                roof = tall * max(.05, (1 - abs(u) ** 1.7)) * lump
                t = rg.uniform(0, 1) ** .7
                puffs.append((roof * t, u * wid / 2, rg.uniform(.55, 1.15) * size * (1.2 - .55 * abs(u)) * (1.15 - .35 * t)))
            for top, dx_, rad in sorted(puffs, reverse=True):
                cx, cy, R = (a0 + dx_) / 360 * W, (0.5 - (e0 + top) / 180) * H, rad / 180 * H
                X, Y = np.meshgrid(np.arange(int(cx - R) - 2, int(cx + R) + 3), np.arange(max(0, int(cy - R) - 2), min(H, int(cy + R) + 3)))
                wb = 1 + .045 * np.sin(np.arctan2(Y - cy, X - cx) * 7 + dx_ * 9)
                r = np.hypot(X - cx, Y - cy) / R / wb
                m = np.clip((1 - r) * R / 1.4, 0, 1)
                r2 = np.hypot(X - cx + sd * .30 * R, Y - cy - .42 * R) / R
                l = np.clip((r2 - .93) / .10, 0, 1) * np.clip((1.05 - (Y - cy) / R) / .9, 0, 1)
                p = (Y, X % W)
                L[p] = L[p] * (1 - m) + l * m
                D[p] = D[p] * (1 - m) + np.clip((r2 - .35) / .6, 0, 1) * m
                A[p] = np.maximum(A[p], m)
        A *= np.clip((el[:, None] - (e0 - size * .35)) / (180 / H * 5), 0, 1).astype(np.float32)
        h = np.clip((el[:, None] - e0) / (size * 3.2), 0, 1).astype(np.float32)
        body = hexc(low) + (hexc(mid) - hexc(low)) * np.clip(h * .75 + D * .45, 0, 1)[..., None]
        L = L * np.clip(h * 1.6 + .15, 0, 1)
        col = body * (1 - L[..., None]) + hexc(lit) * L[..., None]
        if rs is not None:
            A = A * np.clip(1 - .55 * np.exp(-(rs / 14) ** 2), 0, 1).astype(np.float32)
        if q.get('swirl'):
            A = A * np.clip((dist(0, 34) - 16) / 14, 0, 1).astype(np.float32)
        img = img * (1 - A[..., None]) + col * A[..., None]
    return np.clip(cv2.GaussianBlur(img, (0, 0), .7), 0, 1).astype(np.float16)


def view(sky, M, lens, w=1920, h=1080, spin=0.0):
    x = (np.arange(w) + .5 - w / 2) / w * 36 / lens
    y = -(np.arange(h) + .5 - h / 2) / w * 36 / lens
    X, Y = np.meshgrid(x, y)
    d = np.stack([X, Y, -np.ones_like(X)], -1) @ np.asarray(M, np.float32).T
    az = np.degrees(np.arctan2(d[..., 0], d[..., 1])) + spin
    el = np.degrees(np.arctan2(d[..., 2], np.hypot(d[..., 0], d[..., 1])))
    mx, my = ((az % 360) / 360 * W - .5).astype(np.float32), ((0.5 - el / 180) * H - .5).astype(np.float32)
    return cv2.remap(sky, mx, my, cv2.INTER_CUBIC, borderMode=cv2.BORDER_WRAP)


if __name__ == '__main__':
    from multiprocessing import Pool

    def go(n):
        cv2.setNumThreads(1)
        np.save(f'{sys.argv[1]}/sky_{n}.npy', make(n))
        return n
    os.makedirs(sys.argv[1], exist_ok=True)
    with Pool(3) as p:
        print(p.map(go, sys.argv[2:] or list(SKY), chunksize=1))
