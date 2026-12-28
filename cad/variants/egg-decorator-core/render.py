"""Render the identified plan with the shared CAD and cable tools."""
from pathlib import Path
from argparse import ArgumentParser
from tempfile import TemporaryDirectory
import json
import numpy as np
from PIL import Image, ImageDraw, ImageChops
from parts import HERE, ROOT, assembly, plan, frames, parts, reader, tray, check_assembly
import draw
import keyed_leads as lead
import pull

OUT = ROOT / 'robots' / HERE.name / 'guide'
CREDIT = ('Egg Decorator Core | Filipp Sudanov after RoboCamp. Adapted and redrawn by '
          'Andrey Chesnokov, Brick Studio, CC BY-SA 4.0. LDraw.org parts CC BY 2.0 and 4.0. '
          'https://www.youtube.com/watch?v=1yc62Ku6-4I')

def save(image, name):
    # Frame the original CAD raster around all the ink, including the tray.
    ink = ImageChops.difference(image, Image.new("RGB", image.size, "white"))
    l,t,r,b = ink.convert("L").point(lambda x: 255 if x>4 else 0).getbbox()
    image = image.crop((max(l-22,0),max(t-22,0),min(r+22,image.width),min(b+22,image.height)))
    exif = Image.Exif()
    exif[0x8298] = CREDIT
    image.save(OUT / f'{name}.webp', quality=91, method=4, exif=exif)

