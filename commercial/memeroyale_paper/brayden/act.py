"""The acting engine: plain Python, no Blender. Everybody is a paper puppet of loose parts (legs, body, two arms, head) on pins; this file says where every part lies at any moment.
Read off the user's recordings, frame by frame: a new drawing every second frame; the head moves with nearly every word and leans to one side for a phrase; ONE arm talks, glides out in two drawings, beats
on the stressed words, drops between phrases; the upper body leans on planted feet; whoever listens stands dead still and only moves the pupils; after the big line nothing moves at all.
Lines carry their acting inside the text (scene1.py):  <R emo=mad>we had *three players   R L S U W C P D = arms, * = stressed word, other tags: emo= look= view= hop wig blink a=l,r"""
import hashlib
import json
import os
import re
import wave
import numpy as np
import limb
from limb import bend, hand_for, stretch
from mood import MOODS
STILL = 1                                                         # 1 = the way the clips really move: bodies stand, a phrase is ONE head position and at most one hand; 0 = the busy first version
LOUD = {} if STILL else {i: m[1] for i, m in MOODS.items()}                          # how far a line is above or below normal talk, dB
FPS = 24
SC = int(os.environ.get('SC', 1))
D_ = os.environ.get('BRAY', '/root/bray')
J = json.load(open(f'{D_}/time{SC}.json'))
LN, WD, BZ, END = J['lines'], J['words'], J['biz'], J['end']
A = lambda i, d=0: LN[i][0] + d
Z = lambda i, d=0: LN[i][0] + LN[i][1] + d
W = lambda i, n, d=0: WD[i][n][1] + d
rng = np.random.default_rng(11 + SC)
GROWN = {'BRAYDEN', 'BRAYWARD', 'BRAYHOME', 'TURTLE', 'TURTLE2', 'NURSE', 'DAD', 'DUMMYDAD', 'MOM', 'GRANDMA', 'DOCTOR', 'COOK', 'TERNUS', 'SUNDAR', 'TOLY', 'GUY', 'BRO', 'BRO2', 'BRO3', 'BRO4', 'MASSEUR', 'MAN', 'WOMAN', 'DIANE', 'C1', 'C2', 'C3', 'C4', 'C5', 'C6', 'C7', 'C8'}
# where the pins are: hip, shoulder (front), shoulder (side), neck, middle of the head above it, sleeve
PIN = {0: (.30, (.70, 1.06), (.20, 1.02), 1.18, .76, .50), 1: (1.30, (.60, 2.40), (.10, 2.36), 2.50, .76, 1.06)}
ARMS = dict(D=(8, 8), R=(8, 66), L=(66, 8), S=(64, 64), U=(116, 116), W=(-30, -30), C=(8, -40), CL=(-40, 8), P=(8, 92), PL=(92, 8), RH=(8, 112), LH=(112, 8), O=(40, 40))
# what a talking hand does (upper arm, forearm, wrist, shape): read off the keynote and the kitchen in the user's clips. ONE hand, BOTH hands, by mood
ONE = dict(
    calm=[(36, 92, 16, 'flat'), (26, 58, 22, 'flat'), (34, 134, -10, 'open'), (20, -80, 0, 'flat'), (30, 108, 24, 'mitt')],
    mad=[(42, 98, 0, 'point'), (36, 140, 0, 'fist'), (30, 78, 0, 'flat'), (18, -92, 0, 'fist'), (46, 126, 0, 'point')],
    sad=[(22, 44, 18, 'flat'), (20, -72, 0, 'mitt'), (28, 74, 24, 'flat')],
    happy=[(40, 138, -8, 'open'), (36, 96, 18, 'flat'), (34, 118, 0, 'thumb'), (20, -78, 0, 'flat'), (46, 112, 12, 'open')],
    sly=[(20, -80, 0, 'flat'), (36, 100, 22, 'flat'), (30, 124, 0, 'point'), (28, 66, 20, 'flat')])
BOTH = dict(
    calm=[(36, 92, 16, 'flat'), (18, -100, 0, 'mitt'), (42, 130, -8, 'open'), (26, 58, 20, 'flat')],
    mad=[(42, 134, -6, 'open'), (36, 142, 0, 'fist'), (50, 98, 12, 'open'), (20, -96, 0, 'fist')],
    sad=[(28, 66, 24, 'flat'), (18, -70, 0, 'mitt'), (34, 96, 26, 'flat')],
    happy=[(50, 140, -10, 'open'), (40, 100, 16, 'open'), (18, -100, 0, 'mitt'), (58, 154, 0, 'fist')],
    sly=[(38, 104, 24, 'flat'), (18, -84, 0, 'mitt'), (30, 74, 20, 'flat')])
