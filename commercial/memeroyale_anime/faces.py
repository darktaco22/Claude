"""python3 faces.py DIR : the drawn faces. Front-projected decals in rest-pose metres, one PNG per expression, 2048 px."""
import sys
import skia
OUT = sys.argv[1]
INK = 0xff17131f


class Face:
    def __init__(self, x0, z0, size):
        self.s = skia.Surface(2048, 2048)
        self.c = self.s.getCanvas()
        self.c.clear(0)
        self.x0, self.z0, self.k = x0, z0, 2048 / size

    def P(self, x, z):
        return (x - self.x0) * self.k, (self.z0 - z) * self.k

    def path(self, pts, close=True):
        """Smooth curve (Catmull-Rom) through points."""
        q = [self.P(*p) for p in pts]
        n = len(q)
        p = skia.Path()
        p.moveTo(*q[0])
        for i in range(n if close else n - 1):
            a, b, c, d = (q[(i + j) % n] if close else q[min(max(i + j, 0), n - 1)] for j in (-1, 0, 1, 2))
            p.cubicTo(b[0] + (c[0] - a[0]) / 6, b[1] + (c[1] - a[1]) / 6, c[0] - (d[0] - b[0]) / 6, c[1] - (d[1] - b[1]) / 6, *c)
        return p

    def fill(self, p, col):
        self.c.drawPath(p, skia.Paint(AntiAlias=True, Color=col))

    def line(self, p, w, col=INK):
        self.c.drawPath(p, skia.Paint(AntiAlias=True, Color=col, Style=skia.Paint.kStroke_Style, StrokeWidth=w * self.k,
                                      StrokeCap=skia.Paint.kRound_Cap, StrokeJoin=skia.Paint.kRound_Join))

    def taper(self, pts, w):
        """Ink stroke, thick in the middle, thin at both ends."""
        import numpy as np
        m = skia.PathMeasure(self.path(pts, False), False)
        L = m.getLength()
        a, b = [], []
        for u in np.linspace(0, 1, 40):
            pos, tan = m.getPosTan(L * u)
            r = w * self.k / 2 * max(0.08, np.sin(np.pi * u) ** 0.6)
            a.append((pos.x() - tan.y() * r, pos.y() + tan.x() * r))
            b.append((pos.x() + tan.y() * r, pos.y() - tan.x() * r))
        p = skia.Path()
        p.addPoly([skia.Point(*q) for q in a + b[::-1]], True)
        self.fill(p, INK)

    def dot(self, x, z, rx, rz, col):
        X, Y = self.P(x, z)
        self.c.drawOval(skia.Rect.MakeLTRB(X - rx * self.k, Y - rz * self.k, X + rx * self.k, Y + rz * self.k), skia.Paint(AntiAlias=True, Color=col))

    def save(self, n):
        self.s.makeImageSnapshot().save(f'{OUT}/{n}.png', skia.kPNG)


