#!/bin/bash
# sheet.sh OUT.jpg COLS f f f ... : quick looks at 960x540, two Blenders
O=$1; C=$2; shift 2; D=/root/paper/look; mkdir -p $D; rm -f $D/*.png; B=/opt/blender/blender-4.2.3-linux-x64/blender
r() { for f in "$@"; do RES=960x540 SPP=10 $B -b --factory-startup --python-use-system-env -P "$(dirname "$0")/paper.py" -- $D $f $((f+1)) 1 2>&1 | grep -A8 "rror"; done; }
a=(); b=(); i=0; for f in "$@"; do ((i++%2)) && a+=($f) || b+=($f); done
r "${a[@]}" & r "${b[@]}" & wait
ffmpeg -v error -y -pattern_type glob -i "$D/*.png" -vf "tile=${C}x$(( ($#+C-1)/C ))" -frames:v 1 -q:v 3 "$O"
