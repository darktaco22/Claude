"""The opening: the title, then the cast, cut on the beat."""
import math

import numpy as np

from core import P, Shot, ease, lookat, mix, shot, snap


def X():
    import ecomp
    return ecomp


@shot
class o01(Shot):
    """Title slam over the red city."""
    bars, size, subj, set, light, rate, setk = 1.75, 'EWS', 'title', 'street', 'red', 4, dict(cars=False)
    CAM = [(0, (20, -90, 40), (0, 330, 150), 26, 0), (1, (16, -84, 44), (0, 330, 156), 26, 0, 'lin')]

    def fx(s, c):
        E = X()
        img = c.motes(c.candle_glow(c.base(), 'ff4030', .8), 'ember', 46, 5, size=1.2)
        L = E.Layer()
        for i, ch in enumerate('ミームロワイヤル'):
            k = E.V.pop(c.n, 6 + i)
            if k:
                E.big(L, ch, 960 + (i - 3.5) * 118, 760, 118 * k, 'fff3dc', out2='b81828')
        k = E.V.pop(c.n, 0)
        E.big(L, 'MEME', 960, 250, 330 * k, 'ffffff', out='17131f', out2='e81f34', rot=-3, face='en', space=6)
        k = E.V.pop(c.n, 3)
        if k:
            E.big(L, 'ROYALE', 960, 540, 330 * k, '7dff9a', out='10261c', out2='fff6dc', rot=-3, face='en', space=6)
        k = E.ease((c.n - 24) / 10)
        if k > 0:
            E.caption(L, '第一話　赤いローソク', 960, 905, 54, 'ffffff', align='c', a=k)
            E.caption(L, 'EPISODE 1:  THE RED CANDLE', 960, 965, 34, 'ffd0c0', align='c', a=k, face='en')
        img = E.over(img, L)
        c.bump(0, 0, 34)
        c.bump(3, 18, -20)
        c.zoom *= 1 + .012 * c.sec
        return c.flash(c.finish(img), 0, 'ffffff', .85, 2.5)


def HOLD(p, last, sp=1.1):
    """Clip phase that runs to frame `last` and stays there: the pose the card is about."""
    return lambda n: p + min(n, last) * sp


#       uid, kana, name, clip, first frame, two colours, camera (loc, look, lens, roll), side of the words, more
CARDS = [
    ('pepe', 'ペペ', 'PEPE', 'attack2', HOLD(8, 3), ('1a7a4a', '0c3a3a'), ((-1.0, 2.6, .55), (-.30, 0, 1.0), 32, -8), 1, dict(face='angry')),
    ('apu', 'アプー', 'APU', 'win', 40, ('ff9ab0', 'c84a90'), ((.8, 2.1, 1.0), (-.10, 0, .92), 40, 6), 0, dict(face='star', scale=.9)),
    ('chillguy', 'チルガイ', 'CHILL GUY', 'idle', 0, ('ffb85a', 'e87a3a'), ((-1.4, 2.2, 1.1), (.10, 0, 1.10), 42, 0), 1, {}),
    ('bonk', 'ボンク', 'BONK', 'attack1', 8, ('ffd23a', 'f08a1a'), ((1.0, 1.9, .5), (-.05, 0, .98), 30, 9), 0, {}),
    ('swordcat', 'ソードキャット', 'SWORDCAT', 'attack2', 9, ('5a8ae8', '2a3a9a'), ((-1.0, 2.1, .6), (.0, 0, 1.0), 32, -7), 1, {}),
    ('popcat', 'ポップキャット', 'POPCAT', 'ready', 10, ('ff7a8a', 'b8305a'), ((-1.2, 2.55, .85), (0, .30, 1.16), 31, 7), 0, {}),
    ('pudgy', 'パジー', 'PUDGY', 'ready', 5, ('8ad8ff', '3a8ad8'), ((-.9, 2.1, .7), (0, 0, .92), 36, -6), 1, {}),
    ('thisisfine', 'ディス・イズ・ファイン', 'THIS IS FINE', 'idle', 10, ('ff8a2a', 'c8301a'), ((.7, 2.0, 1.0), (0, 0, 1.05), 40, 0), 0, {}),
    ('moodeng', 'ムーデン', 'MOO DENG', 'run', 4, ('c8a0ff', '6a4ac8'), ((2.3, 5.2, .55), (0, .35, .98), 33, -5), 1, {}),
    ('troll', 'トロール', 'TROLL', 'ready', 10, ('4a4258', '17131f'), ((.45, 1.7, 1.1), (0, 0, 1.44), 36, 10), 0, {}),
    ('whale', 'ホエール', 'THE WHALE', 'idle', 0, ('8a1a30', '2a0a1c'), ((-1.6, 2.4, .3), (0, 0, 1.12), 34, -6), 1, {}),
    ('giga', 'ギガチャド', 'GIGA CHAD', 'ready', 0, ('e8e0d4', '6a6470'), ((.7, 1.9, .9), (0, 0, 1.45), 38, 4), 0, dict(face='smirk')),
]