MOOD = dict(calm='calm', blank='calm', mad='mad', furious='mad', sad='sad', worried='sad', shock='mad', happy='happy', proud='happy', innocent='sly', smug='sly', sus='sly')
SOFT = [(24, 54, 22, 'flat'), (20, -76, 0, 'flat'), (30, 88, 18, 'flat'), (28, 118, 6, 'mitt')]       # nothing written for the arms: one small hand per phrase
REST = (8, 8)
AMP = dict(furious=1.5, mad=1.25, shock=1.0, happy=1.25, proud=.9, worried=.85, sad=.7, blank=.22, sus=.6, smug=.8, innocent=.8, calm=.75)
WALK = 2 * 4 / FPS                                                # two steps


def shapes(i):
    """Mouths from the sound, 12 a second."""
    w = wave.open(f'{D_}/vo2/{i}.wav')
    x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(float) / 32768
    sr, n = w.getframerate(), w.getframerate() // 12
    f = [x[a:a + n] for a in range(0, len(x), n)]
    e = np.array([np.sqrt((q * q).mean() + 1e-12) for q in f])
    zc = np.array([(np.diff(np.sign(q)) != 0).mean() for q in f])
    e /= np.percentile(e, 95)
    o, last, big = [], '', .55 if LOUD.get(i, 0) >= 5 else .92     # a scream is one big mouth
    for v, z in zip(e, zc):
        m = 'shut' if v < .10 else 'small' if v < .24 else 'yell' if big < .9 and v > big else 'ee' if z > .13 else 'yell' if v > big else 'oh' if z < .032 else 'wide' if v > .66 else 'talk'
        if m == last and m != 'shut' and not (big < .9 and m == 'yell') and (not STILL or len(o) > 1 and o[-2] == last):                           # never the same open mouth twice
            m = dict(yell='wide', talk='oh', oh='talk', ee='talk', small='o', wide='talk')[m]
        o.append(m)
        last = m
    return o


LIPS = json.load(open(f'{D_}/lips.json')) if os.path.exists(f'{D_}/lips.json') else {}


def says(p):
    """What the lips do for one sound: [(from, to, drawing, how much it matters)], parts of its length. A long vowel that ends somewhere else gets both."""
    c, v = p[0], p.replace('\u02d0', '').replace('\u0279', '')
    if p in ('m', 'b', 'p', 'm\u0329') or c in 'mbp':
        return [(0, 1, 'flat', 9)]          # pressed lips; 'shut' is the face at rest (a smile, a frown)
    if c in 'fv':
        return [(0, 1, 'fv', 6)]
    if v in ('a\u026a', 'a\u028a', 'o\u028a', 'e\u026a', '\u0254\u026a'):
        return {'a\u026a': [(0, .6, 'wide', 3), (.6, 1, 'ee', 1.5)], 'a\u028a': [(0, .55, 'wide', 3), (.55, 1, 'o', 3)], 'o\u028a': [(0, .5, 'oh', 3), (.5, 1, 'o', 3)], 'e\u026a': [(0, .5, 'talk', 2.5), (.5, 1, 'ee', 2.5)], '\u0254\u026a': [(0, .6, 'oh', 3), (.6, 1, 'ee', 2)]}[v]
    if c in 'w\u028au':
        return [(0, 1, 'o', 4)]
    if c in '\u0254o':
        return [(0, 1, 'oh', 3)]
    if c in '\u0251\u00e6a':
        return [(0, 1, 'wide', 3)]
    if c == 'i' or v == 'i':
        return [(0, 1, 'ee', 2.5)]
    if c in '\u025b\u028c\u025ce':
        return [(0, 1, 'talk', 2.5)]
    if c == '\u026a':
        return [(0, 1, 'talk', 1.6)]
    if c in '\u0259\u0250\u025a\u1d7b':
        return [(0, 1, 'small', 1.5)]
    if c in '\u0283\u0292\u0279\u027e' or p in ('t\u0283', 'd\u0292'):
        return [(0, 1, 'o', 1.4 if c != '\u027e' else .5)]
    if c in 'sz':
        return [(0, 1, 'ee', 1.3)]
    return [(0, 1, 'small', .8)]                                  # t d n l k g h th: the tongue works, the lips do not


