#!/bin/bash
# dr.sh "shot f,f" "shot f" ...: several drafts one after the other, only errors and refusals (no room) shown, old pictures removed first so a failed draft can't pass for a new one, then one sheet /dev/shm/gp/v.jpg
cd "$(dirname "$0")"; n=""
for a in "$@"; do set -- $a; find /dev/shm/gp -name "v_$1.jpg" -delete; bash draft.sh $1 $2 503 1 2>&1 | grep -E "Error|line [0-9]|CROWD|no room| 0 pictures"; n="$n $1"; done
python3 st.py $n
