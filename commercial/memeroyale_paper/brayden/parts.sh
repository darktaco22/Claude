#!/bin/bash
# parts.sh LAYERDIR LIST.json : draw the missing parts, NP (4) Blenders side by side; NP=2 while a voice model is loaded (memory)
cd "$(dirname "$0")"; export SPP=${SPP:-10} OMP_NUM_THREADS=1; NP=${NP:-4}
for ((i=0; i<NP; i++)); do PART=$i/$NP /opt/blender/blender-4.2.3-linux-x64/blender -b -t 1 --factory-startup --python-use-system-env -P cutouts.py -- $1 $2 2>&1 | grep --line-buffered "PARTS\|DONE\|Error\|File \"" & done; wait
