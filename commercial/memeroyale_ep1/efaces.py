"""python3 efaces.py TEXDIR : drawn faces of the episode (front-projected decals, metres in the rest pose). Every talking face has an _o (open) twin."""
import sys

import cv2
import skia
sys.path.insert(0, '../memeroyale_anime')
import faces as F  # noqa: E402  (also writes the test's faces: calm angry glow shout shock / smirk brow serious wide)
from faces import INK, Face  # noqa: E402


def clip(f, p, fn):
    f.c.save()
    f.c.clipPath(p, skia.ClipOp.kIntersect, True)
    fn()
    f.c.restore()


def polyp(f, pts):
    p = skia.Path()
    p.addPoly([skia.Point(*f.P(*q)) for q in pts], True)
    return p


US = [i / 10 for i in range(-10, 11)]


def pepe(name, slant=.004, top=.021, low=.026, iris=1.0, dx=0, dz=0, mouth='flat', tears=0, frown=0, shut=0, wet=0):
    f = Face(-0.25, 1.47, 0.5)
    for cx, s in ((-0.100, -1), (0.086, 1)):
        f.dot(cx, 1.236, .070, .030, 0xff72c64a)                # the sculpt's own painted pupils
        up = lambda u: 1.236 + top * (1 - u * u) ** .7 + slant * u * s
        lo = lambda u: 1.236 - low * (1 - u * u) ** .65 + max(0, slant) * max(0, u * s) ** 3
        W = .077
        if shut:
            k = -1 if shut == 1 else 1                       # 1 squeezed shut, 2 happy arcs
            f.taper([(cx + W * u, 1.232 + k * .017 * (1 - u * u) - (.010 * abs(u) if shut == 1 else 0)) for u in US], .013)
            if shut == 1:
                f.taper([(cx + s * .085, 1.262), (cx + s * .055, 1.246), (cx + s * .022, 1.240)], .006)
                f.taper([(cx + s * .085, 1.205), (cx + s * .055, 1.216), (cx + s * .022, 1.222)], .005)
        else:
            p = polyp(f, [(cx + W * u, max(up(u), lo(u) + .001)) for u in US] + [(cx + W * u, lo(u)) for u in US[::-1][1:-1]])
            f.fill(p, 0xffffffff)

            def eye():
                x, z = cx + .004 * -s + dx, 1.234 + dz
                f.dot(x, z, .034 * iris, .037 * iris, INK)
                f.dot(x, z - .005, .024 * iris, .024 * iris, 0xff3a2f6b)
                f.dot(x, z + .002, .016 * iris, .019 * iris, INK)
                f.dot(x - .012, z + .013, .010 + .005 * wet, .011 + .005 * wet, 0xffffffff)
                f.dot(x + .013, z - .010, .005 + .004 * wet, .0055 + .004 * wet, 0xffffffff)
                if wet:
                    f.fill(polyp(f, [(cx + W * u, lo(u) + .010 * (1 - u * u) + .002) for u in US] + [(cx + W * u, lo(u) - .01) for u in US[::-1]]), 0xffbfe8ff)
                f.fill(polyp(f, [(cx + W * u, up(u) + .02) for u in US] + [(cx + W * u, up(u) - .007) for u in US[::-1]]), 0x55302a60)
            clip(f, p, eye)
            f.taper([(cx + W * u * 1.04, max(up(u), lo(u)) + .001) for u in US], .0085)
            f.taper([(cx + W * u, lo(u)) for u in US], .0036)
            f.taper([(cx + W * .95 * u, up(u) + .017 + .004 * (1 - u * u)) for u in US], .0034)
            f.taper([(cx + W * .7 * u, lo(u) - .014) for u in US[3:-3]], .0030)
        if frown > 0:
            f.taper([(cx - s * .074, 1.262), (cx - s * .060, 1.283), (cx - s * .052, 1.306)], .0045)
        if frown < 0:                                        # worried brows
            f.taper([(cx - s * .070, 1.300), (cx - s * .02, 1.291), (cx + s * .050, 1.272)], .0060)
        if tears:
            for q in ((-.026, .010), (.030, .007)):
                f.fill(f.path([(cx + q[0] - q[1], 1.204), (cx + q[0] + q[1], 1.204), (cx + q[0] + q[1] * 1.25, 1.13), (cx + q[0], 1.085 - .03 * tears), (cx + q[0] - q[1] * 1.25, 1.13)]), 0xffbfe8ff)
                f.line(f.path([(cx + q[0] - q[1], 1.204), (cx + q[0] - q[1] * 1.25, 1.13), (cx + q[0], 1.085 - .03 * tears), (cx + q[0] + q[1] * 1.25, 1.13), (cx + q[0] + q[1], 1.204)], False), .0022, 0xff4a7ab4)
    lip, dk = 0xffe05c3c, 0xffa93a2c
    if mouth in ('open', 'shout', 'sado', 'smileo'):
        o = dict(open=.018, shout=.044, sado=.018, smileo=.026)[mouth]
        c = dict(open=0, shout=0, sado=-.016, smileo=.012)[mouth]                       # corners up or down
        w = dict(open=.80, shout=1, sado=.78, smileo=.95)[mouth]
        m = f.path([(-.185 * w, 1.088 + c), (-.09 * w, 1.106), (0, 1.104), (.09 * w, 1.107), (.182 * w, 1.088 + c), (.15 * w, 1.06 - o * .5 + c * .6), (.06 * w, 1.050 - o), (-.06 * w, 1.050 - o), (-.155 * w, 1.06 - o * .5 + c * .6)])
        f.line(m, .030, INK)
        f.line(m, .024, lip)
        f.fill(m, 0xff4a1428)

        def ins():
            if mouth != 'sado':
                f.fill(f.path([(-.2, 1.13), (.2, 1.13), (.15, 1.084), (0, 1.090), (-.15, 1.084)]), 0xffffffff)
            f.dot(0, 1.036 - o, .075, .024, 0xffe4557a)
        clip(f, m, ins)
        f.line(m, .0035)
    elif mouth == 'grit':
        m = f.path([(-.18, 1.082), (-.09, 1.108), (0, 1.103), (.09, 1.109), (.178, 1.084), (.13, 1.040), (0, 1.030), (-.13, 1.040)])
        f.line(m, .026, INK)
        f.line(m, .020, lip)
        f.fill(m, 0xffffffff)
        f.taper([(-.17, 1.072), (0, 1.066), (.17, 1.072)], .004)
        for x in (-.12, -.08, -.04, 0, .04, .08, .12):
            f.taper([(x, 1.105), (x * 1.02, 1.035)], .0028)
        f.line(m, .0035)
    else:
        c = dict(flat=0, sad=-.022, smile=.020)[mouth]
        q = lambda x: c * (abs(x) / .19) ** 1.6
        U = [(-.205, 1.088), (-.17, 1.108), (-.09, 1.112), (0, 1.104), (.09, 1.112), (.165, 1.110), (.196, 1.090)]
        L = [(.186, 1.055), (.12, 1.036), (0, 1.031), (-.12, 1.036), (-.19, 1.056)]
        lips = f.path([(x, z + q(x)) for x, z in U + L])
        f.fill(lips, lip)
        clip(f, lips, lambda: f.fill(f.path([(x, z + q(x)) for x, z in [(.2, 1.050), (.1, 1.047), (0, 1.043), (-.1, 1.047), (-.2, 1.050), (-.2, 1.01), (.2, 1.01)]]), dk))
        f.line(lips, .0036)
        f.taper([(x, z + q(x)) for x, z in [(-.196, 1.074), (-.10, 1.080), (0, 1.072), (.10, 1.081), (.188, 1.076)]], .0062)
    f.save('pepe_' + name)


