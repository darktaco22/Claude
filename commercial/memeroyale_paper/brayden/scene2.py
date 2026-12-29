"""Scene 2, the hospital: Bonk shops for a dying kid like he is buying a used car."""
from show import *
from ward import BED, ROOM, beats, door_plate
Y = -3.45
C = CAST['CHILL'] = Puppet('CHILL', -6.25, Y + .05, emo='blank')
P = CAST['PEPE'] = Puppet('PEPE', -4.55, Y, emo='worried')
U = CAST['APU'] = Puppet('APU', -2.85, Y - .05, emo='happy')
B = CAST['BONK'] = Puppet('BONK', -.95, Y - .05, emo='happy')
N = CAST['NURSE'] = Puppet('NURSE', 3.6, -3.25, k=.95, emo='blank')
WARD, TH = BZ['ward'], BZ['they think']
K = CAST['BRAYDEN'] = Puppet('BRAY', 1.6, -2.75, on=0, emo='happy')
D = CAST['DAD'] = Puppet('DAD', -.75, -2.5, k=.95, on=0)
M = CAST['MOM'] = Puppet('MOM', 3.75, -2.5, k=.95, on=0)
G = CAST['GRANDMA'] = Puppet('GRANDMA', 6.0, -3.85, on=0, emo='sad')
G.zy = K.zy = -2.8


def out(t, q, s):
    return [flat('hospital_out', (-8.4, -4.9, 8.4, 4.9))]


def desk(t, q, s):
    f = q.pop(s['front'], None) if s['front'] else None
    b = {c: q.pop(c) for c in ('NURSE',) if c in q}
    return [flat('reception', (-8.4, -4.9, 8.4, 4.9))] + stack(b) + [at('reception_f', (.4, -4.6, 7.4, -.5), 0, 0)] + stack(q) + (lay(CAST[s['front']].who, f) if f else [])


def beds(k=0):
    return [(-2.70, [at('bed_b', BED, 1.6, -2.75, .9), at('bed_b', BED, 6.0, -2.75, .9)]), (-2.85, [at('bed_f', BED, 1.6, -2.75, .9), at('bed_f', BED, 6.0, -2.75, .9, c='c89ab8', n=1)])]


def ward(t, q, s):
    return [flat('ward', ROOM)] + beats(t) + stack(q, beds())


def door(t, q, s):
    return [door_plate()] + stack(q)


SETS.update(out=out, desk=desk, ward=ward, door=door)

# ------------------------------------------------------------ at the desk
N.at(0, look=(-.02, -.07), arms='D')
say('b01', "<S>*Hi, yeah, <R look=NURSE>we're looking for a *kid.", 'BONK')
B.at(Z('b01', .2), arms='D')
N.at(A('b02', -.40), look='BONK')
N.blinks.append((A('b02', -.42), .18))
say('b02', "Are you <R>*family?", 'NURSE')
N.at(Z('b02', .3), arms='D')
say('b03', "<W emo=calm>*No, no, <L>we're just *looking. <S emo=happy>What've you got that's <P>*dying?", 'BONK')
B.at(Z('b03', .4), arms='D', emo='happy')
P.at(Z('b03', .05), emo='shock').at(Z('b03', 1.2), emo='worried')
U.at(0, look=(.07, .06))
QUIET += [(Z('b03'), A('b04')), (Z('b07'), WARD)]
N.at(Z('b03', .1), emo='shock').at(A('b04', -.45), emo='sus')
N.blinks += [(Z('b03', .7), .13), (Z('b03', .98), .13)]
say('b04', "*Excuse me?", 'NURSE')
say('b05', "<R>It's gotta be a *boy, about <a=8,48>*eight. <L>And he's *gotta be a <S>*Brayden. <W emo=innocent look=(-.06,-.05)>I already told people <look=NURSE>*Brayden.", 'BONK')
B.at(Z('b05', .35), arms='D')
N.at(W('b05', 7), emo='blank')
say('b06', "Sir, <a=8,55>this is a *children's *hospital.", 'NURSE')
N.at(Z('b06', .3), arms='D')
B.at(Z('b06', .15), emo='calm').at(A('b07', -.25), emo='proud')
say('b07', "*Right, <S>so you'd have a *bunch.", 'BONK')
B.at(Z('b07', .3), arms='D', emo='happy')
N.at(Z('b07', .1), emo='blank', look='BONK').at(Z('b07', .95), look=(0, 0))
N.blinks.append((Z('b07', .60), .22))

