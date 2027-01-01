"""Draw the actual fork and receiver at the crank angle in model.ldr."""
from pathlib import Path
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

root = Path.cwd()
sys.path[:0] = [str(root/p) for p in ('cad/variants','cad','tools/hole-marks','tools')]
import step_plan, assembly, draw

folder = Path(__file__).resolve().parent
out = root / 'robots' / folder.name / 'guide'
credit = Image.open(out/'347.webp').getexif()
plan, lines, frames = step_plan.load(folder)
ink, green, red = '#193447', '#007859', '#c13429'
draw.PAL.update({25:'f18541',28:'6fc1aa',70:'d6a161'})


def part(i):
    fields = lines[i].split()
    code, matrix = assembly.reference(fields)
    return code[:-4], int(fields[1]), matrix, True


def text(im, xy, s, size=30, colour=ink):
    font = ImageFont.truetype('DejaVuSans-Bold.ttf',size)
    ImageDraw.Draw(im).text(xy, s, fill=colour, font=font, anchor='mm')


def save(im, name):
    im.save(out/(name+'.webp'), quality=93, exif=credit)


def overlay():
    index = 0
    for row in subprocess.check_output([sys.executable, folder/'catch_box.py'], text=True).splitlines():
        if row.startswith('0 '):
            name = row[2:]
            triangles = []
            continue
        v = np.array(row.split()[2:],float).reshape(4,3)
        if name in ('Pad','Side','Web'):
            # The drawn carriage is 4.3 mm forward of dead centre.
            v += np.array([-.997401,-.072045,0])*4.3/.4
        triangles.extend([v[[0,1,2]],v[[0,2,3]]])
        if len(triangles)==12:
            key = f'insert-{index}'
            draw.TUBE[key+'.dat'] = np.array(triangles), np.full(12,16)
            index += 1
            yield name, v[:,2].mean(), (key,int(row.split()[1]),np.eye(4),True)


panels = list(overlay())
fork = [p for n,z,p in panels[:5]]
shown = [p for n,z,p in panels if n!='Lift-off lid'
         and not (n in ('Box side','Side pad','Rim','Rear') and z>10)]
carriage = [part(i) for frame in frames[162:175] for i in frame.step['refs']]
allparts = [part(i) for frame in frames for i in frame.step['refs']]
plate = Image.new('RGB',(1200,810),'white')
plate.paste(draw.straight(carriage+fork,[-.38,-.55,1],1180,445),(10,5))
plate.paste(draw.straight(carriage+fork,[0,-1,.02],1180,300),(10,445))
text(plate,(312,771),'167   ·   169',31)
text(plate,(894,771),'94.7 mm',31,green)
# Top section across both black uprights. Green is the folded tape.
tabs = Image.new('RGB',(1200,1250),'white')
tabs.paste(plate)
d = ImageDraw.Draw(tabs)
d.line((56,805,1144,805),fill='#b9ced1',width=3)
d.line((600,850,600,1220),fill='#cad5d9',width=3)
d.rounded_rectangle((476,850,724,1098),12,fill='#899ba4',outline=ink,width=4)
text(tabs,(600,965),'⚙',76,'white')
for side,step in ((-1,167),(1,169)):
    u = 600+side*260
    x = u+side*16
    d.rounded_rectangle((u-130,870,u+130,1012),12,fill='#253542')
    text(tabs,(u,926),str(step),32,'white')
    d.rectangle((x-16,1012,x+16,1207),fill='#f4ac52',outline=ink,width=3)
    for turn in (-1,1):
        a = x+turn*18
        d.line([(a+turn*61,1019),(a,1019),(a,1173)],fill=green,width=13,joint='curve')
        text(tabs,(a+turn*37,1072),'2',31,green)
    text(tabs,(x,1230),'1',27)
