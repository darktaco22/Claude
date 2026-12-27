"""Drawn effects of the episode, on top of the test film's (comp.py, fxlib.py). All flat shapes, on twos unless a frame clock is passed."""
import json
import math
import os

import cv2
import numpy as np

import fxlib as X
from fxlib import H, W, Layer, fill, hexc, over, poly, stroke

INK = '17131f'


def _E():
    import ecomp
    return ecomp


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
    g = np.random.default_rng(abs(int(seed)))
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


# ------------------------------------------------------------------ third cut: things that live in the scene's own space, so a moving camera moves past them
def shards3d(c, L, p, n, t, seed=0, v=3.2, up=3.0, size=.10, cols=('c08aa8', '6a3a62'), grav=6.0, near=.35):
    """Chunks thrown out of a world point, t seconds ago. Real parallax: the ones that come at the lens get huge."""
    E = _E()
    g = np.random.default_rng(seed)
    q = []
    for i in range(n):
        a, r, z = g.uniform(0, 6.283), g.uniform(.25, 1) * v, g.uniform(.2, 1) * up
        w = np.array([p[0] + math.cos(a) * r * t, p[1] + math.sin(a) * r * t, p[2] + z * t - .5 * grav * t * t])
        s, k, a0 = size * g.uniform(.4, 1.6), int(g.integers(3, 6)), g.uniform(0, 6) + t * g.uniform(-9, 9)
        rad = [g.uniform(.6, 1.2) for _ in range(k)]
        if w[2] < .02:
            w[2] = .02
        if c.cam.z(w) > near:
            q.append((c.cam.z(w), w, s, k, a0, rad, i))
    for z, w, s, k, a0, rad, i in sorted(q, key=lambda e: -e[0]):
        x, y = c.cam(w)
        r = min(105, c.cam.scale(w) * s)
        if r < 1.5 or not (-r < x < E.W + r and -r < y < E.H + r):
            continue
        P = [(x + math.cos(a0 + j / k * 6.283) * r * rad[j], y + math.sin(a0 + j / k * 6.283) * r * rad[j]) for j in range(k)]
        L.c.drawPath(E.poly(P), E.stroke('17131f', min(7, 2 + r * .06)))
        L.c.drawPath(E.poly(P), E.fill(cols[1]))
        L.c.drawPath(E.poly([P[0], P[1], (x, y)]), E.fill(cols[0]))


def cracks3d(c, L, p, r, u, seed=0, n=9, hot=None):
    """The floor breaks open round a world point: jagged arms with a dark bed and a lit edge, r metres long, u 0..1 grown."""
    E = _E()
    g = np.random.default_rng(seed)
    for i in range(n):
        a = i / n * 6.283 + g.uniform(-.25, .25)
        R, x, y = r * g.uniform(.55, 1.1) * u, p[0], p[1]
        pts, k = [(x, y)], 9
        for j in range(k):
            a += g.uniform(-.42, .42)
            x, y = x + math.cos(a) * R / k, y + math.sin(a) * R / k
            pts.append((x, y))
        up, dn = [], []
        for j, (x, y) in enumerate(pts):
            w = .075 * r ** .5 * (1 - j / k) + .004
            nx, ny = -math.sin(a) * w, math.cos(a) * w
            for q, sg in ((up, 1), (dn, -1)):
                P = (x + nx * sg, y + ny * sg, .01)
                if c.cam.z(P) < .7:                              # a crack at the lens turns into a black rag
                    break
                q.append(c.cam(P))
        if len(up) > 1 and len(dn) > 1:
            pg = up + dn[::-1]
            L.c.drawPath(E.poly(pg), E.stroke(hot or 'e8b0b8', min(5, .02 * c.cam.scale(p) if c.cam.z(p) > .5 else 5), .8))
            L.c.drawPath(E.poly(pg), E.fill('1c0c20'))


