"""Scene 5, Google: everything is free, because Google already knows everything about you."""
from show import *
CARD, ROBE, SUN, SLI, PAGE, WALL, E = (BZ[k] for k in ('card', 'robes', 'sundar', 'slide', 'pages', 'wall', 'end'))
Y = -3.5
C = CAST['CHILL'] = Puppet('CHILL', -4.4, Y, emo='blank')
P = CAST['PEPE'] = Puppet('PEPE', -2.3, Y - .05, emo='sus')
U = CAST['APU'] = Puppet('APU', -.2, Y, emo='happy')
B = CAST['BONK'] = Puppet('BONK', 1.9, Y - .05, emo='calm')
S = CAST['SUNDAR'] = Puppet('SUNDAR', 9.4, -3.35, k=.97, on=0, emo='happy')
MA = CAST['MASSEUR'] = Puppet('MASSEUR', -2.3, -1.92, k=.95, on=0, emo='calm')
G = CAST['GUY'] = Puppet('GUY', 6.9, 2.0, k=.60, on=0, emo='happy')
R = CAST['BRO'] = Puppet('BRO', -1.3, -6.0, k=1.2, on=0, emo='calm')
V1 = CAST['V1'] = Puppet('BRO2', -7.6, -2.0, k=.72, name='V1')
V2 = CAST['V2'] = Puppet('GUY', 7.9, -2.4, k=.78, name='V2')
FULL = (-8.6, -5.4, 8.9, 5.0)
LOU = (-1.7, -.6, 1.7, 2.9)
SLIDE = np.array([(6.9, 2.75), (6.2, 1.55), (5.1, .55), (3.9, -.35), (2.9, -.95)])


def bikes(t, q, s):
    o = [flat('google_out', (-8.4, -4.9, 8.4, 4.9))]
    for c, p in sorted(q.items(), key=lambda v: -v[1]['y']):
        if c in ('CHILL', 'PEPE', 'APU', 'BONK'):
            o += lay(CAST[c].who, dict(p, y=p['y'] + .62, arms=(64, 0)))
            o += [at('bike1', (-1.3, -.2, 1.3, 1.6), p['x'], p['y'] + p['lift'], .92, p['rot'] * .3)]
    return o


def play(t, q, s):
    o = [flat('playground', FULL), ('film', 'monitor.mp4', [-2.6, .55, 2.0, 3.14], int(t * FPS))]
    o += [at('slide_b', (1.8, -1.8, 8.0, 4.2), 0, 0)]
    g = q.pop('GUY', None)
    if g:
        g['nolegs'] = 1
        o += lay('GUY', g)
    v = {c: q.pop(c) for c in ('V1', 'V2') if c in q}
    o += [at('slide_f', (-.2, -3.0, 8.0, 3.6), 0, 0)] + stack(v)
    th = []
    if t >= ROBE:
        for c, k in ((C, '3a78d8'), (P, 'e8b428')):
            if c.name in q:
                x, y = q[c.name]['x'], q[c.name]['y']
                th += [(y + .02, [at('lounger', LOU, x, y - .05, .95, c=k)]), (y - .02, [at('lounger_f', LOU, x, y - .05, .95, c=k)])]
    return o + stack(q, th)


def card(t, q, s):
    return [flat('card', (-8.4, -4.9, 8.4, 4.9), text='THREE DAYS LATER')]


def wall(t, q, s):
    u = min(1, max(0, (t - WALL - .35) / 1.55))
    d = 9.6 * u * u * (3 - 2 * u)
    o = [flat('callcentre', (-8.6, -5.4, 8.6, 5.0), pose=twos(t, 3, 3))]
    if d < 9.5:
        o += [at('wallhalf', (-9.7, -5.4, .1, 5.2), -d, 0, ppu=220, s=-1), at('wallhalf', (-.1, -5.4, 9.7, 5.2), d, 0, ppu=220, s=1)]
    return o + stack(q)


