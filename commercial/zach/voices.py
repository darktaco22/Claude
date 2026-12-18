"""Zach narration: Kokoro voice A (am_michael), with comedic beats.

    python3 voices.py <kokoro_dir> <out_dir> [speed]

Writes vo.wav (24 kHz mono) and vo.json: per line start/end in seconds plus word-level caption timing
(estimated from character counts; refine with Whisper if needed).

The beats copy the two reference reels: about 4 words/s, tight 0.15 s joins between setup lines, then
0.8-2.0 s of silence after a punchline while the picture plays the gag.
"""
import json
import os
import sys

import numpy as np
import soundfile as sf
from kokoro_onnx import Kokoro

# (id, text spoken, caption text, beat seconds of silence after the line)
LINES = [
    ("open",      "If a doctor tells you you have A L S, most people start a bucket list.",
                  "If a doctor tells you you have ALS, most people start a bucket list.", 0.5),
    ("mistake",   "That's a mistake.", "That's a mistake.", 0.6),
    ("username",  "You see, Zach's username is Dead Man Rollin'.",
                  "You see, Zach's username is Dead Man Rollin'.", 0.15),
    ("rollin",    "And he's nowhere near done with the rollin' part.",
                  "And he's nowhere near done with the rollin' part.", 0.9),
    ("steps",     "There are three steps.", "There are three steps.", 0.5),
    ("first",     "First, let one of Elon's robots open up your skull.",
                  "First, let one of Elon's robots open up your skull.", 0.4),
    ("worst",     "Relax. What's the worst that could happen?",
                  "Relax. What's the worst that could happen?", 1.6),   # drill whine, sparks
    ("cursor",    "Twenty-eight hours later, move a cursor with your mind.",
                  "28 hours later, move a cursor with your mind.", 0.9),   # cursor inches across
    ("laugh",     "Laugh so hard you're still laughing about it.",
                  "Laugh so hard you're still laughing about it.", 0.2),
    ("pointer",   "The first man in history to get emotional over a mouse pointer.",
                  "The first man in history to get emotional over a mouse pointer.", 1.3),
    ("second",    "Second, roll up to a robot vacuum company, and ask if you can drive it with your brain.",
                  "Second, roll up to a robot vacuum company and ask if you can drive it with your brain.", 0.6),
    ("bluetooth", "They'll say yes. Nobody says no to a guy with Bluetooth in his head.",
                  "They'll say yes. Nobody says no to a guy with Bluetooth in his head.", 1.2),  # connect chime
    ("still",     "Sit perfectly still while it cleans your whole living room.",
                  "Sit perfectly still while it cleans your whole living room.", 0.3),
    ("practice",  "You've been practicing.", "You've been practicing.", 1.8),   # robot bonks his footplate
    ("wife",      "Your wife films it. Her first video edit ever.",
                  "Your wife films it. Her first video edit ever.", 0.2),
    ("world",     "It goes around the world.", "It goes around the world.", 1.0),
    ("third",     "Third, launch a meme coin.", "Third, launch a meme coin.", 0.25),
    ("mind",      "With your mind.", "With your mind.", 1.1),               # eyes glow, neon city
    ("follow",    "Four hundred people follow you in. Every single one of them makes money.",
                  "400 people follow you in. Every single one of them makes money.", 0.5),
    ("crypto",    "In crypto.", "In crypto.", 0.5),
    ("science",   "Scientists still can't explain it.", "Scientists still can't explain it.", 1.5),
    ("bed",       "Then go live from bed, and talk to all of them.",
                  "Then go live from bed and talk to all of them.", 0.3),
    ("commute",   "The bed is the office now. The commute is zero feet.",
                  "The bed is the office now. The commute is zero feet.", 1.2),
    ("bills",     "Put the money toward the medical bills, because even with a computer in your brain, in America, "
                  "you still need a GoFundMe.",
                  "Put the money toward the medical bills, because even with a computer in your brain, in America, "
                  "you still need a GoFundMe.", 1.4),
    ("loop",      "And if a doctor tells you you have A L S",
                  "And if a doctor tells you you have ALS-", 0.0),       # cut hard, loops to "open"
]


def main():
    kdir, out = sys.argv[1], sys.argv[2]
    speed = float(sys.argv[3]) if len(sys.argv) > 3 else 1.2
    os.makedirs(out, exist_ok=True)
    k = Kokoro(os.path.join(kdir, "kokoro-v1.0.onnx"), os.path.join(kdir, "voices-v1.0.bin"))
    parts, meta, t, sr = [], [], 0.0, 24000
    for lid, spoken, cap, beat in LINES:
        a, sr = k.create(spoken, voice="am_michael", speed=speed, lang="en-us")
        a = a.astype(np.float32)
        # trim Kokoro's own leading/trailing silence so the beats are exact
        env = np.abs(a) > 0.01
        i0, i1 = (np.argmax(env), len(a) - np.argmax(env[::-1])) if env.any() else (0, len(a))
        a = a[max(0, i0 - int(0.02 * sr)):min(len(a), i1 + int(0.06 * sr))]
        dur = len(a) / sr
        words = cap.split()
        w = np.array([len(x) + 2 for x in words], float)
        edges = np.concatenate([[0], np.cumsum(w) / w.sum()]) * dur
        meta.append({"id": lid, "text": cap, "start": round(t, 3), "end": round(t + dur, 3), "beat": beat,
                     "words": [{"w": x, "s": round(t + edges[j], 3), "e": round(t + edges[j + 1], 3)}
                               for j, x in enumerate(words)]})
        parts += [a, np.zeros(int(beat * sr), np.float32)]
        t += dur + beat
    vo = np.concatenate(parts)
    sf.write(os.path.join(out, "vo.wav"), vo, sr)
    json.dump({"sr": sr, "duration": round(len(vo) / sr, 3), "lines": meta},
              open(os.path.join(out, "vo.json"), "w"), indent=1)
    print("narration %.1f s, %d lines" % (len(vo) / sr, len(meta)))


if __name__ == "__main__":
    main()
