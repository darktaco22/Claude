"""Film finish for the room: air that catches the light, halation round the screen, soft lens, grain. 8-bit in, 0..1 RGB out at 1920 x 804."""
import cv2
import numpy as np


def finish(im, f=0, haze=1.0):
    im = cv2.resize(im, (1920, 804), interpolation=cv2.INTER_LANCZOS4)[:, :, ::-1].astype(np.float32) / 255
    lin = im ** 2.2
    b = np.clip(lin - .22, 0, 1)
    g = cv2.GaussianBlur(b, (0, 0), 9) * .16 + cv2.GaussianBlur(b, (0, 0), 40) * .20 * haze + cv2.GaussianBlur(cv2.resize(b, (480, 201)), (0, 0), 46).repeat(4, 0).repeat(4, 1)[:804, :1920] * .55 * haze
    g = cv2.GaussianBlur(g, (0, 0), 3) * (1.08, .96, 1.06)
    lin = lin + g + np.array((.0022, .0030, .0042)) * haze
    o = np.clip(lin, 0, None)
    o = (o / (1 + o * .12)) ** (1 / 2.2)
    Y, X = np.mgrid[-1:1:804j, -1:1:1920j].astype(np.float32)
    o = o * (1 - .34 * np.clip(X * X * .8 + Y * Y * .5 - .2, 0, 1))[..., None]
    n = np.random.default_rng(f).normal(size=(804, 1920)).astype(np.float32)
    n = cv2.GaussianBlur(n, (0, 0), .7)
    return np.clip(o + (n * .030 * (1 - .6 * o.mean(-1)))[..., None], 0, 1).astype(np.float32)
