"""Scene 5, Google: everything is free. The four are more scared of looking racist than of being robbed."""
from show import *
from ward import GX, BX, UP, DOWN, patient, room
from act import WIN
HW = tuple(WIN['hat'])
IN, CARD, ROBE, HAT, SUN, SLI, LOOK, WALL, WARD, BACK, E = (BZ[k] for k in ('inside', 'card', 'robes', 'hat', 'sundar', 'slide', 'look', 'wall', 'ward', 'back', 'end'))
SLI += .55                                                        # let the "No." sit
Y = -1.80
C = CAST['CHILL'] = Puppet('CHILL', -4.4, Y, k=.80, emo='blank')
P = CAST['PEPE'] = Puppet('PEPE', -2.3, Y, k=.80, emo='sus')
U = CAST['APU'] = Puppet('APU', -.2, Y, k=.80, emo='happy')
B = CAST['BONK'] = Puppet('BONK', 1.9, Y, k=.80, emo='calm')
S = CAST['SUNDAR'] = Puppet('SUNDAR', 9.6, Y, k=.80, on=0, emo='happy')
deep = lambda y: .80 * (2.05 - y) / 3.85                           # how big someone is whose feet are at y: one horizon for the whole room, feet higher up = farther = smaller
MB, MC = (-2.65, -1.40, 1.23 * deep(-1.40)), (-.75, -1.16, 1.11 * deep(-1.16))   # the masseur's two places on the floor: behind Pepe's chair, at the counter. A tall man (his arms must clear his chin), the depth a little stronger than life
MA = CAST['MASSEUR'] = Puppet('MASSEUR', *MB[:2], k=MB[2], on=0, emo='calm')
MA.zy = MB[1]
G = CAST['GUY'] = Puppet('GUY', 6.9, 2.0, k=.60, on=0, emo='happy')
R = CAST['BRO'] = Puppet('BRO', -1.46, -5.42, k=1.20, on=0, emo='calm')
V1 = CAST['V1'] = Puppet('BRO2', -7.6, -1.70, k=.70, name='V1')
K = CAST['BRAYDEN'] = patient(Puppet('BRAYWARD', BX, UP, k=.78, name='BRAYDEN', on=0, emo='blank', arms=(14, 14)))
GM = CAST['GRANDMA'] = patient(Puppet('GRANDMA', GX, UP - .1, k=.78, on=0, emo='worried'))
FULL = (-8.6, -5.4, 8.9, 5.0)
WK = HAT - .55                                                   # he leaves the chair while we look at Chill Guy
LOU = (-1.7, -.6, 1.7, 2.9)
SLIDE = np.array([(6.9, 2.75), (6.2, 1.55), (5.1, .55), (3.9, -.35), (2.9, -.95)])
four = ('CHILL', 'PEPE', 'APU', 'BONK')


def bikes(t, q, s):
    o = [flat('google_out', (-8.4, -4.9, 8.4, 4.9))]
    for c, p in sorted(q.items(), key=lambda v: -v[1]['y']):
        if c in four:
            o += lay(CAST[c].who, dict(p, y=p['y'] + .62, arms=(64, 0)))
            o += [at('bike1', (-1.3, -.2, 1.3, 1.6), p['x'], p['y'] + p['lift'], .92, p['rot'] * .3)]
    return o


HB, HC, HK = (-1.3, .3, 1.3, 2.16), (.95, -.095), .56               # the loose hat: its window, where it waits, its size THERE: the counter is far back, so everything on it is small
GRAB, BY, ON = .70, 2.05, 2.37                                                        # s after HAT: it is on his head


