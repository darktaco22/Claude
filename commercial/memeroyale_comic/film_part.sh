#!/bin/bash
# film_part.sh OUT.mp4 FROM TO: a stretch of the film from clips and folders (edit.py) with its piece of /dev/shm/mix.wav, then the checks. For showing finished games
set -e; cd "$(dirname "$0")"; export TMPDIR=/dev/shm/tmp PYTHONDONTWRITEBYTECODE=1; P=/dev/shm/part_$$.mp4
CRF=12 PRESET=veryfast python3 edit.py $P $2 $3
eval $(python3 -c "
import cut; n={s:k for s,a,k in cut.CUT}; a=cut.START['$2']; b=cut.START['$3']+n['$3']
print(f'A={a/24}; D={(b-a)/24}')")
ffmpeg -hide_banner -loglevel error -y -i $P -ss $A -t $D -i /dev/shm/mix.wav -map 0:v -map 1:a -af "volume=-2.2dB,afade=t=in:d=0.15,afade=t=out:st=$(python3 -c "print($D-.6)"):d=0.6" -t $D -c:v libx264 -preset medium -crf ${CRF:-17} -tune animation -pix_fmt yuv420p -color_primaries bt709 -color_trc bt709 -colorspace bt709 -c:a aac -b:a 256k -aac_coder fast -aac_tns 0 -aac_pns 0 -aac_ms 0 -movflags +faststart "$1"
find /dev/shm -maxdepth 1 -name "part_$$.mp4" -delete
ffprobe -v error -show_entries format=duration,size:stream=codec_name,width,height,nb_frames -of csv=p=0 "$1"
ffmpeg -hide_banner -nostats -i "$1" -vf "blackdetect=d=0.08:pix_th=0.06,freezedetect=n=0.0005:d=0.2" -af ebur128=peak=true,silencedetect=n=-45dB:d=0.25 -f null - 2>&1 | grep -v "TARGET:" | grep -E "black_start|freeze_(start|dur)|silence_|I:|LRA:|Peak:" || true
