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
guide=ROOT/'robots'/'sample-lab'/'guide'
draft=ROOT/'build'/'sample-lab'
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
from PIL import ImageDraw
from battery_views import power_panel

ink='#16384a'
red='#b93642'
green='#0c7558'
paper='#e5edf2'
pad='#f5bd51'
sample='#98d9df'


def chart(kind):
    """Plan, weighing and side views of the external fixtures."""
    im=Image.new('RGB',(1140,760),'white')
    p=ImageDraw.Draw(im)
    def text(x,y,s,c=ink,size=42):
        p.text((x,y),s,font=v.draw.F(size),anchor='mm',fill=c)
    def rect(x,y,w,h,c):
        p.rectangle((x,y,x+w,y+h),fill=c,outline=ink,width=4)
    def arrow(x,y,u,w):
        p.line((x,y,u,w),green,5)
        for i,j in [(x,y),(u,w)]:
            p.ellipse((i-7,j-7,i+7,j+7),fill=green)
    def scale_card(x,y,w,h,m):
        rect(x-w*m,y-h*m,w*m,h*m,'#f8e7ae')
        for j in range(1,h):
            p.line((x,y-j*m,x-(5 if j%5==0 else 2)*m,y-j*m),ink,2)
        for j in range(1,w):
            p.line((x-j*m,y,x-j*m,y-(5 if j%5==0 else 2)*m),ink,2)
        p.ellipse((x-6,y-6,x+6,y+6),fill=green)
        text(x,y+36,'0',green,34)
    def side(x,h,tag,c,scale=4.5,y=604):
        p.line((x-255,y,x+255,y),ink,6)
        for sign in (-1,1):
            rect(x+sign*43*scale-5*scale,y-6*scale,10*scale,6*scale,red)
        rect(x-30*scale,y-h*scale,60*scale,h*scale,c)
        rect(x-48*scale,y-(h+20)*scale,96*scale,20*scale,paper)
        text(x,y-(h+10)*scale,'100 g')
        text(x,y+56,tag,c=ink)
        arrow(x-40,110,x-40,y-(h+24)*scale)
        arrow(x+40,110,x+40,y-(h+24)*scale)
        for a in (x-40,x+40):
            rect(a-29,49,58,42,'#89999e')
    if kind in ['centre','stops']:
        rect(140,32,700,684,'#f7f9fb')
        for a in (470,510,430,550):
            rect(a-12,40,24,103,paper)
        for sign in (-1,1):
            for y,shift in ((55,60),(115,60)):
                rect(490+sign*shift-41,y,82,19,'#72c8bd')
        p.line((380,109,600,109),ink,9)
        arrow(490,109,490,429)
        if kind=='centre':
            p.line((490,109,861,109),green,4)
            p.line((490,429,861,429),green,4)
            arrow(861,109,861,429)
            text(993,271,'64 mm',green)
            text(955,55,'90°',green)
        p.line((462,429,518,429),ink,6)
        p.line((490,401,490,457),ink,6)
        if kind=='stops':
            for width in [480,300]:
                h=width//2
                p.rectangle((490-h,429-h,490+h,429+h),outline=ink,width=4)
            for x in [250,680]:
                for y in [189,619]:
                    rect(x,y,50,50,red)
            text(490,518,'60 mm')
            text(490,627,'96 mm')
            arrow(733,209,914,209)
            text(986,155,'10 × 10 mm',size=36)
            rect(913,514,100,60,red)
            text(963,451,'6 mm')
        else:
            for a in [410,570]:
                p.ellipse((a-48,381,a+48,477),outline=ink,width=5)
            text(987,395,'4 ×')
            rect(936,451,103,32,'#72c8bd')
    elif kind=='weight':
        rect(128,352,884,257,paper)
        rect(185,200,770,152,'#fbf5e2')
        for x in [431,577]:
            rect(x,223,132,106,'#849ba6')
        rect(185,188,770,16,'#ccb682')
        text(574,98,'96 × 96 mm')
        text(83,277,'20',size=36)
        text(83,323,'mm',size=32)
        rect(307,404,526,140,'#f2fff1')
        text(570,474,'100 ± 1 g',green,62)
    elif kind=='gauges':
        text(565,45,'60 × 60 mm')
        scale_card(460,240,42,22,6)
        scale_card(935,273,22,42,5)
        text(112,187,'22 mm',green,36)
        text(1035,170,'42 mm',green,36)
        for x,y,h,name,c in [(298,476,12,'12 mm',pad),(836,442,36,'36 mm',pad),
                             (298,673,16,'A   16 mm',sample),(836,691,40,'B   40 mm',sample)]:
            rect(x-146,y-h*3,292,h*3,c)
            text(x,y+42,name)
    elif kind=='calibrate':
        side(284,12,'12 mm',pad)
        side(855,36,'36 mm',pad)
    elif kind=='first':
        side(438,14,'A',sample)
        scale_card(205,604,42,22,4.5)
        text(885,178,'22 / 42 mm',green,43)
        text(846,268,'¼ s',green,48)
        text(844,348,'Keep clear',ink,48)
        text(844,411,'Read ruler',green,48)
        text(844,480,'Lift last box',green,46)
        p.line((205,541,273,541),green,4)
        text(844,556,'≥ 10 mm',green)
        text(844,650,'6 mm',red)
    elif kind=='repeat':
        for i,h in enumerate([14,38,14,38]):
            x=39+277*i
            rect(x,607-7*h,226,7*h,sample)
            rect(x-13,507-7*h,252,100,paper)
            text(x+112,557-7*h,'100 g',size=36)
            text(x+112,667,'ABAB'[i])
            text(x+112,97,str(i+1),green)
    elif kind=='verify':
        side(284,12,'12 mm',pad)
        text(843,221,'A     B',ink,66)
        text(843,335,'A₁ ↔ A₂    ≤ 3 mm',green,40)
        text(843,408,'B₁ ↔ B₂    ≤ 3 mm',green,40)
        text(843,530,'| A − B | ≥ 16 mm')
    elif kind=='reject':
        side(284,6,'6 mm',red)
        p.polygon([(643,302),(1074,409),(1055,498),(624,390)],fill=paper,outline=ink,width=5)
        for x in [284,845]:
            p.line((x-146,213,x+146,616),red,15)
            p.line((x+146,213,x-146,616),red,15)
    else:
        text(540,259,'height.py',ink,82)
        text(540,469,'4     /     60 s',green,60)
    return v.trim(im)


