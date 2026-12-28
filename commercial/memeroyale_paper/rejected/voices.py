"""/root/qtts/bin/python voices.py [id,id] : takes of every line -> /root/rej/vq/<id>_<take>.wav (Qwen3-TTS VoiceDesign; written descriptions only). TAKES=0,1  DT=float32 (8 times faster here than bfloat16)  THREADS=4
Lines of one length go together (a batch runs as long as its longest line). Finished takes are skipped, so it can be stopped and run again. Exit 3 = out of budget, run again."""
import os
import sys
import time

import soundfile as sf
import torch
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from qwen_tts import Qwen3TTSModel
import plain
from script import L
WHO, ACT = plain.WHO, plain.ACT
OUT = os.environ.get('OUT', '/root/rej/vq2')
BUDGET = float(os.environ.get('BUDGET', 6600))
if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    torch.set_num_threads(int(os.environ.get('THREADS', 4)))
    m = Qwen3TTSModel.from_pretrained('/root/qtts/vd', device_map='cpu', dtype=getattr(torch, os.environ.get('DT', 'float32')))
    ids = sys.argv[1].split(',') if len(sys.argv) > 1 else list(L)
    T0, B = time.time(), int(os.environ.get('BATCH', 6))
    for k in map(int, os.environ.get('TAKES', '0,1').split(',')):
        todo = sorted((i for i in ids if not os.path.exists(f'{OUT}/{i}_{k}.wav')), key=lambda i: len(L[i][1]))
        for q in range(0, len(todo), B):
            if time.time() - T0 > BUDGET:
                print('RELAUNCH')
                sys.exit(3)
            b, t = todo[q:q + B], time.time()
            n = max(len(L[i][1]) for i in b)
            torch.manual_seed(900 + 31 * k + sum(map(ord, ''.join(b))))
            w, sr = m.generate_voice_design(text=[L[i][1] for i in b], language=['English'] * len(b), instruct=[WHO[L[i][0]] + ' ' + ACT[i] for i in b],
                                            max_new_tokens=int(30 + 1.35 * n), do_sample=True, temperature=float(os.environ.get('HEAT', .8)), top_p=1.0, repetition_penalty=1.05)
            for i, x in zip(b, w):
                sf.write(f'{OUT}/{i}_{k}.wav', x, sr)
            print(k, b, [round(len(x) / sr, 1) for x in w], round(time.time() - t), 's', round(time.time() - T0), 's total', flush=True)
