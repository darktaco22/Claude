"""Scene 8, the door of Room 204: as long as nobody looks, he is both."""
from show import *
from ward import BED, ROOM
TH, CARD, CR, OP, HID, EY, BP, GR, PT, CK, E = (BZ[k] for k in ('doctor thinks', 'card', 'crowd', 'it opens', 'hidden', 'eyes', 'beep', 'grandma', 'party', 'cook', 'end'))
Y = -2.75
C = CAST['CHILL'] = Puppet('CHILL', -3.75, Y - .1, emo='blank')
U = CAST['APU'] = Puppet('APU', -1.95, Y, emo='worried')
P = CAST['PEPE'] = Puppet('PEPE', 0, Y - .1, emo='mad')
B = CAST['BONK'] = Puppet('BONK', 1.9, Y, emo='mad')
D = CAST['DOCTOR'] = Puppet('DOCTOR', 4.35, -3.2, k=.95, emo='calm')
M = CAST['MOM'] = Puppet('MOM', 6.3, -3.1, k=.95, emo='worried')
K = CAST['BRAYDEN'] = Puppet('BRAY', 0, -1.15, k=.80, on=0, emo='innocent')
R = CAST['DIANE'] = Puppet('DIANE', .2, -4.6, k=1.15, on=0, emo='calm')
G = CAST['GRANDMA'] = Puppet('GRANDMA', 6.0, -3.85, on=0, emo='calm', arms=(20, 20))
G.zy = -2.8
AP = CAST['COOK'] = Puppet('COOK', 1.0, -3.2, k=1.0, on=0, emo='calm')
T = CAST['TERNUS'] = Puppet('TERNUS', -.6, -2.55, k=.74, on=0, emo='happy')
DD = CAST['DAD'] = Puppet('DUMMYDAD', 2.6, -2.55, k=.78, name='DAD', on=0, emo='happy')
T.zy = DD.zy = -3.3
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
    o = [flat('corridor', FULL, door=int(OP + .55 <= t < CK), party=party)]
    k = q.pop('BRAYDEN', None)
    dn = q.pop('DIANE', None)
    if k:
        o += lay('BRAY', k)
    o += stack(q)
    if s.get('backs'):
        o += [at('mob', (-9.2, -6.2, 9.2, 3.5), 0, 0, ppu=230, pose=3 + twos(t) if t >= PT else twos(t, 2, 2))]
    if dn:
        o += lay('DIANE', dn)
    return o + (flakes(t, PT) if t >= PT else [])


def crowd(t, q, s):
    n = 2 if HID - 1.4 <= t < EY + .1 else 3 + twos(t) if t >= GR else twos(t, 2, 2)
    return [flat('hall_rev', FULL), at('mob', (-9.2, -5.4, 9.2, 4.6), 0, 0, ppu=230, pose=n, front=1)] + stack(q) + (flakes(t, PT) if t >= PT else [])


def rev(t, q, s):
    return [flat('hall_rev', FULL)] + stack(q)


def card(t, q, s):
    return [flat('card', (-8.4, -4.9, 8.4, 4.9), text='TWO WEEKS LATER', c='3a8a9a', c2='c8412e')]


def ward(t, q, s):
    e = (7.27, .52, 8.83, 1.62)
    n = int(t * 8) % 8
    return [flat('ward', ROOM), ('part', plate('ecg', e, 300, n=n % 2, flat=1), e, [[1, 0, 0], [0, 1, 0]])] + stack(q, [(-2.70, [at('bed_b', BED, 1.6, -2.75, .9), at('bed_b', BED, 6.0, -2.75, .9)]), (-2.85, [at('bed_f', BED, 1.6, -2.75, .9), at('bed_f', BED, 6.0, -2.75, .9, c='c89ab8', n=1)])])


SETS.update(hall=hall, crowd=crowd, rev=rev, card=card, ward=ward)

# ------------------------------------------------------------ nobody goes in
for p, a in ((P, 'S'), (U, (92, 92)), (B, 'S'), (C, 'D')):
    p.at(0, arms=a, look='DOCTOR')
