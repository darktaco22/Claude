"""Scene 8, the corridor outside Room 204, Friday: everybody who sent money has come to see Brayden die. He is fine. Grandma isn't, and she did say so."""
from show import *
from ward import GX, DOWN, patient, room
AR, OP, GA, EY, BP, GR, PT, CK, E = (BZ[k] for k in ('arrive', 'opens', 'gasp', 'eyes', 'beep', 'grandma', 'party', 'cook', 'end'))
Y = -1.75
P = CAST['PEPE'] = Puppet('PEPE', -11, Y, k=.78, emo='shock')
B = CAST['BONK'] = Puppet('BONK', -12.5, Y - .05, k=.78, emo='worried')
U = CAST['APU'] = Puppet('APU', -14, Y, k=.78, emo='worried')
C = CAST['CHILL'] = Puppet('CHILL', -10.6, Y - .05, k=.78, emo='blank')
D = CAST['DOCTOR'] = Puppet('DOCTOR', 1.95, Y, k=.78, emo='calm')
M = CAST['MOM'] = Puppet('MOM', 3.75, Y - .04, k=.78, emo='sad')
F = CAST['DAD'] = Puppet('DAD', 5.45, Y, k=.78, emo='calm')
K = CAST['BRAYDEN'] = Puppet('BRAYDEN', 0, -1.02, k=.70, on=0, emo='calm')
R = CAST['DIANE'] = Puppet('DIANE', -.2, -4.5, k=1.12, emo='calm')
G = CAST['GRANDMA'] = patient(Puppet('GRANDMA', GX, DOWN, k=.78, on=0, emo='calm', arms=(20, 20)))
T = CAST['COOK'] = Puppet('COOK', 0, -1.55, k=.82, on=0, emo='calm', hold=(-1, 'box', 0, .95), arms=(26, -64, 0, 26, -64, 0))
WO = CAST['WOMAN'] = Puppet('WOMAN', -1.15, -5.35, k=1.25, emo='sad')
MN = CAST['MAN'] = Puppet('MAN', 1.35, -5.45, k=1.25, emo='sad')
FULL = (-8.6, -5.4, 8.6, 5.0)
four, two = ('CHILL', 'APU', 'PEPE', 'BONK'), ('DOCTOR', 'MOM', 'DAD')
all_ = four + two


def flakes(t, a):
    """Confetti: forty pieces with their own way down."""
    r, o = np.random.default_rng(3), []
    for i in range(46):
        x, v, p, w, c = r.uniform(-8, 8), r.uniform(1.7, 3.0), r.uniform(0, 9), r.uniform(2, 5), ('d8402f', 'f0c030', '3a8ad0', '4ab070', 'e87aa8')[i % 5]
        y = 5.0 + 1.8 * (i % 7) / 7 - v * (t - a - .02 * i)
        if -5.4 < y < 5.4:
            o.append(at('bit', (-.18, -.18, .18, .18), x + .35 * np.sin(p + t * w), y, 1.2, np.degrees(np.sin(p + t * w * 1.3)) * 1.2, ppu=200, c=c))
    return o


def hall(t, q, s):
    o = [flat('corridor', FULL, door=int(t >= OP + .45), party=1)]
    k, dn = q.pop('BRAYDEN', None), q.pop('DIANE', None)
    if k:
        o += lay('BRAYDEN', k)
    o += stack(q)
    if s.get('backs'):
        o += [at('mob', (-9.2, -6.2, 9.2, 3.5), 0, 0, ppu=230, pose=3 + twos(t) if PT <= t < PT + 2.6 else 0)]
    if dn:
        o += lay('DIANE', dn)
    return o + (flakes(t, PT) if PT <= t else [])


def crowd(t, q, s):
    """The faces of the people who sent money; s['pair']: two of them close."""
    n = 3 + twos(t) if PT <= t < PT + 2.6 else twos(t, 2, 1.4) if t < BP else 0
    o = [flat('hall_rev', FULL), at('mob', (-9.2, -5.4, 9.2, 4.6), 0, 0, ppu=230, pose=n, front=1)]
    return o + (stack(q) if s.get('pair') else []) + (flakes(t, PT) if PT <= t else [])


