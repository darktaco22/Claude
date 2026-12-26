"""Fists for rigs without finger bones: the flat T-pose fingers are rolled round a knuckle axis in the rest mesh."""
import math
import numpy as np
#            knuckle x, mid height, roll radius, roll limit (rad)
HAND = dict(giga=(0.775, 1.297, 0.017, 3.25), pepe=(0.768, 0.890, 0.026, 3.0))


def curl(co, who, side=0, amount=1.0):
    """co: rest positions (n,3) in metres at scale 1. side +1 left hand (x>0), -1 right, 0 both. amount 0..1."""
    xk, z0, r, lim = HAND[who]
    c = co.copy()
    for s in ((side,) if side else (1, -1)):
        d = c[:, 0] * s - xk
        m = (d > 0) & (np.abs(c[:, 2] - z0) < 0.09)
        R = r / max(amount, 1e-3)
        a = np.minimum(d[m] / R, lim * amount)
        rest = d[m] - a * R
        h = np.clip(c[m, 2] - z0, -r * 0.8, 1)
        c[m, 0] = s * (xk + (R + h) * np.sin(a) + rest * np.cos(a))
        c[m, 2] = z0 - R + (R + h) * np.cos(a) - rest * np.sin(a)
        if who == 'giga':                                # thumb folds under the fingers
            t = (c[:, 0] * s > 0.725) & (c[:, 0] * s < xk) & (c[:, 1] < -0.025) & (np.abs(c[:, 2] - z0) < 0.05)
            c[t, 1] += (-0.025 - c[t, 1]) * 0.6 * amount
            c[t, 2] -= 0.018 * amount
    return c
