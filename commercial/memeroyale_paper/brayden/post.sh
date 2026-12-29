#!/bin/bash
# post.sh : chosen takes -> treated voices -> word times -> clocks -> cut check -> the sound of all nine scenes (run after voice.py score)
cd "$(dirname "$0")"; set -e
cp /root/bray/time1.json /tmp/time1.was 2>/dev/null || true
python3 voice.py plan > /root/bray/plan.txt; python3 voice.py make | tail -2; python3 words.py | grep -v "missed 0 " || true
for n in 1 2 3 4 5 6 7 8 9; do SC=$n python3 clock.py; done
cmp /root/bray/time1.json /tmp/time1.was && echo SCENE 1 TIMING UNCHANGED || true
for n in 1 2 3 4 5 6 7 8 9; do python3 cutcheck.py $n; done
printf '%s\n' 1 2 3 4 5 6 7 8 9 | xargs -P ${NP:-2} -I{} sh -c 'python3 mix.py {} > /root/bray/film/mix{}.log 2>&1 && echo mixed {} || { echo MIX {} FAILED; tail -3 /root/bray/film/mix{}.log; }'
python3 master.py
