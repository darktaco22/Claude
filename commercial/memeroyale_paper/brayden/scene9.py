"""Scene 9, home: it works. Somebody asks whether they can afford an upgrade now."""
from show import *
FL, CL, TI, DG, BK = (BZ[k] for k in ('flip', 'climb', 'tim', 'ding', 'black'))
Y = -1.75
C = CAST['CHILL'] = Puppet('CHILL', -5.0, Y, k=.78, emo='blank')
P = CAST['PEPE'] = Puppet('PEPE', -3.2, Y - .05, k=.78, emo='calm')
U = CAST['APU'] = Puppet('APU', -1.35, Y, k=.78, emo='happy')
B = CAST['BONK'] = Puppet('BONK', .55, Y - .05, k=.78, emo='calm')
K = CAST['BRAYDEN'] = Puppet('BRAYHOME', 0, -2.45, k=.86, name='BRAYDEN', on=0, emo='happy', arms=(8, 8, 0, 34, 138, 0), hold=(1, 'phone', 0, 1.0))
TEXT, DOWN = (24, -66, 0, 24, -66, 0), (0, -.075)
T = CAST['COOK'] = Puppet('COOK', 2.75, Y - .10, k=.80, on=0, emo='calm', hold=(1, 'texting', 0, 1.0), arms=TEXT)
SX, SY = -.1, 2.40
TAP = DG + .55                                                     # one tap, and the newer one is out
DING = TAP + .35
COUNT = ((0, '3'), (FL + .55, '4'), (CL + .55, '9'), (CL + 1.65, '400'), (CL + 2.95, '41,000'))
four = ('CHILL', 'PEPE', 'APU', 'BONK')


def number(t):
    n = [v for a, v in COUNT if a <= t][-1]
    if n == '3':
        return []
    return [at('counter', (-2.4, -1.0, 2.4, 1.0), SX, SY, s=n)]


def office(t, q, s):
    o = [flat('office', (-8.6, -5.4, 8.9, 5.0), 300, count='3', door=0, tv=0), ('film', 'monitor.mp4', [-.89, -.39, .34, .44], int(t * FPS) + 240)]
    box = [(Y - .06, [at('prop', (-1.1, -.8, 1.1, 1.7), 4.25, Y - .02, .76, what='box')])] if t >= TI - .05 else []
    return o + number(t) + stack(q, box)


def home(t, q, s):
    h = [flat('home', (-7.6, -4.5, 7.6, 4.3))] + stack(q) + [at('sofa_f', (-2.9, -2.9, 2.9, -.5), 0, 0)]
    return h + [at('dog', (-1.2, -.6, 1.2, 1.5), -.15, -1.28, 1.0, n=int(t > A('y04', .55)))]


def end(t, q, s):
    return [flat('endcard', (-8.4, -4.9, 8.4, 4.9))]


SETS.update(office=office, home=home, end=end)
UPL = (.03, .085)
P.at(0, look=(0, 0))
C.at(0, sit=('office', '2f333c'))
for p in (U, B, C):
    p.at(0, look='PEPE')
say('y01', "Alright. <R>So we lost the *money, and a *car, and a *grandma. <S emo=proud>But when we started, we had *three players. <R emo=happy>And *today,", 'PEPE')
QUIET += [(FL, A('y02')), (CL, END)]
for p, d in ((P, .75), (U, .85), (B, .90), (C, 1.0)):
    p.at(FL + d, look=UPL if p in (P, C) else (-.03, .085) if p is U else (-.07, .07))
P.at(FL + .8, arms='D', emo='shock')
U.at(A('y02', -.1), arms='U').hop(A('y02'), 2, .30, .27)
say('y02', "*Yay!", 'APU')
U.at(Z('y02', .5), arms='D', mouth='smile').at(CL + .5, mouth=None)
P.at(A('y03', -.3), look=(0, 0), emo='calm')
say('y03', "That's *Brayden.", 'PEPE')
K.at(Z('y03'), on=1, look=(-.03, -.05)).at(Z('y04', .6), on=0)
say('y04', "<look=(0,0)>Yeah, I told some *people.", 'BRAYDEN')
for p in (P, U, B, C):
    p.at(CL, look=UPL if p in (P, C) else (-.03, .085) if p is U else (-.07, .07), emo='blank' if p is C else 'worried')
    p.at(CL + 1.75, emo='shock' if p is not C else 'calm')
P.at(CL + 4.2, look=(0, 0), emo='sad', cry=1)
say('y05', "We *did it.", 'PEPE')
P.at(TI + .1, cry=0, emo='happy')
U.at(CL + 4.3, emo='happy', look='PEPE'), B.at(CL + 4.4, emo='happy', look='PEPE')
T.at(TI - .05, on=1, look=(0, 0))
for p, d in ((B, .55), (P, .75), (U, .85), (C, 1.0)):
    p.at(TI + d, look=(.05, .08), emo='sus' if p is not C else 'blank')
say('y06', "Pretend I'm not *here.", 'COOK')
T.at(A('y06', -.12), look=(0, 0)).at(Z('y06', .20), look=DOWN)
T.at(A('y07', -.15), look='BONK', emo='happy')
say('y07', "*So. Can you guys afford an *upgrade now?", 'COOK')
for p in (B, P, U, C):
    p.at(Z('y06', .25), look='COOK', emo='sus' if p is not C else 'blank')
B.at(Z('y07', .15), arms=TEXT, hold=(1, 'silver', 0, 1.1), emo='proud')
say('y08', "<look=COOK>This one's brand *new.", 'BONK')
QUIET += [(Z('y08'), A('y09')), (Z('y09'), A('y10')), (Z('y10'), BK)]
T.at(Z('y08', .30), look=DOWN, emo='calm')
T.at(TAP, arms=(24, -66, 0, 28, -74, 0)).at(TAP + 1 / 12, arms=TEXT)       # his thumb
T.at(DING + .45, look='BONK')
B.at(DING + .15, look=DOWN, emo='shock')
for p in (P, U, C):
    p.at(DING + .30, look='BONK')
say('y09', "Not any*more.", 'COOK')
T.at(Z('y09', .1), mouth='smirk')
B.at(Z('y09', .2), emo='blank')
P.at(Z('y09', .25), look=(0, 0), emo='blank')
P.blinks.append((Z('y09', .55), .2))
say('y10', "*God damn it.", 'PEPE')
finish()
shot(0, 'office', (0, -.10, 14.2))
shot(A('y01', .55), 'office', (-3.2, -.38, 6.4), only=four)
shot(W('y01', 13, -.1), 'office', (-2.2, -.25, 9.0), only=four)
shot(FL + .25, 'office', (-.1, 2.30, 5.0), only=())
shot(A('y02', -.12), 'office', (-2.2, -.25, 8.6), only=four)
shot(A('y04', -.25), 'home', (0, -.05, 7.6), only=('BRAYDEN',))
shot(CL + .05, 'office', (-.1, 2.20, 6.0), only=())
shot(CL + 3.85, 'office', (-2.2, -.25, 8.6), only=four)
shot(TI, 'office', (-.2, -.10, 13.0))
shot(A('y06', -.12), 'office', (2.95, .05, 7.0), only=('COOK',))
shot(A('y08', -.18), 'office', (-.45, -.30, 7.6), only=four)
shot(Z('y08', .22), 'office', (1.75, -.05, 8.4), only=('BONK', 'COOK'))
shot(A('y10', -.45), 'office', (-3.2, -.38, 5.6), only=four)
shot(BK, 'end', (0, 0, 13.6))
