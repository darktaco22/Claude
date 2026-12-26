"""python3 sheet.py OUT.jpg COLS K SHOT[,...] : K frames a shot out of the finished clips."""
import os
import sys

import cv2
import numpy as np
E = os.environ.get('EP', '/root/ep1') + '/clips/'
o, W = [], int(os.environ.get('WD', 480))
for s in sys.argv[4].split(','):
    v = cv2.VideoCapture(E + s + '.mkv')
    n, k = int(v.get(7)), int(sys.argv[3])
    if os.environ.get('RUN'):                                  # consecutive frames: RUN=start,step
        a, b = map(int, os.environ['RUN'].split(','))
        want = [a + i * b for i in range(k)]
    else:
        want = [int((i + .5) / k * n) for i in range(k)]
    for i in range(n):
        ok, im = v.read()
        if not ok:
            break
        if i in want:
            im = cv2.resize(im, (W, W * 9 // 16), interpolation=cv2.INTER_AREA)
            for c, t in (((0, 0, 0), 3), ((255, 255, 255), 1)):
                cv2.putText(im, f'{s}:{i}', (5, 14), 0, .42, c, t)
            o.append(im)
c = int(sys.argv[2])
while len(o) % c:
    o.append(o[0] * 0)
cv2.imwrite(sys.argv[1], np.vstack([np.hstack(o[i:i + c]) for i in range(0, len(o), c)]), [1, 88])
