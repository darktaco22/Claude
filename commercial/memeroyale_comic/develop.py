"""Light, paint and print: data layers + Grease Pencil strokes -> one finished comic-painted frame (sRGB 0..1).
Everything works in display values, like a painter mixing on a palette, not in physical light."""
import json
import os
import sys

import cv2
import numpy as np
import OpenEXR
import skia
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import ink as I  # noqa: E402
from ink import hexc, srgb  # noqa: E402


def load(path):
    f = OpenEXR.File(path, separate_channels=True)
    C = {n.replace('ViewLayer.', ''): c.pixels for p in f.parts for n, c in p.channels.items()}
    st = lambda *k: np.stack([C[q] for q in k], -1).astype(np.float32)
    v = C['idm.X' if 'idm.X' in C else 'idm.V'].astype(np.float32)
    i = np.floor(v + .05)
    return dict(vis=st('Combined.R', 'Combined.G', 'Combined.B'), z=np.minimum(C['Depth.Z'].astype(np.float32), 1e4), n=st('Normal.X', 'Normal.Y', 'Normal.Z'),
                al=srgb(st('alb.R', 'alb.G', 'alb.B')), sn=st('sn.R', 'sn.G', 'sn.B') * 2 - 1, id=i.astype(np.int16), face=(v - i) > .15)


