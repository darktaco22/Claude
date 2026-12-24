"""Local flash check (WCAG 2.3.1 general flash): share of the picture where luminance makes >3 pairs of opposing 10 % swings
(darker side < 0.8) inside one second. Limit used: 11 % of the picture (a quarter of a 10 degree field)."""
import json,sys,numpy as np
NY,NX=(int(x) for x in sys.argv[2].split("x")); a=np.load(sys.argv[1]); L=np.where(a<=.04045,a/12.92,((a+.055)/1.055)**2.4)
L=L[:,:90,:160].reshape(len(L),NY,90//NY,NX,160//NX).mean((2,4)); n=len(L); ev=np.zeros(L.shape,bool)
ext=L[0].copy(); s=np.zeros(L[0].shape,int)
for i in range(1,n):
    v=L[i]; up=(v-ext>=.1)&(ext<.8)&(s<=0); dn=(ext-v>=.1)&(v<.8)&(s>=0); ev[i]=up|dn
    s=np.where(up,1,np.where(dn,-1,s)); ext=np.where(up|dn,v,np.where(s>0,np.maximum(ext,v),np.where(s<0,np.minimum(ext,v),ext)))
c=np.cumsum(np.vstack([np.zeros((1,)+L[0].shape,int),ev.astype(int)]),0); w=c[24:]-c[:-24]; ar=(w>6).mean((1,2))
E=json.load(open('/home/user/Claude/commercial/memeroyale_song/video/edl.json')); print('worst area %.0f %%'%(ar.max()*100))
for sh in E:
    x=ar[max(0,sh['f0']-1):max(1,min(len(ar),sh['f1']-12))]
    if len(x) and x.max()>.03: print(sh['id'],sh['f0'],sh['f1'],'area %.0f %%'%(x.max()*100))