def lips(i):
    """One drawing every 2 frames, the one that matters most while it is up; it leads the sound by a frame (an early mouth looks right, a late one never)."""
    w = wave.open(f'{D_}/vo2/{i}.wav')
    x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(float) / 32768
    sr = w.getframerate()
    n = int(np.ceil(len(x) / sr * 12)) + 1
    rms = lambda a, b: np.sqrt((x[max(0, int(a * sr)):max(1, int(b * sr))] ** 2).mean() + 1e-12) if b > 0 and a * sr < len(x) else 0
    top = np.percentile([rms(k / 24, (k + 1) / 24) for k in range(int(len(x) / sr * 24))], 95)
    Q = [(a + (b - a) * u, a + (b - a) * v, m, g) for p, a, b in LIPS[i] for u, v, m, g in says(p)]
    o = []
    for k in range(n):
        a, b = (k - .5) / 12 + .035, (k + .5) / 12 + .035
        r, f = rms(a, b) / top, {}
        for u, v, m, g in Q:
            h = min(b, v) - max(a, u)
            if h > .004:
                f[m] = f.get(m, 0) + min(h, .05 if m == 'flat' else 1) * g
        m = max(f, key=f.get) if f else 'shut'
        if r < .055 and m not in ('shut', 'fv', 'flat'):
            m = 'shut'
        if m == 'wide':
            m = 'yell' if r > .97 else 'wide' if r > .42 else 'talk'
        elif m == 'talk' and r < .28:
            m = 'small'
        o.append(m)
    o[-1] = 'shut'
    for k in range(n - 2, 0, -1):                                 # lips that close and stay closed are at rest
        if o[k] == 'flat' and o[k + 1] == 'shut' and o[k - 1] in ('shut', 'flat'):
            o[k] = 'shut'
    return o


SH = {i: lips(i) if i in LIPS else shapes(i) for i in LN}


# ------------------------------------------------------------ what everybody does: keys on channels
class Puppet:
    def __init__(s, who, x, y, k=.9, name=None, **q):
        s.who, s.name, s.keys = who, name or who, {}
        s.free, s.how, s.fx, s.walks, s.beats, s.blinks, s.lines, s.heads = who not in ('COOK', 'TERNUS', 'BRAY'), [], [], [], [], [], [], []
        s.at(-9, x=x, y=y, k=k, view='front', face=1, emo='calm', look=None, arms=(8, 8), tilt=0, lean=0, hx=0, nod=0, on=1, mouth=None, cry=0, behind=0, hold=None, cover=0, out=None, beard=0, made=0, sit=0, rot=0)
        s.at(-9, **q)

    def at(s, t, **q):
        if 'arms' in q:                                          # kept as (upper, fore, wrist) twice; the hands follow unless they are ordered
            v = q['arms']
            q.setdefault('hands', None)
            s.how.append((t, v if isinstance(v, str) else 'D' if max(np.abs(v)) < 25 and len(v) == 2 else '#'))
            v = ARMS[v] if isinstance(v, str) else v
            q['arms'] = tuple(v) if len(v) == 6 else bend(v[0]) + bend(v[1])
        for c, v in q.items():
            s.keys.setdefault(c, []).append((t, v))
        return s

    def get(s, c, t):
        v = None
        for a, b in s.keys_[c]:
            if a > t + 1e-6:
                break
            v = b
        return v

    def glide(s, c, t, n=4):
        """Two drawings from pose to pose, quick out, soft in."""
        a = b = s.keys_[c][0][1]
        t0 = -99
        for q, v in s.keys_[c]:
            if q > t + 1e-6:
                break
            u = min(1, max(0, (q - t0) * FPS / n))                # where the last glide had got to
            a, b, t0 = np.add(a, np.multiply(np.subtract(b, a), 1 - (1 - u) ** 2)), v, q
        u = min(1, (t - t0) * FPS / n)
        return np.add(a, np.multiply(np.subtract(b, a), 1 - (1 - u) ** 2))

    def hop(s, t, n=1, h=.20, gap=.25, dur=.21):
        for i in range(n):
            s.fx.append(('hop', t + i * gap, t + i * gap + dur, h))
        return s

    def wiggle(s, a, b, amp=5, arms=16):
        s.fx.append(('wig', a, b, amp, arms))
        return s

    def shudder(s, a, b, amp=.022):
        s.fx.append(('sob', a, b, amp))
        return s

    def walk(s, a, b, x, y, k, view='side', face=1, rock=5.5, bounce=.07, stop='front', pace=1):
        """A stiff rock from side to side. The puppet is cut from the side or from behind for the way it goes."""
        x0, y0, k0 = (s.pos(a)[c] for c in 'xyk')
        s.walks.append((a, b, (x0, y0, k0), (x, y, k), rock, bounce, pace))
        s.at(a, view=view, face=face, arms=(12, 12)).at(b, x=x, y=y, k=k)
        if stop:
            s.at(b, view=stop, arms=(8, 8))
        return s

    def pos(s, t):
        s.sort()
        q = {c: s.get(c, t) for c in 'xyk'}
        for a, b, p, r, *_ in s.walks:
            if a <= t < b:
                u = (t - a) / (b - a)
                q = {c: m + (n - m) * u for c, m, n in zip('xyk', p, r)}
        return q

    def sort(s):
        s.keys_ = {c: sorted(v, key=lambda q: q[0]) for c, v in s.keys.items()}