def card(i, uid, kana, name, clip, ph, cols, cam, side, more):
    class T(Shot):
        bars, size, subj, light, rate = .5, 'MS', uid, 'flat', 2
        set = None
        look = dict(sun=(330 if side else 30, 36))
        loc, look_, lens, roll = cam
        _d = np.linalg.norm(np.subtract(loc, look_))           # the character stands off centre, the name gets the other half
        _r = lookat(loc, look_, 0)[:, 0] * (1 if side else -1) * 350 / (lens / 36 * 1920) * _d
        loc, look_ = tuple(np.add(loc, _r)), tuple(np.add(look_, _r))
        CAM = [(0, loc, look_, lens, roll), (1, tuple(a + (b - a) * .10 for a, b in zip(loc, look_)), look_, lens, roll * .5, 'out2')]

        def cast(s):
            m = dict(more)
            h = m.pop('h', 0)
            return [P(uid, (0, 0, 0), h, clip=clip, ph=ph, sp=0 if callable(ph) else 1.1, **m)]

        def fx(s, c):
            E = X()
            import efx as F
            bg = E.V.grad([(0, cols[0]), (1, cols[1])])
            L = E.Layer()
            sx = 1 if side else -1
            L.c.drawPath(E.poly([(960 - sx * 1000, 1080), (960 - sx * 420, 0), (960 + sx * 180, 0), (960 - sx * 400, 1080)]), E.fill(cols[1], .55))
            E.streaks(L.c, c.slow, ['ffffff', cols[0]], 16, -60 * sx, a=.22, thick=(4, 26))
            bg = F.halftone(E.over(bg, L), cols[1], .5, 24, sx)
            L = E.Layer()                                      # name, huge, behind the character
            u = E.snap((c.n + 1) / 5)
            px = 960 + sx * (485 + 500 * (1 - u))
            sz = min(330, 830 / E.X.text_w(name))
            E.text(L.c, name, px, 560, sz, 'ffffff', out=E.V.X and '17131f', ow=sz * .10, face='en', skew=.12)
            bg = E.over(bg, L) if uid != 'swordcat' else bg     # her blade crosses the name: there it stands in front
            NM = L
            m = c.chars
            sh = E.cv2.warpAffine(m, E.np.float32([[1, 0, -sx * 26], [0, 1, 14]]), (E.W, E.H))[..., None]       # hard offset shadow, like a sticker
            img = c.rgb + (1 - c.a) * (bg * (1 - sh * .55) + E.hexc('17131f') * sh * .55)
            if uid == 'swordcat':
                img = E.over(img, NM)
            L = E.Layer()
            sk = min(96, 820 / len(kana))
            E.text(L.c, kana, px, 800, sk, cols[0] if uid not in ('troll', 'whale') else 'ff5a5a', out='17131f', ow=sk * .22, face='jp', skew=.12)
            img = E.over(img, L)
            c.dx += sx * 60 * (1 - u)
            return c.finish(img, vig=.12)
    T.__name__ = f'o{i + 2:02d}'
    return shot(T)


for i, q in enumerate(CARDS):
    card(i, *q)
