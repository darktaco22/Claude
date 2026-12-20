"""Rap flow engine for the Zach "Rollin'" parody.

Each lyric line is synthesized whole (Kokoro, so the phrasing stays natural), its word timings are found with Whisper,
and the line is then time-warped in one pass (Rubber Band --timemap) so that every syllable lands on a 16th-note slot
taken from the original's cadence (flow_templates.json: syllable slots per bar, measured from the user's recording of
the song; timing only, no words).

The vocal chain copies what was measured on the original's vocal against its beat: high-passed below ~180 Hz, level
with the beat at 200-400 Hz and about +3 dB over it from 400 Hz to 3 kHz, a +2.5 dB presence lift around 3.5-6 kHz,
tight compression, a short room."""
import json
import os
import re
import subprocess
import tempfile

import numpy as np
import soundfile as sf
from scipy import signal

SR = 24000
HERE = os.path.dirname(os.path.abspath(__file__))
TEMPLATES = json.load(open(os.path.join(HERE, 'flow_templates.json')))

SYL_OVERRIDE = {'a-l-s': 3, 'd-m-r': 3, "y'all": 1, "'em": 1, 'twenty-two': 3, 'twelve-year-old': 3,
                'hands-free': 2, 'rollin': 2, "rollin'": 2, 'everywhere': 3, 'telepathy': 4, 'literally': 4,
                'respectfully': 4, 'officer': 3, 'vacation': 3, 'medical': 3, 'internet': 3, 'computer': 3}


def syl(word):
    w = word.lower().strip('.,!?:;"')
    if w in SYL_OVERRIDE:
        return SYL_OVERRIDE[w]
    w = re.sub(r"[^a-z]", '', w)
    n = len(re.findall(r'[aeiouy]+', w))
    if w.endswith('e') and n > 1 and not w.endswith(('le', 'ee')):
        n -= 1
    return max(1, n)


def fit_slots(slots, n):
    """n syllables onto a template's slots (16ths, may become 32nds where the line is denser)."""
    s = [float(x) for x in slots] or [0.0]
    while len(s) < n:                                  # split the widest gap
        gaps = np.diff(s + [16.0])
        i = int(np.argmax(gaps))
        s.insert(i + 1, s[i] + max(0.5, round(gaps[i] / 2 * 2) / 2))
    if len(s) > n:                                     # keep the first and last, thin the middle evenly
        idx = np.round(np.linspace(0, len(s) - 1, n)).astype(int)
        s = [s[i] for i in idx]
    return s


class Flow:
    def __init__(self, kdir, bar):
        from kokoro_onnx import Kokoro
        from faster_whisper import WhisperModel
        self.k = Kokoro(os.path.join(kdir, 'kokoro-v1.0.onnx'), os.path.join(kdir, 'voices-v1.0.bin'))
        self.asr = WhisperModel('small.en', device='cpu', compute_type='int8')
        self.bar = bar

    def tts(self, text, voice, speed):
        a, _ = self.k.create(text, voice=voice, speed=speed, lang='en-us')
        a = a.astype(np.float32)
        e = np.abs(a) > 0.006
        i0, i1 = np.argmax(e), len(a) - np.argmax(e[::-1])
        return a[max(0, i0 - int(0.01 * SR)):i1 + int(0.02 * SR)]

    def word_times(self, a, words):
        a16 = signal.resample_poly(a, 2, 3)
        segs, _ = self.asr.transcribe(a16, word_timestamps=True, language='en', initial_prompt=' '.join(words))
        got = [(w.start, w.end) for s in segs for w in s.words]
        if len(got) == len(words):
            return got
        dur = len(a) / SR                               # fall back: spread the words over the clip by syllables
        n = np.array([syl(w) for w in words], float)
        edges = np.concatenate([[0], np.cumsum(n) / n.sum()]) * dur
        return list(zip(edges[:-1], edges[1:]))

    def line(self, text, slots, voice='am_puck', tail=1.6):
        """Render one bar-long line; returns (audio, start offset in seconds from the bar's downbeat)."""
        words = text.split()
        sy = [syl(w) for w in words]
        n = sum(sy)
        tgt = fit_slots(slots, n)
        st = self.bar / 16
        span = (tgt[-1] - tgt[0] + tail) * st
        speed = 1.2
        a = self.tts(text, voice, speed)
        for _ in range(2):                              # natural length close to the slot span, so the warp stays gentle
            want = float(np.clip(speed * (len(a) / SR) / span, 0.9, 2.0))
            if abs(want - speed) < 0.05:
                break
            speed = want
            a = self.tts(text, voice, speed)
        wt = self.word_times(a, words)
        src = []
        for (s, e), k in zip(wt, sy):
            for i in range(k):
                src.append(s + (e - s) * i / k)
        src = np.maximum.accumulate(np.array(src))
        pre = min(0.03, src[0])
        a = a[int((src[0] - pre) * SR):]
        src = src - src[0] + pre
        dst = (np.array(tgt) - tgt[0]) * st + pre
        end_src = len(a) / SR
        end_dst = dst[-1] + max(0.08, min(tail * st, (end_src - src[-1]) * (dst[-1] - dst[0] + 1e-3) / (src[-1] - src[0] + 1e-3)))
        pts = [(0, 0)]
        for s_, d_ in zip(src[1:], dst[1:]):
            if s_ > pts[-1][0] + 0.02 and d_ > pts[-1][1] + 0.02:
                pts.append((s_, d_))
        with tempfile.TemporaryDirectory() as td:
            fi, fo, fm = (os.path.join(td, x) for x in ('in.wav', 'out.wav', 'map.txt'))
            sf.write(fi, a, SR)
            with open(fm, 'w') as f:
                for s_, d_ in pts:
                    f.write(f'{int(s_ * SR)} {int(d_ * SR)}\n')
            subprocess.run(['rubberband', '-q', '--fine', '-D', f'{end_dst:.4f}', '--timemap', fm, fi, fo], check=True,
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            out, _ = sf.read(fo, dtype='float32')
        return out, tgt[0] * st - pre


def chain(v):
    """the measured vocal sound: HPF, presence lift, tight compression, a little grit"""
    v = signal.sosfilt(signal.butter(3, 180, 'high', fs=SR, output='sos'), v)
    pres = signal.sosfilt(signal.butter(2, [3200, 7000], 'band', fs=SR, output='sos'), v)
    v = v + 0.33 * pres                                  # about +2.5 dB at 3.5-6 kHz
    env = np.sqrt(signal.sosfilt(signal.butter(1, 30, 'low', fs=SR, output='sos'), v ** 2) + 1e-10)
    thr = np.percentile(env[env > 1e-3], 40) if (env > 1e-3).any() else 0.05
    v = v * np.minimum(1, (thr / env) ** 0.67)           # ~3:1 above the threshold
    v = np.tanh(1.6 * v / (np.abs(v).max() + 1e-9)) / np.tanh(1.6)
    n = int(0.5 * SR)
    ir = np.random.default_rng(7).standard_normal(n) * np.exp(-9 * np.arange(n) / n)
    ir = signal.sosfilt(signal.butter(2, 4000, 'low', fs=SR, output='sos'), ir)
    ir /= np.sqrt((ir ** 2).sum())
    return v + 0.1 * signal.fftconvolve(v, ir)[:len(v)]


def band_rms(x, lo=400, hi=3200):
    y = signal.sosfilt(signal.butter(2, [lo, hi], 'band', fs=SR, output='sos'), x)
    y = y[np.abs(y) > 1e-4]
    return np.sqrt((y ** 2).mean()) if len(y) else 1e-9