# ------------------------------------------------------------ Room 204
for p, x in ((C, -7.0), (P, -5.4), (U, -3.9), (B, -2.4)):
    p.at(WARD - .01, x=x, y=-3.75 - .06 * (p in (P, B)), arms='D', look=None)
    p.at(WARD - .01, emo=dict(CHILL='blank', PEPE='worried', APU='happy', BONK='sus')[p.who])
for p in (K, D, M, G):
    p.at(WARD - .01, on=1)
N.at(WARD - .01, on=0)
D.at(0, look='BRAYDEN')
M.at(0, look='BRAYDEN', emo='happy')
G.at(0, look=(0, .06), arms=(20, 20))
K.at(0, arms=(96, 58), look=(0, 0), hold=(-1, 'pudding', 0, .95))
say('b08', "<a=96,116 hop>*Hi! <a=96,60>I'm *Brayden!", 'BRAYDEN')
K.at(Z('b08', .5), arms=(96, 14), look=(-.02, -.07), mouth='smile').at(A('b10', -.2), look='PEPE', mouth=None)
U.at(Z('b08', .15), emo='sad', cry=1, look='BRAYDEN')
U.shudder(Z('b08', .3), Z('b09', 1.2), .03)
say('b09', "He's <wig=.5 S>*so *small!", 'APU')
U.at(Z('b09', .6), arms='W')
P.at(A('b10', -.3), look='BRAYDEN', emo='sad')
say('b10', "Hey, <R emo=worried>*buddy. What are you <O>in *for?", 'PEPE')
P.at(Z('b10', .2), arms='D')
say('b11', "I got my <a=96,100 hop>*tonsils *out!", 'BRAYDEN')
K.at(Z('b11', .4), arms=(96, 14), mouth='smile').at(A('b21', -.3), mouth=None)
U.at(Z('b11', .1), emo='innocent', cry=0, arms='D')
B.at(Z('b11', .1), emo='blank')
B.blinks.append((Z('b11', .35), .18))
say('b12', "<emo=sus look=(.02,-.06)>*Tonsils. <R>*Okay. <L look=DAD emo=calm>And how long do they *give him?", 'BONK')
B.at(Z('b12', .4), arms='O')
D.at(A('b13', -.45), look='BONK', emo='calm')
say('b13', "Till about <R>*four o'clock. Then he goes *home.", 'DAD')
D.at(Z('b13', .3), arms='D')
B.at(Z('b13', .1), emo='blank', arms='D')
B.blinks.append((Z('b13', .5), .15))
say('b14', "<emo=sad look=(.02,-.07)>*Shit.", 'BONK')
B.at(Z('b14', .4), emo='blank')
QUIET += [(Z('b13', .2), A('b15')), (TH - .1, A('b21'))]
G.at(A('b15', -.3), look=(-.07, -.03))
say('b15', "I'm <a=20,40>*dying.", 'GRANDMA')
G.at(Z('b15', .4), arms=(20, 20))
say('b16', "<R look=GRANDMA emo=calm>*That's *great, ma'am. <L look=DAD emo=sus>Is there anything *else wrong with him? <a=30,30>Has he got, like, a <W hop>*limp?", 'BONK')
B.at(Z('b16', .4), arms='D')
G.at(W('b16', 3), look=(0, .06), emo='blank')
D.at(W('b16', 7), emo='sus').at(Z('b16', .1), emo='mad')
M.at(W('b16', 7), look='BONK', emo='worried')
say('b17', "<S hop>What the *hell is *this? <R>*Who *are you people?", 'DAD')
D.at(Z('b17', .3), arms='D')
P.at(A('b18', -.2), look='DAD')
say('b18', "<S emo=worried>We're *leaving. <W>I'm so *sorry. <L look=BONK emo=mad>He told the *whole *country your son is *dying, <R look=DAD emo=worried>and people sent *money, <wig=.4>and it's *sick, <S>and we're *leaving.", 'PEPE')
B.at(W('b18', 5), look='PEPE', emo='innocent', arms='W').at(W('b18', 16), look=(.08, .06))
P.at(Z('b18', .25), arms='D')
K.at(W('b18', 13), emo='shock', look=(0, 0), mouth='o').at(Z('b18', .4), emo='innocent', mouth=None)
say('b19', "<emo=furious S hop>*You're *goddamn *right it's *sick! <U hop wig=.6>*Who sends money to a <hop>*thing like *that?! <D emo=sus>How *much <R>*money?", 'DAD')
D.at(Z('b19', .4), arms='D')
M.at(W('b19', 0), emo='mad').at(W('b19', 13, .2), emo='sus', look='BONK')
B.at(Z('b19', .1), emo='calm', look='DAD')
say('b20', "*Two *hundred and *sixty <S emo=smug>*grand.", 'BONK')
B.at(Z('b20', .4), arms='D')
# nobody says anything: Dad, Mom, Dad, the boy
D.at(Z('b20', .05), emo='shock').at(TH + .5, emo='blank').at(TH + 1.5, look=(.08, 0)).at(TH + 3.3, look='BRAYDEN')
M.at(Z('b20', .05), emo='shock').at(TH + .5, emo='blank').at(TH + 2.2, look=(-.08, 0)).at(TH + 3.6, look='BRAYDEN')
D.blinks.append((TH + 1.15, .16))
M.blinks.append((TH + 2.75, .16))
K.at(TH, look=(-.07, .05), arms=(96, 14)).at(TH + 2.0, look=(.07, .05)).at(TH + 3.6, look=(0, 0), emo='worried')
P.at(TH, look='DAD', emo='worried').at(TH + 3.4, emo='shock')
D.at(A('b21', -.3), emo='calm')
say('b21', "<R>Lie *down, Brayden.", 'DAD')
D.at(Z('b21', .3), arms='D')
K.at(A('b21', .1), emo='shock', look='DAD')
say('b22', "But I feel <a=96,60>*good!", 'BRAYDEN')
K.at(Z('b22', .2), arms=(96, 14))
M.at(A('b23', -.3), emo='happy')
say('b23', "<a=8,55 emo=proud>*No, you *don't, <tilt>sweetie.".replace('<tilt>', ''), 'MOM')
M.at(Z('b23', .3), arms='D')
K.at(Z('b23', .1), emo='worried', look='MOM').at(A('b24', .1), look='DAD')
say('b24', "Give me a <R>*cough.", 'DAD')
D.at(Z('b24', .3), arms='D')
cg = BZ['cough'] + .25
K.at(cg - .15, look=(0, 0), hold=None, arms=(8, 14)).at(cg, mouth='yell', nod=-.10, emo='sad').at(cg + .16, mouth='o', nod=0).at(cg + .42, mouth='yell', nod=-.12).at(cg + .60, mouth=None, nod=0).at(cg + .75, look='DAD', emo='innocent')
D.at(cg + .8, emo='sus', look=(.02, .06))
D.blinks.append((cg + 1.0, .15))
say('b25', "*No. <R look=BRAYDEN>*Smaller. <S emo=proud>Like you're being *brave.", 'DAD')
D.at(Z('b25', .4), arms='D')
K.at(Z('b25', .3), emo='sad', mouth='small', nod=-.05).at(Z('b25', .5), mouth=None, nod=0)
M.at(A('b25'), emo='happy')
say('b26', "I <a=20,46>*really *am dying.", 'GRANDMA')
G.at(Z('b26', .3), arms=(20, 20))
M.at(A('b27', -.25), look='GRANDMA', emo='mad')
say('b27', "Not *now, Mom, <a=66,8 look=BRAYDEN emo=proud>he's *working.", 'MOM')
M.at(Z('b27', .4), arms='D', emo='happy')
E = BZ['end']
P.at(A('b26'), look='BRAYDEN', emo='blank').at(E + .35, look=(0, 0), emo='sad')
P.blinks.append((E + .15, .16))
B.at(A('b24'), emo='happy', look='BRAYDEN').at(E, arms='PL', emo='proud')
U.at(A('b25'), emo='sad', cry=1)
finish()