def rev(t, q, s):
    return [flat('hall_rev', FULL)] + stack(q)


def ward(t, q, s):
    return room(t, q, bare=1, flat_=1, batt=1)


SETS.update(hall=hall, crowd=crowd, rev=rev, ward=ward)
UP_ = (.0, .05)
# ------------------------------------------------------------ live from the corridor
R.at(0, hold=(-1, 'mic', 0, 1.0), arms=(46, 142, 0, 8, 8, 0), look=(0, 0))
D.at(0, look=(0, 0)), M.at(0, look=(0, -.04)), F.at(0, look=(0, 0))
say('x01', "It's *Friday, and behind this door, one brave man is about to have *every surgery there is.", 'DIANE')
R.at(Z('x01', .1), look=(-.08, .02)).at(AR + .05, on=0)
# four people late for everything
for p, x, d, n in ((P, -1.85, .0, 1.0), (B, -3.4, .12, 1.15), (U, -4.95, .25, 1.35), (C, -6.45, .9, 3.4)):
    p.walk(AR - .35 + d, AR - .35 + d + n, x, p.pos(0)['y'], .78, face=1, rock=7 if p is not C else 3, bounce=.10 if p is not C else .03, pace=1.6 if p is not C else .9)
    p.at(AR - .35 + d + n + .02, look='DOCTOR')
for p in (D, M, F):
    p.at(AR + .15, look='PEPE', emo='sus' if p is not M else 'worried')
say('x02', "<S emo=shock>*Stop! He's not *sick!", 'PEPE')
P.at(Z('x02', .2), arms='D', emo='worried')
say('x03', "Sir, he's on the *news.", 'DOCTOR')
D.at(Z('x03', .2), arms='D')
say('x04', "Because we *put him there. <R emo=sad>We made it *up.", 'PEPE')
P.at(Z('x04', .2), arms='D')
D.at(Z('x04', .1), emo='blank')
B.at(A('x05', -.2), look='DOCTOR', emo='innocent')
say('x05', "<P>*He made it up.", 'BONK')
P.at(Z('x05', .05), look='BONK', emo='mad')
B.at(Z('x05', .35), arms='D').at(Z('x05', .4), look=(0, .06))
D.at(A('x06', -.25), look='APU', emo='sus')
say('x06', "So what's *wrong with him?", 'DOCTOR')
P.at(A('x06', .3), look='DOCTOR', emo='worried')
D.at(Z('x06', .2), arms='D')
say('x07', "<emo=sad>He doesn't have the *game.", 'APU')
D.at(Z('x07', .15), emo='shock')
M.at(Z('x07', .2), emo='shock'), F.at(Z('x07', .25), emo='shock')
say('x08', "Oh my *God.", 'DOCTOR')
QUIET += [(Z('x05'), A('x06')), (Z('x07'), A('x08')), (GA, A('x09')), (Z('x10'), A('x11')), (Z('x13'), A('x14')), (Z('x15'), A('x16')), (Z('x16'), A('x17')), (BP, A('x18')), (Z('x18'), A('x20')), (GR, A('x21')), (Z('x19'), A('x22')), (Z('x24'), END)]
# ------------------------------------------------------------ he is fine
K.at(OP + .45, on=1, arms=(8, 8), look=(0, 0))
for p in (P, B, U, C, D, M, F):
    p.at(OP + .25, look='BRAYDEN').at(OP + .85, emo='shock' if p not in (C, P) else 'blank' if p is C else 'happy')
