"""voice.py diane|score|plan|make : the newsreader (Kokoro), then rejected/pick.py's scoring, choosing and treatment on these lines -> /root/bray/vo/<id>.wav"""
import os
import sys
import types
H = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, H)
import lines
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
PIN1 = dict(a01=0, a02=0, a04=1, a06=1, a09=1, a12=1, a14=1, a16=0, a18=0, a21=0, a03=0, a11=1, a05=1, a07=0, a20=0, a08=0, a10=0, a13=0, a15=0, a17=0, a19=1, n01=1, n03=1, n02=0)     # scene 1 as the user heard it
PICK = {}                                                       # overrules the choice
pick.PICK, pick.CUT = {**PIN1, **PICK}, {}
pick.FAST = dict(PEPE=1.10, CHILL=1.07, APU=1.10, BONK=1.10, BONKTV=1.10, BRAYDEN=1.05, NURSE=1.03, NURSETEL=1.03, DAD=1.03, MOM=1.04, MAN=1.05, WOMAN=1.05, GUY=1.05, BRO=1.05)
pick.FX['NURSETEL'] = 'highpass=f=420,lowpass=f=3300,equalizer=f=1500:t=q:w=1:g=4'
pick.FXL = {}
{'score': pick.score, 'plan': pick.choose, 'make': pick.make}[sys.argv[1]]()
