"""Paints what film.py rendered. paint.py DIR i n [--keep] : waits for OUT/0000.done marks until OUT/stop_i appears, writes 0000.jpg (1920 x 804), deletes the EXR."""
import glob
import json
import os
import sys
import time

import cv2
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import develop as D  # noqa: E402
import post  # noqa: E402
from looks import L  # noqa: E402


def one(p, keep):
    J = json.load(open(p + '.json'))
    x = J.get('extra') or J
    f = x['f']
    look = dict(L[x['look']])
    look.update(post.look(x))
    r = D.develop(p, look, seed=f // 2 * 2 + 3, focus=x.get('focus') or None)          # the brush moves on twos
    im = post.run(r, x, f)
    im = D.finish(im, seed=f, fig=None if x.get('lookx', {}).get('zoom', 0) > .03 else r['a'])
    if x.get('matte'):
        cv2.imwrite(p + '.m.png', (cv2.resize((r['d']['z'] < 60).astype(np.float32), (1920, 804), interpolation=cv2.INTER_AREA).clip(0, 1) * 255).astype(np.uint8))
    cv2.imwrite(p + '.tmp.jpg', (cv2.resize(im, (1920, 804), interpolation=cv2.INTER_AREA)[:, :, ::-1] * 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 95])
    os.replace(p + '.tmp.jpg', p + '.jpg')
    if not keep:
        os.remove(p + '.exr')
        os.remove(p + '.done')


if __name__ == '__main__':
    d, i, n, keep = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), '--keep' in sys.argv
    cv2.setNumThreads(1)
    while True:
        stop = os.path.exists(f'{d}/stop_{i}')
        L_ = [p[:-5] for p in sorted(glob.glob(d + '/????.done')) if not os.path.exists(p[:-5] + '.jpg')]
        L_ = [p for p in L_ if os.path.exists(p + '.exr')]
        L_ = L_ if n == 1 else [p for p in L_ if hash(os.path.basename(p)) is not None and int(os.path.basename(p)) % n == i or stop][:1] if L_ else []
        for p in L_:
            t = time.time()
            try:
                one(p, keep)
                print('PAINT', os.path.basename(p), round(time.time() - t, 1), flush=True)
            except FileNotFoundError:
                pass
        if not L_:
            if stop:
                break
            time.sleep(.5)
