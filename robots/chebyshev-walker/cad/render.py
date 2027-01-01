"""Generate reader files, CAD pictures and socket visibility measurements."""
from pathlib import Path
import json,sys
from PIL import Image
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
sys.path.insert(0,str(ROOT/'cad'))
from vehicles import generate as v
from assembly import shift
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
def flat_lead():
    """Lay the broad face against the motor, keeping both keyed plugs fixed."""
    wire = v.vehicle_leads
    route = plan['routes']['2']
    cable = wire.lead(route, parts, i)
    centres, rings = wire.profile(cable)
    # Rotate the section about the local tangent. Blend out the correction
    # before the plugs. The run along the motor has x near -58 LDU.
    axis = np.gradient(centres, axis=0)
    axis /= np.linalg.norm(axis, axis=1)[:, None]
    width = rings[:,4] - rings[:,13]
    width /= np.linalg.norm(width, axis=1)[:, None]
    normal = np.cross(axis, width)
    angle = np.arctan2(-width[:,0], normal[:,0])
    angle = np.unwrap(angle * 2) / 2
    # Either face can touch the case. Choose the smaller correction over
    # the straight run and leave the return to port 2 entirely alone.
    run = centres[:,0] < -50
    angle -= np.pi * np.rint(np.median(angle[run]) / np.pi)
    window = np.interp(centres[:,2], [0,50,239,322], [0,1,1,0])
    window *= np.interp(centres[:,0], [-50, -10], [1, 0])
    angle = (angle * window)[:, None, None]
    delta = rings - centres[:,None,:]
    rings = centres[:,None,:] + np.cos(angle)*delta + np.sin(angle)*np.cross(axis[:,None,:],delta)
    name = wire.register('flat-eyes', cable)
    triangles, _ = v.draw.TUBE[name+'.dat']
    triangles[:len(wire.surface(rings))] = wire.surface(rings)
    return name, route['colour'], np.eye(4)

eyes_lead = flat_lead()


def inside(scene, settings):
    """Look straight into the two red crosses, rocker pin and free rocker hole."""
    old, moved, marks, arrows, eyes, missing = scene
    indices = settings['inner']
    side = 1 if indices[0] == 79 else -1
    offset = np.array([310 * side, 0, 0])
    details = [(*parts[j], offset) for j in indices]
    panel = v.draw.step(draft/name, None, [], details, [-side, -.26, .08],
                        rings=[m for m in marks if side * m[0][0] > 300],
                        boxparts=[], W=1250, H=420)
    return v.framed(v.trim(panel))


def aligned(settings):
    """Top view of the four mating positions before pressing the side home."""
    side = settings['side']
    offset = np.array([65 * side, 0, 0])
    # Keep the two rails and all shaft ends in view. Omit the outer links.
    rails = [parts[j] for j in [9, 10, 43, 44, 76, 77, 78]]
    moving = [(*parts[j], offset) for j in settings['inner']]
    # Three axle tips and the round pin on the loose rocker.
    arrows = [[[side*a, 0, z], [side*b, 0, z]]
              for a,b,z in [(134,91,0),(114,71,80),(134,91,240),(134,101,320)]]
    panel = v.draw.step(draft/name, None, rails, moving,
                        [-side * .03, -1, 0], arrows=arrows,
                        boxparts=[], W=1300, H=825)
    return v.trim(panel)


def secure_stop():
    """Seat the waiting plug as soon as the EV3 has been fitted."""
    route = next(s for s in plan['steps'] if s['id']=='lead-3')
    items = [(*parts[j], False) for j in route['draw']]
    items.extend((*lead, True) for lead in v.cables(plan, route, parts))
    path = v.trim(v.draw.straight(items, route['eye'], 1250, 860))
    lead = {**plan, 'routes':{'3':{**plan['routes']['3'],'ends':[1]}}}
    return append_wiring(path, lead, parts, ['3'], [])


