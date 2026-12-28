"""Sized side sections, seating comparisons and end-of-build checks from the same CAD."""
import numpy as np
from PIL import Image, ImageDraw

import draw
from assembly import placed, lib


def cut(triangles, colours, centre, eye):
    """Keep the half beyond the shaft axis. Split triangles crossing the cut plane."""
    depth = (triangles-centre) @ eye
    keep = (depth <= 0).all(axis=1)
    cross = np.flatnonzero((depth <= 0).any(axis=1) & ~keep)
    mesh, shades = [], []
    for index in cross:
        tri = triangles[index]
        d = depth[index]
        section = []
        for j in range(3):
            if (d[j-1] <= 0) != (d[j] <= 0):
                section.append(tri[j-1]+(tri[j]-tri[j-1])*d[j-1]/(d[j-1]-d[j]))
            if d[j] <= 0:
                section.append(tri[j])
        for k in range(2, len(section)):
            mesh.append([section[0],section[k-1],section[k]])
            shades.append(colours[index])
    if not mesh:
        return triangles[keep], colours[keep]
    return np.concatenate([triangles[keep], mesh]), np.r_[colours[keep], shades]


# The rails beside each roller or the sleeve on its axle, and the pieces that arrive in that step.
ROLLERS = {'drive-rollers-seat': ([64], [78,79,80]), 'motor-side-close': ([64,81], [81]),
           'return-rollers-seat': ([133], [147,148,149]), 'return-side-close': ([133,150], [150])}
SLEEVES = {'rocker-sleeve': ([232], [232])}


def axle_tips(parts, cuts, half, centre, unit, up, point, ink, size=(10,6,10), expected=7.8):
    """Outline the cut pieces and measure how much of the axle stands outside each one."""
    # Half the thickness along the axle, then the inner and outer edge of the cut wall.
    width, inner, outer = size
    for i in cuts:
        middle = (parts[i][2][:3,3]-centre) @ unit
        for v in (-1,1):
            a = point(centre+(middle-width)*unit+v*inner*up)
            b = point(centre+(middle+width)*unit+v*outer*up)
            ink.rectangle((min(a[0],b[0]),min(a[1],b[1]),max(a[0],b[0]),max(a[1],b[1])),
                          outline=draw.DARK,width=3)
        # A centred sleeve leaves the same length on both sides.
        for side in ((-1,1) if abs(middle) < .01 else (np.sign(middle),)):
            face, tip = middle+side*width, side*half
            if abs(abs(tip-face)*.4-expected) > .01:
                raise ValueError(('Axle beyond the cut piece',i,face,tip))
            a, b = point(centre+face*unit-17*up), point(centre+tip*unit-17*up)
            ink.line([a,b],fill=draw.DARK,width=3)
            for x,y in (a,b):
                ink.line((x,y-10,x,y+10),fill=draw.DARK,width=3)
            ink.text(((a[0]+b[0])/2,a[1]+14),f'{expected:.0f} mm',anchor='mt',font=draw.F(26),fill=draw.DARK)


