#!/bin/bash
# check.sh N [STEP] : a finished scene as a contact sheet (one picture every STEP s, 1.5), and how much of it stands still -> /dev/shm/chk<N>.jpg
f=/root/bray/film/s$1.mp4; s=${2:-1.5}
ffmpeg -v error -y -i $f -vf "fps=1/$s,scale=384:-1,tile=8x$(python3 -c "import subprocess,math;d=float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0','$f'],capture_output=True,text=True).stdout);print(math.ceil(d/$s/8+.01))")" -frames:v 1 -q:v 3 /dev/shm/chk$1.jpg
python3 - <<P
import subprocess,numpy as np
b=subprocess.run(['ffmpeg','-v','error','-i','$f','-vf','scale=192:108','-f','rawvideo','-pix_fmt','gray','-'],capture_output=True).stdout
a=np.frombuffer(b,np.uint8).reshape(-1,108,192).astype(np.int16); d=np.abs(np.diff(a,axis=0)); m=(d>8).mean((1,2))
print('scene $1',len(a),'frames, still',round((m<.0005).mean()*100),'% big',round((m>.05).mean()*100),'% black',int((a.mean((1,2))<6).sum()))
P
