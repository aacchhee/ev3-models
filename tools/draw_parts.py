import json,subprocess,sys,tempfile
from pathlib import Path
base=Path('cad/bonus/geometry/models'); sys.path.insert(0,str(base))
from fieldguide import library, prepare
arch=Path('build/parts/arch'); prepare.BUILD=arch; out=Path('build/parts/out')
arch.mkdir(parents=True, exist_ok=True)
out.mkdir(parents=True, exist_ok=True)
need=sys.argv[1:]  # such as 2780-0 32316-4
with tempfile.TemporaryDirectory(dir=arch) as w:
    names,_=library(out,{n.split('-')[0]+'.dat' if W else n.split('-')[0] for n in need for W in [0]},Path(w).name+'/')
    q=[['part-'+n+'.png',[-.68,-.6,1],[[n.split('-')[0],int(n.split('-')[1]),[0,0,0],[1,0,0,0,1,0,0,0,1]]],0,240] for n in need]
    subprocess.run(['node',str(base/'fieldplates.cjs'),str(Path(w)/'cad.json'),str(out)],input=json.dumps([dict(Source='https://library.ldraw.org/',Copyright='Brick Studio',License='LDraw parts CC BY',Description='Part'),q]).encode(),check=True)