def reach(q, x, y, s_, out=1):
    """Angles for one grown-up arm so that the middle of the hand lands on x, y (two links on their pins, the elbow outwards). s_: which side."""
    k = q['k']
    dx, dy = (x - q['x']) * s_ - .60 * k, y - (q['y'] + 2.40 * k)
    a, b = .54 * k, .70 * k                                        # upper arm; forearm and half a hand
    d = min(max(np.hypot(dx, dy), .35 * k), (a + b) * .995)
    th = np.arctan2(dx, -dy)
    u = th + out * np.arccos(np.clip((a * a + d * d - b * b) / (2 * a * d), -1, 1))
    f = th - out * np.arccos(np.clip((b * b + d * d - a * a) / (2 * b * d), -1, 1))
    return float(np.degrees(u)), float(np.degrees(f)), 0.0


def hat_on(t, q, th):
    """Behind the chair again, the hat in both hands: down on Pepe's head, one tug on the brim."""
    p = np.floor((t - HAT) * 12 + 1e-6) / 12
    e = lambda a, b: (lambda u: u * u * (3 - 2 * u))(min(1, max(0, (p - a) / (b - a))))
    m = q['MASSEUR']
    M = next(np.array(n[3], float) for n in stack(q, th) if tuple(n[2]) == HW)   # where his head is: the hat belongs at the same pin
    x, hy = M[0, 2], M[1, 2]
    tug = .07 * (1 if ON + .34 <= p < ON + .50 else 0)              # sits: one short tug on the brim, then the hands let go
    y = hy + .22 * (1 - e(ON - .12, ON))
    side = lambda g: (x + .84 * g, y + .51 - tug)
    if p >= ON + .58:                                             # lets go: the arms are down behind the chair, never in front of Pepe's eyes
        m.update(arms=(8, 8), hands=('mitt', 'mitt'))
        return stack(q, th)
    m.update(arms=(*reach(m, *side(-1), -1), *reach(m, *side(1), 1)), hands=('fist', 'fist'))
    b = stack(q, th) + ([at('prop', HB, float(x), float(y), .80, what='hat')] if p < ON else [])
    return b + lay('MASSEUR', m)[2:-1]


def play(t, q, s):
    o = [flat('playground', FULL), ('film', 'monitor.mp4', [-2.6, .55, 2.0, 3.14], int(t * FPS)), at('slide_b', (1.8, -1.8, 8.0, 4.2), 0, 0)]
    g = q.pop('GUY', None)
    if g:
        g['nolegs'] = 1
        o += lay('GUY', g)
    f = q.pop(s['front'], None) if s['front'] else None
    o += [at('slide_f', (-.2, -3.0, 8.0, 3.6), 0, 0)]
    th = []
    if t >= ROBE:
        for p, k in ((C, '3a78d8'), (P, 'e8b428')):
            if p.name in q:
                x, y = q[p.name]['x'], q[p.name]['y']
                th += [(y + .02, [at('lounger', LOU, x, y - .05, .84, c=k)]), (y - .02, [at('lounger_f', LOU, x, y - .05, .84, c=k)])]
    h = []
    if ROBE <= t < HAT + ON and 'PEPE' in q:
        q['PEPE']['bare'] = 1                                      # the hat is off for the massage
    if ROBE <= t < HAT + GRAB:
        o += [at('prop', HB, *HC, HK, 3, what='hat')]              # it waits on the smoothie counter
    if 'MASSEUR' in q:
        if t < WK:                                                 # a head massage: he stands behind the chair, whole arms (shoulder, elbow, wrist on their pins) reach over its back onto the scalp
            m = q['MASSEUR']
            M = next(np.array(n[3], float) for n in stack({'PEPE': dict(q['PEPE'], bare=0)}, []) if tuple(n[2]) == HW) if 'PEPE' in q else None
            if M is not None:
                w = .07 * (1 if int((t - ROBE) * 6 + 1e-6) % 2 else -1)    # kneading: one hand in, one hand out
                m.update(arms=(*reach(m, M[0, 2] - .46 + w, M[1, 2] + .50, -1), *reach(m, M[0, 2] + .46 + w, M[1, 2] + .50, 1)))
            h = lay('MASSEUR', m)[2:]
        elif t < HAT + BY or t >= SUN - 1e-6:                                      # on the way he belongs where his feet are
            q['MASSEUR']['zy'] = q['MASSEUR']['y']
        else:
            return o + hat_on(t, q, th)
    b = stack(q, th) + h
    return o + b + (lay(CAST[s['front']].who, f) if f else [])