def withdrawal(scene, eye, w, h, moves):
    from PIL import ImageDraw
    low,high=v.draw.frame(scene,eye)
    scale=min((w-30)/(high[0]-low[0]),(h-30)/(high[1]-low[1]))
    im=v.draw.straight(scene,eye,w,h)
    pen=ImageDraw.Draw(im)
    def project(point):
        return ((v.draw.camera(eye)@np.array(point))[:2]-(low+high)/2)*scale+[w/2,h/2]
    for a,b,n in moves:
        start,end=project(a),project(b)
        u=(end-start)/np.linalg.norm(end-start)
        v2=np.array([-u[1],u[0]])
        tip=end-36*u
        colour='#008257'
        pen.line([tuple(start),tuple(tip)],fill='white',width=19)
        pen.line([tuple(start),tuple(tip)],fill=colour,width=11)
        pen.polygon([tuple(end),tuple(tip+18*v2),tuple(tip-18*v2)],fill=colour)
        pen.ellipse((*list(start-24),*list(start+24)),fill=colour,outline='white',width=3)
        pen.text(tuple(start),str(n),font=v.draw.F(31),anchor='mm',fill='white')
        if n==1:pen.ellipse((*list(end-35),*list(end+35)),outline=colour,width=7)
    return v.trim(im)


def straps():
    # Open tape bridges. Ends land on the rear face and underside of
    # the stationary lower gyro, and the fixed cases by 2 and B.
    items=[]
    for i,(line,wide) in enumerate([
        ([[-21,7,-149],[-18,7,-196],[18,7,-196],[21,7,-149]],[0,10,0]),
        ([[-24,29,-113],[-22,79,-127],[19,79,-127],[22,29,-113]],[0,0,9]),
        ([[-50,-70,142],[-66,-67,142],[-66,-34,142],[-50,-31,142]],[0,0,10]),
        ([[8,9,360],[8,43,355],[8,43,393],[8,9,395]],[9,0,0])]):
        faces=[]
        for a,b in zip(line,line[1:]):
            a,b,d=np.array(a),np.array(b),np.array(wide)
            faces.extend([[a-d,b-d,b+d],[a-d,b+d,a+d]])
        key='tie'+str(i)
        v.draw.TUBE[key+'.dat']=(np.array(faces),np.full(len(faces),16))
        items.append((key,14,np.eye(4),True))
    return items


def tip_path():
    # Exact upper branch in hole pitches, seen from the screen side.
    # The crank starts pointing back and turns toward the top.
    from PIL import ImageDraw
    im=Image.new("RGB",(1480,420),"white")
    pen=ImageDraw.Draw(im)
    def point(angle):
        t=np.radians(angle)
        u,w=4-2*np.cos(t), -2*np.sin(t)
        f=np.sqrt(100/(u*u+w*w)-1)
        return (740+138*w*f,323+138*(8-u*f))
    for start,end,col in ((270,90,'#007953'),(90,-90,'#1755a0')):
        line=[point(a) for a in np.linspace(start,end,901)]
        pen.line(line,fill=col,width=10)
        x,y=line[450]
        direction=-1 if start==270 else 1
        pen.polygon([(x+direction*30,y),(x-direction*24,y-22),
                     (x-direction*24,y+22)],fill=col)
    x,y=point(180)
    pen.ellipse([x-44,y-44,x+44,y+44],outline='#007953',width=7)
    return v.framed(im)

