"""python3 radio.py OUT.wav : the whole episode as a radio play: chosen takes (/root/rej/vo), a small score (MIDI, FluidR3) and drawn-up sounds. Writes /root/rej/time.json
(start of every line, stage business and scene), which the film is cut to. Music never ducks to silence and has no hi-hats (the user's rule since episode 1)."""
import json
import math
import os
import subprocess
import sys

import mido
import numpy as np
import soundfile as sf
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from script import L, S
SR, V = 48000, '/root/rej/vo3'
g = np.random.default_rng(5)
T = lambda d: np.arange(int(d * SR)) / SR
db = lambda v: 10 ** (v / 20)

# ------------------------------------------------------------ clock
t, AT, SC, BIZ = .3, {}, {}, []
LEN = json.load(open(V + '/len.json'))
for x in S:
    if isinstance(x, str):
        t += .55 if SC else .3
        SC[x] = t
    elif x[0] == '*':
        BIZ.append((round(t, 3), x[1], x[2]))
        t += x[1]
    else:
        t += x[4] + (.14 if x[4] > .12 else 0)                 # air: these people think slowly
        AT[x[0]] = round(t, 3)
        t += LEN[x[0]]
END = t + .6
N = int(END * SR)
B = {k: a for a, d, k in BIZ}
biz = lambda s: next(a for a, d, k in BIZ if k.startswith(s))
json.dump(dict(end=END, lines={i: (a, LEN[i]) for i, a in AT.items()}, scenes=SC, biz=BIZ), open('/root/rej/time.json', 'w'), indent=0)
fx, mus, voc = (np.zeros((N, 2)) for _ in range(3))


def put(bus, x, t, a=1.0, pan=0.0):
    i = int(t * SR)
    x = np.asarray(x, float)
    x = np.repeat(x[:, None], 2, 1) if x.ndim == 1 else x
    x = x[:max(0, N - i)] * a * np.array([1 - max(0, pan), 1 + min(0, pan)])
    bus[i:i + len(x)] += x


# ------------------------------------------------------------ sounds
def band(d, lo, hi):
    n = int(d * SR)
    X, f = np.fft.rfft(g.normal(size=n)), np.fft.rfftfreq(n, 1 / SR)
    x = np.fft.irfft(X * (1 / (1 + (lo / np.maximum(f, 1)) ** 6)) * (1 / (1 + (f / hi) ** 6)), n)
    return x / (np.abs(x).max() + 1e-9)


def sm(x, a=.01, z=.05):
    n = len(x)
    return x * np.minimum(1, np.minimum(np.arange(n) / (a * SR), (n - np.arange(n)) / (z * SR)))


sweep = lambda f: np.sin(2 * np.pi * np.cumsum(f) / SR)
ring = lambda d, fs, k=9: sum(np.sin(2 * np.pi * f * T(d)) * np.exp(-T(d) * k * (1 + j * .4)) / (j + 1) for j, f in enumerate(fs))
paper = lambda d=.1: band(d, 1200, 5200) * np.exp(-T(d) * 36)
thud = lambda d=.35, f=70: np.sin(2 * np.pi * f * T(d) * (1 - .25 * T(d) / d)) * np.exp(-T(d) * 14) + .35 * band(d, 90, 900) * np.exp(-T(d) * 40)


def scissors():
    d = .62
    a = band(d, 2600, 9000) * (T(d) / d) ** 1.5 * (.6 + .4 * np.sin(2 * np.pi * 38 * T(d)))
    c = ring(.5, (2350, 3710, 5230, 6890), 16) * .7 + np.pad(band(.05, 1500, 9000), (0, int(.5 * SR) - int(.05 * SR)))
    o = np.zeros(int(1.2 * SR))
    o[:len(a)] += a * .55
    o[len(a):len(a) + len(c)] += c
    return o


