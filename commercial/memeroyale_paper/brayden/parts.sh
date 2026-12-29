#!/bin/bash
# parts.sh LAYERDIR LIST.json : draw the missing parts, 4 Blenders side by side
cd "$(dirname "$0")"; export SPP=${SPP:-10} OMP_NUM_THREADS=1
for i in 0 1 2 3; do PART=$i/4 /opt/blender/blender-4.2.3-linux-x64/blender -b -t 1 --factory-startup --python-use-system-env -P cutouts.py -- $1 $2 2>&1 | grep --line-buffered "PARTS\|DONE\|Error\|File \"" & done; wait
