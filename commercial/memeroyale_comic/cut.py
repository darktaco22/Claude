"""The cut: (shot, first source frame, how many). Cuts sit on the song's bars. """
import os
FPS, BAR = 24, 4 * 60 / 130.06
W, H = 1920, 804
BATTLE = [('war1', 0, 88), ('war2', 0, 55), ('war3', 0, 66), ('war4', 0, 67), ('fall', 0, 78)] if not os.environ.get('PROOF') else []       # eight bars; PROOF=1: without it
CUT = [('room', 0, 217), ('dive', 0, 84), ('ride', 24, 144)] + BATTLE + [('land', 0, 44), ('reveal', 0, 107), ('walk', 0, 111), ('flyby', 4, 89), ('store', 0, 132)]
ADV = not os.environ.get('TEASER') and not os.environ.get('PROOF')       # the long adventure; TEASER=1: the first 55 seconds as they were sent
if ADV:
    CUT += [('door1', 0, 78), ('door2', 0, 100), ('gate', 0, 101)]
    CUT = [c for c in CUT if c[0] != 'store'] + [('store', 0, 132)]
    CUT += [(s, 0, n) for s, n in (('leap', 70), ('arc1', 67), ('arc2', 67), ('arc3', 96), ('bat1', 56), ('bat3', 67), ('bat2', 45), ('dash1', 44), ('race1', 50), ('chick', 67), ('chick2', 96), ('race0', 89), ('race2', 84), ('dash2', 44), ('army1', 56), ('army3', 89), ('army2', 104),
                                   ('hop', 133), ('hop2', 80), ('dash3', 44), ('sam1', 67), ('sam2', 38), ('sam4', 111), ('sam5', 111), ('sam3', 110), ('temple1', 89), ('temple2', 92), ('ember1', 89), ('ember2', 112), ('door3', 104), ('alone', 112), ('lineup', 156), ('relay', 104), ('thanks', 133), ('home2', 112), ('home', 177))]
START, _t = {}, 0
for _s, _a, _n in CUT:
    START[_s] = _t
    _t += _n
TOTAL = _t
DROP = START['dive'] + 69                                        # we are through the screen
HIT = START['land'] + 18                                         # his feet find the floor
NEWBARS = (23.8, 2)                                               # two bars went in at the gate (2027-01-02): score3.py counts on in the old numbers from here
if __name__ == '__main__':
    bf = BAR * FPS
    print(TOTAL, TOTAL / FPS, 's; bars after the drop:', {s: round((v - DROP) / bf, 2) for s, v in START.items()}, 'hit', (HIT - DROP) / bf)