def card(t, q, s):
    return [flat('card', (-8.4, -4.9, 8.4, 4.9), text='THREE DAYS LATER')]


def wall(t, q, s):
    u = min(1, max(0, (t - WALL - .30) / 1.35))
    d = 9.6 * u * u * (3 - 2 * u)
    o = [flat('callcentre', (-8.6, -5.4, 8.6, 5.0), pose=twos(t, 3, 2))]
    if d < 9.5:
        o += [at('wallhalf', (-9.7, -5.4, .1, 5.2), -d, 0, ppu=220, s=-1), at('wallhalf', (-.1, -5.4, 9.7, 5.2), d, 0, ppu=220, s=1)]
    return o + stack(q)


def ward(t, q, s):
    return room(t, q, bare=1, rate=.7, batt=4)


SETS.update(bikes=bikes, play=play, card=card, wall=wall, ward=ward)
# ------------------------------------------------------------ they arrive on the free bikes
for p, a, b, y in ((B, -3.0, 9.0, -4.1), (U, -5.6, 6.6, -3.7), (P, -8.0, 4.0, -4.2), (C, -10.4, 1.2, -3.8)):
    p.at(0, x=a, y=y, k=.80)
    p.walk(0, IN - .01, b, y, .80, face=1, rock=3.0, bounce=.03, stop=None, pace=1.4)
U.at(.3, mouth='smile')
for p, x in ((C, -4.6), (P, -1.6), (U, -3.1), (B, -.1)):
    p.at(IN - .005, x=x, y=Y - .05 * (p in (P, C)), k=.80, view='front', arms='D', mouth=None, face=1)
U.at(IN, look=(.05, .08), emo='happy'), B.at(IN, look=(-.03, .08)), C.at(IN, look=(.03, .08)), P.at(IN, look=(.07, .06), emo='shock').at(IN + .85, emo='mad')
V1.walk(IN - .3, IN + 6.0, 1.0, -1.70, .70, face=1, rock=3, bounce=.03, stop=None).at(CARD, on=0)
say('u01', "<look=(0,0) S>Nobody touch *anything. <R>We go in, we ask, we *leave.", 'PEPE')
P.at(Z('u01', .2), arms='D')
C.at(A('u01'), look='PEPE'), B.at(A('u01', .4), look='PEPE'), U.at(A('u01', .3), look='PEPE').at(W('u01', 5), look=(.08, .07))
say('u02', "They have a *slide.", 'APU')
QUIET += [(Z('u02'), A('u03')), (Z('u04'), HAT), (Z('u12b'), SLI), (Z('u16'), A('u17')), (LOOK, A('u21')), (Z('u29'), A('u30')), (Z('u43'), END)]
P.at(Z('u02', .12), look='APU', emo='blank').at(Z('u02', .55), look=(.07, .075)).at(Z('u02', 1.05), look=(0, 0), emo='calm')
P.blinks.append((Z('u02', .98), .16))
say('u03', "*Five minutes.", 'PEPE')
# ------------------------------------------------------------ three days later
for p, x, y in ((C, -5.4, -1.95), (P, -2.65, -1.95), (U, 3.9, Y), (B, 5.4, Y - .05)):                # Apu and Bonk are at the socks: they come back when the boss does
    p.at(ROBE - .01, x=x, y=y, out='robe', sit=int(p in (C, P)), view='front', arms='D', mouth=None, look=None, emo=dict(CHILL='blank', PEPE='calm', APU='happy', BONK='happy')[p.who])
