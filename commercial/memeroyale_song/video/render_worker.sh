#!/bin/bash
# Worker:  ./render_worker.sh A-B[,C-D...]     (film frames, 1-4093)
# Renders those frames and pushes them (packed) to memeroyale_song/video/frames_jpg/<version>/ on the current branch.
# Run with Bash run_in_background, timeout 7200000. Exit 3 (RELAUNCH) = time cap: run the same command again; finished
# frames are never rendered twice. Pushes after every slice (SLICE s). Prints WORKER-DONE at the end.
set -e; export NOISE=0.08
T0=$(date +%s); BUDGET=${RENDER_BUDGET:-6600}; SLICE=${SLICE:-900}; SPP=${SAMPLES:-8}; R=$1
HERE=$(cd "$(dirname "$0")" && pwd); REPO=$(cd "$HERE/../../.." && pwd); export MRV=${MRV:-/root/mrv}
B=${BLENDER:-/opt/blender/blender-4.2.3-linux-x64/blender}
"$HERE/setup.sh"
cd "$HERE"
V=$(cat kit.py reg.py shots_a.py shots_b.py render.py pack.py ../../tools/cine.py ../../tools/shakify.py | sha1sum | cut -c1-10)
EX="$MRV/exr_$V"; OUT="$HERE/frames_jpg/$V"; mkdir -p "$EX" "$OUT"; export PACKED="$OUT"
echo "VERSION $V"
push() {
  python3 pack.py "$EX" "$OUT"
  [ -z "$NOPUSH" ] || return 0
  (cd "$REPO"; BR=$(git rev-parse --abbrev-ref HEAD); git add -f "commercial/memeroyale_song/video/frames_jpg/$V"
   git commit -qm "Meme Royale video: frames $R ($(ls "$OUT" | grep -c '^f_') so far)" || true
   for i in 1 2 3 4 5; do { ! git ls-remote --exit-code -q origin "refs/heads/$BR" >/dev/null || git pull -q --rebase origin "$BR"; } && git push -q origin "HEAD:$BR" && break; sleep $((i * 5)); done) || true
}
CR=0
while true; do
  LEFT=$((BUDGET - $(date +%s) + T0))
  [ "$LEFT" -gt 120 ] || { push; echo "RELAUNCH: time cap reached"; exit 3; }
  [ "$LEFT" -lt "$SLICE" ] && S=$LEFT || S=$SLICE
  rc=0
  DEADLINE=$(( $(date +%s) + S )) "$B" -b --factory-startup -P render.py -- "$EX" all --frames "$R" --samples "$SPP" > "$MRV/render.log" 2>&1 || rc=$?
  push
  if [ $rc -ge 128 ] && [ $CR -lt 8 ]; then CR=$((CR + 1)); echo "crash $rc, retry $CR"; continue; fi
  [ $rc = 0 ] || [ $rc = 3 ] || { echo "RENDER-FAILED rc $rc"; grep -vE "^Fra:" "$MRV/render.log" | tail -20; exit 1; }
  [ $rc = 0 ] && break
done
echo "WORKER-DONE $R : $(ls "$OUT" | grep -c '^f_') frames in frames_jpg/$V"
