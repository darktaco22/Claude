#!/bin/bash
# Final render of every finished sequence: 1280x720 (SCALE 67 of the 1920x1080 frame), 32 samples + denoise, Cycles
# CPU, into $OUT. Resumable: each call works ~6600 s, then exits 3 -> run the same command again (finished frames are
# never redone). Scenes are rebuilt once with the current sets (atmosphere pass): marker files /root/mx_work/<s>.atmos
#   bash render_full.sh            (env: SCALE default 67, SAMPLES default 32, OUT default /root/mx3_full)
cd "$(dirname "$0")"
B=/opt/blender/blender-4.2.3-linux-x64/blender
OUT=${OUT:-/root/mx3_full}
T0=$(date +%s)
LIMIT=6600
left() { echo $(( LIMIT - ($(date +%s) - T0) )); }
declare -A BUILD=(
  [opening]="scene3_opening.py"
  [raid]="scene3_raid.py -- --tune /root/mx3_review/raid8/review.json"
  [roof]="scene3_roof.py -- --tune /root/mx3_review/roof6/review.json"
  [sword]="scene3_sword.py"
)
for s in opening raid roof sword; do
  if [ ! -f /root/mx_work/$s.atmos ]; then
    [ $(left) -lt 1500 ] && { echo "RELAUNCH (budget before building $s)"; exit 3; }
    $B -b -P ${BUILD[$s]} > /root/mx3_look/${s}_full_build.log 2>&1 && touch /root/mx_work/$s.atmos
    echo "$s rebuilt: $(grep -cE 'first contact|CUT ' /root/mx3_look/${s}_full_build.log) beats"
  fi
  l=$(left)
  [ $l -lt 300 ] && { echo "RELAUNCH (budget)"; exit 3; }
  RENDER_BUDGET=$l SCALE=${SCALE:-67} SAMPLES=${SAMPLES:-32} $B -b /root/mx_work/$s.blend -P render3.py -- \
    edl_$s.json $OUT/$s > /root/mx3_full_$s.log 2>&1
  e=$?
  echo "$s exit $e, frames $(ls $OUT/$s 2>/dev/null | wc -l)/$(python3 -c "import json;print(len(json.load(open('edl_$s.json'))['frames']))")"
  [ $e = 3 ] && { echo "RELAUNCH"; exit 3; }
done
echo "ALL DONE"
