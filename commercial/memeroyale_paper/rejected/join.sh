#!/bin/bash
# join.sh OUT.mp4 : parts + final mix -> master, and a phone version next to it
cd /root/rej/film; ls s?_??.mkv | sort | sed "s/.*/file '\/root\/rej\/film\/&'/" > list.txt
E="-c:a aac -b:a 256k -movflags +faststart -shortest"
ffmpeg -v error -y -f concat -safe 0 -i list.txt -i ${WAV:-/root/rej/final.wav} -map 0:v -map 1:a -c:v libx264 -preset medium -crf 17 -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 $E "$1"
ffmpeg -v error -y -i "$1" -vf scale=1280:720 -c:v libx264 -preset medium -crf 23 -c:a aac -b:a 160k -movflags +faststart "${1%.mp4}_phone.mp4"
ls -lh "$1" "${1%.mp4}_phone.mp4"