text(tabs,(100,1185),'mm',32)
text(tabs,(600,1161),'←  16  →',34)
save(tabs,'176-d2')
for step,pin,axle,eye in ((13,148,149,[0,-1,0]),(15,191,192,[0,1,0])):
    plate = Image.new('RGB',(780,422),'white')
    plate.paste(draw.straight([part(pin),part(axle)],eye,750,240,up=(1,0,0)),(15,0))
    plate.paste(draw.straight([part(axle)],eye,382,157,up=(1,0,0)),(382,192))
    text(plate,(658,375),'1L',34,green)
    text(plate,(486,375),'1L',34,ink)
    ImageDraw.Draw(plate).line((573,172,573,360),fill=green,width=4)
    save(plate,str(step)+'-d2')
    # Mark the pin mouth only. A ring over the loose axle hides the shaft.
    frame = frames[step-1]
    stock = [part(i)[:3] for i in frame.before]
    loose = part(axle)[:3]
    shift = np.array(frame.pull[0][1])
    rows = [[p,c,m[:3,3].tolist(),m[:3,:3].ravel().tolist()] for p,c,m in stock+[loose]]
    import pull
    arrows = pull.pull(assembly.lib,rows,[([len(stock)],shift)])[1]
    (root/'build').mkdir(exist_ok=True)
    offsets = np.zeros((len(rows),3))
    offsets[-1] = shift
    rings = [m for m in draw.marks(rows,offsets)
             if np.linalg.norm(m[0]-part(pin)[2][:3,3]) < 32]
    detail = draw.step(root/'build'/'socket.png',step,stock,[(*loose,shift)],
                       frame.step['second'],arrows=arrows,W=1100,H=960,
                       rings=rings,boxparts=[loose[:2]])
    save(detail,str(step)+'-d')
    # A lateral view separates the loose shaft and the receiving mark.
    side = 1 if step == 15 else -1
    main = draw.step(root/'build'/'socket.png', step, stock, [(*loose,shift)],
                     [.82,-.54,.52*side], arrows=arrows, W=1400, H=1100,
                     rings=rings,boxparts=[loose[:2]])
    save(main,str(step))
cover = draw.straight(allparts+[p for _,_,p in panels],[-.42,-.28,1],1300,1000)
save(cover,'cover')
plate = draw.straight(allparts+shown,[-.18,-.19,1],1400,1100)
d = ImageDraw.Draw(plate)
# Loading is only through the open lid with A disconnected and at rest.
for coords in ((620,19,755,154),(755,19,620,154)):
    d.line(coords,fill='white',width=23)
    d.line(coords,fill=red,width=14)
d.ellipse((907,362,1049,504),fill='#fffdf4',outline=ink,width=4)
d.arc((903,373,1021,490),276,438,fill='#c9ced1',width=5)
d.line((975,95,975,295),fill=green,width=16)
d.polygon(((940,285),(1010,285),(975,337)),fill=green)
text(plate,(976,56),'1 × Ø 40',36)
d.line((1110,351,1164,351,1164,634),fill=ink,width=6)
d.polygon(((1134,630),(1194,630),(1164,678)),fill=ink)
text(plate,(1166,730),'≥ 80',33)
text(plate,(944,625),'89',34)
# Separate hold-downs on a fixed lower rail and the base runner.
for x,y,y2 in ((704,471,1060),(541,971,1053)):
    d.line([(x-21,y-4),(x,y),(x,y2)],fill='white',width=22)
    d.line([(x-21,y-4),(x,y),(x,y2)],fill='#007859',width=13)
d.line((20,1074,1370,1074),fill=ink,width=10)
text(plate,(798,875),'200',29)
text(plate,(798,914),'201',29)
text(plate,(85,541),'347',39)
# End section in the well, 5 pixels per mm, y zero at the pad centre.
page = Image.new('RGB',(1400,2060),'white')
page.paste(plate)
d = ImageDraw.Draw(page)
d.line((75,1120,1325,1120),fill='#b7c7cd',width=3)
x,y = 700,1430
def panel(left,top,right,bottom,colour):
    d.rectangle((x+5*left,y+5*top,x+5*right,y+5*bottom),fill=colour,outline=ink,width=2)


def dimension(a,b,label,at):
    d.line((a,b),fill=ink,width=4)
    for (u,v),(p,q) in ((a,b),(b,a)):
        i,j = np.sign(p-u),np.sign(q-v)
        d.polygon([(u,v),(u+18*i+8*j,v+18*j+8*i),(u+18*i-8*j,v+18*j-8*i)],fill=ink)
    text(page,at,label,36)


panel(-45,-45,45,112,'#e6f6fc')
panel(-44,-45,44,110,'white')
panel(-44,100,44,110,'#7bd8b5')
panel(-44,-45,-34,100,'#7bd8b5')
panel(34,-45,44,100,'#7bd8b5')
panel(-45,-46,45,-45,ink)
for side in (-1,1):
    u = x+225*side
    d.line([(u-30*side,1184),(u+20*side,1184),(u+20*side,1230),(u,1230)],fill=green,width=12)
    d.line((u+12*side,1300,u+97*side,1300),fill=ink,width=3)
    d.line((u-32*side,1319,u-32*side,1300,u+14*side,1300),fill=ink,width=4)
    text(page,(u+144*side,1300),'10',34)