def service_pose(lift=15):
    """Turn the screen cranks at the back and centre the two posts on the brick."""
    from assembly import shift
    out=parts.copy()
    def move(indices,op):
        for k in indices:
            a,c,m=parts[k]
            out[k]=(a,c,op@m)
    def pivot(origin,p,q):
        u=(q-origin)/(p-origin)
        a,b=u.real,u.imag
        rot=np.array([[1,0,0,0],[0,a,b,0],[0,-b,a,0],[0,0,0,1]])
        return shift(0,origin.imag,origin.real)@rot@shift(0,-origin.imag,-origin.real)
    def tip(pin):
        span=80-pin
        return 80-1j*span*np.sqrt((200/abs(span))**2-1)
    for h,sign in enumerate((-1,1)):
        old=sign*40
        pin=sign*(np.sqrt(1600-lift**2)+1j*lift)
        t0,t1=tip(old),tip(pin)
        at=81*h
        group=plan['steps'][96+45*h]['join']
        move(group,shift(0,(t1-t0).imag,(t1-t0).real))
        move([87+at],shift(0,(pin-old).imag,(pin-old).real))
        for j in (0,1):
            offset=240*j
            base=79+at+10*j
            move([base,base+5,base+6],pivot(offset,offset+old,offset+pin))
            move([base+1],pivot(80+offset,offset+t0,offset+t1))
            extra=285+h*10+5*j
            link=shift(0,pin.imag,offset+pin.real)@pivot(0,t0-old,t1-pin)@shift(0,0,-offset-old)
            move([base+3,base+4,*range(extra,extra+5)],link)
        move([81+at],np.eye(4))
    return out


