"""Scene 8, the door of Room 204: as long as nobody looks, he is both. He is fine."""
from show import *
from ward import GX, DOWN, patient, room
CARD, CR, OP, HID, EY, BP, GR, PT, CK, E = (BZ[k] for k in ('card', 'crowd', 'opens', 'hidden', 'eyes', 'beep', 'grandma', 'party', 'cook', 'end'))
Y = -1.75
C = CAST['CHILL'] = Puppet('CHILL', -3.7, Y, k=.78, emo='blank')
U = CAST['APU'] = Puppet('APU', -1.85, Y - .05, k=.78, emo='worried')
P = CAST['PEPE'] = Puppet('PEPE', 0, Y, k=.78, emo='mad')
B = CAST['BONK'] = Puppet('BONK', 1.75, Y - .05, k=.78, emo='calm')
D = CAST['DOCTOR'] = Puppet('DOCTOR', 4.0, Y, k=.78, emo='calm')
M = CAST['MOM'] = Puppet('MOM', 5.75, Y, k=.78, emo='worried')
K = CAST['BRAYDEN'] = Puppet('BRAYDEN', 0, -1.02, k=.70, on=0, emo='calm')
R = CAST['DIANE'] = Puppet('DIANE', -.2, -4.5, k=1.12, on=0, emo='calm')
G = CAST['GRANDMA'] = patient(Puppet('GRANDMA', GX, DOWN, k=.78, on=0, emo='calm', arms=(20, 20)))
T = CAST['COOK'] = Puppet('COOK', 0, -1.55, k=.82, on=0, emo='calm', hold=(-1, 'box', 0, .95), arms=(26, -64, 0, 26, -64, 0))
FULL = (-8.6, -5.4, 8.6, 5.0)
four, two = ('CHILL', 'APU', 'PEPE', 'BONK'), ('DOCTOR', 'MOM')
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
    party = int(t >= CR)
    o = [flat('corridor', FULL, door=int(t >= OP + .45), party=party)]
    k, dn = q.pop('BRAYDEN', None), q.pop('DIANE', None)
    f = q.pop(s['front'], None) if s['front'] else None
    if k:
        o += lay('BRAYDEN', k)
    o += stack(q)
    if s.get('backs'):
        o += [at('mob', (-9.2, -6.2, 9.2, 3.5), 0, 0, ppu=230, pose=3 + twos(t) if t >= PT else 0)]
    if dn:
        o += lay('DIANE', dn)
    if f:
        o += lay(CAST[s['front']].who, f)
    return o + (flakes(t, PT) if t >= PT else [])


def crowd(t, q, s):
    n = 2 if t < EY + .1 else 3 + twos(t)
    return [flat('hall_rev', FULL), at('mob', (-9.2, -5.4, 9.2, 4.6), 0, 0, ppu=230, pose=n, front=1)] + (flakes(t, PT) if t >= PT else [])


def rev(t, q, s):
    return [flat('hall_rev', FULL)] + stack(q)


def card(t, q, s):
    return [flat('card', (-8.4, -4.9, 8.4, 4.9), text='TWO WEEKS LATER', c='3a8a9a', c2='c8412e')]


def ward(t, q, s):
    return room(t, q, bare=1, flat_=1, batt=1)


SETS.update(hall=hall, crowd=crowd, rev=rev, card=card, ward=ward)
# ------------------------------------------------------------ nobody goes in
for p in (P, U, B, C):
    p.at(0, look='DOCTOR')
