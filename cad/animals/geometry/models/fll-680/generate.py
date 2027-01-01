"""Render the identified plan with the shared CAD and cable tools."""
from pathlib import Path
from argparse import ArgumentParser
from tempfile import TemporaryDirectory
import json
import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter
import sys
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
sys.path[:0] = [str(ROOT / d) for d in ('cad','cad/variants','tools/hole-marks','tools')]
import assembly
import step_plan
import draw
import keyed_leads as lead
import pull


draw.PAL[25] = "df630b"
OUT = ROOT / "robots" / "geared-mantis" / "guide"
CREDIT = ("Geared Mantis | Drawn by Brick Studio. Andrey Chesnokov. CC BY-SA 4.0. "
          "Model inspired by FLLCasts. LDraw.org CC BY 2.0 and 4.0. "
          "https://www.fllcasts.com/materials/680-mantissa-a-lego-mindstorms-ev3-mantis-robot")

def placement(line):
    fields = line.split()
    design, matrix = assembly.reference(fields)
    return design[:-4], int(fields[1]), matrix

plan, rows, frames = step_plan.load(HERE)
# Resolve service scenes against the complete build. They add no pieces.
plan = dict(plan, steps=plan['steps'] + plan['service'])
frames = step_plan.resolve(plan, set(rows))
parts = {key: placement(line) for key, line in rows.items()}



def tray(ids):
    return [parts[i][:2] for i in ids]


def reader():
    from collections import Counter
    doc = step_plan.reader(plan, rows)
    for step, record in zip(plan['steps'], doc['steps'], strict=True):
        counts = Counter(tray(step['refs']))
        for cable, n in step.get('cables', {}).items():
            counts[(cable, 0)] += n
        if 'chapter' in step and not step.get('optional'):
            record['chapter'] = step['chapter']
        record['parts'] = ' '.join(f'{p}-{c}:{n}' for (p, c), n in counts.items())
    return doc



def inspection(doc):
    """Routine checks compare physical rows. Flexible leads have their own keyed paths."""
    from os.path import relpath
    pages = []
    for i, (record, step) in enumerate(zip(doc['steps'], plan['steps'], strict=True), 1):
        box = {}
        for entry in record['parts'].split():
            key, count = entry.split(':')
            if key.split('-')[0] not in step.get('cables', {}):
                box[key] = int(count)
        pages.append(dict(parts=box, text=record['text'], cables=step.get('cables', {}),
                          pictures=[Path(relpath(OUT / f'{i}.webp', HERE)).as_posix()]))
    return dict(kit=doc['kit'], steps=pages)


def service(doc):
    return dict(power=doc['power'], steps=[
        dict(id=step['id'], text=doc['steps'][i-1]['text'], image=f'guide/{i}.webp')
        for i, step in enumerate(plan['steps'], 1) if step.get('optional')])


def sequence():
    """Index rigid placements for the animal family's surface and motion checks."""
    first = 1
    data = []
    membership = {key: unit for unit, name in (
        ('arms', 'right-seat'), ('arms', 'left-seat'), ('gears', 'mesh'), ('mast', 'lower-neck')
    ) for step in plan['steps'] if step['id'] == name for key in step['join']}
    joins = {'left-seat': 'arms', 'mesh': 'gears', 'lower-neck': 'mast'}
    for step in plan['steps']:
        if step.get('optional'):
            continue
        last = first + len(step['refs']) - 1
        row = dict(id=step['id'], first=first, last=last)
        if step['refs'] and step['refs'][0] in membership:
            row['unit'] = membership[step['refs'][0]]
        if step['id'] in joins:
            row['join'] = [joins[step['id']]]
        data.append(row)
        first = last + 1
    return data


def check_assembly():
    if set(plan['cover']['refs']) != set(parts):
        raise ValueError('Incomplete cover')
    geometry = [assembly.placed(assembly.lib.triangles(p+'.dat'),m) for p,c,m in parts.values()]
    geometry.append(assembly.placed(assembly.lib.triangles('95656.dat'),parts[125][2]@assembly.shift(0,90,0)))
    view = lead.scene(geometry)
    previous = []
    for key, route in plan['routes'].items():
        rings, plugs = lead.check(key, route, parts, view)
        if previous and lead.gap(lead.scene(previous), rings) <= .5:
            raise ValueError(f'Check clearance at {key}')
        previous.extend(lead.solids(rings, plugs))