say('x12', "Can I go *home now? I have a *dog.", 'BRAYDEN')
K.at(Z('x12', .3), look=(-.03, -.06), emo='sus')
WO.at(0, look=(0, .03)), MN.at(0, look=(0, .03))
WO.at(GA + .3, emo='sus'), MN.at(GA + .45, emo='sus').at(GA + 1.0, look='WOMAN')
say('x09', "<look=(0,.03) R>When's he gonna *die?", 'WOMAN')
WO.at(Z('x09', .2), arms='D')
K.at(A('x10', -.3), look=(0, -.04), emo='blank')
say('x10', "I'm *not.", 'BRAYDEN')
K.blinks.append((Z('x10', .35), .16))
say('x11', "<look=(0,.03) emo=mad S>I sent *forty *dollars!", 'MAN')
MN.at(Z('x11', .2), arms='D')
WO.at(Z('x11', .1), look='MAN', emo='mad')
M.at(A('x13', -.3), look=(0, 0), emo='sad')
D.at(A('x13', -.2), look='MOM', emo='blank'), F.at(A('x13', -.1), look='MOM', emo='innocent')
say('x13', "<L>He's being *brave.", 'MOM')
M.at(Z('x13', .3), arms='D')
F.at(Z('x13', .1), look=(0, 0), emo='sad')
K.at(A('x13', .2), look='MOM', emo='sus')
P.at(Z('x13', .1), look='BRAYDEN', emo='worried')
say('x14', "*Brayden? *Buddy? <emo=innocent>Did you get to play the *game?", 'PEPE')
K.at(A('x14', .3), look='PEPE', emo='calm')
for p in (B, U, C):
    p.at(A('x14', .6), look='BRAYDEN', emo='innocent' if p is not C else 'blank')
say('x15', "Yeah, I got it last *night.", 'BRAYDEN')
say('x16', "*And?", 'PEPE')
K.at(Z('x16', .1), look=(0, .06)).at(Z('x16', .5), look='PEPE')
say('x17', "Dude, it's really *good.", 'BRAYDEN')
K.at(Z('x17', .1), mouth='smile').at(BP + .3, mouth=None)
P.at(EY + .25, emo='sad', cry=1).at(EY + 1.0, emo='happy').at(BP + .4, cry=0)
U.at(EY + .3, emo='happy', mouth='smile').at(BP + .3, mouth=None), B.at(EY + .4, emo='proud')
# the long beep
for p in (P, B, U, C):
    p.at(BP + .20, look=UP_, emo='sus').at(BP + 1.3, look='BRAYDEN', emo='shock' if p is not C else 'blank')
for p in (D, M, F):
    p.at(BP + .30, look=UP_, emo='sus').at(BP + 1.45, look='BRAYDEN', emo='shock')
K.at(BP + .25, look=(-.05, .04), emo='sus').at(BP + 2.0, look='PEPE', emo='calm').at(BP + 2.6, look=(0, -.06), emo='sus')
WO.at(BP + .2, emo='happy', look=(0, .03)), MN.at(BP + .3, emo='happy', look=(0, .03))
say('x18', "<S>Is that *him?", 'WOMAN')
WO.at(Z('x18', .2), arms='D')
K.at(A('x18'), look=(0, 0), emo='blank')
say('x20', "No. <emo=sad>That's *Grandma's.", 'BRAYDEN')
K.at(Z('x20', .1), look=(.08, .03))
for p in all_:
    CAST[p].at(Z('x20', .1), emo='blank', look='BRAYDEN')
# she was right the whole time
G.at(BP - .1, on=1, look=(0, .05), emo='calm', mouth='smile', tilt=-7)
G.blinks.append((BP - .1, 60))
for p, i in ((P, 'x21'), (B, 'x21b'), (U, 'x21c'), (M, 'x21d'), (D, 'x21e')):
    say(i, "<S emo=happy>Oh, *thank *God!", p.name)
    p.at(PT, arms=(75, 168, 0, 75, 168, 0), emo='happy', mouth='yell').hop(PT + .05 * len(i), 6, .24, .32)
F.at(PT, arms=(75, 168, 0, 75, 168, 0), emo='happy', mouth='yell').hop(PT + .1, 6, .22, .33)
C.at(PT + .2, emo='blank', look=(0, 0))
K.at(PT, look=(.05, .04), emo='blank').at(PT + 1.2, look=(-.05, .04), emo='mad')
STOP = A('x19', -.05)
say('x19', "<look=(0,0) emo=sad>She *told you guys. *Twice.", 'BRAYDEN')
for n, p in enumerate((P, B, U, M, D, F)):                       # arms still in the air, then not
    p.at(STOP, mouth=None, emo='shock', look='BRAYDEN').at(W('x19', 2, .1) + .08 * n, arms=(40, 95, 0, 40, 95, 0)).at(W('x19', 4) + .10 * n, arms='D', emo='sad').at(Z('x19', .25) + .09 * n, look=(0, -.07))
