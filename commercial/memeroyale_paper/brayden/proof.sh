#!/bin/bash
# proof.sh N : after voices.py say -> choose takes, treat, time, stills, sound, picture of ONE scene -> /root/bray/film/proof<N>.mp4 (levelled like the episode). Run it with run_in_background.
cd "$(dirname "$0")"; set -e; N=$1; F=/root/bray/film; export THR=4 MALLOC_ARENA_MAX=2; P=${PY:-python3}
[ -n "$SKIPVOICE" ] || { $P voice.py score | tail -2; $P voice.py plan ; $P voice.py make | tail -2; $P words.py | grep -v "missed 0" || true; }
SC=$N python3 clock.py; SC=$N python3 lips.py | grep -v Warn | awk '{ if ($5+0 < .2) print "lips unsure", $0 }'; python3 mix.py $N
rm -f $F/s$N.mp4; ./render.sh "$N"
o=$(ffmpeg -hide_banner -y -i $F/raw$N.wav -af loudnorm=I=-14.5:TP=-1.5:LRA=11:print_format=json -f null - 2>&1 | grep '"input_i"' | grep -o '[-0-9.]*')
g=$(python3 -c "print(round(-14.5-($o),2))")
ffmpeg -v error -y -i $F/s$N.mp4 -i $F/raw$N.wav -map 0:v -map 1:a -af "volume=${g}dB,alimiter=limit=.82:attack=2:release=80:level=0" -ar 48000 -c:v copy -c:a aac -b:a 256k -movflags +faststart -shortest $F/proof$N.mp4
ffprobe -v error -show_entries stream=duration -of csv $F/proof$N.mp4; echo "PROOF $N gain $g dB"
