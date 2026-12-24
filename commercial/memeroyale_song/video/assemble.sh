#!/bin/bash
# grade + encode shot-aligned sections as soon as their frames exist, then join them and add the whole song
cd /home/user/Claude/commercial/memeroyale_song/video; P=/root/mrv/part; mkdir -p $P
python3 - > $P/ranges <<'P'
import json
E=json.load(open('edl.json')); a=1; n=0
for s in E:
    if s['f1']-a>=380 or s is E[-1]: print(f"{a}-{s['f1']}"); a=s['f1']+1
P
end=$(( $(date +%s) + 6800 ))
while [ $(date +%s) -lt $end ]; do
  left=0
  while read r; do [ -f $P/$r.mp4 ] && continue; a=${r%-*}; b=${r#*-}; ok=1
    for f in $(seq -f %04g $a $b); do [ -f /root/mrv/final/f_$f.jpg ] && [ -f /root/mrv/final/m_$f.png ] || { ok=0; break; }; done
    [ $ok = 1 ] || { left=1; continue; }
    python3 finish.py /root/mrv/final /root/mrv/song/song.wav $P/tmp_$r.mp4 $r > $P/$r.log 2>&1 && mv $P/tmp_$r.mp4 $P/$r.mp4 || { echo FAIL $r; tail -5 $P/$r.log; exit 1; }
    echo "$r $(grep -h flashes $P/$r.log)"
  done < $P/ranges
  [ $left = 0 ] && break; sleep 30
done
[ $left = 0 ] || exit 3
mkdir -p /root/mrv/vo; : > /root/mrv/vo/list
while read r; do ffmpeg -y -v error -i $P/$r.mp4 -map 0:v -c copy -an /root/mrv/vo/$r.h264.mp4 </dev/null; echo "file '/root/mrv/vo/$r.h264.mp4'" >> /root/mrv/vo/list; done < $P/ranges
ffmpeg -y -v error -f concat -safe 0 -i /root/mrv/vo/list -c copy -an /root/mrv/vo/all.mp4
ffmpeg -y -v error -i /root/mrv/vo/all.mp4 -i /root/mrv/song/song.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 320k -movflags +faststart /root/mrv/Meme_Royale_video.mp4
