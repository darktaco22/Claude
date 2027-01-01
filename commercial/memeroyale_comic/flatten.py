"""flatten.py raw.npy out.png k: a game texture becomes brush-sized areas of one colour."""
import os
import sys

import cv2
import numpy as np
r, p, k = sys.argv[1], sys.argv[2], float(sys.argv[3])
a = np.load(r)
b = a[..., :3][..., ::-1].copy()
s = min(1, 1024 / max(b.shape[:2]))
if s < 1:
    b = cv2.resize(b, None, fx=s, fy=s, interpolation=cv2.INTER_AREA)
b = cv2.pyrMeanShiftFiltering(b, 7, 18).astype(np.float32) / 255
g = b.mean(-1, keepdims=True)
b = np.clip(np.clip(g + (b - g) * k, 0, 1) ** .88, 0, 1)
t = f'{p}.{os.getpid()}.png'
cv2.imwrite(t, np.dstack([(b * 255).astype(np.uint8), cv2.resize(a[..., 3], (b.shape[1], b.shape[0]))]))
os.replace(t, p)
os.remove(r)
