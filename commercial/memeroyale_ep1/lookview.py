"""python3 lookview.py LIGHT OUT.jpg COLS a.exr ... : paint look tests with the episode painter on that light's haze colour."""
import math
import sys
import cv2
import numpy as np
import ecel
from core import LIGHTS
k = dict(LIGHTS[sys.argv[1]], ink=2.6)
az, el = map(math.radians, k['sun'])
sun = (math.sin(az) * math.cos(el), math.cos(az) * math.cos(el), math.sin(el))
o = []
for p in sys.argv[4:]:
    d = ecel.load(p)
    H, W = d['z'].shape
    ecel.OW, ecel.OH = int(W * .7), int(H * .7)
    im, a, m = ecel.paint(d, sun, k)
    o.append((np.clip(im + (1 - a[..., None]) * .55, 0, 1)[:, :, ::-1] * 255).astype(np.uint8))
c = int(sys.argv[3])
while len(o) % c:
    o.append(o[0] * 0)
cv2.imwrite(sys.argv[2], np.vstack([np.hstack(o[i:i + c]) for i in range(0, len(o), c)]))
