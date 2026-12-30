"""calm.py : after `voice.py score` -> picks.json gets the calmest good take of every line that has none yet: words right first, then nearest to the character's talking pitch (PITCH, before the speed-up), no holes, a normal speed."""
import json
import os
import sys
import numpy as np
from lines import EVERY as L
H = os.path.dirname(os.path.abspath(__file__))
PITCH = dict(PEPE=188, BONK=175, BONKTV=165, APU=325, CHILL=107, MOM=218, DAD=132, BRAYDEN=150, NURSE=192, NURSETEL=192, DOCTOR=132, TOLY=142, COOK=108, GRANDMA=205, TURTLE=175)
SPELL = {'braden': 'brayden', 'bradens': 'braydens', "braden's": "brayden's", 'braided': 'brayden', 'appu': 'apu', 'heppy': 'pepe', 'peppy': 'pepe', '27': 'twenty-seven', '18': 'eighteen', '14': 'fourteen', '204': 'two oh four', 'mr': 'mister', '260': 'two hundred and sixty', 'want': 'wanna'}
S = json.load(open('/root/bray/vq/score.json'))
P = json.load(open(H + '/picks.json'))
n = lambda s: ' '.join(SPELL.get(w.strip('.,!?'), w.strip('.,!?')) for w in s.lower().replace('want to', 'wanna').split()).replace('-', ' ')
from difflib import SequenceMatcher
for i, (w, text) in L.items():
    if i in P and '--all' not in sys.argv:
        continue
    q = {int(k.rsplit('_', 1)[1]): v for k, v in S.items() if k.rsplit('_', 1)[0] == i and int(k.rsplit('_', 1)[1]) < 5}
    if not q:
        print('NO TAKE', i); continue

    def cost(k):
        v = q[k]
        m = SequenceMatcher(None, n(text).split(), n(v['heard']).split()).ratio()
        c = 14 * (1 - m) + 1.5 * max(0, v['hole'] - .5) + .012 * max(0, 150 - 60 * len(text.split()) / v['sec']) * (len(text.split()) > 3)
        if w in PITCH and v['f0']:
            st = 12 * np.log2(v['f0'] / PITCH[w])
            c += .30 * max(0, st) + .14 * max(0, -st - 2)
        return c
    b = min(q, key=cost)
    P[i] = b
    if cost(b) > 1.3:
        print(i, w, 'take', b, 'cost', round(cost(b), 1), q[b]['f0'], q[b]['sec'], '|', q[b]['heard'], '| of', {k: (round(cost(k), 1), v['f0']) for k, v in q.items()})
json.dump(P, open('/dev/shm/picks_new.json' if '--dry' in sys.argv else H + '/picks.json', 'w'), indent=0)
