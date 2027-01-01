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
        rest.extend((*p,True) for p in [deck,*red,*v.cables(plan,step,parts)])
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
        (-11,4.05,72),(-12,4.05,904),(-12,4.35,19),
        (-15,4.35,1),(-15,4.35,19),(-69,4.35,19),
        (-72,4.35,1),(-72,4.05,904),(-107,4.05,904),(-107,4.05,15),(-110,4.05,15),
        (-110,4.05,904),(-117,4.05,904),(-118,3.4,904),(-118,0,904)])

def pad(label, x, z, y, width, height, colour):
    half = width * 1.25
    wide = 12.5
    corners = np.array([[a, b, c] for b in (0, -height*2.5)
                        for a in (-half,half) for c in (-wide,wide)])
    tri = []
    for a,b,c,d in ((0,1,3,2),(4,5,7,6),(0,1,5,4),(2,3,7,6),(0,2,6,4),(1,3,7,5)):
        tri.extend([[a,b,c],[a,c,d]])
    v.draw.TUBE[label+'.dat'] = (corners[tri],np.full(12,colour))
    matrix = np.eye(4)
    if z:
        matrix[:3,:3]=[[0,0,-1],[0,1,0],[1,0,0]]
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
# One doubled pencil line identifies the sheet after a quarter turn.
ticks = [strip('pencil',a,.8,[(20.3,1.60),(27,1.60)],0)
         for a in [*quarters, .096]]
grips = red+blue+ticks

def case_tick(i, x, y):
    # Thin paper tape on the stationary housing behind each rotating hub.
    def line(label, width, offset, colour):
        corners=np.array([[x+a,y+offset,z] for z in (-39,-61)
                          for a in (-width,width)])
        v.draw.TUBE[label+'.dat']=(corners[[[0,1,2],[1,3,2]]],np.full(2,colour))
        return label,15,np.eye(4)
    return [line('tape'+str(i),10,0,14),line('line'+str(i),1.35,-.7,0)]

marks = case_tick(2,240,-32) + case_tick(1,0,-52)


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


def underside():
    im=Image.new("RGB",(740,730),"white")
    g=ImageDraw.Draw(im)
    ink="#213448"
    for r,colour in [(27,"#e1ba85"),(21,"#f1e8d8"),(5,"#ffffff")]:
        g.ellipse((370-r*11,365-r*11,370+r*11,365+r*11),fill=colour,outline=ink,width=4)
    for a in quarters:
        points=[(370+11*(x*np.cos(a)-z*np.sin(a)),365+11*(x*np.sin(a)+z*np.cos(a)))
                for x,z in ((6,-5),(14,-5),(14,5),(6,5))]
        g.polygon(points,fill="#ffce28",outline=ink,width=4)
    for x,y,label in [(370,32,"Ø 54 mm"),(370,694,"4 × 8 × 10 mm"),(370,365,"+"),(532,188,"Ø 42"),(527,445,"8"),(575,365,"10")]:
        g.text((x,y),label,font=v.draw.F(35),anchor="mm",fill=ink,stroke_width=4,stroke_fill="white")
    return im


def witness(ring=False):
    im=Image.new("RGB",(740,635),"white")
    g=ImageDraw.Draw(im)
    for r,c in [(27,"#e1ba85"),(26,"white")]:
        g.ellipse((370-r*11,315-r*11,370+r*11,315+r*11),fill=c,outline="#243749",width=4)
    for a in quarters+np.pi/4:
        g.polygon([(370+11*(x*np.cos(a)-z*np.sin(a)),315+11*(x*np.sin(a)+z*np.cos(a)))
                   for x,z in ((23,-2),(27,-2),(27,2),(23,2))],fill="#125398")
    g.line((370,18,370,89),fill="#1b2735",width=9)
    g.line((595,315,667,315),fill="#1b2735",width=9)
    g.line((594,337,665,343),fill="#1b2735",width=9)
    g.line((370,541,370,612),fill="#1b2735",width=9)
    g.line((73,315,145,315),fill="#1b2735",width=9)
    if not ring:
        g.arc((190,135,550,495),270,360,fill="#078359",width=6)
        g.text((450,232),"90°",font=v.draw.F(48),anchor="mm",fill="#078359")
    return im


