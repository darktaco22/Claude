#!/usr/bin/env python3
"""Stitch the low-res animatic frames of sequence 1 (opening + raid) into an MP4 with the dialogue placed at its
cues.  python3 animatic3.py OPEN_DIR RAID_DIR OUT.mp4 [EVERY]   (frames rendered with render3.py EVERY=N)"""
import json
import os
import subprocess
import sys

import numpy as np
import soundfile as sf

HERE = os.path.dirname(os.path.abspath(__file__))
op_dir, raid_dir, out = sys.argv[1:4]
every = int(sys.argv[4]) if len(sys.argv) > 4 else 2
fps = 24.0 / every
EO = json.load(open(os.path.join(HERE, 'edl_opening.json')))
VO = json.load(open(os.path.join(HERE, 'pack', 'vo', 'vo.json')))
tmp = os.path.join(os.path.dirname(os.path.abspath(out)), '_anim_list')
os.makedirs(tmp, exist_ok=True)
files = []
for d in (op_dir, raid_dir):
    files += [os.path.join(d, f) for f in sorted(os.listdir(d)) if f.endswith('.jpg')]
for i, f in enumerate(files):
    dst = os.path.join(tmp, 'a%05d.jpg' % i)
    if os.path.lexists(dst):
        os.remove(dst)
    os.symlink(f, dst)
dur = len(files) / fps
sr = 48000
import sfx3  # noqa: E402
ER = json.load(open(os.path.join(HERE, 'edl_raid.json')))
n_op = len([f for f in os.listdir(op_dir) if f.endswith('.jpg')]) / fps        # film seconds of the opening part
audio = np.zeros(int(dur * sr) + sr, np.float32)
fx_op, fx_raid = sfx3.opening(EO, sr), sfx3.raid(ER, sr)
audio[:min(len(fx_op), len(audio))] += fx_op[:len(audio)]
s0 = int(n_op * sr)
audio[s0:s0 + min(len(fx_raid), len(audio) - s0)] += fx_raid[:len(audio) - s0]
for c in EO['cues']:                       # scene time -> first film frame showing it -> film time
    k = next(i for i, (si, u, t) in enumerate(EO['frames']) if t >= c['t'])
    a, r = sf.read(os.path.join(HERE, 'pack', 'vo', c['id'] + '.wav'), dtype='float32')
    a = np.interp(np.linspace(0, len(a) - 1, int(len(a) * sr / r)), np.arange(len(a)), a).astype(np.float32)
    v0 = int(k / 24.0 * sr)
    audio[v0:v0 + len(a)] += 1.4 * a[:len(audio) - v0]
audio = np.tanh(audio).astype(np.float32)
wav = os.path.join(tmp, 'audio.wav')
sf.write(wav, audio, sr)
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', str(fps), '-i', os.path.join(tmp, 'a%05d.jpg'),
                '-i', wav, '-vf', 'scale=960:540:flags=lanczos', '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '20',
                '-c:a', 'aac', '-shortest', out], check=True)
print('animatic', out, '%.1f s' % dur, len(files), 'frames')
