#!/bin/bash
# join.sh OUT.mp4 : the nine scenes and episode.wav -> one film
O=/root/bray/film; for n in 1 2 3 4 5 6 7 8 9; do echo "file $O/s$n.mp4"; done > $O/list.txt
ffmpeg -v error -y -f concat -safe 0 -i $O/list.txt -i $O/episode.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -movflags +faststart -shortest "$1"; ffprobe -v error -show_entries stream=duration,nb_frames -of csv "$1"
