"""python3 preflight.py : calls cast() and cam() of every shot without Blender, so a name error shows up before a long render."""
import core
core.load()
for s in list(core.ORDER)+list(core.EXTRA):
    try:
        S=core.make(s)
        S.cam(0); S.cam(S.n-1)
        for p in S.cast():
            for k,v in (p if isinstance(p,dict) else p[-1] if isinstance(p[-1],dict) else {}).items():
                if callable(v):
                    for n in (0,S.n//2,S.n-1): v(n)
    except Exception as e: print(s, type(e).__name__, e)
print('done')
