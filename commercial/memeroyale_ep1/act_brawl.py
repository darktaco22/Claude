"""The relays (third cut): everybody fights at once, each in a place of their own (road, air, walls, car roofs, lamp posts, rooftops), and they pass the Paper Hands to one another.
The camera is one take: it rides the target from the one who throws it to the one who finishes it, so the teamwork moves the lens and the others keep fighting behind.

A Relay is data: BEATS = who hits what, when, where; PASS = the targets that travel (a list of (frame, hero) it is struck by, the last one ends it); VIEW = the camera round its focus.
Contacts come from REACH (where each one's blow lands in their own space, measured from the rigs), so a target is always exactly where the fist will be."""
import json
import math
import os

import numpy as np

import act_b as B
import act_x as A
from act_x import F, X, blow
from core import P, Shot, acc, ease, mix, shot, snap

V = lambda *a: np.array(a, float)
#            clip, frame of the blow, frame of the wind-up, where it lands (right, ahead, up)
REACH = dict(bonk=('attack3', 13, 4, (.39, 1.31, .94)), swordcat=('attack1', 14, 5, (.16, 1.20, 1.25)), toshi=('attack1', 13, 4, (-.09, 1.30, .85)), popcat=('attack1', 8, 2, (0, 1.52, 1.30)), pudgy=('attack1', 14, 5, (.21, 1.13, .70)),
             thisisfine=('attack2', 14, 5, (.05, 1.00, .96)), moodeng=('attack1', 10, 2, (0, 1.60, 1.05)), goat=('attack2', 15, 5, (.45, 1.03, .98)), floki=('attack2', 23, 9, (0, 1.06, .70)), walter=('attack2', 16, 6, (.26, .95, .86)),
             michi=('attack1', 16, 6, (.08, .86, 1.10)), pnut=('attack2', 10, 2, (.60, 1.18, .45)), cate=('attack2', 8, 1, (-.03, 1.03, .84)), slerf=('attack1', 8, 1, (.55, 1.21, .75)), lmao=('attack2', 16, 6, (.02, .68, .97)),
             pippin=('attack2', 23, 10, (.45, .95, .78)), zcat=('attack2', 8, 1, (-.02, 1.01, .84)))
PEPE = dict(airDn=(.05, .85, .88), roundR=(0, 1.02, 1.05), airUp=(0, .82, 1.45), hookR=(.05, .90, 1.32), airR=(.05, .92, 1.25), heelR=(0, 1.0, 1.30), jabR=(0, .95, 1.30))
PWIND = dict(airDn='airWind', roundR='guard', airUp='upwind', hookR='hookwind_m', airR='airWind', heelR='guard', jabR='hookwind_m')
#            line, light, dark: whose blow it was
HUE = dict(pepe=('b8ffb0', '58ff7a', '0f7a3a'), bonk=('fff6c0', 'ffd23a', 'c8701a'), swordcat=('ffffff', 'ff3a50', '7a0c28'), toshi=('e0f4ff', '4a9aff', '1a2ab8'), popcat=('fff0f8', 'ff8ac8', 'b81a7a'), pudgy=('f0fcff', '7adcff', '1a6ac8'),
           thisisfine=('fff0a8', 'ff8a2a', 'a82a18'), moodeng=('f8ecff', 'c8a0ff', '5a3a9a'), goat=('fff6d0', 'ffc84a', '8a5a1a'), floki=('ffffff', 'ffe07a', 'd8501a'), walter=('e0ffff', '4ae0d8', '0c6a7a'), michi=('ffe8ff', 'e85aff', '7a18a8'),
           pnut=('fff0d0', 'ffa04a', '8a4010'), cate=('fff0d0', 'ffb03a', 'b85a10'), slerf=('f0ffd0', 'b8e83a', '5a7a10'), lmao=('f0fcff', '5ac8ff', 'ffd23a'), pippin=('ffffff', 'ff9af0', '8a5aff'), zcat=('fff0d8', 'e8b070', '8a5a30'))


_r = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'reach.json')
if os.path.exists(_r):                                         # settled by the fight review (memetrix3/fights/ep1_relay.py): limb against skin
    for _k, _v in json.load(open(_r)).items():
        if _k in REACH:
            REACH[_k] = (*REACH[_k][:3], tuple(_v))
        elif _k in PEPE:
            PEPE[_k] = tuple(_v)


def turn(p, h, pitch=0.0, roll=0.0):
    """A point of somebody's own space (right, ahead, up) after lean, roll and heading (akit.place)."""
    x, y, z = p
    a, r, h = math.radians(pitch), math.radians(roll), math.radians(h)
    y, z = y * math.cos(a) + z * math.sin(a), z * math.cos(a) - y * math.sin(a)
    x, z = x * math.cos(r) - z * math.sin(r), x * math.sin(r) + z * math.cos(r)
    return V(x * math.cos(h) + y * math.sin(h), y * math.cos(h) - x * math.sin(h), z)


def b(t, pos, h=0, who=None, pose=None, pitch=0, roll=0, arc=0.0, main=False, fling=None, frm=None):
    """One blow. who: a travelling target, or None for one of the pack. arc: how high the way here goes. fling: where the pack one goes. frm: where it comes from (offset)."""
    return dict(t=t, pos=pos, h=h, who=who, pose=pose, pitch=pitch, roll=roll, arc=arc, main=main, fling=fling, frm=frm)


def loop(t0, t1, step, spots, **k):
    """Somebody busy in the background: a blow every `step` frames, spots = [(pos, heading)] in turn."""
    return [b(t, spots[i % len(spots)][0], spots[i % len(spots)][1], **{q: (v[i % len(v)] if isinstance(v, list) else v) for q, v in k.items()}) for i, t in enumerate(range(t0, t1, step))]


def hermite(ts, vs, t):
    """Smooth through keys, no overshoot, no stopping at them."""
    if t <= ts[0]:
        return vs[0]
    if t >= ts[-1]:
        return vs[-1]
    i = max(j for j in range(len(ts)) if ts[j] <= t)
    d = [(vs[j + 1] - vs[j]) / (ts[j + 1] - ts[j]) for j in range(len(ts) - 1)]

    def m(j):
        if j == 0 or j == len(ts) - 1:
            return 0.0
        a, c = d[j - 1], d[j]
        return 0.0 if a * c <= 0 else 2 * a * c / (a + c)
    h = ts[i + 1] - ts[i]
    u = (t - ts[i]) / h
    return (2 * u ** 3 - 3 * u ** 2 + 1) * vs[i] + (u ** 3 - 2 * u ** 2 + u) * h * m(i) + (3 * u ** 2 - 2 * u ** 3) * vs[i + 1] + (u ** 3 - u ** 2) * h * m(i + 1)