P.at(0, arms=(54, 60))
D.at(0, look='PEPE'), M.at(0, look='PEPE')
say('x01', "I just need to *see if he's <R>*alive.", 'DOCTOR')
D.at(Z('x01', .2), arms='D')
say('x02', "He *is. And he's also *dead. <R>And if you open that *door, <P>you're the one who *picked.", 'PEPE')
P.at(Z('x02', .3), arms='D')
D.at(W('x02', 5), emo='sus')
say('x03', "That's not how *medicine works.", 'DOCTOR')
say('x04', "It's *quantum.", 'PEPE')
D.at(Z('x04', .1), emo='blank', look=(0, .06)).at(Z('x04', .6), look='PEPE', emo='innocent')
D.blinks.append((Z('x04', .4), .16))
QUIET += [(Z('x04'), A('x05')), (Z('x07'), A('x08')), (HID, A('x14')), (Z('x15'), A('x16')), (Z('x16'), A('x17')), (BP, A('x18')), (Z('x20'), A('x21')), (CK, A('x22')), (Z('x24'), END)]
say('x05', "*Oh. Right. *Quantum.", 'DOCTOR')
say('x06', "<L>Can I see my *son, please?", 'MOM')
M.at(Z('x06', .2), arms='D')
B.at(A('x07', -.2), look='MOM')
say('x07', "<R>*Lady, do you wanna *kill him?", 'BONK')
B.at(Z('x07', .3), arms='D')
M.at(Z('x07', .05), emo='shock', look='BONK').at(Z('x07', .5), emo='sad')
say('x08', "*No.", 'MOM')
say('x09', "Okay, *then.", 'BONK')
# ------------------------------------------------------------ two weeks later
c = CR - .01
for p, x in ((C, -3.3), (U, -1.85), (P, 1.85), (B, 3.4)):
    p.at(c, beard=1, x=x, arms='D', look=None, emo=dict(CHILL='blank', APU='happy', PEPE='worried', BONK='happy')[p.who])
P.at(CR, look=(-.07, .03))
B.at(CR, arms=(40, 96), hold=(1, 'shirts', 0, 1.0), look=(.05, -.03))
D.at(c, x=5.6, look=(-.07, .02), emo='worried')
M.at(c, x=-5.2, look=(.07, .02), emo='worried')
R.at(CR, on=1, hold=(-1, 'mic', 0, 1.0), arms=(46, 142, 0, 8, 8, 0), look=(0, 0))
say('x10', "It's day *fourteen outside Room two oh four, and still, nobody knows a <emo=mad>*goddamn thing.", 'DIANE')
R.at(Z('x10', .35), on=0)
say('x11', "<look=(0,0)>I think he's doing *great.", 'APU')
U.at(Z('x11', .1), mouth='smile').at(OP + .5, mouth=None)
# the door opens: he is fine
K.at(OP + .45, on=1, arms=(8, 8), look=(0, 0))
U.at(OP + .3, look=(.05, .04), emo='sus').at(OP + .8, emo='shock')
P.at(OP + .3, look=(-.05, .04), emo='sus').at(OP + .8, emo='shock')
B.at(OP + .8, emo='shock', look=(-.06, .04), hold=None, arms='D')
M.at(OP + .8, emo='shock'), D.at(OP + .8, emo='shock')
C.at(OP + 1.0, look=(.06, .04))
say('x12', "Can I go *home now? I have a *dog.", 'BRAYDEN')
for p, i in ((P, 'x13'), (B, 'x13b'), (U, 'x13c'), (M, 'x13d'), (D, 'x13e')):
    say(i, "*Don't *look at *him!", p.name)
    p.at(A(i, -.10), cover=1, emo='worried', look=(0, 0)).hop(A(i, -.10), 1, .18)
C.at(A('x13', .8), cover=1)
K.at(A('x13', .15), emo='sus', look=(-.05, .02)).at(Z('x13', .3), look=(.05, .02)).at(HID + .8, look=(0, 0), emo='blank')
K.blinks.append((HID + 1.1, .18))
say('x14', "*Brayden? *Buddy? <emo=innocent>Did you get to play the *game?", 'PEPE')
K.at(A('x14', .3), look='PEPE', emo='calm')
say('x15', "Yeah, I've had it since *Friday.", 'BRAYDEN')
say('x16', "*And?", 'PEPE')
K.at(Z('x16', .1), look=(0, .06)).at(Z('x16', .5), look='PEPE')
say('x17', "Dude, it's really *good.", 'BRAYDEN')
K.at(Z('x17', .1), mouth='smile').at(BP + .3, mouth=None)
# they have to look
for i, p in enumerate((P, U, B, C)):
    p.at(EY + .45 + i * .12, cover=0, emo='happy' if p is not C else 'calm', arms='D', look='BRAYDEN')
P.at(EY + .45, emo='sad', cry=1).at(EY + 1.2, emo='happy').at(BP + .4, cry=0)
# the long beep
for p in (P, B, U, C):
    p.at(BP + .20, look=(0, .05), emo='sus').at(BP + 1.0, look='BRAYDEN', emo='shock')
