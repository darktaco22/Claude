import json,sys,numpy as np,soundfile as sf
sys.path.insert(0,'/home/user/Claude/commercial/memeroyale_paper/brayden')
import lines
bad=0; tot=[]
for n in range(1,10):
    J=json.load(open(f'/root/bray/time{n}.json'))
    for i,ws in J['words'].items():
        t0=J['lines'][i][0]; x,sr=sf.read(f'/root/bray/vo2/{i}.wav'); h=int(.01*sr)
        e=np.array([np.sqrt((x[a:a+h]**2).mean()) for a in range(0,len(x)-h,h)]); q=e<.04*np.percentile(e,97); k=0
        while k<len(q):
            j=k
            while j<len(q) and q[j]: j+=1
            if j-k>=13 and k>5 and j<len(q)-5:
                m=(k+j)/2*.01; u=min(range(1,len(ws)),key=lambda u:abs((ws[u][1]+ws[u-1][2])/2-t0-m)); c=ws[u-1][0]; d=(j-k)*.01; tot.append(d)
                if c[-1] not in '.,?!' or d>.52: print(i,lines.EVERY[i][0],'after',c,'before',ws[u][0],round(d,2)); bad+=1
            k=max(j,k+1)
print(len(tot),'pauses, longest',max(tot),'odd ones',bad)
