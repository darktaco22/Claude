"""Original Houston-style beat for the Zach "Ridin'" parody (sound-alike in style only: tempo, bounce, 808s, eerie
minor-key synth; every note and pattern here is new, nothing is sampled or transcribed from the record).

    python3 beat.py OUT_DIR        -> beat.wav, beat.mp3, and a bar map (sections.json)

72 BPM half-time, E-flat minor (Ebm, B, Abm, Bb: harmonic minor for the creepy lift). Tempo, key, 808 range and
the dark tonal balance were measured from the record the user pointed to; the notes are still all new. Song form in bars:
intro 4, hook 8, verse 12, hook 8, verse 12, hook 8, outro 4 (the last hook chopped and screwed)."""
import json
import os
import sys

import numpy as np
from scipy import signal

SR = 44100
BPM = 72
STEP = 60 / BPM / 4                 # one 16th
BAR = STEP * 16
rng = np.random.default_rng(22)


KEY_SHIFT = -2                      # patterns are written in F minor, played in E-flat minor


def hz(n):                          # MIDI note -> Hz
    return 440 * 2 ** ((n + KEY_SHIFT - 69) / 12)


def env(n, a, d, curve=6.0):
    t = np.arange(n) / SR
    e = np.exp(-curve * t / max(d, 1e-3))
    na = int(a * SR)
    if na:
        e[:na] *= np.linspace(0, 1, na)
    return e


def lp(x, f, o=2):
    return signal.sosfilt(signal.butter(o, f, 'low', fs=SR, output='sos'), x)


def hp(x, f, o=2):
    return signal.sosfilt(signal.butter(o, f, 'high', fs=SR, output='sos'), x)


def bp(x, f0, f1, o=2):
    return signal.sosfilt(signal.butter(o, [f0, f1], 'band', fs=SR, output='sos'), x)


# ------------------------------------------------------------------ instruments
def k808(note, dur):
    n = int((dur + 0.05) * SR)
    t = np.arange(n) / SR
    f = hz(note) * (1 + 2.2 * np.exp(-t / 0.018))           # the thump: fast pitch drop to the note
    ph = 2 * np.pi * np.cumsum(f) / SR
    x = np.sin(ph) * env(n, 0.002, dur * 1.1, 3.5)
    x = np.tanh(4.0 * x) * 0.8                                # saturation: the boom reads on phone speakers
    x[-int(0.04 * SR):] *= np.linspace(1, 0, int(0.04 * SR))
    return x


def kick():
    n = int(0.35 * SR)
    t = np.arange(n) / SR
    f = 55 * (1 + 4 * np.exp(-t / 0.012))
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.001, 0.3, 5)
    click = hp(rng.standard_normal(n), 2000) * env(n, 0, 0.006, 5) * 0.3
    return np.tanh(1.8 * (x + click)) * 0.9


def snare():
    n = int(0.4 * SR)
    body = np.sin(2 * np.pi * 185 * np.arange(n) / SR) * env(n, 0, 0.09, 5) * 0.5
    noise = bp(rng.standard_normal(n), 1200, 7000) * env(n, 0.001, 0.22, 5) * 0.6
    clap = np.zeros(n)
    for i, off in enumerate((0, 0.011, 0.023)):                # the clap: three quick hands
        o = int(off * SR)
        clap[o:] += bp(rng.standard_normal(n - o), 900, 3500) * env(n - o, 0, 0.03 if i < 2 else 0.18, 5) * 0.5
    return np.tanh(1.5 * (body + noise + clap)) * 0.8


def hat(open_=False):
    n = int((0.22 if open_ else 0.05) * SR)
    x = hp(rng.standard_normal(n), 7500, 4) * env(n, 0, 0.2 if open_ else 0.035, 5)
    return x * (0.34 if open_ else 0.3)


def pluck(note, dur, bright=3400):
    """the eerie lead: two detuned pulses with a little vibrato, through a closing filter"""
    n = int((dur + 0.6) * SR)
    t = np.arange(n) / SR
    vib = 1 + 0.004 * np.sin(2 * np.pi * 5.2 * t) * np.clip(t / 0.25, 0, 1)
    x = 0
    for det in (-0.006, 0.006):
        ph = np.cumsum(hz(note) * (1 + det) * vib) / SR
        x = x + np.where((ph % 1) < 0.32, 1.0, -1.0)
    x = lp(x * 0.5, bright) * env(n, 0.004, dur + 0.35, 4)
    return x * 0.22