MA.at(ROBE - .01, on=1, look=(0, -.07))
C.at(ROBE, hold=(-1, 'pudding', 0, .9), arms=(46, 14))
P.at(ROBE, hold=(1, 'smoothie', 0, .9), arms=(14, 50), look=(0, 0))
P.blinks.append((ROBE + .2, 1.1))
P.at(ROBE, mouth='smile').at(A('u04', -.1), mouth=None)
t = ROBE
while t < WK - .1:                                                 # kneading: one hand in, one hand out, and the head goes with it
    P.at(t, tilt=-2).at(t + 1 / 6, tilt=2)
    t += 1 / 3
MA.walk(WK, HAT + .50, *MC, face=1, stop='side', pace=1.3)          # to the counter: farther away is smaller
MA.at(HAT + .54, arms=(60, 95, 0, 0, 0, 0)).at(HAT + GRAB, hold=(1, 'hatR', 0, HK / MC[2]), arms=(62, 104, 0, 0, 0, 0))
MA.at(HAT + .92, face=-1, hold=(1, 'hatL', 0, HK / MC[2])).walk(HAT + 1.0, HAT + BY, *MB, face=-1, pace=1.3)          # and back to us with it
for u in np.arange(1, 7) / 6:                                      # the hat grows with the way too: from the counter's size to the size on his head
    MA.at(HAT + 1.0 + (BY - 1.0) * (u - .01), hold=(1, 'hatL', 0, float((HK + (.80 - HK) * u) / (MC[2] + (MB[2] - MC[2]) * u))))
MA.at(HAT + BY, hold=None).walk(SUN, SUN + 1.25, *MC, face=1, stop='back', pace=1.3).at(A('u06', -.05), on=0)   # the boss comes, he goes back to his counter and stays there
P.at(WK, tilt=0, look=(0, 0)).at(HAT + .35, look=(.09, .03)).at(HAT + 1.6, look=(0, .08)).at(HAT + ON, nod=-.09, emo='worried').at(HAT + ON + 1 / 6, nod=0)
P.at(HAT + ON + .40, nod=-.05).at(HAT + ON + .52, nod=0, emo='calm').at(HAT + ON + .8, look=None)
P.blinks.append((HAT + ON, .12))
say('u04', "What'd we come here for, *again?", 'PEPE')
C.at(A('u05', -.45), look=(0, .06))
say('u05', "I think somebody was *sick.", 'CHILL')
P.at(Z('u05', .1), look=(0, .06))
S.at(SUN - .01, on=1, hold=(1, 'folder', 0, .95), arms=(8, 58)).walk(SUN, SUN + 1.05, 4.0, Y, .80, face=-1, rock=4, bounce=.05, pace=1.2)
S.at(SUN + 1.05, arms=(8, 58))
for p in (C, P, U, B):
    p.at(SUN + .5, look='SUNDAR')
SD = lambda t: S.at(t, arms=(8, 58))
READ = (.06, -.07)
U.walk(SUN, SUN + .95, -.35, Y, .80, face=-1, pace=1.4), B.walk(SUN, SUN + .95, 1.15, Y - .05, .80, face=-1, pace=1.4)
say('u06', "My *friends! You are having a <a=58,58>*good time, yes?", 'SUNDAR')
SD(Z('u06', .2))
P.at(A('u07', -.1), emo='happy')
say('u07', "Dude, this is *incredible. How is this all *free?", 'PEPE')
say('u08', "<emo=happy>*Free? No, no, <a=50,58>you have *already paid.", 'SUNDAR')
SD(Z('u08', .2))
P.at(Z('u08', .1), emo='sus')
say('u08b', "With *what?", 'PEPE')
say('u08c', "<emo=happy a=20,84>Your *search history! <look=(.06,-.07) a=20,58>I read it every *night. <look=PEPE a=58,58>It is better than *Netflix.", 'SUNDAR')
SD(Z('u08c', .2))
P.at(W('u08c', 2), emo='shock')
for p in (B, C, U):
    p.at(W('u08c', 3), emo='shock').at(Z('u08c', .15), emo='sus')
