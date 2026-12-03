#!/usr/bin/env python3
"""Stitch the sequence 2 animatic (train roof fight + Swordcat on the rear car) with its sound and the w30 line.
    python3 animatic3_seq2.py ROOF_DIR SWORD_DIR OUT.mp4 [EVERY]   (frames rendered with render3.py EVERY=N)"""
import json
import os
import subprocess
import sys

import numpy as np
import soundfile as sf

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import sfx3  # noqa: E402

roof_dir, sword_dir, out = sys.argv[1:4]
every = int(sys.argv[4]) if len(sys.argv) > 4 else 2
ursa_dir = sys.argv[5] if len(sys.argv) > 5 else None      # optional: the Ursazilla finale after Swordcat
fps = 24.0 / every
sr = 48000
tmp = os.path.join(os.path.dirname(os.path.abspath(out)), '_anim2_list')
os.makedirs(tmp, exist_ok=True)
for f in os.listdir(tmp):
    os.remove(os.path.join(tmp, f))
parts = []
files = []
SEQ2 = [(roof_dir, 'edl_roof.json', sfx3.roof), (sword_dir, 'edl_sword.json', sfx3.sword)]
if ursa_dir:
    SEQ2.append((ursa_dir, 'edl_ursa.json', sfx3.ursa))
for d, edl, fx in SEQ2:
    E = json.load(open(os.path.join(HERE, edl)))
    fs = [os.path.join(d, f) for f in sorted(os.listdir(d)) if f.endswith('.jpg')]
    parts.append((len(files) / fps, E, fx(E, sr)))
    files += fs
for i, f in enumerate(files):
    os.symlink(f, os.path.join(tmp, 'a%05d.jpg' % i))
dur = len(files) / fps
audio = np.zeros(int(dur * sr) + sr, np.float32)
for t0, E, a in parts:
    s0 = int(t0 * sr)
    n = min(len(a), len(audio) - s0)
    audio[s0:s0 + n] += a[:n]
    for c in E.get('cues', []):
        k = next(i for i, (si, u, t) in enumerate(E['frames']) if t >= c['t'])
        v, r = sf.read(os.path.join(HERE, 'pack', 'vo', c['id'] + '.wav'), dtype='float32')
        v = np.interp(np.linspace(0, len(v) - 1, int(len(v) * sr / r)), np.arange(len(v)), v).astype(np.float32)
        v0 = s0 + int(k / 24.0 * sr)
        audio[v0:v0 + len(v)] += 1.4 * v[:len(audio) - v0]
audio = np.tanh(audio).astype(np.float32)
wav = os.path.join(tmp, 'audio.wav')
sf.write(wav, audio, sr)
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', str(fps), '-i', os.path.join(tmp, 'a%05d.jpg'),
                '-i', wav, '-vf', 'scale=960:540:flags=lanczos', '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '20',
                '-c:a', 'aac', '-shortest', out], check=True)
print('animatic', out, '%.1f s' % dur, len(files), 'frames')