D.at(0, look='PEPE')
M.at(0, look='PEPE')
say('h01', "I <a=40,8>*just need to see if he's *alive.", 'DOCTOR')
D.at(Z('h01', .3), arms='D')
say('h02', "He *is! <S hop>And he's *dead! <U hop wig=.4>He's *both! <P emo=furious>And if *you open that *door, <hop>*that's on *you!", 'PEPE')
P.at(Z('h02', .3), arms='S', emo='mad')
D.at(W('h02', 4), emo='sus').at(W('h02', 7), emo='worried').at(Z('h02', .2), emo='sus')
say('h03', "<S hop emo=sad>That's my *son in there!", 'MOM')
M.at(Z('h03', .3), arms='D')
P.at(Z('h03'), look='MOM')
say('h04', "<P hop>*Lady, <S emo=furious hop>do you *want to <U hop wig=.4>*kill him?!", 'BONK')
B.at(Z('h04', .3), arms='S', emo='mad')
M.at(Z('h04', .05), emo='shock')
QUIET += [(Z('h04'), CARD), (Z('h05'), A('h06')), (HID, A('h09')), (Z('h10'), A('h11')), (Z('h11'), A('h12')), (Z('h12'), A('h13')), (BP, A('h14')), (Z('h17'), A('h18')), (CK, A('h19')), (Z('h20'), A('h21'))]
D.at(Z('h04', .2), look=(.0, .07), emo='sus').at(TH + .55, look=(-.06, .05)).at(TH + .95, look='PEPE', emo='worried')
M.at(TH + .3, look='DOCTOR')
D.blinks.append((TH + .40, .18))
D.at(TH + 1.05, nod=-.05).at(TH + 1.25, nod=0)

# ------------------------------------------------------------ two weeks later
c = CR - .01
for p, x in ((C, -4.2), (U, -2.45), (P, 1.95), (B, 4.1)):
    p.at(c, beard=1, x=x, y=Y - .05 * (p in (P, C)), arms='D', look=None, emo=dict(CHILL='blank', APU='happy', PEPE='worried', BONK='proud')[p.who])
P.at(CR, look=(-.07, .03))
B.at(CR, arms=(40, 96), hold=(1, 'shirts', 0, 1.0), look=(.05, -.03), emo='happy')
for i in range(5):
    B.at(CR + .4 + i * .45, arms=(40, 104 if i % 2 else 88))
D.at(c, x=6.0, y=-3.0, look=(-.07, .02), emo='worried')
M.at(c, x=-6.2, y=-3.0, look=(.07, .02), emo='worried')
R.at(CR, on=1, hold=(-1, 'mic', 0, 1.0), arms=(112, 8), look=(0, 0))
say('h05', "It's day <a=112,40>*fourteen, <a=112,8>and *still, nobody knows a <emo=mad a=112,46>*goddamn *thing.", 'DIANE')
R.at(Z('h05', .1), arms=(150, 8), emo='calm', look=(0, 0))
R.at(A('h06', -.1), on=0)
U.at(A('h06', -.6), look=(0, .03), emo='innocent')
say('h06', "I think he's doing <S emo=happy>*great.", 'APU')
U.at(Z('h06', .3), arms='D', mouth='smile').at(OP + .55, mouth=None)
# the door opens
K.at(OP + .55, on=1, arms=(8, 8), look=(0, .03), hold=(1, 'pudding', 0, .9))
U.at(OP + .3, look=(.05, .04), emo='sus')
P.at(OP + .3, look=(-.05, .04), emo='sus').at(OP + .75, emo='shock')
B.at(OP + .75, emo='shock', look=(-.06, .04), hold=None, arms='D')
U.at(OP + .75, emo='shock')
M.at(OP + .75, emo='shock')
D.at(OP + .75, emo='shock')
C.at(OP + 1.0, look=(.06, .04))
say('h07', "Can I go *home now?", 'BRAYDEN')
K.at(Z('h07', .2), emo='sus', look=(-.05, .02))
for p, t, l in ((P, 'h08', "<cover> *Don't *look at *him!"), (B, 'h08b', "*Don't *look at *him!"), (U, 'h08c', "*Don't *look at *him!"), (M, 'h08d', "*Don't *look at *him!"), (D, 'h08e', "*Don't *look at *him!")):
    say(t, l.replace('<cover> ', ''), p.name)
    p.at(A(t, -.10), cover=1, emo='worried', look=(0, 0)).hop(A(t, -.10), 2, .22)
