"""Mouths: talk(shot, base) -> face(n), open on the loud parts of that shot's lines (held two frames)."""
import json
import os

import core
import script
_e = {}


def talk(shot, who, base, over=None, rest=None):
    """over: {frame: face} changes of expression. rest: face when silent."""
    if not _e:
        _e.update(json.load(open(os.environ.get('EP', '/root/ep1') + '/vo/env.json')))
    L = [(l[2] * 24, _e[l[0]]['env']) for l in script.LINES if l[1] == shot and l[3] == who]

    def f(n):
        b = base
        for k in sorted(over or {}):
            if n >= k:
                b = over[k]
        for a, e in L:
            i = int((n // 2 * 2 - a) * 48000 / 2000 / 24)
            if 0 <= i < len(e):
                return b + '_o' if e[i] > .32 and (i // 3) % 3 != 2 else b
        return b
    return f
