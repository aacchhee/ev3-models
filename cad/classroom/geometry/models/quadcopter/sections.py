"""Dimensioned LDraw side sections and framed reverse views for the two guides."""
import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont, PngImagePlugin

import pull


def profile(library, rows, keys, tag, direction, flip=False):
    """Draw the actual shaft silhouette through a section of its receiving bores.

    Each seat spans the socket endpoints in the mesh. Keep the outside of the
    section schematic to isolate the bore. Flip wrong-way pins about the collar.
    """
    pin, host, axis = tag['section']
    part, colour, point, matrix = rows[pin]
    if tag.get('stage'):
        point = np.array(point)
        point[axis] += tag['stage']
    tri = library.triangles(part+'.dat').reshape(-1,3,3)@np.reshape(matrix,(3,3)).T+point
    centre = tri.reshape(-1,3).mean(0)
    origin = centre[axis]
    transverse = 1-axis
    coords = tri[:,:,[axis,transverse]] - [origin,point[transverse]]
    if flip:
        stops = pull.stops(library,part+'.dat')
        if len(stops)!=1:
            raise ValueError('Comparison needs a single collar')
        sign = matrix[axis*3]
        collar = coords[:,:,0].min()+stops[0] if sign > 0 else coords[:,:,0].max()-stops[0]
        coords[:,:,0] = 2*collar-coords[:,:,0]
    seats = []
    for a,b,_,_,ends in pull.joints(library,[rows[k] for k in keys]):
        if keys[a] == pin:
            x,y = sorted(v[axis]-origin for v in ends)
            if not tag.get('stage') or x <= coords[:,:,0].max() and y >= coords[:,:,0].min():
                seats.append((x,y,keys[b]))
    if not any(s[2]==host for s in seats):
        raise ValueError(f'Pin {pin} misses the indicated support {host}')
    low = min(coords[:,:,0].min(),min(x for x,_,_ in seats))-5
    high = max(coords[:,:,0].max(),max(y for _,y,_ in seats))+5
    # Normalize only the horizontal viewing direction, so the insertion side
    # appears on the same side of the section as in the drawing.
    scale = 8
    w,h = int(np.ceil((high-low)*scale)), 39*scale
    tile = Image.new('RGB',(w,h),'white')
    d = ImageDraw.Draw(tile)
    dark = '#394e60'
    for a,b,_ in seats:
        x,y=round((a-low)*scale),round((b-low)*scale)
        for u,v in [(2,12),(27,37)]:
            d.rectangle((x,u*scale,y,v*scale),fill='#dce6ed',outline=dark,width=3)
            for i in range(x+5,y-4*scale,2*scale):
                d.line((i,(v-1)*scale,i+4*scale,(u+1)*scale),fill='#abbac8',width=2)
    mask = Image.new('L',tile.size,0)
    draw = ImageDraw.Draw(mask)
    screen = np.rint((coords-[low,-19.5])*scale).astype(int)
    for face in screen:
        draw.polygon(list(map(tuple,face)),fill=255)
    colour = {0:'#263645',1:'#1868c2',4:'#d92332',71:'#93a2b4'}[colour]
    tile.paste(dark, (0,0,w,h), mask.filter(ImageFilter.MaxFilter(7)))
    tile.paste(colour, (0,0,w,h), mask)
    if axis==1:
        tile=tile.transpose(Image.Transpose.ROTATE_270)
    elif direction < 0:
        tile=tile.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    if 'gap' in tag:
        (_,a,_),(b,_,_) = sorted(seats)[:2]
        if not np.isclose((b-a)*.4, tag['gap']):
            raise ValueError('Gap differs from the seated geometry')
        start,end = [round((pos-low)*scale) for pos in (a,b)]
        if direction < 0:
            start,end = w-1-end,w-1-start
        panel = Image.new('RGB',(w,h+104),'white')
        panel.paste(tile,(0,104))
        d = ImageDraw.Draw(panel)
        for x,sgn in ((start,-1),(end,1)):
            d.line((x,60,x,117),fill=dark,width=3)
            d.line((x,79,x+sgn*64,79),fill=dark,width=4)
            d.polygon([(x,79),(x+sgn*21,68),(x+sgn*21,90)],fill=dark)
        font = ImageFont.truetype('DejaVuSans-Bold.ttf',48)
        d.text(((start+end)//2,29),f"{tag['gap']:.2f} mm",font=font,anchor='mm',fill=dark)
        tile = panel
    return tile


def section(library, rows, keys, frame):
    tag=frame.step['tags']
    direction = -np.sign(frame.step['eye'][2])
    def seated(flip):
        if 'other' not in tag:
            return profile(library,rows,keys,tag,direction,flip=flip)
        pin,host,axis = tag['section']
        seat = profile(library,rows,keys,tag,1,flip=flip)
        other = profile(library,rows,keys,{'section':[tag['other'],host,axis]},1)
        # Each half carries a 5 LDU margin. The two seated tips are 20 LDU apart.
        both = Image.new('RGB',(seat.width+other.width+80,seat.height),'white')
        both.paste(seat)
        both.paste(other,(seat.width+80,0))
        return both if direction>0 else both.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    seat = seated(False)
    return compare(seat,seated(True)) if tag.get('compare') else seat


def compare(seat,other):
    w,h = max(seat.width,other.width), max(seat.height,other.height)
    tile = Image.new('RGB',(2*w+80,h+110),'white')
    d=ImageDraw.Draw(tile)
    tile.paste(seat,((w-seat.width)//2+20,98))
    tile.paste(other,(w+(w-other.width)//2+60,98))
    d.line([(w//2-24,42),(w//2+9,75),(w//2+64,16)],fill='#00895d',width=18)
    d.line((w+40,10,w+40,h+100),fill='#a4b2bd',width=3)
    x = 3*w//2 + 60
    for s in (-1,1):
        d.line((x-29,46+s*29,x+29,46-s*29),fill='#c12632',width=18)
    return tile


def inset_jobs(library,frame,rows,base):
    """Resolve seated views and wrong-way examples without moving a model part."""
    import sight

    detail = frame.step['detail']
    keys = detail['parts']
    eye = detail['eye']
    placed = [rows[k] for k in keys]
    before = detail.get('old',0)
    arrows,rings = [],[]
    if detail.get('insertion'):
        # Isolate the pegs and receiving frame. Preserve their main-view pull.
        moves = [([keys.index(k) for k in group if k in keys],offset)
                 for group,offset in frame.pull]
        view = sight.check(library,placed,moves,before,eye,whole=True)
        if view['left'] or view['second']:
            raise ValueError('Inset needs a clear view of every peg and hole')
        eye,rings = view['eye'],view['rings']
        placed,arrows = pull.pull(library,placed,moves,keys)
    job = dict(old=before,arrows=arrows,rings=rings,eye=eye)
    yield dict(job,parts=placed,file=str(base)+'-detail.png')
    if 'wrong' in detail:
        wrong = detail['wrong']
        axis = wrong['axis']
        c,s = np.cos(np.radians(wrong['angle'])),np.sin(np.radians(wrong['angle']))
        rotation = np.roll([[1,0,0],[0,c,-s],[0,s,c]],(axis,axis),axis=(0,1))
        example = placed.copy()
        for k in wrong['parts']:
            piece,colour,point,matrix = rows[k]
            pose = rotation @ np.reshape(matrix,(3,3))
            pos = np.add(point,wrong.get('offset',[0,0,0]))
            example[keys.index(k)] = [piece,colour,pos.tolist(),pose.ravel().tolist()]
        yield dict(job,parts=example,file=str(base)+'-wrong.png')


def inset(detail,base):
    image = Image.open(str(base)+'-detail.png').convert('RGB')
    if 'crop' in detail:
        image = image.crop(tuple(round(v*u) for v,u in zip(detail['crop'],image.size*2)))
    if 'wrong' in detail:
        wrong = Image.open(str(base)+'-wrong.png').convert('RGB')
        for tile in (image,wrong):
            tile.thumbnail((500,560),Image.Resampling.LANCZOS)
        image = compare(image,wrong)
    return image


def with_reverse(detail,back):
    reverse = Image.open(back).convert('RGB')
    reverse.thumbnail((680,400),Image.Resampling.LANCZOS)
    detail.thumbnail((680,250),Image.Resampling.LANCZOS)
    panel = Image.new('RGB',(680,detail.height+reverse.height+22),'white')
    panel.paste(reverse,((680-reverse.width)//2,0))
    panel.paste(detail,((680-detail.width)//2,reverse.height+18))
    ImageDraw.Draw(panel).line((0,reverse.height+8,680,reverse.height+8),
                               fill='#657c90',width=2)
    return panel


def halo(image, plain):
    """Isolate just the visible ring pixels so the light edge follows the hole."""
    difference = ImageChops.difference(image, plain).convert('L')
    if not difference.getbbox():
        raise ValueError('No visible mark to highlight')
    ring = difference.point(lambda x: 255 if x else 0)
    border = ImageChops.subtract(ring.filter(ImageFilter.MaxFilter(13)), ring)
    image.paste('white',(0,0,*image.size),border)


def finish(library,frame,rows,path,back,scratch):
    tags = frame.step.get('tags',{})
    with Image.open(path) as original:
        meta = PngImagePlugin.PngInfo()
        for k,v in original.text.items():
            meta.add_text(k,v)
        image = original.convert('RGB')
    if tags.get('halo'):
        halo(image,Image.open(scratch/(path.stem+'-plain.png')).convert('RGB'))
        image.save(path,pnginfo=meta,compress_level=7)
    if 'section' in tags:
        keys = frame.before+[i for ids,_ in frame.pull for i in ids]
        detail = section(library,rows,keys,frame)
    elif 'detail' in frame.step:
        detail = inset(frame.step['detail'],scratch/path.stem)
    elif back:
        detail = Image.open(back).convert('RGB')
    else:
        detail = None
    if tags.get('aid'):
        from aids import illustrate
        image, detail = illustrate(tags['aid'],image,detail,scratch/path.stem)
        if detail is None:
            image.save(path,pnginfo=meta,compress_level=7)
            return
    if detail is None:
        return
    if back and ('section' in tags or 'detail' in frame.step):
        detail = with_reverse(detail,back)
    # Use clear space if possible. Never obscure a pin, mark or arrow.
    w,h = image.size
    detail.thumbnail((575,390 if not back else 550),Image.Resampling.LANCZOS)
    size = (detail.width+24,detail.height+24)
    panel = Image.new('RGB',size,'white')
    panel.paste(detail,(12,12))
    ImageDraw.Draw(panel).rectangle((0,0,size[0]-1,size[1]-1),outline='#4a6172',width=4)
    for x,y in ((w-size[0]-5,5),(5,5),(w-size[0]-5,h-size[1]-5),(5,h-size[1]-5)):
        if min(x,y) < 0:
            continue
        crop = image.crop((x-4,y-4,x+size[0]+4,y+size[1]+4))
        if crop.convert('L').getextrema()[0] == 255:
            break
    else:
        if w < h or size[0]<size[1]:
            x,y=w+5,0
        else:
            x,y=0,h+5
        canvas = Image.new('RGB',(max(w,x+size[0]),max(h,y+size[1])),'white')
        canvas.paste(image)
        image=canvas
    image.paste(panel,(x,y))
    image.save(path,pnginfo=meta,compress_level=7)
