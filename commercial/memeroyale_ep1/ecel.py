"""The painter for the episode: Blender's data layers -> inked, cel-shaded plate with a margin (2048 x 1152), character mattes.
ids: 1-9 characters, 10-18 extras, 19 giant (gets haze); 20 floor, 21 plain set, 22 inked set, 23 self-lit set (inked), 24 facades, 25 self-lit far."""
import json
import os
import sys
from concurrent.futures import ThreadPoolExecutor

import cv2
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE + '/../memeroyale_anime')
from cel import hexc, load, srgb  # noqa: E402
OW, OH = 2048, 1152
CH = 20                                                      # ids below this are characters


def lines(d, w, crease):
    z, i, n = np.minimum(d['z'], 1e4), d['id'], d['n']
    H, W = z.shape
    e = np.zeros((H, W), np.float32)
    inked = ((i > 0) & (i < CH)) | (i == 22) | (i == 23)
    char = (i > 0) & (i < CH)
    for dy, dx in ((0, 1), (1, 0)):
        s = lambda q: q[dy:, dx:]
        t = lambda q: q[:H - dy, :W - dx]
        zz = np.minimum(s(z), t(z))
        ch = s(inked) | t(inked)
        ed = (s(i) != t(i)) & ch
        ed |= (np.abs(s(z) - t(z)) > 0.05 * np.maximum(zz, 1) ** 0.85) & ch
        cr = (1 - (s(n) * t(n)).sum(-1) > crease) & ch & ~(s(d['face']) | t(d['face']))
        al = (np.abs(s(d['alb']) - t(d['alb'])).max(-1) > 0.13) & (s(i) == t(i)) & (s(char) & t(char)) & ~(s(d['face']) & t(d['face']))
        e[:H - dy, :W - dx] = np.maximum(e[:H - dy, :W - dx], np.where(ed, 1.0, np.where(cr, 0.62, np.where(al, 0.42, 0))))
    out = np.zeros((H, W), np.float32)
    k0 = H / 1152
    for lv, k in ((1.0, 1.0), (0.62, 0.6), (0.42, 0.42)):
        r = max(.9, w * k * k0)
        m = (e >= lv - 1e-3).astype(np.uint8)
        if lv < 1:                                                             # drop crumbs of crease and paint line
            cn, lb, st, _ = cv2.connectedComponentsWithStats(cv2.dilate(m, np.ones((3, 3), np.uint8)), connectivity=8)
            keep = st[:, cv2.CC_STAT_AREA] > (260 if lv > .5 else 110) * k0 * k0
            keep[0] = False
            m &= keep[lb].astype(np.uint8)
        dist = cv2.distanceTransform(1 - m, cv2.DIST_L2, 3)
        out = np.maximum(out, np.clip(r / 2 + 0.5 - dist, 0, 1))
    return out


