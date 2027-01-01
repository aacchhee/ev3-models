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
                return [sign*(160+x),-r*np.cos(a),r*np.sin(a)]
            section=[(24,70.6),(33,70.6),(35.6,68.4),(35.6,60.4)]
            for u,w in zip(section,section[1:]):
                for a in np.arange(-2,2)*.036+t:
                    b=a+.036
                    mesh.extend([[point(a,*u),point(b,*u),point(b,*w)],
                                 [point(a,*u),point(b,*w),point(a,*w)]])
    v.draw.TUBE['markers.dat']=(np.array(mesh),np.full(len(mesh),15))
    return 'markers',15,np.eye(4),True


def cup_gauge(n):
    # Side section through one axle. The cup widens below the two holes.
    from PIL import ImageDraw
    canvas=Image.new('RGB',(1300,435),'white')
    d=ImageDraw.Draw(canvas)
    ink='#163d56'
    green='#007755'
    def pt(x,y): return 650+6*x,y
    def box(a,b,top,bottom,colour):
        d.rectangle([pt(a,top),pt(b,bottom)],fill=colour,outline=ink,width=4)
    def measure(a,b,text,y):
        for q in (a,b):d.line([pt(q,162),pt(q,y)],fill=green,width=4)
        d.line([pt(a,y),pt(b,y)],fill=green,width=5)
        d.text(pt((a+b)/2,y-35),text,fill=green,anchor='mm',font=v.draw.F(47))
    box(-10,10,158,282,'#65727b')
    box(-25,25,282,336,'#65727b')
    d.ellipse([pt(-21,298),pt(21,418)],fill='#bbc7cf',outline=ink,width=3)
    if n!=36:
        box(-40,-20,164,276,'#26333a')
        measure(-20,-10,'4 mm',80)
        if n==48:
            for left in (-80,-60):
                box(left,left+20,164,276,'#26333a')
            box(-90,-80,164,276,'#ffda43')
            box(20,40,164,276,'#26333a')
            measure(10,20,'4 mm',80)
    else:
        measure(-90,-10,'32 mm',80)
        measure(10,90,'32 mm',80)
    box(-90,90,200,240,'#dce6eb')
    return canvas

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
        block(x-10,9,-175,20,90,195)
    block(-160,99,-260,320,15,345)
    v.draw.TUBE['stand.dat']=(np.array(mesh),np.full(len(mesh),16))
    scene=[(*part,True) for part in parts.values()]
    scene.extend((*part,False) for part in v.cables(plan,{'routes':['3','2']},parts))
    if active:
        scene.extend((*part,True) for part in v.cables(plan,{'routes':['B']},parts))
    scene.append(shoulder_marks())
    scene.append(('stand',14,np.eye(4),True))
    return v.trim(v.draw.straight(scene,eye,1520,1320))

def selector(frame, right):
    # Rear view. Both side details look along the same axis with the nose
    # to the right. Only the free idlers and their arms change centres.
    from assembly import rotation
    pose=parts.copy()
    def turn(ids, angle, point):
        for key in ids:
            p,c,m=pose[key]
            pose[key]=(p,c,rotation(angle,'x',point)@m)
    if right:
        for arm,pin,idler,driver,angle in ((9,10,11,8,10.71),(25,26,27,24,-15.39)):
            turn([arm,pin,idler],angle,parts[driver][2][:3,3])
            # For the 8:24 pair the idler rotates by 4/3 of the swing
            # modulo tooth pitch for a whole number of driver teeth.
            turn([idler,pin],angle/3,pose[idler][2][:3,3])
        def phase(k):
            m=pose[k][2]
            return np.degrees(np.arctan2(m[2,0],m[1,0]))
        def offset(i,w):
            y,z=pose[i][2][1:3,3]
            return phase(i)+phase(w)-2*np.degrees(np.arctan2(-z,-y))
        # Seat the right output with the same tooth phase as the left
        # engaged pair. Advance the wheel in the forward direction.
        y,z=parts[11][2][1:3,3]
        contact=phase(11)-4*10.71/3+phase(15)-2*np.degrees(np.arctan2(-z,-y))
        turn(range(29,35),-((offset(27,31)-contact)%15),[0,0,0])
    side=1 if right else -1
    arrows=[([side*164,-82,-37],[side*164,-82,37]),
            ([25,-132,-20+side*24],[25,-132,-20-side*24])]
    body=[(*pose[k],np.zeros(3)) for k in frame.before]
    full=v.draw.step(draft/name,None,[],body,frame.step['eye'],arrows=arrows,
                     boxparts=[],W=1510,H=1000)
    panels=[]
    for ids in [(8,11,15),(24,27,31)]:
        section=[(*pose[k],True) for k in ids]
        panels.append(v.framed(v.draw.straight(section,[1,0,0],675,770)))
    return v.stack(v.trim(full),v.beside(*panels))

