"""python3 comp.py SHOT|all OUTDIR [frames...] : painted layers + sky + hand-drawn effects -> film frames (PNG, 1920x1080).
Characters change on their X-sheet, effects on twos (offset from the characters), camera shake on ones: three clocks, as in anime.
LAY = layer folder name (default lay)."""
import json
import math
import os
import sys

import cv2
import numpy as np
import skia
import fxlib as X
import shots
import sky
from fxlib import H, W, Layer, fill, focus, hexc, over, poly, ring, smoke, stroke, text
ANI = os.environ.get('ANI', '/root/ani')
LAY = os.environ.get('LAY', 'lay')
_sky = None


def SKY():
    global _sky
    if _sky is None:
        _sky = np.load(ANI + '/sky.npy').astype(np.float32)
    return _sky


def grad(cols):
    """Vertical gradient background from (y 0..1, hex) stops."""
    y = np.linspace(0, 1, H)
    c = np.stack([np.interp(y, [s[0] for s in cols], [hexc(s[1])[i] for s in cols]) for i in range(3)], -1)
    return np.repeat(c[:, None], W, 1).astype(np.float32)


class C:
    """One film frame being painted."""

    def __init__(s, shot, n):
        s.name, s.n, s.S = shot, n, shots.make(shot)
        s.d = s.S.hold(n)
        s.t = n // 2                                         # effects clock: twos
        s.seed = s.S.f0 * 7 + s.t
        s.slow = s.S.f0 * 7 + n // 4                         # speed lines on fours: on twos they strobe (check.py)
        s.J, s.rgb, s.a, s.m = s.load(s.d)
        s.cam = X.Cam(s.J)
        s.dx = s.dy = s.rot = 0.0
        s.zoom = 1.0

    def load(s, d):
        p = f'{ANI}/{LAY}/{s.name}/{d:04d}'
        c = cv2.imread(p + '_c.png', -1).astype(np.float32) / 255
        m = cv2.imread(p + '_m.png', -1).astype(np.float32) / 255
        return json.load(open(p + '.json')), c[:, :, 2::-1], c[:, :, 3:], m

    def b(s, bar):
        return s.S.b(bar)

    def j(s, who, bone, tail=0):
        return s.J['joints'][who][bone][tail]

    def px(s, who, bone, tail=0):
        return s.cam(s.j(who, bone, tail))

    @property
    def chars(s):
        return s.m.max(-1)

    def base(s, bg=None):
        return (s.rgb + (1 - s.a) * (sky.view(SKY(), s.J['M'], s.J['lens']) if bg is None else bg)).copy()

    def shake(s, amp, seed=0):
        """Camera shake, a new offset every frame (on ones)."""
        g = np.random.default_rng(1000 + s.n + seed)
        sg = 1 if s.n % 2 else -1
        s.dx += sg * amp * g.uniform(.5, 1)
        s.dy += -sg * amp * g.uniform(.3, .9)
        s.rot += sg * amp * .02

    def finish(s, img, glow=.45, th=.88):
        img = X.bloom(img, th=th, amt=glow)
        z = s.zoom * (1 + (abs(s.dx) + abs(s.dy)) / W * 2.6 + abs(s.rot) * .022)
        if z != 1 or s.dx or s.dy or s.rot:
            M = cv2.getRotationMatrix2D((W / 2, H / 2), s.rot, z)
            M[:, 2] += (s.dx, s.dy)
            img = cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        return np.clip(img, 0, 1)


def impact(c, cx, cy, img=None, hot='ffffff', seed=0, bg='0c0a14'):
    """The impact frame: ink-black field, white wedges into the hit, the fighters as bare white shapes with their ink."""
    L = Layer()
    L.c.clear(X.col(bg))
    focus(L.c, cx, cy, 77 + seed, h=hot, n=64, r0=250, jitter=260, width=2.0)
    out = over(np.zeros((H, W, 3), np.float32), L)
    lum = c.rgb @ np.array([.3, .59, .11], np.float32)
    ch = np.where(lum > .33, 1.0, 0.0).astype(np.float32)
    ch = cv2.GaussianBlur(ch, (0, 0), .8)[..., None]
    m = c.chars[..., None]
    edge = cv2.dilate(c.chars, np.ones((9, 9), np.uint8))[..., None]
    out = out * (1 - edge) + hexc(bg) * edge
    out = out * (1 - m) + (ch * hexc('fffdf5') + (1 - ch) * hexc(bg)) * m
    L = Layer()
    X.burst(L.c, cx, cy, 210, 5 + seed, cols=('0c0a14', hot, 'ffffff'), n=11)
    return over(out, L, None)


def debris(L, seed, x, y, u, n=16, spread=700, up=620, size=26, col=('6d5a86', '4a3a6a')):
    """Chunks of roof thrown up (u 0..1), each a flat two-tone shard with an ink edge."""
    g = np.random.default_rng(seed)
    for i in range(n):
        vx, vy, r = g.uniform(-1, 1) * spread, g.uniform(.35, 1) * up, size * g.uniform(.35, 1.3)
        px, py = x + vx * u, y - vy * u * 2 + up * 1.7 * u * u
        a0 = g.uniform(0, 6) + u * g.uniform(-6, 6)
        k = g.integers(4, 7)
        q = [(px + math.cos(a0 + j / k * 6.283) * r * g.uniform(.6, 1.15), py + math.sin(a0 + j / k * 6.283) * r * g.uniform(.6, 1.15)) for j in range(k)]
        L.c.drawPath(poly(q), stroke('17131f', 5))
        L.c.drawPath(poly(q), fill(col[1]))
        L.c.drawPath(poly([q[0], q[1], q[2], (px, py)]), fill(col[0]))


def floaters(L, seed, x, y, w, h, t, n=14, size=20):
    """Pebbles rising round a charge."""
    g = np.random.default_rng(seed)
    for i in range(n):
        px, ph, sp, r = x + g.uniform(-1, 1) * w, g.uniform(0, 1), g.uniform(.5, 1.2), size * g.uniform(.3, 1)
        u = (ph + t * sp * .045) % 1
        py = y - u * h
        k = min(1, u * 6, (1 - u) * 4)
        a0 = i + t * .25
        q = [(px + math.cos(a0 + j * 1.2566) * r * k, py + math.sin(a0 + j * 1.2566) * r * k * .8) for j in range(5)]
        L.c.drawPath(poly(q), stroke('17131f', 4))
        L.c.drawPath(poly(q), fill('8a76a6'))


def smear(c, L, who, side, h='ffffff', core=None, prev=None, limb='Hand', w=.10, bow=.22, back=1.5):
    """Smear behind a limb: a tapered swoosh from where it was to where it is, split by drybrush cuts."""
    J0 = c.J if prev is None else c.load(prev)[0]
    A0 = np.array(J0['joints'][who][side + limb][0])
    A1 = np.array(c.J['joints'][who][side + limb][0])
    a, b = np.array(c.cam(A0)), np.array(c.cam(A1))
    swoosh(L, a + (a - b) * (back - 1), b, w * c.cam.scale(A1), bow, h, core, c.seed)


def swoosh(L, a, b, w, bow, h, core=None, seed=0):
    a, b = np.array(a, float), np.array(b, float)
    d = b - a
    nrm = np.array([-d[1], d[0]])
    g = np.random.default_rng(seed)
    P, Q = [], []
    for i in range(25):
        u = i / 24
        p = a + d * u + nrm * bow * math.sin(math.pi * u)
        k = w * u ** .8
        e = nrm / (np.linalg.norm(nrm) + 1e-6)
        k *= math.sqrt(max(0, 1 - max(0, (u - .72) / .28) ** 2))        # rounded leading end
        P.append(p + e * k)
        Q.append(p - e * k)
    L.c.drawPath(poly(P + Q[::-1]), fill(h))
    if core:
        P2 = [q + (p - q) * .72 for p, q in zip(P, Q)]
        Q2 = [q + (p - q) * .28 for p, q in zip(P, Q)]
        L.c.drawPath(poly(P2 + Q2[::-1]), fill(core))
    for i in range(5):                                       # dry-brush cuts
        k = g.uniform(.1, .9)
        i0 = int(g.integers(0, 12))
        cut = [q + (p - q) * k for p, q in zip(P, Q)][i0:i0 + 10]
        cut2 = [q + (p - q) * min(1, k + .05) for p, q in zip(P, Q)][i0:i0 + 10]
        pn = fill('000000')
        pn.setBlendMode(skia.BlendMode.kClear)
        L.c.drawPath(poly(cut + cut2[::-1]), pn)


