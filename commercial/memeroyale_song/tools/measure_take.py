import sys,numpy as np,librosa,json
name,path,a,b=sys.argv[1],sys.argv[2],float(sys.argv[3]),float(sys.argv[4])
L=lambda s:librosa.load(f'{path}/{s}.wav',sr=16000,mono=True,offset=a,duration=b-a)[0]
v=L('vocals');st={k:L(k) for k in('drums','bass','other')}
db=lambda y:20*np.log10(np.sqrt(np.mean(y**2))+1e-9)
hop=512
f0,vf,_=librosa.pyin(v,fmin=65,fmax=500,sr=16000,frame_length=1024,hop_length=hop)
rms=librosa.feature.rms(y=v,frame_length=1024,hop_length=hop)[0][:len(f0)]
act=rms>np.percentile(rms,95)*0.12
m=librosa.hz_to_midi(f0); ok=~np.isnan(m)&act
on=librosa.onset.onset_detect(y=v,sr=16000,hop_length=hop,backtrack=False,units='time')
# notes: runs of rounded pitch >=3 frames
notes=[];p=None;n=0
for x,o in zip(m,ok):
    q=round(x) if o else None
    if q==p: n+=1
    else:
        if p is not None and n>=3: notes.append(p)
        p=q;n=1
iv=np.diff(notes)
# silence gaps
g=[];n=0
for x in act:
    if not x:n+=1
    else:
        if n*hop/16000>0.25:g.append(n*hop/16000)
        n=0
print(json.dumps(dict(sec=name,vox_active=round(float(act.mean()),2),onsets_per_active_s=round(len(on)/(act.mean()*(b-a)),2),
 pitch_p10_50_90=[round(float(np.percentile(m[ok],q)),1) for q in(10,50,90)],distinct_notes=len(set(notes)),same_note_pct=round(float((iv==0).mean()),2),leap_pct=round(float((abs(iv)>=4).mean()),2),
 breaths_per_10s=round(len(g)/(b-a)*10,1),vs_vox_db={k:round(float(db(y)-db(v)),1) for k,y in st.items()},vox_db=round(float(db(v)),1))))