class Relay(Shot):
    set, light, rate = 'street', 'red', 1
    look = dict(sun=(205, 36))
    BEATS, PATHS, PASS, VIEW, WORDS, EXTRA_ = {}, {}, {}, [], (), ()
    FAR = 60                                                   # nothing small is worth drawing beyond this
    POOL = 2
    IMPACT = ()                                                # frames drawn as an impact frame
    SCALE = {}

    def __init__(s):
        super().__init__()
        s._c = {}
        s.VIEW = [(*v[:4], v[4] * (.80 if isinstance(v[1], str) and v[1] in {**s.BEATS, **s.PATHS} and 1 < v[0] < s.n - 6 else 1), *v[5:]) for v in s.VIEW]      # close on whoever strikes, wider on what flies

    # ---- where everybody is
    def hero(s, u, n):
        """pos, heading, pitch, roll at frame n."""
        k = (u, n)
        if k in s._c:
            return s._c[k]
        if u in s.PATHS:
            q = s.PATHS[u](n)
        else:
            K = s.BEATS[u]
            a = c = K[0]
            for q in K:
                if q['t'] + 2 <= n:
                    a = c = q
                else:
                    c = q
                    break
            if a is c:
                q = (V(*a['pos']), a['h'], a['pitch'], a['roll'])
            else:
                w = ease((n - a['t'] - 2) / max(1, c['t'] - 1 - a['t'] - 2))
                p = V(*a['pos']) * (1 - w) + V(*c['pos']) * w + V(0, 0, c['arc'] * 4 * w * (1 - w))
                dh = (c['h'] - a['h'] + 180) % 360 - 180
                f = 1 - w if c['arc'] else 0
                q = (p, a['h'] + dh * w, a['pitch'] + (c['pitch'] - a['pitch']) * w + (30 * math.sin(math.pi * w) if c['arc'] else 0), a['roll'] + (c['roll'] - a['roll']) * w)
                del f
        s._c[k] = q
        return q

    def con(s, u, t):
        """The centre of whoever gets hit by u at frame t."""
        q = next(q for q in s.BEATS[u] if q['t'] == t)
        p, h, a, r = s.hero(u, t)
        if u == 'pudgy' and u in s.PATHS:                      # belly first: the beak
            return p + turn((0, 1.15, .50), h), turn((0, 1, .25), h)
        l = PEPE[q['pose']] if u == 'pepe' else REACH[u][3]
        g = s.SCALE.get(u, 1.0)
        return p + turn(tuple(v * g for v in l), h, a, r), turn((0, 1, 0), h, a, r)

    # ---- the targets that travel
    def target(s, w, n):
        """centre, spin, gone? of a passed target."""
        g = s.PASS[w]
        H = g['by']
        if n <= H[0][0]:
            c, d = s.con(H[0][1], H[0][0])
            k = H[0][0] - n
            fr = V(*g['frm']) if 'frm' in g else d
            return c + fr * .34 * k * V(1, 1, 1), 0, n < H[0][0] - 14
        for (t0, a), (t1, e) in zip(H, H[1:]):
            if n <= t1:
                p, q = s.con(a, t0)[0], s.con(e, t1)[0]
                u = (n - t0) / (t1 - t0)
                w_ = u * .72 + .28 * (1 - (1 - u) ** 2)         # leaves fast
                z = g.get('arc', {}).get(t0, .35 if q[2] >= p[2] else .15) * 4 * u * (1 - u)
                return p + (q - p) * w_ + V(0, 0, z), 360 * max(1, round((t1 - t0) / 8)) * u, False           # whole turns: he arrives upright
        c, d = s.con(H[-1][1], H[-1][0])
        k = n - H[-1][0]
        return c + d * .25 * k, 30 * k, k > 1

    def focus(s, f, n):
        if isinstance(f, tuple):
            return V(*f)
        if f in s.PASS:
            return s.target(f, n)[0]
        p, h, a, r = s.hero(f, n)
        return p + turn((0, .15, 1.02 * s.SCALE.get(f, 1.0)), h, a, r)

    def cam(s, n):
        K = s.VIEW
        ts = [k[0] for k in K]
        i = max([0] + [j for j, t in enumerate(ts) if t <= n])
        i = min(i, len(K) - 2)
        u = ease((n - ts[i]) / (ts[i + 1] - ts[i]))
        f = np.zeros(3)
        for d, w in ((-2, .15), (-1, .2), (0, .3), (1, .2), (2, .15)):          # a steady hand, a moment behind and ahead
            q = min(s.n - 1, max(0, n + d))
            f = f + w * (s.focus(K[i][1], q) * (1 - u) + s.focus(K[i + 1][1], q) * u)
        az, dz, dist, lens, roll = (hermite(ts, [float(k[j]) for k in K], n) for j in range(2, 7))
        kick = 0.0
        for v in s.BEATS.values():
            for q in v:
                k = n - q['t']
                if q['main'] and 0 <= k < 7:
                    kick += math.exp(-k / 2) * (1 if q['t'] % 2 else -1)
        a = math.radians(az)
        p = f + V(math.sin(a) * dist, math.cos(a) * dist, dz)
        p = p + V(.05 * math.sin(n * .9), .05 * math.sin(n * .71 + 1), .04 * math.sin(n * 1.13))
        if s.set == 'street' and p[2] < 11:
            p[0] = min(9.6, max(-9.6, p[0]))
        p[2] = max(.18 if p[2] < 5 else 0, p[2])
        return dict(loc=tuple(p), look=(f[0] + .10 * kick, f[1], f[2] + .05 * kick), lens=lens, roll=roll + 3.5 * kick + 3 * math.sin(n * .17))

    # ---- actors
    def cast(s):
        import poses
        o, i = [], 0
        s.pack = []
        cams = [V(*s.cam(n)['loc']) for n in range(s.n)]
        for u in s.BEATS:
            K = s.BEATS[u]
            ks = []
            for q in K:
                t = q['t']
                if u == 'pepe':
                    wd, ht = poses.key('pepe', PWIND.get(q['pose'], q['pose'])), poses.key('pepe', q['pose'])
                    st = ht
                else:
                    c, h1, h0, _ = REACH[u]
                    wd, ht, st = dict(clip=c, ph=h0), dict(clip=c, ph=h1), dict(clip=c, ph=h1 + 2)
                    if q['who'] == '-':                        # standing down
                        wd = ht = st = dict(clip='ready', ph=10)
                if ks and t - 3 <= ks[-1][0]:
                    ks = [k for k in ks if k[0] < t - 3]
                ks += [(max(0, t - 3), wd, 'io'), (t, ht, 'in_'), (t + 3, st, 'out2')]
            ks = [k for j, k in enumerate(ks) if j == 0 or k[0] > ks[j - 1][0]]
            g = s.SCALE.get(u, 1.0)
            pre = {}
            if u in ('pudgy',) and u in s.PATHS:                # on the belly
                pre = dict(aims=[('LeftArm', (.8, .35, .3)), ('RightArm', (-.8, .35, .3)), ('LeftForeArm', (.8, .4, .2)), ('RightForeArm', (-.8, .4, .2))], turn={'Head': (-58, 0, 0), 'Spine1': (-14, 0, 0)}, clip='ready', ph=4, sp=.3)
            elif u == 'moodeng' and u in s.PATHS:
                pre = dict(clip='run', sp=1.2)
            else:
                pre = dict(keys=ks)
            o.append(P(u, lambda n, u=u: tuple(s.hero(u, n)[0]), lambda n, u=u: s.hero(u, n)[1], id=1 if u == 'pepe' else None, pitch=lambda n, u=u: s.hero(u, n)[2], roll=lambda n, u=u: s.hero(u, n)[3], scale=g, face='shout' if u == 'pepe' else None, fist=u == 'pepe', **pre))
            pool = [[] for _ in range(s.POOL)]                 # the pack ones, shared out over a few bodies
            j = 0
            for q in K:
                if q['who'] is None:
                    pool[j % s.POOL].append(q)
                    j += 1
            for B_ in pool:
                if B_:
                    o.append(s.packer(f'w{i}', u, B_, cams, i))
                    i += 1
        for j, w in enumerate(s.PASS):
            fn = lambda n, w=w: s.target(w, n)
            o.append(s.body(f'v{j}', fn, j))
        return o + list(s.extra())

    def extra(s):
        return []

    def body(s, name, fn, j, ph=None):
        """A Paper Hand turning about its middle. fn(n) -> centre, spin, hidden."""
        def st(n):
            c, sp, hid = fn(n)
            up = turn((0, 0, 1.0), s.face(name, n), -sp, 0)
            return c - up, -sp, hid
        g = .97 + .04 * (j % 3)
        return B.ph(name, lambda n: tuple(st(n)[0]), lambda n: s.face(name, n), clip='hit', ph=ph or (lambda n: min(8, 4 + fn(n)[1] / 40)), sp=0, pitch=lambda n: st(n)[1], hide=lambda n: fn(n)[2], scale=g)

    def face(s, name, n):
        """A passed one faces whoever hits him next."""
        H = s.PASS[list(s.PASS)[int(name[1:])]]['by']
        t, u = next((q for q in H if n <= q[0]), H[-1])
        d = s.con(u, t)[1]
        return math.degrees(math.atan2(-d[0], -d[1])) if abs(d[0]) + abs(d[1]) > .05 else 180

    def packer(s, name, u, K, cams, i):
        if not hasattr(s, '_f'):
            s._f = {}
        g = np.random.default_rng(i * 7 + 3)
        E_ = []
        for q in K:
            c, d = s.con(u, q['t'])
            fl = q['fling']
            if fl is None:
                sd = g.uniform(-.5, .5)
                fl = (d[0] * .42 + d[1] * .3 * sd, d[1] * .42 - d[0] * .3 * sd, .30 + g.uniform(0, .16))
            ground = q['pos'][2] < .3 and not q['roll']
            fr = V(*q['frm']) if q['frm'] else V(d[0], d[1], 0) * .26 + V(0, 0, 0 if ground else -.22 if not q['roll'] else 0)
            E_.append((q['t'], c, V(*fl), fr, ground, d))
        s.pack += [(t, c, fl, u) for t, c, fl, _, _, _ in E_]

        def clear(p, n, t):
            """Nobody runs across the lens in front of the one we are looking at: he is pushed out to the side, except at the blow itself."""
            n = min(s.n - 1, max(0, n))
            f_ = min((v for v in s.VIEW if isinstance(v[1], str)), key=lambda v: abs(v[0] - n))[1]
            a = s.focus(f_, n) - cams[n]
            v = p - cams[n]
            q = float(v @ a) / float(a @ a)
            if not .02 < q < .97:
                return p
            r = v - a * q
            sd = V(-a[1], a[0], 0)
            sd = sd / (np.linalg.norm(sd) + 1e-6)
            o = float(r @ sd)
            w = min(1.0, abs(n - t) / 3) if u == f_ else 1.0
            need = .35 + 1.0 * q
            return p + sd * (math.copysign(need, o if abs(o) > .05 else i % 2 - .5) - o) * w if abs(o) < need else p

        def fn(n):
            e = next((e for j, e in enumerate(E_) if n <= e[0] + 11 and (j == 0 or n > E_[j - 1][0] + 11)), None)
            if e is None:
                return V(0, 0, -400), 0, True
            t, c, fl, fr, ground, d = e
            if n <= t:
                k = t - n
                p = c + fr * k
                if ground:
                    p[2] = 1.0 + (c[2] - 1.0) * max(0, 1 - k / 4)
                return clear(p, n, t), 0, k > 13
            k = n - t
            p = c + fl * k - V(0, 0, .012 * k * k)
            p[2] = max(.5, p[2])
            p = clear(p, n, t)
            if np.linalg.norm(p - cams[min(s.n - 1, n)]) < 1.1:       # never through the lens
                return p, 0, True
            return p, 30 * k, k > 10

        def fh(n):
            e = next((e for j, e in enumerate(E_) if n <= e[0] + 11 and (j == 0 or n > E_[j - 1][0] + 11)), E_[-1])
            return math.degrees(math.atan2(-e[5][0], -e[5][1])) if abs(e[5][0]) + abs(e[5][1]) > .05 else 180

        def st(n):
            c, sp, hid = fn(n)
            return c - turn((0, 0, 1.0), fh(n), -sp, 0), -sp, hid
        run = E_[0][4]
        return B.ph(name, lambda n: tuple(st(n)[0]), fh, clip='run' if run and i % 2 else 'hit', ph=lambda n: (n * 1.4 + i * 3) % 15 if run and i % 2 else min(8, 2 + fn(n)[1] / 25), sp=0, aims=lambda n: B.REACH if n < E_[0][0] - 6 else (), pitch=lambda n: st(n)[1], hide=lambda n: st(n)[2])

    # ---- what it looks like
    def fx(s, c):
        E, f = X(), F()
        n = c.n
        s.pack = getattr(s, 'pack', None) or (s.cast(), s.pack)[1]
        M = [(q['t'], *s.con(u, q['t']), u, q) for u, K in s.BEATS.items() for q in K if q['who'] != '-']
        vis = lambda p, m=.35: c.cam.z(p) > m and -500 < c.cam(p)[0] < E.W + 500 and -500 < c.cam(p)[1] < E.H + 500
        if n in s.IMPACT:
            t, p, _, u, _ = min(M, key=lambda q: (abs(q[0] - n), not q[4]['main']))
            x, y = c.cam(p) if c.cam.z(p) > .3 else (960, 540)
            return E.V.impact(c, x, y, hot=HUE[u][1], seed=n)
        img = B.eyes(c, c.base())
        heroes = [(c.cam.z(s.focus(u, n)), u) for u in s.BEATS if vis(s.focus(u, n), .5)]
        lead = min(heroes)[0] if heroes else 5
        BK, FR = E.Layer(), E.Layer()
        W = lambda p: BK if c.cam.z(p) > lead + 1.6 else FR
        s._fires = []
        for u, fn in s.PATHS.items():
            s.wake(c, BK, u, n)
        # ribbons: whose throw it is
        for w, g in s.PASS.items():
            H = g['by']
            for (t0, a), (t1, e) in zip(H, H[1:]):
                if t0 < n <= t1 + 5:
                    m1 = min(n, t1)
                    pts = [s.target(w, max(t0, m1 - q))[0] for q in range(min(9, m1 - t0), -1, -1)]
                    pts = [p for p in pts if c.cam.z(p) > .5]
                    if len(pts) > 2:
                        k = 1 - max(0, n - t1) / 5
                        f.ribbon(BK, c, pts, .20 * k, (HUE[a][2], HUE[a][1]))
                        f.ribbon(BK, c, pts, .06 * k, (HUE[a][0], 'ffffff'))
                        for sg in (-1, 1):                     # two thin ones winding round it
                            f.ribbon(BK, c, [p + V(.20 * math.cos(i * 1.1 + n + sg * 1.57), .20 * math.sin(i * 1.1 + n + sg * 1.57), .16 * math.sin(i * .9 + n)) for i, p in enumerate(pts)], .035 * k, (HUE[a][1], HUE[a][0]))
                        if n <= t1:
                            for j in range(3):                 # sparks shed on the way
                                q = pts[max(0, len(pts) - 2 - 2 * j)]
                                f.shards3d(c, BK, q, 5, .10 + .04 * j, n // 2 * 7 + j, 2.4, 1.2, .035, HUE[a][:2])
        for t, p, d, u, q in M:
            k = n - t
            if not 0 <= k < 16 or not vis(p) or c.cam.z(p) > s.FAR:
                continue
            s._bk = BK
            s.power(c, W(p), u, p, d, k, t, q)
        for t, p, fl, u in s.pack:                             # the ones of the pack come apart at the end of their flight
            k = n - t - 10
            if 0 <= k < 16:
                e = p + fl * 10 - V(0, 0, 1.2)
                if vis(e) and c.cam.z(e) < s.FAR:
                    z = min(420, c.cam.scale(e))
                    f.paper(W(e), t, *c.cam(e), k / 16, 14, z * 1.5, z * 1.1, z * .10)
        for w, g in s.PASS.items():
            t, u = g['by'][-1]
            k = n - t - 1
            p, d = s.con(u, t)
            if 0 <= k < 26 and vis(p):
                z = min(620, c.cam.scale(p))
                f.paper(BK, t + 1, *c.cam(p + d * .3), k / 26, 34, z * 2.4, z * 1.8, z * .14)       # round and behind the one who did it
                f.paper(FR, t + 5, *c.cam(p + d * .8), min(1, (k + 4) / 26), 9, z * 3.4, z * 2.2, z * .13)
        img = E.over(img, BK, c.chars)
        for q in s._fires:                                     # behind them, and a low lick of it in front
            img = s.burn(c, img, *q, c.chars)
            img = c.glow(img, c.cam(q[0]), min(900, c.cam.scale(q[0]) * 2.4), 'ff6a1a', .16 * min(1, q[4]), False) if c.cam.z(q[0]) > .5 else img
            img = s.burn(c, img, q[0], q[1] * .13, q[2] * 1.5, q[3] + 1, q[4], None)
        img = E.over(img, FR, None)
        for t, p, d, u, q in M:                                # light on everything round a big one
            k = n - t
            if q['main'] and 0 <= k < 7 and vis(p):
                img = c.glow(img, c.cam(p), min(900, c.cam.scale(p) * 1.6), HUE[u][1], (.55 if u != 'thisisfine' else .15) * (1 - k / 7), False)
                if k == 0:
                    img = c.flash(img, t, a=.10, dec=1.0)
        L = E.Layer()
        mv = s.speed(n)
        if mv > .32:                                           # the camera is going somewhere
            E.focus(L.c, 960, 540, c.seed, 'ffffff', int(50 + 40 * min(1, mv)), 640, 200, a=min(.6, mv * .7))
        for t, w, x, y, z, h, r in s.WORDS:
            q = E.V.pop(n, t, 9)
            if q:
                E.big(L, w, x, y, z * min(q, 1.25), 'fff3cf', out2=h, rot=r, **({'face': 'en'} if w.isascii() else {}))
        img = E.over(img, L)
        c.shake(4 + min(20, 14 * sum(math.exp(-(n - q[0]) / 2.6) for q in M if q[4]['main'] and 0 <= n - q[0] < 12)))
        return s.last(c, c.finish(c.motes(img, 'ember', 50, 5, None, 2)))

    def last(s, c, img):
        return img

    def speed(s, n):
        a, e = s.cam(max(0, n - 1)), s.cam(n)
        return float(np.linalg.norm(V(*a['loc']) - V(*e['loc'])))

    def wake(s, c, L, u, n):
        """What a runner leaves behind: ice under Pudgy, dust and broken road behind Moo Deng, light behind the ninja, colours behind the one who flies."""
        E, f = X(), F()
        pts = [s.hero(u, q) for q in range(max(0, n - 14), n + 1)]
        if u == 'pudgy':
            for i, (p, h, _, _) in enumerate(pts[:-2:2]):
                for sx in (-1, 1):
                    q = V(p[0], p[1], 0) + turn((sx * .55, -.3, 0), h)
                    if c.cam.z(q) > .6 and c.cam.scale(q) > 12:
                        z = min(500, c.cam.scale(q))
                        f.ice(L, i * 5 + sx + int(p[1] * 3) % 50, *c.cam(q), .7 * z, (.35 + .08 * i) * z, 3, .2 * sx, 1)
        elif u == 'moodeng':
            for i, (p, h, _, _) in enumerate(pts[::4]):
                q = V(p[0], p[1], .2)
                if c.cam.z(q) > .8:
                    z = min(420, c.cam.scale(q))
                    E.smoke(L.c, E.dust(i + n // 4, *c.cam(q), z * 1.2, z * .4, 1 - i / 5, 5), lit='ffd8c8', mid='c87a88', ink='4a1a38')
        else:
            for j, (dz, w) in enumerate(((1.0, .30), (.6, .16), (1.35, .12))):
                R = [p + turn((0, 0, dz), h, a, r) for p, h, a, r in pts]
                col = [('ff5a6a', 'ffd23a'), ('5affa0', '4ac8ff'), ('8a5aff', 'ff9af0')][j] if u == 'pippin' else (HUE[u][2], HUE[u][1])
                f.ribbon(L, c, R, w, col)

    def power(s, c, L, u, p, d, k, t, q):
        """Everybody's blow has its own element."""
        E, f = X(), F()
        x, y = c.cam(p)
        z = min(700, c.cam.scale(p))
        m = 1.0 if q['main'] else .62
        z *= m
        big, hue = q['main'], HUE[u]
        g = np.random.default_rng(t)
        blow(c, L, t, x, y, min(2.6, z / 260), (hue[2], hue[1], hue[0]), 1)
        f.shards3d(c, L, p, 20 if big else 8, (k + .5) / 24, t, 4.2 * m, 2.6, .07 * m, (hue[0], hue[2])) if k < 13 else None
        if u in ('pepe', 'floki', 'lmao'):                      # lightning
            if k < 6:
                for i in range(7 if big else 3):
                    a, r = g.uniform(0, 6.28) + k * .6, z * g.uniform(.8, 1.9)
                    E.X.bolt(L.c, (x, y), (x + math.cos(a) * r, y + math.sin(a) * r), t * 9 + i + k * 31, max(3, z * .035) * (1 - k / 7), hue[1])
            if u == 'floki' and big and k < 7:                 # and one from the sky
                X0, Y0 = c.cam(p + V(0, 0, 14)) if c.cam.z(p + V(0, 0, 14)) > .5 else (x, -300)
                for i in range(2):
                    E.X.bolt(L.c, (X0 + 60 * i, max(-600, Y0)), (x, y), t + i + k * 7, z * .10 * (1 - k / 7), hue[1], depth=6, jag=.12)
        if u in ('swordcat', 'toshi', 'cate', 'michi') and k < 9:
            for i in range((3 if big else 1) if u != 'cate' else 3):
                a = g.uniform(-.9, .9) + i * 1.05 if u != 'cate' else .7
                o = (0, 0) if u != 'cate' else ((i - 1) * z * .22, 0)
                r = z * g.uniform(1.3, 1.9)
                A_, B_ = (x + o[0] - math.cos(a) * r, y + o[1] + math.sin(a) * r), (x + o[0] + math.cos(a) * r, y + o[1] - math.sin(a) * r)
                f.cut(L, A_, B_, z * .075 * (1 - max(0, k - i) / 9), E.snap((k - i + 1) / 2), 'ffffff', hue[1]) if k >= i else None
        if u in ('michi', 'swordcat', 'pippin') and k < 15:    # petals
            for i in range(26 if big else 10):
                a, r = g.uniform(0, 6.28) + k * .09, z * g.uniform(.3, 1.7) * E.snap((k + 2) / 14, 2)
                R, th = z * g.uniform(.03, .07) * (1 - k / 16), g.uniform(0, 6) + k * .3
                X_, Y_ = x + math.cos(a) * r, y + math.sin(a) * r * .8 + k * k * z * .002
                L.c.drawPath(E.poly([(X_ + math.cos(th) * R * 1.6, Y_ + math.sin(th) * R * 1.6), (X_ - math.sin(th) * R * .6, Y_ + math.cos(th) * R * .6), (X_ - math.cos(th) * R * 1.6, Y_ - math.sin(th) * R * 1.6), (X_ + math.sin(th) * R * .6, Y_ - math.cos(th) * R * .6)]), E.fill(hue[i % 2]))
        if u in ('popcat', 'goat', 'walter') and k < 12:       # walls of sound, standing in space across the blow
            n_ = d / (np.linalg.norm(d) + 1e-9)
            s1 = np.cross(n_, V(0, 0, 1)) if abs(n_[2]) < .9 else V(1, 0, 0)
            s1 = s1 / np.linalg.norm(s1)
            s2 = np.cross(n_, s1)
            for i in range(4 if big else 2):
                r = (.35 + .32 * (k - i * 1.2)) * m
                if k < i * 1.2:
                    continue
                pts = [p + n_ * (.45 * i + .10 * k) + (s1 * math.cos(a) + s2 * math.sin(a)) * r for a in np.linspace(0, 6.283, 34)]
                if min(c.cam.z(v) for v in pts) > .25:
                    pg = E.poly([c.cam(v) for v in pts])
                    L.c.drawPath(pg, E.stroke(hue[1], z * .10 * (1 - k / 12)))
                    L.c.drawPath(pg, E.stroke('ffffff', z * .045 * (1 - k / 12)))
        if u == 'pudgy' and k < 14 and p[2] < 3:
            R = []
            for i in range(11):                                # crystals standing up out of the road round the blow
                a, r = i * 2.4, .35 + .13 * i
                v = V(p[0] + math.cos(a) * r, p[1] + math.sin(a) * r, 0)
                if c.cam.z(v) > .8:
                    R.append((c.cam.z(v), v, i))
            for _, v, i in sorted(R, key=lambda q: -q[0]):
                zz = min(520, c.cam.scale(v)) * m
                f.ice(L, t + i, *c.cam(v), zz * .42, zz * (1.25 - .07 * i) * E.snap((k + 1 - i * .25) / 4) * (1 - max(0, k - 9) / 6), 3, .25 * math.cos(a), 1) if k > i * .25 else None
        if u == 'thisisfine':
            s._fires.append((V(p[0], p[1], max(0, p[2] - 1.0)), 3.4 * m, .62 * m, t, (1 - max(0, k - 8) / 8) * E.snap((k + 2) / 5)))
        if u in ('bonk', 'moodeng', 'floki', 'slerf', 'goat') and p[2] < 3 and k < 15:
            f.cracks3d(c, s._bk, (p[0], p[1], 0), 2.6 * m if not big else 3.6, E.snap((k + 1) / 5), t, 10, hue[0])
            if big and k > 0:
                x0, y0 = c.cam(V(p[0], p[1], 0)) if c.cam.z(V(p[0], p[1], 0)) > .5 else (x, y)
                E.smoke(s._bk.c, E.dust(t, x0, y0, z * 2.6, z * .55, k / 15, 9), lit='ffe0d0', mid='c87a88', ink='4a1a38')
        if u == 'bonk' and k < 5:
            f.star(L, x, y, z * (1.5 - .22 * k), hue[0], 8, t, .12)
        if u in ('pippin', 'lmao', 'slerf', 'zcat', 'pnut') and k < 10:
            for i, h in enumerate(('ff5a6a', 'ffd23a', '5affa0', '4ac8ff', 'b88aff')):
                E.ring(L.c, x, y, z * (.3 + .13 * k + .10 * i), z * .055 * (1 - k / 10), h if u == 'pippin' else hue[i % 2], .9, 1.0, i)

    def burn(s, c, img, p, h, w, seed, a, matte):
        """A column of drawn fire standing at p (h, w metres): flat bands cut out of climbing noise, narrow at the top."""
        E = X()
        if a <= 0 or c.cam.z(p) < .5:
            return img
        x0, y0 = c.cam(p)
        z = min(900, c.cam.scale(p))
        W_, H_ = w * z, h * z * a
        ax, bx, ay, by = int(max(0, x0 - W_ * 2)), int(min(E.W, x0 + W_ * 2)), int(max(0, y0 - H_ * 1.3)), int(min(E.H, y0 + z * .12))
        if bx - ax < 8 or by - ay < 8:
            return img
        yy, xx = np.mgrid[ay:by, ax:bx].astype(np.float32)
        v = (y0 - yy) / H_
        N, M_ = E.X.noise(seed % 7 + 3, 110), E.X.noise(seed % 7 + 4, 48)
        k = 220 / max(60, z)
        q = lambda T, sp: T[((yy * k + c.t * sp).astype(int)) % T.shape[0], ((xx - x0) * k + 600).astype(int) % T.shape[1]]
        nz = q(N, 44) * .6 + q(M_, 70) * .4 - .5
        sway = .30 * W_ * np.sin(v * 5 - c.t * .9 + seed) * np.clip(v, 0, 1)
        d = np.abs(xx - x0 - sway) / (W_ * (1.05 - .72 * np.clip(v, 0, 1)) + 1)
        f_ = 1.12 - d - .62 * np.clip(v, 0, 2) ** 1.4 + nz * 1.25
        out = img[ay:by, ax:bx].copy()
        mt = 1 - matte[ay:by, ax:bx, None] if matte is not None else 1.0
        for th, col in ((.16, '8a1a20'), (.30, 'e8482a'), (.52, 'ffa030'), (.78, 'fff0a8')):
            m = np.clip((f_ - th) * 16, 0, 1)[..., None] * mt
            out = out * (1 - m) + E.hexc(col) * m
        img = img.copy()
        img[ay:by, ax:bx] = out
        return img


# ================================================================== one: the road, the walls, the cars, the lamp posts, the air
@shot
class bg1(Relay):
    """Pepe spikes them out of the sky, Bonk finishes them; the next one goes up again, and round the whole street."""
    bars, size, subj, after = 5.0, 'WS', 'everyone', 'bfd'
    CAR, POLE = (-5.6, 14.3, 1.46), (7.6, 22, 8.65)
    WALL = -10.75
    PATHS = dict(toshi=lambda n: (V(-10.75, 11.6 + .42 * (n - 43), 5.0 + .5 * math.sin(n * .12)), 0, 0, -90),
                 pudgy=lambda n: (V(2.0 - .012 * (n - 85), 20.5 + .52 * (n - 85), .30 + .03 * abs(math.sin(n * .8))), 0, 70, 6 * math.sin(n * .4)),
                 moodeng=lambda n: (V(1.2 + 2.6 * ease((n - 142) / 16), 53.6 - .46 * (n - 124), .16 * abs(math.sin(n * .5))), 180, 0, 0),
                 pippin=lambda n: (V(-1.5 + 3.4 * math.sin((n - 138) * .055), 43.5 + 3.0 * math.cos((n - 138) * .055) - 3, 9.0 + .8 * math.sin(n * .11)), 180 + math.degrees((n - 138) * .055) * .7, 12, 14 * math.sin(n * .08)))
    SCALE = dict(moodeng=1.25)
    BEATS = dict(
        bonk=[b(5, (0, 0, 0), 172), b(11, (.2, .2, 0), 235), b(19, (0, .5, 0), 200, 'T0', main=True), b(26, (0, .8, 0), 132, 'T1', main=True), b(36, (.8, 3, 0), 40), b(45, (-.4, 6, 0), -30), b(54, (.6, 9, 0), 30), b(63, (-.2, 13, 0), -40), b(72, (.8, 17, 0), 10),
              b(81, (-1.6, 21, 0), -35), b(92, (-2.2, 25, 0), 20), b(104, (-2, 29, 0), -30), b(116, (-1, 31, 0), 25), b(127, (.4, 32, 0), -20), b(138, (0, 33, 0), 30), b(158, (0, 33.6, 0), 198, 'T4', main=True), b(171, (.6, 35, 0), 150), b(182, (-.6, 36, 0), -40), b(193, (.4, 37, 0), 20), b(205, (0, 38, 0), 120), b(214, (0, 39, 0), 196, main=True)],
        pepe=[b(5, (1.6, 5.2, 6.4), 150, pose='airR'), b(12, (.8, 4.4, 6.0), 185, 'T0', 'airDn', arc=.5, main=True), b(20, (2.0, 7.0, 6.2), 60, pose='roundR', arc=.6), b(35, (.3, 6.6, 6.2), 245, 'T1', 'roundR', arc=.8, main=True), b(44, (2.4, 10, 7.0), 40, pose='airUp', arc=.8), b(52, (.5, 14, 7.2), 330, pose='heelR', arc=.8),
              b(60, (2.6, 17, 6.6), 30, pose='airR', arc=.8), b(69, (.2, 21, 7.4), 300, pose='roundR', arc=.9), b(80, (1.8, 26, 7.0), 20, pose='airDn', arc=1), b(91, (0, 30, 8.0), 320, pose='airUp', arc=1), b(103, (2.4, 33, 7.4), 60, pose='heelR', arc=1), b(115, (1, 36, 8.6), 300, pose='airR', arc=1), b(127, (2.2, 37, 8.8), 40, pose='roundR', arc=1),
              b(149, (.5, 36.4, 8.4), 190, 'T4', 'airDn', arc=1.2, main=True), b(162, (2.4, 39, 7.4), 40, pose='airUp', arc=1), b(173, (-1, 41, 7.0), 310, pose='roundR', arc=1), b(185, (2, 42, 7.6), 40, pose='airR', arc=1), b(197, (-.6, 40, 7.0), 240, pose='heelR', arc=1), b(207, (1.8, 41, 7.4), 215, pose='airUp', arc=1)],
        toshi=[b(44, (0, 0, 0), 0, 'T1', main=True), b(51, (0, 0, 0), 0, fling=(.35, .1, .25)), b(58, (0, 0, 0), 0, 'T2', main=True), b(68, (0, 0, 0), 0, fling=(.4, .1, .1)), b(80, (0, 0, 0), 0, fling=(.4, .1, .2)), b(92, (0, 0, 0), 0, fling=(.4, .1, .2)), b(104, (0, 0, 0), 0, fling=(.4, 0, .2))],
        popcat=[b(8, CAR, 80), b(22, CAR, 140), b(38, CAR, 60), b(52, CAR, 100), b(67, CAR, 62, 'T2', main=True), b(74, CAR, 60, 'T3', main=True), b(88, CAR, 110), b(102, CAR, 40), b(118, CAR, 80), b(134, CAR, 20), b(150, CAR, 60), b(166, CAR, 20), b(182, CAR, 50), b(198, CAR, 10), b(213, CAR, 40)],
        michi=[b(50, POLE, 250, frm=(-.2, 0, -.3)), b(64, POLE, 200, frm=(-.1, -.1, -.3)), b(83, POLE, 235, 'T3', main=True), b(97, POLE, 300, frm=(-.2, 0, -.3)), b(112, POLE, 330, frm=(-.2, .1, -.3)), b(130, POLE, 300, frm=(-.2, 0, -.3)), b(148, POLE, 330, frm=(-.2, 0, -.3)), b(166, POLE, 300, frm=(-.2, 0, -.3)), b(184, POLE, 340, frm=(-.2, 0, -.3)), b(202, POLE, 300, frm=(-.2, 0, -.3))],
        pudgy=[b(76, (0, 0, 0), 0), b(92, (0, 0, 0), 0, 'T3', main=True), b(97, (0, 0, 0), 0), b(102, (0, 0, 0), 0)],
        thisisfine=[b(60, (-2.6, 35, 0), 150), b(74, (-2.6, 35, 0), 210), b(88, (-2.6, 35, 0), 120), b(103, (-2.2, 35.2, 0), 168, 'T3', main=True), b(110, (-2.2, 35.2, 0), 160, 'T5', main=True), b(124, (-3.2, 36, 0), 90), b(140, (-3.2, 37, 0), 200), b(156, (-3.4, 38, 0), 60), b(172, (-3.4, 39, 0), 130), b(188, (-3.4, 40, 0), 60), b(204, (-3.4, 41, 0), 320)],
        floki=[b(96, (-9.8, 41.5, 12.6), 120), b(118, (-2.2, 41.5, 3.0), 150, 'T5', arc=3.4, main=True, pitch=25), b(131, (-1.2, 43, 0), 200), b(143, (-2, 44, 0), 330), b(155, (-1, 45, 0), 40), b(167, (-2.2, 44, 0), 300), b(180, (-1.4, 45, 0), 95), b(194, (-2.4, 46, 0), 330), b(208, (-1.4, 46, 0), 20)],
        moodeng=[b(112, (0, 0, 0), 180), b(126, (0, 0, 0), 180, 'T4', main=True), b(133, (0, 0, 0), 180), b(140, (0, 0, 0), 180), b(147, (0, 0, 0), 180)],
        pippin=[b(110, (0, 0, 0), 0), b(124, (0, 0, 0), 0), b(139, (0, 0, 0), 0, 'T4', main=True), b(156, (0, 0, 0), 0), b(172, (0, 0, 0), 0), b(188, (0, 0, 0), 0), b(204, (0, 0, 0), 0)],
        swordcat=loop(6, 219, 13, [((4.6, 10, 0), 200), ((3.4, 13, 2.2), 330), ((5.6, 16, .2), 90), ((4.0, 19, 2.8), 30), ((5.2, 26, 0), 330), ((3.6, 31, 2.4), 60), ((5.0, 38, 0), 210), ((4.2, 42, 2.6), 320)], arc=1.4))
    PASS = dict(T0=dict(by=[(12, 'pepe'), (19, 'bonk')]), T1=dict(by=[(26, 'bonk'), (35, 'pepe'), (44, 'toshi')]), T2=dict(by=[(58, 'toshi'), (67, 'popcat')], frm=(.1, .2, -.3)), T3=dict(by=[(74, 'popcat'), (83, 'michi'), (92, 'pudgy'), (103, 'thisisfine')]),
                T5=dict(by=[(110, 'thisisfine'), (118, 'floki')]), T4=dict(by=[(126, 'moodeng'), (139, 'pippin'), (149, 'pepe'), (158, 'bonk')]))
    VIEW = [(0, 'bonk', 215, -.55, 2.9, 22, -8), (8, 'bonk', 196, -.75, 2.6, 20, 5), (14, 'T0', 176, -2.6, 3.9, 18, 10), (19, 'bonk', 160, -.6, 2.7, 20, -6), (26, 'bonk', 172, -.7, 2.7, 20, 4), (31, 'T1', 170, -1.5, 3.0, 19, 12), (36, 'pepe', 196, -.1, 2.5, 21, -10),
            (40, 'T1', 125, .3, 3.0, 20, -4), (45, 'toshi', 62, .1, 2.9, 21, 9), (54, 'toshi', 30, .6, 2.8, 21, -8), (59, 'T2', 60, .8, 3.0, 20, -4), (63, 'T2', 95, .6, 3.1, 20, 6), (68, 'popcat', 96, -.1, 2.9, 21, 8), (74, 'popcat', 150, -.1, 2.9, 21, -6), (79, 'T3', 200, -.9, 3.4, 19, -12),
            (84, 'michi', 262, .2, 2.7, 21, 8), (88, 'T3', 300, .9, 3.2, 20, 4), (93, 'pudgy', 336, .05, 2.6, 20, -8), (98, 'pudgy', 300, .1, 2.9, 20, 5), (103, 'thisisfine', 150, -.2, 2.8, 22, 4), (109, 'thisisfine', 138, -.6, 2.9, 21, -5), (114, 'T5', 120, -1.0, 3.6, 19, -10), (119, 'floki', 110, -.8, 3.4, 20, 9),
            (124, 'T4', 200, -.3, 3.9, 20, 4), (129, 'T4', 196, -.9, 4.2, 20, -7), (134, 'T4', 178, -1.4, 3.8, 19, -10), (140, 'pippin', 130, .3, 3.0, 21, 6), (145, 'T4', 150, .3, 3.2, 20, 10), (150, 'pepe', 132, .5, 2.8, 20, -8), (154, 'T4', 150, 1.2, 3.3, 19, 8), (159, 'bonk', 160, -.6, 2.7, 20, -6),
            (166, 'bonk', 196, -.4, 3.0, 20, 5), (174, 'thisisfine', 100, -.2, 3.2, 20, -9), (181, 'floki', 130, -.6, 3.0, 20, 8), (189, 'swordcat', 172, -.3, 2.9, 20, 12), (197, 'pepe', 206, -.2, 2.8, 20, -11), (204, 'pepe', 240, -.4, 2.6, 20, 7),
            (213, 'bonk', 214, -.5, 2.9, 20, -9), (221, 'bonk', 206, -.35, 1.9, 22, 4)]
    WORDS = ((19, 'BONK!', 1420, 260, 230, 'e8433f', 8), (35, 'ドガッ', 430, 280, 190, '1f9a4c', -8), (44, '斬', 1500, 300, 260, '2a4ad8', 7), (67, 'POP!', 440, 270, 230, 'ff4a9a', -9), (83, 'シャッ', 1450, 260, 180, 'a828d8', 8), (92, 'ズザァッ', 480, 250, 170, '2a8ad8', -6), (103, 'ゴォォッ', 1440, 280, 190, 'e8582a', 7),
             (118, 'ドゴォン！', 520, 270, 210, 'e8582a', -8), (126, 'ドドド', 1430, 280, 200, '6a4ac8', 7), (139, 'キラッ', 480, 260, 170, 'b83ae8', -7), (149, 'ダンッ！', 1430, 290, 210, '1f9a4c', 8), (158, 'BONK!!', 960, 250, 300, 'e8433f', -4))
    IMPACT = (19, 67, 118, 158, 159)

    def extra(s):
        o = [P('chillguy', lambda n: (-4.2 + .004 * n, 24.0 + .035 * n, 0), 20, clip='walk', sp=.9)]          # he is only walking home
        for i in range(6):
            o.append(B.ph(f'v{20 + i}', (lambda n, i=i: ((-3.4, 3.2, -1.2, 4.4, 1.0, -4.6)[i], 49 + 2.3 * i - .035 * n, 0)), 180, clip='run', ph=5 * i, aims=B.REACH))
        return o


# ================================================================== two: rooftops, wires, walls, and all of it at once
@shot
class bg2(Relay):
    """From roof to roof over the street, down the wires, up the walls. Then everybody throws at the same moment, at the same spot."""
    bars, size, subj, after, instead = 5.0, 'WS', 'everyone', 'bff', None
    look = dict(sun=(215, 34))
    RL, RR_ = 12.52, 15.52                                     # the two roofs
    POOL = 1
    PATHS = dict(pnut=lambda n: (V(7.6, 30.2 + .34 * (min(n, 118) - 42), 8.28 - .30 * abs(math.sin((30.2 + .34 * (min(n, 118) - 42)) / 22 * math.pi))), 0, 6, 8 * math.sin(n * .3)),
                 swordcat=lambda n: (V(-10.75, 29.0 + .44 * (min(n, 158) - 79) if n > 60 else 20.6, 5.4 + .7 * math.sin(n * .07)), 0, 0, -90),
                 toshi=lambda n: (V(10.75, 31.0 - .42 * (min(n, 160) - 118), 8.4 + .6 * math.sin(n * .08)), 180, 0, -90))
    HIT = 170
    TOP = (0, 32.0, 9.2)
    BEATS = dict(
        goat=[b(6, (-14.2, 30, RL), 60), b(13, (-14, 30.4, RL), 130), b(21, (-12.6, 30.4, RL), 84, 'T0', main=True), b(34, (-13.4, 31, RL), 150), b(48, (-14, 29.6, RL), 40), b(63, (-13.6, 31, RL), 120), b(80, (-14.4, 32, RL), 60), b(104, (-13.6, 33, RL), 20), b(120, (-13.8, 33, RL), 120), b(136, (-13, 32.6, RL), 60), b(153, (-11.7, 32.4, RL), 95, 'T5', main=True), b(200, (-11.5, 32.4, RL), 95, '-')],
        walter=[b(9, (13.6, 31, RR_), 250), b(20, (13.4, 31.6, RR_), 300), b(32, (12.4, 31.2, RR_), 262, 'T0', main=True), b(46, (13.6, 32, RR_), 220), b(62, (13.4, 30, RR_), 320), b(78, (13.8, 31, RR_), 240), b(95, (13.2, 32, RR_), 300), b(112, (13.6, 31, RR_), 230), b(130, (13.4, 32, RR_), 290), b(155, (11.8, 32, RR_), 268, 'T6', main=True), b(200, (11.6, 32, RR_), 268, '-')],
        pnut=[b(26, (0, 0, 0), 0), b(42, (0, 0, 0), 0, 'T0', main=True), b(58, (0, 0, 0), 0), b(74, (0, 0, 0), 0), b(92, (0, 0, 0), 0), b(200, (0, 0, 0), 0, '-')],
        lmao=[b(20, (5.7, 24.3, 1.46), 330), b(36, (5.7, 24.3, 1.46), 200), b(52, (5.7, 24.3, 1.46), 325, 'T0', main=True), b(68, (5.7, 24.3, 1.46), 250), b(84, (5.7, 24.3, 1.46), 20), b(100, (5.7, 24.3, 1.46), 300), b(118, (5.7, 24.3, 1.46), 200), b(138, (5.7, 24.3, 1.46), 340), b(200, (5.7, 24.3, 1.46), 340, '-')],
        cate=[b(28, (0, 25, 0), 200), b(40, (.6, 26, 0), 330), b(50, (0, 27, 0), 90), b(61, (1.6, 27.4, 0), 80, 'T0', main=True), b(69, (.6, 27.6, 0), 160, 'T1', main=True), b(84, (0, 28, 0), 30), b(98, (.6, 29, 0), 200), b(114, (-.4, 30, 0), 330), b(132, (.8, 30, 0), 60), b(151, (.4, 30, 0), 10, 'T4', main=True), b(200, (-2.4, 31.6, 0), 170, '-')],
        swordcat=[b(24, (0, 0, 0), 0), b(79, (0, 0, 0), 0, 'T1', main=True), b(88, (0, 0, 0), 0, 'T2', main=True), b(104, (0, 0, 0), 0, fling=(.4, .1, .2)), b(122, (0, 0, 0), 0, fling=(.4, .1, .2)), b(200, (0, 0, 0), 0, '-')],
        slerf=[b(30, (-13, 26.6, RL), 60), b(56, (-13, 26.6, RL), 100), b(99, (-11.8, 27.6, RL), 92, 'T2', main=True), b(128, (-12.4, 27.6, RL), 60), b(200, (-11.8, 27.8, RL), 92, '-')],
        michi=[b(12, (3, 34, 5), 300, arc=.6), b(26, (0, 36, 6), 60, arc=1), b(44, (3, 38, 5), 300, arc=1), b(62, (0, 36, 7), 60, arc=1), b(82, (1, 34, 8), 330, arc=1), b(108, (-.6, 29.4, 11.6), 145, 'T2', arc=2.2, main=True), b(126, (3, 35, 7), 30, arc=1), b(142, (-1, 36, 7), 330, arc=1), b(157, (-2.4, 36.0, 7.6), 150, 'T7', arc=1, main=True), b(188, (-3.2, 35, 0), 190, '-', arc=1)],
        toshi=[b(40, (0, 0, 0), 0), b(62, (0, 0, 0), 0), b(90, (0, 0, 0), 0), b(118, (0, 0, 0), 0, 'T2', main=True), b(127, (0, 0, 0), 0, 'T3', main=True), b(200, (0, 0, 0), 0, '-')],
        bonk=[b(10, (-3, 33, 0), 30), b(22, (-2, 35, 0), 330), b(36, (-3, 37, 0), 200), b(54, (-2.6, 35, 0), 60), b(74, (-3, 34, 0), 330), b(92, (-2, 35, 0), 30), b(110, (-3, 34, 0), 300), b(137, (1.8, 26.4, 0), 178, 'T3', main=True), b(158, (3.0, 33, 0), 330, 'T8', main=True), b(200, (3.2, 33.6, 0), 200, '-')],
        floki=[b(16, (3, 41, 0), 200), b(34, (2, 42, 0), 30), b(56, (3, 41, 0), 330), b(80, (2, 42, 0), 200), b(108, (3, 40, 0), 60), b(147, (1.6, 33.2, 4.6), 200, 'T3', arc=2.6, main=True, pitch=15), b(200, (1.7, 35.4, 0), 190, '-')],
        pepe=[b(14, (-3, 42, 6), 60, pose='airR'), b(30, (0, 44, 7), 300, pose='roundR', arc=1), b(50, (-3, 42, 6), 60, pose='airUp', arc=1), b(72, (0, 44, 7), 300, pose='heelR', arc=1), b(96, (-3, 42, 6), 60, pose='airR', arc=1), b(120, (0, 41, 7), 300, pose='roundR', arc=1), b(170, (0, 31.2, 8.2), 165, 'T4', 'airUp', arc=6.0, main=True), b(186, (0, 32.5, 0), 180, '-', 'land', arc=1.0), b(204, (0, 32.5, 0), 180, '-', 'guard')])
    PASS = dict(T0=dict(by=[(21, 'goat'), (32, 'walter'), (42, 'pnut'), (52, 'lmao'), (61, 'cate')]), T1=dict(by=[(69, 'cate'), (79, 'swordcat')]), T2=dict(by=[(88, 'swordcat'), (99, 'slerf'), (108, 'michi'), (118, 'toshi')], arc={88: 2.4}, frm=(.1, .2, -.3)),
                T3=dict(by=[(127, 'toshi'), (137, 'bonk'), (147, 'floki')], frm=(-.1, -.2, -.3)), T4=dict(by=[(151, 'cate'), (170, 'pepe')]), T5=dict(by=[(153, 'goat'), (170, 'pepe')]), T6=dict(by=[(155, 'walter'), (170, 'pepe')]), T7=dict(by=[(157, 'michi'), (170, 'pepe')]), T8=dict(by=[(158, 'bonk'), (170, 'pepe')]))
    VIEW = [(0, 'goat', 100, 1.6, 5.4, 20, -10), (9, 'goat', 118, .2, 3.0, 21, 6), (20, 'goat', 128, -.2, 2.7, 20, -7), (26, 'T0', 180, .9, 3.4, 18, 10), (32, 'walter', 215, .1, 2.9, 21, -6), (37, 'T0', 240, 1.4, 3.6, 18, -14), (42, 'pnut', 300, -.4, 2.8, 20, 8), (47, 'T0', 330, 1.0, 3.2, 19, 12), (52, 'lmao', 300, -.3, 2.8, 21, -6),
            (57, 'T0', 210, .2, 3.1, 20, 6), (62, 'cate', 130, -.5, 2.6, 21, -8), (70, 'cate', 116, -.5, 2.7, 20, 5), (74, 'T1', 110, -1.5, 3.4, 18, 13), (79, 'swordcat', 72, .1, 2.8, 21, -9), (88, 'swordcat', 40, -.2, 2.8, 21, 7), (93, 'T2', 100, -1.7, 3.6, 18, -12), (99, 'slerf', 70, .1, 3.0, 21, 6), (104, 'T2', 190, .5, 3.3, 19, 9),
            (109, 'michi', 190, .3, 2.8, 20, -10), (113, 'T2', 250, .5, 3.4, 19, 4), (118, 'toshi', 246, .1, 2.7, 21, 9), (127, 'toshi', 222, -.2, 2.8, 21, -7), (132, 'T3', 250, 1.1, 3.4, 18, -12), (137, 'bonk', 215, -.6, 2.7, 20, 6), (142, 'T3', 200, -1.5, 3.4, 18, 12), (148, 'floki', 175, -.5, 3.1, 20, -8), (154, (0, 31.4, 8.4), 178, -2.8, 4.6, 17, 4), (163, (0, 31.6, 9.3), 190, -1.7, 3.0, 19, -10),
            (169, (0, 31.7, 9.4), 200, -1.3, 2.5, 20, 9), (173, (0, 32, 9.4), 190, -4.2, 5.0, 17, -6), (181, (0, 32, 7.5), 186, -5.6, 7.5, 18, 3), (192, 'pepe', 176, -.55, 3.9, 21, -5), (221, 'pepe', 200, -.50, 2.5, 25, 3)]
    WORDS = ((21, 'ドーン', 1430, 260, 200, '8a5a1a', 8), (32, 'バシッ', 460, 270, 190, '0c6a7a', -8), (42, 'ヒュンッ', 1430, 280, 180, '8a4010', 7), (52, 'ドカッ', 480, 260, 190, '2a8ad8', -7), (61, 'シャシャシャッ', 1380, 260, 150, 'b85a10', 6), (79, '斬', 1480, 300, 270, 'e8203a', 7), (99, 'ベシィッ', 480, 260, 190, '5a7a10', -7), (118, '一閃', 1430, 290, 220, '2a4ad8', 8), (137, 'BONK!', 480, 260, 230, 'e8433f', -8), (147, 'ズガァン', 1420, 280, 200, 'e8582a', 7),
             (170, 'ドッゴォォォン！！', 960, 880, 210, '1f9a4c', -3))
    IMPACT = (61, 79, 118, 170, 171, 173)

    def target(s, w, n):
        c, sp, h = super().target(w, n)
        if w in ('T4', 'T5', 'T6', 'T7', 'T8') and n <= s.HIT:      # five of them cannot be in one place: a cluster
            i = int(w[1]) - 4
            u = ease((n - 156) / 12)
            c = c + V(math.sin(i * 1.257) * .55, math.cos(i * 1.257) * .55, .25 * (i % 2)) * u
        return c, sp, h

    def last(s, c, img):
        E, f = X(), F()
        k = c.n - s.HIT
        p = V(0, 32, 9.6)
        if k < -13 or c.cam.z(p) < .5:
            return img
        x, y = c.cam(p)
        z = c.cam.scale(p)
        L = E.Layer()
        if k < 0:                                              # everybody's colour runs to the same point
            for i in range(26):
                a, r = i / 26 * 6.283 + c.n * .05, z * (.8 + 6 * (((i * 7 + c.n) % 13) / 13))
                h = list(HUE.values())[i % len(HUE)][1]
                L.c.drawPath(E.poly([(x + math.cos(a) * r, y + math.sin(a) * r), (x + math.cos(a + .05) * r * 1.5, y + math.sin(a + .05) * r * 1.5), (x + math.cos(a - .01) * r * 1.02, y + math.sin(a - .01) * r * 1.02)]), E.fill(h, .9))
            u = 1 + k / 13
            for i in range(5):                                 # the street goes dark, the light is all at that point
                t = i * 1.257 + c.seed * 1.7
                E.X.bolt(L.c, (x, y), (x + math.cos(t) * z * (1 + 3 * u), y + math.sin(t) * z * (1 + 3 * u)), i + c.seed * 13, 3 + 9 * u, ('b8ffb0', '58ff7a')[i % 2], depth=6)
            m = c.chars[..., None]
            img = img * (1 - (.45 - .30 * m) * u)
            img = c.glow(img, (x, y), z * (1.2 + 1.6 * u), '3aff6a', .55, False)
            return E.over(c.glow(img, (x, y), z * .7 * u + 4, 'f0ffe0', .8, False), L, c.chars * .85)
        if k < 46:
            e = 1 - k / 46
            for i, h in enumerate(('58ff7a', 'ffd23a', 'ff5a6a', '4a9aff', 'e85aff', 'ffffff')):       # the shell goes out over the roofs, ring in ring
                r = z * (1.0 + .62 * max(0, k - i * 1.3) ** .92)
                if k > i * 1.3:
                    E.ring(L.c, x, y, r, z * .55 * e ** 2, h, .9 * e, .9, i)
            if k < 12:
                g = np.random.default_rng(5)
                for i in range(12):
                    a, r = g.uniform(0, 6.28), z * g.uniform(3, 8)
                    E.X.bolt(L.c, (x, y), (x + math.cos(a) * r, y + math.sin(a) * r), i + k * 13, 16 * (1 - k / 12), ('b8ffb0', 'ffe9a0', 'ffb0e8')[i % 3], depth=6)
                f.blast(L, x, y, z * (1.2 + .16 * k), c.seed, ('0f7a3a', '58ff7a', 'e0ffb0', 'ffffff')) if k < 8 else None
        f.shards3d(c, L, tuple(p), 90, min(3.2, k / 24), 3, 6.0, 4.0, .12, ('fff4ec', 'd8566a'), 3.2)
        g = np.random.default_rng(8)                           # and it snows paper
        for i in range(110):
            q = V(g.uniform(-9, 9), g.uniform(22, 46), (g.uniform(0, 14) - .055 * max(0, k)) % 14)
            if k > 5 and c.cam.z(q) > .7:
                X_, Y_ = c.cam(q)
                r, t = min(60, .11 * c.cam.scale(q)) * min(1, (k - 5) / 14), g.uniform(0, 6) + c.n * g.uniform(.05, .16)
                if r > 1:
                    L.c.drawPath(E.poly([(X_ + math.cos(t + e_ * 1.57) * r, Y_ + math.sin(t + e_ * 1.57) * r * (.35 + .5 * abs(math.sin(t)))) for e_ in range(4)]), E.fill(('fff4ec', 'ffb8b0', 'd8566a')[i % 3]))
        img = E.over(img, L)
        img = img + (1 - img) * max(0, 1 - k / 7) * .8
        return f.fringe(img, 14 - 2 * k)

    def extra(s):
        return [B.ph(f'v{20 + i}', (lambda n, i=i: ((-3.4, 3.2, -1.2, 4.4, 1.0, -4.6)[i], 50 + 2.3 * i - .06 * n, 0)), 180, clip='run', ph=5 * i, aims=B.REACH, hide=lambda n: n > 172) for i in range(6)]


# the ring of heroes back to back (second cut) is gone
import core as _core                                            # noqa: E402
if 'bfe' in _core.ORDER:
    _core.ORDER.remove('bfe')
