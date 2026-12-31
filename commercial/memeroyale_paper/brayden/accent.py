"""acc2.py files: how much a multilingual listener leans to Indian languages (per cent of its guess), long lines only"""
import sys,numpy as np,soundfile as sf
from scipy.signal import resample_poly
from faster_whisper import WhisperModel
m=WhisperModel('small',device='cpu',compute_type='int8',cpu_threads=int(__import__("os").environ.get("THR",4)))
IND={'hi','ur','ta','te','bn','mr','gu','pa','kn','ml','ne','sa','si','sd','as'}
def lean(x,sr):
    from math import gcd
    g=gcd(sr,16000); x=resample_poly(x,16000//g,sr//g).astype(np.float32); x=x/np.abs(x).max()*.7
    p=dict(m.detect_language(x)[2]); s=sum(v for k,v in p.items() if k in IND); return s,p['en']
if __name__=='__main__':
    for f in sys.argv[1:]:
        x,sr=sf.read(f); x=x if x.ndim==1 else x.mean(1); s,e=lean(x,sr); print(f.split('/')[-1],'indian %.4f en %.3f  log-odds %.2f'%(s,e,np.log10((s+1e-6)/(e+1e-6))))