def apu(name, top=.052, low=.050, iris=1.0, slant=-.004, mouth='smile', star=0, tears=0, brow=0, shut=0, skin=0xffa4d81c):
    """The kid: the old painted face is covered with skin, then huge round eyes and a small mouth."""
    f = Face(-.32, 1.55, .64)
    f.fill(f.path([(-.262, 1.30), (-.23, 1.42), (-.10, 1.452), (0, 1.43), (.11, 1.452), (.24, 1.42), (.272, 1.30), (.268, 1.18), (.19, 1.095), (0, 1.075), (-.18, 1.095), (-.258, 1.18)]), skin)
    for cx, s in ((-.108, -1), (.112, 1)):
        W = .088
        up = lambda u: 1.322 + top * max(0, 1 - u * u) ** .55 + slant * u * s
        lo = lambda u: 1.322 - low * max(0, 1 - u * u) ** .55
        if shut:
            k = -1 if shut == 1 else 1
            f.taper([(cx + W * .85 * u, 1.312 + k * .026 * (1 - u * u)) for u in US], .013)
        else:
            p = polyp(f, [(cx + W * u, up(u)) for u in US] + [(cx + W * u, lo(u)) for u in US[::-1][1:-1]])
            f.fill(p, 0xffffffff)

            def eye():
                x, z = cx - s * .010, 1.318
                f.dot(x, z, .050 * iris, .050 * iris, INK)
                f.dot(x, z - .012, .038 * iris, .034 * iris, 0xff6a3a1c)
                f.dot(x, z + .002, .024 * iris, .027 * iris, INK)
                f.dot(x - .017, z + .019, .0150, .0165, 0xffffffff)
                f.dot(x + .018, z - .018, .0075, .008, 0xffffffff)
                if star:
                    import math
                    q = [(x + math.sin(i * math.pi / 5) * (.036 if i % 2 == 0 else .015), z + math.cos(i * math.pi / 5) * (.036 if i % 2 == 0 else .015)) for i in range(10)]
                    f.fill(polyp(f, q), 0xffffe066)
                if tears:
                    f.fill(polyp(f, [(cx + W * u, lo(u) + .020 * (1 - u * u) + .003) for u in US] + [(cx + W * u, lo(u) - .02) for u in US[::-1]]), 0xffbfe8ff)
                f.fill(polyp(f, [(cx + W * u, up(u) + .03) for u in US] + [(cx + W * u, up(u) - .010) for u in US[::-1]]), 0x44302a60)
            clip(f, p, eye)
            f.taper([(cx + W * u * 1.03, up(u) + .001) for u in US], .0105)
            f.taper([(cx + W * u, lo(u)) for u in US], .0040)
        if tears > 1:
            f.fill(f.path([(cx - .014, 1.272), (cx + .014, 1.272), (cx + .017, 1.18), (cx, 1.115), (cx - .017, 1.18)]), 0xffbfe8ff)
            f.line(f.path([(cx - .014, 1.272), (cx - .017, 1.18), (cx, 1.115), (cx + .017, 1.18), (cx + .014, 1.272)], False), .003, 0xff4a7ab4)
        b = {0: (1.405, 1.408, 1.400), 1: (1.392, 1.404, 1.412), -1: (1.422, 1.410, 1.392)}[brow]
        f.taper([(cx - s * .05, b[0]), (cx, b[1]), (cx + s * .055, b[2])], .009)
        f.dot(cx + s * .085, 1.225, .034, .016, 0x66ff6a5a)
    lip = 0xffc8641e
    if mouth in ('open', 'yell', 'cryo'):
        w, h = dict(open=(.060, .034), yell=(.100, .060), cryo=(.075, .040))[mouth]
        c = -.012 if mouth == 'cryo' else .010
        m = f.path([(-w, 1.186 + c), (0, 1.190), (w, 1.186 + c), (w * .72, 1.170 - h * .5), (0, 1.176 - h), (-w * .72, 1.170 - h * .5)])
        f.line(m, .016, INK)
        f.line(m, .011, lip)
        f.fill(m, 0xff4a1428)
        clip(f, m, lambda: f.dot(0, 1.168 - h, w * .6, .018, 0xffe4557a))
        f.line(m, .003)
    else:
        c = .020 if mouth == 'smile' else (-.018 if mouth == 'sad' else 0)
        pts = [(x, 1.168 + c * (abs(x) / .09) ** 1.7) for x in (-.09, -.05, 0, .05, .09)]
        f.line(f.path(pts, False), .019, INK)
        f.line(f.path(pts, False), .013, lip)
        f.taper(pts, .004)
    f.save('apu_' + name)


