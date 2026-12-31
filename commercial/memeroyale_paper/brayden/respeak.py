import sys,os,time,re
H='/home/user/Claude/commercial/memeroyale_paper'; sys.path[:0]=[H+'/brayden',H+'/rejected']
import torch,soundfile as sf,numpy as np
from lines import EVERY as L
import refs
from scipy.signal import filtfilt,iirnotch
torch.set_num_threads(4)
from qwen_tts import Qwen3TTSModel
import json
PK=dict(json.load(open(H+'/brayden/picks.json')),u33=1,u35=1,u09=0); REFS=['u33','u35','u09']; xs=[]                # those three takes are the first, accented recordings: never learn from a copy
for i in REFS:
    x,sr=sf.read(f'/root/bray/vq/{i}_{PK[i]}.wav'); xs+=[x/np.sqrt((x**2).mean())*.07,np.zeros(int(.3*sr))]
sf.write('/dev/shm/sun/ref.wav',np.concatenate(xs[:-1]),sr); TXT=' '.join(L[i][1] for i in REFS)
m=Qwen3TTSModel.from_pretrained('/root/qtts/base',device_map='cpu',dtype=torch.bfloat16)
def prompt(i):                                   # its own accented reading first, then the strongest line
    xs,t=[],[]
    for j in ([i] if i in ('u33','u09') else [i,'u33']):
        x,sr=sf.read(f'/root/bray/vq/{j}_{PK[j]}.wav'); xs+=[x/np.sqrt((x**2).mean())*.07,np.zeros(int(.25*sr))]; t.append(L[j][1])
    xs,t=xs[:-1],t
    if i!='u33' and i!='u09': xs=[*xs[2:],np.zeros(int(.25*sr)),*xs[:1]]; t=t[::-1]
    f=f'/dev/shm/sun/ref_{i}.wav'; sf.write(f,np.concatenate(xs),sr); return m.create_voice_clone_prompt(ref_audio=f,ref_text=' '.join(t))[0]
PR={i:prompt(i) for i in (sys.argv[2].split(',') if len(sys.argv)>2 else [i for i in L if L[i][0]=='SUNDAR'])}
ids=sys.argv[2].split(',') if len(sys.argv)>2 else [i for i in L if L[i][0]=='SUNDAR']
say=lambda i:L[i][1].replace('a.m.','A.M.')
for k in map(int,sys.argv[1].split(',')):
    todo=sorted((i for i in ids if not os.path.exists(f'/dev/shm/sun/{i}_{k}.wav')),key=lambda i:len(L[i][1]))
    for q in range(0,len(todo),4):
        b=todo[q:q+4]; t=time.time(); torch.manual_seed(500+17*k+q)
        w,sr=m.generate_voice_clone(text=[say(i) for i in b],language=['English']*len(b),voice_clone_prompt=[PR[i] for i in b],max_new_tokens=int(30+1.35*max(len(L[i][1]) for i in b)),do_sample=True,temperature=(.7,.85,.95)[k%3],top_p=1.0,repetition_penalty=1.05)
        for i,y in zip(b,w): sf.write(f'/dev/shm/sun/{i}_{k}.wav',y,sr)
        print(k,b,[round(len(y)/sr,1) for y in w],round(time.time()-t),'s',flush=True)
