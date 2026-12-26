"""The painter: Blender's data layers -> an inked, cel-shaded frame. paint(exr, look) returns (rgb 0..1 sRGB, alpha, info), 1920x1080."""
import cv2
import numpy as np
import OpenEXR


def hexc(h):
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], np.float32) / 255


def ids(v):
    i = np.floor(v + 0.05)
    return dict(id=i.astype(np.int16), face=(v - i) > 0.15)


def load(path):
    f = OpenEXR.File(path, separate_channels=True)
    C = {}
    for p in f.parts:
        for n, c in p.channels.items():
            C[n.replace('ViewLayer.', '')] = c.pixels
    st = lambda *k: np.stack([C[q] for q in k], -1).astype(np.float32)
    col = [k for k in C if k.startswith('Combined.')]
    return dict(sun=C['Combined.R'].astype(np.float32), a=C['Combined.A'].astype(np.float32), z=C['Depth.Z'].astype(np.float32), n=st('Normal.X', 'Normal.Y', 'Normal.Z'),
                alb=st('alb.R', 'alb.G', 'alb.B'), sn=st('sn.R', 'sn.G', 'sn.B') * 2 - 1, **ids(C['idm.X' if 'idm.X' in C else 'idm.V'].astype(np.float32)))


def srgb(x):
    x = np.clip(x, 0, 1)
    return np.where(x <= .0031308, x * 12.92, 1.055 * x ** (1 / 2.4) - .055).astype(np.float32)


# shadow paint: multiply colour per character; anime shadows shift hue, they don't just darken
SHADE = {1: ('8a86c8', '5e58a4'), 2: ('8f8fb0', '62628a'), 3: ('9a7fa8', '6e5688')}


def lines(d, w, crease=0.55):
    """Ink: silhouettes and overlaps (id, depth steps), creases (true surface normal), paint borders on characters."""
    z, i, n, a = np.minimum(d['z'], 1e4), d['id'], d['n'], d['a']
    H, W = z.shape
    e = np.zeros((H, W), np.float32)
    for dy, dx in ((0, 1), (1, 0)):
        s = lambda q: q[dy:, dx:]
        t = lambda q: q[:H - dy, :W - dx]
        zz = np.minimum(s(z), t(z))
        ch = ((s(i) > 0) & (s(i) < 10)) | ((t(i) > 0) & (t(i) < 10)) | ((np.maximum(s(i), t(i)) >= 22) & (np.minimum(s(i), t(i)) >= 1) & (np.minimum(s(i), t(i)) < 24))      # a character or the roof set
        ed = (s(i) != t(i)) & ch
        ed |= (np.abs(s(z) - t(z)) > 0.045 * np.maximum(zz, 1) ** 0.8) & ch
        cr = (1 - (s(n) * t(n)).sum(-1) > crease) & ch & ~(s(d['face']) | t(d['face']))
        al = (np.abs(s(d['alb']) - t(d['alb'])).max(-1) > 0.10) & (s(i) == t(i)) & ch & ~(s(d['face']) & t(d['face']))
        e[:H - dy, :W - dx] = np.maximum(e[:H - dy, :W - dx], np.where(ed, 1.0, np.where(cr, 0.62, np.where(al, 0.42, 0))))
    out = np.zeros((H, W), np.float32)
    for lv, k in ((1.0, 1.0), (0.62, 0.62), (0.42, 0.5)):
        r = max(1, w * k)
        m = (e >= lv - 1e-3).astype(np.uint8)
        if lv == 0.62:                                                         # drop crumbs of crease line
            cn, lb, st, _ = cv2.connectedComponentsWithStats(cv2.dilate(m, np.ones((3, 3), np.uint8)), connectivity=8)
            keep = st[:, cv2.CC_STAT_AREA] > 260
            keep[0] = False
            m &= keep[lb].astype(np.uint8)
        dist = cv2.distanceTransform(1 - m, cv2.DIST_L2, 3)
        out = np.maximum(out, np.clip(r / 2 + 0.5 - dist, 0, 1))
    return out