def overhang():
    im=Image.new('RGB',(1260,620),'white')
    pen=ImageDraw.Draw(im)
    def box(x,y,w,h,c):
        pen.rectangle((x,y,x+w,y+h),fill=c,outline=ink,width=5)
    # Viewed edge-on with the left side resting on the book.
    box(420,372,770,180,'#b0d4dd')
    for j in range(5):
        pen.line((426,413+j*25,1186,413+j*25),fill='white',width=8)
    box(93,126,263,367,'#dddfe3')
    for y in (161,340):
        pen.ellipse((110,y,244,y+134),outline=ink,width=6,fill='#e85945')
        pen.ellipse((122,y+12,232,y+122),outline=ink,width=5,fill='#666c78')
    box(295,305,866,67,'#bdc6cc')
    box(472,251,548,54,'white')
    box(295,251,61,54,"#dddfe3")
    for x in (309,505,589,846,930):
        box(x,182,30,69,'#3673bc')
    pen.line((40,557,1220,557),fill=ink,width=8)
    pen.text((826,463),'≥ 10 mm',font=v.draw.F(49),anchor='mm',fill=ink,stroke_width=6,stroke_fill='white')
    pen.text((788,82),'5 ×     39 → 40',font=v.draw.F(52),anchor='mm',fill=green)
    return v.trim(im)


def end_detail(frame,n):
    # Keep the insertion direction. Clip only the long posts well below the new piece.
    keys=frame.step['refs']
    located=[parts[k][2][:3,3] for k in keys]
    earlier=[k for k in frame.before if parts[k][2][1,3]<-235 and
             np.sign(parts[k][2][0,3])==np.sign(located[0][0])]
    bg=[parts[k] for k in earlier]
    new=[(*parts[k],np.zeros(3)) for k in keys]
    eye=frame.step['eye']
    view=v.draw.step(draft/name,None,bg,new,eye,boxparts=[],W=980,H=670,focus="new")
    return v.framed(v.trim(view))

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
    if n<=54:
        image=v.draw_step(draft/name,plan,parts,f,settings,scene,False)
        if kind=='brick':
            image=v.beside(power_panel(draft/name,np.eye(4)),image)
        if kind=='lead-four':
            image=append_wiring(image,plan,parts,['4'])
    elif kind in ('open-pack','cells'):
        image=power_panel(draft/name,np.eye(4),aa=kind=='cells',opening=kind=='open-pack')
    else:
        image=chart(kind)
        if kind in ('centre','program'):
            items=list(parts.values())+v.cables(plan,{'routes':['4']},parts)
            overview=v.trim(v.draw.straight([(*a,True) for a in items],[.5,-.29,-1],1050,925))
            image=v.beside(overview,image)
    if 9<=n<=16 or 30<=n<=37:
        image=v.stack(image,end_detail(f,n))
    if n in (38,39):
        image=v.stack(image,v.framed(overhang()))
    if n in (42,45):
        ids=(60,65) if n==42 else (6,31,60,62,64,65)
        feet=[(*parts[k],k in (60,62,64,65)) for k in ids]
        image=v.stack(image,v.framed(v.trim(v.draw.straight(feet,[.05,-.1,-1],900,510))))
    if n==65:
        placed=[parts[72]]
        moving=[]
        arrows=[]
        for k in range(73,79):
            a,c,m=parts[k]
            moving.append((a,c,m,np.array([0.,95.,0.])))
            if k not in (75,78):
                x,y,z=m[:3,3]
                arrows.append(([x,y+8,z],[x,y+72,z]))
        detail=v.draw.step(draft/name,None,placed,moving,[.17,.45,-1],W=1030,H=810,boxparts=[],arrows=arrows)
        image=v.beside(v.trim(detail),image)
        loose={**plan,'routes':{'4':{**plan['routes']['4'],'ends':[1]}}}
        image=append_wiring(image,loose,parts,['4'],[],unplug=True)
    image.save(draft/name)
    save(image,str(n))
write(draft/'reader.json',dict(kit='45544',steps=trays))
spec=plan['cover']
scene=[parts[k] for k in spec['refs']]+v.cables(plan,spec,parts)
save(v.trim(v.draw.straight([(*a,True) for a in scene],spec['eye'],1650,1200)),'cover')
if missing:raise ValueError(missing)
