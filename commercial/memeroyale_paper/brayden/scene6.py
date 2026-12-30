"""Scene 6, the kerb: Chill Guy has had the answer the whole time. Nobody shouts; that is the joke."""
from show import *
E = BZ['end']
Y = -2.84                                                          # on the edge of the kerb, shoes on the road
B = CAST['BONK'] = Puppet('BONK', -4.0, Y, k=.95, sit=1, out='robe', emo='blank')
U = CAST['APU'] = Puppet('APU', -1.75, Y, k=.95, sit=1, out='robe', emo='sad')
P = CAST['PEPE'] = Puppet('PEPE', .65, Y - .02, k=.95, sit=1, out='robe', emo='sad')
C = CAST['CHILL'] = Puppet('CHILL', 3.05, Y, k=.95, sit=1, out='robe', emo='blank')


def curb(t, q, s):
    return [flat('curb', (-8.4, -5.4, 8.4, 4.9))] + stack(q)


SETS.update(curb=curb)
for p in (B, U, P):
    p.at(0, look=(0, -.04))
C.at(0, look=(.02, .07))
say('v01', "So *Apple's got the car, and *Google's got the money, and it's *Thursday. <emo=sad>That's it. That's every *phone there is.", 'PEPE')
QUIET += [(0, A('v01')), (Z('v01'), END)]
for p, a in ((P, W('v01', 6)), (B, W('v01', 9)), (U, W('v01', 3)), (C, W('v01', 12)), (B, Z('v01', .5)), (C, A('v02', -.35))):
    p.blinks.append((a, .14))
say('v02', "Not *mine.", 'CHILL')
P.at(Z('v02', .20), look='CHILL').at(Z('v02', .45), emo='sus')
U.at(Z('v02', .35), look='CHILL'), B.at(Z('v02', .5), look='CHILL')
say('v03', "What do you *mean, not yours?", 'PEPE')
C.at(A('v04', -.30), arms=(58, 8), hold=(-1, 'seeker', 0, 1.15), look=(-.07, -.05))
say('v04', "Mine's a *Seeker. It's got its *own store. <look=PEPE>The *Solana one.", 'CHILL')
C.at(Z('v04', .3), look=(-.05, -.05))
P.at(W('v04', 2), emo='blank')
B.at(Z('v04', .2), emo='shock'), U.at(Z('v04', .3), emo='shock')
P.blinks.append((Z('v04', .45), .16))
say('v05', "How *long have you had that?", 'PEPE')
say('v06', "Like a *year.", 'CHILL')
P.at(Z('v06', .35), look=(0, 0)).at(Z('v06', .95), look='CHILL')
P.blinks.append((Z('v06', .70), .22))
say('v07', "And you didn't want to *say anything.", 'PEPE')
say('v08', "<look=PEPE>You guys had, like, a whole *thing going.", 'CHILL')
C.at(Z('v08', .3), look=(-.05, -.05))
P.at(Z('v08', .35), look=(0, 0))
P.blinks.append((Z('v08', .8), .2))
C.blinks.append((Z('v08', 1.3), .2))
finish()
shot(0, 'curb', (0, .1, 15.0))
shot(W('v01', 13, -.1), 'curb', (.65, -1.10, 6.6))
shot(Z('v01', .45), 'curb', (-.45, -.95, 11.4))
shot(A('v04', -.35), 'curb', (1.9, -1.05, 7.0))
shot(A('v05', -.55), 'curb', (.65, -1.10, 5.4), hide=('CHILL',))
shot(A('v06', -.12), 'curb', (3.05, -1.05, 5.4))
shot(Z('v06', .15), 'curb', (.65, -1.10, 4.8), hide=('CHILL',))
shot(A('v08', -.25), 'curb', (1.9, -1.05, 7.0))
shot(E + .15, 'curb', (0, .1, 15.0))
