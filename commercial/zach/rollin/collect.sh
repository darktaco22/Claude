#!/bin/bash
# Copy the worker frames (branches claude/rollin-r1..rN, rollin/frames_jpg/<version>/) into $ZW/rvw/frames for
# post_rv.py, without checking those branches out (frames never go on the working branch).
# Usage: ./collect.sh VERSION [N]    VERSION = the hash render_worker.sh printed
HERE=$(cd "$(dirname "$0")" && pwd); ZW=${ZW:-/root/zach_work}; cd "$HERE/../../.."   # repo root: git paths are relative to it
V=$1; [ -n "$V" ] || { echo "usage: ./collect.sh VERSION [N]"; exit 1; }
T="$ZW/rvw/collect_$V"; mkdir -p "$T" "$ZW/rvw/frames"
for i in $(seq 1 ${2:-12}); do
  br=claude/rollin-r$i
  git fetch -q origin "$br" 2>/dev/null || { echo "$br: not on the remote yet"; continue; }
  git archive FETCH_HEAD "commercial/zach/rollin/frames_jpg/$V" 2>/dev/null | tar -x -C "$T" 2>/dev/null
  echo "$br: $(git ls-tree --name-only FETCH_HEAD "commercial/zach/rollin/frames_jpg/$V/" | grep -c '^.*f_') frames"
done
cp -n "$T/commercial/zach/rollin/frames_jpg/$V/"* "$ZW/rvw/frames/" 2>/dev/null
N=$(python3 -c "import sys; sys.path.insert(0, '$HERE'); import edl; print(edl.N_FRAMES)")
echo "version $V: $(ls "$ZW/rvw/frames" | grep -c '^f_') of $N frames (+ $(ls "$ZW/rvw/frames" | grep -c '^m_') masks) in $ZW/rvw/frames"
