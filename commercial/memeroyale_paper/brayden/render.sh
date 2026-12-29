#!/bin/bash
# render.sh OUT.mp4 : all layers of the scene (4 Blenders side by side, one thread each; what exists is kept), then put together with the mix. After a change of look or timing delete $D.
cd "$(dirname "$0")"; D=${D:-/dev/shm/bl}; mkdir -p $D; export PYTHONHASHSEED=0 RES=${RES:-1920x1080} SPP=${SPP:-12} OMP_NUM_THREADS=1
for i in 0 1 2 3; do PART=$i/4 /opt/blender/blender-4.2.3-linux-x64/blender -b -t 1 --factory-startup --python-use-system-env -P play.py -- $D 2>&1 | grep --line-buffered "LAYERS\|DONE\|Error\|File \"" & done; wait
python3 comp.py $D "$1" /root/bray/scene1.wav
