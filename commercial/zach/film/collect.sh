#!/bin/bash
# Copy the worker frames (branches claude/zach-r1..rN, frames_jpg/<version>/) into $ZW/film/frames for post.py,
# without checking those branches out (frames never go on the working branch).
# Usage: ./collect.sh VERSION [N]    VERSION = the hash render_worker.sh printed (its frames_jpg/<VERSION>/ folder)
HERE=$(cd "$(dirname "$0")" && pwd); ZW=${ZW:-/root/zach_work}; cd "$HERE/../../.."   # repo root: git paths below are relative to it
V=$1; [ -n "$V" ] || { echo "usage: ./collect.sh VERSION [N]"; exit 1; }
T="$ZW/film/collect_$V"; mkdir -p "$T" "$ZW/film/frames"
for i in $(seq 1 ${2:-7}); do
  br=claude/zach-r$i
  git fetch -q origin "$br" 2>/dev/null || { echo "$br: not on the remote yet"; continue; }
  git archive FETCH_HEAD "commercial/zach/film/frames_jpg/$V" 2>/dev/null | tar -x -C "$T" 2>/dev/null
  echo "$br: $(git ls-tree --name-only FETCH_HEAD "commercial/zach/film/frames_jpg/$V/" | wc -l) frames"
done
cp -n "$T/commercial/zach/film/frames_jpg/$V/"*.jpg "$ZW/film/frames/" 2>/dev/null
echo "version $V: $(ls "$ZW/film/frames" | wc -l) of 1967 frames in $ZW/film/frames"
