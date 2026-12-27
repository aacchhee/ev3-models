"""Stationary alignment and temporary supports. All tool dimensions are in LDU."""
import json

import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageOps


# For the front arm, -Z is the open outer end. An X axle has a slightly
# lower crown than a + axle. The strip rests directly on that crown.
CROWN = -45.37563955
# Lower and upper corners of the temporary tools. The first two span 50 mm.
TOOLS = {
    'shim': (14, (26.25, CROWN-5, -515), (30, CROWN, -390)),
    'brace': (1, (-1.25, -47.5, -515), (6.25, -32.5, -390)),
    'jaw-a': (25, (6.75, -32, -515), (9.25, -17, -410)),
    'jaw-b': (25, (23.25, -32, -515), (25.75, -17, -410)),
    # Span both seating surfaces on the underside of the motor.
    'pad': (14, (-35, 49, -335), (35, 110, -210)),
}


def add_tools(source):
    """Add a unit box to the scratch renderer only, never to the parts library."""
    geometry = json.loads(source.read_text())
    faces = []
    for i in range(3):
        for side in (0,1):
            corners = np.array([[side,0,0],[side,0,1],[side,1,1],[side,1,0]])
            faces.append('4 16 '+' '.join(map(str,np.roll(corners,i,axis=1).ravel())))
    geometry['temporary.dat'] = faces
    source.write_text(json.dumps(geometry))


def tool(name):
    colour, low, high = TOOLS[name]
    return ['temporary',colour,list(low),np.diag(np.subtract(high,low)).ravel().tolist()]


def tool_views(frame, rows, base):
    """Draw in the arm's own coordinates. Pads use the corresponding arm each time."""
    aid = frame.step.get('tags',{}).get('aid')
    if not aid:
        return

    def plate(keys, eye, names=(), arrows=(), up=(0,-1,0), alt=''):
        parts = [rows[k] for k in keys]
        return dict(parts=parts+[tool(n) for n in names],eye=eye,up=up,old=len(keys) if names else 0,
                    arrows=arrows,rings=[],file=str(base)+'-aid'+alt+'.png')

    if aid == 'pad':
        arm = {'left-arm':1,'rear-arm':2,'right-arm':3}.get(frame.step['id'],0)
        keys = (40,) if frame.step['id'] == 'motor-frame' else (40,45,51,52,65,67,68,69)
        job = plate([k+30*arm for k in keys],
                    [[1,0,0],[0,0,-1],[-1,0,0],[0,0,1]][arm],['pad'])
        rotate = np.linalg.matrix_power([[0,0,1],[0,1,0],[-1,0,0]],arm)
        box = job['parts'][-1]
        box[2] = (rotate @ box[2]).tolist()
        box[3] = (rotate @ np.reshape(box[3],(3,3))).ravel().tolist()
        yield job
    elif aid == 'flat':
        yield plate([60],[0,-1,0],up=[0,0,1])
    elif aid == 'pinch':
        yield plate([64],[4,-3,-9],['jaw-a','jaw-b'])
    elif aid == 'back':
        yield plate([60,64],[7,-5,-6],['brace','jaw-a','jaw-b'],
                    [[(2.5,-54,-502),(2.5,-54,-441)]])
    elif aid == 'place':
        yield plate([65,63,68],[-8,-6,-6],['shim'],
                    [[(28,-58,-503),(28,-58,-430)]])
    elif aid in ('seated','remove','check'):
        names = ['shim'] if aid == 'check' else ['shim','brace']
        arrows = []
        if aid == 'seated':
            names += ['jaw-a','jaw-b']
        elif aid == 'remove':
            arrows = [[(x,-61,-442),(x,-61,-510)] for x in (2,28)]
        else:
            arrows = [[(28,-61,-510),(28,-61,-442)]]
        keys = [63,64,65,68]
        if aid != 'seated':
            keys.extend([66,67])
        eye = [-4,-3,-10] if aid == 'seated' else [-6,-8,-4]
        yield plate(keys,eye,names,arrows)
    elif aid in ('crank','blocks'):
        keys = [20]
        if aid == 'blocks':
            keys.extend([24,25])
            if frame.step['id'] == 'second-block':
                keys.extend([26,27])
        yield plate(keys,[0,-1,0],up=[0,0,1])
    elif aid in ('hub','axle','retry','idler'):
        if aid == 'hub':
            yield plate([40,48,49,50],[-1,0,0])
        elif aid == 'idler':
            yield plate([65,66,68],[1,0,0])
        elif aid == 'retry':
            # The loose wheel is fully outboard. No engaged gear changes angle.
            job = plate([51,65,67,68,69],[6,-3,-9],arrows=[[(78,40,-400),(132,40,-400)]])
            job['parts'][-1] = list(rows[69])
            job['parts'][-1][2] = [180,40,-400]
            job['old'] = 4
            yield job
        else:
            yield plate([51,65,66,67,68],[1,0,0])


