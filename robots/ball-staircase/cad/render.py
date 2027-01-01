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
from paper import pieces, diagram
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
# 54725 defines the cylindrical wall to 28 LDU and the socket mouth
# at the end of its 2 LDU chamfer. Mark the face of the rotating hub.
base_marks = v.socket_marks.marks
def hub_marks(library, rows, shifts, joints):
    marks = base_marks(library, rows, shifts, joints)
    return [(point + normal*2 if socket.part == '95658' and
             normal[0] > .99 and socket.centre[1] == 180 else point, normal, socket)
            for point, normal, socket in marks]
v.socket_marks.marks = hub_marks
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
    if kind=="lift":
        a,c,m=parts[134]
        rest=[(*parts[k],False) for k in parts if k!=134]
        panel=v.trim(v.draw.straight(rest+[(a,c,m,True)],[.42,1,.28],1450,1350))
        return v.beside(panel,power_panel(draft/name,np.eye(4),opening=step["id"]=="lift"))
    if kind=='mechanism':
        items=[(*parts[k],True) for k in step['draw']]
        return v.trim(v.draw.straight(items,step["eye"],1520,1100))

def loaded_pose(parts):
    """Move from the assembly pose to 180 degrees, without moving the frame or plugs."""
    out=parts.copy()
    def move(ids,dy,dz,c=1.,s=0.):
        delta=np.array([[1,0,0,0],[0,c,-s,dy],[0,s,c,dz],[0,0,0,1.]])
        for key in ids:
            part,col,transform=parts[key]
            out[key]=(part,col,delta@transform)
    # Paired rocker tips and their two banks, followed by the rockers at their pins.
    move([4,11,15,17,*range(20,61)],39.93671348,.60772066)
    move([5,8,12,16,*range(61,110)],-39.93671348,-.60772066)
    move([2,9],0,0,.77842911,.62773252)
    move([6,13],8.8628356,-25.1093009,.77842911,.62773252)
    move([18],40.154064,.68709,.99999271,-.003818787)
    move([19],40,0)
    return out


