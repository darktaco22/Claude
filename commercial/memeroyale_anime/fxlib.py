"""Hand-drawn effects: speed lines, sparks, cel smoke, aura flames, lightning, lettering. Skia canvases in 1920 x 1080 film pixels."""
import math
import os

import cv2
import numpy as np
import skia
HERE = os.path.dirname(os.path.abspath(__file__))
W, H = 1920, 1080
ANTON = skia.Typeface.MakeFromFile(HERE + '/../memeroyale_song/video/fonts/Anton-Regular.ttf')
JP = skia.FontMgr().matchFamilyStyle('Noto Sans CJK JP', skia.FontStyle(900, 5, skia.FontStyle.kUpright_Slant))
SERIF = skia.FontMgr().matchFamilyStyle('Noto Serif CJK JP', skia.FontStyle(900, 5, skia.FontStyle.kUpright_Slant))


def col(h, a=1.0):
    return skia.Color(int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), int(255 * a))


def hexc(h):
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], np.float32) / 255


def fill(h, a=1.0):
    return skia.Paint(AntiAlias=True, Color=col(h, a))


def stroke(h, w, a=1.0):
    return skia.Paint(AntiAlias=True, Color=col(h, a), Style=skia.Paint.kStroke_Style, StrokeWidth=w, StrokeCap=skia.Paint.kRound_Cap, StrokeJoin=skia.Paint.kRound_Join)


class Layer:
    def __init__(self):
        self.s = skia.Surface(W, H)
        self.c = self.s.getCanvas()
        self.c.clear(0)

    def arr(self):
        """Premultiplied float RGBA."""
        return np.asarray(self.s.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType, alphaType=skia.kPremul_AlphaType) if False else
                          self.s.toarray(colorType=skia.kRGBA_8888_ColorType)).astype(np.float32) / 255


def over(img, lay, matte=None):
    """Lay a drawn layer over the picture; matte (0..1) holds it back (e.g. behind a character)."""
    a = lay.arr() if isinstance(lay, Layer) else lay
    al = a[..., 3:4]
    if matte is not None:
        al = al * (1 - matte[..., None])
    return img * (1 - al) + a[..., :3] * al


def poly(pts):
    p = skia.Path()
    p.addPoly([skia.Point(float(x), float(y)) for x, y in pts], True)
    return p


def text(c, s, x, y, size, h, out=None, ow=0, face='en', skew=0.0, a=1.0, space=0.0, out2=None, ow2=0, align='c'):
    """Lettering, centred on x, baseline y; up to two outlines."""
    f = skia.Font(dict(en=ANTON, jp=JP, serif=SERIF)[face], size)
    f.setSkewX(-skew)
    ws = [f.measureText(ch) + space for ch in s]
    tot = sum(ws) - space
    x0 = x - tot / 2 if align == 'c' else (x if align == 'l' else x - tot)
    for hh, w in ((out2, ow2), (out, ow), (h, 0)):
        if not hh:
            continue
        xx = x0
        for ch, w_ in zip(s, ws):
            c.drawString(ch, xx, y, f, stroke(hh, w, a) if w else fill(hh, a))
            xx += w_
    return tot


def text_w(s, face='en'):
    """Width of a word at size 1."""
    return skia.Font(dict(en=ANTON, jp=JP, serif=SERIF)[face], 100).measureText(s) / 100


def focus(c, cx, cy, seed, h='17131f', n=90, r0=520, jitter=170, width=1.0, a=1.0, ry=.72):
    """Focus lines: ink wedges from the frame edge toward a clear oval round (cx, cy)."""
    g = np.random.default_rng(seed)
    for i in range(n):
        t = (i + g.uniform(-.4, .4)) / n * 2 * math.pi
        w = g.uniform(.004, .022) * width
        r = r0 + g.uniform(0, jitter) * (1 if g.random() < .7 else 2.2)
        x, y = math.cos(t), math.sin(t)
        c.drawPath(poly([(cx + x * r, cy + y * r * ry), (cx + math.cos(t - w) * 2400, cy + math.sin(t - w) * 2400), (cx + math.cos(t + w) * 2400, cy + math.sin(t + w) * 2400)]), fill(h, a))


def streaks(c, seed, cols, n=60, ang=0.0, y0=0, y1=H, thick=(2, 26), length=(500, 2200), a=1.0):
    """Parallel speed lines with pointed ends."""
    g = np.random.default_rng(seed)
    c.save()
    c.rotate(ang, W / 2, H / 2)
    for i in range(n):
        y, L, x, t = g.uniform(y0 - 100, y1 + 100), g.uniform(*length), g.uniform(-500, W + 300), g.uniform(*thick) * g.uniform(.3, 1)
        c.drawPath(poly([(x - L / 2, y), (x, y - t / 2), (x + L / 2, y), (x, y + t / 2)]), fill(cols[int(g.integers(len(cols)))], a))
    c.restore()


