"""Generate reader files, CAD pictures and socket visibility measurements."""
from pathlib import Path
import json,sys
from PIL import Image
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
sys.path.insert(0,str(ROOT/'cad'))
from vehicles import generate as v
import step_plan
import numpy as np
sys.path.insert(0,str(ROOT/'cad/vehicles'))
from vehicles.connectors import append_wiring


plan,rows,frames=step_plan.load(HERE)
parts={k:v.placement(row) for k,row in rows.items()}
guide=HERE.parent/'guide'
draft=ROOT/'build'/HERE.parent.name
draft.mkdir(exist_ok=True,parents=True)
(draft/'steps').mkdir(exist_ok=True)
i=plan['brick']
parts[i]=('95646c01', *parts[i][1:])
meta=Image.Exif()
meta[0x8298]='Drawn by Brick Studio • Andrey Chesnokov • CC BY-SA 4.0 • LDraw.org CC BY 2.0 and 4.0'
def save(im,name):
    im.save(guide/(name+'.webp'),quality=92,exif=meta)
def write(path,data):
    path.write_text(json.dumps(data,indent=2,ensure_ascii=False)+'\n')
reader=step_plan.reader(plan,rows)
write(guide/'model.json',reader)
def extras(kind):
    from battery_views import power_panel
    from assembly import shift
    if kind=='lift':
        a,c,m=parts[92]
        rest=[(*parts[k],False) for k in parts if k!=92 and k<=175]
        panel=v.trim(v.draw.straight(rest+[(a,c,shift(0,-45,-172)@m,True)],[.77,-.5,-1],1450,1350))
        return v.beside(panel,power_panel(draft/name,m,opening=True))
    if kind=='unlock':
        a=[]
        for k in (131,132,133,134,135,136,137,138,151,152,153,154,155,156,157,158,10,11,49,50,85,21,60,*range(176,188)):
            p,c,m=parts[k]
            if k>=184:m=shift(0,-86,0)@m
            elif k>=176:m=shift(0,94,0)@m
            a.append((p,c,m,k>=176))
        return v.trim(v.draw.straight(a,[.24,-.28,1],1350,1040))
    if kind=='lambda':
        items=[(*parts[k],True) for k in step['draw']]
        return v.trim(v.draw.straight(items,[1,-.08,.08],1520,1100))

trays=[]
missing=[]
for n,f in enumerate(frames,1):
    step=f.step
    row=reader['steps'][n-1]
    counts={a:int(b) for a,b in (x.split(':') for x in row['parts'].split())}
    for key in counts:
        assert (ROOT/'studio/guides/own/parts'/(key+'.webp')).exists(),key
    name=f'steps/{n:02}.png'
    trays.append(dict(parts=counts,text=row['text'],pictures=[name]))
    if len(sys.argv)>1 and str(n) not in sys.argv[1:]:continue
    settings=plan['drawing'].get(step['id'],{})
    scene=v.view(f,parts,settings)
    if scene[-1]:missing.append((n,scene[-1]))
    kind=step['id']
    if kind in ('lift','lambda','unlock'):
        image=extras(kind)
    else:
        image=v.draw_step(draft/name,plan,parts,f,settings,scene,False)
    if kind=='remove':
        plan2={**plan,'routes':{k:{**r,'ends':[1]} for k,r in plan['routes'].items()}}
        image=append_wiring(image,plan2,parts,['3','2','B','C'],[],unplug=True)
    if step["id"].startswith("lead-"):
        image=append_wiring(image,plan,parts,[step["routes"][-1]],None)
    if kind=='index':
        # The ball sits 3 mm above the floor through the keying operation.
        shim=[]
        pts=[[x,y,z] for x in [-55,55] for y in [62.5,70] for z in [-360,-280]]
        for a,b,c,g in [(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]:
            shim+=[[pts[a],pts[b],pts[c]],[pts[a],pts[c],pts[g]]]
        v.draw.TUBE['shim.dat']=(np.array(shim),np.full(len(shim),16))
        panel=[(*parts[k],k>=176 or k in (136,156)) for k in (10,11,28,49,50,67,88,89,90,91,25,64,171,172,131,132,133,134,135,136,137,138,151,152,153,154,155,156,157,158,*range(176,184))]
        panel+=[('shim',14,np.eye(4),True)]
        image=v.stack(image,v.framed(v.trim(v.draw.straight(panel,[1,.015,.045],1250,540))))
    if kind=='lock':
        detail=[(*parts[k],k in (185,187)) for k in [151,155,156,157,158,177,180,181,183,185,187]]
        image=v.stack(image,v.framed(v.trim(v.draw.straight(detail,[1,-.02,.10],980,580))))
    image.save(draft/name)
    save(image,str(n))
write(draft/'reader.json',dict(kit='45544',steps=trays))
spec=plan['cover']
scene=[parts[k] for k in spec['refs']]+v.cables(plan,spec,parts)
save(v.trim(v.draw.straight([(*a,True) for a in scene],spec['eye'],1650,1200)),'cover')
if missing:raise ValueError(missing)
