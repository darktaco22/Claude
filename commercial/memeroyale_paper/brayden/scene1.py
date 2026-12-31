"""Scene 1: who does what on which word, and what the camera does. run.py 1 lays it out, cutouts.py draws the parts, stage.py lays them."""
import json
import os
import sys
import act
from show import seats
from act import A, BZ, CAST, END, FPS, JS, LN, PARTS, Puppet, QUIET, W, Z, aff, finish, last_speaker, lay, np, plate, pose, say, speaker
Y = -3.35
CHAIR = ('office', '2f333c')                                     # Chill's, all day long; it stays where it is when he goes
C = CAST['CHILL'] = Puppet('CHILL', -4.6, Y + .05, emo='blank')
P = CAST['PEPE'] = Puppet('PEPE', -2.8, Y)
U = CAST['APU'] = Puppet('APU', .75, Y - .05, emo='happy')
B = CAST['BONK'] = Puppet('BONK', 5.6, -1.02, k=.60, on=0, emo='happy', behind=1)
TV = CAST['TV'] = Puppet('BONK', 2.4, -2.55, k=1.12, on=0, emo='sad', cry=1)      # Bonk on television
F, IN, S, E = BZ['flip'], BZ['door'], BZ['stare'], BZ['end']

# ------------------------------------------------------------ the numbers
P.at(0, view='side', face=1)
P.walk(A('a01', -.55), W('a01', 5, .35), -1.75, Y, .9)
say('a01', "Alright, so, it's been a year, <look=(0,0) R>and I just *wanna go <RH look=(.03,.075)>over the *numbers real <D look=(0,0)>quick.", 'PEPE')
C.at(0, sit=(*CHAIR, None), look=(.02, -.06))                                         # does not even look up
C.at(A('a05', -.9), look='PEPE')
U.at(0, look='PEPE').hop(.0, 0)
say('a02', "When we <R>started, we had *three <D>players. <L>And *today, <S emo=proud blink=.25>I am *proud to say, we have... <U>*three *players!", 'PEPE')
P.at(Z('a02', .30), arms='D', look='APU')
U.at(A('a03', -.42), emo='shock').at(A('a03', -.12), emo='happy')
U.at(A('a03', -.10), arms='U').hop(A('a03'), 3, .34, .27).wiggle(A('a03', .82), A('a03', 1.3), 3, 9)
say('a03', "*Yay!", 'APU')
U.at(Z('a03', .05), mouth='wide')
P.at(Z('a03', .3), emo='worried')
say('a04', "<blink=.3>No, Apu, <R>that's *us. <a=30,30>It's the *three <S>of *us.", 'PEPE')
P.at(Z('a04', .25), arms='D')
U.at(W('a04', 3, .3), mouth='smile', arms=(100, 100)).at(W('a04', 4), arms=(78, 78)).at(W('a04', 6), arms=(50, 50), emo='innocent', mouth='o').at(W('a04', 8, .3), arms=(24, 24), emo='worried', mouth=None).at(Z('a04', .5), arms='D')
C.blinks += [(A('a05', -.75), .30), (Z('a05', .55), .2)]
say('a05', "I <tilt>quit in March.".replace('<tilt>', ''), 'CHILL')
P.at(Z('a05', .35), look='CHILL', emo='shock').at(Z('a05', .95), emo='worried')
P.blinks += [(Z('a05', .72), .13), (Z('a05', 1.02), .13)]
QUIET += [(Z('a04', .1), A('a05')), (Z('a05'), A('a06'))]
say('a06', "You <R>*quit?", 'PEPE')
P.at(Z('a06', .5), arms='D')
say('a07', "Yeah. <look=(0,-.05)>I couldn't get it on my *phone.", 'CHILL')
C.at(Z('a07', .1), look=(0, 0))
P.at(Z('a07', .45), look=(0, 0), emo='blank').at(F + 1.15, look=(.03, .085), emo='worried')
U.at(F + 1.0, look=(-.03, .085))
C.at(F + 1.3, look=(.08, .06))
QUIET.append((Z('a07'), IN))

# ------------------------------------------------------------ Bonk
for q in (P, U, C):
    q.hop(IN + .02, 1, .30 if q is not C else .05)