def burst(c, x, y, r, seed, cols=('e8433f', 'ffc93c', 'ffffff'), n=13, sq=1.0, rot=0.0):
    """Impact star, layered from the outside in."""
    for k, h in enumerate(cols):
        g = np.random.default_rng(seed)
        q = []
        rr = r * (1 - .27 * k)
        for i in range(n * 2):
            t = rot + i / (2 * n) * 2 * math.pi + g.uniform(-.06, .06)
            R = rr * (g.uniform(.75, 1.25) if i % 2 == 0 else g.uniform(.34, .46))
            q.append((x + math.cos(t) * R, y + math.sin(t) * R * sq))
        if k == 0:
            c.drawPath(poly(q), stroke('17131f', 9))
        c.drawPath(poly(q), fill(h))


def ring(c, x, y, r, w, h='ffffff', a=1.0, sq=1.0, seed=0):
    """Shock ring with an uneven brush width."""
    g = np.random.default_rng(seed)
    ph = g.uniform(0, 6.28)
    out, inn = [], []
    for i in range(73):
        t = i / 72 * 2 * math.pi
        ww = w * (.55 + .45 * math.sin(2 * t + ph))
        out.append((x + math.cos(t) * (r + ww), y + math.sin(t) * (r + ww) * sq))
        inn.append((x + math.cos(t) * (r - ww), y + math.sin(t) * (r - ww) * sq))
    p = poly(out)
    q = poly(inn)
    p.addPath(q)
    p.setFillType(skia.PathFillType.kEvenOdd)
    c.drawPath(p, fill(h, a))


def smoke(c, puffs, lit='fff0dc', mid='e3b9c0', ink='4a3560', lw=4, side=(.35, -.5)):
    """Cel smoke from (x, y, r) puffs. Each puff is a cauliflower: a core with a crown of smaller lobes, one ink line round the
    whole mass, a flat shadow colour, lit caps on the lobes and a few ink curls inside."""
    lobes, curls = [], []
    for i, (x, y, r) in enumerate(puffs):
        if r <= 3:
            continue
        g = np.random.default_rng(900 + i)
        lobes.append((x, y, r * .74))
        nb = 7 + int(min(6, r / 45))
        a0 = g.uniform(0, 6.283)
        for k in range(nb):
            a = a0 + k / nb * 6.283 + g.uniform(-.2, .2)
            q = r * g.uniform(.27, .43)
            lobes.append((x + math.cos(a) * r * .70, y + math.sin(a) * r * .64, q))
            if k == 2 and r > 34 and i % 2 == 0:
                curls.append((x + math.cos(a) * r * .34, y + math.sin(a) * r * .32, r * g.uniform(.20, .30), a))
    for x, y, r in lobes:
        c.drawCircle(x, y, r + lw, fill(ink))
    for x, y, r in lobes:
        c.drawCircle(x, y, r, fill(mid))
    for x, y, r in sorted(lobes, key=lambda q: q[1]):       # caps, far lobes first, each cutting into the one behind
        c.save()
        c.clipPath(skia.Path().addCircle(x, y, r), skia.ClipOp.kIntersect, True)
        c.drawCircle(x, y, r, fill(mid))
        c.drawCircle(x + side[0] * r * .42, y + side[1] * r * .60, r * .93, fill(lit))
        c.restore()
    for x, y, r, a in curls:
        p = skia.Path()
        p.addArc(skia.Rect.MakeLTRB(x - r, y - r, x + r, y + r), math.degrees(a) - 70, 150)
        c.drawPath(p, stroke(ink, max(2, lw * .7), .55))


def dust(seed, x, y, spread, size, u, n=12, dirx=0.0, rise=1.0):
    """Puffs at age u (0..1): they swell, drift, then shrink away. Small at the edges, tall in the middle."""
    g = np.random.default_rng(seed)
    out = []
    for i in range(int(n * 1.7)):
        a, s = g.uniform(-1, 1), g.uniform(.28, .92)
        k = 1 - (1 - u) ** 2.5
        px = x + a * spread * k + dirx * k * g.uniform(.3, 1.2)
        py = y - g.uniform(0, 1) * size * k * rise * 1.9 * (1 - .75 * abs(a)) - size * .1
        r = size * s * (1.12 - .5 * abs(a)) * min(1, u * 5 + .25) * (1 - ease_((u - .45 - .1 * s) / .5))
        out.append((px, py, r))
    return sorted(out, key=lambda q: q[1])


def ease_(u):
    u = min(1, max(0, u))
    return u * u * (3 - 2 * u)


def sparks(c, x, y, seed, u, n=14, r=300, h='ffe9a0', w=9, grav=120):
    g = np.random.default_rng(seed)
    for i in range(n):
        t, v = g.uniform(0, 6.283), g.uniform(.4, 1) * r
        k0, k1 = 1 - (1 - u) ** 2.5, 1 - (1 - max(0, u - .16)) ** 2.5
        p0 = (x + math.cos(t) * v * k0, y + math.sin(t) * v * k0 + grav * u * u)
        p1 = (x + math.cos(t) * v * k1, y + math.sin(t) * v * k1 + grav * u * u * .8)
        nx, ny = -math.sin(t), math.cos(t)
        ww = w * (1 - u)
        if ww > .5:
            c.drawPath(poly([p0, (p1[0] + nx * ww, p1[1] + ny * ww), (p1[0] * 1.2 - p0[0] * .2, p1[1] * 1.2 - p0[1] * .2), (p1[0] - nx * ww, p1[1] - ny * ww)]), fill(h))


