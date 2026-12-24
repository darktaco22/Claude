"""blender -b -P dump_edl.py : write edl.json (ids, frames, grades) from the shot files and check the cut has no holes."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import reg
S = reg.all_shots()
for a, b in zip(S, S[1:]):
    if b.f0 != a.f1 + 1:
        print('GAP', a.id, a.f1, b.id, b.f0)
json.dump([dict(id=s.id, f0=s.f0, f1=s.f1, b0=s.b0, b1=s.b1, mb=s.mb, grade=s.grade, note=(s.fn.__doc__ or '').strip()) for s in S], open(os.path.join(reg.__file__ and os.path.dirname(os.path.abspath(reg.__file__)), 'edl.json'), 'w'), indent=0)
print('EDL', len(S), 'shots', S[0].f0, S[-1].f1, 'of', reg.N_FRAMES)
