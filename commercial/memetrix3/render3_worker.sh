#!/bin/bash
# Render worker for THE MEMETRIX III: film frames K0..K1 of one sequence, from the packed scene bundle on branch
# claude/mx3-bundle (built in the main session: self-contained .blend files split into 90 MB parts).
#   ./render3_worker.sh SEQ K0 K1        (SEQ: opening raid roof sword)
# Frames go to commercial/memetrix3/frames3/SEQ/ and are committed + pushed to the CURRENT branch after every slice.
# Runs ~6600 s, then exits 3 (RELAUNCH): run the same command again. Prints WORKER-DONE when its range is complete.
set -u
SEQ=$1; K0=$2; K1=$3
HERE=$(cd "$(dirname "$0")" && pwd); cd "$HERE"
BL=${BL:-/opt/blender/blender-4.2.3-linux-x64/blender}
W=${W:-$HOME/mx3w}; mkdir -p "$W"
T0=$(date +%s); LIMIT=6600
BR=$(git branch --show-current)                    # frames go to the worker's own branch, never the main one
case "$BR" in claude/mx3-r*) ;; *) echo "on branch '$BR', not claude/mx3-rN: run git branch -m claude/mx3-rN first"; exit 1;; esac
if [ ! -x "$BL" ]; then
  mkdir -p /opt/blender && (cd /opt/blender && curl -sSL -o b.tar.xz \
    https://download.blender.org/release/Blender4.2/blender-4.2.3-linux-x64.tar.xz && tar xf b.tar.xz && rm b.tar.xz)
fi
if [ ! -f "$W/$SEQ.ok" ]; then                       # fetch, join and verify the scene
  git fetch -q origin claude/mx3-bundle || { echo "cannot fetch the bundle branch"; exit 1; }
  rm -rf "$W/b" && mkdir -p "$W/b/bundle"
  git -C "$(git rev-parse --show-toplevel)" archive FETCH_HEAD:bundle | tar -x -C "$W/b/bundle"   # (from the repo root: archive in a subdirectory only takes that subdirectory)
  cat "$W"/b/bundle/$SEQ.blend.part* > "$W/$SEQ.blend"
  (cd "$W" && sed "s#  .*/#  #" b/bundle/$SEQ.blend.sha256 | sha256sum -c -) || { echo "bundle checksum FAILED"; exit 1; }
  rm -rf "$W/b"; touch "$W/$SEQ.ok"
fi
OUT=frames3/$SEQ; mkdir -p "$OUT"
total=$(python3 -c "
import json;E=json.load(open('edl_$SEQ.json'));print(len([k for k in range(len(E['frames'])) if $K0<=k<=$K1]))")
echo "WORKER $SEQ $K0-$K1: $total frames, edit $(sha1sum edl_$SEQ.json | cut -c1-10)"
while true; do
  left=$(( LIMIT - ($(date +%s) - T0) )); [ $left -lt 240 ] && { echo RELAUNCH; exit 3; }
  slice=$(( left < 1800 ? left : 1800 ))
  K0=$K0 K1=$K1 RENDER_BUDGET=$slice SCALE=${SCALE:-67} SAMPLES=${SAMPLES:-32} \
    "$BL" -b "$W/$SEQ.blend" --python-exit-code 1 -P render3.py -- edl_$SEQ.json "$OUT" > "$W/render_$SEQ.log" 2>&1
  e=$?
  have=$(ls "$OUT" | python3 -c "import sys;print(len([l for l in sys.stdin if $K0<=int(l[1:6])<=$K1]))")
  git add -f "$OUT" && git commit -qm "mx3 render: $SEQ $K0-$K1 ($have/$total)" && \
    for i in 1 2 3 4; do git push -q -u origin "HEAD:$BR" && break; sleep $((2**i)); done
  echo "$SEQ $K0-$K1: $have/$total frames (render exit $e)"
  [ $e = 0 ] && [ "$have" -ge "$total" ] && { echo WORKER-DONE; exit 0; }
  [ $e != 0 ] && [ $e != 3 ] && { tail -20 "$W/render_$SEQ.log"; exit 1; }
done
