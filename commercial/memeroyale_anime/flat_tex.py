"""python3 flat_tex.py DIR : repaint the game's baked textures as flat anime cel paint, 2048 px.
Every texel knows its rest-pose 3D position (DIR/<who>_mesh.npz from the export), so the paint is voted in 3D: no rims along
UV seams, no specks. Faces are left bare here; faces.py draws them as decals."""
import sys
import cv2
import numba as nb
import numpy as np
from scipy.ndimage import distance_transform_edt
from scipy.spatial import cKDTree
D = sys.argv[1]


@nb.njit
def raster(uv, tri_co, S):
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
                if a >= -1e-4 and b >= -1e-4 and c >= -1e-4:
                    pos[y, x] = a * tri_co[t, 0] + b * tri_co[t, 1] + c * tri_co[t, 2]
                    ok[y, x] = 1
    return pos, ok


def rgb(h):
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], np.uint8)


def pepe(h, s, v, p):
    c = np.ones(len(h), int)                                              # 1 robe
    c[(h > 32) & (h < 85) & (s > 60)] = 0                                 # 0 skin
    c[(h > 14) & (h <= 32) & (s > 70) & (v > 85) & (p[:, 2] > 0.88) & (p[:, 2] < 1.04)] = 2            # 2 gold (collar)
    return c


def giga(h, s, v, p):
    c = np.zeros(len(h), int)                                             # 0 skin
    head = p[:, 2] > 1.44
    c[head & (v < 88)] = 2                                                # 2 hair, beard
    return c


def moodeng(h, s, v, p):
    c = np.zeros(len(h), int)                                             # 0 hide
    c[((h < 9) | (h > 172)) & (s > 88) & (v > 110)] = 1                   # 1 pink
    m = (np.abs(p[:, 0]) < 0.2) & (p[:, 2] > 0.9) & (p[:, 2] < 1.18) & (p[:, 1] < -0.9)
    c[m & ((h > 165) | (h < 4)) & (s > 120)] = 2                          # 2 tongue
    c[m & (v < 60)] = 3                                                   # 3 mouth
    return c


# borders that are plain geometry on the model: clean curves instead of voted ones
def pepe_geo(c, q):
    x, y, z = q.T
    body = (np.abs(x) < 0.42)
    c[(z > 1.0) & (z < 1.335) & (np.hypot(x, y + 0.03) < np.where(z > 1.262, 0.19, 0.235)) & (y < 0.12) & (c != 2) & (z < 1.322 - 0.235 * y)] = 0
    c[(z > 1.12) & (z < 1.30) & (np.hypot(x, y) < 0.22) & (c == 2)] = 0
    c[(z < 0.139)] = 0
    c[(np.abs(x) < 0.605) & (z > 0.139) & (z < 0.985) & (c == 0) & ~((np.abs(x) < 0.11) & (y < 0.02) & (z > 0.885))] = 1
    c[(c == 2) & (z < 0.985) & (z > 0.92) & (np.abs(x) > 0.05 + (z - 0.90) * 2.2)] = 1            # stray gold below the collar edge
    c[body & (z > 0.139) & (z < 0.88) & (c != 1)] = 1
    c[body & (z > 0.139) & (z < 0.180)] = 2                               # hem
    c[(np.abs(x) > 0.605) & (np.abs(x) < 0.634) & (c != 0)] = 2           # cuffs
    c[body & (np.abs(x - 0.013) < 0.013) & (y < -0.05) & (z > 0.17) & (z < 0.905)] = 2                   # front seam
    c[body & (z > 0.612) & (z < 0.668)] = 3                               # belt
    c[(np.hypot(x - 0.012, z - 0.625) < 0.050) & (y < -0.05)] = 2         # buckle
    hat = z > 1.335
    c[hat] = 1
    b = z - (1.361 - 0.235 * (y - 0.0))                                   # hat band: a tilted plane
    c[(np.abs(b) < 0.019) & (z > 1.28) & (np.hypot(x, y) < 0.235) & (z > 1.30)] = 2
    a = np.arctan2(x + 0.014, z - 1.468)
    r = np.hypot(x + 0.014, z - 1.468)
    t = np.abs(((a / (2 * np.pi / 5) + 0.5) % 1) - 0.5) * 2               # five-pointed star
    c[(r < 0.060 / (1 + 1.35 * t)) & (y < 0)] = 2
    return c