say('u09', "<look=BONK>Mister *Bonk! <look=(.06,-.07) a=-20,58>Monday, nine *fourteen, dying guy near me. Nine *fifteen, dying guy near me, open *now. Nine *sixteen, dying guy, <look=BONK>*cheap.", 'SUNDAR')
SD(Z('u09', .2))
B.at(W('u09', 5), emo='shock').at(W('u09', 11), emo='innocent', look=(0, .06)).at(Z('u09', .05), look='SUNDAR')
P.at(W('u09', 8), look='BONK', emo='mad')
say('u10', "<S emo=mad>I was *comparing!", 'BONK')
B.at(Z('u10', .25), arms='D', emo='innocent')
say('u11', "<look=APU>Mister *Apu! <look=(.06,-.07)>How to delete *search *history.", 'SUNDAR')
S.at(Z('u11', .05), look='APU')
U.at(W('u11', 1), look='SUNDAR').at(Z('u11', .1), emo='innocent')
B.at(W('u11', 5), look='APU', emo='sus'), P.at(W('u11', 5), look='APU', emo='sus')
say('u12', "Did it *work?", 'APU')
say('u12b', "<emo=happy look=APU>*No.", 'SUNDAR')
# somebody goes down the slide
a, b = A('u13', -.25), A('u13', .75)
for p in (P, B, C, U):
    p.at(SLI + .1, look=(.08, .07))
S.at(SLI + .1, look=(.05, .06))
G.at(a - .5, on=1, x=6.9, y=2.0, arms='D', look=(-.05, -.05))
for i in range(15):
    u = (i / 14) ** 1.4 * 4
    m = min(3, int(u))
    x, y = SLIDE[m] + (SLIDE[m + 1] - SLIDE[m]) * (u - m)
    G.at(a + (b - a) * i / 14, x=float(x), y=float(y) - .72, tilt=-8 + 16 * i / 14, arms='U')
say('u13', "<U>*Wheeee!", 'GUY')
G.at(b + .02, x=2.55, y=-1.50, arms='U', tilt=0, mouth='smile').at(b + .30, arms=(30, 30), emo='calm', mouth=None, look=(0, -.07)).at(A('u14', -.15), emo='shock')
say('u13b', "<look=(.06,-.07)>Mister *Kevin! How to quit *Google, without Google <look=GUY emo=happy>*finding out.", 'SUNDAR')
G.at(W('u13b', 1), look='SUNDAR', emo='calm')
say('u14', "Oh, *no. <emo=worried look=(0,0)>Oh, God, *no!", 'GUY')
G.at(A('u15', .2), on=0)
for p in (P, B, C, U):
    p.at(Z('u14', .1), look='GUY')
S.at(Z('u14', .2), look='PEPE')
P.at(A('u15', -.12), look='SUNDAR', emo='mad')
say('u15', "You know what? Read *mine. <a=50,50 emo=proud>I've got *nothing to hide.", 'PEPE')
P.at(Z('u15', .2), arms=(14, 40))
for p in (U, B, C):
    p.at(Z('u15'), look='SUNDAR')
