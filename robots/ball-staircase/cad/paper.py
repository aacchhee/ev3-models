"""Folded parts and marble in mm. Heights measured from the table."""
import numpy as np
from math import sin,cos,pi
from PIL import Image, ImageDraw, ImageFont


def bend(sign,t,r=None):
    if r is None:r=40 if sign>0 else 42
    x=53 if sign>0 else -45
    return (x+sign*r*sin(t), -40+r*sign*cos(t), (164 if sign>0 else 144)-9*t/pi)


def profile(sign,t):
    return [bend(sign,t,r) for r in (29 if sign>0 else 33,51)]


def surface(i,x,z):
    # Height at a tube corner, in the direction of the local fall.
    if i in (1,2):
        return 144 + 11*(x+45)/98
    if i in (0,4):
        turn=np.arctan2(-45-x,-40-z)
        return 144 - 9*turn/pi
    turn=np.arctan2(x-53,z+40)
    return 164 - 9*turn/pi


def pieces(draw,stage=120,separate=False):
    shapes=[]
    # Before taping the low seam, move the bend with its own supports.
    spread=21 if separate else 0
    def curve(sign,t):
        return [(x-(spread if sign<0 else 0),z,h) for x,z,h in profile(sign,t)]
    def begin(name):
        nonlocal tri,cols
        tri,cols=[],[]
    def quad(a,b,c,d,col):
        tri.extend([(a,b,c),(a,c,d)])
        cols.extend([col,col])
    def end(name):
        x,z,h=np.asarray(tri).T
        coords=np.stack([x,99.6-h,z]).T
        draw.TUBE[name+'.dat']=(coords*2.5,np.array(cols))
        shapes.append((name,15,np.eye(4)))
    def up(p,h):
        return (*p[:2],p[2]+h)
    def road(a,b,c,rails=18):
        quad(*a,*b[::-1],c)
        if rails:
            for i,j in zip(a,b):
                quad(i,j,up(j,rails),up(i,rails),19)
    tri,cols=[],[]
    if stage<113 or (stage>=117 and not separate):
        for i,x in enumerate([-32,-8,16,40]):
            begin(i)
            sign=1 if i%2==0 else -1
            z=sign*1.493 if stage in (119,134) else sign*1.250
            if i==0:z+=1.5
            h=136+i*8+(-sign*8.332 if stage in (119,134) else sign*7.643)
            a=[(x-11.8,z+w,h+3) for w in [-12,12]]
            b=[(x-11.8+(22**2-3**2)**.5,z+w,h) for w in [-12,12]]
            road(a,b,0 if i==0 else 14 if sign>0 else 25,14)
            length=3 if i==0 else 30
            quad(*a,up(a[1],-length),up(a[0],-length),14 if sign>0 else 25)
            # Flat card seat and inlet stack. Reference the two contact
            # edges, 18 mm apart. The thin bonds are included in the stack.
            def pad(left,right,low,high,col,edge=10):
                foot=[(x+u,z+w,low) for u,w in ((left,-10),(left,edge),(right,edge),(right,-10))]
                roof=[up(p,high-low) for p in foot]
                quad(*foot,col)
                quad(*roof,col)
                for k in range(4):
                    quad(foot[k-1],foot[k],roof[k],roof[k-1],col)
            if i==0:
                # Clearance for the raised socket on the red end block.
                pad(-11.3,-5.3,h-.7,h-.2,19)
                pad(-5.3,5.7,h-.7,h-.2,19,5)
                pad(5.7,9.7,h-.7,h-.2,19)
            else:
                pad(-11.3,9.7,h-.7,h-.2,19)
            pad(-11.3,-8.3,h-.2,h+2.3,3)
            end('cap'+str(i))
    if stage>=113:
        begin('lane')
        for sign in (1,-1):
            prev=curve(sign,0)
            for t in np.linspace(0,pi,97)[1:]:
                cur=curve(sign,t)
                road(prev,cur,19,18 if stage>=116 else 0)
                prev=cur
        if stage>=114:
            mid=[(-5,z,148.49) for z in (-69,-91)]
            road(profile(1,pi),mid,19,18 if stage>=116 else 0)
            road(mid,profile(-1,0),19,18 if stage>=116 else 0)
        if stage>=118:
            a,b=profile(1,0)
            quad(a,b,up(b,-20),up(a,-20),19)
        end('return'+str(stage))
    if stage>=117:
        for i,(x,z,h) in enumerate([(-85,-40,139.5),(-14,-80,147.48),(22,-80,151.52),(93,-40,159.5),(-79,-15,137.7),(69,-3,162.8)]):
            begin(i)
            vertices=[(x+u,z+v,0) for u,v in [(-7,-7),(7,-7),(7,7),(-7,7),(-7,-7)]]
            for a,b in zip(vertices,vertices[1:]):
                quad(a,b,up(b,surface(i,*b[:2])),up(a,surface(i,*a[:2])),19)
            end('tower'+str(i))
            if i in (0,4):shapes[-1][2][0,3]=-spread*2.5
    if stage>=119:
        begin('ball')
        x,z,h=bend(-1,pi-1.2) if stage==119 else (-28,.5,144.54)
        if stage==134:x,z,h=-27.8,1.493,128.49
        def point(t,p):
            return (x+8*cos(t)*cos(p),z+8*sin(t)*cos(p),h+8+8*sin(p))
        for i in range(32):
            for j in range(-8,8):
                quad(*(point((i+u)*pi/16,(j+v)*pi/16) for u,v in [(0,0),(1,0),(1,1),(0,1)]),15)
        end('glass'+str(stage))
    return shapes


