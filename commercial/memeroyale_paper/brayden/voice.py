"""voice.py diane|score|plan|make : the newsreader (Kokoro), then rejected/pick.py's scoring, choosing and treatment on these lines -> /root/bray/vo/<id>.wav"""
import json
import os
import subprocess
import sys
import types
import numpy as np
import soundfile as sf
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
PICK = dict(a21=13)                                              # the loud moment of the episode (w29, the other one, is chosen in picks.json); nobody else screams, Mom least of all
HOLD = dict(a21=2.6)                                            # the last vowel is held this many times longer


def held(x, sr, k):
    """The last vowel stretched k times (rubberband), pitch untouched."""
    e = np.sqrt(np.convolve(x ** 2, np.ones(sr // 50) / (sr // 50), 'same'))
    on = np.where(e > .35 * e.max())[0]
    b = on[-1]
    a = b
    while a > 0 and e[a] > .30 * e.max():
        a -= 1
    a, b = a + int(.22 * (b - a)), b - int(.22 * (b - a))
    f = '/tmp/hold.wav'
    m = 960
    sf.write(f, x[a - m:b + m], sr, subtype='FLOAT')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f, '-af', f'rubberband=tempo={1 / k}:formant=preserved:transients=smooth', '-ar', str(sr), '-c:a', 'pcm_f32le', '/tmp/held.wav'], check=True)
    y, _ = sf.read('/tmp/held.wav')
    y = y[int(m * k * .5):len(y) - int(m * k * .5)]
    n, w = m // 2, np.linspace(0, 1, m // 2)
    p, q = x[:a], x[b:]
    y[:n] = y[:n] * w + 0
    y[-n:] = y[-n:] * w[::-1]
    out = np.zeros(len(p) + len(y) + len(q) - 2 * n)
    out[:len(p)] = p * np.r_[np.ones(len(p) - n), w[::-1]]
    out[len(p) - n:len(p) - n + len(y)] += y
    out[-len(q):] += q * np.r_[w, np.ones(len(q) - n)]
    print('held', round((b - a) / sr, 2), 's vowel, line', round(len(x) / sr, 2), '->', round(len(out) / sr, 2))
    return out


def rasp(x, sr, p):
    """A throat that gives way: the folds beat unevenly (a rough 55-95 Hz flutter) and air hisses through, both only where the voice is loud."""
    g = np.random.default_rng(7)
    e = np.sqrt(np.convolve(x ** 2, np.ones(sr // 40) / (sr // 40), 'same'))
    u = np.clip((e / np.percentile(e, 97) - .35) / .5, 0, 1)
    j = np.interp(np.arange(len(x)), np.arange(0, len(x) + 400, 400), g.uniform(55, 95, len(x) // 400 + 2)[:len(np.arange(0, len(x) + 400, 400))])
    am = 1 - .42 * p * u * (.5 + .5 * np.sin(2 * np.pi * np.cumsum(j) / sr))
    n = g.normal(0, 1, len(x))
    n = np.diff(n, prepend=0)
    return x * am + .055 * p * u * e * n


_load = pick.load


def load(i, k):
    x, sr = _load(i, k)
    if sys.argv[1] == 'make' and lines.EVERY[i][0] == 'GRANDMA':      # eighty-eight, and it can be heard
        import old
        x = old.age(x, sr, float(os.environ.get('OLD', 1.15)))
    if sys.argv[1] == 'make' and i in PUSH:
        x = held(x, sr, HOLD[i]) if i in HOLD else x
        x = rasp(x, sr, PUSH[i])
    return x, sr


pick.load = load


CALM = 1                                                        # script version 3: nobody is pushed; LEVEL = the few lines that are a little louder or softer, dB
LEVEL = dict(k02=-1.5, k07=-1.5, k10=-1, k20=1, k24=2.5, k26=2.5, k29=1, k30=-1.5, k31=-2, k36=2, k39=-1,
             a03=1.5, a05=-1, a08=2, a17=1, a18=1.5, a21=5, w29=4, x02=3, x08=-1, x11=1.5, x17=0, x19=-1, w18=-1, w19=-1, x21=2, x21b=2, x21c=2, x21d=1, x21e=1, y02=1.5, y05=-1.5, y06=-1, x22=-1)
PUSH = dict(a21=.45, w29=.30)                                   # a throat that gives way, only there


def moody():
    for i in [i for i in MOODS if i not in lines.EVERY]:           # lines of older scripts
        del MOODS[i]
    """The best mood take of every line in mood.MOODS: words right first, then the most of the mood."""
    S, out = json.load(open(pick.P)), {}
    for i, (m, *_) in MOODS.items():
        q = {int(k.rsplit('_', 1)[1]): v for k, v in S.items() if k.rsplit('_', 1)[0] == i and int(k.rsplit('_', 1)[1]) >= 5}
        base = S[f'{i}_{PICKS[i]}']['f0'] or 150
        if q:
            up = {k: 12 * np.log2((v['f0'] or base) / base) for k, v in q.items()}
            out[i] = max(q, key=lambda k: 5 * min(q[k]['match'], .93) - .6 * max(0, q[k]['hole'] - .6) + (-.05 * max(-8, up[k]) if m == 'LOW' else .06 * min(12, up[k]) - .10 * max(0, up[k] - 13) + .04 * min(6, q[k]['move'])))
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
pick.PICK, pick.CUT = {**{i: k for i, k in PICKS.items() if i in lines.EVERY}, **({} if CALM else moody()), **PICK}, {}
pick.LAST = {i: f',volume={g}dB,alimiter=limit=.95:attack=1:release=60:level=0' for i, g in LEVEL.items()} if CALM else {i: last(i) for i in MOODS}
pick.FAST = dict(PEPE=1.05, CHILL=1.04, APU=1.08, BONK=1.05, BONKTV=1.05, BRAYDEN=1.05, NURSE=1.03, NURSETEL=1.03, DAD=1.03, MOM=1.04, MAN=1.05, WOMAN=1.05, GUY=1.05, BRO=1.05, TURTLE=1.04)
pick.FX['NURSETEL'] = 'highpass=f=420,lowpass=f=3300,equalizer=f=1500:t=q:w=1:g=4'
pick.FXL = {}
{'score': pick.score, 'plan': pick.choose, 'make': pick.make}[sys.argv[1]]()