say('u16', "<look=PEPE>Mister *Pepe! <look=(.06,-.07)>Two in the morning, busty petite *frogs. Two oh four, frogs with *no clothes on. <look=PEPE>Two twenty, how to make *friends.", 'SUNDAR')
S.at(Z('u16', .2), look='PEPE')
P.at(W('u16', 6), emo='shock').at(W('u16', 19), emo='worried').at(Z('u16', -.1), emo='blank', look=(0, 0))
B.at(W('u16', 8), look='PEPE', emo='smug'), C.at(W('u16', 12), look='PEPE'), U.at(W('u16', 19), look='PEPE', emo='sad')
P.blinks.append((Z('u16', .45), .18))
say('u17', "That was for *work.", 'PEPE')
say('u18', "<look=PEPE emo=happy S>I *like you, Pepe!", 'APU')
U.at(Z('u18', .15), arms='D')
P.at(Z('u18', .05), look='APU', emo='happy')
say('u19', "<look=APU>Mister *Apu! <look=(.06,-.07)>Do I *have to like Pepe.", 'SUNDAR')
U.at(W('u19', 1), look='SUNDAR').at(Z('u19', .1), emo='innocent', look=(0, .06))
P.at(Z('u19', .05), emo='blank').at(Z('u19', .6), look='SUNDAR')
S.at(A('u20', -.3), look=(0, 0), hold=None, arms='D')
say('u20', "<S emo=happy>*So! <W>Nobody has to *see this. <R look=PEPE>You will please go to the *Target, buy two hundred and sixty *thousand dollars in *gift cards, <P>scratch the *back, and read me the *numbers.", 'SUNDAR')
S.at(Z('u20', .3), arms='D', mouth='smile').at(A('u25', -.2), mouth=None)
# the four look at each other
for p in (P, U, B, C):
    p.at(LOOK - 1.0, look='SUNDAR', emo='blank')
P.at(LOOK + .15, look='BONK'), B.at(LOOK + .15, look='PEPE'), U.at(LOOK + .6, look='BONK'), C.at(LOOK + .8, look='PEPE')
P.at(LOOK + 1.0, look=(0, 0), emo='worried')
P.blinks.append((LOOK + .5, .15)), B.blinks.append((LOOK + .8, .15))
B.at(A('u21', -.2), emo='sus')
say('u21', "Okay, is nobody gonna *say it?", 'BONK')
say('u22', "<look=BONK emo=worried>Bonk, *don't.", 'PEPE')
say('u23', "<R emo=innocent>I'm just *saying, a guy with that *voice wants *gift cards, and I", 'BONK')
P.at(W('u23', 5), emo='shock')
say('u24', "<emo=mad S>*Bonk!", 'PEPE')
B.at(A('u24', .1), arms='D', look='PEPE')
P.at(Z('u24', .3), arms=(14, 40))
S.at(W('u23', 6), emo='sus', look='BONK')
say('u25', "What *voice?", 'SUNDAR')
P.at(A('u26', -.15), look='SUNDAR', emo='happy')
say('u26', "<S>*Nothing! It's a *great voice!", 'PEPE')
P.at(Z('u26', .3), arms=(14, 40), mouth='smile').at(A('u27', .8), mouth=None, emo='worried')
say('u27', "<look=PEPE emo=sad>You think I am a *scammer, because I am *Indian.", 'SUNDAR')
B.at(A('u28', -.1), look=(0, .07), emo='innocent'), U.at(A('u27', .8), emo='shock', look='PEPE')
say('u28', "<S emo=shock>*No! Oh my God, *no! <W emo=worried>We're not *racist!", 'PEPE')
P.at(Z('u28', .2), arms=(14, 40))
say('u29', "<emo=calm>Then you will read me the *numbers.", 'SUNDAR')
S.at(Z('u29', .1), mouth='smile').at(A('u33', -.2), mouth=None)
P.at(Z('u29', .1), emo='blank').at(Z('u29', .55), look=(0, -.05), emo='worried')
P.blinks.append((Z('u29', .35), .15))
say('u30', "Yeah. No, *totally. <look=(.02,-.07)>Four, four, seven, *one,", 'PEPE')
C.at(A('u31', -.35), look='PEPE')
say('u31', "Pepe. It's a *scam, though.", 'CHILL')
P.at(A('u31', .2), look='CHILL', emo='mad')
say('u32', "<S>Dude. He's *right *there.", 'PEPE')
P.at(Z('u32', .3), arms=(14, 40), look='SUNDAR', emo='worried')
say('u33', "<emo=happy O>Of *course it is a scam! <W>But not because I am *Indian. <S emo=proud>Because I am *Google.", 'SUNDAR')
S.at(Z('u33', .3), arms='D')
P.at(W('u33', 6), emo='sus').at(Z('u33', .1), emo='happy')
say('u34', "<S>Oh, thank *God.", 'PEPE')
P.at(Z('u34', .3), arms=(14, 40))
# ------------------------------------------------------------ the wall opens
S.at(WALL - .01, x=3.9, y=-6.45, k=1.55, emo='proud', look=(-.06, .05), arms='D')
say('u35', "When Grandma hears *my voice, she hangs *up. <look=(0,0) R>When she hears *Tanner, she reads him the <emo=happy>*whole card.", 'SUNDAR')
S.at(Z('u35', .3), arms='D')
R.at(WALL, on=1, look=(-.04, -.04))
say('u36', "<R>No, *ma'am, listen. Your grandson's in *jail, bro. <S emo=worried>He's, like, *super in jail.", 'BRO')
R.at(Z('u36', .2), arms='D')
# ------------------------------------------------------------ Room 204
K.at(WARD - .01, on=1, look=(0, 0)), GM.at(WARD - .01, on=1, hold=(1, 'phone', 0, 1.0), arms=(8, 8, 0, 34, 138, 0), look=(0, -.03))
for p in four:
    CAST[p].at(WARD - .01, on=0).at(BACK - .01, on=1)
