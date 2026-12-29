"""Scene 3, Apple: Tim Cook is a ventriloquist, John Ternus is the dummy, everything costs thirty percent."""
from show import *
OFF, HAND, MAD, WATER, E = BZ['office'], BZ['the hand'], BZ['insane'], BZ['water'], BZ['end']
C = CAST['CHILL'] = Puppet('CHILL', -5.6, -4.7, k=1.1, emo='blank')
U = CAST['APU'] = Puppet('APU', -3.2, -4.75, k=1.1, emo='happy')
P = CAST['PEPE'] = Puppet('PEPE', -.7, -4.7, k=1.1, emo='sus')
B = CAST['BONK'] = Puppet('BONK', 1.8, -4.75, k=1.1, emo='happy')
MN = CAST['MAN'] = Puppet('MAN', 4.2, -6.05, k=1.1, emo='happy')
WO = CAST['WOMAN'] = Puppet('WOMAN', 6.4, -6.05, k=1.1, emo='happy')
K = CAST['COOK'] = Puppet('COOK', -2.55, -2.45, k=.95, sit=1, emo='calm', arms=(62, 8))
T = CAST['TERNUS'] = Puppet('TERNUS', -3.95, -1.78, k=.70, emo='happy')
T.zy = -2.5


def out(t, q, s):
    return [flat('apple_out', (-8.4, -4.9, 8.4, 4.9))]


def scr(t):
    return 0 if t < HAND + .25 else 1 if t < A('c10', -.05) else 2


def wild(t):
    return 2 + twos(t) if MAD - .05 <= t else 0


def stage(t, q, s):
    o = [flat('keynote', (-8.4, -5.2, 8.4, 5.0), screen_=scr(t))] + stack(q)
    n = wild(t) if t >= MAD - .05 else 1 if HAND + .3 <= t < HAND + 1.9 else 0
    return o + [at('crowd_b', (-9.4, -7.4, 9.4, .6), 0, 0, ppu=220, pose=n)] if s.get('crowd', 1) else o


def hall(t, q, s):
    n = wild(t) if t >= MAD - .05 else 1 if HAND + .3 <= t < HAND + 1.9 else 0
    return [flat('seats', (-8.4, -5.6, 8.4, 4.0), 250, pose=n)] + stack(q)


def office(t, q, s):
    return [flat('white_office', (-14.6, -8.2, 14.6, 9.4), 190)] + stack(q, [(-3.3, [at('desk_f', (5.2, -4.0, 9.2, -.8), 0, 0)])])


SETS.update(out=out, stage=stage, hall=hall, office=office)


def through(i):
    """Whatever the dummy says, his lips give away."""
    t = A(i)
    while t < Z(i) - .1:
        K.at(t, mouth='small').at(t + .12, mouth=None)
        t += float(act.rng.uniform(.24, .55))
    K.at(Z(i), mouth=None)


def limp(t, side=1):
    T.at(t, emo='blank', tilt=11 * side, lean=4 * side, nod=-.10, arms=(2, 2), look=(0, -.03))


def alive(t, emo='happy'):
    T.at(t, emo=emo, tilt=0, lean=0, nod=0, look=(0, 0))


# ------------------------------------------------------------ the show
for p in (C, U, P, B, MN, WO):
    p.at(0, look=(-.05, .06))
