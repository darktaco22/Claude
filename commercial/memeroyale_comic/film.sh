#!/bin/bash
# film.sh OUT.mp4: the whole film from nothing, after a restart too: inputs, every shot of cut.py, the room, sound, film, checks. Finished shots are kept on the disk.
# Run in the background with timeout 7200000; exit 3 = time is up, run it again.
cd "$(dirname "$0")"; export TMPDIR=/dev/shm/tmp PYTHONDONTWRITEBYTECODE=1; mkdir -p $TMPDIR; T=$SECONDS
bash fetch.sh | tail -4
python3 -c "import cut; print('\n'.join(c[0] for c in cut.CUT if c[0] not in ('room', 'dive', 'home')))" > /root/gp/queue.txt
bash rq.sh /root/gp/queue.txt || exit $?
[ -s /root/gp/clips/home.mp4 ] || [ $((SECONDS - T)) -lt 3600 ] || { echo RELAUNCH; exit 3; }
bash rooms.sh || exit 1
[ -s /dev/shm/score.wav ] || python3 score3.py /dev/shm/score.wav
python3 soundtrack.py /dev/shm/mix.wav 2>&1 | grep levels
bash final.sh "$1"