def section(parts, spec, key):
    first, bodies, shafts = spec
    if key == 'retainer':
        return retainer_section(parts, first, bodies, shafts)
    axis = []
    for i in [first,*shafts]:
        p, _, t = parts[i]
        axis.extend(placed(np.array(lib.pin_axis(p+'.dat')), t))
    unit = axis[1]-axis[0]
    unit /= np.linalg.norm(unit)
    x = np.array(axis) @ unit
    centre = axis[0] + ((x.min()+x.max())/2-x[0])*unit
    eye = np.array([0.,0.,1.]) if abs(unit[0]) > .99 else np.array([1.,0.,0.])
    if key in ('front-post-inner','back-post-inner'):
        # See the three round bores behind the short centred axle.
        eye = np.array([0.,0.,1.])
    if abs(unit @ eye) > .0001 or max(np.linalg.norm(np.cross(axis-centre,unit),axis=1)) > .002:
        raise ValueError(f'Off-axis section at {key}')
    up = np.cross(eye,unit)
    if up[1] > 0:
        up *= -1
    items = []
    for i in bodies:
        name, colour, matrix = parts[i]
        t, k = draw.coloured(name+'.dat')
        name = f'section-{key}-{i}'
        mesh = cut(placed(t,matrix), k, centre, eye)
        if not len(mesh[0]):
            continue
        draw.TUBE[name+'.dat'] = mesh
        items.append((name,colour,np.eye(4),i in {**ROLLERS,**SLEEVES}.get(key,([],[]))[1]))
    items.extend([(*parts[i],True) for i in [first,*shafts]])
    w, h = 610, 255
    s = min((w-30)/(x.max()-x.min()+18), (h-22)/54)
    cx, cy, _ = draw.camera(eye, up) @ centre
    image, _ = draw.raster(items, eye, w, h, (cx-w/2/s, cy-h/2/s, s), 2, up)
    image = Image.fromarray(image.astype(np.uint8))
    if key in ROLLERS or key in SLEEVES:
        rows = draw.camera(eye, up)[:2]
        def point(v):
            return tuple((rows @ v-[cx,cy])*s+[w/2,h/2])
        cuts = (ROLLERS.get(key) or SLEEVES[key])[0]
        sizes = {} if key in ROLLERS else dict(size=(20,6,10), expected=27.8)
        axle_tips(parts, cuts, (x.max()-x.min())/2, centre, unit, up/np.linalg.norm(up), point, ImageDraw.Draw(image), **sizes)
    return image


def place(image, pic):
    busy = (np.asarray(image)[:,:,:3] < 248).any(axis=2)
    if draw.inset(image, pic, busy):
        return image
    out = Image.new('RGB', (image.width,image.height+pic.height+22),'white')
    out.paste(image)
    x = (image.width-pic.width)//2
    out.paste(pic,(x,image.height+5))
    ImageDraw.Draw(out).rounded_rectangle((x-4,image.height+1,x+pic.width+4,out.height-13),
                                         15,outline=(120,200,165),width=4)
    return out


def pose(parts, ids, translation=None, highlight=()):
    items = []
    for i in ids:
        p, c, m = parts[i]
        if translation is not None:
            m = m.copy()
            m[:3,3] += translation
        items.append((p,c,m,i in highlight))
    return items


