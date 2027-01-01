"""python3 score2.py OUT.wav : the adventure's own orchestral score, from his landing in Imagine to the last shot. Written as MIDI straight in film time (every section's bars are fitted to
its shots, hits sit on frames), played by fluidsynth with the free FluidR3 GM bank. One theme, nine games, one small motif for every light he is given. No hi-hats anywhere."""
import os
import subprocess
import sys

import mido

import cut
S, FPS = cut.START, cut.FPS
N0 = dict(C=0, Db=1, D=2, Eb=3, E=4, F=5, Gb=6, G=7, Ab=8, A=9, Bb=10, B=11)
TPS = 1000                                                         # ticks a second


def note(s):
    p = s.rstrip('0123456789')
    return N0[p] + 12 * (int(s[len(p):]) + 1)


def chord(c):
    m, s7 = 'm' in c, c.endswith('7')
    r = N0[c.replace('m', '').replace('7', '').replace('+', '')]
    return [r, r + (3 if m else 4), r + 7] + ([r + 10] if s7 else [r + 14] if c.endswith('+') else [])


def at(shot, f=0):
    return (S[shot] + f) / FPS


class Tr:
    ch = 0

    def __init__(s, prog, vol=100, pan=64, drum=False, rev=60):
        if drum:
            s.c = 9
        else:
            s.c = Tr.ch
            Tr.ch += 2 if Tr.ch == 8 else 1
        s.ev, s.prog, s.vol, s.pan, s.rev = [], prog, vol, pan, rev

    def n(s, t, d, p, v=80):
        """seconds of film."""
        p = note(p) if isinstance(p, str) else p
        a, z = int(t * TPS), int((t + d) * TPS) - 6
        if t < 0:
            return
        s.ev += [(a, 1, mido.Message('note_on', channel=s.c, note=int(p), velocity=int(max(1, min(127, v))))), (max(a + 30, z), 0, mido.Message('note_off', channel=s.c, note=int(p)))]

    def ramp(s, a, z, v0, v1, k=20):
        for i in range(k + 1):
            s.ev.append((int((a + (z - a) * i / k) * TPS), 0, mido.Message('control_change', channel=s.c, control=11, value=int(v0 + (v1 - v0) * i / k))))

    def track(s):
        t = mido.MidiTrack()
        for m in [mido.Message('program_change', channel=s.c, program=s.prog)] + [mido.Message('control_change', channel=s.c, control=a, value=b) for a, b in ((7, s.vol), (10, s.pan), (91, s.rev), (11, 110))]:
            t.append(m)
        last = 0
        for a, _, m in sorted(s.ev, key=lambda e: (e[0], e[1])):
            t.append(m.copy(time=a - last))
            last = a
        return t


FILES = [[]]


def add(*a, **k):
    if Tr.ch > 15:
        Tr.ch = 0
        FILES.append([])
    t = Tr(*a, **k)
    FILES[-1].append(t)
    return t


strL, strH, trem, vio, cel, cb = add(48, 100, 44, rev=85), add(48, 92, 76, rev=90), add(44, 88, 64, rev=85), add(40, 84, 44, rev=80), add(42, 96, 80, rev=75), add(43, 110, 64, rev=60)
horn, tpt, trb, tba, brs, chor = add(60, 108, 54, rev=85), add(56, 92, 76, rev=75), add(57, 98, 70, rev=70), add(58, 104, 64, rev=60), add(61, 92, 60, rev=75), add(52, 100, 64, rev=115)
flt, picc, pizz = add(73, 100, 52, rev=90), add(72, 80, 58, rev=85), add(45, 104, 72, rev=65)
harp, cele, glk, pno, clar, bsn, obo = add(46, 104, 84, rev=90), add(8, 100, 46, rev=100), add(9, 78, 84, rev=95), add(0, 104, 60, rev=85), add(71, 96, 58, rev=70), add(70, 100, 72, rev=65), add(68, 88, 50, rev=80)
timp, taiko, tom, bell, mbox, xyl = add(47, 116, 64, rev=75), add(116, 120, 64, rev=70), add(117, 110, 64, rev=65), add(14, 88, 64, rev=110), add(10, 104, 60, rev=100), add(13, 84, 80, rev=60)
gtr, banjo, wh, fid = add(24, 104, 50, rev=60), add(105, 84, 84, rev=50), add(78, 84, 64, rev=100), add(110, 92, 74, rev=70)
shak, koto, pan_, tin = add(77, 104, 60, rev=110), add(107, 100, 48, rev=85), add(75, 96, 56, rev=100), add(74, 96, 58, rev=85)
mar, syn = add(12, 104, 46, rev=60), add(50, 76, 64, rev=80)
dr = add(0, 108, 64, drum=True, rev=70)
K, SN, SS, CR, TB, CL, WB, RI = 36, 38, 37, 49, 54, 39, 76, 51