def moodeng_geo(c, q):
    x, y, z = q.T
    ax = np.abs(x)
    c[((z < 0.60 + .55 * np.maximum(0, ax - .12) + .025 * np.sin(x * 34)) | (y > -0.30)) & (c == 1)] = 0                          # pink only on face, throat and chest
    e = np.array([0.335, -0.905, 1.432])                                  # drawn eyes: rim, black ball, shine
    d = np.sqrt((ax - e[0]) ** 2 + ((y - e[1]) * .9) ** 2 + (z - e[2]) ** 2)
    c[d < 0.105] = 6
    c[d < 0.082] = 4
    h = np.sqrt((ax - e[0]) ** 2 + (y - e[1] + .035) ** 2 + (z - e[2] - .040) ** 2)
    c[(h < 0.034) & (d < 0.10)] = 5
    return c


def giga_geo(c, q):
    x, y, z = q.T
    c[z < 1.44] = 0
    w = 0.957 + np.clip((y + 0.12) / 0.24, 0, 1) * 0.045
    c[(z < w) & (z > 0.692 - 0.02 * np.clip(1 - np.abs(x) / 0.2, 0, 1)) & (np.abs(x) < 0.3)] = 1
    f = y < -0.005
    ax = np.abs(x + 0.005)
    c[(z > 1.44) & f & (ax < 0.062) & (z > 1.535) & (z < 1.652 - 3 * np.maximum(ax - 0.03, 0) ** 1.2 * 0.3)] = 0
    c[(z > 1.44) & f & (z < 1.535 + np.maximum(ax - 0.028, 0) * 0.75) & (ax < 0.075) & (z > 1.452) & (y < -0.02)] = 2
    c[z > 1.665] = 2
    return c


PAINT = dict(pepe=['72c64a', '44379c', 'f7c04a', '8a4a34'], giga=['d2d2d8', '4a4a56', '24242c'], moodeng=['93757f', 'f5a8a0', 'e4557a', '3a1626', '17131f', 'ffffff', 'c9b3b6'])
VOTE = dict(pepe=0.013, giga=0.008, moodeng=0.05)
for who, f in dict(pepe=pepe, giga=giga, moodeng=moodeng).items():
    m = np.load(f'{D}/{who}_mesh.npz')
    im = cv2.bilateralFilter(cv2.imread(f'{D}/tex/{who}_{who}.png')[:, :, :3], 5, 30, 3)
    hsv = cv2.cvtColor(im, cv2.COLOR_BGR2HSV).reshape(-1, 3).astype(int)
    tc = m['co'][m['tri']].astype(np.float32)
    p5, ok5 = raster(m['tuv'], tc, 512)
    k = ok5.ravel() > 0
    P = p5.reshape(-1, 3)[k]
    n = len(PAINT[who])
    c = f(hsv[k, 0], hsv[k, 1], hsv[k, 2], P)
    tree = cKDTree(P)
    p2, ok2 = raster(m['tuv'], tc, 2048)
    q = p2.reshape(-1, 3)[ok2.ravel() > 0]
    dist, idx = tree.query(q, k=60 if who == 'moodeng' else 20, workers=4)
    w = np.exp(-(dist / VOTE[who]) ** 2) + 1e-9
    sc = np.stack([(w * (c[idx] == j)).sum(1) for j in range(n)], 1)
    cls = np.zeros((2048, 2048), np.uint8)
    cls[ok2 > 0] = sc.argmax(1)
    q3 = p2.reshape(-1, 3)[ok2.ravel() > 0]
    geo = dict(pepe=pepe_geo, giga=giga_geo, moodeng=moodeng_geo).get(who)
    if geo:
        cls[ok2 > 0] = geo(cls[ok2 > 0].astype(int), q3)
    i = distance_transform_edt(ok2 == 0, return_distances=False, return_indices=True)
    cls = cls[i[0], i[1]]
    cv2.imwrite(f'{D}/tex/{who}_flat.png', np.stack([rgb(h) for h in PAINT[who]])[cls][:, :, ::-1])
    print(who, [round(float((cls == j).mean()), 3) for j in range(n)], flush=True)