C.at(Z('x19', .5), look=(0, -.07))
K.at(Z('x19', .5), look=(0, -.05))
# somebody has come about the estate
T.at(CK - .05, on=1, look=(0, 0))
T.blinks.append((A('x22', -.35), .15))
for p in all_:
    CAST[p].at(A('x22', .3), look=(0, 0) if p != 'DOCTOR' else (-.03, 0))
say('x22', "Pretend I'm not *here. <blink=.2>Did she have an *Apple Watch?", 'COOK')
say('x23', "<emo=sus>*No. <emo=worried>Would that have *saved her?", 'DOCTOR')
say('x24', "No. But she'd still be *paying for it.", 'COOK')
finish()

DM, MEM = (3.0, .0, 7.4), (-3.3, -.30, 7.6)
shot(0, 'hall', (0, .0, 15.8), backs=1, only=two + ('DIANE',))
shot(A('x01', -.15), 'hall', (-.2, -.75, 7.2), only=('DIANE', 'DOCTOR', 'MOM'), place=dict(DIANE=dict(x=-.9), DOCTOR=dict(x=2.3)))
shot(AR - .12, 'hall', (-.6, .40, 14.6), only=all_)
shot(A('x03', -.15), 'hall', DM, only=two)
shot(A('x04', -.12), 'hall', (-2.6, -.35, 5.4), only=('PEPE', 'BONK'))
shot(A('x06', -.28), 'hall', DM, only=two)
shot(A('x07', -.12), 'hall', (-4.9, -.40, 4.8), only=('APU', 'CHILL', 'BONK'))
shot(Z('x07', .10), 'hall', (2.1, .10, 5.4), only=two)
shot(OP, 'hall', (0, .15, 9.0), only=all_ + ('BRAYDEN',))
shot(GA + .05, 'crowd', (0, -.2, 13.4), only=())
shot(A('x09', -.20), 'crowd', (.1, -1.75, 7.0), only=('WOMAN', 'MAN'), pair=1)
shot(A('x10', -.35), 'hall', (0, .45, 5.0), only=('BRAYDEN',))
shot(A('x11', -.15), 'crowd', (.1, -1.75, 7.0), only=('WOMAN', 'MAN'), pair=1)
shot(A('x13', -.30), 'hall', (4.1, .0, 6.6), only=two)
shot(A('x14', -.35), 'hall', (-.9, .0, 6.6), only=('BRAYDEN', 'PEPE'))
shot(A('x16', -.45), 'hall', (-1.85, -.40, 4.8), only=four)
shot(A('x17', -.35), 'hall', (0, .45, 5.0), only=('BRAYDEN',))
shot(EY + .10, 'hall', MEM, only=four)
shot(BP + .10, 'ward', (8.05, 1.05, 3.2), only=())
shot(BP + 1.15, 'hall', (0, .40, 14.6), only=all_ + ('BRAYDEN',))
shot(A('x18', -.25), 'crowd', (.1, -1.75, 7.0), only=('WOMAN', 'MAN'), pair=1)
shot(A('x20', -.35), 'hall', (0, .45, 5.0), only=('BRAYDEN',))
shot(GR + .35, 'ward', (GR + .35, (6.7, .10, 7.0)), (A('x21'), (6.55, .02, 5.6)), only=('GRANDMA',))
shot(A('x21', -.05), 'hall', (0, .40, 14.6), only=all_ + ('BRAYDEN',))
shot(PT + .35, 'crowd', (0, .0, 14.4), only=())
shot(PT + 1.5, 'hall', (0, .0, 15.8), only=all_ + ('BRAYDEN',), backs=1)
shot(STOP, 'hall', (0, .15, 9.0), only=all_ + ('BRAYDEN',))
shot(Z('x19', .35), 'hall', (-.6, .40, 14.6), only=all_ + ('BRAYDEN',))
shot(CK + 1.25, 'rev', (0, .15, 7.0), only=('COOK',))
shot(A('x23', -.12), 'hall', DM, only=two)
shot(A('x24', -.12), 'rev', (0, .35, 5.6), only=('COOK',))
shot(E + .10, 'hall', (0, .15, 9.0), only=all_ + ('BRAYDEN',))
SHAKE += [(A('x21'), .05)]