def ss(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def rays(J, W, H):
    """Unit vector from the surface to the eye for every pixel (world)."""
    R = np.array(J['view']).T                                     # camera -> world
    f = J['mm'] / 36 * W
    Y, X = np.mgrid[0:H, 0:W].astype(np.float32)
    c = np.stack([(X - W / 2) / f, -(Y - H / 2) / f, -np.ones_like(X)], -1)
    c /= np.linalg.norm(c, axis=-1, keepdims=True)
    return -(c @ R.T).astype(np.float32)


def cavity(z, ids, S):
    """Soft dark where something near stands in front: contact shade from the depth."""
    o = np.zeros_like(z)
    lz = np.log(np.maximum(z, .05))
    for r in (6, 16, 40):
        b = cv2.GaussianBlur(lz, (0, 0), r * S)
        o += np.clip((lz - b) * 9, 0, 1) / 3
    return o


def dabs(im, n, size, seed, ang=None, long=3.2, jit=.05, mask=None, keep=.0, z=None):
    """Repaint a picture with flat brush dabs: big first, small on top; they follow the edges of the picture or a given direction."""
    H, W = im.shape[:2]
    rng = np.random.default_rng(seed)
    im = im.astype(np.float32)
    g = cv2.GaussianBlur(im.mean(-1), (0, 0), max(2, size * .25))
    gx, gy = cv2.Sobel(g, cv2.CV_32F, 1, 0), cv2.Sobel(g, cv2.CV_32F, 0, 1)
    gx2, gy2, gxy = (cv2.GaussianBlur(v, (0, 0), size * .7) for v in (gx * gx, gy * gy, gx * gy))
    th = .5 * np.arctan2(2 * gxy, gx2 - gy2) + np.pi / 2
    co = np.clip(np.sqrt((gx2 - gy2) ** 2 + 4 * gxy ** 2) / (gx2 + gy2 + 1e-6), 0, 1)
    src = (np.clip(im, 0, 1) * 255).astype(np.uint8)
    buf = np.dstack([src, np.full((H, W), 255, np.uint8)]).copy()
    sf = skia.Surface.MakeRasterDirect(skia.ImageInfo.Make(W, H, skia.kRGBA_8888_ColorType, skia.kPremul_AlphaType), buf)
    cv = sf.getCanvas()
    for lv, (k, s) in enumerate(((.35, 1.7), (.65, 1.0), (1.0, .55))):
        m = int(n * k)
        xs, ys = rng.uniform(0, W - 1, m), rng.uniform(0, H - 1, m)
        bl = cv2.GaussianBlur(im, (0, 0), max(.8, size * s * .22))
        c = bl[ys.astype(int), xs.astype(int)] + rng.normal(size=(m, 1)) * jit + rng.normal(size=(m, 3)) * jit * .5
        a = th[ys.astype(int), xs.astype(int)]
        q = co[ys.astype(int), xs.astype(int)]
        if ang is not None:
            a = np.where(q > .55, a, ang + rng.normal(size=m) * .18)
        w = size * s * rng.uniform(.55, 1.2, m)
        h = w / long * rng.uniform(.7, 1.5, m)
        if mask is not None:
            go = mask[ys.astype(int), xs.astype(int)] > .5
        else:
            go = np.ones(m, bool)
        p = skia.Paint(AntiAlias=True)
        for x, y, t, ww, hh, cc in zip(xs[go], ys[go], a[go], w[go], h[go], np.clip(c[go], 0, 1)):
            dx, dy = np.cos(t), np.sin(t)
            p.setColor4f(skia.Color4f(float(cc[0]), float(cc[1]), float(cc[2]), .88))
            path = skia.Path()
            j = .18 * hh
            path.addPoly([skia.Point(x - dx * ww / 2 - dy * hh / 2, y - dy * ww / 2 + dx * hh / 2), skia.Point(x + dx * ww / 2 - dy * (hh / 2 - j), y + dy * ww / 2 + dx * (hh / 2 - j)),
                          skia.Point(x + dx * ww / 2 + dy * hh / 2, y + dy * ww / 2 - dx * hh / 2), skia.Point(x - dx * ww / 2 + dy * (hh / 2 - j), y - dy * ww / 2 - dx * (hh / 2 - j))], True)
            cv.drawPath(path, p)
    del cv, sf
    return buf[:, :, :3].astype(np.float32) / 255


def hatch(W, H, per, ang, seed=0, wob=1.5):
    Y, X = np.mgrid[0:H, 0:W].astype(np.float32)
    c, s = np.cos(np.radians(ang)), np.sin(np.radians(ang))
    u, v = X * c + Y * s, Y * c - X * s
    u = u + wob * np.sin(v / (per * 5.3) + seed) + wob * .6 * np.sin(v / (per * 2.1) + seed * 2)
    return np.abs(u / per - np.round(u / per)) * 2, v


def split(im, k):
    """Out of focus the printer's way: the plates slide apart (k = pixels, a map or a number) instead of blurring."""
    H, W = im.shape[:2]
    Y, X = np.mgrid[0:H, 0:W].astype(np.float32)
    k = np.broadcast_to(np.asarray(k, np.float32), (H, W))
    o = im.copy()
    o[..., 0] = cv2.remap(im[..., 0], X - k, Y - k * .25, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    o[..., 2] = cv2.remap(im[..., 2], X + k, Y + k * .25, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    return o


def screen(a, b):
    return 1 - (1 - a) * (1 - np.clip(b, 0, 1))


LOOK = dict(amb='3a2a78', key='ffd9a0', rim='ff3fa4', fill='2f7bff', kk=1.0, kr=1.0, kf=.5, ink='1a0f38', dot='ffffff', haze=('e88a9a', 200, .85), sky=('2a1f6e', 'd0508c', 'ffb56b'), spec=.35)


def sky(W, H, look, seed, hz=.72, ang=-.28):
    """Painted sky: colour bands pulled in long slanted strokes."""
    c = [hexc(v) for v in look['sky']]
    Y, X = np.mgrid[0:H, 0:W].astype(np.float32)
    t = (Y + (X - W / 2) * np.tan(ang) * .5) / (H * hz)
    rng = np.random.default_rng(seed)
    n = cv2.resize(rng.normal(size=(14, 5)).astype(np.float32), (W * 2, H * 2), interpolation=cv2.INTER_CUBIC)
    M = cv2.getRotationMatrix2D((W, H), np.degrees(-ang), 1)
    n = cv2.warpAffine(n, M, (W * 2, H * 2), borderMode=cv2.BORDER_REFLECT)[H // 2:H // 2 + H, W // 2:W // 2 + W]
    t = np.clip(t + n * .13, 0, 1) * (len(c) - 1)
    im = np.zeros((H, W, 3), np.float32)
    for i in range(len(c)):
        im += np.clip(1 - np.abs(t - i), 0, 1)[..., None] * c[i]
    return im + (n > .7)[..., None] * .07


def character(d, J, look, S, seed, mask):
    H, W = d['z'].shape
    C_ = look.get('clear', 1.0)                                      # 0: the soft first version, 1: clean drawn figures (user, 2027-01-01)
    mixc = lambda a, b: a + (b - a) * C_
    L = np.array(J['lights'], np.float32)
    N, al = d['sn'], d['al'].copy()
    if C_:                                                         # the drawing inside the figure: folds, seams, eyes a little firmer
        m_ = mask.astype(np.float32)
        b = cv2.GaussianBlur(al * m_[..., None], (0, 0), 2.2 * S) / np.maximum(cv2.GaussianBlur(m_, (0, 0), 2.2 * S), .05)[..., None]
        al = np.clip(al + (al - b) * .75 * C_, 0, 1)
    N = N / (np.linalg.norm(N, axis=-1, keepdims=True) + 1e-6)
    V = rays(J, W, H)
    tl = np.einsum('hwk,lk->hwl', d['n'], L)
    vis = ((d['vis'] > .02) | (tl < .16)).astype(np.uint8)             # where the surface itself turns away the soft normal decides, not the ray
    r = max(3, int(13 * S)) | 1
    vis = np.stack([cv2.GaussianBlur(cv2.medianBlur(vis[..., i], r).astype(np.float32), (0, 0), 1.2 * S) for i in range(3)], -1)
    dl = np.einsum('hwk,lk->hwl', N, L)
    k = ss(mixc(-.08, .06), mixc(.34, .20), dl[..., 0]) * vis[..., 0]
    if C_:                                                         # no blots of shadow on the white of an eye
        ey = d['face'] & (d['al'].min(-1) > .72)
        k = np.where(ey, np.maximum(k, .86), k)
    k2 = ss(.45, .95, dl[..., 0]) * vis[..., 0]
    f = ss(-.1, .9, dl[..., 2]) * vis[..., 2]
    nv = np.clip((N * V).sum(-1), 0, 1)
    r = ss(mixc(.05, .12), mixc(.30, .24), dl[..., 1]) * ss(.78, .42, nv) * vis[..., 1]
    hv = V + L[0]
    hv /= np.linalg.norm(hv, axis=-1, keepdims=True)
    sp = np.clip((N * hv).sum(-1), 0, 1) ** 38 * vis[..., 0]
    cav = cavity(np.where(mask, d['z'], 30), d['id'], S)
    amb, key, fil, rim = (hexc(look[q]) for q in ('amb', 'key', 'fill', 'rim'))
    if C_:                                                         # dark cloth and iron keep their drawing: the lowest tones are lifted
        lu = al.max(-1, keepdims=True)
        al = np.where(d['face'][..., None], al, al * (1 + C_ * .55 * np.clip(1 - lu / .55, 0, 1)) + C_ * .05 * np.clip(1 - lu / .4, 0, 1))
    g = al.mean(-1, keepdims=True)
    al = np.clip(g + (al - g) * mixc(1.12, 1.24), 0, 1)
    sh = al * amb * mixc(1.55, 1.75) + amb * .10                                # shadow: the paint swims in the ambient colour
    li = al * key * (1.0 + .16 * k2[..., None])
    im = sh * (1 - .45 * cav[..., None])
    im = screen(im, al * fil * (f * look['kf'])[..., None] * 1.3 + fil * (f * look['kf'] * .10)[..., None])
    im = im * (1 - (k * look['kk'])[..., None]) + li * (k * look['kk'])[..., None]
    term = (4 * k * (1 - k))[..., None]                            # the edge of the light glows
    im = np.clip(im * (1 + .22 * term * (hexc(look.get('edge', 'ff5a3c')) * 1.6 - .5)), 0, 1)
    face = d['face']
    im = screen(im, sp[..., None] * look['spec'] * key * np.where(face, .6, 1)[..., None])
    im = im * (1 - r[..., None] * look['kr']) + (rim * (.72 + .28 * al / (al.max(-1, keepdims=True) + .05))) * r[..., None] * look['kr']
    # print marks live inside the light: pale dots where the key falls off, hatching in the dark
    per = look.get('per', 9) * S
    fm = np.where(face, .45, 1.0)
    dt = I.dots(np.clip(.62 * ss(.02, .45, dl[..., 0]) * ss(.95, .35, dl[..., 0]), 0, 1) * vis[..., 0], per, 30)
    im = np.clip(im + (key - .25) * (dt * mixc(.15, .08) * fm)[..., None], 0, 1)
    dk = I.dots(ss(.15, -.6, dl[..., 0]) * .55 * (1 - f * .6), per, 75)
    im = im * (1 - (dk * mixc(.30, .14) * fm)[..., None])
    hu, _ = hatch(W, H, 10 * S, 52, seed)
    ht = np.clip((.16 + .5 * ss(.25, .9, cav) * 1 + .22 * ss(-.2, -.9, dl[..., 0]) - hu) * 4, 0, 1) * (1 - k) * (1 - r)
    ht *= np.clip(ss(.30, .8, cav) + ss(-.35, -.8, dl[..., 0]) * .8, 0, 1)
    im = im * (1 - (ht * mixc(.55, .30) * fm)[..., None]) + hexc(look['ink']) * (ht * mixc(.55, .30) * fm)[..., None]
    return im, dict(k=k, r=r, dl=dl)


def sunlit(v, dl):
    """Which of the three suns reach a surface, 0..1. One sample a pixel follows only ONE of the suns, so the raw picture is a dither of red, green and blue;
    its local mean is the true light (cosine x visible), and divided by the cosine it is the visibility."""
    s = max(1.9, 2.4 * v.shape[0] / 1006)
    m = cv2.GaussianBlur(np.minimum(v, 8).astype(np.float32), (0, 0), s)
    return ss(.28, .66, m / np.maximum(cv2.GaussianBlur(np.clip(dl, 0, 1).astype(np.float32), (0, 0), s), .04)) * (dl > 0)


def setpaint(d, J, look, S, seed, mask):
    """Sets: lit flat planes, air between them, then brush dabs."""
    al = d['al'].copy()
    L = np.array(J['lights'], np.float32)
    dl = np.einsum('hwk,lk->hwl', d['n'], L)
    vis = sunlit(d['vis'], dl)
    k = np.clip(dl[..., 0], 0, 1) ** .6 * vis[..., 0]
    r = np.clip(dl[..., 1], 0, 1) * vis[..., 1]
    f = np.clip(dl[..., 2], 0, 1) * vis[..., 2]
    amb, key, fil, rim = (hexc(look[q]) for q in ('amb', 'key', 'fill', 'rim'))
    tint = hexc(look.get('setink', 'ffffff'))
    sat = al.max(-1) - al.min(-1)
    lit = ((al.mean(-1) > .5) & (sat > .22)).astype(np.float32) * look.get('win', .0)
    al = al * tint
    im = al * amb * 1.5 + amb * .08
    im = screen(im, al * fil * f[..., None] * look['kf'] * 1.2)
    im = im * (1 - k[..., None]) + al * key * k[..., None] * 1.05
    im = screen(im, al * rim * r[..., None] * .55)
    im = im * (1 - lit[..., None]) + d['al'] * lit[..., None]
    gl = d['id'] == 23                                              # the Glitch: near black, its edges burn, the air hides it less
    im = np.where(gl[..., None], screen(np.clip(im * .62, 0, 1), rim * (r ** .8 * .62)[..., None] + fil * (f * .20)[..., None]), im)
    em = ((d['id'] == 27) | (d['id'] == 28))[..., None]
    lamp = np.clip(d['al'] * look.get('glow', 1.15), 0, 1)
    if look.get('blackout'):                                        # the lamps are out from (near) to (far) metres on: [from, to, what is left]
        b0, b1, lf = look['blackout']
        k0 = (ss(b0, b0 * 1.12 + 2, d['z']) * (1 - ss(b1, b1 * 1.1 + 2, d['z'])) * (d['id'] == 27))[..., None] * (1 - lf)
        lamp = lamp * (1 - k0) + amb * .10 * k0
    im = np.where(em, lamp, im)
    hz, dist, mx = look['haze']
    a = mx * (1 - np.exp(-np.maximum(d['z'] - look.get('near', 6), 0) / dist))
    a = np.where(gl | (d['id'] == 28), a * look.get('glhaze', .5), a)
    a = np.where(em[..., 0], a * look.get('emhaze', .45), a)
    hc = hexc(hz)
    if look.get('hazes'):                                           # air that changes colour with height: [(metres, colour), ...]
        h = J['cam'][2] - rays(J, d['z'].shape[1], d['z'].shape[0])[..., 2] * np.minimum(d['z'], 400)
        zs, cs = zip(*look['hazes'])
        hc = np.stack([np.interp(h, zs, [hexc(c)[i] for c in cs]) for i in range(3)], -1).astype(np.float32)
    im = im * (1 - a[..., None]) + hc * a[..., None]
    return im


def wet(im, d, J, look, W, H, S, seed):
    """Wet road: what shines above is pulled down the street in long streaks."""
    road = d['id'] == 26
    if not road.any():
        return im
    R = np.array(J['view'])
    v = -rays(J, W, H)
    v[..., 2] = np.abs(v[..., 2])
    c = v @ R.T
    f = J['mm'] / 36 * W
    X, Y = c[..., 0] / -c[..., 2] * f + W / 2, -c[..., 1] / -c[..., 2] * f + H / 2
    w = np.random.default_rng(seed).normal(size=(H // 10 + 2, W // 50 + 2)).astype(np.float32)
    X = X + cv2.resize(w, (W, H), interpolation=cv2.INTER_CUBIC) * 9 * S
    src = cv2.GaussianBlur(np.where(road[..., None], 0, im).astype(np.float32), (0, 0), sigmaX=3 * S, sigmaY=26 * S)
    q = cv2.remap(src, X.astype(np.float32), Y.astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
    return np.where(road[..., None], screen(im * .8, q * look.get('wet', .8)), im)


def develop(path, look, seed=0, back=None, keep_ink=.62, focus=None, only=None):
    """-> dict(rgb, a (character matte), bg (painted background)). back: an already painted background picture to use instead of this file's set."""
    look = dict(LOOK, **look)
    d = load(path + '.exr')
    J = json.load(open(path + '.json'))
    W, H = J['res']
    J['strokes'] = I.inframe(J['strokes'], W, H)
    zx = cv2.dilate(np.clip(d['z'], 0, 1e4).astype(np.float32), np.ones((int(9 * W / 2400) | 1,) * 2))      # a line that lies wholly behind what the picture shows is not drawn

    def seen(s):
        q = np.array(s['p'], np.float32)
        q = q[(q[:, 0] >= 0) & (q[:, 0] < W) & (q[:, 1] >= 0) & (q[:, 1] < H)].astype(int)
        return not len(q) or bool((zx[q[:, 1], q[:, 0]] > .985 * s['z'] - .05).any())
    J['strokes'] = [s for s in J['strokes'] if seen(s)]
    S = H / 1006
    rng = np.random.default_rng(seed)
    ch = (d['id'] > 0) & (d['id'] < 20)
    st = d['id'] >= 20
    if back is None:
        bg = sky(W, H, look, seed)
        if st.any():
            sp = setpaint(d, J, look, S, seed, st)
            bg = np.where(st[..., None], sp, bg)
            bg = wet(bg, d, J, look, W, H, S, seed)
            m = cv2.dilate(ch.astype(np.uint8), np.ones((9, 9)))            # fill behind the figure so that dabs do not pick up a hole
            if ch.any():
                small = cv2.inpaint((np.clip(cv2.resize(bg, (W // 4, H // 4)), 0, 1) * 255).astype(np.uint8), cv2.resize(m, (W // 4, H // 4), interpolation=cv2.INTER_NEAREST), 5, cv2.INPAINT_TELEA)
                bg = np.where(m[..., None] > 0, cv2.resize(small, (W, H)).astype(np.float32) / 255, bg)
        fl = cv2.pyrMeanShiftFiltering((cv2.resize(np.clip(bg, 0, 1).astype(np.float32), (W // 2, H // 2), interpolation=cv2.INTER_AREA) * 255).astype(np.uint8), 9, 22)
        fl = cv2.resize(fl, (W, H), interpolation=cv2.INTER_CUBIC).astype(np.float32) / 255
        pa = dabs(fl, look.get('ndab', 2600), look.get('dab', 74) * S, seed // 3, ang=look.get('dang', -.28), jit=.016, long=2.3)
        e = cv2.GaussianBlur(np.abs(bg - cv2.GaussianBlur(bg.astype(np.float32), (0, 0), 5 * S)).max(-1), (0, 0), 1.5 * S)
        kp = ss(.03, .12, e)[..., None] * look.get('crisp', .8)
        bg = pa * (1 - kp) + bg * kp
        g = np.array(J['strokes'], object)
        L = [s for s in J['strokes'] if s['z'] > 0 and len(s['p']) > 1 and st[min(H - 1, max(0, int(s['p'][len(s['p']) // 2][1]))), min(W - 1, max(0, int(s['p'][len(s['p']) // 2][0])))]] if st.any() else []
        if L:
            L = [s for s in L if rng.random() < look.get('setlines', .5)]
            lay = I.lines([(s['p'], float(np.exp(-s['z'] / look.get('linefar', 60)))) for s in L if s['z'] < look.get('linefar', 60) * 2.3], (W, H), S, seed)
            bg = bg * (1 - lay[..., None] * .6) + hexc(look['ink']) * lay[..., None] * .6
        z = np.where(st, d['z'], 1e4)
        if focus:
            bg = split(bg, np.clip(np.abs(np.log(np.maximum(z, .1) / focus)) * 3.2, 0, look.get('ca', 7)) * S)
    else:
        bg = back
    out = bg
    if ch.any():
        cl = look.get('clear', 1.0)
        mb = .45 - .33 * cl                                         # how much of the figure is brushed over
        im, info = character(d, J, look, S, seed, ch)
        im = dabs(im, 2600, 26 * S, seed // 2 + 7, jit=.014, mask=(ch & ~cv2.dilate(d['face'].astype(np.uint8), np.ones((3, 3))).astype(bool)), long=3.6) * mb + im * (1 - mb)
        if cl:                                                      # the last touch of the pencil sharpener, inside the figure only
            m_ = ch.astype(np.float32)
            b = cv2.GaussianBlur(im.astype(np.float32) * m_[..., None], (0, 0), 1.6 * S) / np.maximum(cv2.GaussianBlur(m_, (0, 0), 1.6 * S), .05)[..., None]
            im = np.clip(im + (im - b) * .55 * cl, 0, 1)
        V = np.array(J['view'])
        s = V @ np.array(J['lights'][0])
        s2 = np.array([s[0], -s[1]])
        s2 /= np.hypot(*s2) + 1e-6
        nb = cv2.dilate(ch.astype(np.uint8), np.ones((15, 15)))
        on = lambda q: any(nb[min(H - 1, max(0, int(y))), min(W - 1, max(0, int(x)))] for x, y in (q['p'][0], q['p'][len(q['p']) // 2], q['p'][-1]))
        cs = [q for q in J['strokes'] if on(q) and (q['l'] == 'sil' or rng.random() < keep_ink)]          # only what touches a figure gets the slow brush
        idc = np.where(ch, d['id'], 0)
        if cl:                                                      # a figure far away is drawn with a finer pen, or it drowns in its own ink
            px = lambda q: J['mm'] / 36 * W / max(q['z'], .3) / S        # pixels a metre
            pen = np.zeros((H, W), np.float32)
            for lo, hi, w_ in ((380, 1e9, 1.22), (190, 380, .85), (0, 190, .52)):
                g_ = [q for q in cs if lo <= px(q) < hi and (w_ > 1 or q['l'] == 'sil' or rng.random() < (.55 if w_ > .6 else .25))]
                if g_:
                    pen = np.maximum(pen, I.pen(g_, idc, s2, (W, H), S, look.get('pen', 3.6) * w_, seed))
        else:
            pen = I.pen(cs, idc, s2, (W, H), S * 1.0, look.get('pen', 3.6), seed)
        a = cv2.GaussianBlur(ch.astype(np.float32), (0, 0), (.8 - .3 * cl) * S)[..., None]
        near = cv2.dilate(ch.astype(np.uint8), np.ones((9, 9)))
        pen = pen * near * (1 - .85 * ss(.3, .9, cv2.dilate(info['r'], np.ones((7, 7)))))           # no ink where the rim light burns
        pen = pen[..., None] * (.92 + .06 * cl)
        off = np.float32([[1, 0, 2.2 * S], [0, 1, 1.0 * S]])                                         # a colour plate that missed
        gh = cv2.warpAffine(ch.astype(np.float32), off, (W, H)) * (1 - ch)
        out = out * (1 - gh[..., None] * (.55 - .2 * cl)) + hexc(look['rim']) * gh[..., None] * (.55 - .2 * cl)
        if cl:                                                      # a hair of light round the figure, outside the ink: it stands off the painting
            m_ = ch.astype(np.uint8)
            w_ = np.clip(cv2.GaussianBlur(cv2.dilate(m_, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * round(3.4 * S) + 1,) * 2)).astype(np.float32), (0, 0), .9 * S), 0, 1) * (1 - m_)
            w_ = w_ * np.clip(1.3 - d['z'].clip(0, 400) * 0 - cv2.GaussianBlur(np.where(ch, d['z'], 0).astype(np.float32), (0, 0), 6 * S) / np.maximum(cv2.GaussianBlur(m_.astype(np.float32), (0, 0), 6 * S), .05) / 22, 0, 1)
            out = screen(out, (w_ * .34 * cl)[..., None] * (hexc(look['key']) * .6 + .4))
        out = out * (1 - a) + im * a
        out = out * (1 - pen) + hexc(look['ink']) * pen
    return dict(rgb=np.clip(out, 0, 1), a=ch, bg=bg, d=d, J=J)


def finish(im, look=None, seed=0, grain=.018, fig=None):
    """The whole picture once more: light blooms, a breath of paper, deep corners."""
    H, W = im.shape[:2]
    im = im.astype(np.float32)
    b = np.clip(im - .62, 0, 1)
    im = screen(im, cv2.GaussianBlur(b, (0, 0), H / 90) * .7 + cv2.GaussianBlur(b, (0, 0), H / 18) * .6)
    Y, X = np.mgrid[-1:1:H * 1j, -1:1:W * 1j].astype(np.float32)
    v = 1 - .30 * np.clip(X * X * .7 + Y * Y * .6 - .25, 0, 1)
    im = im * v[..., None]
    im = np.clip(im * 1.04 - .012, 0, 1)
    n = np.random.default_rng(seed).normal(size=(H // 2, W // 2)).astype(np.float32)
    g = grain if fig is None else (grain * (1 - .6 * cv2.GaussianBlur(fig.astype(np.float32), (0, 0), 2)))[..., None]
    return np.clip(im + cv2.resize(n, (W, H))[..., None] * g, 0, 1)
