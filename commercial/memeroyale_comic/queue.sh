#!/bin/bash
# queue.sh OUTROOT shot...: shots one after another at full size; run again to fill gaps. Exit 3 = not finished before the time budget
cd "$(dirname "$0")"; R=$1; shift; T0=$SECONDS
for s in "$@"; do
  [ $((SECONDS-T0)) -gt 5400 ] && { echo RELAUNCH; exit 3; }
  echo "$s $(bash shot.sh $s $R/$s ${P:-2} 1 1006 | tr '\n' ' ') $((SECONDS-T0)) s"
done
