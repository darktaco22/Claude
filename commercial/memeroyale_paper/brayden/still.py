import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import look as K, rooms as X
from look import N, cut, joint, setup, snap
O, which = sys.argv[-2:]
sc, cam = setup()
f = joint(None, (0, 0, 0))
if which == 'office':
    X.office()
    K.chill(f, -4.7, -3.35, look=(.04, .0))
    K.pepe(f, -1.9, -3.35, 'talk', look=(.05, 0), arms=(8, 66), turn=.5)
    K.apu(f, .75, -3.35, 'grin', look=(-.07, .02), arms=(118, 118), turn=-.5)
    K.bonk(f, 4.2, -3.2, 'yell', look=(-.07, 0), turn=-.8, arms=(70, 125), suit='34507e')
    v = 0, -.1, 14.6
elif which == 'street':
    X.street()
    v = 0, .35, 14.6
else:
    X.news(), X.lower(214350)
    K.adult(f, -2.7, -3.6, 'eec4a0', 'e8c24a', 'c23a6a', m='talk', look=(.07, -.03), turn=.8, style='long', collar='f6f4f0', z=3, arms=(14, 14), k=1.12)
    K.bonk(f, 2.3, -2.45, 'yell', look=(-.03, .05), turn=-.3, suit='34507e', z=3, k=1.12, cry=1, arms=('down', 'down'), mad=-.22, lidh=.22)
    v = 0, 0, 13.2
snap(sc, cam, f'{O}/{which}.png', *v)
print('OK', N[0])