def ghost(c, img, layer, matte, dx, dy, tint, a):
    """An after-image: a flat tinted copy of a fighter shifted across the frame, behind the live drawing."""
    M = np.float32([[1, 0, dx], [0, 1, dy]])
    m = cv2.warpAffine(matte, M, (W, H))[..., None] * a
    l = cv2.warpAffine(layer, M, (W, H))
    l = l * .45 + hexc(tint) * .55 * cv2.warpAffine(matte, M, (W, H))[..., None]
    m = m * (1 - c.chars[..., None])
    return img * (1 - m) + l * m / np.maximum(cv2.warpAffine(matte, M, (W, H))[..., None], 1e-3)


def speedbg(c, cols, streak, ang=0.0, n=70, thick=(3, 34)):
    img = grad(cols)
    L = Layer()
    X.streaks(L.c, c.slow, streak, n=n, ang=ang, thick=thick)
    return over(img, L)


def sfx(L, s, x, y, size, rot=0.0, h='fff3cf', out='17131f', ow=22, out2='e8433f', ow2=40, face='jp', space=0):
    """Drawn sound-effect lettering, tilted."""
    L.c.save()
    L.c.translate(x, y)
    L.c.rotate(rot)
    text(L.c, s, 0, 0, size, h, out, ow, face, .18, out2=out2, ow2=ow2, space=space)
    L.c.restore()


def pop(n, n0, hold=99):
    """Stamped-on scale: huge, small, right: three drawings."""
    k = n - n0
    return 0 if k < 0 or k > hold else (1.9 if k < 1 else 1.22 if k < 2 else .94 if k < 4 else 1.0)