def section(image, ids, key):
    """Side cut through the seat with the installed shaft in full colour."""
    if key not in ids:
        raise ValueError("Missing shaft in depth view")
    _, _, m = parts[key]
    eye = [0, 0, -1] if abs(m[2, 0]) < .5 else [1, 0, 0]
    rotate = np.eye(4)
    if abs(m[1,0]) > .5:
        rotate = assembly.rotation(-90, 'z', m[:3,3])
    x,y = (draw.camera(eye) @ m[:3, 3])[:2]
    scale = min(4, 600 / (20 + np.ptp(assembly.lib.triangles(parts[key][0]+'.dat')[:,:,0])))
    box = (x-340/scale,y-130/scale,scale)
    rgb,_ = draw.raster([(*parts[i][:2],rotate @ parts[i][2],False) for i in ids if i != key],eye,680,260,box,2)
    panel = Image.fromarray(rgb.astype('uint8'))
    rgb,mask = draw.raster([(*parts[key][:2],rotate @ m,True)],eye,680,260,box,2)
    panel.paste(Image.fromarray(rgb.astype('uint8')),mask=Image.fromarray(mask.astype('uint8')*255).resize(panel.size,Image.Resampling.LANCZOS))
    ImageDraw.Draw(panel).rounded_rectangle((1,1,678,258),12,outline=(90,169,136),width=4)
    result = Image.new('RGB',(image.width,image.height+272),'white')
    result.paste(image)
    result.paste(panel,((image.width-680)//2,image.height))
    return result

def manual_arrows(old,groups):
    # Moulded pegs, parts held loose for the next axle, and module seats.
    data = [*old]
    moves = []
    for group,shift in groups:
        if any(shift):
            moves.append((list(range(len(data),len(data)+len(group))),shift))
        data.extend(group)
    lines = [[p,c,m[:3,3].tolist(),m[:3,:3].ravel().tolist()] for p,c,m in data]
    if not moves or pull.pull(assembly.lib,lines,moves)[1]:
        return []
    arrows = []
    for group,shift in groups:
        if not any(shift):
            continue
        pos = np.mean([m[:3,3] for _,_,m in group],axis=0)
        arrows.append((pos+.85*np.array(shift),pos+.15*np.array(shift)))
    return arrows

def cable_parts(step):
    result = []
    for key in step.get('routes',[]):
        route = plan['routes'][key]
        code = lead.solid(draw,'lead-'+key,*lead.lead(route,parts))
        result.append((code,route['colour'],np.eye(4),key not in step.get('fixedRoutes',[])))
    return result

def plate(index, temp):
    frame = frames[index-1]
    step = frame.step
    if step.get('routes'):
        return wiring(step)
    old = [parts[i] for i in frame.before]
    groups = [([parts[i] for i in ids],shift) for ids,shift in frame.pull]
    image = draw.auto(temp/'plate.png', index, old, groups, step['eye'],
                      whole=bool(step.get('join')), boxparts=tray(step["refs"]),
                      hand=step.get('arrows') or manual_arrows(old,groups),
                      W=1400,H=1120)
    print(index,step['id'],draw.REPORT.get(index),flush=True)
    if 'detail' in step:
        shaft, = step['refs']
        image = section(image,step['detail']['parts'],shaft)
    return image

def prop(name, rings, colour):
    rings = np.asarray(rings)
    following = np.roll(rings,-1,axis=1)
    faces = np.concatenate([np.stack([rings[:-1],following[:-1],rings[1:]],axis=2),
                            np.stack([following[:-1],following[1:],rings[1:]],axis=2)]).reshape(-1,3,3)
    draw.TUBE[name+'.dat'] = (faces,np.full(len(faces),16))
    return (name,colour,np.eye(4),True)

def supplies(marker=True):
    # The egg, felt pen and elastic are reference shapes, outside the LEGO count.
    a = np.linspace(0,2*np.pi,64,endpoint=False)
    c,s = np.cos(a),np.sin(a)
    items = [prop('egg',[np.column_stack((np.full_like(c,-62+67.45*np.sin(u)),
                    -20+44.3*np.cos(u)*c,44.3*np.cos(u)*s))
                    for u in np.linspace(-np.pi/2,np.pi/2,45)],15)]
    if marker:
        def pen(y,r):
            return np.column_stack((-40+r*c,np.full_like(s,y),43+r*s))
        items.append(prop('pen',[pen(-274,0),pen(-274,8),pen(-55,8),pen(-36,1),pen(-32,.5),pen(-32,0)],901))
        # Each elastic wraps both rails and the front of the barrel.
        from scipy.spatial import ConvexHull
        outline = np.vstack([np.column_stack((x+r*c,z+r*s)) for x,z,r in
                             [(-40,43,9),(-60,60,11),(-20,60,11)]])
        x,z = outline[ConvexHull(outline).vertices].T
        for y in (-200,-100):
            items.append(prop('band'+str(y),[np.column_stack((x,np.full_like(x,y+d),z))
                          for d in (-3,3)],4))
    return items

def nib_view(image):
    """Look along a tangent to the shell at the pen, with the near cup omitted."""
    eye = [1, 0, -.24]
    x,y = (draw.camera(eye) @ [-40,-32,43])[:2]
    scale = 23
    box = (x-405/scale, y-230/scale, scale)
    pixels,_ = draw.raster(supplies()[:2],eye,810,360,box,2)
    panel = Image.fromarray(pixels.astype('uint8'))
    ink = ImageDraw.Draw(panel)
    ink.rounded_rectangle((2,2,807,357),16,outline='#26815d',width=5)
    ink.text((152,230),'1 mm',font=draw.F(48),fill='#194b3d',anchor='mm')
    ink.line([(244,230),(325,230)],fill='#26815d',width=4)
    ink.line([(338,230),(391,230)],fill='#26815d',width=4)
    ink.line([(348,222),(338,230),(348,238)],fill='#26815d',width=4)
    ink.line([(381,222),(391,230),(381,238)],fill='#26815d',width=4)
    # Put the inset immediately below the model, independent of the camera margins.
    bottom = ImageChops.difference(image, Image.new('RGB', image.size, 'white')).getbbox()[3]
    result = Image.new('RGB',(image.width,bottom+390),'white')
    result.paste(image)
    result.paste(panel,((image.width-panel.width)//2,bottom+22))
    return result


def wiring(step):
    leads = cable_parts(step)
    k = step['id']
    wire = k.startswith('cable-')
    items = [(*parts[i],not wire) for i in plan['cover']['refs']]
    if not wire:
        items.extend(supplies(k!='practice-egg'))
        if k=='pattern-menu':
            leads = [(*item[:3],True) for item in leads]
    image = draw.straight(items+leads,step['eye'],1490,1120)
    if k=='pen-height':
        return nib_view(image)
    if not wire:
        return image
    key = step['routes'][-1]
    route = plan['routes'][key]
    colour = '#'+draw.PAL[route['colour']]
    plate = Image.new('RGB',(1490,1500),'white')
    plate.paste(image,(0,0))
    label = ImageDraw.Draw(plate)
    label.rounded_rectangle((28,24,315,104),16,fill=colour)
    label.text((172,64),f"1 × {route['cm']} cm",font=draw.F(38),fill='white',anchor='mm')
    for j,(i,pose) in enumerate(zip((route['from'],1),lead.ends(route,parts))):
        axis,latch = pose[:3,2],pose[:3,1]
        # Show the real keyed plug just before seating. The large view shows the seated ends.
        eye = .55*axis-.95*pose[:3,0]+.8*latch
        if i==10:
            eye = .91*axis-.95*pose[:3,0]+.35*latch
        centre = pose[:3,3]+31*axis+4*latch
        x,y = (draw.camera(eye)@centre)[:2]
        scale = 4.6
        code,c,_,_ = leads[-1]
        free = (code,c,assembly.shift(*(53*axis)),True)
        context = [(*parts[i],False)]
        if i==10:
            context.append((*parts[82],False))
        pixels,_ = draw.raster(context+[free],eye,700,330,
                                 (x-350/scale,y-165/scale,scale),2)
        left = 25+j*740
        plate.paste(Image.fromarray(pixels.astype('uint8')),(left,1140))
        label.rounded_rectangle((left,1140,left+700,1470),10,outline=colour,width=5)
        label.rounded_rectangle((left+10,1150,left+82,1222),10,fill=colour)
        label.text((left+46,1186),key,font=draw.F(41),fill='white',anchor='mm')
    return plate


def cover():
    spec = plan['cover']
    items = [(*parts[i],True) for i in spec['refs']]
    return draw.straight(items+cable_parts(spec)+supplies(),spec['eye'],1500,1180)

def generate():
    check_assembly()
    parser = ArgumentParser()
    parser.add_argument('--only',help='comma-separated step numbers or stable IDs')
    parser.add_argument('--data',action='store_true')
    parser.add_argument('--check',action='store_true')
    parser.add_argument('--cover',action='store_true')
    args = parser.parse_args()
    OUT.mkdir(parents=True,exist_ok=True)
    if args.check:
        if reader() != json.loads((OUT/'model.json').read_text(encoding='utf8')):
            raise SystemExit('Regenerate model.json with --data')
        for name in ['cover', *range(1, len(frames)+1)]:
            with Image.open(OUT/f'{name}.webp') as page:
                page.load()
                if page.getexif().get(0x8298) != CREDIT:
                    raise SystemExit(f'Check the credit on {name}')
        print(f'{len(tray(parts))} pieces, {len(frames)} steps plus cover. Reader and image credits match.')
        return
    if args.data:
        doc = reader()
        (OUT/'model.json').write_text(json.dumps(doc,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
        return
    selected = args.only.split(',') if args.only else []
    if not selected or args.cover:
        save(cover(),'cover')
    if args.cover:
        return
    with TemporaryDirectory() as folder:
        for index,frame in enumerate(frames,1):
            if not selected or str(index) in selected or frame.step['id'] in selected:
                save(plate(index,Path(folder)),index)

if __name__=='__main__':
    generate()
