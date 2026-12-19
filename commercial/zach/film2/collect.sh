#!/bin/bash
# Copy the worker frames (branches claude/zach2-r1..rN, film2/frames_jpg/<version>/) into $ZW/f2/frames for post2.py,
# without checking those branches out (frames never go on the working branch).
# Usage: ./collect.sh VERSION [N]    VERSION = the hash render_worker.sh printed
HERE=$(cd "$(dirname "$0")" && pwd); ZW=${ZW:-/root/zach_work}; cd "$HERE/../../.."   # repo root: git paths are relative to it
V=$1; [ -n "$V" ] || { echo "usage: ./collect.sh VERSION [N]"; exit 1; }
T="$ZW/f2/collect_$V"; mkdir -p "$T" "$ZW/f2/frames"
for i in $(seq 1 ${2:-15}); do
  br=claude/zach2-r$i
  git fetch -q origin "$br" 2>/dev/null || { echo "$br: not on the remote yet"; continue; }
  git archive FETCH_HEAD "commercial/zach/film2/frames_jpg/$V" 2>/dev/null | tar -x -C "$T" 2>/dev/null
  echo "$br: $(git ls-tree --name-only FETCH_HEAD "commercial/zach/film2/frames_jpg/$V/" | wc -l) frames"
done
cp -n "$T/commercial/zach/film2/frames_jpg/$V/"*.jpg "$ZW/f2/frames/" 2>/dev/null
echo "version $V: $(ls "$ZW/f2/frames" | wc -l) of 4883 frames in $ZW/f2/frames"
