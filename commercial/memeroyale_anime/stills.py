# cs.py OUT.jpg WIDTH COLS shot:n ... -> composites those frames from prev layers and tiles them
import sys,os; sys.path.insert(0,'/home/user/Claude/commercial/memeroyale_anime'); os.environ.setdefault('LAY','prev')
import cv2,numpy as np,shots,comp,traceback
from multiprocessing import Pool
def f(a):
    s,n=a.split(':'); n=int(n); cv2.setNumThreads(1)
    try: im=comp.FX[s](comp.C(s,n))
    except Exception: traceback.print_exc(); im=np.zeros((1080,1920,3),np.float32)
    im=(np.clip(im,0,1)[:,:,::-1]*255).astype('uint8'); w=int(sys.argv[2]); im=cv2.resize(im,(w,w*9//16),interpolation=cv2.INTER_AREA); cv2.putText(im,a,(8,22),0,.6,(0,0,0),3); cv2.putText(im,a,(8,22),0,.6,(255,255,255),1); return im
if __name__=='__main__':
    c=int(sys.argv[3])
    with Pool(int(os.environ.get('JOBS',3))) as p: o=p.map(f,sys.argv[4:],chunksize=1)
    while len(o)%c: o.append(o[-1]*0)
    cv2.imwrite(sys.argv[1],np.vstack([np.hstack(o[i:i+c]) for i in range(0,len(o),c)]),[1,88])
