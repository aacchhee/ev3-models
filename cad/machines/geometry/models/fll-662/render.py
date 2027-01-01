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
    if kind in ('hand','tap','return'):
        # Project the 19 mm limit. The sketch shows both arm positions,
        # with the upper guard bush at 32 mm from the shaft.
        end=np.array([x-19*9, y+9*(56**2-19**2)**.5])
        radial=(end-[x,y])/504
        normal=np.array([radial[1],-radial[0]])
        centre=np.array([x,y+32*9])
        near=centre-normal*np.dot(centre-[x,y],normal)
        for sign in (-1,1):
            for j in range(58,482,22):
                a=np.array([x,y])+j*radial+sign*32*normal
                p.line([tuple(a),tuple(a+14*radial)],red,4)
        def ring(point,r,c):
            a,b=point
            p.ellipse((a-r,b-r,a+r,b+r),outline=c,width=5)
        ring(end,33,red)
        ring(centre,36,ink)
        ring(centre,17,ink)
        gap=(near+normal*32+centre-normal*36)/2
        p.line([(726,301),(654,301),tuple(gap)],green,5)
        p.ellipse((gap[0]-7,gap[1]-7,gap[0]+7,gap[1]+7),fill=green)
        label(714,266,'> 0',green)
        # The button and foam are drawn at rest.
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
    # Rotate only the hub inside the housing. Express this rotation in motor coordinates.
    housing,hue=v.draw.coloured(v.draw.g.lib.resolve('99550c01.dat',None))
    hub,red_hue=v.draw.coloured(v.draw.g.lib.resolve('99617c01.dat',None))
    _,colour,body=parts[1]
    move=np.linalg.inv(body)@assembly.rotation(-60,'y',(0,0,0))@body
    v.draw.TUBE['turned.dat']=(np.concatenate((housing,v.draw.g.placed(hub,move))),
                               np.concatenate((hue,np.where(red_hue==16,4,red_hue))))
    result[1]=('turned',colour,body)
    for k in range(36,46):
        key,colour,matrix=parts[k]
        result[k]=key,colour,assembly.rotation(-60,'y',(0,0,0)) @ matrix
    return result