def stop_view(n):
    # Look along the rails to compare the two inside projections.
    left=n<49
    off=0 if left else 13
    end=n if left else n-9
    last={41:96,42:97,44:100,45:102,47:104}[end]+off
    keys=list(range(93+off,last+1))
    rails=[35,40] if left else [73,78]
    if end==47:
        rails.append(1 if left else 2)
    scene=[(*parts[i],False) for i in rails]+[(*parts[i],True) for i in keys]
    if end==44:
        def show(ok):
            solids=[]
            for i in keys:
                a,c,m=parts[i]
                if not ok and i>=99+off:
                    m=m.copy()
                    m[:3,:3]=np.diag([-1,1,-1])@m[:3,:3]
                    m[2,3]=-40
                solids.append((a,c,m,True))
            panel=v.draw.straight(solids,[1 if not left else -1,-.54,.19],520,490)
            return v.draw.tick(panel,ok,(18,12))
        return v.beside(show(True),show(False))
    panel=v.draw.straight(scene,[0,0,-1] if end!=47 else [.18,-.04,-1],860,690)
    return v.trim(panel)


def stationery(kind):
    if kind == 'paper':
        old = [parts[i] for i in [3,4,5,48,49,50,51,86,87,88,89]]
        foam = [pad('foam',x,z,10.9,8,1,14) for x,z in ((10,0),(-10,0),(0,10),(0,-10))]
        moving = [(*p,np.array([0,-d,0])) for p,d in [(f,24) for f in foam]+[(deck,86)]]
        layers = v.trim(v.draw.step(draft/name,None,old,moving,[.38,-.48,.85],
                                  arrows=[([140,-73,220],[140,-10,220])],boxparts=[],W=1360,H=1300))
        layout = v.trim(v.draw.straight([(*item, True) for item in [parts[5], *foam]],
                                         [0,-1,.001], 720,720))
        return v.beside(layers,v.stack(v.framed(layout),v.framed(underside())))
    if kind in ('rim','sheet'):
        top = kind=='sheet'
        shown = [parts[5],deck,*red] + ([paper,*blue,*ticks] if top else [])
        view = v.trim(v.draw.straight([(*item,True) for item in shown],
                                       [.31,-1 if top else 1,.43],1030,950))
        side=fold(top)
        if top:
            side=v.stack(side,v.framed(witness()))
        return v.beside(view,side)
    old = [parts[i] for i in [3,4,5,*range(6,22)]]+[deck,paper,*grips]
    image = v.trim(v.draw.step(draft/name,None,old,[(*pen,np.array([0,-211,0]))],
                               [.65,-.53,.88],arrows=[([140,-205,240],[140,-150,240])],
                               boxparts=[],W=1000,H=1440))
    detail = v.trim(v.draw.straight([(*p,True) for p in old+[pen]],
                                   [-.5,-.21,.9],900,1150))
    return v.beside(image,detail)

def fit_strip():
    # Side profile, zero at the tip. Blue bands are outside the sliding zone.
    im=Image.new('RGB',(1250,390),'white')
    d=ImageDraw.Draw(im)
    ink='#18334a'
    def pos(h):return 156+12*h
    d.rectangle((pos(12),130,pos(72),234),fill='#f0daae',outline=ink,width=4)
    d.rectangle((pos(72),133,pos(83),231),fill='#86b0c4',outline=ink,width=4)
    d.polygon([(pos(0),182),(pos(4),163),(pos(12),135),(pos(12),229),(pos(4),201)],fill=ink)
    for x in (12,69):d.rectangle((pos(x),130,pos(x+3),234),fill='#246395')
    for a,b,h in ((0,12,312),(12,72,312),(12,15,66),(69,72,66)):
        y=234 if h>250 else 130
        for x in (pos(a),pos(b)):d.line((x,y,x,h),fill=ink,width=3)
        d.line((pos(a),h,pos(b),h),fill=ink,width=3)
        d.text(((pos(a)+pos(b))/2,h+32 if h>250 else h-28),str(b-a),fill=ink,font=v.draw.F(44),anchor='mm')
    d.text((1100,60),'mm',fill=ink,font=v.draw.F(46))
    return im

