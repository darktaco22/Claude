"""The cast, cut from simple shapes. The memes share one build (stub body, huge head); people are taller with smaller heads. The CEOs are paper caricatures."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cut import Doll, arc, blob, box, ell, joint, np, rbox, sheet, star, word


def meme(neck=1.28, top='4a3aa6', skin='5aa63c', foot=None, sleeve=None, arm=True, w=1.0):
    s = Doll(neck)
    for x in (-.36, .36):
        o = sheet(s.body, np.r_[ell(x, .02, .37, .27, 0, 0, 180)], foot or skin)
        s.legs['leg' if x < 0 else 'other'] = o
    s.torso = sheet(s.body, [(-.52 * w, 1.42), (.52 * w, 1.42), (.80 * w, .18), (-.80 * w, .18)], top)
    if arm:
        s.arm(.50 * w, 1.24, sleeve or top, skin)
    return s


def pepe():
    G, V, O = '58a83a', '5140ae', 'eab73c'
    s = meme(top=V, skin=G)
    s.legs['peg'] = sheet(s.body, box(-.43, 0, -.30, .30), 'b98246', -.0005) + sheet(s.body, box(-.50, 0, -.23, .07), '8a5a2c', -.0004) + sheet(s.root, [(.84, 0), (.94, 0), (.80, 1.16), (.70, 1.16)], 'b98246', .26) + sheet(s.root, rbox(.50, 1.06, 1.0, 1.20, .06), '8a5a2c', .27)
    sheet(s.body, box(-.05, .18, .05, 1.40), O, sh=0)
    sheet(s.body, [(-.70, .70), (.70, .70), (.74, .56), (-.74, .56)], '7a4a26')
    sheet(s.body, ell(0, .63, .12, .11), O)
    h, f = s.head, s.face
    sheet(h, blob((-1.22, .62), (-1.08, .18), (-.5, -.04), (.5, -.04), (1.08, .18), (1.22, .62), (1.0, 1.18), (.4, 1.36), (-.4, 1.36), (-1.0, 1.18)), G)
    for x in (-.50, .50):
        sheet(h, ell(x, 1.14, .50, .42), G, sh=.02)
    s.eyes((-.47, .47), 1.02, .40, .25, .125, '4a9430', half=.30)
    s.brows((-.47, .47), 1.33, .34, .035, '2f6a1e')
    s.mouth(0, .40, .78, lip='b5502f', line='6e2417')
    t = s.hat = joint(h, (0, 1.40, .20))
    sheet(t, [(-.86, .0), (.86, .0), (.20, 1.60), (.62, 1.22), (.30, 1.86), (-.12, 1.74)], V)
    sheet(t, star(-.05, .72, .26), 'f6cb45')
    sheet(t, ell(0, .02, 1.42, .17), V)
    return s.done()


def apu():
    G = '93d343'
    s = meme(top='a83ab0', skin=G)
    sheet(s.body, [(-.24, 1.40), (.24, 1.40), (.34, .18), (-.34, .18)], 'f5ded6')
    sheet(s.body, star(0, .92, .20, 4, .5), 'eab73c')
    h, f = s.head, s.face
    sheet(h, blob((-1.18, .62), (-1.0, .14), (-.4, -.06), (.4, -.06), (1.0, .14), (1.18, .62), (1.05, 1.22), (.5, 1.50), (0, 1.40), (-.5, 1.50), (-1.05, 1.22)), G)
    s.eyes((-.46, .46), .96, .40, .43, .24, '7fbd36', pc='4a2616')
    for p in s.pup:
        sheet(p, ell(.08, .10, .075, .085), 'ffffff', sh=0)
    s.brows((-.46, .46), 1.46, .20, .035, '4c8a20')
    for x in (-.80, .80):
        sheet(f, ell(x, .46, .17, .10), 'f2a070', sh=0)
    s.mouth(0, .34, .36, line='8a3a20')
    for q in (-1, 1):
        for a in (40, 66, 92, 118):
            c, n = np.cos(np.radians(a)), np.sin(np.radians(a))
            sheet(h, ell(q * (.18 + c * 1.02), .74 + n * .90, .20, .085, q * (a + 62)), 'eab73c', .2, sh=.02)
    return s.done()


def chill():
    T, W = 'd9903f', 'e4dfd3'
    s = Doll(1.50, (.06, 0))
    s.legs['other'] = sheet(s.body, rbox(-.72, 0, .02, .30, .13), 'c8332e') + sheet(s.body, box(-.70, 0, .0, .08), 'f7f4ea', sh=0) + sheet(s.body, rbox(.10, 0, .84, .30, .13), 'c8332e') + sheet(s.body, box(.12, 0, .82, .08), 'f7f4ea', sh=0)
    sheet(s.body, (np.array([(-.60, .80), (.62, .80), (.66, .24), (.08, .24), (.02, .52), (-.04, .24), (-.62, .24)])), '5f86b4')
    sheet(s.body, rbox(-.68, .60, .68, 1.66, .22), W)
    sheet(s.body, box(-.66, .60, .66, .70), 'cbc5b6', sh=0)
    s.arm(.56, 1.42, W, T, .62)
    h, f = s.head, s.face
    for x in (-.52, .30):
        sheet(h, ell(x, 1.50, .19, .28, 12 if x < 0 else -12), T)
        sheet(h, ell(x, 1.47, .10, .17, 12 if x < 0 else -12), 'a4642a', sh=0)
    sheet(h, blob((-.98, .70), (-.86, .14), (-.3, -.06), (.5, -.06), (.96, .18), (.98, .80), (.72, 1.36), (.1, 1.50), (-.62, 1.32)), T)
    sheet(f, rbox(-.10, .16, 1.30, .80, .30), 'e3a052')                                  # the snout
    sheet(f, ell(1.18, .70, .21, .16), '2e2830')
    s.eyes((-.26, .40), 1.04, .19, .16, .085, 'c17d32', half=.18)
    s.brows((-.26, .40), 1.33, .19, .035, '6a4526')
    s.mouth(.60, .38, .40, line='5a2a1c')
    return s.done(.10, .05)


def bonk():
    A, C = 'ee8f2e', 'f8e6c4'
    s = meme(top=A, skin=C, foot=C, sleeve=A)
    s.tail = sheet(s.body, ell(.92, .98, .26, .42, -24), A, -.01)
    sheet(s.body, ell(0, .74, .42, .54), C, sh=0)
    b = s.bat = joint(s.arms[0], (0, -.78, -.01))
    b.rotation_euler[2] = .55
    sheet(b, np.array([(-.07, -.28), (.07, -.28), (.085, .3), (.17, 1.2), (.12, 1.42), (-.12, 1.42), (-.17, 1.2), (-.085, .3)]), 'd8b079')
    h, f = s.head, s.face
    for q in (-1, 1):
        sheet(h, [(q * .24, 1.10), (q * .98, .92), (q * .84, 1.74)], A)
        sheet(h, [(q * .44, 1.14), (q * .82, 1.04), (q * .76, 1.48)], 'f0b9a0', sh=0)
    sheet(h, blob((-1.16, .56), (-.92, .08), (0, -.08), (.92, .08), (1.16, .56), (.98, 1.12), (.45, 1.36), (-.45, 1.36), (-.98, 1.12)), A)
    sheet(f, blob((-.92, .40), (-.62, .06), (0, .0), (.62, .06), (.92, .40), (.46, .62), (0, .78), (-.46, .62)), C, sh=.015)
    s.eyes((-.42, .42), .92, .16, .17, .11, 'd97f24', half=.35)
    s.brows((-.42, .42), 1.16, .20, .055, 'fbeed2')
    sheet(f, ell(0, .60, .15, .10), '2a1712', .02)
    s.mouth(0, .32, .34, line='5a241a')
    return s.done()


def popcat():
    C, B = 'f1e3cb', 'b88c60'
    s = meme(1.05, C, C, arm=True)
    h, f = s.head, s.face
    for q in (-1, 1):
        sheet(h, [(q * .20, 1.12), (q * .94, .88), (q * .82, 1.66)], B if q < 0 else C)
        sheet(h, [(q * .42, 1.14), (q * .80, 1.02), (q * .75, 1.42)], 'eaaeae', sh=0)
    sheet(h, blob((-1.10, .52), (-.86, .04), (0, -.10), (.86, .04), (1.10, .52), (.94, 1.06), (.42, 1.28), (-.42, 1.28), (-.94, 1.06)), C)
    sheet(h, blob((-.94, 1.0), (-.44, 1.26), (-.06, 1.25), (-.18, .94), (-.58, .72), (-1.02, .66)), B, sh=0)
    s.eyes((-.42, .42), .78, .16, .16, .11, 'e2d2b6')
    s.brows((-.42, .42), 5.0, .01, .005, B)
    sheet(f, [(-.10, .60), (.10, .60), (0, .50)], 'd8808a', sh=0)
    s.mouths['shut'] = sheet(f, arc(-.11, .40, .11, -.05, .035), '6a3a2c', sh=0) + sheet(f, arc(.11, .40, .11, -.05, .035), '6a3a2c', sh=0)
    s.mouths['open'] = sheet(f, ell(0, .36, .66, .72), 'd8808a', .05) + sheet(f, ell(0, .36, .52, .58), '4a1018', .055, sh=0) + sheet(f, ell(0, .06, .32, .22), 'cc4a5e', .06, sh=0)
    return s.done()


def dog():
    """The burning room's dog: small hat, coffee, sits."""
    Y = 'e6b23c'
    s = meme(1.20, Y, Y)
    h, f = s.head, s.face
    for q in (-1, 1):
        sheet(h, ell(q * .92, .60, .20, .46, q * 14), 'b07a22')
    sheet(h, ell(0, .62, .92, .68), Y)
    sheet(f, ell(.0, .40, .52, .34), 'f0c65a', sh=.015)
    sheet(f, ell(0, .60, .17, .11), '2a1712')
    s.eyes((-.34, .34), .92, .20, .22, .08, 'd19f30')
    s.brows((-.34, .34), 1.24, .16, .03, '7a5214')
    s.mouth(0, .30, .32)
    sheet(h, rbox(-.52, 1.20, .52, 1.32, .05), '5a3a24', .2)
    sheet(h, rbox(-.32, 1.28, .32, 1.62, .08), '5a3a24', .2)
    return s.done()