def save(image, name):
    # Frame the original CAD raster around all the ink, including the tray.
    ink = ImageChops.difference(image, Image.new("RGB", image.size, "white"))
    l,t,r,b = ink.convert("L").point(lambda x: 255 if x>4 else 0).getbbox()
    image = image.crop((max(l-22,0),max(t-22,0),min(r+22,image.width),min(b+22,image.height)))
    exif = Image.Exif()
    exif[0x8298] = CREDIT
    image.save(OUT / f'{name}.webp', quality=91, method=4, exif=exif)

def cutaway(key, shown, eye, width):
    """Cut away the near half of the supports along the shaft. Keep the shaft whole, front to the right."""
    import open3d as o3d
    from ribbon import scene

    m = parts[key][2]
    along, eye = m[:3, 0], np.array(eye, float)
    if (np.cross([0, -1, 0], eye) @ along) < 0 and abs(along[1]) < .5:
        along = -along  # The left end of the main picture stays on the left.
    down = np.cross(eye, along)
    if down @ [0, 1, -.5] < 0 and abs(along[1]) < .5:
        down = -down
    line = (assembly.placed(assembly.lib.triangles(parts[key][0] + '.dat').reshape(-1, 3), m) - m[:3, 3]) @ along
    low, high = line.min() - 14, line.max() + 14
    scale, ss = min(4.4, 900 / (high - low)), 2
    w, h = round((high - low) * scale), round(width * scale)
    y, x = np.mgrid[:h*ss, :w*ss]
    start = m[:3, 3] + ((x[..., None] + .5) / (ss*scale) + low) * along + ((y[..., None] + .5) / (ss*scale) - width/2) * down
    picture = np.full((h*ss, w*ss, 3), 255.)
    light = np.array([-.35, -.55, 0]) @ np.stack([along, down, eye]) + eye
    nearest = np.full(x.shape, np.inf)
    for index in [*shown, key]:
        solid = scene([assembly.placed(assembly.lib.triangles(parts[index][0] + '.dat'), parts[index][2])])
        rays = np.concatenate([start + (30 if index == key else .02) * eye, np.broadcast_to(-eye, start.shape)], -1)
        hit = solid.cast_rays(o3d.core.Tensor(rays.astype(np.float32)))
        depth, normal = hit['t_hit'].numpy(), hit['primitive_normals'].numpy()
        mask = np.isfinite(depth) if index == key else depth < nearest
        if index != key:
            nearest = np.where(mask, depth, nearest)
        shade = .8 + .22 * np.maximum(0, np.abs(normal @ eye) * .6 + (np.sign(normal @ eye)[..., None] * normal) @ light * .5)
        ink = draw.rgb(parts[index][1])
        if index != key:
            ink = .45 * ink + .55 * np.array([236, 241, 246])
        picture[mask] = np.clip(ink * shade[mask][:, None], 0, 252)
        solid_mask = Image.fromarray(mask.astype('uint8') * 255)
        edge = mask & ~np.asarray(solid_mask.filter(ImageFilter.MinFilter(7)), bool)
        picture[edge] = [62, 75, 86]
    return Image.fromarray(picture.astype('uint8')).resize((w, h), Image.Resampling.LANCZOS)


