#!/bin/bash
# Worker: build and render whole sets of the Zach film, push the frames as JPEGs to film/frames_jpg/<version>/ on the
# current branch.   Usage: ./render_worker.sh SET [SET...]
# Run with Bash run_in_background and timeout 7200000. Renders in slices (SLICE seconds, default 900); after every slice
# new frames are converted, committed and pushed, so a container restart costs at most one slice.
# Exit 3 (RELAUNCH) only when the 2 h cap is reached: run the same command again. Prints WORKER-DONE at the end.
set -e
T0=$(date +%s); BUDGET=${RENDER_BUDGET:-6600}; SLICE=${SLICE:-900}
HERE=$(cd "$(dirname "$0")" && pwd); REPO=$(cd "$HERE/../../.." && pwd); export ZW=${ZW:-/root/zach_work}
B=${BLENDER:-/opt/blender/blender-4.2.3-linux-x64/blender}
"$HERE/setup.sh" "$@"
cd "$HERE"
# version = hash of the sources and assets, so frames of another version can never be mixed in
V=$(cat set_*.py common.py build.py edl.py render_frames.py ../zach.py ../people.py assets/tex/*.png | sha1sum | cut -c1-10)
export FRAMES="$ZW/film/frames_$V"; mkdir -p "$FRAMES"
OUTJ="$HERE/frames_jpg/$V"; mkdir -p "$OUTJ"
echo "VERSION $V (frames go to commercial/zach/film/frames_jpg/$V)"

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
PY
  if [ -z "$NOPUSH" ]; then
    (cd "$REPO"; BR=$(git rev-parse --abbrev-ref HEAD); git add -f "commercial/zach/film/frames_jpg/$V"
     git commit -qm "Zach film: frames for $* ($(ls "$OUTJ" | wc -l) so far)" || true
     for i in 1 2 3 4 5; do { ! git ls-remote --exit-code -q origin "refs/heads/$BR" >/dev/null || git pull -q --rebase origin "$BR"; } && git push -q origin "HEAD:$BR" && break; sleep $((i * 5)); done) || true
  fi
}

for s in "$@"; do
  while true; do
    LEFT=$((BUDGET - $(date +%s) + T0))
    [ "$LEFT" -gt 120 ] || { convert_and_push "$@"; echo "RELAUNCH: time cap reached during $s"; exit 3; }
    [ "$LEFT" -lt "$SLICE" ] && S=$LEFT || S=$SLICE
    rc=0
    DEADLINE=$(( $(date +%s) + S )) "$B" -b "$ZW/film/set_$s.blend" -P render_frames.py >> "$ZW/film/render_$s.log" 2>&1 || rc=$?
    [ $rc = 0 ] || [ $rc = 3 ] || { echo "render of $s failed ($rc)"; tail -20 "$ZW/film/render_$s.log"; exit $rc; }
    convert_and_push "$@"
    [ $rc = 0 ] && break
  done
  echo "set $s done"
done
echo "WORKER-DONE $* : $(ls "$OUTJ" | wc -l) frames in frames_jpg/$V"
