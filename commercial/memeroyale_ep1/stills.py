"""python3 stills.py OUT.jpg COLS K SHOT[,SHOT...] : composite K stills a shot from $EP/$LAY onto one contact sheet."""
import os
import sys
import traceback
from multiprocessing import Pool

import cv2
import numpy as np
import core
import ecomp


def f(a):
    s, d = a
    cv2.setNumThreads(1)
    try:
        c = ecomp.C(s, d)
        im = c.S.fx(c)
        for t in ecomp.lines_at(c.f)[-1:]:
            im = ecomp.subtitle(im, t)
    except Exception:
        traceback.print_exc()
        im = np.zeros((1080, 1920, 3))
    w = int(os.environ.get('WD', 640))
    im = cv2.resize((np.clip(im, 0, 1)[:, :, ::-1] * 255).astype(np.uint8), (w, w * 9 // 16), interpolation=cv2.INTER_AREA)
    for col, t in (((0, 0, 0), 3), ((255, 255, 255), 1)):
        cv2.putText(im, f'{s}:{d}', (6, 16), 0, .45, col, t)
    return im


if __name__ == '__main__':
    core.load()
    J = [(s, d) for s in sys.argv[4].split(',') if s not in core.EXTRA for d in ([int((i + .6) / int(sys.argv[3]) * core.make(s).n) for i in range(int(sys.argv[3]))] if core.SHOTS[s].rate == 999 else core.stills(s, int(sys.argv[3])))]
    with Pool(4) as p:
        o = p.map(f, J, chunksize=1)
    c = int(sys.argv[2])
    while len(o) % c:
        o.append(o[0] * 0)
    cv2.imwrite(sys.argv[1], np.vstack([np.hstack(o[i:i + c]) for i in range(0, len(o), c)]), [1, 88])
