"""The empty motor direction test before a first lesson. Positions come from the same CAD."""
import numpy as np
from PIL import Image, ImageDraw

import draw
import wiring
from details import pose
from treads import panel, ring, arrow

# Start at the third cup. One link on D and a small turn on A show the signs.
START, LINK = 102, 12
BELT, GATE, POWER = 36, 10, 10
BAD = '#d32222'
# The rim of the round end is 28.5 LDU from the shaft, the centre of its hole 20.
RIM = 28.5
BELT_LINKS = range(233,240)


def carriage(parts, mm):
    """Offset of the travelling hopper when its outlet is this far from first contact."""
    contact = parts[121][2][0,3]-80-(parts[244][2][0,3]+10)
    return contact-mm*2.5


def cam(parts, degrees):
    """Positive A turns the round end towards the yellow half bushes, seen from the motor."""
    motor = parts[192][2]
    a = np.radians(degrees)
    q = np.eye(4)
    q[:2,:2] = [[np.cos(a),-np.sin(a)],[np.sin(a),np.cos(a)]]
    return motor@q@np.linalg.inv(motor)


def hopper(parts, mm, degrees=0, highlight=()):
    ids = [i for i in range(192,345) if i not in BELT_LINKS]
    shift = np.eye(4)
    shift[0,3] = carriage(parts,mm)
    turned = cam(parts,degrees)
    return [(p,c,shift@(turned@m if i in (193,194,199,200,201) else m),new)
            for i,(p,c,m,new) in zip(ids,pose(parts,ids,highlight=highlight),strict=True)]


def sheet(num, height=1200):
    im = Image.new('RGB',(1500,height),'white')
    d = ImageDraw.Draw(im)
    d.text((36,22),str(num),font=draw.F(84),fill=draw.DARK)
    return im,d


def program(d, x, y, rows):
    """The blocks to run, without words so all languages share the picture."""
    for row in rows:
        right = x
        for n,text in enumerate(row):
            w = int(d.textlength(text,font=draw.F(44)))+44
            d.rounded_rectangle((right,y,right+w,y+74),14,fill='#dfe9f7' if n else draw.DARK,
                                outline=draw.DARK,width=4)
            d.text((right+w/2,y+37),text,anchor='mm',font=draw.F(44),fill=draw.DARK if n else 'white')
            right += w-4
        y += 86


def front(parts, mm, scale, width, height, centre):
    """Omit the belt, which would otherwise carry its links at another phase."""
    items = pose(parts,range(33,192),highlight=[121,117])
    items += hopper(parts,mm,highlight=range(276,345))
    return panel(items,[0,-.28,1],centre,scale,width,height)


def outlet(parts, mm):
    return np.array([parts[192][2][0,3]+carriage(parts,mm),0,0])


def rear(parts, mm, degrees, scale, width, height, view=(0,-.36,-1), offset=(0,0,0)):
    items = pose(parts,range(33,192),highlight=[121])+hopper(parts,mm,degrees,highlight=[200])
    centre = parts[200][2][:3,3]+[carriage(parts,mm),0,0]+offset
    return panel(items,list(view),centre,scale,width,height)


def start(parts, num):
    """Hand position for both tests, with the arm hanging down."""
    im,d = sheet(num,1080)
    view,xy = front(parts,START,1.48,1460,730,[0,-168,0])
    im.paste(view,(20,20))
    d.text((36,22),str(num),font=draw.F(84),fill=draw.DARK)
    a,b = (20+xy(outlet(parts,mm))[0] for mm in (0,START))
    for x in (a,b):
        d.line([(x,730),(x,908)],fill=draw.DARK,width=4)
    d.text((a-22,842),'0 mm',anchor='rm',font=draw.F(41),fill=draw.DARK)
    arrow(d,a,842,b-a,0)
    d.text(((a+b)/2,820),f'{START} mm',anchor='mb',font=draw.F(46),fill=draw.DARK)
    for colour,mm in zip((1,2,14,4),(6,54,102,150),strict=True):
        x = 20+xy(outlet(parts,mm))[0]
        tint = '#'+draw.PAL[colour]
        d.polygon([(x-84,925),(x-65,1030),(x+65,1030),(x+84,925)],fill=tint)
        d.ellipse((x-84,905,x+84,945),fill='white',outline=tint,width=7)
    inset,point = rear(parts,START,0,3.4,440,300)
    ring(ImageDraw.Draw(inset),point(arm_end(parts,START,0)),58,draw.GREEN)
    im.paste(inset,(1040,24))
    d.rounded_rectangle((1036,20,1484,328),14,outline=(120,200,165),width=4)
    return im


