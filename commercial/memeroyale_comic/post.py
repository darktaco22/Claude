"""What happens on top of the painting: speed, light, impact frames, sucking, letters. Every effect is drawn in the same language (ink, dots, offset colour)."""
import cv2
import numpy as np
import ink as I
from ink import hexc


def look(x):
    k = x.get('lookx', {})
    o = {q: v for q, v in k.items() if q in ('haze', 'hazes', 'sky', 'key', 'rim', 'fill', 'amb', 'near', 'glow', 'edge', 'ca')}
    if x['look'] == 'net':                                         # the pipe changes colour as he falls through the net
        u = k['u']
        K = [(0, '0a0a3c', '2a6cff', '49e6ff'), (.3, '1c0838', 'c23ae0', 'ff6ac0'), (.55, '04222c', '12c8a0', '8affc0'), (.8, '300a24', 'ff5a5a', 'ffc24a'), (1, '5a2a50', 'ffb08a', 'ffffff')]
        mix = lambda i: ''.join('%02x' % int(255 * np.interp(u, [q[0] for q in K], [hexc(q[i])[c] for q in K])) for c in range(3))
        o.update(haze=(mix(1), 75, .96), sky=(mix(1), mix(1), mix(1)), rim=mix(2), fill=mix(2), core=mix(3))
    return o


def zoomblur(im, k, c=(.5, .5), n=10, keep=.16):
    """Radial smear out of point c; k = share of the picture's size. The middle stays sharp."""
    if k < .002:
        return im
    H, W = im.shape[:2]
    a = im.astype(np.float32)
    o = a.copy()
    for i in range(1, n):
        s = 1 + k * i / n
        M = np.float32([[s, 0, (1 - s) * c[0] * W], [0, s, (1 - s) * c[1] * H]])
        o += cv2.warpAffine(a, M, (W, H), borderMode=cv2.BORDER_REFLECT)
    o /= n
    Y, X = np.mgrid[0:H, 0:W].astype(np.float32)
    r = np.hypot((X / W - c[0]) * W / H, Y / H - c[1])
    m = np.clip((r - keep) / .45, 0, 1)[..., None]
    return a * (1 - m) + o * m


def chroma(im, k, c=(.5, .5)):
    """The colour plates slide apart from point c outward (offset print, not a lens)."""
    H, W = im.shape[:2]
    o = im.copy()
    for ch, s in ((0, 1 + k), (2, 1 - k)):
        M = np.float32([[s, 0, (1 - s) * c[0] * W], [0, s, (1 - s) * c[1] * H]])
        o[..., ch] = cv2.warpAffine(im[..., ch].astype(np.float32), M, (W, H), borderMode=cv2.BORDER_REFLECT)
    return o


def rays(im, f, amt, c=(.5, .5), col='ffffff', ink='0d0828', n=170, inner=.34):
    """Speed lines: needles of light and ink pulled toward the edges, new every second frame."""
    import skia
    H, W = im.shape[:2]
    g = np.random.default_rng(f // 2 * 77 + 5)
    buf = np.zeros((H, W, 4), np.uint8)
    sf = skia.Surface.MakeRasterDirect(skia.ImageInfo.Make(W, H, skia.kRGBA_8888_ColorType, skia.kPremul_AlphaType), buf)
    cv = sf.getCanvas()
    for i in range(int(n * amt)):
        a, r0, L, w = g.uniform(0, 6.2832), inner + g.exponential(.16), g.uniform(.1, .6), g.uniform(.0012, .006) * (1 + amt)
        d = np.array((np.cos(a), np.sin(a)))
        nn = np.array((-d[1], d[0]))
        o = np.array((c[0] * W, c[1] * H))
        p, q = o + d * r0 * H, o + d * (r0 + L) * H
        h = hexc(ink if g.random() < .38 else col)
        cv.drawPath(skia.Path().addPoly([skia.Point(*map(float, v)) for v in (p, q + nn * w * H, q - nn * w * H)], True), skia.Paint(AntiAlias=True, Color4f=skia.Color4f(*map(float, h), .9)))
    del cv, sf
    a = buf[..., 3:].astype(np.float32) / 255
    return im * (1 - a) + buf[..., :3].astype(np.float32) / 255


def run(r, x, f):
    im, k = r['rgb'], x.get('lookx', {})
    if x['look'] == 'net':
        u = k['u']
        at, H, W = k.get('at', (.5, .5)), *im.shape[:2]
        core = hexc(look(x)['core'])
        Y, X = np.mgrid[0:H, 0:W].astype(np.float32)
        d = np.hypot((X / W - at[0]) * W / H, Y / H - at[1])
        im = 1 - (1 - im) * (1 - core * (np.exp(-(d / (.10 + .25 * u)) ** 1.3) * (.75 + .25 * u) + np.exp(-d / .5) * .22)[..., None])
        im = zoomblur(im, .05 + .30 * u ** 1.3, at, n=12, keep=.12)
        im = chroma(im, .003 + .014 * u, at)
        im = rays(im, f, .10 + .55 * u, at, col='ffffff', n=150, inner=.42)
        im = im * (1 - np.clip((u - .93) / .07, 0, 1)) + np.clip((u - .93) / .07, 0, 1)
    if k.get('zoom'):
        im = zoomblur(im, k['zoom'], k.get('at', (.5, .5)))
    if k.get('chroma'):
        im = chroma(im, k['chroma'], k.get('at', (.5, .5)))
    if k.get('rays'):
        im = rays(im, f, k['rays'], k.get('at', (.5, .5)), k.get('raycol', 'ffffff'))
    if k.get('white'):
        im = im * (1 - k['white']) + k['white']
    return np.clip(im, 0, 1)