say('c01', "<S hop>Good *morning! <R>I'm *John! <L>I'm the *new *CEO, <U hop>and I make *all my *own *decisions!", 'TERNUS')
through('c01')
limp(Z('c01', .35))
K.at(0, look=(0, 0)).at(A('c02', -.45), look=(-.07, .02)).at(A('c02', .1), look=(0, 0))
K.blinks.append((A('c02', -.2), .18))
say('c02', "He *really <a=62,46>does.", 'COOK')
K.at(Z('c02', .4), arms=(62, 8))
P.at(A('c03', -.5), look=(-.05, .06), emo='sus').at(A('c03', -.1), look='CHILL')
P.blinks.append((A('c03', -.75), .15))
say('c03', "Is that <R>guy's *hand up his *ass?", 'PEPE')
P.at(Z('c03', .5), arms='D', look='CHILL')
say('c04', "It's called a <L>*transition.", 'CHILL')
C.at(Z('c04', .3), arms='D', look=(-.03, .06))
P.at(Z('c04', .3), look=(-.05, .06), emo='blank')
alive(A('c05', -.3))
QUIET += [(Z('c02'), A('c03')), (Z('c17'), A('c18')), (OFF, A('c13')), (Z('c12'), MAD)]
say('c05', "<R>*Every *year, you tell us you want a <L>*thinner *iPhone. <S emo=worried>And every year, we've been too *scared to ask <W>*how thin. <D emo=proud>Well, *this <RH>year, <hop>we *asked.", 'TERNUS')
through('c05')
T.at(HAND + .10, arms=(8, 138), emo='proud')
U.at(HAND + .3, emo='shock', mouth='o')
B.at(HAND + .3, emo='shock', mouth='o')
MN.at(HAND + .3, emo='shock', mouth='oh', arms=(100, 100)).at(HAND + 1.8, emo='happy', mouth='smile')
WO.at(HAND + .3, emo='shock', mouth='oh').at(HAND + 1.8, emo='happy', mouth='smile')
P.at(HAND + .7, emo='sus').at(HAND + 1.2, look=(-.03, .08))
say('c06', "We took out the *camera. We took out the *battery. <emo=sad a=30,138>And then we were *brave, <emo=proud>and we <a=100,138 hop>took out the *phone.", 'TERNUS')
through('c06')
T.at(Z('c06', .3), arms=(8, 138))
MN.at(A('c07', -.6), emo='sad', cry=1, arms='W')
MN.shudder(A('c07', -.5), Z('c07', .8), .03)
say('c07', "It's <wig=.5 S>*so *light!", 'MAN')
P.at(A('c08', -.25), emo='shock').at(A('c08', -.02), emo='furious', look='MAN')
U.at(A('c08'), mouth=None, emo='happy')
B.at(A('c08'), mouth=None, emo='happy')
say('c08', "There's <S hop>*nothing *there! <U hop wig=.5 look=(.02,-.04)>You *guys! <P look=(-.05,.06)>That's *just his <hop>*hand!", 'PEPE')
P.at(Z('c08', .3), arms='O', emo='mad')
say('c09', "<a=8,140 hop>How *much *is it?!", 'WOMAN')
say('c10', "<U hop emo=happy>*Two *thousand *dollars!", 'TERNUS')
through('c10')
T.at(Z('c10', .2), arms=(8, 138))
MN.at(A('c11', -.4), emo='innocent', arms='D')
P.at(A('c11', -.3), look='MAN', emo='blank')
say('c11', "Does it <R>come with a *charger?", 'MAN')
MN.at(Z('c11', .2), arms=(60, 60))
T.at(A('c12', -.35), emo='innocent')
say('c12', "<U hop emo=happy wig=.5>*No!", 'TERNUS')
MN.at(MAD, emo='happy', mouth='yell', arms=(140, 140)).hop(MAD, 9, .4, .28)
WO.at(MAD, emo='happy', mouth='yell', arms=(140, 140)).hop(MAD + .12, 9, .4, .28)
U.at(MAD, emo='happy', mouth='yell', arms='U').hop(MAD + .05, 9, .35, .28)
B.at(MAD, emo='happy', mouth='smile', arms='U').hop(MAD + .16, 8, .30, .30)
P.at(MAD, emo='blank', look=(0, 0), arms='D')
P.blinks.append((MAD + 1.3, .2))
T.wiggle(MAD, OFF, 5, 20)

# ------------------------------------------------------------ the office: nothing in it but a desk
o = OFF - .01
for p, x in ((C, -6.6), (U, -4.7), (B, -2.75), (P, -.75)):
    p.at(o, x=x, y=-3.55 - .05 * (p in (P, U)), k=.9, look=None, mouth=None, arms='D', emo=dict(CHILL='blank', APU='happy', BONK='calm', PEPE='worried')[p.who])
MN.at(o, on=0)
WO.at(o, on=0)
K.at(o, x=4.75, y=-3.7, look=None)
T.at(o, x=3.35, y=-3.03, look=None, arms='D', emo='happy')
T.zy = -3.75
say('c13', "<L look=BONK>So our game's just not in the <R look=TERNUS>*App *Store, <S>and there's this *sick *kid, <W emo=sad>and he only has until *Friday.", 'PEPE')
P.at(Z('c13', .3), arms='D', emo='worried')
T.at(W('c13', 11), emo='sad')
say('c14', "<S emo=sad>*Oh my *gosh, that's so *sad. <R emo=happy hop>*Of *course we'll put it <RH>on the", 'TERNUS')
through('c14')
P.at(W('c14', 8), emo='happy').at(WATER + .45, emo='worried')
# Cook has a sip
K.at(WATER - .02, look=(-.07, -.02), emo='calm')
K.at(WATER + .10, hold=(1, 'water', 0, 1.0), arms=(62, 60)).at(WATER + .42, arms=(62, 148), tilt=9, look=(.02, .05)).at(WATER + 1.75, arms=(62, 40), tilt=0).at(A('c15', -.25), look='PEPE').at(A('c16'), hold=None)
T.at(WATER, arms='O', emo='shock')
for i in range(9):
    T.at(WATER + .50 + i * .125, mouth=('oh', 'small', 'o', 'talk')[i % 4], tilt=(-7, 6)[i % 2], nod=(.03, -.03)[i % 2])
