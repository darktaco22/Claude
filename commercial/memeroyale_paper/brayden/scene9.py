"""Scene 9, home: it works. Somebody takes thirty percent of it."""
from show import *
FL, CL, TI, UN, BK = (BZ[k] for k in ('flip', 'climb', 'tim', 'unscrew', 'black'))
Y = -1.75
C = CAST['CHILL'] = Puppet('CHILL', -5.0, Y, k=.78, emo='blank')
P = CAST['PEPE'] = Puppet('PEPE', -3.2, Y - .05, k=.78, emo='calm')
U = CAST['APU'] = Puppet('APU', -1.35, Y, k=.78, emo='happy')
B = CAST['BONK'] = Puppet('BONK', .55, Y - .05, k=.78, emo='calm')
K = CAST['BRAYDEN'] = Puppet('BRAYHOME', 0, -2.45, k=.86, name='BRAYDEN', on=0, emo='happy', arms=(8, 8, 0, 34, 138, 0), hold=(1, 'phone', 0, 1.0))
T = CAST['COOK'] = Puppet('COOK', 2.62, .02, k=.78, on=0, emo='calm', hold=(1, 'box', 0, .85), arms=(8, 8, 0, 26, -64, 0))
T.zy = -1.0                                                        # on his own ladder, behind everybody
SX, SY = -.1, 2.40
OUT = UN + 1.75                                                    # the digit comes off
COUNT = ((0, '3'), (FL + .55, '4'), (CL + .55, '9'), (CL + 1.65, '400'), (CL + 2.95, '41,000'))
four = ('CHILL', 'PEPE', 'APU', 'BONK')


def number(t):
    n = [v for a, v in COUNT if a <= t][-1]
    if n == '3':
        return []
    o = [at('counter', (-2.4, -1.0, 2.4, 1.0), SX, SY, s=n, **(dict(gone=1) if t >= OUT else {}))]
    if OUT <= t < OUT + 1.0:                                       # into the box
        u = min(1, (t - OUT) / .75)
        o.append(at('digit', (-.4, -.55, .4, .55), 1.26 + 1.45 * u, SY - .20 - .75 * u * u, 1, -14 * u))
    return o


def office(t, q, s):
    d = q.pop('COOK', None)
    o = [flat('office', (-8.6, -5.4, 8.9, 5.0), 300, count='3', door=0, tv=0), ('film', 'monitor.mp4', [-.89, -.39, .34, .44], int(t * FPS) + 240)]
    n = number(t)
    return o + n[:1] + ([at('ladder', (-1.05, -1.85, 1.05, 1.15), 2.62, .03)] if t >= TI - .05 else []) + (lay('COOK', d) if d else []) + n[1:] + stack(q)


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
T.at(UN + .10, look=(-.07, -.02), arms=(42, 100, 0, 26, -64, 0))
for i in range(5):                                                # four screws and a tug
    T.at(UN + .45 + i * .24, arms=(42, 100 + (8 if i % 2 else 0), 0, 26, -64, 0))
T.at(OUT, arms=(30, 60, 0, 26, -64, 0)).at(OUT + .55, arms=(8, 8, 0, 26, -64, 0), look=(0, 0), mouth='smirk')
T.at(OUT + 1.35, mouth=None, y=-1.62, k=.80, x=3.3).walk(OUT + 1.35, OUT + 2.85, 9.6, -1.62, .80, face=1, rock=3, bounce=.03, stop=None, pace=1.1)
P.at(OUT + .2, emo='shock').at(OUT + 1.5, look=(.08, .03), emo='blank').at(OUT + 2.4, look=(0, 0))
for p in (U, B, C):
    p.at(OUT + 1.5, look=(.08, .03))
P.blinks.append((OUT + 2.55, .2))
finish()
shot(0, 'office', (0, -.10, 14.2))
shot(A('y01', .55), 'office', (-3.2, -.38, 6.4), only=four)
shot(W('y01', 13, -.1), 'office', (-2.2, -.25, 9.0), only=four)
shot(FL + .25, 'office', (-.1, 2.30, 5.0), only=())
shot(A('y02', -.12), 'office', (-2.2, -.25, 8.6), only=four)
shot(A('y04', -.25), 'home', (0, -.05, 7.6), only=('BRAYDEN',))
shot(CL + .05, 'office', (-.1, 2.20, 6.0), only=())
shot(CL + 3.85, 'office', (-2.2, -.25, 8.6), only=four)
shot(TI, 'office', (.6, .05, 13.0))
shot(A('y06', -.12), 'office', (1.4, 1.75, 6.6), only=('COOK',))
shot(OUT + 1.25, 'office', (.6, .05, 13.0))
shot(BK, 'end', (0, 0, 13.6))
