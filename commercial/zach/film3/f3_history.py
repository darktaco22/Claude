"""The history beat, kept from film 2 at the user's request ("I liked the wheel, the moon"): Humanity waited
300,000 years... Fire. The wheel. The moon landing. f2_history builds it from film 3's EDL (same shot ids y1-y4);
film 2's look for it is applied on top."""
import os
import sys

FILM2 = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'film2')
if FILM2 not in sys.path:
    sys.path.append(FILM2)          # after film3/ and film/, so nothing of film 3 is shadowed

import f2_history  # noqa: E402
import look  # noqa: E402


def build():
    f2_history.build()
    look.apply('history')
