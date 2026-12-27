"""python3 todo.py : shots to render again for the third cut (new cameras, new shots, or somebody in them whose texture was repainted), longest first, with their drawings."""
import re
import core
core.load()
NEW = set('swordcat pudgy pnut chillguy triplet toshi michi pippin thisisfine slerf floki bonk'.split())
src = open('act_v3.py').read() + open('act_v4.py').read()
ED = set(re.findall(r"add\('(\w+)'", src)) | set(re.findall(r"class (\w+)\(", src)) | {'bg1', 'bg2', 'f12', 'o07', 'o06', 'a05', 'k01', 'd01'}
out = []
for s in core.ORDER:
    if s in core.EXTRA:
        continue
    q = core.make(s)
    if q.rate == 999:
        continue
    try:
        u = {p['uid'] for p in q.cast()}
    except Exception as e:
        u = {'?' + str(e)[:30]}
    w = u & NEW
    if s in ED or w or (q.set == 'stall'):
        out.append((q.n // q.rate, s, 'edit' if s in ED else 'paint ' + ','.join(sorted(w)) if w else 'bowl'))
if __name__ == '__main__':
    print(sum(n for n, *_ in out), 'drawings in', len(out), 'shots of', len(core.ORDER))
    print(' '.join(f'{s}:{n}' for n, s, w in out if w == 'edit')); print(' '.join(f'{s}:{n}' for n, s, w in out if w.startswith('paint'))); print(' '.join(f'{s}:{n}' for n, s, w in out if w == 'bowl'))
