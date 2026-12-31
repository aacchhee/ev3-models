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
        a,c,m=parts[169]
        rest=[(*parts[k],False) for k in parts if k!=169]
        panel=v.trim(v.draw.straight(rest+[(a,c,shift(0,-167,0)@m,True)],[.77,-.5,-1],1450,1350))
        return v.beside(panel,power_panel(draft/name,m,opening=True))
    if kind=='mechanism':
        items=[(*parts[k],True) for k in step['draw']]
        return v.trim(v.draw.straight(items,[.56,-.34,1],1520,1100))

def shoulder_marks():
    # Six white patches at each outside edge. Keep the flat central band clear.
    mesh=[]
    for sign in (-1,1):
        for t in np.arange(6)*np.pi/3:
            def point(a,x,r):
                return [sign*(163.6+x),-r*np.cos(a),r*np.sin(a)]
            section=[(24,70.6),(33,70.6),(35.6,68.4),(35.6,60.4)]
            for u,w in zip(section,section[1:]):
                for a in np.arange(-2,2)*.036+t:
                    b=a+.036
                    mesh.extend([[point(a,*u),point(b,*u),point(b,*w)],
                                 [point(a,*u),point(b,*w),point(a,*w)]])
    v.draw.TUBE['markers.dat']=(np.array(mesh),np.full(len(mesh),15))
    return 'markers',15,np.eye(4),True


def spacing():
    # Near-side reference, looking squarely along the wheel axle.
    near=[(*parts[k],True) for k in (17,18,33,34)]
    return v.framed(v.trim(v.draw.straight(near+[shoulder_marks()],[1,.001,.001],740,740)))


def raised(active,eye):
    # Two equal cheeks bonded to a base. The ball and tyres hang clear.
    mesh=[]
    def block(x,y,z,w,h,l):
        ps=[[x+i*w,y+j*h,z+k*l] for i in (0,1) for j in (0,1) for k in (0,1)]
        for a,b,c,d in ((0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)):
            mesh.extend([[ps[a],ps[b],ps[c]],[ps[a],ps[c],ps[d]]])
    for x in (-70,70):
        block(x-10,10,-175,20,90,195)
    block(-160,100,-260,320,15,345)
    v.draw.TUBE['stand.dat']=(np.array(mesh),np.full(len(mesh),16))
    cables=v.cables(plan,{'routes':['B','3','2'] if active else ['3','2']},parts)
    scene=[(*part,True) for part in list(parts.values())+cables]
    scene.append(shoulder_marks())
    scene.append(('stand',14,np.eye(4),True))
    return v.trim(v.draw.straight(scene,eye,1520,1320))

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
    if kind in ('complete','floor-test'):
        live=kind=='floor-test'
        image=raised(live,[-.96,-.28,-.64] if live else [1,-.29,.63])
        if not live:
            image=v.stack(image,v.beside(v.framed(raised(False,[.5,.55,-1])),spacing()))
        lead={**plan,'routes':{'B':{**plan['routes']['B'],'ends':[0,1]}}}
        image=append_wiring(image,lead,parts,['B'],[],unplug=not live)
    elif kind=='measure':
        image=v.trim(v.draw.straight([(*p,True) for p in list(parts.values())+v.cables(plan,step,parts)]+[shoulder_marks()],[.4,-1,-.45],1540,1220))
    elif kind in ('lift','mechanism'):
        image=extras(kind)
    else:
        if settings.get("vertical"):
            # Keep each view full width on narrow readers.
            main={k:x for k,x in settings.items() if k not in ("section","rechargeable")}
            panels=[]
            for eye in scene[4]:
                single=(*scene[:1],scene[1].copy(),*scene[2:4],[eye],scene[5])
                panels.append(v.draw_step(draft/name,plan,parts,f,main,single,False))
            if "section" in settings:
                panels.append(v.framed(v.section(settings["section"],parts)))
            if settings.get("rechargeable"):
                from battery_views import power_panel
                panels.insert(0,v.framed(power_panel(draft/name,parts[169][2])))
            image=v.stack(*panels)
        else:
            image=v.draw_step(draft/name,plan,parts,f,settings,scene,False)
    if kind in ('check-a','check-b'):
        # Inside face of the catch, with both gears still on the axle.
        ids = (19,21,22,23,173) if kind=='check-a' else (35,37,38,39,174)
        inside = 1 if kind=='check-a' else -1
        detail=v.trim(v.draw.straight([(*parts[k],True) for k in ids],[inside,-.08,.05],900,840))
        image=v.stack(image,v.framed(detail))
    if kind=='mesh':
        # Show the two 16-tooth gears in their seated positions from the right.
        seated=[(*parts[k],True) for k in (3,5)]
        detail=v.trim(v.draw.straight(seated,[1,-.13,-.08],760,460))
        image=v.stack(image,v.framed(detail))
    if kind=='gyro-pins':
        # Locate the 13-hole outer rail before zooming in on the two sockets.
        left=[(*parts[k],k==76) for k in f.before]
        holes=[(parts[k][2][:3,3],"ring") for k in (170,171)]
        locator=v.trim(v.draw.straight(left,step["eye"],1250,820,marks=holes))
        image=v.stack(v.framed(locator),image)
    if kind=='remove':
        plan2={**plan,'routes':{k:{**r,'ends':[0,1]} for k,r in plan['routes'].items()}}
        image=append_wiring(image,plan2,parts,['3','2','B'],[],unplug=True)
    if step["id"].startswith("lead-"):
        image=append_wiring(image,plan,parts,[step["routes"][-1]],None)
    image.save(draft/name)
    save(image,str(n))
write(draft/'reader.json',dict(kit='45544',steps=trays))
spec=plan['cover']
scene=[parts[k] for k in spec['refs']]+v.cables(plan,spec,parts)
save(v.trim(v.draw.straight([(*a,True) for a in scene],spec['eye'],1650,1200)),'cover')
if missing:raise ValueError(missing)