# ------------------------------------------------------------ the camera
V = dict(CHILL=dict(x=-5.0, y=-3.5), PEPE=dict(x=-2.6, y=-3.55), APU=dict(x=-.4, y=-3.5), BONK=dict(x=1.9, y=-3.6))     # the four of them against the door wall
V.update(BRAYDEN=dict(x=0, y=-9), DAD=dict(x=-2, y=-7, k=1), MOM=dict(x=3, y=-7, k=1), GRANDMA=dict(x=6, y=-9))             # and where they look: past the camera
four = ('CHILL', 'PEPE', 'APU', 'BONK')
rev = dict(place=V, only=four)
shot(0, 'out', (0, (0, .1, 15.6)), (2.6, (0, .45, 13.6)))
shot(BZ['nurse stares'] * 0 + A('b01', -.35), 'desk', (A('b01', -.35), (-.4, -.35, 14.2)), (Z('b01', .3), (-.65, -.5, 13.4)))
shot(A('b02', -.45), 'desk', (3.55, -.15, 5.8), only=('NURSE',))
shot(A('b03', -.12), 'desk', (-.7, -1.55, 6.0), only=('BONK',))
shot(Z('b03', .22), 'desk', (Z('b03', .22), (3.55, .0, 5.0)), (A('b04', -.2), (3.55, .05, 4.2)), only=('NURSE',))
shot(A('b05', -.15), 'desk', (1.3, -.95, 9.0), only=('NURSE', 'BONK'))
shot(W('b05', 6, -.1), 'desk', (-.7, -1.60, 5.2), only=('BONK',))
shot(A('b06', -.35), 'desk', (3.1, -.45, 7.4), only=('NURSE', 'BONK'), front='BONK', fx=.7)
shot(A('b07', -.28), 'desk', (-3.0, -1.25, 9.6), hide=('NURSE',))
shot(Z('b07', .22), 'desk', (Z('b07', .22), (3.55, .05, 4.8)), (WARD, (3.55, .10, 3.9)), only=('NURSE',))
shot(WARD, 'ward', (WARD, (.5, -.35, 17.6)), (WARD + 1.4, (.35, -.45, 16.6)))
shot(A('b08', -.10), 'ward', (1.6, -.45, 8.2), hide=four)
shot(A('b09', -.62), 'door', (-.5, -1.75, 5.6), **rev)
shot(A('b10', -.35), 'ward', (.9, -1.45, 8.0), only=('BRAYDEN',), front='PEPE', fx=-1.75)
shot(A('b11', -.08), 'ward', (1.6, -1.05, 5.0), only=('BRAYDEN',))
shot(Z('b11', .15), 'door', (1.8, -1.75, 5.6), **rev)
shot(A('b13', -.5), 'ward', (-.55, -.2, 6.2), only=('DAD', 'BRAYDEN'))
shot(Z('b13', .25), 'door', (Z('b13', .25), (1.8, -1.75, 5.2)), (Z('b14', .3), (1.8, -1.75, 4.6)), **rev)
shot(A('b15', -.42), 'ward', (6.7, -.85, 6.6), only=('GRANDMA',))
shot(A('b16', -.12), 'door', (1.1, -1.65, 7.0), **rev)
shot(A('b17', -.15), 'ward', (1.4, -.55, 8.6), hide=four)
shot(A('b18', -.12), 'door', (-2.4, -1.65, 6.0), **rev)
shot(W('b18', 5, -.1), 'door', (-.3, -1.6, 8.6), **rev)
shot(W('b18', 16, -.1), 'door', (-2.4, -1.70, 5.0), **rev)
shot(A('b19', -.10), 'ward', (-.6, -.05, 6.4), only=('DAD', 'BRAYDEN'))
shot(W('b19', 13, -.35), 'ward', (W('b19', 13, -.35), (-.75, .35, 4.6)), (Z('b19', .3), (-.75, .40, 3.7)), only=('DAD',))
shot(A('b20', -.40), 'door', (1.8, -1.75, 5.0), **rev)
shot(TH - .15, 'ward', (.35, -.45, 16.8))
shot(TH + 1.25, 'ward', (TH + 1.25, (-.9, .66, 4.2)), (TH + 2.0, (-.9, .66, 3.8)), only=('DAD',))
shot(TH + 2.0, 'ward', (TH + 2.0, (3.75, .66, 4.0)), (TH + 3.1, (3.75, .66, 3.6)), only=('MOM',))
shot(TH + 3.1, 'ward', (1.45, -.55, 8.4), hide=four)
shot(A('b22', -.08), 'ward', (1.6, -1.05, 4.9), only=('BRAYDEN',))
shot(A('b23', -.10), 'ward', (2.7, -.45, 6.4), only=('MOM', 'BRAYDEN'))
shot(A('b24', -.10), 'ward', (.3, -.6, 7.2), only=('DAD', 'BRAYDEN'))
shot(BZ['cough'] + .1, 'ward', (1.6, -1.05, 4.6), only=('BRAYDEN',))
shot(A('b25', -.35), 'ward', (.3, -.55, 7.2), only=('DAD', 'BRAYDEN'))
shot(A('b26', -.45), 'ward', (6.65, -.85, 6.0), only=('GRANDMA',))
shot(A('b27', -.30), 'ward', (4.4, -.55, 9.0), hide=four)
shot(E - .05, 'door', (E - .05, (-1.5, -1.0, 11.4)), (END, (-1.9, -1.35, 8.6)), **rev)
SHAKE += [(W('b19', 5), .05), (A('b17'), .04)]
