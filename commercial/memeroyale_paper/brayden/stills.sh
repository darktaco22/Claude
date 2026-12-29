#!/bin/bash
# stills.sh "2 3 4" [shots .5] : test pictures of these scenes -> /dev/shm/st<n>/ (BRAY=folder with the timing)
cd "$(dirname "$0")"; D=/dev/shm/bp; mkdir -p $D
for n in $1; do python3 run.py $n $D ${2:-shots} $3 && ./parts.sh $D $D/stillparts$n.json && rm -f /dev/shm/st$n/s*.jpg && mkdir -p /dev/shm/st$n && SC=$n python3 stage.py $D stills /dev/shm/st$n; done
