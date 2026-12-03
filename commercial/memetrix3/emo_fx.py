"""Performance touches for synthetic dialogue: breaths, tremble, shouting, the laptop/comms speaker.
Pure numpy, mono float32. Used by voices3_expressive.py after the TTS take.

    a = emo_fx.perform(a, sr, emotion)        # the per-emotion chain (EMOTIONS below)
"""
import numpy as np


def _bandpass(a, sr, lo, hi):
    f = np.fft.rfft(a)
    fr = np.fft.rfftfreq(len(a), 1.0 / sr)
    g = np.clip((fr - lo * 0.7) / (lo * 0.3), 0, 1) * np.clip((hi * 1.3 - fr) / (hi * 0.3), 0, 1)
    return np.fft.irfft(f * g, len(a)).astype(np.float32)


def breath(sr, kind='in', dur=0.45, level=0.06, seed=0):
    """An inhale (rising, airy), exhale (falling, softer) or a pant (two short ones): band-limited noise shaped by an
    envelope, a breathy formant around 1-2.5 kHz."""
    rng = np.random.default_rng(seed)
    if kind == 'pant':
        a = breath(sr, 'in', 0.18, level * 1.2, seed)
        b = breath(sr, 'out', 0.2, level * 1.1, seed + 1)
        return np.concatenate([a, np.zeros(int(0.04 * sr), np.float32), b])
    n = int(dur * sr)
    x = _bandpass(rng.standard_normal(n).astype(np.float32), sr, 700, 3200 if kind == 'in' else 2200)
    t = np.linspace(0, 1, n)
    env = np.sin(np.pi * t) ** (0.7 if kind == 'in' else 1.4) * (0.6 + 0.4 * t if kind == 'in' else 1.0 - 0.5 * t)
    x = x / (np.abs(x).max() + 1e-9)
    return (x * env * level).astype(np.float32)


def tremble(a, sr, rate=7.0, depth=0.12, pitch=0.004):
    """Fear: amplitude tremolo plus a tiny pitch wobble (read through a modulated delay)."""
    n = len(a)
    t = np.arange(n) / sr
    rng = np.random.default_rng(3)
    jitter = np.cumsum(rng.standard_normal(n)) / np.sqrt(n) * 0.5
    lfo = np.sin(2 * np.pi * rate * t + jitter)
    d = (pitch * sr) * (1 + lfo)
    idx = np.clip(np.arange(n) - d, 0, n - 1)
    out = np.interp(idx, np.arange(n), a)
    return (out * (1 - depth + depth * (0.5 + 0.5 * lfo))).astype(np.float32)


def shout(a, drive=2.2):
    """Raised voice: driven into a soft clipper, so it compresses and gains harmonics like a real shout."""
    y = np.tanh(a / (np.abs(a).max() + 1e-9) * drive) / np.tanh(drive)
    return (y * 0.9).astype(np.float32)


def comms(a, sr, noise=0.008, seed=5):
    """A laptop/earpiece voice: 350-3200 Hz, a little crunch and line hiss."""
    rng = np.random.default_rng(seed)
    y = _bandpass(a, sr, 350, 3200)
    y = np.tanh(y * 3.0) / 3.0
    y = y / (np.abs(y).max() + 1e-9) * 0.8
    return (y + rng.standard_normal(len(y)).astype(np.float32) * noise).astype(np.float32)


def double(a, sr, depth=0.012, rate=0.35, low=0.8):
    """Two voices at once: the line plus a detuned, slowly drifting copy (chorus) pitched down by resampling
    and cut to the original length - the broadcast 'second voice' of Jeanwhale."""
    n = len(a)
    x = np.interp(np.arange(n) * low, np.arange(n), a)                     # an octave-ish lower, same length
    t = np.arange(n) / sr
    d = (depth * sr) * (1 + np.sin(2 * np.pi * rate * t))
    y = np.interp(np.clip(np.arange(n) - d, 0, n - 1), np.arange(n), x)
    return (0.65 * a + 0.55 * y).astype(np.float32)


def _join(*parts, gap=0.0, sr=24000):
    out = []
    for p in parts:
        out += [p, np.zeros(int(gap * sr), np.float32)]
    return np.concatenate(out[:-1]) if out else np.zeros(0, np.float32)


EMOTIONS = {
    # emotion: (chatterbox exaggeration, cfg_weight (lower = slower, more deliberate), post chain)
    'tender':    (0.45, 0.40, ['breath_in']),
    'tense':     (0.70, 0.50, []),
    'drowsy':    (0.30, 0.25, ['breath_out']),
    'alarm':     (1.00, 0.50, ['breath_in', 'shout']),
    'calm':      (0.25, 0.40, []),
    'panic':     (0.95, 0.55, ['pant', 'comms']),
    'exhausted': (0.60, 0.25, ['pant', 'tremble_light', 'breath_out']),
    'excited':   (0.90, 0.55, []),
    'scared':    (0.80, 0.45, ['breath_in', 'tremble']),
    'happy':     (0.65, 0.50, []),
    'sad':       (0.40, 0.30, ['breath_out']),
    'reverent':  (0.35, 0.35, []),
    'curious':   (0.55, 0.45, []),
    'menace':    (0.70, 0.30, ['double', 'comms']),
}


def perform(a, sr, emotion):
    a = a.astype(np.float32)
    a = a / (np.abs(a).max() + 1e-9) * 0.9
    chain = EMOTIONS.get(emotion, (0, 0, []))[2]
    if 'tremble' in chain:
        a = tremble(a, sr)
    if 'tremble_light' in chain:
        a = tremble(a, sr, rate=5.0, depth=0.06, pitch=0.002)
    if 'shout' in chain:
        a = shout(a)
    if 'double' in chain:
        a = double(a, sr)
    pre = [breath(sr, 'in', 0.4, 0.05)] if 'breath_in' in chain else []
    pre += [breath(sr, 'pant', level=0.07)] if 'pant' in chain else []
    post = [breath(sr, 'out', 0.6, 0.05, seed=2)] if 'breath_out' in chain else []
    a = _join(*(pre + [a] + post), gap=0.06, sr=sr)
    if 'comms' in chain:
        a = comms(a, sr)
    return a
