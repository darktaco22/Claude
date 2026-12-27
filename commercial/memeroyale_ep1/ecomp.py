"""python3 ecomp.py SHOT[,SHOT]|all OUTDIR [frames...] : plates + sky + drawn effects + finishing -> film frames, 1920x1080.
Four clocks: characters on their own drawings, effects on twos, camera and shake on ones, speed lines on fours. env EP, LAY, JOBS."""
import json
import math
import os
import sys

import cv2
import numpy as np
import skia
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, HERE + '/../memeroyale_anime']
import comp as V  # noqa: E402  the test's effects
import core  # noqa: E402
import esky  # noqa: E402
import fxlib as X  # noqa: E402
from core import EASE, acc, ease, fr, mix, snap  # noqa: E402,F401
from fxlib import H, W, Layer, burst, dust, fill, focus, hexc, over, poly, ring, smoke, sparks, streaks, stroke, text  # noqa: E402,F401
EP = os.environ.get('EP', '/root/ep1')
LAY = os.environ.get('LAY', 'lay')
OW, OH = 2048, 1152
_sky = {}
#          para gradients (top colour, strength, bottom colour, strength), bloom, threshold, diffusion, vignette
FIN = dict(ramen=(('1a2a6a', .22), ('ff9a4a', .10), .62, .80, .20, .26), night=(('10205a', .18), ('5ab4d8', .10), .60, .80, .20, .24), red=(('3a0830', .22), ('ff5a30', .12), .55, .82, .18, .28),
           ash=(('100c20', .30), ('5a3040', .12), .40, .86, .16, .36), void=(('000000', .0), ('0c3a30', .10), .85, .70, .30, .30), hope=(('0a2050', .18), ('4affa0', .12), .70, .78, .22, .22),
           dawn=(('6a9ae8', .10), ('ffd0a0', .16), .50, .88, .22, .10), moon=(('000010', .1), ('2a3a6a', .10), .55, .80, .15, .25), flat=(('000000', 0), ('000000', 0), .4, .88, .0, .0))


def SKY(n):
    if n not in _sky:
        _sky[n] = np.load(f'{EP}/tex/sky_{n}.npy').astype(np.float32)
    return _sky[n]


class Cam:
    def __init__(s, c, w=W, h=H, k=1.0):
        s.M, s.loc, s.lens, s.w, s.h = core.lookat(c['loc'], c['look'], c.get('roll', 0)), np.array(c['loc'], float), c['lens'] / k, w, h
        s.look = np.array(c['look'], float)

    def __call__(s, p):
        v = (np.asarray(p, float) - s.loc) @ s.M
        k = s.lens / 36 * s.w / max(-v[2], 1e-3)
        return s.w / 2 + v[0] * k, s.h / 2 - v[1] * k

    def z(s, p):
        return float(-((np.asarray(p, float) - s.loc) @ s.M)[2])

    def scale(s, p):
        return s.lens / 36 * s.w / max(s.z(p), 1e-3)

    def ray(s, x, y, d):
        k = s.lens / 36 * s.w / d
        return s.loc + s.M @ np.array([(x - s.w / 2) / k, -(y - s.h / 2) / k, -d])