SETS.update(bikes=bikes, play=play, card=card, wall=wall)
four = ('CHILL', 'PEPE', 'APU', 'BONK')
I = BZ['inside']
# they arrive on the free bikes
for i, (p, a, b, y) in enumerate(((B, -3.0, 9.5, -4.1), (U, -5.6, 7.2, -3.7), (P, -8.0, 4.6, -4.2), (C, -10.4, .6, -3.8))):
    p.at(0, x=a, y=y, k=.80)
    p.walk(0, I - .01, b, y, .80, face=1, rock=3.0, bounce=.03, stop=None, pace=1.4)
U.at(.3, emo='happy', mouth='smile')
P.at(0, emo='worried')
for p, x in ((C, -4.4), (P, -2.3), (U, -.2), (B, 1.9)):
    p.at(I - .005, x=x, y=Y - .05 * (p in (P, B)), k=.9, view='front', arms='D', mouth=None, face=1)
U.at(I, look=(.05, .08), emo='happy')
B.at(I, look=(-.06, .08))
C.at(I, look=(0, .08))
P.at(I, look=(.07, .06), emo='shock').at(I + .9, emo='mad')
V1.walk(I - .3, I + 5.0, 1.0, -2.0, .72, face=1, rock=4, stop=None)
V2.walk(I + 1.0, I + 6.0, 3.5, -2.5, .78, face=-1, rock=4, stop=None)
for v in (V1, V2):
    v.at(CARD, on=0)
say('e01', "<look=(0,0) S hop>*Nobody touch *anything. <R>We go *in, <L>we *ask, <O>we *leave. <W emo=worried>There's a little boy *counting on us.", 'PEPE')
P.at(Z('e01', .3), arms='D')
C.at(A('e01'), look='PEPE').at(W('e01', 8), look=(.06, .07))
U.at(A('e01', .5), look='PEPE').at(W('e01', 6), look=(.08, .07)).at(Z('e01', .1), emo='shock').at(A('e02', -.2), emo='happy')
B.at(A('e01', .5), look='PEPE')
say('e02', "They have a <RH>*slide.", 'APU')
U.at(Z('e02', .5), arms='D', look=(.08, .07), mouth='smile')
QUIET += [(Z('e02'), A('e03')), (Z('e04'), A('e05')), (Z('e05'), SUN), (Z('e14'), A('e15')), (PAGE, A('e21')), (Z('e23'), A('e24')), (Z('e28'), END)]
P.at(Z('e02', .15), look='APU', emo='blank').at(Z('e02', .7), look=(.07, .075), emo='worried').at(Z('e02', 1.45), look=(0, 0), emo='blank')
P.blinks.append((Z('e02', 1.35), .18))
say('e03', "*Five <R>minutes.", 'PEPE')

# ------------------------------------------------------------ three days later
for p, x in ((C, -5.4), (P, -2.3), (U, .55), (B, 2.75)):
    p.at(ROBE - .01, x=x, y=-3.2 if p in (C, P) else Y, out='robe', sit=int(p in (C, P)), view='front', arms='D', mouth=None, look=None, emo=dict(CHILL='blank', PEPE='happy', APU='happy', BONK='proud')[p.who])
MA.at(ROBE - .01, on=1, look=(0, -.07))
C.at(ROBE, hold=(-1, 'pudding', 0, .9), arms=(52, 14))
P.at(ROBE, hold=(1, 'smoothie', 0, .9), arms=(14, 56), look=(0, 0))
P.blinks.append((ROBE + .2, 1.3))
P.at(ROBE, mouth='smile').at(A('e04', -.1), mouth=None, emo='calm')
t = ROBE
while t < SUN + .2:                                              # the massage: chop, chop
    MA.at(t, arms=(16, -6, 0, 8, 26, 0), nod=-.03).at(t + 2 / 24, arms=(8, 26, 0, 16, -6, 0), nod=0)
    P.at(t, nod=-.035).at(t + 2 / 24, nod=0)
    t += 4 / 24