CAST = {}


def say(i, marked, who, lead=.09):
    """Puts the acting written into a line on its words."""
    p, n, side = CAST[who], 0, 1 if rng.random() < .5 else -1
    toks = re.findall(r'<[^>]*>|\S+', marked)
    ws, tags = WD[i], []
    emo = None
    for q in toks:
        if q[0] == '<':
            tags += q[1:-1].split()
            continue
        t = ws[n][1]
        for g in tags:
            c, _, v = g.partition('=')
            if c in ARMS:
                p.at(t - lead, arms=c)
            elif c == 'a':
                p.at(t - lead, arms=tuple(map(float, v.split(','))))
            elif c == 'emo':
                p.at(t - lead, emo=v)
            elif c == 'look':
                p.at(t - lead, look=eval(v) if v[0] == '(' else None if v == 'auto' else v)
            elif c == 'view':
                p.at(t - lead, view=v.strip('+-'), face=-1 if v[-1] == '-' else 1)
            elif c == 'hop':
                p.hop(t - .02, int(v or 1))
            elif c == 'wig':
                p.wiggle(t - .02, t + float(v or .5))
            elif c == 'blink':
                p.blinks.append((t - .12, float(v or .20)))
            else:
                raise SystemExit(f'{i}: unknown tag {g}')
        tags = []
        word = q.lstrip('*')
        assert re.sub(r'\W', '', word) == re.sub(r'\W', '', ws[n][0]), (i, word, ws[n][0])
        p.beats.append((t, q[0] == '*'))
        if STILL and n and ws[n - 1][0][-1] not in ',.!?' and q[0] != '*':
            n += 1
            continue
        # the head: a side for the phrase, a jolt for the word
        p.heads.append((t - .04, side * rng.uniform(2.0, 5.5) + rng.uniform(-2.5, 2.5), side * -rng.uniform(.01, .07) + rng.uniform(-.03, .03), rng.uniform(-.035, .03) - .045 * (q[0] == '*')))
        if word[-1] in ',.!?':
            side = -side
        n += 1
    assert n == len(ws), (i, n, len(ws))
    p.lines.append((LN[i][0], LN[i][0] + LN[i][1], i))
    p.heads.append((LN[i][0] + LN[i][1] + (.35 if STILL else .02), 0, 0, 0))
    if STILL and LN[i][1] > .5:                                   # "you blink before you speak" (Lucas Walker, animator there)
        p.blinks.append((LN[i][0] - .19, .125))
    if LOUD.get(i, 0) >= 5:                                       # screamed: head and fists shake as long as the breath lasts
        p.fx.append(('roar', LN[i][0], LN[i][0] + LN[i][1] - .06, LOUD[i] / 7))


