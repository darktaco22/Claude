"""python3 hear.py radio.wav [part/parts] : can every line be understood in the finished mix? whisper hears each line cut out of the mix, music and all"""
import json
import sys
from difflib import SequenceMatcher

import numpy as np
import soundfile as sf
from faster_whisper import WhisperModel
from scipy.signal import resample_poly

from pick import words
from script import L
p, n = map(int, (sys.argv[2] if len(sys.argv) > 2 else '0/1').split('/'))
x, sr = sf.read(sys.argv[1])
x = resample_poly(x.mean(1), 1, 3).astype(np.float32)
m = WhisperModel('small.en', device='cpu', compute_type='int8', cpu_threads=2, local_files_only=True)
for i, (a, d) in list(json.load(open('/root/rej/time.json'))['lines'].items())[p::n]:
    s, _ = m.transcribe(x[int(max(0, a - .15) * 16000):int((a + d + .15) * 16000)], language='en', beam_size=1)
    h = ' '.join(q.text for q in s).strip()
    r = SequenceMatcher(None, words(L[i][1]), words(h)).ratio()
    if r < .8:
        print(i, round(r, 2), L[i][1][:70], '| heard:', h, flush=True)