def pad(notes, dur):
    n = int((dur + 0.5) * SR)
    t = np.arange(n) / SR
    x = 0
    for nt in notes:
        for det in (-0.004, 0.0, 0.005):
            x = x + 2 * ((hz(nt) * (1 + det) * t) % 1) - 1
    x = lp(x / (3 * len(notes)), 900)
    e = np.minimum(1, t / 0.35) * np.minimum(1, np.maximum(0, (dur + 0.5 - t) / 0.5))
    return x * e * 0.16


def stab(notes):
    """short brassy chord hit on the off-beats in the hook"""
    n = int(0.3 * SR)
    t = np.arange(n) / SR
    x = sum(2 * ((hz(nt) * t) % 1) - 1 for nt in notes) / len(notes)
    return lp(x, 2400) * env(n, 0.003, 0.16, 4) * 0.14


def reverb(x, secs=1.8, wet=0.25):
    n = int(secs * SR)
    ir = rng.standard_normal(n) * np.exp(-6 * np.arange(n) / n)
    ir = lp(ir, 5000)
    ir /= np.sqrt((ir ** 2).sum())
    return x * (1 - wet) + signal.fftconvolve(x, ir)[:len(x)] * wet * 2.2


def delay(x, t=STEP * 3, fb=0.35, mix=0.3):
    d = int(t * SR)
    y = x.copy()
    for k in range(1, 5):
        y[d * k:] += x[:-d * k] * (fb ** k) * mix / fb
    return y


# ------------------------------------------------------------------ the music (all original)
F, Db, Bb, C = 41, 37, 34, 36                       # 808 notes: after the key shift they sit at 52-78 Hz, where the record's bass sits
CHORDS = [(F, [65, 68, 72]), (Db, [61, 65, 68]), (Bb, [58, 61, 65]), (C, [60, 64, 67])]
# lead: (step, length in 16ths, MIDI note) per bar of the 4-bar loop
LEAD = [
    [(0, 3, 72), (3, 3, 68), (6, 2, 65), (10, 2, 72), (12, 4, 73)],
    [(0, 3, 72), (3, 3, 68), (6, 6, 65), (12, 4, 63)],
    [(0, 3, 73), (3, 3, 70), (6, 2, 65), (10, 2, 73), (12, 4, 75)],
    [(0, 6, 76), (6, 2, 72), (8, 4, 67), (12, 4, 64)],
]
B808 = [(0, 5), (6, 3), (10, 4)]                    # 808 hits: (step, length)
KICK = [0, 6, 10]
SNARE = [8]

SECTIONS = [('intro', 4), ('hook', 8), ('verse 1', 12), ('hook', 8), ('verse 2', 12), ('hook', 8), ('outro', 4)]


def place(buf, x, t):
    i = int(t * SR)
    if i >= len(buf):
        return
    x = x[:len(buf) - i]
    buf[i:i + len(x)] += x


def swing(step):
    return step * STEP + (0.018 if step % 2 else 0)   # a little lean on the off 16ths