class Sec:
    """A stretch of film (a, z: seconds) holding `bars` bars. All positions below are bars in it."""

    def __init__(s, a, z, bars):
        s.a, s.b, s.bars = a, (z - a) / bars, bars
        print(f'{a:7.2f} s  {bars} bars, {240 / s.b:.0f} bpm')

    def t(s, bar):
        return s.a + bar * s.b

    def n(s, tr, bar, d, p, v=80):
        tr.n(s.t(bar), d * s.b, p, v)

    def pad(s, tr, bar, prog, lo=48, v=62, each=1.0, voices=4, leg=1.02):
        for i, c in enumerate(prog):
            for q in chord(c)[:voices]:
                s.n(tr, bar + i * each, each * leg, lo + (q - lo) % 12, v)

    def bass(s, tr, bar, prog, lo=29, v=84, each=1.0, pat=((0, .5, 0), (.5, .5, 0))):
        for i, c in enumerate(prog):
            r = lo + (chord(c)[0] - lo) % 12
            for o, d, iv in pat:
                s.n(tr, bar + (i + o) * each, d * each, r + iv, v)

    def ost(s, tr, bar, prog, lo=58, v=70, fig=(0, 1, 2, 1, 3, 2, 1, 2), each=1.0, acc=16, d=.95):
        m = len(fig)
        for i, c in enumerate(prog):
            q = sorted(lo + (x - lo) % 12 for x in chord(c)[:3])
            q = q + [x + 12 for x in q] + [q[0] + 24]
            for j, f in enumerate(fig):
                if f is not None:
                    s.n(tr, bar + (i + j / m) * each, each / m * d, q[f], v + (acc if j % 4 == 0 else 0))

    def mel(s, tr, bar, seq, v=90, tp=0, d=.96):
        """'D5:3 -:1' lengths in eighths of a bar."""
        t = bar
        for w in seq.split():
            p, l = w.split(':')
            l = float(l) / 8
            if p != '-':
                s.n(tr, t, l * d, note(p) + tp, v + (5 if abs(t * 2 - round(t * 2)) < 1e-6 else 0))
            t += l

    def hits(s, tr, bar, seq, p, v=90, d=.1):
        """'x..x' one sign a sixteenth; X loud."""
        for i, c in enumerate(seq.replace(' ', '')):
            if c != '.':
                s.n(tr, bar + i / 16, d, p, v + (22 if c == 'X' else 0))


TH = ['D5:3 A4:1 D5:2 E5:2', 'Gb5:3 E5:1 D5:4', 'G5:3 Gb5:1 E5:2 D5:2', 'E5:6 A4:2', 'D5:3 A4:1 D5:2 E5:2', 'Gb5:2 A5:4 G5:2', 'Gb5:2 E5:2 D5:2 E5:2', 'D5:8']
TC = ['D', 'Bm', 'G', 'A', 'D', 'Bm', 'G', 'D']


def tc(prog, tp):
    """Chords moved by tp half tones."""
    nm = ['C', 'Db', 'D', 'Eb', 'E', 'F', 'Gb', 'G', 'Ab', 'A', 'Bb', 'B']
    return [nm[(N0[c.replace('m', '').replace('7', '').replace('+', '')] + tp) % 12] + ('m' if 'm' in c else '') + ('7' if c.endswith('7') else '+' if c.endswith('+') else '') for c in prog]


def light(t, tp=0, v=84):
    """A light is given: always the same four notes."""
    for i, p in enumerate(('D5', 'Gb5', 'A5', 'E6')):
        for tr, o, g in ((cele, 0, 1), (glk, 0, .7), (harp, -12, .8)):
            tr.n(t - .30 + .10 * i, 1.3 - .1 * i, note(p) + o + tp, v * g)
    for p in ('D4', 'A4', 'E5'):
        strH.n(t, 1.1, note(p) + tp, v * .62)


def hit(t, root='D', v=112, big=True):
    r = N0[root]
    for tr, p in ((timp, 36 + r if r < 8 else 24 + r), (taiko, 41), (taiko, 48)):
        tr.n(t, .7, p, v)
    if big:
        for tr, lo in ((trb, 46), (tba, 34), (horn, 53), (brs, 58)):
            tr.n(t, .5, lo + (r - lo) % 12, v)
        brs.n(t, .5, 58 + (r + 7 - 58) % 12, v)
        dr.n(t, 1.5, CR, v * .62)


