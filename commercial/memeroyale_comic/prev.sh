#!/bin/bash
# prev.sh "shot from to step" ...: MOTION preview: consecutive frames, small, without the pen, judged as a strip -> /dev/shm/gp/m_SHOT.jpg (and .mp4). Motion is never judged from single stills
cd "$(dirname "$0")"; export TMPDIR=/dev/shm/tmp PYTHONDONTWRITEBYTECODE=1 PREV=1
for a in "$@"; do set -- $a; O=/dev/shm/p_$1; mkdir -p $O; B=(); find $O -type f -delete
L=$(seq -s, $2 $4 $3)
K=${PARTS:-2}      # PARTS=1 beside a running render: two more Blenders are killed for memory
for i in $(seq 0 $((K-1))); do timeout ${T:-500} /opt/blender/blender-4.2.3-linux-x64/blender -t 2 -b --factory-startup --python-use-system-env -P film.py -- $1 $O $i $K 1 ${H:-268} $L 2>&1 | grep -E "Error|line |NO CLIP|ACT|^P " | cut -c1-420 & B[$i]=$!; done
(sleep 3; python3 paint.py $O 0 2 2>&1 | grep -v "PAINT\|WARN") & P1=$!; python3 paint.py $O 1 2 2>&1 | grep -v "PAINT\|WARN" & P2=$!
wait ${B[@]}; touch $O/stop_0 $O/stop_1; wait $P1 $P2
python3 - $1 ${COLS:-5} <<'P'
import cv2, glob, numpy as np, sys
s, c = sys.argv[1], int(sys.argv[2]); g = []
for p in sorted(glob.glob(f'/dev/shm/p_{s}/????.jpg')):
    i = cv2.resize(cv2.imread(p), (1900 // c, int(1900 / c * 804 / 1920)), interpolation=cv2.INTER_AREA); cv2.putText(i, p[-8:-4], (5, 16), 0, .5, (255, 255, 255), 2); g.append(i)
while len(g) % c: g.append(g[0] * 0)
if g: cv2.imwrite(f'/dev/shm/gp/m_{s}.jpg', np.vstack([np.hstack(g[i:i + c]) for i in range(0, len(g), c)]))
print(s, len(g), 'pictures')
P
done
