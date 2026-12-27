"""python3 escore.py OUT.wav : the episode's orchestral score. Written as MIDI on the film's bar grid (Bb minor, the song's own chord loop, so both can sound together),
played by fluidsynth with the free FluidR3 GM bank. b(...) times are film bars from core."""
import os
import subprocess
import sys

import mido

import core
import cut
core.load()
NEW = [False]                                               # False: bars below are the first cut's (cut.M moves them); True: bars of the film as it is
BAR = core.BAR
TPB = 480                                                     # ticks a beat, 4 beats a bar
N0 = dict(C=0, Db=1, D=2, Eb=3, E=4, F=5, Gb=6, G=7, Ab=8, A=9, Bb=10, B=11)
LOOP = ['Bbm', 'Gb', 'Gb', 'Gb', 'Ebm', 'F', 'F', 'F']          # the song: half bars
DAWN = ['Db', 'Db', 'Ab', 'Ab', 'Bbm', 'Bbm', 'Gb', 'Gb']
HOPE = ['Gb', 'Gb', 'Ab', 'Ab', 'Bbm', 'Bbm', 'Db', 'Ab']
T = {}


def note(s):
    p = s.rstrip('0123456789')
    return N0[p] + 12 * (int(s[len(p):]) + 1)


def chord(c):
    m = c.endswith('m')
    r = N0[c[:-1] if m else c]
    return r, r + (3 if m else 4), r + 7


class Tr:
    """One instrument on its own channel."""
    ch = 0

    def __init__(s, prog, vol=100, pan=64, drum=False, rev=60):
        s.c = 9 if drum else Tr.ch
        if not drum:
            Tr.ch += 1
            if Tr.ch == 9:
                Tr.ch += 1
        s.ev, s.prog, s.vol, s.pan, s.rev = [], prog, vol, pan, rev

    def n(s, bar, dur, p, v=80):
        """bar, dur in film bars; p a name or midi number."""
        p = note(p) if isinstance(p, str) else p
        bar = bar if NEW[0] else cut.M(bar)
        a, z = int(bar * 4 * TPB), int((bar + dur) * 4 * TPB) - 4
        s.ev += [(a, 1, mido.Message('note_on', channel=s.c, note=p, velocity=int(max(1, min(127, v))))), (max(a + 20, z), 0, mido.Message('note_off', channel=s.c, note=p))]

    def cc(s, bar, val, num=11):
        bar = bar if NEW[0] else cut.M(bar)
        s.ev.append((int(bar * 4 * TPB), 0, mido.Message('control_change', channel=s.c, control=num, value=int(val))))

    def ramp(s, a, z, v0, v1, k=16):
        for i in range(k + 1):
            s.cc(a + (z - a) * i / k, v0 + (v1 - v0) * i / k)

    def track(s):
        t = mido.MidiTrack()
        for m in (mido.Message('program_change', channel=s.c, program=s.prog), mido.Message('control_change', channel=s.c, control=7, value=s.vol), mido.Message('control_change', channel=s.c, control=10, value=s.pan), mido.Message('control_change', channel=s.c, control=91, value=s.rev)):
            t.append(m)
        last = 0
        for a, _, m in sorted(s.ev, key=lambda e: (e[0], e[1])):
            t.append(m.copy(time=a - last))
            last = a
        return t


class Song:
    """16 channels a file; more instruments go to a second file."""

    def __init__(s):
        s.files = [[]]

    def add(s, *a, **k):
        if Tr.ch > 15:
            Tr.ch = 0
            s.files.append([])
        t = Tr(*a, **k)
        s.files[-1].append(t)
        return t


S = Song()
strL, strT, vio, cel = S.add(48, 96, 50, rev=80), S.add(44, 84, 70, rev=80), S.add(48, 100, 40, rev=80), S.add(42, 92, 78, rev=70)
brs, horn, tba, trb = S.add(61, 92, 58, rev=70), S.add(60, 100, 74, rev=80), S.add(58, 104, 66, rev=60), S.add(57, 92, 60, rev=60)
chr_, stac = S.add(52, 96, 64, rev=110), S.add(48, 96, 60, rev=50)
timp, taiko = S.add(47, 110, 64, rev=70), S.add(116, 116, 64, rev=60)
pno, harp, koto = S.add(0, 100, 60, rev=80), S.add(46, 92, 80, rev=80), S.add(107, 92, 46, rev=70)
shak, flt, glock = S.add(77, 92, 72, rev=100), S.add(73, 92, 56, rev=90), S.add(9, 72, 84, rev=90)
cb, pizz, bell_, oh = S.add(43, 108, 64, rev=60), S.add(45, 92, 70, rev=60), S.add(14, 88, 64, rev=110), S.add(55, 84, 64, rev=60)
dr = S.add(48, 100, 64, drum=True, rev=60)


def pad(tr, a, bars, prog, lo=48, v=62, half=.5, voices=3):
    """Held chords, smooth voice leading round `lo`."""
    k = 0
    while k < bars / half - 1e-6:
        c = prog[k % len(prog)]
        j = 1
        while (k + j) < bars / half - 1e-6 and prog[(k + j) % len(prog)] == c and (k + j) % len(prog):
            j += 1
        for q in chord(c)[:voices]:
            p = lo + (q - lo) % 12
            tr.n(a + k * half, min(j * half, bars - k * half), p, v)
        k += j


def bass(tr, a, bars, prog, lo=34, v=80, half=.5, pat=(0,)):
    for k in range(int(round(bars / half))):
        r = lo + (chord(prog[k % len(prog)])[0] - lo) % 12
        for i, o in enumerate(pat):
            tr.n(a + (k + i / len(pat)) * half, half / len(pat), r + o, v)


def ost(tr, a, bars, prog, lo=58, v=74, fig=(0, 1, 2, 1, 0, 1, 2, 1), half=.5, acc=14):
    """A running figure in sixteenths over the chords (8 a half bar)."""
    m = len(fig)
    for k in range(int(round(bars / half))):
        q = chord(prog[k % len(prog)])
        n = sorted(lo + (x - lo) % 12 for x in q) + [lo + (q[0] - lo) % 12 + 12]
        for i, f in enumerate(fig):
            tr.n(a + (k + i / m) * half, half / m * .92, n[f] if f < 4 else n[f - 4] + 12, v + (acc if i % 4 == 0 else 0))


