#!/usr/bin/env python3
"""Finish THE MEMETRIX III sequences 1+2 from the final frames: picture + sound, graded and letterboxed.

    python3 finish3.py FRAMES_ROOT OUT.mp4        (FRAMES_ROOT/{opening,raid,roof,sword}/f#####.jpg, every film frame)

Picture: the four sequences back to back at 24 fps, upscaled 1280x720 -> 1920x1080 (lanczos), a filmic grade (gentle
S-curve, cool shadows / warm highlights, a touch of saturation), soft bloom, vignette, fine grain, 2.39:1 letterbox.
Sound (48 kHz): sfx3.opening / raid / roof / sword beds and hits per sequence, the dialogue at its cues (the expressive
takes in pack/vo), soft-clipped. Refuses to run if any film frame is missing.
"""
import json
import os
import subprocess
import sys

import numpy as np
import soundfile as sf

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import sfx3  # noqa: E402

SEQS = [('opening', sfx3.opening), ('raid', sfx3.raid), ('roof', sfx3.roof), ('sword', sfx3.sword)]
if os.environ.get('WITH_URSA'):
    SEQS.append(('ursa', sfx3.ursa))
if os.environ.get('WITH_SHRINE'):                                     # sequence 3: the legend + the stair fight
    SEQS += [('shrine', sfx3.shrine), ('stairfight', sfx3.stairfight)]
if os.environ.get('WITH_CAPIT'):                                      # sequence 4: Capitulation Street
    SEQS.append(('capitulation', sfx3.capitulation))
if os.environ.get('WITH_DOGFIGHT'):                                    # sequence 5: the Sky Docks dogfight
    SEQS.append(('dogfight', sfx3.dogfight))
if os.environ.get('WITH_SELLWALL'):                                   # sequence 6: the Sell Wall
    SEQS += [('sellwall', sfx3.sellwall), ('sellwall_b', sfx3.sellwall_b), ('sellwall_c', sfx3.sellwall_c),
             ('sellwall_d', sfx3.sellwall_d)]
if os.environ.get('WITH_DESERT'):                                     # sequence 7: the Crystal Desert
    SEQS.append(('desert', sfx3.desert))
if os.environ.get('WITH_COLD'):                                       # 0: the cold open + the 2D titles, up front
    SEQS[:0] = [('coldopen', sfx3.coldopen), ('title', sfx3.title)]
if os.environ.get('WITH_END'):                                        # the closing cards + the post-credits button
    SEQS += [('closing', sfx3.closing), ('postcredits', sfx3.postcredits)]
FPS = 24
SR = 48000
# per-sequence corrections, applied only on that sequence's frames before the common grade
SEQ_FIX = {
    # the Sky Docks rendered flat magenta (aero-system palette + sky); the script wants golden hour: magenta -> gold
    'dogfight': [('colorchannelmixer=rr=1.0:rg=0.05:rb=0:gr=0.28:gg=0.8:gb=0:br=0:bg=0.12:bb=0.55', 0, None)],
    # the desert's final wide (film frames 414-625): half the frame was flat murky dune in shadow and the sky pale;
    # a graduated darkening of the foreground and a sunrise warmth in the sky put the eye on the crest
    'desert': [("format=gbrp,geq="
                "r='r(X,Y)*(1-0.55*clip((Y/H-0.5)/0.4,0,1))*(1+0.16*clip((0.5-Y/H)/0.5,0,1))':"
                "g='g(X,Y)*(1-0.55*clip((Y/H-0.5)/0.4,0,1))*(1+0.04*clip((0.5-Y/H)/0.5,0,1))':"
                "b='b(X,Y)*(1-0.5*clip((Y/H-0.5)/0.4,0,1))*(1-0.12*clip((0.5-Y/H)/0.5,0,1))'", 414, None)],
}
# first frames that show characters in their rest pose (T-pose) before the mocap blends in: hold the first clean
# frame over them (a still at the head of a cut; no re-render)
SEQ_HOLD = {'sellwall_b': 6, 'sellwall_c': 3}

