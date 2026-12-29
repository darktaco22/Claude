"""/root/qtts/bin/python say.py TAKES : every line of lines.py in its character's reference voice -> /root/bray/vq/<id>_<take>.wav (skips what exists)."""
import os
import sys
import time
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'rejected')]
import soundfile as sf
import torch
from qwen_tts import Qwen3TTSModel
from refs import REF
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lines import L
O = '/root/bray/vq'
os.makedirs(O, exist_ok=True)
torch.set_num_threads(4)
m = Qwen3TTSModel.from_pretrained('/root/qtts/base', device_map='cpu', dtype=torch.float32)
AS = dict(BONKTV='BONK', APU='APU')
P = {w: m.create_voice_clone_prompt(ref_audio=f'/root/rej/ref/{w}_{k}.wav', ref_text=REF[w])[0] for w, k in dict(PEPE=0, CHILL=0, APU=1, BONK=1).items()}
for k in map(int, sys.argv[1].split(',')):
    todo = sorted((i for i in L if L[i][0] != 'DIANE' and not os.path.exists(f'{O}/{i}_{k}.wav')), key=lambda i: len(L[i][1]))
    for q in range(0, len(todo), 6):
        b, t = todo[q:q + 6], time.time()
        torch.manual_seed(900 + 13 * k + q)
        w, sr = m.generate_voice_clone(text=[L[i][1] for i in b], language=['English'] * len(b), voice_clone_prompt=[P[AS.get(L[i][0], L[i][0])] for i in b], max_new_tokens=int(30 + 1.35 * max(len(L[i][1]) for i in b)),
                                       do_sample=True, temperature=(.8, .95, 1.05)[k % 3], top_p=1.0, repetition_penalty=1.05)
        for i, x in zip(b, w):
            sf.write(f'{O}/{i}_{k}.wav', x, sr)
        print(k, b, [round(len(x) / sr, 1) for x in w], round(time.time() - t), 's', flush=True)
