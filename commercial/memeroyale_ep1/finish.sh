#!/bin/bash
# finish.sh OUT.mp4 : clips -> check -> sound -> encode. Plates come from erender.py (see HANDOFF.md).
set -e
cd "$(dirname "$0")"; export EP=${EP:-/root/ep1} LAY=${LAY:-lay}; SONG=${SONG:-/root/mrv/song}
python3 clips.py all 2>&1 | grep -v -i fontconfig
python3 echeck.py
[ -n "$KEEPMIX" ] || { python3 escore.py $EP/score.wav; python3 esound.py $EP/score.wav $SONG/stems/htdemucs/song $SONG/song.wav $EP/mix.wav; }
python3 - > $EP/list.txt <<P
import core
core.load()
print('\n'.join(f"file '$EP/clips/{s}.mkv'" for s in core.ORDER))
P
ffmpeg -y -v error -f concat -safe 0 -i $EP/list.txt -i $EP/mix.wav -map 0:v -map 1:a -af "loudnorm=I=-14:TP=-1.5:LRA=14,aresample=48000,apad" \
  -vf "setpts=N/24/TB,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p" -r 24 -c:v libx264 -preset slow -crf ${CRF:-17} -tune animation -maxrate 24M -bufsize 48M \
  -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 256k -shortest -movflags +faststart "$1"
ffprobe -v error -count_frames -show_entries stream=codec_type,nb_read_frames,duration,width,height -of csv "$1"; ls -la "$1"
