"""Scene 7, Solana: it takes nothing, and that is the problem. Toly explains quantum; Pepe hears it about Brayden."""
from show import *
I, GAME, PH, DR, RUN, E = (BZ[k] for k in ('office', 'game', 'phone', 'the drawing', 'run', 'end'))
Y = -3.5
C = CAST['CHILL'] = Puppet('CHILL', -6.9, Y, emo='blank')
P = CAST['PEPE'] = Puppet('PEPE', -1.0, Y - .05, emo='sus')
U = CAST['APU'] = Puppet('APU', -5.0, Y - .05, emo='happy')
B = CAST['BONK'] = Puppet('BONK', -3.0, Y, emo='calm')
T = CAST['TOLY'] = Puppet('TOLY', 1.75, -3.25, k=.95, emo='happy')
N = CAST['NURSETEL'] = Puppet('NURSE', 3.6, -3.25, k=.95, emo='worried', on=0)
four = ('CHILL', 'PEPE', 'APU', 'BONK')
FULL = (-8.6, -5.4, 8.9, 5.0)
KEY, CAT = W('g11', 14, .2), Z('g15', -.5)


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
    return [flat('reception', (-8.4, -4.9, 8.4, 4.9))] + stack(q) + [at('reception_f', (.4, -4.6, 7.4, -.5), 0, 0)]


def close(t, q, s):
    return [flat('board', (-6.8, -4.4, 6.8, 4.2), n=s['n'])]


SETS.update(out=out, office=office, phone=phone, desk=desk, close=close)

