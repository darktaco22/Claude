"""python3 check.py FRAMES_DIR : frame count, blank frames, flashes by area (<= 3 per second)."""
import sys
from multiprocessing import Pool

import cv2
import numpy as np
import shots

D = sys.argv[1]


def small(f):
    im = cv2.imread(f'{D}/{f:04d}.png')
    return None if im is None else cv2.resize(im, (64, 36), interpolation=cv2.INTER_AREA).astype(np.float32) / 255


if __name__ == '__main__':
    with Pool(4) as p:
        A = p.map(small, range(shots.TOTAL), chunksize=16)
    miss = [i for i, a in enumerate(A) if a is None]
    print('frames', shots.TOTAL, 'missing', miss[:10])
    if miss:
        sys.exit(1)
    A = np.stack(A)
    lin = np.where(A <= .04045, A / 12.92, ((A + .055) / 1.055) ** 2.4)
    Y = lin @ np.array([.0722, .7152, .2126], np.float32)
    print('blank frames', [i for i in range(len(Y)) if Y[i].std() < .01][:12])
    # WCAG 2.3.1 general flash, counted in small blocks: share of the picture with more than 3 pairs of opposing 10 % swings
    # (darker side < 0.8) inside one second. Limit: 11 % of the picture (a quarter of a 10 degree field).
    L = Y.reshape(len(Y), 12, 3, 16, 4).mean((2, 4))
    ev, ext, s = np.zeros(L.shape, bool), L[0].copy(), np.zeros(L[0].shape, int)
    for i in range(1, len(L)):
        v = L[i]
        up = (v - ext >= .1) & (ext < .8) & (s <= 0)
        dn = (ext - v >= .1) & (v < .8) & (s >= 0)
        ev[i] = up | dn
        s = np.where(up, 1, np.where(dn, -1, s))
        ext = np.where(up | dn, v, np.where(s > 0, np.maximum(ext, v), np.where(s < 0, np.minimum(ext, v), ext)))
    c = np.cumsum(np.vstack([np.zeros((1,) + L[0].shape, int), ev.astype(int)]), 0)
    ar = ((c[24:] - c[:-24]) > 6).mean((1, 2))
    print('flash: worst area %.0f %% (limit 11)' % (ar.max() * 100))
    for n, (a, b) in shots.SPAN.items():
        x = ar[max(0, a - 12):max(1, min(len(ar), b - 12))]
        if len(x) and x.max() > .05:
            print('  ', n, a, b, 'area %.0f %%' % (x.max() * 100))
    if '-v' in sys.argv:                                     # share of the picture that swings at each frame
        for n, (a, b) in shots.SPAN.items():
            print('  ', n, ' '.join('%d' % (100 * ev[i].mean()) for i in range(a, b)))
