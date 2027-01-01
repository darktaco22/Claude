"""st.py shot shot ...: stacks the drafts v_SHOT.jpg into /dev/shm/gp/v.jpg"""
import sys

import cv2
import numpy as np
g = [cv2.imread(f'/dev/shm/gp/v_{n}.jpg') for n in sys.argv[1:]]
g = [x for x in g if x is not None]
w = max(x.shape[1] for x in g)
cv2.imwrite('/dev/shm/gp/v.jpg', np.vstack([np.pad(x, ((0, 0), (0, w - x.shape[1]), (0, 0))) for x in g]))
