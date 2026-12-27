"""python3 clips.py all|SHOT[,SHOT...] : composite whole shots straight into $EP/clips/<shot>.mkv (near-lossless), long ones first, only shots whose plates are complete.
Clips newer than their plates are kept. FORCE=1 redoes them. JOBS workers."""
import glob
import os
import subprocess
import sys
import time
import traceback
from multiprocessing import Pool

import cv2
import numpy as np
import core
import ecomp
OUT = ecomp.EP + '/clips' if hasattr(ecomp, 'EP') else os.environ.get('EP', '/root/ep1') + '/clips'
LAYD = os.environ.get('EP', '/root/ep1') + '/' + os.environ.get('LAY', 'lay')


def ready(s):
    S = core.make(s)
    if not getattr(S, 'plates', True):
        return True
    need = {S.hold(q) for q in range(S.n)}
    kids = [e for e in core.EXTRA if core.SHOTS[e].parent == s]
    return all(os.path.exists(f'{LAYD}/{s}/{q:04d}_m.png') for q in need) and all(ready(k) for k in kids)


def fresh(s):
    p = f'{OUT}/{s}.mkv'
    if not os.path.exists(p) or os.environ.get('FORCE'):
        return False
    n = subprocess.run(['ffprobe', '-v', 'error', '-count_packets', '-show_entries', 'stream=nb_read_packets', '-of', 'csv=p=0', p], capture_output=True, text=True).stdout.strip().strip(',')
    if n != str(core.make(s).n):                               # a re-cut moves the rounding: one frame more or less
        return False
    t = os.path.getmtime(p)
    src = glob.glob(f'{LAYD}/{s}/*_c.png')                     # after an effects edit use FORCE=1 on that shot
    return all(os.path.getmtime(q) < t for q in src)


def one(s):
    cv2.setNumThreads(1)
    t = time.time()
    S = core.SHOTS[s]
    p = f'{OUT}/{s}.mkv'
    f = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '1920x1080', '-r', '24', '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '7', '-pix_fmt', 'yuv444p',
                          '-threads', '1', '-f', 'matroska', p + '.tmp'], stdin=subprocess.PIPE)
    try:
        for n in range(S.n):
            c = ecomp.C(s, n)
            img = c.S.fx(c)
            for q in ecomp.lines_at(c.f)[-1:]:
                img = ecomp.subtitle(img, q)
            f.stdin.write((np.clip(img, 0, 1) * 255 + .5).astype(np.uint8).tobytes())
    except Exception:                                          # one bad frame does not stop the film: said here, old clip stays, exit 1 at the end
        f.kill()
        print('FAILED', s, 'frame', n, traceback.format_exc().strip().split('\n')[-1], flush=True)
        return s, -1, time.time() - t
    f.stdin.close()
    assert f.wait() == 0
    os.replace(p + '.tmp', p)
    return s, S.n, time.time() - t


if __name__ == '__main__':
    import clips
    core.load()
    os.makedirs(OUT, exist_ok=True)
    want = core.ORDER if sys.argv[1] == 'all' else sys.argv[1].split(',')
    want = sorted([s for s in want if ready(s) and not fresh(s)], key=lambda s: -core.SHOTS[s].n)
    with Pool(int(os.environ.get('JOBS', 4))) as p:
        bad = 0
        for r in p.imap_unordered(clips.one, want):
            bad += r[1] < 0
            print('CLIP %s %d frames %.0f s' % r, flush=True)
    print('ready', sum(ready(s) for s in core.ORDER), 'of', len(core.ORDER))
    sys.exit(1 if bad else 0)
