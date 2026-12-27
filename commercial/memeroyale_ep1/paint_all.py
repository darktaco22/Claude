"""python3 paint_all.py [uid ...] : any game texture -> flat anime paint. Colours are clustered in Lab with lightness held back (baked shading
drops out), then every texel takes the vote of its neighbours in 3D, so there are no seams or specks. Fine vote on the face."""
import json
import os
import sys
from multiprocessing import Pool

import cv2
import numpy as np
from scipy.ndimage import distance_transform_edt
from scipy.spatial import cKDTree
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE]
from cast import CAST  # noqa: E402
EP = os.environ.get('EP', '/root/ep1')
S = 1536
# clusters, vote radius body / face (m), face = above this height and in front of y
P = dict(whale=(7, .016, .007), triplet=(5, .016, .006), goat=(8, .012, .006), slerf=(6, .016, .006), pippin=(8, .012, .006), zcat=(7, .012, .006),
         bonk=(4, .02, .007), popcat=(5, .02, .008), thisisfine=(4, .018, .006), troll=(5, .015, .006), lmao=(6, .016, .006), wojak=(6, .016, .006))
FACEZ = 1.0


def raster(uv, tri_co, S):
    sys.path.insert(0, HERE + '/../memeroyale_anime')
    import numba as nb

    @nb.njit
    def go(uv, tri_co, S):
        pos = np.zeros((S, S, 3), np.float32)
        ok = np.zeros((S, S), np.uint8)
        for t in range(len(uv)):
            u = uv[t, :, 0] * S - 0.5
            v = (1 - uv[t, :, 1]) * S - 0.5
            d = (v[1] - v[2]) * (u[0] - u[2]) + (u[2] - u[1]) * (v[0] - v[2])
            if abs(d) < 1e-9:
                continue
            for y in range(max(0, int(np.floor(v.min()))), min(S, int(np.ceil(v.max())) + 1)):
                for x in range(max(0, int(np.floor(u.min()))), min(S, int(np.ceil(u.max())) + 1)):
                    a = ((v[1] - v[2]) * (x - u[2]) + (u[2] - u[1]) * (y - v[2])) / d
                    b = ((v[2] - v[0]) * (x - u[2]) + (u[0] - u[2]) * (y - v[2])) / d
                    c = 1 - a - b
                    if a >= -1e-3 and b >= -1e-3 and c >= -1e-3:
                        pos[y, x] = a * tri_co[t, 0] + b * tri_co[t, 1] + c * tri_co[t, 2]
                        ok[y, x] = 1
        return pos, ok
    return go(uv, tri_co, S)


def one(uid):
    cv2.setNumThreads(1)
    info = json.load(open(f'{EP}/mesh/{uid}.json'))
    mi = next(i for i, m in enumerate(info) if m['img'])
    m = np.load(f'{EP}/mesh/{uid}.npz')
    k = m['tid'] == mi
    uv, tc = m['tuv'][k], m['co'][m['tri'][k]].astype(np.float32)
    K, r0, r1 = P.get(uid, (8, .012, .006))
    im = cv2.imread(f'{EP}/tex/{uid}_{mi}.png')[:, :, :3]
    n0 = im.shape[0]
    p5, ok5 = raster(uv, tc, n0)
    im = cv2.bilateralFilter(im, 7, 35, 4)
    w = ok5.ravel() > 0
    lab = cv2.cvtColor(im.astype(np.float32) / 255, cv2.COLOR_BGR2LAB).reshape(-1, 3)[w]
    Pt = p5.reshape(-1, 3)[w]
    f = lab * np.array([.55, 1.15, 1.15], np.float32)
    rng = np.random.default_rng(1)
    sub = f[rng.choice(len(f), min(30000, len(f)), replace=False)].astype(np.float32)
    cv2.setRNGSeed(3)
    _, _, cen = cv2.kmeans(sub, K, None, (3, 60, .1), 5, cv2.KMEANS_PP_CENTERS)
    c = ((f[:, None] - cen[None]) ** 2).sum(-1).argmin(1)
    # small things in the face (white of an eye, a pupil, teeth) are too few texels to win a cluster: those far from their colour get clusters of their own
    fz = (Pt[:, 2] > FACEZ) & (Pt[:, 1] < .06)
    med = np.stack([np.median(lab[c == j], 0) if (c == j).any() else cen[j] / (.55, 1.15, 1.15) for j in range(K)])
    err = np.abs(lab - med[c]) * np.array([.9, 1, 1], np.float32)
    lost = fz & (err.max(1) > 19)
    if lost.sum() > 60:
        _, _, more = cv2.kmeans(f[lost].astype(np.float32), 3, None, (3, 60, .1), 5, cv2.KMEANS_PP_CENTERS)
        cen = np.concatenate([cen, more])
        near = ((f[lost][:, None] - more[None]) ** 2).sum(-1).argmin(1) + K
        c[lost] = near
        K += 3
    pal = np.stack([np.percentile(lab[c == j], 62, axis=0) if (c == j).any() else cen[j] for j in range(K)]).astype(np.float32)
    rgb = cv2.cvtColor(pal[None], cv2.COLOR_LAB2RGB)[0]
    hsv = cv2.cvtColor(np.clip(rgb, 0, 1)[None].astype(np.float32), cv2.COLOR_RGB2HSV)[0]          # anime paint: cleaner, brighter
    hsv[:, 1] = np.clip(np.where(hsv[:, 1] > .14, hsv[:, 1] * 1.12 + .03, hsv[:, 1] * .8), 0, .86)
    hsv[:, 2] = np.clip(np.where(hsv[:, 2] > .22, hsv[:, 2] ** .72 * 1.03, hsv[:, 2]), .10, .97)
    pal = cv2.cvtColor(hsv[None], cv2.COLOR_HSV2RGB)[0]
    p2, ok2 = raster(uv, tc, S)
    sel = ok2.ravel() > 0
    q = p2.reshape(-1, 3)[sel]
    tree = cKDTree(Pt)
    face = (q[:, 2] > FACEZ) & (q[:, 1] < 0)
    fp = (Pt[:, 2] > FACEZ) & (Pt[:, 1] < 0)                                    # first calm the borders themselves: a few rounds of 3D majority
    d0, i0 = tree.query(Pt, k=56)
    for it in range(4):
        r = np.where(fp, r1 * (1.0 if it < 2 else 1e-3), r0 * 1.25)[:, None]
        w_ = np.exp(-(d0 / r) ** 2)
        c = np.stack([(w_ * (c[i0] == j)).sum(1) for j in range(K)], 1).argmax(1)
    dist, idx = tree.query(q, k=32)
    r = np.where(face, r1, r0)[:, None] * .8
    ww = np.exp(-(dist / r) ** 2) + 1e-9
    sc = np.stack([(ww * (c[idx] == j)).sum(1) for j in range(K)], 1)
    cls = np.zeros(S * S, np.uint8)
    cls[sel] = sc.argmax(1)
    cls = cls.reshape(S, S)
    i = distance_transform_edt(ok2 == 0, return_distances=False, return_indices=True)
    cls = cls[i[0], i[1]]
    cv2.imwrite(f'{EP}/tex/{uid}_flat.png', (pal[cls][:, :, ::-1] * 255).astype(np.uint8))
    import eyes3
    eyes3.eyes(uid)
    return uid


if __name__ == '__main__':
    todo = sys.argv[1:] or [c for c in CAST if c not in ('pepe', 'giga', 'moodeng')]
    with Pool(4) as p:
        for u in p.imap_unordered(one, todo):
            print(u, end=' ', flush=True)
