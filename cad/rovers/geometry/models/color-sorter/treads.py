"""Which end of the strip meets the switch, from the first hinge to the last join."""
from PIL import Image, ImageDraw
import numpy as np
import draw
from details import pose

ORANGE = '#c64812'


def panel(items, eye, centre, scale, width, height):
    cam=draw.camera(eye)
    x,y,_=cam@centre
    corner=(x-width/2/scale,y-height/2/scale)
    pix,_=draw.raster(items,eye,width,height,(*corner,scale),2)
    image=Image.fromarray(pix.astype('uint8'))
    def point(v):
        return tuple(((cam@v)[:2]-corner)*scale)
    return image,point


def ring(d,point,r,colour):
    x,y=point
    for width,c in [(12,'white'),(7,colour)]:
        d.ellipse((x-r,y-r,x+r,y+r),outline=c,width=width)


def arrow(d,x,y,dx,dy):
    v=np.array([dx,dy])
    length=np.linalg.norm(v)
    axis=v/length
    tip=np.array([x+dx,y+dy])
    tail=tip-28*axis
    wing=np.array([-axis[1],axis[0]])*14
    d.line([(x,y),tuple(tail)],fill=draw.GREEN,width=8)
    d.polygon([tuple(tip),tuple(tail-wing),tuple(tail+wing)],fill=draw.GREEN)


def snap(parts):
    """Two phases seen from below, looking squarely at the clip mouths."""
    out=Image.new('RGB',(1060,416),'white')
    for n,dx in enumerate((-26,0)):
        items=pose(parts,[233],highlight=[233])+pose(parts,[234],[dx,0,0],highlight=[234])
        centre=parts[234][2][:3,3]
        view,point=panel(items,[.05,1,.35],centre+[dx*.5,0,0],5.2,518,406)
        d=ImageDraw.Draw(view)
        if dx:
            x,y=point(centre+[dx,0,0])
            arrow(d,x-32,y,-77,0)
        else:
            ring(d,point(centre),93,draw.GREEN)
        out.paste(view,(n*536+3,4))
    ImageDraw.Draw(out).line([(530,12),(530,404)],fill=(120,200,165),width=4)
    return out


def mounted(parts,lower):
    """Consistent front numbering, from the free end opposite the touch switch."""
    ids=range(233,240)
    target=parts[238][2][:3,3]+[-15,0,0]
    focus=[208,209,213,214]
    if lower:
        # All seven treads in section above the wheel, then the same position
        # as in the big picture. Include both wheels for a physical landmark.
        items=pose(parts,[75,79,121],highlight=[121,79])+pose(parts,ids,highlight=[238])
        items+=pose(parts,focus,highlight=[213,214])
        view,point=panel(items,[0,0,1],[225,-35,0],3.36,1380,632)
    else:
        items=pose(parts,ids,highlight=ids)+pose(parts,focus,highlight=focus)
        # The sensor is a direction key. It is still on the other assembly.
        view,point=panel(items,[.02,.35,1],[200,-64,0],4.24,1340,453)
        sensor=draw.straight(pose(parts,[121],highlight=[121]),[0,-.44,1],230,184)
        view.paste(sensor,(19,52))
        ImageDraw.Draw(view).line([(252,21),(252,420)],fill=(120,200,165),width=4)
    d=ImageDraw.Draw(view)
    for i in ids:
        x,y=point(parts[i][2][:3,3]+[-15,0,0])
        y=78 if lower else 60
        d.ellipse((x-30,y-30,x+30,y+30),fill=draw.GREEN if i in (234,238) else draw.DARK)
        d.text((x,y),str(240-i),font=draw.F(42),fill='white',anchor='mm')
    if lower:
        x,y=point(target)
        ring(d,(x,y),52,draw.GREEN)
        wx,wy=point(parts[79][2][:3,3])
        ring(d,(wx,wy),38,draw.GREEN)
        arrow(d,x+3,y-118,0,63)
    else:
        ring(d,point(parts[233][2][:3,3]),57,draw.GREEN)
    return view


def bridge(parts,ready):
    """Show the clip and bar at the switch end, either side of the single gap."""
    ids=[233,387]
    items=pose(parts,[75,121],highlight=[121])
    items+=pose(parts,ids,highlight=ids)
    if ready:
        items+=pose(parts,[345],[0,-65,0],highlight=[345])
    origin=np.array([292.59,-79 if ready else -49,0])
    view,point=panel(items,[0,.45,1],origin,4.35,1270,692)
    d=ImageDraw.Draw(view)
    free=parts[233][2][:3,3]
    clips=parts[387][2]@np.array([0,0,-30,1])
    ring(d,point(free),56,draw.GREEN)
    ring(d,point(clips[:3]),56,ORANGE)
    if ready:
        for p in [free,clips[:3]]:
            x,y=point(p)
            arrow(d,x,y-199,0,123)
    return view


