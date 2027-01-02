#!/bin/bash
# rooms.sh: everything of the real room that only lives in /dev/shm (a restart empties it): depth + key pictures (Cycles), the pictures on his screen (homepic), then room, dive and home for edit.py.
# Run it again to fill gaps. Alone: the room Blender takes 4 to 5 GB, never beside rq.sh.
cd "$(dirname "$0")"; export TMPDIR=/dev/shm/tmp PYTHONDONTWRITEBYTECODE=1
BL="/opt/blender/blender-4.2.3-linux-x64/blender -b --factory-startup --python-use-system-env"
[ -s /root/gp/clips/room.mp4 ] && [ -s /root/gp/clips/dive.mp4 ] && [ -s /root/gp/clips/home.mp4 ] && { echo room, dive, home are there; exit 0; }
mkdir -p /dev/shm/tmp
n() { find "$1" -maxdepth 1 -name "$2" 2>/dev/null | wc -l; }
mkdir -p /dev/shm/ride /dev/shm/room /dev/shm/roomd
[ $(n /dev/shm/ride '????.jpg') -ge 30 ] || ffmpeg -v error -y -i /root/gp/clips/ride.mp4 -frames:v 30 -start_number 0 -q:v 1 /dev/shm/ride/%04d.jpg
[ $(n /dev/shm/roomd '????.exr') -ge 55 ] || $BL -P room.py -- /dev/shm/roomd 0 1 depth 2>&1 | grep -E "Error|line " ; echo depth $(n /dev/shm/roomd '????.exr')
K=; for f in 0 12 24 36 48 60 72 84 96 120 144 168 192 216; do [ -s /dev/shm/room/$(printf %04d $f).png ] || K=$K,$f; done
[ -n "$K" ] && $BL -P room.py -- /dev/shm/room 0 1 12 80 32 ${K#,} 2>&1 | grep -E "Error|line "; echo keys $(n /dev/shm/room '????.png')
bash shot.sh homepic /dev/shm/full/homepic 2 1 1006 2>&1 | tail -1; echo mattes $(n /dev/shm/full/homepic '????.m.png')
for i in 0 1; do (python3 roomwarp.py /dev/shm/room /dev/shm/roomd /dev/shm/roomf $i 2; python3 dive.py /dev/shm/dive /dev/shm/ride $i/2; python3 home.py /dev/shm/homef $i 2) 2>&1 | grep -E "Error|line " & done; wait
echo room $(n /dev/shm/roomf '????.*') of 217, dive $(n /dev/shm/dive '????.*') of 84, home $(n /dev/shm/homef '????.*') of 177
[ $(n /dev/shm/roomf '????.jpg') = 217 ] && [ $(n /dev/shm/dive '????.jpg') = 84 ] && [ $(n /dev/shm/homef '????.jpg') = 177 ] || exit 1
for s in roomf:room dive:dive homef:home; do KEEP=1 bash clip.sh /dev/shm/${s%:*} ${s#*:} || exit 1; done      # on the disk: edit.py reads clips first
