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
from assembly import shift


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
def directions(items,eye,moves,marks=(),w=1260,h=860):
    """Project movement arrows on a close view, in the same frame as its geometry."""
    from PIL import ImageDraw
    lo,hi=v.draw.frame(items,eye)
    scale=min((w-30)/(hi[0]-lo[0]),(h-30)/(hi[1]-lo[1]))
    image=v.draw.straight(items,eye,w,h,marks=marks)
    pen=ImageDraw.Draw(image)
    def xy(point):
        return ((v.draw.camera(eye)@np.array(point))[:2]-(hi+lo)/2)*scale+[w/2,h/2]
    for start,end in moves:
        a,b=xy(start),xy(end)
        u=(b-a)/np.linalg.norm(b-a)
        t=b-30*u
        n=np.array([-u[1],u[0]])*15
        pen.line([tuple(a),tuple(t)],fill='white',width=16)
        pen.line([tuple(a),tuple(t)],fill='#008257',width=10)
        pen.polygon([tuple(t+n),tuple(b),tuple(t-n)],fill='#008257')
    return v.trim(image)


def caster_piece(k,dx,prior):
    """The inside face before sliding one loose block between the rails."""
    old=[(*parts[j],False) for j in [28,67]+prior]
    top=k in (25,171)
    if top:
        old.append((*parts[89],False))
    for j in (90,91):
        a,c,m=parts[j]
        old.append((a,c,shift(dx,0,0)@m,False))
    show=[k,89] if k==88 else [k]
    offset=-75 if top else 83 if k==88 else 60
    x=parts[k][2][0,3]
    for j in show:
        a,c,m=parts[j]
        old.append((a,c,shift(0,offset,0)@m,True))
    target=[(np.array([x+10,offset,z]),'ring') for z in (-340,-300)]
    return directions(old,[.97,.32,-.84],
           [([x,offset+14 if top else offset-14,-320],[x,-10 if top else 10,-320]),([dx-33,0,-340],[dx-75,0,-340])],target)


def paths():
    # Side view at 105. Forward to the right, positive y down.
    from PIL import ImageDraw
    from math import cos, sin, radians, hypot, sqrt, atan2, acos, tau
    def linkage(w):
        x,y=2*cos(w),2*sin(w)
        u,t=7-x,-4-y
        a=sqrt(144/(u*u+t*t)-1)
        grip=(7+t*a,-4-u*a)
        dx,dy=grip[0]-3,grip[1]+11
        shaft=atan2(dy,dx)+acos(hypot(dx,dy)/4)
        return [(2*cos(shaft),2*sin(shaft)),(dx,dy),(x,y)],shaft
    start=linkage(0)[1]
    def pose(hand):
        lo,hi=0.,tau
        for _ in range(30):
            mid=(lo+hi)/2
            if (start-linkage(mid)[1])%tau < hand:lo=mid
            else:hi=mid
        return mid
    angles=[0.,pose(tau/4),pose(tau/2)]
    im=Image.new('RGB',(1680,616),'white')
    d=ImageDraw.Draw(im)
    ink='#192f43'
    for i,(col,label) in enumerate([('#c02730','90° + 90°'),('#92610c',''),('#243746','117° + 83°')]):
        cx=280+560*i
        def pt(w):
            x,y=linkage(w)[0][i]
            return round(cx+80*x),round(272+80*y)
        def line(a,b,colour,width):
            d.line([pt(a+(b-a)*k/360) for k in range(361)],fill=colour,width=width,joint='curve')
        line(0,tau,'#a5b7c7',9)
        line(0,angles[2],col,14)
        if i!=1:
            d.line([pt(0),(cx,272)],fill=col,width=26)
            d.ellipse((cx-12,260,cx+12,284),fill='white',outline=ink,width=4)
        for j,w in enumerate(angles):
            x,y=pt(w)
            d.ellipse((x-39,y-39,x+39,y+39),fill='white',outline=col,width=7)
            d.text((x,y),str(j),font=v.draw.F(46),fill=col,anchor='mm')
        d.text((cx,567),label,font=v.draw.F(51),fill=ink,anchor='mm')
    return im