P.at(IN + .02, emo='shock', look='BONK').at(IN + 1.6, emo='sus')
U.at(IN + .02, emo='shock', look=None).at(IN + 1.3, emo='happy')
C.at(IN + .35, look='BONK')
B.at(IN, on=1, arms='U')
B.at(W('a08', 4, -.05), behind=0)
say('a08', "Hey, <hop>*guys? You *guys! I fixed it! <U emo=happy>We're gonna be <hop>*so *fucking *rich!", 'BONK')
B.walk(W('a08', 4, -.05), W('a08', 5, .05), 4.75, -3.1, .80, face=-1, rock=8, bounce=.12, stop=None, pace=1.5)
B.walk(W('a08', 5, .05), W('a08', 7, -.10), 3.7, -3.2, .9, face=-1, rock=8, bounce=.12, pace=1.5)
B.at(Z('a08', .15), arms='S').at(Z('a08', .6), emo='proud', arms='D')
P.at(A('a09', -.55), look='BONK', emo='blank')
P.blinks.append((A('a09', -.42), .34))                            # the long tired one
say('a09', "<emo=worried>Oh God. <R emo=sus>What did *you <O>do?", 'PEPE')
P.at(Z('a09', .6), arms='D')
B.at(A('a10', -.4), emo='innocent', arms='D', look='PEPE')
say('a10', "<look=(0,0) S>*Nothing! <D look=(.09,.05)>I just went on the <look=PEPE>news.", 'BONK')
B.at(Z('a10', .05), emo='smug')

# ------------------------------------------------------------ Channel 6
TV.at(BZ['news'], on=1)
say('n01', "His name is *Brayden. <W>He's twenty-*seven. <D look=(-.08,0)>And all he wants, <a=8,-42 look=(0,0)>before he *dies, is to play <look=(-.06,.05)>Meme Royale, on his *phone, <W look=(0,0)>by *Friday.", 'TV')
TV.at(Z('n01', .2), look=(-.08, .02), arms='D')
TV.shudder(Z('n01', .1), A('n03', -.1), .018)
say('n03', "He just got a *dog, <look=(0,0)>Diane!", 'TV')
TV.shudder(Z('n03'), BZ['stare'], .02)
b0 = BZ['back']
P.at(A('n03', -.6), view='back', emo='blank').at(b0 + .42, view='front', look='BONK')
C.at(A('n03', -.6), view='back').at(A('a12', -.2), view='front')
B.at(A('n03', -.6), view='back', arms='D').at(A('a12', -.3), view='side', face=-1).at(A('a12', .4), view='front', emo='proud', look='PEPE')
B.at(A('n03', .25), tilt=-6).at(A('n03', .9), tilt=5).at(b0 + .2, tilt=0)          # nods along with himself
U.at(A('n03', -.6), view='back').at(b0 + .35, view='front', emo='sad', cry=1, look=(0, 0), arms='W')
U.shudder(b0 + .35, A('a13', -1.0), .03)
say('a11', "He just got a <wig=.4>*dog!", 'APU')
U.at(Z('a11', .1), mouth='sad', look='PEPE')
P.at(Z('a11', .15), look='APU', emo='worried').at(A('a12', -.25), emo='mad')
say('a12', "<look=BONK blink=.25>*Jesus, Bonk. <R emo=sus>Who's *Brayden?", 'PEPE')
P.at(Z('a12', .6), arms='D')
U.at(A('a13', -1.0), emo='innocent', mouth=None).at(A('a13'), cry=0)