def gesture(p):
    """Hands for a speaker: a new pose with every phrase, there in two drawings, held, dropped at the end. What a scene orders by hand is left alone."""
    p.sort()
    r = np.random.default_rng(sum(map(ord, p.name)) + SC)
    how, new, last, side = sorted(p.how, key=lambda q: q[0]), [], None, int(r.random() < .5)
    at_ = lambda c, t: next((v for a, v in reversed(p.keys_[c]) if a <= t + 1e-6), None)
    for a, b, i in sorted(p.lines):
        ws, cuts = WD[i], [0]
        for n in range(1, len(ws)):                              # phrases: at the commas, or after five words
            if ws[n - 1][0][-1] in ',.!?:' and ws[n][1] - ws[cuts[-1]][1] > .45 or n - cuts[-1] >= 5 and ws[n][1] - ws[cuts[-1]][1] > 1.0 and len(ws) - n > 1:
                cuts.append(n)
        if STILL:                                                # a new hand is an event: never sooner than 1.6 s after the last one
            keep = [0]
            for n in cuts[1:]:
                if ws[n][1] - ws[keep[-1]][1] > 1.6 and b - ws[n][1] > .7:
                    keep.append(n)
            cuts = keep if b - a > 1.1 else []
        soft = 0
        for m, n in enumerate(cuts):
            t = ws[n][1] - .09
            e = ws[cuts[m + 1]][1] - .09 if m + 1 < len(cuts) else b
            k = [h for q, h in how if q <= t + .03]
            if not p.free or k[-1] == '#' or any(t + .03 < q < e - .15 for q, _ in how) or any(t < q[2] and e > q[1] for q in p.fx if q[0] == 'wig') or any(w[0] < e and w[1] > t for w in p.walks) or at_('view', t) == 'back' or at_('sit', t):
                soft = 0
                continue
            h, hold, mood = k[-1], at_('hold', t), MOOD[at_('emo', t)]
            if at_('emo', t) == 'blank' and h == 'D':            # deadpan: nothing moves but the mouth
                continue
            busy = -1 if not hold else int(hold[0] > 0)
            now = [list(at_('arms', t)[:3]), list(at_('arms', t)[3:])]
            hd = [None, None]
            if h in ('S', 'U', 'O', 'W'):
                L = [(18, -66, 0, 'mitt'), (16, -96, 0, 'mitt'), (26, 60, 24, 'flat')] if h == 'W' else [(54, 152, -6, 'open'), (62, 158, 0, 'open'), (48, 138, -8, 'fist' if mood in ('mad', 'happy') else 'open')] if h == 'U' else BOTH[mood]
                who = [0, 1]
            else:
                L, who = ONE[mood], [0 if h in ('L', 'CL', 'PL', 'LH') else 1]
                if h in ('P', 'PL'):
                    L = [(42, 97, 0, 'point'), (50, 106, 4, 'point'), (38, 88, 10, 'flat')]
                if h in ('RH', 'LH'):
                    L = [(60, 158, 0, 'open'), (52, 142, -8, 'open'), (56, 150, 0, 'point')]
                if h in ('C', 'CL'):
                    L = [(20, -80, 0, 'flat'), (17, -98, 0, 'mitt'), (24, -70, 0, 'flat')]
                if h == 'D':
                    if e - t < .55 or soft and m % 3 == 2:       # down between two of them
                        if soft:
                            new.append((t, bend(8) * 2, (None, None)))
                        soft = 0
                        continue
                    if not soft and r.random() < .5:
                        side = 1 - side
                    L, who, soft = SOFT if mood in ('calm', 'sad', 'sly') else ONE[mood], [side], 1
            who = [w for w in who if w != busy]
            if not who:
                continue
            c = [v for v in L if v != last] if m or h == 'D' else L[:2]
            last = c[int(r.integers(len(c)))]
            for w in who:
                now[w], hd[w] = list(np.add(last[:3], (r.uniform(-3, 3), r.uniform(-5, 5), r.uniform(-4, 4)))), last[3]
            if h == 'D' and busy < 0:
                now[1 - side] = list(bend(8))
            new.append((t + .001, tuple(now[0] + now[1]), tuple(hd)))
        if soft and not any(b - .3 < q < b + .3 for q, _ in how):
            new.append((b + .06, bend(8) * 2 if busy < 0 else tuple(x for w in (0, 1) for x in (at_('arms', b)[w * 3:w * 3 + 3] if w == busy else bend(8))), (None, None)))
    for t, v, h in new:
        p.keys['arms'].append((t, v))
        p.keys['hands'].append((t, h))


def finish():
    """Blinks nobody ordered; everything in order of time."""
    for p in CAST.values():
        gesture(p)
        t = float(rng.uniform(.8, 3))
        while t < END:
            if not any(a <= t < b for a, b in QUIET) and not any(q[1] - .2 < t < q[2] + .1 for q in p.fx if q[0] != 'roar'):
                p.blinks.append((t, .125))
            t += float(rng.uniform(2.2, 4.8))
        p.sort()
        p.heads.sort(key=lambda q: q[0])
        p.lines.sort()


QUIET = []                                                        # pauses in which only ordered blinks happen


def speaker(t):
    for w, p in CAST.items():
        for a, b, i in p.lines:
            if a <= t < b:
                return w, i
    return None, None


def last_speaker(t):
    q = [(a, w) for w, p in CAST.items() for a, b, i in p.lines if a <= t]
    return max(q)[1] if q else None