P.at(SUN + .2, nod=0)
U.at(ROBE, look=(.05, .07), arms=(66, 8))
B.at(ROBE, look=(0, .07), arms='O')
say('e04', "What'd we come here *for, <a=14,40>again?", 'PEPE')
P.at(Z('e04', .1), look=(0, .07)).at(Z('e04', .75), look='CHILL')
C.blinks.append((A('e05', -.4), .25))
say('e05', "I think <a=66,14>somebody was *sick.", 'CHILL')
C.at(Z('e05', .3), arms=(52, 14), look=(0, .05))
P.at(Z('e05', .3), look=(0, .06)).at(Z('e05', .9), look=(0, 0), emo='happy')
MA.at(SUN + .2, on=0)
S.at(SUN, on=1, hold=(1, 'folder', 1, .95))
S.walk(SUN, A('e06', -.12), 5.35, -3.35, .97, face=-1, rock=4.0, bounce=.04, pace=.9)
S.at(A('e06', -.12), arms=(8, 58), hold=(1, 'folder', 0, .95), look='PEPE')
P.at(SUN + .7, look='SUNDAR')
U.at(SUN + .7, look='SUNDAR', arms='D')
B.at(SUN + .7, look='SUNDAR', arms='D')
S.at(A('e06', -.12), mouth='smile').at(A('e06'), mouth=None)
say('e06', "<a=66,58>My *friends! You are having a <a=46,58>*good time?", 'SUNDAR')
S.at(Z('e06', .3), arms=(8, 58))
say('e07', "It's <a=62,56 emo=happy>*amazing. <a=36,56 emo=innocent>How is all of this *free?", 'PEPE')
P.at(Z('e07', .3), arms=(14, 40))
say('e08', "<a=52,58>*Oh, no, *no. <a=30,58 emo=proud>You have *paid.", 'SUNDAR')
S.at(Z('e08', .35), look=(.06, -.07), arms=(-20, 58), emo='calm')
P.at(Z('e08', .15), emo='sus')
say('e09', "*Mister *Bonk. <look=(.06,-.07)>Monday, *nine *fourteen. <look=BONK>*Dying *kid *near me.", 'SUNDAR')
B.at(W('e09', 1), emo='calm').at(W('e09', 5), emo='shock')
B.blinks.append((W('e09', 2, .3), .16))
say('e10', "<S hop emo=mad>That's *private!", 'BONK')
B.at(Z('e10', .3), arms='D', emo='innocent')
S.at(Z('e10', .05), look=(.06, -.07))
say('e11', "Nine *fifteen. <look=BONK>Dying kid near me, <blink=.22 a=34,58>*open *now.", 'SUNDAR')
S.at(Z('e11', .3), arms=(-20, 58), look=(.06, -.07))
B.at(Z('e11', .1), look=(0, .07)).at(Z('e11', .9), look=(.06, .06))
P.at(Z('e11', .1), emo='shock', look='BONK')
say('e12', "Oh my *God, <a=62,40 emo=mad>*Bonk.", 'PEPE')
P.at(Z('e12', .4), arms=(14, 40))
say('e13', "Nine *twenty. <look=BONK>How to make *boy look *more *dead, <look=(.06,-.07)>*makeup.", 'SUNDAR')
say('e14', "Nine *twenty-one. <look=BONK a=34,58>Can you go to *jail for Brayden.", 'SUNDAR')
S.at(Z('e14', .3), arms=(8, 58))
B.at(A('e13'), emo='blank', look=(0, 0)).at(Z('e14', .1), emo='sus', look='SUNDAR')
U.at(A('e13'), emo='innocent').at(Z('e14', .3), emo='sus', look=(-.05, .06))
U.blinks.append((Z('e14', .6), .15))
say('e15', "<R>*Wait. <S emo=shock hop look=PEPE>Brayden's *not *sick?!", 'APU')
U.at(Z('e15', .4), arms='W', emo='worried')
P.at(Z('e15', .1), look='APU', emo='blank')
C.blinks.append((Z('e15', .2), .25))
S.at(Z('e15', .2), look=(.06, -.07), arms=(-20, 58))
say('e16', "And Mister *Apu. <look=APU a=30,58>Is it *okay to *poop on a *slide.", 'SUNDAR')
S.at(Z('e16', .3), arms=(8, 58))
U.at(W('e16', 2), look='SUNDAR', emo='innocent', arms='D').at(Z('e16', .1), emo='shock')
P.at(Z('e16', .15), emo='shock')
B.at(Z('e16', .2), look='APU', emo='sus')
say('e17', "<S hop emo=mad>You *never <U hop wig=.4>*answered!", 'APU')
U.at(Z('e17', .3), arms='D', emo='innocent').at(SLI + .1, look=(.08, .07))
for p in (P, B, C):
    p.at(SLI + .2, look=(.08, .07))
