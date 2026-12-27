"""python3 eguard.py : flash guard over the finished clips, in film order. Where a patch of the picture swings between light and dark more than three times a second (WCAG 2.3.1) and
too much of the picture does it at once, only the highlights of those patches are pulled down towards what the patch looks like most of the time, just as far as needed. Writes $EP/clips_g/<shot>.mkv for the shots it has to
touch (finish.sh and `G=1 echeck.py` take those first). LIMIT = share of the picture in %, default 9 (the rule is 11). `plan` only reports."""
import os
import subprocess
import sys
from multiprocessing import Pool

import cv2
import numpy as np
from scipy.ndimage import gaussian_filter, gaussian_filter1d, percentile_filter
import core
EP = os.environ.get('EP', '/root/ep1')
LIMIT = float(os.environ.get('LIMIT', 9))


def lin(a):
    return np.where(a <= .04045, a / 12.92, ((a + .055) / 1.055) ** 2.4)


def load(s):
    v, o = cv2.VideoCapture(f'{EP}/clips/{s}.mkv'), []
    while True:
        ok, im = v.read()
        if not ok:
            return s, lin(np.array(o, np.float32) / 255) @ np.array([.0722, .7152, .2126], np.float32)
        o.append(cv2.resize(im, (64, 36), interpolation=cv2.INTER_AREA))


def count(L):
    """Swings per patch in the second that starts at each frame (as in echeck.py)."""
    ev, ext, s = np.zeros(L.shape, bool), L[0].copy(), np.zeros(L[0].shape, int)
    for i in range(1, len(L)):
        v = L[i]
        up, dn = (v - ext >= .1) & (ext < .8) & (s <= 0), (ext - v >= .1) & (v < .8) & (s >= 0)
        ev[i] = up | dn
        s = np.where(up, 1, np.where(dn, -1, s))
        ext = np.where(up | dn, v, np.where(s > 0, np.maximum(ext, v), np.where(s < 0, np.minimum(ext, v), ext)))
    c = np.cumsum(np.vstack([np.zeros((1,) + L[0].shape, int), ev.astype(int)]), 0)
    return c[24:] - c[:-24]


def tiles(Y):
    return Y.reshape(len(Y), 12, 3, 16, 4).mean((2, 4))


def up(g, w, h):
    return cv2.resize(g.astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC)


def write(a):
    s, G = a                                                   # G: log gain, frames x 12 x 16
    cv2.setNumThreads(1)
    os.makedirs(EP + '/clips_g', exist_ok=True)
    p = f'{EP}/clips_g/{s}.mkv'
    v = cv2.VideoCapture(f'{EP}/clips/{s}.mkv')
    f = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', '1920x1080', '-r', '24', '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '7', '-pix_fmt', 'yuv444p',
                          '-threads', '1', '-f', 'matroska', p + '.tmp'], stdin=subprocess.PIPE)
    for g in G:
        im = v.read()[1]
        if np.abs(g).max() > .004:                             # a gain in linear light is nearly a power-law gain in the file
            im = np.clip(im * np.exp(up(g, 1920, 1080) / 2.2)[..., None] + .5, 0, 255).astype(np.uint8)
        f.stdin.write(im.tobytes())
    f.stdin.close()
    assert f.wait() == 0
    os.replace(p + '.tmp', p)
    return s


if __name__ == '__main__':
    core.load()
    O = core.ORDER
    with Pool(4) as p:
        R = dict(p.map(load, O, chunksize=1))
    if 'cache' in sys.argv:
        np.save(EP + '/guard.npy', R, allow_pickle=True)
    Y = np.concatenate([R[s] for s in O])
    T = tiles(Y)
    M, a = np.zeros_like(T), 0
    for s in O:                                                # the average a patch is pulled to: inside its own shot, so cuts stay cuts
        n = len(R[s])
        M[a:a + n] = gaussian_filter1d(percentile_filter(T[a:a + n], 35, size=(min(n, 17), 1, 1), mode='nearest'), 3, axis=0, mode='nearest')
        a += n
    S = np.ones_like(T)
    G = np.zeros_like(T)
    print('before: worst second %.1f %%' % (100 * (count(T) > 6).mean((1, 2)).max()))
    for it in range(120):
        Q = Y * np.exp(np.array([up(g, 64, 36) for g in G])) if it else Y
        C = count(tiles(Q))
        ar = (C > 6).mean((1, 2)) * 100
        if ar.max() <= LIMIT:
            break
        k = np.zeros_like(T)
        for i in np.where(ar > LIMIT)[0]:
            k[i:i + 24] = np.maximum(k[i:i + 24], C[i] > 6)
        k = np.clip(gaussian_filter(k, (2.5, .7, .7)) * 1.6, 0, 1)
        S = S * (1 - .10 * k)
        G = np.minimum(0, np.log((M + S * (T - M) + .004) / (T + .004)))   # only ever takes light away: lifted shadows look like fog
    print('after %d rounds: worst second %.1f %%' % (it, ar.max()))
    a, W = 0, []
    for s in O:
        g = G[a:a + len(R[s])]
        a += len(g)
        if np.abs(g).max() > .02:
            W.append((s, g))
            print('  %s: strongest change %+.0f %% light, %.0f %% of the picture changed by more than a tenth' % (s, 100 * (np.exp(g.flat[np.abs(g).argmax()]) - 1), 100 * (np.abs(g) > .1).mean()))
    for f in os.listdir(EP + '/clips_g') if os.path.isdir(EP + '/clips_g') and 'plan' not in sys.argv else []:
        os.remove(EP + '/clips_g/' + f)
    if 'plan' not in sys.argv:
        with Pool(4) as p:
            print('written', p.map(write, W, chunksize=1))
