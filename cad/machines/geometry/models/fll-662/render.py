"""Generate reader files, CAD pictures and socket visibility measurements."""
from pathlib import Path
import json,sys
from PIL import Image
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[4]
sys.path.insert(0,str(ROOT/'cad'))
from vehicles import generate as v
import step_plan
import numpy as np
sys.path.insert(0,str(ROOT/'cad/vehicles'))
from vehicles.connectors import append_wiring


plan,rows,frames=step_plan.load(HERE)
parts={k:v.placement(row) for k,row in rows.items()}
guide=ROOT/'robots'/'open-rocker'/'guide'
draft=ROOT/'build'/'open-rocker'
draft.mkdir(exist_ok=True,parents=True)
(draft/'steps').mkdir(exist_ok=True)
i=plan['brick']
parts[i]=('95646c01', *parts[i][1:])
# The motor rim is chamfered. Mark its mouth, two LDU beyond the cylinder.
ordinary_marks = v.socket_marks.marks


def hub_marks(library, rows, shifts, joints):
    marks = ordinary_marks(library, rows, shifts, joints)
    return [(point + normal*2 if socket.part == '95658' and abs(normal[1]) > .99
             and abs(socket.centre[0]) == 20 else point, normal, socket)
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
from PIL import ImageDraw
from battery_views import power_panel
import assembly

ink, foam, red, green, grey = '#18364a','#ffbb44','#c63230','#14775f','#afbac4'


def panel(kind):
    im=Image.new('RGB',(1020,780),'white')
    p=ImageDraw.Draw(im)
    def label(x,y,s,c=ink):
        p.text((x,y),s,font=v.draw.F(42),anchor='mm',fill=c)
    def block(rect,c):
        p.rectangle(rect,fill=c,outline=ink,width=4)
    if kind in ('foam','test'):
        pressed=kind=='test'
        p.rounded_rectangle((80,535,940,735),30,'#d7e1e7',outline=ink,width=5)
        block((269,585,751,692),'#eef9ef')
        label(510,638,'≤ 200 g' if pressed else '0 g',green)
        top=435 if pressed else 185
        for x in [166,754]:
            block((x,435,x+100,535),grey)
        block((410,top,610,535),foam)
        block((410,522,610,535),'#5d4596')
        block((112,top-24,908,top),'#c6a67e')
        label(510,(535+top)//2,'4 mm' if pressed else '14 mm')
        if pressed:
            p.line((510,64,510,333),green,17)
            p.polygon([(475,321),(545,321),(510,379)],green)
        else:
            label(510,97,'8 × 8 mm')
            label(215,373,'4 mm')
            label(805,373,'4 mm')
        return im
    # Plan view, front down. Nine pixels per millimetre.
    x,y=624,155
    block((804,90,876,729),'white')
    for j in range(9):
        p.ellipse((820,108+j*72,860,148+j*72),outline=grey,width=3)
    block((552,560,934,758),'#c8d1db')
    block((552,623,609,695),red)
    block((426,623,552,695),foam)
    label(771,658,'1')
    for mm,color in [(28,green),(19,red),(0,ink)]:
        u=x-mm*9
        p.line((u,80,u,742 if mm else 500),color,5)
        label(u,44,str(mm),color)
    label(239,44,'mm')
    u,w=(x-504,y) if kind=='lines' else (x-252,y+436)
    p.line((x,y,u,w),'#919ca6',64)
    for i in range(8):
        a,b=x+(u-x)*i/7,y+(w-y)*i/7
        p.ellipse((a-22,b-22,a+22,b+22),fill='white',outline=ink,width=3)
    p.ellipse((x-48,y-48,x+48,y+48),fill=red,outline=ink,width=4)
    for a,b in [(x,y),(u,w)]:
        p.ellipse((a-19,b-19,a+19,b+19),fill=grey,outline=ink,width=3)
        p.line((a-13,b,a+13,b),ink,6)
        p.line((a,b-13,a,b+13),ink,6)
    if kind!='lines':
        label(188,w,'28 mm',green)
        p.line((275,w,u-38,w),green,5)
        p.polygon([(u-51,w-12),(u-51,w+12),(u-26,w)],green)
    if kind=="tap":
        label(190,340,"RIGHT",green)
        label(190,415,"1 ×",ink)
    if kind=="return":
        block((12,236,337,469),"#ecf3da")
        for row,word in enumerate(["Press + reset","9","Check 28 mm"]):
            p.text((174,284+68*row),word,font=v.draw.F(32),anchor="mm",fill=ink)
    if kind in ['hand','tap','return']:
        label(196,704,'19 mm',red)
        p.line((282,704,435,704),red,4)
        p.polygon([(428,693),(428,715),(453,704)],red)
    return im


def pad():
    verts=np.array([[x,y,z] for x in (-55,-20) for y in (-10,10) for z in (-150,-130)])
    triangles=[]
    for a,b,c,d in [(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]:
        triangles.extend((verts[[a,b,c]],verts[[a,c,d]]))
    v.draw.TUBE['foam.dat']=np.array(triangles),np.full(12,16)
    return 'foam',14,np.eye(4)


def setup():
    result=dict(parts)
    for k in range(36,46):
        key,colour,matrix=parts[k]
        result[k]=key,colour,assembly.rotation(-60,'y',(0,0,0)) @ matrix
    return result


def picture(live,routes=(),detail=False):
    keys=[10,11,12,13,14] if detail else list(live)
    items=[live[k] for k in keys]+[pad()]+v.cables(plan,{'routes':routes},live)
    eye=[-.85,-.59,-.82] if detail else [-.28,-1,-.45]
    return v.trim(v.draw.straight([(*item,True) for item in items],eye,1340,980))


live=setup()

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
    if n < 42:
        image=v.draw_step(draft/name,plan,parts,f,settings,scene,False)
        if kind=='brick':
            image=v.beside(power_panel(draft/name,np.eye(4)),image)
    elif kind in ('foam','test'):
        image=panel(kind)
    elif kind=='attach':
        image=v.beside(picture(parts,detail=True),picture(parts))
    elif kind.startswith('lead-'):
        image=picture(live,step['routes'])
        image=append_wiring(image,plan,live,[step['routes'][-1]])
    elif kind in ('open-pack','cells'):
        image=power_panel(draft/name,np.eye(4),aa=kind=='cells',opening=kind=='open-pack')
    else:
        routes = {'hand':['1'],'tap':['1','A'],'return':['1','A']}.get(kind,[])
        image=v.beside(picture(parts if kind=='lines' else live,routes),panel(kind))
    image.save(draft/name)
    save(image,str(n))
write(draft/'reader.json',dict(kit='45544',steps=trays))
spec=plan['cover']
scene=[live[k] for k in spec['refs']]+[pad()]+v.cables(plan,spec,live)
save(v.trim(v.draw.straight([(*a,True) for a in scene],spec['eye'],1650,1200)),'cover')
if missing:raise ValueError(missing)
