#!/bin/bash
# Copy the worker frames (branches claude/zach3-r1..rN, film3/frames_jpg/<version>/) into $ZW/f3/frames for post3.py,
# without checking those branches out (frames never go on the working branch).
# Usage: ./collect.sh VERSION [N]    VERSION = the hash render_worker.sh printed
HERE=$(cd "$(dirname "$0")" && pwd); ZW=${ZW:-/root/zach_work}; cd "$HERE/../../.."   # repo root: git paths are relative to it
V=$1; [ -n "$V" ] || { echo "usage: ./collect.sh VERSION [N]"; exit 1; }
T="$ZW/f3/collect_$V"; mkdir -p "$T" "$ZW/f3/frames"
for i in $(seq 1 ${2:-15}); do
  br=claude/zach3-r$i
  git fetch -q origin "$br" 2>/dev/null || { echo "$br: not on the remote yet"; continue; }
  git archive FETCH_HEAD "commercial/zach/film3/frames_jpg/$V" 2>/dev/null | tar -x -C "$T" 2>/dev/null
  echo "$br: $(git ls-tree --name-only FETCH_HEAD "commercial/zach/film3/frames_jpg/$V/" | wc -l) frames"
done
cp -n "$T/commercial/zach/film3/frames_jpg/$V/"*.jpg "$ZW/f3/frames/" 2>/dev/null
echo "version $V: $(ls "$ZW/f3/frames" | wc -l) of 3564 frames in $ZW/f3/frames"
