#!/bin/bash
# clip.sh DIR NAME [n frames]: a finished shot goes to the permanent disk as a near-lossless film (/root/gp/clips/NAME.mp4, every frame a key frame group of 12), its pictures are deleted only if the film holds them all
D=$1; N=$2; C=/root/gp/clips; mkdir -p $C; k=$(ls $D/????.jpg | wc -l); a=$(ls $D/????.jpg | head -1); a=$(basename $a .jpg)
ffmpeg -hide_banner -loglevel error -y -framerate 24 -start_number $((10#$a)) -i $D/%04d.jpg -c:v libx264 -preset medium -crf ${CRF:-14} -g 12 -pix_fmt yuv420p -threads 2 $C/$N.tmp.mp4 && m=$(ffprobe -v error -count_packets -show_entries stream=nb_read_packets -of csv=p=0 $C/$N.tmp.mp4)
[ "$m" = "$k" ] || { echo "$N: $m of $k frames, pictures kept"; exit 1; }
mv $C/$N.tmp.mp4 $C/$N.mp4; echo "$((10#$a)) $k" > $C/$N.txt; [ -n "$KEEP" ] || find $D -maxdepth 1 -name '????.jpg' -delete; echo "$N $k frames $(du -m $C/$N.mp4 | cut -f1) MB"