def zero_check(parts, num, locate=False):
    """First show where the foot attaches, then measure from the exposed axle end."""
    from manual import limit_pose, home_pose, approach_phase, ruler_travel
    from treads import panel, ring, arrow, ORANGE

    flat = [(p,c,m[:3,3],m[:3,:3].ravel()) for i,(p,c,m) in sorted(parts.items())]

    def full(rows):
        result = []
        for p,c,centre,rotation in rows:
            m = np.eye(4)
            m[:3,3],m[:3,:3] = centre,np.reshape(rotation,(3,3))
            result.append((p,c,m,True))
        return result

    im = Image.new('RGB', (1500,1200),'white')
    d = ImageDraw.Draw(im)
    d.text((36,22),str(num),font=draw.F(84),fill=draw.DARK)
    eye = [0,0,1]
    if locate:
        links = range(233,240)
        items = pose(parts,[75,79,121,*links,208,213],highlight=[121,208,234])
        tile,xy = panel(items,eye,[222,-39,0],3.32,1410,455)
        ink = ImageDraw.Draw(tile)
        for i in links:
            x,_ = xy(parts[i][2][:3,3] + [-15,0,0])
            ink.ellipse((x-30,21,x+30,81),fill=draw.GREEN if i==234 else draw.DARK)
            ink.text((x,51),str(240-i),font=draw.F(42),fill='white',anchor='mm')
        ring(ink,xy(parts[234][2][:3,3]),33,draw.GREEN)
        dx,dy = 0,0
        base = pose(parts,range(33,388),highlight=[73,250,255,256])
    else:
        tile,xy = panel(full(home_pose(flat)),eye,[337,-78,0],5.2,1410,455)
        ink = ImageDraw.Draw(tile)
        x,t = xy([320,-100,-60])
        ring(ink,(x,t),56,draw.GREEN)
        arrow(ink,x+243,t,-168,0)
        dx = ruler_travel(parts[73][2][0,3],parts[256][2][0,3])
        _,dy = approach_phase(flat,dx)
        # Keep the neighbouring supports and the frame in front of the belt.
        # The housing is out of the crop. Its moving plunger is shown above.
        base = pose(parts,[i for i in range(33,192) if i not in (75,121)],highlight=[73])
        tray = [i for i in range(192,345) if i not in (208,213,*range(233,240))]
        base += pose(parts,tray,[dx,dy,0],highlight=[250,255,256])
        base += full(limit_pose(flat))
    im.paste(tile,(45,130))
    # Look squarely at the front foot. Its inner open hole shares the X
    # coordinate of the attachment for link 6. Measure horizontally only.
    tile,xy = panel(base,eye,[270,-21,0],4.85,1410,455)
    ink = ImageDraw.Draw(tile)
    axle = xy(parts[73][2][:3,3])
    hole = xy(parts[256][2][:3,3]+[dx,dy,0])
    for x,t in (axle,hole):
        ring(ink,(x,t),44,ORANGE)
        ink.ellipse((x-9,t-9,x+9,t+9),fill=ORANGE,outline='white',width=2)
        if not locate:
            for c,w in (('white',9),(ORANGE,5)):
                ink.line([(x,t+8),(x,394)],fill=c,width=w)
    if not locate:
        left,right = axle[0],hole[0]
        ink.rounded_rectangle((left-65,368,right+324,448),12,fill='white',outline=draw.DARK,width=3)
        for mm in range(11):
            x = left+(right-left)*mm/10
            ink.line((x,369,x,369+(38 if mm%5==0 else 18)),fill=draw.DARK,width=3)
        ink.text((left,426),'0',anchor='mm',font=draw.F(33),fill=draw.DARK)
        ink.text((right+20,408),'10 mm',anchor='lm',font=draw.F(55),fill=ORANGE)
    im.paste(tile,(45,700))
    for y in (130,700):
        d.rounded_rectangle((42,y-2,1457,y+461),14,outline=(120,200,165),width=4)
    return im


def bins(parts, num, angles):
    """Locations from the manual click, which lies between first contact and the limit."""
    im = Image.new('RGB',(1500,1200),'white')
    d = ImageDraw.Draw(im)
    d.text((36,22),str(num),font=draw.F(84),fill=draw.DARK)
    centre = (170,-154,0)
    eye = [0,-.28,1]
    cam = draw.camera(eye)
    cx,cy,_ = cam @ centre
    scale = 1.48
    # Draw the entire left-to-right working span. Ghost the fixed structure.
    base = pose(parts,range(33,192),highlight=[121,117])
    from manual import approach_phase
    # Show only the moving carriage and supports in this distance diagram.
    # A stationary belt would show the mounts at the wrong position.
    x0 = parts[121][2][0,3]-80
    dx = x0-parts[244][2][0,3]-10
    flat = [(p,c,m[:3,3],m[:3,:3].ravel()) for i,(p,c,m) in sorted(parts.items())]
    phase,dy = approach_phase(flat,dx)
    tray = [i for i in range(192,345) if i not in range(233,240)]
    base += pose(parts,tray,[dx,dy,0],highlight=list(range(276,345)))
    pts, _ = draw.raster(base,eye,1460,750,(-730/scale,cy-375/scale,scale),2)
    im.paste(Image.fromarray(pts.astype(np.uint8)),(20,120))
    x0 = 750-(parts[192][2][0,3]+dx)*scale
    d.line([(x0,755),(x0,1090)],fill=draw.DARK,width=4)
    d.text((x0-30,925),'D   0°' if angles else '0 mm',anchor='rm',font=draw.F(41),fill=draw.DARK)
    y = 897
    x1 = x0+150*2.5*scale+90
    a,b = (x1,x0) if angles else (x0,x1)
    direction = np.sign(b-a)
    d.line([(a,y),(b,y)],fill=draw.GREEN,width=8)
    d.polygon([(b,y),(b-direction*35,y-14),(b-direction*35,y+14)],fill=draw.GREEN)
    for colour,mm in zip((1,2,14,4),(6,54,102,150),strict=True):
        x = x0+mm*2.5*scale
        tint = '#'+draw.PAL[colour]
        d.line([(x,919),(x,964)],fill=tint,width=6)
        d.polygon([(x-84,965),(x-65,1070),(x+65,1070),(x+84,965)],fill=tint)
        d.ellipse((x-84,945,x+84,985),fill='white',outline=tint,width=7)
        d.text((x,1116),f'D {mm*3}°' if angles else f'{mm} mm',anchor='mm',
               font=draw.F(35),fill=draw.DARK)
    return im


