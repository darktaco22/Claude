"""python3 vscore.py : measures every take in $EP/vq (words heard by whisper, length, pitch movement, loudness range, dead air) -> vq/score.json and a table."""
import glob
import json
import os
import re
import sys

import numpy as np
import soundfile as sf
from scipy.signal import resample_poly
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from difflib import SequenceMatcher
from faster_whisper import WhisperModel
from vdesign import L
D = os.environ.get('EP', '/root/ep1') + '/vq'
P = D + '/score.json'
S = json.load(open(P)) if os.path.exists(P) else {}
m = WhisperModel('small.en', device='cpu', compute_type='int8', cpu_threads=3)
cl = lambda s: re.sub(r'[^a-z ]', '', s.lower().replace('-', ' ')).split()


def pitch(x, sr):
    """Median pitch and its spread in semitones, by autocorrelation on loud frames."""
    n, f = int(.04 * sr), []
    for q in range(0, len(x) - n, n // 2):
        w = x[q:q + n] * np.hanning(n)
        if np.sqrt((w ** 2).mean()) < .25 * np.sqrt((x ** 2).mean()):
            continue
        a = np.fft.irfft(np.abs(np.fft.rfft(w, 4 * n)) ** 2)[:n]
        lo, hi = int(sr / 600), int(sr / 55)
        k = lo + int(np.argmax(a[lo:hi]))
        if a[k] > .45 * a[0]:
            f.append(sr / k)
    return (round(float(np.median(f))), round(float(np.std(12 * np.log2(np.array(f) / np.median(f)))), 1)) if len(f) > 3 else (0, 0)


for p in sorted(glob.glob(D + '/*_[0-9]*.wav')):
    k = os.path.basename(p)[:-4]
    i = k.rsplit('_', 1)[0]
    if k in S or i not in L:
        continue
    x, sr = sf.read(p)
    x = x if x.ndim == 1 else x.mean(1)
    on = np.where(np.abs(x) > .02 * np.abs(x).max())[0]
    x = x[on[0]:on[-1]]
    seg, _ = m.transcribe(resample_poly(x, 2, 3).astype(np.float32), language='en', beam_size=2)
    h = ' '.join(s.text for s in seg).strip()
    f0, sp = pitch(x, sr)
    S[k] = dict(match=round(SequenceMatcher(None, cl(L[i][1]), cl(h)).ratio(), 2), heard=h[:70], sec=round(len(x) / sr, 2), f0=f0, move=sp)
json.dump(S, open(P, 'w'), indent=0)
for i in L:
    print(i, L[i][0], '|', L[i][1][:44])
    for k in sorted(S):
        if k.rsplit('_', 1)[0] == i:
            q = S[k]
            print('   ', k, q['match'], f"{q['sec']}s f0 {q['f0']} move {q['move']}", '|', q['heard'])
