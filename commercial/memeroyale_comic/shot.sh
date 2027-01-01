#!/bin/bash
# shot.sh SHOT OUTDIR [parts] [step] [height] [frames]: Blender parts and painters side by side, finished frames are kept (run again to fill gaps)
cd "$(dirname "$0")"; export PYTHONDONTWRITEBYTECODE=1 TMPDIR=/dev/shm/tmp; N=${3:-2}; mkdir -p $2; rm -f $2/stop_*
BL=/opt/blender/blender-4.2.3-linux-x64/blender
for i in $(seq 0 $((N-1))); do
  (python3 paint.py $2 $i $N 2>&1 | grep -v "PAINT\|WARN" ) &
done
for i in $(seq 0 $((N-1))); do
  $BL -t 2 -b --factory-startup --python-use-system-env -P film.py -- $1 $2 $i $N ${4:-1} ${5:-1006} $6 2>&1 | grep --line-buffered -E "Error|line |NO CLIP" &
  PIDS="$PIDS $!"
done
wait $PIDS; for i in $(seq 0 $((N-1))); do touch $2/stop_$i; done; wait
ls $2/*.jpg | wc -l
