#!/bin/bash
# render.sh [OUT] : all scenes in parts of about 12 s, two at a time; finished parts are kept. Exit 3 = out of budget, run again.
# To redo a scene delete OUT/s<N>_*.mkv. Frames live in /dev/shm until their part is encoded.
cd "$(dirname "$0")"; OUT=${1:-/root/rej/film}; mkdir -p $OUT; export OUT T0=$(date +%s) BUDGET=${RENDER_BUDGET:-6600} VO=/root/rej/vo3
one(){ [ -f $OUT/s$1_$(printf %02d $2).mkv ] && return 0
  [ $(($(date +%s) - T0)) -gt $BUDGET ] && return 3
  PART=$2/$3 /opt/blender/blender-4.2.3-linux-x64/blender -b --factory-startup --python-use-system-env -t ${THREADS:-2} -P film.py -- $1 $OUT 2>&1 | grep --line-buffered "DONE\|Error\|error\|File \"" ; }
export -f one
python3 - <<'P' | xargs -P ${JOBS:-2} -L 1 bash -c 'one $0 $1 $2'
import json
J = json.load(open('/root/rej/time.json')); s = sorted(J['scenes'].items(), key=lambda q: q[1]) + [('end', J['end'])]
for a, b in zip(s, s[1:]):
    d = b[1] - (0 if a[0][0] == '1' else a[1]); n = max(1, round(d / 12))
    for i in range(n): print(a[0][0], i, n)
P
[ $? -ne 0 ] && { echo RELAUNCH; exit 3; }
echo ALL PARTS $(ls $OUT/*.mkv | wc -l)