C.at(A('h08', .9), cover=1)
K.at(Z('h08', .1), look=(.05, .02)).at(HID + .8, look=(0, -.02), emo='blank')
K.blinks.append((HID + .7, .2))
say('h09', "*Brayden? *Buddy? <emo=innocent>Did you get to play the *game?", 'PEPE')
K.at(W('h09', 1), look='PEPE')
say('h10', "*Yeah. It came out on *Friday.", 'BRAYDEN')
say('h11', "*And?", 'PEPE')
U.at(Z('h10', .3), emo='happy')
K.at(Z('h11', .15), look=(0, .06), emo='sus').at(Z('h11', .75), look=(0, 0), emo='blank')
say('h12', "It's *kinda <a=8,30>*shit.", 'BRAYDEN')
K.at(Z('h12', .3), arms=(8, 8))
# everybody looks
for i, p in enumerate((P, B, U, C)):
    p.at(EY + .62 + i * .10, cover=0, emo='shock' if p is not C else 'sus', arms='D', look='BRAYDEN')
say('h13', "<S hop emo=shock>*What?!", 'PEPE')
say('h13b', "<S hop emo=shock>*What?!", 'BONK')
say('h13c', "<S hop emo=shock>*What?!", 'APU')
say('h13d', "<R emo=mad>*What?!", 'CHILL')
for p in (P, B, U, C):
    p.at(Z('h13', .5), arms='D')
K.at(A('h13', .1), emo='shock', look=(0, 0))
for p in (M, D):
    p.at(BP + 1.2, cover=0, emo='shock', arms='D', look='BRAYDEN')
# the long beep
for p in (P, B, U, C):
    p.at(BP + .15, look=(0, .05), emo='sus').at(BP + 1.1, look='BRAYDEN', emo='shock')
P.at(BP + 2.7, emo='shock')
for p in (B, C):
    p.at(BP + 3.2, look='PEPE')
P.at(BP + 3.6, look='APU')
K.at(BP + .3, look=(-.05, .04), emo='innocent').at(BP + 1.6, look=(.05, .0))
say('h14', "You <a=8,58>*looked.", 'APU')
U.at(Z('h14', .2), arms='D', look='PEPE')
P.at(Z('h14', .05), look='APU', emo='furious')
say('h15', "<P hop emo=furious>*You *looked!", 'PEPE')
P.at(Z('h15', .1), arms='O').at(A('h16'), look='BONK')
say('h16', "<S hop emo=sad>He *hurt my *feelings!", 'BONK')
B.at(Z('h16', .3), arms='W', cry=1).at(PT, cry=0)
K.at(A('h17', -.35), look=(.05, .02), emo='calm')
say('h17', "That's <a=40,8>*Grandma's.", 'BRAYDEN')
K.at(Z('h17', .3), arms=(8, 8))
for p in (P, B, U, C, M, D):
    p.at(Z('h17', .1), emo='blank', look='BRAYDEN')
G.at(BP - .1, on=1, look=(0, .05), emo='calm')
G.blinks.append((BP - .1, 60))
G.at(GR, tilt=-9, mouth='smile')
say('h18', "<U hop emo=happy>*Oh, *thank *God!", 'PEPE')
say('h18b', "<U hop emo=happy>*Oh, *thank *God!", 'BONK')
say('h18c', "<U hop emo=happy>*Oh, *thank *God!", 'APU')
say('h18d', "<U hop emo=happy>*Oh, *thank *God!", 'MOM')
say('h18e', "<U hop emo=happy>*Oh, *thank *God!", 'DOCTOR')
for i, p in enumerate((P, B, U, M, D)):
    p.at(PT, arms=(130, 130), emo='happy', mouth='yell').hop(PT + i * .06, 11, .30, .28)
    p.at(CK, mouth=None, arms='D', emo='shock', look=(0, 0))
