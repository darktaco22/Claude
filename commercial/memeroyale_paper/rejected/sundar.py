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
MAP = [('eɪ', 'eː'), ('oʊ', 'oː'), ('əʊ', 'oː'), ('θ', 't̪ʰ'), ('ð', 'd̪'), ('w', 'ʋ'), ('v', 'ʋ')]
VOW = 'ɑɐæəɛɪiɔoʊuʌeɚɝaɜ'


def indian(p):
    """An r is tapped before a vowel only. Before another consonant it is dropped and the vowel is long: a tap squeezed in there ("ca-r-ds") came out as a murmur."""
    p = p.replace('ɐ ˈɛm', 'ˈeː ˈɛm')                          # A M
    p = p.replace('ɾ', 'T')                                    # the American tap in "city" is a t
    p = re.sub(r't(?!ʃ)', 'ʈ', p)
    p = re.sub(r'd(?!ʒ)', 'ɖ', p)
    p = p.replace('T', 'ʈ').replace('ᵻ', 'ɪ')
    nx = rf'(?=[ˈˌ]?[{VOW}])'
    p = re.sub(rf'[ɚɝ]ɹ?{nx}', 'əɾ', p)
    p = re.sub(r'ɜːɹ?|ɝ', 'ɜː', p).replace('ɚ', 'ə')
    p = re.sub(rf'ɹ{nx}', 'ɾ', p)
    p = p.replace('jʊɹ', 'jɔː').replace('ɪɹ', 'ɪə').replace('ɛɹ', 'eː').replace('ɹ', '')
    for x, y in MAP:
        p = p.replace(x, y)
    return p.replace('kæn fɾ', 'kˈæn fɾ')                        # otherwise: "confrogs"


def clean(x, sr):
    """This engine whistles at sr / 5 (4800 Hz, 14 dB over its surroundings) under all speech, and is harsh above that."""
    from scipy.signal import filtfilt, iirnotch
    for f, q in ((sr / 5, 28), (2 * sr / 5, 40)):
        x = filtfilt(*iirnotch(f, q, sr), x)
    X, f = np.fft.rfft(x), np.fft.rfftfreq(len(x), 1 / sr)
    return np.fft.irfft(X / np.sqrt(1 + (f / 7600) ** 8), len(x))


if __name__ == '__main__':
    K = Kokoro('/root/zach_work/kokoro/kokoro-v1.0.onnx', '/root/zach_work/kokoro/voices-v1.0.bin')
    tk = Tokenizer()
    if len(sys.argv) > 2:                                      # sundar.py OUTDIR id,id : lines straight from the voice the user picked, at three speeds (takes)
        GAP = dict(d08=.45, d09=.40, d10=.45, d12=.40, d16=.22, d17=.35, d22=.35)
        for k, sp in ((0, .98), (1, 1.04)):
            for i in sys.argv[2].split(','):
                out = []                                       # sentence by sentence, with real pauses between them
                for q in ([L[i][1]] if i in ('d02', 'd12', 'd17') else re.split(r'(?<=[.?!]) ', L[i][1].replace('a.m.', 'A M.'))):   # those three sounded better in one breath
                    x, sr = K.create(indian(tk.phonemize(q, 'en-us')), voice='hm_omega', speed=sp * {'d08': .95, 'd21': .87}.get(i, 1), is_phonemes=True)
                    on = np.where(np.abs(x) > .015 * np.abs(x).max())[0]
                    x = np.array(x[max(0, on[0] - 240):on[-1] + 700], float)
                    x[:120] *= np.linspace(0, 1, 120)
                    x[-600:] *= np.linspace(1, 0, 600)
                    out += [x, np.zeros(int(GAP.get(i, .25) * sr))]
                sf.write(f'{sys.argv[1]}/{i}_{k}.wav', clean(np.concatenate(out[:-1]), sr), sr)
        sys.exit()
    for k, (v, s) in enumerate((('hm_omega', 1.0), ('hm_psi', 1.0)), 5):
        p = indian(tk.phonemize(REF['SUNDAR'], 'en-us'))
        bad = {c for c in p if c not in tk.vocab}
        x, sr = K.create(p, voice=v, speed=s, is_phonemes=True)
        sf.write(f'/root/rej/ref/SUNDAR_{k}.wav', x, sr)
        print(k, v, round(len(x) / sr, 1), 's', 'not in vocabulary:', bad, p[:90])
