#!/bin/bash
# finish.sh OUT.mp4 : clips -> check -> sound -> encode. Plates come from erender.py (see HANDOFF.md).
set -e
cd "$(dirname "$0")"; export EP=${EP:-/root/ep1} LAY=${LAY:-lay}; SONG=${SONG:-/root/mrv/song}
python3 clips.py all 2>&1 | grep -v -i fontconfig
export G=$GUARD                                                 # GUARD=1: soften what strobes (eguard.py, into $EP/clips_g). Off since the third cut: the film is posted with a flash warning
[ -z "$GUARD" ] || python3 eguard.py 2>&1 | grep -v -i fontconfig
python3 echeck.py
[ -n "$KEEPMIX" ] || { python3 escore.py $EP/score.wav; python3 esound.py $EP/score.wav $SONG/stems/htdemucs/song $SONG/song.wav $EP/mix.wav; }
python3 - > $EP/list.txt <<P
import core, os
core.load()
g = lambda s: '$EP/clips_g/%s.mkv' % s if '$GUARD' and os.path.exists('$EP/clips_g/%s.mkv' % s) else '$EP/clips/%s.mkv' % s
print('\n'.join("file '%s'" % g(s) for s in core.ORDER))
P
I=$(ffmpeg -hide_banner -nostats -i $EP/mix.wav -af ebur128 -f null - 2>&1 | awk '/^ *I:/{v=$2} END{print v}')
G=$(python3 -c "print(round(-14.0 - ($I), 2))"); echo "mix $I LUFS, one gain of $G dB for the whole film, then a peak limiter"
ffmpeg -y -v error -f concat -safe 0 -i $EP/list.txt -i $EP/mix.wav -map 0:v -map 1:a -af "volume=${G}dB,alimiter=limit=0.82:attack=4:release=60:level=disabled,aresample=48000,apad" \
  -vf "setpts=N/24/TB,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p" -r 24 -c:v libx264 -preset slow -crf ${CRF:-17} -tune animation -maxrate 24M -bufsize 48M \
  -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 256k -shortest -movflags +faststart "$1"
ffprobe -v error -count_frames -show_entries stream=codec_type,nb_read_frames,duration,width,height -of csv "$1"; ls -la "$1"
