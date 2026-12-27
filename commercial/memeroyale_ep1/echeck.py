"""python3 echeck.py [SHOT,SHOT] : over the finished clips, in film order: frame counts, blank frames, flashes by area (WCAG 2.3.1, 11 % of the picture, 3 a second), and frozen stretches."""
import os
import sys
from multiprocessing import Pool

import cv2
import numpy as np
import core
E = os.environ.get('EP', '/root/ep1') + '/clips/'
core.load()
ORDER = sys.argv[1].split(',') if len(sys.argv) > 1 else core.ORDER       # some shots only, joined as if cut together


def load(s):
    g = E.replace('/clips/', '/clips_g/') + s + '.mkv'          # G=1: what the flash guard made of it
    v, o = cv2.VideoCapture(g if os.environ.get('G') and os.path.exists(g) else E + s + '.mkv'), []
    while True:
        ok, im = v.read()
        if not ok:
            return s, np.array(o, np.float32) / 255
        o.append(cv2.resize(im, (64, 36), interpolation=cv2.INTER_AREA))


if __name__ == '__main__':
    with Pool(4) as p:
        R = dict(p.map(load, ORDER, chunksize=1))
    bad = {s: (len(R[s]), core.SHOTS[s].n) for s in ORDER if len(R[s]) != core.SHOTS[s].n}
    print('clips with a wrong length:', bad)
    if any(a == 0 for a, _ in bad.values()):
        sys.exit(1)
    A = np.concatenate([R[s] for s in ORDER])
    nm = [f'{s}:{i}' for s in ORDER for i in range(len(R[s]))]
    print('frames', len(A), round(len(A) / 24, 2), 's')
    lin = np.where(A <= .04045, A / 12.92, ((A + .055) / 1.055) ** 2.4)
    Y = lin @ np.array([.0722, .7152, .2126], np.float32)
    print('blank', [nm[i] for i in range(len(Y)) if Y[i].std() < .004][:40])
    d = np.abs(np.diff(A, axis=0)).mean((1, 2, 3))
    run, fz = 0, []
    for i, q in enumerate(d):
        run = run + 1 if q < .0004 else 0
        if run == 16:
            fz.append(nm[i])
    print('nothing moves for 16 frames at', fz)
    L = Y.reshape(len(Y), 12, 3, 16, 4).mean((2, 4))
    ev, ext, s = np.zeros(L.shape, bool), L[0].copy(), np.zeros(L[0].shape, int)
    for i in range(1, len(L)):
        v = L[i]
        up, dn = (v - ext >= .1) & (ext < .8) & (s <= 0), (ext - v >= .1) & (v < .8) & (s >= 0)
        ev[i] = up | dn
        s = np.where(up, 1, np.where(dn, -1, s))
        ext = np.where(up | dn, v, np.where(s > 0, np.maximum(ext, v), np.where(s < 0, np.minimum(ext, v), ext)))
    c = np.cumsum(np.vstack([np.zeros((1,) + L[0].shape, int), ev.astype(int)]), 0)
    ar = ((c[24:] - c[:-24]) > 6).mean((1, 2))
    print('flash area, worst second: %.1f %% (limit 11)' % (100 * ar.max()))
    over = [i for i in range(len(ar)) if ar[i] > .09]
    while over:
        a = over[0]
        k = [i for i in over if i < a + 24]
        w = max(k, key=lambda i: ar[i])
        print('  %s .. %s  %.1f %%  swings at %s' % (nm[w], nm[w + 23], 100 * ar[w], [nm[j] for j in range(w, w + 24) if ev[j].mean() > .06]))
        over = [i for i in over if i >= a + 24]
