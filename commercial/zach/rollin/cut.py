"""The 2:00 cut of the Suno track "Dead Man Rollin'" (the user's file, not committed).

    python3 cut.py SONG.m4a OUT.wav   -> OUT.wav and cut.json (segments, song->video time map)

Grid measured from the song: 68.1 BPM, bar 3.5236 s, first downbeat at 0.4405 s; every lyric line starts with a
one-beat pickup. Splices sit 1.1 s before a downbeat (after the previous line's "nah", before the next pickup) and
join points with the same musical position, so the beat never breaks. 40 ms crossfades.
  intro + hook (first half) | verse 1 | final hook (first half) | outro"""
import json
import subprocess
import sys

import numpy as np
import soundfile as sf

BAR, D0 = 3.5236, 0.4405
SPLICE = 1.1


def db(k):
    return D0 + k * BAR


SEGMENTS = [  # (song start, song end, label)
    (db(2), db(12) - SPLICE, 'intro + hook'),
    (db(16) - SPLICE, db(32) - SPLICE, 'verse 1'),
    (db(60) - SPLICE, db(64) - SPLICE, 'hook'),
    (db(68) - SPLICE, 257.12, 'outro'),
]


def main():
    song, out = sys.argv[1], sys.argv[2]
    wav = out + '.src.wav'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', song, '-ar', '48000', '-ac', '2', wav], check=True)
    x, sr = sf.read(wav, dtype='float32')
    xf = int(0.04 * sr)
    parts, t, segs = [], 0.0, []
    for a, b, label in SEGMENTS:
        seg = x[int(a * sr) - xf // 2:int(b * sr) + xf // 2].copy()
        ramp = np.linspace(0, 1, xf)[:, None]
        if parts:
            seg[:xf] *= ramp
            parts[-1][-xf:] *= ramp[::-1]
            parts[-1] = np.concatenate([parts[-1][:-xf], parts[-1][-xf:] + seg[:xf]])
            seg = seg[xf:]
        parts.append(seg)
        segs.append({'label': label, 'song': [round(a, 3), round(b, 3)], 'video': [round(t, 3), round(t + b - a, 3)]})
        t += b - a
    y = np.concatenate(parts)
    y[-int(3 * sr):] *= np.linspace(1, 0, int(3 * sr))[:, None]
    sf.write(out, y, sr)
    json.dump({'bar': BAR, 'downbeat0': D0, 'segments': segs, 'duration': round(len(y) / sr, 3)},
              open(out.rsplit('/', 1)[0] + '/cut.json', 'w'), indent=1)
    print('cut %.2f s' % (len(y) / sr), [s['video'] for s in segs])


if __name__ == '__main__':
    main()
