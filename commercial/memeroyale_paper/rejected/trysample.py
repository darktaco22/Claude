"""python3 trysample.py OUT.mp4 : candidates side by side (/root/rej/try), dry, with captions"""
import os
import subprocess
import sys

import numpy as np
import soundfile as sf

import card
import script
PLAN = [('TOLY 1', 2, 'q01 q07 q16'), ('TOLY 2', 0, 'q01 q07 q16'), ('TOLY 3', 1, 'q01 q07 q16')] + [(f'SUNDAR {a}', k, 'd02 d05 d08 d22') for a, k in zip('ABCD', (3, 4, 5, 6))]
SR, out, t, J = 48000, [], .0, dict(lines={}, scenes={}, biz=[])
for nm, k, ids in PLAN:
    J['scenes']['0 ' + nm] = t
    J['biz'].append((t, 1.5, nm))
    t += 1.5
    out.append(np.zeros(int(1.5 * SR)))
    for i in ids.split():
        q = f'/root/rej/s_{i}.wav'
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'/root/rej/try/{i}_{k}.wav', '-af', f'silenceremove=start_periods=1:start_threshold=-42dB,areverse,silenceremove=start_periods=1:start_threshold=-42dB,areverse,aresample={SR},highpass=f=80,acompressor=threshold=-20dB:ratio=3:attack=5:release=90,loudnorm=I=-16:TP=-1.5:LRA=7', '-ar', str(SR), '-ac', '1', q], check=True)
        x, _ = sf.read(q)
        os.remove(q)
        out += [x, np.zeros(int(.4 * SR))]
        J['lines'][(i, nm)] = (t, len(x) / SR)
        t += len(x) / SR + .4
J['end'] = t
sf.write('/root/rej/sample.wav', np.concatenate(out), SR)
card.L = {q: script.L[q[0]] for q in J['lines']}
card.video(J, '/root/rej/sample.wav', sys.argv[1])
print(round(t, 1), 's', {k: round(v, 1) for k, v in J['scenes'].items()})
