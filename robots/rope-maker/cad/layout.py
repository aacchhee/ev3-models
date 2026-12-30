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
        measure((0,0,-940),(0,0,-90),'340 mm',80)
        for x,y,z in [(x,40,z) for x in (-100,100) for z in (10,-70)]+[(167,40,-92),(207,40,-92),(309,-59,-370),(509,-59,-370)]:
            a,b=point(x,y,z)
            pen.rounded_rectangle((a-16,b-34,a+16,b+34),4,outline=green,width=6)
    else:
        measure((187,-40,-927),(187,0,-182),'≈ 30 cm',1120)
        # The target as seen by the sensor. The two tape strips are on the back.
        pen.rounded_rectangle((856, 54, 1770, 765), 22, outline=green, width=5)
        pen.rectangle((1050, 232, 1610, 652), fill='#ffcc35', outline=ink, width=4)
        for x in (1348, 1462):
            pen.rounded_rectangle((x-30, 487, x+30, 623), 8,
                                  outline=green, width=8)
        pen.line((940, 687, 1710, 687), fill=ink, width=5)
        dimension(pen, (1050, 175), (1610, 175), '80 mm')
        dimension(pen, (970, 232), (970, 652), '60 mm', (0, 0))
        dimension(pen, (1640, 652), (1640, 687), '5 mm', (40, 43))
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
            p.arc((1170,175+i*5,1245,245+i*5),-90,180,fill=col,width=9)
        p.line((912, 304, 912, 342), fill='#bc9641', width=14)
        p.line((857, 342, 967, 342), fill='#bc9641', width=14)
        for x in (881,1230):p.line((x,330,x,400),fill=green,width=4)
        p.line((881,378,1230,378),fill=green,width=4)
        p.text((1055,368),'68 mm',font=v.draw.F(38),fill=ink,anchor='mb')
    if done:
        for x,end in [(423,370),(1053,1110)]:
            dimension(p,(x,81),(end,81),'≤ 9 mm',(0,-36))
    else:
        dimension(p,(94,43),(211,43),'35 mm',(157,0))
        p.line((211,55,211,319), fill=green, width=5)
        if start:
            p.line((90,430,1260,430), fill='#ccd7dc', width=3)
            p.text((234,561),'340 mm',font=v.draw.F(54),fill=ink,anchor='mm')
            p.polygon([(556,498),(666,560),(556,622)], fill=green)
            p.rectangle((962,524,1034,596),fill='#b72824')
            p.text((998,664),'48 mm',font=v.draw.F(50),fill=ink,anchor='mm')
            return v.trim(im)
        # Separated in the detail so all three knots on the same eye are visible.
        p.rounded_rectangle((1071,449,1308,705),72,fill='#3b4550')
        p.rounded_rectangle((1122,483,1260,670),40,fill='white')
        for j,col in enumerate(colors):
            y=519+j*55
            p.line((900,y,1186,y,1186,y-18,978,y-18),fill=col,width=9)
            for x in (1006,1034):
                p.ellipse((x-9,y-21,x+9,y+13),outline=col,width=7)
            p.line((979,y-18,979,y+20),fill=col,width=9)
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
    plate('base', 19, -100, 225, -940, -1190, 46.5)
    if rails:
        # Two 2 mm spacers capped with half-millimetre card. The
        # overhang holds each base down but leaves it free to slide.
        def track(name, left, right, front, back):
            for side,x in ((-1,left-1.25),(1,right+1.25)):
                key=name+str(side)
                edge=x+25*side
                plate(key, 72, min(edge,x),max(edge,x),front,back,44)
                inner=x-7.5*side
                face('lip'+key, 14, [(edge,42.75,front),(inner,42.75,front),
                                     (inner,42.75,back),(edge,42.75,back)])
        track('sled',-100,225,-802.5,-1202.5)
        if shoe:
            track('guide',-75,75,-127.5,-802.5)
    if shoe:
        plate('foot', 19, -75, 75, -748.5, -798.5, 48)
        face('fold', 19, [(-60, 49, -773.5), (60, 49, -773.5),
                          (60, 19, -773.5), (-60, 19, -773.5)])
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
    im = Image.new("RGB", (1420, 645), "white")
    p = ImageDraw.Draw(im)
    card = '#ead49a'
    if not shoe:
        outline=[(84,94),(744,94),(744,204),(678,204),(678,468),
                 (744,468),(744,578),(84,578),(84,468),(150,468),(150,204),(84,204)]
        p.polygon(outline,fill=card)
        p.line(outline+[outline[0]],fill=ink,width=5)
        dimension(p,(84,73),(744,73),'60 mm')
        for y in (204,336,468):
            for x in range(151,665,34):
                p.line((x,y,x+19,y),fill=green,width=5)
        dimension(p,(84,274),(150,274),'6 mm',(0,-31))
        dimension(p,(678,297),(744,297),'6 mm',(0,-31))
        dimension(p,(150,373),(678,373),'48 mm',(0,-38))
        for y, mm in ((149, 10), (270, 12), (402, 12), (523, 10)):
            label(p, 413, y, f'{mm} mm')
        p.line((780, 336, 897, 336), fill=green, width=12)
        p.polygon([(896, 310), (940, 336), (896, 362)], fill=green)
        # Side view of the folded card with a strip of tape over the top.
        for x, x2 in ((1150, 990), (1162, 1322)):
            p.line((x2, 466, x, 466, x, 274), fill=ink, width=16)
            p.line((x2, 466, x, 466, x, 274), fill=card, width=8)
        p.line((1138, 343, 1138, 264, 1174, 264, 1174, 343), fill=green, width=9)
        dimension(p, (990, 530), (1322, 530), '20 mm', (0, 34))
        dimension(p, (1270, 274), (1270, 466), '12 mm', (0, 0))
    else:
        # View from the head, then a section through the lower rim.
        p.rectangle((114, 348, 786, 510), fill=card, outline=ink, width=4)
        p.rectangle((30, 510, 870, 516), fill=card, outline=ink, width=3)
        dimension(p,(114,565),(786,565),'48 mm',(0,34))
        p.ellipse((282, 68, 618, 404), fill='#b6c4ce', outline=ink, width=5)
        p.ellipse((304, 90, 596, 382), outline='#8598a6', width=4)
        for i in range(6):
            x = 450 + 112 * np.sin(i*np.pi/3)
            y = 236 - 112 * np.cos(i*np.pi/3)
            p.ellipse((x-34, y-34, x+34, y+34), fill='white',
                      outline=green if i % 2 == 0 else ink, width=8 if i % 2 == 0 else 3)
        p.ellipse((391, 177, 509, 295), fill='#99a6b1', outline=ink, width=4)
        p.line((450, 208, 450, 264), fill='#b23c39', width=20)
        p.line((422, 236, 478, 236), fill='#b23c39', width=20)
        p.rectangle((396, 361, 504, 452), fill='#f4eab5', outline=ink, width=3)
        dimension(p, (167, 236), (167, 516), '20 mm', (0, 0))
        p.line((910, 516, 1380, 516), fill=ink, width=4)
        p.rectangle((1122, 68, 1178, 404), fill='#b6c4ce', outline=ink, width=5)
        p.rectangle((1010, 181, 1234, 291), fill='#adb8c0', outline=ink, width=4)
        p.rectangle((1178, 181, 1234, 291), fill='#ffcb37', outline=ink, width=4)
        p.line((1042, 508, 1322, 508), fill='#bc9641', width=14)
        p.line((1186, 508, 1186, 348), fill='#bc9641', width=14)
        p.line((1120, 351, 1120, 410, 1180, 410, 1180, 458), fill=green, width=9)
        dimension(p, (1328, 348), (1328, 508), '12 mm', (0, 0))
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
        for z in (-960, -1040):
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
            for mm in (0, 15, 48):
                label(p, *xy(x + (-12 if x < 0 else 12), origin+mm), str(mm), 28)
        for a, b, z in ((-58, 0, -376), (75, 122, -370.8)):
            p.line((*xy(a, z), *xy(b, z)), fill=green, width=4)
        dimension(p, xy(30, -328), xy(30, -376), '48 mm', (0, 0))
    return v.trim(im)