T.at(0, hold=(-1, 'seeker', 0, 1.1), arms=(58, 8), look=(-.05, -.07))
P.at(0, look='TOLY')
say('g01', "*Yep. *Approved.", 'TOLY')
T.at(Z('g01', .15), look='PEPE')
P.at(Z('g01'), emo='shock').at(GAME + 1.6, emo='sus')
C.at(Z('g01', .1), emo='calm')
U.at(Z('g01', .05), arms='U', mouth='smile').hop(Z('g01', .05), 2, .3).at(GAME + 1.2, arms='D', mouth=None)
QUIET += [(Z('g05'), A('g06')), (Z('g09'), A('g10')), (Z('g17'), PH), (DR, A('g22'))]
say('g02', "*That's <R>it?", 'PEPE')
P.at(Z('g02', .3), arms='D')
T.at(A('g03', -.1), hold=(-1, 'seeker', 0, 1.1), arms=(40, 8))
say('g03', "Yeah, it's <a=58,40>*live. It's a *good *game.", 'TOLY')
T.at(Z('g03', .3), arms=(40, 8))
P.at(Z('g03', .2), look=(-.05, .04)).at(Z('g03', .65), look='TOLY')
P.blinks.append((Z('g03', .45), .15))
say('g04', "<S emo=sus>What do you *take?", 'PEPE')
P.at(Z('g04', .4), arms='D')
say('g05', "<a=34,34>*Nothing.", 'TOLY')
T.at(Z('g05', .4), arms=(20, 8))
P.at(Z('g05', .2), look='BONK').at(Z('g05', .85), look='TOLY', emo='mad')
B.at(Z('g05', .3), look='PEPE', emo='sus')
say('g06', "Is it his <R>*mom? <W>You *can't *have his *mom.", 'PEPE')
P.at(Z('g06', .3), arms='D')
T.at(Z('g06', .1), emo='sus').at(A('g07', -.1), emo='calm')
T.blinks.append((Z('g06', .3), .18))
say('g07', "I don't *want <a=30,40>anybody's *mom.", 'TOLY')
T.at(Z('g07', .3), arms=(20, 8))
B.at(A('g08', -.35), look='TOLY', emo='proud')
say('g08', "There's a <R>*grandma.", 'BONK')
B.at(Z('g08', .4), arms='D')
P.at(Z('g08', .1), look='BONK', emo='mad').at(A('g09', .8), look='TOLY', emo='calm')
T.at(A('g09', -.1), hold=None)
say('g09', "I'm *good. <emo=happy S>So, *what's your *plan for *quantum?", 'TOLY')
T.at(Z('g09', .4), arms='D', mouth='smile').at(A('g10', -.1), mouth=None)
P.at(Z('g09', .1), emo='blank', look=(0, 0)).at(Z('g09', .75), look='BONK').at(Z('g09', 1.3), look='TOLY', emo='worried')
P.blinks.append((Z('g09', .45), .2))
B.at(Z('g09', .1), look='PEPE', emo='blank')
U.at(Z('g09', .1), look='PEPE', emo='innocent')
say('g10', "Is that the <R>*sequel?", 'PEPE')
P.at(Z('g10', .3), arms='D')
T.at(A('g11'), hold=(1, 'marker', 0, 1.2))
say('g11', "*No, *so, <S>your players *earn stuff, right? <R>*Play to *earn. <view=side+ a=104,0>And whatever they earn is *locked with a *key. <view=front S look=PEPE>And right *now nobody can *guess the key, <U hop>'cause it'd take *longer than the *universe.", 'TOLY')
T.at(Z('g11', .1), arms='O')
B.at(W('g11', 12), look=(.08, .05), emo='sus').at(W('g11', 26), look='TOLY')
C.at(W('g11', 9), look=(.02, -.07))
U.at(W('g11', 12), look=(.08, .05), emo='happy')
P.at(W('g11', 10), emo='worried').at(W('g11', 22), emo='sus')
say('g12', "<P emo=happy>But a *quantum *computer doesn't *guess. <U>It runs *Shor's *algorithm, <wig=.4>it works out your *private key from your *public key, <a=30,90 emo=proud>and now, as far as the *network knows, <hop P>it *is *you. <S>It *signs like you. <W>It *owns everything you *ever *won.", 'TOLY')
T.at(Z('g12', .1), arms='O', emo='happy')
P.at(W('g12', 8), emo='blank', look=(0, 0)).at(W('g12', 26), look='TOLY', emo='worried')
P.blinks.append((W('g12', 14), .2))
B.at(W('g12', 8), emo='blank').at(W('g12', 26), emo='mad')
U.at(W('g12', 8), emo='innocent').at(W('g12', 26), emo='shock', look=(0, 0)).at(A('g13', -.6), look=(0, -.07)).at(A('g13', -.1), look='TOLY')
say('g13', "It's <W hop emo=shock>*me?!", 'APU')
T.at(Z('g13', .1), emo='sus')
say('g14', "I'd <R emo=mad>*kick its *ass.", 'BONK')
B.at(Z('g14', .3), arms='D')
say('g15', "<U hop emo=worried>You couldn't *find it! <S wig=.4 emo=happy>It's in *every *state at *once until somebody *looks! <O>Okay, it's like *this. <view=side+ a=104,0>You put a *cat in a *box.", 'TOLY')
T.at(CAT - .1, view='back', arms=(8, 100)).at(Z('g15', .25), view='front', arms='O', look='PEPE')
P.at(W('g15', 6), emo='shock').at(Z('g15', .1), emo='sus')
U.at(W('g15', 17), look=(.08, .05), emo='happy').at(Z('g15', .15), emo='shock')
say('g16', "<U hop emo=sad>*Why?!", 'APU')
U.at(Z('g16', .3), arms='W', cry=1)
say('g17', "And as long as the box is *closed, <a=66,20>the cat's *alive <a=20,66>and it's *dead. <S emo=happy>It's *both. <emo=worried a=30,30>It *only *dies <P look=(0,0)>when you *look.", 'TOLY')
T.at(Z('g17', .2), arms='O', look='PEPE', mouth='smile').at(PH + .5, mouth=None)
P.at(W('g17', 8), emo='worried').at(Z('g17', .2), emo='shock', look=(0, 0)).at(Z('g17', .9), emo='blank')
P.blinks.append((Z('g17', .75), .18))
B.at(Z('g17', .2), look='PEPE', emo='worried')
C.at(A('g18', -.5), look='TOLY')
C.blinks.append((A('g18', -.7), .25))
say('g18', "What'd the <R>*cat do?", 'CHILL')
C.at(Z('g18', .4), arms='D')
T.at(Z('g18', .2), look='CHILL', emo='blank')
T.blinks.append((Z('g18', .5), .2))
# the phone rings
P.at(PH + .35, look=(-.02, -.07), emo='worried').at(PH + .8, arms=(8, 62), hold=(1, 'phone', 0, 1.1)).at(PH + 1.45, arms=(8, 132), look=(0, 0))
for p in (B, U, C, T):
    p.at(PH + .35, look='PEPE')
