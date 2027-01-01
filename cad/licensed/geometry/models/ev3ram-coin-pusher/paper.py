"""Scale drawings of the paper accessories for the single-row game."""
from pathlib import Path
from math import atan2, sin, cos
from PIL import Image, ImageDraw, ImageFont

out = Path('robots/ev3ram-coin-pusher/guide')
ink = '#1c353c'
green = '#008768'
blue = '#107b9b'
red = '#bd4431'
paper = '#fff4d7'
fold = '#b1e0de'
grey = '#cedce2'


def text(x, y, value, size=32, color=ink):
    face = ImageFont.truetype('DejaVuSans-Bold.ttf', size)
    d.text((x, y), str(value), font=face, fill=color, anchor='mm')


def arrow(x, y, u, v, color=green, wide=6):
    a = atan2(v-y, u-x)
    d.line((x, y, u, v), color, wide)
    d.polygon([(u, v)] + [(u-4*wide*cos(a+s), v-4*wide*sin(a+s)) for s in (-.48,.48)], color)


def measure(x, y, u, v):
    arrow(x, y, u, v, ink, 4)
    arrow(u, v, x, y, ink, 4)


def disk(x, y, r, marked=False):
    d.ellipse((x-r, y-r, x+r, y+r), 'white', red if marked else ink, 8 if marked else 4)


def start(n):
    global im, d
    im = Image.new('RGB', (1280, 920), 'white')
    d = ImageDraw.Draw(im)
    text(106, 67, n, 70)
    text(1158, 66, 'mm', 42)
    d.line((55,489,1225,489), grey, 3)


def save(n, name=None):
    meta = Image.open(out/'270.webp').getexif()
    meta[33432] = 'EV3 Robots and More (c) 2017. New diagrams by Andrey Chesnokov, Brick Studio. CC BY-NC-SA 4.0.'
    im.save(out/((name or str(n))+'.webp'), quality=94, exif=meta)


start(272)
# Flat blank at ten pixels per millimetre.
d.polygon([(219,169),(799,169),(799,199),(1039,199),(1039,369),(799,369),
           (799,399),(219,399)],paper,ink,width=4)
for y in (170,368):
    d.rectangle((220,y,798,y+30),fold,ink,3)
for y in (199,369):
    for i in range(224,792,23):
        d.line((i,y,i+12,y),green,6)
measure(219,108,1039,108)
text(629,73,82)
measure(152,169,152,399)
text(99,284,23)
measure(219,437,799,437)
text(510,342,58)
measure(1108,199,1108,369)
text(1160,284,17)
text(855,164,3)
text(619,280,'0.1 mm',42)
# End view and section. In the section one millimetre is 4.5 pixels.
d.line([(104,570),(104,624),(410,624),(410,570)],green,9)
text(66,597,3)
measure(104,664,410,664)
text(257,705,17)
d.rectangle((119,766,223,825),grey,ink,4)
d.rectangle((280,766,384,825),grey,ink,4)
d.line((80,757,423,757),blue,8)
measure(80,858,423,858)
text(252,880,19)
# Deck at x = 1120, crossbar 24.8 to 32 mm ahead. Fork noses at 64.
d.rectangle((1120,542,1247,578), grey, ink, 3)
d.line((1120,542,1247,542),green,5)
d.rounded_rectangle((1140,523,1208,540),7,'white',red,4)
d.rounded_rectangle((976,542,1008,576),9,grey,ink,3)
d.rounded_rectangle((832,686,1116,720),15,grey,ink,3)
d.line((445,826,1242,826),grey,5)
d.line([(1115,565),(468,826),(410,826),(410,792)],blue,7)
d.line((468,826,468,865),ink,3)
d.line((1120,826,1120,865),ink,3)
measure(468,866,1120,866)
text(792,894,'145',31)
text(930,544,'108',28)
text(971,754,'35 + 40',28)
text(734,620,'≈ 155',30,blue)
arrow(805,651,681,701)
d.line((1162,542,1182,542),ink,3)
d.line((1162,565,1182,565),ink,3)
d.line((1172,542,1172,565),ink,3)
text(1221,611,5)
d.line((1182,562,1206,599),ink,3)
text(1101,620,'1',28)
d.line((1103,598,1116,570),ink,3)
save(272)

start(273)
# 10 px/mm. Marked rim 1 mm behind the lip.
d.rectangle((168,180,988,350),paper,ink,4)
for y in (163,349):
    d.rectangle((168,y,748,y+16),fold,ink,2)
for i in range(4):
    disk(253+150*i,265,75,i==0)
d.line((168,147,168,400),ink,6)
d.line((178,265,178,400),red,4)
text(174,438,'1 mm',31,red)
text(534,100,'4 ×     Ø 15 × 3',43)
arrow(346,410,268,341,red)
text(464,418,'1 ×',34,red)
d.rectangle((1027,168,1096,362),ink)
text(1061,263,'D',38,'white')
d.line((994,391,1134,141),red,14)
# Smooth upper faces, 16.5 px per mm. Mark the midpoint before taping.
for y in (598,741):
    d.rounded_rectangle((154,y,814,y+102),21,ink)
    for x in (320,616):
        d.rectangle((x,y-2,x+32,y+104),'#ffc456')
    for u in range(y+4,y+102,19):
        d.line((484,u,484,u+10),'white',4)
for x in (352,484,616):
    d.line((x,544,x,596),ink,3)
measure(352,556,484,556)
measure(484,556,616,556)
text(418,520,8)
text(550,520,8)
text(243,650,'5L',39,'white')
text(243,792,'5L',39,'white')
d.rounded_rectangle((360,703,608,738),11,'white',blue,4)
text(914,594,'5',44,blue)
disk(1060,658,91)
text(1060,655,'Ø 15',31)
arrow(960,719,660,719)
measure(352,869,616,869)
text(804,866,'16 ± 0.2',34)
save(273)

start(274)
# Edge view. The bottom rim is 27 mm below the beam tops, at 11 px/mm.
d.rectangle((85,198,356,248),paper,blue,4)
text(222,156,'6 × 200',34)
arrow(376,223,438,223)
d.line([(616,29),(616,378),(624,401),(674,401),(682,378),(682,29)],blue,8)
d.rounded_rectangle((632,232,666,397),7,'white',ink,4)
for x in (616,682):
    d.rectangle((x-10,94,x+10,106),red)
for x in (554,714):
    d.rounded_rectangle((x,100,x+41,181),5,ink)
d.line((529,100,781,100),red,3)
text(814,101,'5L',32)
d.line((499,100,550,100),ink,3)
d.line((499,397,621,397),ink,3)
measure(509,100,509,397)
text(461,285,27,39)
d.rounded_rectangle((826,195,1045,371),20,grey,ink,5)
text(935,285,'1',72)
d.rectangle((814,250,834,339),red)
d.line((810,311,692,311),red,6)
text(923,423,'0.5 s',42)
arrow(760,346,760,437)
text(190,360,'5 ×',39)
text(190,412,'≤ 1 g',36)
# One manual revolution of the crank, not of the motor.
d.rectangle((448,665,1128,795),paper,ink,4)
for i in range(4):
    disk(525+119*i,730,59)
d.line([(405,715),(325,813),(96,813),(96,748)],blue,10)
disk(212,752,58,True)
text(212,611,'1 ×',47,red)
text(706,610,'4 ×',47)
d.arc((969,511,1159,701),-70,230,green,10)
arrow(1130,538,1095,518)
text(1064,600,'1×',44,green)
text(644,863,'D',40)
d.line((605,893,683,830),red,9)
save(274)
