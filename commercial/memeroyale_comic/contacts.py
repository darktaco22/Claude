"""contacts.py: /dev/shm/tmp/acts/*.txt (steps.sh) -> contacts.json {shot: [[who, leg length, [[frame, across, along], ...]], ...]}: the footfalls the motion layer really plants, read by sfx2.py."""
import glob
import json
import os
o = {}
for p in sorted(glob.glob('/dev/shm/tmp/acts/*.txt')):
    L = []
    for l in open(p):
        if l.startswith('STEPS'):
            w = l.split()
            s = [[int(a), float(x), float(y)] for a, x, y in (q.split(':') for q in w[3:])]
            if s:
                L.append([w[1], float(w[2]), s])
    o[os.path.basename(p)[:-4]] = L
h = os.path.dirname(os.path.abspath(__file__))
json.dump(o, open(h + '/contacts.json', 'w'), separators=(',', ':'))
print({k: sum(len(a[2]) for a in v) for k, v in o.items()})