trays=[]
missing=[]
for n,f in enumerate(frames,1):
    number=n
    step=f.step
    row=reader['steps'][n-1]
    counts={a:int(b) for a,b in (x.split(':') for x in row['parts'].split())}
    for key in counts:
        assert (ROOT/'studio/guides/own/parts'/(key+'.webp')).exists(),key
    name=f'steps/{n:02}.png'
    trays.append(dict(parts=counts,text=row['text'],pictures=[name]))
    if len(sys.argv)>1 and str(n) not in sys.argv[1:]:continue
    settings=plan['drawing'].get(step['id'],{})
    scene=v.view(f,loaded_pose(parts) if step['id'] in ('complete','marble') else parts,settings)
    if scene[-1]:missing.append((n,scene[-1]))
    kind=step['id']
    stage={'nets':109,'ramp':110,'aprons':132,'shelves':112,'curve':113,'straight':114,'stand':115,'walls':116,
           'feet':117,'lower':125,'path':117,'brace':134,'gate':118,'marble':119,'transfer':120,'clear':135,
           'check':127,'launch':129,'calibrate':130,'unfasten':128,'slide-off':124,'lift-return':126}
    if kind=="stand":
        image=v.stack(v.trim(diagram(115)),v.framed(v.trim(diagram(148))))
    elif kind in stage and stage[kind]>=124:
        image=v.trim(diagram(stage[kind]))
    elif kind in stage:
        n=stage[kind]
        items=pieces(v.draw,n,separate=kind in ("walls","feet"))
        if kind in ('shelves','path','marble','transfer'):
            items.extend((loaded_pose(parts) if n==119 else parts).values())
        if n in (112,115,116,117,118,119,120):
            eye=[-.19,-1,-.5] if n==119 else [.35,-.6,-1]
            image=v.trim(v.draw.straight([(*a,True) for a in items],eye,1520,1160))
            if n in (112,115,116,117,118,119,120):
                image=v.beside(image,diagram(n,positioning=kind=='feet'))
        else:
            image=v.trim(diagram(n))
    elif kind=='refit':
        image=extras('lift')
    elif kind in ('lift','mechanism'):
        image=extras(kind)
    else:
        if kind in ('lead-a','lead-1','complete'):
            scene[0].extend(pieces(v.draw,134 if kind=='complete' else 118))
        if kind=='brick':
            # Battery cover pivots about the brick in its own coordinate system.
            settings={**settings,'rechargeable':False}
        image=v.draw_step(draft/name,plan,parts,f,settings,scene,False)
        if kind=='brick':
            from battery_views import power_panel
            image=v.beside(power_panel(draft/name,np.eye(4)),image)
    if number in (89,95):
        from collections import namedtuple
        Rim=namedtuple('Rim', 'arm radius')
        side=-1 if number==89 else 1
        marks=[(np.array([90.*side,120.,float(z)]),np.array([float(side),0.,0.]),Rim(arm=None,radius=9)) for z in (120,240)]
        item=(*parts[134],np.zeros(3))
        body=v.draw.step(draft/name,None,[],[item],[side,-.19,0],rings=marks,W=1050,H=680,boxparts=[],
                         extra=[('1–4',[90*side,120,120],95*side,118),('A–D',[90*side,120,240],-95*side,118)])
        image=v.stack(v.framed(v.trim(body)),image)
    if number in (20,47,58,59,65):
        image=v.stack(image,v.framed(v.trim(diagram(number))))
    if number==116:
        image=v.stack(image,v.framed(v.trim(diagram(146))))
    if number==117:
        image=v.stack(image,v.framed(v.trim(diagram(136))))
    if number==115:
        image=v.stack(image,v.framed(v.trim(diagram(137))))
    if number in (120,125,126):
        image=v.stack(image,v.framed(v.trim(diagram({120:141,125:142,126:138}[number]))))
    if number==123:
        image=v.stack(image,v.beside(v.framed(v.trim(diagram(145))),v.framed(v.trim(diagram(144)))))
    if number in (124,140):
        image=v.stack(image,v.framed(v.trim(diagram(143))))
    if number==140:
        image=v.trim(diagram(147))
    if number==130:
        image=v.stack(image,v.framed(v.trim(diagram(149))))
    if number==132:
        image=v.stack(image,v.framed(v.trim(diagram(139))))
    if number in (128,134):
        # Along the drive shaft from the tread 4 end. Isolate the
        # motor, rod, pin and black foot in the actual loading pose.
        low=loaded_pose(parts)
        show=[(*low[k],k in (1,19,135)) for k in (1,18,19,135)]
        marks=[(np.array([x,y,-40.]),'ring') for x,y in ((-90,220),(-70,240))]
        close=v.trim(v.draw.straight(show,[1,0,0],850,1020,marks=marks))
        image=v.beside(image,close)
    if number in (128,135):
        image=v.stack(v.framed(v.trim(diagram(140))),image)
    if kind=='remove':
        plan2={**plan,'routes':{k:{**r,'ends':[1]} for k,r in plan['routes'].items()}}
        image=append_wiring(image,plan2,parts,["A"],[],unplug=True)

    if step["id"].startswith("lead-"):
        image=append_wiring(image,plan,parts,[step["routes"][-1]],None)
    image.save(draft/name)
    save(image,str(number))
write(draft/'reader.json',dict(kit='45544',steps=trays))
spec=plan['cover']
at_rest=loaded_pose(parts)
scene=pieces(v.draw,134)+[at_rest[k] for k in spec['refs']]+v.cables(plan,spec,parts)
save(v.trim(v.draw.straight([(*a,True) for a in scene],[.45,-.71,-1],1650,1200)),'cover')
if missing:raise ValueError(missing)
