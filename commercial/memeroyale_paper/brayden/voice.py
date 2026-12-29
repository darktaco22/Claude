"""voice.py diane|score|plan|make : the newsreader (Kokoro), then rejected/pick.py's scoring, choosing and treatment on these lines -> /root/bray/vo/<id>.wav"""
import json
import os
import sys
import types
import numpy as np
H = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, H)
import lines
from mood import MOODS
if sys.argv[1] == 'diane':
    import soundfile as sf
    from kokoro_onnx import Kokoro
    K = Kokoro('/root/zach_work/kokoro/kokoro-v1.0.onnx', '/root/zach_work/kokoro/voices-v1.0.bin')
    for k, (v, s) in enumerate((('af_bella', 1.0), ('af_nicole', 1.0), ('af_sarah', .95))):
        x, sr = K.create(lines.L['n02'][1], voice=v, speed=s, lang='en-us')
        sf.write(f'/root/bray/vq/n02_{k}.wav', x, sr)
    sys.exit()
os.environ.update(VQ='/root/bray/vq', VO='/root/bray/vo')
os.makedirs('/root/bray/vo', exist_ok=True)
m = types.ModuleType('script')
m.LINES, m.EXTRA, m.L = [(i, *q) for i, q in lines.EVERY.items()], [], lines.EVERY
sys.modules['script'] = m
sys.path.insert(0, os.path.join(H, '..', 'rejected'))
import pick
PICKS = json.load(open(os.path.join(H, 'picks.json')))          # the calm lines, chosen once
PICK = {}                                                       # overrules the choice


def moody():
    """The best mood take of every line in mood.MOODS: words right first, then the most of the mood."""
    S, out = json.load(open(pick.P)), {}
    for i, (m, *_) in MOODS.items():
        q = {int(k.rsplit('_', 1)[1]): v for k, v in S.items() if k.rsplit('_', 1)[0] == i and int(k.rsplit('_', 1)[1]) >= 5}
        base = S[f'{i}_{PICKS[i]}']['f0'] or 150
        if q:
            up = {k: 12 * np.log2((v['f0'] or base) / base) for k, v in q.items()}
            out[i] = max(q, key=lambda k: 5 * min(q[k]['match'], .93) - .6 * max(0, q[k]['hole'] - .6) + (0 if m == 'LOW' else .06 * min(12, up[k]) + .04 * min(6, q[k]['move'])))
            if len(sys.argv) > 1 and sys.argv[1] == 'plan':
                print('MOOD', i, L_[i][0], m, 'take', out[i], *(f"[{k}: {v['match']} {v['sec']}s {up[k]:+.0f}st mv{v['move']}]" for k, v in sorted(q.items())), '|', q[out[i]]['heard'])
    return out


def last(i):
    """How a mood line leaves the desk: g dB away from normal talk; p pushes it: hoarse, biting, thrown back by the walls."""
    m, g, p = MOODS[i][:3]
    f = ''
    if p:
        f = f',highpass=f={110 + 80 * p:.0f},equalizer=f=2700:t=q:w=.9:g={5 * p:.1f},volume={3 + 9 * p:.1f}dB,asoftclip=type=tanh:oversample=4,volume=-{2 + 5 * p:.1f}dB,aecho=1:1:41|97:{.16 * p:.2f}|{.09 * p:.2f}'
        f += ',loudnorm=I=-18:TP=-2:LRA=7'
    return f + f',volume={g}dB,alimiter=limit=.95:attack=1:release=60:level=0'


L_ = lines.EVERY
pick.PICK, pick.CUT = {**PICKS, **moody(), **PICK}, {}
pick.LAST = {i: last(i) for i in MOODS}
pick.FAST = dict(PEPE=1.10, CHILL=1.07, APU=1.10, BONK=1.10, BONKTV=1.10, BRAYDEN=1.05, NURSE=1.03, NURSETEL=1.03, DAD=1.03, MOM=1.04, MAN=1.05, WOMAN=1.05, GUY=1.05, BRO=1.05)
pick.FX['NURSETEL'] = 'highpass=f=420,lowpass=f=3300,equalizer=f=1500:t=q:w=1:g=4'
pick.FXL = {}
{'score': pick.score, 'plan': pick.choose, 'make': pick.make}[sys.argv[1]]()