def sample(file, parts, num, spec, old):
    scan = spec['id']=='scan'
    motor = parts[192][2]
    T = np.eye(4)
    if scan:
        # The sample already lies on a solid face, with the pin holes horizontal.
        centre = [-120,-226,-286]
        dest = [-120,-175,-286]
    else:
        T[:3,:3] = motor[:3,:3]
        centre = placed(np.array([[0.,215,170]]),motor)[0]
        dest = placed(np.array([[0.,90,170]]),motor)[0]
    T[:3,3] = centre-T[:3,:3] @ np.array([-120,101,200])
    new = [(p,c,T @ m,np.zeros(3)) for p,c,m in [parts[i] for i in range(25,29)]]
    return draw.step(file,num,old,new,spec['eye'],boxparts=[],arrows=[(centre,dest)])


def cam_turn(parts,ids):
    """Before coupling, the face of the arm is clear. Look along its shaft."""
    im=Image.new('RGB',(1390,526),'white')
    d=ImageDraw.Draw(im)
    world=np.linalg.inv(parts[192][2])
    for n,degree in enumerate([0,90,180]):
        angle=np.radians(degree)
        c,s=np.cos(angle),np.sin(angle)
        rotation=np.array([[c,-s,0,0],[s,c,0,0],[0,0,1,0],[0,0,0,1]])
        items=[]
        for i in ids:
            p,k,m=parts[i]
            m=world@m
            if i in (199,200,201):
                m=rotation@m
            items.append((p,k,m,i in (200,203,204)))
        x=6+n*470
        eye,up=[.19,.40,-1],[0,1,0]
        im.paste(draw.straight(items,eye,430,350,up=up),(x,64))
        d.rounded_rectangle((x,62,x+430,417),18,outline=(120,200,165),width=4)
        d.text((x+215,459),str(degree)+'°',anchor='mm',fill=draw.DARK,font=draw.F(42))
    for x,y,z in [(215,29,1160),(1160,506,215)]:
        d.line([(x,y),(z,y)],fill=draw.GREEN,width=8)
        k=np.sign(z-x)
        d.polygon([(z,y),(z-k*36,y-16),(z-k*36,y+16)],fill=draw.GREEN)
    return im


def ready(parts,num,index):
    """Empty carriage returning to the switch, with the same two limits as at indexing."""
    out=Image.new('RGB',(1500,1370),'white')
    d=ImageDraw.Draw(out)
    d.text((36,22),str(num),font=draw.F(84),fill=draw.DARK)
    fixed=pose(parts,range(33,192),highlight=[121])
    feeder=[i for i in range(192,345) if i not in range(233,240)]
    items=fixed+pose(parts,feeder,[-130,0,0],highlight=list(range(276,345)))
    # This is a travel diagram. Omit the belt instead of showing a false phase.
    eye=[0,-.25,1]
    scale=1.49
    cx,cy,_=draw.camera(eye)@[0,-148,0]
    picture,_=draw.raster(items,eye,1480,800,(cx-740/scale,cy-400/scale,scale),2)
    out.paste(Image.fromarray(picture),(10,119))
    d.line([(534,269),(283,269)],fill=draw.GREEN,width=14)
    d.polygon([(245,269),(299,244),(299,294)],fill=draw.GREEN)
    inset=zero_check(parts,num)
    for i,y in enumerate((120,690)):
        tile=inset.crop((35,y,1465,y+480)).resize((719,241),Image.Resampling.LANCZOS)
        out.paste(tile,(23+735*i,954))
    d.text((375,1262),str(index),anchor='mm',font=draw.F(50),fill=draw.GREEN)
    d.text((1110,1262),'10 mm',anchor='mm',font=draw.F(50),fill='#c64812')
    return out