S.at(SLI + .2, look=(-.06, .06))
# somebody goes down the slide
a, b = A('e18', -.25), A('e18', .75)
G.at(a - .5, on=1, x=6.9, y=2.75 - .75, arms='D', look=(-.05, -.05))
n = 14
for i in range(n + 1):
    u = (i / n) ** 1.4 * 4
    m = min(3, int(u))
    x, y = SLIDE[m] + (SLIDE[m + 1] - SLIDE[m]) * (u - m)
    G.at(a + (b - a) * i / n, x=float(x), y=float(y) - .72, tilt=-8 + 16 * i / n, arms='U')
say('e18', "<U>*Wheeee!", 'GUY')
G.at(b + .02, x=2.55, y=-2.10, arms='U', tilt=0, mouth='smile').at(b + .45, arms=(30, 30), emo='calm', mouth=None, look=(0, -.07)).at(A('e19', -.15), emo='shock')
G.hop(b, 1, .25)
say('e19', "*Oh, no. <emo=worried look=(0,0)>Oh, *no.", 'GUY')
G.at(Z('e19', .2), mouth='sad')
G.at(PAGE, on=0)
U.at(A('e19'), look=(0, 0), emo='innocent', arms='W')
P.at(A('e20', -.4), look='SUNDAR', emo='worried')
S.at(A('e20', -.3), look='PEPE')
say('e20', "Okay, <a=50,50>*well, *I *didn't search for *anything.", 'PEPE')
P.at(Z('e20', .4), arms=(14, 40), emo='innocent')
# he turns a page. And another. And another
S.at(PAGE, look=(.06, -.07), emo='calm')
for i in range(6):
    v = PAGE + .15 + i * .50
    S.at(v, arms=(-34, 58)).at(v + .20, arms=(10, 58), tilt=-2 if i % 2 else 2)