S.at(WARD - .01, on=0).at(BACK - .01, on=1, x=4.0, y=Y, k=.80, look=None, emo='happy', arms='D')
say('u37', "Oh my *God. <look=(0,0)>Brayden's in *jail.", 'GRANDMA')
K.at(Z('u37', -.5), look='GRANDMA').at(Z('u37', .15), emo='sus')
say('u38', "I'm right *here, Grandma.", 'BRAYDEN')
say('u39', "<look=BRAYDEN>Not *now, sweetie. <emo=mad>I'm trying to get you *out.", 'GRANDMA')
K.at(Z('u39', .1), look=(0, 0), emo='blank')
K.blinks.append((Z('u39', .15), .15))
# ------------------------------------------------------------ and back
for p in (P, U, C):
    p.at(BACK - .01, look=(.08, .05), emo=dict(PEPE='shock', APU='sad', CHILL='blank')[p.who], arms='D' if p is U else (14, 40) if p is P else (46, 14))
B.at(BACK - .01, look=(.08, .05), emo='sad', cry=1, arms='D')
say('u40', "It's *beautiful.", 'BONK')
B.at(Z('u40', .8), cry=0, emo='happy')
P.at(A('u41', -.35), look='BONK', emo='mad').at(A('u41', .3), look='SUNDAR', emo='calm')
say('u41', "*Fine. Is the game *up, at least?", 'PEPE')
say('u42', "<emo=happy>On the Play *Store? <S>Oh, no, we have *cancelled the Play Store.", 'SUNDAR')
S.at(Z('u42', .2), arms='D')
P.at(Z('u42', .1), emo='shock')
say('u43', "*When?", 'PEPE')
say('u44', "*Just now. <L emo=innocent>People were starting to *like it.", 'SUNDAR')
S.at(Z('u44', .2), arms='D', mouth='smile')
P.at(Z('u44', .1), emo='blank').at(Z('u44', .6), look=(0, 0))
P.blinks.append((E + .85, .18))
B.at(Z('u44', .2), look='PEPE')
finish()

