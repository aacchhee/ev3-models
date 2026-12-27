"""show.py MODEL n n ... [-l 0123] : a step of the current plan: parts, moves and text lines (0 en, 1 nb, 2 ru, 3 de)"""
import json,sys
m=sys.argv[1]; L='0'
a=sys.argv[2:]
if '-l' in a: i=a.index('-l'); L=a[i+1]; del a[i:i+2]
M=f'cad/lessons/geometry/models/{m}/'
st=json.load(open(M+'plan.json'))['steps']
rows=[l.split(None,14) for l in open(M+'author.ldr',encoding='utf-8-sig') if l.startswith('1 ')]
book=json.load(open(M+'plan.json'))
def r(i):
    if not isinstance(i,int) or i>len(rows): return str(i)
    f=rows[i-1]; return f"{i}:{f[14].strip()[:-4]}/{f[1]}@{','.join(str(round(float(x))) for x in f[2:5])}"
for n in (int(x) for x in a):
    s=st[n-1]; print(f'#{n}',' '.join(map(r,s['refs'])),{k:v for k,v in s.items() if k not in('refs','text','chapter','only')},'only' if 'only' in s else '')
    for l in map(int,L):
        for i,t in enumerate(s['text'][l],1): print(f'   {l}.{i} {t}')
