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
m.LINES, m.EXTRA, m.L = [x for x in lines.S if x[0] != '*'], [], lines.L
sys.modules['script'] = m
sys.path.insert(0, os.path.join(H, '..', 'rejected'))
import pick
pick.PICK, pick.CUT = dict(a08=0, a14=1), {}
pick.FAST = dict(PEPE=1.10, CHILL=1.07, APU=1.10, BONK=1.10, BONKTV=1.10)
pick.FXL = {}
{'score': pick.score, 'plan': pick.choose, 'make': pick.make}[sys.argv[1]]()
