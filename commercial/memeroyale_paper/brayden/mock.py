"""python3 mock.py DIR : stand-in timing (silent takes, words by their length) so the scenes can be laid out and looked at before the voices are ready. BRAY=DIR clock.py / run.py use it."""
import json
import os
import sys
import numpy as np
import soundfile as sf
from lines import EVERY
D = sys.argv[1]
os.makedirs(D + '/vo', exist_ok=True)
R, W = json.load(open('/root/bray/words.json')), {}
for i, (who, text) in EVERY.items():
    if i in R and [q[0] for q in R[i]] == text.split() and os.path.exists(f'/root/bray/vo/{i}.wav'):
        W[i] = R[i]
        x, sr = sf.read(f'/root/bray/vo/{i}.wav')
    else:
        t, w = .06, []
        for q in text.split():
            d = .13 + .042 * len(q)
            w.append([q, round(t, 3), round(t + d, 3), .7])
            t += d + (.22 if q[-1] in ',.?!' else 0)
        W[i], sr = w, 24000
        x = np.concatenate([np.random.default_rng(1).normal(0, .1, int(t * sr)) * (np.sin(np.arange(int(t * sr)) / sr * 30) > 0)])
    sf.write(f'{D}/vo/{i}.wav', x, sr)
json.dump(W, open(D + '/words.json', 'w'))
