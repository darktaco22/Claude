"""No-cursing cut of film 3's narration (the user, 2026-12-20: "make the same one with no cursing").

    python3 clean_vo.py <kokoro_dir> <vo3_dir> <out_dir> [speed]      -> out_dir/vo.wav + vo.json

Only the four lines that swear are re-voiced (same Kokoro voice and speed as script.py); each is dropped into the
same slot of the original vo.wav so every shot, sound effect and caption keeps its timing. A new line may run a little
longer than the old one: it may eat into the line's own beat, but never past 70% of it, or it is sped up to fit.
The picture changes too: the x4 bubble reads HOLY COW (build the launch set with F3_CLEAN=1, see HANDOFF.md)."""
import json
import os
import sys

import numpy as np
import soundfile as sf

CLEAN = {
    'r5': ('Zach says: forget it. Drill me.', 'Zach says: "Forget it. Drill me."'),
    'f2': ('Somewhere, a twelve year old is getting his butt kicked.',
           'Somewhere, a 12-year-old is getting his butt kicked.'),
    'h5': ('And now. A man cleaning his living room. With his actual thoughts.',
           'And now: a man cleaning his living room. With his actual thoughts.'),
    'k4': ('Holy cow.', 'Holy cow.'),
}


def trim(a, sr):
    env = np.abs(a) > 0.01
    i0, i1 = (np.argmax(env), len(a) - np.argmax(env[::-1])) if env.any() else (0, len(a))
    return a[max(0, i0 - int(0.02 * sr)):min(len(a), i1 + int(0.06 * sr))]


def main():
    from kokoro_onnx import Kokoro
    kdir, src, out = sys.argv[1], sys.argv[2], sys.argv[3]
    speed = float(sys.argv[4]) if len(sys.argv) > 4 else 1.2
    os.makedirs(out, exist_ok=True)
    k = Kokoro(os.path.join(kdir, 'kokoro-v1.0.onnx'), os.path.join(kdir, 'voices-v1.0.bin'))
    vo, sr = sf.read(os.path.join(src, 'vo.wav'), dtype='float32')
    meta = json.load(open(os.path.join(src, 'vo.json')))
    for l in meta['lines']:
        if l['id'] not in CLEAN:
            continue
        spoken, cap = CLEAN[l['id']]
        room = (l['end'] - l['start']) + 0.7 * l['beat']
        sp = speed
        for _ in range(6):
            a, sr2 = k.create(spoken, voice='am_michael', speed=sp, lang='en-us')
            assert sr2 == sr
            a = trim(a.astype(np.float32), sr)
            if len(a) / sr <= room:
                break
            sp *= (len(a) / sr) / room * 1.02
        dur = len(a) / sr
        i0, i1 = int(l['start'] * sr), int(l['end'] * sr)
        vo[i0:i1] = 0
        vo[i0:i0 + len(a)] = a[:len(vo) - i0]
        words = cap.split()
        w = np.array([len(x) + 2 for x in words], float)
        edges = np.concatenate([[0], np.cumsum(w) / w.sum()]) * dur
        t = l['start']
        print('%s: %.2f s -> %.2f s (room %.2f, speed %.2f)  %s' % (l['id'], l['end'] - l['start'], dur, room, sp, cap))
        l.update(text=cap, end=round(t + dur, 3),
                 words=[{'w': x, 's': round(t + edges[j], 3), 'e': round(t + edges[j + 1], 3)} for j, x in enumerate(words)])
    sf.write(os.path.join(out, 'vo.wav'), vo, sr)
    json.dump(meta, open(os.path.join(out, 'vo.json'), 'w'), indent=1)
    print('clean narration written to', out)


if __name__ == '__main__':
    main()
