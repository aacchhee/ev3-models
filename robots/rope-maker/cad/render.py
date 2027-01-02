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
from layout import tracks, layout, knot, fold, platform, surfaces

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
def dressing():
    extras=[]
    # A card fastened to the side of the sled and three yarn centrelines.
    for i,(x,y,u,w,colour) in enumerate([(-40,0,-17.32,10,4),(0,-40,0,-20,1),(40,0,17.32,10,2)]):
        pts=[[x,y,-90],[x,y,-115],[(x+u)/2,(y+w-13.5)/2,-420],[u,w-13.5,-760],[u,w-13.5,-777],[0,-2.5,-990]]
        extras.append((v.draw.tube('strand'+str(i),pts,2.5,0),colour,np.eye(4)))
    extras += surfaces()
    a,b,c,d=[[x,y,-977] for x,y in [(87,36.5),(287,36.5),(287,-113.5),(87,-113.5)]]
    v.draw.TUBE['target.dat']=(np.array([[a,b,c],[c,d,a]]),np.full(2,16))
    extras.append(('target',14,np.eye(4)))
    return extras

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
    if kind in ('fold','shoe'):
        image=fold(kind=='shoe')
    elif kind in ('base','lane','scales'):
        sled=[parts[k] for k in plan['loose'][0]]
        if kind!='base':
            sled+=dressing()[-1:]
        image=platform(sled,kind)
    elif kind == 'bed':
        from layout import bed
        image=bed()
    elif kind in ('flag','drum','size','mount','post','line','gate','reset','run','cut'):
        from layout import drive
        image=drive(kind, parts)
        if kind=='gate':
            image=v.beside(v.draw_step(draft/name,plan,parts,f,settings,scene,False),image)
    elif kind=='rope':
        from layout import released
        image=released()
    elif kind=='channel':
        image=tracks(False)
    elif kind=='lips':
        image=tracks()
    elif kind in ('card','table'):
        image=layout([parts[k] for k in step['draw']]+surfaces(False,False)+dressing()[-1:],kind)
    elif kind=='tie-off':
        image=knot(True)
    elif kind in ('load','start'):
        image=knot(False,kind=='start')
    elif kind != 'thread':
        image=v.draw_step(draft/name,plan,parts,f,settings,scene,False)
    if step["id"].startswith("lead-"):
        image=append_wiring(image,plan,parts,[step["routes"][-1]])
    if step["id"]=="thread":
        placed=[parts[k] for k in plan["cover"]["refs"]]+v.cables(plan,step,parts)+dressing()
        image=v.trim(v.draw.straight([(*a,True) for a in placed],step["eye"],1650,1200))
        detail=v.trim(v.draw.straight([(*parts[k],True) for k in (67,)],[0,0,-1],480,500))
        from PIL import ImageDraw
        pen=ImageDraw.Draw(detail)
        # Both details look from the sled back to the head.
        for x,y,colour in ((-.866,.5,"#c2262b"),(0,-1,"#176acc"),(.866,.5,"#138849")):
            a,b=detail.width*(.5+x*.31),detail.height*(.5+y*.31)
            pen.ellipse((a-29,b-29,a+29,b+29),fill=colour,outline="white",width=4)
        # Look back from the yarn at all three eyes without the sled in front.
        head=[(*parts[k],True) for k in range(1,44)]
        lo,hi=v.draw.frame(head,[0,0,-1])
        scale=min(750/(hi[0]-lo[0]),500/(hi[1]-lo[1]))
        head=v.draw.straight(head,[0,0,-1],780,530)
        pen=ImageDraw.Draw(head)
        for x,y,colour in ((-40,0,"#c2262b"),(0,-40,"#176acc"),(40,0,"#138849")):
            a,b=(np.array([x,y])-(lo+hi)/2)*scale+[390,265]
            pen.ellipse((a-18,b-18,a+18,b+18),fill=colour,outline="white",width=4)
        head=v.trim(head)
        side=Image.new('RGB',(max(head.width,detail.width),head.height+detail.height+20),'white')
        side.paste(head,((side.width-head.width)//2,0))
        side.paste(detail,((side.width-detail.width)//2,head.height+20))
        image=v.beside(image,side)
    image.save(draft/name)
    save(image,str(n))
write(draft/'reader.json',dict(kit=45544,steps=trays))
spec=plan['cover']
scene=[parts[k] for k in spec['refs']]+v.cables(plan,spec,parts)+dressing()
save(v.trim(v.draw.straight([(*a,True) for a in scene],spec['eye'],1650,1200)),'cover')
if missing:raise ValueError(missing)