def axle_widths(n):
    """Read to the flat hub faces, with the full 12L axle in sight."""
    from PIL import ImageDraw
    spec=plan['drawing']['spindle']['section']
    pins={19:[],20:[7],21:[7,3]}[n]
    face=v.section(dict(spec,pins=pins),parts)
    out=Image.new('RGB',(1100,430),'white')
    out.paste(face,(0,0))
    pen=ImageDraw.Draw(out)
    ink='#006d59'
    def width(a,b,t):
        lo,hi=550+4*a,550+4*b
        for x in (lo,hi):
            pen.line((x,278,x,365),fill=ink,width=4)
        pen.line((lo,345,hi,345),fill=ink,width=4)
        pen.text(((lo+hi)/2,389),t,anchor='mm',font=v.draw.F(39),fill=ink)
    if n==19:
        width(-120,-30,'36 mm')
        width(30,120,'36 mm')
    else:
        width(-120,-60,'24 mm')
        width(-40,-30,'4 mm')
        if n==21:
            width(30,40,'4 mm')
            width(60,120,'24 mm')
    return v.framed(v.trim(out))


def pin_ends(k):
    # Compare the actual two ends before pushing the pin home.
    a,c,m=parts[k]
    x=m[0,3]
    out=[]
    side=-1 if x<0 else 1
    # Keep the collar and both ends outside the mating beam.
    # A nearby short beam provides a socket in the same orientation.
    from assembly import shift,rotation
    mate=45 if k==46 else 101 if k==102 else 40
    for wrong in (False,True):
        left=m.copy()
        if wrong:
            left=rotation(180,'y',m[:3,3].tolist())@left
        left=shift(side*66,0,0)@left
        scene=[(*parts[mate],False),(a,c,left,True)]
        eye=[.25*side,-.65,-1]
        if k==12:
            # Crop around the opening of the actual 15L rail.
            centre=v.draw.camera(eye)@np.array([-115.,-80.,20.])
            box=(centre[0]-65,centre[1]-36,5)
            pixels,_=v.draw.raster(scene,eye,650,365,box,2)
            shot=Image.fromarray(pixels.astype(np.uint8))
        else:
            shot=v.draw.straight(scene,eye,650,365)
        out.append(v.draw.tick(shot,not wrong,(14,14)))
    return v.beside(*out)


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
    if kind in ('web-a','web-b'):
        # The loose beam is new along with the two pins.
        old,new,marks,arrows,eyes,_=scene
        live=([], [(*r,np.zeros(3)) for r in old]+new, marks, arrows, eyes, [])
        image=v.draw_step(draft/name,plan,parts,f,settings,live,False)
    elif kind in ('switch','switch-back'):
        image=selector(f,kind=='switch-back')
    elif kind=='caps-a':
        # Fit the two retaining rings on the table before moving the unit.
        detail=step_plan.Frame(dict(step,join=[],eye=[-1,.42,-.52]),
                               step['join'],[([82,83],[-57,0,0])],step['join']+[82,83])
        entry=v.view(detail,parts,{})
        if entry[-1]:missing.append((n,entry[-1]))
        image=v.stack(v.draw_step(draft/name,plan,parts,detail,{},entry,False),
                      v.draw_step(draft/name,plan,parts,f,settings,scene,False))
    elif kind in ('complete','floor-test'):
        live=kind=='floor-test'
        image=raised(live,[-.96,-.28,-.64] if live else [1,-.29,.63])
        if not live:
            image=v.stack(image,v.beside(v.framed(raised(False,[.5,.55,-1])),spacing()))
        lead={**plan,'routes':{'B':{**plan['routes']['B'],'ends':[0,1]}}}
        image=append_wiring(image,lead,parts,['B'],[],unplug=not live)
    elif kind=='measure':
        image=v.trim(v.draw.straight([(*p,True) for p in list(parts.values())+v.cables(plan,step,parts)]+[shoulder_marks()],[.4,-1,-.45],1540,1220))
        top=v.trim(v.draw.straight([(*part,True) for part in list(parts.values())+v.cables(plan,step,parts)]+[shoulder_marks()],[0,-1,.001],1380,1260))
        image=v.stack(image,v.framed(top))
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
    if n in (19,20,21):
        if n==19:
            image=v.draw_step(draft/name,plan,parts,f,{},scene,False)
        image=v.stack(image,axle_widths(n))
    if n in (23,25,27):
        image=v.stack(image,pin_ends({23:46,25:102,27:12}[n]))
    if n in (30,31):
        # The gear faces share the same depth on the two parallel shafts.
        ids=[2,3,4,5,111] + ([96] if n==31 else [])
        side=v.trim(v.draw.straight([(*parts[k],k in (3,5)) for k in ids],
                                      [0,-1,-.015],1220,440))
        image=v.stack(image,v.framed(side))
    if kind=='follower':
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
    if n in (36,37,48):
        image=v.stack(image,v.framed(cup_gauge(n)))
    image.save(draft/name)
    save(image,str(n))
write(draft/'reader.json',dict(kit='45544',steps=trays))
spec=plan['cover']
scene=[parts[k] for k in spec['refs']]+v.cables(plan,spec,parts)
save(v.trim(v.draw.straight([(*a,True) for a in scene],spec['eye'],1650,1200)),'cover')
if missing:raise ValueError(missing)