def turn(parts):
    """The five leading links curl around the sprocket toward the feeder."""
    ids=[75,79,121,144,148,190,191,*range(363,388)]
    items=pose(parts,ids,highlight=[121,*range(363,388)])
    view,point=panel(items,[0,0,1],[25,-12,0],1.67,1380,474)
    d=ImageDraw.Draw(view)
    x,y=point([300,0,0])
    d.arc((x-134,y-134,x+134,y+134),89,246,fill=draw.GREEN,width=10)
    d.polygon([(x-21,y-131),(x-65,y-138),(x-57,y-105)],fill=draw.GREEN)
    end=parts[387][2]@np.array([0,0,-30,1])
    ring(d,point(end[:3]),31,ORANGE)
    return view


def approach(parts):
    """Keep the clips first. They must lead at the switch end of the lower run."""
    ids=[381,382]
    items=pose(parts,ids,highlight=ids)
    end=parts[382][2]@np.array([0,0,-30,1])
    view,point=panel(items,[.02,-1,.64],end[:3]+[-10,0,0],4.3,784,390)
    d=ImageDraw.Draw(view)
    x,y=point(end[:3])
    ring(d,(x,y),86,ORANGE)
    arrow(d,x-94,y,-141,0)
    return view


def joined(parts, lower):
    """A full counting view after joining the repeated sections."""
    start,count,chunk=(363,20,5) if lower else (346,12,4)
    ids=range(start,start+count)
    eye=[0,.85 if lower else -.85,1]
    a=parts[start][2][:3,3]
    pitch=parts[start+1][2][:3,3]-a
    centre=a+pitch*count/2
    view,point=panel(pose(parts,ids,highlight=ids),eye,centre,1280/(30*count),1360,390)
    d=ImageDraw.Draw(view)
    for i in range(0,count,chunk):
        x=point(a+(i+chunk*.5)*pitch)[0]
        w=1280*chunk/count/2-7
        d.line([(x-w,314),(x-w,330),(x+w,330),(x+w,314)],fill=draw.GREEN,width=5)
        d.text((x,355),str(chunk),font=draw.F(42),fill=draw.DARK,anchor='mm')
    return view


def underpass(parts):
    """Sight along both tie axles while the strip is still below the teeth."""
    from fitting import around
    ties = [190,191]
    items = pose(parts,ties,highlight=ties)
    for i in range(376,380):
        m=around(i,0)
        m[1,3]+=16
        items.append((*parts[i][:2],m,True))
    # The two black axle ends are distinct from this direction.
    view,point=panel(items,[1,0,0],[0,93,-6],4.9,860,386)
    d=ImageDraw.Draw(view)
    for i in ties:
        x,y=point(parts[i][2][:3,3])
        ring(d,(x,y),48,ORANGE)
    return view


def wrap(parts, number):
    """Engage the straight run, then roll five pitches to the top of the wheel."""
    from fitting import around
    out=Image.new('RGB',(1500,1220),'white')
    d=ImageDraw.Draw(out)
    d.text((36,22),str(number),font=draw.F(84),fill=draw.DARK)
    for n,degrees in enumerate((0,180)):
        items=pose(parts,[75,79,121,190,191],highlight=[121])
        for i in range(363,388):
            m=around(i,degrees)
            if n==0:
                m[1,3]+=16
            items.append((*parts[i][:2],m,True))
        view,point=panel(items,[0,0,1],[285,-9,0],2.66,672,560)
        ink=ImageDraw.Draw(view)
        ring(ink,point((m@np.array([0.,0.,-30.,1.]))[:3]),42,ORANGE)
        x,y=point([300,0,0])
        if n:
            ink.arc((x-226,y-226,x+226,y+226),88,229,fill=draw.GREEN,width=11)
            ink.polygon([(x-112,y-197),(x-159,y-190),(x-139,y-158)],fill=draw.GREEN)
        else:
            for px in [x+123,x+299]:
                arrow(ink,px,553,0,-69)
        out.paste(view,(51+n*726,111))
    d.line([(750,111),(750,679)],fill=(120,200,165),width=4)
    out.paste(turn(parts),(60,714))
    d.rounded_rectangle((55,709,1445,1193),14,outline=(120,200,165),width=4)
    return out


def last_gap(parts):
    """After the four-link turn only one space remains, at the upper teeth."""
    ids=[144,356,357,*range(359,365)]
    items=pose(parts,ids,highlight=range(359,363))
    view,point=panel(items,[0,.14,1],[-290,0,0],3.1,692,432)
    d=ImageDraw.Draw(view)
    ring(d,point(parts[359][2][:3,3]),34,ORANGE)
    end=parts[357][2]@np.array([0,0,-30,1])
    ring(d,point(end[:3]),34,draw.GREEN)
    return view
