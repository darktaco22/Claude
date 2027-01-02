#!/bin/bash
# steps.sh SHOT...: every footfall the motion layer plants in these shots -> /dev/shm/tmp/acts/SHOT.txt (for the sounds: contacts.py turns them into contacts.json, sfx2.py puts a step on each)
cd "$(dirname "$0")"; export TMPDIR=/dev/shm/tmp PYTHONDONTWRITEBYTECODE=1 PREV=1 STEPS=1; mkdir -p /dev/shm/tmp/acts
for s in "$@"; do timeout 200 /opt/blender/blender-4.2.3-linux-x64/blender -t 1 -b --factory-startup --python-use-system-env -P film.py -- $s /dev/shm/p_probe 0 1 1 134 9999 2>&1 | grep "^ACT\|^STEPS\|^ARMS" > /dev/shm/tmp/acts/$s.txt; echo $s $(grep -c STEPS /dev/shm/tmp/acts/$s.txt); done
