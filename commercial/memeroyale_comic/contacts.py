"""contacts.py: /dev/shm/tmp/acts/*.txt (steps.sh) -> contacts.json {shot: [[who, leg length, [[frame, across, along], ...]], ...]}: the footfalls the motion layer really plants, read by sfx2.py."""
import glob
import json
import os
h = os.path.dirname(os.path.abspath(__file__))
o = json.load(open(h + '/contacts.json')) if os.path.exists(h + '/contacts.json') else {}      # shots that were not stepped again keep what they had
for p in sorted(glob.glob('/dev/shm/tmp/acts/*.txt')):
    L = []
    for l in open(p):
        if l.startswith('STEPS'):
            w = l.split()
            s = [[int(a), float(x), float(y)] for a, x, y in (q.split(':') for q in w[3:])]
            if s:
                L.append([w[1], float(w[2]), s])
    o[os.path.basename(p)[:-4]] = L
json.dump(o, open(h + '/contacts.json', 'w'), separators=(',', ':'))
print({k: sum(len(a[2]) for a in v) for k, v in o.items()})
