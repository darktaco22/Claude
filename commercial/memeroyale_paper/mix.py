"""mix.py OUT.wav : voices of the episode, the ramen shop music under them all the way, paper and pop sounds"""
import re
import subprocess
import sys
import wave
import numpy as np
SR, VO = 48000, '/root/ep1/vo'
src = open(__file__.replace('mix.py', 'paper.py')).read()
LINES = eval(re.search(r'^LINES = (.*)$', src, re.M).group(1))
POP, END = (float(re.search(rf'^{k} = ([\d.]+)', src, re.M).group(1)) for k in ('POP', 'END'))
N = int(END * SR)
o, bed = np.zeros((N, 2)), np.zeros((N, 2))
g = np.random.default_rng(2)


def rd(p, a=0, n=None):
    w = wave.open(p)
    w.setpos(int(a * w.getframerate()))
    x = np.frombuffer(w.readframes(n or w.getnframes()), np.int16 if w.getsampwidth() == 2 else np.int32).astype(float) / (32768 if w.getsampwidth() == 2 else 2 ** 31)
    assert w.getframerate() == SR, p
    return x.reshape(-1, w.getnchannels())


def put(x, t, a=1, pan=0):
    i = int(t * SR)
    x = np.atleast_2d(x).T if x.ndim == 1 else x
    x = (np.repeat(x, 2, 1) if x.shape[1] == 1 else x)[:max(0, N - i)] * a * [1 - max(0, pan), 1 + min(0, pan)]
    o[i:i + len(x)] += x


def noise(d, f0, f1):
    n = int(d * SR)
    X, f = np.fft.rfft(g.normal(size=n)), np.fft.rfftfreq(n, 1 / SR)
    x = np.fft.irfft(X * np.exp(-.5 * (np.log(np.maximum(f, 1) / math_mid(f0, f1)) / .5) ** 2), n)
    return x / np.abs(x).max()


def math_mid(a, b):
    return (a * b) ** .5


T = lambda d: np.arange(int(d * SR)) / SR
paper = lambda d=.09, hi=5200: noise(d, 1500, hi) * np.exp(-T(d) * 38)
voice = np.zeros((N, 2))
for k, who, t in LINES:
    x = rd(f'{VO}/{k}.wav')[:, :1]
    x = x / np.sqrt((x ** 2)[np.abs(x) > .02].mean()) * .16
    i = int(t * SR)
    voice[i:i + len(x)] += np.repeat(x, 2, 1)[:N - i]
for i in range(6):                                             # Apu hops past
    put(paper(.1, 3500) + .7 * np.sin(2 * np.pi * 150 * T(.1)) * np.exp(-T(.1) * 45), 7.42 + i * .25, .13, -.7 + i * .25)
put(paper(.16), 4.35, .10)
put(paper(.16), 5.6, .08)
for c in (2.12, 5.75, 7.3, 10.55, 12.05):
    put(paper(.07), c, .035)
p = np.sin(2 * np.pi * np.cumsum(240 + 620 * np.exp(-T(.16) * 30)) / SR) * np.exp(-T(.16) * 26)
for t, a in ((POP, .62), (POP + .75, .34), (POP + 1.25, .22)):
    put(p, t, a, .35)
    put(paper(.05), t, .22 * a, .35)
q = T(.95)                                                     # the hat goes up and comes down: a slide whistle
put(np.sin(2 * np.pi * np.cumsum(620 + 900 * np.sin(np.pi * q / .95)) / SR) * np.sin(np.pi * q / .95) ** .5, POP + .3, .055)
put(paper(.12, 2500) + np.sin(2 * np.pi * 110 * T(.12)) * np.exp(-T(.12) * 35), POP + 1.28, .22)
q = subprocess.run(['ffmpeg', '-v', 'error', '-ss', '6.46', '-t', str(END), '-i', '/root/ep1/score.wav', '-f', 's16le', '-ac', '2', '-ar', str(SR), '-'], capture_output=True, check=True).stdout
m = np.frombuffer(q, np.int16).astype(float).reshape(-1, 2) / 32768
m = m / np.sqrt((m ** 2).mean()) * .068
m = m * np.minimum(1, np.minimum(np.arange(len(m)) / SR / .4, (len(m) - np.arange(len(m))) / SR / .8))[:, None]
o[:len(m)] += m
o += voice
o = np.tanh(o * 1.25) / 1.25
r = lambda x: 20 * np.log10(max(1e-9, np.sqrt((x ** 2).mean())))
print('music alone, quietest half second: %.1f dB' % min(r(m[i:i + SR // 2]) for i in range(SR // 2, len(m) - SR, SR // 2)))
for k, _, t in LINES:
    i = int(t * SR)
    print(k, 'voice %.1f dB over %.1f dB' % (r(voice[i:i + SR]), r(o[i:i + SR] - voice[i:i + SR])))
w = wave.open(sys.argv[1], 'wb')
w.setparams((2, 2, SR, 0, 'NONE', ''))
w.writeframes((np.clip(o, -1, 1) * 32767).astype('<i2').tobytes())