for t in range(456,1158,28):
    d.line((t,y,t+14,y),fill=ink,width=3)
panel(-11,-8,11,8,'#f2954c')
d.ellipse((600,1730,800,1930),fill='#fff9e9',outline=ink,width=5)
d.arc((617,1745,771,1921),281,434,fill='#a5b7bf',width=4)
text(page,(291,1826),'1 × Ø 40',38)
text(page,(291,1198),'347   ·   mm',36)
d.line((935,1205,1180,1205),fill=ink,width=3)
dimension((1158,1205),(1158,1430),'≥ 45',(1258,1320))
dimension((530,1580),(870,1580),'≥ 68',(700,1528))
dimension((480,2007),(920,2007),'88',(700,2040))
# Section normal to the rails at 56 mm from the rear mark.
ends = Image.new('RGB',(1400,2850),'white')
ends.paste(page)
d = ImageDraw.Draw(ends)
d.line((48,2100,1352,2100),fill='#b9ced1',width=3)
text(ends,(700,2163),'347   ·   56 mm',35)
d.line((700,2215,700,2810),fill='#a6b9c1',width=3)
for sign in (-1,1):
    def pt(a,b):
        return round(700+sign*12*a),round(2550+12*b)
    def box(a,b,c,e,colour):
        x,y=pt(a,b)
        u,v=pt(c,e)
        d.rectangle((min(x,u),y,max(x,u),v),fill=colour,outline=ink,width=3)
    box(28,-27.4,46.3,-21.1,'white')
    text(ends,pt(37,-24),'259 / 260',26)
    box(20.4,-20,27.6,-12,'#536570')
    for j in range(3):
        box(20.4,-12+8*j,29.3,-4+8*j,'#6c8290')
    box(21.5,12.15,48,17.15,'#f7ce84')
    box(33,17.15,54,24,'#e5b566')
    strap=[(32,23),(32,18),(21,18),(18,12),(18,-20.45),(33,-20.45),
           (33,5),(48.6,11.8),(48.6,16.5),(54.5,17.5),(54.5,23)]
    d.line([pt(a,b) for a,b in strap],fill=green,width=7,joint='curve')
    text(ends,pt(24,-16),'181' if sign<0 else '182',27,'white')
    text(ends,pt(24,8),'200' if sign<0 else '201',27,'white')
    text(ends,pt(41,-10),'3 mm',32,green)
    d.line([pt(34,-10),pt(37,-10)],fill=green,width=4)
    text(ends,pt(11,-7),'18',28,green)
    d.line([pt(13.5,-7),pt(17.5,-7)],fill=green,width=4)
text(ends,(700,2680),'2 ×',44,green)
save(ends,'347-d3')

# Side elevation through the guard. External switch on its own lead.
items = [part(i) for f in frames for i in f.step['refs'] if i not in (199,200,201)]
items += [p for n,z,p in panels]
for i in (199,200,201):
    code, colour, matrix, fresh = part(i)
    moved = matrix.copy()
    moved[:3,3] += np.array([248,54,17.2])/.4
    items.append((code,colour,moved,fresh))
eye = [0,0,1]
plate = draw.straight(items,eye,1420,1010,zoom=.71)
lo,hi = draw.frame(items,eye,0,(0,-1,0))
def xy(x,y):
    return tuple(np.round((np.array([-x,y])/.4-(lo+hi)/2)*.71+[710,505]).astype(int))
d = ImageDraw.Draw(plate,'RGBA')
x1,base = xy(205,9.69)
x2,top = xy(-335,-410.31)
d.rectangle((x1,top,x2,base),fill=(60,165,201,19),outline='#20799d',width=8)
d.line((20,base,1400,base),fill=ink,width=12)
for xx in (x1,x2):
    d.rectangle((xx-15,base-35,xx+15,base+20),fill=green)
lead = [(157.6,-43),(178,-43),(186,-39),(191,-31),(191,-7),(196,3),(205,7),
        (236,7),(257,-3),(280,-15),(320,-15),(359,-15)]
d.line([xy(x,y) for x,y in lead],fill='#996400',width=8,joint='curve')
text(plate,(710,49),'351    ·    540 × 260 × 420 mm',36)
text(plate,(178,base-142),'1   ·   25 cm',32)
text(plate,(173,base+72),'0.2 s',34,green)
text(plate,(710,base+72),'12 × 5 mm',33)
d.line([(x1+10,base+7),(490,base+70),(580,base+70)],fill=ink,width=3)
for x in (120,204):
    d.line((x,base-205,x,base-170),fill=green,width=16)
save(plate,'351-d4')
