"""Seated details for occluded parts and the changes of direction in the instructions."""
import numpy as np
from PIL import Image, ImageDraw

import draw
from details import cut, pose, place, cam_turn, held_sample
from flat_cable import surface
import wiring

# These pictures show a small area of the partly built feeder.
CONTEXT = {'front-post-seat','back-post-seat','chute-seat','five-shaft','outlet-shaft',
           'outlet-shaft-seat','lower-close','slider','triangles','triangles-seat',
           'top-triangles','top-triangles-seat','hinges','seat-hinges'}


# Ends of the newest lead that click in at each wiring step. The EV3 end is 0.
PLUGGED = {'socket-one': [0], 'socket-three': [0], 'colour-wire': [1], 'touch-wire': [1],
           'drive-wire': [0,1], 'feeder-wire': [0,1]}


def context(parts, frames, num):
    f = frames[num-1]
    key = f.step['id']
    # For a loose assembly, show the supported motor next to the new build.
    prev = {'outlet-shaft':'five-shaft', 'triangles':'slider',
            'top-triangles':'triangles-seat'}.get(key)
    step = next(x for x in frames if x.step['id']==prev) if prev else f
    ids = step.assembled
    highlight = step.step['refs'] + step.step.get('join',[])
    eye = [.8,-.62,.95] if key not in ('back-post-seat','lower-close') else [-.8,-.62,.95]
    if key=='front-post-seat':
        eye=[1,-.4,1]
    return draw.straight(pose(parts,ids,highlight=highlight),eye,520,414)


def orientation(parts,spec):
    """One pitch remains exposed on both sides. Show the leading end against the support."""
    pins = [i for i in spec['refs'] if parts[i][0] in ('6558','32556')]
    body = spec['refs'][0]
    pin = pins[0]
    p,c,m = parts[pin]
    v = next(np.array(v,float) for group,v in spec['pull'] if pin in group)
    if v @ m[:3,0] >= 0:
        raise ValueError(('Short end leading',pin))
    out = Image.new('RGB',(680,250),'white')
    eye = [1,-.55,.35] if abs(v[2])>0 else [.28,-.5,1]
    for k in (0,1):
        moved=m.copy()
        if k:
            moved[:3,:3]=m[:3,:3]@np.diag([-1,1,-1])
        moved[:3,3]-=m[:3,0]*52
        view=draw.straight([(*parts[body],False),(p,c,moved,True)],eye,334,240)
        draw.tick(view,k==0,(4,3))
        out.paste(view,(k*340+3,5))
    return out


def post_ends(parts, spec):
    """Both round ends point sideways from the three-hole block. Beside it, both turned a
    quarter and one turned around on the shaft."""
    from assembly import rotation
    ends=spec['refs']
    block,shaft=(259,260) if spec['id']=='front-post-ends' else (272,273)
    centre=parts[shaft][2][:3,3]
    # The round ends and the three-hole row lie along local Y of their parts.
    # Turn the ends away from the row for the first wrong view.
    row=parts[block][2][:3,1]
    quarter=next(a for a in (90,-90) if
                 np.allclose(rotation(a,'y',centre)[:3,:3]@parts[ends[0]][2][:3,1],-row,atol=.001))
    out=Image.new('RGB',(350,820),'white')
    for k,turns in enumerate([(0,0),(quarter,quarter),(0,180)]):
        items=pose(parts,[block,shaft],highlight=[])
        for i,turn in zip(ends,turns):
            name,colour,mat=parts[i]
            items.append((name,colour,rotation(turn,'y',centre)@mat,True))
        # Look down at an angle. The right build makes a corner with the block.
        view=draw.straight(items,[spec['eye'][0]*.34,-.8,.72],270,262)
        draw.tick(view,k==0,(3,3))
        out.paste(view,(40,k*274+4))
    return out