def tracks(lids=True):
    """Top view of the second slide and a common end section."""
    im=Image.new("RGB",(1420,840),"white")
    p=ImageDraw.Draw(im)
    # Left is the single eye. The right end is the twisting head.
    def x(mm):
        return 90+3.6*mm
    p.rectangle((x(57),146,x(77),362),fill="#dab677",outline=ink,width=4)
    for a,b in ((55,325),):
        for y in (108,364):
            p.rectangle((x(a),y,x(b),y+36),fill="#635f61")
            if lids: p.rectangle((x(a),y+(-11 if y>200 else 0),x(b),y+36+(0 if y>200 else 11)),fill="#ffd334",outline=ink,width=3)
    p.line((x(68),182,x(68),326),fill=ink,width=7)
    p.ellipse((x(0)-18,236,x(0)+18,272),outline=ink,width=9)
    for y in [196,254,312]:
        p.ellipse((x(340)-15,y-15,x(340)+15,y+15),outline=ink,width=8)
    dimension(p,(x(55),85),(x(325),85),"270 mm")
    dimension(p,(x(0),450),(x(55),450),"55 mm")
    dimension(p,(x(0),520),(x(68),520),"68 mm")
    for u in (0,55,68):
        p.line((x(u),386,x(u),448 if u==55 else 518),fill=green,width=3)
    label(p,x(0),183,'0')
    if not lids:
        dimension(p,(x(0),620),(x(340),620),'340 mm')
        return im.crop((0,0,1420,660))
    dimension(p,(x(0),84),(x(48),84),'48 mm')
    dimension(p,(x(305),444),(x(340),444),'35 mm')
    # Enlarged end view. Never tape the moving card to the fixed lip.
    p.line((395,710,1370,710),fill=ink,width=8)
    p.rectangle((480,630,880,706),fill="#635f61",outline=ink,width=4)
    p.rectangle((900,670,1350,706),fill="#dab677",outline=ink,width=4)
    p.rectangle((480,610,1000,630),fill="#ffd334",outline=ink,width=4)
    dimension(p,(480,562),(1000,562),"13 mm")
    dimension(p,(480,790),(880,790),"10 mm")
    dimension(p,(880,790),(900,790),"½ mm",(90,-10))
    dimension(p,(426,630),(426,710),"2 mm",(-66,0))
    p.rectangle((1140,468,1176,675),fill="#dab677",outline=ink,width=4)
    dimension(p,(1000,501),(1140,501),"3.5 mm",(0,-36))
    label(p,1288,591,"0.5 mm")
    p.line((1000,615,1090,592),fill=green,width=4)
    return im
