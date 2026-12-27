"""The second cut's bar map. The score and the song were laid on the first cut's bars; INS says where bars were put in (old bar, how many)."""
INS = [(46.25, 14.0), (54.0, 1.25), (55.75, 3.75), (64.25, 4.0), (102.75, 4.0)]


def M(b):
    """Old film bar -> new film bar. Something that starts exactly at a cut goes with what comes after it."""
    return b + sum(k for a, k in INS if b >= a - 1e-6)


def W(b):
    """New film bar -> old film bar (None inside an insert)."""
    s = 0
    for a, k in INS:
        if b < a + s - 1e-6:
            return b - s
        if b < a + s + k - 1e-6:
            return None
        s += k
    return b - s
