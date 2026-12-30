"""Scene 7, Solana: it takes nothing, and that is the problem. Toly is so far ahead of them that they cannot even ask a question."""
from show import *
I, GAME, BL, PH, DR, RUN, E = (BZ[k] for k in ('office', 'game', 'blank', 'phone', 'drawing', 'run', 'end'))
Y = -1.75
CHAIR = ('office', '7a4ab8')
C = CAST['CHILL'] = Puppet('CHILL', -6.75, Y, k=.78, emo='blank')
U = CAST['APU'] = Puppet('APU', -5.3, Y - .05, k=.78, emo='happy')
B = CAST['BONK'] = Puppet('BONK', -3.85, Y, k=.78, emo='calm')
P = CAST['PEPE'] = Puppet('PEPE', -2.4, Y - .05, k=.78, emo='worried')
T = CAST['TOLY'] = Puppet('TOLY', 1.75, Y + .05, k=.80, emo='calm')
N = CAST['NURSETEL'] = Puppet('NURSE', 3.5, -1.60, k=.78, emo='happy', on=0)
ME = ('CHILL', 'PEPE', 'APU', 'BONK')
FULL = (-8.6, -5.4, 8.9, 5.0)
KEY, TREE, ALL = W('w11', 21, .2), W('w15', 26, .2), A('w31', .1)


def bd(t):
    return 0 if t < KEY else 1 if t < TREE else 2 if t < ALL else 3


def out(t, q, s):
    return [flat('solana_out', (-8.4, -4.9, 8.4, 4.9))]


def office(t, q, s):
    f = q.pop(s['front'], None) if s['front'] else None
    ch = [] if s['only'] and 'CHILL' not in s['only'] else seats(dict(E=dict(x=-6.75, y=Y, k=.78, sit=CHAIR)))[0][1]
    return [flat('solana', FULL, board=bd(t))] + ch + stack(q) + (lay(CAST[s['front']].who, f) if f else [])


def phone(t, q, s):
    return [flat('seeker', (-6.4, -4.0, 6.4, 4.2)), ('film', 'phone.mp4', [-1.02, -.02, .58, 2.82], int((t - GAME) * FPS))]


def desk(t, q, s):
    return [flat('reception', (-8.4, -4.9, 8.4, 4.9))] + stack(q) + [at('reception_f', (.4, -4.6, 7.4, -.5), -.2, 1.75)]


def close(t, q, s):
    return [flat('board', (-6.8, -4.4, 6.8, 4.2), n=s['n'])]


SETS.update(out=out, office=office, phone=phone, desk=desk, close=close)
T.at(0, hold=(-1, 'seeker', 0, 1.1), arms=(46, 108, 0, 8, 8, 0), look=(-.05, -.07))
for p in (C, U, B, P):
    p.at(0, look='TOLY')
C.at(0, sit=(*CHAIR, None)).at(RUN + .55, sit=0).hop(RUN + .55, 1, .06)
T.at(A('w01', -.05), look='PEPE')
say('w01', "He's over *eighteen, right?", 'TOLY')
say('w02', "He's twenty-*seven.", 'PEPE')
T.at(A('w03', -.1), look=(-.05, -.07))
say('w03', "Cool. *Approved.", 'TOLY')
T.at(Z('w03', .3), look='PEPE')
P.at(Z('w03', .1), emo='sus')
say('w04', "What do you *mean?", 'PEPE')
say('w05', "It's *up. It's a good *game.", 'TOLY')
P.at(Z('w05', .15), look='BONK').at(Z('w05', .5), look='TOLY', emo='mad')
QUIET += [(Z('w05'), A('w06')), (Z('w09'), A('w10')), (Z('w15'), A('w16')), (Z('w21'), A('w22')), (Z('w31'), A('w32')), (Z('w33'), A('w34')), (Z('w23'), PH), (DR, A('w29'))]
say('w06', "Okay, what do you *want? <S>He doesn't have the *car anymore.", 'PEPE')
P.at(Z('w06', .25), arms='D')
T.at(Z('w06', .05), emo='sus')
say('w07', "I don't want a *car.", 'TOLY')
B.at(A('w08', -.3), emo='happy')
say('w08', "<R>There's a *grandma.", 'BONK')
B.at(Z('w08', .3), arms='D')
P.at(Z('w08', .1), look='BONK').at(A('w09', .5), look='TOLY', emo='calm')
T.at(A('w09', -.1), hold=None, arms='D', emo='calm')
say('w09', "I'm *good. <emo=happy S>Hey, what are you guys doing about *quantum, though?", 'TOLY')
T.at(Z('w09', .3), arms='D', mouth='smile').at(A('w10', .1), mouth=None)
P.at(Z('w09', .1), emo='blank', look=(0, 0)).at(Z('w09', .60), look='TOLY', emo='innocent')
P.blinks.append((Z('w09', .4), .18))
B.at(Z('w09', .15), look='PEPE', emo='blank'), U.at(Z('w09', .2), look='PEPE', emo='innocent')
say('w10', "Is that the *sequel?", 'PEPE')
T.at(A('w11', -.1), hold=(1, 'marker', 0, 1.2))
say('w11', "No, so, it's *play to earn, right? You win a match, you get a *coin, and the coin's <view=side+ a=104,0>locked with a *key.", 'TOLY')
T.at(Z('w11', .15), view='front', arms='D')
for p in (P, U, B):
    p.at(W('w11', 19), look=(.08, .05))
