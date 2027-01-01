"""What happens on top of the painting: speed, light, impact frames, sucking, letters. Every effect is drawn in the same language (ink, dots, offset colour)."""
import cv2
import numpy as np
import ink as I
from ink import hexc


def look(x):
    k = x.get('lookx', {})
    o = {q: v for q, v in k.items() if q in ('haze', 'hazes', 'sky', 'key', 'rim', 'fill', 'amb', 'near', 'glow', 'edge', 'ca', 'emhaze', 'blackout', 'glhaze', 'win', 'kf')}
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
    o = a
    for j in range(1, 7):                                          # six doublings = 64 steps: no ghost edges
        s = 1 + k / 2 ** j
        M = np.float32([[s, 0, (1 - s) * c[0] * W], [0, s, (1 - s) * c[1] * H]])
        o = (o + cv2.warpAffine(o, M, (W, H), borderMode=cv2.BORDER_REFLECT)) / 2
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


def strike(im, x, y, s, age, col, seed, ink='1c1040'):
    """A blow lands: an inked star that bursts open and thins out, splinters, a ring of print dots. x, y 0..1, s = size against the picture's height."""
    import skia
    H, W = im.shape[:2]
    g = np.random.default_rng(seed)
    buf = np.zeros((H, W, 4), np.uint8)
    sf = skia.Surface.MakeRasterDirect(skia.ImageInfo.Make(W, H, skia.kRGBA_8888_ColorType, skia.kPremul_AlphaType), buf)
    cv, c = sf.getCanvas(), np.array((x * W, y * H))
    R = s * H * (.55, .95, 1.1, 1.2, 1.28)[min(4, age)]
    hole = (0, .12, .52, .74, .88)[min(4, age)]
    P = lambda q: skia.Point(float(q[0]), float(q[1]))
    C = lambda h, a=1: skia.Paint(AntiAlias=True, Color4f=skia.Color4f(*map(float, hexc(h)), a))
    n, ph = 13, g.uniform(0, 6)
    an = [ph + 2 * np.pi * i / (2 * n) + g.uniform(-.07, .07) for i in range(2 * n)]
    rr = [R * (g.uniform(.8, 1.25) if i % 2 else g.uniform(.38, .5)) for i in range(2 * n)]
    for k, h in ((1.13, ink), (1.0, col), (.74, 'ffffff')):
        p = skia.Path()
        p.addPoly([P(c + np.array((np.cos(a), np.sin(a))) * r * k) for a, r in zip(an, rr)], True)
        if hole:
            p.addCircle(*map(float, c), float(R * hole * .62 * k))
            p.setFillType(skia.PathFillType.kEvenOdd)
        cv.drawPath(p, C(h))
    for i in range(16):
        a, r0, l, w = g.uniform(0, 6.28), R * g.uniform(1.0, 1.35) * (1 + .12 * age), R * g.uniform(.25, .9), R * g.uniform(.02, .055)
        d = np.array((np.cos(a), np.sin(a)))
        m = np.array((-d[1], d[0]))
        cv.drawPath(skia.Path().addPoly([P(c + d * r0 + m * w), P(c + d * (r0 + l)), P(c + d * r0 - m * w)], True), C(ink if i % 3 == 0 else col))
    del cv, sf
    a = buf[..., 3:].astype(np.float32) / 255
    im = im * (1 - a) + buf[..., :3].astype(np.float32) / 255
    Y, X = np.mgrid[0:H, 0:W].astype(np.float32)
    d = np.hypot(X - c[0], Y - c[1]) / (R * 2.1)
    dt = I.dots(np.clip(.75 * (1 - d) * (d > .55), 0, 1), 9 * H / 1006, 30)
    return 1 - (1 - im) * (1 - hexc(col) * (dt * .55)[..., None])


def run(r, x, f):
    im, k = r['rgb'], x.get('lookx', {})
    for i, m in enumerate(k.get('marks', [])):
        hit = strike(im, m['x'], m['y'], m['s'] * m['r'], m['age'], m['col'], f - m['age'] + i * 31)
        if m['age'] > 0:                                           # one frame in front, then it opens behind them: never over a face
            q = cv2.GaussianBlur(r['a'].astype(np.float32), (0, 0), 1.2 * im.shape[0] / 1006)[..., None]
            hit = hit * (1 - q) + im * q
        im = hit
    if k.get('splash'):
        import hud
        im = hud.splash(im, r['a'], k['splash'], f)
    if k.get('vs'):
        import hud
        im = hud.split(im, r['a'], k['vs'], f)
    if k.get('echo') or k.get('style') or k.get('energy'):
        import styles
        if k.get('echo'):
            im = styles.echo(im, r['a'] & (np.abs(r['d']['id'] - k['echo'].get('only', 1) - .15) < .3), r['bg'], k['echo'], f)      # the ghosts of ONE of them
        for q in ([k['style']] if isinstance(k.get('style'), dict) else k.get('style') or []):
            im = styles.apply(im, r['a'], r, q, f)
        if k.get('energy'):
            im = styles.energy(im, k['energy'], f, im.shape[0] / 1006)
    held = bool(k.get('held')) and r['a'].any()                    # speed tears at the world, not at the one we follow: he is cut out, the rest is smeared without him, he goes back on top
    if held:
        fig, fa = im.copy(), cv2.GaussianBlur(r['a'].astype(np.float32), (0, 0), 1.4 * im.shape[0] / 1006)[..., None]
        im = im * (1 - fa) + (r['bg'] * .7 + im * .3) * fa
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
    if held:
        fa = fa * k['held']
        im = im * (1 - fa) + (1 - (1 - fig) * (1 - .22 * im)) * fa         # a little of the light behind shines over him
    if k.get('duo'):                                                # three inks only: the frames right after a cut
        a, b, c = (hexc(q) for q in k['duo'])
        g = im.mean(-1)
        t = np.clip((g - .30) * 7, 0, 1)[..., None]
        red = np.clip((im[..., 0] - np.maximum(im[..., 1], im[..., 2]) - .22) * 7, 0, 1)[..., None]
        im = (a * (1 - t) + b * t) * (1 - red) + c * red
    if k.get('invert'):
        g = im.mean(-1, keepdims=True)
        im = np.clip((.62 - g) * 4 + .5, 0, 1) * np.array((1, .97, .94))
    if k.get('pool'):                                               # only a small pool of light is left
        H, W = im.shape[:2]
        x, y = k.get('at', (.5, .5))
        Y, X = np.mgrid[0:H, 0:W].astype(np.float32)
        d = np.hypot((X / W - x) * W / H, Y / H - y)
        im = im * (1 - k['pool'] * np.clip((d - .28) / .75, 0, 1) ** .8)[..., None]
    if k.get('panels'):
        import styles
        im = styles.panels(im, r['a'], k['panels'], f)
    if k.get('fade'):
        im = im * (1 - k['fade'])
    if k.get('hud'):
        import hud
        im = hud.draw(im, k['hud'], f)
    if k.get('white'):
        im = im * (1 - k['white']) + k['white']
    return np.clip(im, 0, 1)