def compare_arms(n):
    # Show the two arm orientations with the square kept clear.
    pair=[]
    for ok in (True,False):
        im=Image.new('RGB',(580,410),'white')
        d=ImageDraw.Draw(im)
        def arm(turn,col):
            def q(a,b):return (314-a*56,261-b*56) if turn else (202+a*56,149+b*56)
            d.line([q(0,-2),q(0,2),q(2,2)],fill=col,width=54,joint='curve')
            for a,b in [(0,i) for i in range(-2,3)]+[(1,2),(2,2)]:
                x,y=q(a,b)
                d.ellipse((x-27,y-27,x+27,y+27),fill=col)
                d.ellipse((x-14,y-14,x+14,y+14),fill='white')
        arm(n==76,'#c5d1d8')
        arm((n==74)==ok,'#243644')
        if ok:d.line([(419,183),(448,211),(508,144)],fill='#007e56',width=12)
        else:
            for y1,y2 in [(150,213),(213,150)]:d.line([(420,y1),(483,y2)],fill='#c63530',width=11)
        pair.append(im)
    return v.beside(*pair)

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
        scene[0].extend([deck,paper,*grips,*marks[:2 if n<67 else 4]])
    if kind=='remove':
        scene[0].extend([deck,*red])
    if kind=='complete':
        scene[0].append(pen)
    if kind in ('paper','pen','rim','sheet'):
        image=stationery(kind)
    elif kind in ('lift','mechanism'):
        image=extras(kind)
    else:
        image=v.draw_step(draft/name,plan,parts,f,settings,scene,False)
    if n in (40,49,71,72):
        # New axle and ring both enter the tray here.
        old,new,marks0,arrows,eyes0,_=scene
        full=([],[(*entry,np.zeros(3)) for entry in old]+new,marks0,arrows,eyes0,[])
        image=v.draw_step(draft/name,plan,parts,f,settings,full,False)
    if n in (74,76):
        image=v.stack(image,v.framed(compare_arms(n)))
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
        pins += marks[:2 if n<67 else 4]
        if kind == 'check':
            hubs.extend(parts[j] for j in (7,9))
        top = v.draw.step(draft/name,None,hubs,[(*a,np.zeros(3)) for a in pins],
                          [0,-1,-.001],arrows=lines,boxparts=[],W=900,H=880)
        image = v.beside(image,v.framed(v.trim(top)))
    if n in (80,81,85):
        panel = witness(n==81)
        if n == 81:
            g = ImageDraw.Draw(panel)
            g.ellipse((282,227,458,403),outline='#0b805a',width=10)
            g.text((370,455),'≈ 16 mm',font=v.draw.F(46),anchor='mm',fill='#0b805a')
        detail = v.beside(panel,fold(False)) if n==85 else panel
        image = v.stack(image,v.framed(detail))
    if n in (41,42,44,45,47,50,51,53,54,56):
        image=v.stack(image,v.framed(stop_view(n)))
    if n in (59,60):
        moving=step['refs']
        support=[(*parts[key],False) for key in f.before if key in ((92,25,45) if n==59 else (92,63,83))]
        body=support+[(parts[k][0],parts[k][1],parts[k][2].copy(),True) for k in moving]
        image=v.stack(image,v.framed(v.trim(v.draw.straight(body,[-1 if n==59 else 1,-.16,.23],990,620))))
    if step["id"].startswith("lead-"):
        image=append_wiring(image,plan,parts,[step["routes"][-1]],None)
    if n==81:image=v.stack(v.framed(fit_strip()),image)
    image.save(draft/name)
    save(image,str(n))
write(draft/'reader.json',dict(kit='45544',steps=trays))
spec=plan['cover']
scene=[parts[k] for k in spec['refs']]+v.cables(plan,spec,parts)+[deck,paper,pen,*grips,*marks]
save(v.trim(v.draw.straight([(*a,True) for a in scene],spec['eye'],1650,1200)),'cover')
if missing:raise ValueError(missing)
