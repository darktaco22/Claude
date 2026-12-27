#!/bin/bash
# review_relay.sh [uid ...] : the posed review of every blow in episode 1's relays, two Blenders at a time; then memeroyale_ep1/reach.json
cd "$(dirname "$0")"; BL=/opt/blender/blender-4.2.3-linux-x64/blender
W=${*:-pepe bonk swordcat toshi popcat pudgy thisisfine moodeng goat floki walter michi pnut cate slerf lmao pippin}
rm -f ../memeroyale_ep1/reach.d/*.json
one() { mkdir -p /root/ep1/rev/relay_$1; WHO=$1 $BL -b --python-use-system-env -P review.py -- fights/ep1_relay.py /root/ep1/rev/relay_$1 --passes 3 > /root/ep1/rev/relay_$1.log 2>&1; grep -h "^MISS\|REVIEW posed\|Error" /root/ep1/rev/relay_$1.log | sed "s/^/$1: /" | cut -c1-300; }
export -f one; export BL
echo $W | tr ' ' '\n' | xargs -P 2 -I{} bash -c 'one {}'
cd ../memeroyale_ep1; python3 -c "
import json,glob
d={}
[d.update(json.load(open(f))) for f in sorted(glob.glob('reach.d/*.json'))]
json.dump(d,open('reach.json','w'),indent=0); print(d)"
