"""Dimensioned assembly details, all dimensions in millimetres."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
folder=Path('robots/cable-car/guide')
ink='#19324b';blue='#086ca7';green='#007650';grey='#c6d6e2';red='#d64425'
def line(xy,c=ink,w=5):d.line(xy,c,w,joint='curve')
def box(x,y,u,v,c=grey):d.rounded_rectangle((x,y,u,v),7,c,ink,3)
def text(x,y,t,c=ink,size=28):d.text((x,y),t,c,ImageFont.truetype('DejaVuSans-Bold.ttf',size),anchor='mm')
def span(x,u,y,label):
 line([x,y,u,y],green,3)
 for z in [x,u]:line([z,y-14,z,y+14],green,4)
 text((x+u)/2,y-32,label,green)
def eye(x,y):
 d.ellipse([x-12,y-12,x+12,y+12],'white',ink,3)
for n in [10,22,23,35,36,66,6,37,99,87,88,93,94,7,8,9,15,18,83,89,95,96,97]:
 im=Image.new('RGB',(980,464),'white');d=ImageDraw.Draw(im)
 if n in (22,23,35,36):
  for y in (80,172,356):
   box(108,y-21,845,y+21)
   for j in range(15):eye(155+46*j,y)
  x=339 if n in (22,23) else 661
  for y in ([80,172,356] if x==339 else [172,356]):
   d.ellipse([x-16,y-16,x+16,y+16],green);eye(x,y)
  text(x,32,'5' if x==339 else '4',green);text(157 if x==339 else 799,32,'1');text(247 if x==339 else 707,420,'A',red)
 elif n==66:
  box(225,154,721,286);box(142,176,225,264,red);text(462,220,'1');text(823,220,'EV3');line([721,220,780,220],blue,9);text(299,380,'←  1',red,40)
 elif n==10:
  for x,z in [(245,245),(700,756)]:
   box(x-148,96,x-100,338);box(x+100,96,x+148,338);box(z-69,85,z+69,350,ink);line([x-145,222,x+145,222],grey,14)
   text(x,403,'✓' if x==245 else '×',green if x==245 else red,48)
  for x in (245,700):line([x-12,222,x+12,222],green,7);line([x,210,x,234],green,7)
 elif n in (6,37):
  # Look at the upper rear rail from the motor side. Hole 1 is x=+140 LDU.
  x=lambda hole: 56+62*(hole-1)
  box(25,64,955,126)
  for hole in range(1,16):
   eye(x(hole),95)
   if hole in (1,3,6,15):text(x(hole),32,str(hole),green if hole in (1,6) else ink)
  for h in (2,4):d.ellipse([x(h)-10,85,x(h)+10,105],ink)
  line([x(3)-10,95,x(3)+10,95],blue,6)
  line([x(3),85,x(3),105],blue,6)
  text(908,156,'15L')
  # The inside run joins the two holes behind the beam.
  for h in (1,6):line([x(h),95,x(h),72],red,4)
  for u in range(x(1)+16,x(6)-10,20):line([u,72,u+9,72],red,4)
  # End elevation, red sling and green keeper joined at the underside.
  box(87,205,273,379,'#edf3f7')
  box(87,150,273,204)
  text(180,289,'A',blue,42)
  for h in (1,6):d.ellipse([x(h)-16,79,x(h)+16,111],outline=green,width=6)
  line([(x(1),95),(74,382),(180,392),(286,382),(x(6),95)],red,9)
  line([(180,393),(85,373),(85,177),(275,177),(275,373),(180,393)],green,6)
  d.ellipse([169,382,191,404],green,ink,2)
  text(194,437,'Ø 1.5 mm')
  line([424,155,424,441],grey,2)
  # Side elevation. Rear top hole 28 mm from the mounting face.
  box(477,238,521,282)
  box(477,326,521,370)
  box(521,196,819,324,'#edf3f7')
  box(818,201,919,319,grey)
  box(879,226,923,290,ink)
  text(754,259,'A',blue,36)
  box(565,152,697,196)
  for a in (587,631,675):eye(a,174)
  line([477,244,477,260,521,260,675,330],red,9)
  line([675,174,675,330],green,7)
  for y in (174,330):d.ellipse([665,y-10,685,y+10],green,ink,2)
  line([521,372,521,425],grey,3);line([675,341,675,425],grey,3)
  span(521,675,418,'28 mm')
 elif n==99:
  for i in (0,1):
   a=22+490*i
   for x in (a+23,a+407):
    for y in (173,255):d.ellipse([x-20,y-20,x+20,y+20],red,ink,3)
   for x in (a+100,a+330):
    box(x-55,133,x+55,295,ink)
    for y in range(145,292,22):line([x-44,y,x+44,y],grey,4)
   for x in (a+193,a+237):
    for y in (108,284):box(x-14,y,x+14,y+36)
   k=90*i
   line([a,214-k,a+430,214+k],red if i else blue,14)
   text(a+215,381,'×' if i else '✓',red if i else green,68)
  text(490,48,'A ×    ↔',ink,48)
 elif n in (87,88,93,94):
  # Cross section through a pair of aligned upright and seat-block holes.
  # The head remains outside. Both split stems span the full 16 mm.
  box(358,86,504,378,'#e4e9ed')
  box(505,86,651,378,'#344958')
  for y in (159,305):
   box(358,y-49,651,y+49,'white')
   box(358,y-42,650,y+42,'#d72e26')
   box(212,y-66,357,y+66,'#d72e26')
   line([583,y,651,y],'white',10)
   line([229,y-64,229,y+64],'#9c221c',5)
  if n in (88,94):im=im.transpose(Image.Transpose.FLIP_LEFT_RIGHT);d=ImageDraw.Draw(im)
  text(490,40,'2 × 32054',ink,32)
  text(490,427,'8 mm + 8 mm',green,28)
 elif n in [7,8,9,15,18]:
  box(180,128,260,354);text(220,398,'15L')
  if n==7:box(24,105,179,370,'#edf3f7');text(99,160,'A')
  box(102 if n==7 else 182,222,738,254,ink)
  if n==9:
   box(328,118,592,366,'#eef3f6');box(328,222,592,254,ink)
   text(460,170,'56908');span(592,738,91,'14.6');span(260,328,412,'6.8')
  if n==18:
   for x in (260,340,500,580):box(x,199,x+80,274,red)
   for x in (420,460):box(x,116,x+40,363)
   text(460,408,'2 × 4185');span(660,738,96,'7.8')
  if n in [7,8,15]:span(260,738,93,'47.8 mm')
  text(856,241,'8L' if n==7 else '7L / 8L' if n==9 else '7L',blue)
 elif n in [83,89]:
  box(235,56,745,207,'#edf3f7');text(490,126,'EV3')
  box(340,207,640,233,green);box(220,234,760,284)
  for x in (174,760):
   box(x,231,x+46,396,ink);eye(x+23,320);eye(x+23,370)
  text(490,352,'1.2 mm   /   AA  8.4 mm',green)
 else:
  port={95:'A',96:'1',97:'3'}[n]
  text(490,47,port+'    ·    '+('50 cm' if n==97 else '35 cm'),blue)
  text(489,236,'↔',blue,48)
  for x in (100,580):
   box(x,120,x+310,350)
   box(x+55,159,x+255,307,'white')
   box(x+74,175,x+236,293,'#dde8ef')
   a=x+92 if x==100 else x+168
   box(a,280 if x==100 else 131,a+50,337 if x==100 else 188,green)
   box(x+85,220,x+225,245,ink)
   text(x+155,399,port if x==100 else 'EV3')
  # Upper four holes of a 15L upright, counted down from the switch.
  canvas=Image.new('RGB',(980,708),'white')
  canvas.paste(im.resize((784,371)),(98,0));im=canvas;d=ImageDraw.Draw(im)
  run={95:70,96:57,97:61}[n]
  colour={95:'#116fc5',96:'#bb4e00',97:'#187751'}[n]
  box(232,375,282,676)
  for j in range(6):eye(257,400+50*j)
  text(178,400,'1')
  text(178,550,'4',green)
  text(431,420,'15L   ·   '+('3' if n!=96 else '1'))
  line([(705,395),(741,439),(757,485),(757,587),(741,629),(705,671)],colour,21)
  for y in (541,559):line([257,550,330,y,729,y],green,5)
  d.ellipse([728,520,785,580],outline=green,width=6)
  span(284,746,640,'≈ '+str(run)+' mm')
  text(864,550,port,colour,42)
 ex=Image.Exif();ex[0x8298]='Brick Studio · CC BY-SA 4.0'
 im.save(folder/f'{n if n<28 else n+18}-d.webp',quality=96,exif=ex)

# Guide wheels and lower rail fasteners, end elevations and axial sections.
for n in (32,40,42,43,44,45,49,71):
 im=Image.new('RGB',(980,464),'white');d=ImageDraw.Draw(im)
 if n in (32,40):
  box(240,282,740,382)
  for x in (290,690):box(x-30,292,x+30,407,blue)
  for x in (390,590):
   box(x-35,183,x+35,281,red)
   for y in (181,266):box(x-45,y,x+45,y+15,red)
   box(x-21,184,x+21,376,'#eaca90')
   line([x-26,281,x+26,281],ink,5)
   text(x,120,'↻',green,48)
  d.ellipse((459,181,521,243),blue)
  text(116,221,'3713')
  line([194,221,354,221],ink,3)
  text(114,336,'3749')
  line([180,336,390,336],ink,3)
  text(840,211,'Ø 5 mm',blue)
  span(434,546,433,'≈ 9 mm')
 else:
  # Inner end at left, outer end at right. One stud is 120 pixels.
  for j,t in enumerate(('42003','15L','3L','3L')):
   a=249+120*j
   if j<2 or n in (49,71):
    box(a,162,a+120,282,ink if not j else grey);text(a+60,117,t,ink,24)
  start=249 if n in (42,44) else 189
  box(start,193,start+600,251,'#b4c2ce')
  if n not in (42,44):box(189,168,249,276,'#ffd747')
  if n in (49,71):box(729,168,789,276,'#ffd747')
  span(start,start+600,393,'5L')
  if n not in (49,71):
   if n in (43,45):
    text(144,230,'① ↑',green,36);text(662,110,'② ← 4 mm',blue)
   else:text(136,222,'0 mm',blue)
   text(665,222,'24 mm' if n in (42,44) else '20 mm',ink,25)
   line([489,162,489,282],blue,3)
  text(490,46,'2 ×',green,34)
 im.save(folder/f'{n}-d.webp',quality=96,exif=ex)

# Seated 933c01 in side section. Local Z points out, socket lip at +9 LDU.
from render import step_plan,unpack,lead,g,np
import draw
plan,placements,_=step_plan.load(Path(__file__).parent)
ps={k:unpack(v) for k,v in placements.items()}
plug=g.lib.triangles(lead.PLUG).reshape(-1,3,3)
for n,key in [(113,'A'),(114,'1'),(115,'3')]:
 f=folder/f'{n}-d.webp'
 top=Image.open(f)
 im=Image.new('RGB',(980,1030),'white');im.paste(top);d=ImageDraw.Draw(im)
 for x,sign,tag in [(235,1,key),(728,-1,'EV3')]:
  y=866
  box(x-137,y-89,x+63,y+89,grey)
  box(x-127,y-74,x+83,y+74,'white')
  box(x+74,y-18,x+187,y+18,ink)
  for triangle in plug:
   d.polygon([(x+7*z,y+7*sign*b)for a,b,z in triangle],fill=blue)
  for a in (-1,1):line([x+63,y+80*a,x+63,y+126*a],green,5)
  text(x-90,993,tag)
 if n==113:
  # Straight onto the back face of the rear motor-side post.
  items=[(*ps[k],k==62) for k in [24,40,57,58,59,60,61,62,116]]
  back=draw.straight(items,[0,0,-1],760,510,marks=[(np.array([80,140,-110]),'ring')])
  sheet=Image.new('RGB',(980,1540),'white');sheet.paste(im);sheet.paste(back,(110,1030))
  im=sheet;d=ImageDraw.Draw(im);text(829,1150,'4',green,42)
 im.save(f,quality=96,exif=ex)

for n in (34,35):
 im=Image.new('RGB',(980,464),'white');d=ImageDraw.Draw(im)
 box(205,80,645,220);box(205,221,505,361,ink)
 for x in (280,430):
  box(x-46,80,x+46,360,red)
  box(x-59,9,x+59,80,red)
  line([x,291,x,360],'white',10)
 for x in (280,430):text(x,405,str(1 if x==280 else 2))
 text(794,151,'15L');text(793,293,'42003');text(805,52,'2 × 32054',red)
 im.save(folder/f'{n}-d.webp',quality=96,exif=ex)

# Below motor A, looking up from the rear. Isolate the two receiving rails.
for n in (53,54):
 f=folder/f'{n}-d.webp';top=Image.open(f)
 items=[(*ps[k],k in ([57,58] if n==53 else [59])) for k in ([2,24,57,58] if n==53 else [2,24,57,58,59])]
 sub=draw.straight(items,[-.54,.73,-1.35],980,510)
 canvas=Image.new('RGB',(980,974),'white');canvas.paste(top);canvas.paste(sub,(0,464))
 canvas.save(f,quality=96,exif=ex)