def section(image, detail, view):
    """The seated shaft with the near half of its supports cut away, framed below the main picture."""
    key, shown = detail['axis'], [i for i in detail['show'] if i != detail['axis']]
    m = parts[key][2]
    upright = abs(m[1, 0]) > .5
    eye = detail.get('eye', [0, 0, -1] if abs(m[2, 0]) < .5 else [np.sign(view[0]), 0, 0])
    panel = cutaway(key, shown, eye, detail.get('width', 76))
    if upright:
        panel = panel.rotate(-90 if m[1, 0] > 0 else 90, expand=True)
    pad = 18
    framed = Image.new('RGB', (panel.width + 2*pad, panel.height + 2*pad), 'white')
    framed.paste(panel, (pad, pad))
    ImageDraw.Draw(framed).rounded_rectangle((2, 2, framed.width-3, framed.height-3), 14, outline=(90, 169, 136), width=5)
    ink = ImageChops.difference(image, Image.new('RGB', image.size, 'white')).getbbox()
    if upright:
        result = Image.new('RGB', (ink[2] + framed.width + 60, max(image.height, framed.height)), 'white')
        result.paste(image)
        result.paste(framed, (ink[2] + 60, (result.height - framed.height) // 2))
    else:
        result = Image.new('RGB', (image.width, ink[3] + 20 + framed.height), 'white')
        result.paste(image)
        result.paste(framed, ((image.width - framed.width) // 2, ink[3] + 20))
    return result

def cable_parts(step):
    result = []
    for key in step.get('routes',[]):
        route = plan['routes'][key]
        code = lead.solid(draw,'lead-'+key,*lead.lead(route,parts))
        result.append((code,route['colour'],np.eye(4),key not in step.get('fixedRoutes',[])))
    return result



def orientation(image):
    """The cross socket belongs on the motor side of the rim."""
    result = Image.new('RGB', (image.width, image.height + 370), 'white')
    result.paste(image)
    for index in (0, 1):
        p, c, m = parts[67]
        if index:
            m = m @ assembly.rotation(180, 'y', [0,0,0])
        items = [(p, c, m, True), (*parts[69], True)]
        pic = draw.straight(items, [-1,-.28,.45], 450, 336)
        if not index:
            # Axial cross on the motor side. Look straight down the wheel axle.
            pic = draw.straight(items, [-1,0,0], 450, 336)
            from socket_marks import draw_cross, cross_outline
            pts = cross_outline(np.zeros(3), np.array([-1.,0,0]), np.array([0.,1,0]))
            screen = [(225 + 2.15*v[2], 168 + 2.15*v[1]) for v in pts]
            draw_cross(ImageDraw.Draw(pic), screen, draw.GREEN, 2)
        left = image.width // 2 - 488 + 512 * index
        result.paste(draw.tick(pic, not index), (left, image.height + 12))
    return result


def plate(index, temp):
    frame = frames[index-1]
    step = frame.step
    name = step['id']
    if step.get('routes'):
        return wiring(step)
    if name == 'gear-test':
        focus = [35, *range(73, 90), 98, 99, *range(130, 142)]
        image = draw.straight([(*parts[i], True) for i in focus], step['eye'], 1280, 960)
        d = ImageDraw.Draw(image)
        d.text((145,28),str(index),font=draw.F(84),fill=draw.DARK)
        for x,sign in [(248,1),(878,-1)]:
            d.line((x,735,x+sign*100,735),fill='#008968',width=13)
            d.polygon([(x+sign*130,735),(x+sign*90,708),(x+sign*90,762)],fill='#008968')
        return image
    moves = plan.get('mates', {}).get(name, step.get('off', frame.pull))
    removed = {i for ids, _ in moves for i in ids}
    old = [parts[i] for i in frame.before if i not in removed]
    groups = [([parts[i] for i in ids],shift) for ids,shift in moves]
    if name == 'close-neck':
        # Only the three protruding pins meet the post. Its foot is already fitted.
        ps, v = groups[0]
        ordered = old + ps
        points = [[p,c,m[:3,3].tolist(),m[:3,:3].ravel().tolist()] for p,c,m in ordered]
        offsets = np.zeros((len(ordered),3))
        offsets[len(old):] = v
        rings = draw.marks(points, offsets)
        arrows = [(np.array([96,y,-80]),np.array([32,y,-80]))
                  for y in (parts[i][2][1,3] for i in (107,108,104))]
        return draw.step(temp/'post.png',index,old,[(*p,np.array(v)) for p in ps],
                         step['eye'],arrows=arrows,rings=rings,boxparts=[])
    if 'off' in step:
        # Service views point out from the seated part.
        new = [(*p, np.array(v, float)) for group,v in groups for p in group]
        arrows = [(parts[i][2][:3,3], parts[i][2][:3,3] + np.array(v)*.73)
                  for ids,v in moves for i in ids[:1]]
        if name == 'lift-brick':
            arrows = [(np.array([158,-178,150]),np.array([158,-435,150]))]
        return draw.step(temp/'take.png',index,old,new,step['eye'],arrows=arrows,boxparts=[])
    image = draw.auto(temp/'plate.png', index, old, groups, step['eye'],
                      whole=bool(step.get('join')) or name in plan.get('mates', {}),
                      boxparts=tray(step['refs']), hand=step.get('arrows', ()), W=1400,H=1120)
    print(index,name,draw.REPORT.get(index),flush=True)
    if name == 'eyes':
        detail = draw.step(temp/'reverse.png', None, [parts[k] for k in (103,101)],
                           [(*parts[100],np.array([140,0,0]))], step['second'],
                           arrows=[(np.array([90,-380,-100]),np.array([15,-380,-100]))],
                           rings=draw.marks([[p,c,m[:3,3].tolist(),m[:3,:3].ravel().tolist()] for p,c,m in (parts[103],parts[101],parts[100])], np.array([[0,0,0],[0,0,0],[140,0,0]])), W=860,H=440,boxparts=[])
        canvas = Image.new('RGB',(image.width,image.height+450),'white')
        canvas.paste(image)
        left = (image.width-860)//2
        canvas.paste(detail,(left,image.height))
        ImageDraw.Draw(canvas).rounded_rectangle((left,image.height+2,left+858,image.height+442),
                                                 22,outline='#14996f',width=4)
        image = canvas
    if name == 'wheels':
        image = orientation(image)
    if 'detail' in step and name != 'eyes':
        image = section(image,step['detail'],step['eye'])
    if name == 'left-seat':
        # Compare the two adjacent tooth positions before committing the loose arm.
        # The arm stays below the assembly so the crossed pose is never shown seated.
        out = Image.new('RGB',(max(1400,image.width),image.height+500),'white')
        out.paste(image,((out.width-image.width)//2,0))
        for col, angle in enumerate((0,22.5,-22.5)):
            turn = assembly.rotation(angle,'y',[20,0,-120])
            pose = []
            for k in [35, *range(73,90), *range(130,142)]:
                p,c,m = parts[k]
                if k in step['join']:
                    m = assembly.shift(0,110,0) @ turn @ m
                if k in (73,75,77):
                    m = turn @ m
                pose.append((p,c,m,True))
            pair = draw.straight(pose,[0,-1,-.015],430,470)
            out.paste(draw.tick(pair,col==0),(out.width//2-675+col*460,image.height+15))
        return out
    return image


def pickup(image):
    # Top view as seen from behind. Six pixels per mm. The left pad
    # is slightly behind the right because the gears mesh half a tooth apart.
    sheet = Image.new('RGB',(image.width,image.height+688),'white')
    sheet.paste(image)
    d = ImageDraw.Draw(sheet)
    y = image.height
    ink, green = draw.DARK, '#008065'
    d.rounded_rectangle((90,y+5,1400,y+678),24,outline=green,width=5)
    d.text((135,y+52),'carry.py',font=draw.F(50),fill=ink)
    d.text((135,y+255),'Ø 32–34 mm',font=draw.F(39),fill=ink)
    d.text((135,y+315),'≤ 2 g',font=draw.F(39),fill=ink)
    d.line((420,y+274,570,y+243),fill=ink,width=3)
    d.rectangle((650,y+16,690,y+199),fill='#fff3d0',outline='#886423',width=3)
    d.line((693,y+59,800,y+59),fill=ink,width=3)
    d.text((820,y+38),'15 cm',font=draw.F(36),fill=ink)
    d.ellipse((571,y+111,769,y+309),fill='#fff3d0',outline='#886423',width=5)
    for x,offset,tip in [(556,6,526),(784,-6,784)]:
        d.line((x,y+438+offset,tip,y+550),fill='#929ca4',width=46)
        d.ellipse((x-24,y+414+offset,x+24,y+462+offset),fill=ink)
        d.ellipse((x-12,y+426+offset,x+12,y+450+offset),fill='#ffd132')
    for dy in range(178,470,22):
        d.line((670,y+dy,670,y+dy+12),fill=green,width=4)
    for dy in (210,438):
        d.line((644,y+dy,698,y+dy),fill=green,width=5)
        d.line((670,y+dy-22,670,y+dy+22),fill=green,width=5)
        d.line((818,y+dy,1044,y+dy),fill=ink,width=3)
    d.line((1010,y+210,1010,y+438),fill=ink,width=5)
    for dy,sign in [(210,1),(438,-1)]:
        d.polygon([(1010,y+dy),(997,y+dy+32*sign),(1023,y+dy+32*sign)],fill=ink)
    d.text((1055,y+292),'38 mm',font=draw.F(55),fill=ink)
    for x,sign in ((556,1),(784,-1)):
        d.line((x,y+473,x,y+596),fill=ink,width=3)
        d.polygon([(x,y+580),(x+sign*32,y+567),(x+sign*32,y+593)],fill=ink)
    d.line((556,y+580,784,y+580),fill=ink,width=5)
    d.text((670,y+623),'38 mm',anchor='mm',font=draw.F(50),fill=ink)
    return sheet


def wiring(step):
    leads = cable_parts(step)
    wire = step['id'].startswith('wire-')
    items = [(*parts[i],not wire) for i in plan['cover']['refs']]
    image = draw.straight(items+leads,step['eye'],1490,1120)
    if not wire:
        return pickup(image)
    key = step['routes'][-1]
    route = plan['routes'][key]
    colour = '#'+draw.PAL[route['colour']]
    plate = Image.new('RGB',(1490,1500),'white')
    plate.paste(image,(0,0))
    label = ImageDraw.Draw(plate)
    ends = [*zip((route['from'],125),lead.ends(route,parts))]
    if step.get('cables'):
        label.rounded_rectangle((28,24,315,104),16,fill=colour)
        label.text((172,64),f"1 × {route['cm']} cm",font=draw.F(38),fill='white',anchor='mm')
    else:
        ends = ends[1:]  # An earlier step took this cable and plugged in the other end.
    for j,(i,pose) in enumerate(ends):
        axis,latch = pose[:3,2],pose[:3,1]
        # Show the real keyed plug just before seating. The large view shows the seated ends.
        eye = .55*axis-.95*pose[:3,0]+.8*latch
        centre = pose[:3,3]+31*axis+4*latch
        x,y = (draw.camera(eye)@centre)[:2]
        scale = 4.6
        code,c,_,_ = leads[-1]
        free = (code,c,assembly.shift(*(53*axis)),True)
        context = [(*parts[i],False)]
        pixels,_ = draw.raster(context+[free],eye,700,330,
                                 (x-350/scale,y-165/scale,scale),2)
        left = 25+j*740 if len(ends) > 1 else 395
        plate.paste(Image.fromarray(pixels.astype('uint8')),(left,1140))
        label.rounded_rectangle((left,1140,left+700,1470),10,outline=colour,width=5)
        label.rounded_rectangle((left+10,1150,left+82,1222),10,fill=colour)
        label.text((left+46,1186),key,font=draw.F(41),fill='white',anchor='mm')
    return plate


def cover():
    spec = plan['cover']
    items = [(*parts[i],True) for i in spec['refs']]
    return draw.straight(items+cable_parts(spec),spec['eye'],1500,1180)


def generate():
    parser = ArgumentParser()
    parser.add_argument('--only',help='comma-separated step numbers or stable IDs')
    parser.add_argument('--data',action='store_true')
    parser.add_argument('--check',action='store_true')
    parser.add_argument('--cover',action='store_true')
    args = parser.parse_args()
    OUT.mkdir(parents=True,exist_ok=True)
    if args.check:
        check_assembly()
        if sequence() != json.loads((HERE/'steps.json').read_text(encoding='utf8')):
            raise SystemExit('Regenerate steps.json with --data')
        if service(reader()) != json.loads((OUT.parent/'battery.json').read_text(encoding='utf8')):
            raise SystemExit('Regenerate battery.json with --data')
        if inspection(reader()) != json.loads((HERE/'reader.json').read_text(encoding='utf8')):
            raise SystemExit('Regenerate reader.json with --data')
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
        (OUT.parent/'battery.json').write_text(json.dumps(service(doc),ensure_ascii=False,indent=2)+'\n',encoding='utf8')
        (HERE/'steps.json').write_text(json.dumps(sequence(),indent=2)+'\n',encoding='utf8')
        (HERE/'reader.json').write_text(json.dumps(inspection(doc),ensure_ascii=False,indent=2)+'\n',encoding='utf8')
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
