#!/bin/bash
# finish.sh OUT.mp4 : composite every frame, mix the sound, encode, check. Needs $ANI/lay from render.py.
set -e
cd "$(dirname "$0")"; ANI=${ANI:-/root/ani}; STEMS=${STEMS:-/root/mrv/song/stems/htdemucs/song}
[ -n "$SKIP_COMP" ] || python3 comp.py all $ANI/out
python3 check.py $ANI/out
python3 sound.py $STEMS $ANI/mix.wav
ffmpeg -y -v error -framerate 24 -i $ANI/out/%04d.png -i $ANI/mix.wav -map 0:v -map 1:a -af "loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000,apad" \
  -vf "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p" -c:v libx264 -preset slow -crf 14 -tune animation \
  -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 256k -frames:v $(python3 -c "import shots;print(shots.TOTAL)") -shortest -movflags +faststart "$1"
ffprobe -v error -count_frames -show_entries stream=codec_type,nb_read_frames,duration,width,height -of csv "$1"