GRADE = ','.join([
    'scale=1920:1080:flags=lanczos',
    'format=gbrp',                                                   # grade in RGB (a screen blend on YUV chroma = magenta)
    "curves=master='0/0 0.25/0.21 0.5/0.5 0.75/0.79 1/1'",          # gentle S-curve
    'colorbalance=rs=-0.03:bs=0.04:rh=0.03:bh=-0.03',               # cool shadows, warm highlights
    'eq=saturation=1.08',
    'format=gbrp',                                                   # (eq hands back YUV: RGB again for the bloom)
    "split[a][b];[b]gblur=sigma=18,curves=master='0/0 0.6/0.15 1/0.55'[g];[a][g]blend=all_mode=screen:all_opacity=0.35",
    'vignette=angle=PI/5',
    'noise=alls=5:allf=t',
    'drawbox=x=0:y=0:w=iw:h=(ih-iw/2.39)/2:color=black:t=fill',     # 2.39:1 letterbox
    'drawbox=x=0:y=ih-(ih-iw/2.39)/2:w=iw:h=(ih-iw/2.39)/2:color=black:t=fill',
    'format=yuv420p',
])


def main():
    root, out = sys.argv[1:3]
    tmp = os.path.join(os.path.dirname(os.path.abspath(out)), '_finish3')
    os.makedirs(tmp, exist_ok=True)
    for f in os.listdir(tmp):
        os.remove(os.path.join(tmp, f))
    files, audio_parts, t0, fixes = [], [], 0.0, []
    for name, fx in SEQS:
        E = json.load(open(os.path.join(HERE, 'edl_%s.json' % name)))
        n = len(E['frames'])
        want = [os.path.join(root, name, 'f%05d.jpg' % k) for k in range(n)]
        missing = [p for p in want if not os.path.exists(p)]
        if missing:
            sys.exit('%s: %d of %d frames missing (first %s)' % (name, len(missing), n, missing[0]))
        h = SEQ_HOLD.get(name, 0)
        want = [want[h]] * h + want[h:]
        for flt, k0, k1 in SEQ_FIX.get(name, []):                      # (filter, first, last sequence frame)
            k1 = n - 1 if k1 is None else k1
            fixes.append("%s:enable='between(n,%d,%d)'" % (flt, len(files) + k0, len(files) + k1))
        files += want
        a = fx(E, SR)
        cues = E.get('cues', [])
        for c in cues:                                                # dialogue at its cue
            k = next(i for i, (si, u, t) in enumerate(E['frames']) if t >= c['t'])
            v, r = sf.read(os.path.join(HERE, 'pack', 'vo', c['id'] + '.wav'), dtype='float32')
            if v.ndim > 1:
                v = v.mean(axis=1)
            v = np.interp(np.linspace(0, len(v) - 1, int(len(v) * SR / r)), np.arange(len(v)), v).astype(np.float32)
            if c.get('far'):                                          # Mom, upstairs
                v = sfx3.far_voice(v, SR)
            s0 = int(k / FPS * SR)
            if s0 + len(v) > len(a):
                a = np.concatenate([a, np.zeros(s0 + len(v) - len(a), np.float32)])
            crowd = sum(1 for d in cues if abs(d['t'] - c['t']) < 0.5)   # a shout of several voices at once
            a[s0:s0 + len(v)] += 1.3 / np.sqrt(crowd) * v                 # sums to about one loud voice, not seven
        audio_parts.append((t0, a))
        t0 += n / FPS
        print('%-8s %4d frames  %.1f s' % (name, n, n / FPS))
    for i, f in enumerate(files):
        os.symlink(os.path.abspath(f), os.path.join(tmp, 'a%05d.jpg' % i))
    dur = len(files) / FPS
    mix = np.zeros(int(dur * SR) + SR, np.float32)
    for t, a in audio_parts:
        s0 = int(t * SR)
        n = min(len(a), len(mix) - s0)
        mix[s0:s0 + n] += a[:n]
    mix = np.tanh(mix * 0.95).astype(np.float32)
    wav = os.path.join(tmp, 'mix.wav')
    sf.write(wav, mix, SR)
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', str(FPS), '-i', os.path.join(tmp, 'a%05d.jpg'),
                    '-i', wav, '-filter_complex', '[0:v]' + ''.join(f + ',' for f in fixes) + GRADE + '[v]', '-map', '[v]', '-map', '1:a',
                    '-af', 'alimiter=limit=0.8:attack=5:release=60:level=0',     # true peak under -1 dBTP after AAC
                    '-c:v', 'libx264', '-preset', 'slow', '-crf', '20', '-maxrate', '10M', '-bufsize', '20M', '-pix_fmt', 'yuv420p',
                    '-c:a', 'aac', '-b:a', '192k', '-shortest', out], check=True)
    print('FINISHED', out, '%.1f s' % dur)


if __name__ == '__main__':
    main()
