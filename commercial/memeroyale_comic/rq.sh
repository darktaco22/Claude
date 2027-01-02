#!/bin/bash
# rq.sh LIST: render every shot named in LIST (one name a line; lines may be added while it runs) at full size into /dev/shm/full/SHOT, then save it as a clip (clip.sh; edit.py reads the clips).
# Each shot renders from its own frozen copy of the code. A shot whose processes died is started again. Exit 3 = time is up, run it again.
L=$1; T0=$SECONDS; B=${RENDER_BUDGET:-5700}
export TMPDIR=/dev/shm/tmp PYTHONDONTWRITEBYTECODE=1; mkdir -p /dev/shm/tmp /root/gp/done      # marks and clips on the disk: they outlive a restart
H="$(cd "$(dirname "$0")" && pwd)"
n() { find /dev/shm/full/$1 -maxdepth 1 -name '????.jpg' 2>/dev/null | wc -l; }
while :; do
  W=; F=
  while read -r s rest; do
    [ -z "$s" ] && continue
    [ -e "/root/gp/done/$s" ] || { W=$s; break; }
  done < "$L"
  [ -z "$W" ] && { echo QUEUE EMPTY; exit 0; }
  N=$(cd "$H" && python3 -c "import cut; print(next(a + n for s, a, n in cut.CUT if s == '$W'))" 2>/dev/null || echo 0)
  R=/dev/shm/snap_q$$; SN=$R/commercial/memeroyale_comic; mkdir -p $SN                                 # the copy sits in the same tree: the code reads its neighbours (../memeroyale_anime ...)
  for x in "$H"/../*; do x=$(realpath "$x"); [ "$x" = "$H" ] || ln -sfn "$x" $R/commercial/$(basename "$x"); done
  for x in "$H"/*; do case $x in *.py|*.sh) cp "$x" $SN/;; *) ln -sfn "$x" $SN/$(basename "$x");; esac; done
  t1=$SECONDS
  for try in 1 2 3; do
    (cd $SN && bash shot.sh $W /dev/shm/full/$W 2 1 1006 2>&1 | tail -1)
    K=$(n $W); echo "$W $K of $N ($((SECONDS - T0)) s)"
    [ "$K" -ge "$N" ] && break
    [ $((SECONDS - t1)) -lt 25 ] && { echo "$W dies at once: broken code, stopped"; exit 1; }
    [ $((SECONDS - T0)) -gt $B ] && { echo RELAUNCH; exit 3; }
  done
  [ "$K" -ge "$N" ] && (cd "$H" && bash clip.sh /dev/shm/full/$W $W) && touch /root/gp/done/$W || { echo "$W FAILED, stopped: look at it"; exit 1; }      # never marked as done, never skipped quietly
  [ $((SECONDS - T0)) -gt $B ] && { echo RELAUNCH; exit 3; }
done
