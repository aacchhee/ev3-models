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


def extras(kind):
    from battery_views import power_panel
    from assembly import shift
    if kind=='open-side':
        scene=[]
        for k,(a,c,m) in parts.items():
            move=79<=k<=159 or 241<=k<=262 or 285<=k<=294 or k in (305,306)
            if k==91:m=shift(380,0,0)@m
            elif move:m=shift(235,0,0)@m
            scene.append((a,c,m,move))
        return v.trim(v.draw.straight(scene,[.45,-.35,1],1450,1220))
    if kind=='lift':
        a,c,m=parts[75]
        rest=[(*parts[k],False) for k in range(1,79) if k!=75]
        panel=v.trim(v.draw.straight(rest+[(a,c,shift(210,0,0)@m,True)],[.35,-.46,1],1450,1350))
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
        return v.trim(v.draw.straight(scene,[-1,-.65,-.5],1350,1120))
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
