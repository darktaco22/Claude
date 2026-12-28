"""python3 sample.py OUT.mp4 : the locked voices, dry (no music), as they are and sped up a little"""
import os
import subprocess
import sys

import numpy as np
import soundfile as sf

import card
SEQ = [('a01', 0, .3), ('a02', 0, .2), ('a03', 1, .25), ('a04', 1, .1), ('a05', 0, .15), ('a06', 0, .35), ('a07', 0, .2), ('a08', 0, .5), ('a09', 0, .25), ('b01', 0, .9), ('b10', 0, .4), ('b11', 1, .2), ('b16', 1, .5),
       ('d02', 0, .9), ('d05', 0, .4), ('d06', 0, .3), ('d07', 1, .3), ('d08', 0, .5), ('d09', 0, .3), ('q09', 0, .9), ('q11', 0, .4), ('q17', 0, .5), ('q18', 1, .25)]
SR, out, t, J = 48000, [], .0, dict(lines={}, scenes={}, biz=[])
import script
for nm, r in (('A: PLAIN', 1.0), ('B: SPED UP A LITTLE', 1.09)):
    J['scenes']['0 ' + nm] = t
    J['biz'].append((t, 1.6, nm.replace(':', ' =').lower()))
    t += 1.6
    out.append(np.zeros(int(1.6 * SR)))
    for i, k, gap in SEQ:
        q = f'/root/rej/s_{i}.wav'
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'/root/rej/vq3/{i}_{k}.wav', '-af',
                        f'silenceremove=start_periods=1:start_threshold=-42dB,areverse,silenceremove=start_periods=1:start_threshold=-42dB,areverse,asetrate={int(24000 * r)},aresample={SR},highpass=f=90,equalizer=f=3000:t=q:w=1:g=2,acompressor=threshold=-20dB:ratio=3:attack=5:release=90,loudnorm=I=-16:TP=-1.5:LRA=7',
                        '-ar', str(SR), '-ac', '1', q], check=True)
        x, _ = sf.read(q)
        os.remove(q)
        out += [np.zeros(int(gap * SR)), x]
        t += gap
        J['lines'][(i, nm)] = (t, len(x) / SR)
        t += len(x) / SR
    out.append(np.zeros(SR))
    t += 1
J['end'] = t
sf.write('/root/rej/sample.wav', np.concatenate(out), SR)
card.L = {k: script.L[k[0]] for k in J['lines']}
card.video(J, '/root/rej/sample.wav', sys.argv[1])
print(round(t, 1), 's')