def held_sample(parts):
    """Show the yellow piece across the entrance, then lift it out again."""
    from treads import arrow
    local=np.linalg.inv(parts[192][2])
    ids=range(276,345)
    items=[(p,c,local@m,False) for p,c,m,_ in pose(parts,ids)]
    hand=np.eye(4)
    hand[:3,3]=[120,90-101,170-200]
    for i in range(25,29):
        part,col,m=parts[i]
        items.append((part,col,hand@m,True))
    # The sample still clears the top of the guide. The arrow points out.
    eye=[-.19,.53,-1]
    up=[0.,1.,0.]
    centre=np.array([0.,100.,163.])
    x,y,_=draw.camera(eye,up)@centre
    pix,_=draw.raster(items,eye,800,540,(x-125,y-84,3.2),2,up)
    view=Image.fromarray(pix)
    d=ImageDraw.Draw(view)
    arrow(d,405,177,0,-138)
    return view


def compare_pin(parts):
    """Round end out, key in the black elbow. Reversed pin shown beside it."""
    p,c,t = parts[114]
    flip = t.copy()
    flip[:3,:3] = t[:3,:3] @ np.diag([-1,1,-1])
    out = Image.new('RGB',(620,240),'white')
    for n,m in enumerate((t,flip)):
        moved = m.copy()
        moved[0,3] -= 32
        panel = draw.straight([(*parts[112],False),(p,c,moved,True)],[-.68,-.6,1],303,224)
        draw.tick(panel,n==0,(6,6))
        out.paste(panel,(n*310+4,6))
    return out


def battery(file,num,parts,spec):
    """Explode the two actual children of the rechargeable EV3 shortcut."""
    p,c,t = parts[45]
    from connections import reference
    items = []
    for line in lib.text(p+'.dat').splitlines():
        if line.startswith('1 '):
            fields = line.split()
            name, matrix = reference(fields)
            items.append((name[:-4],c if fields[1]=='16' else int(fields[1]),t @ matrix))
    body,pack = items
    # First engage the fixed pair of tabs on the -X edge. Swing
    # the opposite, sprung edge home. Positive local Y is out of the bay.
    case = np.eye(4)
    seat = np.linalg.inv(t)@pack[2]
    theta = np.radians(34)
    swing = np.eye(4)
    swing[:2,:2] = [[np.cos(theta),-np.sin(theta)],[np.sin(theta),np.cos(theta)]]
    pivot = np.array([-82.,-15.,0.])
    swing[:3,3] = pivot-swing[:3,:3]@pivot
    offset = np.array([0.,98.,0.])
    arrows=[]
    for z in (-56,56):
        end = pivot+seat[:3,3]+[0,0,z]
        arrows.append((end+offset,end))
    # Both are new in this step, so both have their full colour.
    draw.step(file,num,[],[(*body[:2],case,np.zeros(3)),(*pack[:2],seat@swing,offset)],
              [.12,.85,1],up=(0,1,0),arrows=arrows,boxparts=[body[:2],pack[:2]])
    inset = Image.new('RGB',(1100,395),'white')
    for i,q in enumerate([swing,np.eye(4)]):
        items=[(*body[:2],case,True),(*pack[:2],seat@q,True)]
        inset.paste(draw.straight(items,[0,.08,1],518,390,up=(0,1,0)),(i*582,2))
    ink=ImageDraw.Draw(inset)
    ink.text((550,198),'→',fill=draw.GREEN,font=draw.F(62),anchor='mm')
    ink.arc((259,-140,490,250),344,419,fill=draw.GREEN,width=9)
    ink.polygon([(416,233),(428,193),(454,212)],fill=draw.GREEN)
    with Image.open(file) as image:
        out=place(image.convert('RGB'),inset)
    out.save(file)


