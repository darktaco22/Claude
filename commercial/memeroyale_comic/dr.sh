#!/bin/bash
# dr.sh "shot f,f" "shot f" ...: several drafts one after the other, only errors shown, then one sheet /dev/shm/gp/v.jpg
cd "$(dirname "$0")"; n=""
for a in "$@"; do set -- $a; bash draft.sh $1 $2 503 1 2>&1 | grep -E "Error|line [0-9]|CROWD"; n="$n $1"; done
python3 st.py $n