S.at(PAGE + 2.55, emo='shock').at(PAGE + 2.95, tilt=0)
P.at(PAGE + .5, look='SUNDAR', emo='worried').at(PAGE + 1.4, look=(0, 0)).at(PAGE + 2.1, look='SUNDAR', emo='shock')
C.at(PAGE + .9, look='PEPE')
U.at(PAGE + 1.2, look='PEPE', arms='D', emo='worried')
B.at(PAGE + 1.5, look='PEPE', emo='smug')
say('e21', "<emo=worried look=PEPE>*Mister *Pepe.", 'SUNDAR')
say('e22', "<a=100,100 emo=furious hop wig=.6>*What do you <hop>*want?!", 'PEPE')
P.at(Z('e22', .3), arms=(14, 40), emo='mad')
S.at(Z('e22', .1), emo='happy', look='PEPE')
say('e23', "<a=40,58>It would be a *shame if the *news learned about *Brayden. <a=8,58 emo=calm blink=.2>So. <emo=proud a=52,58>You will *please buy <a=30,58>*two *hundred and *sixty *thousand *dollars in *gift *cards, <a=60,58>*scratch the *back, <a=34,58>and read me the *numbers.", 'SUNDAR')
S.at(Z('e23', .3), arms=(8, 58), mouth='smile').at(A('e25', -.1), mouth=None)
P.at(W('e23', 9), emo='shock').at(W('e23', 12), emo='sus').at(W('e23', 21), emo='shock').at(Z('e23', .5), emo='blank')
P.blinks.append((Z('e23', .7), .2))
P.at(A('e24', -.12), hold=None)
say('e24', "<S emo=mad>You're worth *four *trillion *dollars! <U emo=furious hop wig=.5>And you're running the <hop>*gift *card <hop>*scam?!", 'PEPE')
P.at(Z('e24', .3), arms='O', emo='mad')
say('e25', "<a=52,58>How do you *think we got the *slide?", 'SUNDAR')
S.at(Z('e25', .3), arms=(8, 58))
S.at(WALL, x=3.6, y=-4.6, k=1.0, arms=(66, 58), emo='proud', look=(-.05, .05))
R.at(WALL + 1.5, on=1)
say('e26', "<R>*No, ma'am, *listen to me. <L>Your *grandson's in *jail, bro. <S emo=worried>He's, like, <a=70,40>*super in jail.", 'BRO')
S.at(Z('e26', .1), x=5.35, y=-3.35, k=.97, arms=(8, 58), look='PEPE', emo='happy')
R.at(Z('e26', .4), on=0)
B.at(Z('e26'), emo='sad', cry=1, look=(0, .05), arms='W')
P.at(Z('e26'), arms='D', emo='mad', look='SUNDAR')
B.shudder(Z('e26', .2), A('e27', -.1), .015)
say('e27', "It's the <a=8,-38>*most <emo=proud>*beautiful *thing I've ever *seen.", 'BONK')
B.at(Z('e27', .4), arms='D', cry=0)
say('e28', "<S hop emo=mad>We're not giving you *anything! <U hop emo=proud look=(0,.05)>We're *better than *this! <R look=BONK emo=happy>*Right, *Bonk?", 'PEPE')
P.at(Z('e28', .2), arms='R').at(Z('e28', .6), emo='worried', arms='D')
B.at(A('e28', .6), view='back', x=3.6, arms=(8, 100), emo='calm').at(A('e29', .05), look=(.05, -.05))
say('e29', "*Four, *four, *seven, *one,", 'BONK')
P.at(A('e29', .7), emo='blank').at(E + .1, look=(0, 0), emo='sad')
P.blinks.append((E - .1, .2))
S.at(A('e29'), look=(.06, -.07), arms=(-20, 58), mouth='smile')
finish()