def giga_open(src, name):
    """Same face, mouth open: the lip line of the test's drawing is covered, a small dark mouth drawn."""
    f = Face(-0.1, 1.66, 0.2)
    f.c.drawImage(skia.Image.open(f'{F.OUT}/giga_{src}.png'), 0, 0)
    m = -.005
    t = f.path([(m - .021, 1.5165), (m, 1.5205), (m + .021, 1.5180), (m + .014, 1.5050), (m, 1.5020), (m - .014, 1.5045)])
    f.fill(t, 0xff3a2a34)
    clip(f, t, lambda: f.fill(f.path([(m - .03, 1.525), (m + .03, 1.525), (m + .02, 1.5150), (m, 1.5165), (m - .02, 1.5145)]), 0xffffffff))
    f.line(t, .0014)
    f.save('giga_' + name)


im = cv2.imread(F.OUT + '/apu_flat.png').reshape(-1, 3)[::7]
g = im[(im[:, 1] > 150) & (im[:, 1].astype(int) - im[:, 0] > 90) & (im[:, 1].astype(int) - im[:, 2] > 20)]
v, n = __import__('numpy').unique(g, axis=0, return_counts=True)
b_, g_, r_ = (int(x) for x in v[n.argmax()])
SK = 0xff000000 | r_ << 16 | g_ << 8 | b_
pepe('calm_o', mouth='open')
pepe('sad', slant=-.014, top=.012, low=.024, dz=-.008, mouth='sad', frown=-1, wet=1)
pepe('sad_o', slant=-.014, top=.012, low=.024, dz=-.008, mouth='sado', frown=-1, wet=1)
pepe('cry', slant=-.014, top=.014, low=.024, mouth='sad', frown=-1, wet=1, tears=1)
pepe('cry_o', slant=-.014, top=.014, low=.024, mouth='sado', frown=-1, wet=1, tears=1)
pepe('hurt', shut=1, mouth='grit')
pepe('grit', slant=.020, top=.014, mouth='grit', frown=1, iris=.9)
pepe('angry_o', slant=.020, top=.016, mouth='open', frown=1)
pepe('smile', slant=.006, top=.020, mouth='smile')
pepe('smile_o', slant=.006, top=.020, mouth='smileo')
pepe('happy', shut=2, mouth='smileo')
pepe('side', dx=.026, mouth='flat')
apu('happy', skin=SK); apu('happy_o', mouth='open', skin=SK)
apu('star', star=1, top=.058, low=.054, iris=1.1, skin=SK); apu('star_o', star=1, top=.058, low=.054, iris=1.1, mouth='yell', skin=SK)
apu('shock', iris=.55, top=.060, low=.056, brow=-1, mouth='open', skin=SK)
apu('cry', tears=2, brow=-1, mouth='sad', skin=SK); apu('cry_o', tears=2, brow=-1, mouth='cryo', skin=SK)
apu('brave', tears=1, brow=1, slant=.010, top=.046, mouth='flat', skin=SK); apu('brave_o', tears=1, brow=1, slant=.010, top=.046, mouth='yell', skin=SK)
giga_open('serious', 'serious_o'); giga_open('smirk', 'smirk_o')