def arm_end(parts, mm, degrees):
    """Centre of the exposed round end, 20 LDU from the motor shaft."""
    end = cam(parts,degrees)@parts[192][2]@[0,-20,-100,1]
    return end[:3]+[carriage(parts,mm),0,0]


def belt(parts, num):
    im,d = sheet(num,1130)
    view,xy = front(parts,START,1.9,1460,900,[60,-172,0])
    im.paste(view,(20,30))
    d.text((36,22),str(num),font=draw.F(84),fill=draw.DARK)
    program(d,250,36,[('D',f'{BELT}°',f'{POWER} %')])
    a,b = (20+xy(outlet(parts,mm))[0] for mm in (START,START+LINK))
    for x in (a,b):
        d.line([(x,850),(x,1000)],fill=draw.DARK,width=4)
    d.line([(a,975),(b,975)],fill=draw.DARK,width=4)
    d.text(((a+b)/2,1012),f'{LINK} mm',anchor='mt',font=draw.F(46),fill=draw.DARK)
    top = 215
    arrow(d,a+155,top,210,0)
    draw.tick(im,True,(int(a+385),top-30))
    x = a-155
    d.line([(x,top),(x-180,top)],fill=BAD,width=8)
    d.polygon([(x-210,top),(x-182,top-14),(x-182,top+14)],fill=BAD)
    draw.tick(im,False,(int(x-290),top-30))
    return im


def gate(parts, num):
    im,d = sheet(num,1120)
    program(d,250,30,[('A',f'{GATE}°',f'{POWER} %'),('2 s',),('A',f'{GATE}°',f'−{POWER} %')])
    # Keep the touch switch in view so both sides can be told apart.
    view,xy = rear(parts,START,0,1.36,860,740,offset=(190,64,0))
    ring(ImageDraw.Draw(view),xy(arm_end(parts,START,0)),50,draw.GREEN)
    im.paste(view,(20,330))
    d.rounded_rectangle((16,326,884,1074),14,outline=(120,200,165),width=4)
    for k,turn in enumerate((GATE,-GATE)):
        tile,point = rear(parts,START,turn,7.4,560,506)
        ink = ImageDraw.Draw(tile)
        colour = draw.GREEN if turn>0 else BAD
        rest,now = (point(arm_end(parts,START,t)) for t in (0,turn))
        ink.line([(rest[0],20),(rest[0],486)],fill='white',width=9)
        ink.line([(rest[0],20),(rest[0],486)],fill=draw.DARK,width=3)
        s = np.sign(now[0]-rest[0])
        y = 448
        ink.line([(rest[0],y),(rest[0]+s*85,y)],fill=colour,width=10)
        ink.polygon([(rest[0]+s*115,y),(rest[0]+s*81,y-18),(rest[0]+s*81,y+18)],fill=colour)
        if turn>0:
            travel = .4*RIM*np.sin(np.radians(turn))
            ink.text((rest[0]+128,y),f'{travel:.0f} mm',anchor='lm',font=draw.F(40),fill=draw.DARK,
                     stroke_width=5,stroke_fill='white')
        draw.tick(tile,turn>0,(8,8))
        top = 30+k*538
        im.paste(tile,(915,top))
        d.rounded_rectangle((911,top-4,1479,top+510),14,outline=(120,200,165),width=4)
    return im


def picture(parts, num, key):
    return {'direction-start':start,'direction-belt':belt,'direction-gate':gate}[key](parts,num)