def contact(parts, frame):
    """Cut through the bridge just before its white beam meets the pins and axles.

    The red pins already hold the grey beam. The four black tips and both
    axle tips then arrive together, so all six enter in one movement.
    """
    gap=22
    front=parts[173][2][2,3]-10+gap
    tip={}
    for i in (65,66,134,135,77,146,169,172):
        p,_,m=parts[i]
        ends=np.array(draw.g.lib.pin_axis(p+'.dat'))@m[:3,:3].T+m[:3,3]
        tip[i]=ends[:,2].max()
    six=[tip[i] for i in (65,66,134,135,77,146)]
    if max(six)-min(six)>1 or front-max(six)<1 or min(tip[169],tip[172])-(parts[174][2][2,3]-10+gap)<8:
        raise ValueError(('Check the first contact',tip,front))
    eye=np.array([0.,-1.,0.])
    up=[0.,0.,-1.]
    items=[]
    moving=(173,174,175,176)
    for i in (65,66,134,135,77,146,167,169,170,172,64,133,*moving):
        p,c,m=parts[i]
        if i in moving:
            m=m.copy()
            m[2,3]+=gap
        if i in (64,133,173,174):
            tri,colour=draw.coloured(p+'.dat')
            name=f'bridge-contact-{i}'
            draw.TUBE[name+'.dat']=cut(tri@m[:3,:3].T+m[:3,3],colour,np.zeros(3),eye)
            items.append((name,c,np.eye(4),i in moving))
        else:
            items.append((p,c,m,i in moving or i in (65,66,134,135,77,146,169,172)))
    w,h,scale=1080,372,3.2
    centre=np.array([0.,0.,62.])
    cam=draw.camera(eye,up)
    x,y,_=cam@centre
    box=(x-w/2/scale,y-h/2/scale,scale)
    pix,_=draw.raster(items,eye,w,h,box,2,up)
    view=Image.fromarray(pix)
    ink=ImageDraw.Draw(view)
    def spot(at):
        u,v,_=cam@np.array(at,float)
        return (u-box[0])*scale,(v-box[1])*scale
    # Numbers match the lines of the instructions.
    for number,at in (('2',(0,0,32)),('3',(120,0,104)),('3',(-120,0,104))):
        u,v=spot(at)
        ink.ellipse((u-27,v-27,u+27,v+27),fill=draw.GREEN)
        ink.text((u,v),number,anchor='mm',font=draw.F(40),fill='white')
    return view




def detail(parts, ids, eye, centre, width, scale, keep):
    cam=draw.camera(eye)
    cx,cy,_=cam@centre
    items=pose(parts,ids,highlight=keep)
    pix,_=draw.raster(items,eye,width,342,(cx-width/2/scale,cy-171/scale,scale),2)
    return Image.fromarray(pix.astype('uint8'))


def ribbon(name, lead, end=None, pull=0, reach=None):
    """Give the shared renderer a flat lead with its keyed plugs, in place of a round tube.

    A close-up keeps one plug, drawn back along its socket, and the first stretch of cable.
    """
    rings, plugs = lead.rings, lead.plugs
    if end is not None:
        out = pull*plugs[end][:3,2]
        rings = (rings[:reach] if end==0 else rings[-reach:]) + out
        plugs = [draw.g.shift(*out) @ plugs[end]]
    # Narrow facets keep the shading even where the ribbon turns.
    after = np.roll(rings,-1,axis=1)
    fine = np.stack([rings+(after-rings)*i/4 for i in range(4)],axis=2).reshape(len(rings),-1,3)
    wire = surface(fine)
    shell,inks = draw.coloured(wiring.PLUG)
    # Clear housings, with the short cable stub in the colour of the lead.
    inks = np.select([inks==16,inks==0],[47,16],inks)
    # The renderer remembers a mesh by its name, so give each one its own.
    name = f'{name}-{len(draw.TUBE)}'
    draw.TUBE[name+'.dat'] = (np.concatenate([wire,*(draw.g.placed(shell,m) for m in plugs)]),
                              np.concatenate([np.full(len(wire),16),*[inks]*len(plugs)]))
    return name