def person(skin, hair, top, trousers='2c3140', shoe='1b1a20', sleeve=None, wide=1.0, glasses=None, neck=2.55, grey=None):
    s = Doll(neck)
    sheet(s.body, rbox(-.58, 0, -.02, .20, .09), shoe)
    sheet(s.body, rbox(.02, 0, .58, .20, .09), shoe)
    sheet(s.body, np.array([(-.52, 1.25), (.52, 1.25), (.50, .14), (.05, .14), (0, .95), (-.05, .14), (-.50, .14)]), trousers)
    sheet(s.body, np.array([(-.56 * wide, 2.62), (.56 * wide, 2.62), (.70 * wide, 1.08), (-.70 * wide, 1.08)]), top)
    s.arm(.52 * wide, 2.46, sleeve or top, skin, 1.02, .36)
    h = s.head
    sheet(h, ell(-.68, .68, .13, .18), skin)
    sheet(h, ell(.68, .68, .13, .18), skin)
    return s


def ternus():
    K = 'f0c9a4'
    s = person(K, None, '2f4f86', '2b2f3a', 'f2f0ea')
    h, f = s.head, s.face
    sheet(h, rbox(-.66, -.02, .66, 1.50, .52), K)
    sheet(h, blob((-.70, .98), (-.72, 1.42), (-.30, 1.72), (.36, 1.72), (.74, 1.40), (.70, .98), (.56, 1.22), (.1, 1.30), (-.50, 1.22)), '8a7460', .2)
    s.eyes((-.27, .27), .86, .19, .17, .075, 'e2b88f')
    s.brows((-.27, .27), 1.12, .17, .035, '6f5a48')
    sheet(f, ell(0, .64, .08, .12), 'e2b48a', sh=.015)
    s.mouth(0, .32, .34)
    s.str = []
    for j, x, y in ((s.arms[0], 0, -1.08), (s.arms[1], 0, -1.08)):
        s.str.append((j, x, y))
    return s.done(.10)


