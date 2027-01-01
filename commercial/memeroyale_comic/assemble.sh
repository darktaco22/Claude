#!/bin/bash
# assemble.sh OUT.mp4 : frames by cut.py + soundtrack -> film. Stops if a frame is missing.
set -e; cd "$(dirname "$0")"; export TMPDIR=/dev/shm/tmp; T=/dev/shm/film; mkdir -p $T; find $T -name '*.jpg' -delete
python3 - $T <<'P'
import os, sys
import cut
D = dict(room='/dev/shm/roomf', dive='/dev/shm/dive', ride='/dev/shm/ride')
k, miss = 0, []
for s, a, n in cut.CUT:
    for f in range(a, a + n):
        p = f"{D.get(s, '/dev/shm/full/' + s)}/{f:04d}.jpg"
        if os.path.exists(p):
            os.symlink(p, f'{sys.argv[1]}/{k:05d}.jpg')
        else:
            miss.append((s, f))
        k += 1
print(k, 'frames, missing', len(miss), miss[:12])
sys.exit(bool(miss) and not os.environ.get('HOLES'))
P
python3 soundtrack.py /dev/shm/mix.wav
N=$(python3 -c "import cut; print(cut.TOTAL)")
ffmpeg -hide_banner -loglevel error -y -framerate 24 -i $T/%05d.jpg -i /dev/shm/mix.wav -filter_complex "[0:v]tpad=stop_mode=clone:stop=38,fade=t=out:st=$(python3 -c "import cut; print(cut.TOTAL/24+.35)"):d=1.1,format=yuv420p[v]" -map "[v]" -map 1:a -c:v libx264 -preset medium -crf ${CRF:-17} -tune animation -c:a aac -b:a 256k -movflags +faststart -shortest "$1"
ffprobe -v error -show_entries format=duration,size -of csv=p=0 "$1"