say('w12', "<look=PEPE S>And nobody can *guess the key, it'd take longer than the *universe. <R emo=happy>But a *quantum computer doesn't *guess, it runs *Shor's algorithm, <O>it gets your *private key out of your *public one, and now it's *you.", 'TOLY')
P.at(A('w12', .5), look='TOLY', emo='sus').at(W('w12', 20), emo='blank', look=(0, 0)).at(W('w12', 34), look='TOLY', emo='worried')
P.blinks.append((W('w12', 24), .2))
U.at(A('w12', .8), look='TOLY').at(W('w12', 18), emo='innocent', look=(0, .06))
B.at(A('w12', .6), look='TOLY', emo='sus').at(W('w12', 18), emo='blank')
C.at(W('w12', 16), look=(0, .06))
say('w13', "It's got your *coins. <R>It's got your *skins. <emo=innocent>Honestly, it's probably *better at the game.", 'TOLY')
T.at(Z('w13', .1), arms='D')
B.at(W('w13', 4), emo='mad'), U.at(W('w13', 4), emo='shock', look='TOLY')
say('w14', "<S>I'd *kick its ass.", 'BONK')
B.at(Z('w14', .2), arms='D')
T.at(A('w15', -.15), look='BONK', emo='happy')
say('w15', "<S>Nah, it's *easy, you just swap the elliptic *curves for hash-based *signatures. <look=PEPE>They're *one-time, so you rotate the key every match, <view=side+ a=104,0>roll it all up into a *Merkle tree, <view=front S look=PEPE>and settle it with a zero *knowledge proof.", 'TOLY')
T.at(Z('w15', .15), view='front', arms='D', mouth='smile').at(A('w16'), mouth=None)
B.at(W('w15', 9), emo='sus').at(W('w15', 16), emo='blank'), P.at(W('w15', 12), emo='blank'), U.at(W('w15', 6), emo='innocent', look=(0, .06)).at(BL - .2, look='TOLY')
P.at(A('w15', .4), look='TOLY'), B.at(A('w15', .4), look='TOLY'), C.at(A('w15', .8), look='TOLY').at(BL + .3, look=(0, .06))
# nobody has understood one word: four faces, and only the eyelids move
for p, d in ((P, .45), (U, .80), (B, 1.10), (C, 1.45), (P, 1.75)):
    p.blinks.append((BL + d, .16))
