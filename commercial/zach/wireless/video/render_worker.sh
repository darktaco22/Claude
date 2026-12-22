#!/bin/bash
# Worker: build and render sets (or parts of sets) of the Wireless Drip video, push the frames (JPEG) to wireless/video/frames_jpg/<version>/ on
# the current branch.   Usage: ./render_worker.sh JOB [JOB...]   JOB = SET or SET:k/n (the k-th of n equal frame chunks,
# k from 1), e.g. ./render_worker.sh terrace:2/4 relic
# Run with Bash run_in_background and timeout 7200000. Renders in slices (SLICE seconds, default 900); after every slice
# new frames are converted, committed and pushed, so a container restart costs at most one slice.
# Exit 3 (RELAUNCH) only when the 2 h cap is reached: run the same command again. Prints WORKER-DONE at the end.
set -e
T0=$(date +%s); BUDGET=${RENDER_BUDGET:-6600}; SLICE=${SLICE:-900}; export SAMPLES=${SAMPLES:-32}   # final samples (32 + denoise, measured 2026-12-22)
HERE=$(cd "$(dirname "$0")" && pwd); FILM="$HERE/../../film"; REPO=$(cd "$HERE/../../../.." && pwd); export ZW=${ZW:-/root/zach_work}
B=${BLENDER:-/opt/blender/blender-4.2.3-linux-x64/blender}
SETS=$(for j in "$@"; do echo "${j%%:*}"; done | sort -u | tr '\n' ' ')
"$HERE/setup.sh" $SETS
cd "$HERE"
# version = hash of the render inputs, so frames of another version can never be mixed in
V=$(cat set_*.py wkit.py drip.py relic.py gt_car.py build.py edl.py render_frames.py "$FILM"/common.py ../../zach.py ../../rollin/look05.py \
    assets/*.png | sha1sum | cut -c1-10)
export FRAMES="$ZW/wdw/frames_$V"; mkdir -p "$FRAMES"
OUTJ="$HERE/frames_jpg/$V"; mkdir -p "$OUTJ"
echo "VERSION $V (frames go to commercial/zach/wireless/video/frames_jpg/$V)"

convert_and_push() {
  python3 - "$FRAMES" "$OUTJ" <<'PY'
import os, sys
from PIL import Image
src, dst = sys.argv[1:]
for name in sorted(os.listdir(src)):
    if name.startswith('f_') and name.endswith('.png'):
        out = os.path.join(dst, name[:-4] + '.jpg')
        if not os.path.exists(out):
            Image.open(os.path.join(src, name)).convert('RGB').save(out, quality=95, subsampling=0)
    if name.startswith('m_') and name.endswith('.png'):
        out = os.path.join(dst, name)
        if not os.path.exists(out):
            Image.open(os.path.join(src, name)).convert('L').save(out, optimize=True)
PY
  if [ -z "$NOPUSH" ]; then
    (cd "$REPO"; BR=$(git rev-parse --abbrev-ref HEAD); git add -f "commercial/zach/wireless/video/frames_jpg/$V"
     git commit -qm "Wireless: frames for $* ($(ls "$OUTJ" | wc -l) so far)" || true
     for i in 1 2 3 4 5; do { ! git ls-remote --exit-code -q origin "refs/heads/$BR" >/dev/null || git pull -q --rebase origin "$BR"; } && git push -q origin "HEAD:$BR" && break; sleep $((i * 5)); done) || true
  fi
}

for j in "$@"; do
  s=${j%%:*}; P=""; [ "$s" = "$j" ] || P=${j#*:}
  while true; do
    LEFT=$((BUDGET - $(date +%s) + T0))
    [ "$LEFT" -gt 120 ] || { convert_and_push "$@"; echo "RELAUNCH: time cap reached during $j"; exit 3; }
    [ "$LEFT" -lt "$SLICE" ] && S=$LEFT || S=$SLICE
    rc=0
    PART=$P DEADLINE=$(( $(date +%s) + S )) "$B" -b "$ZW/wdw/set_$s.blend" -P render_frames.py >> "$ZW/wdw/render_$s.log" 2>&1 || rc=$?
    # Blender 4.2 occasionally segfaults inside Embree while building the BVH (seen once on the clean set, gone on rerun):
    # a crash (rc >= 128) is retried up to 3 times; finished frames are skipped
    if [ $rc -ge 128 ] && [ "${CRASHES:-0}" -lt 3 ]; then CRASHES=$(( ${CRASHES:-0} + 1 )); echo "crash $rc on $j, retry $CRASHES"; convert_and_push "$@"; continue; fi
    [ $rc = 0 ] || [ $rc = 3 ] || { echo "render of $j failed ($rc)"; tail -20 "$ZW/wdw/render_$s.log"; exit $rc; }
    convert_and_push "$@"
    [ $rc = 0 ] && break
  done
  echo "job $j done"
done
echo "WORKER-DONE $* : $(ls "$OUTJ" | wc -l) frames in frames_jpg/$V"
