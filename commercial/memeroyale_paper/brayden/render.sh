#!/bin/bash
# render.sh SCENE [OUT.mp4] : (after clock.py and mix.py) lays out the scene, draws missing parts, puts it together. Delete the parts in $D after a change of puppets, people, look, rooms or places.
cd "$(dirname "$0")"; export SC=$1; D=${D:-/dev/shm/bp}; mkdir -p $D
python3 run.py $1 $D && ./parts.sh $D $D/parts$1.json && python3 stage.py $D "${2:-/root/bray/film/s$1.mp4}" /root/bray/scene$1.wav