# ------------------------------------------------------------ the part we gotta hurry on
a = A('a13')
B.at(a - 1.15, emo='happy', arms='D').at(a - .80, look=(-.09, 0)).at(a - .42, look=(.09, 0)).at(a - .14, look=(0, 0), emo='proud')
B.blinks += [(a - .95, .12)]
QUIET += [(Z('a12'), a), (Z('a15'), A('a16')), (Z('a17', .2), A('a18')), (S - .1, A('a20')), (E, END)]
say('a13', "<R>*Right. <W emo=innocent look=(.09,.03)>So that's the part <look=PEPE a=30,30>we gotta *hurry <S>on.", 'BONK')
B.at(Z('a13', .35), arms='W', emo='innocent')
say('a14', "<emo=sus>What do you <L>mean, *hurry?", 'PEPE')
P.at(Z('a14', .4), arms='D')
say('a15', "<look=(.09,.03)>I mean <P>we gotta go *get <look=PEPE>one.", 'BONK')
B.at(Z('a15', .7), arms='D', emo='happy')
P.blinks.append((Z('a15', .50), .15))
say('a16', "<R>Get one *what?", 'PEPE')
P.at(Z('a16', .4), arms='D')
U.at(A('a15'), emo='happy', look='BONK')
say('a17', "<emo=mad S>A *Brayden! *Jesus Christ, <P>keep *up!", 'BONK')
B.at(Z('a17', .25), arms='D', emo='mad')
P.at(Z('a17', .05), emo='blank', look='BONK').at(A('a18', -.45), emo='shock').at(A('a18', -.08), emo='mad')
P.blinks.append((A('a18', -.85), .15))
say('a18', "<S>You *made up a *dying guy?", 'PEPE')
P.at(Z('a18', .25), arms='D', emo='mad')
say('a19', "<R emo=mad>I didn't make up *shit! <L>I said there's a guy named *Brayden, and he's *dying. <S look=(0,.06)>There's like nine *million <P look=PEPE>*Braydens, Pepe. <a=40,40 emo=sus>You're telling me they're <S emo=smug>*all fine?", 'BONK')
P.at(W('a19', 5), arms='D', emo='mad').at(W('a19', 15), emo='sus').at(W('a19', 23), emo='blank')
U.at(W('a19', 4), emo='shock').at(W('a19', 13), emo='worried').at(W('a19', 19), emo='innocent')
B.at(S + .02, arms='S', emo='smug', look='PEPE')
P.at(S, look='BONK', arms='D')
C.at(S, look='BONK')
U.at(S, look='BONK').at(S + 1.0, look='PEPE')
P.blinks.append((S + 1.45, .15))
U.blinks.append((S + .75, .15))
C.at(A('a20', -.5), look=(.02, .06))
C.blinks.append((A('a20', -.35), .2))
say('a20', "<look=PEPE>That's *actually a <R>good <D>point.", 'CHILL')
P.at(A('a20', .6), look='CHILL', emo='blank').at(A('a21', -.08), emo='furious')
B.at(Z('a20', .1), arms='D', look='CHILL', emo='proud')
say('a21', "<U hop wig=.5>*No, it's <hop>*not!", 'PEPE')
P.at(Z('a21', .10), arms='O').at(Z('a21', .75), arms='D').at(Z('a21', 1.5), emo='mad').shudder(Z('a21', .15), Z('a21', 1.5), .016)       # out of breath, nobody says a word
QUIET.append((A('a21'), Z('a21', 1.85)))
C.blinks.append((Z('a21', .95), .2))

# ------------------------------------------------------------ they go anyway
def out(p, t, d, wait=.12, rock=6, bounce=.08, pace=1.0):
    """To the door in profile, through it seen from behind, and off behind the wall."""
    a, u = p.pos(t), t + d * .72                                   # round the boxes, then to the door
    p.walk(t, u, 4.75, max(a['y'], -3.25), .86, face=1, rock=rock, bounce=bounce, stop=None, pace=pace)
    p.walk(u, t + d, 5.62, -1.02, .60, face=1, rock=rock, bounce=bounce, stop=None, pace=pace)
    p.at(t + d, behind=1)
    p.walk(t + d + .02, t + d + .62, 5.60, -.62, .50, view='back', rock=rock * .7, bounce=bounce, stop=None, pace=pace)
    p.walk(t + d + .62, t + d + 1.25, 7.3, -.62, .50, face=1, rock=rock, bounce=bounce, stop=None, pace=pace)
    p.at(t + d + 1.25, on=0)


e = Z('a21', 1.85)
B.at(e + .35, emo='happy', arms='PL', look='PEPE').at(e + .95, arms='D')
out(B, e + 1.0, 1.0, rock=8, bounce=.12, pace=1.5)
U.at(e + 1.1, look='BONK').hop(e + 1.45, 2, .22).at(e + 1.45, emo='happy')
out(U, e + 2.05, 1.45, rock=7, bounce=.24, pace=1.4)
C.at(e + 2.7, look=(.08, 0)).at(e + 3.35, arms='S', look='PEPE').at(e + 3.85, arms='D')
C.blinks.append((e + 3.1, .2))
C.at(e + 3.95, sit=0).hop(e + 3.95, 1, .06)
out(C, e + 4.1, 2.5, rock=3.5, bounce=.03, pace=.75)
P.at(e + .4, look='BONK').at(e + 1.25, look=(.08, .01)).at(e + 3.35, look='CHILL').at(e + 4.6, look=(0, 0)).at(e + 5.2, look=(.08, 0), emo='blank')
P.at(e + 7.55, look=(0, 0)).at(e + 8.45, emo='sad', nod=-.06, lean=-1.5)
P.blinks += [(e + 7.75, .16), (e + 8.10, .16)]
P.at(e + 8.95, nod=0, lean=0)
out(P, e + 9.0, 1.35, rock=5, bounce=.05, pace=1.1)
finish()

