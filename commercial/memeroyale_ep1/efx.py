"""Drawn effects of the episode, on top of the test film's (comp.py, fxlib.py). All flat shapes, on twos unless a frame clock is passed."""
import math

import cv2
import numpy as np

import fxlib as X
from fxlib import H, W, Layer, fill, hexc, over, poly, stroke

INK = '17131f'


def paper(L, seed, x, y, u, n=26, spread=520, up=420, size=30, cols=('fff4ec', 'ffb8b0', 'd8566a')):
    """A Paper Hand comes apart: sheets fly out, tumble and fall. u 0..1."""
    g = np.random.default_rng(seed)
    k = 1 - (1 - min(1, u)) ** 3
    for i in range(n):
        a, r, s = g.uniform(0, 6.283), g.uniform(.15, 1), size * g.uniform(.5, 1.5)
        px = x + math.cos(a) * r * spread * k
        py = y + math.sin(a) * r * spread * .7 * k - up * .5 * k * g.uniform(0, 1) + up * 1.1 * u * u
        t, q = g.uniform(0, 6.28) + u * g.uniform(-9, 9), .25 + .75 * abs(math.cos(u * g.uniform(3, 9) + i))
        s *= 1 - max(0, u - .7) / .3
        if s < 2:
            continue
        P = [(px + s * (a_ * math.cos(t) - b_ * q * math.sin(t)), py + s * (a_ * math.sin(t) + b_ * q * math.cos(t))) for a_, b_ in ((-1, -.75), (1, -.75), (1, .75), (-1, .75))]
        L.c.drawPath(poly(P), stroke(INK, 6))
        L.c.drawPath(poly(P), fill(cols[i % len(cols)]))
        L.c.drawPath(poly([P[0], P[1], ((P[0][0] + P[2][0]) / 2, (P[0][1] + P[2][1]) / 2)]), fill('ffffff', .35))


def slash(L, x, y, r, a0, a1, w, u=1.0, h='ffffff', edge='ff4a5a', sq=1.0, rot=0.0, tail=0.0):
    """A crescent cut on an ellipse round (x, y): from angle a0 toward a1 (degrees), drawn to u, its tail eaten up to `tail`."""
    ca, sa = math.cos(math.radians(rot)), math.sin(math.radians(rot))

    def pt(t, k):
        b = math.radians(a0 + (a1 - a0) * t)
        px, py = math.cos(b) * (r + k), math.sin(b) * (r + k) * sq
        return x + px * ca - py * sa, y + px * sa + py * ca
    for ww, col in ((1.45, edge), (1.0, h)):
        T = np.linspace(tail, max(tail + .01, u), 40)
        s = lambda t: math.sin(math.pi * min(1, max(0, (t - tail) / max(.01, u - tail))) ** 1.7) ** .8
        L.c.drawPath(poly([pt(t, s(t) * w * ww * .5) for t in T] + [pt(t, -s(t) * w * ww * .5) for t in T[::-1]]), fill(col))


def cut(L, a, b, w, u=1.0, h='ffffff', edge=None):
    """A straight blade line, needle ends."""
    a, b = np.array(a, float), np.array(b, float)
    b = a + (b - a) * u
    n = np.array([-(b - a)[1], (b - a)[0]]) / (np.linalg.norm(b - a) + 1e-6)
    m = a + (b - a) * .62
    if edge:
        L.c.drawPath(poly([a, m + n * w * 1.8, b, m - n * w * 1.8]), fill(edge))
    L.c.drawPath(poly([a, m + n * w, b, m - n * w]), fill(h))


def flames(img, t, base, height, cols=(('8a1a20', 1), ('e8482a', 1), ('ffb03a', 1), ('fff0a8', 1)), matte=None, seed=7, prof=None, a=1.0):
    """A wall of drawn fire: flat bands licking upward. base/height in pixels; prof(x array 0..1) scales the height across the frame."""
    x = np.linspace(0, 1, W, dtype=np.float32)
    y = np.arange(H, dtype=np.float32)[:, None]
    n = X.noise(seed, 150)
    m = X.noise(seed + 1, 64)
    r1 = ((np.arange(H) * .5).astype(int) + int(t * 30)) % n.shape[0]
    r2 = ((np.arange(H) * .55).astype(int) + int(t * 48)) % m.shape[0]
    q = (n[r1][:, :W] * .62 + m[r2][:, :W] * .38)
    h = height * (prof(x) if prof else 1.0) + 1e-3
    v = (y - (base - h)) / h - .5 + (q - .5) * 1.7
    for i, (c, al) in enumerate(cols):
        k = np.clip((v - .10 - i * .24) * 26, 0, 1) * al * a
        if matte is not None:
            k = k * (1 - matte)
        img = img * (1 - k[..., None]) + hexc(c) * k[..., None]
    return img