U.at(PH, cry=0, arms='D', emo='innocent')
N.at(PH + .5, on=1, arms=(8, 128), hold=(1, 'phone', 0, 1.0))
say('g19', "Hi, it's about *Brayden. <look=(-.05,-.05)>So, his *insurance <a=40,128>was through his *dad.", 'NURSETEL')
N.at(Z('g19', .2), arms=(8, 128))
P.at(W('g19', 3), emo='worried').at(Z('g19', .05), look=(-.03, .07))
say('g20', "*Uh-huh.", 'PEPE')
say('g21', "So we had to turn *off some *stuff in there. <emo=innocent look=(.06,-.05)>Somebody should *probably <a=30,128>go in and *look.", 'NURSETEL')
N.at(Z('g21', .1), arms=(8, 128))
P.at(W('g21', 5), emo='sad').at(Z('g21', .05), emo='shock', look=(0, 0))
P.at(DR + .1, emo='blank').at(DR + .55, look=(.05, .05)).at(DR + .75, look=(.09, .06), arms=(8, 60), nod=-.02)
P.at(A('g22', -.4), emo='shock')
P.blinks.append((DR + .42, .15))
for p in (B, U):
    p.at(DR + .6, look=(.09, .06), emo='sus').at(A('g22', -.4), emo='shock')
T.at(DR + .6, view='back', arms=(8, 8)).at(DR + 1.1, view='front', look='PEPE', emo='sus')
P.at(A('g22', -.05), hold=None)
say('g22', "<U hop emo=shock wig=.5>*Nobody <hop>*look at *him!", 'PEPE')
for i, (p, d) in enumerate(((P, .05), (B, .15), (U, .28), (C, .75))):
    p.at(RUN + d, emo='shock' if p is not C else 'blank', mouth='yell' if p in (P, U) else None)
    p.walk(RUN + d, RUN + d + (1.0 if p is not C else 2.6), -10.5, p.pos(RUN)['y'], .9, face=-1, rock=9 if p is not C else 4, bounce=.16 if p is not C else .04, pace=1.7 if p is not C else 1, stop=None)
T.at(A('g23', -.35), look=(-.09, -.03), emo='worried')
say('g23', "That's, *no, <S hop>that's *really *not what that's *for!", 'TOLY')
T.at(Z('g23', .2), arms='O').at(Z('g23', .65), arms='D', look=(0, 0), emo='blank').at(Z('g23', .95), look=(.09, .05))
finish()

