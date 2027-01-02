#!/bin/bash
# final.sh OUT.mp4: the adventure film from clips and folders (edit.py) + /dev/shm/mix.wav (soundtrack.py) -> film, then the checks (frames, black, frozen, loudness, quiet holes)
set -e; cd "$(dirname "$0")"; export TMPDIR=/dev/shm/tmp PYTHONDONTWRITEBYTECODE=1; P=/dev/shm/picture.mp4
CRF=12 PRESET=fast python3 edit.py $P
E=$(python3 -c "import cut; print(cut.TOTAL/24)")
ffmpeg -hide_banner -loglevel error -y -i $P -i /dev/shm/mix.wav -filter_complex "[0:v]tpad=stop_mode=clone:stop=38,fade=t=out:st=$(python3 -c "print($E+.35)"):d=1.1,format=yuv420p[v];[1:a]volume=-2.2dB[a]" -map "[v]" -map "[a]" -t $(python3 -c "print($E+1.45)") -c:v libx264 -preset medium -crf ${CRF:-18} -tune animation -color_primaries bt709 -color_trc bt709 -colorspace bt709 -c:a aac -b:a 256k -aac_coder fast -aac_tns 0 -aac_pns 0 -aac_ms 0 -movflags +faststart -shortest "$1"
ffprobe -v error -show_entries format=duration,size:stream=codec_name,width,height,nb_frames -of csv=p=0 "$1"
ffmpeg -hide_banner -nostats -i "$1" -vf "blackdetect=d=0.08:pix_th=0.06,freezedetect=n=0.0005:d=0.25" -af ebur128=peak=true,silencedetect=n=-45dB:d=0.25 -f null - 2>&1 | grep -v "TARGET:" | grep -E "black_start|freeze_(start|dur)|silence_|I:|LRA:|Peak:"
