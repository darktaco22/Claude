"""When every word of every line starts and ends -> /root/bray/words.json ({id: [[word, start, end, loudness 0-1], ...]}), aligned to the script; words Whisper missed are spread between their neighbours."""
import difflib
import os
import json
import re
import soundfile as sf
import numpy as np
from faster_whisper import WhisperModel
from lines import EVERY as L
V = '/root/bray/vo'
M = WhisperModel('small.en', device='cpu', compute_type='int8', cpu_threads=int(os.environ.get('THR', 4)))
norm = lambda w: re.sub(r"[^a-z']", '', w.lower())
OLD = json.load(open('/root/bray/words.json')) if os.path.exists('/root/bray/words.json') else {}
LEN = json.load(open(V + '/len.json'))
WAS = json.load(open(V + '/heard.json')) if os.path.exists(V + '/heard.json') else {}
OUT = {}
for i, (who, text) in L.items():
    if i in OLD and WAS.get(i) == LEN[i]:                        # the same take as last time
        OUT[i] = OLD[i]
        continue
    x, sr = sf.read(f'{V}/{i}.wav', dtype='float32')
    d = len(x) / sr
    y = np.interp(np.arange(0, d, 1 / 16000), np.arange(len(x)) / sr, x).astype(np.float32)
    q = [w for s in M.transcribe(y, word_timestamps=True, initial_prompt=text)[0] for w in s.words]
    W = text.split()
    at = [None] * len(W)
    for m in difflib.SequenceMatcher(None, [norm(w) for w in W], [norm(w.word) for w in q], autojunk=False).get_matching_blocks():
        for k in range(m.size):
            at[m.a + k] = (q[m.b + k].start, q[m.b + k].end)
    miss = sum(a is None for a in at)
    for k in range(len(at)):
        if at[k] is None:
            a = at[k - 1][1] if k else 0
            n = next((r for r in range(k, len(at)) if at[r]), len(at))
            b = at[n][0] if n < len(at) else d
            at[k] = (a, a + (b - a) / (n - k))
    r = [float(np.sqrt((x[int(a * sr):max(int(b * sr), int(a * sr) + 200)] ** 2).mean())) for a, b in at]
    OUT[i] = [[w, round(float(a), 3), round(float(b), 3), round(v / max(r), 2)] for w, (a, b), v in zip(W, at, r)]
    print(i, 'missed', miss, ' '.join(f'{w}@{a:.2f}' for w, a, *_ in OUT[i]))
json.dump(OUT, open('/root/bray/words.json', 'w'))
json.dump(LEN, open(V + '/heard.json', 'w'))
