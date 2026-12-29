"""Scene 9, home: three players again, for as long as it takes to say so."""
from show import *
FL, BK = BZ['flip'], BZ['black']
Y = -3.35
C = CAST['CHILL'] = Puppet('CHILL', -4.6, Y + .05, emo='blank')
P = CAST['PEPE'] = Puppet('PEPE', -2.5, Y, emo='calm')
U = CAST['APU'] = Puppet('APU', .55, Y - .05, emo='happy')
B = CAST['BONK'] = Puppet('BONK', 5.1, Y - .05, emo='happy', arms='O')
K = CAST['BRAYDEN'] = Puppet('BRAY', 2.75, Y - .55, k=.88, sit=1, emo='blank', arms=(40, 58), hold=(-1, 'seeker', 0, 1.0), look=(-.05, -.07))


def office(t, q, s):
    n = '3' if t < FL + 1.45 else '2'
    return [flat('office', (-8.6, -5.4, 8.9, 5.0), 300, count=n, door=0, tv=0), ('film', 'monitor.mp4', [-.89, -.39, .34, .44], int(t * FPS) + 240)] + stack(q)


def sign(t, q, s):
    return [flat('office', (-2.6, .8, 2.4, 3.7), 420, count='3' if t < FL + 1.45 else '2', door=0, tv=0)]


def end(t, q, s):
    return [flat('endcard', (-8.4, -4.9, 8.4, 4.9))]


SETS.update(office=office, sign=sign, end=end)
P.at(0, look=(0, 0))
U.at(0, look=(.06, -.05))
say('i01', "Alright. <R>So we *lost the *money, <L>and a guy's *dad, <D>and a *grandma. <blink=.2 S emo=proud>But when we *started, we had *three <D>players. <R emo=happy>And *today, <S hop>we have *three *players.", 'PEPE')
P.at(Z('i01', .4), arms='D', mouth='smile').at(A('i03', .2), mouth=None)
B.at(W('i01', 5), look='PEPE', emo='innocent')
U.at(W('i01', 14), look='PEPE')
say('i02', "<U hop>*Yay!", 'APU')
U.hop(A('i02', .25), 2, .32, .27).at(Z('i02', .1), mouth='smile').at(A('i03', .2), mouth=None, arms='D')
QUIET.append((Z('i02', .4), END))
K.blinks.append((A('i03', -.5), .2))
say('i03', "I *quit.", 'BRAYDEN')
P.at(Z('i03', .2), look='BRAYDEN', emo='blank').at(FL + .75, look=(.03, .085))
U.at(Z('i03', .2), look='BRAYDEN', emo='shock').at(FL + .8, look=(-.03, .085))
B.at(Z('i03', .25), look='BRAYDEN', emo='sus').at(FL + .85, look=(-.07, .07))
C.at(Z('i03', .35), look=(.08, -.02), arms=(8, 66)).at(FL + 2.0, arms='D')
P.at(FL + 2.0, look=(0, 0), emo='sad')
P.blinks.append((FL + 2.35, .25))
finish()
shot(0, 'office', (0, (0, -.15, 14.4)), (2.2, (0, -.35, 13.4)))
shot(A('i01', -.12), 'office', (-2.5, -1.6, 6.4), hide=('CHILL', 'APU'))
shot(W('i01', 13, -.12), 'office', (W('i01', 13), (-1.0, -1.2, 9.4)), (Z('i01'), (-1.0, -1.35, 8.2)), hide=('BRAYDEN', 'BONK'))
shot(A('i02', -.15), 'office', (.55, -1.7, 5.4), only=('APU',))
shot(Z('i02', .25), 'office', (2.4, -1.75, 6.4), only=('BRAYDEN', 'APU', 'BONK'))
shot(A('i03', -.65), 'office', (2.75, -2.2, 4.4), only=('BRAYDEN',))
shot(Z('i03', .15), 'office', (.2, -.6, 13.6))
shot(FL + .95, 'sign', (-.1, 2.35, 3.6))
shot(FL + 2.05, 'office', (FL + 2.05, (-2.5, -1.65, 5.6)), (BK, (-2.5, -1.65, 4.8)), only=('PEPE',))
shot(BK, 'end', (0, 0, 13.6))
