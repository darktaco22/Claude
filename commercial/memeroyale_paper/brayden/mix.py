"""python3 mix.py (after clock.py): score, sounds and voices of Scene 1 -> /root/bray/scene1.wav. Helpers come out of rejected/radio.py."""
import json
import os
import re
import subprocess
import sys
import mido
import numpy as np
import soundfile as sf
H = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, H)
from lines import L, S
V = '/root/bray/vo2'
R = open(os.path.join(H, '..', 'rejected', 'radio.py')).read()
SR, g = 48000, np.random.default_rng(5)
T = lambda d: np.arange(int(d * SR)) / SR
db = lambda v: 10 ** (v / 20)
J = json.load(open('/root/bray/time.json'))                     # clock.py made it
BZ, END = J['biz'], J['end']
AT = {i: v[0] for i, v in J['lines'].items()}
N = int(END * SR)
fx, mus, voc = (np.zeros((N, 2)) for _ in range(3))
exec(R[R.index('def put('):R.index('def scissors')])
exec(R[R.index('def crash'):R.index('# ------------------------------------------------------------ score')])
exec(R[R.index('N0 = dict'):R.index('def comp(')].replace('/root/rej/', '/root/bray/'))
exec(R[R.index('def comp('):R.index('def tune(')])
for i, a in AT.items():
    x, _ = sf.read(f'{V}/{i}.wav')
    pan = dict(PEPE=-.10, CHILL=-.22, APU=.05, BONK=.18).get(L[i][0], 0)
    put(voc, x, a, 1.0, pan)
# room, street
put(fx, sm(band(BZ['open'] + 2.25, 60, 700), .1, .1), 0, .020)                      # the street
for q in (.35, .62, 1.55, 1.75):
    put(fx, sm(sweep(np.linspace(2600, 3400, int(.09 * SR)))), q, .012, .4)          # a bird
put(fx, sm(band(END - 2.25, 90, 420) + .5 * np.sin(2 * np.pi * 120 * T(END - 2.25)), .05, .05), 2.25, .008)
# the counter
put(fx, np.concatenate([ring(.16, (880,), 6), ring(.5, (587,), 6)]), BZ['flip'] + 1.45, .16)
# the door
d = BZ['door']
put(fx, thud(.5, 62), d, .55, .5), put(fx, crash(.5)[:int(.4 * SR)] * np.linspace(1, 0, int(.4 * SR)), d, .14, .5)
# shoes and landings, straight from the acting (scene1.py)
import scene1
for a, kind, x, k in scene1.noises():
    if a < END - .3:
        put(fx, thud(.10, 135 if kind == 'step' else 95), a, .085 * k if kind == 'step' else min(.16, .5 * k), float(np.clip(x / 8, -.5, .5)))
        put(fx, sm(band(.045, 900, 5000), .002, .035), a, .020 * k if kind == 'step' else .035)
put(fx, sm(band(.10, 700, 6000)), scene1.W('a18', 3), .05)       # the crash zoom
# the news
z = BZ['back']
put(fx, sm(band(.22, 700, 7000)), BZ['news'] - .02, .10), put(fx, sm(band(.16, 700, 7000)), z - .01, .10)
P5 = ('G', 'C', 'G', 'D')
cue('open', 0, 3.3, 104, [(24, 96, comp(P5, 1, 55, .5, 66)), (24, 80, lambda b, n: [(.5, .3, p, 48) for p in tri(P5[(b // 4) % 4], 55)]), (32, 100, bass(P5, 36, 80)), (105, 84, lambda b, n: [(0, .45, (67, 71, 74, 71, 72, 76, 79, 76)[b % 8] + 12, 76), (.5, .45, (69, 74, 71, 67, 74, 72, 76, 72)[b % 8] + 12, 62)])], -27, .02, .9)
cue('news', BZ['news'], z + .25, 132, [(61, 90, lambda b, n: [(0, .5, p, 92) for p in (60, 67, 72)] if b in (0, 1) else [(0, 2, p, 88) for p in (63, 70, 75)] if b == 2 else []), (48, 92, pad(('Cm', 'Ab', 'Cm', 'G'), 55, 60)), (0, 76, lambda b, n: [(0, 1, tri(('Cm', 'Ab', 'Cm', 'G')[(b // 4) % 4], 72)[b % 3], 58)]), (42, 84, lambda b, n: [(0, 4, (67, 68, 67, 71)[(b // 4) % 4], 66)] if b % 4 == 0 else [])], -29, .02, .25)
put(fx, sm(band(.25, 500, 5000)), scene1.W('n01', 17, -.15), .12), put(fx, thud(.2, 120), scene1.W('n01', 17, .07), .16)          # the phone drops in
bus = voc + fx + mus
sf.write('/root/bray/s1_raw.wav', bus * .7, SR)
o = subprocess.run(['ffmpeg', '-hide_banner', '-y', '-i', '/root/bray/s1_raw.wav', '-af', 'loudnorm=I=-14.5:TP=-1.5:LRA=11:print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr
q = json.loads(o[o.rindex('{'):])
# one plain gain and a limiter: the pauses stay as quiet as they are (loudnorm would pump them up)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', '/root/bray/s1_raw.wav', '-af', f"volume={-14.5 - float(q['input_i']):.2f}dB,alimiter=limit=.82:attack=2:release=80:level=0", '-ar', '48000', '/root/bray/scene1.wav'], check=True)
# the cold open: the real game's own sound, cut off dead by the street
c = []
for f in ('o1.mov', 'o2.mov'):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'/root/bray/game/{f}', '-af', 'lowpass=f=5500,lowpass=f=6500', '-ar', '48000', '/root/bray/o.wav'], check=True)
    n = int(subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v', '-show_entries', 'stream=nb_frames', '-of', 'csv=p=0', f'/root/bray/game/{f}'], capture_output=True, text=True).stdout.strip(', \n')) * SR // 24
    x, _ = sf.read('/root/bray/o.wav')
    x = np.pad(x, ((0, max(0, n - len(x))), (0, 0)))[:n]
    k = np.linspace(0, 1, 240)[:, None]
    x[:240] *= k
    x[-240:] *= k[::-1]
    c.append(x)
c = np.concatenate(c)
c *= db(-14.5) / np.sqrt((c ** 2).mean())
c = np.tanh(c / .8) * .8
x, _ = sf.read('/root/bray/scene1.wav')
sf.write('/root/bray/scene1.wav', np.concatenate([c, x]), SR)
print('cold open', round(len(c) / SR, 2), 's')
print('END', END, 'in', q['input_i'], q['input_tp'], q['input_lra'])
