"""python3 mix.py SCENE (after clock.py): score, sounds and voices of one scene -> /root/bray/film/raw<n>.wav (everything at one fixed level; master.py joins and levels the episode).
Scene 1 is written here, scenes 2-9 in score.py. Helpers come out of rejected/radio.py."""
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
SC = os.environ['SC'] = sys.argv[1]
os.makedirs('/dev/shm/cues', exist_ok=True)
os.makedirs(os.environ.get('BRAY', '/root/bray') + '/film', exist_ok=True)
from lines import L, S
B0 = os.environ.get('BRAY', '/root/bray')
V = B0 + '/vo2'
R = open(os.path.join(H, '..', 'rejected', 'radio.py')).read()
SR, g = 48000, np.random.default_rng(5)
T = lambda d: np.arange(int(d * SR)) / SR
db = lambda v: 10 ** (v / 20)
J = json.load(open(f'{B0}/time{SC}.json'))                # clock.py made it
BZ, END = J['biz'], J['end']
AT = {i: v[0] for i, v in J['lines'].items()}
N = int(END * SR)
fx, mus, voc = (np.zeros((N, 2)) for _ in range(3))
exec(R[R.index('def put('):R.index('def scissors')])
exec(R[R.index('def scissors'):R.index('def rain')])
exec(R[R.index('def crowd'):R.index('# ------------------------------------------------------------ score')])
exec(R[R.index('N0 = dict'):R.index('def comp(')].replace('/root/rej/cue_', f'/dev/shm/cues/{SC}_'))
import math
exec(R[R.index('def comp('):R.index('sc = list(SC.items())')])
pans = dict(PEPE=-.10, CHILL=-.22, APU=.05, BONK=.18) if SC == '1' else dict(PEPE=-.05, CHILL=-.18, APU=-.10, BONK=.12, DAD=-.08, MOM=.10, GRANDMA=.16, SUNDAR=.14, TOLY=.10, DOCTOR=.12, COOK=.08, TERNUS=.02)
from lines import SCENES
CHORUS = {q[0] for z in SCENES.values() for q in z if q[0] != '*' and str(q[3]).startswith('@') and re.search('[a-z]$', q[0])}
for i, a in AT.items():
    x, _ = sf.read(f'{V}/{i}.wav')
    if i in CHORUS:                                     # the chorus behind a line they all shout
        x = x * .6
    put(voc, x, a, 1.0, pans.get(L[i][0], 0))
# everybody is in the same room: a short, dense, dull tail (no single echoes, those sound hollow) far below the voice
from scipy.signal import butter, fftconvolve, sosfilt
RT, WET = {'1': (.28, -21), '2': (.34, -20), '4': (.34, -20), '5': (.42, -20), '6': (.12, -30), '7': (.36, -20), '8': (.45, -19)}.get(str(SC), (.28, -21))
gr = np.random.default_rng(3)
for c in (0, 1):
    ir = gr.normal(0, 1, int(1.6 * RT * SR)) * 10 ** (-3 * np.arange(int(1.6 * RT * SR)) / SR / RT)
    ir = sosfilt(butter(2, (220, 4200), 'bandpass', fs=SR, output='sos'), np.r_[np.zeros(int(.006 * SR)), ir * np.minimum(1, np.arange(len(ir)) / (.004 * SR))])
    voc[:, c] += db(WET) * fftconvolve(voc[:, c], ir / np.sqrt((ir ** 2).sum()))[:N]


def save():
    sf.write(f'{B0}/film/raw{SC}.wav', (voc + fx + mus) * .5, SR, subtype='FLOAT')
    print('scene', SC, round(END, 2), 's')


if SC != '1':
    exec(open(os.path.join(H, 'score.py')).read())
    exec(open(os.path.join(H, 'beds.py')).read())
    save()
    sys.exit()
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
put(fx, sm(band(.16, 600, 6500)), scene1.A('a21', -.04), .11), put(fx, thud(.28, 70), scene1.A('a21', .10), .22)       # ... and the big one: the room jumps
for k in range(7):                                             # cups and pens on the desks rattle with it
    put(fx, ring(.09, (2100 + 310 * (k % 3), 3300 + 170 * k), 34), scene1.A('a21', .16) + k * .085 + .02 * (k % 2), .018 * (1 - k * .09), (-.3, .25, .05)[k % 3])
# the news
z = BZ['back']
put(fx, sm(band(.22, 700, 7000)), BZ['news'] - .02, .10), put(fx, sm(band(.16, 700, 7000)), z - .01, .10)
P5 = ('G', 'C', 'G', 'D')
cue('open', 0, 3.3, 104, [(24, 96, comp(P5, 1, 55, .5, 66)), (24, 80, lambda b, n: [(.5, .3, p, 48) for p in tri(P5[(b // 4) % 4], 55)]), (32, 100, bass(P5, 36, 80)), (105, 84, lambda b, n: [(0, .45, (67, 71, 74, 71, 72, 76, 79, 76)[b % 8] + 12, 76), (.5, .45, (69, 74, 71, 67, 74, 72, 76, 72)[b % 8] + 12, 62)])], -27, .02, .9)
cue('news', BZ['news'], z + .25, 132, [(61, 90, lambda b, n: [(0, .5, p, 92) for p in (60, 67, 72)] if b in (0, 1) else [(0, 2, p, 88) for p in (63, 70, 75)] if b == 2 else []), (48, 92, pad(('Cm', 'Ab', 'Cm', 'G'), 55, 60)), (0, 76, lambda b, n: [(0, 1, tri(('Cm', 'Ab', 'Cm', 'G')[(b // 4) % 4], 72)[b % 3], 58)]), (42, 84, lambda b, n: [(0, 4, (67, 68, 67, 71)[(b // 4) % 4], 66)] if b % 4 == 0 else [])], -29, .02, .25)
put(fx, sm(band(.25, 500, 5000)), scene1.W('n01', 16, -.15), .12), put(fx, thud(.2, 120), scene1.W('n01', 16, .07), .16)          # the phone drops in
# the cold open: the real game's own sound, cut off dead by the street
c = []
for f in ('o1.mov', 'o2.mov'):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'/root/bray/game/{f}', '-af', 'lowpass=f=5500,lowpass=f=6500', '-ar', '48000', '/dev/shm/o.wav'], check=True)
    n = int(subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v', '-show_entries', 'stream=nb_frames', '-of', 'csv=p=0', f'/root/bray/game/{f}'], capture_output=True, text=True).stdout.strip(', \n')) * SR // 24
    x, _ = sf.read('/dev/shm/o.wav')
    x = np.pad(x, ((0, max(0, n - len(x))), (0, 0)))[:n]
    k = np.linspace(0, 1, 240)[:, None]
    x[:240] *= k
    x[-240:] *= k[::-1]
    c.append(x)
c = np.concatenate(c)
c *= db(-14.5) / np.sqrt((c ** 2).mean())
sf.write('/root/bray/film/cold.wav', np.tanh(c / .8) * .8, SR, subtype='FLOAT')
print('cold open', round(len(c) / SR, 2), 's')
import importlib
exec(open(os.path.join(H, 'beds.py')).read())
save()