DARK = '#273e50'
GREEN = '#008756'
RED = '#c32c32'


def label(draw, x, y, text, size=48, fill=DARK):
    font = ImageFont.truetype('DejaVuSans-Bold.ttf',size)
    draw.text((x,y),text,font=font,anchor='mm',fill=fill)


def gauge():
    """Dimensioned shop sketch. The caliper measures through the thin faces."""
    image = Image.new('RGB',(1250,680),'white')
    d = ImageDraw.Draw(image)
    for y,h,w,c,t in [(200,38,50,'#ffd134','1.50 × 2 × 50 mm'),
                       (500,75,150,'#2476c1','3 × 6 × 50 mm')]:
        x = 70
        d.rectangle((x,y,785,y+h),fill=c,outline=DARK,width=4)
        d.polygon([(x,y),(x+w//2,y-w//2),(785+w//2,y-w//2),(785,y)],fill=c,outline=DARK,width=4)
        d.polygon([(785,y),(785+w//2,y-w//2),(785+w//2,y+h-w//2),(785,y+h)],fill=c,outline=DARK,width=4)
        d.rectangle((1060-w//2,y+10-h//2,1060+w//2,y+10+h//2),fill=c,outline=DARK,width=4)
        label(d,424,y-131,t,58)
    for x in (102,422,748):
        for side,tip in ((-1,170),(1,244)):
            d.polygon([(x,tip),(x-14,tip+side*24),(x+14,tip+side*24)],fill=DARK)
            d.line((x,tip+side*18,x,tip+side*48),fill=DARK,width=5)
    for end in (191,229):
        d.line((1094,end,1180,end),fill=DARK,width=3)
    for y,sign in [(191,-1),(229,1)]:
        d.line((1154,y,1154,y+48*sign),fill=DARK,width=4)
        d.polygon([(1154,y),(1144,y+19*sign),(1164,y+19*sign)],fill=DARK)
    label(d,1070,90,'1.50 mm',46)
    return image


def guide_line(tile, x, top, bottom):
    d = ImageDraw.Draw(tile)
    for y in range(top,bottom,25):
        d.line((x,y,x,y+12),fill='white',width=12)
        d.line((x,y,x,y+12),fill=GREEN,width=6)


def index(angle=0, wrong=15):
    """Show the cross relative to a fixed centreline. The right sample is loose."""
    image = Image.new('RGB',(740,410),'white')
    d = ImageDraw.Draw(image)
    for x,offset in [(184,0),(556,wrong)]:
        y = 216
        d.rounded_rectangle((x-115,10,x+115,405),108,fill='#e5edf3',outline=DARK,width=4)
        d.ellipse((x-92,y-92,x+92,y+92),fill='white',outline=DARK,width=4)
        for cy in (65,366):
            d.ellipse((x-30,cy-30,x+30,cy+30),outline=DARK,width=5)
        for n in range(20,405,20):
            d.line((x,n,x,n+10),fill='#4e708d',width=4)
        c = GREEN if not offset else RED
        for a in (angle+offset,angle+offset+90):
            dx,dy = np.array([np.cos(np.radians(a)),np.sin(np.radians(a))])*71
            d.line((x-dx,y-dy,x+dx,y+dy),fill=c,width=43)
        if not offset:
            d.line((30,51,55,77,110,18),fill=GREEN,width=15)
        else:
            for sign in (-1,1):
                d.line((389,48+sign*30,449,48-sign*30),fill=RED,width=14)
    return image


def combine(*pictures, size=1150):
    pictures = [a for a in pictures if a is not None]
    w = size//len(pictures)
    for tile in pictures:
        tile.thumbnail((w-14,720),Image.Resampling.LANCZOS)
    h = max(t.height for t in pictures)
    panel = Image.new('RGB',(size,h+12),'white')
    for i,tile in enumerate(pictures):
        panel.paste(tile,(w*i+(w-tile.width)//2,6+(h-tile.height)//2))
        if i:
            ImageDraw.Draw(panel).line((w*i,6,w*i,h+6),fill='#a4b2bd',width=3)
    return panel


def trim(image):
    """Keep a narrow border around the dimensioned or face-on panels."""
    bounds = ImageOps.invert(image).getbbox()
    return ImageOps.expand(image.crop(bounds), border=12, fill='white')


def illustrate(aid, image, detail, base):
    """Assemble task-specific plates from the renderer and measured references."""
    if aid == 'gauge':
        return trim(gauge()), None
    if aid == 'diagonal':
        return image, combine(index(45, wrong=-45), detail)
    tool = Image.open(str(base)+'-aid.png').convert('RGB')
    if aid == 'flat':
        d=ImageDraw.Draw(tool)
        x,y=tool.width//2,tool.height//2
        for sign in (-1,1):
            cy = y + sign*round(.367*tool.height)
            d.ellipse((x-116,cy-116,x+116,cy+116),outline='#ffa525',width=34)
    if aid == 'pad':
        # All support views end at the pad base. Show the support plane
        # extending under the overhanging gear so its clearance is visible.
        floor = tool.height - 6
        d = ImageDraw.Draw(tool)
        d.line((5,floor,tool.width-5,floor),fill=DARK,width=5)
        if base.name.endswith('-support'):
            return tool, None
        return image, tool
    if aid in ('hub','axle','retry','idler'):
        if aid == 'hub':
            # The motor spans 268 LDU along Z. The pin and hub centres
            # are 29 LDU from its outer edge at this orthographic angle.
            scale = (tool.width-12)/268
            guide_line(tool,round(6+239*scale),100,round(6+101*scale))
            tool = tool.crop((round(.69*tool.width),80,tool.width,tool.height))
        elif aid == 'idler':
            tool = tool.crop((0,round(.30*tool.height),tool.width,round(.64*tool.height)))
        elif aid == 'axle':
            tool = tool.crop((0,round(.59*tool.height),tool.width,tool.height))
        if aid == 'retry':
            return combine(tool,index(),size=1250), None
        if aid == 'idler':
            return image, combine(tool,index(22.5,wrong=22.5))
        return trim(combine(tool, index(), size=1250)), None
    if aid in ('crank','blocks'):
        if aid == 'crank':
            # Viewed from above with the fork towards the letters. Trace
            # the real socket rather than relying on relief shading.
            cx = tool.width//2
            scale = (tool.height-12)/78
            cy = round(6+49*scale)
            d = ImageDraw.Draw(tool)
            for x,y in ((round(5.6*scale),0),(0,round(5.6*scale))):
                d.line((cx-x,cy-y,cx+x,cy+y),fill='white',width=round(5*scale))
                d.line((cx-x,cy-y,cx+x,cy+y),fill=GREEN,width=round(3.5*scale))
            return image,combine(tool,detail if detail else index())
        tag = Image.new('RGB',(tool.width,tool.height+160),'white')
        tag.paste(tool,(0,160))
        label(ImageDraw.Draw(tag),tag.width//2,80,'A–D',122)
        return image,combine(tag,detail)
    if aid in ('back','place','remove'):
        return tool,None
    if aid == 'check':
        return tool,detail
    if aid in ('seated','pinch'):
        if aid == 'seated':
            tool = tool.crop((0,round(.17*tool.height),tool.width,round(.67*tool.height)))
        return image,combine(tool,detail)
    return image,tool
