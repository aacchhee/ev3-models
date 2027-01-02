"""Dimension overlays and knot diagrams for the ropewalk."""
import numpy as np
from PIL import Image, ImageDraw
from vehicles import generate as v
ink='#213449'
green='#08845f'

def layout(items,kind):
    # Project along the table normal. The sensor faces the card at the left.
    eye=[.15,-1,.02]
    W,H=1650,1050
    items=[(*p,True) for p in items]
    low,high=v.draw.frame(items,eye)
    scale=min((W-30)/(high[0]-low[0]),(H-30)/(high[1]-low[1]))
    im=v.draw.straight(items,eye,W,H)
    panel=Image.new('RGB',(W+220,H+180),'white')
    panel.paste(im,(110,90))
    pen=ImageDraw.Draw(panel)
    def point(x,y,z):
        return tuple(((v.draw.camera(eye)@np.array([x,y,z]))[:2]-(low+high)/2)*scale+[110+W/2,90+H/2])
    def measure(a,b,label,y):
        x,u=point(*a);w,t=point(*b)
        for i,h in [(x,u),(w,t)]:
            pen.line((i,h,i,y+8),fill=green,width=4)
            pen.ellipse((i-7,h-7,i+7,h+7),fill=green)
        pen.line((x,y,w,y),fill=green,width=4)
        pen.text(((x+w)/2,y-8),label,font=v.draw.F(38),fill=ink,anchor='mb',stroke_width=5,stroke_fill='white')
    if kind=='table':
        measure((0,0,-990),(0,0,-90),'360 mm',80)
        for x,y,z in [(x,40,z) for x in (-100,100) for z in (10,-70)]+[(167,15,-92),(207,15,-92),(309,-59,-370),(509,-59,-370)]:
            a,b=point(x,y,z)
            if y < 0:
                c,d=point(x,49,z)
                pen.line((a,b-32,a,b,c,d,c,d+38),fill=green,width=11)
            else:
                pen.rounded_rectangle((a-16,b-34,a+16,b+34),4,outline=green,width=6)
    else:
        measure((187,-40,-977),(187,0,-182),'318 mm',1120)
        # The target as seen by the sensor. The two tape strips are on the back.
        pen.rounded_rectangle((856, 54, 1770, 765), 22, outline=green, width=5)
        pen.rectangle((1050, 232, 1610, 652), fill='#ffcc35', outline=ink, width=4)
        for x in (1348, 1462):
            pen.rounded_rectangle((x-30, 487, x+30, 623), 8,
                                  outline=green, width=8)
        pen.ellipse((1050, 626, 1076, 652), fill=ink)
        for x,y,dist in ((1349,392,"42.8"), (1462,286,"58.8")):
            pen.line((x,y,x,539), fill=green,width=3)
            dimension(pen,(1050,y),(x,y),dist+" mm")
        pen.line((940, 687, 1710, 687), fill=ink, width=5)
        dimension(pen, (1050, 175), (1610, 175), '80 mm')
        dimension(pen, (970, 232), (970, 652), '60 mm', (0, 0))
        dimension(pen, (1640, 652), (1640, 687), '5 mm', (40, 43))
    if kind=='table':
        # Side elevation with the target to the left and both feet flush at the rear.
        detail=Image.new('RGB',(panel.width,410),'white')
        p=ImageDraw.Draw(detail)
        p.rounded_rectangle((424,47,1120,189),35,fill='#b9c8d5',outline=ink,width=5)
        p.rounded_rectangle((425,66,489,205),16,fill='#d35c47',outline=ink,width=4)
        p.rounded_rectangle((565,160,1114,260),12,fill=ink)
        p.rectangle((764,260,1114,400),fill='#ead49a',outline=ink,width=4)
        p.line((323,401,1374,401),fill=ink,width=5)
        dimension(p,(764,330),(1114,330),'25 mm',(0,0))
        dimension(p,(1194,260),(1194,400),'10 mm',(83,0))
        label(p,1445,118,'32 × 25 × 10 mm',50)
        top=v.trim(panel)
        full=Image.new('RGB',(panel.width,top.height+445),'white')
        full.paste(top,((panel.width-top.width)//2,0))
        full.paste(detail,(0,top.height+18))
        return v.trim(full)
    return v.trim(panel)

def knot(done, start=False):
    im=Image.new('RGB',(1350,745),'white')
    p=ImageDraw.Draw(im)
    for x in (1230,):
        p.rounded_rectangle((x-65,135,x+65,280),42,fill='#3b4550')
        p.ellipse((x-35,174,x+35,244),fill='white')
    colors=['#c2262b','#176acc','#138849']
    for y in (125,204,283):
        p.rounded_rectangle((46,y-35,140,y+35),24,fill='#3b4550')
        p.ellipse((74,y-20,114,y+20),fill='white')
    if done:
        p.text((675,40),'OFF',font=v.draw.F(45),anchor='mm',fill=ink)
        for i,col in enumerate(colors):
            points=[(94,125+i*79),(320,209+(i-1)*38)]
            points.extend((x,209+21*np.sin((x-370)*.085+i*2.094)) for x in range(370,1110))
            points.append((1230,209))
            p.line(points,fill=col,width=10)
        # The separator stays between the open fan and the frame-side tie.
        p.rounded_rectangle((235, 95, 276, 325), 8, fill='#bcc9d2', outline=ink, width=4)
        p.line((286, 280, 286, 356), fill='#bc9641', width=14)
        p.line((233, 356, 339, 356), fill='#bc9641', width=14)
        for i, col in enumerate(colors):
            h = 152 + i * 57
            p.line((202, h, 295, h), fill=col, width=10)
        for x in (423,1053):
            for q in (-7,7):
                p.line((x+q,171,x+q,250),fill=ink,width=10)
            p.line((x,171,x-28,110),fill=ink,width=6)
            p.line((x,171,x+25,110),fill=ink,width=6)
            p.text((x,303),'100 mm',font=v.draw.F(35),anchor='mm',fill=ink)
    else:
        p.rectangle((860,70,902,332),fill='#bcc9d2',outline=ink,width=4)
        for i,col in enumerate(colors):
            h=125+i*79
            p.line([(94,h),(850,h),(912,h),(1150,209+i*5),(1230,209+i*5)],fill=col,width=10)
            p.line([(1230,209+i*5),(1265+i*6,195),(1265+i*6,122-i*6),
                    (1140,122-i*6),(1124-i*10,188)],fill=col,width=6)
        p.line((912, 304, 912, 342), fill='#bc9641', width=14)
        p.line((857, 342, 967, 342), fill='#bc9641', width=14)
        for x in (881,1230):p.line((x,330,x,400),fill=green,width=4)
        p.line((881,378,1230,378),fill=green,width=4)
        p.text((1055,368),'88 mm',font=v.draw.F(38),fill=ink,anchor='mb')
    if done:
        p.rectangle((184,337,226,370),fill="#b72824")
        dimension(p,(94,411),(256,411),"35 mm",(0,28))
        dimension(p,(256,411),(370,411),"≤ 25 mm",(88,28))
        for x,end in [(423,370),(1053,1110)]:
            dimension(p,(x,81),(end,81),'≤ 9 mm',(0,-36))
    else:
        dimension(p,(94,43),(211,43),'35 mm',(157,0))
        p.line((211,55,211,319), fill=green, width=5)
        if start:
            p.line((90,430,1260,430), fill='#ccd7dc', width=3)
            p.text((234,561),'360 mm',font=v.draw.F(54),fill=ink,anchor='mm')
            p.polygon([(556,498),(666,560),(556,622)], fill=green)
            p.rectangle((962,524,1034,596),fill='#b72824')
            p.text((998,664),'48 mm',font=v.draw.F(50),fill=ink,anchor='mm')
            return v.trim(im)
        # Section through the two walls of one shared eye. Pass inside,
        # around the outer wall and back to the standing part.
        for y in (478,620):
            p.rounded_rectangle((1110,y,1210,y+50),21,fill=ink)
        p.line((915,579,1230,579,1250,599,1250,686,1230,708,1090,708,
                1070,687,1070,604,1040,578),fill=colors[0],width=11,joint="curve")
        for x in (995,1030):
            p.ellipse((x-11,560,x+11,602),outline=colors[0],width=8)
        for j,col in enumerate(colors):
            p.ellipse((948+j*41,469,976+j*41,497),fill=col)
        label(p,1005,526,"3×",30)
    # Show the knot loose. Knockouts distinguish the over- and underpasses.
    p.line((90,430,1260,430), fill='#ccd7dc', width=3)

    def cord(points, colour):
        for width, shade in ((34, 'white'), (21, colour)):
            p.line(points, fill=shade, width=width, joint='curve')

    red, blue = colors[:2]
    if done:
        # Opposite halves of the same binding cord, shown in two colours.
        cord([(272,493),(520,547),(730,516),(795,518),(831,550),
              (842,580),(831,616),(795,644),(730,646),(520,615),(272,669)], blue)
        cord([(1078,493),(830,547),(620,516),(555,518),(519,550),
              (508,580),(519,616),(555,644),(620,646),(830,615),(1078,669)], red)
        # Each doubled end passes through the other bight as a pair.
        cord([(586,537),(730,516),(758,517)], blue)
        cord([(586,625),(730,646),(758,645)], blue)
    else:
        # One half hitch around the standing part. Repeat in the same direction.
        p.rounded_rectangle((295,495,449,703),48,fill='#3b4550')
        p.ellipse((322,551,422,651),fill='white')
        cord([(1020,601),(372,601),(372,525),(391,497),(421,482),(474,481),
              (784,546),(812,573),(821,617),(799,665),(756,681),
              (669,681),(627,654),(610,613),(610,489)], red)
        cord([(555,601),(673,601)], red)
        cord([(812,573),(821,617),(814,632)], red)
        cord([(610,556),(610,481)], red)
        p.polygon([(590,490),(630,490),(610,452)], fill=red)
        p.text((537,458),'8 mm',font=v.draw.F(27),anchor='mm',fill=ink)
        p.text((865,489),'2×',font=v.draw.F(52),anchor='mm',fill=ink)
    return v.trim(im)


def surfaces(shoe=True, rails=True):
    """Stationery in the same coordinates as the LDraw model (2.5 units/mm)."""
    items = []

    def face(name, colour, corners):
        a, b, c, d = corners
        v.draw.TUBE[name + '.dat'] = (np.array([[a, b, c], [c, d, a]]), np.full(2, 16))
        items.append((name, colour, np.eye(4)))

    def plate(name, colour, left, right, front, back, top):
        face(name, colour, [(left, top, front), (right, top, front),
                            (right, top, back), (left, top, back)])
        for edge in (left, right):
            face(name + str(edge), colour, [(edge, top, front), (edge, 49, front),
                                             (edge, 49, back), (edge, top, back)])
    # A 1 mm base. The skids touch it at Y=46.5.
    plate('base', 19, -100, 225, -990, -1240, 46.5)
    plate('plinth',19,147,227,-43,-105.5,24)
    if rails:
        # Two 2 mm spacers capped with half-millimetre card. The
        # overhang holds each base down but leaves it free to slide.
        def track(name, left, right, front, back, rise=0):
            for side,x in ((-1,left-1.25),(1,right+1.25)):
                key=name+str(side)
                edge=x+25*side
                plate(key, 72, min(edge,x),max(edge,x),front,back,44-rise)
                inner=x-7.5*side
                face('lip'+key, 14, [(edge,42.75-rise,front),(inner,42.75-rise,front),
                                     (inner,42.75-rise,back),(edge,42.75-rise,back)])
        track('sled',-100,225,-852.5,-1252.5)
        if shoe:
            plate('strip', 71, -112.5, 112.5, -127.5, -802.5, 46.5)
            track('guide',-75,75,-127.5,-802.5,2.5)
            plate('bar', 4, -67.5, 67.5, -127.5, -157.5, 41.5)
    if shoe:
        plate('foot', 19, -75, 75, -750, -800, 45.5)
        face('fold', 19, [(-60, 46.5, -775), (60, 46.5, -775),
                          (60, 6.5, -775), (-60, 6.5, -775)])
        face('black',0,[(47.5,26.5,-775),(102.5,26.5,-775),(102.5,26.5,-810),(47.5,26.5,-810)])
        face('white',15,[(47.5,26.5,-810),(102.5,26.5,-810),(102.5,26.5,-850),(47.5,26.5,-850)])
        if rails:
            plate('support',19,450,490,-60,-30,24)
            plate('rear',19,550,590,-60,-30,24)
            face('angle',19,[(116,49,-254),(116,49,-191),(116,-62,-191),(116,-62,-254)])
            face('dark',0,[(69,39,-260),(101,39,-260),(101,39,-185),(69,39,-185)])
            for key,pts,r,col in [
                    ('post',[[5,41,-152.5],[5,23,-152.5]],5,19),
                    ('roll',[[410,15,-172.5],[410,15,-122.5]],11.4,19),
                    ('pull-a',[[0,36.5,-774],[0,36.5,-152.5]],1.1,902),
                    ('pull-b',[[5,36.5,-147.5],[410,26.8,-147.5]],1.1,902),
                    ('bend',[[0,36.5,-152.5],[1.5,36.5,-149],[5,36.5,-147.5]],1.1,902)]:
                items.append((v.draw.tube(key,pts,r,0),col,np.eye(4)))
    return items


def label(p, x, y, text, size=35):
    p.text((x, y), text, font=v.draw.F(size), anchor='mm',
           fill=ink, stroke_width=4, stroke_fill='white')


def dimension(p, start, end, text, offset=(0, -27)):
    a, b = np.array(start), np.array(end)
    p.line((*a, *b), fill=green, width=5)
    for x, y in (a, b):
        p.ellipse((x-8, y-8, x+8, y+8), fill=green)
    label(p, *((a+b)/2 + offset), text)


def fold(shoe):
    im = Image.new("RGB", (1420, 758), "white")
    p = ImageDraw.Draw(im)
    card = '#ead49a'
    if not shoe:
        outline=[(84,94),(744,94),(744,204),(678,204),(678,556),
                 (744,556),(744,666),(84,666),(84,556),(150,556),(150,204),(84,204)]
        p.polygon(outline,fill=card)
        p.line(outline+[outline[0]],fill=ink,width=5)
        dimension(p,(84,73),(744,73),'60 mm')
        for y in (204,380,556):
            for x in range(151,665,34):
                p.line((x,y,x+19,y),fill=green,width=5)
        dimension(p,(84,210),(150,210),'6 mm',(0,-31))
        dimension(p,(678,319),(744,319),'6 mm',(0,-31))
        dimension(p,(150,409),(678,409),'48 mm',(0,-38))
        for y, mm in ((149, 10), (292, 16), (468, 16), (611, 10)):
            label(p, 413, y, f'{mm} mm')
        p.line((780, 380, 897, 380), fill=green, width=12)
        p.polygon([(896, 310), (940, 380), (896, 362)], fill=green)
        # Side view of the folded card with a strip of tape over the top.
        for x, x2 in ((1150, 990), (1162, 1322)):
            p.line((x2, 466, x, 466, x, 210), fill=ink, width=16)
            p.line((x2, 466, x, 466, x, 210), fill=card, width=8)
        p.line((1138, 279, 1138, 200, 1174, 200, 1174, 279), fill=green, width=9)
        dimension(p, (990, 530), (1322, 530), '20 mm', (0, 34))
        dimension(p, (1292, 210), (1292, 466), '16 mm', (0, 0))
    else:
        # View from the head, then a section through the lower rim.
        p.rectangle((114, 348, 786, 572), fill=card, outline=ink, width=4)
        p.rectangle((30, 572, 870, 578), fill=card, outline=ink, width=3)
        dimension(p,(114,631),(786,631),'48 mm',(0,34))
        p.ellipse((282, 68, 618, 404), fill='#b6c4ce', outline=ink, width=5)
        p.ellipse((304, 90, 596, 382), outline='#8598a6', width=4)
        for i in range(6):
            x = 450 + 112 * np.sin(i*np.pi/3)
            y = 236 - 112 * np.cos(i*np.pi/3)
            p.ellipse((x-34, y-34, x+34, y+34), fill='white',
                      outline=green if i % 2 == 0 else ink, width=8 if i % 2 == 0 else 3)
        p.ellipse((391, 177, 509, 295), fill='#99a6b1', outline=ink, width=4)
        p.line((450, 208, 450, 264), fill="white", width=20)
        p.line((422, 236, 478, 236), fill="white", width=20)
        p.rectangle((396, 358, 504, 447), fill='#f4eab5', outline=ink, width=3)
        dimension(p, (167, 236), (167, 572), '24 mm', (0, 0))
        p.line((910, 578, 1380, 578), fill=ink, width=4)
        p.rectangle((1122, 68, 1178, 404), fill='#b6c4ce', outline=ink, width=5)
        p.line((1042, 570, 1322, 570), fill='#bc9641', width=14)
        p.line((1186, 570, 1186, 348), fill='#bc9641', width=14)
        p.line((1120, 351, 1120, 410, 1180, 410, 1180, 458), fill=green, width=9)
        dimension(p, (1328, 348), (1328, 570), '16 mm', (0, 0))
        # The three eye ends are on the pulley side of the fold.
        for y in [260,318,376]:
            p.ellipse((925,y-18,961,y+18),outline=ink,width=6)
        p.line((978,318,1096,318),fill=green,width=6)
        p.polygon([(1096,318),(1067,300),(1067,336)],fill=green)
    return v.trim(im)


def platform(sled, kind):
    """Orthographic view, frame above, single eye 40 mm from the left."""
    base = kind == 'base'
    scales = kind == 'scales'
    items = [(*part, False) for part in sled] + [
        (*part, True) for part in surfaces(False, not base) if scales or not part[0].startswith("lip")]
    eye, up = (0, -1, 0), (0, 0, 1)
    lo, hi = v.draw.frame(items, eye, up=up)
    w, h, s = 1420, 1260, 2.25
    im = v.draw.straight(items, eye, w, h, zoom=s, up=up)
    p = ImageDraw.Draw(im)

    def xy(x, z):
        z -= 20
        return tuple((np.array((x, -z))*2.5 - (lo+hi)/2)*s + [w/2, h/2])

    if not base:
        # This thin vertical card would disappear in a straight overhead view.
        p.line((*xy(34.8, -370.8), *xy(114.8, -370.8)), fill='#dfa613', width=11)
    if base:
        dimension(p, xy(-40, -484), xy(90, -484), '130 mm', (0, 33))
        dimension(p, xy(-48, -376), xy(-48, -476), '100 mm', (-51, 0))
        dimension(p, xy(-40, -358), xy(0, -358), '40 mm')
        for x in (-40, 0):
            p.line((*xy(x, -358), *xy(x, -376)), fill=green, width=4)
        # Inset from below shows where tape grips both hidden 9L skids.
        detail = v.draw.straight([(*part, True) for part in sled],
                                 (0, 1, 0), 800, 450, up=(0, 0, -1))
        low, high = v.draw.frame([(*part, True) for part in sled], (0, 1, 0),
                              up=(0, 0, -1))
        scale = min(770/(high[0]-low[0]), 420/(high[1]-low[1]))
        pen = ImageDraw.Draw(detail)
        for z in (-1010, -1090):
            x, y = ((np.array((100, z)) - (low + high)/2)*scale + [400, 225])
            pen.rounded_rectangle((x-68*scale, y-7*scale, x+68*scale, y+7*scale),
                                  8, fill='#f4eab5', outline=green, width=5)
        detail.thumbnail((445, 245))
        x, y = xy(25, -455)
        im.paste(detail, (int(x - detail.width/2), int(y - detail.height/2)))
        p.rounded_rectangle((x-detail.width/2-3, y-detail.height/2-3,
                             x+detail.width/2+3, y+detail.height/2+3), 8,
                            outline=green, width=5)
    elif not scales:
        dimension(p, xy(-66, -321), xy(-66, -481), '160 mm', (0, 0))
        dimension(p, xy(6, -321), xy(6, -376), '55 mm', (0, 0))
        for x in (-45.5, 95.5):
            for z in (-333, -462):
                p.rounded_rectangle((*xy(x-4, z+6), *xy(x+4, z-6)),
                                    5, outline=green, width=6)
        for x in (-40, 90):
            label(p, *xy(x, -495), '½ mm')
            p.line((*xy(x, -490), *xy(x, -467)), fill=green, width=5)
    else:
        # Printed scales stay on the table, just outside the strips and target.
        for x, origin in ((-58, -376), (122, -370.8)):
            p.rectangle((*xy(x-5, origin+56), *xy(x+5, origin-14)), fill='#e1f2f8', outline=ink, width=3)
            for mm in range(-10, 51):
                z = origin + mm
                dx = 4 if mm % 5 == 0 else 2
                p.line((*xy(x-dx, z), *xy(x+dx, z)), fill=ink, width=2)
            for mm in (0, 15, 20, 48):
                label(p, *xy(x + ((-19 if x < 0 else 19) if mm==20 else (-12 if x < 0 else 12)), origin+mm), str(mm), 28)
        for a, b, z in ((-58, 0, -376), (75, 122, -370.8)):
            p.line((*xy(a, z), *xy(b, z)), fill=green, width=4)
        for x, z in ((-32, -376), (114.8, -370.8)):
            a, b = xy(x, z)
            p.ellipse((a-11, b-11, a+11, b+11), fill=ink)
            p.line((a, b-13, a, b-69), fill=green,width=4)
            p.ellipse((a-11,b-95,a+11,b-73),outline=ink,width=4)
            p.line((a,b-84,xy(-58 if x<0 else 122, z+15)[0],b-84),fill=green,width=3)
        dimension(p, xy(30, -328), xy(30, -376), '48 mm', (0, 0))
    return v.trim(im)


def tracks(lids=True):
    """Top view of the second slide and a common end section."""
    im=Image.new("RGB",(1420,840),"white")
    p=ImageDraw.Draw(im)
    # Left is the single eye. The right end is the twisting head.
    def x(mm):
        return 76+3.45*mm
    p.rectangle((x(75),99,x(345),409),fill="#dfe8ee",outline=ink,width=3)
    p.rectangle((x(76),146,x(96),362),fill="#dab677",outline=ink,width=4)
    for a,b in ((75,345),):
        for y in (108,364):
            p.rectangle((x(a),y,x(b),y+36),fill="#635f61")
            p.rectangle((x(a),y+(-11 if y>200 else 0),x(b),y+36+(0 if y>200 else 11)),fill="#ffd334",outline=ink,width=3)
    p.rectangle((x(333),161,x(345),347),fill="#b72824",outline=ink,width=3)
    dimension(p,(x(333),263),(x(345),263),"12 mm",(-120,-39))
    p.line((x(325),154,x(325),354),fill=green,width=4)
    p.line((x(88),182,x(88),326),fill=ink,width=7)
    p.ellipse((x(0)-18,236,x(0)+18,272),outline=ink,width=9)
    for y in [196,254,312]:
        p.ellipse((x(360)-15,y-15,x(360)+15,y+15),outline=ink,width=8)
    dimension(p,(x(75),85),(x(345),85),"270 mm")
    dimension(p,(x(0),450),(x(75),450),"75 mm")
    dimension(p,(x(0),520),(x(88),520),"88 mm")
    for u in (0,75,88):
        p.line((x(u),386,x(u),448 if u==75 else 518),fill=green,width=3)
    label(p,x(0),183,'0')
    if not lids:
        dimension(p,(x(325),444),(x(360),444),"35 mm")
        label(p,x(264),530,"54 × 12 × 2 mm")
        dimension(p,(x(0),620),(x(360),620),'360 mm')
        return im.crop((0,0,1420,660))
    dimension(p,(x(0),84),(x(48),84),'48 mm')
    dimension(p,(x(325),444),(x(360),444),'35 mm')
    # Enlarged end view. Never tape the moving card to the fixed lip.
    p.line((395,710,1370,710),fill=ink,width=8)
    p.rectangle((480,630,880,706),fill="#635f61",outline=ink,width=4)
    p.rectangle((900,670,1350,706),fill="#dab677",outline=ink,width=4)
    p.rectangle((480,610,1000,630),fill="#ffd334",outline=ink,width=4)
    dimension(p,(480,562),(1000,562),"13 mm")
    dimension(p,(480,790),(880,790),"10 mm")
    dimension(p,(880,790),(900,790),"½ mm",(90,-10))
    dimension(p,(426,630),(426,710),"2 mm",(-66,0))
    dimension(p,(880,680),(1000,680),"3 mm",(113,0))
    p.line((1000,620,1035,583,1125,583),fill=green,width=4)
    label(p,1080,567,"0.5 mm",28)
    return im

def bed():
    im=Image.new("RGB",(1560,770),"white")
    p=ImageDraw.Draw(im)
    p.rectangle((100,106,1180,466),fill="#dfe8ee",outline=ink,width=4)
    for y in (124,408):
        p.rectangle((100,y,1180,y+40),fill="#615e61")
        p.rectangle((100,y if y<200 else y-12,1180,y+52 if y<200 else y+40),fill="#ffdc42",outline=ink,width=3)
    dimension(p,(100,69),(1180,69),"270 mm")
    dimension(p,(1240,106),(1240,466),"90 mm",(95,0))
    for x in (196,276):
        p.line((x,166,x,406),fill=ink,width=4)
    p.rectangle((196,176,276,396),fill="#dab677",outline=ink,width=4)
    p.rectangle((232,238,248,334),fill="#afbdc4",outline=ink,width=3)
    # Transverse section of the left rail and the captured foot.
    p.rectangle((212,646,1354,686),fill="#dfe8ee",outline=ink,width=3)
    p.rectangle((376,566,776,646),fill="#615e61")
    p.rectangle((796,630,1354,646),fill="#dab677",outline=ink,width=3)
    p.rectangle((376,546,896,566),fill="#ffdc42",outline=ink,width=3)
    p.rectangle((1036,518,1068,644),fill="#dab677",outline=ink,width=4)
    dimension(p,(896,544),(1036,544),"3.5 mm",(0,-45))
    dimension(p,(376,520),(896,520),"13 mm")
    dimension(p,(776,595),(896,595),"3 mm",(190,0))
    dimension(p,(776,731),(796,731),"½ mm",(116,0))
    dimension(p,(212,646),(212,686),"1 mm",(-90,0))
    return v.trim(im)

def released():
    panel=Image.new("RGB",(1350,320),"white")
    pen=ImageDraw.Draw(panel)
    for i,col in enumerate(["#c2262b","#176acc","#138849"]):
        line=[(x,124+16*np.sin((x-90)*.105+i*2.094)) for x in range(60,1291)]
        pen.line(line,fill=col,width=11)
    for x in [132,1218]:
        pen.rectangle((x-10,84,x+10,163),fill=ink)
    dimension(pen,(142,218),(1208,218),"≥ 200 mm",(0,46))
    return v.framed(panel)


def drive(kind, parts):
    """Tabletop details. Orange denotes the pull thread only."""
    im = Image.new("RGB", (1440, 660), "white")
    p = ImageDraw.Draw(im)
    gold, red, card, grey = '#cf570c', '#bc2934', '#ead49a', '#b9c8d5'

    def box(x, y, w, h, colour, radius=6):
        p.rounded_rectangle((x,y,x+w,y+h),radius,fill=colour,outline=ink,width=4)

    def arrow(x,y,u,v):
        a = np.array([u-x,v-y],float)
        a /= np.linalg.norm(a)
        b = np.array([-a[1],a[0]])
        tip = np.array([u,v])
        p.line((x,y,*(tip-20*a)),fill=green,width=10)
        p.polygon([tuple(tip),tuple(tip-36*a+16*b),tuple(tip-36*a-16*b)],fill=green)

    def wheel(x,y,r):
        p.ellipse((x-r,y-r,x+r,y+r),fill=grey,outline=ink,width=5)
        for j in range(6):
            a=x+r*.65*np.sin(j*np.pi/3)
            b=y-r*.65*np.cos(j*np.pi/3)
            p.ellipse((a-r*.16,b-r*.16,a+r*.16,b+r*.16),fill="white",outline=ink,width=3)
        label(p,x,y,"+",50)

    if kind=='flag':
        # Top and end views. The tab projects towards the single eye.
        box(60,155,610,226,card)
        box(119,254,490,16,grey)
        box(230,216,268,38,grey)
        box(555,270,220,140,ink)
        box(555,410,220,160,"white")
        dimension(p,(555,113),(775,113),"22 mm")
        dimension(p,(854,270),(854,570),"30 mm",(70,0))
        label(p,665,339,"14 mm")
        label(p,665,495,"16 mm")
        arrow(399,395,399,550)
        box(985,521,425,10,card)
        box(1030,334,264,184,card)
        wheel(1162,245,130)
        box(1230,412,173,10,ink)
        for y,dy in [(404,-41),(430,41)]:
            p.line((1355,y,1292,y,1292,y+dy),fill=green,width=10)
        p.line((365,268,365,607),fill=green,width=3)
        p.line((665,566,665,607),fill=green,width=3)
        dimension(p,(1370,423),(1370,523),"9 mm",(-7,48))
        dimension(p,(365,607),(665,607),"30 mm")
    elif kind in ('drum','size'):
        box(55,218,280,250,grey,42)
        box(302,246,69,190,red,18)
        box(370,322,634,40,ink)
        box(639,254,320,175,card,18)
        box(646,270,303,20,'#fbf3d9')
        dimension(p,(639,181),(959,181),'20 mm')

        if kind=='drum':
            box(647,372,67,53,'#e8f3dc')
            p.line((680,392,680,433,1148,585),fill=gold,width=10)
            label(p,1170,530,'600 mm')
            label(p,805,337,'Ø ≈ 9 mm')
            p.line((800,267,800,301),fill=green,width=9)
        else:
            for x in range(670,910,30):
                p.line((x,256,x+17,428),fill=gold,width=10)
            dimension(p,(66,593),(1067,593),'237 mm')
        wheel_x=1210
        for rad,col in [(122,card),(55,"white"),(28,ink)]:
            p.ellipse((wheel_x-rad,310-rad,wheel_x+rad,310+rad),fill=col,outline=ink,width=4)
        p.line((1052,431,1210,431),fill=gold,width=9)
        arrow(1050,470,1190,470)
        p.arc((1060,160,1360,460),192,345,fill=green,width=9)
        p.polygon([(1058,300),(1057,250),(1095,272)],fill=green)
        if kind=='size':
            label(p,1210,97,"8×",55)
    elif kind=='mount':
        # Dimensions from the fixed eye plane and centreline in the top view.
        box(64,55,486,75,grey)
        for x in (135,305,475):
            box(x-26,114,52,46,ink)
        box(305,244,510,14,gold)
        box(720,64,585,130,grey,46)
        box(771,164,93,54,red)
        box(805,217,19,92,ink)
        box(787,223,56,62,card)
        for x in (910,1118):
            box(x,29,54,197,'#9ed4b7')
        dimension(p,(305,349),(815,349),'164 mm')
        dimension(p,(630,138),(630,250),'23 mm',(-72,0))
        box(706,435,613,115,grey,26)
        for x in (936,1136):
            box(x-40,550,80,56,card)
            p.line((x,548,x,411),fill=green,width=3)
        p.line((816,492,816,411),fill=green,width=3)
        dimension(p,(816,407),(936,407),'24 mm')
        dimension(p,(936,407),(1136,407),'40 mm')
        label(p,326,527,'2 ×',48)
        label(p,326,586,'16 × 12 × 10 mm',42)
        box(756,492,115,94,red,38)
        p.line((504,606,1370,606),fill=ink,width=6)
        dimension(p,(1284,550),(1284,606),'10 mm',(75,0))
        label(p,351,439,'D',58)
    elif kind=='post':
        # Plan and section through the underside of the range sensor.
        box(122,87,398,360,'#dce8ee')
        box(137,202,366,87,red)
        box(190,145,28,90,grey)
        box(410,145,28,90,grey)
        box(319,222,32,32,card,15)
        p.line((319,445,319,236,324,225,335,222,1270,222),fill=gold,width=10)
        for x in (740,890):
            box(x,33,44,166,ink)
        box(703,83,268,91,grey)
        for x in (715,850):
            box(x,162,104,108,'#aebec8',32)
            p.line((x,222,x+100,222),fill=gold,width=6)
        arrow(1200,285,1021,285)
        arrow(277,414,277,315)
        dimension(p,(318,139),(352,139),'Ø 4 mm')
        label(p,204,250,"2 mm")
        # Side view. The rear 25 mm sits on the stack, the toe is free.
        box(650,345,477,112,grey,26)
        box(650,419,392,72,ink)
        box(650,491,250,100,card)
        p.line((549,591,1370,591),fill=ink,width=6)
        p.ellipse((1058,516,1074,532),fill=gold,outline=ink,width=3)
        dimension(p,(1213,491),(1213,591),'10 mm',(78,0))
        dimension(p,(650,624),(900,624),'25 mm',(0,-4))
        dimension(p,(59,202),(59,289),'12 mm',(32,92))
        label(p,334,550,'Ø 4 × 7 mm')
    elif kind=='line':
        box(44,552,829,16,card)
        box(137,342,644,210,card)
        wheel(459,222,161)
        box(401,452,115,63,'#fdf4cd')
        p.line((458,486,458,549,911,608),fill=gold,width=10)
        dimension(p,(761,486),(761,563),'5 mm',(68,0))
        dimension(p,(48,418),(460,418),'30 mm')
        box(975,120,425,422,'#e0eaf0')
        box(989,146,398,59,red)
        box(1017,406,340,93,card)
        box(1048,449,278,12,ink)
        p.line((1187,449,1187,179,1195,165,1396,165),fill=gold,width=9)
        arrow(1144,378,1144,230)
        dimension(p,(941,206),(941,406),'237 mm',(-27,0))
    elif kind=='gate':
        # Cross-section through the optical station. Two separate tape bands.
        box(72,589,1285,10,ink)
        box(152,565,733,24,card)
        box(460,520,199,45,grey)
        box(398,508,261,12,ink)
        box(180,357,460,10,'white')
        box(173,292,20,272,card)
        box(365,41,391,174,grey,17)
        box(397,204,318,30,red)
        box(760,35,18,530,card)
        box(760,548,121,18,card)
        for y in (62,121):
            box(577,y,241,38,'#9ed4b7')
        for x in (513,580):
            p.line((x,235,x,347),fill=red,width=5)
        dimension(p,(324,234),(324,357),'9 mm',(-70,0))
        dimension(p,(940,366),(940,589),'9 mm',(70,0))
        dimension(p,(640,440),(760,440),'≥ 3 mm',(0,-31))
        label(p,1132,72,'2',55)
        box(1078,129,220,132,ink)
        box(1078,261,220,143,'white')
        p.ellipse((1158,277,1218,337),outline=red,width=8)
        arrow(1339,310,1339,149)
    elif kind=='reset':
        box(60,216,1300,274,'#edf2f5')
        box(1218,235,70,236,red)
        box(222,240,102,220,card)
        box(270,257,14,190,ink)
        p.line((277,350,1250,350,1250,164),fill=gold,width=9)
        for x in range(310,1210,70):
            p.line((x,424,x,462),fill=ink,width=4)
        arrow(1190,286,358,286)
        dimension(p,(75,134),(277,134),'88 mm')
        dimension(p,(277,542),(1218,542),'237 mm',(0,43))
        label(p,705,109,"OFF   ·   D",46)
    elif kind=='run':
        box(40,212,374,201,'#e5ebef')
        label(p,227,308,'turns.py',54)
        arrow(447,307,601,307)
        p.polygon([(640,230),(640,392),(764,309)],fill=green)
        arrow(806,307,960,307)
        box(997,92,377,454,grey,32)
        box(1041,140,287,128,'#ebf4ce')
        label(p,1184,201,'RIGHT',44)
        for x,y in ((1100,395),(1190,395),(1280,395),(1190,306),(1190,484)):
            box(x-36,y-33,72,66,green if x==1280 else "white")
        arrow(1340,390,1306,390)
    elif kind=='cut':
        label(p,696,76,'OFF',58)
        for x in (81,1260):
            box(x,239,93,180,grey,41)
            box(x+29,278,35,100,'white')
        box(243,179,67,292,grey,24)
        for i,col in enumerate(('#c2262b','#176acc','#138849')):
            p.line([(127,299+25*i),(270,245+79*i),(450,318+(i-1)*20)]+
                   [(x,318+22*np.sin(x*.094+i*2.094)) for x in range(450,1100)]+
                   [(1308,312+13*i)],fill=col,width=10)
        for x in (514,1037):
            box(x,267,28,107,ink)
        for x in (395,1146):
            for y in range(229,405,28):
                p.line((x,y,x,y+14), fill=red,width=7)
            for dx in (-1,1):
                p.ellipse((x+dx*32-19,123,x+dx*32+19,161),outline=ink,width=7)
                p.line((x+dx*20,156,x-dx*30,243),fill=ink,width=7)
        arrow(381,511,92,511)
        arrow(1150,511,1342,511)
    return v.trim(im)