# ------------------------------------------------------------ the camera
OFF = (0, -.15)
OX = dict(BONK=dict(x=1.95, y=-5.45, k=1.62, view='back'), PEPE=dict(x=.15, y=-5.35, k=1.62, view='back'))      # over whose shoulder
# (from, set, [(time, (x, y, width))...], who is hidden, who stands with the back to us in front)
SHOTS = [
    (0, 'street', [(0, (0, .25, 14.0))]),
    (A('a01', -.55), 'office', [(0, (0, -.15, 14.2))]),
    (A('a02', -.16), 'office', [(0, (-1.6, -1.50, 6.3))], ('CHILL', 'APU'), None),
    (A('a03', -.48), 'office', [(0, (.75, -1.72, 5.6))], ('PEPE',), None),
    (A('a04', -.25), 'office', [(0, (-.5, -1.45, 7.4))], ('CHILL',), None),
    (A('a05', -.85), 'office', [(0, (-4.55, -1.72, 5.4))], ('PEPE',), None),
    (Z('a05', .22), 'office', [(0, (-3.15, -1.42, 7.6))], ('APU',), None),
    (F + .85, 'sign', [(0, (-.1, 2.25, 4.6))]),
    (F + 2.25, 'office', [(0, (.3, -.10, 14.4))]),
    (W('a08', 7, -.16), 'low', [(W('a08', 7, -.16), (.2, -.2, 15.4)), (Z('a08', .3), (.2, .25, 13.0))]),
    (A('a09', -.62), 'office', [(0, (-.78, -1.42, 7.3))], ('CHILL', 'APU'), 'BONK'),
    (A('a10', -.38), 'office', [(0, (3.75, -1.70, 5.5))], ('APU',), None),
    (BZ['news'], 'news', [(0, (0, -.03, 12.8))]),
    (Z('n01', .30), 'news', [(0, (-2.75, .05, 7.0))]),
    (A('n03', -.30), 'tvwall', [(0, (0, -.36, 13.0))]),
    (A('a11', -.02), 'tvwall', [(0, (1.15, -2.95, 7.0))]),
    (A('a12', -.62), 'office', [(0, (-.55, -1.42, 7.4))], ('CHILL', 'BONK'), None),
    (Z('a12', .28), 'office', [(0, (3.7, -1.60, 5.3))], ('APU',), None),
    (A('a14', -.18), 'office', [(0, (-1.72, -1.42, 6.2))], ('APU', 'CHILL'), None),
    (A('a15', -.30), 'office', [(0, (1.05, -1.25, 9.6))], ('CHILL',), None),
    (A('a17', -.10), 'office', [(0, (2.55, -1.42, 7.4))], ('APU', 'CHILL'), 'PEPE'),
    (Z('a17', .32), 'office', [(0, (-1.75, -1.42, 5.2))], ('APU', 'CHILL'), None),
    (A('a19', -.12), 'office', [(0, (3.7, -1.62, 5.8))], ('APU',), None),
    (W('a19', 15, -.12), 'office', [(0, (2.52, -1.42, 7.4))], ('APU', 'CHILL'), 'PEPE'),
    (W('a19', 21, -.10), 'office', [(0, (3.7, -1.61, 4.6))], ('APU',), None),
    (S, 'office', [(0, (0, -.15, 14.2))]),
    (A('a20', -.62), 'office', [(0, (-4.55, -1.70, 4.9))], ('PEPE',), None),
    (Z('a20', .38), 'office', [(A('a21', -.02), (-1.75, -1.40, 6.4)), (A('a21', .14), (-1.75, -1.50, 3.6)), (Z('a21', -.1), (-1.75, -1.48, 3.05))], ('APU', 'CHILL'), None),
    (Z('a21', .10), 'office', [(0, (-3.15, -1.40, 7.6))], ('APU',), None),
    (Z('a21', 1.72), 'office', [(0, (.35, -.15, 14.2))]),
    (1e9, '', [])]
