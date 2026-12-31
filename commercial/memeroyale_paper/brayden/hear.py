"""python3 hear.py 0|1 : half of all spoken lines cut out of the finished film (/dev/shm/full16.wav, 16 kHz mono) and written down by Whisper; prints those that do not match the script."""
import json,re,sys,difflib,soundfile as sf
sys.path.insert(0,'.')
from lines import EVERY as L
from faster_whisper import WhisperModel
x,sr=sf.read('/dev/shm/full16.wav',dtype='float32'); A,B=int(sys.argv[1]),2
m=WhisperModel('small.en',device='cpu',compute_type='int8',cpu_threads=1)
w=lambda s:re.findall(r"[a-z0-9']+",s.lower())
t0=4.0; T=[]
for n in range(1,10):
    J=json.load(open(f'/root/bray/time{n}.json'))
    T+=[(t0+v[0],v[1],i) for i,v in J['lines'].items()]; t0+=J['end']
T.sort(); out=[]
for a,d,i in T[A::B]:
    if i not in L: continue
    s=x[int(max(0,a-.15)*sr):int((a+d+.25)*sr)]
    h=' '.join(q.text for q in m.transcribe(s,beam_size=1,without_timestamps=True)[0])
    r=difflib.SequenceMatcher(None,''.join(w(L[i][1])),''.join(w(h))).ratio(); out.append((r,i,L[i][0],L[i][1],h.strip()))
out.sort(); print(len(out),'lines, mean',round(sum(o[0] for o in out)/len(out),3))
for o in out:
    if o[0]<.75: print(round(o[0],2),*o[1:],sep=' | ')