# ------------------------------------------------------------ parts and where they lie
def aff(x=0, y=0, r=0, k=1):
    c, s = np.cos(np.radians(r)) * k, np.sin(np.radians(r)) * k
    return np.array([[c, -s, x], [s, c, y], [0, 0, 1.0]])


WING = dict(legs=(-1.35, -.2, 1.05, 1.65), body=(-.85, 1.1, .85, 2.95), head=(-1.25, -1.4, 1.25, 1.55), hat=(-1.25, -1.4, 1.25, 1.55))
WIN = dict(legs=(-1.1, -.5, 1.1, .7), body=(-1.15, .05, 1.15, 1.60), head=(-1.62, -1.12, 1.62, 1.62), hat=(-1.62, -1.12, 1.62, 2.16))
PPU = 400
PARTS = {}


def part(kind, win, **q):
    k = ('cut', kind, win, tuple(sorted(q.items())))
    n = hashlib.md5(repr(k).encode()).hexdigest()[:16]
    PARTS[n] = dict(name=n, kind=kind, win=win, ppu=PPU, args=q)
    return n


def plate(kind, win, ppu, alpha=0, **q):
    k = ('plate', kind, win, ppu, tuple(sorted(q.items())))
    n = hashlib.md5(repr(k).encode()).hexdigest()[:16]
    PARTS[n] = dict(name=n, kind=kind, win=win, ppu=ppu, args=q, alpha=alpha)
    return n


def pose(p, t, eye_on, place=None):
    """Everything about a puppet at t. Drawings change on twos; walks, hops and rocking run on ones."""
    d = np.floor(t * FPS / 2 + 1e-6) * 2 / FPS
    g = lambda c: p.get(c, d)
    q = dict(p.pos(t), view=g('view'), face=g('face'), emo=g('emo'), rot=float(p.glide('rot', d)), lift=0, step=0, m='shut', blink=0, seed=0, hold=g('hold'), cover=g('cover'), out=g('out'), beard=g('beard'), made=g('made'), sit=g('sit'), hands=g('hands'))
    mine = (place or {}).get(p.name)
    if mine:
        q.update(mine)
    arms = np.array(p.glide('arms', d), float)
    tilt, lean, hx, nod = (float(p.glide(c, d)) for c in ('tilt', 'lean', 'hx', 'nod'))
    line = next((i for a, b, i in p.lines if a <= t < b), None)
    amp = (.62 if STILL else 1) * AMP[q['emo']] * (.55 if LOUD.get(line, 0) <= -2 else 1.15 if LOUD.get(line, 0) >= 4 else 1)
    h = [k for k in p.heads if k[0] <= d + 1e-6]
    if h:                                                         # one drawing on the way, then there
        b, a = h[-1], h[-2] if len(h) > 1 else (0, 0, 0, 0)
        u = .55 if (d - b[0]) * FPS < 2 else 1
        s = amp * 1.0
        tilt += s * (a[1] + (b[1] - a[1]) * u)
        hx += s * (a[2] + (b[2] - a[2]) * u)
        nod += s * (a[3] + (b[3] - a[3]) * u)
        lean += (0 if STILL else 1) * s * .34 * (a[1] + (b[1] - a[1]) * u)
    if line:
        n = SH[line]
        q['m'] = n[min(len(n) - 1, max(0, int((d - A(line)) * 12 + .5)))]
        if q['emo'] in ('mad', 'furious') and q['m'] == 'ee':
            q['m'] = 'snarl'
        if q['emo'] == 'blank' and q['m'] in ('yell', 'wide'):
            q['m'] = 'talk'
        q['seed'] = sum(1 for b, _ in p.beats if b <= d) % 2
    elif g('mouth'):
        q['m'] = g('mouth')
    for b, stress in p.beats:                                     # hands: up just before the word, down on it
        if stress and -.18 <= d - b < .16 and not g('hold'):       # whoever carries something carries it still
            v = (15 if d - b < -.02 else -11) * (.8 if STILL else 1)
            for i in (0, 3):                                      # from the elbow; the hand follows late
                if abs(arms[i + 1]) > 30:
                    arms[i + 1] += np.sign(arms[i + 1]) * v
                    arms[i] += .25 * v
                    arms[i + 2] += -.8 * v
    for f, a, b, *v in p.fx:
        if a <= t < b:
            if f == 'hop':
                u = (t - a) / (b - a)
                q['lift'] += v[0] * 4 * u * (1 - u)
            if f == 'wig':
                i = int((t - a) * FPS / 2)
                q['rot'] += v[0] * (1, -1)[i % 2]
                arms += np.array([.5, 1.2, .5, -.5, -1.2, -.5]) * v[1] * (1, -1)[i % 2]
            if f == 'roar':
                i = int((t - a) * FPS / 2)
                tilt += v[0] * 2.4 * (1, -1)[i % 2]
                nod += v[0] * .05
                arms += np.array([0, 1, 0, 0, -1, 0]) * 5 * v[0] * (1, -1)[i % 2]
            if f == 'sob':
                i = int((t - a) * FPS / 2)
                q['x'] += v[0] * (1, -1)[i % 2]
                nod += -.05 * (i % 6 < 2)
    for a, b, _, _, rock, bounce, pace in p.walks:
        if a <= t < b:
            s = np.sin((t - a) * 2 * np.pi / WALK * pace)
            q['rot'] += rock * np.sign(s) * abs(s) ** .6
            q['lift'] += bounce * abs(s)
            q['step'] = int(np.sign(s)) if abs(s) > .35 else 0
            if q['view'] == 'side' and q['hold']:
                arms = np.array([34, 88, 0, 0, 0, 0.])
            elif q['view'] == 'side':
                arms = np.array([4 + 24 * s, 24 + 30 * s, 0, 0, 0, 0])
            else:
                arms = np.array([13 + 9 * s, 4 + 16 * s, 0, 13 - 9 * s, 4 - 16 * s, 0])
    q['blink'] = int(any(a <= t < a + n for a, n in p.blinks))
    lk = g('look')
    if lk is None:
        lk = eye_on
    if isinstance(lk, str):
        if lk == p.name or lk not in CAST or not CAST[lk].get('on', t):
            lk = (0, 0)
        else:
            c = (place or {}).get(lk, {}).get('x', CAST[lk].pos(t)['x']) - q['x']
            o_ = CAST[lk]
            e = lambda n, r: r['y'] + (3.3 if n in GROWN else 1.95) * r['k']
            v = e(o_.who, {**o_.pos(t), **(place or {}).get(lk, {})}) - e(p.who, q)            # up to the tall ones, down to the small ones
            lk = (.078 * np.sign(c), .055 * np.sign(v) if abs(v) > .8 else 0)
    q['look'] = tuple(round(float(v), 3) for v in (lk or (0, 0)))
    q['turn'] = round(.55 * np.sign(q['look'][0]) * (abs(q['look'][0]) > .05), 2)
    if q['view'] == 'side':
        q['look'], q['turn'] = (0, q['look'][1]), 0
    if p.who == 'COOK' and q['m'] == 'yell':                      # he never raises his voice; every other mouth is his too
        q['m'] = 'wide'
    q['cry'] = int(d * 8) % 9 if g('cry') else None
    q.update(arms=arms, tilt=tilt, lean=lean, hx=hx, nod=nod)
    return q