class C:
    """One film frame being painted."""

    def __init__(s, name, n):
        s.name, s.n, s.S = name, n, core.make(name)
        s.N = s.S.n
        s.u = n / max(1, s.N - 1)
        s.sec = n / 24
        s.d = s.S.hold(n)
        s.t = n // 2
        s.f = s.S.f0 + n
        s.seed = s.S.f0 * 7 + s.t
        s.slow = s.S.f0 * 7 + n // 4
        s.light = s.S.light
        q = s.S.cam(n)
        s.cam, s.fish = Cam(q), q.get('fish', 0)
        s.dx = s.dy = s.rot = 0.0
        s.zoom, s.ca = 1.0, 0.0
        if name in core.SHOTS and getattr(s.S, 'plates', True):
            s.J, s.rgb, s.a, s.m = s.load(s.d)
        else:
            s.J, s.rgb, s.a, s.m = dict(joints={}, eyes={}), np.zeros((H, W, 3), np.float32), np.zeros((H, W, 1), np.float32), np.zeros((H, W, 3), np.float32)

    # ---- plates, moved from the drawing's camera to this frame's
    def load(s, d):
        p = f'{EP}/{LAY}/{s.name}/{d:04d}'
        if not os.path.exists(p + '_c.png'):                  # animatic: the nearest drawing there is
            have = sorted(int(q[:4]) for q in os.listdir(f'{EP}/{LAY}/{s.name}') if q.endswith('.json'))
            d = min(have, key=lambda q: abs(q - d))
            p = f'{EP}/{LAY}/{s.name}/{d:04d}'
            s.d = d
        c = cv2.imread(p + '_c.png', -1).astype(np.float32) / 255
        m = cv2.imread(p + '_m.png', -1).astype(np.float32) / 255
        k = 4
        c[:, :k, 3] = c[:, k:k + 1, 3]                        # resize halo at the plate's edge
        J = json.load(open(p + '.json'))
        fixed = 'cam' in J or s.S.seg(d)[0] != s.S.seg(s.n)[0]        # a mounted camera's drawing, or one from before a cut: as it is
        ca, cb = s.S.cam(d), s.S.cam(s.n)
        if 'cam' in J and d == s.d:
            s.cam = Cam(J['cam'])
            s.fish = J['cam'].get('fish', 0)
        if fixed or ca == cb:
            x, y = (OW - W) // 2, (OH - H) // 2
            c, m = c[y:y + H, x:x + W], m[y:y + H, x:x + W]
        else:
            A, B = Cam(ca, OW, OH, core.OVER), s.cam
            D = getattr(s.S, 'PLANE', None) or max(.6, float(np.linalg.norm(A.look - A.loc)))
            q = [(0, 0), (OW, 0), (OW, OH), (0, OH)]
            M = cv2.getPerspectiveTransform(np.float32(q), np.float32([B(A.ray(x, y, D)) for x, y in q]))
            c = np.clip(cv2.warpPerspective(c, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE), 0, 1)
            m = cv2.warpPerspective(m, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
        return J, c[:, :, 2::-1], c[:, :, 3:], m

    def b(s, bars):
        """Frame inside the shot, from bars after its start."""
        return bars * core.BAR * 24

    def j(s, who, bone, tail=0):
        return s.J['joints'][who][bone][tail]

    def px(s, who, bone, tail=0):
        return s.cam(s.j(who, bone, tail))

    def eye(s, who):
        """Screen positions of the eyes that face us."""
        e = s.J['eyes'].get(who)
        if not e:
            return []
        q = []
        for p, d, hid in zip(e[:2], e[2:], s.J.get('hid', {}).get(who) or (0, 0)):
            if hid:
                continue
            v = s.cam.loc - np.array(p)
            if np.dot(v / np.linalg.norm(v), d) > .12 and s.cam.z(p) > .1:
                q.append(s.cam(p))
        return q

    @property
    def chars(s):
        return s.m[..., 0]

    def sky(s, name=None, spin=0.0):
        name = name or s.S.lt['sky']
        if name is None:
            return np.zeros((H, W, 3), np.float32) + hexc('04070c')
        return esky.view(SKY(name), s.cam.M, s.cam.lens, W, H, spin)

    def base(s, bg=None):
        """bg: None = the scene's sky, a sky name, gradient stops, or a picture. s.bg keeps it."""
        if bg is None or isinstance(bg, str):
            bg = s.sky(bg)
        elif isinstance(bg, list):
            bg = V.grad(bg)
        s.bg = bg
        return s.rgb + (1 - s.a) * bg

    def behind(s, img, bg2):
        """Repaint what lies behind the plate (effects drawn into the sky)."""
        return s.rgb + (1 - s.a) * bg2

    def alt(s, name):
        """The same frame of an extra plate set."""
        return C(name, s.n)

    # ---- camera events
    def shake(s, amp, seed=0):
        s.ca = max(s.ca, (amp - 9) * .9)
        V.C.shake(s, amp, seed)

    def bump(s, f, dx, dy, dec=3.0):
        """The camera is knocked in the direction of a strike at frame f, on ones, and rings out."""
        k = s.n - f
        if 0 <= k < dec * 5:
            e = math.exp(-k / dec) * math.cos(k * 2.2)
            s.dx += dx * e
            s.dy += dy * e
            s.zoom *= 1 + .02 * math.exp(-k / dec)

    # ---- light
    def glow(s, img, p, r, h, a=.6, world=True, matte=None):
        """Soft additive light round a point (world metres or pixels)."""
        if world:
            if s.cam.z(p) < .1:
                return img
            r = r * s.cam.scale(p)
            p = s.cam(p)
        if r < 2 or not (-r * 2 < p[0] < W + r * 2 and -r * 2 < p[1] < H + r * 2):
            return img
        y, x = np.ogrid[0:H // 4, 0:W // 4]
        g = np.exp(-(((x * 4 - p[0]) ** 2 + (y * 4 - p[1]) ** 2) / (r * r)))
        g = cv2.resize(g.astype(np.float32), (W, H), interpolation=cv2.INTER_LINEAR)
        if matte is not None:
            g = g * (1 - matte)
        return 1 - (1 - img) * (1 - np.clip(g[..., None] * hexc(h) * a, 0, 1))

    def flare(s, img, x, y, h='ff5040', size=1.0, a=1.0, spikes=4, rot=0.0):
        """A drawn lens flare: long streak, star, two ghosts."""
        L = Layer()
        for w, L_, al in ((26, 900, .25), (9, 1300, .75), (3, 1500, 1)):
            L.c.drawPath(poly([(x - L_ * size, y), (x, y - w * size), (x + L_ * size, y), (x, y + w * size)]), fill('ffffff' if w == 3 else h, al * a))
        for i in range(spikes):
            t = rot + math.pi * i / spikes + .3
            r = (190 if i % 2 else 110) * size
            dx, dy = math.cos(t), math.sin(t)
            L.c.drawPath(poly([(x - dx * r, y - dy * r), (x - dy * 6 * size, y + dx * 6 * size), (x + dx * r, y + dy * r), (x + dy * 6 * size, y - dx * 6 * size)]), fill('ffffff', a))
        for k, r in ((.45, 34), (.8, 60), (1.35, 24)):
            L.c.drawCircle(x + (W / 2 - x) * k, y + (H / 2 - y) * k, r * size, fill(h, .12 * a))
        img = s.glow(img, (x, y), 230 * size, h, .7 * a, False)
        q = L.arr()
        return 1 - (1 - img) * (1 - q[..., :3] * q[..., 3:])

    def eyeglow(s, img, who, h='ff3020', size=1.0, trail=0, matte=None):
        for x, y in s.eye(who):
            img = s.glow(img, (x, y), 42 * size, h, .9, False)
            L = Layer()
            L.c.drawOval(skia.Rect.MakeLTRB(x - 13 * size, y - 6 * size, x + 13 * size, y + 6 * size), fill(h))
            L.c.drawOval(skia.Rect.MakeLTRB(x - 8 * size, y - 3.4 * size, x + 8 * size, y + 3.4 * size), fill('fff4e0'))
            if trail:
                L.c.drawPath(poly([(x, y - 5 * size), (x + trail, y - 2), (x, y + 5 * size)]), fill(h, .6))
            img = over(img, L, matte)
        return img

    def rays(s, img, x, y, h, a=.5, n=14, seed=1, spin=.004, matte=None):
        """Broad shafts of light out of a point."""
        L = Layer()
        g = np.random.default_rng(seed)
        for i in range(n):
            t = i / n * 6.283 + g.uniform(-.2, .2) + s.n * spin
            w = g.uniform(.03, .12)
            L.c.drawPath(poly([(x, y), (x + math.cos(t - w) * 2600, y + math.sin(t - w) * 2600), (x + math.cos(t + w) * 2600, y + math.sin(t + w) * 2600)]), fill(h, g.uniform(.25, 1)))
        q = L.arr()
        d = cv2.GaussianBlur(q[..., 3], (0, 0), 6)[..., None]
        yy, xx = np.ogrid[0:H, 0:W]
        fall = np.exp(-np.hypot(xx - x, yy - y) / 1100)[..., None].astype(np.float32)
        d = d * fall * a
        if matte is not None:
            d = d * (1 - matte[..., None])
        return 1 - (1 - img) * (1 - d * hexc(h))

    def motes(s, img, kind='ember', n=50, seed=0, matte=None, speed=1.0, size=1.0):
        """Things in the air, on ones: ember, ash, petal, spark (green hope), paper."""
        g = np.random.default_rng(seed + 50)
        L = Layer()
        T = s.n * speed
        for i in range(n):
            x0, y0, v, z, ph = g.uniform(0, W), g.uniform(0, H), g.uniform(.5, 1.5), g.uniform(.4, 1.6), g.uniform(0, 6.28)
            z = z * (3.0 if i % 17 == 0 else 1)
            if kind in ('ember', 'spark'):
                x, y = (x0 + math.sin(T * .06 + ph) * 40 * z + T * 1.2 * z) % (W + 80) - 40, (y0 - T * 5.5 * v * z) % (H + 80) - 40
                r = 2.6 * z * size * (.6 + .4 * math.sin(T * .5 + ph))
                h = ('ffb060', 'ff6a3a')[i % 2] if kind == 'ember' else ('b8ffb0', '5cff9a')[i % 2]
                L.c.drawCircle(x, y, r * 2.4, fill(h, .22))
                L.c.drawCircle(x, y, r, fill('fff4d0' if z > 1 else h))
            elif kind == 'ash':
                x, y = (x0 + math.sin(T * .03 + ph) * 60 + T * .8 * z) % (W + 80) - 40, (y0 + T * 2.2 * v * z) % (H + 80) - 40
                L.c.drawOval(skia.Rect.MakeXYWH(x, y, 5 * z * size, 3.4 * z * size), fill(('b8a8b4', '7a6a78')[i % 2], .8))
            else:
                x, y = (x0 - T * 5 * v * z) % (W + 160) - 80, (y0 + T * 2.6 * v * z + math.sin(T * .08 + ph) * 30) % (H + 160) - 80
                r = (10 if kind == 'petal' else 15) * z * size
                a, q = T * .12 * v + ph, abs(math.cos(T * .1 + ph)) * .8 + .2
                P_ = [(-1, 0), (0, -q * .62), (1, 0), (0, q * .62)] if kind == 'petal' else [(-1, -q * .7), (1, -q * .7), (1, q * .7), (-1, q * .7)]
                pts = [(x + r * (px * math.cos(a) - py * math.sin(a)), y + r * (px * math.sin(a) + py * math.cos(a))) for px, py in P_]
                if kind == 'paper':
                    L.c.drawPath(poly(pts), stroke('4a1a28', 2.5))
                L.c.drawPath(poly(pts), fill({'petal': ('ffc8d8', 'fff0f4', 'c8f0c0'), 'paper': ('fff4ec', 'ffb8b0', 'e8d0c8')}[kind][i % 3]))
        return over(img, L, matte)

    def candle_glow(s, img, h, a=.55):
        """Light round the Great Candle if it is in the picture (drawn behind the characters)."""
        import sets_data as sets
        base = {'roof': -62}.get(s.S.set, 0)
        for z, r, k in ((60, 110, .55), (150, 150, .75), (205, 60, 1)):
            img = s.glow(img, (*sets.GREAT, z + base), r, h, a * k, matte=s.chars)
        return img

    def flash(s, img, f, h='ffffff', a=.8, dec=3.0):
        k = s.n - f
        return img if k < 0 or k > dec * 4 else img + (hexc(h) - img) * a * math.exp(-k / dec)

    # ---- finishing
    def finish(s, img, bloom=None, vig=None, raw=False, light=None):
        p = FIN[light or s.light]
        if hasattr(s.S, 'over') and s.name in core.ORDER:       # effects added on top of the shot's own, before the finishing
            img = s.S.over(s, img)
        if not raw:
            (ct, at), (cb, ab), bl, th, di, vg = p
            y = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]
            t, b = np.clip(1 - y / .55, 0, 1) ** 1.3 * at, np.clip((y - .5) / .5, 0, 1) ** 1.2 * ab
            img = img * (1 - t) + img * hexc(ct) * 1.6 * t                           # multiply down from the top
            img = 1 - (1 - np.clip(img, 0, 1)) * (1 - hexc(cb) * b)                    # screen up from the floor
            img = X.bloom(img, th=th, amt=bl if bloom is None else bloom)
            if di:                                                                     # diffusion: a veil of the picture's own light
                q = cv2.GaussianBlur(cv2.resize(img, (W // 4, H // 4), interpolation=cv2.INTER_AREA), (0, 0), 9)
                q = cv2.resize(q, (W, H), interpolation=cv2.INTER_LINEAR)
                img = img * (1 - di) + (1 - (1 - img) * (1 - q * .62)) * di
            vg = vg if vig is None else vig
            if vg:
                yy, xx = np.ogrid[-1:1:H * 1j, -1:1:W * 1j]
                img = img * (1 - vg * np.clip((xx ** 2 * .7 + yy ** 2 * .6) - .25, 0, 1) ** 1.4)[..., None].astype(np.float32)
        if s.fish:                                              # an action camera's bent edges: the corners stay, the middle swells
            y, x = np.mgrid[0:H, 0:W].astype(np.float32)
            x, y = (x - W / 2) / (W / 2), (y - H / 2) / (W / 2)
            r2, R = x * x + y * y, 1 + (H / W) ** 2
            k = (1 + s.fish * r2) / (1 + s.fish * R)
            img = cv2.remap(img.astype(np.float32), (x * k + 1) * W / 2, y * k * W / 2 + H / 2, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
        z = s.zoom * (1 + (abs(s.dx) + abs(s.dy)) / W * 2.6 + abs(s.rot) * .022)
        if z != 1 or s.dx or s.dy or s.rot:
            M = cv2.getRotationMatrix2D((W / 2, H / 2), s.rot, z)
            M[:, 2] += (s.dx, s.dy)
            img = cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        if s.ca >= 1:                                           # colour fringes on the big hits
            q, k = img.copy(), int(s.ca)
            q[:, k:, 0], q[:, :-k, 2] = img[:, :-k, 0], img[:, k:, 2]
            img = q
        return np.clip(img, 0, 1)


# ------------------------------------------------------------------ words on the picture
SUB = skia.FontMgr().matchFamilyStyle('Noto Sans CJK JP', skia.FontStyle(700, 5, skia.FontStyle.kUpright_Slant))


def subtitle(img, s, a=1.0):
    L = Layer()
    f = skia.Font(SUB, 50)
    w = f.measureText(s)
    x, y = W / 2 - w / 2, 1002
    L.c.drawString(s, x, y, f, stroke('0c0a18', 11, .9 * a))
    L.c.drawString(s, x, y, f, fill('fffbe8', a))
    return over(img, L)


def big(L, jp, x, y, size, h='fff3cf', out='17131f', out2='e8433f', rot=0.0, skew=.12, sx=1.0, face='jp', space=0):
    """Impact lettering, thick double outline. Kept inside the frame, also while it overshoots."""
    import fxlib
    half = (fxlib.text_w(jp, face) * size + space * (len(jp) - 1)) * sx / 2 + size * .16
    r_ = math.radians(rot)
    hw, hh = half * abs(math.cos(r_)) + size * .5 * abs(math.sin(r_)), half * abs(math.sin(r_)) + size * .5 * abs(math.cos(r_))
    x = 960 if hw > 930 else min(max(x, hw + 30), 1890 - hw)
    y = 540 if hh > 510 else min(max(y, hh + 30), 1050 - hh)
    L.c.save()
    L.c.translate(x, y)
    L.c.rotate(rot)
    L.c.scale(sx, 1)
    text(L.c, jp, 0, size * .36, size, h, out=out, ow=size * .11, out2=out2, ow2=size * .2, face=face, skew=skew, space=space)
    L.c.restore()


def caption(L, s, x, y, size=44, h='ffffff', align='l', a=1.0, face='serif'):
    text(L.c, s, x, y, size, h, out='0c0a18', ow=size * .16, face=face, align=align, a=a)


_vo = None


def lines_at(f):
    """Subtitles showing at a film frame."""
    global _vo
    import script
    if _vo is None:
        env = json.load(open(EP + '/vo/env.json'))
        _vo = []
        for l in script.LINES:
            if l[1] in core.SHOTS:
                a = core.SHOTS[l[1]].f0 + l[2] * 24
                e_ = env[l[0]]['env']
                last = max([i for i, v in enumerate(e_) if v > .12] or [len(e_) - 1]) * 2000 / 48000        # a line leaves with the voice, not with the file
                _vo.append((a, a + (last + .30) * 24, l[5] if len(l) > 5 else l[4]))
    return [t for a, b, t in _vo if a <= f < b and t]


def one(a):
    cv2.setNumThreads(1)
    name, n, out = a
    p = f'{out}/{core.SHOTS[name].f0 + n:05d}.png'
    if os.path.exists(p) and not os.environ.get('FORCE'):
        return
    c = C(name, n)
    img = c.S.fx(c)
    for t in lines_at(c.f)[-1:]:
        img = subtitle(img, t)
    cv2.imwrite(p + '.tmp.png', (np.clip(img, 0, 1)[:, :, ::-1] * 255 + .5).astype(np.uint8), [cv2.IMWRITE_PNG_COMPRESSION, 1])
    os.replace(p + '.tmp.png', p)


if __name__ == '__main__':
    import ecomp                                              # one module object for acts and workers
    from multiprocessing import Pool
    core.load()
    out = sys.argv[2]
    os.makedirs(out, exist_ok=True)
    names = core.ORDER if sys.argv[1] == 'all' else sys.argv[1].split(',')
    jobs = [(s, n, out) for s in names for n in ([int(x) for x in sys.argv[3:]] if len(sys.argv) > 3 else range(core.SHOTS[s].n))]
    with Pool(int(os.environ.get('JOBS', 4))) as p:
        for _ in p.imap_unordered(ecomp.one, jobs, chunksize=4):
            pass