P.at(BL + 1.3, look='BONK'), B.at(BL + 1.5, look='PEPE').at(BL + 2.0, look='TOLY', emo='proud')
say('w16', "Zero *knowledge. <R>Yeah, *we've got that.", 'BONK')
B.at(Z('w16', .2), arms='D')
P.at(Z('w16'), look='TOLY', emo='innocent')
say('w17', "<U emo=happy>*Right? Nobody *gets this!", 'TOLY')
T.at(Z('w17', .1), arms='D', view='back').at(A('w20', -.15), view='front', look='APU')
P.at(A('w18', -.3), look='BONK', emo='worried')
say('w18', "What did we *get?", 'PEPE')
B.at(A('w18', .3), look='PEPE', emo='calm')
say('w19', "I think we bought a *tree.", 'BONK')
P.at(Z('w19', .1), emo='sus').at(Z('w19', .45), look='TOLY')
U.at(A('w20', -.3), look='TOLY', emo='innocent')
say('w20', "Who's *Merkle?", 'APU')
say('w21', "Oh, he's the guy who *invented the tree.", 'TOLY')
U.at(Z('w21', .1), emo='shock').at(Z('w21', .5), emo='happy')
say('w22', "<S>*All of them?", 'APU')
U.at(Z('w22', .3), arms='D')
T.at(Z('w22', .1), look='APU', emo='blank').at(A('w31', -.25), look='PEPE', emo='happy')
T.blinks.append((Z('w22', .3), .18))
say('w31', "<R>So what do you guys *want, *lattice or *hash?", 'TOLY')
T.at(Z('w31', .2), arms='D')
P.at(Z('w31', .1), emo='blank').at(Z('w31', .35), look='BONK').at(Z('w31', .85), look='TOLY', emo='innocent')
B.at(Z('w31', .4), look='PEPE').at(Z('w31', .9), look='TOLY')
P.blinks.append((Z('w31', .6), .15))
say('w32', "What does it *come with?", 'PEPE')
say('w33', "About eight *kilobytes.", 'TOLY')
P.at(Z('w33', .1), look='CHILL'), B.at(Z('w33', .2), look='CHILL'), U.at(Z('w33', .2), look='CHILL')
C.at(A('w34', -.3), look='TOLY')
say('w34', "I'm good with *water.", 'CHILL')
T.at(Z('w34', .1), look='CHILL', emo='blank')
T.blinks.append((Z('w34', .35), .2))
P.at(Z('w34', .3), look='BONK')
say('w23', "<look=PEPE>Is this guy, like, *okay?", 'BONK')
# ------------------------------------------------------------ the phone
P.at(PH + .35, look=(.03, -.07)).at(PH + .8, arms=(8, 8, 0, 42, 168, 0), hold=(1, 'phone', 0, 1.0), look=(0, 0), emo='calm')
for p in (B, U, C, T):
    p.at(PH + .35, look='PEPE', emo='calm' if p is not C else 'blank')
N.at(PH, on=1, hold=(1, 'phone', 0, 1.0), arms=(8, 8, 0, 46, 172, 0), look=(-.02, -.02)).at(DR, on=0)
say('w24', "Hi, great *news about Brayden! <L>So, with all the *cameras here, we're gonna go ahead and do the *surgery.", 'NURSETEL')
N.at(Z('w24', .2), arms=(8, 8, 0, 46, 172, 0))
P.at(W('w24', 14), emo='worried')
say('w25', "What *surgery?", 'PEPE')
say('w26', "<emo=proud>*All of them.", 'NURSETEL')
P.at(Z('w26', .1), emo='shock')
say('w27', "He's not *sick.", 'PEPE')
N.at(Z('w27', .1), emo='sus', look=(0, .06))
say('w28', "*Huh. <emo=innocent look=(-.02,-.02)>Well, we've got the *room till *five.", 'NURSETEL')
P.at(DR - .1, emo='blank', look=(0, 0)).at(DR + .75, emo='worried').at(DR + 1.2, emo='shock')
P.blinks.append((DR + .25, .15))
for p in (B, U, C, T):
    p.at(DR, look='PEPE')
P.at(A('w29', -.05), hold=None)
say('w29', "<U hop emo=shock look=(0,0)>*Nobody <hop>*cut anything *off!", 'PEPE')
for p in (B, U, C):
    p.at(A('w29', .2), emo='shock' if p is not C else 'blank')
for p, d in ((P, .05), (B, .15), (U, .25), (C, .60)):
    p.walk(RUN + d, RUN + d + (1.0 if p is not C else 2.6), -10.5, -2.15 if p is not C else Y - .05, .78, face=-1, rock=7 if p is not C else 3, bounce=.10 if p is not C else .03, pace=1.6 if p is not C else .9, stop=None)