def ice(L, seed, x, y, w, h, n=9, lean=0.0, grow=1.0):
    """A row of ice crystals standing on y."""
    g = np.random.default_rng(seed)
    for i in range(n):
        px = x + (i / max(1, n - 1) - .5) * w + g.uniform(-.3, .3) * w / n
        hh, ww = h * g.uniform(.35, 1) * grow, w / n * g.uniform(.5, 1.0)
        tx = px + lean * hh + g.uniform(-.2, .2) * hh
        P = [(px - ww, y), (px - ww * .7, y - hh * .55), (tx, y - hh), (px + ww * .8, y - hh * .42), (px + ww, y)]
        L.c.drawPath(poly(P), stroke('1a3a78', 7))
        L.c.drawPath(poly(P), fill('8ad4ff'))
        L.c.drawPath(poly([P[0], P[1], P[2], (px - ww * .1, y)]), fill('e8fbff'))
        L.c.drawPath(poly([P[2], P[3], P[4], (px + ww * .35, y)]), fill('4a9ae8'))


def halftone(img, h, a=.25, step=22, dirn=1):
    """Dot shade growing toward one side."""
    y, x = np.ogrid[0:H, 0:W]
    u, v = (x + y) / step, (x - y) / step
    d = np.hypot(u - np.round(u), v - np.round(v))
    k = np.clip(((x / W if dirn > 0 else 1 - x / W) * .62 - d) * 6, 0, 1)[..., None] * a
    return img * (1 - k) + hexc(h) * k


def star(L, x, y, r, h='ffffff', n=4, rot=0.0, thin=.18):
    P = []
    for i in range(2 * n):
        a = rot + math.pi * i / n
        q = r if i % 2 == 0 else r * thin
        P.append((x + math.sin(a) * q, y - math.cos(a) * q))
    L.c.drawPath(poly(P), fill(h))


def glint(img, x, y, u, size=1.0, h='c8e8ff'):
    """The flash on a blade or a tooth: opens and closes over u 0..1."""
    k = math.sin(math.pi * min(1, max(0, u)))
    L = Layer()
    star(L, x, y, 260 * size * k, h, 4, u * .5, .10)
    star(L, x, y, 170 * size * k, 'ffffff', 4, u * .5 + math.pi / 4, .10)
    L.c.drawCircle(x, y, 26 * size * k, fill('ffffff'))
    return over(img, L)


def beam(L, a, b, w0, w1, cols=('8a0a18', 'ff3028', 'ff9a50', 'fff6d8'), seed=0, wob=.08):
    """An energy beam from a to b, w0 wide at a and w1 at b, edges boiling."""
    a, b = np.array(a, float), np.array(b, float)
    d = b - a
    n = np.array([-d[1], d[0]]) / (np.linalg.norm(d) + 1e-6)
    g = np.random.default_rng(seed)
    N = 46
    e = [g.uniform(-1, 1, N + 1), g.uniform(-1, 1, N + 1)]
    for k, h in zip((1.35, 1.0, .72, .46), cols):
        P, Q = [], []
        for i in range(N + 1):
            t = i / N
            w = (w0 + (w1 - w0) * t) * k
            p = a + d * t
            P.append(p + n * w * (1 + wob * e[0][i]))
            Q.append(p - n * w * (1 + wob * e[1][i]))
        L.c.drawPath(poly(P + Q[::-1]), fill(h))


def blast(L, x, y, r, seed, cols=('5a0f2a', 'e8402e', 'ffb04a', 'fff6d8')):
    """A round explosion: rings of lobes, hot in the middle."""
    g = np.random.default_rng(seed)
    L.c.drawCircle(x, y, r * 1.03, fill(INK))
    for k, h in zip((1.0, .84, .62, .38), cols):
        for i in range(16):
            a = i / 16 * 6.283 + g.uniform(-.15, .15)
            L.c.drawCircle(x + math.cos(a) * r * k * .74, y + math.sin(a) * r * k * .74, r * k * g.uniform(.24, .34), fill(h))
        L.c.drawCircle(x, y, r * k * .8, fill(h))


