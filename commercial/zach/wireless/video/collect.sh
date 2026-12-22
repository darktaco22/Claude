#!/bin/bash
# Copy the worker frames (branches claude/wdrip-r1..rN, wireless/video/frames_jpg/<version>/) into $ZW/wdw/frames for
# look.py, without checking those branches out (frames never go on the working branch).
# Usage: ./collect.sh VERSION [N]    VERSION = the hash render_worker.sh printed
HERE=$(cd "$(dirname "$0")" && pwd); ZW=${ZW:-/root/zach_work}; cd "$HERE/../../../.."   # repo root
V=$1; [ -n "$V" ] || { echo "usage: ./collect.sh VERSION [N]"; exit 1; }
P=commercial/zach/wireless/video/frames_jpg/$V
T="$ZW/wdw/collect_$V"; mkdir -p "$T" "$ZW/wdw/frames"
for i in $(seq 1 ${2:-16}); do
  br=claude/wdrip-r$i
  git fetch -q origin "$br" 2>/dev/null || { echo "$br: not on the remote yet"; continue; }
  git archive FETCH_HEAD "$P" 2>/dev/null | tar -x -C "$T" 2>/dev/null
  echo "$br: $(git ls-tree --name-only FETCH_HEAD "$P/" | grep -c 'f_') frames"
done
cp -n "$T/$P/"* "$ZW/wdw/frames/" 2>/dev/null
N=$(python3 -c "import sys; sys.path.insert(0, '$HERE'); import edl; print(edl.N_FRAMES)")
echo "version $V: $(ls "$ZW/wdw/frames" | grep -c '^f_') of $N frames in $ZW/wdw/frames"
