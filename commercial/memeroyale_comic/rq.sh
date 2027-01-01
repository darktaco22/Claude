#!/bin/bash
# rq.sh LIST: render every shot named in LIST (one name a line; lines may be added while it runs) at full size into /dev/shm/full/SHOT, then save it as a clip (clip.sh; edit.py reads the clips).
# Each shot renders from its own frozen copy of the code. A shot whose processes died is started again. Exit 3 = time is up, run it again.
L=$1; T0=$SECONDS; B=${RENDER_BUDGET:-5700}
export TMPDIR=/dev/shm/tmp PYTHONDONTWRITEBYTECODE=1
H="$(cd "$(dirname "$0")" && pwd)"
n() { find /dev/shm/full/$1 -maxdepth 1 -name '????.jpg' 2>/dev/null | wc -l; }
while :; do
  W=; F=
  while read -r s rest; do
    [ -z "$s" ] && continue
    [ -e "/dev/shm/tmp/qdone_$s" ] || { W=$s; break; }
  done < "$L"
  [ -z "$W" ] && { echo QUEUE EMPTY; exit 0; }
  N=$(cd "$H" && python3 -c "import cut; print(next(a + n for s, a, n in cut.CUT if s == '$W'))" 2>/dev/null || echo 0)
  SN=/dev/shm/snap_q$$; mkdir -p $SN; cp "$H"/*.py "$H"/*.sh $SN/
  for try in 1 2 3; do
    (cd $SN && bash shot.sh $W /dev/shm/full/$W 2 1 1006 2>&1 | tail -1)
    K=$(n $W); echo "$W $K of $N ($((SECONDS - T0)) s)"
    [ "$K" -ge "$N" ] && break
    [ $((SECONDS - T0)) -gt $B ] && { echo RELAUNCH; exit 3; }
  done
  [ "$K" -ge "$N" ] && (cd "$H" && bash clip.sh /dev/shm/full/$W $W) && touch /dev/shm/tmp/qdone_$W || { echo "$W FAILED"; touch /dev/shm/tmp/qdone_$W; }
  [ $((SECONDS - T0)) -gt $B ] && { echo RELAUNCH; exit 3; }
done