def mel(tr, a, seq, v=90, tp=0):
    """'Bb4:2 C5:1 -:1' : lengths in eighths."""
    t = a
    for w in seq.split():
        p, d = w.split(':')
        d = float(d) / 8
        if p != '-':
            tr.n(t, d, note(p) + tp, v)
        t += d
    return t


def drumz(a, bars, pat, v=100):
    """taiko pattern, 16 steps a bar: X loud, x soft."""
    for k in range(int(bars * 16 + .5)):
        c = pat[k % len(pat)]
        if c in 'Xx':
            taiko.n(a + k / 16, .1, 'C3' if c == 'x' else 'F2', v if c == 'X' else v * .62)


def roll(tr, a, bars, p, v0, v1, sub=32):
    n = int(bars * sub)
    for i in range(n):
        tr.n(a + i / sub, 1 / sub, p, v0 + (v1 - v0) * i / n)


def cym(a, v=100):
    """One orchestral crash on a big moment. No rides, hats or cymbal rolls anywhere: they hiss over the music (user, third cut)."""
    dr.n(a, 1, 49, v * .72)


def swell(a, bars, v=90):
    """A rise into the bar line: timpani on the dominant and tremolo strings, no cymbals."""
    roll(timp, a, bars, 'F2', 14, v * .92, 24)
    for p, q in (('F4', .55), ('C5', .45), ('F5', .5)):
        for i in range(4):
            strT.n(a + bars * i / 4, bars / 4, p, v * q * (.35 + .65 * i / 3))


# the bed: soft strings and a low held note under everything, so the music never has a hole in it
bedS, bedL = S.add(49, 100, 64, rev=100), S.add(43, 96, 64, rev=80)


def bed(a, bars, prog, v=56, half=.5, lo=50):
    pad(bedS, a, bars, prog, lo, v, half)
    bass(bedL, a, bars, prog, 34, v + 6, half)


# the tune: "hold"  (8 bars of eighths, over LOOP / HOPE / DAWN)
TUNE = 'F4:2 Bb4:2 C5:2 Db5:2  Db5:3 C5:1 Bb4:4  Gb4:2 Bb4:2 Eb5:2 Db5:2  C5:6 -:2'
TUNE2 = 'F4:2 Bb4:2 C5:2 Db5:2  F5:3 Eb5:1 Db5:4  Eb5:2 Db5:2 C5:2 Bb4:2  A4:2 C5:2 F5:4'
MAJ = 'Ab4:2 Db5:2 Eb5:2 F5:2  Eb5:3 C5:1 Ab4:4  Db5:2 C5:2 Bb4:2 F5:2  Gb5:3 F5:1 Eb5:2 Db5:2'
MAJ_END = 'Ab4:2 Db5:2 Eb5:2 F5:2  Ab5:3 F5:1 Eb5:4  Db5:16'
B = {n: cut.W(core.SHOTS[n].b0) for n in core.ORDER}            # first-cut bar of a shot (None: a shot of the second cut)
NB = {n: core.SHOTS[n].b0 for n in core.ORDER}
NF = lambda s, f: NB[s] + f / 24 / BAR
F = lambda s, f: B[s] + f / 24 / BAR                             # film bar of a frame in a shot

# ---------------------------------------------------------------- A: night, the stall
HUSH = ['Gb', 'Gb', 'Ab', 'Ab', 'Bbm', 'Bbm', 'Bbm', 'Bbm']
pad(strL, 0, 12, HUSH, 54, 40)
strL.ramp(0, 1.5, 20, 100)
bass(cel, .0, 12, HUSH, 42, 44, 1)
for k in range(24):                                          # harp / koto, sparse eighths
    q = chord(HUSH[k % 8])
    n = [54 + (x - 54) % 12 for x in q]
    n = sorted(n) + [sorted(n)[0] + 12]
    if k < 18:
        for i, f in enumerate((0, 2, 3, 2) if k % 2 == 0 else (1, 2, 3, 1)):
            (koto if 3.5 <= k / 2 < 9.25 else harp).n(k / 2 + i / 8, .3, n[f] + (12 if i == 2 else 0), 58 - 8 * (i % 2))