def diagram(n,positioning=False):
    ink='#173550'
    teal='#007b83'
    gold='#ffcf56'
    red='#168550'
    cream='#ffeac1'
    img=Image.new('RGB',(1500,780),'white')
    d=ImageDraw.Draw(img)
    f=ImageFont.truetype('DejaVuSans.ttf',40)
    def label(x,y,text,c=ink):
        d.text((x,y),text,anchor='mm',font=f,fill=c,stroke_width=3,stroke_fill='white')
    def line(a,b,c=ink):
        d.line((a,b),fill=c,width=5)
    def fold(a,b):
        for j in np.arange(0,1,.08):
            line(*[tuple(round(x+(y-x)*t) for x,y in zip(a,b)) for t in [j,j+.041]],teal)
    def box(x,y,w,h,col=cream):
        d.rectangle((x,y,x+w,y+h),fill=col,outline=ink,width=4)
    def arrow(a,b):
        line(a,b,red)
        dx,dy=np.array(b)-a
        u=np.array([dx,dy])/np.hypot(dx,dy)
        z=np.array([-u[1],u[0]])
        d.polygon([b,tuple(b-30*u+13*z),tuple(b-30*u-13*z)],fill=red)
    if n not in (127,128,129,130,131,132,133,134,135,140):label(1400,50,'mm',teal)
    if n==109:
        for x,y,h,k in [(360,310,30,'1 ×'),(1090,150,300,'3 ×')]:
            box(x-260,y,520,220,gold)
            box(x-120,y+218,240,h)
            for s in [-1,1]:
                fold((x+s*120,y),(x+s*120,y+220))
                label(x+s*190,y-42,'14')
            fold((x-120,y+220),(x+120,y+220))
            label(x,y-42,'24')
            label(x-311,y+110,'22')
            label(x+189,y+220+h/2,str(h//10))
            label(x,y+110,k)
    def seat(x,y,k=1):
        # Inlet at the left. A rounded end cannot support a loose stack.
        def p(u,h):
            return (x+u*k,y-h*k)
        d.rounded_rectangle((*p(.2,0),*p(23.4,-7.2)),radius=3.6*k,fill='#c7d1da',outline=ink,width=4)
        for a in (3.8,11.8,19.8):
            d.ellipse((*p(a-2.1,-1.5),*p(a+2.1,-5.7)),fill='white',outline=ink,width=4)
        box(*p(.5,.6),21*k,.5*k,cream)
        for j in range(5):
            box(*p(.5,1.1+j*.5),3*k,.5*k,teal)
        line(p(0,3.8),p(22,.8))
    if n==146:
        # On the slope the flap must still point straight down.
        for i in (0,1):
            x=244+748*i
            box(x-190,140,61,526,'#b4c2cb')
            for y in range(178,650,68):
                d.ellipse((x-181,y-22,x-137,y+22),fill='white',outline=ink,width=3)
            box(x-90,435,56,113,'#454b56')
            seat(x,266,18)
            offset=0 if i else 69
            line((x,198),(x-offset,738),teal if i else '#ba3430')
            label(x+94,503,'30')
            if i:
                label(x+126,92,'2   3   4',teal)
                line((x+196,561),(x+237,602),red)
                line((x+237,602),(x+310,504),red)
            else:
                label(x+156,90,'90°')
                line((x+198,519),(x+284,605),'#ba3430')
                line((x+284,519),(x+198,605),'#ba3430')
    if n==110:
        seat(150,392,32)
        arrow((355,132),(741,185))
        label(554,261,'22')
        line((104,287),(140,287))
        line((104,367),(140,367))
        label(64,328,'2.5',teal)
        label(540,690,'4 ×   21 × 20 × 0.5')
        # The 11 × 5 notch belongs to base 1 alone. High end on the left.
        d.polygon([(1014,227),(1122,227),(1122,317),(1320,317),
                   (1320,227),(1392,227),(1392,587),(1014,587)],
                  fill=cream,outline=ink,width=5)
        box(1014,227,54,360,teal)
        fold((1122,227),(1320,227))
        label(1068,175,'6')
        label(1221,175,'11')
        label(1356,175,'4')
        label(1217,272,'5',teal)
        label(1447,401,'20')
        label(1204,79,'1   EV3',teal)
        label(1234,495,'21 × 20')
        arrow((1128,410),(1330,410))
        label(1203,696,'3 × 20',teal)
        arrow((1041,661),(1041,553))
    if n==112:
        # Plan view. At mid stroke only the first card shifts towards the EV3.
        box(500,75,520,140,'#c8d3dc')
        label(760,145,'EV3')
        for i in range(4):
            x=302+i*240
            y=391-(15 if i==0 else 0)
            box(x,y,220,240,'#22262a' if i==0 else '#fff3be' if not i%2 else '#ecba75')
            label(x+110,y+120,str(i+1))
        for x in (245,1280):
            line((x,391),(x+49,391),teal)
            line((x,631),(x+49,631),teal)
        fold((233,631),(1273,631))
        line((223,616),(300,616),teal)
        arrow((406,345),(406,225))
        label(210,263,'1.5',teal)
        label(764,713,'21.8 + 2.2 = 24')
    if n in (111,118,120):
        for i in range(5):
            x=128+251*i
            y=439-40*i+([50,-50,50,-50,0] if n==118 else [-50,50,-50,50,0])[i]
            if i==4: y=324
            h=[30,300,300,300,200][i]
            line((x,y),(x,y+h))
            line((x,y),(x+220,y+30 if i<4 else y+13))
            if n==111 and i<4:label(x+63,y+h-44,str(h//10),teal)
            if (n==120 and i==0) or (n==118 and i==3):
                d.ellipse((x+86,y-139,x+246,y+21),outline=teal,fill='#e2f6f5',width=6)
                arrow((x+100,y-195),(x+355,y-162))
            if i<4:
                arrow((x+178,y+201),(x+178,y+90)) if y<439-40*i else arrow((x+178,y+90),(x+178,y+201))
        if n==111: label(730,73,'24 − 22 = 2')
        if n==118:label(1326,556,'20')
        if n==120:label(754,64,'Ø 16')
    if n in (113,114,117,124,143):
        for x,s in ([(1038,1)] if n==143 else [(450,-1),(1038,1)]):
            for r,c in [(306,cream),(198 if s<0 else 174,'white')]:
                d.pieslice((x-r,385-r,x+r,385+r),90*s*-1,90 if s==1 else 270,fill=c,outline=ink,width=4)
            if n==113:
                line((x,385),(x+s*(198 if s<0 else 174),385),teal)
                line((x,385),(x,79),teal)
                label(x+s*98,344,'33' if s<0 else '29')
                label(x-s*60,228,'51')
                label(x+s*242,394,'18' if s<0 else '22')
        if n!=113:
            # Top view. Right is +x and up is +z, as on the tread plan.
            # y = 385 - 6*(z+40). The EV3 is past the open ends.
            box(632,43,236,78,'#cad6de')
            label(750,82,'EV3')
            d.polygon([(450,691),(1038,691),(1038,559),(690,559),(450,583)],fill=cream,outline=ink,width=4)
            box(427,554,43,146,'white')
            if n==114:
                label(770,627,'99 × 22')
                label(594,514,'40')
                line((460,557),(690,557))
                label(516,627,'18')
                arrow((920,503),(728,503))
                arrow((224,263),(353,195))
                arrow((1143,189),(1267,279))
            fold((450,691),(450,583))
            d.ellipse((421,598,479,656),outline=red,width=6)
            if n in (117,124) and not positioning:
                arrow(*([(94,292),(383,292)] if n==117 else [(383,292),(94,292)]))
                arrow(*([(94,490),(383,490)] if n==117 else [(383,490),(94,490)]))
                box(457,67,132,144,ink)
                label(523,139,'1','white')

            for x,y,h in [(450,729,144),(1038,729,155),(450,34,135),(1038,34,164)]:
                if n!=143 or h!=135:label(x,y,str(h),teal)
            if n==143:
                for x,y in ((636,625),(852,625),(1278,385),(1134,163)):
                    box(x-41,y-41,82,82,teal)
                label(750,453,'4×',teal)
                box(888,74,132,137,'#bb423b')
                label(953,144,'4','white')
                line((1020,231),(1020,356))
                line((1038,231),(1038,356))
                arrow((923,299),(1020,299))
                arrow((1135,299),(1038,299))
                label(1030,399,'3 mm',teal)
            if n==117 and positioning:
                for x,y,h in [(210,385,142),(636,625,149),(852,625,154),(1278,385,162),(246,235,140),(1134,163,165)]:
                    box(x-42,y-42,84,84,teal)
                    label(x,y,str(h),'white')
                    d.ellipse((x-53,y+31,x-31,y+53),fill='#ad3a20')
                for x,s in [(450,-1),(1038,1)]:
                    d.ellipse((x-8,377,x+8,393),fill=ink)
                    arrow((x,385),(x+s*191,385))
                    label(x+96*s,330,'40',teal)
        else:
            label(745,391,'1 + 1')
    if n==145:
        # Centre offsets from the two open ends towards the straight.
        for x,y,sign,span,rise,blank,level in ((588,187,-1,34,17,140,135),(890,187,1,16,3,165,164)):
            unit=11 if sign<0 else 16
            u=x+sign*span*unit
            w=y+rise*unit
            half=(9 if sign<0 else 11)*unit
            box(x-14,y-half,28,2*half)
            label(x,y+half+60,str(level),teal)
            box(u-7*unit,w-7*unit,14*unit,14*unit,cream)
            for a,b in ((x,y),(u,w)):
                d.ellipse((a-10,b-10,a+10,b+10),fill=ink)
            fold((u,w),(u,624))
            fold((x,y+half),(x,624))
            arrow((x,622),(u,622))
            label((x+u)//2,680,str(span),teal)
            out=u+sign*(7*unit+70)
            fold((u,w),(out,w))
            fold((x,y),(out,y))
            line((out,w),(out,y),red)
            for point in (y,w):
                line((out-17,point),(out+17,point),ink)
            label(out+sign*49,(w+y)//2,str(rise),teal)
            label(u,w+7*unit+49,str(blank))
        line((743,74),(743,736))
    if n==148:
        # Strip at the top, cut depths below. The first corner is the seam.
        cols=[324+242*j for j in range(5)]
        box(cols[0],55,968,163)
        for j,x in enumerate(cols):
            if 0<j<4:fold((x,55),(x,218))
            label(x,265,str(14*j))
            arrow((x,56),(x,56+36*[2,2.5,3.5,3,2][j]))
        path=list(zip(cols,[128,146,182,164,128]))
        d.line(path,fill=ink,width=6)
        for j,(x,y) in enumerate(path):
            d.ellipse((x-12,y-12,x+12,y+12),fill='#ad3a20' if j in (0,4) else ink)
        label(140,132,'140',teal)
        for j,(length,cuts) in enumerate([
                (140,[2,2.5,3.5,3,2]),(142,[2.5,2.5,3.5,3.5,2.5]),
                (149,[3,1,1,3,3]),(154,[4,2,2,4,4]),
                (162,[3.5,3.5,2.5,2.5,3.5]),(165,[2.5,3.5,3,2,2.5])]):
            y=353+j*71
            d.line((54,y-36,1398,y-36),width=3,fill='#99b5bd')
            label(140,y,str(length),teal)
            for x,t in zip(cols,cuts):label(x,y,str(t))
        line((222,317),(222,743))
    if n==144:
        label(130,90,'6 ×',teal)
        box(215,205,352,352)
        for a,b in [((240,205),(550,205)),((567,220),(567,541)),
                    ((552,557),(232,557)),((215,540),(215,229))]:
            arrow(b,a)
        d.ellipse((185,527,245,587),fill='#ad3a20')
        for x,y,k in [(197,642,'0 / 56'),(568,642,'14'),(568,114,'28'),(203,114,'42')]:
            label(x,y,k)
        arrow((678,363),(812,363))
        d.polygon([(948,250),(1318,308),(1318,655),(948,655)],fill=cream,outline=ink,width=5)
        d.polygon([(880,182),(1386,261),(1386,319),(880,240)],fill=gold,outline=ink,width=5)
        arrow((1133,542),(1133,318))
    if n==115:
        box(100,130,560,535)
        for x in [240,380,520]:
            fold((x,130),(x,665))
        for x in [170,310,450,590]:
            label(x,80,'14')
        label(383,721,'56')
        arrow((745,406),(914,406))
        box(1050,159,146,532)
        d.polygon([(1196,159),(1265,101),(1265,622),(1196,691)],fill='#c89356',outline=ink,width=4)
        line((1050,159),(1119,101))
        line((1119,101),(1265,101))
        for i,h in enumerate([140,142,149,154,162,165]):label(1367,144+i*102,str(h),teal)
    if n==116:
        for y,w,v in [(92,1090,161),(270,616,92),(445,694,104),(620,664,99)]:
            box(200,y,w,122)
            label(99,y+61,'2 ×' if v in (161,99) else '1 ×')
            label(200+w/2,y+61,str(v))
            label(280+w,y+61,'18',teal)
    if n in (125,126):
        # Arrows show only the high half moving vertically.
        line((115,697),(1350,697))
        box(374,411,61,283)
        box(696,362,61,332)
        box(871,487,265,210,'#cfdbe3')
        d.ellipse((959,556,1031,628),outline=ink,width=5)
        for x,y,z,w in ((270,397,846,309),(846,309,1172,251)):
            d.polygon([(x,y),(z,w),(z,w+42),(x,y+42)],fill=cream,outline=ink,width=4)
        label(255,275,'144')
        label(780,247,'155')
        label(1100,219,'164')
        for x in [340,1000]:
            a,b=(x,60),(x,215)
            arrow(a,b) if n==125 else arrow(b,a)
    if n==127:
        # Cross section through the ribbon. The bright stroke identifies the new lead.
        for i,(k,col) in enumerate([('A','#437098'),('1','#e77828')]):
            y=170+350*i
            box(140,y,495,94,col)
            for x in range(180,620,82):
                d.ellipse((x-21,y+25,x+21,y+67),fill='white',outline=ink,width=3)
            label(386,y+148,'50 cm' if not i else '35 cm')
            d.line([(763,y+74),(932,y+74),(1062,y-14),(1280,y-14)],fill=col,width=38)
            label(1360,y-14,k)
        d.line([(762,355),(1293,355)],fill='#afb7bf',width=38)
        label(1370,355,'A')
    if n==147:
        d.rectangle((1310,0,1499,100),fill='white')
        # From above. Lower bend and its two supports already removed.
        d.pieslice((806,65,1350,611),-90,90,fill=cream,outline=ink,width=4)
        d.pieslice((924,183,1232,493),-90,90,fill='white',outline=ink,width=4)
        box(548,493,530,118)
        for x,y in [(709,552),(922,552),(1290,341),(1162,141)]:
            box(x-32,y-32,64,64,teal)
        for i in range(4):
            box(561+126*i,70,118,121,'#dae4ea')
            label(620+126*i,130,str(i+1))
        arrow((620,649),(55,649))
        label(330,703,'130 mm',teal)
        label(570,435,'144')
        label(1151,702,'4×',teal)
    if n==128:
        for i,k in enumerate(['A']):
            x=295+810*i
            box(x-95,101,190,107,'#b6c5cf')
            label(x,155,k)
            d.line([(x,207),(x,310),(x+(-129 if not i else 129),482),(x+(-129 if not i else 129),614)],width=25,fill='#63798c')
            box(x+(-164 if not i else 94),588,70,86,'#d8edf4')
            arrow((x,373),(x+(-160 if not i else 160),373))
        box(550,289,285,353)
        label(692,467,'144')
        for y in (293,506):box(1041,y,120,120,teal)
        label(1101,175,'2×',teal)
    if n==119:
        # A stopped crank, inlet and low black seat in section.
        label(214,106,'A')
        d.ellipse((75,176,355,456),outline=ink,width=9,fill='#b33b31')
        d.ellipse((202,302,228,328),fill=ink)
        d.ellipse((190,397,240,447),fill='white',outline=ink,width=6)
        arrow((215,488),(215,628))
        line((461,393),(823,432))
        line((835,484),(1128,524))
        line((1154,195),(1154,595))
        line((1154,195),(1420,231))
        d.ellipse((936,294,1152,510),fill='white',outline=ink,width=6)
        label(715,335,'135')
        label(991,604,'1',teal)
        label(1285,140,'2',teal)
        arrow((597,197),(856,287))
        box(941,42,158,114,'#d6dce0')
        line((967,158),(967,263),teal)
        line((1071,158),(1071,263),teal)
    if n in (129,130):
        for i,title in enumerate({129:('A','count.py','EV3'),130:('Empty','Marble','Step 1')}[n]):
            x=84+483*i
            box(x,147,353,439,'#e8edf2')
            box(x+27,181,299,111,'#c7d9c6')
            label(x+176,236,title)
            if n==130:
                box(x+55,492,215,29,'black')
                box(x+270,331,24,210,'#df9d30')
                if i>0:d.ellipse((x+122,344,x+270,492),fill='white',outline=ink,width=5)
                label(x+173,649,'RIGHT',teal)
                if i==2:
                    label(x+130,731,'release.py',teal)
                    d.ellipse((x+272,693,x+348,769),fill='white',outline=ink,width=5)
                    line((x+269,768),(x+349,693),red)
            elif i==0:
                d.ellipse((x+67,315,x+287,535),outline=ink,width=7,fill='#b33b31')
                d.ellipse((x+162,410,x+192,440),fill=ink)
                d.ellipse((x+155,482,x+199,526),fill='white',outline=ink,width=5)
                arrow((x+177,553),(x+177,692))
            elif i==1:
                for j,word in enumerate(['Open code','Åpne kode','Открыть код','Code öffnen']):
                    label(x+177,341+58*j,word)
            else:
                box(x+128,414,94,96,'#919fac')
                arrow((x+241,458),(x+310,458))
            if i<2:arrow((x+371,358),(x+452,358))
    if n==132:
        # Full-size dimensions for the first folded edge and a free paper feeler.
        for i,depth in enumerate([3,30]):
            x=151+i*733
            seat(x+35,319,17)
            line((x+35,254),(x+35,254+depth*17))
            label(x+239,153,'1' if i==0 else '2   3   4')
            label(x-32,269,str(depth))
            label(x+280,573,'0.2')
            arrow((x+17,705),(x+17,358 if i==0 else 565))
    if n==133:
        for i,k in enumerate(['A','1']):
            x=246+i*692
            box(x,158,324,471,'#d5dfe6')
            label(x+162,228,k)
            d.arc((x+56,294,x+270,510),-78,235,fill=teal,width=14)
            arrow((x+78,387),(x+132,309))
        label(750,702,'360°')
    if n==134:
        # Join the low bend to the straight without a lip in the lane.
        for x,y,z,w in ((133,522,559,475),(559,475,1336,389)):
            d.polygon([(x,y),(z,w),(z,w+38),(x,y+38)],fill=cream,outline=ink,width=4)
        d.polygon([(406,530),(715,496),(715,518),(406,552)],fill='#96cddc',outline=ink,width=3)
        for x,h in ((185,'135'),(559,'144'),(1259,'155')):
            label(x,660,h)
        d.ellipse((461,296,643,474),outline=ink,fill='#eef6fe',width=6)
        arrow((1001,235),(682,268))
    if n==149:
        # Fold a square lifting tube. Paper tape is sticky on the outside.
        for i in range(4):
            x=124+46*i
            box(x,158,46,575,gold)
            if i:fold((x,158),(x,733))
            label(x+23,105,'8')
        label(214,38,'32 × 100')
        arrow((350,374),(485,374))
        box(502,338,115,115,gold)
        box(514,350,91,91,'white')
        label(559,279,'8')
        arrow((647,374),(725,374))
        box(760,305,631,89,cream)
        box(773,293,109,114,'#7dc7c5')
        d.arc((754,365,901,418),0,180,fill=teal,width=9)
        d.ellipse((741,417,913,589),fill='white',outline=ink,width=6)
        line((698,589),(698,438))
        line((698,589),(956,589))
        line((956,589),(956,438))
        arrow((833,271),(833,69))
        label(920,167,'18')
        arrow((961,204),(1246,204))
        label(1329,204,'EV3')
        label(1124,502,'Ø 16')
        label(1135,694,'A ×',teal)
    if n==135:
        box(183,490,1027,57)
        for x,h in [(303,'135'),(1090,'164')]:
            line((x,215),(x,483))
            box(x-65,303,130,185,'#b7c7d1')
            line((x-152,209),(x+147,209))
            d.ellipse((x-62,83,x+62,207),fill='white',outline=ink,width=5)
            label(x+145,120,h)
        label(754,672,'± 0.5 mm')
    if n in (20,47,58,59,65):
        # Low to high, seen from above. On B the camera looks back toward A.
        d.rectangle((1310,0,1499,100),fill="white")
        for i in range(4):
            a=i%2==0
            x=300+(3-i if n in (47,58) else i)*262
            y=80 if a else 259
            if n==20 and not a or n==47 and a:continue
            box(x,y,206,117,gold if a else cream)
            label(x+103,y+58,('A' if a else 'B')+'  '+str(i+1))
            if n==58:arrow((x+103,y+(-62 if a else 179)),(x+103,y+(-6 if a else 123)))
        if n in (59,65):
            x=177 if n==59 else 1378
            for y,c in ((135,"#b5c0c5"),(320,"#d9bd8c")):
                box(x-62,y-22,120,44,c)
                side=1 if n==59 else -1
                arrow((x-112*side,y),(x-67*side,y))
        line((310,505),(1190,505))
        reverse=n in (47,58)
        label(236,505,'4 ↑' if reverse else '1 ↓')
        label(1275,505,'1 ↓' if reverse else '4 ↑')
        if n==58:
            # Both sides finish at the same end stops, despite staggered treads.
            for y in (85,264):
                for x in (118,1320):box(x,y,60,105,'#bac8cf')
            for x in (118,1380):fold((x,6),(x,435))
        return img.crop((0,0,1500,573))
    if n==136:
        # Plan view at level. The first fold sits 2.5 mm inside the red edge.
        d.rectangle((1300,0,1499,125),fill="white")
        box(480,5,570,71,"#cad6de")
        label(765,40,"EV3")
        for i in range(4):
            x=300+i*264
            a=i%2==0
            top=307 if i==0 else (263 if a else 615)
            box(x,top,214,88,"#c43934")
            box(x,top+88 if a else top-352,214,352,"#364653")
            if i==0:
                # Red socket beneath the EV3-side notch in the base.
                d.ellipse((x+70,313,x+144,387),fill='#f6a89a',outline=ink,width=4)
                d.ellipse((x+84,327,x+130,373),fill='#90352d',outline=ink,width=3)
                d.line([(x-11,357),(x+49,357),(x+49,412),(x+170,412),
                        (x+170,357),(x+216,357)],fill=cream,width=8)
            y=483-16.5 if i==0 else 483
            d.rectangle((x-14,y-132,x+226,y+132),outline="#008769",width=8)
            label(x+108,y,str(i+1))
            b=top+88 if a else top
            if i==0:
                line((112,307),(290,307))
                line((112,y-132),(290,y-132),teal)
                arrow((178,226),(178,307))
                arrow((178,438),(178,y-132))
                label(171,203,'2.5 mm')
            else:arrow((x+110,b+(-160 if a else 90)),(x+110,b))
        label(780,162,'21.8 + 2.2 = 24 mm',teal)
        label(760,732,'0°',teal)
    if n==137:
        box(260,225,360,245,gold)
        label(439,345,'1')
        arrow((667,345),(808,345))
        box(850,225,360,245,'#15181b')
        label(1025,345,'1')
        return img.crop((145,144,1356,553))
    if n in (138,141,142):
        # Butt joint in profile, with tape on the underside only.
        box(281,299,417,44)
        box(698,299,519,44)
        if n!=142:box(562,344,270,17,'#96cddc')
        label(431,166,'144 ↙' if n==141 else '135 ↙')
        label(1010,166,'↗ 164' if n==141 else '↗ 155')
        label(698,217,'155' if n==141 else '144',teal)
        arrow((698,245),(698,290))
        if n==138:label(962,441,'99 → 98.6 mm')
        return img.crop((171,90,1348,506))
    if n==139:
        # Loose tape collar around the rear upright of the fixed grey frame.
        for x in (260,621):
            box(x,104,72,519,'#9daeb6')
            for y in range(140,620,80):
                d.ellipse((x+16,y-20,x+56,y+20),outline=ink,fill="white",width=4)
        for y in (104,551):box(328,y,295,71,"#9daeb6")
        box(181,81,52,551,'#f18726')
        box(165,312,199,90,'#acf0cf')
        label(122,146,'1')
        label(485,362,'5 × 7')
        box(930,252,175,175,"#9daeb6")
        box(811,260,54,158,'#f18726')
        d.rounded_rectangle((788,233,1126,446),23,outline=teal,width=12)
        label(965,529,'10 × 65 mm')
        return img.crop((47,39,1314,690))
    if n==140:
        # Follow the high bend, straight, then low bend to the sensor.
        d.arc((56,80,558,582),90,270,fill=ink,width=42)
        d.arc((860,80,1362,582),-90,90,fill=ink,width=42)
        line((307,560),(1111,560))
        arrow((816,560),(659,560))
        arrow((77,397),(77,302))
        arrow((1340,277),(1340,365))
        box(307,58,128,96,'black')
        # Centre 8 mm along the 40 mm high bend.
        d.ellipse((1111,63,1203,155),fill='white',outline=ink,width=5)
        label(1296,95,'8 mm',teal)
        label(370,226,'1')
        label(1067,226,'4')
        label(714,291,'Ø 16 mm')

        return img.crop((12,34,1451,636))
    return img