def paint(d, sun, look=None, want_mattes=False):
    """look: ink (px at 1080p), term (shadow threshold), rim (colour, dir, width) or None, tint (multiply), shade (override), lit (key colour)."""
    k = dict(ink=2.6, term=0.08, deep=-0.55, rim=None, tint=None, shade={}, lit=None, crease=0.55, cast=True, haze=('f98f8e', 120, .84))
    k.update(look or {})
    H, W = d['z'].shape
    sun = np.asarray(sun, np.float32)
    ndl = (d['sn'] * sun).sum(-1)
    al = srgb(d['alb'])
    vis = d['sun'] > 0.02
    true = (d['n'] * sun).sum(-1)
    img = al.copy()
    ids = d['id']
    for i in np.unique(ids):
        m = ids == i
        if i <= 0:
            continue
        if i < 10:
            s1, s2 = (hexc(h) for h in k['shade'].get(int(i), SHADE.get(int(i), ('8a8ab8', '5c5c90'))))
            sh = ndl < k['term']
            if k['cast']:
                cs = ((~vis) & (true > 0.02) & m).astype(np.uint8)                 # a cast shadow (hat brim, arm), cleaned of sculpt speckle
                r = max(3, int(H / 1080 * 9)) | 1
                sh |= cv2.medianBlur(cv2.morphologyEx(cs, cv2.MORPH_CLOSE, np.ones((r, r), np.uint8)), r) > 0
            dk = ndl < k['deep']
            mul = np.where(dk[..., None], s2, np.where(sh[..., None], s1, 1.0))
        else:
            s1 = hexc(k['shade'].get(int(i), ('7f78b4',))[0])
            if i == 24:                                                          # towers: the sides away from the sun
                vis_ = true > 0.02
            else:
                vis_ = vis
            mul = np.where((~vis_)[..., None], s1, 1.0)
        img = np.where(m[..., None], al * mul, img)
        if k['lit'] is not None and i < 10:
            img = np.where((m & ~sh)[..., None], img * np.asarray(k['lit'], np.float32), img)
    if k['haze'] is not None:                                                    # air between here and the city
        col, dist, mx = k['haze']
        f = np.where(ids >= 24, mx * (1 - np.exp(-np.minimum(d['z'], 2e3) / dist)), 0)[..., None]
        img = img * (1 - f) + hexc(col) * f
    if k['rim']:
        # rim light: a band of even width just inside the silhouette on the side facing the light (screen space, like painted anime)
        col, ang, wd = k['rim']
        ch = ((ids > 0) & (ids < 10)).astype(np.uint8)
        dx, dy = np.cos(np.radians(ang)) * wd * H / 1080, -np.sin(np.radians(ang)) * wd * H / 1080
        z = np.minimum(d['z'], 1e4)
        M = np.float32([[1, 0, -dx], [0, 1, -dy]])
        zs = cv2.warpAffine(z, M, (W, H), flags=cv2.INTER_NEAREST, borderMode=cv2.BORDER_REPLICATE)
        band = (ch > 0) & (zs - z > 0.25)
        img = np.where(band[..., None], np.clip(img * 0.35 + hexc(col) * 0.75, 0, 1), img)
    if k['tint'] is not None:
        img = img * np.asarray(k['tint'], np.float32)
    ink = lines(d, k['ink'] * H / 1080, k['crease'])
    a = (ids > 0).astype(np.float32)
    a = np.maximum(a, ink)
    inkc = np.where((cv2.dilate(((ids > 0) & (ids < 10)).astype(np.uint8), np.ones((5, 5), np.uint8)) > 0)[..., None], hexc('17131f'), hexc('2b2350'))
    img = img * (1 - ink[..., None]) + inkc * ink[..., None]
    near = [cv2.dilate(m.astype(np.uint8), np.ones((5, 5), np.uint8)) for m in (ids == 1, ids == 2, (ids > 2) & (ids < 10))]
    sil = ((ids <= 0) | (ids >= 10))
    mats = [np.maximum((ids == i).astype(np.float32) if i < 3 else ((ids > 2) & (ids < 10)).astype(np.float32), ink * n * sil) for i, n in zip((1, 2, 3), near)]
    small = lambda q: cv2.resize(q, (1920, 1080), interpolation=cv2.INTER_AREA)
    img, a = small(img * a[..., None]), small(a)
    return (img, a, np.stack([small(m) for m in mats], -1)) if want_mattes else (img, a)


if __name__ == '__main__':                               # painter process: frame numbers on stdin, three at a time
    import json
    import os
    import sys
    from concurrent.futures import ThreadPoolExecutor
    out, sun, lk = sys.argv[1], json.loads(sys.argv[2]), json.loads(sys.argv[3])
    if 'shade' in lk:
        lk['shade'] = {int(k): v for k, v in lk['shade'].items()}
    lk.setdefault('rim', ('ffe0a8', 30, 5))
    cv2.setNumThreads(1)

    def one(n):
        d = load(f'{out}/{n}.exr')
        img, a, m = paint(d, sun, lk, True)
        cv2.imwrite(f'{out}/{n}_c.png', (np.dstack([img[:, :, ::-1], a]) * 255 + .5).astype(np.uint8), [cv2.IMWRITE_PNG_COMPRESSION, 2])
        cv2.imwrite(f'{out}/{n}_m.png', (np.clip(m, 0, 1) * 255 + .5).astype(np.uint8), [cv2.IMWRITE_PNG_COMPRESSION, 2])
        os.remove(f'{out}/{n}.exr')
        os.replace(f'{out}/{n}.jtmp', f'{out}/{n}.json')
    with ThreadPoolExecutor(2) as ex:
        fs = [ex.submit(one, l.strip()) for l in sys.stdin if l.strip()]
        for f in fs:
            f.result()
