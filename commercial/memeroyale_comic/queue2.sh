#!/bin/bash
# queue2.sh: every shot of the long version in film order, full size; a finished one becomes a clip on the permanent disk (/root/gp/clips) and its pictures go. Run again to go on. Exit 3 = time budget used: run it again
mkdir -p /root/gp/clips; cd "$(dirname "$0")"; T0=$SECONDS; R=/dev/shm/full
LIST=${LIST:-"bat1 bat2 race1 race2 chick army1 army2 hop sam1 sam2 sam3 moon1 moonvs moon2 moon3 moon4 temple1 ember1 crack roar flee leap arc1 arc2 dark1 dark2 alone1 alone2 spark save pop1 pop2 pop3 pop4 pop5 pop6 pop7 pop8 lineup charge clash frozen relay candle rise spine hita hitb hitc gulp inside core burst refill party bye war1 war2 war3 war4 fall land reveal walk flyby store ride"}
for s in $LIST; do
  [ -s /root/gp/clips/$s.mp4 ] && continue
  [ $((SECONDS-T0)) -gt ${RENDER_BUDGET:-6000} ] && { echo RELAUNCH; exit 3; }
  n=$(bash shot.sh $s $R/$s ${P:-2} 1 1006 | tail -3 | tr '\n' ' ')
  echo "$s $n $((SECONDS-T0)) s | $(bash clip.sh $R/$s $s) | free $(df -m / | awk 'END{print $4}') MB"
done
echo ALL DONE