def cook():
    K = 'f2d2b8'
    s = person(K, None, '39404e', '2b2f3a')
    h, f = s.head, s.face
    sheet(s.body, [(-.16, 2.62), (.16, 2.62), (0, 2.20)], 'e8e6e0', sh=0)
    sheet(h, rbox(-.62, -.02, .62, 1.54, .50), K)
    sheet(h, blob((-.68, .86), (-.72, 1.40), (-.34, 1.76), (.34, 1.78), (.72, 1.42), (.68, .86), (.54, 1.28), (.1, 1.42), (-.44, 1.34)), 'dcdcdc', .2)
    s.eyes((-.26, .26), .88, .17, .13, .07, 'e6c2a4', half=.40)
    s.brows((-.26, .26), 1.13, .16, .03, 'c2c2c2')
    for x in (-.26, .26):
        sheet(f, (rbox(x - .23, .70, x + .23, 1.03, .09), rbox(x - .20, .73, x + .20, 1.00, .07)), '5a5f6a', .07, sh=0)
    sheet(f, box(-.05, .87, .05, .90), '5a5f6a', .07, sh=0)
    sheet(f, ell(0, .64, .075, .13), 'e4bb9c', sh=.015)
    s.mouth(0, .34, .26)
    for y in (.24, .20):
        pass
    return s.done(.10)