# ------------------------------------------------------------------------------------------------------------------ the shots
def est(c):
    img = c.base()
    L = Layer()
    X.streaks(L.c, c.seed // 2, ['fff0d8'], n=7, ang=-3, y0=300, y1=1000, thick=(2, 5), length=(300, 900), a=.55)
    k = pop(c.n, 9)
    if k:
        L.c.save()
        L.c.translate(W / 2, 330)
        L.c.scale(k, k)
        text(L.c, 'MEME ROYALE', 0, 60, 250, 'fff3cf', '17131f', 34, 'en', .12, out2='2fae5a', ow2=58)
        text(L.c, 'ミームロワイヤル', 0, 165, 76, 'fff3cf', '17131f', 20, 'jp', .12, space=10)
        L.c.restore()
        if c.n < 14:
            c.shake(9 - (c.n - 9) * 1.5)
    return c.finish(over(img, L), .4)


def peyes(c):
    img = c.base()
    L = Layer()
    focus(L.c, W / 2, H * .5, c.slow, n=70, r0=880, jitter=150, a=.92, ry=.55)
    img = over(img, L)
    if 9 <= c.n < 15:                                        # a glint on the eye
        G = Layer()
        x, y, r = 1385, 655, (.4, 1.3, 1.6, 1.2, .7, .3)[c.n - 9]
        G.c.drawPath(poly([(x - 330 * r, y), (x, y - 13 * r), (x + 330 * r, y), (x, y + 13 * r)]), fill('ffffff'))
        G.c.drawPath(poly([(x, y - 190 * r), (x + 13 * r, y), (x, y + 190 * r), (x - 13 * r, y)]), fill('ffffff'))
        img = over(img, G)
    c.zoom = 1.02 + .02 * (c.n // 3)
    return c.finish(img, .4)


def gjaw(c):
    img = c.base()
    L = Layer()
    if c.n < 7:
        focus(L.c, W * .55, H * .5, c.slow, n=60, r0=900, jitter=150, a=.85, ry=.6)
    if 8 <= c.n < 15:
        x, y = c.px('giga', 'Head')
        s = c.cam.scale(c.j('giga', 'Head'))
        x, y = x - .10 * s + 150, y - .075 * s - 65
        r = [90, 230, 260, 200, 120, 60, 30][c.n - 8]
        for a in (0, 90):
            L.c.save()
            L.c.rotate(a + c.n * 4, x, y)
            L.c.drawPath(poly([(x - r * (1.5 if a == 0 else 1), y), (x, y - r * .07), (x + r * (1.5 if a == 0 else 1), y), (x, y + r * .07)]), fill('ffffff'))
            L.c.restore()
        ring(L.c, x, y, r * .45, 4, 'ffffff', .8)
        sfx(L, 'キラン', x - 330, y - 210, 120, -10, out2=None)
    c.zoom = 1.0 + .015 * (c.n // 3)
    return c.finish(over(img, L), .45)


def dashP(c):
    img = speedbg(c, [(0, '0e6b4a'), (.5, '37c86e'), (1, '0e6b4a')], ['c8ffb8', '8cf0a0', '0a4a3a', 'ffffff'], ang=-5)
    img = c.rgb + (1 - c.a) * img
    for i, a in ((3, .25), (2, .4), (1, .55)):
        img = ghost(c, img, c.rgb, c.m[..., 0], -110 * i, 14 * i, '8cf0a0', a)
    L = Layer()
    X.streaks(L.c, c.slow + 5, ['ffffff'], n=9, ang=-5, thick=(3, 9), length=(700, 1800))
    c.shake(7)
    return c.finish(over(img, L), .35)


def dashG(c):
    img = grad([(0, 'f4f1ea'), (1, 'd8d4de')])
    L = Layer()
    x, y = c.px('giga', 'Spine1')
    focus(L.c, x, y, c.slow, n=120, r0=360, jitter=260, width=1.25)
    img = over(img, L)
    img = c.rgb + (1 - c.a) * img
    F = Layer()
    smoke(F.c, X.dust(c.S.f0 + c.t % 5, x, H + 30, 900, 150, .25 + .1 * (c.t % 4), n=14), lit='ffffff', mid='c9c5d2')
    c.shake(10)
    return c.finish(over(img, F), .2)


def trail(c, L, who, bone, frm, w, cols, seed=0):
    """Energy tail from a world point to a joint."""
    a, b = c.cam(frm), c.px(who, bone)
    s = c.cam.scale(c.j(who, bone))
    for k, h in enumerate(cols):
        swoosh(L, a, b, w * s * (1 - .3 * k), .02 * (1 if c.t % 2 else -1), h, None, c.seed + k)
    A_, B_ = np.array(a), np.array(b)
    nrm = np.array([-(B_ - A_)[1], (B_ - A_)[0]]) / (np.linalg.norm(B_ - A_) + 1e-6)
    for j, h in enumerate((cols[0], cols[-1])):
        P = []
        for i in range(61):
            u = i / 60
            P.append(A_ + (B_ - A_) * u + nrm * math.sin(u * 19 + c.t * 1.9 + j * math.pi) * w * s * 1.15 * u ** .7)
        for i in range(60):
            L.c.drawLine(*map(float, P[i]), *map(float, P[i + 1]), stroke(h, 4 + 13 * i / 60))


def leap(c):
    img = c.base()
    L = Layer()
    xs, ys = c.px('pepe', 'Spine1')
    xg, yg = c.px('giga', 'Spine1')
    focus(L.c, W / 2, H * .42, c.slow, h='fff0d8', n=80, r0=640, jitter=200, a=.5)
    trail(c, L, 'pepe', 'Spine1', (-5.6, 0, .15), .34, ('1f9a4c', '58e070', 'e8ffd8'))
    trail(c, L, 'giga', 'Spine1', (5.6, 0, .1), .30, ('8a86a8', 'd8d8e4', 'ffffff'))
    img = over(img, L, c.chars)
    F = Layer()
    for x, sd in ((-4.2, 1), (4.0, -1)):
        px, py = c.cam((x, 0, 0))
        smoke(F.c, X.dust(9 + int(x), px, py, 260, 95, .15 + c.n * .06, n=12))
    c.shake(6)
    return c.finish(over(img, F), .4)


def clash(c):
    p, g = np.array(c.px('pepe', 'RightHand')), np.array(c.px('giga', 'RightHand'))
    if c.d == 0:
        x, y = (p + g) / 2
        if c.n < 3:
            c.zoom = 1.0
            return c.finish(impact(c, x, y, hot='ffffff'), .2)
        img = c.base()
        k = c.n - 3
        dark = .42 * max(0, 1 - k / 13)
        img = img * (1 - dark * (1 - c.chars[..., None])) + hexc('3a1a6a') * dark * (1 - c.chars[..., None])
        B = Layer()
        focus(B.c, x, y, c.slow, h='fff3cf', n=60, r0=330 + k * 14, jitter=260, a=.5)
        for i, h in enumerate(('58e070', 'ffffff', 'ffd060')):
            ring(B.c, x, y, 130 + (k + 2 * i) * 62 - i * 90, 26 - k, h, 1, .92, i) if k < 14 and 130 + (k + 2 * i) * 62 - i * 90 > 0 else None
        img = over(img, B, c.chars)
        F = Layer()
        X.burst(F.c, x, y, 190 + 34 * (c.t % 2), c.seed, cols=('58e070', 'fff08a', 'ffffff'), n=12)
        gr = np.random.default_rng(c.seed)
        for i in range(5):
            t = gr.uniform(0, 6.283)
            r = gr.uniform(330, 620)
            X.bolt(F.c, (x, y), (x + math.cos(t) * r, y + math.sin(t) * r * .8), c.seed + i, w=13, h='8cf0a0' if i % 2 else 'fff08a')
        X.sparks(F.c, x, y, 5, (k % 14) / 14, n=26, r=760, w=13)
        fx, fy = c.cam((0, 0, 0))
        debris(F, 9, fx, fy + 60, .06 + k * .035, n=20, spread=820, up=520)
        c.shake(12 * max(.25, 1 - k / 16))
        c.zoom = 1 + .008 * (k // 2)
        return c.finish(over(img, F), .5)
    img = c.base()
    F = Layer()
    k = c.n - 17
    x, y = c.cam((-.05, 0, 1.75))
    if k < 6:
        ring(F.c, x, y, 90 + k * 150, 30 - k * 4, 'ffffff', 1, .9)
    smoke(F.c, X.dust(21, x, y + 40, 330, 120, min(1, .1 + k * .085), n=16))
    img2 = over(img, F, c.chars)
    G = Layer()
    if c.d == 23:
        for who, bn in (('pepe', 'LeftFoot'), ('giga', 'RightFoot')):
            px, py = c.px(who, bn)
            smoke(G.c, X.dust(31, px, py + 20, 230, 74, .12 + (c.n - 23) * .16, n=11))
    c.shake(9 * max(0, 1 - k / 9))
    return c.finish(over(img2, G), .4)


def fist(L, x, y, r, g):
    """A drawn green fist seen from the side, knuckles to the right, two tones and ink."""
    L.c.save()
    L.c.translate(x, y)
    L.c.rotate(float(g.uniform(-16, 16)))
    p = skia.Path()
    p.moveTo(-r * 1.05, -r * .62)
    p.quadTo(-r * .2, -r * 1.12, r * .45, -r * .92)
    for i in range(4):                                       # knuckles
        y0 = -r * .92 + i * r * .46
        p.quadTo(r * 1.08, y0 + r * .20, r * .56, y0 + r * .46)
    p.quadTo(-r * .3, r * 1.12, -r * 1.05, r * .55)
    p.close()
    L.c.drawPath(p, stroke('17131f', 11))
    L.c.drawPath(p, fill('4f9a3c'))
    L.c.save()
    L.c.clipPath(p, skia.ClipOp.kIntersect, True)
    L.c.drawOval(skia.Rect.MakeLTRB(-r * 1.3, -r * 1.5, r * 1.1, r * .30), fill('72c64a'))
    L.c.restore()
    for i in range(1, 4):
        y0 = -r * .92 + i * r * .46
        L.c.drawLine(r * .02, y0 + r * .04, r * .58, y0, stroke('17131f', 5))
    t = skia.Path()                                          # thumb across the fingers
    t.moveTo(-r * .75, r * .42)
    t.quadTo(-r * .1, r * .02, r * .34, r * .26)
    t.quadTo(r * .30, r * .62, -r * .35, r * .72)
    L.c.drawPath(t, fill('4f9a3c'))
    L.c.drawPath(t, stroke('17131f', 5))
    L.c.restore()


def rush(c):
    """The barrage: real fists on twos, drawn fists in between and around them, a spark on every hit."""
    x, y = c.px('giga', 'Spine1')
    s = c.cam.scale(c.j('giga', 'Spine1'))
    big = c.d == 27
    bg = grad([(0, '7a1f5a'), (.5, 'e8556a'), (1, '7a1f5a')])
    B = Layer()
    focus(B.c, x - 60, y, c.S.f0 + c.n // 6, h='ffa98a', n=110, r0=280, jitter=320, width=1.1, a=.62)
    bg = over(bg, B)
    img = c.rgb + (1 - c.a) * c.base() * 0 + (1 - c.chars[..., None]) * 0
    keep = c.chars[..., None]
    img = c.rgb * keep + bg * (1 - keep)
    F = Layer()
    g = np.random.default_rng(c.S.f0 + c.t)                     # drawn fists on twos, hit sparks on fours
    if not big:
        for i in range(9):
            ty, tx = y + g.uniform(-.24, .50) * s, x - g.uniform(.02, .22) * s
            sx, sy = tx - g.uniform(.45, .95) * s, ty + g.uniform(-.10, .28) * s
            r = g.uniform(.060, .100) * s
            swoosh(F, (sx, sy), (tx, ty), r * .95, g.uniform(-.08, .08), '3f8f3a', '9be87a', c.seed + i)
            fist(F, tx, ty, r * 1.12, g)
        g = np.random.default_rng(c.S.f0 + 500 + c.n // 4)
        for i in range(3):
            tx, ty = x - g.uniform(-.05, .16) * s, y + g.uniform(-.20, .5) * s
            X.burst(F.c, tx, ty, g.uniform(.09, .20) * s, int(g.integers(999)), cols=('e8433f', 'ffc93c', 'ffffff'), n=9)
        c.shake(9)
    else:
        k = c.n - 27
        hx, hy = c.px('pepe', 'RightHand')
        X.burst(F.c, hx + 30, hy + 70, 235 - k * 14, c.slow, n=14)
        ring(F.c, hx + 30, hy, 260 + k * 110, 24 - k * 3, 'ffffff')
        X.sparks(F.c, hx, hy, 3, min(.95, .1 + k * .13), n=22, r=700, w=13)
        c.shake(12 - 2 * k)
        c.zoom = 1.05
    img = over(img, F)
    if not big and c.n >= 3:
        T = Layer()
        sfx(T, 'ドガガガガ', W * .655, 930, 185, -7, h='ffe04a', out2='ffffff', ow2=36)
        M = Layer()
        img = over(img, T, c.m[..., 0] * .0)
    c.zoom *= 1 + .012 * (c.n // 6)
    return c.finish(img, .35)


def swing(c):
    img = c.base()
    F = Layer()
    if c.n < 8:                                              # wind-up: everything holds its breath
        x, y = c.px('giga', 'RightHand')
        dark = min(.55, c.n * .12)
        img = img * (1 - dark * (1 - c.m[..., 1:2])) + hexc('2a0f3a') * dark * (1 - c.m[..., 1:2])
        focus(F.c, x, y, c.slow, h='ffffff', n=70, r0=330, jitter=260, a=.75)
        X.burst(F.c, x, y, 70 + 30 * (c.t % 2), c.seed, cols=('e8433f', 'ffc93c', 'ffffff'), n=8)
        c.zoom = 1 + .02 * c.t
        return c.finish(over(img, F, c.m[..., 1] * .0), .5)
    k = c.n - 8
    hx, hy = c.px('giga', 'RightHand')
    s = c.cam.scale(c.j('giga', 'RightHand'))
    if k < 6:                                                # the arm's smear: one big crescent
        sh = [0, 0, .35, .6, .8, .92][k]
        a, b = (hx + 2.0 * s, hy - .95 * s), (hx - .24 * s, hy + .08 * s)
        a = (a[0] + (b[0] - a[0]) * sh, a[1] + (b[1] - a[1]) * sh - 90 * sh)
        swoosh(F, a, b, .30 * s * (1 - sh * .5), .42, 'ffffff', 'd2d2e4', 4)
        swoosh(F, (a[0] + 60, a[1] - 40), (b[0] - .10 * s, b[1] + .16 * s), .10 * s * (1 - sh * .5), .52, 'ffd9a0', None, 5)
    # the air it cut: a white line that crosses the frame and takes the tops off the dust
    u = min(1, (k + 1) / 3)
    lx = hx - u * 2200
    F.c.drawPath(poly([(hx, hy - 4), (lx, hy + 60), (hx, hy + 16)]), fill('ffffff', max(0, 1 - k / 9)))
    img = over(img, F)
    G = Layer()
    X.streaks(G.c, c.slow, ['ffffff', 'ffe0c0'], n=34, ang=4, y0=60, y1=700, thick=(3, 12), length=(500, 1700), a=max(0, .9 - k * .08))
    img = over(img, G, c.chars)
    D = Layer()
    fx, fy = c.cam((-1.4, .3, 0))
    smoke(D.c, X.dust(8, fx - 120, fy, 520, 110, min(1, .08 + k * .09), n=16, dirx=-420))
    img = over(img, D, c.chars * .85)
    T = Layer()
    if k < 8:
        sfx(T, 'ブオッ', 1440, 320, 220, 8, h='ffffff', out2=None)
    c.shake(24 * max(0, 1 - k / 7))
    return c.finish(over(img, T), .4)


def slices(c, img, layer, matte, k, seed, tint='8cf0a0'):
    """A fighter comes apart into sideways slices: the vanish."""
    g = np.random.default_rng(seed)
    y = 0
    l = layer * .35 + hexc(tint) * .65 * matte[..., None]
    out = img
    while y < H:
        h = int(g.integers(14, 60))
        dx = int(g.uniform(-1, 1) * 90 * k)
        keep = max(0, 1 - k * .17 - g.uniform(0, .25))
        m = np.roll(matte[y:y + h], dx, 1)[..., None] * keep
        out[y:y + h] = out[y:y + h] * (1 - m) + np.roll(l[y:y + h], dx, 1) * keep
        y += h
    return out


def vanish(c):
    img = c.base()
    J0, l0, a0, m0 = c.load(0)
    if c.n < 3:
        F = Layer()
        X.streaks(F.c, c.slow, ['c8ffb8', 'ffffff'], n=20, ang=0, y0=400, y1=1000, thick=(3, 9), length=(300, 900))
        return c.finish(over(img, F, c.chars), .4)
    if c.n < 6:
        only = l0 * m0[..., :1]
        img = slices(c, img, only, m0[..., 0], c.n - 2, 3)
        T = Layer()
        sfx(T, 'シュン', 560, 330, 170, -6, h='d8ffb8', out2=None)
        return c.finish(over(img, T), .5)
    F = Layer()
    x, y = c.px('giga', 'Head', 1)
    focus(F.c, x, y + 120, c.slow, n=70, r0=640, jitter=160, a=.8)
    img = over(img, F, c.chars)
    T = Layer()
    k = pop(c.n, 6)
    sfx(T, '!', x + 330, y + 40, 300 * k, 12, h='ffe04a', out2='ffffff', face='en')
    return c.finish(over(img, T), .4)


def dive(c):
    if c.n < 10:                                             # up in the evening sky
        img = c.base()
        x, y = c.px('pepe', 'Spine')
        B = Layer()
        focus(B.c, x, y, c.slow, h='fff0d8', n=90, r0=300, jitter=300, a=.55)
        img = over(img, B, c.chars)
        F = Layer()
        s = c.cam.scale(c.j('pepe', 'Spine'))
        if c.n < 6:
            for i in range(3):                               # spin arcs
                r = (.62 + .2 * i) * s
                p = skia.Path()
                p.addArc(skia.Rect.MakeLTRB(x - r, y - r, x + r, y + r), c.n * 75 + i * 120, 100)
                F.c.drawPath(p, stroke(('58e070', 'd8ffb8', 'ffffff')[i], 22 - 6 * i))
            img = over(img, F, None)
        else:
            au = X.aura(c.m[..., 0], c.n + 40, 210, 60)
            img = over(img, au, c.chars)
            hx, hy = c.px('pepe', 'RightFoot')
            X.burst(F.c, hx, hy, 36 + 34 * (c.n - 6), c.seed, cols=('1f9a4c', '8cf0a0', 'ffffff'), n=10)
            img = over(img, F)
            c.zoom = 1 + .02 * (c.n - 6)
        return c.finish(img, .55, .84)
    x, y = c.px('pepe', 'RightFoot')
    if c.n == 10:
        img = c.base()
        L = Layer()
        trail(c, L, 'pepe', 'Spine1', (-3.4, 0, 5.2), .55, ('1f9a4c', '58e070', 'ffffff'))
        X.streaks(L.c, c.slow, ['ffffff'], n=30, ang=58, thick=(3, 14))
        return c.finish(over(img, L, c.chars), .5)
    if c.n < 14:
        c.zoom = 1.0
        return c.finish(impact(c, x, y, hot='b8ff9a', seed=9), .2)
    k = c.n - 14
    img = c.base()
    B = Layer()
    trail(c, B, 'pepe', 'Spine1', (-3.4, 0, 5.2), .5 * max(.05, 1 - k / 9), ('1f9a4c', '58e070', 'e8ffd8')) if k < 8 else None
    focus(B.c, x, y, c.slow, h='fff3cf', n=60, r0=380 + 20 * k, jitter=260, a=.85)
    for i, h in enumerate(('58e070', 'ffffff')):
        ring(B.c, x, y, 160 + k * 120 + i * 90, max(3, 28 - k * 3), h, 1, .85, i)
    img = over(img, B, c.chars)
    F = Layer()
    X.burst(F.c, x + 10, y, max(60, 230 - 14 * k), c.seed, cols=('58e070', 'fff08a', 'ffffff'), n=12)
    X.sparks(F.c, x, y, 8, min(.95, .1 + k * .12), n=26, r=800, w=13)
    fx, fy = c.cam((.3, 0, 0))
    debris(F, 14, fx, max(fy, H + 40), .10 + k * .055, n=22, spread=900, up=700)
    smoke(F.c, X.dust(16, fx, H + 60, 950, 170, .15 + k * .07, n=18))
    c.shake(20 * max(.1, 1 - k / 9))
    T = Layer()
    sfx(T, 'ズドォン', 1400, 280, 190, 7, h='ffe04a', out2='e8433f')
    return c.finish(over(over(img, F, c.m[..., 0] * .0), T), .5)


def bored(c):
    img = c.base()
    F = Layer()
    x, y = c.px('giga', 'Head', 1)
    if 5 <= c.n:
        k = pop(c.n, 5)
        text(F.c, '0', 1500, 420, 330 * k, 'ffffff', '17131f', 34, 'en', .1)
        text(F.c, 'DMG', 1700, 420, 110 * k, 'ffffff', '17131f', 22, 'en', .1)
    return c.finish(over(img, F), .3)


def punch(c):
    img = c.base()
    F = Layer()
    if c.n < 5:
        x, y = c.px('giga', 'RightHand')
        dark = .2 + c.n * .09
        img = img * (1 - dark * (1 - c.m[..., 1:2])) + hexc('2a0f3a') * dark * (1 - c.m[..., 1:2])
        focus(F.c, x, y, c.slow, h='ffffff', n=60, r0=260, jitter=300, a=.5)
        c.zoom = 1 + .015 * c.n
        return c.finish(over(img, F, c.m[..., 1]), .45)
    x, y = (np.array(c.px('giga', 'RightHand')) * .55 + np.array(c.px('giga', 'RightHand', 1)) * .45)
    if c.n < 8:
        c.zoom = 1.0
        return c.finish(impact(c, x, y, hot='ffffff', seed=20), .2)
    if c.d == 5:
        k = c.n - 8
        bx, by = c.px('pepe', 'Spine1')
        B = Layer()
        # the blow comes out of his back: cones of air and rings
        for i, h in enumerate(('ffffff', 'ffd9a0', 'e8556a')):
            g = np.random.default_rng(c.seed + i)
            q = [(bx + 40, by - 60), (bx + 40, by + 60)]
            for j in range(15):
                far_ = (.46 if j % 2 else 1.0) * (1 - .55 * abs(j / 7 - 1)) * (1 - .20 * i) * g.uniform(.8, 1.1)
                q.append((bx - 1250 * far_, by + 470 * (1 - .27 * i) * (1 - j / 7) * (.45 + .55 * far_)))
            B.c.drawPath(poly(q), fill(('e8433f', 'ffc27a', 'ffffff')[i]))
        for i in range(3):
            rx = bx - 260 - 230 * i - k * 40
            p = skia.Path()
            p.addOval(skia.Rect.MakeLTRB(rx - 60 - 12 * i, by - 210 - 70 * i, rx + 60 + 12 * i, by + 210 + 70 * i))
            B.c.drawPath(p, stroke('ffffff', 17 - 3 * i))
        img = over(img, B, c.chars)
        X.burst(F.c, x, y, 170 + 30 * (c.t % 2), c.seed, n=12)
        X.sparks(F.c, x, y, 4, min(.95, .1 + k * .1), n=22, r=620, w=12)
        fx, fy = c.cam((-.6, 0, 0))
        debris(F, 33, fx - 300, fy + 60, .08 + k * .05, n=18, spread=900, up=520)
        c.shake(10)
        c.zoom = 1 + .012 * (k // 2)
        return c.finish(over(img, F), .45)
    k = c.n - 16
    B = Layer()
    X.streaks(B.c, c.slow, ['ffffff', 'ffe0c0'], n=46, ang=-6, thick=(3, 16), length=(500, 1900), a=.5)
    img = over(img, B, c.chars)
    hx, hy = c.px('giga', 'RightHand')
    px, py = c.px('pepe', 'Spine')
    s = c.cam.scale(c.j('giga', 'RightHand'))
    puffs = []
    for i in range(16):
        u = i / 15
        g = np.random.default_rng(50 + i)
        puffs.append((hx + (px - hx) * u, hy + (py - hy) * u + g.uniform(-20, 20), (34 + 60 * u * (1 - u) * 2) * (1 - .1 * k) * g.uniform(.7, 1.2)))
    smoke(F.c, puffs)
    ring(F.c, hx - 60, hy, 120 + 110 * k, max(4, 24 - 3 * k), 'ffffff', 1, 1.3)
    c.shake(14)
    return c.finish(over(img, F, c.m[..., 1]), .4)


def fly(c):
    img = c.base()
    B, F = Layer(), Layer()
    x, y = c.px('pepe', 'Spine')
    focus(B.c, x, y, c.slow, h='fff0d8', n=100, r0=230, jitter=300, a=.45)
    img = over(img, B, c.chars)
    ax, ay = c.cam((-.6, 0, 1.25))
    puffs = []
    for i in range(18):
        u = i / 17
        g = np.random.default_rng(70 + i)
        r = (95 * (1 - u) + 24 * u) * g.uniform(.6, 1.1) * (1 - .035 * c.n)
        puffs.append((ax + (x - ax) * u, ay + (y - ay) * u + g.uniform(-14, 14), r))
    smoke(F.c, puffs)
    img = over(img, F, c.m.max(-1))
    if c.n >= 8:                                             # through the far wall
        G = Layer()
        wx, wy = c.cam((-8.6, 0, .4))
        k = c.n - 8
        X.burst(G.c, wx, wy, 190 + 70 * k, c.seed, n=13)
        smoke(G.c, X.dust(44, wx, wy + 50, 420, 120, .3 + .1 * k, n=14))
        debris(G, 45, wx, wy, .2 + .12 * k, n=16, spread=700, up=430, size=20)
        img = over(img, G, c.m[..., 1])
        T = Layer()
        sfx(T, 'ドゴォッ', 640, 240, 200, -8, h='ffe04a')
        img = over(img, T)
        c.shake(24)
    c.shake(8)
    return c.finish(img, .4)


def slide(c):
    img = c.base()
    F, G = Layer(), Layer()
    xs = [c.px('pepe', b)[0] for b in ('LeftFoot', 'RightFoot')]
    y = max(c.px('pepe', b)[1] for b in ('LeftFoot', 'RightFoot')) + 12
    x = sum(xs) / 2
    fade = max(0, 1 - c.n / 15)
    fx = c.cam((-2.6, 0, 0))
    for i in range(5):
        F.c.drawLine(x + 30, y - 22 + i * 12, fx[0] + 600, fx[1] + 60 + i * 16, stroke('fff0dc', 5 - .6 * i, fade))
    X.streaks(F.c, c.slow, ['fff0d8'], n=26, ang=-6, thick=(3, 12), a=.8 * fade)
    img = over(img, F, c.chars)
    smoke(G.c, X.dust(4, x + 170, y, 330, 105, min(1, .12 + c.n * .055), n=15, dirx=330))
    c.shake(8 * fade)
    return c.finish(over(img, G), .4)


def draw(c):
    img = c.base()
    B, F = Layer(), Layer()
    vis = c.m[..., 2] > .5
    if vis.any():
        ys, xs = np.nonzero(vis)
        x, y = xs.mean(), ys.mean()
        dk = min(.45, c.n * .06)
        img = img * (1 - dk * (1 - c.chars[..., None])) + hexc('1a2a5e') * dk * (1 - c.chars[..., None])
        if c.n >= 6:
            focus(B.c, x, y, c.slow, h='ffe08a', n=46, r0=200, jitter=120, width=2.6, a=.75, ry=1)
            ring(B.c, x, y, 240 + 12 * (c.t % 2), 10, 'ffe9a0', .9)
        img = over(img, B, c.chars)
        if 6 <= c.n < 13:
            r = [140, 330, 380, 300, 190, 100, 50][c.n - 6]
            tx, ty = xs.max() - 12, ys.min() + 14
            for a in (0, 90):
                F.c.save()
                F.c.rotate(a, tx, ty)
                F.c.drawPath(poly([(tx - r, ty), (tx, ty - r * .06), (tx + r, ty), (tx, ty + r * .06)]), fill('ffffff'))
                F.c.restore()
        img = over(img, F)
    return c.finish(img, .55, .84)


def throw(c):
    img = speedbg(c, [(0, '1a1450'), (.5, '2fae6a'), (1, '1a1450')], ['c8ffb8', 'ffe08a', '0e3a4a'], ang=-8, n=40)
    B = Layer()
    ys, xs = np.nonzero(c.m[..., 2] > .5)
    x, y = (xs.mean(), ys.mean()) if len(xs) else (W / 2, H / 2)
    focus(B.c, x, y, c.slow, h='fff3cf', n=90, r0=300, jitter=300, a=.9)
    img = over(img, B)
    img = c.rgb + (1 - c.a) * img
    c.shake(9)
    return c.finish(img, .4)


_circ = None


def circle_tex():
    """The summoning circle: rings, a candle star, katakana round the rim."""
    global _circ
    if _circ is None:
        S = 1400
        s = skia.Surface(S, S)
        q = s.getCanvas()
        q.clear(0)
        m = S / 2
        for r, w in ((670, 16), (560, 9), (400, 12), (150, 9)):
            q.drawCircle(m, m, r, stroke('d8ffb8', w))
        for k in range(2):
            pts = [(m + math.cos(k * math.pi / 3 + i * 2.0944 - 1.5708) * 560, m + math.sin(k * math.pi / 3 + i * 2.0944 - 1.5708) * 560) for i in range(3)]
            q.drawPath(poly(pts), stroke('8cf0a0', 11))
        f = skia.Font(X.JP, 84)
        for i, ch in enumerate('ムーデンショウカンガチャガチャミームロワイヤル'):
            q.save()
            q.rotate(i * 360 / 23, m, m)
            q.drawString(ch, m - 42, m - 583, f, fill('fff3cf'))
            q.restore()
        for i in range(12):
            q.save()
            q.rotate(i * 30, m, m)
            hh = 60 + (i * 37 % 50)
            q.drawRect(skia.Rect.MakeXYWH(m - 15, m - 480 - hh / 2, 30, hh), fill('58e070'))
            q.drawRect(skia.Rect.MakeXYWH(m - 3, m - 480 - hh / 2 - 22, 6, hh + 44), fill('58e070'))
            q.restore()
        _circ = np.array(s.toarray(colorType=skia.kRGBA_8888_ColorType)).astype(np.float32) / 255
    return _circ


def floor_tex(c, tex, x, y, r, ang=0.0):
    ca, sa = math.cos(ang), math.sin(ang)
    P = [(x + (u * ca - v * sa) * r, y + (u * sa + v * ca) * r, .01) for u, v in ((-1, 1), (1, 1), (1, -1), (-1, -1))]
    return X.warp(tex, c.cam, P)


def circle(c):
    img = c.base()
    k = min(1, (c.n + 1) / 5)
    img = img * .78 + hexc('10304a') * .22 if c.n < 8 else img
    cx, cy = c.cam((-2.6, 0, 0))
    B = Layer()
    s = c.cam.scale((-2.6, 0, 0))
    if c.n >= 4:                                             # pillars of light
        u = min(1, (c.n - 4) / 4) * max(0, 1 - max(0, c.n - 10) / 7)
        for i, (w, h, a) in enumerate(((1.95, '2fae5a', .45), (1.4, '8cf0a0', .55), (.7, 'ffffff', .75))):
            ww = w * s * u * (1 + .06 * (c.t % 2))
            if ww > 1:
                B.c.drawPath(poly([(cx - ww, cy), (cx - ww * 1.12, -60), (cx + ww * 1.12, -60), (cx + ww, cy)]), fill(h, a))
    img = over(img, B, c.chars)
    img = over(img, floor_tex(c, circle_tex(), -2.6, 0, 2.3 * k, c.t * .16), c.chars)
    F = Layer()
    if c.n >= 7:
        q = c.n - 7
        ring(F.c, cx, cy, 130 + q * 130, max(3, 26 - 2 * q), 'ffffff', 1, .28)
        smoke(F.c, X.dust(6, cx, cy + 10, 620, 120, min(1, .1 + q * .075), n=20))
        X.sparks(F.c, cx, cy - 200, 7, min(.95, .08 + q * .075), n=24, r=700, h='d8ffb8', w=12)
        c.shake(18 * max(0, 1 - q / 9))
    img = over(img, F)
    T = Layer()
    if c.n >= 9:
        p = pop(c.n, 9)
        text(T.c, '召喚', 1500, 560, 330 * p, 'fff3cf', '17131f', 40, 'serif', .1, out2='2fae5a', ow2=64)
        text(T.c, 'MOO DENG', 1500, 725, 150 * p, 'ffb0c0', '17131f', 28, 'en', .12)
    return c.finish(over(img, T), .55, .85)


def charge(c):
    img = speedbg(c, [(0, 'ff7a9a'), (.5, 'ffd0c0'), (1, 'ff7a9a')], ['ffffff', 'e84a7a', 'ffb0c0'], n=6)
    B = Layer()
    x, y = c.px('moodeng', 'Head')
    focus(B.c, x, y, c.slow, h='ffffff', n=110, r0=400, jitter=260, width=1.4)
    img = c.rgb + (1 - c.a) * over(img, B)
    F = Layer()
    smoke(F.c, X.dust(c.t % 4 + 60, x - 60, H + 40, 1000, 170, .28 + .07 * (c.t % 3), n=16))
    sfx(F, 'ドドドド', 420, 250, 190, -9, h='ffffff', out2='e84a7a')
    c.shake(10)
    return c.finish(over(img, F), .3)


def stop(c):
    img = c.base()
    h = c.b(shots.stop.HIT)
    k = c.n - h
    F = Layer()
    x, y = c.px('giga', 'RightHand', 1)
    if k < 0:
        B = Layer()
        X.streaks(B.c, c.slow, ['ffffff', 'ffd0c0'], n=34, thick=(3, 14), a=.85)
        img = over(img, B, c.chars)
        fx, fy = c.px('moodeng', 'LeftFoot')
        smoke(F.c, X.dust(c.t % 4, fx - 200, fy + 30, 420, 110, .3 + .06 * (c.t % 3), n=13))
        c.shake(8)
        return c.finish(over(img, F), .35)
    if k < 13:
        B = Layer()
        ring(B.c, x, y, 110 + k * 125, max(3, 22 - 2 * k), 'ffffff', 1, 1)
        if k < 6:
            X.streaks(B.c, c.slow, ['ffffff'], n=22, thick=(3, 10), a=.8 * (1 - k / 6))
        img = over(img, B, c.chars)
        fx, fy = c.cam((shots.GIGA_X, 0, 0))
        smoke(F.c, X.dust(91, fx + 60, fy + 20, 380, 84, min(1, .15 + k * .075), n=13, dirx=300))
        c.shake(20 * max(0, 1 - k / 5))
    if k >= 0:
        q = pop(c.n, int(math.ceil(h)), 13)
        if q:
            sfx(F, 'ピタッ', x - 90, max(190, y - 330), 170 * q, -6, h='ffffff', out2=None)
    if k >= 19 and (int(k - 19) // 3) % 2 == 0:
        text(F.c, 'ぽん', x + 30, y - 210, 100, 'ffb0c0', '17131f', 20, 'jp', .1)
    return c.finish(over(img, F, c.chars * .0), .35)


def dark(c, img, h, a):
    return img * (1 - a * (1 - c.chars[..., None])) + hexc(h) * a * (1 - c.chars[..., None])


def glow(c):
    img = c.base()
    img = dark(c, img, '0a1a2a', min(.75, .25 + c.n * .06))
    if c.n >= 7:
        g = np.clip(c.rgb[..., 1:2] - np.maximum(c.rgb[..., :1], c.rgb[..., 2:]) * .82, 0, 1)
        r_, g_, b_ = c.rgb[..., :1], c.rgb[..., 1:2], c.rgb[..., 2:]
        lum = ((c.rgb.mean(-1, keepdims=True) > .36) & (b_ >= g_) & (r_ > .55 * b_) & (r_ < 1.12 * b_)) | (c.rgb.min(-1, keepdims=True) > .52) | ((c.rgb[..., 1:2] > .93) & (c.rgb[..., :1] < .85))
        e = (lum & (c.m[..., :1] > .5)).astype(np.float32)[..., 0]
        e[int(H * .75):] = 0
        s = cv2.GaussianBlur(cv2.resize(e, (480, 270), interpolation=cv2.INTER_AREA), (0, 0), 14)
        s = cv2.resize(s, (W, H))[..., None] * (2.2 + .5 * (c.t % 2))
        body = c.chars[..., None]
        img = img * (1 - .38 * body * (1 - e[..., None]))
        img = 1 - (1 - np.clip(img, 0, 1)) * (1 - np.clip(s, 0, 1) * hexc('6dff5a'))
        img = img * (1 - e[..., None]) + c.rgb * e[..., None]
        F = Layer()
        ys, xs = np.nonzero(e)
        if len(xs):
            mid = np.median(xs)
            for sel, sd in ((xs < mid, -1), (xs >= mid, 1)):
                x, y = xs[sel].mean(), ys[sel].mean()
                L_ = 260 + 90 * (c.t % 2)
                F.c.drawPath(poly([(x, y - 8), (x + sd * L_, y - 70), (x, y + 8)]), fill('d8ffb8', .9))
        img = over(img, F)
        c.shake(3)
    c.zoom = 1 + .012 * (c.n // 3)
    return c.finish(img, .4)


def candle(L, x, y0, y1, w, t, a=1.0, wick=1.0):
    """The God Candle: a green body with a white-hot core, wicks above and below."""
    g = np.random.default_rng(int(t))
    j = 1 + .05 * g.uniform(-1, 1)
    top, bot = min(y0, y1), max(y0, y1)
    hh = bot - top
    for ww, h, al in ((1.7, '1f9a4c', .45), (1.3, '2fd060', .7), (1.0, '8cff8a', 1), (.62, 'e8ffd8', 1), (.34, 'ffffff', 1)):
        L.c.drawRect(skia.Rect.MakeLTRB(x - w * ww * j, top - hh * .02 * ww, x + w * ww * j, bot + hh * .02 * ww), fill(h, a * al))
    for ww, h in ((.30, '58e070'), (.13, 'ffffff')):
        L.c.drawRect(skia.Rect.MakeLTRB(x - w * ww, top - hh * .42 * wick, x + w * ww, top), fill(h, a))
        L.c.drawRect(skia.Rect.MakeLTRB(x - w * ww, bot, x + w * ww, bot + hh * .22 * wick), fill(h, a))


def aura(c):
    img = c.base()
    u = c.n / c.S.n
    img = dark(c, img, '061a2a', min(.68, .3 + u * .7))
    B = Layer()
    x, y = c.px('pepe', 'Spine')
    fx, fy = c.cam((shots.PEPE_X, 0, 0))
    focus(B.c, x, y, c.slow, h='58e070', n=70, r0=380, jitter=300, a=.35 + .3 * u)
    img = over(img, B, c.chars)
    img = over(img, X.aura(c.m[..., 0], c.n // 2 * 2, 190 + 150 * u, 52 + 26 * u), c.chars)
    F = Layer()
    g = np.random.default_rng(c.seed)
    if u > .38:                                              # the candle takes shape over his hands
        q = min(1, (u - .38) / .4)
        hx = (c.px('pepe', 'LeftHand')[0] + c.px('pepe', 'RightHand')[0]) / 2
        hy = min(c.px('pepe', 'LeftHand')[1], c.px('pepe', 'RightHand')[1])
        candle(F, hx, hy - 20 - 240 * q, hy - 20, 62 * q, c.t, 1, .30)
    for i in range(2 + int(4 * u)):
        a0 = g.uniform(0, 6.283)
        r = g.uniform(260, 620)
        X.bolt(F.c, (x + math.cos(a0) * 130, y + math.sin(a0) * 200), (x + math.cos(a0) * r, y + math.sin(a0) * r), c.seed + i, w=9)
    floaters(F, 5, fx, fy + 60, 900, 900, c.n, n=22, size=34)
    ring(F.c, fx, fy, 200 + (c.n * 45) % 700, 10, 'b8ff9a', .8, .22)
    sfx(F, 'ゴゴゴゴ', 330, 330, 150, -12, h='8cf0a0', out2=None) if c.n > 5 else None
    c.shake(4 + 9 * u)
    return c.finish(over(img, F), .6, .82)


def name(c):
    img = grad([(0, '04140c'), (.5, '0e5a34'), (1, '04140c')])
    B = Layer()
    focus(B.c, W * .32, H * .55, c.slow, h='58e070', n=120, r0=320, jitter=260, a=.9)
    focus(B.c, W * .32, H * .55, c.slow + 4, h='04140c', n=60, r0=420, jitter=260)
    img = c.rgb + (1 - c.a) * over(img, B)
    img = over(img, X.aura(c.m[..., 0], c.n + 90, 260, 60), c.chars)
    T = Layer()
    k, k2 = pop(c.n, 1), pop(c.n, 5)
    if k:
        text(T.c, '必殺', 1480, 470, 400 * k, 'ffffff', '04140c', 46, 'serif', .12, out2='58e070', ow2=80)
    if k2:
        text(T.c, 'GOD CANDLE', 1470, 790, 190 * k2, '8cff8a', '04140c', 34, 'en', .14, out2='ffffff', ow2=54)
        text(T.c, 'ゴッドキャンドル', 1470, 880, 66 * k2, 'ffffff', '04140c', 18, 'jp', .14, space=8)
    c.shake(12 if c.n in (1, 2, 5, 6) else 4)
    return c.finish(over(img, T), .5, .85)


def cracks(c, L, x0, x1, u, seed=2):
    """Glowing cracks racing along the roof from x0 to x1 (metres), u 0..1 of the way."""
    g = np.random.default_rng(seed)
    for b in range(5):
        y = g.uniform(-.25, .25)
        pts = []
        N = 80
        for i in range(int(N * u) + 1):
            f = i / N
            y += g.uniform(-.17, .17)
            P = (x0 + (x1 - x0) * f, y * (1 + b * .25), .01)
            if c.cam.scale(P) > 2600:                        # about to pass behind the camera
                break
            pts.append((*c.cam(P), c.cam.scale(P)))
        for w, h in ((.085, '17131f'), (.050, '58e070'), (.020, 'ffffff')):       # each length as thick as it is near
            for q, r in zip(pts, pts[1:]):
                if max(abs(q[0]), abs(r[0])) < 6000:
                    L.c.drawLine(*map(float, q[:2]), *map(float, r[:2]), stroke(h, w * min(900, r[2]) * (1 - .12 * b)))


def slam(c):
    img = c.base()
    B, F = Layer(), Layer()
    fx, fy = c.cam((shots.PEPE_X + .45, 0, 0))
    if c.n < 4:
        x, y = c.px('pepe', 'LeftHand')
        img = dark(c, img, '061a2a', .6)
        focus(B.c, x, y, c.slow, h='58e070', n=80, r0=300, jitter=260)
        img = over(img, B, c.chars)
        img = over(img, X.aura(c.m[..., 0], c.n, 260, 60), c.chars)
        return c.finish(img, .5)
    k = c.n - 4
    img = dark(c, img, '061a2a', max(.18, .5 - k * .04))
    cracks(c, B, shots.PEPE_X + .35, shots.GIGA_X + 1, min(1, k / 7))
    for i in range(2):
        ring(B.c, fx, fy, 120 + k * 130 - i * 170, max(3, 30 - 3 * k), ('ffffff', '58e070')[i], 1, .30) if 120 + k * 130 - i * 170 > 0 else None
    img = over(img, B, c.chars)
    if k < 8:
        X.burst(F.c, fx, fy - 6, max(40, 260 - 28 * k), c.seed, cols=('1f9a4c', '8cf0a0', 'ffffff'), n=13, sq=.6)
    debris(F, 61, fx, fy, .08 + k * .05, n=22, spread=800, up=620)
    smoke(F.c, X.dust(62, fx, fy + 30, 640, 105, min(1, .1 + k * .06), n=16))
    img = over(img, F, c.m[..., 0])
    T = Layer()
    if k < 12:
        sfx(T, 'ドンッ', 1450, 330, 270, 6, h='8cff8a', out2='ffffff')
    c.shake(28 * max(0, 1 - k / 9))
    return c.finish(over(img, T, c.chars), .5, .85)


def gcu(c):
    img = c.base()
    u = min(1, c.n / 12)
    img = dark(c, img, '061a2a', .35 + .2 * u)
    y = np.linspace(0, 1, H)[:, None, None]
    fl = .88 + .12 * (c.n // 4 % 2)
    img = 1 - (1 - np.clip(img, 0, 1)) * (1 - np.clip((y - .35) / .65, 0, 1) ** 1.6 * u * fl * hexc('58ff7a')).astype(np.float32)
    F = Layer()
    floaters(F, 71, W / 2, H + 60, 1100, 1150, c.n, n=26, size=36)
    for i in range(6):
        g = np.random.default_rng(300 + i)
        x = g.uniform(0, W)
        h = (300 + 500 * u) * g.uniform(.5, 1.2)
        F.c.drawPath(poly([(x - 16, H), (x, H - h), (x + 16, H)]), fill('b8ff9a', .55))
    if c.n >= 11:
        px, py = c.px('giga', 'Head', 1)
        text(F.c, '?', px + 260, py - 10, 250 * pop(c.n, 11), 'ffffff', '17131f', 30, 'en', .1)
    c.shake(4 + 9 * u)
    return c.finish(over(img, F), .45)


def erupt(c):
    x, y = c.cam((shots.GIGA_X, 0, 0))
    s = c.cam.scale((shots.GIGA_X, 0, 0))
    F = Layer()
    if c.n < 4:                                              # a thread of light, silence
        img = dark(c, c.base(), '04101a', .75)
        F.c.drawRect(skia.Rect.MakeLTRB(x - 4 - 5 * c.n, -20, x + 4 + 5 * c.n, y), fill('d8ffb8'))
        ring(F.c, x, y, .8 * s, 9, '58e070', 1, .25)
        return c.finish(over(img, F, c.chars), .6)
    if c.n < 7:
        c.zoom = 1.0
        return c.finish(impact(c, x, y - 1.2 * s, hot='8cff8a', seed=40), .3)
    k = c.n - 7
    img = c.base()
    img = dark(c, img, '0a4a2a', max(.15, .6 - k * .02))
    ww = s * (.9 + 1.15 * (1 - .7 ** (k + 1)))
    B = Layer()
    focus(B.c, x, y - 2 * s, c.slow, h='b8ff9a', n=90, r0=ww + 160, jitter=300, a=.45)
    candle(B, x, -500, y + 10, ww * .62, c.n // 4, 1, 0)
    img = over(img, B, c.m[..., 0])
    gm = c.m[..., 1:2]                                       # Giga as a dark shape inside the white
    img = img * (1 - gm) + hexc('0e3a24') * gm
    for i in range(3):
        yy = y - ((k * 90 + i * 330) % 1100)
        ring(F.c, x, yy, ww * 1.25, 15, 'ffffff', .95, .2, i)
    g = np.random.default_rng(c.seed)
    for i in range(5):
        yy = g.uniform(0, y)
        sd = g.choice([-1, 1])
        X.bolt(F.c, (x + sd * ww * .6, yy), (x + sd * (ww + g.uniform(200, 520)), yy + g.uniform(-240, 240)), c.seed + i, w=12)
    debris(F, 81, x, y, .10 + k * .035, n=30, spread=1150, up=780, size=34)
    smoke(F.c, X.dust(82, x, y + 30, 900, 165, min(.75, .1 + k * .035), n=24), lit='e6ffd8', mid='8cc8a0', ink='1f4a3a')
    c.shake(13 * max(.35, 1 - k / 26))
    T = Layer()
    if k > 3:
        sfx(T, 'ドォォォン', 640, 350, 190, -8, h='ffffff', out2='2fae5a')
    return c.finish(over(over(img, F), T), .7, .84)


def far(c):
    """From across the city: the biggest green candle anyone has ever seen."""
    img = c.base()
    x, y = c.cam((shots.GIGA_X, 0, 6))
    s = c.cam.scale((0, 0, 20))
    u = 1 - .80 ** (c.n + 1)
    top = y - s * 118 * u
    a = np.clip(1 - np.abs(np.arange(W)[None] - x) / 1100, 0, 1)[..., None].astype(np.float32)
    img = img * (1 - .30 * u) + hexc('0a3a3a') * .30 * u
    img = 1 - (1 - np.clip(img, 0, 1)) * (1 - a * .55 * u * hexc('58ff7a'))
    B = Layer()
    focus(B.c, x, (top + y) / 2, c.slow, h='d8ffb8', n=70, r0=560, jitter=260, a=.55)
    # rings torn in the cloud deck
    for i in range(3):
        yy = top + (y - top) * (.12 + .27 * i)
        r = (90 + c.n * 26 + i * 120) * (.6 + .4 * u)
        ring(B.c, x, yy, r, 20 - 3 * i, 'ffffff', .9, .17, i)
    candle(B, x, top, y, 7.2 * s, c.t, 1, .30)
    img = over(img, B)
    F = Layer()
    smoke(F.c, X.dust(95, x, y + 70, 640, 74, min(.7, .1 + c.n * .02), n=34, rise=.7), lit='e6ffd8', mid='9accac', ink='2a5a4a')
    img = over(img, F)
    T = Layer()
    if c.n >= 8:
        k = pop(c.n, 8)
        text(T.c, '+99999%', 1440, 330, 210 * k, '8cff8a', '0a2a1a', 34, 'en', .12, out2='ffffff', ow2=54)
    c.shake(12 * max(.2, 1 - c.n / 20))
    return c.finish(over(img, T), .7, .84)


def smokeshot(c):
    img = c.base()
    F = Layer()
    u = c.n / 26
    g = np.random.default_rng(3)
    p = []
    for i in range(46):                                      # a wall of smoke that thins and drifts off to the left
        x, y, r = g.uniform(-100, W + 100), g.uniform(120, H + 120), g.uniform(120, 290)
        d = g.uniform(.45, 1.15)
        k = max(0, 1 - max(0, u - .10 * d) / (.85 * d))
        p.append((x - 520 * u * d, y - 90 * u, r * k ** .7))
    smoke(F.c, sorted(p, key=lambda q: q[1]), lit='fff0dc', mid='dcb3c4')
    img = over(img, F)
    T = Layer()
    if c.n >= 28:
        k = pop(c.n, 28)
        px, py = c.px('giga', 'Head', 1)
        yy = py - 40 - 2.2 * (c.n - 28)
        text(T.c, '-1', px + 330, yy + 90, 260 * k, 'ff5a5a', '17131f', 32, 'en', .1, out2='ffffff', ow2=52)
    return c.finish(over(img, T), .35)


def shock(c):
    if c.n < 6:
        return c.finish(c.base(), .3)
    img = grad([(0, '10103a'), (.6, '3a3a8a'), (1, '8a8ad0')])
    B = Layer()
    g = np.random.default_rng(5)
    for i in range(110):                                     # the gloom lines
        x = g.uniform(0, W)
        L_ = g.uniform(150, 700)
        B.c.drawPath(poly([(x - g.uniform(1, 5), 0), (x + g.uniform(1, 5), 0), (x, L_ + 14 * (c.t % 2))]), fill('07071e'))
    img = over(img, B)
    keep = c.chars[..., None]
    img = c.rgb * keep + img * (1 - keep)
    T = Layer()
    k = pop(c.n, 7)
    if k:
        sfx(T, 'ガーン', 1470, 250, 215 * k, 9, h='d0d0ff', out2='ffffff')
    x, y = c.px('pepe', 'Head', 1)
    if c.n >= 9:
        DX, yy = 700, 470 + 3 * (c.n - 9)
        T.c.drawPath(poly([(DX, yy - 90), (DX + 36, yy), (DX + 30, yy + 32), (DX, yy + 46), (DX - 30, yy + 32), (DX - 36, yy)]), stroke('17131f', 9))
        T.c.drawPath(poly([(DX, yy - 90), (DX + 36, yy), (DX + 30, yy + 32), (DX, yy + 46), (DX - 30, yy + 32), (DX - 36, yy)]), fill('a8d8ff'))
    if 6 <= c.n < 10:
        c.shake(16)
    return c.finish(over(img, T), .25)


_still = {}


def end(c):
    h = int(c.b(shots.end.HOLD))
    if c.n < h:
        img = c.base()
        L = Layer()
        X.streaks(L.c, c.seed // 2, ['fff0d8'], n=6, ang=-2, y0=300, y1=1000, thick=(2, 5), length=(300, 900), a=.5)
        return c.finish(over(img, L), .4)
    # the picture stops and turns into a painting (the old postcard-memory ending)
    if 'im' not in _still:
        b = X.bloom(c.base(), .88, .4)
        q = (np.clip(b, 0, 1) * 255).astype(np.uint8)
        q = cv2.pyrMeanShiftFiltering(cv2.resize(q, (1280, 720), interpolation=cv2.INTER_AREA), 9, 22)
        q = cv2.resize(q, (W, H), interpolation=cv2.INTER_CUBIC).astype(np.float32) / 255
        g = np.random.default_rng(1)
        st = cv2.GaussianBlur(g.random((H, W)).astype(np.float32), (0, 0), sigmaX=8, sigmaY=2.4)
        st = (st - st.mean()) / st.std()
        lum = q.mean(-1, keepdims=True)
        q = np.clip((q - .5) * 1.12 + .5 + st[..., None] * .018, 0, 1)
        q = q * hexc('ffe6cc') * 1.06
        ln = cv2.dilate((c.rgb.max(-1) < .16).astype(np.float32) * (c.chars > .5), np.ones((2, 2), np.uint8))[..., None]
        _still['im'] = np.clip(q * (1 - ln * .8), 0, 1)
    img = _still['im'].copy()
    k = c.n - h
    z = 1.06 + .0016 * (k // 2 * 2)
    M = cv2.getRotationMatrix2D((W / 2, H / 2), 0, z)
    img = cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    if k < 3:
        img = img + (1 - img) * (.55, .3, .12)[k]
    T = Layer()
    if k >= 8:
        q = pop(c.n, h + 8)
        text(T.c, 'つづく', 1840, 890, 150 * q, 'fff3cf', '17131f', 26, 'serif', 0, align='r', space=6)
        text(T.c, 'TO BE CONTINUED', 1840, 1000, 96, 'fff3cf', '17131f', 20, 'en', .1, align='r')
    img = over(img, T)
    left = c.S.n - c.n
    if left < 10:
        img = img * (left / 10)
    return np.clip(img, 0, 1)


FX = {n[0]: globals().get(n[0]) for n in shots.EDL}
FX['smoke'] = smokeshot


def one(a):
    shot, n, out = a
    cv2.setNumThreads(1)
    img = FX[shot](C(shot, n))
    f = shots.SPAN[shot][0] + n
    cv2.imwrite(f'{out}/{f:04d}.png', (np.clip(img, 0, 1)[:, :, ::-1] * 255 + .5).astype(np.uint8), [cv2.IMWRITE_PNG_COMPRESSION, 1])
    return f


if __name__ == '__main__':
    from multiprocessing import Pool
    out = sys.argv[2]
    os.makedirs(out, exist_ok=True)
    names = [s[0] for s in shots.EDL] if sys.argv[1] == 'all' else sys.argv[1].split(',')
    jobs = [(s, n, out) for s in names for n in ([int(x) for x in sys.argv[3:]] if len(sys.argv) > 3 else range(shots.make(s).n))]
    with Pool(int(os.environ.get('JOBS', 4))) as p:
        for _ in p.imap_unordered(one, jobs, chunksize=4):
            pass
    print('composited', len(jobs))