def pepe(kind):
    f = Face(-0.25, 1.47, 0.5)
    for cx, s in ((-0.100, -1), (0.086, 1)):              # s: +1 is the outer side to the right
        slant = dict(calm=0.004, angry=0.020, glow=0.020, shout=0.022, shock=-0.006)[kind]
        top = dict(calm=0.021, angry=0.016, glow=0.016, shout=0.018, shock=0.040)[kind]
        up = lambda u: 1.236 + top * (1 - u * u) ** 0.7 + slant * u * s                 # upper lid height at u in -1..1
        lo = lambda u: 1.236 - 0.026 * (1 - u * u) ** 0.65 * (1.25 if kind == 'shock' else 1) + max(0, slant) * max(0, u * s) ** 3
        W = 0.077
        us = [i / 10 for i in range(-10, 11)]
        eye = [(cx + W * u, max(up(u), lo(u) + 0.001)) for u in us] + [(cx + W * u, lo(u)) for u in us[::-1][1:-1]]
        p = skia.Path()
        p.addPoly([skia.Point(*f.P(*q)) for q in eye], True)
        f.fill(p, 0xffc8ff9a if kind == 'glow' else 0xffffffff)
        f.c.save()
        f.c.clipPath(p, skia.ClipOp.kIntersect, True)
        px = cx + 0.004 * (-s)
        if kind == 'glow':
            f.dot(px, 1.236, 0.045, 0.05, 0xff7dff5a)
            f.dot(px, 1.236, 0.026, 0.034, 0xfff4fff0)
        elif kind == 'shock':
            f.dot(cx, 1.238, 0.013, 0.014, INK)
        else:
            f.dot(px, 1.234, 0.034, 0.037, INK)
            f.dot(px, 1.229, 0.024, 0.024, 0xff3a2f6b)
            f.dot(px, 1.236, 0.016, 0.019, INK)
            f.dot(px - 0.012, 1.247, 0.009, 0.010, 0xffffffff)
            f.dot(px + 0.013, 1.224, 0.0045, 0.005, 0xffffffff)
        sh = skia.Path()                                  # lid shadow on the white
        sh.addPoly([skia.Point(*f.P(cx + W * u, up(u) + 0.02)) for u in us] + [skia.Point(*f.P(cx + W * u, up(u) - 0.007)) for u in us[::-1]], True)
        f.fill(sh, 0x55302a60)
        f.c.restore()
        f.taper([(cx + W * u * 1.04, max(up(u), lo(u)) + 0.001) for u in us], 0.0085)
        f.taper([(cx + W * u, lo(u)) for u in us], 0.0036)
        f.taper([(cx + W * 0.95 * u, up(u) + 0.017 + 0.004 * (1 - u * u)) for u in us], 0.0034)          # lid crease
        f.taper([(cx + W * 0.7 * u, lo(u) - 0.014) for u in us[3:-3]], 0.0030)                               # bag
        if kind in ('angry', 'shout', 'glow'):
            f.taper([(cx - s * 0.074, 1.262), (cx - s * 0.060, 1.283), (cx - s * 0.052, 1.306)], 0.0045)        # frown
    lipc, lipd = 0xffe05c3c, 0xffa93a2c
    if kind in ('shout', 'shock'):
        o = 0.040 if kind == 'shout' else 0.026
        mouth = f.path([(-0.185, 1.092), (-0.09, 1.108), (0.0, 1.104), (0.09, 1.110), (0.182, 1.092), (0.15, 1.06 - o * .5), (0.06, 1.045 - o), (-0.06, 1.045 - o), (-0.155, 1.06 - o * .5)])
        f.line(mouth, 0.030, INK); f.line(mouth, 0.024, lipc)
        f.fill(mouth, 0xff4a1428)
        f.c.save(); f.c.clipPath(mouth, skia.ClipOp.kIntersect, True)
        f.fill(f.path([(-0.2, 1.12), (0.2, 1.12), (0.15, 1.080), (0, 1.087), (-0.15, 1.080)]), 0xffffffff)
        f.dot(0.0, 1.035 - o, 0.085, 0.030, 0xffe4557a)
        f.c.restore(); f.line(mouth, 0.0035)
    else:
        up = [(-0.205, 1.088), (-0.17, 1.108), (-0.09, 1.112), (0.0, 1.104), (0.09, 1.112), (0.165, 1.110), (0.196, 1.090)]
        lo = [(0.186, 1.055), (0.12, 1.036), (0.0, 1.031), (-0.12, 1.036), (-0.19, 1.056)]
        lips = f.path(up + lo)
        f.fill(lips, lipc)
        d = -0.004 if kind == 'angry' else 0.0
        mid = [(-0.196, 1.074 + d), (-0.10, 1.080), (0.0, 1.072 - d), (0.10, 1.081), (0.188, 1.076 + d)]
        f.c.save(); f.c.clipPath(lips, skia.ClipOp.kIntersect, True)
        f.fill(f.path([(0.2, 1.050), (0.1, 1.047), (0, 1.043), (-0.1, 1.047), (-0.2, 1.050), (-0.2, 1.02), (0.2, 1.02)]), lipd)
        f.c.restore()
        f.line(lips, 0.0036); f.taper(mid, 0.0062)
        f.taper([(-0.13, 1.097), (-0.08, 1.100), (-0.05, 1.098)], 0.0) if False else None
    f.save('pepe_' + kind)