def bolt(c, a, b, seed, w=10, h='c8ffb0', core='ffffff', depth=5, jag=.18):
    g = np.random.default_rng(seed)
    p = [np.array(a, float), np.array(b, float)]
    for _ in range(depth):
        q = [p[0]]
        for u, v in zip(p[:-1], p[1:]):
            d = v - u
            q += [(u + v) / 2 + np.array([-d[1], d[0]]) * g.uniform(-jag, jag), v]
        p = q
    path = skia.Path()
    path.addPoly([skia.Point(*map(float, x)) for x in p], False)
    c.drawPath(path, stroke(h, w))
    c.drawPath(path, stroke(core, w * .4))


_noise = {}


def noise(seed, cell):
    if (seed, cell) not in _noise:
        g = np.random.default_rng(seed)
        q = g.random((int(1400 / cell) + 4, int(W / cell) + 4)).astype(np.float32)
        q = np.concatenate([q, q], 0)
        _noise[(seed, cell)] = cv2.resize(q, (W, int(q.shape[0] * cell)), interpolation=cv2.INTER_CUBIC)
    return _noise[(seed, cell)]


def aura(matte, n, height=170, width=46, cols=(('1f9a4c', .55), ('58e070', .85), ('d8ffb8', 1.0)), seed=3, speed=26):
    """Flame aura licking up round a matte: distance field stretched upward and torn by scrolling noise, cut into flat bands."""
    m = (matte > .4).astype(np.uint8)
    s = 4
    ms = cv2.resize(m, (W // s, H // s), interpolation=cv2.INTER_AREA)
    d = cv2.distanceTransform(1 - ms, cv2.DIST_L2, 5) * s
    # reach upward: the nearest body pixel below counts at a fraction of its distance
    f = np.exp(-d / width)
    up = f.copy()
    step = 2
    for k in range(1, int(height / (step * s)) + 1):
        sh = np.zeros_like(f)
        sh[:-k * step] = f[k * step:]
        up = np.maximum(up, sh * (1 - k * step * s / height) ** .8)
    up = cv2.resize(up, (W, H), interpolation=cv2.INTER_CUBIC)
    nz = noise(seed, 120)
    o = int(n * speed) % (nz.shape[0] // 2)
    n1 = nz[o:o + H]
    nz2 = noise(seed + 1, 46)
    o2 = int(n * speed * 1.5) % (nz2.shape[0] // 2)
    q = up * (.45 + .75 * n1 + .35 * nz2[o2:o2 + H])
    out = np.zeros((H, W, 4), np.float32)
    for (h, a), th in zip(cols, (.30, .48, .72)):
        k = np.clip((q - th) * 28, 0, 1)[..., None] * a
        out[..., :3] = out[..., :3] * (1 - k) + hexc(h) * k
        out[..., 3:] = out[..., 3:] * (1 - k) + k
    out[..., :3] = np.where(out[..., 3:] > 1e-4, out[..., :3] / np.maximum(out[..., 3:], 1e-4), 0)
    return out


def bloom(img, th=.86, amt=.5, r=26, tint=None):
    """Soft glow of the brightest paint."""
    b = np.clip(img - th, 0, 1) / (1 - th)
    s = cv2.resize(b, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
    s = cv2.GaussianBlur(s, (0, 0), r / 4) + .6 * cv2.GaussianBlur(s, (0, 0), r)
    s = cv2.resize(s, (W, H), interpolation=cv2.INTER_LINEAR)
    if tint is not None:
        s = s * np.asarray(tint, np.float32)
    return 1 - (1 - np.clip(img, 0, 1)) * (1 - np.clip(s * amt, 0, 1))


class Cam:
    """World -> film pixels for a rendered frame's camera."""

    def __init__(self, J):
        self.M, self.loc, self.lens = np.array(J['M']), np.array(J['loc']), J['lens']

    def __call__(self, p):
        v = (np.asarray(p, float) - self.loc) @ self.M
        z = max(-v[2], 1e-3)
        k = self.lens / 36 * W / z
        return W / 2 + v[0] * k, H / 2 - v[1] * k

    def scale(self, p):
        """Pixels per metre at a world point."""
        v = (np.asarray(p, float) - self.loc) @ self.M
        return self.lens / 36 * W / max(-v[2], 1e-3)


def warp(tex, cam, corners, soft=True):
    """A drawn RGBA float texture laid on a world-space quad (corners: top-left, top-right, bottom-right, bottom-left)."""
    h, w = tex.shape[:2]
    dst = np.float32([cam(c) for c in corners])
    M = cv2.getPerspectiveTransform(np.float32([[0, 0], [w, 0], [w, h], [0, h]]), dst)
    return cv2.warpPerspective(tex, M, (W, H), flags=cv2.INTER_AREA if soft else cv2.INTER_LINEAR)