SHAKE = [(IN, .13), (W('a08', 10), .05), (W('a08', 11), .06), (A('a21', .12), .08), (A('a21', .45), .05), (W('a21', 1, .05), .07), (W('a21', 2, .05), .10), (W('a21', 2, .35), .05)]
OFFICE = (-8.6, -5.4, 8.9, 5.0)


RY = lambda y: -1.75 + (y + 3.35) * (.867 if y < -3.36 else .313)       # everybody stands at the desk, heads in front of the wall (a head on floor tiles looks like a toy)
RK = lambda k: .60 + (k - .60) * .60 if k > .60 else k


def nearer(cam):
    """The same frame around people who stand further back."""
    return cam if cam[2] > 12 else [cam[0], round(-1.75 + (cam[1] + 3.35) * .867, 4), round(cam[2] * .867, 4)]


def camera(t, keys):
    if t <= keys[0][0]:
        c = keys[0][1]
    elif t >= keys[-1][0]:
        c = keys[-1][1]
    else:
        n = max(i for i, k in enumerate(keys) if k[0] <= t)
        (a, p), (b, q) = keys[n], keys[n + 1]
        u = (t - a) / (b - a)
        u = u * u * (3 - 2 * u) if b - a > .5 else 1 - (1 - u) ** 2
        c = tuple(m + (n_ - m) * u for m, n_ in zip(p, q))
    s = sum(a * (0, 1, -.8, .55, -.35, .18, 0)[int((t - q) * FPS) + 1] for q, a in SHAKE if 0 <= (t - q) * FPS < 5)
    return [round(c[0], 4), round(c[1] + s, 4), round(c[2], 4)]


def news(t):
    """Channel 6 at t, as a picture 13.4 wide around 0, 0 : what is laid from the bottom up."""
    d = np.floor(t * FPS / 2 + 1e-6) * 2 / FPS
    o = [('plate', plate('newsback', (-8, -4.6, 8, 4.6), 200))]
    i = 'n02' if A('n02') <= t < Z('n02') else None
    m = JS(i, d) if i else 'sad'
    m = dict(wide='talk', small='oh', o='oh').get(m, m)            # Diane has the older face
    n = d - A('n01') - .0
    q = pose(TV, t, (0, 0)) if t >= BZ['news'] else None
    hb = next((b for b in reversed(act.WD['n02']) if b[1] <= d), None) if i else None
    k = act.WD['n02'].index(hb) if hb else 0
    tl, no = ((3, 0), (-4, -.03), (5, -.07), (-3, 0), (4, -.06))[k] if hb else (0, 0)
    look = (.07, -.02) if t < A('n02') or t > Z('n02', .1) else (.075, .0)
    bl = any(a <= t < a + .125 for a in (BZ['news'] + 1.9, BZ['news'] + 4.7, A('n02', -.16), Z('n02', .5)))
    w1, w2 = (-1.35, -1.3, 1.35, 1.35), (-1.35, .9, 1.35, 3.0)
    M = aff(-2.8, -3.75, 0, 1.12)
    o += [('part', act.part('diane_body', w2), w2, M[:2].tolist()),
          ('part', act.part('diane_head', w1, m=m, look=look, blink=int(bl), mad=-.45 if t > W('n01', 13) else -.1), w1, (M @ aff(0, 2.6, tl) @ aff(0, .66 + no))[:2].tolist())]
    if q is not None:
        q['x'] = float(q['x'])
        o += lay('BONK', q)
    f = t - W('n01', 16, -.15)
    if 0 <= f:
        up = 4.6 * (1 - min(1, f / .25)) ** 2
        if t > Z('n01', .15):
            up = 4.6 * min(1, (t - Z('n01', .15)) / .2) ** 2
        if up < 4.5:
            w = (-1.3, -.5, .9, 3.2)
            o += [('part', plate('phone', w, 160, alpha=1), w, aff(0, up)[:2].tolist()), ('film', 'phone.mp4', [-1.02, -.02 + up, .58, 2.82 + up], int(f * FPS))]
    o.append(('plate', plate('newsdesk', (-8, -4.6, 8, 4.6), 200, alpha=1)))
    return o


def lower(t):
    w = (-6.7, -3.86, 6.7, 3.72)
    return ('fixed', plate('lower', w, 144, alpha=1, money=184200 + int((t - BZ['news']) * 6) * 1370), 13.4)


