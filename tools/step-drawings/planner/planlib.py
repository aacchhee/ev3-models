"""Write the first plan.json of a guide from short step lines. A finished plan.json is the source, edit that one.

p = Plan('compact-bot')
p.s([53, 54], '1.4', ('en', 'nb', 'ru', 'de'), unit='A', eye=(1, -.5, 1), ...)
A text line is 'step.sentence' of the old plan in old/MODEL.json ('1.4+1.5' puts two on one line), or a tuple of four languages.
Without an eye geometry/views.py chooses the view. unit: a group on the table. join='A': the group goes on now.
The older form p.s(refs, eye, en, nb, ru, de) with lines separated by '|' still works.
"""
import json, re
from pathlib import Path
M=Path(__file__).resolve().parents[3] / Path('cad/lessons/geometry/models'); W=Path(__file__).resolve().parent
split=lambda t:re.split(r'(?<=[.!?…])\s+(?=[^a-zа-яæøåäöü])',t.strip())
# One word per part in each language.
TERMS=[[(r'\bL-shaped beam','L-beam'),(r'\bT-shaped beam','T-beam')],
 [(r'\b([Vv])inkelbjelke','L-bjelke')],
 [(r'\b[Уу]глов(ая|ую|ой|ые|ых|ым|ыми)( балк)',r'Г-образн\1\2')],
 [(r'\bWinkelbalken','L-Balken'),(r'\bHülse','Buchse')]]
STIFT=[(r'\bAchspin','Achsstift'),(r'\b(von zwei blauen) Achsstifts\b',r'\1 Achsstiften'),(r'\b(den \w+(?: \w+)?) Pins\b',r'\1 Stiften'),(r'\b(des \w*(?: \w+)?) Pins\b',r'\1 Stifts'),(r'\bPins\b','Stifte'),(r'\bPin\b','Stift')]
def terms(m,texts):
    for i,lines in enumerate(texts):
        for a,b in TERMS[i]+(STIFT if i==3 else []): lines[:]=[re.sub(a,b,x) for x in lines]
class Plan:
    def __init__(s,m):
        old=W/'old'/f'{m}.json'
        s.m=m; s.old=json.loads((old if old.is_file() else M/m/'plan.json').read_text(encoding='utf8')); s.st=[]; s.units={}; s.ch=None; s.used=set()
        s.text=[[split(' '.join(t) if isinstance(t,list) else t) for t in x['text']] for x in s.old['steps']]
    def c(s,*t): s.ch=s.old['steps'][t[0]-1]['chapter'] if isinstance(t[0],int) else list(t)
    def line(s,l):
        if isinstance(l,tuple): assert len(l)==4,l; return list(l)
        out=[[],[],[],[]]
        for k in l.split('+'):
            n,i=map(int,k.split('.')); t=s.text[n-1]; s.used.add((n,i))
            assert len({len(x) for x in t})==1,('sentence counts differ in old step',n,[len(x) for x in t])
            for o,x in zip(out,t): o.append(x[i-1])
        return [' '.join(o) for o in out]
    def s(s,refs,*text,unit=None,join=None,eye=None,**k):
        if text and isinstance(text[0],tuple) and isinstance(text[0][0],(int,float)):
            eye,text=text[0],[tuple(x) for x in zip(*(t.split('|') for t in text[1:]),strict=True)]
        d={}
        if s.ch: d['chapter']=s.ch; s.ch=None
        d['refs']=list(refs)
        if unit: d['only']=list(s.units.setdefault(unit,[])); s.units[unit]+=refs
        if join:
            d['join']=[r for u in join.split() for r in s.units.pop(u)]
            if unit: s.units[unit]+=d['join']
        d.update({a:([b] if a=='plugs' and not isinstance(b,(list,tuple)) else b) for a,b in k.items()})
        if eye: d['eye']=list(eye)
        d['text']=[list(x) for x in zip(*map(s.line,text))]; s.st.append(d); return d
    # After a check: done() ends the first writing, then the step numbers are those of the checked version until save().
    def done(s):
        assert not s.units,s.units
        for x in s.st: terms(s.m,x['text'])
        s.cuts={}; s.final=True
    def re(s,n,i,*new):
        "line i of step n becomes these lines (tuples of four languages), or goes"
        t=s.st[n-1]['text']; assert 1<=i<=len(t[0]),(n,i)
        for l in range(4): t[l][i-1:i]=[x[l] for x in new]
    def before(s,n,i,t):
        for l in range(4): s.st[n-1]['text'][l].insert(i-1,t[l])
    def report(s,round=''):
        "corrected texts from texts/MODEL.json beside this file: {place: [line, line ...]}"
        return {k:[tuple(l) for l in v] for k,v in json.loads((W/'texts'/f'{s.m}{round}.json').read_text(encoding='utf8')).items()}
    def first(s,n,t):
        "put these words in front of line 1"
        for l in range(4): s.st[n-1]['text'][l][0]=t[l]+' '+s.st[n-1]['text'][l][0]
    def sub(s,l,a,b,*steps):
        "replace words in one language (0 en, 1 nb, 2 ru, 3 de), in these steps or everywhere"
        k=0
        for n in steps or range(1,len(s.st)+1):
            t=s.st[n-1]['text'][l]; had=len(re.findall(a,'\n'.join(t))); k+=had; assert had or not steps,(n,a,t)
            t[:]=[re.sub(a,b,x) for x in t]
        assert k,(a,'not found')
    def set(s,n,**k):
        for a,b in k.items():
            if b is None: s.st[n-1].pop(a,None)
            else: s.st[n-1][a]=b
    def cut(s,n,*parts): s.cuts[n]=parts  # step n becomes these: (dict of what to draw, line, line ...), a number = that line of the old step
    def next(s):
        "do the cuts; from here the numbers are those of the new steps"
        if not hasattr(s,'final'): s.done()
        for n in sorted(s.cuts,reverse=True):
            old=s.st[n-1]; new=[]
            for k,(d,*lines) in enumerate(s.cuts[n]):
                x={'chapter':old['chapter']} if k==0 and 'chapter' in old else {}
                t=[[old['text'][l][y-1] if isinstance(y,int) else y[l] for y in lines] for l in range(4)]
                new.append({**x,'refs':[],**d,'text':t})
            s.st[n-1:n]=new
        s.cuts={}
    def save(s,**more):
        s.next()
        b={**{k:v for k,v in s.old.items() if k!='steps'},**more,'steps':s.st}
        (M/s.m/'plan.json').write_text(json.dumps(b,ensure_ascii=False,indent=1)+'\n',encoding='utf8')
        left=[f'{n}.{i+1}' for n,t in enumerate(s.text,1) for i in range(len(t[0])) if (n,i+1) not in s.used]
        print(s.m,len(s.st),'steps',*(['| old sentences not used:',*left] if s.used else []))
LR=("Left and right are the robot's own, seen from behind.","Høyre og venstre er robotens egne, sett bakfra.","Лево и право указаны для самого робота, если смотреть сзади.","Links und rechts gelten vom Roboter aus, von hinten gesehen.")
