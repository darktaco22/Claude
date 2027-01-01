#!/bin/bash
# assemble.sh OUT.mp4 : frames by cut.py + soundtrack -> film. Stops if a frame is missing. LAST=ride: only up to the end of that shot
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
    if s == os.environ.get('LAST'):
        break
print(k, 'frames, missing', len(miss), miss[:12])
sys.exit(bool(miss) and not os.environ.get('HOLES'))
P
python3 soundtrack.py /dev/shm/mix.wav
N=$(python3 -c "import cut,os; l=os.environ.get('LAST'); print(cut.START[l]+[c[2] for c in cut.CUT if c[0]==l][0] if l else cut.TOTAL)"); E=$(python3 -c "print($N/24)")
if [ -n "$LAST" ]; then TAIL=0.35; AF="afade=t=out:st=$(python3 -c "print($N/24-.1)"):d=0.9"; else TAIL=1.45; AF=anull; fi
ffmpeg -hide_banner -loglevel error -y -framerate 24 -i $T/%05d.jpg -i /dev/shm/mix.wav -filter_complex "[0:v]tpad=stop_mode=clone:stop=38,fade=t=out:st=$(python3 -c "print($E+.0 if '$LAST' else $E+.35)"):d=$([ -n "$LAST" ] && echo 0.7 || echo 1.1),format=yuv420p[v];[1:a]$AF[a]" -map "[v]" -map "[a]" -t $(python3 -c "print($E+($TAIL if not '$LAST' else 0.9))") -c:v libx264 -preset medium -crf ${CRF:-17} -tune animation -c:a aac -b:a 256k -movflags +faststart -shortest "$1"
ffprobe -v error -show_entries format=duration,size -of csv=p=0 "$1"