def riser(a, z, lo='D4', hi=14, v0=30, v1=104):
    """Tremolo strings that climb a scale into a moment."""
    p0 = note(lo)
    sc = [0, 2, 4, 5, 7, 9, 11]
    for i in range(hi):
        t = a + (z - a) * i / hi
        v = v0 + (v1 - v0) * (i / hi) ** 1.3
        p = p0 + sc[i % 7] + 12 * (i // 7)
        trem.n(t, (z - a) / hi * 1.1, p, v), strH.n(t, (z - a) / hi * 1.1, p + 12, v * .8)
    k = max(6, int((z - a) * 11))
    for i in range(k):
        timp.n(a + (z - a) * i / k, .12, p0 - 24, v0 * .8 + (v1 - v0) * (i / k) ** 2)


# ================================================================================================ he has landed: wonder (the song's last chord, B flat minor, still hangs in the air)
z_ = at('walk')
s = Sec(cut.HIT / FPS + 1.0, z_, 3)
s.pad(strL, 0, ['Gb+', 'Db', 'Ab'], 46, 50), s.pad(chor, 0, ['Gb', 'Db', 'Ab'], 58, 52), s.bass(cb, 0, ['Gb', 'Db', 'Ab'], 29, 70, pat=((0, 1, 0),))
s.ost(harp, 0, ['Gb', 'Db', 'Ab'], 54, 54, (0, 1, 2, 3, 4, 5, 4, 3)), s.ost(cele, 1, ['Db', 'Ab'], 73, 40, (0, None, 2, None, 4, None, 3, None))
s.mel(horn, 1, 'Db4:3 Ab3:1 Db4:2 Eb4:2 F4:3 Eb4:1 Ab4:4', 82)
timp.n(s.t(2.75), .5, 'Ab2', 70)
# the walk: light feet, a clarinet that looks round
s = Sec(at('walk'), at('flyby'), 3)
p = ['Db', 'Bbm', 'Gb']
s.ost(pizz, 0, p, 49, 66, (0, None, 3, None, 2, None, 3, 1)), s.bass(pizz, 0, p, 36, 78, pat=((0, .2, 0), (.5, .2, 7))), s.pad(strL, 0, p, 53, 40)
s.mel(clar, 0, 'Db5:1 -:1 Ab4:1 Db5:1 Eb5:1 F5:1 -:1 Eb5:1 Db5:1 -:1 F5:1 Ab5:1 Gb5:1 F5:1 Eb5:1 Db5:1 Bb4:2 Db5:2 Eb5:3 -:1', 78)
s.mel(bsn, 0, 'Db3:1 -:1 Ab2:1 -:1 Db3:1 -:1 C3:1 -:1 Bb2:1 -:1 F3:1 -:1 Bb2:1 -:1 Ab2:1 -:1 Gb2:1 -:1 Db3:1 -:1 Gb2:1 Ab2:1 Bb2:1 C3:1', 76)
s.mel(glk, .5, 'Ab5:1 -:7 F6:1 -:7', 50)
# something very large flies over him
s = Sec(at('flyby'), at('door1'), 2)
s.pad(strL, 0, ['Ebm', 'Ab'], 46, 66), s.pad(trem, 0, ['Ebm', 'Ab'], 63, 58), s.pad(horn, 0, ['Ebm', 'Ab'], 51, 84), s.pad(chor, 0, ['Ebm', 'Ab'], 58, 72), s.bass(cb, 0, ['Ebm', 'Ab'], 27, 92, pat=((0, 1, 0),)), s.bass(tba, 0, ['Ebm', 'Ab'], 31, 84, pat=((0, 1, 0),))
timp.n(at('flyby', 54), .9, 'Eb2', 104), taiko.n(at('flyby', 54), .9, 41, 96)
s.mel(flt, 0, 'Bb5:1 C6:1 Db6:1 Eb6:1 Gb6:4 F6:1 Eb6:1 C6:1 Ab5:1 Eb6:4', 72)
# ================================================================================================ the dark gate
s = Sec(at('door1'), at('door2'), 2)
p = ['Db', 'Gb']
s.ost(pizz, 0, p, 49, 70, (0, 2, 3, 2, 4, 3, 2, 3)), s.pad(strL, 0, p, 49, 56), s.bass(cb, 0, p, 29, 80)
s.mel(horn, 0, TH[0] + ' ' + 'Gb5:3 E5:1 A5:4', 88, -13), s.mel(flt, 0, TH[0] + ' ' + 'Gb5:3 E5:1 A5:4', 74, -1)
s = Sec(at('door2'), at('store'), 3)
s.pad(strL, 0, ['Bbm', 'Gb', 'Ab'], 46, 46), s.bass(cel, 0, ['Bbm', 'Gb', 'Ab'], 34, 58, pat=((0, 1, 0),))
s.mel(pno, 0, '-:2 F4:2 Bb4:2 Db5:2  C5:3 Bb4:1 F4:4', 72), s.mel(pno, 0, 'Bb2:8 Gb2:8', 54)
s.ost(harp, 1.9, ['Ab'], 56, 60, (0, 1, 2, 3, 4, 5, 6, 5)), s.mel(tin, 2, 'Ab5:2 Db6:1 Eb6:1 F6:4', 70), s.pad(strH, 2, ['Ab'], 68, 54)
# the hole in the wall: daylight
s = Sec(at('store'), at('leap'), 4)
p = ['Db', 'Ab', 'Bbm', 'Gb']
strL.ramp(s.t(0), s.t(4), 70, 122), chor.ramp(s.t(0), s.t(4), 60, 120)
s.pad(strL, 0, p, 49, 72), s.pad(chor, 0, p, 61, 66), s.bass(cb, 0, p, 29, 80, pat=((0, 1, 0),)), s.ost(harp, 0, p, 56, 60, (0, 1, 2, 3, 4, 5, 4, 3))
s.mel(strH, 0, 'Ab5:4 Db6:4 C6:3 Ab5:1 Eb6:4 F6:4 Db6:4', 78), s.mel(tin, 0, '-:4 Ab5:1 Bb5:1 Db6:2 Eb6:3 F6:1 C6:4', 70)
riser(at('leap') - 1.3, at('leap'), 'Db4', 10), strL.ramp(at('leap'), at('leap') + .1, 110, 110), chor.ramp(at('leap'), at('leap') + .1, 110, 110)
# ================================================================================================ Arcadia: D major, fiddle and whistle, at a gallop
hit(at('leap', 19), 'D')
s = Sec(at('leap'), at('arc2'), 4)
p = ['D', 'G', 'D', 'A']
GAL = (0, None, 2, 3, None, 2, 3, None, 2, 4, 3, 2)
s.ost(fid, 0, p, 62, 62, GAL), s.ost(gtr, 0, p, 50, 76, GAL), s.pad(strL, 0, p, 50, 64), s.bass(cb, 0, p, 28, 88, pat=((0, .4, 0), (.5, .25, 7), (.75, .25, 0)))
s.mel(tin, 0, 'A5:1 D6:2 E6:1 Gb6:3 D6:1 G6:2 Gb6:1 E6:1 D6:4 ' + TH[0].replace('5', '6').replace('4', '5') + ' E6:3 Gb6:1 G6:2 A6:2', 88)
s.mel(vio, 2, TH[0] + ' E5:3 Gb5:1 G5:2 A5:2', 88), s.mel(horn, 2, TH[0] + ' E5:3 Gb5:1 G5:2 A5:2', 84, -12)
for b in range(4):
    s.hits(tom, b, 'X..x..x.X..x..x.', 45, 82), s.hits(dr, b, '....x.......x...', TB, 56), s.hits(taiko, b, 'X.......x.......', 41, 82)
# he jumps, and time stretches
a, z = at('arc2'), at('arc2', 42)
for q in ('D3', 'A3', 'D4', 'E4'):
    strL.n(a, z - a + .1, q, 58)
for q in ('A4', 'B4', 'E5'):
    chor.n(a, z - a + .1, q, 84)
s = Sec(a, z, 1)
s.ost(harp, 0, ['G'], 55, 66, (0, 1, 2, 3, 4, 5, 6, 5)), riser(a + .5, z, 'A3', 8)
hit(z, 'D', 116)
s = Sec(z, at('arc3', 96), 4)
p = ['D', 'G', 'D', 'A']
s.pad(strL, 0, p, 50, 62), s.bass(cb, 0, p, 28, 72, pat=((0, 1, 0),)), s.ost(harp, 1, p[1:], 57, 56, (0, 1, 2, 3, 4, 3, 2, 1))
s.mel(horn, 0, 'A4:2 D5:2 Gb5:4', 92, -12), s.mel(flt, 1, 'G5:3 Gb5:1 E5:2 D5:2 Gb5:4 A5:4 G5:2 Gb5:2 E5:4', 76), s.mel(obo, 2, 'D5:4 D5:4 B4:4 Db5:4', 62)
light(at('arc3', 54), 0)
# ================================================================================================ Baton Factory: E minor, everything is a machine
s = Sec(at('bat1'), at('bat3', 31), 3)
p = ['Em', 'C', 'B7']
s.ost(mar, 0, p, 52, 80, (0, 2, 3, 2, 0, 2, 4, 2, 0, 2, 3, 2, 4, 3, 2, 1)), s.ost(pizz, 0, p, 52, 76, (0, None, 3, None, 2, None, 4, None)), s.bass(cb, 0, p, 28, 100, pat=tuple((i / 8, .1, 0) for i in range(8)))
s.bass(trb, 0, p, 40, 88, pat=((0, .1, 0), (.1875, .1, 0), (.375, .1, 0), (.625, .1, 0), (.8125, .1, 1))), s.pad(trem, 1, p[1:], 64, 60)
s.mel(tpt, 1, 'E5:3 B4:1 E5:2 G5:2 Gb5:2 A5:2 B5:4', 84, 0), s.mel(clar, 0, 'B5:1 -:1 Bb5:1 -:1 B5:1 C6:1 B5:1 -:1', 70)
for b in range(3):
    s.hits(tom, b, 'X..x..X...x.X...', 43, 84), s.hits(dr, b, 'x...X...x...X.x.', SS, 78), s.hits(xyl, b, '..x...x...x..x.x', 88, 62), s.hits(taiko, b, 'X.......X.......', 41, 92)
riser(at('bat3', 8), at('bat3', 31), 'E4', 8)
hit(at('bat3', 31), 'E', 124), bell.n(at('bat3', 31), 2, 'E4', 104)
s = Sec(at('bat3', 31), at('bat2', 25), 2)
s.pad(strL, 0, ['C', 'D'], 48, 58), s.bass(cb, 0, ['C', 'D'], 28, 76, pat=((0, 1, 0),)), s.mel(bsn, 0, 'G3:1 -:1 E3:1 -:1 C3:1 -:1 B2:1 -:1 D3:2 E3:2 Gb3:2 A3:2', 78), s.ost(mar, 1, ['D'], 54, 72, (0, 1, 2, 3, 1, 2, 3, 4))
hit(at('bat2', 25), 'G', 112)
light(at('bat2', 27), 5)
s = Sec(at('bat2', 25), at('race1'), 2)                            # and out of the door, across the hall
p = ['G', 'D']
s.pad(strL, 0, p, 50, 72), s.ost(strH, 0, p, 62, 70, (0, 1, 2, 3, 2, 1, 2, 3)), s.bass(cb, 0, p, 28, 94, pat=tuple((i / 4, .2, 0) for i in range(4))), s.mel(horn, 0, TH[0] + ' Gb5:2 A5:4 G5:2', 96, -7), s.mel(tpt, 1, 'D5:3 A4:1 D5:2 E5:2', 86, 0)
for b in range(2):
    s.hits(tom, b, 'X..x..x.X..x.xxx', 45, 86), s.hits(dr, b, '....X.......X...', SN, 64), s.hits(taiko, b, 'X...x...X...x...', 41, 86)
# ================================================================================================ the desert: A minor, a trumpet, a whistler
s = Sec(at('race1'), at('chick2'), 4)
p = ['Am', 'F', 'C', 'E']
GAL2 = (0, None, 2, 2, 3, None, 2, 2, 0, None, 2, 2, 4, None, 2, 2)
s.ost(gtr, 0, p, 52, 84, GAL2), s.ost(banjo, 1, p[1:], 57, 62, (0, 2, 3, 2, 4, 2, 3, 2)), s.bass(cb, 0, p, 28, 94, pat=((0, .2, 0), (.5, .2, 7))), s.pad(strL, 0, p, 52, 60), s.pad(chor, 0, p, 57, 56)
s.mel(tpt, 0, 'E5:3 A5:1 A5:4 C6:2 B5:1 A5:1 F5:4 G5:3 E5:1 C6:2 B5:1 A5:1 Ab5:6 E5:2', 94), s.mel(wh, 2, 'G5:3 E5:1 C6:2 B5:1 A5:1 Ab5:6 -:2', 78)
for b in range(4):
    s.hits(tom, b, 'X.xxX.xxX.xxX.xx', 47, 76), s.hits(dr, b, '....X.......X...', SN, 56), s.hits(taiko, b, 'X.......X.......', 41, 88), s.hits(dr, b, 'x..x....x..x....', WB, 64)
hit(at('race1', 18), 'A', 108)
s = Sec(at('chick2'), at('chick2', 58), 2)                         # the smallest hen makes up its mind
s.mel(bsn, 0, 'C3:1 -:1 G2:1 -:1 C3:1 -:1 E3:1 -:1 F3:1 -:1 C3:1 -:1 G3:1 -:1 B2:1 -:1', 84), s.ost(pizz, 0, ['C', 'G'], 60, 66, (None, 1, None, 2, None, 1, None, 2)), s.pad(strL, 0, ['C', 'G'], 48, 42), s.mel(picc, .25, 'G5:1 -:1 G5:1 A5:1 G5:1 -:1', 74), xyl.n(at('chick2', 38), .3, 'C6', 88), s.mel(clar, 1.25, 'D5:1 E5:1 F5:1 G5:2 -:1', 74)
s = Sec(at('chick2', 58), at('race2'), 1)
s.pad(strL, 0, ['C'], 48, 60), s.ost(gtr, 0, ['C'], 55, 70, (0, 1, 2, 3, 4, 3, 2, 1)), s.mel(wh, 0, 'E5:2 G5:2 C6:4', 76), s.bass(cb, 0, ['C'], 28, 70, pat=((0, 1, 0),))
light(at('chick2', 82), -2)
# ================================================================================================ Meme Race: E flat, brass, as fast as it goes
s = Sec(at('race2'), at('race2', 84), 3)
p = ['Eb', 'Ab', 'Bb']
s.ost(strH, 0, p, 63, 78, (0, 1, 2, 3, 2, 1, 2, 3, 4, 3, 2, 3, 2, 1, 2, 1)), s.ost(syn, 0, p, 51, 66, (0, 0, 3, 0, 2, 0, 3, 0)), s.bass(cb, 0, p, 27, 104, pat=tuple((i / 8, .1, 0) for i in range(8))), s.pad(strL, 0, p, 51, 62)
s.mel(tpt, 0, 'Bb4:1 Eb5:1 F5:1 G5:2 F5:1 G5:1 Bb5:1 C6:3 Bb5:1 Ab5:2 G5:2 F5:2 G5:1 Ab5:1 Bb5:4', 98), s.mel(horn, 1, 'Eb4:4 C4:4 D4:4 F4:4', 88), s.pad(trb, 1, p[1:], 46, 80)
for b in range(3):
    s.hits(dr, b, 'X...X...X...X...', K, 96), s.hits(dr, b, '....X..x....X.xx', SN, 78), s.hits(tom, b, 'X..x..x...X.x.xx', 47, 84)
hit(at('race2', 26), 'Ab', 118), riser(at('race2', 50), at('race2', 78), 'Bb3', 10), hit(at('race2', 78), 'Eb', 120)
light(at('race2', 79), 1)
s = Sec(at('dash2'), at('army1'), 1)
s.ost(strH, 0, ['Eb'], 63, 76, (0, 1, 2, 3, 2, 1, 2, 3)), s.pad(strL, 0, ['Eb'], 51, 64), s.bass(cb, 0, ['Eb'], 27, 96, pat=tuple((i / 4, .2, 0) for i in range(4))), s.mel(horn, 0, TH[0], 96, -11), s.hits(tom, 0, 'X..x..x.X.xxXxXx', 45, 92), s.hits(taiko, 0, 'X...X...X...X...', 41, 92)
# ================================================================================================ War City: C minor, snare drums
s = Sec(at('army1'), at('army2', 20), 2)
p = ['Cm', 'Ab']
s.pad(strL, 0, p, 48, 76), s.ost(trem, 0, p, 60, 72, (0, 0, 1, 0, 2, 0, 1, 0)), s.bass(cb, 0, p, 24, 108, pat=tuple((i / 8, .1, 0) for i in range(8))), s.bass(tba, 0, p, 32, 96, pat=((0, .2, 0), (.375, .2, 0), (.75, .2, 3)))
s.mel(horn, 0, 'G4:3 C5:1 C5:2 D5:2 Eb5:3 D5:1 C5:4', 100, -12), s.mel(tpt, 0, 'G4:3 C5:1 C5:2 D5:2 Eb5:3 D5:1 C5:4', 88), s.pad(chor, 0, p, 60, 70)
for b in range(2):
    s.hits(dr, b, 'X.xxX.xxX.xxXxxx', SN, 70), s.hits(taiko, b, 'X..X..X.X..X..X.', 41, 96), s.hits(tom, b, 'x...x.x.x...x.x.', 41, 84)
a, z = at('army2', 20), at('army2', 38)                            # the shell hangs in the air
for q in ('C3', 'G3', 'D4'):
    strL.n(a, z - a + .05, q, 70)
trem.n(a, z - a, 'C6', 76), trem.n(a, z - a, 'B5', 70), chor.n(a, z - a, 'G4', 80), chor.n(a, z - a, 'Ab4', 74), riser(a, z, 'C4', 8, 40, 116)
hit(z, 'C', 127), xyl.n(z, .4, 'C7', 110)
a, z = z, at('army2', 58)
for i, q in enumerate(('C5', 'Eb5', 'G5', 'C6', 'D6', 'Eb6', 'G6', 'C7')):
    picc.n(a + (z - a) * i / 8, .14, q, 84), strH.n(a + (z - a) * i / 8, .14, q, 88)
strL.n(a, z - a + .05, 'C4', 70), strL.n(a, z - a + .05, 'G4', 70)
hit(z, 'Ab', 122)
s = Sec(z, at('hop'), 1)
s.pad(strL, 0, ['Ab'], 48, 74), s.pad(horn, 0, ['Ab'], 53, 82, voices=3), s.mel(tpt, 0, 'Eb5:3 Bb4:1 Eb5:2 F5:2', 96), s.hits(dr, 0, 'X..xX.x.X..xX...', SN, 62), s.bass(cb, 0, ['Ab'], 30, 86, pat=((0, .5, 0), (.5, .5, 0)))
light(at('army2', 97), 1)
# ================================================================================================ Skyhop: every jump one step up
s = Sec(at('hop'), at('hop', 88.8), 3)
p = ['F', 'G', 'A']
s.pad(strL, 0, p, 53, 54), s.ost(mbox, 0, p, 65, 84, (0, 1, 2, 4, 3, 2, 1, 2)), s.ost(pizz, 0, p, 53, 80, (0, None, 2, None, 3, None, 2, None)), s.bass(pizz, 0, p, 36, 92, pat=((0, .2, 0), (.5, .2, 7)))
s.mel(flt, 0, 'C6:1 F6:1 G6:1 A6:2 G6:1 F6:1 A6:1 D6:1 G6:1 A6:1 B6:2 A6:1 G6:1 B6:1 E6:1 A6:1 B6:1 Db7:2 E7:3', 80, -12)
for i in range(12):
    q = [0, 2, 4, 6, 7, 9, 11, 12, 14, 16, 18, 19][i]
    t = at('hop', 7.4 * i + 1.4)
    glk.n(t, .4, 77 + q, 78), xyl.n(t, .2, 65 + q, 78), tom.n(t, .1, 50, 74), dr.n(t, .2, TB, 50)
s = Sec(at('hop2'), at('dash3'), 2)
p = ['D', 'G']
s.pad(strL, 0, p, 50, 68), s.pad(strH, 0, p, 69, 54), s.ost(harp, 0, p, 57, 62, (0, 1, 2, 3, 4, 3, 2, 1)), s.bass(cb, 0, p, 26, 70, pat=((0, 1, 0),)), s.mel(obo, 0, 'A5:3 Gb5:1 E5:2 D5:2 G5:3 A5:1 B5:4', 80), s.mel(mbox, .5, '-:2 D6:1 A6:1 B5:1 D6:1 G6:2', 70)
xyl.n(at('hop2', 22), .3, 'A5', 92)
light(at('hop2', 66), 0)
s = Sec(at('dash3'), at('sam1'), 1)
s.ost(strH, 0, ['G'], 62, 76, (0, 1, 2, 3, 2, 1, 2, 3)), s.pad(strL, 0, ['G'], 50, 64), s.bass(cb, 0, ['G'], 27, 96, pat=tuple((i / 4, .2, 0) for i in range(4))), s.mel(horn, 0, TH[0], 96, -7), s.hits(tom, 0, 'X..x..x.X..x....', 45, 88), s.hits(taiko, 0, 'X...X...X.......', 41, 88)
# ================================================================================================ A Hundred Blades: air, one drum, a wooden flute
taiko.n(at('sam1'), 2, 36, 118), taiko.n(at('sam1', 30), 1, 36, 84), taiko.n(at('sam1', 36), 1, 36, 64)
s = Sec(at('sam1'), at('sam3'), 2)
for q in ('D3', 'A3', 'Eb4'):
    strL.n(s.t(0), 2 * s.b + .1, q, 46)
cb.n(s.t(0), 2 * s.b + .1, 'D2', 74), chor.n(s.t(0), 2 * s.b, 'A4', 44)
s.mel(shak, 0, '-:1 A5:4 Bb5:1 A5:2 G5:1 Eb5:1 D5:6', 98), s.mel(koto, .5, 'D4:1 Eb4:1 A4:2 Bb4:1 A4:1 -:2 D5:1 Bb4:1 A4:1 Eb4:1 D4:2', 80)
for i, f in enumerate((8, 14, 18, 21, 23.5, 25.5, 27.5, 29, 30.5, 32, 33.5, 35)):           # the blade comes out: wood blocks, faster and faster
    dr.n(at('sam2', f), .1, WB + 1, 44 + 5 * i)
a, z = at('sam3'), at('sam3', 24)
strL.n(a, z - a + 2.4, 'D3', 52), strH.n(a, z - a + 2.4, 'A5', 48), trem.n(a, z - a, 'Eb5', 66), trem.n(a, z - a, 'D5', 62)
taiko.n(z, 2.5, 36, 127), taiko.n(z, 2.5, 41, 120), koto.n(z, 2, 'D3', 118), shak.n(z + .12, 1.8, 'D6', 104), dr.n(z, 2, CR, 50)
s = Sec(at('sam3', 52), at('temple1'), 1.5)
s.pad(strL, 0, ['Bb'], 46, 52), s.pad(strL, .75, ['D'], 50, 56, .75), s.mel(koto, 0, 'F4:1 Bb4:1 C5:1 D5:1 F5:2', 82), s.mel(shak, .5, 'F5:2 A5:4', 84), cb.n(s.t(0), .75 * s.b, 'Bb1', 62), cb.n(s.t(.75), .75 * s.b, 'D2', 64)
light(at('sam3', 104), 0)
# ================================================================================================ Temple Rush: G minor, skins and stone
s = Sec(at('temple1'), at('temple2', 20), 4)
p = ['Gm', 'Gm', 'Eb', 'D']
s.ost(cel, 0, p, 43, 96, (0, 0, 2, 0, 1, 0, 2, 0)), s.ost(strL, 0, p, 55, 78, (0, 0, 2, 0, 1, 0, 2, 0)), s.bass(cb, 0, p, 28, 106, pat=tuple((i / 8, .1, 0) for i in range(8))), s.pad(trem, 2, p[2:], 67, 72), s.pad(chor, 1, p[1:], 58, 74)
s.mel(pan_, 0, 'D5:1 G5:1 -:1 Bb5:1 A5:1 G5:1 -:2', 92), s.mel(horn, 1, 'G4:3 D4:1 G4:2 A4:2 Bb4:3 A4:1 G4:4 A4:2 C5:2 D5:4', 100), s.mel(trb, 2, 'Eb3:4 G3:4 D3:4 Gb3:4', 98)
for b in range(4):
    s.hits(tom, b, 'X.xX.x.xX.xX.xxx', 43, 88), s.hits(dr, b, '..x..x....x..x.x', 64, 84), s.hits(dr, b, 'x..x..x.x..x..x.', WB, 62), s.hits(taiko, b, 'X.....X.X.......', 38, 104)
riser(at('temple2', 2), at('temple2', 20), 'D4', 7)
hit(at('temple2', 20), 'G', 127)
a = at('temple2', 20)
for q, v in (('G2', 76), ('D3', 70), ('G3', 66)):
    cel.n(a, 1.25, q, v)
for i in range(12):
    timp.n(a + .1 + i * .09, .1, 'G2', 84 - 5 * i)
s = Sec(at('temple2', 50), at('ember1'), 1)
s.pad(strL, 0, ['G'], 50, 66), s.ost(harp, 0, ['G'], 55, 64, (0, 1, 2, 3, 4, 3, 2, 1)), s.mel(pan_, 0, 'B4:1 D5:1 G5:2 B5:4', 86), cb.n(s.t(0), s.b, 'G1', 70)
light(at('temple2', 86), 5)
# ================================================================================================ Arena of Embers: F minor, choir, everything low
s = Sec(at('ember1'), at('ember2'), 2)
p = ['Fm', 'Db']
s.pad(chor, 0, p, 53, 100), s.pad(chor, 0, p, 65, 86), s.pad(strL, 0, p, 41, 84), s.ost(trem, 0, p, 65, 78, (0, 1, 2, 1, 0, 1, 2, 1)), s.pad(trb, 0, p, 41, 98), s.bass(tba, 0, p, 29, 108, pat=((0, .45, 0), (.5, .45, 0))), s.bass(cb, 0, p, 28, 108, pat=tuple((i / 8, .1, 0) for i in range(8)))
s.mel(horn, 0, 'C5:3 F4:1 Ab4:2 G4:2 F4:3 Eb4:1 Db4:4', 108)
for f in (14, 36, 58, 78):
    timp.n(at('ember1', f), .8, 'F2', 122), taiko.n(at('ember1', f), .9, 36, 124), taiko.n(at('ember1', f), .9, 43, 112), bell.n(at('ember1', f), 1.5, 'F3', 70)
a, z = at('ember2'), at('ember2', 34)
for q in ('C3', 'G3', 'Db4'):
    trem.n(a, z - a + .05, q, 74)
strL.n(a, z - a + .05, 'C3', 66), cb.n(a, z - a, 'C2', 88)
for i, f in enumerate((3, 12, 20, 29)):
    bsn.n(at('ember2', f), .25, 43 + 2 * i, 92), cel.n(at('ember2', f), .25, 48 + 2 * i, 96), clar.n(at('ember2', f) + .18, .16, 67 + i, 78)
hit(z, 'C', 114), xyl.n(z, .4, 'G6', 104)
for i, q in enumerate(('G6', 'E6', 'C6', 'G5', 'E5', 'C5', 'G4', 'E4')):
    harp.n(z + .1 + i * .07, .3, q, 76), clar.n(z + .1 + i * .07, .1, q, 56)
s = Sec(at('ember2', 52), at('door3'), 1.5)
s.pad(strL, 0, ['F'], 48, 70), s.pad(strL, .75, ['C'], 48, 70, .75), s.mel(tba, 0, 'F3:3 C3:1 F3:2 G3:2 A3:4', 100), s.mel(horn, .25, 'A4:2 C5:4', 78, -12), cb.n(s.t(0), s.b * .75, 'F1', 78), cb.n(s.t(.75), s.b * .75, 'C2', 74), s.hits(pizz, 0, 'x...x...x...x...x...x...', 65, 70)
light(at('ember2', 104), 3)
# ================================================================================================ home: nine lamps
s = Sec(at('door3'), at('alone'), 3)
p = ['Db', 'Gb', 'Ab7']
strL.ramp(s.t(0), s.t(2.4), 70, 118), s.pad(strL, 0, p, 49, 66), s.pad(strH, 1, p[1:], 68, 54), s.pad(chor, 1, p[1:], 61, 56), s.bass(cb, 0, p, 29, 76, pat=((0, 1, 0),))
for i, q in enumerate(('Db5', 'F5', 'Ab5', 'Bb5', 'Db6', 'Eb6', 'F6', 'Ab6', 'Bb6')):
    t = at('door3', 8 + 6.5 * i + 13)
    for tr, g, o in ((cele, 92, 0), (glk, 76, 0), (harp, 84, -12), (bell, 46, -12)):
        tr.n(t, 1.2, note(q) + o, g)
strL.ramp(s.t(2.45), s.t(3), 118, 40)
# he sits down
strL.ramp(at('alone'), at('alone') + .05, 84, 84)
s = Sec(at('alone'), at('alone', 72), 2)
s.mel(pno, 0, 'Bb4:3 F4:1 Bb4:2 C5:2 Db5:3 C5:1 Bb4:4', 70), s.mel(pno, 0, 'Bb2:2 F3:2 Db4:4 Gb2:2 Db3:2 Bb3:4', 52), s.pad(strL, 0, ['Bbm', 'Gb'], 46, 38), s.mel(cel, 1, 'F3:4 Gb3:4', 62)
s = Sec(at('alone', 72), at('lineup'), 1)
s.pad(strL, 0, ['Ab+'], 51, 74), s.pad(chor, 0, ['Ab'], 60, 76), riser(at('alone', 80), at('lineup'), 'Ab3', 9)
# they all come
hit(at('lineup', 1), 'Db', 116)
s = Sec(at('lineup'), at('relay'), 3)
p = ['Db', 'Ab', 'Bbm']
s.pad(strL, 0, p, 49, 84), s.pad(chor, 0, p, 61, 80), s.ost(strH, 0, p, 61, 74, (0, 1, 2, 3, 4, 3, 2, 1)), s.bass(cb, 0, p, 29, 100, pat=((0, .5, 0), (.5, .5, 0))), s.pad(trb, 0, p, 49, 84, voices=3), s.bass(tba, 0, p, 29, 92, pat=((0, 1, 0),))
s.mel(horn, 0, TH[0] + ' E5:3 D5:1 A5:4 ' + 'B4:2 D5:2 Gb5:4', 110, -13), s.mel(tpt, 0, TH[0] + ' E5:3 D5:1 A5:4 ' + 'B4:2 D5:2 Gb5:4', 92, -1)
for b in range(3):
    s.hits(tom, b, 'X..x..x.X..x.xxx', 45, 88), s.hits(taiko, b, 'X...x...X...x...', 41, 96), s.hits(dr, b, '....X.......X...', SN, 62)
for i, f in enumerate((0, 5, 10, 15, 22, 28, 33)):
    glk.n(at('lineup', f + 3), .8, 73 + [0, 4, 7, 12, 16, 19, 24][i], 78)
# every one of them gives; the big lamp
s = Sec(at('relay'), at('relay', 66), 2)
p = ['Gb', 'Ab7']
for tr in (strL, strH, chor, brs, horn):
    tr.ramp(s.t(0), s.t(2), 70, 126)
s.pad(strL, 0, p, 46, 88), s.ost(strH, 0, p, 61, 84, (0, 1, 2, 3, 1, 2, 3, 4, 2, 3, 4, 5, 3, 4, 5, 6)), s.pad(chor, 0, p, 61, 92), s.pad(horn, 0, p, 53, 90, voices=3), s.pad(brs, 1, p[1:], 58, 84), s.bass(cb, 0, p, 29, 100, pat=tuple((i / 8, .12, 0) for i in range(8))), s.ost(harp, 0, p, 54, 84, (0, 1, 2, 3, 4, 5, 6, 5))
riser(at('relay', 24), at('relay', 66), 'Ab3', 14, 40, 120)
for tr in (strL, strH, chor, brs, horn):
    tr.ramp(at('relay', 66), at('relay', 66) + .05, 112, 112)
hit(at('relay', 66), 'Db', 127), bell.n(at('relay', 66), 3, 'Db4', 110), light(at('relay', 69), -1, 104)
s = Sec(at('relay', 66), at('home', 2), 4)                            # the whole theme once more, everybody
p = ['Db', 'Bbm', 'Gb', 'Ab']
s.pad(strL, 0, p, 49, 90), s.pad(chor, 0, p, 61, 92), s.ost(strH, 0, p, 61, 76, (0, 1, 2, 3, 4, 3, 2, 1)), s.pad(trb, 0, p, 49, 92, voices=3), s.bass(tba, 0, p, 29, 100, pat=((0, 1, 0),)), s.bass(cb, 0, p, 29, 106, pat=((0, .5, 0), (.5, .5, 0))), s.ost(harp, 0, p, 54, 74, (0, 1, 2, 3, 4, 5, 4, 3))
s.mel(horn, 0, ' '.join(TH[:3]) + ' E5:4 A5:4', 116, -13), s.mel(tpt, 0, ' '.join(TH[:3]) + ' E5:4 A5:4', 104, -1), s.mel(vio, 0, ' '.join(TH[:3]) + ' E5:4 A5:4', 100, 11)
for b in range(4):
    s.hits(tom, b, 'X..x..x.X..x..xx', 45, 88), s.hits(taiko, b, 'X...x...X...x...', 41, 100), s.hits(timp, b, 'X.......x...x...', 49 if b != 1 else 46, 92)
    s.n(dr, b, 1, CR, 60 if b in (0, 2) else 40)
# the room again: one last time, very small
t = at('home')
for q, v in (('Db3', 58), ('Ab3', 54), ('Db4', 54), ('F4', 50), ('Ab4', 46)):
    strL.n(t, 3.6, q, v)
strL.ramp(t, t + .05, 112, 92), strL.ramp(t + 1.0, t + 3.6, 92, 20)
s = Sec(at('home', 10), at('home', 170), 4)
s.mel(mbox, 0, 'Db5:3 Ab4:1 Db5:2 Eb5:2 F5:3 Eb5:1 Db5:4 Gb5:2 F5:2 Eb5:2 Ab4:2', 86), s.mel(pno, 0, 'Db3:2 Ab3:2 F4:4 Bb2:2 F3:2 Db4:4 Gb2:2 Db3:2 Ab2:2 Eb3:2', 58), s.mel(mbox, 3, 'Db5:1 F5:1 Ab5:1 Eb6:5', 84), s.mel(pno, 3, 'Db2:8', 62), s.mel(pno, 3, 'Ab3:8', 48), s.mel(cele, 3.5, 'Db6:1 Ab6:3', 52)

if __name__ == '__main__':
    out, parts = sys.argv[1], []
    PS = []
    for i, f in enumerate(FILES):
        m = mido.MidiFile(ticks_per_beat=TPS // 2)
        t = mido.MidiTrack()
        t.append(mido.MetaMessage('set_tempo', tempo=500000))
        m.tracks.append(t)
        m.tracks += [q.track() for q in f]
        m.save(f'{out}.{i}.mid')
        PS.append(subprocess.Popen(['fluidsynth', '-ni', '-q', '-g', '.35', '-r', '48000', '-R', '1', '-C', '0', '-o', 'synth.polyphony=1024', '-o', 'synth.reverb.room-size=.78', '-o', 'synth.reverb.level=.75', '-o', 'synth.reverb.width=60', '-O', 'float', '-T', 'wav', '-F', f'{out}.{i}.wav', '/usr/share/sounds/sf2/FluidR3_GM.sf2', f'{out}.{i}.mid']))
        parts.append(f'{out}.{i}.wav')
    for q in PS:
        q.wait()
    import numpy as np
    import soundfile as sf
    X = [sf.read(p)[0] for p in parts]
    n = max(map(len, X))
    y = sum(np.pad(x, ((0, n - len(x)), (0, 0))) for x in X)
    sf.write(out, y, 48000, subtype='FLOAT')
    for p in parts:
        os.remove(p)
        os.remove(p[:-4] + '.mid')
    print('score', round(len(y) / 48000, 1), 's, peak', round(float(np.abs(y).max()), 3), ', instruments', sum(map(len, FILES)))
    q = [10 * np.log10((y[int(t * 48000):int((t + 1) * 48000)] ** 2).mean() + 1e-9) for t in range(int(cut.HIT / FPS), int(cut.TOTAL / FPS))]
    print(' '.join(f'{a:.0f}' for a in q))
