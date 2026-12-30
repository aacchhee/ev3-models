"""Generate reader files, CAD pictures and socket visibility measurements."""
from pathlib import Path
import json,sys
from PIL import Image, ImageDraw, ImageFont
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
# 54725 defines the cylindrical wall to 28 LDU and the socket mouth
# at the end of its 2 LDU chamfer. Mark the face of the rotating hub.
base_marks = v.socket_marks.marks
def hub_marks(library, rows, shifts, joints):
    marks = base_marks(library, rows, shifts, joints)
    return [(point + normal*2 if socket.part == '95658' and
             normal[1] < -.99 and socket.centre[2] == 20 else point, normal, socket)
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
    if kind=='lift':
        a,c,m=parts[92]
        rest=[(*parts[k],False) for k in parts if k!=92]
        panel=v.trim(v.draw.straight(rest+[(a,c,m,True)],[.53,1,-.8],1450,1350))
        return v.beside(panel,power_panel(draft/name,np.eye(4),opening=True))
    if kind=='mechanism':
        items=[(*parts[k],True) for k in step['draw']]
        return v.trim(v.draw.straight(items,[.22,-1,.6],1520,1100))


def lathe(name, centre, profile):
    # Drawing aids only. Millimetres times 2.5 give LDraw units.
    tri, cols = [], []
    angle = np.linspace(0, 2*np.pi, 73)
    prev = None
    for height, radius, color in profile:
        ring = np.array([radius*np.cos(angle),np.full(73,height),radius*np.sin(angle)]).T
        if prev is not None:
            for a,b,c,d in zip(prev,prev[1:],ring,ring[1:]):
                tri.extend([[a,b,c],[b,c,d]])
                cols.extend([color,color])
        prev = ring
    v.draw.TUBE[name+'.dat'] = (np.array(tri)*2.5,np.array(cols))
    m = np.eye(4)
    m[:3,3] = centre
    return name, 15, m

deck = lathe('card',[140,8.4,220],[(0,0,19),(0,27,19),(-1.4,27,19),(-1.4,0,19)])
paper = lathe('paper',[140,4.9,220],[(0,0,15),(0,26,15),(-.2,26,15),(-.2,0,15)])
# At the initial phase, A = (0,1) and the left unit vector is (.6,.8).
pen = lathe('felt',[140,4.4,240],[(0,0,2),(0,.6,2),(-4,1.2,2),(-4,2.3,72),
        (-11,4.05,72),(-107,4.05,904),(-107,4.05,15),(-110,4.05,15),
        (-110,4.05,904),(-117,4.05,904),(-118,3.4,904),(-118,0,904)])

def pad(label, x, z, y, width, height, colour):
    half = width * 1.25
    corners = np.array([[a, b, c] for b in (0, -height*2.5)
                        for a in (-half,half) for c in (-half,half)])
    tri = []
    for a,b,c,d in ((0,1,3,2),(4,5,7,6),(0,1,5,4),(2,3,7,6),(0,2,6,4),(1,3,7,5)):
        tri.extend([[a,b,c],[a,c,d]])
    v.draw.TUBE[label+'.dat'] = (corners[tri],np.full(12,colour))
    matrix = np.eye(4)
    matrix[:3,3] = [140+2.5*x, y, 220+2.5*z]
    return label,15,matrix


def strip(label, angle, width, path, colour):
    # A thin strip bent around the rim, with distances from the table axis in mm.
    coords = np.array([[x, y, z] for x,y in path for z in (-width/2, width/2)])
    faces = []
    for i in range(0, len(coords)-2, 2):
        faces.extend([[i,i+1,i+2],[i+1,i+3,i+2]])
    mesh = coords[faces] * 2.5
    v.draw.TUBE[label+'.dat'] = (mesh, np.full(len(faces), colour))
    matrix = np.eye(4)
    c,t = np.cos(angle), np.sin(angle)
    matrix[:3,:3] = [[c,0,-t],[0,1,0],[t,0,c]]
    matrix[:3,3] = [140,0,220]
    return label,15,matrix


quarters = np.arange(4)*np.pi/2
red = [strip('underside',a,6,[(26,3.41),(21.1,3.41),(21.1,8.51)],4) for a in quarters]
blue = [strip('top',a+np.pi/4,4,[(23,1.70),(27.1,1.70),(27.1,3.45),(23,3.45)],1)
        for a in quarters]
grips = red+blue


def fold(top):
    # Magnified section across a fold, plus the registration line at another tooth.
    im = Image.new('RGB',(740,704),'white')
    g = ImageDraw.Draw(im)
    ink, board, gear = '#202a38','#e1ba85','#abb3bb'
    c = '#125398' if top else '#bc2b1f'
    font = ImageFont.truetype('DejaVuSans.ttf',32)
    g.text((358,39),'4 ×   '+('4 × 10 mm' if top else '6 × 10 mm'),ink,font=font,anchor='mm')
    def base(y):
        g.rectangle((50,y,608,y+61),board,ink,3)
        if top:
            g.rectangle((50,y-12,568,y),'white',ink,3)
        else:
            g.rectangle((50,y+91,360,y+205),gear,ink,3)
    base(137)
    if top:
        line = [(448,115),(616,115),(616,206),(448,206)]
    else:
        line = [(568,206),(370,206),(370,400)]
    g.line(line,fill=c,width=14,joint='curve')
    g.line((48,444,692,444),fill='#bec9cf',width=2)
    if top:
        g.rectangle((50,484,608,668),board,ink,3)
        g.rectangle((50,484,568,668),'white',ink,3)
        g.line((422,571,607,571),fill=ink,width=7)
    else:
        g.rectangle((50,484,608,668),board,ink,3)
        for y in (484,552,620):
            g.rectangle((50,y,360,y+48),gear,ink,3)
        g.ellipse((310,560,342,592),ink)
        g.line((359,576,606,576),fill=ink,width=7)
    return v.framed(im)


def stationery(kind):
    if kind == 'paper':
        old = [parts[i] for i in [3,4,5,48,49,50,51,86,87,88,89]]
        foam = [pad('foam',x,z,10.9,6,1,14) for x,z in ((8,0),(-8,0),(0,8),(0,-8))]
        moving = [(*p,np.array([0,-d,0])) for p,d in [(f,24) for f in foam]+[(deck,86)]]
        layers = v.trim(v.draw.step(draft/name,None,old,moving,[.38,-.48,.85],
                                  arrows=[([140,-73,220],[140,-10,220])],boxparts=[],W=1360,H=1300))
        layout = v.trim(v.draw.straight([(*item, True) for item in [parts[5], *foam]],
                                         [0,-1,.001], 720,720))
        return v.beside(layers,v.framed(layout))
    if kind in ('rim','sheet'):
        top = kind=='sheet'
        shown = [parts[5],deck,*red] + ([paper,*blue] if top else [])
        view = v.trim(v.draw.straight([(*item,True) for item in shown],
                                       [.31,-1 if top else 1,.43],1030,950))
        return v.beside(view,fold(top))
    old = [parts[i] for i in [3,4,5,*range(6,22)]]+[deck,paper,*grips]
    image = v.trim(v.draw.step(draft/name,None,old,[(*pen,np.array([0,-211,0]))],
                               [.65,-.53,.88],arrows=[([140,-205,240],[140,-150,240])],
                               boxparts=[],W=1000,H=1440))
    detail = v.trim(v.draw.straight([(*p,True) for p in old+[pen]],
                                   [-.5,-.21,.9],900,1150))
    return v.beside(image,detail)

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
    if n>=64 and n not in range(68,78) and kind not in ('lift','mechanism','pen','remove'):
        scene[0].extend([deck,paper,*grips])
    if kind=='complete':
        scene[0].append(pen)
    if kind in ('paper','pen','rim','sheet'):
        image=stationery(kind)
    elif kind in ('lift','mechanism'):
        image=extras(kind)
    else:
        image=v.draw_step(draft/name,plan,parts,f,settings,scene,False)
    if settings.get('pack') and kind == 'brick':
        # This detail is in the EV3's local frame, including the hinge and catches.
        from battery_views import power_panel
        image = v.beside(power_panel(draft/name, np.eye(4)),image)
    if settings.get('parallel'):
        # Show both drive axes with the actual reference rails. Sight along
        # each hub radius, even where the mounted rod hides its pin.
        hubs = [parts[j] for j in (1, 2)]
        pins = [parts[j] for j in (6,8) if n >= 67 or j == 6]
        lines = [([x,-85,38],[x,-85,127]) for x in (0,240)]
        top = v.draw.step(draft/name,None,hubs,[(*a,np.zeros(3)) for a in pins],
                          [0,-1,-.001],arrows=lines,boxparts=[],W=900,H=880)
        image = v.beside(image,v.framed(v.trim(top)))
    if kind=='remove':
        plan2={**plan,'routes':{k:{**r,'ends':[1]} for k,r in plan['routes'].items()}}
        image=append_wiring(image,plan2,parts,['A','C','D'],[],unplug=True)
    if step["id"].startswith("lead-"):
        image=append_wiring(image,plan,parts,[step["routes"][-1]],None)
    image.save(draft/name)
    save(image,str(n))
write(draft/'reader.json',dict(kit='45544',steps=trays))
spec=plan['cover']
scene=[parts[k] for k in spec['refs']]+v.cables(plan,spec,parts)+[deck,paper,pen,*grips]
save(v.trim(v.draw.straight([(*a,True) for a in scene],spec['eye'],1650,1200)),'cover')
if missing:raise ValueError(missing)
