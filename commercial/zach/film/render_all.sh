#!/bin/bash
# Render every set of the Zach film into $ZW/film/frames. Launch as a TRACKED background task
# (Bash run_in_background, timeout 7200000). Exit 3 = time budget used, frames left: run the same command again.
ZW=${ZW:-/root/zach_work}; B=${BLENDER:-/opt/blender/blender-4.2.3-linux-x64/blender}
HERE=$(cd $(dirname $0) && pwd)
export FRAMES=$ZW/film/frames DEADLINE=$(( $(date +%s) + ${RENDER_BUDGET:-6600} ))
mkdir -p $FRAMES
for s in ${SETS:-clinic street or hotel hall living phones coin lab bedroom kitchen}; do
  rc=0; $B -b $ZW/film/set_$s.blend -P $HERE/render_frames.py >> $ZW/film/render_$s.log 2>&1 || rc=$?
  if [ $rc = 3 ]; then echo "RELAUNCH: budget used during $s; $(ls $FRAMES | wc -l) frames on disk"; exit 3; fi
  [ $rc = 0 ] || { echo "render of $s failed ($rc), see $ZW/film/render_$s.log"; exit $rc; }
  echo "set $s done"
done
echo "ALL DONE: $(ls $FRAMES | wc -l) frames"