T.at(WATER + 1.65, mouth=None, tilt=0, nod=0)
T.wiggle(WATER + .5, WATER + 1.6, 3, 14)
limp(WATER + 1.85)
U.at(WATER + .6, emo='shock')
B.at(WATER + .6, emo='sus')
say('c15', "John would <a=62,48>*love to help. John <a=62,30 look=(0,0)>just <blink=.2>needs *thirty <look=PEPE>*percent.", 'COOK')
K.at(Z('c15', .4), arms=(62, 8))
U.at(A('c16'), emo='innocent')
B.at(A('c16'), emo='calm')
say('c16', "<R emo=worried>Okay, but it's a *free *game. <W>There's no *money in it. <S emo=sus>Thirty percent of *what?", 'PEPE')
P.at(Z('c16', .3), arms='D')
K.at(Z('c16', .35), look=(0, 0)).at(A('c17', -.25), look='PEPE')
K.blinks.append((Z('c16', .5), .25))
say('c17', "Thirty percent of <a=62,34>the *boy.", 'COOK')
K.at(Z('c17', .3), arms=(62, 8), mouth='smirk').at(A('c19', -.1), mouth=None)
P.at(Z('c17', .12), emo='shock').at(Z('c17', 1.3), emo='sus')
U.at(Z('c17', .12), emo='shock')
B.at(Z('c17', .3), emo='sus', look=(.02, .06))
C.blinks.append((Z('c17', .9), .25))
P.blinks += [(Z('c17', .8), .13), (Z('c17', 1.1), .13)]
say('c18', "You <R>*can't have *thirty *percent of a <S>*boy.", 'PEPE')
P.at(Z('c18', .2), arms='D')
say('c19', "It's our <a=62,42>*standard *rate.", 'COOK')
K.at(Z('c19', .3), arms=(62, 8))
B.at(Z('c19', .1), look='COOK', emo='sus')
say('c20', "<R>*Which thirty?", 'BONK')
P.at(Z('c20', .02), emo='shock', look='BONK')
say('c21', "<S emo=furious hop>*Bonk!", 'PEPE')
say('c22', "<S emo=mad hop look=PEPE>I'm just *asking *which *thirty! <L emo=innocent>If it's *legs, <W>he's in *bed anyway!", 'BONK')
B.at(Z('c22', .3), arms='D')
P.at(A('c23', -.12), look='COOK')
say('c23', "<U hop emo=furious wig=.4>*Nobody is *taking *any of the *kid!", 'PEPE')
P.at(Z('c23', .3), arms='D', emo='mad')
K.at(Z('c23', .4), emo='worried')
say('c24', "<a=62,30>I *understand. It's a *family. <a=62,48 emo=calm>We can *bill the family. <look=BONK>How *many are there?", 'COOK')
K.at(Z('c24', .3), arms=(62, 8))
P.at(W('c24', 7), emo='sus')
B.at(Z('c24', .1), look='COOK')
say('c25', "<R emo=proud>*Three.", 'BONK')
B.at(Z('c25', .3), arms='D')
K.at(Z('c25', .15), look=(0, .06)).at(A('c26', -.15), look='PEPE')
say('c26', "Then we'd just <a=62,40>take *one.", 'COOK')
K.at(Z('c26', .3), arms=(62, 8))
P.at(Z('c26', .2), look=(0, .07), emo='sus').at(A('c27', -.05), look='COOK')
P.blinks.append((Z('c26', .4), .13))
say('c27', "<P emo=mad>*One's thirty-*three percent!".replace('thirty-*three', '*thirty-three'), 'PEPE')
P.at(Z('c27', .3), arms='D')
T.at(A('c28', -.55), emo='calm', tilt=0, lean=0, nod=0, look='COOK')
K.at(A('c28', -.5), look='TERNUS').at(A('c28', -.08), look=(0, 0))
say('c28', "There's a <a=62,30>*processing *fee.", 'COOK')
K.at(Z('c28', .25), arms=(62, 8), mouth='smirk')
T.at(Z('c28', .5), look=(0, 0), emo='happy', mouth='smile')
B.at(Z('c28', .3), emo='proud', arms='R').at(E + .9, arms='D')
P.at(Z('c28', .2), emo='blank', look=(0, 0))
finish()

