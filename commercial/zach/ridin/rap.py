"""Zach "Rollin'" parody, v1: narrator (Kokoro am_michael, third person, no Zach voice) rapping on the bar grid of the
instrumental the user supplied (their screen recording; the audio is never committed).

    python3 rap.py <kokoro_dir> <instrumental.wav> <out_dir>      -> rollin.wav, rollin.mp3, rollin.json (line timings)

Grid measured from the user's recording: 145.6 BPM (one bar = 1.6486 s), first downbeat at 4.12 s; the arrangement
cycles every 40 bars (8 intro, 8 breakdown + crash, 8, 16, 8, ...). Each lyric line takes one bar: its first half
starts on beat 1, its second half on beat 3. Kokoro's own speed is set per half so it fills about two beats without
stretching artifacts."""
import json
import os
import subprocess
import sys

import numpy as np
import soundfile as sf
from scipy import signal

BAR = 1.6486
T0 = 4.12
BEAT = BAR / 4
SR = 24000

HOOK = [
    ("They see him rollin',", "they starin'", None),
    ("Chip in his skull,", "and he ain't carin'", None),
    ("Waitin' to catch him typin'", "with his fingers", 'nah'),
    ("Waitin' to catch him typin'", "with his fingers", 'nah'),
]
INTRO = ['Ladies and gentlemen.', None, 'Patient number twenty-two.', None, 'No hands.', None, 'Dead Man Rollin.', None]
BRIDGE = ['Fun fact.', None, "He's not typing this.", None, "He's thinking it.", None, 'Run it back.', None]
VERSE1 = [
    ("Patient twenty-two got", "a computer in the dome,"),
    ("Robot did the drillin',", "he was back by dinner, home."),
    ("Doc said A-L-S,", "he said cool, what's next?"),
    ("Now he move the mouse with his mind,", "and he don't even flex."),
    ("They called it telepathy,", "he called it a Tuesday,"),
    ("Cleared the whole lobby,", "took a nap by noon, ay."),
    ("Y'all say hands-free", "like it's somethin' brand new,"),
    ("His hands been on vacation", "since before it was cool."),
    ("Cop pull him over,", "keep your hands where I can see 'em!"),
    ("He said officer, respectfully,", "I'd love to free 'em."),
    ("He don't text and drive,", "he just think and drive,"),
    ("Lane change on a thought,", "turn signal on a vibe."),
    ("Wheelchair sittin' low,", "got the rims on chrome,"),
    ("Battery on ninety,", "he could roll to Rome."),
    ("Chip blinkin' blue", "like a cop in the mirror,"),
    ("Every time he think,", "the whole picture get clearer."),
]
VERSE2 = [
    ("Twelve-year-old on the headset,", "screamin' at his mama,"),
    ("Got deleted by a man", "with zero thumbs. Drama."),
    ("Controller through the drywall,", "little man turned red,"),
    ("He ain't never touched a button,", "did it all in his head."),
    ("Nurse said get some rest,", "he said I'm on a heater,"),
    ("Thirty kills deep", "and he ain't touch the keyboard either."),
    ("Robot vacuum doin' laps", "and he ain't lift a finger,"),
    ("Literally can't,", "that's the joke, let it linger."),
    ("Got a coin with his name on it,", "call it D-M-R,"),
    ("Medical bills so high", "it's cheaper bein' a star."),
    ("Eighty thousand dollars", "in a couple of days,"),
    ("Strangers pulled up", "like a Sunday parade."),
    ("They call him Dead Man Rollin',", "but he louder than you,"),
    ("The whole internet watchin'", "what his brain 'bout to do."),
    ("Doctors said slow down,", "he said I'm in a chair,"),
    ("Slowest I been goin',", "and I'm still everywhere."),
]

# (source bar range of the instrumental, vocal content for those bars)
PLAN = [
    ((4, 8), 'instrumental', None),
    ((8, 16), 'spoken', INTRO),
    ((16, 24), 'hook', HOOK + HOOK),
    ((24, 40), 'verse', VERSE1),
    ((40, 48), 'hook', HOOK + HOOK),
    ((48, 56), 'spoken', BRIDGE),
    ((56, 72), 'verse', VERSE2),
    ((16, 24), 'hook', HOOK + HOOK),
    ((48, 51), 'outro', None),
]


def trim(a):
    e = np.abs(a) > 0.008
    if not e.any():
        return a
    i0, i1 = np.argmax(e), len(a) - np.argmax(e[::-1])
    return a[max(0, i0 - int(0.01 * SR)):i1 + int(0.03 * SR)]


class Voice:
    def __init__(self, kdir):
        from kokoro_onnx import Kokoro
        self.k = Kokoro(os.path.join(kdir, 'kokoro-v1.0.onnx'), os.path.join(kdir, 'voices-v1.0.bin'))

    def say(self, text, target=None, voice='am_michael', speed=1.15, lo=1.0, hi=2.0):
        a, _ = self.k.create(text, voice=voice, speed=speed, lang='en-us')
        a = trim(a.astype(np.float32))
        if target:
            for _ in range(3):                      # refit the speed so the phrase fills the slot
                want = min(hi, max(lo, speed * (len(a) / SR) / target))
                if abs(want - speed) < 0.03:
                    break
                speed = want
                a, _ = self.k.create(text, voice=voice, speed=speed, lang='en-us')
                a = trim(a.astype(np.float32))
        return a, speed


