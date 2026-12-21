#!/bin/bash
# Build Dead Man Rollin' sets and render their animatic stills: ./bstill.sh SET [SET...]   (tracked background job)
HERE=$(cd "$(dirname "$0")" && pwd); W=${ZW:-/root/zach_work}/rvw; B=${BLENDER:-/opt/blender/blender-4.2.3-linux-x64/blender}
mkdir -p $W
for s in "$@"; do
  $B -b --factory-startup -P $HERE/build.py -- $s $W/set_$s.blend > $W/build_$s.log 2>&1
  if ! grep -q SAVED $W/build_$s.log; then echo "BUILD FAILED $s"; grep -A14 Traceback $W/build_$s.log | head -30; continue; fi
  grep -E "SOLVE|CLIPGATE" $W/build_$s.log | grep -v clear
  rm -rf $W/st_$s; $B -b $W/set_$s.blend -P $HERE/stills.py -- $W/st_$s ${SAMP:-8} 40 ${WHICH:-sme} > $W/st_$s.log 2>&1
  python3 $HERE/../film/sheet.py $W/st_$s /tmp/claude-0/s/264863011250/scratchpad/rv_$s.jpg 150
  rm -f /tmp/claude-0/s/264863011250/scratchpad/rv_${s}_[ab].jpg   # stale halves misled one review
  echo "OK $s"
done
