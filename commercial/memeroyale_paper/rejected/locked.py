"""/root/qtts/bin/python locked.py [id,id] : every line in its character's own recorded reference (refs.py), Qwen3-TTS 0.6B Base -> /root/rej/vq3/<id>_<take>.wav. The references are our own invented
voices, never a real person's recording. CAST = which reference take won. TAKES=0,1,2  HEAT=.9. Exit 3 = out of budget, run again."""
import os
import sys
import time

import soundfile as sf
import torch
from qwen_tts import Qwen3TTSModel

from refs import REF
from script import L
OUT, B = os.environ.get('OUT', '/root/rej/vq3'), int(os.environ.get('BATCH', 6))
CAST = dict(APU=1, BONK=1, CARD=1, TOLY=0)                     # Toly: the user's pick
CAST.update({k: int(v) for k, v in (q.split('=') for q in os.environ.get('CASTX', '').split(',') if q)})
AS = dict(FAN='BONK', WOMAN='APU', MOM='APU', BRO='KYLE')
if __name__ == '__main__' and sys.argv[1:2] == ['try']:
    # locked.py try WHO=k,k,k id,id : the same lines in several references -> OUT/<id>_<k>.wav
    os.makedirs(OUT, exist_ok=True)
    torch.set_num_threads(4)
    m = Qwen3TTSModel.from_pretrained('/root/qtts/base', device_map='cpu', dtype=torch.float32)
    for spec, ids in zip(sys.argv[2::2], sys.argv[3::2]):
        w, ks = spec.split('=')
        for k in ks.split(','):
            v = m.create_voice_clone_prompt(ref_audio=f'/root/rej/ref/{w}_{k}.wav', ref_text=REF[w])[0]
            b, t = ids.split(','), time.time()
            torch.manual_seed(77 + int(k))
            x, sr = m.generate_voice_clone(text=[L[i][1] for i in b], language=['English'] * len(b), voice_clone_prompt=[v] * len(b), max_new_tokens=150, do_sample=True, temperature=.8, top_p=1.0, repetition_penalty=1.05)
            for i, y in zip(b, x):
                sf.write(f'{OUT}/{i}_{k}.wav', y, sr)
            print(w, k, [round(len(y) / sr, 1) for y in x], round(time.time() - t), 's', flush=True)
elif __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    torch.set_num_threads(4)
    m = Qwen3TTSModel.from_pretrained('/root/qtts/base', device_map='cpu', dtype=torch.float32)
    P, T0 = {}, time.time()
    ids = sys.argv[1].split(',') if len(sys.argv) > 1 else list(L)

    def voice(w):
        w = AS.get(w, w)
        if w not in P:
            P[w] = m.create_voice_clone_prompt(ref_audio=f'/root/rej/ref/{w}_{CAST.get(w, 0)}.wav', ref_text=REF[w])[0]
        return P[w]
    for k in map(int, os.environ.get('TAKES', '0,1').split(',')):
        todo = sorted((i for i in ids if not os.path.exists(f'{OUT}/{i}_{k}.wav')), key=lambda i: len(L[i][1]))
        for q in range(0, len(todo), B):
            if time.time() - T0 > float(os.environ.get('BUDGET', 6600)):
                print('RELAUNCH')
                sys.exit(3)
            b, t = todo[q:q + B], time.time()
            torch.manual_seed(500 + 31 * k + sum(map(ord, ''.join(b))))
            w, sr = m.generate_voice_clone(text=[L[i][1] for i in b], language=['English'] * len(b), voice_clone_prompt=[voice(L[i][0]) for i in b],
                                           max_new_tokens=int(30 + 1.35 * max(len(L[i][1]) for i in b)), do_sample=True, temperature=float(os.environ.get('HEAT', .9)), top_p=1.0, repetition_penalty=1.05)
            for i, x in zip(b, w):
                sf.write(f'{OUT}/{i}_{k}.wav', x, sr)
            print(k, b, [round(len(x) / sr, 1) for x in w], round(time.time() - t), 's', round(time.time() - T0), 's total', flush=True)
