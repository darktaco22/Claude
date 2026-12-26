"""python3 sky.py OUT.npy : hand-painted sunset panorama (equirectangular, 6144x3072, float16 sRGB), and view(cam) sampling.
Flat bands of colour, cumulus towers with hard lit tops and lilac undersides, a huge low sun. az 0 = +Y, 90 = +X."""
import math
import sys

import cv2
import numpy as np
W, H = 6144, 3072
SUN_AZ, SUN_EL = 25.0, 9.0


def hexc(h):
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], np.float32) / 255


def noise(w, h, cell, rng, octaves=5, fall=0.55):
    out, a = np.zeros((h, w), np.float32), 1.0
    for o in range(octaves):
        c = cell / 2 ** o
        g = rng.random((int(h / c) + 3, int(w / c) + 3)).astype(np.float32)
        g[:, -3:] = g[:, :3]                                  # wraps round the panorama
        out += a * cv2.resize(g, (w, h), interpolation=cv2.INTER_CUBIC)
        a *= fall
    return (out - out.min()) / (out.max() - out.min())


def main(out):
    rng = np.random.default_rng(7)
    el = (0.5 - (np.arange(H) + 0.5) / H) * 180
    az = (np.arange(W) + 0.5) / W * 360
    stops = [(-90, 'e58a7a'), (-4, 'ffb27a'), (0, 'ffd08a'), (5, 'ffb070'), (12, 'ff8a72'), (22, 'e8608a'), (36, '9a4aa0'), (55, '5038a0'), (90, '2a2378')]
    xs, cs = [s[0] for s in stops], np.stack([hexc(s[1]) for s in stops])
    base = np.stack([np.interp(el, xs, cs[:, i]) for i in range(3)], -1)[:, None].repeat(W, 1).astype(np.float32)
    # brush: bands of the gradient wobble sideways like gouache strokes
    n = noise(W, H, 900, rng, 4)
    st = cv2.resize(rng.random((H // 6, W // 160)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC)
    for q in (n, st):                                            # make both wrap round without a seam
        T = np.linspace(0, 1, 700, dtype=np.float32)[None]
        q[:, -700:] = q[:, -700:] * (1 - T) + q[:, 699::-1] * T
    row = np.clip(np.arange(H)[:, None] + (n - .5) * 170 + (st - .5) * 34, 0, H - 1).astype(np.int32)
    img = base[row, 0]
    dx = (az[None] - SUN_AZ + 180) % 360 - 180
    r = r_sun = np.hypot(dx * np.cos(np.radians(el))[:, None], (el - SUN_EL)[:, None])
    img = img + (hexc('ffe6a8') - img) * (0.75 * np.exp(-(r / 13) ** 2))[..., None].astype(np.float32)
    img = img + (hexc('ffc27a') - img) * (0.35 * np.exp(-(r / 40) ** 2))[..., None].astype(np.float32)
    # stars high up
    for _ in range(420):
        x, y = rng.integers(0, W), int(rng.uniform(0.05, 0.30) * H)
        cv2.circle(img, (int(x), y), int(rng.choice([1, 1, 2, 3])), (1, .95, .9), -1, cv2.LINE_AA)
    disc = np.clip((8.2 - r) * 14, 0, 1)[..., None].astype(np.float32)
    img = img * (1 - disc) + hexc('fff3cf') * disc
    # cumulus towers, back to front. Puffs are painted top to bottom, each with a lit crescent toward the sun, then the
    # whole cloud sinks into lilac toward its flat base.
    for layer, (e0, size, clouds, lit, mid, low, seed) in enumerate((
            (15, 2.3, [(75, 20, 9), (150, 26, 13), (215, 22, 9), (268, 30, 15), (330, 18, 8)], 'ffcfc4', 'd277a6', '8a4ea2', 9),
            (6, 1.7, [(62, 20, 11), (112, 15, 8), (178, 24, 15), (240, 16, 9), (292, 20, 12), (350, 10, 6)], 'fff0d2', 'f79f98', 'c0629c', 5),
            (0.5, 1.0, [(a * 24 + (a % 3) * 5, 15, 2.6 + (a * 7 % 5) * .7) for a in range(15)], 'ffe2ae', 'f98f80', 'd8708e', 1))):
        rg = np.random.default_rng(seed)
        A, L, D = (np.zeros((H, W), np.float32) for _ in range(3))
        for a0, wid, tall in clouds:
            sd = 1 if ((SUN_AZ - a0 + 180) % 360 - 180) > 0 else -1
            puffs = []
            for b in range(int(wid * tall / size ** 2 * 3.0) + 20):
                u = rg.uniform(-1, 1)
                lump = .62 + .38 * math.cos(u * 7 + a0)                               # two or three towers, not one heap
                roof = tall * max(0.05, (1 - abs(u) ** 1.7)) * lump
                t = rg.uniform(0, 1) ** .7
                puffs.append((roof * t, u * wid / 2, rg.uniform(.55, 1.15) * size * (1.2 - .55 * abs(u)) * (1.15 - .35 * t)))
            for top, dx_, rad in sorted(puffs, reverse=True):
                cx, cy, R = (a0 + dx_) / 360 * W, (0.5 - (e0 + top) / 180) * H, rad / 180 * H
                x = np.arange(int(cx - R) - 2, int(cx + R) + 3)
                y = np.arange(max(0, int(cy - R) - 2), min(H, int(cy + R) + 3))
                X, Y = np.meshgrid(x, y)
                wob = 1 + .045 * np.sin(np.arctan2(Y - cy, X - cx) * 7 + dx_ * 9)
                r = np.hypot(X - cx, Y - cy) / R / wob
                m = np.clip((1 - r) * R / 1.6, 0, 1)
                r2 = np.hypot(X - cx + sd * .30 * R, Y - cy - .42 * R) / R
                l = np.clip((r2 - .93) / .10, 0, 1) * np.clip((1.05 - (Y - cy) / R) / .9, 0, 1)
                q = (Y, X % W)
                L[q] = L[q] * (1 - m) + l * m
                D[q] = D[q] * (1 - m) + np.clip((r2 - .35) / .6, 0, 1) * m
                A[q] = np.maximum(A[q], m)
        base = np.clip((el[:, None] - (e0 - size * .35)) / (180 / H * 5), 0, 1).astype(np.float32)       # flat bottoms
        A *= base
        h = np.clip((el[:, None] - e0) / (size * 3.2), 0, 1).astype(np.float32)
        body = hexc(low) + (hexc(mid) - hexc(low)) * np.clip(h * .75 + D * .45, 0, 1)[..., None]
        L = L * np.clip(h * 1.6 + .15, 0, 1)
        col = body * (1 - L[..., None]) + hexc(lit) * L[..., None]
        fade = np.clip(1 - .5 * np.exp(-(r_sun / 16) ** 2), 0, 1).astype(np.float32)
        img = img * (1 - (A * fade)[..., None]) + col * (A * fade)[..., None]
    img = cv2.GaussianBlur(img, (0, 0), 0.8)
    np.save(out, np.clip(img, 0, 1).astype(np.float16))


def view(sky, M, lens, w=1920, h=1080, spin=0.0):
    """Sample the panorama through a camera: M = 3x3 camera-to-world rotation, 36 mm sensor."""
    x = (np.arange(w) + .5 - w / 2) / w * 36 / lens
    y = -(np.arange(h) + .5 - h / 2) / w * 36 / lens
    X, Y = np.meshgrid(x, y)
    d = np.stack([X, Y, -np.ones_like(X)], -1) @ np.asarray(M, np.float32).T
    az = np.degrees(np.arctan2(d[..., 0], d[..., 1])) + spin
    el = np.degrees(np.arctan2(d[..., 2], np.hypot(d[..., 0], d[..., 1])))
    mx, my = ((az % 360) / 360 * W - .5).astype(np.float32), ((0.5 - el / 180) * H - .5).astype(np.float32)
    return cv2.remap(sky, mx, my, cv2.INTER_CUBIC, borderMode=cv2.BORDER_WRAP)


if __name__ == '__main__':
    main(sys.argv[1])