def extras(kind):
    from battery_views import power_panel
    from assembly import shift
    if kind=='lift':
        a,c,m=parts[92]
        rest=[(*parts[k],False) for k in parts if k!=92 and (k<=175 or k==188)]
        lifted=rest+[(a,c,shift(0,-45,0)@m,True)]
        pins=[(parts[k][2][:3,3],'ring') for k in (34,38,73,77)]
        first=directions(lifted,[.76,-.25,-1],[([100,-98,-312],[100,-149,-312])],pins)
        out=rest+[(a,c,shift(0,-45,-172)@m,True)]
        second=directions(out,[.9,-.48,-1],[([138,-154,-287],[138,-154,-399])],pins)
        return v.stack(v.beside(first,second),power_panel(draft/name,m,opening=True))
    if kind=='unlock':
        fixed=[(*parts[k],False) for k in (131,132,133,134,135,136,137,138,140,
                                           151,152,153,154,155,156,157,158,160,10,11,49,50,85,21,60)]
        a=fixed+[(*parts[k],False) for k in range(176,184)]
        b=fixed.copy()
        for k in range(176,188):
            p,c,m=parts[k]
            side=1 if m[0,3]>0 else -1
            if k>=184:
                a.append((p,c,shift(0,-80,0)@m,True))
                m=shift(106*side,-80,-44)@m
            else:
                m=shift(95*side,0,0)@m
            b.append((p,c,m,True))
        up=[([x,-16,20],[x,-78,20]) for x in (-160,160)]
        path=[]
        for side in (-1,1):
            path.extend([([side*160,-84,20],[side*160,-84,-24]),
                         ([side*166,-84,-24],[side*250,-84,-24]),
                         ([side*179,45,20],[side*245,45,20])])
        return v.stack(directions(a,[.20,-.18,1],up),
                       directions(b,[.38,-.55,1],path))
    if kind=='lambda':
        items=[(*parts[k],True) for k in step['draw']]
        return v.stack(v.trim(v.draw.straight(items,[1,-.08,.08],1520,1100)),v.framed(paths()))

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
    # Already threaded shafts start at the previous insertion depth.
    posed=parts.copy()
    for key,delta in (f.start_offsets or f.end_offsets).items():
        part,colour,m=parts[key]
        posed[key]=(part,colour,shift(*delta)@m)
    scene=v.view(f,posed,settings)
    if scene[-1]:missing.append((n,scene[-1]))
    kind=step['id']
    if kind in ('wheel-axle-a','wheel-axle-b'):
        old,new,marks,arrows,eyes,_=scene
        live=([], [(*r,np.zeros(3)) for r in old]+new, marks, arrows, eyes, [])
        image=v.draw_step(draft/name,plan,parts,f,settings,live,False)
    elif kind in ('lift','lambda','unlock'):
        image=extras(kind)
    else:
        image=v.draw_step(draft/name,plan,parts,f,settings,scene,False)
    if kind in ('eyes','cheeks','axles'):
        # Isolate the front, with the two axles stopped at the previous
        # face until the next part is in line. Show the actual seated depth.
        key,dy,dx,after,added={
            'eyes':(61,75,90,70,[61]),
            'cheeks':(85,-104,70,50,[61,85]),
            'axles':(22,75,50,0,[61,85,22])
        }[kind]
        context=[(*parts[k],False) for k in [21,60]+added[:-1]]
        before=context.copy()
        for k in (86,87):
            p,c,m=parts[k]
            before.append((p,c,shift(dx,0,0)@m,False))
        p,c,m=parts[key]
        x=m[0,3]
        before.append((p,c,shift(0,dy,0)@m,True))
        face=1 if dy>0 else -1
        approach=directions(before,[.91,.34*face,-.62 if key==85 else 1],
            [([x,-60+dy-10*face,140],[x,-60+13*face,140]),
             ([dx+72,-60,160],[dx+37,-60,160])],
            [(np.array([x+10,-60+dy,z]),'ring') for z in (120,160)])
        detail=v.section(dict(axle=86,pins=[87],parts=[21,60]+added,
            eye=[0,-1,0.01],size=[920,410],scale=4,offset=[after*.5,20]),{
            k:(a,c,shift(after,0,0)@m if k in (86,87) else m)
            for k,(a,c,m) in parts.items()})
        if kind=='eyes':
            # Start with the bare rail. The spacer comes from below afterwards.
            early=step_plan.Frame(dict(step,refs=[86,87],fixed=[]),[21,60],[([86,87],[162,0,0])],[21,60,86,87])
            first=v.view(early,parts,{})
            image=v.draw_step(draft/name,plan,parts,early,{},first,False)
        if kind=='axles':
            marks=[(np.array([-40,-60,z]),'ring') for z in (120,160)]
            image=v.trim(v.draw.straight(before,[-1,.42,.55],1130,800,marks=marks))
        image=v.stack(image,v.beside(approach,v.framed(detail)))
    if kind in ('caster-right','fit-caster','rear-axles'):
        # Look along the frame at the actual stopped tips. The two
        # leading beams are transparent to expose the axle section.
        sides=[28,67,172,64,88,25,171]
        layers=[(140,[]),(120,[172]),(100,[172,64])] if n==27 else (
            [(80,[172,64,88])] if n==28 else [(60,[172,64,88,25]),(0,[172,64,88,25,171])])
        band=[]
        moving={27:[0,172,64],28:[88],29:[25,171]}[n]
        for index,(dx,added) in enumerate(layers):
            frame=[(*parts[k],False) for k in sides if k in [28,67]+added]
            for key in (90,91):
                part,colour,m=parts[key]
                frame.append((part,colour,shift(dx,0,0)@m,True))
            a=v.trim(v.draw.straight(frame,[.03,-1,-.21],1090,620,
                marks=[(np.array([dx-90,0,z]),'ring') for z in (-340,-300)]))
            k=moving[index]
            if not k:
                band.append(v.framed(a))
                continue
            approach=caster_piece(k,{172:140,64:120,88:100,25:80,171:60}[k],added[:-1])
            band.append(v.stack(approach,v.framed(a)))
        row=band[0]
        for panel in band[1:]:
            row=v.beside(row,panel)
        image=v.stack(image,row)
    if kind=='remove':
        plan2={**plan,'routes':{k:{**r,'ends':[1]} for k,r in plan['routes'].items()}}
        image=append_wiring(image,plan2,parts,['3','2','B','C'],[],unplug=True)
    if step["id"].startswith("lead-"):
        image=append_wiring(image,plan,parts,[step["routes"][-1]],None)
    if kind=='lead-b':
        lead=v.cables(plan,{'routes':['B']},parts)
        support=[(*parts[k],False) for k in [40,41,42,100,93]]
        support.extend((*item,True) for item in lead)
        inset=v.trim(v.draw.straight(support,[.85,-.55,-1],1050,620,
                     marks=[(np.array([90,-225,-192]),'ring')]))
        image=v.beside(image,v.framed(inset))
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