def sundar():
    K = 'c68e60'
    s = person(K, None, '37424f', '23262f')
    sheet(s.body, box(-.10, 1.08, .10, 2.62), 'e9e9e6', sh=.015)
    h, f = s.head, s.face
    sheet(h, rbox(-.64, -.02, .64, 1.50, .52), K)
    sheet(h, blob((-.66, .70), (-.62, .14), (-.28, -.05), (.28, -.05), (.62, .14), (.66, .70), (.55, .44), (.34, .47), (0, .50), (-.34, .47), (-.55, .44)), '6b5f58', sh=.0)
    sheet(h, blob((-.68, .92), (-.74, 1.36), (-.34, 1.70), (.32, 1.72), (.74, 1.38), (.68, .92), (.54, 1.20), (.1, 1.32), (-.44, 1.24)), '26221f', .2)
    sheet(h, ell(-.60, 1.04, .07, .17), '8a8580', .2, sh=0)
    sheet(h, ell(.60, 1.04, .07, .17), '8a8580', .2, sh=0)
    s.eyes((-.27, .27), .88, .18, .15, .08, 'b27c50', half=.55)
    s.brows((-.27, .27), 1.14, .17, .035, '26221f')
    for x in (-.27, .27):
        sheet(f, (rbox(x - .25, .69, x + .25, 1.05, .10), rbox(x - .205, .735, x + .205, 1.005, .07)), '15141a', .07, sh=0)
    sheet(f, box(-.04, .87, .04, .91), '15141a', .07, sh=0)
    sheet(f, ell(0, .64, .09, .12), 'b0784c', sh=.015)
    s.mouth(0, .30, .25, lip='9a5a40')
    return s.done(.10)


def toly():
    K, H = 'e9bd94', '4a3426'
    s = person(K, None, '26232e', '4a5568', 'e8e4da')
    sheet(s.body, box(-.40, 1.60, .40, 1.66), '14f195', sh=0)
    sheet(s.body, box(-.40, 1.74, .40, 1.80), '9945ff', sh=0)
    h, f = s.head, s.face
    sheet(h, blob((-.80, .50), (-.84, 1.30), (-.40, 1.74), (.40, 1.74), (.84, 1.30), (.80, .50), (.60, .20), (-.60, .20)), H)
    sheet(h, rbox(-.62, .10, .62, 1.46, .46), K)
    sheet(h, blob((-.70, .78), (-.72, .10), (-.32, -.34), (.32, -.34), (.72, .10), (.70, .78), (.50, .52), (0, .58), (-.50, .52)), H, sh=.02)
    sheet(h, blob((-.70, 1.02), (-.62, 1.52), (0, 1.74), (.62, 1.52), (.70, 1.02), (.30, 1.34), (-.30, 1.30)), H, .2)
    s.eyes((-.27, .27), .92, .20, .19, .085, 'd9ab82')
    s.brows((-.27, .27), 1.20, .17, .04, H)
    sheet(f, ell(0, .68, .085, .13), 'd9a679', sh=.015)
    s.mouth(0, .33, .30, line='2a1410')
    return s.done(.10)


SKINS = ('f0c9a4', 'e2b48a', 'c48a5a', '8a5a3a', 'f4d6b8')