# ------------------------------------------------------------ the camera
mem = dict(only=four)
shot(0, 'bikes', (0, (0, -.1, 15.4)), (2.8, (.6, -.3, 14.2)))
shot(I, 'play', (I, (.2, .3, 15.6)), (A('e01', .8), (0, -.1, 14.6)))
shot(W('e01', 3, -.1), 'play', (-2.3, -1.75, 5.8), only=four)
shot(W('e01', 12, -.1), 'play', (-1.4, -1.55, 8.4), only=four)
shot(A('e02', -.45), 'play', (-.2, -1.85, 5.4), only=four)
shot(Z('e02', .15), 'play', (4.5, 1.7, 11.0), only=())
shot(Z('e02', .95), 'play', (-1.35, -1.75, 6.6), only=four)
shot(CARD, 'card', (CARD, (0, 0, 14.2)), (ROBE, (0, 0, 13.0)))
shot(ROBE, 'play', (ROBE, (-2.3, -.05, 8.8)), (A('e04', -.1), (-2.3, -.05, 8.8)), (Z('e04'), (-2.3, -.15, 8.0)), only=('PEPE', 'MASSEUR'))
shot(Z('e04', .35), 'play', (-5.3, -1.6, 5.2), only=('CHILL',))
shot(Z('e05', .35), 'play', (.3, -.3, 14.8))
shot(A('e06', -.15), 'play', (5.0, -.45, 6.8), only=('SUNDAR',))
shot(A('e07', -.12), 'play', (-2.3, -1.65, 5.6), only=('PEPE',))
shot(A('e08', -.20), 'play', (1.6, -.8, 10.6))
shot(Z('e08', .30), 'play', (5.1, -.35, 5.6), only=('SUNDAR',))
shot(W('e09', 4, -.30), 'play', (3.3, -.9, 9.6), only=('SUNDAR', 'BONK', 'APU'))
shot(A('e10', -.30), 'play', (2.75, -1.80, 4.8), only=('BONK',))
shot(A('e11', -.12), 'play', (5.2, -.15, 4.8), only=('SUNDAR',))
shot(Z('e11', .15), 'play', (.3, -1.6, 9.6), only=('PEPE', 'APU', 'BONK'))
shot(A('e13', -.15), 'play', (A('e13', -.15), (5.2, -.2, 5.4)), (Z('e13'), (5.2, .0, 4.2)), only=('SUNDAR',))
shot(A('e14', -.15), 'play', (3.1, -.9, 8.6), only=('SUNDAR', 'BONK', 'APU'))
shot(A('e15', -.55), 'play', (.55, -1.85, 5.0), only=('APU',))
shot(Z('e15', .25), 'play', (4.4, -.65, 7.4), only=('SUNDAR',), front='APU', fx=2.1)
shot(Z('e16', .2), 'play', (.75, -1.8, 6.0), only=('APU', 'BONK'))
shot(SLI, 'play', (SLI, (4.5, 1.9, 11.0)), (SLI + .6, (4.5, 1.9, 11.0)), (A('e18', .6), (4.1, .0, 7.6)), only=('GUY',))
shot(A('e18', .72), 'play', (2.6, -.95, 5.2), only=('GUY',))
shot(A('e20', -.62), 'play', (-2.3, -1.65, 5.2), only=('PEPE',))
shot(PAGE - .05, 'play', (5.0, -.4, 6.0), only=('SUNDAR',))
shot(PAGE + 1.05, 'play', (-1.3, -1.45, 11.0), only=four)
shot(PAGE + 2.05, 'play', (PAGE + 2.05, (5.2, -.1, 5.0)), (Z('e21'), (5.2, .05, 4.2)), only=('SUNDAR',))
shot(A('e22', -.18), 'play', (A('e22', -.18), (-2.3, -1.5, 6.2)), (A('e22', .05), (-2.3, -1.7, 4.0)), only=('PEPE',))
shot(A('e23', -.60), 'play', (A('e23', -.6), (3.4, -.7, 9.0)), (W('e23', 9), (4.0, -.6, 7.6)))
shot(W('e23', 11, -.35), 'play', (W('e23', 11), (5.25, -.1, 5.2)), (Z('e23', .5), (5.25, .05, 4.0)), only=('SUNDAR',))
shot(Z('e23', .55), 'play', (-2.3, -1.65, 4.8), only=('PEPE',))
shot(W('e24', 5, -.1), 'play', (1.4, -.9, 10.8))
shot(A('e25', -.40), 'play', (5.2, -.15, 5.0), only=('SUNDAR',))
shot(WALL, 'wall', (WALL, (0, .3, 15.4)), (A('e26', -.1), (0, .75, 13.0)), only=())
shot(A('e26', -.15), 'wall', (-1.3, -2.1, 6.2), only=('BRO',))
shot(A('e27', -.75), 'play', (A('e27', -.75), (2.75, -1.75, 5.4)), (Z('e27'), (2.75, -1.85, 3.8)), only=('BONK',))
shot(A('e28', -.22), 'play', (-.4, -1.45, 8.2), only=('PEPE', 'APU', 'CHILL'))
shot(W('e28', 9, -.1), 'play', (-2.3, -1.65, 5.0), only=('PEPE',))
shot(A('e29', -.45), 'play', (.9, -1.1, 11.4))
shot(Z('e29', .3), 'play', (Z('e29', .3), (-2.3, -1.65, 5.4)), (END, (-2.3, -1.70, 4.4)), only=('PEPE',))
SHAKE += [(A('e22', .06), .06), (b, .07), (WALL + .3, .03), (WALL + 1.9, .05)]
