"""The hand: Grease Pencil strokes -> brush ink, data layers -> printed comic colour. Everything in picture pixels; S = size of the drawing relative to 1600 px.
plate(path, look, seed) -> dict(col, a, ink, tone): flat colour, character matte, ink coverage, tone for the dots (the dots are printed later, on the page)."""
import json
import os
import sys

import cv2
_gauss = cv2.GaussianBlur


def _quick(im, k, sigmaX=0, sigmaY=0, **kw):
    """Wide blurs are worked out on a smaller picture: nobody can tell, and half of the painter's time is gone."""
    sx, sy = sigmaX, sigmaY or sigmaX
    qx, qy = max(1, min(8, int(sx / 2.5))), max(1, min(8, int(sy / 2.5)))
    if tuple(k) != (0, 0) or qx * qy < 3 or im.dtype.name != 'float32' or kw:
        return _gauss(im, k, sigmaX=sigmaX, sigmaY=sigmaY, **kw)
    h, w = im.shape[:2]
    t = cv2.resize(im, (-(-w // qx), -(-h // qy)), interpolation=cv2.INTER_AREA)
    f = lambda s, q: max(.3, (s * s - q * q / 6) ** .5 / q)                          # the two resizings blur a little themselves
    return cv2.resize(_gauss(t, (0, 0), sigmaX=f(sx, qx), sigmaY=f(sy, qy)), (w, h), interpolation=cv2.INTER_LINEAR)


cv2.GaussianBlur = _quick
import math

import numpy as np
import skia
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE + '/../memeroyale_anime')
from cel import hexc, load, srgb  # noqa: E402


def resample(p, d):
    s = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]
    n = max(2, int(s[-1] / d) + 1)
    u = np.linspace(0, s[-1], n)
    return np.c_[np.interp(u, s, p[:, 0]), np.interp(u, s, p[:, 1])], s[-1]


def smooth(p, k):
    if len(p) < 5 or k < 1:
        return p
    k = min(int(k), (len(p) - 1) // 2)
    q = np.pad(p, ((k, k), (0, 0)), mode='reflect', reflect_type='odd')
    w = np.hanning(2 * k + 3)[1:-1]
    return np.c_[np.convolve(q[:, 0], w / w.sum(), 'valid'), np.convolve(q[:, 1], w / w.sum(), 'valid')]


def join(L, gap=7, ang=.55):
    """Ends that meet and go the same way become one stroke: a hand does not lift the brush every centimetre. (Ends are found through a grid of cells.)"""
    L = sorted((np.asarray(p, float) for p in L), key=len, reverse=True)
    G, free = {}, [True] * len(L)
    cell = lambda q: (int(q[0] // gap), int(q[1] // gap))
    for i, p in enumerate(L):
        G.setdefault(cell(p[0]), []).append((i, 0))
        G.setdefault(cell(p[-1]), []).append((i, 1))
    done = []
    for i0 in range(len(L)):
        if not free[i0]:
            continue
        free[i0] = False
        a, go = L[i0], True
        while go:
            go = False
            for flip in (0, 1):
                if flip:
                    a = a[::-1]
                e = a[-1]
                d = e - a[max(-4, -len(a))]
                d = d / (np.hypot(*d) + 1e-6)
                best, (cx, cy) = None, cell(e)
                for ix in (cx - 1, cx, cx + 1):
                    for iy in (cy - 1, cy, cy + 1):
                        for i, r in G.get((ix, iy), ()):
                            if not free[i]:
                                continue
                            c = L[i][::-1] if r else L[i]
                            g = math.hypot(c[0][0] - e[0], c[0][1] - e[1])
                            if g < gap:
                                f = c[min(3, len(c) - 1)] - c[0]
                                k = float(f @ d) / (math.hypot(*f) + 1e-6)
                                if k > ang and (best is None or k - g * .05 > best[0]):
                                    best = (k - g * .05, i, r)
                if best:
                    b = L[best[1]]
                    free[best[1]] = False
                    a = np.r_[a, b[::-1] if best[2] else b]
                    go = True
        done.append(a)
    return done


def lines(strokes, res, S=1.0, seed=0, w=(.7, 2.6), wob=.5):
    """Quick pen for sets with thousands of edges: every stroke [(points, weight 0..1)] is one tapered flick, no joining."""
    W, H = res
    rng = np.random.default_rng(seed)
    sf = skia.Surface(W, H)
    cv = sf.getCanvas()
    for p, k in strokes:
        p = np.asarray(p, float)
        q = p + rng.normal(size=p.shape) * wob * S
        pt = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeCap=skia.Paint.kRound_Cap, StrokeJoin=skia.Paint.kRound_Join, StrokeWidth=float((w[0] + (w[1] - w[0]) * k) * S), Color4f=skia.Color4f(1, 1, 1, float(min(1, .25 + k))))
        path = skia.Path()
        path.moveTo(*map(float, q[0]))
        for x, y in q[1:]:
            path.lineTo(float(x), float(y))
        cv.drawPath(path, pt)
    return sf.makeImageSnapshot().toarray()[:, :, 3].astype(np.float32) / 255


def noise(n, step, rng):
    k = rng.normal(size=int(n / step) + 4)
    x = np.arange(n) / step
    i = x.astype(int)
    f = x - i
    f = f * f * (3 - 2 * f)
    return k[i] * (1 - f) + k[i + 1] * f


def stroke(cv, p, w, paint, rng, taper=(.16, .22), boil=.8, dry=.0):
    """One brush stroke: p resampled points, w half widths; pressed in, lifted off."""
    n = len(p)
    u = np.linspace(0, 1, n)
    t = np.clip(u / taper[0], 0, 1) ** .7 * np.clip((1 - u) / taper[1], 0, 1) ** .7
    w = w * (.16 + .84 * t) * (1 + .16 * noise(n, 9, rng))
    d = np.gradient(p, axis=0)
    d /= np.hypot(d[:, 0], d[:, 1])[:, None] + 1e-6
    nr = np.c_[-d[:, 1], d[:, 0]]
    p = p + nr * (noise(n, 14, rng) * boil)[:, None]
    a, b = p + nr * w[:, None], p - nr * w[:, None]
    q = np.r_[a, b[::-1]]
    pa = skia.Path()
    pa.addPoly([skia.Point(*map(float, v)) for v in q], True)
    pa.setFillType(skia.PathFillType.kWinding)
    cv.drawPath(pa, paint)


def inframe(strokes, W, H, m=.25):
    """Cut strokes to the picture and a margin. A line that passes the lens ends millions of pixels away (34 million once): the pen would draw all of it and eat 4 GB."""
    a, b = np.array((-m * W, -m * H)), np.array((W * (1 + m), H * (1 + m)))
    out = []
    for s in strokes:
        if s.get('z', 1) < .05:                                   # at or behind the lens: its points are mirrored rubbish
            continue
        p = np.asarray(s['p'], np.float64)
        if np.all((p >= a) & (p <= b)):
            out.append(s)
            continue
        run = []
        for q0, q1 in zip(p, p[1:]):
            d, t0, t1 = q1 - q0, 0.0, 1.0
            for k in (0, 1):
                if abs(d[k]) < 1e-9:
                    if not a[k] <= q0[k] <= b[k]:
                        t1 = -1
                    continue
                u, v = sorted(((a[k] - q0[k]) / d[k], (b[k] - q0[k]) / d[k]))
                t0, t1 = max(t0, u), min(t1, v)
            if t0 >= t1:
                continue
            e0, e1 = q0 + d * t0, q0 + d * t1
            if run and np.abs(run[-1] - e0).max() < .01:
                run.append(e1)
            else:
                if len(run) > 1:
                    out.append(dict(s, p=np.round(run, 2).tolist()))
                run = [e0, e1]
        if len(run) > 1:
            out.append(dict(s, p=np.round(run, 2).tolist()))
    return out


def pen(strokes, ids, sun2, res, S=1.0, base=4.2, seed=0, boil=.8, want=('sil', 'crease')):
    """All strokes of a drawing as an ink coverage picture 0..1."""
    W, H = res
    rng = np.random.default_rng(seed)
    sf = skia.Surface(W, H)
    cv = sf.getCanvas()
    pt = skia.Paint(AntiAlias=True, Color=skia.ColorWHITE)
    for l in want:
        L = join([s['p'] for s in strokes if s['l'] == l and len(s['p']) > 1], 7 * S)
        for p in L:
            p, n = resample(p, 3 * S)
            if n < (16 if l == 'sil' else 26) * S:
                continue
            p = smooth(p, 3)
            v = np.diff(p, axis=0)                                # a stroke that doubles back on itself is a comb of ticks: cut those points
            v /= np.hypot(v[:, 0], v[:, 1])[:, None] + 1e-6
            ok = np.r_[True, True, (v[1:] * v[:-1]).sum(1) > .2]
            if not ok.all():
                p = p[ok]
                if len(p) < 6:
                    continue
                p = smooth(resample(p, 3 * S)[0], 5)
            d = np.gradient(p, axis=0)
            d /= np.hypot(d[:, 0], d[:, 1])[:, None] + 1e-6
            nr = np.c_[-d[:, 1], d[:, 0]]
            if l == 'sil':                                       # which side is outside? the brush presses on the side away from the light
                g = lambda q: ids[np.clip(q[:, 1], 0, H - 1).astype(int), np.clip(q[:, 0], 0, W - 1).astype(int)] > 0
                side = g(p - nr * 5 * S).astype(float) - g(p + nr * 5 * S)
                o = nr * side[:, None]
                k = -(o @ sun2)
                k = smooth(np.c_[k, k], 12)[:, 0]
                w = base * S * np.where(np.abs(side).mean() > .2, .50 + .95 * np.clip(k + .15, 0, 1), .50)
            else:
                w = np.full(len(p), base * S * .42)
            w = w * (.75 + .25 * min(1, n / (160 * S)))
            stroke(cv, p, w, pt, rng, boil=boil * S, taper=(min(.3, 30 * S / n), min(.4, 50 * S / n)))
    return sf.makeImageSnapshot().toarray()[:, :, 0].astype(np.float32) / 255


def feather(u, per, seed):
    """0..1 triangle stripes along u, hand-uneven."""
    i = np.floor(u / per)
    h = np.sin(i * 12.9898 + seed * 78.233) * 43758.5453
    h = h - np.floor(h)
    f = u / per - i
    return np.abs(f - .5) * 2, h


def colour(d, look, sun2, S, seed):
    """Flat colour + tone (0..1 dots) + blacks with feathered brush edges, for characters and sets alike."""
    H, W = d['z'].shape
    al = srgb(d['alb'])
    sn, tn = d['sn'], d['n']
    sun = np.asarray(look['sun3'], np.float32)
    ndl = (sn * sun).sum(-1)
    true = (tn * sun).sum(-1)
    ch = (d['id'] > 0) & (d['id'] < 20)
    nn = np.where(ch, ndl, true)
    vis = d['sun'] > .02
    r = max(3, int(9 * S)) | 1
    cast = cv2.medianBlur(((~vis) & (true > .05)).astype(np.uint8), r) > 0
    Y, X = np.mgrid[0:H, 0:W].astype(np.float32)
    u = X * -sun2[1] + Y * sun2[0]
    u = u + 5 * S * np.sin((X * sun2[0] + Y * sun2[1]) / (46 * S))
    f, h = feather(u, look.get('per', 11) * S, seed % 3)
    tb, am = look.get('black', (-.42, .40))
    blk = nn < tb + am * (1 - f) ** 1.5 * (.35 + .65 * h)
    st = ~ch & (d['id'] > 0)
    sat = al.max(-1) - al.min(-1)
    lum = al.mean(-1)
    lit = st & (lum > .42) & (sat > .25)                          # lamps and windows burn through the black
    tone = np.clip((look.get('term', .22) - nn) / .55, 0, 1) * .8
    tone = np.where(cast, np.maximum(tone, .62), tone)
    blk &= ~lit
    return al, tone.astype(np.float32), (blk & (d['id'] > 0)).astype(np.float32), ch


def plate(path, look, seed=0, S=None, base=4.2, boil=.8):
    d = load(path + '.exr')
    J = json.load(open(path + '.json'))
    W, H = J['res']
    S = S or H / 1600
    V = np.array(J.get('view', np.eye(3)))                        # world -> camera axes (x right, y up)
    s = V @ np.array(J['sun'])
    s2 = np.array([s[0], -s[1]])
    s2 = s2 / (np.hypot(*s2) + 1e-6)
    look = dict(look, sun3=J['sun'])
    al, tone, blk, ch = colour(d, look, s2, S, seed)
    ink = pen(J['strokes'], d['id'], s2, (W, H), S, base, seed, boil)
    a = (d['id'] > 0).astype(np.float32)
    e = np.zeros((H, W), np.float32)                              # paint borders on a character (hat band, robe hem, drawn face) as thin pen lines
    for dy, dx in ((0, 1), (1, 0)):
        g = np.abs(al[dy:, dx:] - al[:H - dy, :W - dx]).max(-1) > .16
        g &= ch[dy:, dx:] & ch[:H - dy, :W - dx] & ~d['face'][dy:, dx:]
        e[:H - dy, :W - dx][g] = 1
    n, lb, st, _ = cv2.connectedComponentsWithStats(cv2.dilate(e, np.ones((3, 3))).astype(np.uint8), connectivity=8)
    keep = st[:, 4] > 150 * S * S
    keep[0] = False
    e *= keep[lb]
    e = np.clip(1.15 * S + .5 - cv2.distanceTransform((1 - e).astype(np.uint8), cv2.DIST_L2, 3), 0, 1)
    return dict(col=al, a=a, tone=tone, ink=np.maximum(np.maximum(ink, e * .95), cv2.GaussianBlur(blk, (0, 0), .7 * S)), d=d, sun2=s2)


def dots(tone, per, ang=45, X=None, Y=None):
    """Printed screen: round dots that grow with the tone; X, Y are page coordinates, so the dots belong to the paper."""
    H, W = tone.shape
    if X is None:
        Y, X = np.mgrid[0:H, 0:W].astype(np.float32)
    c, s = np.cos(np.radians(ang)), np.sin(np.radians(ang))
    u, v = (X * c + Y * s) / per, (Y * c - X * s) / per
    q = np.hypot(u - np.round(u), v - np.round(v))
    r = np.sqrt(np.clip(tone, 0, 1) / np.pi) * 1.12
    return np.clip((r - q) * per + .5, 0, 1) * (tone > .02)


def paper(h, w, seed=1, col='f6efdd'):
    g = np.random.default_rng(seed)
    n = sum(cv2.resize(g.normal(size=(h // k + 2, w // k + 2)).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC) * a for k, a in ((1, .012), (3, .010), (9, .004), (300, .006)))
    return np.clip(hexc(col) * (1 + n[..., None]), 0, 1).astype(np.float32)


def press(P, bg, shade='3a2c86', ink='14101c', per=9, shift=(2.2, -1.4), pop=1.18):
    """Print it: colour a hair out of register, shadow dots in one tint, black on top."""
    H, W = P['a'].shape
    c = P['col']
    g = c.mean(-1, keepdims=True)
    c = np.clip((g + (c - g) * pop) * 1.06, 0, 1)
    a = P['a']
    M = np.float32([[1, 0, shift[0]], [0, 1, shift[1]]])
    c = cv2.warpAffine(c * a[..., None], M, (W, H))
    as_ = cv2.warpAffine(a, M, (W, H))[..., None]
    k = dots(cv2.GaussianBlur(P['tone'] * a, (0, 0), 1.5), per)[..., None]
    sh = hexc(shade)
    im = bg * (1 - as_) + c * bg / bg.max() * 1.0
    im = im * (1 - k * as_) + im * sh * 1.25 * k * as_
    i = P['ink'][..., None]
    return np.clip(im * (1 - i) + hexc(ink) * i, 0, 1)
