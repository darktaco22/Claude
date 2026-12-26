"""python3 voices.py KOKORO_DIR : $EP/vo/<id>.wav (48 k mono, treated) and $EP/vo/env.json (duration, loudness at 24 fps for the mouths)."""
import json
import os
import subprocess
import sys

import numpy as np
import soundfile as sf
from kokoro_onnx import Kokoro
from script import LINES, VOICES
EP = os.environ.get('EP', '/root/ep1')
os.makedirs(EP + '/vo', exist_ok=True)
k = Kokoro(f'{sys.argv[1]}/kokoro-v1.0.onnx', f'{sys.argv[1]}/voices-v1.0.bin')
FX = dict(narr='highpass=f=70,equalizer=f=180:t=q:w=1:g=3,aecho=0.8:0.5:45|80:0.10|0.06', giga='highpass=f=55,equalizer=f=130:t=q:w=1:g=4,equalizer=f=3000:t=q:w=1:g=2',
          whale='highpass=f=35,equalizer=f=90:t=q:w=1:g=6,asoftclip=type=tanh:threshold=0.6,aecho=0.8:0.7:90|190|330:0.35|0.25|0.18', crowd='aecho=0.8:0.6:18|31|47:0.5|0.4|0.3', **{'': 'highpass=f=90,equalizer=f=3500:t=q:w=1:g=2'})
env = {}
for l in LINES:
    i, shot, at, who, text = l[:5]
    v, sp, st, fx = VOICES[who]
    if i in ('p9', 'a5', 'p5', 'h1'):
        sp *= .82
    a, sr = k.create(text, voice=v, speed=sp, lang='en-gb' if v[0] == 'b' else 'en-us')
    nz = np.where(np.abs(a) > .012)[0]
    a = a[max(0, nz[0] - 240):nz[-1] + 1800]
    if i == 'h1':                                             # the whole city: the word from many throats
        out = np.zeros(len(a) + sr // 3)
        g = np.random.default_rng(1)
        for q, vv in enumerate(('am_adam', 'af_bella', 'am_michael', 'af_nova', 'am_puck', 'bm_lewis', 'af_sky', 'am_fenrir')):
            b, _ = k.create(text, voice=vv, speed=sp * g.uniform(.92, 1.06), lang='en-us')
            o = int(g.uniform(0, .10) * sr)
            m = min(len(b), len(out) - o)
            out[o:o + m] += b[:m] * .35
        a = out
    sf.write(f'{EP}/vo/{i}.raw.wav', a, sr)
    r = 2 ** (st / 12)
    af = f'asetrate={int(sr * r)},aresample=48000,atempo={1 / r:.4f},{FX[fx]},loudnorm=I=-18:TP=-2:LRA=7'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{EP}/vo/{i}.raw.wav', '-af', af, '-ar', '48000', '-ac', '1', f'{EP}/vo/{i}.wav'], check=True)
    os.remove(f'{EP}/vo/{i}.raw.wav')
    x, sr = sf.read(f'{EP}/vo/{i}.wav')
    e = [float(np.sqrt(np.mean(x[q:q + 2000] ** 2))) for q in range(0, len(x), 2000)]
    env[i] = dict(dur=len(a) / (24000), env=[round(q / max(e), 3) for q in e])
    print(i, shot, round(len(a) / 24000, 2), 's', text)
json.dump(env, open(EP + '/vo/env.json', 'w'))