K.at(BP + .25, look=(-.05, .04), emo='sus').at(BP + 1.5, look='APU', emo='calm')
P.at(BP + 2.2, look='APU')
U.at(BP + 2.4, look='PEPE', emo='worried')
say('x18', "You *looked.", 'APU')
say('x19', "<emo=mad P>*You looked.", 'PEPE')
P.at(Z('x19', .2), arms='D')
K.at(A('x20', -.35), look=(.06, .03))
say('x20', "That's *Grandma's.", 'BRAYDEN')
for p in (P, B, U, C, M, D):
    p.at(Z('x20', .1), emo='blank', look='BRAYDEN', cover=0, arms='D')
G.at(BP - .1, on=1, look=(0, .05), emo='calm', mouth='smile', tilt=-7)
G.blinks.append((BP - .1, 60))
for p, i in ((P, 'x21'), (B, 'x21b'), (U, 'x21c'), (M, 'x21d'), (D, 'x21e')):
    say(i, "<S emo=happy>Oh, *thank *God!", p.name)
    p.at(PT, arms=(130, 130), emo='happy', mouth='yell').hop(PT + .05 * len(i), 6, .24, .32)
    p.at(CK, mouth=None, arms='D', emo='calm', look=(0, 0))
C.at(PT + .2, emo='blank', look=(0, 0))
K.at(PT, look=(.05, .04), emo='sus').at(PT + 1.0, look=(-.05, .04))
# somebody has come about the estate
T.at(CK - .05, on=1, look=(0, 0))
T.blinks.append((CK + .8, .15))
D.at(CK + .4, look=(0, 0))
say('x22', "Pretend I'm not *here. <blink=.2>What'd she *have?", 'COOK')
say('x23', "<emo=sad>It was her *heart.", 'DOCTOR')
say('x24', "No, I mean, like, *jewelry.", 'COOK')
finish()

G4, DM = (.0, -.30, 7.6), (4.7, .0, 6.4)
shot(0, 'hall', (.9, .45, 14.4))
shot(A('x02', -.12), 'hall', (0, -.35, 5.2), only=four)
shot(A('x03', -.12), 'hall', (2.6, -.10, 8.4), only=('PEPE', 'BONK') + two)
shot(A('x06', -.12), 'hall', (5.75, .0, 5.0), only=('MOM',))
shot(A('x07', -.12), 'hall', (3.6, -.10, 7.6), only=('BONK',) + two)
shot(CARD, 'card', (0, 0, 13.4))
shot(CR, 'hall', (0, .0, 15.8), backs=1, only=all_)
shot(A('x10', -.30), 'hall', (-.2, -.75, 7.2), only=('DIANE', 'APU', 'PEPE'), place=dict(DIANE=dict(x=-.1), PEPE=dict(x=2.4), APU=dict(x=-2.6)))
shot(A('x11', -.35), 'hall', (-1.85, -.40, 5.0), only=four)
shot(OP, 'hall', (0, .15, 8.6), only=four + ('BRAYDEN',))
shot(A('x13', -.12), 'hall', (0, .40, 14.6), only=all_ + ('BRAYDEN',))
shot(HID - .10, 'crowd', (0, -.2, 13.4), only=())
shot(A('x14', -.12), 'hall', (.8, .0, 6.4), only=('BRAYDEN', 'PEPE'))
shot(A('x16', -.45), 'hall', (1.85, -.40, 4.8), only=four)
shot(A('x17', -.35), 'hall', (0, .45, 5.0), only=('BRAYDEN',))
shot(EY + .30, 'hall', (0, .10, 9.6), only=four + ('BRAYDEN',))
shot(BP + .10, 'ward', (8.05, 1.05, 3.2), only=())
shot(BP + 1.0, 'hall', (0, .10, 9.6), only=four + ('BRAYDEN',))
shot(GR, 'ward', (6.7, .10, 6.4), only=('GRANDMA',))
shot(A('x21', -.05), 'hall', (0, .40, 14.6), only=all_ + ('BRAYDEN',))
shot(PT, 'crowd', (0, .0, 14.4), only=())
shot(PT + 1.1, 'hall', (0, .0, 15.8), only=all_ + ('BRAYDEN',), backs=1)
shot(CK, 'rev', (0, .15, 7.0), only=('COOK',))
shot(A('x23', -.12), 'hall', (5.3, .0, 6.4), only=('DOCTOR',))
shot(A('x24', -.12), 'rev', (0, .35, 5.6), only=('COOK',))
shot(E + .10, 'hall', (1.0, .1, 12.2), only=four + ('DOCTOR',))
SHAKE += [(A('x13'), .06), (A('x21'), .05)]
