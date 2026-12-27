"""stale.py MODEL [--mark a-b ...]: list the steps whose drawing no longer fits plan.json (parts, views or numbers changed since it was drawn), as ranges.
--mark remembers the given steps as freshly drawn. draw.sh does that, so `draw.sh MODEL N stale` draws only what changed."""
import hashlib, json, sys
from pathlib import Path
M=Path(__file__).resolve().parents[3] / Path('cad/lessons/geometry/models'); K=Path(__file__).resolve().parents[3] / Path('tools/step-drawings/planner/keys')
m=sys.argv[1]; b=json.loads((M/m/'plan.json').read_text(encoding='utf8')); src=(M/m/b.get('source','author.ldr')).read_bytes()
sights=json.loads((M/m/'sights.json').read_text()) if (M/m/'sights.json').is_file() else {}
STYLE='rings 2'  # change this when the way of drawing changes
seen=[]; now={}
for n,s in enumerate(b['steps'],1):
    k={a:v for a,v in s.items() if a not in ('text','page','chapter','note','cables')}
    name=' '.join(map(str,s['refs']))+' + '+' '.join(map(str,s.get('join',[])))+' + '+' '.join(s.get('plugs',[]))+''.join(f' {x} {ids}' for x in ('off','back') for ids,*_ in s.get(x,[]))  # as label() in buildsteps.py
    k=json.dumps([k,seen,b.get('fix'),b.get('add'),STYLE,sights.get(name)],sort_keys=True).encode()+src
    now[str(n)]=hashlib.sha1(k).hexdigest() if s.get('own',True) else 'none'
    seen=seen+s['refs']
K.mkdir(exist_ok=True); f=K/f'{m}.json'; old=json.loads(f.read_text()) if f.is_file() else {}
if '--mark' in sys.argv:
    want=sys.argv[sys.argv.index('--mark')+1:] or [f'1-{len(now)}']
    for r in want:
        a,_,z=r.partition('-')
        for n in range(int(a),int(z or a)+1): old[str(n)]=now.get(str(n))
    f.write_text(json.dumps(old))
else:
    bad=[int(n) for n,k in now.items() if k!='none' and (old.get(n)!=k or not (M/m/'steps'/f'{m}-step-{int(n):02d}.png').is_file())]
    out=[]
    for n in bad:
        if out and out[-1][1]==n-1 and n-out[-1][0]<6: out[-1][1]=n
        else: out.append([n,n])
    print(*(f'{a}-{z}' for a,z in out))