def mount_sockets(base, ids, spec, parts):
    """Include built-in corner pegs and link clips absent from the generic joint list."""
    targets = {
        'drive-rollers-outer': [(74,None)],
        'drive-rollers-inner': [(78,None)],
        'return-rollers-outer': [(143,None)],
        'return-rollers-inner': [(147,None)],
        'link-222': [(208,1)],
        'link-229': [(213,1)],
        'front-post-seat': [(259,2),(259,3)],
        'back-post-seat': [(272,2),(272,3)],
        'belt-mounts': [(i,j) for i in (234,238) for j in (0,1)],
    }.get(spec['id'])
    # A slotted axle end is not a receiving socket. The 32054 takes
    # the axle in its open end. Its other end is a split pin.
    if spec['id'] in ('red-sockets', 'spacers', 'rocker-shaft'):
        def entrances(rows, shift):
            return [mark for mark in base(rows,shift) if mark[2].part=='32054']
        return entrances
    if not targets:
        return base

    def marks(rows, shift):
        result = base(rows,shift)
        for target,k in targets:
            name,c,m = parts[target]
            # 3648b builds its + profile from eight copies of s/3648s02.dat.
            # The cylinder detector only reports the four peripheral holes.
            if k is None and name=='3648b':
                local = [[0,0,-9.625],[0,0,9.625]]
            else:
                local = lib.holes(name+'.dat')[k]
            ends = placed(np.array(local),m)
            index = ids.index(target)
            a,b = ends+shift[index]
            unit = (b-a)/np.linalg.norm(b-a)
            arm = tuple(m[:3,0]) if k is None else draw.socket_marks.cross_arm(lib,rows[index],ends)
            key = draw.socket_marks.Socket(index,name,tuple(((a+b)/2).round(3).tolist()),arm)
            if not any(q==key for _,_,q in result):
                result.extend(((a,-unit,key),(b,unit,key)))
        return result
    return marks


def retainer_section(parts, first, bodies, shafts):
    """Cut the full row of sockets. The table keeps the two loose axles level."""
    elbow, = bodies
    frame = np.linalg.inv(parts[elbow][2])
    p,c,_ = parts[elbow]
    eye, up = np.array([1.,0,0]), [0,-1,0]
    tri,k = draw.coloured(p+'.dat')
    draw.TUBE['retainer-section.dat'] = cut(tri,k,np.zeros(3),eye)
    items = [('retainer-section',c,np.eye(4),True)]
    for i in [first,*shafts]:
        p,c,m = parts[i]
        items.append((p,c,frame@m,True))
    # The tabletop is tangent to the outer face of the elbow at local Y = 10.
    pic,_ = draw.raster(items,eye,684,440,(-27,-57,6),2,up)
    view = Image.fromarray(pic)
    ink = ImageDraw.Draw(view)
    ink.rectangle((14,402,670,426),fill='#e4ebee')
    ink.line((14,402,670,402), fill=draw.DARK,width=4)
    # Fingertips steady the edges while the axles stand in their holes.
    for x, sign in [(109,-1),(575,1)]:
        ink.rounded_rectangle((x-83*(sign<0),179,x+83*(sign>0),396),
                              radius=40,fill='#fae1c9',outline='#935f40',width=3)
        middle = x+sign*41
        ink.rounded_rectangle((middle-24,297,middle+24,357),radius=17,
                              fill='#ffeede', outline='#af7f5e',width=2)
    return view
