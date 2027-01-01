"""The picture changes hands: for a few frames a whole shot is drawn in another style. apply(im, a, r, dict(kind=.., k=0..1, at=(x, y), figure=True), f).
k: how much of the picture the style holds (1 all; in between a torn circle round `at` that opens or closes). im 0..1 RGB, a = matte of the figures, r = develop()'s result."""
import cv2
import numpy as np
import skia
import ink as I
from ink import hexc


def ss(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def lum(im):
    return im @ np.array((.30, .59, .11), np.float32)


def paper(H, W, seed=1, c='f4ead6', amp=.05):
    g = np.random.default_rng(seed)
    n = sum(cv2.resize(g.normal(size=(H // q + 2, W // q + 2)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC) * w for q, w in ((2, .4), (9, .35), (60, .5)))
    return np.clip(hexc(c) + (n * amp)[..., None], 0, 1).astype(np.float32)


def edges(im, r, S, w=1.0):
    """The drawing underneath: where depth, surface or paint breaks."""
    d = r['d']
    z = np.log(np.clip(d['z'], .1, 300)).astype(np.float32)
    g = lambda v: np.hypot(cv2.Sobel(v, cv2.CV_32F, 1, 0), cv2.Sobel(v, cv2.CV_32F, 0, 1))
    e = np.clip(g(cv2.GaussianBlur(z, (0, 0), .8 * S)) * 1.2, 0, 1)
    for i in range(3):
        e = np.maximum(e, np.clip(g(cv2.GaussianBlur(d['n'][..., i].astype(np.float32), (0, 0), 1.0 * S)) * .32 - .1, 0, 1))
    b = lum(cv2.bilateralFilter(im.astype(np.float32), 0, .12, 3 * S))
    e = np.maximum(e, np.clip(g(b) * 1.5 - .22, 0, 1) * .8)
    return cv2.GaussianBlur(cv2.dilate(e, np.ones((3, 3))) if w > 1 else e, (0, 0), .7 * S)


def wob(im, f, S, amp=2.2):
    """A hand that is never quite still: a new wobble every third frame."""
    H, W = im.shape[:2]
    g = np.random.default_rng(f // 3 + 40)
    u, v = (cv2.resize(g.normal(size=(H // 90 + 2, W // 90 + 2)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC) * amp * S for _ in (0, 1))
    Y, X = np.mgrid[0:H, 0:W].astype(np.float32)
    return cv2.remap(im.astype(np.float32), X + u, Y + v, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)


def water(im, a, r, f, S, k):
    """Watercolour: pools of wet colour with dark rims, granulation, paper left white, pencil on top, drips."""
    H, W = im.shape[:2]
    s = cv2.resize(im, (W // 4, H // 4), interpolation=cv2.INTER_AREA).astype(np.float32)
    q = cv2.pyrMeanShiftFiltering((np.clip(s, 0, 1) * 255).astype(np.uint8), 14, 34).astype(np.float32) / 255
    q = cv2.resize(cv2.GaussianBlur(q, (0, 0), 1.6), (W, H), interpolation=cv2.INTER_CUBIC)
    q = wob(q, f // 6, S, 9)
    g = q.mean(-1, keepdims=True)
    q = np.clip(g + (q - g) * 1.35, 0, 1) ** .62
    rim = np.clip(cv2.GaussianBlur(np.abs(cv2.Laplacian(lum(q).astype(np.float32), cv2.CV_32F, ksize=5)), (0, 0), 2.2 * S) * 1.4, 0, .30)
    n = cv2.resize(np.random.default_rng(3).normal(size=(H // 5, W // 5)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC)
    big = cv2.resize(np.random.default_rng(f // 8).normal(size=(6, 10)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC)
    Y, X = np.mgrid[-1:1:H * 1j, -1:1:W * 1j].astype(np.float32)
    edge = ss(1.10, .80, np.maximum(np.abs(X), np.abs(Y)) + .07 * big)[..., None]                 # the wash stops before the edge of the sheet
    col = q * (1 - rim[..., None]) * (1 + .035 * n[..., None] + .05 * big[..., None])
    p = paper(H, W)
    o = p * (1 - edge) + p * np.clip(col, 0, 1.0) * edge
    o = np.clip(o * 1.05, 0, 1)
    e = edges(im, r, S)
    return o * (1 - e[..., None] * .62) + hexc('3a2f5a') * e[..., None] * .62


def sketch(im, a, r, f, S, k, pap='f6efe0', pen='2a2440', tone=True):
    """Pencil on paper: the scene is only a drawing, the figure keeps its colour."""
    H, W = im.shape[:2]
    e = np.maximum(edges(wob(im, f, S), r, S, 2), .55 * np.roll(edges(im, r, S), (int(2 * S), int(-2 * S)), (0, 1)))
    o = paper(H, W, 2, pap)
    g = lum(cv2.GaussianBlur(im.astype(np.float32), (0, 0), 3 * S))
    if tone:
        Y, X = np.mgrid[0:H, 0:W].astype(np.float32)
        for lv, an in ((.42, .7), (.26, -.9)):
            u = (X * np.cos(an) + Y * np.sin(an)) / (7.5 * S) + .5 * np.sin(Y / (60 * S) + f // 3)
            h = np.clip((.34 - np.abs(u - np.round(u))) * 6, 0, 1) * ss(lv, lv - .16, g)
            o = o * (1 - h[..., None] * .42) + hexc(pen) * h[..., None] * .42
    return o * (1 - e[..., None] * .92) + hexc(pen) * e[..., None] * .92


def blueprint(im, a, r, f, S, k):
    H, W = im.shape[:2]
    o = paper(H, W, 4, '123f9a', .025)
    Y, X = np.mgrid[0:H, 0:W].astype(np.float32)
    for st, w, al in ((40 * S, 1.0 * S, .10), (200 * S, 1.6 * S, .20)):
        ln = np.maximum(np.clip(w - np.abs((X % st) - st / 2), 0, 1), np.clip(w - np.abs((Y % st) - st / 2), 0, 1))
        o = o + (ln * al)[..., None]
    e = edges(im, r, S, 2)
    o = o * (1 - .25 * ss(.5, .2, lum(im))[..., None])
    return np.clip(o * (1 - e[..., None]) + hexc('eaf6ff') * e[..., None], 0, 1)


def news(im, a, r, f, S, k, cols=('1b1620', 'efe6d2'), spot='ff4a2a'):
    """Newsprint: coarse dots of one black, one spot colour that missed its mark."""
    H, W = im.shape[:2]
    g = lum(cv2.GaussianBlur(im.astype(np.float32), (0, 0), 2.2 * S))
    lo, hi = np.percentile(g, (3, 92))
    g = np.clip((g - lo) / (hi - lo + 1e-5), 0, 1) ** .62 * .9 + .1
    d = I.dots(1 - g, 11 * S, 22)
    o = paper(H, W, 5, cols[1], .03)
    t = np.clip((im[..., 0] - np.maximum(im[..., 1], im[..., 2])) * 3.2, 0, 1)
    t = np.roll(t, (int(3 * S), int(7 * S)), (0, 1))[..., None]
    o = o * (1 - t) + o * hexc(spot) * t
    o = o * (1 - d[..., None] * .93) + hexc(cols[0]) * d[..., None] * .93
    e = edges(im, r, S, 2)[..., None]
    return o * (1 - e * .8) + hexc(cols[0]) * e * .8


def sumi(im, a, r, f, S, k, red='d8261c'):
    """Brush ink: wet black, dry brush, white paper; only red stays."""
    H, W = im.shape[:2]
    g = lum(cv2.GaussianBlur(im.astype(np.float32), (0, 0), 5 * S))
    n = cv2.resize(np.random.default_rng(f // 6).normal(size=(H // 3, W // 46)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC)
    m = np.median(g)
    t = ss(.04, -.06, g - m * .78 + n * .045)
    half = ss(.10, -.04, g - m + n * .09) * .35
    o = paper(H, W, 6, 'f3ecdd')
    ik = np.clip(np.maximum(t, half), 0, 1)[..., None]
    o = o * (1 - ik) + hexc('100a10') * ik
    v = cv2.GaussianBlur((im[..., 0] - np.maximum(im[..., 1], im[..., 2])).astype(np.float32), (0, 0), 2 * S)
    lo = max(.16, float(np.percentile(v, 84)))                     # where everything is red only the reddest stays
    rd = ss(lo, lo + .10, v)[..., None] * (1 - t[..., None] * .8)
    o = o * (1 - rd) + hexc(red) * rd
    e = edges(im, r, S, 2)[..., None]
    return o * (1 - e * .8) + hexc('100a10') * e * .8


def pixel(im, a, r, f, S, k, n=9):
    """8-bit: big squares, few colours, an ordered dither."""
    H, W = im.shape[:2]
    p = max(2, int(n * S))
    s = cv2.resize(im.astype(np.float32), (W // p, H // p), interpolation=cv2.INTER_AREA)
    g = s.mean(-1, keepdims=True)
    s = np.clip(g + (s - g) * 1.5, 0, 1)
    b = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]], np.float32) / 16 - .47
    b = np.tile(b, (s.shape[0] // 4 + 1, s.shape[1] // 4 + 1))[:s.shape[0], :s.shape[1], None]
    s = np.clip(np.round(s * 5 + b * .8) / 5, 0, 1)
    o = cv2.resize(s, (W, H), interpolation=cv2.INTER_NEAREST)
    y = (np.arange(H) % p < max(1, p // 6))[:, None, None]
    return o * (1 - .22 * y)


def pop(im, a, r, f, S, k, cols=('ffe14a', 'ff2f6e', '120a30')):
    """A splash page behind the figure: one flat colour, a burst, giant dots."""
    H, W = im.shape[:2]
    Y, X = np.mgrid[0:H, 0:W].astype(np.float32)
    z = np.clip(r['d']['z'], 0, 400).astype(np.float32)              # what is in front of the figure comes with it
    zf = cv2.dilate(np.where(a, z, 0).astype(np.float32), np.ones((31, 31)))
    a = a | ((zf > 0) & (z < zf * 1.0) & (r['d'].get('id', np.zeros_like(z)) != 20))
    ys, xs = np.nonzero(a)
    c = (xs.mean(), ys.mean()) if len(xs) else (W / 2, H / 2)
    an = np.arctan2(Y - c[1], X - c[0]) + f // 2 * .11
    d = np.hypot(X - c[0], Y - c[1]) / H
    ray = (np.sin(an * 11) > 0) * ss(.16, .22, d)
    o = np.zeros((H, W, 3), np.float32) + hexc(cols[0])
    o = o * (1 - ray[..., None]) + np.clip(hexc(cols[0]) * .5 + .5, 0, 1) * ray[..., None]
    dt = I.dots(np.clip((d - .25) * 1.15, 0, .95), 26 * S, 30)
    o = o * (1 - dt[..., None]) + hexc(cols[1]) * dt[..., None]
    m = a.astype(np.float32)
    w = np.clip(cv2.GaussianBlur(cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * int(9 * S) + 1,) * 2)), (0, 0), 1.0 * S), 0, 1)[..., None]
    sh = np.roll(w, (int(12 * S), int(14 * S)), (0, 1))
    o = o * (1 - sh) + hexc(cols[2]) * sh
    o = o * (1 - w) + w
    m = cv2.GaussianBlur(m, (0, 0), .9 * S)[..., None]
    return o * (1 - m) + im * m


def wood(im, a, r, f, S, k, cols=('1a0a1e', 'c2401e', 'ffc24a', 'fff0c0')):
    """Woodcut in four inks: carved lines that swell with the light."""
    H, W = im.shape[:2]
    g = lum(cv2.GaussianBlur(im.astype(np.float32), (0, 0), 3 * S))
    g = np.clip((g - g.min()) / (np.percentile(g, 97) - g.min() + 1e-5), 0, 1)
    gx, gy = cv2.Sobel(cv2.GaussianBlur(g, (0, 0), 22 * S), cv2.CV_32F, 1, 0), cv2.Sobel(cv2.GaussianBlur(g, (0, 0), 22 * S), cv2.CV_32F, 0, 1)
    Y, X = np.mgrid[0:H, 0:W].astype(np.float32)
    u = (Y + 46 * S * g * 2 + 7 * S * np.sin(X / (70 * S))) / (9 * S)
    l = np.abs(u - np.round(u)) * 2
    lv = g * 3
    o = np.zeros((H, W, 3), np.float32) + hexc(cols[0])
    for i in (1, 2, 3):
        m = np.clip((np.clip(lv - (i - 1), 0, 1) * 1.15 - l) * 5, 0, 1)[..., None]
        o = o * (1 - m) + hexc(cols[i]) * m
    e = edges(im, r, S, 2)[..., None]
    return o * (1 - e) + hexc(cols[0]) * e


KIND = dict(water=water, sketch=sketch, blueprint=blueprint, news=news, sumi=sumi, pixel=pixel, pop=pop, wood=wood)
WHOLE = ('pop', 'pixel', 'water', 'sumi', 'news', 'wood')                   # the figure is drawn in the same hand; in the others it keeps its own colours


def torn(H, W, at, k, f):
    """A hole with a torn edge: 0..1 mask of the style; k 0 nothing, 1 everything."""
    if k >= 1:
        return np.ones((H, W, 1), np.float32)
    Y, X = np.mgrid[0:H, 0:W].astype(np.float32)
    x, y = X / H - at[0] * W / H, Y / H - at[1]
    g = np.random.default_rng(f // 2)
    an, d = np.arctan2(y, x), np.hypot(x, y)
    n = sum(g.uniform(.3, 1) * np.sin(an * q + g.uniform(0, 6.28)) for q in (3, 5, 8, 13, 21)) * .035
    R = max(np.hypot(max(at[0], 1 - at[0]) * W / H, max(at[1], 1 - at[1])), .1) * 1.1
    return np.clip((k * R * (1 + n) - d) * H / 2.5, 0, 1)[..., None].astype(np.float32)


def apply(im, a, r, q, f):
    H, W = im.shape[:2]
    S, k = H / 1006, float(q.get('k', 1))
    if k <= 0:
        return im
    o = KIND[q['kind']](im.astype(np.float32), a, r, f, S, k, **q.get('kw', {}))
    if q.get('figure', q['kind'] not in WHOLE) and a.any():
        m = np.abs(r['d']['id'] - q['only'] - .15) < .3 if q.get('only') else a | (r['d']['id'] == 27) if q.get('lights') else a
        m = cv2.GaussianBlur(m.astype(np.float32), (0, 0), .9 * S)[..., None]
        o = o * (1 - m) + im * m
    t = torn(H, W, q.get('at', (.5, .5)), k, f) if 'clear' not in q else 1 - torn(H, W, q.get('at', (.5, .5)), q['clear'], f) * (q['clear'] > 0)       # clear: our paint runs OUT of the point
    rim = np.clip(cv2.dilate(t[..., 0], np.ones((int(9 * S) | 1,) * 2)) - t[..., 0], 0, 1)[..., None] if k < 1 or 0 < q.get('clear', 0) < 1 else 0
    o = im * (1 - t) + o * t
    return np.clip(o * (1 - rim) + rim * hexc(q.get('rim', 'ffffff')), 0, 1)


def echo(im, a, bg, q, f):
    """Where he has just been: flat silhouettes of him in clean colours, one behind the other. q: v=(x, y) way back in heights a step, cols, n."""
    H, W = im.shape[:2]
    if not a.any():
        return im
    m0 = a.astype(np.float32)
    o = im
    C = q.get('cols', ('37e0ff', 'ff2f8e', 'ffe14a'))
    for i in range(len(C), 0, -1):
        M = np.float32([[1, 0, q['v'][0] * i * H], [0, 1, q['v'][1] * i * H]])
        m = cv2.warpAffine(m0, M, (W, H)) * (1 - m0)
        dt = I.dots(np.full((H, W), .25 + .5 * (1 - i / (len(C) + 1)), np.float32), 8 * H / 1006, 30)
        m = (m * np.clip(dt + .35, 0, 1) * q.get('k', .9))[..., None]
        o = o * (1 - m) + hexc(C[i - 1]) * m
    return o


def panels(im, a, q, f):
    """A comic page for a moment: the picture is cut into slanted frames, each with its own look at it. q: L=[(points 0..1, (cx, cy, zoom), style or None)], k = how far they have come in."""
    H, W = im.shape[:2]
    S = H / 1006
    o = np.zeros((H, W, 3), np.float32) + hexc(q.get('gut', 'ffffff'))
    k = q.get('k', 1)
    for i, (P, (cx, cy, z), st) in enumerate(q['L']):
        u = ss(0, 1, np.clip(k * (len(q['L']) * .35 + 1) - i * .35, 0, 1))
        if u <= 0:
            continue
        Pp = np.array(P, np.float32) * (W, H)
        c = Pp.mean(0)
        M = np.float32([[z, 0, c[0] - cx * W * z], [0, z, c[1] - cy * H * z]])
        v = cv2.warpAffine(im.astype(np.float32), M, (W, H), borderMode=cv2.BORDER_REFLECT, flags=cv2.INTER_CUBIC)
        if st:
            g = lum(v)
            v = hexc(st[0]) * (1 - np.clip((g - .2) * 2.2, 0, 1))[..., None] + hexc(st[1]) * np.clip((g - .2) * 2.2, 0, 1)[..., None]
        off = np.array(((-1) ** i * 1.1, 0)) * W * (1 - u)
        m = np.zeros((H * 2, W * 2), np.uint8)
        cv2.fillPoly(m, [np.int32((Pp + off) * 2)], 255, lineType=cv2.LINE_AA)
        m = (cv2.resize(m, (W, H), interpolation=cv2.INTER_AREA).astype(np.float32) / 255)[..., None]
        v = np.roll(v, int(off[0]), 1)
        o = o * (1 - m) + v * m
        ln = np.zeros((H, W), np.uint8)
        cv2.polylines(ln, [np.int32((Pp + off) * 8)], True, 255, max(2, int(6 * S)), cv2.LINE_AA, 3)
        o = o * (1 - ln[..., None] / 255.)
    return o


def energy(im, P, f, S, cols=('120a30', 'ffffff')):
    """Crackle: round black dots that boil out of a light. P: [(x, y, radius in heights)]."""
    H, W = im.shape[:2]
    m = np.zeros((H * 2, W * 2), np.uint8)
    for j, (x, y, R) in enumerate(P):
        g = np.random.default_rng(f // 2 * 31 + j)
        for _ in range(46):
            an, d = g.uniform(0, 6.283), R * H * g.uniform(.55, 1.25)
            z = R * H * .20 * (1.3 - d / (R * H)) * g.uniform(.5, 1.5)
            if z > 1:
                cv2.circle(m, (int((x * W + np.cos(an) * d) * 2), int((y * H + np.sin(an) * d * .9) * 2)), int(z * 2), 255, -1, cv2.LINE_AA)
    m = (cv2.resize(m, (W, H), interpolation=cv2.INTER_AREA).astype(np.float32) / 255)[..., None]
    w = np.clip(cv2.GaussianBlur(cv2.dilate(m[..., 0], np.ones((int(5 * S) | 1,) * 2)), (0, 0), S), 0, 1)[..., None]
    o = im * (1 - w * .9) + hexc(cols[1]) * w * .9
    return o * (1 - m) + hexc(cols[0]) * m
