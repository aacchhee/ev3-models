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
            for y in (55,115):
                rect(490+sign*83-30,y,63,19,'#72c8bd')
        arrow(490,145,490,429)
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
            text(958,155,'10 × 10 mm')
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
        text(565,82,'60 × 60 mm')
        for x,y,h,name,c in [(298,364,12,'12 mm',pad),(836,364,36,'36 mm',pad),
                             (298,673,16,'A   16 mm',sample),(836,673,40,'B   40 mm',sample)]:
            rect(x-146,y-h*5,292,h*5,c)
            text(x,y+42,name)
    elif kind=='calibrate':
        side(284,12,'12 mm',pad)
        side(855,36,'36 mm',pad)
    elif kind=='first':
        side(284,14,'A',sample)
        text(835,227,'RIGHT',green,60)
        text(844,387,'5 s + 0.9 s',ink,53)
        text(844,580,'> 6 mm',green)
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
        text(843,387,'≤ 3 mm',green,56)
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
            items=list(parts.values())+v.cables(plan,plan['cover'],parts)
            overview=v.trim(v.draw.straight([(*a,True) for a in items],[.5,-.29,-1],1050,925))
            image=v.beside(overview,image)
    image.save(draft/name)
    save(image,str(n))
write(draft/'reader.json',dict(kit='45544',steps=trays))
spec=plan['cover']
scene=[parts[k] for k in spec['refs']]+v.cables(plan,spec,parts)
save(v.trim(v.draw.straight([(*a,True) for a in scene],spec['eye'],1650,1200)),'cover')
if missing:raise ValueError(missing)
