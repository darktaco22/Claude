#!/bin/bash
# still.sh OUT.jpg COLS K SHOT[,SHOT...] : K drawings a shot from two Blenders (small), composited on a contact sheet. NORENDER=1 only composites.
cd "$(dirname "$0")"
export EP=${EP:-/root/ep1} LAY=${LAY:-an} STILL=$3 FRESH=1 RES=${RES:-1280x720}
B=/opt/blender/blender-4.2.3-linux-x64/blender
if [ -z "$NORENDER" ]; then
  for i in 0 1; do PART=$i/2 $B -b --factory-startup --python-use-system-env -P erender.py -- "$4" 2>&1 | grep -E "^SHOT|FAIL|Error|line [0-9]+, in" | tail -12 & done
  wait
fi
python3 stills.py "$1" "$2" "$3" "$4" 2>&1 | grep -v -i fontconfig | tail -15