mem = dict(only=four)
G4, SG, BS = (-2.15, -.40, 9.0), (4.1, .0, 6.2), (.4, -.42, 5.4)
PP = (-2.65, -.30, 5.2)
shot(0, 'bikes', (.3, -.25, 14.6))
shot(IN, 'play', (0, .35, 15.6), hide=('SUNDAR',))
shot(A('u01', -.10), 'play', (-2.35, -.42, 8.0), **mem)
shot(Z('u02', .55), 'play', (4.6, 1.75, 9.6), only=())
shot(A('u03', -.25), 'play', (-2.35, -.42, 7.0), **mem)
shot(CARD, 'card', (0, 0, 13.4))
shot(ROBE, 'play', (-1.25, .50, 7.8), only=('PEPE', 'MASSEUR', 'CHILL'))
shot(A('u05', -.50), 'play', (-4.55, -.20, 5.2), only=('CHILL',))
shot(HAT, 'play', (-1.25, .50, 7.8), only=('PEPE', 'MASSEUR', 'CHILL'))
shot(SUN, 'play', (0, .35, 15.6))
shot(A('u06', -.05), 'play', SG, only=('SUNDAR',))
shot(A('u07', -.12), 'play', PP, only=('PEPE',))
shot(A('u08', -.12), 'play', SG, only=('SUNDAR',))
shot(A('u08b', -.12), 'play', PP, only=('PEPE',))
shot(A('u08c', -.12), 'play', (4.0, -.15, 5.4), only=('SUNDAR',))
shot(W('u09', 5, -.05), 'play', (2.35, -.10, 7.8), only=('SUNDAR', 'BONK'))
shot(A('u10', -.12), 'play', G4, **mem)
shot(A('u11', -.12), 'play', SG, only=('SUNDAR',))
shot(Z('u11', .12), 'play', BS, only=('APU', 'BONK'))
shot(A('u12b', -.12), 'play', SG, only=('SUNDAR',))
shot(SLI, 'play', (4.6, .55, 8.8), only=('GUY',))
shot(A('u13b', -.15), 'play', (3.25, -.30, 6.8), only=('SUNDAR', 'GUY'))
shot(A('u14', -.15), 'play', (2.6, -.45, 4.6), only=('GUY',))
shot(Z('u14', .08), 'play', G4, **mem)
shot(A('u16', -.12), 'play', SG, only=('SUNDAR',))
shot(W('u16', 12, -.05), 'play', PP, only=('PEPE',))
shot(A('u18', -.15), 'play', G4, **mem)
shot(A('u19', -.12), 'play', (2.2, -.10, 7.6), only=('SUNDAR', 'APU', 'BONK'))
shot(A('u20', -.35), 'play', SG, only=('SUNDAR',))
shot(W('u20', 14, -.05), 'play', (0, .35, 15.6))
shot(LOOK + .05, 'play', G4, **mem)
shot(A('u25', -.30), 'play', SG, only=('SUNDAR',))
shot(A('u26', -.12), 'play', G4, **mem)
shot(A('u27', -.15), 'play', SG, only=('SUNDAR',))
shot(A('u28', -.12), 'play', PP, only=('PEPE',))
shot(A('u29', -.15), 'play', SG, only=('SUNDAR',))
shot(Z('u29', .15), 'play', PP, only=('PEPE',))
shot(A('u31', -.40), 'play', (-4.55, -.25, 4.6), only=('CHILL',))
shot(A('u33', -.15), 'play', SG, only=('SUNDAR',))
shot(A('u34', -.12), 'play', G4, **mem)
shot(WALL, 'wall', (0, .3, 15.2), only=())
shot(A('u35', -.25), 'wall', (3.4, -1.75, 9.4), only=('SUNDAR',))
shot(A('u36', -.12), 'wall', (-1.46, -1.75, 6.3), only=('BRO',))
shot(WARD, 'ward', (4.1, .05, 9.0), only=('GRANDMA', 'BRAYDEN'))
shot(BACK, 'play', BS, only=('APU', 'BONK'))
shot(A('u41', -.40), 'play', G4, **mem)
shot(A('u42', -.12), 'play', SG, only=('SUNDAR',))
shot(A('u43', -.10), 'play', PP, only=('PEPE',))
shot(A('u44', -.10), 'play', SG, only=('SUNDAR',))
shot(E + .10, 'play', G4, **mem)
SHAKE += [(WALL + .3, .03), (WALL + 1.7, .05)]
