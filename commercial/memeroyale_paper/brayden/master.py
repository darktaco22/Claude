"""python3 master.py [OUT.wav] : scenes 1-9 one after the other, one plain gain and a limiter for all of them (the pauses stay as quiet as they are), the game's cold open in front -> /root/bray/film/episode.wav"""
import json
import subprocess
import sys
import numpy as np
import soundfile as sf
F = '/root/bray/film/'
x = np.concatenate([sf.read(f'{F}raw{n}.wav')[0] for n in range(1, 10)])
sf.write(F + 'all.wav', x, 48000, subtype='FLOAT')
o = subprocess.run(['ffmpeg', '-hide_banner', '-y', '-i', F + 'all.wav', '-af', 'loudnorm=I=-14.5:TP=-1.5:LRA=11:print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr
q = json.loads(o[o.rindex('{'):])
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', F + 'all.wav', '-af', f"volume={-14.5 - float(q['input_i']):.2f}dB,alimiter=limit=.82:attack=2:release=80:level=0", '-ar', '48000', F + 'lev.wav'], check=True)
y = np.concatenate([sf.read(F + 'cold.wav')[0], sf.read(F + 'lev.wav')[0]])
sf.write(sys.argv[1] if len(sys.argv) > 1 else F + 'episode.wav', y, 48000)
print('episode', round(len(y) / 48000, 3), 's, in', q['input_i'], q['input_tp'], q['input_lra'])
