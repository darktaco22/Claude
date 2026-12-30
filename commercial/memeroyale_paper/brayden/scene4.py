"""Scene 4, Room 204 again: men in black turtlenecks carry the room out. A Civic passes the window, then a truck."""
from show import *
from ward import BX, GX, UP, DOWN, patient, room
E = BZ['end']
Y = -1.75
C = CAST['CHILL'] = Puppet('CHILL', -7.25, Y, k=.78, emo='blank')
U = CAST['APU'] = Puppet('APU', -5.95, Y - .05, k=.78, emo='sad')
B = CAST['BONK'] = Puppet('BONK', -4.5, Y, k=.78, emo='calm')
P = CAST['PEPE'] = Puppet('PEPE', -3.05, Y - .05, k=.78, emo='worried')
D = CAST['DAD'] = Puppet('DAD', -1.05, Y, k=.78, emo='sad')
M = CAST['MOM'] = Puppet('MOM', 3.75, Y, k=.78, emo='calm')
K = CAST['BRAYDEN'] = patient(Puppet('BRAYWARD', BX, UP, k=.78, name='BRAYDEN', emo='blank', arms=(14, 14)))
G = CAST['GRANDMA'] = patient(Puppet('GRANDMA', GX, DOWN, k=.78, emo='blank', arms=(20, 20)))
T1 = CAST['TURTLE'] = Puppet('TURTLE', 5.0, -1.12, k=.72, emo='calm')
T2 = CAST['T2'] = Puppet('TURTLE2', 9.6, -1.10, k=.72, name='T2', emo='calm')
T1.zy = T2.zy = -1.02                                             # behind the beds
ME, FA = ('CHILL', 'APU', 'BONK', 'PEPE'), ('DAD', 'BRAYDEN', 'MOM')
CIV, TRU = (.35, 2.55), (A('t01', .35), A('t02', .55))
PULL = Z('t13', .55)


def ward(t, q, s):
    w = [at(k, (-2.2, -.2, 2.2, 1.9), a + (b - a) * (t - t0) / (t1 - t0), .92 + .02 * (int(t * 12) % 2), .62) for k, (t0, t1), a, b in (('civic', CIV, -5.9, -.6), ('truck', TRU, -6.1, -.4)) if t0 <= t < t1]
    u = max(0, t - PULL)
    f = q.pop(s['front'], None) if s['front'] else None
    return room(t if t < PULL else PULL + u * (1 - .10 * u), q, bare=1, batt=0 if t < PULL else 9, window=w) + (lay(CAST[s['front']].who, f) if f else [])


SETS.update(ward=ward)
T1.at(0, hold=(-1, 'drawer', 0, .95), arms=(30, -60, 0, 30, -60, 0)).walk(.0, 3.6, -10.8, -1.12, .72, face=-1, rock=3, bounce=.03, stop=None, pace=1.1)
T2.at(0, hold=(-1, 'tvset', 0, 1.0), arms=(30, -60, 0, 30, -60, 0)).walk(.9, 5.6, -10.8, -1.10, .72, face=-1, rock=3, bounce=.03, stop=None, pace=1.1)
for p in (K, D):
    p.at(0, look=(-.08, .03))
for p in (C, U, B, P):
    p.at(0, look=(.05, .06))
M.at(0, look=(-.08, .03))
K.at(A('t01', -.15), look='PEPE')
say('t01', "They took my *car.", 'BRAYDEN')
D.at(Z('t01', .05), emo='sad', look=(-.08, .03))
say('t02', "They took my *truck.", 'DAD')
P.at(Z('t01', .1), look='DAD')
M.at(A('t03', -.12), look='PEPE')
say('t03', "I thought you guys were getting him a *game.", 'MOM')
P.at(A('t03', .4), emo='innocent', look='MOM')
say('t04', "We *are. <look=BONK emo=worried>Bonk, is it *up?", 'PEPE')
B.at(Z('t04', .05), arms=(8, 8, 0, 34, 108, 0), hold=(1, 'phone', 0, 1.1), look=(.05, -.04))
say('t05', "Thank you for your submission. *Rejected. Reason, *frog.", 'BONK')
P.at(W('t05', 5, .2), emo='shock').at(Z('t05', .05), emo='blank', look=(0, 0))
P.blinks.append((Z('t05', .35), .15))
U.at(Z('t05', .1), emo='sus', look=(0, 0))
QUIET += [(Z('t05'), A('t06')), (Z('t12'), A('t13')), (Z('t13'), END)]
say('t06', "<look=BONK>Which *one of us?", 'APU')
B.at(A('t07', -.1), look='APU')
say('t07', "It just says *frog.", 'BONK')
P.at(A('t08', -.15), look='BONK', emo='mad')
say('t08', "<S>That's *discrimination.", 'PEPE')
P.at(Z('t08', .3), arms='D')
say('t09', "<emo=calm L>Can I just, like, *download it? I'm an *adult. I have a *credit card.", 'BRAYDEN')
K.at(Z('t09', .2), arms=(14, 14))
B.at(A('t10', -.1), look='BRAYDEN', emo='happy')
say('t10', "Lie *down, buddy.", 'BONK')
K.at(Z('t10', .15), emo='blank', look=(0, .05))
# he is behind Grandma's bed now, very polite, with a plug in his hand
q = Z('t10', .02)
T1.at(q, x=7.55, y=-1.12, view='front', face=1, hold=(1, 'plug', 0, 1.15), arms=(8, 8, 0, 34, 104, 0), look='BRAYDEN', emo='innocent')
T2.at(q, on=0)
T1.at(A('t11', -.2), look=(-.06, -.02))
say('t11', "Is anybody using this *charger?", 'TURTLE')
G.at(A('t11', .3), look=(.07, .03))
K.at(A('t11', .5), look='TURTLE', emo='sus')
M.at(A('t11', .4), look='TURTLE')
say('t12', "That's not a *charger.", 'BRAYDEN')
M.at(A('t13', -.12), look='BRAYDEN', emo='mad')
say('t13', "Don't be *rude, Brayden. <look=TURTLE emo=happy>Go *ahead.", 'MOM')
T1.at(Z('t13', .1), mouth='smile')
G.at(PULL + .5, look=(.07, .05), emo='sus').at(PULL + 1.3, look=(0, 0), emo='worried')
T1.at(PULL + .35, look=(.06, -.04)).at(PULL + .8, on=1)
K.at(PULL, look='GRANDMA')
finish()
M4, FAM = (-5.25, -.35, 8.6), (1.35, -.10, 8.4)
shot(0, 'ward', (-1.5, .55, 11.0), only=('DAD', 'BRAYDEN', 'PEPE', 'TURTLE', 'T2'))
shot(A('t03', -.12), 'ward', (-.25, .80, 16.2))
shot(A('t04', -.12), 'ward', (-3.75, -.42, 5.4), only=ME)
shot(A('t06', -.40), 'ward', M4, only=ME)
shot(A('t09', -.12), 'ward', FAM, only=FA)
shot(A('t10', -.12), 'ward', (-3.75, -.42, 5.4), only=ME)
shot(A('t11', -.55), 'ward', (6.7, .20, 7.0), only=('GRANDMA', 'TURTLE'))
shot(A('t12', -.12), 'ward', FAM, only=FA)
shot(Z('t13', .22), 'ward', (6.9, .20, 6.2), only=('GRANDMA', 'TURTLE'))
