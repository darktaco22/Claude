#!/bin/bash
# parts.sh LAY SHOT FROM TO STEP : one long shot, two Blenders side by side (even and odd drawings). Finished drawings are kept.
cd "$(dirname "$0")"; export EP=${EP:-/root/ep1} LAY=$1 RES=${RES:-2560x1440}
B=/opt/blender/blender-4.2.3-linux-x64/blender
$B -b --factory-startup --python-use-system-env -P erender.py -- $2 $3 $4 $((2*$5)) 2>&1 | grep -E "^SHOT|FAIL|Error|RELAUNCH" &
$B -b --factory-startup --python-use-system-env -P erender.py -- $2 $(($3+$5)) $4 $((2*$5)) 2>&1 | grep -E "^SHOT|FAIL|Error|RELAUNCH"
wait
