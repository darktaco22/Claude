"""The cut: (shot, first source frame, how many). Cuts sit on the song's bars. """
import os
FPS, BAR = 24, 4 * 60 / 130.06
W, H = 1920, 804
BATTLE = [('war1', 0, 88), ('war2', 0, 55), ('war3', 0, 66), ('war4', 0, 67), ('fall', 0, 78)] if not os.environ.get('PROOF') else []       # eight bars; PROOF=1: without it
CUT = [('room', 0, 217), ('dive', 0, 84), ('ride', 24, 144)] + BATTLE + [('land', 0, 44), ('reveal', 0, 107), ('walk', 0, 111), ('flyby', 4, 89), ('store', 0, 132)]
START, _t = {}, 0
for _s, _a, _n in CUT:
    START[_s] = _t
    _t += _n
TOTAL = _t
DROP = START['dive'] + 69                                        # we are through the screen
HIT = START['land'] + 18                                         # his feet find the floor
if __name__ == '__main__':
    bf = BAR * FPS
    print(TOTAL, TOTAL / FPS, 's; bars after the drop:', {s: round((v - DROP) / bf, 2) for s, v in START.items()}, 'hit', (HIT - DROP) / bf)