def place(buf, x, t, g=1.0):
    i = int(t * SR)
    x = x[:max(0, len(buf) - i)]
    buf[i:i + len(x)] += x * g


def vocal_chain(v):
    v = signal.sosfilt(signal.butter(2, 110, 'high', fs=SR, output='sos'), v)
    env = np.sqrt(signal.sosfilt(signal.butter(1, 15, 'low', fs=SR, output='sos'), v ** 2) + 1e-9)
    gain = np.minimum(1, (0.08 / env) ** 0.5)       # soft 2:1 compression above the threshold
    v = np.tanh(2.0 * v * gain) / 2.0
    return v


def main():
    kdir, inst_path, out = sys.argv[1:4]
    os.makedirs(out, exist_ok=True)
    inst, isr = sf.read(inst_path, dtype='float32')
    if inst.ndim == 2:
        inst = inst.mean(1)
    if isr != SR:
        inst = signal.resample_poly(inst, SR, isr).astype(np.float32)
    voice = Voice(kdir)
    xf = int(0.015 * SR)
    music, vox, dub, timeline, t = [], None, None, [], 0.0
    total = sum(b - a for (a, b), _, _ in PLAN) * BAR + 8
    vox = np.zeros(int(total * SR), np.float32)
    dub = np.zeros_like(vox)
    for (b0, b1), kind, content in PLAN:
        seg = inst[int((T0 + b0 * BAR) * SR) - xf:int((T0 + b1 * BAR) * SR) + xf].copy()
        seg[:xf] *= np.linspace(0, 1, xf)
        seg[-xf:] *= np.linspace(1, 0, xf)
        if kind == 'outro':
            seg = np.concatenate([seg, inst[int((T0 + b1 * BAR) * SR) + xf:int((T0 + b1 * BAR + 3) * SR) + xf]])
            seg *= np.concatenate([np.ones(len(seg) - int(4 * SR)), np.linspace(1, 0, int(4 * SR))])
        music.append((t, seg))
        for k in range(b1 - b0):
            tb = t + k * BAR
            if kind == 'spoken' and content[k]:
                a, sp = voice.say(content[k], voice='am_onyx', speed=0.95)
                place(vox, a, tb + 0.05, 0.9)
                timeline.append({'t': round(tb, 3), 'kind': kind, 'text': content[k]})
            elif kind in ('hook', 'verse'):
                line = content[k]
                h1, h2 = line[0], line[1]
                slot2 = 2 * BEAT * (0.72 if (kind == 'hook' and line[2]) else 0.95)
                a1, s1 = voice.say(h1, 2 * BEAT * 0.95)
                a2, s2 = voice.say(h2, slot2)
                place(vox, a1, tb)
                place(vox, a2, tb + 2 * BEAT)
                if kind == 'hook':                    # the hook is doubled, a little late and darker, like a stack
                    d1, _ = voice.say(h1, len(a1) / SR, voice='am_fenrir', speed=s1)
                    d2, _ = voice.say(h2, len(a2) / SR, voice='am_fenrir', speed=s2)
                    place(dub, d1, tb + 0.018, 0.55)
                    place(dub, d2, tb + 2 * BEAT + 0.018, 0.55)
                    if line[2]:
                        n, _ = voice.say(line[2], voice='am_onyx', speed=1.0)
                        place(dub, n, tb + 3.5 * BEAT, 0.8)
                timeline.append({'t': round(tb, 3), 'kind': kind, 'text': f'{h1} {h2}', 'speeds': [round(s1, 2), round(s2, 2)],
                                 'fill': [round(len(a1) / SR / (2 * BEAT), 2), round(len(a2) / SR / (2 * BEAT), 2)]})
        t += (b1 - b0) * BAR
    n = int((t + 7) * SR)
    mix_m = np.zeros(n, np.float32)
    for t0, seg in music:
        place(mix_m, seg, t0)
    v = vocal_chain(vox + dub)[:n]
    # reverb tail on the vocal, short
    ir = np.random.default_rng(22).standard_normal(int(0.6 * SR)) * np.exp(-8 * np.arange(int(0.6 * SR)) / (0.6 * SR))
    ir /= np.sqrt((ir ** 2).sum())
    v = v + signal.fftconvolve(v, ir)[:n] * 0.12
    def rms(x):
        x = x[np.abs(x) > 1e-4]
        return np.sqrt((x ** 2).mean()) if len(x) else 1e-9
    v *= (rms(mix_m) * 10 ** (5 / 20)) / rms(v)      # vocal about 5 dB over the beat
    mix = mix_m + v
    end = np.max(np.nonzero(np.abs(mix) > 1e-4)) + int(0.2 * SR)
    mix = mix[:end]
    mix *= 0.89 / np.abs(mix).max()
    sf.write(os.path.join(out, 'rollin.wav'), mix, SR)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', os.path.join(out, 'rollin.wav'), '-ar', '44100', '-b:a', '256k',
                    os.path.join(out, 'rollin.mp3')], check=True)
    json.dump({'bar': BAR, 'lines': timeline, 'duration': round(len(mix) / SR, 2)}, open(os.path.join(out, 'rollin.json'), 'w'), indent=1)
    lv = 20 * np.log10(rms(v[:end] * 0.89 / np.abs(mix_m + v).max()))
    print('rollin %.1f s, %d lines; vocal ~5 dB over the beat (unlistened)' % (len(mix) / SR, len(timeline)))


if __name__ == '__main__':
    main()
