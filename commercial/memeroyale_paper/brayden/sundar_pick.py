"""best take of every Sundar line: right words, then the strongest accent, no holes -> prints and writes /dev/shm/sun/pick%d.json'%A+'"""
import sys,glob,json,re,numpy as np,soundfile as sf
sys.path[:0]=['/dev/shm','/home/user/Claude/commercial/memeroyale_paper/brayden']
from difflib import SequenceMatcher
from scipy.signal import resample_poly
from faster_whisper import WhisperModel
from accent import lean
import lines
W=WhisperModel('small.en',device='cpu',compute_type='int8',cpu_threads=2)
N={'mr.':'mister','appu':'apu','appo':'apu','9.14':'nine fourteen','9.15':'nine fifteen','9.16':'nine sixteen','914':'nine fourteen','915':'nine fifteen','916':'nine sixteen','2':'two','204':'two oh four','2.04':'two oh four','$260,000':'two hundred and sixty thousand dollars'}
n=lambda s:' '.join(N.get(w.strip(',?!').lower(),N.get(w.strip('.,?!').lower(),w.strip('.,?!').lower())) for w in s.replace('9-','9.').replace(':','.').split()).split()
out={}
A,B=map(int,sys.argv[1].split('/'))
for i in [i for i in lines.EVERY if lines.EVERY[i][0]=='SUNDAR'][A::B]:
    r=[]
    for f in sorted(glob.glob(f'/dev/shm/sun/{i}_[5-7].wav')):
        x,sr=sf.read(f); h=' '.join(s.text for s in W.transcribe(resample_poly(x,2,3).astype(np.float32),language='en',beam_size=2)[0]).strip()
        m=SequenceMatcher(None,n(lines.EVERY[i][1]),n(h)).ratio(); a,e=lean(x,sr); r.append((8*min(m,.97)+min(a,.6)*2,f[-5],round(m,2),round(a,2),round(len(x)/sr,1),h))
    r.sort(reverse=True); out[i]=int(r[0][1]) if r else None
    for q in r: print(i,*q[1:],flush=True)
json.dump(out,open('/dev/shm/sun/pick%d.json'%A+'','w')); print(out)