mel(shak, .5, '-:4 F5:3 Eb5:1 Db5:6 -:2 C5:2 Db5:2 Bb4:6', 62)
mel(pno, 5.25, 'Bb4:2 C5:2 Db5:4 -:2 C5:2 Bb4:2 F4:6', 52)
mel(pno, 7.5, 'Gb4:2 Bb4:2 Db5:4 C5:2 Ab4:2 Bb4:8', 50)
for k in range(11):                                          # Apu: pizzicato and bells
    q = chord(['Db', 'Ab', 'Gb', 'Ab'][k // 1 % 4])
    pizz.n(9.25 + k / 4, .1, 48 + q[0] % 12, 74)
    pizz.n(9.25 + k / 4 + .125, .1, 60 + q[1 + k % 2] % 12, 62)
mel(glock, 9.25, 'F5:1 Ab5:1 Db6:2 C6:1 Ab5:1 Db6:2 Eb6:2 Db6:1 Ab5:1 F6:4 -:2', 66)
mel(flt, 10.5, 'Ab4:1 Db5:1 F5:2 Eb5:1 Db5:1 Ab5:4', 70)
# the thing under the city
strT.ramp(12, 14, 30, 90)
for p, v in (('Bb2', 60), ('E3', 50)):
    strT.n(12.1, 2.9, p, v)
roll(timp, 13, 1, 'Bb1', 14, 64)
for k, a in enumerate((12.1, 12.6, 13.1, 13.6)):
    taiko.n(a, .3, 'F2', 56 + 10 * k)
WH = [('Bb1', 'F2', 'Bb2', 'Db3'), ('A1', 'F2', 'C3', 'Eb3'), ('Gb1', 'Db2', 'Bb2', 'Db3'), ('E1', 'E2', 'Bb2', 'Db3')]   # the Whale: low brass, falling
WHM = 'Bb2:4 Db3:2 C3:2 E3:6 Eb3:2'


def whale(a, bars, v=88, per=1.0, ch=True):
    k = 0
    while k * per < bars - 1e-6:
        d = min(per, bars - k * per)
        for i, p in enumerate(WH[k % 4]):
            (tba if i < 2 else trb).n(a + k * per, d * .96, p, v)
            cb.n(a + k * per, d, WH[k % 4][0], v) if i == 0 else None
            if ch and i > 1:
                chr_.n(a + k * per, d, note(p) + 12, v * .8)
        k += 1


pad(strT, 14, 1.25, ['Bbm', 'Bbm', 'E'], 58, 60)
whale(15.25, 2.5, 92, .625)
roll(timp, 16.75, 1, 'Bb1', 40, 118)
drumz(15.25, 2.5, 'X...x...X...x.x.', 104)
cym(15.25, 100)
strT.n(17.75, .75, 'B4', 70), strT.n(17.75, .75, 'C5', 70)                                  # the eye
glock.n(F('a13', 14), .5, 'B6', 70)
whale(18.6, 1.1, 116, 1.1)
drumz(18.6, .3, 'X...', 124)
ost(stac, 19.75, 1.5, ['Bbm', 'E', 'Bbm'], 58, 84, (0, 2, 1, 2, 0, 2, 1, 2))
whale(19.75, 1.5, 104, .75)
drumz(19.75, 2.25, 'X.xxX.xxX.xxX.xX', 104)
roll(timp, 21.0, 1, 'Bb1', 40, 122)
swell(21.0, 1, 120)
for p in ('Bb4', 'E5', 'A5'):
    strT.n(21.25, .72, p, 92)

# ---------------------------------------------------------------- B: Paper Hands (over the song's beat)
b0 = B['b01']
drumz(b0, 14.75, 'X..xX..xX.x.X.xx', 92)
ost(stac, b0, 4, LOOP, 58, 78)
bass(tba, b0, 14.75, LOOP, 34, 78, .5, (0, 0))
for k in range(4):                                            # horde: brass stabs, minor second
    horn.n(b0 + k * .75, .3, 'Bb3', 96), horn.n(b0 + k * .75, .3, 'Db4', 92), trb.n(b0 + k * .75 + .375, .2, 'F3', 90)
mel(vio, 32.0, 'F5:2 Eb5:2 Db5:4 C5:2', 76)
strT.n(33.25, .5, 'F4', 60), strT.n(33.25, .5, 'Bb4', 70)
bt = F('b05', 15)
for p in ('Bb3', 'D4', 'F4', 'Bb4'):                          # Bonk: major!
    brs.n(bt, .5, p, 118)
cym(bt, 118)
a = B['b07']
ost(stac, a, 2.25, LOOP[4:] + LOOP[:4], 58, 84, (0, 2, 3, 2, 1, 2, 3, 2))
mel(brs, a, 'Bb3:1 Bb3:1 -:1 Bb3:1 Db4:2 C4:2 Bb3:1 -:1 F4:4 Eb4:2 Db4:2', 98)
strT.n(38.0, .75, 'Bb5', 60)                                    # Swordcat: held breath, blade, koto run
mel(koto, 38.0, 'Bb4:.5 C5:.5 Db5:.5 F5:.5 Gb5:.5 F5:.5 Db5:.5 C5:.5 Bb4:2', 96)
mel(shak, 38.75, 'F5:3 Gb5:1 F5:4', 84)
a = 40.0
ost(stac, a, 4.5, LOOP, 58, 88, (0, 1, 2, 3, 2, 1, 2, 3))
mel(horn, a, TUNE, 104)
mel(brs, a + 2, 'Eb4:2 Db4:2 C4:2 Bb3:2 A3:4 C4:4', 90)
cym(42.5, 100), cym(43.75, 104), cym(44.5, 112)
mel(horn, 44.5, 'F4:2 Bb4:2 C5:2 Db5:2 F5:6', 112)
mel(vio, 44.5, 'F4:2 Bb4:2 C5:2 Db5:2 F5:6', 104, 12)
pad(chr_, 44.5, 1.75, LOOP, 60, 92)
# Troll: bassoon walk, pizzicato, wrong notes
fag = S.add(70, 104, 60, rev=60)
mel(fag, 46.25, 'Bb2:1 Db3:1 E3:1 F3:1 E3:1 Db3:1 B2:2  Bb2:1 Db3:1 E3:1 G3:1 A3:2 Bb3:2', 96)
for k in range(12):
    pizz.n(46.25 + k / 8, .1, ['Bb3', 'E4', 'Db4', 'E4'][k % 4], 78)
mel(glock, 47.0, 'E6:1 Eb6:1 E6:2', 60)
roll(timp, 48.25, .75, 'Bb1', 30, 110)
swell(48.25, .75, 110)

# ---------------------------------------------------------------- C: the duel
mel(shak, 49.0, 'Bb4:3 Db5:1 F5:6 Eb5:2 Db5:4 C5:4', 90)
drumz(49.0, 2.5, 'X.......x...X...', 96)
strT.n(49, 1.25, 'Bb3', 64), strT.n(50.25, 1.25, 'B3', 64)
mel(fag, 50.25, 'Bb2:1 Db3:1 E3:1 F3:1 E3:1 Db3:1 B2:2 Bb2:2', 92)
strT.n(51.5, .5, 'C6', 80)
D_ = ['Bbm', 'Bbm', 'Gb', 'Gb', 'Ebm', 'Ebm', 'F', 'F']
NEW[0] = True                                                  # ---- c04 to c9a, written for the second cut: twice the notes
a = NB['c04']
ost(stac, a, .75, D_, 58, 92, (0, 2, 3, 2, 1, 2, 3, 2))
drumz(a, .75, 'X.x.X.x.X.xxXXXX', 108)
a = NB['c05']                                                  # he hits nothing: koto and strings run, sixteenths, no melody
ost(stac, a, 3.5, D_, 58, 100, (0, 2, 3, 2, 1, 2, 3, 2, 0, 3, 2, 3, 1, 3, 2, 3), .5)
drumz(a, 3.5, 'XxxXxxXxxXxxXxXx', 112)
bass(tba, a, 3.5, D_, 34, 96, .5, (0, 0, 12, 0))
mel(koto, a, 'Bb4:.5 F4:.5 Bb4:.5 Db5:.5 C5:.5 Bb4:.5 Db5:.5 F5:.5 Gb5:.5 F5:.5 Db5:.5 C5:.5 Bb4:.5 F4:.5 Gb4:.5 A4:.5 Bb4:.5 Db5:.5 F5:.5 Bb5:.5', 104)
mel(brs, NB['c5b'], 'Bb3:.5 -:.5 Bb3:.5 -:.5 Db4:1 Bb3:.5 -:.5 E4:1 F4:1', 108)
for f_ in (4, 7, 11, 17, 20, 23, 27):
    brs.n(NF('c5b', f_), .08, 'F4', 110)
for t_, p in ((NF('c06', 27), 'E3'), (NF('c07', 2), 'Bb2'), (NF('c7a', 13), 'F3'), (NF('c7c', 34), 'E2')):
    for tr, o in ((trb, 0), (tba, -12), (horn, 7)):
        tr.n(t_, .2, note(p) + o, 120)
    cym(t_, 100)
a = NB['c7a']                                                  # off the wall: the tune at last, over a double-time floor
swell(a, NF('c7a', 13) - a, 110)
ost(stac, a, 2.6, LOOP, 60, 106, (0, 1, 2, 3, 2, 1, 2, 3, 0, 2, 3, 2, 1, 2, 3, 2), .5)
bass(tba, a, 2.6, LOOP, 34, 104, .5, (0, 0, 0, 0))
drumz(a, 2.6, 'XxXxXxxXXxXxXxXX', 118)
mel(horn, NB['c7b'], 'F4:1 Bb4:1 C5:1 Db5:1 F5:3 Eb5:1 Db5:2 F5:2', 118), mel(vio, NB['c7b'], 'F4:1 Bb4:1 C5:1 Db5:1 F5:3 Eb5:1 Db5:2 F5:2', 112, 12)
pad(chr_, NB['c7b'], 1.7, LOOP[4:], 60, 92)
for i in range(10):
    glock.n(NF('c7b', 2 + 4 * i), .1, ['Bb5', 'F6', 'Db6', 'Bb6'][i % 4], 70)
cym(NB['c7b'], 112), cym(NB['c7c'], 104)
mel(fag, NB['c08'], 'E3:1 F3:1 E3:1 Db3:1 E3:1 G3:1 A3:1 Bb3:1 B3:2', 100)
for k in range(10):
    glock.n(NB['c08'] + k / 8, .1, ['E6', 'Bb5', 'F6', 'B5', 'Db6'][k % 5], 58)
drumz(NB['c9a'], 1.0, 'X.xXxxXxXxXxXXXX', 118)
ost(stac, NB['c9a'], 1.0, ['Bbm', 'E'], 58, 104, (0, 2, 1, 2, 0, 2, 1, 2, 0, 2, 1, 3, 0, 3, 1, 3), .5)
for i, f_ in enumerate(core.SHOTS['c9a'].N):
    for tr, o in ((trb, 0), (tba, -12), (horn, 7)):
        tr.n(NF('c9a', f_), .07, note(('Bb2', 'B2', 'Bb2', 'C3', 'B2', 'Db3', 'C3', 'D3', 'Db3', 'Eb3', 'E3')[i]) + o, 100 + 2 * i)
cym(NF('c9a', 38), 118)
NEW[0] = False
cel.n(58.0, .75, 'Bb2', 70), cel.n(58.0, .75, 'Db3', 60)
strT.n(58.75, 1.0, 'F5', 44)                                    # silence; one held note; his eyes
mel(shak, 59.75, 'F4:2 Bb4:2 C5:6', 70)
mel(harp, 59.75, 'Bb3:1 F4:1 Bb4:1 C5:1 Db5:1 F5:1 Bb5:4', 74)
roll(timp, 60.6, .4, 'F2', 20, 90)
ost(stac, 61.0, 2.0, D_, 58, 98, (0, 1, 2, 3, 2, 1, 2, 3))
mel(horn, 61.0, 'F4:2 Bb4:2 C5:2 Db5:2 F5:2 Gb5:2 F5:4', 112)
drumz(61.0, 2.0, 'X.x.X.x.X.x.XxXx', 112)
swell(62.5, .5, 120)
t_ = F('c16', 7)
for p in ('Bb3', 'Db4', 'F4', 'Bb4'):
    brs.n(t_, 1.5, p, 122), chr_.n(t_, 1.8, note(p) + 12, 112)
bass(tba, t_, 2, ['Gb', 'Gb', 'Ab', 'Ab'], 34, 104)
mel(vio, t_, 'F5:2 Db5:2 F5:2 Gb5:2 Ab5:4 F5:4', 112, 0)
ost(stac, t_, 2, ['Gb', 'Gb', 'Ab', 'Ab'], 58, 96)
cym(t_, 122), cym(F('c17', 16), 110)
mel(flt, 65.4, 'Db5:2 F5:2 Ab5:3', 70)
strT.n(65.9, .85, 'Bb2', 86), strT.n(65.9, .85, 'E3', 86)

NEW[0] = True                                                  # ---- up in the air: the tune, higher every bar, over a floor that never stops
a = NB['cga']
UPW = ['Gb', 'Gb', 'Ab', 'Ab', 'Bbm', 'Bbm', 'Db', 'Ab']
swell(a, .5, 120)
ost(stac, a, 2.5, UPW, 60, 108, (0, 1, 2, 3, 2, 1, 2, 3, 0, 1, 2, 3, 2, 3, 2, 3), .5)
bass(tba, a, 2.5, UPW, 34, 108, .5, (0, 0, 0, 0))
drumz(a, 2.5, 'XxXxXxXxXxXxXXXX', 122)
mel(horn, NB['cgb'], 'F4:1 Bb4:1 C5:1 Db5:1 F5:2 Gb5:1 F5:1 Ab5:4', 122), mel(vio, NB['cgb'], 'F4:1 Bb4:1 C5:1 Db5:1 F5:2 Gb5:1 F5:1 Ab5:4', 118, 12)
pad(chr_, NB['cgb'], 1.5, UPW[2:], 60, 108), pad(brs, NB['cgb'], 1.5, UPW[2:], 53, 96)
cym(NB['cgb'], 118), cym(NB['cgc'], 108)
t_ = NF('cge', 7)                                              # everything stops for one breath, then the hit
roll(timp, NB['cgd'], .5, 'F2', 30, 120)
ost(harp, NB['cgd'], .5, ['Ab'], 58, 90, (0, 1, 2, 3, 4, 5, 6, 7), .5)
strT.n(NB['cgd'], .5, 'Ab5', 90), strT.n(NB['cgd'], .5, 'Bb5', 84)
for p in ('Bb3', 'Db4', 'F4', 'Bb4'):
    brs.n(t_, .8, p, 124), chr_.n(t_, .8, note(p) + 12, 118)
for p in ('Bb1', 'F2', 'Bb2'):
    tba.n(t_, .8, p, 124)
mel(vio, t_, 'F5:1 Bb5:1 Db6:4', 116), cym(t_, 127), drumz(t_, .7, 'X..xX.x.XXXX', 124)

a = NB['bfa']                                                  # ---- the street, 14 bars: tune, climb, the joke, then major until Pepe's blast
ost(stac, a, 8, LOOP, 60, 100, (0, 1, 2, 3, 2, 1, 2, 3, 0, 2, 3, 2, 1, 2, 3, 2), .5)
bass(tba, a, 8, LOOP, 34, 96, .5, (0, 0, 12, 0))
drumz(a, 8, 'XxxXxxXxXxxXxxXX', 112)
mel(horn, a, 'F4:2 Bb4:2 C5:2 Db5:2  F5:3 Eb5:1 Db5:4  Eb5:2 Db5:2 C5:2 A4:2', 112), mel(vio, a, 'F4:2 Bb4:2 C5:2 Db5:2  F5:3 Eb5:1 Db5:4  Eb5:2 Db5:2 C5:2 A4:2', 106, 12)
pad(chr_, a + 2, 1, LOOP[4:], 60, 96)
for i, q in enumerate(core.SHOTS['bfa'].ROW):
    brs.n(NF('bfa', q[2]), .09, ('F4', 'Bb4', 'Db5')[i % 3], 112)
mel(koto, NB['bfc'], 'Bb4:.5 Db5:.5 F5:.5 Bb5:.5 F5:.5 Gb5:.5 F5:.5 Db5:.5', 108)
g = NB['bg1']                                                  # first relay: the tune passes from horn to brass to strings, as the targets pass from hand to hand
mel(horn, g, 'F4:2 Bb4:2 C5:2 Db5:2', 116), mel(brs, g + 1, 'Db5:3 C5:1 Bb4:4', 108), mel(vio, g + 2, 'Gb5:2 Bb5:2 Eb6:2 Db6:2', 112), mel(horn, g + 3, 'Eb5:2 Db5:2 C5:4', 116)
mel(koto, g + 2, 'Gb4:.5 Bb4:.5 Db5:.5 Eb5:.5 Gb5:.5 Eb5:.5 Db5:.5 Bb4:.5 Ab4:.5 C5:.5 Eb5:.5 F5:.5 Ab5:.5 F5:.5 Eb5:.5 C5:.5', 100)
for tr in (horn, brs):
    mel(tr, g + 4, 'F4:1 A4:1 C5:1 Db5:1 C5:1 Db5:1 F5:2', 114)
ost(stac, g + 4, 1, ['F'], 62, 108, (0, 1, 2, 3, 1, 2, 3, 4), .5)
mel(vio, g + 4, 'F5:1 A5:1 C6:1 Db6:1 C6:1 Db6:1 F6:2', 110)
pad(chr_, g, 5, LOOP, 60, 98)
g = NB['bff']                                                  # Pepe is the ball
mel(fag, g, 'Bb2:1 E3:1 F3:1 -:1', 100)
drumz(g, 1, 'X...X...X.X.XXXX', 112)
swell(g + .4, .6, 118)
g = NB['bg2']                                                  # second relay, up on the roofs: major
UPR = ['Db', 'Db', 'Ab', 'Ab', 'Bbm', 'Bbm', 'Gb', 'Gb']
hit_ = NF('bg2', 170) - g
ost(stac, g, hit_ - .1, UPR, 62, 108, (0, 1, 2, 3, 2, 1, 2, 3, 0, 1, 2, 3, 2, 3, 2, 3), .5)
bass(tba, g, hit_ - .1, UPR, 36, 106, .5, (0, 0, 0, 0))
drumz(g, hit_ - .1, 'XxXxXxxXXxXxXxXX', 118)
mel(horn, g, 'Ab4:2 Db5:2 Eb5:2 F5:2  Eb5:3 C5:1 Ab4:4  Db5:2 F5:2 Bb5:2 Ab5:2', 118), mel(vio, g, 'Ab4:2 Db5:2 Eb5:2 F5:2  Eb5:3 C5:1 Ab4:4  Db5:2 F5:2 Bb5:2 Ab5:2', 114, 12)
pad(chr_, g, hit_, UPR, 60, 106), pad(brs, g + 2, hit_ - 2.1, UPR[4:], 53, 88)
swell(g + 3, hit_ - 3, 124)
for i in range(6):                                             # five thrown at once: a run up to the blow
    brs.n(g + 3 + i / 8, .1, ('Gb4', 'Bb4', 'Db5', 'Eb5', 'Gb5', 'Ab5')[i], 112)
for tr, ps in ((brs, ('Ab3', 'Db4', 'F4', 'Ab4')), (horn, ('F4', 'Ab4', 'Db5')), (tba, ('Db2', 'Ab2')), (chr_, ('Db5', 'F5', 'Ab5'))):
    for p in ps:
        tr.n(g + hit_, .95, p, 122)
timp.n(g + hit_, .5, 'Db2', 126)
mel(vio, g + hit_ + .12, 'Ab5:1 Db6:2 F6:4', 112)
ost(harp, g + hit_ + .1, 5 - hit_ - .1, ['Db'], 60, 88, (4, 3, 2, 1, 5, 4, 3, 2))
for s_ in ('bg1', 'bg2'):                                      # brass on the big ones
    for q in sorted((q['t'], u) for u, K in core.SHOTS[s_].BEATS.items() for q in K if q['main'] and q['t'] < 165):
        c_ = chord((LOOP if s_ == 'bg1' else UPR)[int((NF(s_, q[0]) - NB[s_]) * 2) % 8])
        for k, p in enumerate(c_[:3]):
            brs.n(NF(s_, q[0]), .09, 58 + (p - 58) % 12 + (12 if k == 2 else 0), 114)
for q in ('bfa', 'bfb', 'bg1', 'bg2'):
    cym(NB[q], 108)
cym(g + hit_, 126)
a = NB['c7d']                                                  # time stops: one chord held in the air, a slow bell, and then everything lands
for p in ('Bb4', 'E5', 'F5', 'A5'):
    strT.n(a + .30, .48, p, 92)
bell_.n(NF('c7d', 15), .5, 'Bb3', 84), bell_.n(NF('c7d', 25), .4, 'E4', 74)
roll(timp, NF('c7d', 24), (34 - 24) / 24 / BAR, 'F2', 20, 118)
for tr, o in ((trb, 0), (tba, -12), (horn, 7)):
    tr.n(NF('c7d', 34), .2, note('Bb2') + o, 122)
drumz(a, .31, 'XxXxX', 112)

a = NB['f9a']                                                  # ---- up the tower: the charge again, an octave higher and with the choir
ost(stac, a, 4, LOOP, 62, 106, (0, 1, 2, 3, 2, 1, 2, 3, 0, 1, 2, 3, 2, 3, 2, 3), .5)
bass(tba, a, 4, LOOP, 34, 106, .5, (0, 0, 0, 0))
drumz(a, 3.75, 'XxXxXxxXXxXxXxXX', 120)
mel(horn, a, TUNE, 120), mel(vio, a, TUNE, 114, 12), mel(brs, a + 2, 'Bb4:2 Db5:2 Gb5:2 F5:2 F5:6', 108)
pad(chr_, a, 4, LOOP, 60, 108)
for q in ('f9a', 'f9b', 'f9c', 'f9d'):
    cym(NB[q], 114)
cym(NF('f9d', 54), 124), timp.n(NF('f9d', 54), .5, 'Bb1', 124)
NEW[0] = False

# ---------------------------------------------------------------- D: the dump
whale(66.75, 2.0, 108, .5)
roll(timp, 66.75, 1.25, 'Bb1', 30, 100)
strT.n(68.0, .75, 'Bb5', 60), strT.n(68.0, .75, 'B5', 56)
ost(stac, 68.75, 1.75, ['Bbm', 'Bbm', 'E', 'E'], 58, 104, (0, 2, 1, 2, 0, 2, 1, 2))
drumz(68.75, 1.75, 'XxxxXxxxXxxxXxXx', 116)
mel(horn, 69.5, 'F4:2 Bb4:2 Db5:4', 114)
t_ = F('d05', 14)
whale(t_, B['d07'] - t_ - .02, 122, .5)
drumz(t_, B['d07'] - t_ - .02, 'X.X.X.X.X.X.XXXX', 122)
for i, p in enumerate(('Bb4', 'E5', 'Bb5', 'E6')):
    strT.n(70.8 + i * .22, 72.23 - 70.8 - i * .22, p, 96)
swell(71.4, .82, 126)
# d07: nothing. d08: the blast, low choir
for p in ('Bb1', 'F2', 'Bb2'):
    tba.n(73.25, 1.2, p, 112)
for p in ('Bb3', 'Db4', 'E4', 'Bb4'):
    chr_.n(73.25, 1.45, p, 104)
SAD = ['Bbm', 'Bbm', 'Gb', 'Gb', 'Ebm', 'Ebm', 'F', 'F']
pad(strL, 75.0, 4.0, SAD, 50, 46)
strL.cc(75, 90)
bass(cel, 75.0, 4.0, SAD, 34, 50, 1)
mel(pno, 75.25, 'F4:2 Bb4:2 C5:2 Db5:4 -:2 Db5:3 C5:1 Bb4:6', 56)
mel(pno, 77.5, 'Gb4:2 Bb4:2 Db5:4 C5:4 A4:4', 50)
chr_.n(79.0, 1.4, 'Bb3', 40), chr_.n(79.0, 1.4, 'F4', 36)
mel(bell_, 79.3, 'Bb3:6', 50)
t_ = F('d12', 18)
mel(glock, t_, 'F5:2 Bb5:2 C6:2 Db6:6', 62)                    # the tune comes back, as small as it gets
mel(pno, t_ + .25, 'Db4:2 Gb4:2 Ab4:2 Bb4:4', 50)
pad(strL, t_, 1.55, ['Gb', 'Gb', 'Ab', 'Ab'], 54, 46)
strL.ramp(t_, t_ + 1.5, 50, 104)
whale(82.5, 1.5, 108, .5)
drumz(82.5, 1.45, 'X...X...X.X.XXXX', 112)
strT.n(83.25, .7, 'E5', 90), strT.n(83.25, .7, 'Bb5', 90)
swell(83.4, .6, 120)

# ---------------------------------------------------------------- E: Giga
t_ = F('e02', 5)
for p in ('Bb1', 'Bb2', 'F3'):
    trb.n(t_, .5, p, 122)
cym(t_, 116), drumz(t_, .1, 'X', 126)
GI = ['Bbm', 'Bbm', 'Ab', 'Ab', 'Gb', 'Gb', 'Ab', 'Ab']
bass(tba, 84.75, 3.25, GI, 34, 100, .5, (0, 0, 12, 0))
drumz(84.75, 2.5, 'X...x...X...x.x.', 104)
mel(horn, 84.75, 'Bb3:3 F4:1 Eb4:4 Db4:3 Ab3:1 C4:4', 108)
mel(trb, 84.75, 'Bb2:3 F3:1 Eb3:4 Db3:3 Ab2:1 C3:4', 100)
ost(stac, 84.75, 1.75, GI, 58, 86)
t_ = F('e05', 9)
brs.n(t_, .3, 'Bb3', 118), brs.n(t_, .3, 'F4', 118), brs.n(t_, .3, 'Bb4', 118), cym(t_, 100)
WARM = ['Gb', 'Gb', 'Gb', 'Ab', 'Bbm', 'Bbm', 'Ab', 'Ab']
pad(strL, 88.0, 5.0, WARM, 54, 52)
strL.ramp(88, 89, 60, 90)
bass(cel, 88.0, 5.0, WARM, 42, 54, 1)
mel(pno, 88.25, 'F4:2 Bb4:2 C5:2 Db5:6 -:2 C5:2 Bb4:4', 50)
mel(pno, 90.5, 'Bb4:2 Db5:2 F5:4 Eb5:2 Db5:2 C5:4', 54)
mel(vio, 91.5, 'F5:4 Gb5:4', 60)
strL.ramp(92.0, 93.2, 90, 120)
swell(92.4, F('e09', 26) - 92.4, 100)
t_ = F('e09', 26)
for p in ('Gb3', 'Bb3', 'Db4', 'Gb4'):
    horn.n(t_, .7, p, 108), chr_.n(t_, .75, note(p) + 12, 92)
cym(t_, 104)

# ---------------------------------------------------------------- F: all in
drumz(93.5, 3.5, 'X.......X.....x.', 88)
pad(strL, 93.5, 3.5, HOPE, 54, 64)
mel(horn, 93.5, 'Bb3:2 Db4:2 Eb4:2 F4:2 Eb4:3 C4:1 Ab3:4', 88)
mel(vio, 95.0, 'F4:2 Bb4:2 C5:2 Db5:2 F5:3 Eb5:1 Db5:4', 92)
pad(chr_, 95.0, 1.25, HOPE[3:], 60, 78)
whale(96.25, .75, 112, .375)
roll(timp, 96.25, .75, 'Bb1', 40, 120), swell(96.25, .75, 120)
b1 = 97.0                                                     # charge: full band over the song's drums
ost(stac, b1, 9.75, LOOP, 58, 96, (0, 1, 2, 3, 2, 1, 2, 3))
bass(tba, b1, 9.75, LOOP, 34, 98, .5, (0, 0, 0, 0))
drumz(b1, 9.75, 'X.xxX.xxX.xxX.XX', 110)
mel(horn, b1, TUNE, 114), mel(vio, b1, TUNE, 106, 12)
mel(horn, b1 + 4, TUNE2, 116), mel(vio, b1 + 4, TUNE2, 110, 12), mel(brs, b1 + 4, TUNE2, 92)
pad(chr_, b1 + 4, 5.75, LOOP, 60, 92)
for t_ in (97.0, F('f05', 12), F('f06', 12), F('f07', 12), 100.5, 101.5, F('f11', 22), 105.0):
    cym(t_, 112)
for s_ in ('f05', 'f06', 'f07'):
    for p in ('Bb3', 'Db4', 'F4'):
        brs.n(F(s_, 12), .18, p, 118)
mel(vio, 105.0, 'F5:1 Gb5:1 F5:1 Eb5:1 F5:1 Ab5:1 Gb5:1 F5:1 Eb5:1 F5:1 Gb5:1 Ab5:1 Bb5:2', 112)
for k in range(28):
    trb.n(105 + k / 16, .05, ['Bb2', 'B2', 'C3', 'Db3'][k // 7], 104)
# the lights: everything drops to a hum and climbs again
UPP = ['Gb', 'Gb', 'Gb', 'Ab', 'Ab', 'Ab', 'Bbm', 'Bbm', 'F', 'F']
pad(strL, 106.75, 3.25, UPP, 54, 74)
strL.ramp(106.75, 110, 50, 127)
pad(chr_, 107.0, 3.0, UPP, 60, 86)
chr_.ramp(107, 110, 40, 127)
ost(harp, 106.75, 3.25, UPP, 58, 78, (0, 1, 2, 3, 4, 5, 6, 7))
ost(stac, 107.75, 2.25, UPP[2:], 58, 72, (0, 1, 2, 3, 2, 1, 2, 3))
stac.ramp(107.75, 110, 50, 127)
mel(vio, 107.75, 'Db5:4 F5:4 Ab5:4 C6:6', 96)
drumz(107.75, 2.25, 'X...X...X...X.X.', 96)
roll(timp, 109.0, 1.0, 'F2', 20, 124), swell(109.0, 1, 126)
stac.cc(110, 127), strL.cc(110, 127), chr_.cc(110, 127)
GOD = ['Bbm', 'Bbm', 'Gb', 'Gb', 'Db', 'Db', 'Ab', 'Ab']
for tr, v, lo in ((chr_, 122, 60), (brs, 118, 53), (strL, 100, 58)):
    pad(tr, 110, 1.75, GOD, lo, v)
mel(horn, 110, 'F4:2 Bb4:2 C5:2 Db5:2 F5:6', 124), mel(vio, 110, 'F4:2 Bb4:2 C5:2 Db5:2 F5:6', 120, 12)
bass(tba, 110, 1.75, GOD, 34, 118, .5, (0, 0))
drumz(110, 1.75, 'X...X...X...X...', 124), cym(110, 126), cym(111, 110)
mel(fag, 111.75, 'E3:1 F3:1 E3:1 F3:1 E3:1 F3:1', 104)
for k in range(12):
    strT.n(111.75 + k / 16, .06, ['E5', 'F5'][k % 2], 92)
pad(chr_, 112.6, 1.8, ['Gb', 'Gb', 'Ab', 'Ab'], 60, 124)
mel(vio, 112.6, 'Bb5:3 Db6:3 C6:8', 118), mel(horn, 112.6, 'Bb4:3 Db5:3 C5:8', 122)
ost(stac, 112.6, 1.8, ['Gb', 'Gb', 'Ab', 'Ab'], 58, 108)
drumz(112.6, 1.8, 'XxXxXxXxXxXxXxXx', 124)
roll(timp, 113.6, .82, 'F2', 60, 127)
# f20: silence.  f21: Db major, everything
MJ = ['Db', 'Db', 'Ab', 'Ab', 'Bbm', 'Bbm', 'Gb', 'Gb']
t0 = 115.45
for tr, v, lo in ((chr_, 124, 60), (brs, 110, 53), (strL, 104, 58)):
    pad(tr, t0, 2.0, ['Db', 'Db', 'Gb', 'Gb'], lo, v)
mel(horn, t0, 'Ab4:2 Db5:2 Eb5:2 F5:2 Gb5:3 F5:1 Eb5:2 Db5:2', 118), mel(vio, t0, 'Ab4:2 Db5:2 Eb5:2 F5:2 Gb5:3 F5:1 Eb5:2 Db5:2', 116, 12)
bass(tba, t0, 2, ['Db', 'Db', 'Gb', 'Gb'], 36, 112), cym(t0, 127), cym(t0 + 1, 110)
drumz(t0, 1.5, 'X.......X.......', 120)
ost(harp, t0, 2, ['Db', 'Db', 'Gb', 'Gb'], 58, 90, (0, 1, 2, 3, 4, 5, 6, 7))
bell_.n(t0, 2, 'Db4', 90)

# ---------------------------------------------------------------- G: dawn
for tr in (strL, chr_):
    tr.ramp(117.2, 117.8, 120, 84)
pad(strL, 117.45, 8.4, MJ, 54, 54)
bass(cel, 117.45, 8, MJ, 42, 54, 1)
mel(flt, 117.45, 'Ab4:2 Db5:2 Eb5:2 F5:2  Eb5:3 C5:1 Ab4:4', 78)
mel(pno, 117.45, 'Db4:1 Ab4:1 F4:1 Ab4:1 Db4:1 Ab4:1 F4:1 Ab4:1 C4:1 Ab4:1 Eb4:1 Ab4:1 C4:1 Ab4:1 Eb4:1 Ab4:1', 48)
mel(pizz, 119.45, 'Bb3:1 F4:1 Db4:1 F4:1 Bb3:1 F4:1 Db4:1 F4:1 Gb3:1 Db4:1', 74)
mel(koto, 120.7, 'Bb4:1 -:1 Db5:1 F5:1 Eb5:2 Db5:1 C5:1 Bb4:2', 70)
ost(harp, 122.0, 3.5, ['Db', 'Db', 'Ab', 'Ab', 'Bbm', 'Gb', 'Gb'], 54, 48, (0, 1, 2, 3))
mel(vio, 122.05, 'Ab4:2 Db5:2 Eb5:2 F5:2  Ab5:3 F5:1 Eb5:4  F5:3 Eb5:1 Db5:8', 76)
mel(pno, 122.05, 'Db4:2 Ab4:2 F4:4 C4:2 Ab4:2 Eb4:4 Gb4:2 Bb4:2 Db5:8', 54)
strL.ramp(125.2, 126.0, 84, 0)
# H: the moon
strT.cc(133.4, 90)
strT.n(133.6, 3.4, 'Bb5', 26), strT.n(133.6, 3.4, 'B5', 24)
cb.n(135.25, 2.0, 'Bb1', 72)
strL.cc(136, 110)
for i, t_ in enumerate((14, 42, 48, 56, 60)):
    trb.n(F('h02', t_), .25, ['Bb2', 'E3', 'F3', 'A3', 'Bb3'][i], 84 + 6 * i), timp.n(F('h02', t_), .25, 'Bb1', 100)
whale(F('h02', 78), .33, 118, .33, False)

# ---------------------------------------------------------------- the bed, end to end (third cut: the song's own band is gone from the episode, this carries the harmony)
bed(12.0, 6.0, ['Bbm', 'Bbm', 'E', 'E'], 58), bed(18.0, 4.1, ['Bbm', 'Bbm', 'E', 'E'], 66)
bed(b0, 46.25 - b0, LOOP, 76)
bed(46.25, 5.75, ['Bbm', 'Bbm', 'E', 'E'], 60)
bed(57.0, 4.0, ['Bbm', 'Bbm', 'Gb', 'Gb'], 52), bed(61.0, 2.0, D_, 74), bed(63.0, 1.26, ['Gb', 'Gb', 'Ab', 'Ab'], 78), bed(64.25, 2.5, ['Db', 'Db', 'Bbm', 'E'], 60)
bed(66.75, 6.2, ['Bbm', 'Bbm', 'E', 'E'], 74)
bed(72.2, 1.05, ['Bbm'], 58), strT.n(72.2, 1.1, 'F5', 52), strT.n(72.2, 1.1, 'Bb5', 46)         # d07: the world goes white, one held note goes on
bed(73.25, 1.75, ['Bbm'], 66), bed(82.4, 2.3, ['Bbm', 'E'], 74), bed(84.7, 3.4, GI, 74)
bed(96.0, 1.0, ['F'], 74), bed(b1, 9.75, LOOP, 78), bed(106.75, 3.25, UPP, 64), bed(110, 2.6, GOD, 78), bed(112.6, 1.85, ['Gb', 'Gb', 'Ab', 'Ab'], 78)
bed(114.4, 1.05, ['Ab'], 62), strT.n(114.4, 1.03, 'Eb5', 50), strT.n(114.4, 1.03, 'Ab5', 54)     # f20: the line on the chart
bed(78.6, 4.0, ['Bbm', 'Gb', 'Gb', 'Ab'], 58), bed(130.8, 6.6, ['Bbm'], 60)
NEW[0] = True
bed(NB['c04'], .75, D_, 74), bed(NB['c05'], 3.5, D_, 76), bed(NB['c7a'] - .8, .8, ['F'], 70), bed(NB['c7a'], 2.8, LOOP, 78), bed(NB['c08'], NB['c9a'] - NB['c08'], ['Bbm', 'E'], 62), bed(NB['c9a'], 1.1, ['Bbm', 'E'], 76)
bed(NB['cga'], 2.5, UPW, 78), bed(NB['cgd'], .5, ['Ab'], 70), bed(NB['cge'], 1.0, ['Bbm'], 78), bed(NB['bfa'], 8, LOOP, 78), bed(NB['bff'], 1, ['Bbm', 'F'], 70), bed(NB['bg2'], 5, UPR, 78), bed(NB['c7d'], 1.0, ['Bbm', 'F'], 72), bed(NB['f9a'], 4, LOOP, 78)
NEW[0] = False

if __name__ == '__main__':
    out = sys.argv[1]
    parts = []
    for i, f in enumerate(S.files):
        m = mido.MidiFile(ticks_per_beat=TPB)
        t = mido.MidiTrack()
        t.append(mido.MetaMessage('set_tempo', tempo=int(BAR / 4 * 1e6 + .5)))
        m.tracks.append(t)
        m.tracks += [q.track() for q in f]
        p = f'{out}.{i}.mid'
        m.save(p)
        subprocess.run(['fluidsynth', '-ni', '-q', '-g', '.35', '-r', '48000', '-R', '1', '-C', '0', '-o', 'synth.polyphony=1024', '-o', 'synth.reverb.room-size=.75', '-o', 'synth.reverb.level=.7', '-F', f'{out}.{i}.wav', '/usr/share/sounds/sf2/FluidR3_GM.sf2', p], check=True)
        parts.append(f'{out}.{i}.wav')
    import numpy as np
    import soundfile as sf
    X = [sf.read(p)[0] for p in parts]
    n = max(map(len, X))
    y = sum(np.pad(x, ((0, n - len(x)), (0, 0))) for x in X)
    sf.write(out, y, 48000, subtype='FLOAT')
    for p in parts:
        os.remove(p)
        os.remove(p[:-4] + '.mid')
    print('score', round(len(y) / 48000, 1), 's, peak', round(float(np.abs(y).max()), 3), ', instruments', sum(len(f) for f in S.files))
