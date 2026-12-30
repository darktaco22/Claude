"""Mouths from the SOUNDS of a line, not from its loudness. After clock.py (it listens to /root/bray/vo2, breaths included):
  SC=n python3 lips.py : espeak writes down the sounds, wav2vec2 (espeak phonemes, needs /dev/shm/w2v: vocab.json + pytorch_model.bin of facebook/wav2vec2-lv-60-espeak-cv-ft) finds when each is said -> /root/bray/lips.json {id: [[sound, start, end], ...]}
act.shapes turns them into drawings: M B P close, F V bite, O W round, EE wide."""
import json
import os
import subprocess
import sys
import numpy as np
B = os.environ.get('BRAY', '/root/bray')
M = '/dev/shm/w2v'
if len(sys.argv) < 2:                                            # the writing down happens here, the listening in the voice model's python
    import espeakng_loader
    from phonemizer import phonemize
    from phonemizer.backend.espeak.wrapper import EspeakWrapper
    from phonemizer.separator import Separator
    from lines import L
    EspeakWrapper.set_library(espeakng_loader.get_library_path())
    EspeakWrapper.set_data_path(espeakng_loader.get_data_path())
    q = phonemize([t for _, t in L.values()], language='en-us', backend='espeak', separator=Separator(phone=' ', word=' | '), strip=True)
    json.dump({i: s.replace('|', ' ').split() for i, s in zip(L, q)}, open('/dev/shm/phones.json', 'w'))
    sys.exit(subprocess.run(['/root/qtts/bin/python', __file__, 'align']).returncode)
import soundfile as sf
import torch
from scipy.signal import resample_poly
from transformers import Wav2Vec2Config, Wav2Vec2ForCTC
torch.set_num_threads(int(os.environ.get('THR', 4)))
V, P = json.load(open(M + '/vocab.json')), json.load(open('/dev/shm/phones.json'))
net = Wav2Vec2ForCTC(Wav2Vec2Config.from_pretrained(M))
net.load_state_dict(torch.load(M + '/pytorch_model.bin', weights_only=True), strict=False)
net.eval()
BL = V['<pad>']
OUT = json.load(open(B + '/lips.json')) if os.path.exists(B + '/lips.json') else {}
for i, ph in P.items():
    x, sr = sf.read(f'{B}/vo2/{i}.wav')
    y = resample_poly(x, 1, 3) if sr == 48000 else np.interp(np.arange(0, len(x) / sr, 1 / 16000), np.arange(len(x)) / sr, x)
    y = np.concatenate([np.zeros(3200), y, np.zeros(3200)])       # room before and after, or the first sound is lost
    y = (y - y.mean()) / (y.std() + 1e-7)
    with torch.no_grad():
        E = torch.log_softmax(net(torch.tensor(y[None], dtype=torch.float32)).logits[0], -1).numpy()
    q = [p for p in ph if p in V]
    miss = [p for p in ph if p not in V]
    S = [BL]
    for p in q:
        S += [V[p], BL]
    T, N = len(E), len(S)                                        # the best path through sound, gap, sound, gap ...
    D, K = np.full((T, N), -1e9), np.zeros((T, N), int)
    D[0, 0], D[0, 1] = E[0, BL], E[0, S[1]]
    e = E[:, S]
    for t in range(1, T):
        c = np.stack([D[t - 1], np.r_[-1e9, D[t - 1, :-1]], np.r_[-1e9, -1e9, D[t - 1, :-2]]])
        for n in range(2, N):
            if S[n] == BL or S[n] == S[n - 2]:
                c[2, n] = -1e9
        K[t] = c.argmax(0)
        D[t] = c.max(0) + e[t]
    n = N - 1 if D[-1, -1] > D[-1, -2] else N - 2
    path = []
    for t in range(T - 1, -1, -1):
        path.append(n)
        n -= K[t, n]
    path = np.array(path[::-1])
    h = len(y) / 16000 / T
    on = [np.where(path == 2 * k + 1)[0] for k in range(len(q))]
    a = [float(o[0]) * h - .2 for o in on]
    z = [float(o[-1] + 1) * h - .2 for o in on]
    b = [min(a[k + 1] if k + 1 < len(a) else 9e9, z[k] + .16) for k in range(len(a))]       # a sound lasts until the next one, at most .16 s after it was last heard
    OUT[i] = [[p, round(u, 3), round(v, 3)] for p, u, v in zip(q, a, b)]
    sc = np.mean([E[o, V[p]].max() for p, o in zip(q, on)])
    print(i, f'{len(q)} sounds, sure {np.exp(sc):.2f}', 'NOT KNOWN ' + ' '.join(miss) if miss else '', flush=True)
json.dump(OUT, open(B + '/lips.json', 'w'), ensure_ascii=False)
