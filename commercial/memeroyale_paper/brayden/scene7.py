"""Scene 7, Solana: it takes nothing, and that is the problem. Toly explains quantum; Pepe hears it about Brayden."""
from show import *
I, GAME, PH, DR, RUN, E = (BZ[k] for k in ('office', 'game', 'phone', 'drawing', 'run', 'end'))
Y = -1.75
C = CAST['CHILL'] = Puppet('CHILL', -6.75, Y, k=.78, emo='blank')
U = CAST['APU'] = Puppet('APU', -5.3, Y - .05, k=.78, emo='happy')
B = CAST['BONK'] = Puppet('BONK', -3.85, Y, k=.78, emo='calm')
P = CAST['PEPE'] = Puppet('PEPE', -2.4, Y - .05, k=.78, emo='worried')
T = CAST['TOLY'] = Puppet('TOLY', 1.75, Y + .05, k=.80, emo='calm')
N = CAST['NURSETEL'] = Puppet('NURSE', 3.5, -1.60, k=.78, emo='happy', on=0)
ME = ('CHILL', 'PEPE', 'APU', 'BONK')
FULL = (-8.6, -5.4, 8.9, 5.0)
KEY, CAT = W('w11', 21, .2), Z('w19', .1)


def bd(t):
    return 0 if t < KEY else 1 if t < CAT else 2


def out(t, q, s):
    return [flat('solana_out', (-8.4, -4.9, 8.4, 4.9))]


def office(t, q, s):
    f = q.pop(s['front'], None) if s['front'] else None
    return [flat('solana', FULL, board=bd(t))] + stack(q) + (lay(CAST[s['front']].who, f) if f else [])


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
QUIET += [(Z('w05'), A('w06')), (Z('w09'), A('w10')), (Z('w21'), A('w22')), (Z('w23'), PH), (DR, A('w29'))]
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
say('w15', "<S emo=happy>You can't, it's not *anywhere! It's in every *state at once until you *look at it. <O>So you could *win a match and *lose it.", 'TOLY')
T.at(Z('w15', .15), arms='D')
B.at(A('w15', .5), emo='blank').at(A('w16', -.25), emo='sus')
say('w16', "And which one do I get *paid for?", 'BONK')
say('w17', "<U>*Both! <S>Till somebody *looks!", 'TOLY')
T.at(Z('w17', .1), arms='D')
B.at(Z('w17', .1), emo='happy')
say('w18', "So nobody *looks.", 'BONK')
T.at(A('w19', -.1), emo='worried')
say('w19', "No, *okay, it's like, <emo=calm view=side+ a=104,0>you put a *cat in a *box.", 'TOLY')
T.at(Z('w19', .15), view='front', arms='D', look='APU')
for p in (P, U, B, C):
    p.at(W('w19', 5), look=(.08, .05))
U.at(Z('w19', .1), emo='shock')
P.at(A('w20', -.2), look='TOLY'), U.at(A('w20', -.1), look='TOLY', emo='sad')
say('w20', "*Why?", 'APU')
say('w21', "And as long as it's *shut, the cat's <R>*alive, <L>and it's *dead.", 'TOLY')
T.at(Z('w21', .15), arms='D', mouth='smile').at(A('w22', .2), mouth=None)
P.at(Z('w21', .1), emo='worried').at(Z('w21', .6), look='BONK')
B.at(Z('w21', .3), look='PEPE', emo='worried')
C.at(A('w22', -.4), look='TOLY')
say('w22', "What'd the *cat do?", 'CHILL')
T.at(Z('w22', .1), look='CHILL', emo='blank')
T.blinks.append((Z('w22', .35), .2))
say('w23', "<look=PEPE>Is this guy, like, *okay?", 'BONK')
# ------------------------------------------------------------ the phone
P.at(PH + .35, look=(.03, -.07)).at(PH + .8, arms=(8, 8, 0, 42, 168, 0), hold=(1, 'phone', 0, 1.0), look=(0, 0), emo='calm')
for p in (B, U, C, T):
    p.at(PH + .35, look='PEPE', emo='calm' if p is not C else 'blank')
