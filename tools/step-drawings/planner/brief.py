"""brief.py MODEL [from-to]: the old plan in short: parts by name and place, English sentences by number."""
import json,sys
from collections import defaultdict
from planlib import *
p=Plan(sys.argv[1]); a,b=(map(int,sys.argv[2].split('-')) if len(sys.argv)>2 else (1,999))
NAMES={'2780':'pin','6558':'pin3','43093':'axpin','3673':'greypin','4274':'halfpin','32054':'stoppin','11214':'axpin3','99773':'?','3713':'bush','32123b':'halfbush','4265c':'halfbush','99455':'medmotor','99535c01':'medmotor','95658':'motor','99550c01':'motor','99617c01':'hub'}
rows=[l.split() for l in (M/p.m/'author.ldr').read_text().splitlines() if l[:2]=='1 ']
rows+=[l.split() for _,l in p.old.get('add',[])]
def name(r):
    f=rows[r-1]; q=f[-1][:-4]; return f"{r}:{NAMES.get(q,q)}/{f[1]}@"+','.join(str(round(float(v))) for v in f[2:5])
for n,(st,t) in enumerate(zip(p.old['steps'],p.text),1):
    if not a<=n<=b: continue
    print(f"#{n}",'['+st['chapter'][0]+']' if 'chapter' in st else '','only' if st.get('only') is not None else '','JOIN '+','.join(map(str,st['join'])) if st.get('join') else '',{k:v for k,v in st.items() if k in('cables','away')} or '')
    print('  ',' '.join(map(name,st['refs'])))
    for i,x in enumerate(t[0],1): print(f'   {n}.{i} {x}')
