# Part pictures, and a whole rubber belt from the links in a model.
import json,subprocess,sys,tempfile
from pathlib import Path
base=Path('cad/bonus/geometry/models'); sys.path.insert(0,str(base))
from fieldguide import library, prepare
arch=Path('build/parts/arch'); prepare.BUILD=arch; out=Path('build/parts/out')
arch.mkdir(parents=True, exist_ok=True)
out.mkdir(parents=True, exist_ok=True)
need=sys.argv[1:]
rows=[l.split() for l in Path('cad/bonus/geometry/models/robodoz3r/model.ldr').read_text().splitlines() if '53992k0' in l]
rows=[r for r in rows if float(r[2])>0]; assert len(rows)==36
c=[(min(float(r[i]) for r in rows)+max(float(r[i]) for r in rows))/2 for i in (2,3,4)]
belt=[[r[14][:-4],256,[float(r[i+2])-c[i] for i in range(3)],[float(x) for x in r[5:14]]] for r in rows]
with tempfile.TemporaryDirectory(dir=arch) as w:
    names,_=library(out,{n.split('-')[0] for n in need}|{'53992k01'},Path(w).name+'/')
    q=[['part-'+n+'.png',[-.68,-.6,1],[[n.split('-')[0],int(n.split('-')[1]),[0,0,0],[1,0,0,0,1,0,0,0,1]]],0,240] for n in need]
    q.append(['part-53992-256.png',[-.9,-.5,.45],belt,0,240])
    subprocess.run(['node',str(base/'fieldplates.cjs'),str(Path(w)/'cad.json'),str(out)],input=json.dumps([dict(Source='https://library.ldraw.org/',Copyright='Brick Studio',License='LDraw parts CC BY',Description='Part'),q]).encode(),check=True)
