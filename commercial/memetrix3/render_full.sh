#!/bin/bash
# Full-quality render of every finished sequence (film frames at 1920x1080, SAMPLES, Cycles CPU), resumable.
# Each call works until ~6600 s have passed, then exits 3: run it again (finished frames are never redone).
#   bash render_full.sh            (env: SAMPLES default 64, OUT default /root/mx3_full)
cd "$(dirname "$0")"
B=/opt/blender/blender-4.2.3-linux-x64/blender
OUT=${OUT:-/root/mx3_full}
T0=$(date +%s)
LIMIT=6600
if [ ! -f /root/mx_work/raid.rebuilt ]; then          # raid predates the pauldron fix: rebuild once
  $B -b -P scene3_raid.py -- --tune /root/mx3_review/raid8/review.json > /root/mx3_look/raid_full_build.log 2>&1 \
    && touch /root/mx_work/raid.rebuilt
  grep -E "BEAT|CRANE" /root/mx3_look/raid_full_build.log
fi
for s in opening raid roof sword; do
  left=$(( LIMIT - ($(date +%s) - T0) ))
  [ $left -lt 300 ] && { echo "RELAUNCH (budget)"; exit 3; }
  RENDER_BUDGET=$left SCALE=100 SAMPLES=${SAMPLES:-64} $B -b /root/mx_work/$s.blend -P render3.py -- edl_$s.json $OUT/$s \
    > /root/mx3_full_$s.log 2>&1
  e=$?
  echo "$s exit $e, frames $(ls $OUT/$s 2>/dev/null | wc -l)/$(python3 -c "import json;print(len(json.load(open('edl_$s.json'))['frames']))")"
  [ $e = 3 ] && { echo "RELAUNCH"; exit 3; }
done
echo "ALL DONE"