def bro(i=0, headset=True):
    """Stanford, class of whenever: fleece vest over a shirt."""
    K, H = ('f0c9a4', 'f2cfae', 'e8bc92')[i % 3], ('d9b25a', '7a5230', 'b8783a', '3a2a20')[i % 4]
    s = person(K, None, ('4a5a78', '5b6470', '37506a', '6a5f50')[i % 4], 'c9b48c', '7a5a3a', ('dfe8f4', 'f2f0ea')[i % 2])
    sheet(s.body, box(-.02, 1.08, .02, 2.62), '1c1f28', sh=0)
    sheet(s.body, box(.18, 2.10, .44, 2.20), 'f2f0ea', sh=0)
    h, f = s.head, s.face
    sheet(h, rbox(-.62, .0, .62, 1.44, .50), K)
    sheet(h, blob((-.70, .96), (-.78, 1.46), (-.10, 1.82), (.60, 1.70), (.76, 1.30), (.66, .98), (.40, 1.26), (-.30, 1.16)), H, .2)
    s.eyes((-.26, .26), .84, .18, .16, .075, K, half=.35)
    s.brows((-.26, .26), 1.08, .16, .035, H)
    s.mouth(0, .32, .28)
    if headset:
        sheet(h, np.r_[ell(0, .95, .78, .92, 0, 10, 170), ell(0, .95, .70, .84, 0, 170, 10)], '1c1f28', .25)
        sheet(h, rbox(-.86, .50, -.62, .94, .09), '1c1f28', .25)
        sheet(h, rbox(.62, .50, .86, .94, .09), '1c1f28', .25)
        sheet(h, np.array([(-.76, .52), (-.70, .52), (-.40, .20), (-.44, .15)]), '1c1f28', .25)
    return s.done(.08)


def folk(i=0, woman=False):
    """Anybody: fans, testers."""
    g = np.random.default_rng(40 + i)
    K, H = SKINS[i % 5], ('2a2020', '7a4a26', 'd0a050', '903a24', '55504c')[int(g.integers(5))]
    s = person(K, None, ('b8483a', '3a7a8a', 'c98a2c', '6a4a8a', '4a7a4a', 'c05a80', '51607a')[i % 7], ('2c3140', '5f86b4', '4a4438')[i % 3])
    h, f = s.head, s.face
    if woman:
        sheet(h, blob((-.74, .0), (-.86, .9), (-.60, 1.58), (0, 1.80), (.60, 1.58), (.86, .9), (.74, .0)), H, -.01)
    sheet(h, rbox(-.61, .0, .61, 1.44, .50), K)
    sheet(h, blob((-.68, .98), (-.70, 1.40), (-.20, 1.70), (.40, 1.68), (.72, 1.36), (.68, .98), (.40, 1.24), (-.40, 1.20)), H, .2)
    s.eyes((-.26, .26), .84, .19, .19, .075, K)
    s.brows((-.26, .26), 1.12, .15, .035, H)
    s.mouth(0, .32, .28)
    return s.done(.08)


MAKE = dict(PEPE=pepe, APU=apu, CHILL=chill, BONK=bonk, POP=popcat, DOG=dog, TERNUS=ternus, COOK=cook, SUNDAR=sundar, TOLY=toly, KYLE=lambda: bro(0))
if __name__ == '__main__':
    import sys
    import time
    from cut import setup, snap
    sc, cam = setup()
    j = joint(None, (0, 0, -5))
    sheet(j, box(-20, -12, 20, 12), 'a9c7d6', sh=0)
    sheet(j, box(-20, -12, 20, -2.4), 'c9b28a')
    sheet(j, box(-20, -12, 20, .9), 'c9b28a', -.5, sh=0)
    row = [('PEPE', -6.8, -3.9, {}), ('APU', -4.1, -3.9, dict(mouth='open', arms=(85, 85))), ('CHILL', -1.4, -3.9, dict(dir=0)), ('BONK', 1.4, -3.9, dict(mood='angry', mouth='ee')), ('POP', 4.2, -3.9, dict(mouth='open')), ('DOG', 6.8, -3.9, dict(mouth='mid')),
           ('TERNUS', -6.4, .2, dict(mouth='ee', arms=(70, 70))), ('COOK', -3.9, .2, dict(mouth='shut')), ('SUNDAR', -1.3, .2, dict(mouth='shut', arms=(30, 30))), ('TOLY', 1.3, .2, dict(mouth='open', arms=(60, 100))), ('KYLE', 3.9, .2, dict(mouth='mid')), ('FOLK', 6.4, .2, dict(mood='sad', mouth='open'))]
    MAKE['FOLK'] = lambda: folk(1, True)
    for i, (n, x, y, st) in enumerate(row):
        s = MAKE[n]()
        s.pose(dict(x=x, y=y - .3, z=2 + (y < 0) * 2, scale=.86 if y > 0 else .92, **st), 0)
    a = time.time()
    snap(sc, cam, sys.argv[-1], 0, 0, 16)
    print('one drawing', round(time.time() - a, 1), 's')