shot(0, 'out', (0, (0, -.6, 13.4)), (2.8, (0, .5, 15.4)))
shot(I, 'office', (I, (.2, -.2, 15.2)), (A('g01', .5), (.2, -.3, 14.2)))
shot(A('g01', -.35), 'office', (.4, -1.0, 8.4), only=('TOLY', 'PEPE'))
shot(GAME + .05, 'phone', (GAME, (-.2, .5, 11.6)), (GAME + 1.6, (-.2, 1.0, 8.6)))
shot(A('g02', -.60), 'office', (-1.0, -1.75, 5.4), only=four)
shot(A('g03', -.25), 'office', (1.7, -.35, 6.2), only=('TOLY',))
shot(A('g04', -.85), 'office', (-2.0, -1.6, 7.6), only=four)
shot(A('g05', -.25), 'office', (1.7, .0, 4.6), only=('TOLY',))
shot(Z('g05', .30), 'office', (Z('g05', .30), (-1.6, -1.65, 6.2)), (Z('g06'), (-1.2, -1.7, 5.2)), only=four)
shot(A('g07', -.40), 'office', (1.7, .05, 4.6), only=('TOLY',))
shot(A('g08', -.40), 'office', (-3.0, -1.8, 4.8), only=four)
shot(A('g09', -.30), 'office', (2.4, -.75, 8.0), only=('TOLY',), front='PEPE', fx=-.3)
shot(Z('g09', .15), 'office', (-2.2, -1.65, 7.0), only=four)
shot(A('g11', -.15), 'office', (1.9, -.2, 6.2), only=('TOLY',))
shot(KEY - .45, 'office', (KEY - .45, (3.9, .2, 7.6)), (KEY + 2.2, (3.7, .2, 7.0)), only=('TOLY',))
shot(W('g11', 27, -.1), 'office', (0, -.7, 12.6))
shot(A('g12', -.10), 'office', (A('g12'), (1.75, .1, 6.4)), (W('g12', 24), (1.75, .3, 3.6)), only=('TOLY',))
shot(W('g12', 28, -.05), 'office', (-3.9, -1.55, 9.0), only=four)
shot(A('g13', -.75), 'office', (-5.0, -1.85, 4.8), only=four)
shot(A('g14', -.30), 'office', (-3.0, -1.8, 4.8), only=four)
shot(A('g15', -.12), 'office', (A('g15', -.1), (1.9, -.3, 6.8)), (W('g15', 13), (1.9, .0, 5.0)), only=('TOLY',))
shot(W('g15', 14, -.05), 'office', (3.6, -.1, 8.2), only=('TOLY',))
shot(Z('g15', .02), 'close', (0, .1, 9.8), n=2)
shot(A('g16', -.10), 'office', (-5.0, -1.8, 5.0), only=four)
shot(A('g17', -.15), 'office', (3.3, -.1, 8.2), only=('TOLY',))
shot(W('g17', 17, -.1), 'office', (W('g17', 17), (1.75, .15, 5.0)), (Z('g17', .1), (1.75, .3, 3.5)), only=('TOLY',))
shot(Z('g17', .18), 'office', (-2.9, -1.55, 9.0), only=four)
shot(A('g18', -.30), 'office', (-6.8, -1.75, 5.0), only=four)
shot(Z('g18', .15), 'office', (.0, -.6, 13.4), hide=('NURSETEL',))
shot(PH + .95, 'office', (-1.0, -1.7, 5.4), only=four)
shot(A('g19', -.08), 'desk', (3.5, -.05, 5.6), only=('NURSETEL',))
shot(Z('g19', .05), 'office', (-1.0, -1.72, 5.0), only=four)
shot(A('g21', -.12), 'desk', (A('g21'), (3.5, .0, 5.2)), (Z('g21'), (3.5, .1, 4.2)), only=('NURSETEL',))
shot(DR - .05, 'office', (DR, (-1.0, -1.7, 5.0)), (DR + 1.4, (-.95, -1.55, 3.4)), only=four)
shot(DR + 1.45, 'close', (DR + 1.45, (0, .1, 10.4)), (DR + 2.5, (0, -.1, 8.0)), n=2)
shot(DR + 2.55, 'close', (DR + 2.55, (0, -.1, 8.0)), (DR + 3.75, (0, -.2, 6.8)), n=3)
shot(DR + 3.80, 'office', (DR + 3.8, (-1.0, -1.55, 3.6)), (A('g22', .3), (-1.0, -1.4, 6.0)), only=four)
shot(RUN - .02, 'office', (-.6, -.6, 13.8), hide=('NURSETEL',))
shot(A('g23', -.20), 'office', (1.75, -.2, 6.0), only=('TOLY',))
shot(E + .25, 'office', (3.4, -.4, 10.6), only=('TOLY',))
SHAKE += [(A('g22'), .07), (RUN + .2, .04)]