def render_bar(kind, bar_i, loop_i, tracks, t0, last_in_section):
    root, chord = CHORDS[loop_i % 4]
    drums, bass, lead, pads, stabs = tracks
    place(pads, pad(chord, BAR), t0)
    if kind == 'intro':
        for s, ln, nt in LEAD[loop_i % 4]:
            place(lead, pluck(nt, ln * STEP, bright=900 + 500 * bar_i), t0 + s * STEP)
        if bar_i == 3:                                          # riser into the hook
            n = int(BAR * SR)
            r = hp(rng.standard_normal(n), 3000) * np.linspace(0, 1, n) ** 3 * 0.25
            place(drums, r, t0)
        return
    for s, ln in B808:
        place(bass, k808(root, ln * STEP), t0 + swing(s))
    for s in KICK:
        place(drums, kick() * 0.7, t0 + swing(s))
    for s in SNARE:
        place(drums, snare(), t0 + swing(s))
    hook = kind == 'hook'
    for s in range(0, 16, 1 if hook else 2):
        if last_in_section and s >= 12:
            break
        place(drums, hat() * (1 if s % 4 == 0 else 0.7), t0 + swing(s))
    if last_in_section or loop_i % 4 == 3:                     # Houston triplet hat roll into the next phrase
        for k in range(9):
            place(drums, hat() * (0.5 + 0.06 * k), t0 + 12 * STEP + k * (4 * STEP / 9))
    if hook:
        place(drums, hat(True), t0 + swing(14))
        for s in (2, 10):
            place(stabs, stab(chord), t0 + swing(s))
        for s, ln, nt in LEAD[loop_i % 4]:
            place(lead, pluck(nt, ln * STEP), t0 + s * STEP)
    elif (bar_i // 4) % 2 == 1:                                 # verses: the lead drops in every other phrase, an octave down
        for s, ln, nt in LEAD[loop_i % 4][:2]:
            place(lead, pluck(nt - 12, ln * STEP, bright=2200) * 0.8, t0 + s * STEP)


def mixdown(tracks, n):
    drums, bass, lead, pads, stabs = tracks
    lead = reverb(delay(lead), 2.2, 0.35)
    pads = reverb(pads, 2.5, 0.4)
    stabs = reverb(stabs, 1.2, 0.2)
    drums = reverb(drums, 0.8, 0.08)
    bass = lp(bass, 180)
    m = drums * 0.9 + bass * 0.6 + lead * 1.1 + pads * 2.0 + stabs * 1.1
    return m[:n]


def screw(x, rate=0.78):
    """chopped and screwed: slow the whole thing down (pitch drops with it) and chop-repeat half bars"""
    idx = np.arange(0, len(x) - 1, rate)
    y = np.interp(idx, np.arange(len(x)), x)
    hb = int(BAR / 2 / rate * SR)
    out = np.concatenate([y[:hb], y[:hb], y[hb:2 * hb], y[2 * hb:]])
    return out


def main():
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    main_bars = sum(b for k, b in SECTIONS if k != 'outro')
    n = int((main_bars * BAR + 3) * SR)
    tracks = [np.zeros(n) for _ in range(5)]
    t, bar_map = 0.0, []
    for kind, bars in SECTIONS:
        if kind == 'outro':
            break
        bar_map.append({'section': kind, 'start': round(t, 3), 'bars': bars})
        for b in range(bars):
            render_bar(kind.split()[0], b, b, tracks, t, b == bars - 1)
            t += BAR
    song = mixdown(tracks, n)
    end = int(t * SR)
    # outro: the last 4 bars of the hook, screwed, with a long tail
    tail = screw(song[end - int(4 * BAR * SR):end + int(2 * SR)])
    tail *= np.concatenate([np.ones(len(tail) - int(3 * SR)), np.linspace(1, 0, int(3 * SR))])
    bar_map.append({'section': 'outro (screwed)', 'start': round(t, 3), 'bars': 4})
    song = np.concatenate([song[:end], tail])
    song = hp(song, 28)
    song = np.tanh(song * 1.1) / np.tanh(1.1)                 # gentle bus glue
    song *= 0.89 / np.abs(song).max()                          # peak -1 dBFS
    import soundfile as sf
    sf.write(os.path.join(out, 'beat.wav'), song.astype(np.float32), SR)
    os.system(f'ffmpeg -v error -y -i {out}/beat.wav -b:a 256k {out}/beat.mp3')
    json.dump({'bpm': BPM, 'key': 'E-flat minor', 'bar_seconds': round(BAR, 4), 'sections': bar_map,
               'duration': round(len(song) / SR, 2)}, open(os.path.join(out, 'sections.json'), 'w'), indent=1)
    rms = 20 * np.log10(np.sqrt((song ** 2).mean()))
    print('beat %.1f s, rms %.1f dBFS, peak -1.0 dBFS (unlistened)' % (len(song) / SR, rms))


if __name__ == '__main__':
    main()
