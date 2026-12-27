import sys,json
sys.path.insert(0,'cad/bonus/geometry/models')
from render import stages
from pathlib import Path
g=stages(Path('cad/bonus/geometry/models/bobb3e/model.ldr'))
i=0;out=[]
for n,(_,rows) in enumerate(g,1):
    for r in rows:
        i+=1; out.append([i,n,*r])
        if n in (3,4,5,7,17,18): print(i,n,r[0],r[1],[round(v,1) for v in r[2]],[round(v,2) for v in r[3]] if n in(5,18) else '')
json.dump(out,open('parts.json','w'))