def connector(parts, plan, name, end, view, unplug=False):
    """The keyed plug in front of its socket and clicked in, seen from the side of its latch.

    To unplug a lead, the two views and the arrow are the other way round.
    """
    from treads import arrow
    spec = plan['routes'][name]
    lead = wiring.Lead(spec)
    axes,seat = lead.plugs[end][:3,:3],lead.plugs[end][:3,3]
    out = axes[:,2]
    host = spec['device'] if end else wiring.BRICK
    # Look from the same side as the main picture.
    side = 1 if axes[:,0] @ view > 0 else -1
    eye = axes @ [1.15*side,1.05,1.]
    camera = draw.camera(eye)
    w,h,scale = 400,340,4
    card = Image.new('RGB',(2*w,h),'white')
    for k,pull in enumerate((0,60) if unplug else (60,0)):
        corner = (camera @ (seat+out*(8+.45*pull)))[:2]-np.array([w,h])/(2*scale)
        # Follow the cable until it has left the picture, so that no cut end shows.
        rings = lead.rings if end==0 else lead.rings[::-1]
        seen = ((rings+out*pull) @ camera.T)[...,:2]-corner
        inside = ((seen>-4)&(seen<np.array([w,h])/scale+4)).all(-1).any(-1)
        reach = len(rings) if inside.all() else int(np.argmin(inside))+2
        items = pose(parts,[host])
        items.append((ribbon('plug',lead,end,pull,reach),spec['colour'],np.eye(4),True))
        pix,_ = draw.raster(items,eye,w,h,(*corner,scale),2)
        panel = Image.fromarray(pix.astype('uint8'))
        if pull:
            # From just before the nose of the plug into the middle of its socket.
            start,stop = [((camera @ (seat+out*z))[:2]-corner)*scale for z in ((1,pull-29) if unplug else (pull-29,1))]
            arrow(ImageDraw.Draw(panel),*start,*(stop-start))
        card.paste(panel,(k*w,0))
    ink = ImageDraw.Draw(card)
    ink.line((w,14,w,h-14),fill=(193,215,209),width=3)
    if end==0:
        ink.rounded_rectangle((10,10,72,72),12,fill='#'+draw.PAL[spec['colour']])
        ink.text((41,41),spec['port'],font=draw.F(44),fill='white',anchor='mm')
    return card


def connectors(parts, plan, spec):
    """A card for each end of the newest lead that is plugged in at this step."""
    name = 'touch' if spec['id']=='touch-wire' else spec['routes'][-1]
    return [connector(parts,plan,name,end,spec['eye']) for end in PLUGGED[spec['id']]]