# ------------------------------------------------------------ the camera
duo, four = ('COOK', 'TERNUS'), ('CHILL', 'APU', 'PEPE', 'BONK')
shot(0, 'out', (0, (0, .2, 15.8)), (2.8, (0, -.4, 12.6)))
shot(BZ['stage'], 'stage', (BZ['stage'], (0, -.35, 16.4)), (A('c01', 1.0), (-.6, -.25, 15.0)), only=duo)
shot(W('c01', 3, -.05), 'stage', (-3.3, .1, 7.2), only=duo, crowd=0)
shot(A('c02', -.62), 'stage', (A('c02', -.62), (-2.75, .75, 4.8)), (Z('c02', .3), (-2.75, .8, 4.2)), only=duo, crowd=0)
shot(A('c03', -.85), 'hall', (-1.9, -2.55, 8.0), only=four)
shot(A('c04', -.35), 'hall', (-5.2, -2.6, 5.6), only=four)
shot(A('c05', -.32), 'stage', (A('c05'), (-3.2, .15, 8.0)), (W('c05', 12), (-3.4, .25, 5.6)), only=duo, crowd=0)
shot(W('c05', 23, -.10), 'stage', (-.6, -.25, 15.0), only=duo)
shot(HAND + .28, 'hall', (HAND + .28, (.5, -1.9, 12.6)), (HAND + 1.6, (.5, -2.0, 11.4)))
shot(A('c06', -.10), 'stage', (A('c06'), (-.2, .35, 13.6)), (Z('c06'), (-1.4, .55, 9.6)), only=duo, crowd=0)
shot(A('c07', -.62), 'hall', (4.3, -2.35, 5.4), only=('MAN', 'WOMAN'))
shot(A('c08', -.20), 'hall', (A('c08', -.2), (-.7, -2.35, 6.8)), (A('c08', .02), (-.7, -2.5, 4.4)), (Z('c08'), (-.7, -2.4, 6.4)), only=four)
shot(A('c09', -.12), 'hall', (5.6, -2.15, 6.6), only=('MAN', 'WOMAN'))
shot(A('c10', -.15), 'stage', (-.6, -.1, 14.4), only=duo)
shot(A('c11', -.42), 'hall', (4.2, -2.45, 5.2), only=('MAN', 'WOMAN'))
shot(A('c12', -.40), 'stage', (-3.6, .2, 5.6), only=duo, crowd=0)
shot(MAD - .05, 'hall', (.4, -1.9, 13.2))
shot(MAD + .95, 'stage', (0, -.5, 16.4), only=duo)
shot(MAD + 1.65, 'hall', (MAD + 1.65, (-.7, -2.3, 7.8)), (OFF, (-.7, -2.5, 5.2)), only=four)
shot(OFF, 'office', (OFF, (0, .9, 28.4)), (A('c13', .6), (0, .55, 26.0)))
shot(W('c13', 7, -.1), 'office', (-1.7, -1.75, 6.6), only=four)
shot(A('c14', -.25), 'office', (3.9, -1.0, 7.0), only=duo)
shot(WATER + .02, 'office', (4.25, -.9, 7.4), only=duo)
shot(A('c15', -.30), 'office', (A('c15', -.3), (4.5, -.7, 5.8)), (Z('c15'), (4.6, -.6, 5.0)), only=duo)
shot(A('c16', -.18), 'office', (2.2, -1.2, 9.6), only=('COOK', 'TERNUS', 'PEPE'))
shot(W('c16', 6, -.1), 'office', (-.9, -1.8, 5.4), only=four)
shot(A('c17', -.65), 'office', (A('c17', -.65), (4.65, -.5, 5.2)), (Z('c17', .3), (4.7, -.35, 3.7)), only=duo)
shot(Z('c17', .32), 'office', (-3.6, -1.6, 10.4), only=four)
shot(Z('c17', 1.30), 'office', (-.85, -1.85, 4.9), only=four)
shot(A('c19', -.22), 'office', (4.4, -.75, 6.0), only=duo)
shot(A('c20', -.45), 'office', (-2.8, -1.85, 5.0), only=('BONK',))
shot(A('c21', -.12), 'office', (-1.75, -1.7, 6.6), only=four)
shot(A('c23', -.10), 'office', (1.6, -1.2, 10.4), only=('COOK', 'TERNUS', 'PEPE', 'BONK'))
shot(A('c24', -.35), 'office', (4.0, -.85, 7.0), only=duo, front='PEPE', fx=1.6)
shot(A('c25', -.25), 'office', (-2.8, -1.85, 4.8), only=('BONK',))
shot(A('c26', -.45), 'office', (4.65, -.55, 5.0), only=duo)
shot(A('c27', -.55), 'office', (-.85, -1.8, 5.4), only=four)
shot(A('c28', -.60), 'office', (4.0, -.85, 6.6), only=duo)
shot(E + .05, 'office', (E + .05, (0, .9, 26.0)), (END, (0, 1.1, 28.4)))
SHAKE += [(A('c21'), .05), (A('c23'), .06), (A('c08'), .04)]