def extras(kind):
    from battery_views import power_panel
    from assembly import shift
    if kind in ('open-side','lift'):
        pose=service_pose()
        a,c,m=pose[75]
        rest=[(*pose[k],False) for k in parts if k!=75]
        # Leads remain at their devices. Hold the loose ends out of the path.
        for port,route in plan['routes'].items():
            wire=v.vehicle_leads
            cable=wire.lead(route,parts,75)
            key=wire.register('service-'+port,cable,detail=0)
            rest.append((key,route['colour'],np.eye(4),False))
        if kind=='open-side':
            here=pose[85][2][:3,3]
            rings=[(here,'ring')]
            scene=rest+[(a,c,m,True)]
            end=v.trim(v.draw.straight(scene,[1,0,0],1670,1410,marks=rings))
            start=withdrawal([(*parts[k],k==85) for k in parts],[1,0,0],1350,1160,
                             [([140,65,-40],[140,0,-40],1)])
            return v.stack(start,end)
        panel=withdrawal(rest+[(a,c,shift(330,0,0)@m,True)],[.47,-.36,1],1610,1410,
                         [([66,136,190],[250,136,190],1)])
        return v.beside(panel,power_panel(draft/name,m,opening=True))
    if kind=='cup':
        # A small dry paper cup on a removable paper mat.
        m=[]
        for a,b in zip(np.linspace(0,np.pi*2,49),np.linspace(0,np.pi*2,49)[1:]):
            def point(angle,top):
                r=40 if top else 30
                return [r*np.cos(angle),-182 if top else -102,155+r*np.sin(angle)]
            u,t,w,g=point(a,0),point(b,0),point(b,1),point(a,1)
            m.extend([[u,t,w],[u,w,g],[[0,-102,155],u,t]])
        v.draw.TUBE['cup.dat']=(np.array(m),np.full(len(m),16))
        a,b,c,d=[[x,-101,z] for x,z in [(-45,109),(45,109),(45,189),(-45,189)]]
        v.draw.TUBE['paper.dat']=(np.array([[a,b,c],[a,c,d]]),np.full(2,16))
        # Fold a 10 mm strip down each side of the housing and up the cup.
        tape=[]
        for side in [-1,1]:
            path=[(51,-76),(51,-96),(45,-102),(31,-103),(34,-133)]
            for (x,y),(u,t) in zip(path,path[1:]):
                a,b,c,d=[[side*xx,yy,z] for xx,yy,z in [(x,y,151),(x,y,176),(u,t,176),(u,t,151)]]
                tape.extend([[a,b,c],[a,c,d]])
        v.draw.TUBE['tape.dat']=(np.array(tape),np.full(len(tape),16))
        scene=[(*parts[k],False) for k in [1,4,38,9,43]]+[(a,c,np.eye(4),True) for a,c in [('paper',14),('cup',1),('tape',4)]]
        # Keep the nearby section of the existing lead and its strap in sight.
        # The flat cable is a mesh in world coordinates. Crop it near the support.
        key,colour,matrix=eyes_lead
        faces,inks=v.draw.TUBE[key+'.dat']
        middle=faces.mean(axis=1)
        keep=(middle[:,0]<-30) & (middle[:,2]>63) & (middle[:,2]<231)
        v.draw.TUBE['side-wire.dat']=(faces[keep],inks[keep])
        scene.extend([('side-wire',colour,matrix,False),(*straps()[2][:3],False)])
        perspective=v.trim(v.draw.straight(scene,[-1,-.65,-.5],1350,1120))
        above=v.trim(v.draw.straight(scene,[0,-1,.001],1280,840))
        return v.stack(perspective,v.framed(above))
    if kind=='lambda':
        items=[(*parts[k],True) for k in step['draw']]
        point=parts[86][2][:3,3]
        view=v.trim(v.draw.straight(items,[1,-.08,.08],1520,1100,marks=[(point,"ring")]))
        return v.stack(view,tip_path())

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
    posed = parts.copy()
    for k,delta in f.start_offsets.items():
        name_,colour,m=posed[k]
        posed[k]=(name_,colour,shift(*delta)@m)
    if n==47:
        # Insert the shaft before lifting the first cheek.
        first=step_plan.Frame(dict(step,refs=[73]),f.before,[([73],[180,0,0])],f.before+[73])
        scene=v.view(first,posed,settings)
    else:
        scene=v.view(f,posed,settings)
    if scene[-1]:missing.append((n,scene[-1]))
    kind=step['id']
    if kind in ('cup','lift','lambda','open-side'):
        image=extras(kind)
    else:
        if '2' in step.get('routes', []):
            # Replace the unconstrained ribbon by the same lead laid flat.
            frame=step_plan.Frame({**step, 'routes':[k for k in step['routes'] if k!='2']},
                                  f.before, f.pull, f.assembled)
            scene[1].append((*eyes_lead, np.zeros(3)))
        else:
            frame=f
        if kind=='battery':
            # Two rows, with the second camera preceding the cable connection.
            def mount(eye, power):
                view = (*scene[:4], [eye], scene[-1])
                return v.draw_step(draft/name, plan, parts, frame,
                                   {'rechargeable': power}, view, False)
            main, reverse = scene[4]
            image = v.stack(mount(main, True), v.beside(mount(reverse, False), secure_stop()))
        else:
            drawing = settings
            if 'frontShafts' in settings:
                drawing = {k:x for k,x in settings.items() if k!='section'}
            image=v.draw_step(draft/name,plan,parts,frame,drawing,scene,False)
        if 'frontShafts' in settings:
            sections = [v.section(settings[k], parts) for k in ('section','frontShafts')]
            image = v.stack(image, v.beside(v.framed(sections[0]), sections[1]))
        if 'inner' in settings:
            first = v.stack(inside(scene,settings), v.framed(aligned(settings)))
            image = v.beside(first,image)
        if kind=='upper-sensor':
            lead={**plan, 'routes':{'3':{**plan['routes']['3'],'ends':[0]}}}
            image=append_wiring(image,lead,parts,['3'])
    if n in (47,48):
        # The tip stops at the inside face of each layer before the next is added.
        def layer(delta, order):
            scene=parts.copy()
            a,c,m=scene[73]
            scene[73]=(a,c,shift(delta,0,0)@m)
            view=v.section(dict(axle=73, pins=[],parts=order,eye=[0,-1,.01],
                                size=[950,370], scale=3.3,offset=[delta*.55,20]),scene)
            return v.framed(view)
        if n==47:
            narrow=[(*parts[k],False) for k in (44,51,27,10)]
            a,c,m=parts[73]
            narrow+=[(a,c,shift(110,0,0)@m,False)]
            a,c,m=parts[70]
            narrow+=[(a,c,shift(0,72,0)@m,True)]
            detail=v.trim(v.draw.straight(narrow,[.52,.49,.84],1060,720,marks=[(np.array([30,72,360]),'ring')]))
            image=v.stack(v.beside(image,detail),v.beside(layer(110,[44,51]),layer(90,[44,51,70])))
        else:
            image=v.stack(image,v.beside(layer(70,[44,51,70,66]),layer(0,[44,51,70,66,67,27,10])))
    if kind.startswith('pins-through-'):
        # Keep the whole side in a second picture. Highlight the seated pins.
        side=[(*parts[k],False) for k in step['only']]
        side.extend((*parts[k],True) for k in step['refs'])
        eye=[1 if n<100 else -1,-.22,-.61 if 'heel' in kind else .61]
        inset=v.trim(v.draw.straight(side,eye,1100,1000))
        image=v.beside(image,inset)
    if kind=='try':
        # Alternate between the outer bushes before either one reaches a post.
        focus=[(*parts[k],k in (79,84,85,87,95,106)) for k in parts]
        marks=[(parts[k][2][:3,3]+np.array([10,0,0]),"ring") for k in (85,95)]
        side=v.trim(v.draw.straight(focus,[1,-.04,-.09],1480,1270,marks=marks))
        # End view at rest. Put a loose half bush beside the gap at the real scale.
        from assembly import shift
        m=shift(-57,282,0)
        m[:3,:3]=np.array([[1,0,0],[0,0,1],[0,-1,0]])
        pair=[(*parts[k],True) for k in (122,203)]+[('32123',14,m,True)]
        gap=v.trim(v.draw.straight(pair,[.02,-.045,-1],1360,510))
        image=v.stack(v.beside(image,side),v.framed(gap))
    if kind in ("cheek-right-heel","cheek-left-heel",
                "cheek-right-toe","cheek-left-toe"):
        # The lower post has its own assembly. Show how far the sole reaches in.
        right=n<100
        beam={88:122,93:150,133:203,138:231}[n]
        show=[(*parts[k],False) for k in f.before if k not in (75,)]
        show.append((*parts[beam],True))
        toe=parts[beam][2][:3,3].copy()
        toe[0]= -40 if right else 40
        eye=[.15 if right else -.15,-.45,-1 if n in (88,133) else 1]
        inset=v.trim(v.draw.straight(show,eye,1200,980,marks=[(toe,"ring")]))
        image=v.beside(image,inset)
    if kind=='lead-2':
        # The clips go on fixed structure, clear of the two upper moving rails.
        lines=v.cables(plan,{'routes':['3','1','B']},parts)+[eyes_lead]
        body=[(*parts[k],False) for k in step['draw']]
        body.extend((*part,True) for part in lines)
        body.extend(straps())
        marks=[(np.array(point),"ring") for point in
               ((-58,-50,142),(8,31,358),(0,7,-196),(0,79,-127))]
        front=v.trim(v.draw.straight(body,[-1,.32,.62],1480,1030,marks=marks[:2]))
        back=v.trim(v.draw.straight(body,[-.44,.5,-1],1480,1030,marks=marks[2:]))
        close=[(*parts[64],False)]+[(*part,True) for part in v.cables(plan,{'routes':['3','1']},parts)]+straps()[:2]
        detail=v.trim(v.draw.straight(close,[1,.56,-.49],950,780))
        image=v.stack(image,v.beside(front,v.beside(back,detail)))
    if kind=='remove':
        plan2={**plan,'routes':{k:{**r,'ends':[1]} for k,r in plan['routes'].items()}}
        image=append_wiring(image,plan2,parts,['B','2','1','3'],[],unplug=True)
    if step["id"].startswith("lead-"):
        if kind=='lead-3':
            lead={**plan, 'routes':{'3':{**plan['routes']['3'],'ends':[1]}}}
            image=append_wiring(image,lead,parts,['3'],[])
        else:
            image=append_wiring(image,plan,parts,[step["routes"][-1]])
    image.save(draft/name)
    save(image,str(n))
write(draft/'reader.json',dict(kit='45544x2',steps=trays))
spec=plan['cover']
scene=[parts[k] for k in spec['refs']]+v.cables(plan,{'routes':['B','1','3']},parts)+[eyes_lead]
save(v.trim(v.draw.straight([(*a,True) for a in scene],spec['eye'],1650,1200)),'cover')
if missing:raise ValueError(missing)