T.at(A('w30', -.35), look=(-.09, -.03), emo='worried')
say('w30', "<R>*Wait, that was the *easy part.", 'TOLY')
T.at(Z('w30', .2), arms='D', emo='blank').at(Z('w30', .6), look=(0, 0))
T.blinks.append((Z('w30', .85), .2))
finish()

M4, PB_, WI = (-4.6, -.35, 8.6), (-3.75, -.38, 6.0), (0, .35, 15.6)
TRI, TWO = ('PEPE', 'BONK', 'APU'), ('PEPE', 'BONK')
shot(0, 'out', (0, .1, 14.6))
shot(I, 'office', WI)
shot(A('w03', -.20), 'office', (1.75, .05, 5.6), only=('TOLY',))
shot(GAME + .05, 'phone', (-.2, .8, 9.0))
shot(A('w04', -.20), 'office', PB_, only=TRI)
shot(A('w05', -.12), 'office', (1.75, .05, 5.6), only=('TOLY',))
shot(Z('w05', .20), 'office', PB_, only=TRI)
shot(A('w07', -.12), 'office', (1.75, .05, 5.6), only=('TOLY',))
shot(A('w08', -.30), 'office', PB_, only=TRI)
shot(A('w09', -.12), 'office', (1.75, .05, 5.6), only=('TOLY',))
shot(Z('w09', .12), 'office', M4, only=ME)
shot(A('w11', -.12), 'office', (3.5, .25, 8.4), only=('TOLY',))
shot(A('w12', -.05), 'office', (1.75, .05, 5.6), only=('TOLY',))
shot(W('w12', 20, -.05), 'office', M4, only=ME)
shot(W('w12', 32, -.05), 'office', (1.75, .05, 5.6), only=('TOLY',))
shot(A('w14', -.15), 'office', PB_, only=TRI)
shot(A('w15', -.10), 'office', (3.5, .25, 8.4), only=('TOLY',))
shot(W('w15', 14, -.05), 'office', M4, only=ME)
shot(W('w15', 21, -.05), 'office', (3.5, .25, 8.4), only=('TOLY',))
shot(BL - .05, 'office', M4, only=ME)
shot(A('w16', -.12), 'office', PB_, only=TRI)
shot(A('w17', -.10), 'office', (1.75, .05, 5.6), only=('TOLY',))
shot(A('w18', -.35), 'office', (-3.1, -.42, 4.6), only=TWO)
shot(A('w20', -.35), 'office', WI)
shot(A('w21', -.08), 'office', (3.5, .25, 8.4), only=('TOLY',))
shot(Z('w21', .10), 'office', (-5.3, -.38, 4.6), only=('APU',))
shot(A('w31', -.30), 'office', (3.5, .25, 8.4), only=('TOLY',))
shot(W('w31', 6, -.05), 'close', (0, .20, 13.0), n=3, only=())
shot(Z('w31', .15), 'office', PB_, only=TRI)
shot(A('w33', -.08), 'office', (1.75, .05, 5.6), only=('TOLY',))
shot(Z('w33', .10), 'office', M4, only=ME)
shot(Z('w34', .12), 'office', (1.75, .05, 5.6), only=('TOLY',))
shot(A('w23', -.25), 'office', PB_, only=TRI)
shot(PH + .05, 'office', PB_, only=TRI)
shot(A('w24', -.10), 'desk', (3.35, .15, 6.4), only=('NURSETEL',))
shot(A('w25', -.12), 'office', (-2.9, -.38, 5.2), only=TWO)
shot(A('w26', -.12), 'desk', (3.35, .15, 6.4), only=('NURSETEL',))
shot(A('w27', -.12), 'office', (-2.9, -.38, 5.2), only=TWO)
shot(A('w28', -.12), 'desk', (3.35, .15, 6.4), only=('NURSETEL',))
shot(DR - .02, 'office', (-2.9, -.38, 5.2), only=TWO)
shot(DR + .70, 'office', (-2.4, -.35, 4.4), only=('PEPE',))
shot(A('w29', -.02), 'office', (-2.4, -.12, 3.3), only=('PEPE',))
shot(RUN + .02, 'office', WI)
shot(A('w30', -.10), 'office', (1.75, .05, 5.6), only=('TOLY',))
SHAKE += [(A('w29', .1), .06)]
