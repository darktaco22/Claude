"""Black-and-white finish for the "Meme Royale" video.

The recipe follows RedShark's black-and-white pieces and StudioBinder's contrast guides (sources in TREATMENT.md):
  1. channel mix per shot, in linear light, before anything else (green-heavy lifts the frog, red-heavy darkens him and
     bleaches skin/orange, blue-heavy = orthochromatic, textured)
  2. grade under it: exposure, then one curve with a true black toe and a white shoulder; no grey haze in between
  3. a subject mask from the render (object index) lifts characters off the background, like the hand-drawn shapes on
     the Frankenweenie grade
  4. contrast is capped on fine moving detail (no strobing); halation, grain, vignette last, at 1080p
House rule: nothing before the god candle reaches full white (WHITE < 0.93); after bar 56 it may.
"""
import math
import numpy as np
from scipy import ndimage

MIX = {'pan': (0.30, 0.59, 0.11), 'red': (0.85, 0.20, -0.05), 'green': (0.12, 0.90, -0.02), 'ortho': (0.0, 0.45, 0.55),
       'flat': (0.34, 0.33, 0.33)}


def read(path):
    import OpenEXR
    with OpenEXR.File(path, separate_channels=True) as f:
        ch = f.channels()
        g = lambda k: next(np.asarray(v.pixels, np.float32) for n, v in ch.items() if n.endswith(k))
        rgb = np.stack([g('Combined.R'), g('Combined.G'), g('Combined.B')], -1)
        idx = g('IndexOB.X')
    return rgb, idx


LO, STOPS = 2.0 ** -9, 14.0


def pack(rgb, mix, f):
    """Linear luma after the channel mix -> 8-bit log (14 stops, dithered), small enough for git; the grade stays open."""
    L = mix_of(rgb, mix)
    v = np.log2(np.maximum(L, LO) / LO) / STOPS * 255
    return np.clip(v + np.random.default_rng(f).random(v.shape) - 0.0, 0, 255).astype(np.uint8)


def unpack(u8):
    v = u8.astype(np.float32)
    return np.where(v < 1.5, 0, LO * 2.0 ** (v / 255 * STOPS)).astype(np.float32)


def mix_of(rgb, name):
    m = np.array(MIX[name] if isinstance(name, str) else name, np.float32)
    return np.maximum(rgb @ (m / m.sum()), 0)


def curve(x, contrast=1.0, toe=0.012, white=0.92):
    """Film-like S in log light around 18 % grey: exact black below the toe, a rolling shoulder up to `white`."""
    x = np.maximum(x - toe * 0.18, 0)
    n = 1.45 * contrast
    y = x ** n / (x ** n + 0.30 ** n)            # Naka-Rushton: S-shaped in log light, never clips
    return white * np.clip(y * 1.06, 0, 1) ** 0.80


def finish(rgb, idx, f, mix='pan', ev=0.0, contrast=1.0, white=0.92, lift=0.25, bg=0.0, hal=0.20, grain=0.026, vig=0.22,
           toe=0.012, size=(1920, 1080), invert=False, **_):
    L = rgb if rgb.ndim == 2 else mix_of(rgb, mix)      # frames from the workers are already mixed (see pack)
    h, w = L.shape
    sub = ndimage.gaussian_filter((idx > 0.5).astype(np.float32), 1.2 * w / 1920)
    soft = ndimage.gaussian_filter(sub, 26 * w / 1920)
    L = L * 2.0 ** (ev + lift * sub - bg * (1 - np.maximum(sub, soft * 0.6)))
    if (w, h) != size:
        L = np.maximum(ndimage.zoom(L, (size[1] / h, size[0] / w), order=1), 0)
    s = size[0] / 1920
    # halation: light spills from the hottest areas before the curve, as in emulsion
    hot = np.clip(L - 0.9, 0, 4)
    if hal and hot.max() > 0:
        small = hot[::4, ::4]
        g = 0.6 * ndimage.gaussian_filter(small, 3 * s) + 0.3 * ndimage.gaussian_filter(small, 12 * s) + 0.1 * ndimage.gaussian_filter(small, 45 * s)
        L = L + hal * ndimage.zoom(g, 4, order=1)[:size[1], :size[0]]
    y = curve(L, contrast, toe, white)
    if vig:
        yy, xx = np.mgrid[-1:1:size[1] * 1j, -1:1:size[0] * 1j].astype(np.float32)
        y = y * (1 - vig * np.clip(xx ** 2 * 0.7 + yy ** 2 * 0.5 - 0.15, 0, 1))
    return y.astype(np.float32)


def add_grain(y, f, amt=0.026):
    r = np.random.default_rng(f)
    n = r.standard_normal(y.shape).astype(np.float32)
    n = ndimage.gaussian_filter(n, 0.7) * 1.9
    w = 0.25 + 3.0 * y * (1 - y)                 # strongest in the greys, quiet in black and white
    return np.clip(y + amt * w * n, 0, 1)