C.at(PT + .2, emo='blank', look=(0, 0), arms='R').at(PT + 1.4, arms='D')
K.at(PT, look=(.05, .04), emo='worried').at(PT + 1.0, look=(-.05, .04))
# Apple has come about the funeral
for p in (AP, T, DD):
    p.at(CK - .05, on=1)
AP.at(CK, arms=(62, 62), look=(0, -.02))
T.at(CK, look=(0, 0), mouth='smile').at(A('h19', -.05), tilt=0)
DD.at(CK, look=(0, 0), mouth='smile', arms=(8, 8)).at(A('h19'), mouth=None)
say('h19', "<U hop emo=happy wig=.5>I *love it at *Apple!", 'DAD')
DD.at(Z('h19', .3), emo='blank', tilt=-11, nod=-.1, arms=(2, 2), look=(0, -.03))
AP.at(A('h19'), mouth='small')
for i in range(3):
    AP.at(A('h19', .2 + i * .3), mouth=None).at(A('h19', .33 + i * .3), mouth='small')
AP.at(Z('h19'), mouth=None)
AP.blinks.append((Z('h19', .7), .22))
P.at(Z('h19', .3), emo='worried')
M.at(CK + .4, emo='shock').at(Z('h19', .3), emo='sad')
say('h20', "*So. <blink=.2>About the *funeral.", 'COOK')
AP.at(Z('h20', .2), mouth='smirk')
say('h21', "<U hop emo=happy>*Thirty *percent!", 'TERNUS')
AP.at(A('h21'), mouth='small').at(A('h21', .3), mouth=None).at(A('h21', .5), mouth='small').at(Z('h21', .05), mouth='smirk')
T.at(Z('h21', .2), mouth='smile', arms='O')
finish()