def giga(kind):
    f = Face(-0.1, 1.66, 0.2)
    m = -0.005                                           # the sculpt's centre line
    for s in (-1, 1):
        cx = m + s * 0.0305
        lift = 0.007 if (kind == 'brow' and s > 0) else 0
        inner, outer = (cx - s * 0.017, 1.5895 + lift * .4), (cx + s * 0.024, 1.6015 + lift)
        # brow: heavy wedge
        f.fill(f.path([(inner[0], inner[1] - 0.0030), (inner[0] + s * 0.002, inner[1] + 0.0060), (cx + s * 0.008, 1.6055 + lift), (outer[0], outer[1]),
                       (cx + s * 0.010, 1.5985 + lift)]), INK)
        # narrow eye under a heavy lid
        h = dict(smirk=0.0042, brow=0.0052, serious=0.0036, wide=0.0085)[kind]
        pts = [(cx - s * 0.0145, 1.5790), (cx, 1.5810 + h), (cx + s * 0.0150, 1.5835), (cx + s * 0.002, 1.5790 - h * .55)]
        e = f.path(pts)
        f.fill(e, 0xffffffff)
        f.c.save(); f.c.clipPath(e, skia.ClipOp.kIntersect, True)
        f.dot(cx - s * 0.0005, 1.5815, 0.0050 if kind != 'wide' else 0.0032, 0.0058 if kind != 'wide' else 0.0034, INK)
        f.dot(cx - 0.0020, 1.5832, 0.0014, 0.0015, 0xffffffff)
        f.c.restore()
        f.taper([(cx - s * 0.0165, 1.5785), (cx - s * 0.002, 1.5815 + h), (cx + s * 0.0185, 1.5830)], 0.0030)
        f.taper([(cx - s * 0.010, 1.5760), (cx + s * 0.002, 1.5765 - h * .55), (cx + s * 0.012, 1.5795)], 0.0011)
        f.taper([(cx - s * 0.010, 1.5700), (cx + s * 0.004, 1.5680), (cx + s * 0.014, 1.5715)], 0.0011)
        f.taper([(m + s * 0.020, 1.5470), (m + s * 0.030, 1.5380), (m + s * 0.034, 1.5270)], 0.0015)                   # cheek fold
        f.taper([(cx + s * 0.028, 1.560), (cx + s * 0.022, 1.548), (cx + s * 0.024, 1.534)], 0.0015)                   # cheekbone
    f.taper([(m - 0.0045, 1.594), (m - 0.0035, 1.587)], 0.0013); f.taper([(m + 0.0045, 1.594), (m + 0.0035, 1.587)], 0.0013)
    f.fill(f.path([(m + 0.004, 1.585), (m + 0.009, 1.560), (m + 0.016, 1.547), (m + 0.012, 1.5425), (m + 0.001, 1.5405), (m + 0.004, 1.552)]), 0x66787890)
    f.taper([(m - 0.014, 1.5455), (m - 0.006, 1.5405), (m, 1.5395), (m + 0.007, 1.5405), (m + 0.0145, 1.5455)], 0.0020)
    # moustache joins the beard
    f.fill(f.path([(m - 0.030, 1.521), (m - 0.014, 1.5345), (m, 1.5320), (m + 0.014, 1.5345), (m + 0.030, 1.521), (m + 0.018, 1.5235), (m, 1.5245), (m - 0.018, 1.5235)]), 0xff24242c)
    if kind in ('smirk', 'brow'):
        t = f.path([(m - 0.026, 1.5190), (m - 0.008, 1.5215), (m + 0.012, 1.5225), (m + 0.029, 1.5270), (m + 0.018, 1.5135), (m, 1.5105), (m - 0.014, 1.5130)])
        f.fill(t, 0xffffffff); f.line(t, 0.0014)
        f.taper([(m + 0.027, 1.529), (m + 0.032, 1.5265), (m + 0.033, 1.521)], 0.0018)
    elif kind == 'wide':
        t = f.path([(m - 0.014, 1.517), (m, 1.520), (m + 0.014, 1.517), (m + 0.010, 1.507), (m - 0.010, 1.507)])
        f.fill(t, 0xff4a4a56); f.line(t, 0.0014)
    else:
        f.line(f.path([(m - 0.022, 1.5150), (m, 1.5165), (m + 0.022, 1.5165)], False), 0.0030, 0xff8f8f9c)
    f.save('giga_' + kind)


for k in ('calm', 'angry', 'glow', 'shout', 'shock'):
    pepe(k)
for k in ('smirk', 'brow', 'serious', 'wide'):
    giga(k)
