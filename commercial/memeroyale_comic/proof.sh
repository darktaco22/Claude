#!/bin/bash
# proof.sh OUT.mp4 shot shot ...: consecutive shots from their finished pictures (/dev/shm/full/SHOT) with their stretch of /dev/shm/mix.wav, then the checks. For showing one game to the user before the rest is redone
set -e; cd "$(dirname "$0")"; O=$1; shift; L=/dev/shm/tmp/proof.txt; : > $L
python3 - "$@" > /dev/shm/tmp/proof.env <<'P'
import cut, glob, sys
n = {s: k for s, a, k in cut.CUT}; a = {s: a for s, a, k in cut.CUT}
with open('/dev/shm/tmp/proof.txt', 'w') as o:
    for s in sys.argv[1:]:
        for f in range(a[s], a[s] + n[s]):
            p = f'/dev/shm/full/{s}/{f:04d}.jpg'; open(p).close()          # a missing picture stops here
            o.write(f"file '{p}'\nduration {1 / 24:.9f}\n")
print(f'A={cut.START[sys.argv[1]] / 24}; D={sum(n[s] for s in sys.argv[1:]) / 24}')
P
. /dev/shm/tmp/proof.env
ffmpeg -hide_banner -loglevel error -y -f concat -safe 0 -i $L -ss $A -t $D -i /dev/shm/mix.wav -vf "fps=24,format=yuv420p" -af "afade=t=in:d=0.15,afade=t=out:st=$(python3 -c "print($D-.6)"):d=0.6" -t $D -c:v libx264 -preset medium -crf ${CRF:-16} -tune animation -color_primaries bt709 -color_trc bt709 -colorspace bt709 -c:a aac -b:a 256k -movflags +faststart "$O"
ffprobe -v error -show_entries format=duration,size:stream=codec_name,width,height,nb_frames -of csv=p=0 "$O"
ffmpeg -hide_banner -nostats -i "$O" -vf "blackdetect=d=0.08:pix_th=0.06,freezedetect=n=0.0005:d=0.2" -af ebur128=peak=true,silencedetect=n=-45dB:d=0.25 -f null - 2>&1 | grep -v "TARGET:" | grep -E "black_start|freeze_(start|dur)|silence_|I:|LRA:|Peak:" || true