def frame(t):
    act.SEEN = {}
    n = max(i for i, s in enumerate(SHOTS) if s[0] <= t + 1e-6)
    s = SHOTS[n]
    cam = camera(t, s[2])
    hide, front = (s[3], s[4]) if len(s) > 3 else ((), None)
    if s[1] == 'street':
        return cam, [('plate', plate('street', (-7.6, -4.2, 7.6, 4.6), 270))]
    if s[1] == 'news':
        return cam, news(t) + [lower(t)]
    if s[1] == 'sign':
        return cam, [('plate', plate('office', (-2.6, .8, 2.4, 3.7), 420, count='3' if t < F + 1.45 else '2', door=0, tv=0))]
    sp, line = speaker(t)
    who = speaker(t - .20)[0] or last_speaker(t - .20) or 'PEPE'
    who = 'BONK' if who == 'TV' else who
    q = {}
    for c in ('CHILL', 'PEPE', 'APU', 'BONK'):
        p = CAST[c]
        if p.get('on', t):
            q[c] = pose(p, t, who if who != c else (last_other(t, c)))
    act.elbowroom(q, {c: c for c in q})
    if s[1] == 'low':
        p = q['BONK']
        p.update(x=.35 + (p['x'] - 3.7) * 2.5, y=-5.35, k=2.42, view='front')
        p['rot'] *= .8
        return cam, [('plate', plate('low', (-9, -5.2, 9, 5.4), 220))] + lay('BONK', p)
    if s[1] == 'tvwall':
        o = [('plate', plate('tvwall', (-7.6, -5.4, 7.6, 4.2), 270)), ('tv', [-3.55, -.62, 3.55, 3.38], [0, 0, 13.4], news(t) + [lower(t)])]
        for i, (c, x) in enumerate(dict(CHILL=-4.5, PEPE=-1.65, APU=1.15, BONK=3.95).items()):
            q[c].update(sit=0, x=x + (q[c]['x'] - CAST[c].pos(t)['x']) * 1.4, y=-5.75 - .1 * (i % 2), k=1.36)
            o += lay(c, q[c])
        return cam, o
    door = t >= IN
    key = dict(count='3' if t < F + 1.45 else '2', door=1 if door else 0, tv=int(t >= BZ['news']))
    o = [('plate', plate('office', OFFICE, 300, **key)), ('film', 'monitor.mp4', [-.89, -.39, .34, .44], int(t * FPS))]
    cam = nearer(cam)
    for c in q:
        q[c].update(y=RY(q[c]['y']), k=RK(q[c]['k']))
    act.SEEN = {c: dict(p) for c, p in q.items() if c not in hide and c != front and not CAST[c].get('behind', t)}
    order = sorted([c for c in q if c not in hide and c != front], key=lambda c: -q[c]['y'])
    back = [c for c in order if CAST[c].get('behind', t)]
    if 'CHILL' not in hide:
        o += seats(dict(CHILL=dict(x=-4.6, y=RY(Y + .05), k=RK(.9), sit=CHAIR)))[0][1]
    seats(q)
    if back:
        o.append(('inside', [[5.0, -1.35], [6.2, -1.35], [6.2, 2.6], [5.0, 2.6]], [i for c in back for i in lay(c, q[c])]))
    for c in order:
        if c not in back:
            o += lay(c, q[c])
    if front:
        p = q[front]
        p.update(OX[front])
        p.update(x=cam[0] + (p['x'] - s[2][0][1][0]) * .867, y=RY(p['y']), k=p['k'] * .867)
        p['y'] += p['lift'] * .4
        o += lay(front, p)
    return cam, o


def last_other(t, c):
    """Whoever talks looks at the last one who did, else at the nearest."""
    q = [(a, w) for w, p in CAST.items() for a, b, i in p.lines if a <= t and w not in (c, 'TV')]
    return max(q)[1] if q else ('PEPE' if c != 'PEPE' else 'APU')


def noises():
    """For mix.py: (time, kind, x) of every step and every landing."""
    o = []
    for c, p in CAST.items():
        if c == 'TV':
            continue
        for a, b, p0, p1, rock, bounce, pace in p.walks:
            for i in range(int((b - a) / (act.WALK / 2 / pace))):
                o.append((round(a + (i + 1) * act.WALK / 2 / pace - .02, 3), 'step', p0[0], round(min(1, p0[2] / .9), 2)))
        for f, a, b, *v in p.fx:
            if f == 'hop' and v[0] > .1:
                o.append((round(b, 3), 'land', p.pos(a)['x'], v[0]))
    return sorted(o)