def past(c, n):
    """Joints of an earlier drawing of this piece of the shot (None before the cut)."""
    n = c.S.hold(n) if n >= 0 else -1
    if n < c.S.seg(c.n)[1] or n < 0:
        return None
    p = f'{_E().EP}/{_E().LAY}/{c.name}/{n:04d}.json'
    if not os.path.exists(p):
        return None
    return json.load(open(p))['joints']


def edge(c, L, who, cols=('ffffff', 'ff3a50'), k=5, bone='prop', a=.9, wide=1.0):
    """The path of a real edge through the air: the quad strip its [grip, tip] swept in the last k frames."""
    E = _E()
    J = [(i, past(c, c.n - i)) for i in range(k + 1)]
    J = [(i, j[who][bone]) for i, j in J if j and who in j and bone in j[who]]
    J = [(i, b) for i, b in J if c.cam.z(b[0]) > .15 and c.cam.z(b[1]) > .15]
    if len(J) < 2:
        return
    M = []
    N = [np.array(b, float) for _, b in J]
    for q0, ((i, _), (j, _)) in enumerate(zip(J, J[1:])):      # a curve through the drawings (Catmull-Rom), not corners
        p0, p1, p2, p3 = N[max(0, q0 - 1)], N[q0], N[q0 + 1], N[min(len(N) - 1, q0 + 2)]
        for q in range(8):
            u = q / 8
            M.append((i + u * (j - i), .5 * (2 * p1 + (p2 - p0) * u + (2 * p0 - 5 * p1 + 4 * p2 - p3) * u * u + (3 * p1 - p0 - 3 * p2 + p3) * u ** 3)))
    M.append(J[-1])
    for w, h, al in ((1.0, cols[1], a * .75), (.45, cols[0], a)):
        T, B = [], []
        for i, b in M:
            f = .62 * max(0, 1 - i / (k + .5)) ** .8 * w * wide     # the outer part of the blade only: a full strip reads as a card
            t, g = np.array(b[1], float), np.array(b[0], float)
            T.append(c.cam(t))
            B.append(c.cam(t + (g - t) * min(1, f)))
        L.c.drawPath(E.poly(T + B[::-1]), E.fill(h, al))


def aura(c, img, matte=None, cols=(('1f9a4c', .5), ('58e070', .8), ('e8ffd0', 1.0)), height=170, width=40, a=1.0, seed=3):
    """Drawn flame round a fighter, behind them, on twos."""
    m = c.m[..., 1] if matte is None else matte
    q = X.aura(m, c.t * 2, height, width, cols, seed)
    k = q[..., 3:] * (1 - c.chars[..., None]) * a
    return img * (1 - k) + q[..., :3] * k


def clouds(c, L, k=1.0, seed=0, lit='ffe8e0', mid='c86a90', ink='4a1a48', n=7, ang=90, sp=70, side=True):
    """Clouds torn past the lens (screen space, on ones)."""
    E = _E()
    g = np.random.default_rng(seed)
    dx, dy = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    for i in range(n):
        r = g.uniform(60, 190) * k
        s = sp * (r / 110)
        q = (g.uniform(0, 1) * 2400 + c.n * s) % 2400 - 600
        o = g.uniform(-1, 1)
        o = math.copysign(.55 + abs(o) * .5, o) if side else o
        x, y = E.W / 2 + dx * (q - 600) - dy * o * 960, E.H / 2 + dy * (q - 600) + dx * o * 700
        E.smoke(L.c, [(x + j * r * .7 * (1 if j % 2 else -1) * .8, y + (j % 3) * r * .30, r * (1 - j * .13)) for j in range(4)], lit=lit, mid=mid, ink=ink)


def fringe(img, px):
    """Colours come apart for a frame on a big hit."""
    if px < 1:
        return img
    px = int(px)
    out = img.copy()
    out[:, px:, 0] = img[:, :-px, 0]
    out[:, :-px, 2] = img[:, px:, 2]
    return out