N.at(PH, on=1, hold=(1, 'phone', 0, 1.0), arms=(8, 8, 0, 46, 172, 0), look=(-.02, -.02)).at(DR, on=0)
say('w24', "Hi, great *news about Brayden! <L>So, with all the *cameras here, we went ahead and did the *surgery.", 'NURSETEL')
N.at(Z('w24', .2), arms=(8, 8, 0, 46, 172, 0))
P.at(W('w24', 14), emo='worried')
say('w25', "What *surgery?", 'PEPE')
say('w26', "<emo=proud>*All of them.", 'NURSETEL')
P.at(Z('w26', .1), emo='shock')
say('w27', "He's not *sick.", 'PEPE')
N.at(Z('w27', .1), emo='sus', look=(0, .06))
say('w28', "*Huh. <emo=innocent look=(-.02,-.02)>Well, he hasn't come out yet, so somebody should *probably go in and *look.", 'NURSETEL')
P.at(DR - .1, emo='blank', look=(0, 0)).at(DR + .45, look=(.08, .05)).at(DR + 2.1, emo='worried').at(DR + 2.7, emo='shock')
P.blinks.append((DR + .25, .15))
for p in (B, U, C, T):
    p.at(DR, look='PEPE')
P.at(A('w29', -.05), hold=None)
say('w29', "<U hop emo=shock look=(0,0)>*Nobody <hop>*look at *him!", 'PEPE')
for p in (B, U, C):
    p.at(A('w29', .2), emo='shock' if p is not C else 'blank')
for p, d in ((P, .05), (B, .15), (U, .25), (C, .60)):
    p.walk(RUN + d, RUN + d + (1.0 if p is not C else 2.6), -10.5, p.pos(RUN)['y'], .78, face=-1, rock=7 if p is not C else 3, bounce=.10 if p is not C else .03, pace=1.6 if p is not C else .9, stop=None)
T.at(A('w30', -.35), look=(-.09, -.03), emo='worried')
say('w30', "<R>No, that's not what that's *for.", 'TOLY')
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
shot(A('w15', -.10), 'office', WI)
shot(A('w16', -.12), 'office', PB_, only=TRI)
shot(A('w17', -.10), 'office', (1.75, .05, 5.6), only=('TOLY',))
shot(A('w18', -.12), 'office', PB_, only=TRI)
shot(A('w19', -.10), 'office', (3.5, .25, 8.4), only=('TOLY',))
shot(A('w20', -.20), 'office', M4, only=ME)
shot(A('w21', -.10), 'office', (3.5, .25, 8.4), only=('TOLY',))
shot(A('w22', -.45), 'office', M4, only=ME)
shot(PH + .05, 'office', PB_, only=TRI)
shot(A('w24', -.10), 'desk', (3.35, .15, 6.4), only=('NURSETEL',))
shot(A('w25', -.12), 'office', (-2.9, -.38, 5.2), only=TWO)
shot(A('w26', -.12), 'desk', (3.35, .15, 6.4), only=('NURSETEL',))
shot(A('w27', -.12), 'office', (-2.9, -.38, 5.2), only=TWO)
shot(A('w28', -.12), 'desk', (3.35, .15, 6.4), only=('NURSETEL',))
shot(DR - .02, 'office', (-2.9, -.38, 5.2), only=TWO)
shot(DR + .85, 'close', (DR + .85, (0, .1, 8.6)), (DR + 1.7, (0, .1, 7.8)), n=2, only=())
shot(DR + 1.75, 'close', (0, .1, 7.8), n=3, only=())
shot(DR + 2.65, 'office', (-2.4, -.35, 4.4), only=('PEPE',))
shot(A('w29', -.02), 'office', (-2.4, -.12, 3.3), only=('PEPE',))
shot(RUN + .02, 'office', WI)
shot(A('w30', -.10), 'office', (1.75, .05, 5.6), only=('TOLY',))
SHAKE += [(A('w29', .1), .06)]