def heal(d):
    """Hairline cracks between skin parts show the background through a character: fill them from the nearest skin."""
    z = np.minimum(d['z'], 1e4).astype(np.float32)
    zm = cv2.medianBlur(z, 5)
    im = d['id'].astype(np.float32)
    bad = (z - zm > .02 * np.maximum(zm, 1)) & (cv2.medianBlur(im, 5) < CH) & (zm < 9e3)
    if bad.any():
        g = cv2.dilate(bad.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0
        _, lb = cv2.distanceTransformWithLabels(g.astype(np.uint8), cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
        src = np.zeros(lb.max() + 1, np.int64)
        ok = np.flatnonzero(~g.ravel())
        src[lb.ravel()[ok]] = ok
        ix = src[lb[g]]
        for q in ('z', 'id', 'face', 'n', 'alb', 'sn', 'sun'):
            v = d[q].reshape(-1, *d[q].shape[2:])
            d[q] = d[q].copy()
            d[q][g] = v[ix]
    return d


def paint(d, sun, k, want=True):
    d = heal(d)
    H, W = d['z'].shape
    sun = np.asarray(sun, np.float32)
    ndl = (d['sn'] * sun).sum(-1)
    true = (d['n'] * sun).sum(-1)
    al = srgb(d['alb'])
    vis = d['sun'] > 0.02
    ids = d['id']
    ch = (ids > 0) & (ids < CH)
    img = al.copy()
    if ch.any():
        cs = ((~vis) & (true > 0.02) & ch).astype(np.uint8)
        r = max(3, int(H / 1152 * 9)) | 1
        sh = (ndl < k.get('term', .08)) | (cv2.medianBlur(cv2.morphologyEx(cs, cv2.MORPH_CLOSE, np.ones((r, r), np.uint8)), r) > 0)
        dk = ndl < k.get('deep', -.55)
        s1, s2 = (hexc(h) for h in k['shade'])
        lit = np.asarray(k['lit'] or (1, 1, 1), np.float32)
        mul = np.where(dk[..., None], s2, np.where(sh[..., None], s1, lit))
        if k.get('swap'):                                                      # per-character overrides {id: (shade, deep, lit)}
            for i, (a, b, c) in k['swap'].items():
                m = (ids == int(i))[..., None]
                mul = np.where(m, np.where(dk[..., None], hexc(a if b is None else b), np.where(sh[..., None], hexc(a), np.asarray(c, np.float32))), mul)
        img = np.where(ch[..., None], al * mul, img)
    st = (ids >= 20) & (ids <= 22)
    if st.any():
        tint = np.asarray(k.get('stint') or (1, 1, 1), np.float32)
        mul = np.where((vis & (true > .02))[..., None], tint, tint * hexc(k['sset']))
        img = np.where(st[..., None], al * mul, img)
    fc = ids == 24
    if fc.any():
        img = np.where(fc[..., None], al * np.where(true > .02, 1.0, .78)[..., None], img)
    fc = ids == 25
    if fc.any():
        img = np.where(fc[..., None], al * np.where(true > .02, 1.0, .86)[..., None], img)
    if k.get('haze'):
        col, dist, mx = k['haze']
        f = np.where((ids >= 20) | (ids == 19), mx * (1 - np.exp(-np.maximum(np.minimum(d['z'], 3e3) - 6, 0) / dist)), 0)
        f = np.where((ids == 25) | (ids == 19), f * k.get('far', .45), f)
        f = np.where(ids == 23, f * .4, f)[..., None]
        img = img * (1 - f) + hexc(col) * f
    if k.get('rim') and ch.any():
        col, ang, wd = k['rim']
        wd = wd * H / 1152
        dx, dy = np.cos(np.radians(ang)) * wd, -np.sin(np.radians(ang)) * wd
        z = np.minimum(d['z'], 1e4)
        zs = cv2.warpAffine(z, np.float32([[1, 0, -dx], [0, 1, -dy]]), (W, H), flags=cv2.INTER_NEAREST, borderMode=cv2.BORDER_REPLICATE)
        band = ch & (zs - z > 0.25)
        img = np.where(band[..., None], np.clip(img * .35 + hexc(col) * .75, 0, 1), img)
    if k.get('tint') is not None:
        img = img * np.asarray(k['tint'], np.float32)
    ink = lines(d, k['ink'], k.get('crease', .55))
    a = np.maximum((ids > 0).astype(np.float32), ink)
    near = cv2.dilate(ch.astype(np.uint8), np.ones((5, 5), np.uint8)) > 0
    inkc = np.where(near[..., None], hexc(k.get('inkc', '17131f')), hexc(k.get('inks', '231c40')))
    img = img * (1 - ink[..., None]) + inkc * ink[..., None]
    sil = ids >= CH
    sil |= ids <= 0
    grow = lambda m: cv2.dilate(m.astype(np.uint8), np.ones((5, 5), np.uint8))
    mats = [np.maximum(m.astype(np.float32), ink * grow(m) * sil) for m in (ch, ids == 1, ids == 2)]
    img = np.clip(img, 0, 1)
    sm = lambda q: cv2.resize(q, (OW, OH), interpolation=cv2.INTER_AREA)
    pre = cv2.GaussianBlur(img * a[..., None], (0, 0), .45) if H < 1.6 * OH else img * a[..., None]
    return sm(pre), sm(a.astype(np.float32)), np.stack([sm(m.astype(np.float32)) for m in mats], -1)


if __name__ == '__main__':                               # painter process: "path sunx suny sunz lightjson" lines on stdin
    cv2.setNumThreads(1)

    def one(l):
        p, js = l.split('\t')
        q = json.loads(js)
        d = load(p + '.exr')
        img, a, m = paint(d, q['sun'], q['k'])
        pr = [cv2.IMWRITE_PNG_COMPRESSION, 2]
        cv2.imwrite(p + '_c.png', (np.dstack([img[:, :, ::-1], a]) * 255 + .5).astype(np.uint8), pr)
        cv2.imwrite(p + '_m.png', (np.clip(m, 0, 1) * 255 + .5).astype(np.uint8), pr)
        os.remove(p + '.exr')
        os.replace(p + '.jtmp', p + '.json')
    with ThreadPoolExecutor(2) as ex:
        fs = [ex.submit(one, l.strip('\n')) for l in sys.stdin if l.strip()]
        for f in fs:
            f.result()
