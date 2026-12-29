#!/bin/bash
# render.sh "1 2 3 ..." : (after clock.py for every scene) lays out the scenes, draws the missing parts, puts them together without sound -> /root/bray/film/s<n>.mp4. Finished scenes are kept: delete the mp4 to do one again.
# Delete the parts in $D after a change of puppets, people, look, rooms or places. Sound: mix.py n, master.py; join.sh makes the episode.
cd "$(dirname "$0")"; D=${D:-/dev/shm/bp}; O=/root/bray/film; mkdir -p $D $O
for n in $1; do [ -f $O/s$n.mp4 ] && continue; python3 run.py $n $D && ./parts.sh $D $D/parts$n.json && SC=$n python3 stage.py $D $O/s$n.part.mp4 - && mv $O/s$n.part.mp4 $O/s$n.mp4 && rm $D/frames$n.json; done