def panel(img, pts, w=14, h=INK):
    """Mask of a slanted panel and its border."""
    M = Layer()
    M.c.drawPath(poly(pts), fill('ffffff'))
    B = Layer()
    B.c.drawPath(poly(list(pts) + [pts[0], pts[1]]), stroke(h, w))
    return M.arr()[..., 3:], B


def grey(img, t=.5, dark='0c0a14', lit='fffdf5'):
    """Two tones only."""
    k = np.clip((img @ np.array([.3, .59, .11], np.float32) - t) * 14 + .5, 0, 1)[..., None]
    return hexc(dark) * (1 - k) + hexc(lit) * k


def inklines(img, h='ffffff', bg='05060a', k=1.0):
    """The picture as white line drawing on black (the moment before the end)."""
    q = cv2.GaussianBlur(img, (0, 0), 1.4)
    e = np.zeros((H, W), np.float32)
    for i in range(3):
        gx, gy = cv2.Sobel(q[..., i], cv2.CV_32F, 1, 0), cv2.Sobel(q[..., i], cv2.CV_32F, 0, 1)
        e = np.maximum(e, np.hypot(gx, gy))
    e = np.clip((e - .16) * 3.4 * k, 0, 1)[..., None]
    return hexc(bg) * (1 - e) + hexc(h) * e


def candle3(L, c, p, d, ln, w, cols=('ff4a48', 'b81430', 'ffb0a0'), wick=.5, a=1.0):
    """A trading candle as a solid bar at world point p along d (length ln, width w in metres): lit face, shaded side, wicks."""
    p, d = np.array(p, float), np.array(d, float)
    d = d / np.linalg.norm(d)
    e = [p - d * ln * (.5 + wick), p - d * ln / 2, p + d * ln / 2, p + d * ln * (.5 + wick)]
    if min(c.cam.z(q) for q in e) < .25:
        return
    s = [np.array(c.cam(q)) for q in e]
    n = s[2] - s[1]
    k = np.linalg.norm(n)
    if k < 1e-3:
        n, k = np.array([0, 1.0]), 1.0
    n = np.array([-n[1], n[0]]) / k
    r = [w / 2 * c.cam.scale(q) for q in e]
    if max(r) < .8:
        return
    q = lambda a_, b_, f: [s[a_] + n * r[a_] * f, s[b_] + n * r[b_] * f, s[b_] - n * r[b_] * f, s[a_] - n * r[a_] * f]
    lw = max(1.5, min(9, max(r) * .16))
    L.c.drawPath(poly(q(0, 3, .14)), stroke(INK, lw, a))
    L.c.drawPath(poly(q(0, 3, .14)), fill(cols[2], a))
    L.c.drawPath(poly(q(1, 2, 1)), stroke(INK, lw * 1.6, a))
    L.c.drawPath(poly(q(1, 2, 1)), fill(cols[0], a))
    L.c.drawPath(poly([s[1] + n * r[1] * .25, s[2] + n * r[2] * .25, s[2] + n * r[2], s[1] + n * r[1]]), fill(cols[1], a))
    L.c.drawPath(poly([s[1] - n * r[1] * .98, s[2] - n * r[2] * .98, s[2] - n * r[2] * .74, s[1] - n * r[1] * .74]), fill(cols[2], a))


GREEN = ('4aff8a', '14a050', 'e0ffd8')


def ribbon(L, c, pts, w, cols):
    """A smoke or light trail through world points, thin at its old end (pts[0])."""
    s = [(np.array(c.cam(p)), c.cam.scale(p)) for p in pts if c.cam.z(p) > .2]
    if len(s) < 3:
        return
    P, Q = [], []
    for i, (q, z) in enumerate(s):
        a, b = s[max(0, i - 1)][0], s[min(len(s) - 1, i + 1)][0]
        n = np.array([-(b - a)[1], (b - a)[0]]) / (np.linalg.norm(b - a) + 1e-6)
        k = w * min(z, 900) * (i / (len(s) - 1)) ** .7
        P.append(q + n * k)
        Q.append(q - n * k)
    for f, h in zip((1.0, .55), cols):
        L.c.drawPath(poly([q + (p - q) * (.5 + f / 2) for p, q in zip(P, Q)] + [q + (p - q) * (.5 - f / 2) for p, q in zip(P, Q)][::-1]), fill(h))
