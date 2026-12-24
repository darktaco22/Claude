"""Syllables per line, syllables/s if a line takes 2 bars at 130 BPM (3.69 s), and repeated end words."""
import re,sys
X=dict(pepé=2,giga=2,whale=1,tower=2,copium=3,royale=2,fire=1,arena=3,candle=2,hippo=2,wake=1,casino=3,barbecue=3,elephant=3,cartoons=2,underneath=3,diamond=2,every=2,ever=2,everybody=4,muscle=2,used=1,block=1,storage=2,pull=1,laughed=1,minute=2,seconds=2,penthouse=2,vape=1,plate=1,bridge=1,fine=1,upstairs=2,wallet=2,ice=1,iced=1,magic=2,doin=2,goin=2,own=1,been=1,choir=1,slerf=1,yeah=1,plaza=2,asleep=2)
def s(w):
    w=w.lower().strip("'\".,?!"); w=w.replace("'","")
    if w in X:return X[w]
    n=len(re.findall(r'[aeiouy]+',w))
    if w.endswith('e') and n>1 and not w.endswith('le'):n-=1
    if w.endswith('ed') and n>1 and w[-3] not in 'td':n-=1
    return max(1,n)
ends={};sec=''
for l in open(sys.argv[1],encoding='utf8'):
    l=l.strip()
    if l.startswith('['):sec=l[1:12];continue
    if not l:continue
    core=re.sub(r'\(.*?\)','',l);n=sum(s(w) for w in re.findall(r"[\w'é]+",core.replace('-',' ')))
    if 'Verse' in sec:
        print(sec[:7],n,round(n/3.692,1),core[-28:])
        for h in (core.split(',')[-1],): 
            e=h.split()[-1]; ends[(sec,e)]=ends.get((sec,e),0)+1
    elif 'Chorus' in sec or 'Bridge' in sec: print(sec[:6],n,core)
print('repeated verse end words:',[k for k,v in ends.items() if v>1]); print('chars',len(open(sys.argv[1]).read()))
