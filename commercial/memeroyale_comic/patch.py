"""patch.py SHOT a-b[,c-d..]: redo only some pictures of a finished shot: its clip is unpacked into /dev/shm/full/SHOT without them, and the mark is taken off so that rq.sh fills the gap."""
import glob, os, subprocess, sys
s, L = sys.argv[1], set()
for r in sys.argv[2].split(','):
    a, b = (r.split('-') * 2)[:2]
    L |= set(range(int(a), int(b) + 1))
D, T = f'/dev/shm/full/{s}', f'/dev/shm/tmp/un_{s}'
os.makedirs(D, exist_ok=True), os.makedirs(T, exist_ok=True)
a0 = int(open(f'/root/gp/clips/{s}.txt').read().split()[0])
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'/root/gp/clips/{s}.mp4', '-start_number', str(a0), '-q:v', '1', '-qmin', '1', f'{T}/%04d.jpg'], check=True)
n = 0
for p in sorted(glob.glob(f'{T}/????.jpg')):
    f = int(os.path.basename(p)[:4])
    if f in L:
        for q in glob.glob(f'{D}/{f:04d}*'):
            os.remove(q)
        os.remove(p)
        n += 1
    else:
        os.replace(p, f'{D}/{f:04d}.jpg')
m = f'/dev/shm/tmp/qdone_{s}'
os.path.exists(m) and os.remove(m)
print(s, 'pictures to redo:', n)
