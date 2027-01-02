from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
out=Path('robots/cable-car/guide')
ink='#1c354b';teal='#008064';red='#ce4525';grey='#c0ced7';blue='#1367b7'
def line(a,c=ink,w=8):d.line(a,c,w,joint='curve')
def txt(x,y,t,c=ink,n=32):d.text((x,y),t,c,ImageFont.truetype('DejaVuSans-Bold.ttf',n),anchor='mm')
def box(x,y,w,h,c=grey):d.rounded_rectangle([x,y,x+w,y+h],12,c,ink,3)
def circ(x,y,r,c):d.ellipse([x-r,y-r,x+r,y+r],c,ink,3)
def arrow(x,y,u,v,c=teal):
 line([x,y,u,v],c,9);a,b=u-x,v-y;l=(a*a+b*b)**.5;a*=24/l;b*=24/l
 d.polygon([(u,v),(u-a-b*.6,v-b+a*.6),(u-a+b*.6,v-b-a*.6)],c)
def wheel(x,y,r):
 circ(x,y,r,ink);circ(x,y,r*.72,grey);circ(x,y,r*.26,'white')
for i in range(98,106):
 im=Image.new('RGB',(1200,680),'white');d=ImageDraw.Draw(im)
 if i==98:
  for x in [180,550]:wheel(x,210,128)
  for x in (37,692):box(x-16,336,32,36,red);box(x-30,372,60,37)
  txt(360,496,'4 × 3713')
  for x in [325,402]:box(x,180,32,232,'#dde5eb')
  line([6,350,730,350],blue,19);arrow(78,409,205,409)
  wheel(550,434,56);txt(180,464,'Ø 5 mm',blue);txt(550,539,'2 × 4185')
  box(803,310,308,210);box(854,340,206,88,'white')
  box(808,522,298,28);circ(957,146,18,blue)
  line([(957,123),(931,130),(780,305),(780,558),(1134,558),(1134,305),(983,130),(957,123)],red,7)
  txt(957,54,'2 ×   +3 mm',red);txt(957,471,'EV3');txt(360,594,'4.8 – 5.2 mm',blue)
 elif i in (99,101,103):
  box(38,530,1124,108,'#badbe9');line([45,180,600,235,1155,180],blue,9)
  for x in ([] if i==99 else [264,936]):box(x-10,108,20,220,'#f6aa52')
  for x in [523,677]:wheel(x,182,46)
  box(466,259,268,164);txt(600,336,'EV3')
  for x,n in [(443,1),(757,3)]:box(x-20,215,40,50,red);txt(x,168,str(n))
  if i!=103:
   for a,b in ([] if i==99 else [(46,258),(945,1154)]):arrow(a,80,b,80);txt((a+b)/2,39,'40 cm')
   txt(600,54,'2 m' if i==99 else '2 m   ·   Ø 140 mm');arrow(94,185,94,524);txt(194,380,'165 mm',ink,26)
   box(493,417,214,32,teal);box(478,410,28,65);box(694,410,28,65);circ(492,463,12,red);circ(708,463,12,red);line([491,476,707,476],ink,2);arrow(600,476,600,525);txt(828,490,'15–50 mm');txt(600,588,'≤ 25 mm ↓',blue)
  else:
   arrow(649,92,909,92);txt(583,90,'①',teal,48);arrow(918,470,283,470);txt(600,587,'②    3 → 1    ■',ink,42)
 elif i==100:
  box(40,570,1120,83,'#badbe9');line([15,108,1185,108],blue)
  for x in [510,690]:wheel(x,62,43);line([x,112,x,357])
  box(452,190,296,163);txt(600,268,'EV3')
  box(429,354,342,26,teal)
  for x in [171,809]:
   box(x,192,220,180,'#ffcc84');txt(x+110,280,'500 g')
   line([x+110,371,600,385],red,7)
  txt(600,479,'60 s    ·    1 kg    ·    A ×',ink,42)
  txt(600,611,'500 mm   /   2000 mm')
  arrow(1113,395,1113,561);txt(1008,478,'> 0 mm')
 elif i==102:
  wheel(601,221,150);line([190,470,1010,470],blue)
  arrow(688,410,495,410);txt(940,210,'3',red,54);txt(260,210,'1',red,54)
  txt(600,580,'3 → 1    ·    ↶    ■',teal,52)
 else:
  box(94,68,360,95);box(130,168,290,100,teal)
  txt(274,114,'EV3');txt(279,216,'AA')
  if i==105:arrow(272,289,272,505)
  else:txt(270,421,'A   1   3   ×',red,46)
  box(708,86,360,167);txt(888,160,'EV3')
  for x in [710,1030]:box(x,240,35,150)
  y=262 if i==104 else 430
  box(755,y,267,36,teal)
  for x in [767,1010]:box(x-11,y+36,22,80)
  if i==104:
   for x,u in [(710,594),(1065,1182)]:
    for j in (323,363):
     sign=1 if x>850 else -1
     line([x-sign*60,j,x+sign*16,j],red,12)
     box(x if sign>0 else x-32,j-15,32,30,red)
     arrow(x+sign*40,j,u,j)
   txt(890,488,'8 ×   32054');txt(890,554,'105–106  ·  111–112')
  else:arrow(891,285,891,420);txt(889,608,'2 ×   9L')
 ex=Image.Exif();ex[0x8298]='Brick Studio · CC BY-SA 4.0 · LDraw.org CC BY 2.0 / 4.0'
 im.save(out/f'{i+18}.webp',quality=94,exif=ex)

# 98. Looking down the line through the frame gap, then from the side.
im=Image.new('RGB',(1200,770),'white');d=ImageDraw.Draw(im)
txt(292,44,'2 ×   Ø 1.5 mm',ink)
txt(905,44,'8 mm',ink)
# The frame is behind the section. Rope at y=30.5, rail top at 44.4.
box(208,83,160,223,'#e4ebf0');box(240,113,96,161,'white')
for x in (176,368):
 for y in (98,162,290):box(x,y,32,32)
circ(288,252,10,blue)
box(144,420,288,176);txt(288,507,'EV3')
box(144,597,288,32,teal)
box(222,630,132,12,'#f6aa52')
line([(288,236),(264,241),(152,289),(136,394),(136,646),(440,646),(440,394),(424,289),(312,241),(288,236)],red,6)
arrow(288,704,288,650);txt(400,717,'3 mm')
# Two 8 mm frames centred at ±8 mm along the line.
for x in (857,921):box(x,83,32,223)
for x in (744,1064):wheel(x,150,92)
line([659,252,1149,252],blue,17)
box(654,290,502,32)
box(681,420,448,176);txt(905,507,'EV3')
for s,c in [(-1,red),(1,teal)]:
 x=905+s*96
 box(x-16,597,32,32,teal)
 line([(905+s*8,238),(905+s*8,287),(x,394),(x,644)],c,7)
 circ(x,644,10,c)
 txt(x,703,'9L',ink)
for x in (889,921):line([x,67,x,82],ink,3)
line([889,71,921,71],ink,3)
im.save(out/'116-d.webp',quality=96,exif=ex)
