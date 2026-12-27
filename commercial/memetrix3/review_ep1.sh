#!/bin/bash
# review_ep1.sh "c5b,c7c" "c05,c9a" ... : the posed review of episode 1's fights, one Blender a group, side by side (three at most)
cd "$(dirname "$0")"; BL=/opt/blender/blender-4.2.3-linux-x64/blender
for g in "$@"; do n=${g//,/_}; mkdir -p /root/ep1/rev/$n; DUELS=$g $BL -b --python-use-system-env -P review.py -- fights/ep1_troll.py /root/ep1/rev/$n --passes 4 > /root/ep1/rev/$n.log 2>&1 & done; wait
for g in "$@"; do grep -h "^MISS\|^EARLY\|REVIEW posed\|Error" /root/ep1/rev/${g//,/_}.log | cut -c1-700; done
