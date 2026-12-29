"""Scene 4, Room 204 again: the bill has been paid with a father."""
from show import *
from ward import BED, ROOM, beats, door_plate
Y = -3.75
C = CAST['CHILL'] = Puppet('CHILL', -7.0, Y, emo='blank')
P = CAST['PEPE'] = Puppet('PEPE', -5.4, Y - .06, emo='worried')
U = CAST['APU'] = Puppet('APU', -3.9, Y, emo='sad')
B = CAST['BONK'] = Puppet('BONK', -2.4, Y - .06, emo='innocent')
K = CAST['BRAYDEN'] = Puppet('BRAY', 1.6, -2.75, emo='sad', made=1, arms=(20, 14))
M = CAST['MOM'] = Puppet('MOM', 3.75, -2.5, k=.95, emo='mad')
G = CAST['GRANDMA'] = Puppet('GRANDMA', 6.0, -3.85, emo='blank', arms=(20, 20))
G.zy = K.zy = -2.8
E = BZ['end']


def ward(t, q, s):
    beds = [(-2.70, [at('bed_b', BED, 1.6, -2.75, .9), at('bed_b', BED, 6.0, -2.75, .9), at('chair', (-1, -.3, 1, 3), -.75, -2.45, .95)]),
            (-2.85, [at('bed_f', BED, 1.6, -2.75, .9), at('bed_f', BED, 6.0, -2.75, .9, c='c89ab8', n=1)])]
    return [flat('ward', ROOM, later=1)] + beats(t) + stack(q, beds)


def door(t, q, s):
    return [door_plate()] + stack(q)


SETS.update(ward=ward, door=door)
K.at(0, look=(-.03, -.06))
M.at(0, look='BONK')
P.at(0, look=(.08, .02))
say('d01', "<look=(0,0)>Some men in *turtlenecks <a=20,56 look=(-.07,0)>*took my *dad.", 'BRAYDEN')
K.at(Z('d01', .3), arms=(20, 14))
P.at(Z('d01', .1), emo='sad', look='BONK')
say('d02', "<S hop emo=furious>*When do I get my <U hop wig=.5>*husband *back?!", 'MOM')
M.at(Z('d02', .3), arms='D', emo='mad')
B.at(Z('d02', .1), look=(0, .07), emo='innocent').at(A('d03', -.35), look=(-.07, .02)).at(A('d03', -.05), look='MOM')
B.blinks.append((Z('d02', .5), .15))
QUIET += [(Z('d02'), A('d03')), (Z('d05'), A('d06')), (Z('d06'), A('d07')), (Z('d08'), END)]
say('d03', "<R>So it's *more of a <S emo=proud>*subscription.", 'BONK')
B.at(Z('d03', .4), arms='D', emo='happy')
M.at(Z('d03', .15), emo='shock').at(Z('d03', .7), emo='sad')
P.at(Z('d03', .2), emo='shock', look='BONK')
say('d04', "<S emo=worried>Okay, but the *game's *up. <R>*Right? <W emo=sad>Tell me the *game is at *least *up.", 'PEPE')
P.at(Z('d04', .3), arms='O')
B.at(Z('d04', .1), look=(0, 0), emo='blank').at(Z('d04', .35), arms=(8, 62), hold=(1, 'phone', 0, 1.1), look=(.06, -.03))
say('d05', "Thank you for your *submission. <emo=worried>*Rejected. Reason: <blink=.2 emo=blank>*frog.", 'BONK')
B.at(Z('d05', .3), look='PEPE', emo='innocent')
P.at(W('d05', 6, .2), emo='shock').at(Z('d05', .2), look=(0, 0), emo='blank')
P.blinks.append((Z('d05', .75), .16))
U.at(W('d05', 5), emo='shock').at(Z('d05', .3), emo='innocent', look=(-.07, 0)).at(Z('d05', .85), look=(.02, -.07))
say('d06', "<look=PEPE a=8,-34 emo=worried>*Which frog?", 'APU')
P.at(Z('d06', .3), look='APU')
G.at(A('d07', -.5), look=(-.05, .02))
say('d07', "They <a=20,40>could've taken *me.", 'GRANDMA')
G.at(Z('d07', .2), look='BONK', arms=(20, 20))
B.at(A('d08', -.3), look='GRANDMA', emo='blank', hold=None, arms='D')
say('d08', "We <a=40,40>*offered.", 'BONK')
B.at(Z('d08', .3), arms='D')
G.at(Z('d08', .15), emo='sad')
G.at(Z('d08', .9), look=(0, 0))
G.blinks.append((Z('d08', .75), .2))
M.at(E, look='GRANDMA')
finish()
V = dict(CHILL=dict(x=-5.0, y=-3.5), PEPE=dict(x=-2.6, y=-3.55), APU=dict(x=-.4, y=-3.5), BONK=dict(x=1.9, y=-3.6), BRAYDEN=dict(x=0, y=-9), MOM=dict(x=3, y=-7, k=1), GRANDMA=dict(x=6, y=-9))
four = ('CHILL', 'PEPE', 'APU', 'BONK')
rev = dict(place=V, only=four)
shot(0, 'ward', (0, (-.75, -.75, 5.0)), (1.1, (-.75, -.75, 5.0)), (1.9, (1.3, -.9, 7.2)), only=('BRAYDEN',))
shot(W('d01', 3, -.1), 'ward', (1.6, -1.05, 4.7), only=('BRAYDEN',))
shot(A('d02', -.30), 'ward', (3.8, -.35, 8.3), only=('MOM', 'BRAYDEN', 'GRANDMA'))
shot(Z('d02', .12), 'door', (.8, -1.65, 7.4), **rev)
shot(A('d03', .35), 'door', (1.8, -1.75, 5.0), **rev)
shot(Z('d03', .25), 'ward', (.7, -.4, 17.0))
shot(A('d04', -.10), 'door', (-1.2, -1.6, 8.6), **rev)
shot(W('d04', 6, -.12), 'door', (-2.4, -1.70, 5.2), **rev)
shot(Z('d04', .22), 'door', (Z('d04', .22), (1.95, -1.72, 5.6)), (Z('d05'), (1.95, -1.72, 4.6)), **rev)
shot(Z('d05', .25), 'door', (-1.5, -1.65, 6.6), **rev)
shot(A('d07', -.55), 'ward', (6.6, -.85, 5.8), only=('GRANDMA',))
shot(A('d08', -.35), 'door', (1.8, -1.75, 4.8), **rev)
shot(Z('d08', .35), 'ward', (Z('d08', .35), (6.1, -.75, 5.2)), (END, (6.1, -.70, 4.4)), only=('GRANDMA',))
SHAKE += [(A('d02'), .05)]
