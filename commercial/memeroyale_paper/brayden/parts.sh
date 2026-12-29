#!/bin/bash
# parts.sh LAYERDIR LIST.json : draw the missing parts, NP (4) Blenders side by side; NP=2 while a voice model is loaded (memory). A Blender that falls over is started again (Embree dies now and then between sets).
cd "$(dirname "$0")"; export SPP=${SPP:-10} OMP_NUM_THREADS=1; NP=${NP:-4}
one() { for k in 1 2 3 4 5 6; do o=$(LISTPART=$1/$NP /opt/blender/blender-4.2.3-linux-x64/blender -b -t 1 --factory-startup --python-use-system-env -P cutouts.py -- $2 $3 2>&1 | grep "PARTS\|DONE\|Error\|File \""); echo "$o"; grep -q "DONE\|Error" <<< "$o" && break; done; }
for ((i=0; i<NP; i++)); do one $i $1 $2 & done; wait
