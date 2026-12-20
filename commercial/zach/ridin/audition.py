"""Voice audition: the same 4 bars (2 hook lines, 2 verse lines) in several voices, over the user's instrumental, with
the measured vocal chain. Voices play in order with a bar of beat between them.

    python3 audition.py <kokoro_dir> <instrumental.wav> OUT.mp3 [voice ...]"""
import subprocess
import sys

import numpy as np
import soundfile as sf
from scipy import signal

import flow

BAR, T0 = 1.6486, 4.12            # the user's instrumental grid (rap.py)
HOOK_SRC_BAR = 16                 # hook section of the instrumental
LINES = [('hook', "They see him rollin', they starin'"), ('hook', "Chip in his skull, and he ain't carin'"),
         ('verse1', "Patient twenty-two got a computer in the dome,"),
         ('verse1', "Robot did the drillin', he was back by dinner, home.")]


def main():
    kdir, inst_path, out = sys.argv[1:4]
    voices = sys.argv[4:] or ['am_puck', 'am_fenrir', 'am_michael', 'am_eric', 'am_liam', 'am_onyx']
    inst, isr = sf.read(inst_path, dtype='float32')
    inst = inst.mean(1) if inst.ndim == 2 else inst
    inst = signal.resample_poly(inst, flow.SR, isr).astype(np.float32)
    f = flow.Flow(kdir, BAR)
    sr = flow.SR
    per = 5                                           # 4 rap bars + 1 bar of beat
    total = int((len(voices) * per * BAR + 2) * sr)
    beat = np.zeros(total, np.float32)
    vox = np.zeros(total, np.float32)
    src0 = int((T0 + HOOK_SRC_BAR * BAR) * sr)
    for vi, voice in enumerate(voices):
        t0 = vi * per * BAR
        seg = inst[src0:src0 + int(per * BAR * sr)]
        i = int(t0 * sr)
        beat[i:i + len(seg)] += seg[:total - i]
        for li, (kind, text) in enumerate(LINES):
            slots = flow.TEMPLATES[kind][li % len(flow.TEMPLATES[kind])]
            a, off = f.line(text, slots, voice)
            j = int((t0 + li * BAR + off) * sr)
            vox[j:j + len(a)] += a[:total - j]
        print(voice, 'done', flush=True)
    v = flow.chain(vox)
    v *= flow.band_rms(beat) * 10 ** (3 / 20) / flow.band_rms(v)      # +3 dB over the beat at 0.4-3.2 kHz, as measured
    mix = beat + v
    mix *= 0.89 / np.abs(mix).max()
    sf.write(out.replace('.mp3', '.wav'), mix, sr)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', out.replace('.mp3', '.wav'), '-ar', '44100', '-b:a', '256k', out],
                   check=True)
    for vi, voice in enumerate(voices):
        print(f'{vi * per * BAR:5.1f}s  {voice}')


if __name__ == '__main__':
    main()