def scratch():
    d = .55
    f = 500 + 1500 * np.abs(np.sin(2 * np.pi * 2.6 * T(d)))
    return sm((sweep(f) * .35 + band(d, 400, 5000) * .8) * np.abs(np.sin(2 * np.pi * 2.6 * T(d))) ** .5)


pop = lambda: sweep(240 + 620 * np.exp(-T(.16) * 30)) * np.exp(-T(.16) * 26)
buzz = lambda d=.45: sm(np.sign(np.sin(2 * np.pi * 118 * T(d))) * .4 * (.6 + .4 * np.sin(2 * np.pi * 27 * T(d))), .01, .03)
ding = lambda: ring(1.6, (1318.5, 2637, 3955, 5274), 3)
yank = lambda: sm(sweep(260 * 2 ** (3.2 * T(.38) / .38)) * .4 + band(.38, 900, 6000) * .4 * T(.38) / .38, .01, .02)


def rain(d):
    x = sm(band(d, 700, 8000) * .35, .6, .6)
    for _ in range(int(d * 38)):
        i, q = int(g.uniform(0, d - .05) * SR), g.uniform(.05, .4)
        n = int(.02 * SR)
        x[i:i + n] += q * np.sin(2 * np.pi * g.uniform(1500, 4500) * T(.02)) * np.exp(-T(.02) * 220)
    return x


def fire(d):
    x = sm(band(d, 60, 480) * .55 * (.75 + .25 * np.interp(T(d), np.arange(0, d + 1, .25), g.uniform(-1, 1, len(np.arange(0, d + 1, .25))))), .3, .5)
    for _ in range(int(d * 13)):
        i, n = int(g.uniform(0, d - .06) * SR), int(.012 * SR)
        x[i:i + n] += g.uniform(.15, .7) * band(.012, 1200, 9000) * np.exp(-T(.012) * 300)
    return x


def crowd(d, bright=1.0):
    x = np.zeros(int(d * SR))
    for lo, hi, a in ((280, 700, .8), (900, 1500, .5 * bright), (2300, 3000, .25 * bright)):
        k = np.arange(0, d + .2, .09)
        x += band(d, lo, hi) * a * (.55 + .45 * np.interp(T(d), k, g.uniform(-1, 1, len(k))))
    return sm(x, .25, .4)


def crash(d=1.3):
    x = band(d, 60, 5000) * np.exp(-T(d) * 4) + np.sin(2 * np.pi * 48 * T(d)) * np.exp(-T(d) * 5)
    for _ in range(9):
        i = int(g.uniform(.05, d - .4) * SR)
        y = thud(.3, g.uniform(80, 220)) * g.uniform(.2, .5)
        x[i:i + len(y)] += y
    return x


# ------------------------------------------------------------ score
N0 = dict(C=0, Db=1, D=2, Eb=3, E=4, F=5, Gb=6, G=7, Ab=8, A=9, Bb=10, B=11)
root = lambda c: N0[c.rstrip('m7')]
tri = lambda c, o=60: [o + (root(c) + q) % 12 for q in ((0, 3, 7) if 'm' in c else (0, 4, 7))]


