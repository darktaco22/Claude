"""python3 eyes3.py [uid ...] : eyes into the flat textures. The colour clustering loses small things; the eye is where a face lives, so inside these ellipses (rest pose, metres:
x, z, half width, half height) the game's own eye is kept, only cleaned, or a drawn one is put in; every open eye gets the highlight anime never leaves out."""
import json
import os
import sys

import cv2
import numpy as np
EP = os.environ.get('EP', '/root/ep1')
KEEP = dict(toshi=[(-.140, 1.208, .066, .044), (.152, 1.208, .070, .044)], michi=[(-.138, 1.273, .080, .040), (.155, 1.273, .085, .044)], pippin=[(-.111, 1.276, .060, .073), (.111, 1.276, .065, .073)],
            floki=[(-.106, 1.246, .050, .034), (.095, 1.246, .045, .034)], slerf=[(-.173, 1.195, .045, .022), (.170, 1.195, .060, .022)], triplet=[(-.0765, 1.424, .064, .074), (.094, 1.424, .058, .073)],
            chillguy=[(-.075, 1.385, .054, .044), (.085, 1.385, .058, .044)], pudgy=[(-.146, 1.107, .043, .047), (.144, 1.107, .043, .047)])
#            x, z, rx, rz, iris (None: all black)
DRAW = dict(swordcat=[(-.091, 1.379, .044, .037, 'a85a1c'), (.093, 1.380, .044, .037, 'a85a1c')], pnut=[(-.106, 1.296, .023, .029, '6a3414'), (.139, 1.300, .020, .029, '6a3414')])
#            where a highlight goes: x, z, rx, rz of the pupil
LIGHT = dict(bonk=[(-.074, 1.374, .034, .028), (.080, 1.374, .034, .028)], thisisfine=[(-.073, 1.329, .067, .083), (.163, 1.340, .046, .080)], pudgy=[(-.146, 1.107, .036, .040), (.144, 1.107, .036, .040)], swordcat=[q[:4] for q in DRAW['swordcat']], pnut=[q[:4] for q in DRAW['pnut']],
             triplet=[(-.0765, 1.424, .040, .052), (.082, 1.424, .036, .050)], chillguy=[(-.067, 1.379, .027, .032), (.089, 1.379, .027, .032)], floki=[(-.10, 1.242, .020, .022), (.092, 1.242, .020, .022)])
bgr = lambda h: np.array([int(h[i:i + 2], 16) for i in (4, 2, 0)], np.float32)


def eyes(uid):
    from paint_all import raster
    if uid not in KEEP and uid not in DRAW and uid not in LIGHT:
        return
    info = json.load(open(f'{EP}/mesh/{uid}.json'))
    mi = next(i for i, m in enumerate(info) if m['img'])
    m = np.load(f'{EP}/mesh/{uid}.npz')
    k = m['tid'] == mi
    flat = cv2.imread(f'{EP}/tex/{uid}_flat.png').astype(np.float32)
    S = flat.shape[0]
    p, ok = raster(m['tuv'][k], m['co'][m['tri'][k]].astype(np.float32), S)
    x, y, z = p[..., 0], p[..., 1], p[..., 2]
    near = np.zeros((S, S), bool)

    def ell(q):
        d = np.sqrt(((x - q[0]) / q[2]) ** 2 + ((z - q[1]) / q[3]) ** 2)
        d[(ok == 0) | (y > 0)] = 99
        w = d < 1.2
        if w.any():
            d[w & (y > y[w].min() + .10)] = 99
        return d
    src = cv2.imread(f'{EP}/tex/{uid}_{mi}.png')[:, :, :3]
    src = cv2.resize(cv2.bilateralFilter(src, 5, 30, 3), (S, S), interpolation=cv2.INTER_CUBIC).astype(np.float32)
    hsv = cv2.cvtColor(np.clip(src / 255, 0, 1), cv2.COLOR_BGR2HSV)
    v = hsv[..., 2]
    hsv[..., 2] = np.clip((v - .10) / .70, 0, 1) ** .9
    hsv[..., 1] = np.where(hsv[..., 1] > .16, np.clip(hsv[..., 1] * 1.15, 0, .9), hsv[..., 1] * .5)
    src = cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR) * 255
    for q in KEEP.get(uid, ()):
        a = np.clip((1.0 - ell(q)) * 12, 0, 1)[..., None]
        flat = flat * (1 - a) + src * a
    for q in DRAW.get(uid, ()):
        d = ell(q)
        a = np.clip((1.0 - d) * 14, 0, 1)[..., None]
        flat = flat * (1 - a) + bgr('160a0c') * a
        lo = np.clip((.80 - d) * 14, 0, 1) * np.clip((q[1] + q[3] * .15 - z) / (q[3] * .12), 0, 1)       # the colour sits low in the eye, the pupil over it
        c = np.sqrt(((x - q[0]) / (q[2] * .42)) ** 2 + ((z - q[1]) / (q[3] * .55)) ** 2)
        lo = (lo * np.clip((c - 1) * 8, 0, 1))[..., None]
        flat = flat * (1 - lo) + bgr(q[4]) * lo
    for q in LIGHT.get(uid, ()):
        for ox, oz, r, al in ((-.30, .40, .32, 1.0), (.34, -.42, .15, .85)):
            a = np.clip((1.0 - ell((q[0] + ox * q[2], q[1] + oz * q[3], q[2] * r, q[3] * r * .95))) * 5, 0, 1)[..., None] * al
            flat = flat * (1 - a) + 255 * a
    cv2.imwrite(f'{EP}/tex/{uid}_flat.png', np.clip(flat, 0, 255).astype(np.uint8))


if __name__ == '__main__':
    for u in sys.argv[1:] or sorted(set(KEEP) | set(DRAW) | set(LIGHT)):
        eyes(u)
        print(u, end=' ', flush=True)
