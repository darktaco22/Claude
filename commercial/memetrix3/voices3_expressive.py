#!/usr/bin/env python3
"""Expressive dialogue for THE MEMETRIX III: each line re-performed with emotion by Chatterbox (Resemble AI, MIT
licence), cloning the character's existing Kokoro voice so casting stays the same, then emo_fx.perform adds breaths,
tremble, shouting or the comms speaker. Line text and emotion come from voices3.PERFORMANCE.

    python3 voices3_expressive.py [id,id,...]   ->  pack/vo/<id>.wav (the Kokoro take kept as pack/vo/kokoro/<id>.wav)

Needs: pip install chatterbox-tts (CPU torch is enough; a line takes a minute or two). Several takes per line with
different seeds; a take is rejected if it runs far longer than the Kokoro reading (the model rambling) or has long
dead air; the kept take is the median-length good one.
"""
import json
import os
import shutil
import sys

import numpy as np
import soundfile as sf

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import emo_fx  # noqa: E402
import voices3  # noqa: E402

VO = os.path.join(HERE, 'pack', 'vo')
TAKES = int(os.environ.get('TAKES', '3'))


def reference(who, meta, tmp):
    """All of a character's Kokoro lines joined (the voice to clone), >= ~4 s when possible."""
    parts = []
    for lid, m in meta.items():
        if m.get('who') == who:
            src = os.path.join(VO, 'kokoro', lid + '.wav')
            src = src if os.path.exists(src) else os.path.join(VO, lid + '.wav')
            a, sr = sf.read(src, dtype='float32')
            parts += [a, np.zeros(int(0.3 * sr), np.float32)]
    ref = np.concatenate(parts) if parts else np.zeros(24000, np.float32)
    while len(ref) < 4 * sr and parts:
        ref = np.concatenate([ref, ref])
    path = os.path.join(tmp, 'ref_%s.wav' % who)
    sf.write(path, ref, sr)
    return path


def dead_air(a, sr, thresh=0.01, longest=0.9):
    env = np.convolve(np.abs(a), np.ones(int(0.05 * sr)) / int(0.05 * sr), mode='same')
    run = best = 0
    for v in env[::int(0.01 * sr)]:
        run = run + 1 if v < thresh else 0
        best = max(best, run)
    return best * 0.01 > longest


def main():
    import torch
    import torchaudio as ta
    from chatterbox.tts import ChatterboxTTS
    only = set(sys.argv[1].split(',')) if len(sys.argv) > 1 else None
    meta = json.load(open(os.path.join(VO, 'vo.json')))
    os.makedirs(os.path.join(VO, 'kokoro'), exist_ok=True)
    tmp = os.path.join(HERE, '.expr_tmp')
    os.makedirs(tmp, exist_ok=True)
    model = ChatterboxTTS.from_pretrained(device='cpu')
    for lid, who, text, spd, cap in voices3.LINES:
        if (only and lid not in only) or lid not in voices3.PERFORMANCE:
            continue
        emo, line, why = voices3.PERFORMANCE[lid]
        exag, cfg, _ = emo_fx.EMOTIONS[emo]
        kpath = os.path.join(VO, 'kokoro', lid + '.wav')
        if not os.path.exists(kpath):
            shutil.copy(os.path.join(VO, lid + '.wav'), kpath)
        kdur = sf.info(kpath).duration
        ref = reference(who, meta, tmp)
        takes = []
        for k in range(TAKES):
            torch.manual_seed(1000 + k)
            wav = model.generate(line, audio_prompt_path=ref, exaggeration=exag, cfg_weight=cfg)
            a = wav.squeeze(0).cpu().numpy().astype(np.float32)
            sr = model.sr
            ta.save(os.path.join(tmp, '%s_t%d.wav' % (lid, k)), wav, sr)
            dur = len(a) / sr
            ok = dur < max(2.5 * kdur, kdur + 2.5) and not dead_air(a, sr)
            print('  %s take %d: %.2f s (kokoro %.2f s) %s' % (lid, k, dur, kdur, 'ok' if ok else 'REJECTED'), flush=True)
            if ok:
                takes.append((dur, a))
        if not takes:
            print('%s: no good take, keeping Kokoro' % lid)
            continue
        takes.sort(key=lambda x: x[0])
        a = takes[len(takes) // 2][1]
        a = emo_fx.perform(a, sr, emo)
        sf.write(os.path.join(VO, lid + '.wav'), a, sr)
        meta[lid].update(dur=round(len(a) / sr, 3), emotion=emo, engine='chatterbox')
        print('%s %-9s %-9s %.2f s  "%s"' % (lid, who, emo, len(a) / sr, line), flush=True)
    json.dump(meta, open(os.path.join(VO, 'vo.json'), 'w'), indent=1)
    shutil.rmtree(tmp, ignore_errors=True)


if __name__ == '__main__':
    main()