def cue(name, a, z, bpm, parts, gain, fi=.25, fo=.6):
    """parts: (program, volume 0..127, f(beat, beats) -> [(offset in beats, length, note, velocity)]). Loops for z - a seconds."""
    m = mido.MidiFile(ticks_per_beat=480)
    beats = int((z - a) * bpm / 60) + 2
    head = mido.MidiTrack([mido.MetaMessage('set_tempo', tempo=mido.bpm2tempo(bpm))])
    m.tracks.append(head)
    ch = 0
    for prog, vol, f in parts:
        c = 9 if prog < 0 else ch
        if prog >= 0:
            ch += 2 if ch == 8 else 1
        e = []
        for b in range(beats):
            for off, ln, p, v in f(b, beats):
                e += [(int((b + off) * 480), 1, mido.Message('note_on', channel=c, note=int(p), velocity=int(max(1, min(127, v))))), (int((b + off + ln) * 480) - 5, 0, mido.Message('note_off', channel=c, note=int(p)))]
        tr = mido.MidiTrack([mido.Message('control_change', channel=c, control=7, value=vol), mido.Message('control_change', channel=c, control=91, value=55)])
        if prog >= 0:
            tr.append(mido.Message('program_change', channel=c, program=prog))
        w = 0
        for q, _, msg in sorted(e, key=lambda y: (y[0], y[1])):
            tr.append(msg.copy(time=max(0, q - w)))
            w = max(w, q)
        m.tracks.append(tr)
    p = f'/root/rej/cue_{name}'
    m.save(p + '.mid')
    subprocess.run(['fluidsynth', '-ni', '-q', '-r', str(SR), '-g', '.6', '-F', p + '.wav', '/usr/share/sounds/sf2/FluidR3_GM.sf2', p + '.mid'], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    x, _ = sf.read(p + '.wav')
    x = x[:int((z - a) * SR)]
    x = x / np.sqrt((x ** 2).mean()) * db(gain)
    put(mus, sm(x.T[0], fi, fo)[:, None] * [1, 0] + sm(x.T[1], fi, fo)[:, None] * [0, 1], a)


def comp(prog, every=1, o=60, ln=.3, v=62, off=0.0):
    return lambda b, n: [(off, ln, p, v + (6 if b % 4 == 0 else 0)) for p in tri(prog[(b // 4) % len(prog)], o)] if b % every == 0 else []


def bass(prog, o=36, v=78, pat=(0, 2)):
    return lambda b, n: [(0, .8, o + root(prog[(b // 4) % len(prog)]) + (0 if b % 4 == 0 else 7 if root(prog[(b // 4) % len(prog)]) < 6 else -5), v)] if b % 4 in pat else []


def pad(prog, o=60, v=56):
    return lambda b, n: [(0, 4.05, p, v) for p in tri(prog[(b // 4) % len(prog)], o)] if b % 4 == 0 else []


def tune(seq, v=80, tp=0):
    """seq: (beat, length, note), repeated every `span` beats (rounded up to bars)"""
    span = int(math.ceil(max(q[0] + q[1] for q in seq) / 4) * 4)
    return lambda b, n: [(q - int(q), ln, p + tp, v) for q, ln, p in seq if int(q) == b % span]


arp = lambda prog, o=60, v=60, step=.5: lambda b, n: [(k * step, step * .9, tri(prog[(b // 4) % len(prog)], o)[(int(b / step) + k) % 3] + 12 * ((int(b / step) + k) % 6 > 2), v) for k in range(int(1 / step))]
sc = list(SC.items()) + [('end', END)]
A = {k[0]: (a, sc[j + 1][1]) for j, (k, a) in enumerate(sc[:-1])}
P1, P2 = ['C', 'Am', 'Dm', 'G'], ['F', 'G', 'Em', 'Am']
# 1 office: a tired bassoon and plucked strings
cue('1', A['1'][0], A['1'][1] - .2, 92, [(45, 92, comp(['Am', 'Dm', 'Am', 'E'], 1, 57, .3, 58, .5)), (32, 96, bass(['Am', 'Dm', 'Am', 'E'])), (70, 84, tune([(0, .9, 57), (1.5, .4, 60), (2, .9, 59), (3, .9, 57), (4, 1.4, 62), (6, 1.6, 57), (8, .9, 57), (9.5, .4, 60), (10, 1.8, 64), (12, .9, 62), (13, .9, 59), (14, 1.8, 56)], 66))], -30)
# 2 Apple: a choir for a telephone; thinner once the bill comes
cue('2', A['2'][0], AT['b08'] - 1.0, 76, [(52, 100, pad(['C', 'F', 'Am', 'G'], 60, 70)), (89, 84, pad(['C', 'F', 'Am', 'G'], 48, 60)), (9, 62, arp(['C', 'F', 'Am', 'G'], 84, 46)), (0, 78, arp(['C', 'F', 'Am', 'G'], 60, 46, 1))], -31, .4, .15)
cue('2b', AT['b08'] - .9, A['2'][1] - .1, 70, [(44, 98, pad(['Am', 'F', 'Dm', 'E'], 57, 60)), (52, 74, pad(['Am', 'F', 'Dm', 'E'], 60, 50)), (47, 70, lambda b, n: [(0, .9, 33, 66)] if b % 4 == 0 else [])], -32, .3, .5)
# 3 Google: paradise until the door locks, then the same tune on a music box, slower and in the wrong key
lock = biz('the door locks')
JOY = [(0, .45, 72), (.5, .45, 76), (1, .9, 79), (2, .45, 76), (2.5, .45, 79), (3, .9, 81), (4, .45, 79), (4.5, .45, 76), (5, .9, 74), (6, .45, 72), (6.5, .45, 74), (7, .9, 76), (8, .45, 77), (8.5, .45, 81), (9, .9, 84), (10, .45, 81), (10.5, .45, 79), (11, .9, 76), (12, .9, 74), (13, .9, 79), (14, 1.8, 72)]
cue('3', A['3'][0], lock + .15, 126, [(24, 100, comp(P1, 1, 60, .22, 64, 0)), (24, 88, comp(P1, 1, 60, .18, 54, .5)), (32, 100, bass(P1)), (78, 84, tune(JOY, 82)), (13, 76, tune(JOY, 60, 0)), (-1, 74, lambda b, n: [(0, .2, 36, 70)] + ([(0, .2, 39, 62)] if b % 2 else []))], -29, .15, .1)
cue('3b', lock + .3, biz('a wall slides'), 63, [(10, 96, tune([(q, ln, p - (1 if p % 12 in (4, 9, 11) else 0)) for q, ln, p in JOY], 60)), (89, 74, pad(['Cm', 'Ab', 'Fm', 'G'], 48, 50))], -33, .5, .2)
cue('3c', biz('a wall slides'), A['3'][1] - .1, 104, [(43, 98, bass(['Cm', 'Cm', 'Fm', 'G'], 36, 74, (0, 1, 2, 3))), (45, 80, comp(['Cm', 'Cm', 'Fm', 'G'], 2, 60, .25, 60, .5)), (71, 60, tune([(0, .4, 67), (.5, .4, 66), (1, .9, 67), (4, .4, 68), (4.5, .4, 67), (5, .9, 63)], 58))], -32, .1, .4)
# 4 basement
cue('4', A['4'][0], A['4'][1] - .1, 66, [(43, 100, pad(['Dm', 'Dm', 'Bb', 'A'], 38, 62)), (45, 80, tune([(0, .5, 62), (1.5, .5, 65), (3, .5, 61), (4, .5, 62), (6, .5, 57)], 62)), (12, 60, tune([(0.5, .4, 74), (2.5, .4, 73)], 50))], -32)
# 5 rain: one piano
run = biz('heroic music')
cue('5', A['5'][0] + .4, AT['f05'] + .4, 62, [(0, 100, arp(['Am', 'F', 'C', 'G'], 57, 50, 1)), (0, 96, tune([(0, 1.9, 76), (2, .9, 74), (3, .9, 72), (4, 2.9, 69), (7, .9, 72), (8, 1.9, 79), (10, 1.8, 76), (12, 3.5, 74)], 62)), (48, 70, pad(['Am', 'F', 'C', 'G'], 57, 46))], -30, .3, .25)
cue('5b', AT['f05'] + .5, A['6'][0], 84, [(45, 96, comp(['Am', 'Am', 'Dm', 'E'], 1, 57, .25, 58, .5)), (32, 92, bass(['Am', 'Am', 'Dm', 'E']))], -32, .2, .3)
# 6 Solana: warm machines, thinking; faster while he rambles
ram = AT['q09']
QP = ['Fm', 'Db', 'Ab', 'Eb']
cue('6', A['6'][0], ram, 96, [(81, 52, arp(QP, 60, 50)), (89, 96, pad(QP, 53, 62)), (38, 84, bass(QP, 36, 66))], -31.5, .5, .15)
cue('6b', ram, ram + LEN['q09'] + 1.7, 168, [(81, 62, arp(QP, 60, 58)), (11, 70, arp(QP, 72, 50)), (89, 84, pad(QP, 53, 58)), (38, 90, bass(QP, 36, 72, (0, 1, 2, 3)))], -29, .1, .3)
cue('6c', ram + LEN['q09'] + 1.8, AT['q25'], 96, [(81, 46, arp(QP, 60, 46)), (89, 96, pad(QP, 53, 60)), (38, 80, bass(QP, 36, 62)), (45, 70, tune([(2, .4, 65), (2.5, .4, 68), (3, .4, 72)], 56))], -31, .3, .1)
# the run
cue('run', run, SC[next(k for k in SC if k[0] == '7')] + .9, 152, [(61, 112, tune([(0, .9, 60), (1, .45, 60), (1.5, .45, 65), (2, 1.9, 67), (4, .9, 68), (5, .9, 67), (6, .9, 65), (7, .9, 72)], 104)), (48, 100, arp(['Fm', 'Db', 'Ab', 'C'], 60, 78)), (43, 100, bass(['Fm', 'Db', 'Ab', 'C'], 36, 90, (0, 1, 2, 3))), (47, 110, lambda b, n: [(0, .5, 41, 92), (.5, .4, 41, 60)] if b % 2 == 0 else [(0, .4, 36, 74)])], -23, .05, .3)
# 7 the fire: strings that will not sit still, then the win
won = biz('99. DING') + 1.0
cue('7', biz('11:58 p.m.') + 1.1, won, 138, [(44, 108, arp(['Em', 'F', 'Em', 'B'], 52, 70)), (43, 98, bass(['Em', 'F', 'Em', 'B'], 28, 80, (0, 1, 2, 3))), (68, 70, tune([(0, 3.8, 71), (4, 3.8, 72), (8, 3.8, 76), (12, 3.8, 75)], 60))], -29, .3, .05)
cue('7b', won + .05, AT['g05'] + 2.2, 118, [(61, 104, tune([(0, .45, 67), (.5, .45, 72), (1, 1.8, 76), (3, .45, 74), (3.5, .45, 76), (4, 3.5, 79)], 92)), (48, 100, pad(['C', 'F', 'G', 'C'], 60, 76)), (32, 100, bass(['C', 'F', 'G', 'C']))], -29.5, .03, .3)
cue('7c', AT['g05'] + 2.3, A['7'][1], 60, [(43, 90, pad(['Am', 'F'], 38, 56)), (45, 76, tune([(0, .5, 64), (2, .5, 63)], 50))], -34, .3, .4)
# 8 Cook in the dark
cue('8', A['8'][0], END - 1.7, 58, [(52, 108, pad(['Am', 'Bb'], 45, 78)), (43, 104, pad(['Am', 'Bb'], 33, 80)), (47, 80, lambda b, n: [(0, .9, 33, 40 + 6 * b)])], -28, .6, .05)

# ------------------------------------------------------------ sounds on the stage business
vo = lambda i: sf.read(f'{V}/{i}.wav')[0]
X = lambda i, t, a=.5, pan=0.0: put(fx, vo(i), t, a, pan)
u = biz('the table wobbles')
for k in range(4):
    put(fx, thud(.16, 150) * .5, u + .15 + .27 * k, .22, .2)
put(fx, band(.6, 900, 4200) * T(.6) / .6, u + .5, .05, .2)
u = biz('every phone')
put(fx, sweep(900 * np.exp(-T(.7) * 2.6)) * np.exp(-T(.7) * 2.5), u + .05, .16)
put(fx, crowd(2.4), u + .3, .16)
X('x01', u + .45, .45, -.5)
X('x02', u + 1.05, .45, .5)
u = biz('record scratch')
put(fx, scratch(), u - .32, .30)
X('x03', u + .25, .42, .4)
X('x04', u + .6, .62, -.3)
u = biz('Pepe buys')
for k in range(3):
    put(fx, ring(.5, (1760, 2640), 9), u + .1 + .85 * k, .12, -.2)               # till
    put(fx, ring(1.0, (1046.5, 1318.5, 1568, 2093), 5), u + .5 + .85 * k, .10, .3)   # a newer one
u = biz('the strings go slack')
put(fx, sweep(500 * np.exp(-T(.6) * 2)) * np.exp(-T(.6) * 5), u, .10)
put(fx, paper(.2), u + .15, .16)
put(fx, yank(), biz('YANK'), .34)
u = biz('giant scissors. SNIP')
put(fx, scissors(), u + .15, .55)
put(fx, thud(.3, 95), u + .98, .35)
X('x11', u + .92, .62)
u = biz('sunrise')
for k in range(3):
    put(fx, sweep(500 + 700 * T(.7) * (1 if k % 2 else -.6)) * np.sin(np.pi * T(.7) / .7) ** .6, u + .5 + k * .85, .045, -.4 + .4 * k)
    put(fx, band(.5, 500, 3500) * np.exp(-T(.5) * 7), u + 1.0 + k * .8, .10, .4 - .4 * k)
u = lock
put(fx, thud(.5, 60) + np.pad(ring(.2, (900, 1430), 30), (0, int(.5 * SR) - int(.2 * SR))) * .5, u + .35, .55)
put(fx, ring(.25, (1300, 2100), 30), u + .85, .25)
for i in ('d08', 'd12', 'd16', 'd17'):
    put(fx, paper(.18), AT[i] - .28, .20)
u = biz('a wall slides')
put(fx, sm(band(1.2, 80, 900), .1, .2), u, .22)
put(fx, crowd(AT['d20'] + LEN['d20'] + .15 - u - .3, .8), u + .3, .085)
X('x05', u + .35, .26, -.6)
X('x06', u + 1.0, .24, .6)
X('x07', AT['d19'] + LEN['d19'] - .3, .22, -.5)
u = biz('every headset')
for k in range(16):
    put(fx, thud(.12, g.uniform(170, 420)) + .4 * paper(.12), u + .08 + g.uniform(0, .45), .13, g.uniform(-.8, .8))
u = biz('thrown out')
put(fx, sweep(1100 * np.exp(-T(.75) * 1.6)) * sm(np.ones(len(T(.75))), .05, .1), u + .05, .06)
put(fx, crash(1.0), u + .78, .26)
u = biz('Bonk slowly')
put(fx, sm(band(1.0, 300, 1800), .3, .2), u + .15, .07)
put(fx, thud(.35, 80), u + 1.15, .5)
u, z = A['4']
for k in np.arange(u + .6, z - .8, 2.3):                        # a drip, and games being played on chains
    put(fx, sweep(900 + 900 * np.exp(-T(.08) * 60)) * np.exp(-T(.08) * 50), k, .06, .5)
    put(fx, ring(.12, (880 * 2 ** (g.integers(0, 8) / 12),), 24), k + .9, .035, -.5)
    put(fx, ring(.3, (2100, 3300, 4700), 26) * g.uniform(.5, 1), k + 1.4, .05, .3)
u = biz('strings drop')
put(fx, crash(.8), u, .22)
put(fx, yank(), u + .35, .32)
X('x12', u + .3, .5)
u = biz('the dead thumb')
for k in range(5):
    put(fx, thud(.07, 300), u + .1 + .13 * k, .16)
put(fx, buzz(), u + .85, .24)
put(fx, buzz(.6), u + 1.15 + .22, .24)
put(fx, rain(A['5'][1] - A['5'][0]), A['5'][0], .20)
put(fx, sweep(420 * np.exp(-T(1.1) * .5)) * np.sin(np.pi * T(1.1) / 1.1), biz('everyone slowly'), .045)
for k in range(19):
    put(fx, thud(.12, 120) + .6 * band(.12, 700, 4000) * np.exp(-T(.12) * 30), run + .1 + .26 * k, .20, .5 * (-1) ** k)
u = biz('inside their heads')
put(fx, sm(np.sin(2 * np.pi * np.cumsum(740 + 90 * np.sin(2 * np.pi * 5 * T(.55)))/ SR), .1, .1), u, .05, -.4)
put(fx, band(.5, 700, 9000), u + 1.05, .10, .4)
u = biz('Pop Cat steps')
put(fx, pop(), u + .75, .62)
put(fx, sm(band(.9, 1500, 5500) * np.abs(np.sin(2 * np.pi * 4 * T(.9))), .02, .05), biz('he writes POP'), .12, .2)
u = biz('the clock: 11:52')
for k in range(3):
    put(fx, ring(.08, (2400, 3600), 60), u + .28 * k, .25)
f0 = biz('11:58 p.m.')
f1 = SC[next(k for k in SC if k[0] == '8')]
put(fx, fire(f1 - f0 + .2), f0 - .1, .25)
u = biz('Pepe rips')
put(fx, paper(.25), u + .1, .35)
put(fx, thud(.4, 110), u + .4, .4)
put(fx, band(.7, 600, 5000) * np.exp(-T(.7) * 5), u + .75, .30)
put(fx, sm(band(.9, 3000, 9000), .02, .5), u + .95, .10)
u = biz('download 97')
for k in range(2):
    put(fx, ring(.14, (988,), 18), u + .2 + .8 * k, .13)
put(fx, crash(), u + 1.0, .5)
u = biz('99. DING')
put(fx, ring(.14, (1108,), 18), u + .15, .13)
put(fx, ding(), u + 1.0, .34)
X('x08', u + 1.25, .45, -.4)
X('x10', u + 1.2, .6, .1)
X('x09', u + 1.55, .40, .5)
put(fx, crowd(1.5), u + 1.2, .10)
put(fx, pop(), biz('POP') + .2, .62)
u = biz('giant scissors come')
put(fx, scissors()[:int(.6 * SR)], u + .5, .42)
u = biz('SNIP. Black')
put(fx, scissors(), u - .35, .75)
# ------------------------------------------------------------ voices and mix
for i, a in AT.items():
    put(voc, vo(i), a, 1.25 * {'d24': .62, 'g03': 1.2, 'd03': 1.15, 'q06': 1.2, 'b07': 1.15}.get(i, 1))
R = lambda x: 20 * np.log10(max(1e-9, np.sqrt((x ** 2).mean())))
o = mus * 1.6 + fx + voc
p = sys.argv[1]
sf.write('/root/rej/raw.wav', o / max(1, np.abs(o).max()) * .95, SR, subtype='FLOAT')
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', '/root/rej/raw.wav', '-af', 'acompressor=threshold=-16dB:ratio=2:attack=8:release=160:makeup=1.5,loudnorm=I=-14:TP=-1.2:LRA=9', '-ar', str(SR), p], check=True)
print('length %d:%04.1f' % (END // 60, END % 60), 'speech', round(sum(LEN[i] for i in AT), 1))
print('quietest voice over the rest (dB):', sorted((round(R(voc[int(a * SR):int((a + LEN[i]) * SR)]) - R((o - voc)[int(a * SR):int((a + LEN[i]) * SR)]), 1), i) for i, a in AT.items())[:8])
q, _ = sf.read(p)
h = [(round(k / 2, 1), round(R(q[k * SR // 2:(k + 1) * SR // 2]), 1)) for k in range(int(END * 2) - 2)]
print('half seconds under -45 dB:', [x for x in h if x[1] < -45])