shot(0, 'hall', (0, (.6, -.2, 15.2)), (1.5, (.8, -.4, 14.0)))
shot(A('h01', -.10), 'hall', (3.6, -.7, 8.2), only=two + ('BONK',))
shot(A('h02', -.20), 'hall', (A('h02'), (0, -1.0, 6.2)), (Z('h02'), (0, -1.1, 4.8)), only=four)
shot(W('h02', 8, -.05), 'hall', (2.4, -.6, 9.6), only=('PEPE', 'BONK') + two)
shot(A('h03', -.15), 'hall', (6.1, -.1, 5.2), only=two)
shot(A('h04', -.20), 'hall', (1.9, -1.1, 4.8), only=four)
shot(TH + .10, 'hall', (TH + .10, (4.35, .1, 4.8)), (CARD, (4.35, .15, 4.0)), only=two)
shot(CARD, 'card', (CARD, (0, 0, 14.2)), (CR, (0, 0, 13.0)))
shot(CR, 'hall', (CR, (0, -.6, 16.6)), (CR + 1.7, (0, -.5, 15.2)), backs=1, only=all_)
shot(CR + 1.75, 'hall', (3.9, -1.15, 5.8), only=('PEPE', 'BONK'))
shot(A('h05', -.35), 'hall', (.35, -.75, 7.8), only=('DIANE', 'APU', 'PEPE', 'CHILL', 'BONK'), place=dict(DIANE=dict(x=-.05), PEPE=dict(x=2.35), BONK=dict(x=4.5)))
shot(W('h05', 5, -.05), 'hall', (.05, -.85, 5.2), only=('DIANE', 'APU', 'PEPE'), place=dict(DIANE=dict(x=-.05), PEPE=dict(x=2.45)))
shot(A('h06', -.55), 'hall', (-2.45, -1.1, 5.0), only=four)
shot(OP, 'hall', (OP, (0, -.1, 8.4)), (OP + 1.6, (0, -.3, 6.6)), only=('BRAYDEN', 'APU', 'PEPE'))
shot(OP + 1.40, 'crowd', (0, -.3, 14.6), only=())
shot(A('h07', -.15), 'hall', (0, -.05, 5.0), only=('BRAYDEN',))
shot(A('h08', -.25), 'hall', (0, -.35, 15.4), only=all_ + ('BRAYDEN',))
shot(HID - .15, 'crowd', (HID - .1, (0, -.3, 13.2)), (HID + 1.3, (0, -.2, 11.2)), only=())
shot(A('h09', -.25), 'hall', (.9, -.9, 7.0), only=('BRAYDEN', 'PEPE'))
shot(A('h10', -.15), 'hall', (0, -.1, 4.6), only=('BRAYDEN',))
shot(A('h11', -.65), 'hall', (1.95, -1.15, 4.8), only=four)
shot(Z('h11', .10), 'hall', (Z('h11'), (0, -.1, 4.6)), (Z('h12'), (0, .0, 3.4)), only=('BRAYDEN',))
shot(EY + .42, 'hall', (-.1, -.85, 11.2), only=four + ('BRAYDEN',))
shot(BP + .1, 'ward', (BP + .1, (8.05, 1.05, 2.9)), (BP + 1.05, (8.05, 1.07, 2.3)), only=())
shot(BP + 1.1, 'hall', (BP + 1.1, (1.95, -1.1, 5.4)), (BP + 2.2, (1.95, -1.05, 4.0)), only=four)
shot(BP + 2.25, 'hall', (0, -.1, 4.6), only=('BRAYDEN',))
shot(BP + 3.0, 'hall', (0, -.7, 14.0), only=all_ + ('BRAYDEN',))
shot(A('h14', -.25), 'hall', (-2.45, -1.1, 5.0), only=four)
shot(A('h15', -.15), 'hall', (1.95, -1.05, 4.8), only=four)
shot(A('h16', -.10), 'hall', (4.0, -1.15, 5.0), only=four)
shot(A('h17', -.40), 'hall', (0, -.05, 4.8), only=('BRAYDEN',))
shot(GR, 'ward', (GR, (6.6, -.5, 7.2)), (GR + 2.1, (6.3, -.8, 5.4)), only=('GRANDMA',))
shot(A('h18', -.05), 'hall', (0, -.3, 15.0), only=all_ + ('BRAYDEN',))
shot(PT, 'crowd', (0, .0, 14.4), only=())
shot(PT + 1.0, 'hall', (0, -.5, 16.0), only=all_ + ('BRAYDEN',), backs=1)
shot(PT + 2.1, 'hall', (-.6, -.7, 9.0), only=('BRAYDEN', 'APU', 'CHILL', 'PEPE'))
shot(CK, 'rev', (CK, (1.0, -.4, 12.0)), (A('h19', -.1), (1.0, -.2, 9.6)), only=('COOK', 'TERNUS', 'DAD'))
shot(A('h19', -.05), 'rev', (2.4, .0, 5.0), only=('COOK', 'TERNUS', 'DAD'))
shot(Z('h19', .12), 'hall', (-1.1, -.55, 12.4), only=all_)
shot(A('h20', -.45), 'rev', (A('h20', -.4), (1.0, .4, 5.4)), (Z('h20'), (1.0, .55, 3.8)), only=('COOK', 'TERNUS', 'DAD'))
shot(Z('h20', .15), 'hall', (1.95, -1.1, 5.0), only=four)
shot(A('h21', -.15), 'rev', (.6, -.1, 7.6), only=('COOK', 'TERNUS', 'DAD'))
shot(E + .45, 'hall', (E + .45, (0, -.6, 13.4)), (END, (0, -.5, 14.4)), only=all_)
SHAKE += [(A('h08'), .06), (A('h13'), .07), (A('h18'), .06), (A('h02'), .04)]
