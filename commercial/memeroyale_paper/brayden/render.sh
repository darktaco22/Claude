#!/bin/bash
# render.sh OUT.mp4 : (after clock.py and mix.py) lays out the scene, draws missing parts, puts it together. Delete $D after a change of puppets.py, look.py or rooms.py.
cd "$(dirname "$0")"; D=${D:-/dev/shm/bp}; mkdir -p $D
python3 scene1.py $D && ./parts.sh $D $D/parts.json && python3 stage.py $D "$1" /root/bray/scene1.wav