def elbowroom(P, who):
    """Shoulder to shoulder nobody waves a hand into the neighbour's face: that forearm stays low. P: name -> pose, who: name -> puppet kind."""
    for c, p in P.items():
        if p['view'] != 'front' or p.get('hold'):
            continue
        g, arms = who[c] in GROWN, list(p['arms'])
        for i, s in ((0, -1), (3, 1)):
            for d, o in P.items():
                dx = (o['x'] - p['x']) * s
                if d == c or (who[d] in GROWN) != g or not 0 < dx < (1.35 if g else 1.45) * p['k'] + 1.02 * o['k'] or abs(o['y'] - p['y']) > 1.0 or arms[i + 1] < 74:
                    continue
                arms[i:i + 3] = min(arms[i], 26), 70, 14
                if p.get('hands'):
                    h = list(p['hands'])
                    h[i > 0] = h[i > 0] and 'flat'
                    p['hands'] = tuple(h)
        p['arms'] = np.array(arms)
    return P


def lay(who, q, base=None):
    """The parts of one puppet, from the bottom up: (name, window, 2x3 matrix into the world). q['hold'] = (side -1/1, prop, turn with the arm 0/1, size)."""
    g = int(who in GROWN)
    hip, sh, shs, neck, up, ln = PIN[g]
    wn = WING if g else WIN
    v, f = q['view'], q['face'] if q['view'] == 'side' else 1
    M = aff(q['x'], q['y'] + q['lift'] * q['k'], q['rot'], q['k'])
    if base is not None:
        M = base @ M
    U = M @ aff(0, hip, q['lean']) @ aff(0, -hip)
    X = {} if g or not q.get('out') else dict(out=q['out'])
    sit = dict(sit=1) if q.get('sit') else {}
    lx = X if not g else {}
    o = [(part('legs', wn['legs'], who=who, view=v, face=f, step=q['step'], **sit, **lx), wn['legs'], M),
         (part('body', wn['body'], who=who, view=v, face=f, **X), wn['body'], U)]
    if q.get('nolegs'):
        o = o[1:]
    if sit and not g:
        o = o[::-1]                                             # legs towards us lie on top
    hold = q.get('hold')
    cover = q.get('cover') and v == 'front'
    aa = q['arms'] if len(q['arms']) == 6 else (*bend(q['arms'][0]), *bend(q['arms'][1]))
    wl, (L1, L2), under = limb.WINS[g], limb.LEN[g], []
    for s, arm in () if cover else ((1, aa[:3]),) if v == 'side' else ((-1, aa[:3]), (1, aa[3:])):
        u, a, wr = (float(e) for e in arm)
        if v == 'side' and a < 20:                              # seen from the side an elbow only bends forwards
            u, a = u - 18, max(a + 14, u - 8)
        u, a = float(np.clip(u, -40, 170)), float(np.clip(a, -140, 178))
        if not g and v != 'side' and a > 105:                     # a raised hand stays clear of the big heads
            u, a = u + min(16, (a - 105) * .6), a - min(10, (a - 105) * .35)
        x, y, st = *((shs[0] * f, shs[1]) if v == 'side' else (sh[0] * s, sh[1])), stretch(u, a, g)
        e_, held = s * f, hold and (hold[0] == s or v == 'side')
        hd = (q.get('hands') or (None, None))[0 if v == 'side' else s > 0] or hand_for(a, held)
        S_ = U @ aff(x, y, u * e_)
        E_ = S_ @ aff(0, -L1 * st, (a - u) * e_)
        H_ = E_ @ aff(0, -L2 * st, wr * e_)
        out = under if v == 'back' and a < -20 else o            # hands in front of the belly, seen from behind
        for seg, m, w_, st_ in (('u', S_, u, 30), ('h', H_, a + wr, 30), ('f', E_, a, 30)):
            n = int(round(w_ * e_ / st_) * st_)
            if seg == 'h' and held and v != 'back':              # the thing first, then the fist around it
                w, up_ = PROP.get(hold[1], (-.8, -.8, .8, .95)), 0 if hold[2] else -(a + wr) * e_ - q['lean']
                o.append((plate('prop', w, 300, alpha=1, what=hold[1]), w, H_ @ aff(0, -.15 * st, up_, hold[3] if len(hold) > 3 else 1)))
            kw = dict(hand=hd, mir=int(a > 40)) if seg == 'h' else {}
            out.append((part('arm', wl[seg], who=who, seg=seg, q=e_, ang=n, view=v, **kw, **X), wl[seg], m @ aff(0, 0, w_ * e_ - n - w_ * e_, st)))
    if under:
        o[1:1] = under
    w = wn['hat' if who == 'PEPE' else 'head']
    H = {} if v == 'back' else dict(m=q['m'], emo=q['emo'], look=q['look'], blink=q['blink'], cry=q['cry'], turn=q['turn'] if v == 'front' else 0, seed=q['seed'] if q['m'] != 'shut' else 0)
    if v == 'front':
        H.update({c: 1 for c in ('beard', 'made', 'bare') if q.get(c)})
    o.append((part('head', w, who=who, view=v, face=f, **H), w, U @ aff(q['hx'], neck, q['tilt']) @ aff(0, up + q['nod'])))
    if cover:                                                   # both hands flat on the eyes
        w = (-1.5, -1.3, 1.5, .7)
        o.append((plate('mitts', w, 300, alpha=1, who=who), w, U @ aff(q['hx'], neck, q['tilt']) @ aff(0, up + q['nod'])))
    return [('part', n, w_, [[round(float(e), 5) for e in r] for r in m[:2]]) for n, w_, m in o]


PROP = dict(hatL=(-2.3, -.3, .3, 1.5), hatR=(-.3, -.3, 2.3, 1.5), folder=(-.60, -.15, 1.20, 1.45), box=(-1.1, -.8, 1.1, 1.7))


def JS(i, t):
    return SH[i][min(len(SH[i]) - 1, max(0, int((t - A(i)) * 12 + .5)))]