def scale_bar():
    # View from above with the switch end down. Hole 3 lies 64 mm from the shaft.
    im=Image.new('RGB',(1220,515),'white')
    g=ImageDraw.Draw(im)
    def label(x,y,t,c=ink):
        g.text((x,y),t,font=v.draw.F(35),fill=c,anchor='mm',stroke_width=5,stroke_fill='white')
    for a,c in [(914,'#999999'),(1034,'#eeeeee')]:
        g.rounded_rectangle((a-58,20,a+58,486),50,fill=c,outline=ink,width=4)
        for i in range(4):
            b=422-120*i
            g.ellipse((a-35,b-35,a+35,b+35),fill='white',outline=ink,width=4)
            if c=='#eeeeee':label(1151,b,str(i+1))
    g.rectangle((164,145,1124,220),fill='#fcdfaa',outline=ink,width=4)
    g.ellipse((1020,168,1048,196),fill=ink)
    for z,t,c in [(254,'28',green),(389,'19',red),(674,'0',ink)]:
        g.line((z,145,z,220),fill=c,width=8)
        label(z,109,t,c)
    for i,(z,t,c) in enumerate([(674,'24',ink),(389,'43',red),(254,'52',green)]):
        b=258+70*i
        for x in (z,1034):g.line((x,b-12,x,b+12),fill=c,width=5)
        g.line((z,b,1034,b),fill=c,width=4)
        label((z+1034)//2,b,t+' mm',c)
    label(429,475,'64 × 5 mm')
    return im


def axle_face(n,spec):
    # The rod ends project equally above and below each pair of bearings.
    ids=spec['parts']
    items=[(*parts[k],k in frames[n-1].step['refs']) for k in ids]
    return v.trim(v.draw.straight(items,spec["eye"],880,550))


def strip():
    # Third holes from the sensor end at z = -160. White rail centre x = 60.
    def patch(name,colour,x,z,w,h,y):
        corners=np.array([[x,y,z],[x+w,y,z],[x+w,y,z+h],[x,y,z+h]])
        v.draw.TUBE[name+'.dat']=corners[[[0,1,2],[0,2,3],[2,1,0],[3,2,0]]],np.full(4,16)
        return name,colour,np.eye(4),True
    yield patch('paper-strip',19,-85,-166.25,160,12.5,-50)
    yield patch('reference',0,57,-163,6,6,-50.5)
    for x,c in ((-70,2),(-47.5,4),(0,0)):
        yield patch('index'+str(c),c,x-1.5,-166.25,3,12.5,-50.5)


def picture(live,routes=(),detail=False,active=None,scale=False,view=None):
    keys=[10,11,12,13,14] if detail else list(live)
    items=[(*live[k],active!="A") for k in keys]+[(*pad(),active!="A")]
    if scale:items.extend(strip())
    for route in routes:
        items.extend((*a,route==active) for a in v.cables(plan,{'routes':[route]},parts))
    eye=[-.85,-.59,-.82] if detail else (view or [-.28,-1,-.45])
    return v.trim(v.draw.straight(items,eye,1340,980))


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
    if n < 48:
        image=v.draw_step(draft/name,plan,parts,f,settings,scene,False)
        if kind=='drive':
            rings=[(np.array([60,-10,z]),'ring') for z in (40,60,80)]
            top=v.trim(v.draw.straight([(*parts[1],True)],[0,-1,-.001],900,1280,marks=rings))
            image=v.beside(image,v.framed(top))
        if kind in ('foot-back-lock','foot-front-lock'):
            one=step['only'][0]
            detail=[(*parts[one],False),(*parts[step['refs'][0]],True)]
            seated=v.trim(v.draw.straight(detail,[1,0,.001],250,1080))
            image=v.beside(image,v.framed(seated))
        if kind=='brick':
            image=v.beside(power_panel(draft/name,np.eye(4)),image)
    elif kind in ('foam','test'):
        image=panel(kind)
    elif kind=='attach':
        image=v.beside(picture(parts,detail=True),picture(parts))
    elif kind.startswith('lead-'):
        active,=[port for port in step['routes'] if port not in step['fixedRoutes']]
        image=picture(live,step['routes'],active=active,scale=settings['strip'],view=step['eye'])
        image=append_wiring(image,plan,parts,[active])
    elif kind in ('open-pack','cells'):
        image=power_panel(draft/name,np.eye(4),aa=kind=='cells',opening=kind=='open-pack')
        if kind=='open-pack':
            laid=[parts[46]]
            moving=[]
            arrows=[]
            for k in (47,48,49,50,51,52):
                a,c,m=parts[k]
                moving.append((a,c,m,np.array([0.,98.,0.])))
                if k not in (49,52):
                    x,y,z=m[:3,3]
                    arrows.append(([x,y+8,z],[x,y+72,z]))
            detail=v.draw.step(draft/name,None,laid,moving,[.17,.45,-1],W=1030,H=810,boxparts=[],arrows=arrows)
            image=v.beside(v.trim(detail),image)
    else:
        routes=step.get('fixedRoutes',[])
        image=v.beside(picture(parts if kind=='lines' else live,routes,scale=settings['strip'],view=step['eye']),panel(kind))
    if kind in ('foot-back-flush','foot-front-flush'):
        # Seat the rings on loose axles, then pass both posts through the base.
        ids=step['join']
        caps=step_plan.Frame(dict(step,join=[],eye=[.62,.32,.70]),ids,
            [(step['refs'],[0,48,0])],ids+step['refs'])
        detail=v.view(caps,parts,{})
        if detail[-1]:missing.append((n,detail[-1]))
        image=v.stack(v.draw_step(draft/name,plan,parts,caps,{},detail,False),image)
    if 'axleView' in settings:
        image=v.stack(image,v.framed(axle_face(n,settings['axleView'])))
    if settings.get('scaleDetail'):
        image=v.stack(image,v.framed(scale_bar()))
    if n in (48,49):
        image=v.trim(image,24)
    image.save(draft/name)
    save(image,str(n))
write(draft/'reader.json',dict(kit='45544',steps=trays))
spec=plan['cover']
scene=[live[k] for k in spec['refs']]+[pad()]+v.cables(plan,spec,parts)
save(v.trim(v.draw.straight([(*a,True) for a in scene],spec['eye'],1650,1200)),'cover')
if missing:raise ValueError(missing)
