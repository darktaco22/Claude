"""python3 sundar.py : Sundar's reference recordings with a real Indian English accent. Hindi voices of Kokoro speak English written in Indian English sounds: retroflex t and d, dental th,
one sound for v and w, tapped r, pure long e and o. Ordinary phonology, played straight; not a comic distortion. -> /root/rej/ref/SUNDAR_<k>.wav"""
import re
import sys

import numpy as np
import soundfile as sf
from kokoro_onnx import Kokoro
from kokoro_onnx.tokenizer import Tokenizer

from refs import REF
from script import L
MAP = [('ɚ', 'əɾ'), ('ɝ', 'əɾ'), ('ɜːɹ', 'əɾ'), ('ɜː', 'əɾ'), ('eɪ', 'eː'), ('oʊ', 'oː'), ('əʊ', 'oː'), ('θ', 't̪ʰ'), ('ð', 'd̪'), ('w', 'ʋ'), ('v', 'ʋ'), ('ɹ', 'ɾ'), ('ɾ', 'ɾ'), ('ɔː', 'ɔː'), ('æ', 'æ'), ('ʌ', 'ʌ')]


def indian(p):
    p = p.replace('ɾ', 'T')                                    # the American tap in "city" is a t
    p = re.sub(r't(?!ʃ)', 'ʈ', p)
    p = re.sub(r'd(?!ʒ)', 'ɖ', p)
    p = p.replace('T', 'ʈ').replace('ᵻ', 'ɪ')
    for a, b in MAP:
        p = p.replace(a, b)
    return p


if __name__ == '__main__':
    K = Kokoro('/root/zach_work/kokoro/kokoro-v1.0.onnx', '/root/zach_work/kokoro/voices-v1.0.bin')
    tk = Tokenizer()
    if len(sys.argv) > 2:                                      # sundar.py OUTDIR id,id : lines straight from these voices
        for k, v in ((3, 'hm_omega'), (4, 'hm_psi')):
            for i in sys.argv[2].split(','):
                x, sr = K.create(indian(tk.phonemize(L[i][1].replace('a.m.', 'A M'), 'en-us')), voice=v, speed=1.0, is_phonemes=True)
                sf.write(f'{sys.argv[1]}/{i}_{k}.wav', x, sr)
        sys.exit()
    for k, (v, s) in enumerate((('hm_omega', 1.0), ('hm_psi', 1.0)), 5):
        p = indian(tk.phonemize(REF['SUNDAR'], 'en-us'))
        bad = {c for c in p if c not in tk.vocab}
        x, sr = K.create(p, voice=v, speed=s, is_phonemes=True)
        sf.write(f'/root/rej/ref/SUNDAR_{k}.wav', x, sr)
        print(k, v, round(len(x) / sr, 1), 's', 'not in vocabulary:', bad, p[:90])
