#!/bin/bash
# draft.sh SHOT f,f,f [height 503] [threads 2]: quick look at single frames -> /dev/shm/gp/v_SHOT.jpg (two a row). Starts only with room in memory, stops only itself
cd "$(dirname "$0")"; export TMPDIR=/dev/shm/tmp PYTHONDONTWRITEBYTECODE=1; O=/dev/shm/t_$1; H=${3:-503}; mkdir -p $O; find $O -type f -delete
u=$(bash used.sh); [ $u -gt ${ROOM:-9600} ] && { echo "no room: $u MB used"; exit 5; }
timeout ${T:-200} /opt/blender/blender-4.2.3-linux-x64/blender -t ${4:-2} -b --factory-startup --python-use-system-env -P film.py -- $1 $O 0 1 1 $H $2 2>&1 | grep -E "Error|line |NO CLIP|CROWD|GAIT|BUILD|^P " | cut -c1-240 | tail -${TAIL_:-14} &
B=$!; (sleep 3; python3 paint.py $O 0 2 2>&1 | grep -v "PAINT\|WARN") & P1=$!; python3 paint.py $O 1 2 2>&1 | grep -v "PAINT\|WARN" & P2=$!
wait $B; touch $O/stop_0 $O/stop_1; wait $P1 $P2
python3 - $1 <<'P'
import cv2, glob, numpy as np, sys
g = []
for p in sorted(glob.glob(f'/dev/shm/t_{sys.argv[1]}/????.jpg')):
    i = cv2.resize(cv2.imread(p), (960, 402), interpolation=cv2.INTER_AREA); cv2.putText(i, f'{sys.argv[1]} {p[-8:-4]}', (8, 22), 0, .6, (255, 255, 255), 2); g.append(i)
if len(g) % 2 and len(g) > 1: g.append(g[0] * 0)
if g: cv2.imwrite(f'/dev/shm/gp/v_{sys.argv[1]}.jpg', np.vstack([np.hstack(g[i:i + 2]) for i in range(0, len(g), 2)]) if len(g) > 1 else g[0])
print(sys.argv[1], len(g), 'pictures')
P