def arrange(image, cards, strip=0):
    """Put equally large plug cards under the picture, or beside it if the page stays larger on a phone.

    A strip of this height still follows underneath.
    """
    image = image.convert('RGB')
    busy = (np.asarray(image)<248).any(axis=2)
    head,gap = 140,30
    rows,cols = (np.flatnonzero(busy[head:].any(axis=k)) for k in (1,0))
    view = image.crop((cols[0],head+rows[0],cols[-1]+1,head+rows[-1]+1))
    w,h = view.size
    row = sum(c.width+gap for c in cards)-gap,max(c.height for c in cards)
    column = max(c.width for c in cards),sum(c.height+gap for c in cards)-gap
    under = max(w,row[0]),head+h+gap+row[1]
    beside = w+gap+column[0],max(head+h,column[1])
    # The drawing area of the reader is half as wide again as it is high.
    aside = max(beside[0]/1.5,beside[1]+strip)<max(under[0]/1.5,under[1]+strip)
    size = beside if aside else under
    page = Image.new('RGB',(size[0]+40,size[1]+40),'white')
    page.paste(image.crop((0,0,image.width,head)),(0,0))
    page.paste(view,(20 if aside else 20+(size[0]-w)//2,20+head))
    ink = ImageDraw.Draw(page)
    x,y = (20+w+gap,20+(size[1]-column[1])//2) if aside else (20+(size[0]-row[0])//2,20+head+h+gap)
    for card in cards:
        left,top = (x+(column[0]-card.width)//2,y) if aside else (x,y+(row[1]-card.height)//2)
        page.paste(card,(left,top))
        ink.rounded_rectangle((left-4,top-4,left+card.width+4,top+card.height+4),14,
                              outline=(120,200,165),width=4)
        x,y = (x,y+card.height+gap) if aside else (x+card.width+gap,y)
    return page


def wires(parts, plan, key):
    if key=='tilt':
        # Side view through input 1, looking at the latch and the first bend of the lead.
        eye = [1.,0.,0.]
        centre = np.array([57.,36.,-97.])
        cx,cy,_=draw.camera(eye)@centre
        # Open the EV3 beside the socket to show the whole plug.
        p,c,m=parts[45]
        tri,colour=draw.coloured(p+'.dat')
        draw.TUBE['open-input.dat']=cut(tri@m[:3,:3].T+m[:3,3],colour,centre+[12.6,0,0],np.array(eye))
        items=pose(parts,[44],highlight=[44])+[('open-input',c,np.eye(4),False)]
        lead=plan['routes']['one']
        items.append((ribbon('first-bend',wiring.Lead(lead)),lead['colour'],np.eye(4),True))
        pic,_=draw.raster(items,eye,970,540,(cx-54,cy-38,9),2)
        return Image.fromarray(pic.astype('uint8'))
    items=pose(parts,list(range(33,183))+list(range(184,189)))
    for name in ['colour','touch']:
        spec=plan['routes'][name]
        items.append((ribbon(name,wiring.Lead(spec)),spec['colour'],np.eye(4),True))
    return draw.straight(items,[.12,1,.45],660,324)


def loop(parts,plan,dx):
    """Feeder lead at the hand limit and the far end of the working stroke."""
    spec=plan['routes']['feeder']
    motor=pose(parts,[i for i in range(192,345) if i not in range(233,240)],[dx,0,0],highlight=[192])
    base=pose(parts,range(33,192))
    items=base+motor+[(ribbon('reach',wiring.Lead(spec,dx)),spec['colour'],np.eye(4),True)]
    return draw.straight(items,[0,-.43,-1],690,448)


def side(parts,ids):
    """Slice down the centre of the rails, past one side of the sliding gate."""
    eye = np.array([1.,0.,0.])
    centre = parts[192][2][:3,3]+[0,40,80]
    items=[]
    for i in (192,195,196,197,198,199,200,201,202,203,204,*range(308,322),328):
        if i not in ids:
            continue
        p,c,m=parts[i]
        tri,colour=draw.coloured(p+'.dat')
        clipped=cut(tri@m[:3,:3].T+m[:3,3],colour,centre+[4,0,0],eye)
        if len(clipped[0]):
            p=f'slide-side-{i}'
            draw.TUBE[p+'.dat']=clipped
            items.append((p,c,np.eye(4),i in (200,203,204) or i>=308))
    cx,cy,_=draw.camera(eye)@centre
    pix,_=draw.raster(items,eye,694,412,(cx-115,cy-68,3),2)
    return Image.fromarray(pix.astype('uint8'))


def alignment(parts):
    out=Image.new('RGB',(728,324),'white')
    for n,(i,j,sgn) in enumerate([(205,216,1),(210,223,-1)]):
        v=parts[j][2][:3,3]+[0,-60,0]
        items=pose(parts,[i])+pose(parts,[j],[0,40,0],highlight=[j])
        eye=[sgn,0,.28]
        cx,cy,_=draw.camera(eye)@v
        pix,_=draw.raster(items,eye,332,324,(cx-41.5,cy-22.5,4),2)
        panel=Image.fromarray(pix.astype('uint8'))
        d=ImageDraw.Draw(panel)
        for xyz in [v+[sgn*9,40,0],v+[-sgn*11,0,0]]:
            x,y,_=draw.camera(eye)@xyz
            x,y=(x-cx)*4+166,(y-cy)*4+90
            d.ellipse((x-36,y-36,x+36,y+36),outline=draw.GREEN,width=6)
        out.paste(panel,(396*n,0))
    ImageDraw.Draw(out).line((364,4,364,320), fill=(120,200,165), width=5)
    return out


def elbow_face(parts, start):
    """Look into the inner face of the elbow before sliding it over the axle."""
    side = 1 if start==335 else -1
    eye = [-side,0,0]
    socket = parts[start+2][2]
    up = -socket[:3,1]
    centre = socket[:3,3] + np.array(eye)*10
    items = pose(parts,range(start,start+4),highlight=range(start,start+4))
    x,y,_ = draw.camera(eye,up) @ centre
    pic,_ = draw.raster(items,eye,404,312,(x-38,y-26,5.6),2,up)
    face = Image.fromarray(pic.astype('uint8'))
    outline = draw.socket_marks.cross_outline(centre,np.array(eye),socket[:3,1])
    points = [tuple(((draw.camera(eye,up)@v)[:2]-[x-38,y-26])*5.6) for v in outline]
    ink = ImageDraw.Draw(face)
    ink.polygon(points,fill=draw.GREEN)
    ink.line([*points,points[0]],fill="white",width=5,joint="curve")
    return face


def console_wires(parts, plan, frame):
    items = pose(parts,frame.assembled,highlight=frame.step['join'])
    for name in ('colour','one'):
        spec = plan['routes'][name]
        items.append((ribbon(name,wiring.Lead(spec)),spec['colour'],np.eye(4),True))
    return draw.straight(items,[.14,.94,.48],1210,558)


def guard(parts,spec):
    side=1 if '335' in spec['id'] else -1
    start=335 if side==1 else 340
    ids=[288,283,285,290,*range(start,start+4)]
    pic=draw.straight(pose(parts,ids,highlight=range(start,start+4)),[side,-.04,.25],542,346)
    d=ImageDraw.Draw(pic)
    x=450 if side==1 else 92
    d.arc((x-75,110,x+75,260),270 if side==1 else 90,450 if side==1 else 270,draw.GREEN,width=7)
    d.polygon([(x,96),(x,132),(x-side*29,114)],fill=draw.GREEN)
    return pic


def gear_pair(parts):
    """Show the roller knob in the gap at the right-angle mesh, then tip to tip."""
    out = Image.new("RGB", (810, 322), "white")
    for i in (0, 1):
        name, colour, m = parts[105]
        wheel = m.copy()
        if i:
            wheel[:3, :3] = np.eye(3)
        items = [(*parts[100], False), (name, colour, wheel, True)]
        view = draw.straight(items, [-1, -.42, 1], 375, 302)
        out.paste(view, (i*405+18, 10))
        draw.tick(out, not i, (i*405+5, 6))
    return out


def through_frame(parts,plan):
    """The free plug of lead 3 leads the way through the frame from step 16."""
    from treads import panel,arrow
    spec=plan['routes']['three']
    lead=wiring.threading(spec)
    # Move the free plug to just past the frame.
    lead=lead.moved(-(spec['stock']*25-2*wiring.HOUSING-30)*wiring.AXIS)
    items=pose(parts,[44],highlight=[44])+[(ribbon('free-end',lead),spec['colour'],np.eye(4),True)]
    view,point=panel(items,[.8,-.5,1],[4,35,-100],2.8,600,440)
    nose=lead.plugs[1][:3,3]+24*wiring.AXIS
    x,y=point(nose)
    delta=np.array(point(nose+30*wiring.AXIS))-[x,y]
    d=ImageDraw.Draw(view)
    arrow(d,x,y,*delta)
    d.text((556,338),'16',anchor='mm',font=draw.F(54),fill=draw.DARK)
    return view


def retainers(parts,ids,show_holes):
    """Keep the loose slide and only the installed triangles in the frame."""
    from treads import panel,ring
    base=np.linalg.inv(parts[192][2])
    keep=set(ids)&set(range(292,330))
    items=[]
    for i in sorted(keep):
        p,c,m=parts[i]
        items.append((p,c,base@m,i>=308 or i in (298,306)))
    if not show_holes:
        return draw.straight(items,[-.55,.87,-.72],734,451,up=[0,0,1])
    # Count along each grey rail from its end at the single triangle.
    # The extra socket in the red elbow is one pitch beyond the rail.
    eye=[-.0001,1,0]
    up=[0.,0.,1.]
    scale=3.65
    origin=[0,62,-74]
    x,y,_=draw.camera(eye,up)@origin
    box=(x-418/scale,y-387/scale,scale)
    pix,_=draw.raster(items,eye,836,774,box,2,up)
    view=Image.fromarray(pix)
    ink=ImageDraw.Draw(view)
    for side in (-1,1):
        for j in range(4):
            xyz=[side*40,70,-110+20*j]
            x,y,_=draw.camera(eye,up)@xyz
            x,y=(x-box[0])*scale,(y-box[1])*scale
            sign=1 if x>418 else -1
            if j==3:
                ring(ink,(x,y),34,draw.GREEN)
            ink.line((x+sign*40,y,x+sign*95,y),fill=draw.DARK,width=4)
            ink.text((x+sign*129,y),str(j+1),anchor='mm',font=draw.F(50),
                     fill=draw.GREEN if j==3 else draw.DARK)
    return view


def additions(image,parts,frames,num,plan):
    if not num:
        return image
    spec=frames[num-1].step
    key=spec['id']
    import treads
    pics=[]
    if key in ('front-post-ends','back-post-ends'):
        pics.append(post_ends(parts,spec))
    if key=='starter-links':
        pics.append(treads.snap(parts))
    if key in ('belt-mounts','lay-feeder'):
        pics.append(treads.mounted(parts,key=='lay-feeder'))
    if key=='right-wrap':
        pics.append(treads.approach(parts))
    if key=='belt':
        pics.append(treads.bridge(parts,True))
    if key=='thread':
        pics.append(treads.underpass(parts))
    if key in PLUGGED:
        cards = connectors(parts,plan,spec)
        if key=='socket-three':
            cards.append(through_frame(parts,plan))
        # The two reach views of the moving lead come below step 232.
        image = arrange(image,cards,470 if key=='feeder-wire' else 0)
    if key=='stop-seat':
        pics.append(cam_turn(parts,frames[num-1].assembled))
    if key=='load':
        pics.append(held_sample(parts))
    choices={47:(45,True),52:(50,True),58:(56,True),116:(112,False),125:(124,True),
             131:(129,False),175:(173,False),279:(284,True),317:(316,True),
             333:(332,False),336:(335,True),341:(340,True)}
    for pin in spec['refs']:
        if pin in choices:
            pics.append(pin_end(parts,pin,*choices[pin]))
    if key in ('drive-rollers-inner','drive-rollers-outer','return-rollers-inner','return-rollers-outer'):
        teeth(image,parts,num,spec)
    if key=='console-seat':
        pics.append(console_wires(parts,plan,frames[num-1]))
    if key=='chute':
        pics.append(pin_end(parts,281,276,False))
    if key=='mesh':
        pics.append(gear_pair(parts))
    if key=='chute-seat':
        pics.append(swing(parts))
    if key=='crossbar':
        pics.append(draw.straight(pose(parts,[163,164,165,166],highlight=[165,166]),[-1,-.42,.37],610,294))
    if key in ('conveyor','front-bridge-seat'):
        frame=frames[num-1]
        seated=draw.straight(pose(parts,frame.assembled,highlight=spec['join']),[.22,-.73,1],
                             *((1030,465) if key=='conveyor' else (610,372)))
        if key=='front-bridge-seat':
            strip=Image.new('RGB',(1715,372),'white')
            strip.paste(contact(parts,frame),(0,0))
            strip.paste(seated,(1100,0))
            ImageDraw.Draw(strip).line((1088,8,1088,364),fill=(120,200,165),width=4)
            seated=strip
        pics.append(seated)
    if key in ('panel-18','panel-17'):
        pics.append(panel_approach(parts,spec))
    if key in ('return-run-join','top-run-join'):
        pics.append(treads.joined(parts,key=='return-run-join'))
    if key in ('return-run','top-run'):
        # Put the one-strip count next to the total in the tray.
        copy = counted_strip(parts,key)
        x,y = 580,25
        if (np.asarray(image)[y-6:y+copy.height+6,x-6:x+copy.width+6,:3]<248).any():
            raise ValueError(('No room beside the tread tray',key))
        image.paste(copy,(x,y))
        ImageDraw.Draw(image).rounded_rectangle((x-5,y-5,x+copy.width+5,y+copy.height+5),
                                                14,outline=(120,200,165),width=4)
    if key=='stroke':
        pics.append(targets())
    if key in ('triangles','top-triangles'):
        pics.append(retainers(parts,frames[num-2].assembled,False))
    elif key=='top-triangles-seat':
        before = frames[num-3].assembled
        pics.append(retainers(parts,before,True))
    if key in CONTEXT and key!='top-triangles-seat':
        pics.append(context(parts,frames,num))
    if key in ('hinges','seat-hinges'):
        pics.append(alignment(parts))
    if key in ('front-leg','rear-leg','return-leg','return-foot','front-post','back-post',
               'gate-frame','second-frame','crank','chute','outlet-shaft'):
        pics.append(orientation(parts,spec))
    if key in ('tilt','straps','feet-lock'):
        pics.append(wires(parts,plan,key))
    if key in ('guard-seat-335','guard-seat-340'):
        pics.append(guard(parts,spec))
        pics.append(elbow_face(parts,335 if key=='guard-seat-335' else 340))
    if key in ('cap-pins-323','cap-pins-330'):
        ids=frames[num-1].assembled
        pics.append(draw.straight(pose(parts,ids,highlight=spec['refs']),[.2,-.83,.55],532,300))
    if key in ('slider','triangles-seat','top-triangles-seat'):
        if key=='slider':
            pics.append(detail(parts,list(range(192,205))+list(range(283,318)),[.36,-.95,1],
                               [170,-140,76],660,2.3,range(308,318)))
        pics.append(side(parts,frames[num-1].assembled))
    if key in ('feeder-wire','loom','stroke'):
        strip=Image.new('RGB',(1400,448),'white')
        for x,dx in [(0,45),(710,-336)]:
            strip.paste(loop(parts,plan,dx),(x,0))
        pics.append(strip)
    if key=='left-wrap':
        pics.append(treads.last_gap(parts))
    for pic in pics:
        image=place(image.convert('RGB'),pic)
    return image


def targets():
    """Plan view. Positive Z runs from the belt towards the chute outlet."""
    panel=Image.new('RGB',(1240,786),'white')
    ink=ImageDraw.Draw(panel)
    ink.rounded_rectangle((110,63,1130,163),16,fill=(222,233,236),outline=draw.DARK,width=4)
    ink.line([(110,113),(1130,113)],fill=draw.DARK,width=3)
    ink.polygon([(254,114),(360,114),(360,239),(306,270),(254,239)],fill=(244,245,242),outline=draw.DARK,width=4)
    for x,k in zip((330,522,714,906),(1,2,14,4)):
        ink.rectangle((x-88,273,x+88,753),outline='#'+draw.PAL[k],width=8)
    for x,y,w,h,label in [(522,245,714,245,'48 mm'),(1030,113,1030,513,'100 mm')]:
        ink.line([(x,y),(w,h)],fill=draw.DARK,width=4)
        for u,v in [(x,y),(w,h)]:
            ink.line([(u-9*(x==w),v-9*(y==h)),(u+9*(x==w),v+9*(y==h))],fill=draw.DARK,width=4)
        ink.text(((x+w)/2+91*(x==w),(y+h)/2-30*(y==h)),label,fill=draw.DARK,font=draw.F(35),anchor='mm')
    for x in (330,522,714,906):
        ink.line((x-12,513,x+12,513),fill=draw.DARK,width=4)
        ink.line((x,501,x,525),fill=draw.DARK,width=4)
    ink.line((995,513,1030,513),fill=draw.DARK,width=3)
    return panel


def counted_strip(parts,key):
    length,times,first = (5,4,363) if key=='return-run' else (4,3,346)
    panel=Image.new('RGB',(750,272),'white')
    view=draw.straight(pose(parts,range(first,first+length),highlight=range(first,first+length)),
                       [.25,.83 if first==363 else -.83,1],492,250)
    panel.paste(view,(0,10))
    ink=ImageDraw.Draw(panel)
    ink.text((620,110),f'{times} × {length}',font=draw.F(56),fill=draw.DARK,anchor='mm')
    ink.text((620,186),f'= {times*length}',font=draw.F(47),fill=draw.DARK,anchor='mm')
    return panel


def panel_approach(parts,spec):
    """Show the bore, the clear gap and the movement of its lower edge to the stop."""
    from treads import ring, arrow
    i,=spec['refs']
    start = 335 if i == 339 else 340
    sign = 1 if i == 339 else -1
    ids = [*range(start,start+4),288,283,285]
    pin = start + 1
    axis = parts[pin][2][:3,0]
    slide = np.asarray(spec['pull'][0][1])
    sheet = Image.new('RGB',(1360,710),'white')
    ink = ImageDraw.Draw(sheet)
    # Approach from the side. The second view looks into the panel along
    # the pin, keeping the neighbouring holes in view for identification.
    items = pose(parts,ids,highlight=[pin])+pose(parts,[i],slide+[sign*94,0,0],highlight=[i])
    sheet.paste(draw.straight(items,[sign*.67,-.91,1.],516,319),(5,4))
    mouth = parts[pin][2][:3,3]+slide+axis*10
    centre = mouth+parts[pin][2][:3,2]*-19
    up = [1,0,0]
    x,y,_ = draw.camera(-axis,up)@centre
    pixel,_ = draw.raster(pose(parts,[i],slide,highlight=[i]),-axis,492,328,(x-57,y-38,4.3),2,up)
    sheet.paste(Image.fromarray(pixel),(18,359))
    mx,my,_ = draw.camera(-axis,up)@mouth
    ring(ink,(18+4.3*(mx-x+57),359+4.3*(my-y+38)),41,draw.GREEN)
    arrow(ink,261-35*sign,175,70*sign,0)
    ink.line((531,10,531,700),fill=(120,200,165),width=4)
    # In pin coordinates the exposed tip is at +30. Once seated, the
    # moving edge is at +10, touching the outer face of the grey elbow.
    frame = np.linalg.inv(parts[pin][2])
    eye,up = np.array([0.,-sign,0.]),[0.,0.,sign]
    scale = 7.2
    def x_pixel(x):
        return 555 + (x+36)*scale
    for k,move in enumerate((slide,np.zeros(3))):
        items=[]
        for ref in (start,start+2,i):
            p,c,m=parts[ref]
            t,shade = draw.coloured(p+'.dat')
            tri = t@m[:3,:3].T+m[:3,3]
            if ref==i:
                tri+=move
            tri=tri@frame[:3,:3].T+frame[:3,3]
            name=f'panel-bore-{i}-{ref}-{k}'
            draw.TUBE[name+'.dat']=cut(tri,shade,np.zeros(3),eye)
            items.append((name,c,np.eye(4),ref==i))
        items.append((*parts[pin][:2],np.eye(4),True))
        view,_=draw.raster(items,eye,784,232,(-36,-16,scale),2,up)
        sheet.paste(Image.fromarray(view),(555,86+348*k))
    for y,xa,xb,label in [(53,30,45,'6 mm'),(376,10,45,'14 mm')]:
        a,b=x_pixel(xa),x_pixel(xb)
        ink.line((a,y,b,y),fill=draw.DARK,width=4)
        for x in [a,b]:
            ink.line((x,y-14,x,y+14),fill=draw.DARK,width=5)
        ink.text(((a+b)/2,y-22),label,anchor='ms',font=draw.F(35),fill=draw.DARK)
    # Project the same socket edge to the two ends of the stroke dimension.
    for x,top,bottom in [(30,58,145),(45,58,92),(45,312,370),(10,381,447)]:
        ink.line((x_pixel(x),top,x_pixel(x),bottom),fill=draw.DARK,width=3)
    return sheet


def swing(parts):
    from fitting import tilt
    swing_ids=[276,277,278,281,282,283]
    fixed=pose(parts,[192,195,196,197])
    im=Image.new('RGB',(810,435),'white')
    for j,a in enumerate([30,0]):
        t=tilt(parts[192][2],a)
        items=[(p,c,t@m,True) for p,c,m,_ in pose(parts,swing_ids)]
        section=draw.straight(fixed+items,[1.,-.13,.12],385,409)
        im.paste(section,(5+j*415,10))
    d=ImageDraw.Draw(im)
    d.text((400,155),'30°',font=draw.F(46),fill=draw.DARK,anchor='mm')
    d.text((400,223),'→',font=draw.F(80),fill=draw.GREEN,anchor='mm')
    return im


def pin_end(parts,pin,body,short):
    """Close comparison at the first receiver, including the exposed pin collar."""
    p,c,m=parts[pin]
    end=-1 if short else 1
    frame=np.linalg.inv(m)
    out=Image.new('RGB',(792,234),'white')
    for k,reverse in enumerate([False,True]):
        name,colour,base=parts[body]
        moved=np.eye(4)
        moved[:3,3]=[-20 if short else 0,0,0]
        moved[0,3]-=end*54
        if reverse:
            moved[:3,:3]=np.diag([-1,1,-1])
        items=[(name,colour,frame@base,False),(p,c,moved,True)]
        eye=[-end*.24,-.26,1]
        cx,cy,_=draw.camera(eye)@(moved[:3,3]+[end*20,0,0])
        pic,_=draw.raster(items,eye,388,225,(cx-58,cy-33,3.35),2)
        view=Image.fromarray(pic.astype('uint8'))
        draw.tick(view,not reverse,(3,3))
        out.paste(view,(k*396+3,4))
    return out


def teeth(image,parts,num,spec):
    """Place the tooth count by the corresponding gear in the parts tray."""
    ink=ImageDraw.Draw(image)
    x=36+int(ink.textlength(str(num),font=draw.F(84)))+60
    for i in spec['refs']:
        p,c,_=parts[i]
        icon=draw.thumb(p,c)
        if p in ('3648b','94925'):
            count=24 if p=='3648b' else 16
            ink.rounded_rectangle((x+icon.width-45,13,x+icon.width+12,57),9,
                                  fill='white',outline=draw.DARK,width=3)
            ink.text((x+icon.width-17,34),str(count),anchor='mm',fill=draw.DARK,font=draw.F(33))
        x+=icon.width+30
